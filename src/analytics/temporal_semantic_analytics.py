"""Temporal semantic analytics for CAMEO root-code evolution."""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def compute_temporal_cameo_trends(df: DataFrame) -> DataFrame:
    """Aggregate CAMEO root-code volume and avg Goldstein by Year."""
    return (
        df.groupBy("Year", "cameo_root_code", "cameo_root_label")
        .agg(
            F.count("*").alias("record_count"),
            F.sum("NumEvents").alias("total_events"),
            F.avg("Goldstein").alias("avg_goldstein"),
        )
        .orderBy("Year", F.desc("record_count"))
    )
