"""Unit tests for Stage 7 Event Discovery & Advanced Analytics."""

import pandas as pd
import pytest
from src.event_discovery.actor_intelligence import compute_extended_actor_profiles
from src.event_discovery.anomaly_detection import detect_historical_anomalies
from src.event_discovery.emerging_patterns import detect_emerging_patterns
from src.event_discovery.event_detection import detect_significant_events
from src.event_discovery.event_relationships import compute_related_event_categories
from src.event_discovery.geospatial_intelligence import compute_geographic_hotspots
from src.spark_engine.spark_session import SparkSessionManager


@pytest.fixture(scope="module")
def spark():
    session = SparkSessionManager.get_session()
    yield session
    SparkSessionManager.stop_session()


def test_detect_significant_events_flags_spike():
    df = pd.DataFrame([
        {"Year": 2000, "cameo_root_code": "04", "record_count": 100, "avg_goldstein": 2.0},
        {"Year": 2001, "cameo_root_code": "04", "record_count": 105, "avg_goldstein": 2.1},
        {"Year": 2002, "cameo_root_code": "04", "record_count": 98, "avg_goldstein": 1.9},
        {"Year": 2003, "cameo_root_code": "04", "record_count": 1000, "avg_goldstein": 3.0},
    ])
    res = detect_significant_events(df, z_threshold=2.0)
    assert res.iloc[0]["Year"] == 2003
    assert bool(res.iloc[0]["is_significant"]) is True


def test_detect_emerging_patterns_flags_growth():
    df = pd.DataFrame([
        {"Year": 2000, "cameo_root_code": "14", "record_count": 100},
        {"Year": 2001, "cameo_root_code": "14", "record_count": 150},
    ])
    res = detect_emerging_patterns(df, min_growth_pct=15.0)
    assert bool(res.iloc[1]["is_emerging"]) is True


def test_compute_extended_actor_profiles():
    edges = pd.DataFrame([
        {"Source": "USA", "Target": "GBR", "interaction_count": 50, "avg_goldstein": 3.0},
        {"Source": "FRA", "Target": "USA", "interaction_count": 20, "avg_goldstein": 2.0},
    ])
    prof = compute_extended_actor_profiles(edges)
    assert prof.iloc[0]["actor"] == "USA"
    assert prof.iloc[0]["total_weight"] == 70


def test_compute_geographic_hotspots_excludes_invalid(spark):
    df = spark.createDataFrame(
        [(38.9, -77.0, 2, 2.8), (95.0, -77.0, 1, 1.0), (None, None, 1, 1.0)],
        ["ActionGeoLat", "ActionGeoLong", "NumEvents", "Goldstein"],
    )
    res = compute_geographic_hotspots(df).collect()
    assert len(res) == 1
    assert res[0]["lat_grid"] == 39.0


def test_detect_historical_anomalies_and_relationships():
    tdf = pd.DataFrame([
        {"Year": y, "cameo_root_code": "04", "record_count": 100 + y, "total_events": 200, "avg_goldstein": 2.0}
        for y in range(10)
    ])
    anom = detect_historical_anomalies(tdf, random_state=42)
    assert "is_anomaly_iforest" in anom.columns

    cdf = pd.DataFrame([
        {"cameo_root_code": "04", "record_count": 1000, "total_events": 2000, "avg_goldstein": 3.0},
        {"cameo_root_code": "05", "record_count": 900, "total_events": 1800, "avg_goldstein": 3.5},
        {"cameo_root_code": "19", "record_count": 500, "total_events": 1000, "avg_goldstein": -8.0},
    ])
    rel = compute_related_event_categories(cdf, top_k=1)
    assert len(rel) == 3
