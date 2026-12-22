"""Unit and integration tests for Stage 10 Streamlit dashboard & query service."""

from pathlib import Path
import importlib
from src.dashboard.database import check_storage_ready
from src.dashboard.query_service import (
    get_actor_interactions,
    get_actor_leaderboard,
    get_anomalies,
    get_emerging_patterns,
    get_event_categories,
    get_geographic_hotspots,
    get_significant_events,
    get_topic_overview,
    get_yearly_trends,
)


def test_storage_ready_missing_returns_false(tmp_path: Path):
    ok, msg = check_storage_ready(tmp_path / "missing.duckdb", tmp_path / "missing.sqlite")
    assert ok is False
    assert "Missing DuckDB" in msg


def test_query_service_against_stage9_duckdb():
    ok, _ = check_storage_ready()
    assert ok is True
    assert len(get_yearly_trends(2000, 2010)) == 11
    assert not get_event_categories().empty
    assert len(get_actor_leaderboard(10)) == 10
    assert not get_actor_interactions(limit=10).empty
    assert not get_geographic_hotspots(50).empty
    assert len(get_topic_overview()) == 6
    assert not get_significant_events(2000, 2013, limit=20).empty
    assert not get_emerging_patterns(20).empty
    assert not get_anomalies(20).empty


def test_dashboard_pages_import_cleanly():
    for mod in [
        "src.dashboard.pages.overview",
        "src.dashboard.pages.temporal",
        "src.dashboard.pages.event_categories",
        "src.dashboard.pages.actor_network",
        "src.dashboard.pages.geography",
        "src.dashboard.pages.topics",
        "src.dashboard.pages.event_discovery",
    ]:
        assert importlib.import_module(mod) is not None
