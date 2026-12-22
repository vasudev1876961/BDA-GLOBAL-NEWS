"""End-to-end distributed PySpark TSV-to-Parquet ingestion pipeline."""

from datetime import datetime, timezone
from pathlib import Path
import time
from pyspark.sql import functions as F

from src.config.logging_config import get_logger
from src.config.settings import (
    DEFAULT_SPARK_CONFIG,
    INGESTED_PARQUET_DIR,
    INGESTION_METRICS_JSON,
    INGESTION_METRICS_MD,
    ORIGINAL_DATA_FILE,
    QUARANTINE_DATA_DIR,
)
from src.ingestion.ingestion_metrics import (
    IngestionMetrics,
    capture_system_stats,
    get_dir_size_and_count,
    save_metrics_reports,
)
from src.ingestion.tsv_reader import read_gdelt_tsv
from src.ingestion.validation import classify_records, compute_missing_counts
from src.spark_engine.spark_session import SparkSessionManager

logger = get_logger(__name__)

MIN_REQUIRED_FREE_BYTES = 5 * 1024 * 1024 * 1024  # 5 GiB safety threshold


def run_ingestion_pipeline(
    input_path: Path = ORIGINAL_DATA_FILE,
    output_dir: Path = INGESTED_PARQUET_DIR,
    quarantine_dir: Path = QUARANTINE_DATA_DIR,
    metrics_json: Path = INGESTION_METRICS_JSON,
    metrics_md: Path = INGESTION_METRICS_MD,
    expected_records: int = 87_298_046,
    partition_by_year: bool = True,
    driver_memory: str = DEFAULT_SPARK_CONFIG.driver_memory,
    shuffle_partitions: int = DEFAULT_SPARK_CONFIG.shuffle_partitions,
    check_disk_space: bool = True,
) -> IngestionMetrics:
    """Execute the distributed TSV ingestion pipeline and return metrics."""
    disk_before, _, _ = capture_system_stats()
    if check_disk_space and disk_before < MIN_REQUIRED_FREE_BYTES:
        raise RuntimeError(
            f"Insufficient disk space: {disk_before:,} bytes free, need >= {MIN_REQUIRED_FREE_BYTES:,}."
        )

    start_dt = datetime.now(timezone.utc)
    t0 = time.perf_counter()

    spark = SparkSessionManager.get_session(
        driver_memory=driver_memory,
        shuffle_partitions=shuffle_partitions,
    )

    raw_df = read_gdelt_tsv(spark, input_path)
    valid_df, short_df, malformed_df = classify_records(raw_df)

    valid_count = valid_df.count()
    short_count = short_df.count()
    malformed_count = malformed_df.count()
    ingested_df = valid_df.unionByName(short_df)
    actual_ingested = valid_count + short_count

    logger.info(
        "Classified records | valid=%d | short_padded=%d | malformed=%d",
        valid_count,
        short_count,
        malformed_count,
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    writer = ingested_df
    if partition_by_year:
        writer = writer.withColumn("Year", F.substring(F.col("Date"), 1, 4))
        writer.write.mode("overwrite").partitionBy("Year").parquet(str(output_dir))
    else:
        writer.write.mode("overwrite").parquet(str(output_dir))

    if malformed_count > 0:
        quarantine_dir.mkdir(parents=True, exist_ok=True)
        malformed_df.write.mode("overwrite").parquet(str(quarantine_dir))
        logger.warning("Quarantined %d malformed records to %s", malformed_count, quarantine_dir)

    missing_counts = compute_missing_counts(ingested_df)
    duration = time.perf_counter() - t0
    end_dt = datetime.now(timezone.utc)

    pq_size, pq_files = get_dir_size_and_count(output_dir)
    disk_after, cpu_pct, mem_pct = capture_system_stats()
    rps = actual_ingested / duration if duration > 0 else 0.0

    metrics = IngestionMetrics(
        source_file=str(input_path),
        source_file_size_bytes=input_path.stat().st_size,
        expected_source_records=expected_records,
        actual_ingested_records=actual_ingested,
        valid_records=valid_count,
        short_padded_records=short_count,
        malformed_records=malformed_count,
        start_time_utc=start_dt.isoformat(),
        end_time_utc=end_dt.isoformat(),
        duration_seconds=round(duration, 2),
        records_per_second=round(rps, 2),
        parquet_output_dir=str(output_dir),
        parquet_output_size_bytes=pq_size,
        parquet_file_count=pq_files,
        disk_free_before_bytes=disk_before,
        disk_free_after_bytes=disk_after,
        cpu_percent=cpu_pct,
        memory_used_percent=mem_pct,
        spark_config={
            "master": DEFAULT_SPARK_CONFIG.master,
            "driver_memory": driver_memory,
            "shuffle_partitions": shuffle_partitions,
            "compression": DEFAULT_SPARK_CONFIG.parquet_compression,
        },
        missing_field_counts=missing_counts,
    )
    save_metrics_reports(metrics, metrics_json, metrics_md)
    logger.info("Ingestion complete in %.2fs (%.1f rec/s)", duration, rps)
    return metrics
