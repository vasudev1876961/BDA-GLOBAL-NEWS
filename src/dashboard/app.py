"""Main Streamlit entry point for Global News Intelligence & Event Discovery Platform."""

import sys
from pathlib import Path

# Ensure project root is on sys.path when launched via `streamlit run src/dashboard/app.py`
_ROOT = Path(__file__).resolve().parents[2]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import streamlit as st
from src.dashboard.database import check_storage_ready
from src.dashboard.pages import (
    actor_network,
    event_categories,
    event_discovery,
    geography,
    overview,
    temporal,
    topics,
)
from src.dashboard.styles import inject_styles

st.set_page_config(
    page_title="Global News Intelligence & Event Discovery",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_styles()

PAGES = [
    "Executive Overview",
    "Temporal Event Intelligence",
    "Event Categories & CAMEO",
    "Actor Network Intelligence",
    "Geographic Event Intelligence",
    "Topic Modelling & Semantics",
    "Event Discovery & Anomalies",
]


def main() -> None:
    ready, msg = check_storage_ready()
    if not ready:
        st.error(msg)
        return

    st.sidebar.title("Global News Intelligence")
    st.sidebar.caption("GDELT 1.0 Reduced (86.5M Cleaned Events, 1979–2013)")
    page = st.sidebar.radio("Navigation", PAGES)

    start_year, end_year = 1979, 2013
    if page in ("Temporal Event Intelligence", "Event Discovery & Anomalies"):
        start_year, end_year = st.sidebar.slider("Year Range", 1979, 2013, (1979, 2013))

    st.sidebar.markdown("---")
    st.sidebar.info(
        "**Architecture:** PySpark 4.3 → Snappy Parquet → DuckDB Zero-Copy Views → Streamlit.\n\n"
        "**Note:** GDELT 1.0 Reduced contains structured event records (not raw article text). "
        "Goldstein (-10 to +10) measures event cooperation/conflict."
    )

    if page == "Executive Overview":
        overview.render()
    elif page == "Temporal Event Intelligence":
        temporal.render(start_year, end_year)
    elif page == "Event Categories & CAMEO":
        event_categories.render()
    elif page == "Actor Network Intelligence":
        actor_network.render()
    elif page == "Geographic Event Intelligence":
        geography.render()
    elif page == "Topic Modelling & Semantics":
        topics.render()
    elif page == "Event Discovery & Anomalies":
        event_discovery.render(start_year, end_year)


if __name__ == "__main__":
    main()
