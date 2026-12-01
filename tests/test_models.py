from datetime import datetime, timezone

from citysense.models import SensorReading


def test_each_generated_reading_receives_a_unique_identifier() -> None:
    at = datetime(2026, 12, 1, tzinfo=timezone.utc)
    first = SensorReading("sensor-01", at, "north", 50, 12.0, 420.0)
    second = SensorReading("sensor-01", at, "north", 50, 12.0, 420.0)
    assert first.reading_id != second.reading_id


def test_reading_exposes_the_utc_minute_bucket() -> None:
    reading = SensorReading("sensor-01", datetime(2026, 12, 1, 12, 34, 55, tzinfo=timezone.utc), "north", 50, 12.0, 420.0)
    assert reading.minute_start == datetime(2026, 12, 1, 12, 34, tzinfo=timezone.utc)
