"""Generate interactive Plotly HTML charts from EDA summary CSVs."""

from pathlib import Path
from typing import List
import pandas as pd
import plotly.express as px

from src.config.settings import EDA_OUTPUT_DIR, EDA_REPORTS_DIR


def generate_eda_plots(
    eda_dir: Path = EDA_OUTPUT_DIR,
    out_dir: Path = EDA_REPORTS_DIR,
) -> List[Path]:
    """Generate Plotly HTML visualizations from aggregated EDA CSVs."""
    out_dir.mkdir(parents=True, exist_ok=True)
    generated: List[Path] = []

    yearly_csv = eda_dir / "yearly_event_counts.csv"
    if yearly_csv.exists():
        df = pd.read_csv(yearly_csv)
        fig = px.line(df, x="Year", y="record_count", title="Yearly GDELT Event Volume", markers=True)
        p = out_dir / "yearly_event_volume.html"
        fig.write_html(str(p))
        generated.append(p)

        fig_g = px.line(df, x="Year", y="avg_goldstein", title="Mean Goldstein Score Over Time", markers=True)
        pg = out_dir / "goldstein_trend.html"
        fig_g.write_html(str(pg))
        generated.append(pg)

    qc_csv = eda_dir / "quadclass_distribution.csv"
    if qc_csv.exists():
        df = pd.read_csv(qc_csv)
        fig = px.bar(df, x="QuadClass", y="record_count", title="QuadClass Distribution")
        p = out_dir / "quadclass_distribution.html"
        fig.write_html(str(p))
        generated.append(p)

    cameo_csv = eda_dir / "cameo_distribution.csv"
    if cameo_csv.exists():
        df = pd.read_csv(cameo_csv).head(20)
        fig = px.bar(df, x="CAMEOCode", y="record_count", title="Top 20 CAMEO Event Codes")
        p = out_dir / "top_cameo_codes.html"
        fig.write_html(str(p))
        generated.append(p)

    src_csv = eda_dir / "top_source_actors.csv"
    if src_csv.exists():
        df = pd.read_csv(src_csv).head(20)
        fig = px.bar(df, x="Source", y="record_count", title="Top 20 Source Actors")
        p = out_dir / "top_source_actors.html"
        fig.write_html(str(p))
        generated.append(p)

    return generated
