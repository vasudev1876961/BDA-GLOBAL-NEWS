"""Stage 11 End-to-End Cross-Stage Integration Tests (synthetic & temporary DBs only)."""

from pathlib import Path
import pandas as pd
import pytest

from src.analytics.eda_engine import compute_yearly_trends
from src.cleaning.cleaning_pipeline import apply_cleaning_transformations
from src.dashboard.query_service import get_significant_events, get_topic_overview, get_yearly_trends
from src.event_discovery.emerging_patterns import detect_emerging_patterns
from src.event_discovery.event_detection import detect_significant_events
from src.ingestion.tsv_reader import read_gdelt_tsv
from src.ingestion.validation import classify_records
from src.semantic.semantic_enrichment import enrich_with_cameo
from src.spark_engine.spark_session import SparkSessionManager
from src.storage.duckdb_manager import DuckDBManager
from src.storage.sqlite_manager import SQLiteMetadataManager
from src.storage.table_catalog import create_dashboard_views
from src.topic_modeling.topic_interpreter import build_topic_profiles
from src.topic_modeling.topic_models import fit_nmf_topics


@pytest.fixture(scope="module")
def spark():
    session = SparkSessionManager.get_session()
    yield session
    SparkSessionManager.stop_session()


def test_ingestion_to_cleaning_to_eda_contract(spark, tmp_path: Path):
    """Verify TSV ingestion -> cleaning -> EDA yearly aggregation contract."""
    tsv = tmp_path / "synthetic.tsv"
    header = (
        "Date\tSource\tTarget\tCAMEOCode\tNumEvents\tNumArts\tQuadClass\tGoldstein\t"
        "SourceGeoType\tSourceGeoLat\tSourceGeoLong\tTargetGeoType\tTargetGeoLat\t"
        "TargetGeoLong\tActionGeoType\tActionGeoLat\tActionGeoLong\n"
    )
    rows = [
        "19790101\tUSA\tGBR\t043\t2\t10\t1\t2.8\t1\t38.9\t-77.0\t1\t51.5\t-0.1\t1\t51.5\t-0.1",
        "19800102\tRUS\tUSA\t100\t1\t5\t3\t-5.0\t1\t55.7\t37.6\t1\t38.9\t-77.0\t1\t55.7\t37.6",
        "BADDATE\tUSA\tFRA\t050\t1\t2\t1\t3.5\t\t\t\t\t\t\t\t\t",
    ]
    tsv.write_text(header + "\n".join(rows) + "\n", encoding="utf-8")

    raw_df = read_gdelt_tsv(spark, tsv)
    valid_df, short_df, malformed_df = classify_records(raw_df)
    assert valid_df.count() + short_df.count() == 2
    assert malformed_df.count() == 1

    cleaned = apply_cleaning_transformations(valid_df.unionByName(short_df))
    yearly = compute_yearly_trends(cleaned).toPandas()
    assert len(yearly) == 2
    assert set(yearly["Year"].tolist()) == {1979, 1980}


def test_semantic_to_topic_to_event_discovery_contract(spark):
    """Verify semantic enrichment -> NMF topic modelling -> event discovery contract."""
    data = [
        (2000, "USA", "GBR", "043", 1, 2.8, 10),
        (2001, "USA", "FRA", "043", 1, 3.0, 12),
        (2002, "RUS", "UKR", "190", 4, -9.0, 50),
        (2003, "RUS", "GEO", "190", 4, -8.5, 45),
    ]
    df = spark.createDataFrame(data, ["Year", "Source", "Target", "CAMEOCode", "QuadClass", "Goldstein", "NumEvents"])
    pdf = enrich_with_cameo(df).toPandas()

    assignments, top_terms, _ = fit_nmf_topics(pdf["structured_event_description"], n_topics=2, random_state=42)
    pdf["topic_id"] = assignments
    profiles = build_topic_profiles(pdf, top_terms)
    assert len(profiles) == 2

    temporal = pdf.groupby(["Year", "cameo_root_code"], as_index=False).agg(
        record_count=("NumEvents", "count"),
        avg_goldstein=("Goldstein", "mean"),
    )
    sig = detect_significant_events(temporal)
    emg = detect_emerging_patterns(temporal)
    assert not sig.empty
    assert not emg.empty


def test_temp_storage_to_dashboard_query_service(tmp_path: Path):
    """Verify temporary DuckDB/SQLite -> dashboard views -> query_service contract."""
    duck_path = tmp_path / "test.duckdb"
    sqlite_path = tmp_path / "test.sqlite"

    yearly_csv = tmp_path / "yearly.csv"
    pd.DataFrame([{"Year": 2000, "record_count": 100, "total_events": 200, "total_articles": 300, "avg_goldstein": 1.5, "yoy_pct_change": 0.0}]).to_csv(yearly_csv, index=False)

    topics_csv = tmp_path / "topics.csv"
    pd.DataFrame([{"topic_id": 0, "topic_label": "Topic 00", "record_count": 50}]).to_csv(topics_csv, index=False)

    sig_csv = tmp_path / "sig.csv"
    pd.DataFrame([{"Year": 2000, "cameo_root_code": "04", "record_count": 100, "significance_score": 0.9, "is_significant": True}]).to_csv(sig_csv, index=False)

    duck = DuckDBManager(duck_path)
    meta = SQLiteMetadataManager(sqlite_path)
    duck.register_csv_view("yearly_event_summary", yearly_csv)
    duck.register_csv_view("topic_profiles", topics_csv)
    duck.register_csv_view("significant_events", sig_csv)
    create_dashboard_views(duck)
    meta.register_dataset("ds_yearly", "yearly_event_summary", "Stage 4", str(yearly_csv), "csv", 1)
    duck.close()
    meta.close()

    assert len(get_yearly_trends(2000, 2000, duck_path=duck_path)) == 1
    assert len(get_topic_overview(duck_path=duck_path)) == 1
    assert len(get_significant_events(2000, 2000, duck_path=duck_path)) == 1
