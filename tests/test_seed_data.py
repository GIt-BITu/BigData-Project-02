from datetime import datetime, timedelta, timezone

from scripts.seed_data import minute_batches
from citysense.models import SensorReading


def test_minute_batches_keep_each_sensor_in_chronological_order() -> None:
    start = datetime(2026, 12, 1, tzinfo=timezone.utc)
    readings = (
        SensorReading("sensor-01", start + timedelta(minutes=1), "north", 50, 12.0, 420.0),
        SensorReading("sensor-02", start, "south", 51, 12.0, 420.0),
        SensorReading("sensor-01", start, "north", 52, 12.0, 420.0),
    )
    batches = minute_batches(readings)
    assert len(batches) == 2
    assert {reading.sensor_id for reading in batches[0]} == {"sensor-01", "sensor-02"}
    assert batches[1][0].sensor_id == "sensor-01"
