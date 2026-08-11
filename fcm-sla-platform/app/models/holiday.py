from datetime import date

from sqlalchemy import Date, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import TimestampedModel


class Holiday(TimestampedModel):
    __tablename__ = "holidays"
    __table_args__ = (UniqueConstraint("holiday_date", "country", name="uq_holiday_date_country"),)

    holiday_date: Mapped[date] = mapped_column(Date, index=True)
    name: Mapped[str] = mapped_column(String(150))
    country: Mapped[str | None] = mapped_column(String(50), nullable=True, index=True)

