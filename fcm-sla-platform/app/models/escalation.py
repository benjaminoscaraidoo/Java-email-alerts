from sqlalchemy import Boolean, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import TimestampedModel


class EscalationRule(TimestampedModel):
    __tablename__ = "escalation_rules"
    __table_args__ = (UniqueConstraint("sla_rule_id", "level", name="uq_escalation_rule_level"),)

    sla_rule_id: Mapped[str] = mapped_column(ForeignKey("sla_rules.id", ondelete="CASCADE"), index=True)
    level: Mapped[int] = mapped_column(Integer)
    trigger_after_minutes: Mapped[int] = mapped_column(Integer)
    target_role: Mapped[str] = mapped_column(String(50))
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class EscalationEvent(TimestampedModel):
    __tablename__ = "escalation_events"
    __table_args__ = (UniqueConstraint("alert_id", "escalation_rule_id", name="uq_alert_escalation_rule"),)

    alert_id: Mapped[str] = mapped_column(ForeignKey("alerts.id", ondelete="CASCADE"), index=True)
    escalation_rule_id: Mapped[str] = mapped_column(ForeignKey("escalation_rules.id", ondelete="CASCADE"), index=True)
    status: Mapped[str] = mapped_column(String(30), default="TRIGGERED")

