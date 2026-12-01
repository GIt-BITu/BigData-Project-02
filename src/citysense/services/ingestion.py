from concurrent.futures import Future

from citysense.models import SensorReading
from citysense.repositories.alerts import SpoofingAlertRepository
from citysense.repositories.counters import ReadingCounterRepository
from citysense.repositories.districts import DistrictReadingRepository
from citysense.repositories.events import DistrictEventRepository
from citysense.repositories.readings import ReadingRepository
from citysense.services.spoofing import find_district_conflicts


class ReadingIngestionService:
    def __init__(
        self,
        readings: ReadingRepository,
        districts: DistrictReadingRepository,
        counters: ReadingCounterRepository,
        events: DistrictEventRepository,
        alerts: SpoofingAlertRepository,
    ) -> None:
        self._readings = readings
        self._districts = districts
        self._counters = counters
        self._events = events
        self._alerts = alerts

    def ingest(self, reading: SensorReading) -> None:
        previous_events = self._events.within_window(reading.sensor_id, reading.reading_time, minutes=5)
        conflicts = find_district_conflicts(previous_events, reading.district, reading.reading_time)
        futures: list[Future] = [self._readings.write(reading), *self._districts.write(reading), self._counters.increment(reading), self._events.write(reading)]
        futures.extend(
            self._alerts.write(
                reading.reading_day,
                reading.sensor_id,
                conflict.earlier_district,
                conflict.later_district,
                conflict.earlier_time,
                conflict.later_time,
            )
            for conflict in conflicts
        )
        for future in futures:
            future.result()
