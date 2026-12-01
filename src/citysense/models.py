from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from uuid import UUID, uuid4


def _require_text(value: str, name: str) -> None:
    if not value.strip():
        raise ValueError(f"{name} must not be empty")


@dataclass(frozen=True)
class SensorMetadata:
    sensor_id: str
    latitude: float
    longitude: float
    district: str
    operational_status: str
    updated_at: datetime

    def __post_init__(self) -> None:
        for value, name in ((self.sensor_id, "sensor_id"), (self.district, "district"), (self.operational_status, "operational_status")):
            _require_text(value, name)
        if self.updated_at.tzinfo is None:
            raise ValueError("updated_at must include a timezone")


@dataclass(frozen=True)
class SensorReading:
    sensor_id: str
    reading_time: datetime
    district: str
    aqi: int
    pm25: float
    co2_ppm: float
    reading_id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        _require_text(self.sensor_id, "sensor_id")
        _require_text(self.district, "district")
        if self.reading_time.tzinfo is None:
            raise ValueError("reading_time must include a timezone")
        if self.aqi < 0 or self.pm25 < 0 or self.co2_ppm < 0:
            raise ValueError("sensor measurements must be non-negative")

    @property
    def reading_day(self) -> date:
        return self.reading_time.astimezone(timezone.utc).date()

    @property
    def minute_start(self) -> datetime:
        return self.reading_time.replace(second=0, microsecond=0)
