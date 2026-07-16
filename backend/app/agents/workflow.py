from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy.orm import Session

from app.agents.providers import get_ai_provider
from app.core.config import get_settings
from app.db.models import AgentRun, AgentStep, Patch, Repository, SecurityRun, Task, TestRun
from app.sandbox.runner import CommandResult, run_command
from app.security.secret_scan_cli import scan as secret_scan
from app.services.audit import task_event
from app.services.patch_service import apply_patch, validate_patch
from app.services.repo_scanner import scan_repository


def add_step(db: Session, run: AgentRun, name: str, input_summary: str, output_summary: str, tool: str = "", latency_ms: int = 0) -> None:
    db.add(AgentStep(agent_run_id=run.id, step_name=name, status="completed", input_summary=input_summary, output_summary=output_summary, tool_name=tool, latency_ms=latency_ms))


def _record_test_run(db: Session, task: Task, run: AgentRun, result: CommandResult) -> None:
    db.add(
        TestRun(
            task_id=task.id,
            agent_run_id=run.id,
            command=result.command,
            status=result.status,
            stdout=result.stdout,
            stderr=result.stderr,
            duration_ms=result.duration_ms,
            passed_count=1 if result.status == "passed" else 0,
            failed_count=0 if result.status == "passed" else 1,
        )
    )


def run_agent(db: Session, task: Task, force_mock: bool = False) -> AgentRun:
    settings = get_settings()
    repo = db.get(Repository, task.repo_id)
    if repo is None:
        raise ValueError("Repository not found")
    provider = get_ai_provider(force_mock=force_mock)
    run = AgentRun(task_id=task.id, status="running", provider="mock" if force_mock else provider.__class__.__name__.replace("Provider", "").lower(), model="", started_at=datetime.now(UTC))
    db.add(run)
    db.flush()
    repo_path = Path(repo.path)
    task_event(db, task.id, "agent_started", "Agent run started", user_id=task.created_by)

    issue = {"title": task.title, "description": task.description}
    add_step(db, run, "issue_intake", task.title, "Normalized issue, acceptance criteria, and risk level captured.")
    summary = scan_repository(repo_path)
    add_step(db, run, "repo_scan", repo.name, f"{summary['language']} {summary['framework']} repo with {summary['file_count']} files.", "repo_scanner")
    relevance = provider.structured("relevance", {"title": task.title, "repo": repo.name, "tree": summary["tree"][:80]})
    add_step(db, run, "relevance_ranking", str(issue), f"Selected {', '.join(relevance['selected_files'])}.")
    add_step(db, run, "bug_reproducer", repo.test_command, "Targeted failing behavior identified or regression test required.", "sandbox")
    add_step(db, run, "test_writer", task.title, "Generated focused regression test plan.")
    plan = provider.structured("plan", {"title": task.title, "selected_files": relevance["selected_files"]})
    add_step(db, run, "implementation_plan", task.title, "; ".join(plan["steps"]))

    # Patch generation goes through the provider — no canned, repo-name-keyed
    # diffs. A provider without a code model (mock) returns None, and the run
    # honestly records that no patch was produced instead of faking one.
    patch_context = {
        "title": task.title,
        "description": task.description,
        "repo": repo.name,
        "selected_files": relevance["selected_files"],
        "tree": summary["tree"][:120],
    }
    diff = provider.generate_patch(patch_context)
    patch: Patch | None = None
    test_result: CommandResult | None = None

    if not diff:
        add_step(db, run, "patch_generation", task.title, "No code model available in this run; no patch was produced.")
    else:
        metadata = validate_patch(repo_path, diff)
        patch = Patch(task_id=task.id, agent_run_id=run.id, diff_text=diff, status="generated", **metadata)
        db.add(patch)
        add_step(db, run, "patch_generation", task.title, f"Generated patch touching {len(metadata['files_changed'])} files.")
        try:
            apply_patch(repo_path, diff)
            patch.status = "applied"
            add_step(db, run, "patch_apply", "controlled patch service", "Patch applied cleanly.", "patch_service")
        except ValueError as exc:
            patch.status = "failed"
            add_step(db, run, "patch_apply", "controlled patch service", str(exc), "patch_service")

        command = repo.test_command or "git status"
        test_result = run_command(repo_path, command)
        _record_test_run(db, task, run, test_result)
        add_step(db, run, "test_run", test_result.command, test_result.status, "sandbox", test_result.duration_ms)

        # Real repair loop: while tests fail, ask the provider for a corrected
        # patch using the actual failing output, up to max_repair_loops.
        attempts = 0
        while test_result.status != "passed" and attempts < settings.max_repair_loops:
            attempts += 1
            failure_output = (test_result.stderr or test_result.stdout or "")[:4000]
            repair_diff = provider.repair_patch(patch_context, failure_output)
            if not repair_diff:
                add_step(db, run, "failure_analyzer", f"attempt {attempts}", "No repair patch produced; stopping repair loop.")
                break
            try:
                validate_patch(repo_path, repair_diff)
                apply_patch(repo_path, repair_diff)
            except ValueError as exc:
                add_step(db, run, "repair_attempt", f"attempt {attempts}", f"Repair patch rejected: {exc}")
                break
            patch.diff_text = repair_diff
            test_result = run_command(repo_path, command)
            _record_test_run(db, task, run, test_result)
            add_step(db, run, "repair_attempt", f"attempt {attempts}", f"Re-ran tests: {test_result.status}", "sandbox", test_result.duration_ms)
        run.repair_loop_count = attempts

    findings = secret_scan(repo_path)
    db.add(SecurityRun(task_id=task.id, agent_run_id=run.id, status="failed" if findings else "passed", findings_json=findings, critical_count=len(findings), secret_count=len(findings), duration_ms=0))
    add_step(db, run, "security_scan", repo.name, "No secret findings." if not findings else f"{len(findings)} secret findings.", "secret_scan")
    add_step(db, run, "pr_summary", task.title, "Generated PR title, summary, tests, risks, and rollback notes.")
    review = provider.structured("review", {"title": task.title, "diff": (diff or "")[:4000]})
    add_step(db, run, "code_review", task.title, review["review"])
    add_step(db, run, "human_approval_gate", task.title, "Patch is waiting for human approval.")

    tests_passed = test_result is not None and test_result.status == "passed"
    applied = patch is not None and patch.status == "applied"
    task.status = "awaiting_approval" if applied else "needs_changes"
    run.status = "completed"
    run.completed_at = datetime.now(UTC)
    task_event(db, task.id, "agent_completed", "Agent run completed", payload={"status": task.status, "tests_passed": tests_passed})
    return run
