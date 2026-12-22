"""Geospatial event hotspot detection using Spark grid aggregation on ActionGeo."""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def compute_geographic_hotspots(df: DataFrame, grid_precision: int = 0, top_n: int = 500) -> DataFrame:
    """Aggregate valid ActionGeoLat/ActionGeoLong into spatial grid hotspots in Spark."""
    valid = df.filter(
        F.col("ActionGeoLat").isNotNull()
        & F.col("ActionGeoLong").isNotNull()
        & F.col("ActionGeoLat").between(-90.0, 90.0)
        & F.col("ActionGeoLong").between(-180.0, 180.0)
    )
    return (
        valid.withColumn("lat_grid", F.round(F.col("ActionGeoLat"), grid_precision))
        .withColumn("lon_grid", F.round(F.col("ActionGeoLong"), grid_precision))
        .groupBy("lat_grid", "lon_grid")
        .agg(
            F.count("*").alias("record_count"),
            F.sum("NumEvents").alias("total_events"),
            F.avg("Goldstein").alias("avg_goldstein"),
        )
        .orderBy(F.desc("record_count"))
        .limit(top_n)
    )
