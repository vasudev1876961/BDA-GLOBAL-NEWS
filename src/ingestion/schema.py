"""Explicit Apache Spark schema for GDELT 1.0 Reduced Event Dataset (17 columns)."""

from pyspark.sql.types import (
    DoubleType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)

CORRUPT_RECORD_COLUMN = "_corrupt_record"

EXPECTED_COLUMNS = [
    "Date",
    "Source",
    "Target",
    "CAMEOCode",
    "NumEvents",
    "NumArts",
    "QuadClass",
    "Goldstein",
    "SourceGeoType",
    "SourceGeoLat",
    "SourceGeoLong",
    "TargetGeoType",
    "TargetGeoLat",
    "TargetGeoLong",
    "ActionGeoType",
    "ActionGeoLat",
    "ActionGeoLong",
]

GDELT_RAW_SCHEMA = StructType(
    [
        StructField("Date", StringType(), nullable=True),
        StructField("Source", StringType(), nullable=True),
        StructField("Target", StringType(), nullable=True),
        StructField("CAMEOCode", StringType(), nullable=True),
        StructField("NumEvents", IntegerType(), nullable=True),
        StructField("NumArts", IntegerType(), nullable=True),
        StructField("QuadClass", IntegerType(), nullable=True),
        StructField("Goldstein", DoubleType(), nullable=True),
        StructField("SourceGeoType", IntegerType(), nullable=True),
        StructField("SourceGeoLat", DoubleType(), nullable=True),
        StructField("SourceGeoLong", DoubleType(), nullable=True),
        StructField("TargetGeoType", IntegerType(), nullable=True),
        StructField("TargetGeoLat", DoubleType(), nullable=True),
        StructField("TargetGeoLong", DoubleType(), nullable=True),
        StructField("ActionGeoType", IntegerType(), nullable=True),
        StructField("ActionGeoLat", DoubleType(), nullable=True),
        StructField("ActionGeoLong", DoubleType(), nullable=True),
    ]
)

GDELT_READER_SCHEMA = StructType(
    list(GDELT_RAW_SCHEMA.fields)
    + [StructField(CORRUPT_RECORD_COLUMN, StringType(), nullable=True)]
)
