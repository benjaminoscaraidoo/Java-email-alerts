from sqlalchemy import Boolean, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import TimestampedModel


class EscalationEmailRecipient(TimestampedModel):
    __tablename__ = "escalation_email_recipients"
    __table_args__ = (UniqueConstraint("escalation_rule_id", "email", name="uq_escalation_recipient"),)

    escalation_rule_id: Mapped[str] = mapped_column(ForeignKey("escalation_rules.id", ondelete="CASCADE"), index=True)
    email: Mapped[str] = mapped_column(String(255))
    display_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
