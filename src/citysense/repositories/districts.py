from datetime import date
from typing import Any

from cassandra.cluster import Session

from citysense.models import SensorReading


class DistrictReadingRepository:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._insert = session.prepare(
            "INSERT INTO readings_by_district_day (district, reading_day, reading_time, sensor_id, reading_id, aqi, pm25, co2_ppm) VALUES (?, ?, ?, ?, ?, ?, ?, ?)"
        )
        self._district = session.prepare(
            "INSERT INTO active_districts_by_day (reading_day, district, discovered_at) VALUES (?, ?, ?)"
        )
        self._list_districts = session.prepare("SELECT district FROM active_districts_by_day WHERE reading_day = ?")
        self._daily_readings = session.prepare("SELECT aqi FROM readings_by_district_day WHERE district = ? AND reading_day = ?")

    def write(self, reading: SensorReading):
        reading_future = self._session.execute_async(
            self._insert,
            (reading.district, reading.reading_day, reading.reading_time, reading.sensor_id, reading.reading_id, reading.aqi, reading.pm25, reading.co2_ppm),
        )
        district_future = self._session.execute_async(self._district, (reading.reading_day, reading.district, reading.reading_time))
        return (reading_future, district_future)

    def list_districts(self, report_day: date) -> list[str]:
        return sorted(row.district for row in self._session.execute(self._list_districts, (report_day,)))

    def daily_aqi_values(self, district: str, report_day: date) -> list[int]:
        return [row.aqi for row in self._session.execute(self._daily_readings, (district, report_day))]
