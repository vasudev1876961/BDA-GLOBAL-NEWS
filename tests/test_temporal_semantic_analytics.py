"""Unit tests for temporal_semantic_analytics."""

import pytest
from src.analytics.temporal_semantic_analytics import compute_temporal_cameo_trends
from src.spark_engine.spark_session import SparkSessionManager


@pytest.fixture(scope="module")
def spark():
    session = SparkSessionManager.get_session()
    yield session
    SparkSessionManager.stop_session()


def test_compute_temporal_cameo_trends(spark):
    df = spark.createDataFrame(
        [(1979, "04", "Consult", 2, 2.8), (1979, "04", "Consult", 3, 3.2)],
        ["Year", "cameo_root_code", "cameo_root_label", "NumEvents", "Goldstein"],
    )
    res = compute_temporal_cameo_trends(df).collect()[0]
    assert res["Year"] == 1979
    assert res["record_count"] == 2
    assert res["total_events"] == 5
