"""Dark professional analytics theme and Plotly styling helpers."""

import plotly.graph_objects as go
import streamlit as st

CUSTOM_CSS = """
<style>
    .stApp { background-color: #0b1120; color: #e2e8f0; }
    .kpi-card {
        background: #111827;
        border: 1px solid #1e293b;
        border-radius: 10px;
        padding: 16px;
        text-align: left;
    }
    .kpi-label { font-size: 0.82rem; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.04em; }
    .kpi-value { font-size: 1.65rem; font-weight: 700; color: #38bdf8; margin-top: 4px; }
</style>
"""


def inject_styles() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_kpi(label: str, value: str) -> None:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div></div>',
        unsafe_allow_html=True,
    )


def style_plotly(fig: go.Figure, height: int = 380) -> go.Figure:
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111827",
        plot_bgcolor="#111827",
        font=dict(color="#e2e8f0"),
        height=height,
        margin=dict(l=20, r=20, t=45, b=20),
    )
    return fig
