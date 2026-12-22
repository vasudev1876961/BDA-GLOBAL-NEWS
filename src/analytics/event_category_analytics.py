"""Hierarchical CAMEO event-category analytics."""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def compute_cameo_hierarchy_counts(df: DataFrame) -> DataFrame:
    """Aggregate event counts and avg Goldstein by CAMEO root code and QuadClass."""
    return (
        df.groupBy("cameo_root_code", "cameo_root_label", "quadclass_label")
        .agg(
            F.count("*").alias("record_count"),
            F.sum("NumEvents").alias("total_events"),
            F.avg("Goldstein").alias("avg_goldstein"),
        )
        .orderBy(F.desc("record_count"))
    )
