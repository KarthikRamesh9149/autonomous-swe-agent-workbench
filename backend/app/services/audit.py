from sqlalchemy.orm import Session

from app.db.models import AuditLog, TaskEvent


def audit(db: Session, user_id: str | None, action: str, resource_type: str, resource_id: str = "", metadata: dict | None = None) -> None:
    db.add(AuditLog(user_id=user_id, action=action, resource_type=resource_type, resource_id=resource_id, event_metadata_json=metadata or {}))


def task_event(db: Session, task_id: str, event_type: str, title: str, description: str = "", payload: dict | None = None, user_id: str | None = None) -> None:
    db.add(TaskEvent(task_id=task_id, event_type=event_type, title=title, description=description, payload_json=payload or {}, created_by=user_id))
