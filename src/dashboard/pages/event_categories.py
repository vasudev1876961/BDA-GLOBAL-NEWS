"""Page 3: Event Categories & CAMEO Intelligence."""

import plotly.express as px
import streamlit as st
from src.dashboard.query_service import get_event_categories
from src.dashboard.styles import style_plotly


def render() -> None:
    st.title("Event Categories & CAMEO Intelligence")
    st.caption("Structured CAMEO root-code distribution, QuadClass breakdown, and Goldstein impact scores.")

    cats = get_event_categories()
    if cats.empty:
        st.warning("No event category data available.")
        return

    qc_filter = st.multiselect("Filter by QuadClass", options=sorted(cats["quadclass_label"].unique().tolist()))
    filtered = cats[cats["quadclass_label"].isin(qc_filter)] if qc_filter else cats

    c1, c2 = st.columns(2)
    with c1:
        top_c = filtered.groupby("cameo_root_label", as_index=False)["record_count"].sum().nlargest(15, "record_count")
        fig = px.bar(top_c, x="record_count", y="cameo_root_label", orientation="h", title="Top 15 CAMEO Categories")
        st.plotly_chart(style_plotly(fig), use_container_width=True)
    with c2:
        qc_agg = filtered.groupby("quadclass_label", as_index=False)["record_count"].sum()
        fig = px.pie(qc_agg, names="quadclass_label", values="record_count", title="QuadClass Distribution")
        st.plotly_chart(style_plotly(fig), use_container_width=True)

    fig_g = px.bar(filtered.head(15), x="cameo_root_label", y="avg_goldstein", color="quadclass_label", title="Mean Goldstein Score by Category (Event Impact, Not Article Sentiment)")
    st.plotly_chart(style_plotly(fig_g), use_container_width=True)

    with st.expander("Data Provenance"):
        st.caption("Source: DuckDB `vw_event_categories` (Full 86.5M-record Stage 5 aggregate). Goldstein is an event-level cooperation/conflict scale (-10 to +10), not article sentiment.")
