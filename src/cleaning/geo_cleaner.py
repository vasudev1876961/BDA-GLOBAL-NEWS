"""Geographic coordinate validation for Source, Target, and Action locations."""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def _valid_pair(lat_col: str, lon_col: str):
    return (
        F.col(lat_col).isNotNull()
        & F.col(lon_col).isNotNull()
        & F.col(lat_col).between(-90.0, 90.0)
        & F.col(lon_col).between(-180.0, 180.0)
    )


def clean_geo(df: DataFrame) -> DataFrame:
    """Flag valid Source, Target, and Action coordinate pairs without dropping rows."""
    return (
        df.withColumn("has_valid_source_geo", _valid_pair("SourceGeoLat", "SourceGeoLong"))
        .withColumn("has_valid_target_geo", _valid_pair("TargetGeoLat", "TargetGeoLong"))
        .withColumn("has_valid_action_geo", _valid_pair("ActionGeoLat", "ActionGeoLong"))
    )
