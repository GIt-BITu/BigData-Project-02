from html import escape

import pandas as pd
import streamlit as st

from citysense.dashboard.charts import show_daily_aqi_chart, show_hour_gauge


def section_heading(label: str, title: str, note: str) -> None:
    st.markdown(
        f'<p class="cs-section-label">{escape(label)}</p><h2 class="cs-section-title">{escape(title)}</h2><p class="cs-section-note">{escape(note)}</p>',
        unsafe_allow_html=True,
    )


def show_readings(rows: list[dict]) -> None:
    section_heading("Live ingest", "Last 20 readings", "A partition-key lookup returns only the selected sensor's newest rows.")
    if not rows:
        st.info("No readings are available for this sensor.")
        return
    for row in rows:
        timestamp = row["reading_time"].strftime("%d %b · %H:%M UTC")
        st.markdown(
            "<div class=\"cs-reading\">"
            f"<div><span class=\"cs-reading-label\">When</span><span class=\"cs-reading-value\">{escape(timestamp)}</span></div>"
            f"<div><span class=\"cs-reading-label\">District</span><span class=\"cs-reading-value\">{escape(row['district'].title())}</span></div>"
            f"<div><span class=\"cs-reading-label\">AQI</span><span class=\"cs-reading-value\">{row['aqi']}</span></div>"
            f"<div><span class=\"cs-reading-label\">PM2.5</span><span class=\"cs-reading-value\">{row['pm25']:.1f}</span></div>"
            "</div>",
            unsafe_allow_html=True,
        )


def show_reports(rows: list[dict]) -> None:
    section_heading("Spark batch output", "Daily average AQI", "Bar height encodes each district's average AQI; report rows are precomputed by the daily job.")
    show_daily_aqi_chart(rows)


def show_counter(reading_count: int) -> None:
    section_heading("Rolling counter", "Readings in the last hour", "The counter uses only the current and previous day minute buckets - never a full raw-reading scan.")
    show_hour_gauge(reading_count)


def show_alerts(rows: list[dict]) -> None:
    section_heading("Spoofing detection", "District-change alerts", "A flag is created when one sensor reports different districts less than five minutes apart.")
    if not rows:
        st.info("No district-change alerts were detected for this day.")
        return
    frame = pd.DataFrame(rows)
    frame["earlier_time"] = frame["earlier_time"].dt.strftime("%H:%M:%S")
    frame["later_time"] = frame["later_time"].dt.strftime("%H:%M:%S")
    st.dataframe(frame[["sensor_id", "earlier_district", "later_district", "earlier_time", "later_time"]], hide_index=True, width="stretch")


def show_ttl(ttl_seconds: int | None) -> None:
    section_heading("Retention", "Raw-reading TTL", "Cassandra expires raw readings automatically after 30 days; no manual cleanup job is used.")
    if ttl_seconds is None:
        st.info("TTL is available after a reading is selected.")
        return
    days = ttl_seconds // 86400
    hours = (ttl_seconds % 86400) // 3600
    st.metric("Time until the newest raw reading expires", f"{days}d {hours}h")
