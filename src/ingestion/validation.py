"""Validation and malformed-row classification for GDELT TSV ingestion."""

from typing import Dict, Tuple
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from src.ingestion.schema import CORRUPT_RECORD_COLUMN, EXPECTED_COLUMNS

CORE_NON_NULL_COLUMNS = [
    "Date",
    "Source",
    "Target",
    "CAMEOCode",
    "NumEvents",
    "NumArts",
    "QuadClass",
    "Goldstein",
]


def classify_records(df: DataFrame) -> Tuple[DataFrame, DataFrame, DataFrame]:
    """Split ingested DataFrame into (valid_df, short_padded_df, malformed_df).

    - valid_df: `_corrupt_record` is NULL and all core fields are non-null
      with valid 8-digit Date.
    - short_padded_df: `_corrupt_record` is NOT NULL, raw tab-split length < 17
      (missing trailing geo fields), and all core fields parsed cleanly.
    - malformed_df: everything else (too many fields, invalid numeric core
      fields, or invalid Date format).
    """
    core_ok = F.lit(True)
    for col_name in CORE_NON_NULL_COLUMNS:
        core_ok = core_ok & F.col(col_name).isNotNull()

    date_ok = F.col("Date").rlike(r"^\d{8}$")
    is_corrupt = F.col(CORRUPT_RECORD_COLUMN).isNotNull()
    field_count = F.size(F.split(F.col(CORRUPT_RECORD_COLUMN), "\t"))

    valid_cond = (~is_corrupt) & core_ok & date_ok
    short_cond = is_corrupt & (field_count < len(EXPECTED_COLUMNS)) & core_ok & date_ok

    valid_df = df.filter(valid_cond).drop(CORRUPT_RECORD_COLUMN)
    short_padded_df = df.filter(short_cond).drop(CORRUPT_RECORD_COLUMN)

    malformed_df = (
        df.filter(~(valid_cond | short_cond))
        .withColumn(
            "malformed_reason",
            F.when(is_corrupt & (field_count > len(EXPECTED_COLUMNS)), "too_many_fields")
            .when(~date_ok, "invalid_date")
            .when(~core_ok, "missing_or_invalid_core_field")
            .otherwise("parse_error"),
        )
    )
    return valid_df, short_padded_df, malformed_df


def compute_missing_counts(df: DataFrame) -> Dict[str, int]:
    """Compute distributed null counts for all 17 expected columns."""
    agg_exprs = [
        F.sum(F.when(F.col(c).isNull(), 1).otherwise(0)).alias(c)
        for c in EXPECTED_COLUMNS
    ]
    row = df.agg(*agg_exprs).collect()[0]
    return {c: int(row[c] or 0) for c in EXPECTED_COLUMNS}
