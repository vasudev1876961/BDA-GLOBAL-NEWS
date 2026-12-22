"""Unit tests for Stage 8 benchmarking utilities, resource monitor, and pipeline summary."""

from src.benchmarking.benchmark_utils import (
    compute_compression_ratio,
    compute_retention_pct,
    compute_throughput,
)
from src.benchmarking.pipeline_benchmark import build_historical_pipeline_summary
from src.benchmarking.resource_monitor import ResourceMonitor


def test_benchmark_math_helpers():
    assert compute_throughput(1000, 2.0) == 500.0
    assert compute_throughput(1000, 0.0) == 0.0
    assert compute_retention_pct(86487552, 87297400) == 99.0723
    assert compute_compression_ratio(1000, 250) == 4.0


def test_resource_monitor():
    mon = ResourceMonitor()
    mon.start()
    snap = mon.stop()
    assert snap.elapsed_seconds >= 0.0
    assert snap.process_rss_mb > 0.0
    assert snap.system_memory_percent > 0.0


def test_historical_pipeline_summary():
    df = build_historical_pipeline_summary()
    assert len(df) == 2
    assert df.iloc[0]["duration_seconds"] == 1289.06
    assert df.iloc[1]["duration_seconds"] == 322.09
