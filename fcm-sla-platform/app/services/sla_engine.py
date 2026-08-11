from datetime import UTC, datetime

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.holiday import Holiday
from app.models.sla_rule import SlaRule
from app.services.ageing_engine import AgeingEngine
from app.services.escalation_service import EscalationService


class SlaEngine:
    def __init__(self, db: Session) -> None:
        self.db = db

    def evaluate_open_alerts(self, now: datetime | None = None) -> dict[str, int]:
        now = now or datetime.now(UTC)
        alerts = self.db.scalars(select(Alert).where(Alert.status != "CLOSED")).all()
        updated, escalations = 0, 0
        for alert in alerts:
            engine = AgeingEngine(self._holiday_dates(alert.country))
            rule = self._find_rule(alert)
            alert.age_minutes = engine.business_minutes_between(alert.created_at, now)
            if not rule:
                alert.sla_status = "UNCONFIGURED"
                alert.sla_due_at = None
            else:
                alert.sla_due_at = engine.add_business_minutes(alert.created_at, rule.sla_minutes)
                if now >= alert.sla_due_at:
                    alert.sla_status = "BREACHED"
                elif engine.business_minutes_between(now, alert.sla_due_at) <= rule.warning_minutes:
                    alert.sla_status = "WARNING"
                else:
                    alert.sla_status = "WITHIN_SLA"
                escalations += EscalationService(self.db).evaluate(alert, rule)
            updated += 1
        self.db.commit()
        return {"evaluated_alerts": updated, "triggered_escalations": escalations}

    def _holiday_dates(self, country: str | None) -> set:
        statement = select(Holiday.holiday_date).where(or_(Holiday.country.is_(None), Holiday.country == country))
        return set(self.db.scalars(statement))

    def _find_rule(self, alert: Alert) -> SlaRule | None:
        rules = self.db.scalars(select(SlaRule).where(SlaRule.active.is_(True), SlaRule.alert_type == alert.alert_type, SlaRule.risk_level == alert.risk_level, or_(SlaRule.business_unit == alert.business_unit, SlaRule.business_unit.is_(None)))).all()
        return next((rule for rule in rules if rule.business_unit == alert.business_unit), None) or next((rule for rule in rules if rule.business_unit is None), None)
