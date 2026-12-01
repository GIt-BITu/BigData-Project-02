from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
from uuid import NAMESPACE_URL, uuid5

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from citysense.config import load_settings
from citysense.database import create_session
from citysense.models import SensorMetadata, SensorReading
from citysense.repositories.alerts import SpoofingAlertRepository
from citysense.repositories.counters import ReadingCounterRepository
from citysense.repositories.districts import DistrictReadingRepository
from citysense.repositories.events import DistrictEventRepository
from citysense.repositories.metadata import SensorMetadataRepository
from citysense.repositories.readings import ReadingRepository
from citysense.services.ingestion import ReadingIngestionService


SENSOR_DISTRICTS = {
    "sensor-01": "north",
    "sensor-02": "north",
    "sensor-03": "north",
    "sensor-04": "central",
    "sensor-05": "central",
    "sensor-06": "central",
    "sensor-07": "south",
    "sensor-08": "south",
    "sensor-09": "south",
    "sensor-10": "south",
}


def sample_metadata(now: datetime) -> tuple[SensorMetadata, ...]:
    return tuple(
        SensorMetadata(sensor_id, 36.35 + index * 0.01, 6.60 + index * 0.01, district, "operational", now)
        for index, (sensor_id, district) in enumerate(SENSOR_DISTRICTS.items())
    )


def reading_district(sensor_id: str, minute_offset: int) -> str:
    if sensor_id == "sensor-10" and minute_offset in {5, 6}:
        return "central"
    return SENSOR_DISTRICTS[sensor_id]


def sample_readings(now: datetime) -> tuple[SensorReading, ...]:
    first_minute = now - timedelta(minutes=9)
    readings = []
    for sensor_index, sensor_id in enumerate(SENSOR_DISTRICTS):
        for minute_offset in range(10):
            reading_time = first_minute + timedelta(minutes=minute_offset)
            district = reading_district(sensor_id, minute_offset)
            reading_id = uuid5(NAMESPACE_URL, f"{sensor_id}:{reading_time.isoformat()}:{district}")
            readings.append(
                SensorReading(
                    sensor_id=sensor_id,
                    reading_time=reading_time,
                    district=district,
                    aqi=55 + ((sensor_index * 17 + minute_offset * 9) % 120),
                    pm25=11.5 + sensor_index * 1.7 + minute_offset * 0.4,
                    co2_ppm=410.0 + sensor_index * 8 + minute_offset * 3,
                    reading_id=reading_id,
                )
            )
    return tuple(readings)


def minute_batches(readings: tuple[SensorReading, ...]) -> tuple[tuple[SensorReading, ...], ...]:
    batches: dict[datetime, list[SensorReading]] = {}
    for reading in readings:
        batches.setdefault(reading.reading_time, []).append(reading)
    return tuple(tuple(batches[reading_time]) for reading_time in sorted(batches))


def main() -> None:
    settings = load_settings()
    cluster, session = create_session(settings)
    try:
        metadata = SensorMetadataRepository(session)
        if metadata.list_sensor_ids():
            print("Seed data already exists; no readings were inserted.")
            return
        now = datetime.now(timezone.utc).replace(second=0, microsecond=0)
        for sensor in sample_metadata(now):
            metadata.upsert(sensor)
        service = ReadingIngestionService(
            ReadingRepository(session),
            DistrictReadingRepository(session),
            ReadingCounterRepository(session),
            DistrictEventRepository(session),
            SpoofingAlertRepository(session),
        )
        for minute_batch in minute_batches(sample_readings(now)):
            with ThreadPoolExecutor(max_workers=len(minute_batch)) as executor:
                list(executor.map(service.ingest, minute_batch))
        print("Inserted 100 sensor readings for 10 sensors.")
    finally:
        cluster.shutdown()


if __name__ == "__main__":
    main()
