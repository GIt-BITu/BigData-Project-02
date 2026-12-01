from html import escape
from math import pi

import streamlit as st


def _aqi_svg(rows: list[dict]) -> str:
    maximum = max(row["average_aqi"] for row in rows)
    width = max(600, 120 + len(rows) * 150)
    grid = "".join(f'<line x1="66" y1="{y}" x2="{width - 24}" y2="{y}" class="cs-chart-grid" />' for y in (42, 90, 138, 186, 232))
    bars = []
    labels = []
    for index, row in enumerate(sorted(rows, key=lambda item: item["district"])):
        height = max(4, int((row["average_aqi"] / maximum) * 190))
        x = 90 + index * 150
        y = 232 - height
        shade = ("#f5f5f5", "#a3a3a3", "#5f5f5f")[index % 3]
        bars.append(f'<rect x="{x}" y="{y}" width="68" height="{height}" fill="{shade}"><title>{escape(row["district"])}: {row["average_aqi"]:.1f} AQI</title></rect>')
        bars.append(f'<text x="{x + 34}" y="{y - 8}" class="cs-chart-value">{row["average_aqi"]:.1f}</text>')
        labels.append(f'<text x="{x + 34}" y="262" class="cs-chart-district">{escape(row["district"].upper())}</text>')
    return f'<svg class="cs-aqi-chart" viewBox="0 0 {width} 286" role="img" aria-label="Daily average AQI by district"><title>Daily average AQI by district</title>{grid}{"".join(bars)}{"".join(labels)}<text x="66" y="22" class="cs-chart-axis">AQI · DAILY SPARK REPORT</text></svg>'


def show_daily_aqi_chart(rows: list[dict]) -> None:
    if not rows:
        st.info("Run the Spark batch job to create district AQI reports.")
        return
    st.markdown(_aqi_svg(rows), unsafe_allow_html=True)


def show_hour_gauge(reading_count: int) -> None:
    maximum = 60
    ratio = min(reading_count / maximum, 1)
    circumference = 2 * pi * 42
    dash_offset = circumference * (1 - ratio)
    st.markdown(
        f'<div class="cs-gauge"><svg width="110" height="110" viewBox="0 0 110 110" role="img" aria-label="{reading_count} readings in the last hour">'
        '<circle cx="55" cy="55" r="42" fill="none" stroke="#292929" stroke-width="10"/>'
        f'<circle cx="55" cy="55" r="42" fill="none" stroke="#f5f5f5" stroke-width="10" stroke-dasharray="{circumference:.2f}" stroke-dashoffset="{dash_offset:.2f}" transform="rotate(-90 55 55)"/>'
        f'<text x="55" y="60" text-anchor="middle" fill="#f5f5f5" font-size="25" font-weight="700">{reading_count}</text></svg>'
        f'<div class="cs-gauge-copy"><div class="cs-gauge-title">One-hour counter</div><div class="cs-gauge-value">{reading_count} readings</div><div class="cs-gauge-note">Exact 60-minute window from minute-bucket counters.</div></div></div>',
        unsafe_allow_html=True,
    )
