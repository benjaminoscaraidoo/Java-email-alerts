from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.escalation import EscalationRule
from app.models.escalation_recipient import EscalationEmailRecipient
from app.models.fcm_connection import FcmDatabaseConnection
from app.models.reminder_event import ReminderEvent
from app.models.sla_rule import SlaRule
from app.models.sla_email_recipient import SlaEmailRecipient
from app.services.email_service import EmailService
from app.services.fcm_database_adapter import FcmDatabaseAdapter
from app.services.sla_engine import SlaEngine


class FcmPollingService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.email = EmailService()

    def poll(self, connection: FcmDatabaseConnection) -> dict[str, int]:
        rows = FcmDatabaseAdapter().fetch_not_evaluated(connection)
        reminders, escalations = 0, 0
        for row in rows:
            result = self.process_alert_row(row)
            reminders += result["reminders_sent"]
            escalations += result["escalations_sent"]
        self.db.commit()
        return {"checked_alerts": len(rows), "reminders_sent": reminders, "escalations_sent": escalations}

    def process_alert_row(self, row: dict) -> dict[str, int]:
        """Process a row from either the poller or an immediate FCM outbox event."""
        if str(row["status"]).upper() == "EVAL":
            return {"reminders_sent": 0, "escalations_sent": 0}
        alert = self._upsert_alert(row)
        elapsed = max(0, int((datetime.now(UTC) - row["created_at"]).total_seconds() // 60))
        reminders, escalations = 0, 0
        for threshold, stage in ((0, "REMINDER_0"), (10, "REMINDER_10"), (30, "REMINDER_30")):
            if elapsed >= threshold and self._send_once(str(row["alert_id"]), str(row["alert_number"]), stage, self._recipients_for_stage(stage), f"Reminder: FCM alert {row['alert_number']} is not evaluated", f"Alert {row['alert_number']} remains status {row['status']} after {elapsed} minutes. Please evaluate it in FCM."):
                reminders += 1
        if elapsed > 30:
            recipients = self._recipients_for_stage("ESCALATION")
            if self._send_once(str(row["alert_id"]), str(row["alert_number"]), "ESCALATION", recipients, f"Escalation: FCM alert {row['alert_number']} is still not evaluated", f"Alert {row['alert_number']} has not reached EVAL in FCM after {elapsed} minutes. Immediate action is required."):
                escalations += 1
        return {"reminders_sent": reminders, "escalations_sent": escalations}

    def _recipients_for_stage(self, stage: str) -> list[str]:
        return list(self.db.scalars(select(SlaEmailRecipient.email).where(SlaEmailRecipient.notification_stage == stage, SlaEmailRecipient.active.is_(True))))

    def _upsert_alert(self, row: dict) -> Alert:
        alert = self.db.scalar(select(Alert).where(Alert.source_reference == str(row["alert_id"])))
        risk = str(row.get("risk_level") or "MEDIUM").upper()
        risk = risk if risk in {"LOW", "MEDIUM", "HIGH", "CRITICAL"} else "MEDIUM"
        if not alert:
            alert = Alert(alert_number=str(row["alert_number"]), alert_type=str(row.get("alert_type") or "FCM"), risk_level=risk, priority="MEDIUM", status="OPEN", source_reference=str(row["alert_id"]), created_at=row["created_at"])
            self.db.add(alert)
            self.db.flush()
        return alert

    def _send_once(self, external_id: str, alert_number: str, stage: str, recipients: list[str], subject: str, body: str) -> bool:
        if self.db.scalar(select(ReminderEvent).where(ReminderEvent.external_alert_id == external_id, ReminderEvent.stage == stage)):
            return False
        delivery_status, error = self.email.send(recipients, subject, body)
        self.db.add(ReminderEvent(external_alert_id=external_id, alert_number=alert_number, stage=stage, recipient_count=len(recipients), delivery_status=delivery_status, error_message=error))
        return delivery_status == "SENT"

    def _escalation_recipients(self, alert: Alert) -> list[str]:
        sla_rule: SlaRule | None = SlaEngine(self.db)._find_rule(alert)
        if not sla_rule:
            return []
        escalation = self.db.scalar(select(EscalationRule).where(EscalationRule.sla_rule_id == sla_rule.id, EscalationRule.active.is_(True)).order_by(EscalationRule.level))
        if not escalation:
            return []
        return list(self.db.scalars(select(EscalationEmailRecipient.email).where(EscalationEmailRecipient.escalation_rule_id == escalation.id, EscalationEmailRecipient.active.is_(True))))
