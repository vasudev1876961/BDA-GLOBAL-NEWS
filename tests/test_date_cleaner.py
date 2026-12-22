"""Unit tests for date_cleaner."""

import pytest
from src.cleaning.date_cleaner import clean_dates
from src.spark_engine.spark_session import SparkSessionManager


@pytest.fixture(scope="module")
def spark():
    session = SparkSessionManager.get_session()
    yield session
    SparkSessionManager.stop_session()


def test_clean_dates_valid_invalid_null(spark):
    df = spark.createDataFrame([("19790101",), ("BADDATE",), (None,)], ["Date"])
    res = clean_dates(df).collect()

    assert res[0]["is_valid_date"] is True
    assert res[0]["Year"] == 1979
    assert res[0]["Month"] == 1
    assert res[1]["is_valid_date"] is False
    assert res[2]["is_valid_date"] is False
