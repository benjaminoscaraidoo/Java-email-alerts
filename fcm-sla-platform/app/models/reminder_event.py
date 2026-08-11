from sqlalchemy import Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import TimestampedModel


class ReminderEvent(TimestampedModel):
    __tablename__ = "reminder_events"
    __table_args__ = (UniqueConstraint("external_alert_id", "stage", name="uq_reminder_alert_stage"),)

    external_alert_id: Mapped[str] = mapped_column(String(255), index=True)
    alert_number: Mapped[str] = mapped_column(String(100), index=True)
    stage: Mapped[str] = mapped_column(String(30), index=True)
    recipient_count: Mapped[int] = mapped_column(Integer, default=0)
    delivery_status: Mapped[str] = mapped_column(String(30), default="PENDING")
    error_message: Mapped[str | None] = mapped_column(String(1000), nullable=True)
