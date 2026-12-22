"""CLI for distributed data quality profiling (supports --sample-limit)."""

import argparse
from src.cleaning.data_quality import profile_data_quality, save_data_quality_report
from src.config.settings import DATA_QUALITY_JSON, INGESTED_PARQUET_DIR
from src.spark_engine.spark_session import SparkSessionManager


def main() -> None:
    parser = argparse.ArgumentParser(description="Run distributed data quality profiling.")
    parser.add_argument("--sample-limit", type=int, default=0, help="Optional row limit (0 = full dataset)")
    parser.add_argument("--include-duplicates", action="store_true", help="Compute exact & key duplicate counts")
    parser.add_argument("--driver-memory", type=str, default="4g")
    args = parser.parse_args()

    try:
        spark = SparkSessionManager.get_session(driver_memory=args.driver_memory)
        df = spark.read.parquet(str(INGESTED_PARQUET_DIR))
        if args.sample_limit > 0:
            df = df.limit(args.sample_limit)
        profile = profile_data_quality(df, include_duplicates=args.include_duplicates)
        save_data_quality_report(profile, DATA_QUALITY_JSON)
        print(f"Data quality profile saved to {DATA_QUALITY_JSON} (records={profile['overview']['total_records']:,})")
    finally:
        SparkSessionManager.stop_session()


if __name__ == "__main__":
    main()
