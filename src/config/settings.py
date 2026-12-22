"""Centralized project configuration using pathlib and relative paths."""

from pathlib import Path
from dataclasses import dataclass


PROJECT_ROOT: Path = Path(__file__).resolve().parents[2]

# Data directories (original GDELT file stays in PROJECT_ROOT untouched)
ORIGINAL_DATA_FILE: Path = PROJECT_ROOT / "GDELT.MASTERREDUCEDV2.TXT"
DATA_DIR: Path = PROJECT_ROOT / "data"
ORIGINAL_DATA_DIR: Path = DATA_DIR / "original"
INTERMEDIATE_DATA_DIR: Path = DATA_DIR / "intermediate"
PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"
QUARANTINE_DATA_DIR: Path = DATA_DIR / "quarantine"
EXTERNAL_DATA_DIR: Path = DATA_DIR / "external"
TEMP_DATA_DIR: Path = DATA_DIR / "temp"

# Ingestion output paths
INGESTED_PARQUET_DIR: Path = INTERMEDIATE_DATA_DIR / "gdelt_ingested.parquet"
INGESTION_METRICS_JSON: Path = PROJECT_ROOT / "reports" / "ingestion_metrics.json"
INGESTION_METRICS_MD: Path = PROJECT_ROOT / "reports" / "ingestion_metrics.md"

# Cleaning & EDA output paths
CLEANED_PARQUET_DIR: Path = PROCESSED_DATA_DIR / "gdelt_cleaned.parquet"
CLEANED_STAGING_DIR: Path = TEMP_DATA_DIR / "gdelt_cleaned_staging.parquet"
CLEANING_METRICS_JSON: Path = PROJECT_ROOT / "reports" / "cleaning_metrics.json"
DATA_QUALITY_JSON: Path = PROJECT_ROOT / "reports" / "data_quality_summary.json"
EDA_OUTPUT_DIR: Path = PROCESSED_DATA_DIR / "eda"
EDA_REPORTS_DIR: Path = PROJECT_ROOT / "reports" / "eda"

# Stage 5 output paths
STAGE5_OUTPUT_DIR: Path = PROCESSED_DATA_DIR / "stage5"
STAGE5_REPORTS_DIR: Path = PROJECT_ROOT / "reports" / "stage5"

# Stage 6 output paths
STAGE6_OUTPUT_DIR: Path = PROCESSED_DATA_DIR / "stage6"
STAGE6_REPORTS_DIR: Path = PROJECT_ROOT / "reports" / "stage6"

# Stage 7 output paths
STAGE7_OUTPUT_DIR: Path = PROCESSED_DATA_DIR / "stage7"
STAGE7_REPORTS_DIR: Path = PROJECT_ROOT / "reports" / "stage7"

# Stage 8 benchmarking paths
STAGE8_DATA_DIR: Path = DATA_DIR / "benchmark" / "stage8"
STAGE8_REPORTS_DIR: Path = PROJECT_ROOT / "reports" / "stage8"

# Stage 9 storage paths
STAGE9_STORAGE_DIR: Path = DATA_DIR / "storage" / "stage9"
STAGE9_REPORTS_DIR: Path = PROJECT_ROOT / "reports" / "stage9"

# Output directories
REPORTS_DIR: Path = PROJECT_ROOT / "reports"
LOGS_DIR: Path = PROJECT_ROOT / "logs"


@dataclass(frozen=True)
class SparkConfig:
    """Resource-aware Apache Spark local configuration."""

    app_name: str = "GlobalNewsIntelligence"
    master: str = "local[4]"
    driver_memory: str = "2g"
    shuffle_partitions: int = 16
    adaptive_enabled: bool = True
    parquet_compression: str = "snappy"
    log_level: str = "WARN"
    ui_enabled: bool = True


DEFAULT_SPARK_CONFIG = SparkConfig()
