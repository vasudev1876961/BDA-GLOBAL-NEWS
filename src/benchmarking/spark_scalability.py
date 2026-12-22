"""Controlled Spark scalability benchmarking across sample sizes."""

from typing import List
import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from src.benchmarking.benchmark_utils import compute_throughput
from src.benchmarking.resource_monitor import ResourceMonitor


def run_scalability_benchmark(
    spark: SparkSession,
    parquet_dir: str,
    sample_sizes: List[int] = (100_000, 500_000),
) -> pd.DataFrame:
    """Measure Spark groupBy(CAMEOCode) and count() across controlled sample sizes."""
    base_df = spark.read.parquet(parquet_dir)
    rows = []
    for n in sample_sizes:
        sub = base_df.limit(n)
        mon = ResourceMonitor()
        mon.start()
        out_count = sub.groupBy("CAMEOCode").agg(F.count("*").alias("cnt")).count()
        snap = mon.stop()
        rows.append({
            "sample_size": n,
            "output_groups": out_count,
            "duration_seconds": snap.elapsed_seconds,
            "throughput_rec_per_sec": compute_throughput(n, snap.elapsed_seconds),
            "process_rss_mb": snap.process_rss_mb,
            "system_cpu_percent": snap.system_cpu_percent,
        })
    return pd.DataFrame(rows)
