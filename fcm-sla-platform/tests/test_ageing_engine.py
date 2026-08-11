from datetime import UTC, datetime

from app.services.ageing_engine import AgeingEngine


def test_business_minutes_excludes_weekend():
    engine = AgeingEngine(set(), business_start_hour=8, business_end_hour=17)
    start = datetime(2026, 7, 10, 16, 0, tzinfo=UTC)  # Friday
    end = datetime(2026, 7, 13, 10, 0, tzinfo=UTC)  # Monday
    assert engine.business_minutes_between(start, end) == 180


def test_due_date_rolls_to_next_business_day():
    engine = AgeingEngine(set(), business_start_hour=8, business_end_hour=17)
    start = datetime(2026, 7, 10, 16, 0, tzinfo=UTC)  # Friday
    assert engine.add_business_minutes(start, 120) == datetime(2026, 7, 13, 9, 0, tzinfo=UTC)
