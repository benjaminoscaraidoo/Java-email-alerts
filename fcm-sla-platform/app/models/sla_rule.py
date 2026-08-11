from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import TimestampedModel


class SlaRule(TimestampedModel):
    __tablename__ = "sla_rules"

    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    alert_type: Mapped[str] = mapped_column(String(100), index=True)
    risk_level: Mapped[str] = mapped_column(String(20), index=True)
    business_unit: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    sla_minutes: Mapped[int] = mapped_column(Integer)
    warning_minutes: Mapped[int] = mapped_column(Integer)
    escalation_level: Mapped[int] = mapped_column(Integer, default=1)
    active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)

