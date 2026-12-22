"""End-to-end distributed PySpark data cleaning pipeline with staging promotion."""

import json
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict
import psutil
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from src.cleaning.actor_cleaner import clean_actors
from src.cleaning.date_cleaner import clean_dates
from src.cleaning.event_cleaner import clean_events
from src.cleaning.geo_cleaner import clean_geo
from src.config.logging_config import get_logger
from src.config.settings import (
    CLEANED_PARQUET_DIR,
    CLEANED_STAGING_DIR,
    CLEANING_METRICS_JSON,
    DEFAULT_SPARK_CONFIG,
    INGESTED_PARQUET_DIR,
)
from src.ingestion.ingestion_metrics import get_dir_size_and_count
from src.spark_engine.spark_session import SparkSessionManager

logger = get_logger(__name__)


def apply_cleaning_transformations(df: DataFrame) -> DataFrame:
    """Apply all modular cleaning transformations without dropping optional-missing rows."""
    df = clean_dates(df)
    df = clean_actors(df)
    df = clean_events(df)
    df = clean_geo(df)
    return df


def run_cleaning_pipeline(
    input_dir: Path = INGESTED_PARQUET_DIR,
    output_dir: Path = CLEANED_PARQUET_DIR,
    staging_dir: Path = CLEANED_STAGING_DIR,
    metrics_json: Path = CLEANING_METRICS_JSON,
    partition_by_year: bool = True,
    driver_memory: str = "4g",
    shuffle_partitions: int = DEFAULT_SPARK_CONFIG.shuffle_partitions,
) -> Dict[str, Any]:
    """Run distributed cleaning, write to staging, validate, and promote to output_dir."""
    t0 = time.perf_counter()
    start_dt = datetime.now(timezone.utc)

    spark = SparkSessionManager.get_session(
        driver_memory=driver_memory,
        shuffle_partitions=shuffle_partitions,
    )

    logger.info("Reading ingested Parquet from %s", input_dir)
    raw_df = spark.read.parquet(str(input_dir))
    input_count = raw_df.count()

    cleaned_df = apply_cleaning_transformations(raw_df)
    # Only drop rows with invalid required EventDate or invalid core actors
    valid_cleaned_df = cleaned_df.filter(
        F.col("is_valid_date") & F.col("is_valid_actors")
    )

    shutil.rmtree(staging_dir, ignore_errors=True)
    staging_dir.mkdir(parents=True, exist_ok=True)

    if partition_by_year:
        valid_cleaned_df.write.mode("overwrite").partitionBy("Year").parquet(str(staging_dir))
    else:
        valid_cleaned_df.write.mode("overwrite").parquet(str(staging_dir))

    # Validate staging before promoting
    staged_df = spark.read.parquet(str(staging_dir))
    output_count = staged_df.count()
    removed_count = input_count - output_count

    if output_count == 0 and input_count > 0:
        raise RuntimeError("Staging verification failed: 0 output records.")

    shutil.rmtree(output_dir, ignore_errors=True)
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(staging_dir), str(output_dir))

    duration = time.perf_counter() - t0
    pq_size, pq_files = get_dir_size_and_count(output_dir)

    metrics = {
        "input_dir": str(input_dir),
        "output_dir": str(output_dir),
        "start_time_utc": start_dt.isoformat(),
        "end_time_utc": datetime.now(timezone.utc).isoformat(),
        "duration_seconds": round(duration, 2),
        "input_records": input_count,
        "output_records": output_count,
        "removed_records": removed_count,
        "records_per_second": round(output_count / duration, 2) if duration > 0 else 0.0,
        "parquet_output_size_bytes": pq_size,
        "parquet_file_count": pq_files,
        "cpu_percent": psutil.cpu_percent(interval=0.1),
        "memory_used_percent": psutil.virtual_memory().percent,
    }
    metrics_json.parent.mkdir(parents=True, exist_ok=True)
    with open(metrics_json, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    logger.info(
        "Cleaning complete | input=%d | output=%d | removed=%d | duration=%.2fs",
        input_count,
        output_count,
        removed_count,
        duration,
    )
    return metrics
