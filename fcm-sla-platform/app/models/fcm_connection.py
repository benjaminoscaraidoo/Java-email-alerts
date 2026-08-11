from sqlalchemy import Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import TimestampedModel


class FcmDatabaseConnection(TimestampedModel):
    __tablename__ = "fcm_database_connections"

    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    database_type: Mapped[str] = mapped_column(String(20), default="POSTGRESQL")
    db_url: Mapped[str] = mapped_column(String(1000))
    username: Mapped[str] = mapped_column(String(255))
    encrypted_password: Mapped[str] = mapped_column(String(1000))
    source_table: Mapped[str] = mapped_column(String(200), default="FCM_SLA_ALERT_EXPORT")
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
