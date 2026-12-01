from datetime import datetime, timezone
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import streamlit as st

from citysense.config import load_settings
from citysense.database import create_session
from citysense.dashboard.panels import show_alerts, show_counter, show_readings, show_reports, show_ttl
from citysense.dashboard.theme import apply_black_theme
from citysense.repositories.alerts import SpoofingAlertRepository
from citysense.repositories.counters import ReadingCounterRepository
from citysense.repositories.metadata import SensorMetadataRepository
from citysense.repositories.readings import ReadingRepository
from citysense.repositories.reports import DailyAqiReportRepository


@st.cache_resource
def get_live_session():
    return create_session(load_settings())


def render_dashboard() -> None:
    _, session = get_live_session()
    now = datetime.now(timezone.utc)
    sensors = SensorMetadataRepository(session).list_sensor_ids()
    if not sensors:
        st.info("Run the seed script after Cassandra reports that its schema is ready.")
        return
    with st.sidebar:
        st.markdown("<p class='cs-eyebrow'>CitySense</p>", unsafe_allow_html=True)
        sensor_id = st.selectbox("Review sensor", sensors, help="Changes the live reading panel, one-hour counter, and TTL indicator.")
        st.caption("Cassandra live ingest · Spark daily reporting")
    readings_repository = ReadingRepository(session)
    readings = readings_repository.recent_for_sensor(sensor_id, now)
    ttl_seconds = readings_repository.ttl_seconds(readings[0]) if readings else None
    counter = ReadingCounterRepository(session).last_hour(sensor_id, now)
    reports = DailyAqiReportRepository(session).for_day(now.date())
    alerts = SpoofingAlertRepository(session).latest_for_day(now.date())
    st.markdown("<p class='cs-eyebrow'>City air quality / live database</p><h1 class='cs-title'>Sense the<br>city.</h1><p class='cs-subtitle'>A fast, fixed-query view of live sensor readings, district AQI, rolling ingest volume, and spoofing signals.</p><hr class='cs-rule'>", unsafe_allow_html=True)
    metrics = st.columns(4)
    metrics[0].metric("Selected sensor", sensor_id.upper())
    metrics[1].metric("Last 20 available", len(readings))
    metrics[2].metric("Hourly readings", counter)
    metrics[3].metric("Alerts today", len(alerts))
    st.markdown("<hr class='cs-rule'>", unsafe_allow_html=True)
    show_readings(readings)
    st.markdown("<hr class='cs-rule'>", unsafe_allow_html=True)
    left, right = st.columns((1.5, 1))
    with left:
        show_reports(reports)
    with right:
        show_counter(counter)
    st.markdown("<hr class='cs-rule'>", unsafe_allow_html=True)
    show_alerts(alerts)
    st.markdown("<hr class='cs-rule'>", unsafe_allow_html=True)
    show_ttl(ttl_seconds)


def main() -> None:
    st.set_page_config(page_title="CitySense", page_icon="🌫️", layout="wide")
    apply_black_theme()
    render_dashboard()


if __name__ == "__main__":
    main()
