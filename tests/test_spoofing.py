from datetime import datetime, timezone

from citysense.services.spoofing import find_district_conflicts


def test_detects_a_different_district_inside_the_query_window() -> None:
    earlier = datetime(2026, 12, 1, 10, 1, tzinfo=timezone.utc)
    conflicts = find_district_conflicts([{"district": "north", "reading_time": earlier}], "central", datetime(2026, 12, 1, 10, 4, tzinfo=timezone.utc))
    assert len(conflicts) == 1
    assert conflicts[0].earlier_district == "north"
    assert conflicts[0].later_district == "central"


def test_ignores_events_from_the_same_district() -> None:
    events = [{"district": "north", "reading_time": datetime(2026, 12, 1, 10, 1, tzinfo=timezone.utc)}]
    assert find_district_conflicts(events, "north", datetime(2026, 12, 1, 10, 4, tzinfo=timezone.utc)) == []


def test_uses_only_the_latest_district_event() -> None:
    events = [
        {"district": "central", "reading_time": datetime(2026, 12, 1, 10, 1, tzinfo=timezone.utc)},
        {"district": "north", "reading_time": datetime(2026, 12, 1, 10, 3, tzinfo=timezone.utc)},
    ]
    assert find_district_conflicts(events, "north", datetime(2026, 12, 1, 10, 4, tzinfo=timezone.utc)) == []
