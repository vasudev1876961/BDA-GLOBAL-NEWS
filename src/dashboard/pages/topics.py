"""Page 6: Topic Modelling & Semantic Intelligence."""

import plotly.express as px
import streamlit as st
from src.dashboard.query_service import get_topic_evolution, get_topic_overview
from src.dashboard.styles import style_plotly


def render() -> None:
    st.title("Topic Modelling & Semantic Intelligence")
    st.caption("Structured-event NMF topics derived from verified CAMEO/QuadClass descriptions (10,000-row Stage 6 sample).")

    topics = get_topic_overview()
    evo = get_topic_evolution()

    if topics.empty:
        st.warning("No topic overview data available.")
        return

    fig = px.bar(topics, x="record_count", y="topic_label", orientation="h", color="mean_goldstein", title="Topic Distribution (10k Sample)")
    st.plotly_chart(style_plotly(fig), use_container_width=True)

    st.dataframe(topics, use_container_width=True)

    if not evo.empty and evo["Year"].nunique() <= 1:
        st.warning(
            f"Stage 6 `topic_evolution` currently covers only Year={int(evo['Year'].iloc[0])} "
            "because the 10,000-row sample was drawn from the first Parquet partition. "
            "A multi-year trend chart is omitted to avoid a misleading visualization."
        )
    elif not evo.empty:
        fig_e = px.line(evo, x="Year", y="prevalence", color="topic_id", title="Topic Prevalence Over Time")
        st.plotly_chart(style_plotly(fig_e), use_container_width=True)

    with st.expander("Data Provenance"):
        st.caption("Source: DuckDB `vw_topic_overview` & `topic_evolution` (Stage 6 10,000-row sample, NMF on TF-IDF of generated structured-event descriptions).")
