"""Event code, count, QuadClass, and Goldstein validation."""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def clean_events(df: DataFrame) -> DataFrame:
    """Validate CAMEOCode, NumEvents, NumArts, QuadClass (1-4), and Goldstein (-10..10)."""
    return (
        df.withColumn("CAMEOCode", F.trim(F.col("CAMEOCode")))
        .withColumn("is_valid_cameo", F.col("CAMEOCode").rlike(r"^\d{2,4}$"))
        .withColumn(
            "is_valid_counts",
            (F.col("NumEvents") > 0) & (F.col("NumArts") > 0),
        )
        .withColumn("is_valid_quadclass", F.col("QuadClass").between(1, 4))
        .withColumn("is_valid_goldstein", F.col("Goldstein").between(-10.0, 10.0))
    )
