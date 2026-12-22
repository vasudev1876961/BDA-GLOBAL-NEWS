"""Page 4: Actor Network Intelligence."""

import plotly.express as px
import streamlit as st
from src.dashboard.query_service import get_actor_interactions, get_actor_leaderboard
from src.dashboard.styles import style_plotly


def render() -> None:
    st.title("Actor Network Intelligence")
    st.caption("Top actors by weighted degree and bounded Source → Target interaction pairs.")

    actors = get_actor_leaderboard(30)
    if actors.empty:
        st.warning("No actor leaderboard data available.")
        return

    selected_actor = st.selectbox("Inspect Actor Relationships", options=["All"] + actors["actor"].tolist())
    edges = get_actor_interactions(None if selected_actor == "All" else selected_actor, limit=50)

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(actors.head(20), x="total_weight", y="actor", orientation="h", title="Top 20 Actors (Bounded Top-500 Edge Network)")
        st.plotly_chart(style_plotly(fig), use_container_width=True)
    with c2:
        if not edges.empty:
            edges["pair"] = edges["Source"] + " → " + edges["Target"]
            fig2 = px.bar(edges.head(15), x="interaction_count", y="pair", orientation="h", title="Top Source → Target Interactions")
            st.plotly_chart(style_plotly(fig2), use_container_width=True)

    st.dataframe(edges, use_container_width=True)
    with st.expander("Data Provenance"):
        st.caption("Source: DuckDB `vw_actor_leaderboard` & `actor_interactions` (Top 500 edges from Stage 5).")
