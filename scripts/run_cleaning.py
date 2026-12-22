"""CLI for full distributed data cleaning."""

import argparse
from src.cleaning.cleaning_pipeline import run_cleaning_pipeline
from src.spark_engine.spark_session import SparkSessionManager


def main() -> None:
    parser = argparse.ArgumentParser(description="Run distributed GDELT data cleaning.")
    parser.add_argument("--driver-memory", type=str, default="4g")
    parser.add_argument("--shuffle-partitions", type=int, default=16)
    args = parser.parse_args()

    try:
        metrics = run_cleaning_pipeline(
            driver_memory=args.driver_memory,
            shuffle_partitions=args.shuffle_partitions,
        )
        print(
            f"Cleaning complete: {metrics['output_records']:,} output, "
            f"{metrics['removed_records']:,} removed in {metrics['duration_seconds']:.2f}s"
        )
    finally:
        SparkSessionManager.stop_session()


if __name__ == "__main__":
    main()
