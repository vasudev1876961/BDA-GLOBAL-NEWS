"""Plotly HTML visualizations for Stage 8 BDA benchmarks."""

from pathlib import Path
import pandas as pd
import plotly.express as px


def generate_benchmark_charts(
    scalability_df: pd.DataFrame,
    partition_df: pd.DataFrame,
    parquet_df: pd.DataFrame,
    pipeline_df: pd.DataFrame,
    out_dir: Path,
) -> None:
    """Save interactive Plotly HTML charts for all measured benchmarks."""
    out_dir.mkdir(parents=True, exist_ok=True)
    if not scalability_df.empty:
        px.line(scalability_df, x="sample_size", y="duration_seconds", markers=True, title="Spark Execution Time by Sample Size (s)").write_html(str(out_dir / "scalability_time.html"))
        px.line(scalability_df, x="sample_size", y="throughput_rec_per_sec", markers=True, title="Spark Throughput by Sample Size (rec/s)").write_html(str(out_dir / "scalability_throughput.html"))
    if not partition_df.empty:
        px.bar(partition_df, x="shuffle_partitions", y="duration_seconds", title="Execution Time by Shuffle Partitions (s)").write_html(str(out_dir / "partition_comparison.html"))
    if not parquet_df.empty:
        px.bar(parquet_df, x="codec", y="size_mb", title="Parquet Sample Size by Compression Codec (MB)").write_html(str(out_dir / "parquet_compression.html"))
    if not pipeline_df.empty:
        px.bar(pipeline_df, x="stage", y="duration_seconds", title="Historical Full-Dataset Stage Runtime (s)").write_html(str(out_dir / "pipeline_runtime.html"))
