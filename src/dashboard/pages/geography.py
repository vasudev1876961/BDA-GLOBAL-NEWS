"""Page 5: Geographic Event Intelligence."""

import plotly.express as px
import streamlit as st
from src.dashboard.query_service import get_geographic_hotspots
from src.dashboard.styles import style_plotly


def render() -> None:
    st.title("Geographic Event Intelligence")
    st.caption("Spatial grid hotspots (1-degree rounded ActionGeoLat/ActionGeoLong) from full 86.5M-record Spark aggregation.")

    max_pts = st.slider("Max Hotspot Grid Cells", min_value=50, max_value=500, value=250, step=50)
    geo = get_geographic_hotspots(max_pts)

    if geo.empty:
        st.warning("No valid geographic hotspot data available.")
        return

    fig = px.scatter_geo(
        geo,
        lat="lat_grid",
        lon="lon_grid",
        size="record_count",
        color="avg_goldstein",
        color_continuous_scale="RdBu",
        hover_data=["record_count", "total_events", "avg_goldstein"],
        title="Global Event Hotspot Grid (Centroids of 1° Cells, Not Exact Event Coordinates)",
    )
    st.plotly_chart(style_plotly(fig, height=480), use_container_width=True)
    st.dataframe(geo.head(50), use_container_width=True)

    with st.expander("Data Provenance"):
        st.caption("Source: DuckDB `vw_geographic_hotspots` (Stage 7 full 86.5M-record Spark aggregation on valid ActionGeoLat/ActionGeoLong).")
