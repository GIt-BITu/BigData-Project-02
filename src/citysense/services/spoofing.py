from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class DistrictConflict:
    earlier_district: str
    later_district: str
    earlier_time: datetime
    later_time: datetime


def find_district_conflicts(events: list[dict], district: str, at: datetime) -> list[DistrictConflict]:
    if not events:
        return []
    latest_event = max(events, key=lambda event: event["reading_time"])
    if latest_event["district"] == district:
        return []
    return [DistrictConflict(latest_event["district"], district, latest_event["reading_time"], at)]
