"""Spark shuffle partition benchmarking."""

from typing import List
import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from src.benchmarking.benchmark_utils import compute_throughput
from src.benchmarking.resource_monitor import ResourceMonitor


def run_partition_benchmark(
    spark: SparkSession,
    parquet_dir: str,
    sample_size: int = 100_000,
    partition_counts: List[int] = (4, 8, 16, 32),
) -> pd.DataFrame:
    """Compare execution time across Spark shuffle partition counts on a fixed sample."""
    base_df = spark.read.parquet(parquet_dir).limit(sample_size)
    rows = []
    orig_parts = spark.conf.get("spark.sql.shuffle.partitions")
    try:
        for p in partition_counts:
            spark.conf.set("spark.sql.shuffle.partitions", str(p))
            mon = ResourceMonitor()
            mon.start()
            out_cnt = base_df.groupBy("Source", "CAMEOCode").agg(F.count("*").alias("cnt")).count()
            snap = mon.stop()
            rows.append({
                "shuffle_partitions": p,
                "sample_size": sample_size,
                "output_groups": out_cnt,
                "duration_seconds": snap.elapsed_seconds,
                "throughput_rec_per_sec": compute_throughput(sample_size, snap.elapsed_seconds),
                "process_rss_mb": snap.process_rss_mb,
            })
    finally:
        spark.conf.set("spark.sql.shuffle.partitions", orig_parts)
    return pd.DataFrame(rows)
