from fastapi import APIRouter, Depends

from app.api.deps import Db, require_permission
from app.db.models import AuditLog, Repository, SecurityRun, Task, TestRun

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/audit-logs")
def audit_logs(db: Db, _=Depends(require_permission("audit:view"))) -> dict:
    rows = db.query(AuditLog).order_by(AuditLog.created_at.desc()).limit(200).all()
    return {"logs": [{"action": row.action, "resource_type": row.resource_type, "resource_id": row.resource_id, "metadata": row.event_metadata_json, "created_at": row.created_at} for row in rows]}


@router.get("/metrics")
def metrics(db: Db, _=Depends(require_permission("metrics:view"))) -> dict:
    total_tasks = db.query(Task).count()
    completed = db.query(Task).filter(Task.status.in_(["approved", "awaiting_approval"])).count()
    passed_tests = db.query(TestRun).filter_by(status="passed").count()
    total_tests = db.query(TestRun).count()
    passed_security = db.query(SecurityRun).filter_by(status="passed").count()
    total_security = db.query(SecurityRun).count()
    return {
        "total_repositories": db.query(Repository).count(),
        "open_tasks": db.query(Task).filter_by(status="open").count(),
        "completed_patches": completed,
        "patch_success_rate": completed / total_tasks if total_tasks else 0,
        "test_pass_rate": passed_tests / total_tests if total_tests else 0,
        "security_scan_pass_rate": passed_security / total_security if total_security else 0,
        "human_approval_rate": db.query(Task).filter_by(status="approved").count() / total_tasks if total_tasks else 0,
    }


@router.get("/security")
def security(db: Db, _=Depends(require_permission("metrics:view"))) -> dict:
    rows = db.query(SecurityRun).order_by(SecurityRun.created_at.desc()).limit(100).all()
    return {"runs": [{"status": row.status, "critical": row.critical_count, "high": row.high_count, "secret": row.secret_count, "findings": row.findings_json} for row in rows]}


@router.get("/dashboard")
def dashboard(db: Db, user=Depends(require_permission("metrics:view"))) -> dict:
    return metrics(db, user)
