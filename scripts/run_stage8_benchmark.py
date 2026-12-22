"""CLI for Stage 8 Big Data Performance Benchmarking (safe sample defaults)."""

import argparse
from src.benchmarking.benchmark_visualizations import generate_benchmark_charts
from src.benchmarking.parquet_benchmark import run_parquet_codec_benchmark
from src.benchmarking.partition_benchmark import run_partition_benchmark
from src.benchmarking.pipeline_benchmark import build_historical_pipeline_summary
from src.benchmarking.spark_scalability import run_scalability_benchmark
from src.config.settings import CLEANED_PARQUET_DIR, STAGE8_DATA_DIR, STAGE8_REPORTS_DIR
from src.spark_engine.spark_session import SparkSessionManager


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Stage 8 BDA performance benchmarks.")
    parser.add_argument("--sample-limit", type=int, default=100_000, help="Sample size for partition/Parquet benchmarks")
    parser.add_argument("--scalability-sizes", type=int, nargs="+", default=[100_000, 250_000])
    parser.add_argument("--driver-memory", type=str, default="2g")
    args = parser.parse_args()

    STAGE8_DATA_DIR.mkdir(parents=True, exist_ok=True)
    viz_dir = STAGE8_REPORTS_DIR / "visualizations"

    pipeline_df = build_historical_pipeline_summary()
    pipeline_df.to_csv(STAGE8_DATA_DIR / "historical_pipeline_summary.csv", index=False)

    try:
        spark = SparkSessionManager.get_session(driver_memory=args.driver_memory)
        scal_df = run_scalability_benchmark(spark, str(CLEANED_PARQUET_DIR), sample_sizes=args.scalability_sizes)
        part_df = run_partition_benchmark(spark, str(CLEANED_PARQUET_DIR), sample_size=args.sample_limit)
        pq_df = run_parquet_codec_benchmark(spark, str(CLEANED_PARQUET_DIR), STAGE8_DATA_DIR / "parquet_codecs", sample_size=args.sample_limit)

        scal_df.to_csv(STAGE8_DATA_DIR / "scalability_benchmark.csv", index=False)
        part_df.to_csv(STAGE8_DATA_DIR / "partition_benchmark.csv", index=False)
        pq_df.to_csv(STAGE8_DATA_DIR / "parquet_benchmark.csv", index=False)

        generate_benchmark_charts(scal_df, part_df, pq_df, pipeline_df, viz_dir)
        print(f"Stage 8 benchmarks complete -> {STAGE8_DATA_DIR}")
    finally:
        SparkSessionManager.stop_session()


if __name__ == "__main__":
    main()
