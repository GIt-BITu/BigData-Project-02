from datetime import date, datetime
from typing import Any

from cassandra.cluster import Session


class DailyAqiReportRepository:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._upsert = session.prepare(
            "INSERT INTO daily_aqi_by_district (report_day, district, average_aqi, reading_count, calculated_at) VALUES (?, ?, ?, ?, ?)"
        )
        self._reports = session.prepare(
            "SELECT report_day, district, average_aqi, reading_count, calculated_at FROM daily_aqi_by_district WHERE report_day = ?"
        )

    def upsert(self, report_day: date, district: str, average_aqi: float, reading_count: int, calculated_at: datetime) -> None:
        self._session.execute(self._upsert, (report_day, district, average_aqi, reading_count, calculated_at))

    def for_day(self, report_day: date) -> list[dict[str, Any]]:
        return [dict(row._asdict()) for row in self._session.execute(self._reports, (report_day,))]
