from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import TimestampedModel


class FcmEventReceipt(TimestampedModel):
    __tablename__ = "fcm_event_receipts"

    event_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    external_alert_id: Mapped[str] = mapped_column(String(255), index=True)
    fcm_status: Mapped[str] = mapped_column(String(50), index=True)
    processing_status: Mapped[str] = mapped_column(String(30), default="RECEIVED")
