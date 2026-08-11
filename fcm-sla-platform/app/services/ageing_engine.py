from datetime import UTC, datetime, time, timedelta

from app.core.config import get_settings


def _as_utc(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)


class AgeingEngine:
    def __init__(self, holiday_dates: set, business_start_hour: int | None = None, business_end_hour: int | None = None) -> None:
        settings = get_settings()
        self.holiday_dates = holiday_dates
        self.business_start_hour = business_start_hour if business_start_hour is not None else settings.business_day_start_hour
        self.business_end_hour = business_end_hour if business_end_hour is not None else settings.business_day_end_hour

    def is_business_day(self, day) -> bool:
        return day.weekday() < 5 and day not in self.holiday_dates

    def business_minutes_between(self, start: datetime, end: datetime) -> int:
        start, end = _as_utc(start), _as_utc(end)
        if end <= start:
            return 0
        total_seconds = 0.0
        cursor = start.date()
        while cursor <= end.date():
            if self.is_business_day(cursor):
                business_start = datetime.combine(cursor, time(self.business_start_hour), tzinfo=UTC)
                business_end = datetime.combine(cursor, time(self.business_end_hour), tzinfo=UTC)
                overlap_start = max(start, business_start)
                overlap_end = min(end, business_end)
                if overlap_end > overlap_start:
                    total_seconds += (overlap_end - overlap_start).total_seconds()
            cursor += timedelta(days=1)
        return int(total_seconds // 60)

    def add_business_minutes(self, start: datetime, minutes: int) -> datetime:
        cursor = _as_utc(start)
        remaining = minutes
        while remaining > 0:
            if not self.is_business_day(cursor.date()):
                cursor = datetime.combine(cursor.date() + timedelta(days=1), time(self.business_start_hour), tzinfo=UTC)
                continue
            business_start = datetime.combine(cursor.date(), time(self.business_start_hour), tzinfo=UTC)
            business_end = datetime.combine(cursor.date(), time(self.business_end_hour), tzinfo=UTC)
            if cursor < business_start:
                cursor = business_start
            if cursor >= business_end:
                cursor = datetime.combine(cursor.date() + timedelta(days=1), time(self.business_start_hour), tzinfo=UTC)
                continue
            available = int((business_end - cursor).total_seconds() // 60)
            if remaining <= available:
                return cursor + timedelta(minutes=remaining)
            remaining -= available
            cursor = datetime.combine(cursor.date() + timedelta(days=1), time(self.business_start_hour), tzinfo=UTC)
        return cursor
