"""CLI entry point for full GDELT 1.0 Reduced Event Dataset ingestion."""

import argparse
from pathlib import Path

from src.config.settings import DEFAULT_SPARK_CONFIG, ORIGINAL_DATA_FILE
from src.ingestion.ingestion_pipeline import run_ingestion_pipeline
from src.spark_engine.spark_session import SparkSessionManager


def main() -> None:
    parser = argparse.ArgumentParser(description="Run full GDELT TSV-to-Parquet ingestion.")
    parser.add_argument("--input", type=Path, default=ORIGINAL_DATA_FILE, help="Input TSV path")
    parser.add_argument("--driver-memory", type=str, default="4g", help="Spark driver memory")
    parser.add_argument(
        "--shuffle-partitions",
        type=int,
        default=DEFAULT_SPARK_CONFIG.shuffle_partitions,
        help="Spark shuffle partitions",
    )
    parser.add_argument("--no-partition", action="store_true", help="Disable Year partitioning")
    args = parser.parse_args()

    try:
        metrics = run_ingestion_pipeline(
            input_path=args.input,
            partition_by_year=not args.no_partition,
            driver_memory=args.driver_memory,
            shuffle_partitions=args.shuffle_partitions,
        )
        print(
            f"Ingestion finished: {metrics.actual_ingested_records:,} valid/padded, "
            f"{metrics.malformed_records:,} quarantined in {metrics.duration_seconds:.2f}s"
        )
    finally:
        SparkSessionManager.stop_session()


if __name__ == "__main__":
    main()
