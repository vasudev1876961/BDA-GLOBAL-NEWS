"""Unit tests for GDELT explicit Spark schema."""

from pyspark.sql.types import DoubleType, IntegerType, StringType
from src.ingestion.schema import (
    CORRUPT_RECORD_COLUMN,
    EXPECTED_COLUMNS,
    GDELT_RAW_SCHEMA,
    GDELT_READER_SCHEMA,
)


def test_expected_columns_count_and_order():
    assert len(EXPECTED_COLUMNS) == 17
    assert EXPECTED_COLUMNS[0] == "Date"
    assert EXPECTED_COLUMNS[3] == "CAMEOCode"
    assert EXPECTED_COLUMNS[-1] == "ActionGeoLong"


def test_raw_schema_types_preserve_leading_zeros():
    field_map = {f.name: f.dataType for f in GDELT_RAW_SCHEMA.fields}
    assert isinstance(field_map["Date"], StringType)
    assert isinstance(field_map["CAMEOCode"], StringType)
    assert isinstance(field_map["NumEvents"], IntegerType)
    assert isinstance(field_map["Goldstein"], DoubleType)


def test_reader_schema_includes_corrupt_column():
    names = [f.name for f in GDELT_READER_SCHEMA.fields]
    assert names[-1] == CORRUPT_RECORD_COLUMN
    assert len(names) == 18
