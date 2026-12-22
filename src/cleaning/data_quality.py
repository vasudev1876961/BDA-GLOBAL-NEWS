"""Distributed data quality profiling engine using PySpark aggregations."""

import json
from pathlib import Path
from typing import Any, Dict
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from src.ingestion.schema import EXPECTED_COLUMNS

NUMERIC_COLUMNS = [
    "NumEvents",
    "NumArts",
    "QuadClass",
    "Goldstein",
    "SourceGeoLat",
    "SourceGeoLong",
    "TargetGeoLat",
    "TargetGeoLong",
    "ActionGeoLat",
    "ActionGeoLong",
]


def profile_data_quality(
    df: DataFrame,
    include_duplicates: bool = False,
) -> Dict[str, Any]:
    """Compute distributed overview, missing-value, and numeric summary metrics."""
    overview_row = df.agg(
        F.count("*").alias("total_records"),
        F.min("Date").alias("min_date"),
        F.max("Date").alias("max_date"),
        F.countDistinct("Source").alias("distinct_sources"),
        F.countDistinct("Target").alias("distinct_targets"),
        F.countDistinct("CAMEOCode").alias("distinct_cameo_codes"),
        F.countDistinct("QuadClass").alias("distinct_quadclasses"),
    ).collect()[0]

    total = int(overview_row["total_records"])

    # Missing-value counts across all 17 columns
    missing_exprs = [
        F.sum(F.when(F.col(c).isNull(), 1).otherwise(0)).alias(c)
        for c in EXPECTED_COLUMNS
        if c in df.columns
    ]
    missing_row = df.agg(*missing_exprs).collect()[0]
    missing_summary = {}
    for c in EXPECTED_COLUMNS:
        if c in df.columns:
            cnt = int(missing_row[c] or 0)
            missing_summary[c] = {
                "null_count": cnt,
                "null_percent": round((cnt / total * 100.0) if total > 0 else 0.0, 4),
            }

    # Numeric profiling (min, max, mean, stddev, approx median)
    numeric_summary: Dict[str, Dict[str, Any]] = {}
    num_exprs = []
    present_num = [c for c in NUMERIC_COLUMNS if c in df.columns]
    for c in present_num:
        num_exprs.extend(
            [
                F.min(c).alias(f"{c}__min"),
                F.max(c).alias(f"{c}__max"),
                F.mean(c).alias(f"{c}__mean"),
                F.stddev(c).alias(f"{c}__stddev"),
                F.expr(f"percentile_approx({c}, 0.5)").alias(f"{c}__median"),
            ]
        )
    if num_exprs:
        num_row = df.agg(*num_exprs).collect()[0]
        for c in present_num:
            numeric_summary[c] = {
                "min": float(num_row[f"{c}__min"]) if num_row[f"{c}__min"] is not None else None,
                "max": float(num_row[f"{c}__max"]) if num_row[f"{c}__max"] is not None else None,
                "mean": round(float(num_row[f"{c}__mean"]), 4) if num_row[f"{c}__mean"] is not None else None,
                "stddev": round(float(num_row[f"{c}__stddev"]), 4) if num_row[f"{c}__stddev"] is not None else None,
                "approx_median": float(num_row[f"{c}__median"]) if num_row[f"{c}__median"] is not None else None,
            }

    result: Dict[str, Any] = {
        "overview": {
            "total_records": total,
            "num_columns": len(df.columns),
            "min_date": overview_row["min_date"],
            "max_date": overview_row["max_date"],
            "distinct_sources": int(overview_row["distinct_sources"]),
            "distinct_targets": int(overview_row["distinct_targets"]),
            "distinct_cameo_codes": int(overview_row["distinct_cameo_codes"]),
            "distinct_quadclasses": int(overview_row["distinct_quadclasses"]),
        },
        "missing_values": missing_summary,
        "numeric_profile": numeric_summary,
    }

    if include_duplicates:
        distinct_exact = df.dropDuplicates().count()
        distinct_key = df.select("Date", "Source", "Target", "CAMEOCode").dropDuplicates().count()
        result["duplicates"] = {
            "exact_duplicate_rows": total - distinct_exact,
            "repeated_date_actor_cameo_rows": total - distinct_key,
        }

    return result


def save_data_quality_report(profile: Dict[str, Any], json_path: Path) -> None:
    """Save data quality profile to JSON."""
    json_path.parent.mkdir(parents=True, exist_ok=True)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(profile, f, indent=2)
