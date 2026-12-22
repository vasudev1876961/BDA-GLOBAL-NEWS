"""Actor identifier cleaning (Source and Target)."""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def clean_actors(df: DataFrame) -> DataFrame:
    """Trim whitespace on Source/Target and flag missing actors without inventing names."""
    return (
        df.withColumn("Source", F.trim(F.col("Source")))
        .withColumn("Target", F.trim(F.col("Target")))
        .withColumn(
            "is_valid_actors",
            F.col("Source").isNotNull()
            & (F.length(F.col("Source")) > 0)
            & F.col("Target").isNotNull()
            & (F.length(F.col("Target")) > 0),
        )
    )
