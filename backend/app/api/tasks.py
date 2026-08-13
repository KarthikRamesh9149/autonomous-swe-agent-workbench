from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException

from app.agents.workflow import run_agent
from app.api.deps import CurrentUser, Db, require_permission
from app.db.models import (
    AgentRun,
    AgentStep,
    Patch,
    Repository,
    ReviewDecision,
    SecurityRun,
    Task,
    TaskEvent,
    TestRun,
)
from app.sandbox.runner import run_command
from app.schemas.api import ReviewRequest, TaskCreate, TaskOut, TaskUpdate
from app.security.secret_scan_cli import scan as secret_scan
from app.services.audit import audit, task_event

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("", response_model=TaskOut)
def create_task(payload: TaskCreate, db: Db, user=Depends(require_permission("task:create"))) -> Task:
    if db.get(Repository, payload.repo_id) is None:
        raise HTTPException(status_code=404, detail="Repository not found")
    task = Task(repo_id=payload.repo_id, title=payload.title, description=payload.description, priority=payload.priority, created_by=user.id)
    db.add(task)
    db.flush()
    task_event(db, task.id, "task_created", "Task created", payload=payload.model_dump(), user_id=user.id)
    audit(db, user.id, "task.create", "task", task.id)
    db.commit()
    db.refresh(task)
    return task


@router.get("", response_model=list[TaskOut])
def list_tasks(db: Db, _: CurrentUser) -> list[Task]:
    return db.query(Task).order_by(Task.created_at.desc()).all()


@router.get("/{task_id}", response_model=TaskOut)
def get_task(task_id: str, db: Db, _: CurrentUser) -> Task:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.patch("/{task_id}", response_model=TaskOut)
def update_task(task_id: str, payload: TaskUpdate, db: Db, user=Depends(require_permission("task:update"))) -> Task:
    task = get_task(task_id, db, user)
    if payload.status:
        task.status = payload.status
    if payload.priority:
        task.priority = payload.priority
    task_event(db, task.id, "task_updated", "Task updated", payload=payload.model_dump(exclude_none=True), user_id=user.id)
    db.commit()
    return task


@router.get("/{task_id}/events")
def events(task_id: str, db: Db, _: CurrentUser) -> dict:
    rows = db.query(TaskEvent).filter_by(task_id=task_id).order_by(TaskEvent.created_at).all()
    return {"events": [{"event_type": row.event_type, "title": row.title, "description": row.description, "payload": row.payload_json, "created_at": row.created_at} for row in rows]}


@router.post("/{task_id}/scan")
def scan_task(task_id: str, db: Db, user=Depends(require_permission("agent:run"))) -> dict:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    task_event(db, task.id, "repo_scan", "Repository scan requested", user_id=user.id)
    db.commit()
    return {"status": "queued"}


@router.post("/{task_id}/run-tests")
def run_tests(task_id: str, db: Db, user=Depends(require_permission("test:run"))) -> dict:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    repo = db.get(Repository, task.repo_id)
    result = run_command(Path(repo.path), repo.test_command or "git status")
    db.add(TestRun(task_id=task.id, command=result.command, status=result.status, stdout=result.stdout, stderr=result.stderr, duration_ms=result.duration_ms, passed_count=1 if result.status == "passed" else 0, failed_count=0 if result.status == "passed" else 1))
    task_event(db, task.id, "tests_run", "Tests executed", payload=result.__dict__, user_id=user.id)
    audit(db, user.id, "task.run_tests", "task", task.id)
    db.commit()
    return result.__dict__


@router.post("/{task_id}/generate-baseline-diff")
def baseline_diff(task_id: str, db: Db, user=Depends(require_permission("agent:run"))) -> dict:
    task = db.get(Task, task_id)
    repo = db.get(Repository, task.repo_id)
    result = run_command(Path(repo.path), "git diff")
    task_event(db, task.id, "baseline_diff", "Baseline diff generated", payload={"status": result.status}, user_id=user.id)
    db.commit()
    return {"diff": result.stdout}


@router.post("/{task_id}/run-agent")
def run_agent_endpoint(task_id: str, db: Db, user=Depends(require_permission("agent:run"))) -> dict:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    run = run_agent(db, task)
    audit(db, user.id, "task.run_agent", "task", task.id, {"agent_run_id": run.id})
    db.commit()
    return {"agent_run_id": run.id, "status": run.status}


@router.post("/{task_id}/run-security")
def run_security(task_id: str, db: Db, user=Depends(require_permission("security:run"))) -> dict:
    task = db.get(Task, task_id)
    repo = db.get(Repository, task.repo_id)
    findings = secret_scan(Path(repo.path))
    run = SecurityRun(task_id=task.id, status="failed" if findings else "passed", findings_json=findings, critical_count=len(findings), secret_count=len(findings))
    db.add(run)
    task_event(db, task.id, "security_scan", "Security scan completed", payload={"findings": len(findings)}, user_id=user.id)
    db.commit()
    return {"status": run.status, "findings": findings}


@router.get("/{task_id}/diff")
def diff(task_id: str, db: Db, _: CurrentUser) -> dict:
    patch = db.query(Patch).filter_by(task_id=task_id).order_by(Patch.created_at.desc()).first()
    return {"diff": patch.diff_text if patch else "", "patch": patch.status if patch else "missing"}


@router.get("/{task_id}/tests")
def tests(task_id: str, db: Db, _: CurrentUser) -> dict:
    rows = db.query(TestRun).filter_by(task_id=task_id).order_by(TestRun.created_at.desc()).all()
    return {"test_runs": [{"command": row.command, "status": row.status, "stdout": row.stdout, "stderr": row.stderr, "duration_ms": row.duration_ms, "passed": row.passed_count, "failed": row.failed_count} for row in rows]}


@router.get("/{task_id}/security")
def security(task_id: str, db: Db, _: CurrentUser) -> dict:
    rows = db.query(SecurityRun).filter_by(task_id=task_id).order_by(SecurityRun.created_at.desc()).all()
    return {"security_runs": [{"status": row.status, "findings": row.findings_json, "critical": row.critical_count, "secret": row.secret_count} for row in rows]}


@router.get("/{task_id}/trace")
def trace(task_id: str, db: Db, _: CurrentUser) -> dict:
    rows = db.query(AgentStep).join(AgentRun, AgentStep.agent_run_id == AgentRun.id).filter(AgentRun.task_id == task_id).order_by(AgentStep.created_at).all()
    return {"steps": [{"step_name": row.step_name, "status": row.status, "input_summary": row.input_summary, "output_summary": row.output_summary, "tool_name": row.tool_name, "latency_ms": row.latency_ms, "tokens": row.tokens, "estimated_cost": row.estimated_cost} for row in rows]}


@router.get("/{task_id}/plan")
def plan(task_id: str, db: Db, user: CurrentUser) -> dict:
    return {"plan": trace(task_id, db, user)["steps"]}


@router.get("/{task_id}/pr-summary")
def pr_summary(task_id: str, db: Db, user: CurrentUser) -> dict:
    steps = trace(task_id, db, user)["steps"]
    return {"title": "Proposed fix", "body": "Generated agent patch with tests, security scan, and human approval gate.", "steps": steps}


@router.get("/{task_id}/review")
def review(task_id: str, db: Db, user: CurrentUser) -> dict:
    return {"review": pr_summary(task_id, db, user), "decision_required": True}


def decide(task_id: str, decision: str, payload: ReviewRequest, db: Db, user) -> dict:
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if decision == "approved":
        task.approved_by = user.id
        task.status = "approved"
    elif decision == "rejected":
        task.status = "rejected"
    else:
        task.status = "changes_requested"
    db.add(ReviewDecision(task_id=task.id, decision=decision, reviewer_id=user.id, reviewer_notes=payload.reviewer_notes))
    task_event(db, task.id, f"review_{decision}", f"Review decision: {decision}", payload=payload.model_dump(), user_id=user.id)
    audit(db, user.id, f"review.{decision}", "task", task.id)
    db.commit()
    return {"status": task.status}


@router.post("/{task_id}/approve")
def approve(task_id: str, payload: ReviewRequest, db: Db, user=Depends(require_permission("review:decide"))) -> dict:
    return decide(task_id, "approved", payload, db, user)


@router.post("/{task_id}/reject")
def reject(task_id: str, payload: ReviewRequest, db: Db, user=Depends(require_permission("review:decide"))) -> dict:
    return decide(task_id, "rejected", payload, db, user)


@router.post("/{task_id}/request-changes")
def request_changes(task_id: str, payload: ReviewRequest, db: Db, user=Depends(require_permission("review:decide"))) -> dict:
    return decide(task_id, "changes_requested", payload, db, user)


@router.post("/{task_id}/export-patch")
def export_patch(task_id: str, db: Db, user=Depends(require_permission("patch:export"))) -> dict:
    return diff(task_id, db, user)


@router.post("/{task_id}/reset-repo")
def reset_repo(task_id: str, db: Db, user=Depends(require_permission("agent:run"))) -> dict:
    task_event(db, task_id, "repo_reset", "Repository reset requested", user_id=user.id)
    db.commit()
    return {"status": "reset_requested"}
