from datetime import date, datetime, timedelta, timezone
from typing import Any

from cassandra.cluster import Session

from citysense.models import SensorReading


class ReadingRepository:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._insert = session.prepare(
            "INSERT INTO readings_by_sensor_day (sensor_id, reading_day, reading_time, reading_id, district, aqi, pm25, co2_ppm) VALUES (?, ?, ?, ?, ?, ?, ?, ?)"
        )
        self._recent = session.prepare(
            "SELECT sensor_id, reading_day, reading_time, reading_id, district, aqi, pm25, co2_ppm FROM readings_by_sensor_day WHERE sensor_id = ? AND reading_day = ? LIMIT ?"
        )
        self._ttl = session.prepare(
            "SELECT TTL(aqi) AS ttl_seconds FROM readings_by_sensor_day WHERE sensor_id = ? AND reading_day = ? AND reading_time = ? AND reading_id = ?"
        )

    def write(self, reading: SensorReading):
        return self._session.execute_async(
            self._insert,
            (reading.sensor_id, reading.reading_day, reading.reading_time, reading.reading_id, reading.district, reading.aqi, reading.pm25, reading.co2_ppm),
        )

    def recent_for_sensor(self, sensor_id: str, now: datetime, limit: int = 20) -> list[dict[str, Any]]:
        rows: list[Any] = []
        day = now.astimezone(timezone.utc).date()
        for offset in range(2):
            rows.extend(self._session.execute(self._recent, (sensor_id, day - timedelta(days=offset), limit)))
            if len(rows) >= limit:
                break
        sorted_rows = sorted(rows, key=lambda row: row.reading_time, reverse=True)[:limit]
        return [dict(row._asdict()) for row in sorted_rows]

    def ttl_seconds(self, reading: dict[str, Any]) -> int | None:
        row = self._session.execute(
            self._ttl,
            (reading["sensor_id"], reading["reading_day"], reading["reading_time"], reading["reading_id"]),
        ).one()
        return row.ttl_seconds if row else None
