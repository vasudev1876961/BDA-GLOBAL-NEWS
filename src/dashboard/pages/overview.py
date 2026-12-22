"""Page 1: Executive Overview."""

import plotly.express as px
import streamlit as st
from src.dashboard.query_service import (
    get_actor_leaderboard,
    get_anomalies,
    get_event_categories,
    get_geographic_hotspots,
    get_metadata_summary,
    get_yearly_trends,
)
from src.dashboard.styles import render_kpi, style_plotly


@st.cache_data(ttl=300)
def _load_overview_data():
    return {
        "yearly": get_yearly_trends(),
        "cats": get_event_categories(),
        "actors": get_actor_leaderboard(10),
        "geo": get_geographic_hotspots(200),
        "anom": get_anomalies(100),
        "meta": get_metadata_summary(),
    }


def render() -> None:
    st.title("Executive Overview")
    st.caption("Global News Intelligence & Event Discovery Platform (GDELT 1.0 Reduced Event Dataset, 1979–2013)")

    data = _load_overview_data()
    yearly, cats, actors, geo, anom, meta = (
        data["yearly"], data["cats"], data["actors"], data["geo"], data["anom"], data["meta"]
    )

    total_records = int(yearly["record_count"].sum()) if not yearly.empty else 0
    years_cov = f"{int(yearly['Year'].min())}–{int(yearly['Year'].max())}" if not yearly.empty else "N/A"
    n_cats = int(cats["cameo_root_code"].nunique()) if not cats.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi("Total Cleaned Records", f"{total_records:,}")
    with c2:
        render_kpi("Years Covered", years_cov)
    with c3:
        render_kpi("CAMEO Root Categories", str(n_cats))
    with c4:
        render_kpi("Detected Anomalies", str(len(anom)))

    st.markdown("### Pipeline Architecture")
    st.info("GDELT TSV (6.13 GB) → PySpark Ingestion → Cleaning & EDA (86.5M) → CAMEO & Actor Analytics → Topic Modelling → Event Discovery → DuckDB/SQLite → Streamlit")

    col_a, col_b = st.columns(2)
    with col_a:
        if not yearly.empty:
            fig = px.line(yearly, x="Year", y="record_count", markers=True, title="Global Event Activity Over Time")
            st.plotly_chart(style_plotly(fig), use_container_width=True)
    with col_b:
        if not cats.empty:
            top_c = cats.groupby("cameo_root_label", as_index=False)["record_count"].sum().nlargest(10, "record_count")
            fig = px.bar(top_c, x="record_count", y="cameo_root_label", orientation="h", title="Top 10 CAMEO Event Categories")
            st.plotly_chart(style_plotly(fig), use_container_width=True)

    with st.expander("Storage & Metadata Status (SQLite)"):
        st.write(f"Registered Datasets: **{len(meta['datasets'])}**")
        if meta["runs"].empty or meta["lineage"].empty:
            st.warning("`pipeline_runs` and `data_lineage` metadata tables are currently empty (0 rows).")
        st.caption("Source: DuckDB `vw_yearly_trends`, `vw_event_categories`, `vw_actor_leaderboard`, `vw_geographic_hotspots`, `vw_anomaly_overview` (Full-dataset aggregates).")
