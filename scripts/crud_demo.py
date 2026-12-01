from datetime import datetime, timezone
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from citysense.config import load_settings
from citysense.database import create_session
from citysense.repositories.alerts import SpoofingAlertRepository
from citysense.repositories.counters import ReadingCounterRepository
from citysense.repositories.metadata import SensorMetadataRepository
from citysense.repositories.readings import ReadingRepository
from citysense.repositories.reports import DailyAqiReportRepository


def main() -> None:
    settings = load_settings()
    cluster, session = create_session(settings)
    try:
        now = datetime.now(timezone.utc)
        metadata = SensorMetadataRepository(session)
        metadata.update("sensor-01", 36.40, 6.70, "north", "maintenance", now)
        readings = ReadingRepository(session)
        print("Q2", readings.recent_for_sensor("sensor-01", now))
        print("Q4", SpoofingAlertRepository(session).latest_for_day(now.date()))
        print("Q5", DailyAqiReportRepository(session).for_day(now.date()))
        print("Q6", ReadingCounterRepository(session).last_hour("sensor-01", now))
    finally:
        cluster.shutdown()


if __name__ == "__main__":
    main()
