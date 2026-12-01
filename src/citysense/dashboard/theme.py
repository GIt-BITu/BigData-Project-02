import streamlit as st


def apply_black_theme() -> None:
    st.markdown(
        """
        <style>
        :root { --cs-bg:#000; --cs-surface:#0a0a0a; --cs-rule:#292929; --cs-text:#f5f5f5; --cs-muted:#a3a3a3; --cs-faint:#6b6b6b; }
        .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stSidebar"] { background:var(--cs-bg); color:var(--cs-text); }
        [data-testid="stSidebar"] { border-right:1px solid var(--cs-rule); }
        [data-testid="stSidebar"] > div:first-child { background:var(--cs-bg); }
        .block-container { max-width:1440px; padding:2.5rem 2rem 4rem; }
        h1,h2,h3,p,span,label { color:var(--cs-text); }
        [data-testid="stMetric"] { background:var(--cs-surface); border:1px solid var(--cs-rule); border-radius:0; padding:1rem; }
        [data-testid="stMetricLabel"] { color:var(--cs-muted); font-size:.75rem; letter-spacing:.1em; text-transform:uppercase; }
        [data-testid="stMetricValue"] { color:var(--cs-text); font-size:1.7rem; }
        [data-testid="stSelectbox"] > div > div { background:var(--cs-surface); border-color:var(--cs-rule); border-radius:0; }
        [data-testid="stDataFrame"] { border:1px solid var(--cs-rule); }
        [data-testid="stAlert"] { background:var(--cs-surface); border:1px solid var(--cs-rule); border-radius:0; }
        .cs-eyebrow { color:var(--cs-muted); font-size:.75rem; font-weight:700; letter-spacing:.14em; margin-bottom:.6rem; text-transform:uppercase; }
        .cs-title { color:var(--cs-text); font-size:clamp(2.2rem,5vw,4.6rem); font-weight:800; letter-spacing:-.06em; line-height:.95; margin:0; }
        .cs-subtitle { color:var(--cs-muted); font-size:1rem; margin:.9rem 0 0; max-width:46rem; }
        .cs-rule { border:0; border-top:1px solid var(--cs-rule); margin:2rem 0 1.5rem; }
        .cs-section-label { color:var(--cs-muted); font-size:.75rem; font-weight:700; letter-spacing:.12em; margin:0 0 .5rem; text-transform:uppercase; }
        .cs-section-title { color:var(--cs-text); font-size:1.25rem; font-weight:700; letter-spacing:-.02em; margin:0 0 .25rem; }
        .cs-section-note { color:var(--cs-muted); font-size:.875rem; margin:0 0 1rem; }
        .cs-reading { border-top:1px solid var(--cs-rule); display:grid; gap:.75rem; grid-template-columns:1fr .75fr .7fr .7fr; padding:.9rem 0; }
        .cs-reading:last-child { border-bottom:1px solid var(--cs-rule); }
        .cs-reading-label { color:var(--cs-faint); font-size:.7rem; font-weight:700; letter-spacing:.1em; text-transform:uppercase; }
        .cs-reading-value { color:var(--cs-text); display:block; font-size:.95rem; margin-top:.18rem; }
        .cs-aqi-chart { display:block; height:auto; max-width:100%; overflow:visible; width:100%; }
        .cs-aqi-chart text { font-family:sans-serif; text-anchor:middle; }
        .cs-chart-grid { stroke:var(--cs-rule); stroke-width:1; }
        .cs-chart-axis { fill:var(--cs-muted); font-size:10px; font-weight:700; letter-spacing:.12em; text-anchor:start !important; }
        .cs-chart-value { fill:var(--cs-text); font-size:11px; font-weight:700; }
        .cs-chart-district { fill:var(--cs-muted); font-size:11px; font-weight:700; letter-spacing:.04em; }
        .cs-gauge { align-items:center; background:var(--cs-surface); border:1px solid var(--cs-rule); display:flex; gap:1rem; min-height:174px; padding:1rem; }
        .cs-gauge-copy { min-width:0; }
        .cs-gauge-title { color:var(--cs-muted); font-size:.72rem; font-weight:700; letter-spacing:.1em; text-transform:uppercase; }
        .cs-gauge-value { color:var(--cs-text); font-size:2rem; font-weight:800; letter-spacing:-.04em; line-height:1; margin:.35rem 0; }
        .cs-gauge-note { color:var(--cs-muted); font-size:.8rem; }
        @media (max-width:700px) { .block-container { padding:1.5rem 1rem 3rem; } .cs-reading { grid-template-columns:1fr 1fr; } }
        </style>
        """,
        unsafe_allow_html=True,
    )
