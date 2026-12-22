"""Unit tests for distributed data quality profiling."""

import pytest
from src.cleaning.data_quality import profile_data_quality
from src.ingestion.schema import GDELT_RAW_SCHEMA
from src.spark_engine.spark_session import SparkSessionManager


@pytest.fixture(scope="module")
def spark():
    session = SparkSessionManager.get_session()
    yield session
    SparkSessionManager.stop_session()


def test_profile_data_quality_with_duplicates(spark):
    rows = [
        ("19790101", "USA", "GBR", "043", 2, 10, 1, 2.8, 1, 38.9, -77.0, 1, 51.5, -0.1, 1, 51.5, -0.1),
        ("19790101", "USA", "GBR", "043", 2, 10, 1, 2.8, 1, 38.9, -77.0, 1, 51.5, -0.1, 1, 51.5, -0.1),
        ("19790102", "RUS", "USA", "100", 1, 5, 3, -5.0, None, None, None, None, None, None, None, None, None),
    ]
    df = spark.createDataFrame(rows, schema=GDELT_RAW_SCHEMA)
    prof = profile_data_quality(df, include_duplicates=True)

    assert prof["overview"]["total_records"] == 3
    assert prof["overview"]["distinct_sources"] == 2
    assert prof["missing_values"]["ActionGeoLat"]["null_count"] == 1
    assert prof["duplicates"]["exact_duplicate_rows"] == 1
    assert prof["numeric_profile"]["Goldstein"]["min"] == -5.0
