from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.escalation import EscalationEvent, EscalationRule
from app.models.sla_rule import SlaRule
from app.services.audit_service import record_audit_event
from app.services.notification_service import NotificationService


class EscalationService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def evaluate(self, alert: Alert, sla_rule: SlaRule | None) -> int:
        if not sla_rule:
            return 0
        rules = self.db.scalars(select(EscalationRule).where(EscalationRule.sla_rule_id == sla_rule.id, EscalationRule.active.is_(True), EscalationRule.trigger_after_minutes <= alert.age_minutes).order_by(EscalationRule.level))
        triggered = 0
        for rule in rules:
            exists = self.db.scalar(select(EscalationEvent).where(EscalationEvent.alert_id == alert.id, EscalationEvent.escalation_rule_id == rule.id))
            if not exists:
                self.db.add(EscalationEvent(alert_id=alert.id, escalation_rule_id=rule.id))
                record_audit_event(self.db, "ALERT", alert.id, "ESCALATED", None, {"level": rule.level, "target_role": rule.target_role})
                NotificationService(self.db).notify_role(rule.target_role, alert.id, f"SLA escalation: {alert.alert_number}", f"Alert {alert.alert_number} reached escalation level {rule.level}.")
                triggered += 1
        return triggered
