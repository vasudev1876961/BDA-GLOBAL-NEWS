"""Date validation and temporal feature derivation."""

from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def clean_dates(df: DataFrame) -> DataFrame:
    """Validate YYYYMMDD Date, derive EventDate, Year, Month, Quarter, DayOfWeek."""
    parsed_date = F.try_to_date(F.col("Date"), "yyyyMMdd")
    return (
        df.withColumn("EventDate", parsed_date)
        .withColumn("is_valid_date", parsed_date.isNotNull())
        .withColumn("Year", F.year(F.col("EventDate")))
        .withColumn("Month", F.month(F.col("EventDate")))
        .withColumn("Quarter", F.quarter(F.col("EventDate")))
        .withColumn("DayOfWeek", F.dayofweek(F.col("EventDate")))
    )
