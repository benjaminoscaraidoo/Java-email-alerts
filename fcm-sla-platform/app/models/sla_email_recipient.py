from sqlalchemy import Boolean, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import TimestampedModel


class SlaEmailRecipient(TimestampedModel):
    __tablename__ = "sla_email_recipients"
    __table_args__ = (UniqueConstraint("notification_stage", "email", name="uq_sla_email_stage_recipient"),)

    notification_stage: Mapped[str] = mapped_column(String(30), index=True)
    email: Mapped[str] = mapped_column(String(255), index=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
