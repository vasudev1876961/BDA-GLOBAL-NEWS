"""Unit tests for event_cleaner."""

import pytest
from src.cleaning.event_cleaner import clean_events
from src.spark_engine.spark_session import SparkSessionManager


@pytest.fixture(scope="module")
def spark():
    session = SparkSessionManager.get_session()
    yield session
    SparkSessionManager.stop_session()


def test_clean_events_preserves_leading_zeros_and_flags_anomalies(spark):
    df = spark.createDataFrame(
        [
            ("043", 2, 10, 1, 2.8),
            ("100", 0, 5, 9, -15.0),
        ],
        ["CAMEOCode", "NumEvents", "NumArts", "QuadClass", "Goldstein"],
    )
    res = clean_events(df).collect()

    assert res[0]["CAMEOCode"] == "043"
    assert res[0]["is_valid_cameo"] is True
    assert res[0]["is_valid_counts"] is True
    assert res[0]["is_valid_quadclass"] is True
    assert res[0]["is_valid_goldstein"] is True

    assert res[1]["is_valid_counts"] is False
    assert res[1]["is_valid_quadclass"] is False
    assert res[1]["is_valid_goldstein"] is False
