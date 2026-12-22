"""Page 2: Temporal Event Intelligence."""

import plotly.express as px
import streamlit as st
from src.dashboard.query_service import get_monthly_trends, get_yearly_trends
from src.dashboard.styles import style_plotly


def render(start_year: int, end_year: int) -> None:
    st.title("Temporal Event Intelligence")
    st.caption("Yearly and monthly event volume, YoY % growth, and long-term Goldstein trends.")

    yearly = get_yearly_trends(start_year, end_year)
    monthly = get_monthly_trends(start_year, end_year)

    if yearly.empty:
        st.warning("No yearly data available for the selected year range.")
        return

    c1, c2 = st.columns(2)
    with c1:
        fig = px.line(yearly, x="Year", y="record_count", markers=True, title="Yearly Event Volume")
        st.plotly_chart(style_plotly(fig), use_container_width=True)
    with c2:
        fig = px.bar(yearly, x="Year", y="yoy_pct_change", title="Year-over-Year % Change")
        st.plotly_chart(style_plotly(fig), use_container_width=True)

    if not monthly.empty:
        monthly["YearMonth"] = monthly["Year"].astype(str) + "-" + monthly["Month"].astype(str).str.zfill(2)
        fig_m = px.area(monthly, x="YearMonth", y="record_count", title="Monthly Event Volume")
        st.plotly_chart(style_plotly(fig_m, height=340), use_container_width=True)

    with st.expander("Data Provenance"):
        st.caption("Source: DuckDB `vw_yearly_trends` and `monthly_event_summary` (Full 86.5M-record aggregates).")
