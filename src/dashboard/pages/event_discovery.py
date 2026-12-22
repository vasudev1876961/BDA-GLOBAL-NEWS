"""Page 7: Event Discovery & Anomaly Intelligence."""

import plotly.express as px
import streamlit as st
from src.dashboard.query_service import get_anomalies, get_emerging_patterns, get_significant_events
from src.dashboard.styles import style_plotly


def render(start_year: int, end_year: int) -> None:
    st.title("Event Discovery & Anomaly Intelligence")
    st.caption("Significant Year × CAMEO patterns, emerging categories, and Isolation Forest anomalies.")

    sig = get_significant_events(start_year, end_year, limit=100)
    emg = get_emerging_patterns(limit=50)
    anom = get_anomalies(limit=50)

    c1, c2 = st.columns(2)
    with c1:
        if not sig.empty:
            fig = px.scatter(sig, x="Year", y="significance_score", size="record_count", color="cameo_root_label", title="Significant Event Patterns")
            st.plotly_chart(style_plotly(fig), use_container_width=True)
        else:
            st.info("No significant events in selected year range.")
    with c2:
        if not anom.empty:
            fig2 = px.scatter(anom, x="Year", y="anomaly_score", size="record_count", color="cameo_root_label", title="Isolation Forest Anomalies (Lower = More Unusual)")
            st.plotly_chart(style_plotly(fig2), use_container_width=True)

    st.subheader("Emerging Event Categories (YoY Growth >= 15%)")
    st.dataframe(emg, use_container_width=True)

    with st.expander("Data Provenance"):
        st.caption("Source: DuckDB `vw_significant_events`, `vw_emerging_patterns`, `vw_anomaly_overview` (Stage 7).")
