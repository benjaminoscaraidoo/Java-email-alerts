from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.constants import RISK_LEVELS
from app.models.sla_rule import SlaRule
from app.schemas.sla import SlaRuleCreate, SlaRuleUpdate
from app.services.audit_service import record_audit_event


class SlaService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self) -> list[SlaRule]:
        return list(self.db.scalars(select(SlaRule).order_by(SlaRule.alert_type, SlaRule.risk_level)))

    def create(self, payload: SlaRuleCreate, actor_id: str) -> SlaRule:
        if payload.risk_level.upper() not in RISK_LEVELS:
            raise ValueError(f"Unsupported risk level. Use one of: {', '.join(sorted(RISK_LEVELS))}")
        if self.db.scalar(select(SlaRule).where(SlaRule.name == payload.name)):
            raise ValueError("SLA rule name is already in use")
        rule_data = payload.model_dump()
        rule_data["risk_level"] = payload.risk_level.upper()
        rule = SlaRule(**rule_data)
        self.db.add(rule)
        self.db.flush()
        record_audit_event(self.db, "SLA_RULE", rule.id, "CREATED", actor_id, {"name": rule.name})
        self.db.commit()
        self.db.refresh(rule)
        return rule

    def update(self, rule: SlaRule, payload: SlaRuleUpdate, actor_id: str) -> SlaRule:
        changes = payload.model_dump(exclude_unset=True)
        projected_sla = changes.get("sla_minutes", rule.sla_minutes)
        projected_warning = changes.get("warning_minutes", rule.warning_minutes)
        if projected_warning >= projected_sla:
            raise ValueError("warning_minutes must be less than sla_minutes")
        if "name" in changes and changes["name"] != rule.name and self.db.scalar(select(SlaRule).where(SlaRule.name == changes["name"])):
            raise ValueError("SLA rule name is already in use")
        for field, value in changes.items():
            setattr(rule, field, value)
        record_audit_event(self.db, "SLA_RULE", rule.id, "UPDATED", actor_id, changes)
        self.db.commit()
        self.db.refresh(rule)
        return rule

    def delete(self, rule: SlaRule, actor_id: str) -> None:
        record_audit_event(self.db, "SLA_RULE", rule.id, "DELETED", actor_id, {"name": rule.name})
        self.db.delete(rule)
        self.db.commit()
