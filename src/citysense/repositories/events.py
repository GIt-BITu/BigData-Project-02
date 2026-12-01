from datetime import date, datetime, timedelta, timezone
from typing import Any

from cassandra.cluster import Session

from citysense.models import SensorReading


class DistrictEventRepository:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._insert = session.prepare(
            "INSERT INTO sensor_district_events_by_day (sensor_id, reading_day, reading_time, reading_id, district) VALUES (?, ?, ?, ?, ?)"
        )
        self._recent = session.prepare(
            "SELECT reading_time, district FROM sensor_district_events_by_day WHERE sensor_id = ? AND reading_day = ? AND reading_time >= ? AND reading_time <= ?"
        )

    def write(self, reading: SensorReading):
        return self._session.execute_async(
            self._insert,
            (reading.sensor_id, reading.reading_day, reading.reading_time, reading.reading_id, reading.district),
        )

    def within_window(self, sensor_id: str, at: datetime, minutes: int) -> list[dict[str, Any]]:
        end = at.astimezone(timezone.utc)
        start = end - timedelta(minutes=minutes)
        event_days = {start.date(), end.date()}
        rows = []
        for event_day in event_days:
            rows.extend(self._session.execute(self._recent, (sensor_id, event_day, start, end)))
        return [dict(row._asdict()) for row in rows]
