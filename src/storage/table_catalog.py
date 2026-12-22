"""Dataset registration, dashboard-ready DuckDB views, and parameterized query repository."""

from typing import Dict, Optional
import pandas as pd

from src.storage.duckdb_manager import DuckDBManager
from src.storage.sqlite_manager import SQLiteMetadataManager
from src.storage.storage_config import LOGICAL_DATASETS


def register_all_datasets(
    duck: DuckDBManager,
    meta: SQLiteMetadataManager,
    include_full_parquet_view: bool = True,
) -> Dict[str, int]:
    """Register existing Parquet/CSV outputs as DuckDB views and record metadata in SQLite."""
    registered: Dict[str, int] = {}
    for name, (path, fmt, stage) in LOGICAL_DATASETS.items():
        if not path.exists():
            continue
        if fmt == "parquet":
            if not include_full_parquet_view:
                continue
            duck.register_parquet_view(name, path)
            cnt = None  # Avoid scanning 86.5M rows during lightweight registration
        else:
            duck.register_csv_view(name, path)
            cnt = int(duck.query_df(f"SELECT COUNT(*) AS c FROM {name}").iloc[0]["c"])

        meta.register_dataset(
            dataset_id=f"ds_{name}",
            dataset_name=name,
            source_stage=stage,
            source_path=str(path),
            storage_format=fmt,
            record_count=cnt,
        )
        registered[name] = cnt if cnt is not None else -1
    return registered


def create_dashboard_views(duck: DuckDBManager) -> None:
    """Create bounded dashboard-ready DuckDB views for Stage 10."""
    views = {
        "vw_yearly_trends": "SELECT * FROM yearly_event_summary ORDER BY Year",
        "vw_event_categories": "SELECT * FROM event_category_summary ORDER BY record_count DESC",
        "vw_actor_leaderboard": "SELECT * FROM actor_activity ORDER BY total_weight DESC LIMIT 50",
        "vw_geographic_hotspots": "SELECT * FROM geographic_hotspots ORDER BY record_count DESC LIMIT 500",
        "vw_topic_overview": "SELECT * FROM topic_profiles ORDER BY record_count DESC",
        "vw_significant_events": "SELECT * FROM significant_events WHERE is_significant = true ORDER BY significance_score DESC LIMIT 100",
        "vw_anomaly_overview": "SELECT * FROM historical_anomalies WHERE is_anomaly_iforest = true ORDER BY anomaly_score ASC LIMIT 100",
        "vw_emerging_patterns": "SELECT * FROM emerging_event_patterns WHERE is_emerging = true ORDER BY yoy_pct_change DESC LIMIT 100",
    }
    for vw_name, sql in views.items():
        try:
            duck.conn.execute(f"CREATE OR REPLACE VIEW {vw_name} AS {sql}")
        except Exception:
            pass


def query_yearly_trends(
    duck: DuckDBManager,
    start_year: Optional[int] = None,
    end_year: Optional[int] = None,
) -> pd.DataFrame:
    """Parameterized query for yearly event trends."""
    if start_year is not None and end_year is not None:
        return duck.query_df(
            "SELECT * FROM vw_yearly_trends WHERE Year BETWEEN ? AND ? ORDER BY Year",
            [start_year, end_year],
        )
    return duck.query_df("SELECT * FROM vw_yearly_trends ORDER BY Year")
