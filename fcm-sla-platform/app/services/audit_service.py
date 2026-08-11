from sqlalchemy.orm import Session

from app.models.audit import AuditLog


def record_audit_event(db: Session, entity_type: str, entity_id: str, action: str, actor_id: str | None, changes: dict) -> None:
    db.add(AuditLog(entity_type=entity_type, entity_id=entity_id, action=action, actor_id=actor_id, changes=changes))

