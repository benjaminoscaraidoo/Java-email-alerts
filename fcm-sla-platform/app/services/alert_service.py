from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.constants import ALERT_STATUSES, MANAGEMENT_ROLES, PRIORITIES, RISK_LEVELS
from app.models.alert import Alert
from app.models.audit import AuditLog
from app.models.user import User
from app.schemas.alert import AlertAssignment, AlertCreate, AlertStatusUpdate, AlertUpdate
from app.services.audit_service import record_audit_event


class AlertService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, actor: User) -> list[Alert]:
        statement = select(Alert).order_by(Alert.created_at.desc())
        if actor.role not in MANAGEMENT_ROLES | {"AUDITOR"}:
            statement = statement.where(Alert.assigned_to_id == actor.id)
        return list(self.db.scalars(statement))

    def get(self, alert_id: str, actor: User) -> Alert | None:
        alert = self.db.get(Alert, alert_id)
        if alert and actor.role not in MANAGEMENT_ROLES | {"AUDITOR"} and alert.assigned_to_id != actor.id:
            return None
        return alert

    def create(self, payload: AlertCreate, actor: User) -> Alert:
        self._validate_risk_and_priority(payload.risk_level, payload.priority)
        if self.db.scalar(select(Alert).where(Alert.alert_number == payload.alert_number)):
            raise ValueError("Alert number is already registered")
        alert_data = payload.model_dump()
        alert_data["risk_level"] = payload.risk_level.upper()
        alert_data["priority"] = payload.priority.upper()
        alert = Alert(**alert_data)
        self.db.add(alert)
        self.db.flush()
        record_audit_event(self.db, "ALERT", alert.id, "CREATED", actor.id, {"alert_number": alert.alert_number})
        self.db.commit()
        self.db.refresh(alert)
        return alert

    def update(self, alert: Alert, payload: AlertUpdate, actor: User) -> Alert:
        changes = payload.model_dump(exclude_unset=True)
        if "risk_level" in changes and changes["risk_level"] is not None:
            self._validate_risk_and_priority(changes["risk_level"], changes.get("priority", alert.priority))
            changes["risk_level"] = changes["risk_level"].upper()
        if "priority" in changes and changes["priority"] is not None:
            self._validate_risk_and_priority(changes.get("risk_level", alert.risk_level), changes["priority"])
            changes["priority"] = changes["priority"].upper()
        for field, value in changes.items():
            setattr(alert, field, value)
        record_audit_event(self.db, "ALERT", alert.id, "UPDATED", actor.id, changes)
        self.db.commit()
        self.db.refresh(alert)
        return alert

    def assign(self, alert: Alert, payload: AlertAssignment, actor: User) -> Alert:
        if payload.assigned_to_id:
            user = self.db.get(User, payload.assigned_to_id)
            if not user or not user.is_active:
                raise ValueError("Assignee does not exist or is inactive")
        previous_assignee = alert.assigned_to_id
        alert.assigned_to_id = payload.assigned_to_id
        if alert.status == "OPEN" and payload.assigned_to_id:
            alert.status = "IN_PROGRESS"
        record_audit_event(self.db, "ALERT", alert.id, "ASSIGNED", actor.id, {"previous_assigned_to_id": previous_assignee, "assigned_to_id": payload.assigned_to_id})
        self.db.commit()
        self.db.refresh(alert)
        return alert

    def change_status(self, alert: Alert, payload: AlertStatusUpdate, actor: User) -> Alert:
        if actor.role == "AUDITOR":
            raise ValueError("Auditors have read-only access")
        next_status = payload.status.upper()
        if next_status not in ALERT_STATUSES:
            raise ValueError(f"Unsupported status. Use one of: {', '.join(sorted(ALERT_STATUSES))}")
        previous_status = alert.status
        alert.status = next_status
        alert.closed_at = datetime.now(UTC) if next_status == "CLOSED" else None
        record_audit_event(self.db, "ALERT", alert.id, "STATUS_CHANGED", actor.id, {"previous_status": previous_status, "status": next_status})
        self.db.commit()
        self.db.refresh(alert)
        return alert

    def delete(self, alert: Alert, actor: User) -> None:
        record_audit_event(self.db, "ALERT", alert.id, "DELETED", actor.id, {"alert_number": alert.alert_number})
        self.db.delete(alert)
        self.db.commit()

    def audit_history(self, alert_id: str) -> list[AuditLog]:
        return list(self.db.scalars(select(AuditLog).where(AuditLog.entity_type == "ALERT", AuditLog.entity_id == alert_id).order_by(AuditLog.created_at.desc())))

    @staticmethod
    def _validate_risk_and_priority(risk_level: str, priority: str) -> None:
        if risk_level.upper() not in RISK_LEVELS:
            raise ValueError(f"Unsupported risk level. Use one of: {', '.join(sorted(RISK_LEVELS))}")
        if priority.upper() not in PRIORITIES:
            raise ValueError(f"Unsupported priority. Use one of: {', '.join(sorted(PRIORITIES))}")
