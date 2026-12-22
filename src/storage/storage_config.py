"""Storage configuration and logical-to-physical dataset mapping."""

from pathlib import Path
from typing import Dict, Tuple
from src.config.settings import (
    CLEANED_PARQUET_DIR,
    EDA_OUTPUT_DIR,
    STAGE5_OUTPUT_DIR,
    STAGE6_OUTPUT_DIR,
    STAGE7_OUTPUT_DIR,
    STAGE9_STORAGE_DIR,
)

DUCKDB_PATH: Path = STAGE9_STORAGE_DIR / "analytics.duckdb"
SQLITE_PATH: Path = STAGE9_STORAGE_DIR / "metadata.sqlite"

# (table_name, source_path, format, source_stage)
LOGICAL_DATASETS: Dict[str, Tuple[Path, str, str]] = {
    "event_analytics": (CLEANED_PARQUET_DIR, "parquet", "Stage 4"),
    "yearly_event_summary": (EDA_OUTPUT_DIR / "yearly_event_counts.csv", "csv", "Stage 4"),
    "monthly_event_summary": (EDA_OUTPUT_DIR / "monthly_event_counts.csv", "csv", "Stage 4"),
    "event_category_summary": (STAGE5_OUTPUT_DIR / "event_category_counts.csv", "csv", "Stage 5"),
    "actor_activity": (STAGE5_OUTPUT_DIR / "actor_centrality.csv", "csv", "Stage 5"),
    "actor_interactions": (STAGE5_OUTPUT_DIR / "actor_interactions.csv", "csv", "Stage 5"),
    "topic_profiles": (STAGE6_OUTPUT_DIR / "topic_profiles" / "topic_profiles.csv", "csv", "Stage 6"),
    "topic_evolution": (STAGE6_OUTPUT_DIR / "topic_evolution" / "topic_evolution.csv", "csv", "Stage 6"),
    "geographic_hotspots": (STAGE7_OUTPUT_DIR / "geospatial_intelligence" / "geographic_event_hotspots.csv", "csv", "Stage 7"),
    "significant_events": (STAGE7_OUTPUT_DIR / "significant_events" / "significant_events.csv", "csv", "Stage 7"),
    "emerging_event_patterns": (STAGE7_OUTPUT_DIR / "emerging_patterns" / "emerging_event_categories.csv", "csv", "Stage 7"),
    "historical_anomalies": (STAGE7_OUTPUT_DIR / "anomaly_detection" / "historical_anomalies.csv", "csv", "Stage 7"),
    "event_relationships": (STAGE7_OUTPUT_DIR / "event_relationships" / "related_event_categories.csv", "csv", "Stage 7"),
}
