from datetime import datetime

from fastapi import APIRouter, Depends

from app.api.deps import CurrentUser, Db, require_permission
from app.db.models import EvalCase, EvalRun
from app.evals.runner import run_eval_suite

router = APIRouter(prefix="/evals", tags=["evals"])


@router.post("/run")
def run_evals(db: Db, user=Depends(require_permission("eval:run"))) -> dict:
    result = run_eval_suite(store=False)
    run = EvalRun(name="mock-golden-suite", status="passed" if result["passed"] else "failed", metrics_json=result["metrics"], created_by=user.id, completed_at=datetime.utcnow())
    db.add(run)
    db.flush()
    for case in result["cases"]:
        db.add(EvalCase(eval_run_id=run.id, task_name=case["task_name"], repo_name=case["repo_name"], issue_title=case["issue_title"], status=case["status"], metrics_json=case["metrics"], passed=case["passed"]))
    db.commit()
    return {"eval_run_id": run.id, **result}


@router.get("/runs")
def runs(db: Db, _: CurrentUser) -> dict:
    rows = db.query(EvalRun).order_by(EvalRun.created_at.desc()).all()
    return {"runs": [{"id": row.id, "name": row.name, "status": row.status, "metrics": row.metrics_json, "created_at": row.created_at, "completed_at": row.completed_at} for row in rows]}


@router.get("/runs/{eval_run_id}")
def run_detail(eval_run_id: str, db: Db, _: CurrentUser) -> dict:
    row = db.get(EvalRun, eval_run_id)
    return {"run": {"id": row.id, "name": row.name, "status": row.status, "metrics": row.metrics_json}}


@router.get("/runs/{eval_run_id}/cases")
def cases(eval_run_id: str, db: Db, _: CurrentUser) -> dict:
    rows = db.query(EvalCase).filter_by(eval_run_id=eval_run_id).all()
    return {"cases": [{"task_name": row.task_name, "repo_name": row.repo_name, "status": row.status, "passed": row.passed, "metrics": row.metrics_json} for row in rows]}


@router.get("/summary")
def summary(db: Db, _: CurrentUser) -> dict:
    total = db.query(EvalCase).count()
    passed = db.query(EvalCase).filter_by(passed=True).count()
    return {"total_cases": total, "passed_cases": passed, "pass_rate": passed / total if total else 0}
