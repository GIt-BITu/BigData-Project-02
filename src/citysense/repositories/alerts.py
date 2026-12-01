from datetime import date, datetime
from typing import Any
from uuid import uuid4

from cassandra.cluster import Session


class SpoofingAlertRepository:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._insert = session.prepare(
            "INSERT INTO spoofing_alerts_by_day (alert_day, detected_at, sensor_id, alert_id, earlier_district, later_district, earlier_time, later_time) VALUES (?, ?, ?, ?, ?, ?, ?, ?)"
        )
        self._latest = session.prepare(
            "SELECT detected_at, sensor_id, earlier_district, later_district, earlier_time, later_time FROM spoofing_alerts_by_day WHERE alert_day = ? LIMIT ?"
        )

    def write(self, alert_day: date, sensor_id: str, earlier_district: str, later_district: str, earlier_time: datetime, later_time: datetime):
        return self._session.execute_async(
            self._insert,
            (alert_day, later_time, sensor_id, uuid4(), earlier_district, later_district, earlier_time, later_time),
        )

    def latest_for_day(self, alert_day: date, limit: int = 50) -> list[dict[str, Any]]:
        return [dict(row._asdict()) for row in self._session.execute(self._latest, (alert_day, limit))]
