"""Unit tests for Spark semantic_enrichment."""

import pytest
from src.semantic.semantic_enrichment import enrich_with_cameo
from src.spark_engine.spark_session import SparkSessionManager


@pytest.fixture(scope="module")
def spark():
    session = SparkSessionManager.get_session()
    yield session
    SparkSessionManager.stop_session()


def test_enrich_with_cameo(spark):
    df = spark.createDataFrame([("USA", "GBR", "043", 1)], ["Source", "Target", "CAMEOCode", "QuadClass"])
    res = enrich_with_cameo(df).collect()[0]
    assert res["cameo_root_code"] == "04"
    assert res["cameo_root_label"] == "Consult"
    assert res["quadclass_label"] == "Verbal Cooperation"
    assert "Actor USA" in res["structured_event_description"]
