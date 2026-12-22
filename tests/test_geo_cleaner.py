"""Unit tests for geo_cleaner."""

import pytest
from src.cleaning.geo_cleaner import clean_geo
from src.spark_engine.spark_session import SparkSessionManager


@pytest.fixture(scope="module")
def spark():
    session = SparkSessionManager.get_session()
    yield session
    SparkSessionManager.stop_session()


def test_clean_geo_flags_out_of_range_and_missing(spark):
    df = spark.createDataFrame(
        [
            (38.9, -77.0, 51.5, -0.1, 51.5, -0.1),
            (95.0, -77.0, None, -0.1, 0.0, 200.0),
        ],
        [
            "SourceGeoLat",
            "SourceGeoLong",
            "TargetGeoLat",
            "TargetGeoLong",
            "ActionGeoLat",
            "ActionGeoLong",
        ],
    )
    res = clean_geo(df).collect()

    assert res[0]["has_valid_source_geo"] is True
    assert res[0]["has_valid_target_geo"] is True
    assert res[0]["has_valid_action_geo"] is True

    assert res[1]["has_valid_source_geo"] is False
    assert res[1]["has_valid_target_geo"] is False
    assert res[1]["has_valid_action_geo"] is False
