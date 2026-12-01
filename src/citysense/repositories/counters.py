from datetime import date, datetime, timedelta, timezone

from cassandra.cluster import Session

from citysense.models import SensorReading


class ReadingCounterRepository:
    def __init__(self, session: Session) -> None:
        self._session = session
        self._increment = session.prepare(
            "UPDATE sensor_reading_count_by_minute SET reading_count = reading_count + 1 WHERE sensor_id = ? AND reading_day = ? AND minute_start = ?"
        )
        self._minute_range = session.prepare(
            "SELECT minute_start, reading_count FROM sensor_reading_count_by_minute WHERE sensor_id = ? AND reading_day = ? AND minute_start >= ? AND minute_start <= ?"
        )

    def increment(self, reading: SensorReading):
        return self._session.execute_async(self._increment, (reading.sensor_id, reading.reading_day, reading.minute_start))

    def last_hour(self, sensor_id: str, now: datetime) -> int:
        end = now.astimezone(timezone.utc).replace(second=0, microsecond=0)
        start = end - timedelta(minutes=59)
        total = 0
        current_day = start.date()
        while current_day <= end.date():
            day_start = max(start, datetime.combine(current_day, datetime.min.time(), tzinfo=timezone.utc))
            day_end = min(end, datetime.combine(current_day, datetime.max.time(), tzinfo=timezone.utc))
            rows = self._session.execute(self._minute_range, (sensor_id, current_day, day_start, day_end))
            total += sum(row.reading_count for row in rows)
            current_day += timedelta(days=1)
        return total
