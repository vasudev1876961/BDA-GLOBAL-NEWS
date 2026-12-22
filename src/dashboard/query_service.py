"""Bounded, parameterized query service for all 7 dashboard pages."""

from pathlib import Path
from typing import Optional
import pandas as pd

from src.dashboard.database import run_duckdb_query, run_sqlite_query
from src.storage.storage_config import DUCKDB_PATH, SQLITE_PATH


def get_yearly_trends(
    start_year: Optional[int] = None,
    end_year: Optional[int] = None,
    duck_path: Path = DUCKDB_PATH,
) -> pd.DataFrame:
    if start_year is not None and end_year is not None:
        return run_duckdb_query(
            "SELECT * FROM vw_yearly_trends WHERE Year BETWEEN ? AND ? ORDER BY Year",
            [int(start_year), int(end_year)],
            duck_path=duck_path,
        )
    return run_duckdb_query("SELECT * FROM vw_yearly_trends ORDER BY Year", duck_path=duck_path)


def get_monthly_trends(
    start_year: Optional[int] = None,
    end_year: Optional[int] = None,
    duck_path: Path = DUCKDB_PATH,
) -> pd.DataFrame:
    if start_year is not None and end_year is not None:
        return run_duckdb_query(
            "SELECT * FROM monthly_event_summary WHERE Year BETWEEN ? AND ? ORDER BY Year, Month",
            [int(start_year), int(end_year)],
            duck_path=duck_path,
        )
    return run_duckdb_query("SELECT * FROM monthly_event_summary ORDER BY Year, Month", duck_path=duck_path)


def get_event_categories(duck_path: Path = DUCKDB_PATH) -> pd.DataFrame:
    return run_duckdb_query("SELECT * FROM vw_event_categories ORDER BY record_count DESC", duck_path=duck_path)


def get_actor_leaderboard(limit: int = 20, duck_path: Path = DUCKDB_PATH) -> pd.DataFrame:
    return run_duckdb_query(
        "SELECT * FROM vw_actor_leaderboard ORDER BY total_weight DESC LIMIT ?",
        [int(limit)],
        duck_path=duck_path,
    )


def get_actor_interactions(actor: Optional[str] = None, limit: int = 100, duck_path: Path = DUCKDB_PATH) -> pd.DataFrame:
    if actor:
        return run_duckdb_query(
            "SELECT * FROM actor_interactions WHERE Source = ? OR Target = ? ORDER BY interaction_count DESC LIMIT ?",
            [actor, actor, int(limit)],
            duck_path=duck_path,
        )
    return run_duckdb_query(
        "SELECT * FROM actor_interactions ORDER BY interaction_count DESC LIMIT ?",
        [int(limit)],
        duck_path=duck_path,
    )


def get_geographic_hotspots(limit: int = 500, duck_path: Path = DUCKDB_PATH) -> pd.DataFrame:
    return run_duckdb_query(
        """
        SELECT * FROM vw_geographic_hotspots
        WHERE lat_grid BETWEEN -90 AND 90 AND lon_grid BETWEEN -180 AND 180
        ORDER BY record_count DESC LIMIT ?
        """,
        [int(limit)],
        duck_path=duck_path,
    )


def get_topic_overview(duck_path: Path = DUCKDB_PATH) -> pd.DataFrame:
    return run_duckdb_query("SELECT * FROM vw_topic_overview ORDER BY record_count DESC", duck_path=duck_path)


def get_topic_evolution(duck_path: Path = DUCKDB_PATH) -> pd.DataFrame:
    return run_duckdb_query("SELECT * FROM topic_evolution ORDER BY Year, topic_id", duck_path=duck_path)


def get_significant_events(
    start_year: Optional[int] = None,
    end_year: Optional[int] = None,
    limit: int = 100,
    duck_path: Path = DUCKDB_PATH,
) -> pd.DataFrame:
    if start_year is not None and end_year is not None:
        return run_duckdb_query(
            "SELECT * FROM vw_significant_events WHERE Year BETWEEN ? AND ? ORDER BY significance_score DESC LIMIT ?",
            [int(start_year), int(end_year), int(limit)],
            duck_path=duck_path,
        )
    return run_duckdb_query(
        "SELECT * FROM vw_significant_events ORDER BY significance_score DESC LIMIT ?",
        [int(limit)],
        duck_path=duck_path,
    )


def get_emerging_patterns(limit: int = 100, duck_path: Path = DUCKDB_PATH) -> pd.DataFrame:
    return run_duckdb_query(
        "SELECT * FROM vw_emerging_patterns ORDER BY yoy_pct_change DESC LIMIT ?",
        [int(limit)],
        duck_path=duck_path,
    )


def get_anomalies(limit: int = 100, duck_path: Path = DUCKDB_PATH) -> pd.DataFrame:
    return run_duckdb_query(
        "SELECT * FROM vw_anomaly_overview ORDER BY anomaly_score ASC LIMIT ?",
        [int(limit)],
        duck_path=duck_path,
    )


def get_metadata_summary(sqlite_path: Path = SQLITE_PATH) -> dict[str, pd.DataFrame]:
    return {
        "datasets": run_sqlite_query("SELECT * FROM dataset_registry", sqlite_path),
        "runs": run_sqlite_query("SELECT * FROM pipeline_runs", sqlite_path),
        "lineage": run_sqlite_query("SELECT * FROM data_lineage", sqlite_path),
    }
