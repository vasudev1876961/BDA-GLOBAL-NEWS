"""Parquet compression codec benchmarking (snappy, gzip) on a controlled sample."""

import shutil
from pathlib import Path
from typing import List
import pandas as pd
from pyspark.sql import SparkSession

from src.benchmarking.benchmark_utils import compute_throughput, get_dir_bytes
from src.benchmarking.resource_monitor import ResourceMonitor


def run_parquet_codec_benchmark(
    spark: SparkSession,
    parquet_dir: str,
    out_base: Path,
    sample_size: int = 100_000,
    codecs: List[str] = ("snappy", "gzip"),
) -> pd.DataFrame:
    """Measure write time, read time, and output size for Parquet compression codecs."""
    sample_df = spark.read.parquet(parquet_dir).limit(sample_size).cache()
    sample_df.count()
    rows = []
    try:
        for codec in codecs:
            target = out_base / f"sample_{codec}.parquet"
            shutil.rmtree(target, ignore_errors=True)

            w_mon = ResourceMonitor()
            w_mon.start()
            sample_df.write.mode("overwrite").option("compression", codec).parquet(str(target))
            w_snap = w_mon.stop()

            r_mon = ResourceMonitor()
            r_mon.start()
            cnt = spark.read.parquet(str(target)).count()
            r_snap = r_mon.stop()

            size_bytes = get_dir_bytes(target)
            rows.append({
                "codec": codec,
                "sample_size": cnt,
                "write_seconds": w_snap.elapsed_seconds,
                "read_seconds": r_snap.elapsed_seconds,
                "write_throughput_rec_s": compute_throughput(cnt, w_snap.elapsed_seconds),
                "read_throughput_rec_s": compute_throughput(cnt, r_snap.elapsed_seconds),
                "size_mb": round(size_bytes / (1024 * 1024), 3),
            })
    finally:
        sample_df.unpersist()
    return pd.DataFrame(rows)
