"""Ingestion metrics collection and JSON/Markdown reporting."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict
import psutil


@dataclass
class IngestionMetrics:
    """Structured metrics for an ingestion run."""

    source_file: str
    source_file_size_bytes: int
    expected_source_records: int
    actual_ingested_records: int
    valid_records: int
    short_padded_records: int
    malformed_records: int
    start_time_utc: str
    end_time_utc: str
    duration_seconds: float
    records_per_second: float
    parquet_output_dir: str
    parquet_output_size_bytes: int
    parquet_file_count: int
    disk_free_before_bytes: int
    disk_free_after_bytes: int
    cpu_percent: float
    memory_used_percent: float
    spark_config: Dict[str, Any]
    missing_field_counts: Dict[str, int]


def get_dir_size_and_count(path: Path) -> tuple[int, int]:
    """Return (total_bytes, file_count) for Parquet files in a directory."""
    if not path.exists():
        return 0, 0
    files = [p for p in path.rglob("*.parquet") if p.is_file()]
    total_bytes = sum(p.stat().st_size for p in files)
    return total_bytes, len(files)


def capture_system_stats() -> tuple[int, float, float]:
    """Return (disk_free_bytes, cpu_percent, memory_used_percent)."""
    disk_free = psutil.disk_usage(".").free
    cpu = psutil.cpu_percent(interval=0.1)
    mem = psutil.virtual_memory().percent
    return disk_free, cpu, mem


def save_metrics_reports(
    metrics: IngestionMetrics, json_path: Path, md_path: Path
) -> None:
    """Write ingestion metrics to JSON and Markdown files."""
    json_path.parent.mkdir(parents=True, exist_ok=True)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(asdict(metrics), f, indent=2)

    md_lines = [
        "# Ingestion Metrics Report",
        "",
        f"- **Source File**: `{metrics.source_file}` ({metrics.source_file_size_bytes:,} bytes)",
        f"- **Expected Records**: {metrics.expected_source_records:,}",
        f"- **Actual Ingested Records**: {metrics.actual_ingested_records:,}",
        f"- **Valid 17-Col Records**: {metrics.valid_records:,}",
        f"- **Short-Row Padded Records**: {metrics.short_padded_records:,}",
        f"- **Malformed (Quarantined) Records**: {metrics.malformed_records:,}",
        f"- **Duration**: {metrics.duration_seconds:.2f} s ({metrics.records_per_second:,.1f} records/s)",
        f"- **Parquet Output**: `{metrics.parquet_output_dir}` ({metrics.parquet_output_size_bytes:,} bytes, {metrics.parquet_file_count} files)",
        f"- **Disk Free Before / After**: {metrics.disk_free_before_bytes:,} / {metrics.disk_free_after_bytes:,} bytes",
        f"- **CPU / Memory**: {metrics.cpu_percent:.1f}% CPU | {metrics.memory_used_percent:.1f}% RAM",
    ]
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")
