"""Synthetic integration test for EDA engine."""

from pathlib import Path
import pytest
from src.analytics.eda_engine import run_eda_pipeline
from src.cleaning.cleaning_pipeline import apply_cleaning_transformations
from src.ingestion.schema import GDELT_RAW_SCHEMA
from src.spark_engine.spark_session import SparkSessionManager


@pytest.fixture(scope="module")
def spark():
    session = SparkSessionManager.get_session()
    yield session
    SparkSessionManager.stop_session()


def test_eda_pipeline_generates_summary_csvs(spark, tmp_path: Path):
    cleaned_dir = tmp_path / "cleaned.parquet"
    eda_dir = tmp_path / "eda"

    rows = [
        ("19790101", "USA", "GBR", "043", 2, 10, 1, 2.8, 1, 38.9, -77.0, 1, 51.5, -0.1, 1, 51.5, -0.1),
        ("19800102", "RUS", "USA", "100", 1, 5, 3, -5.0, None, None, None, None, None, None, None, None, None),
    ]
    df = apply_cleaning_transformations(spark.createDataFrame(rows, schema=GDELT_RAW_SCHEMA))
    df.write.parquet(str(cleaned_dir))

    saved = run_eda_pipeline(input_dir=cleaned_dir, output_dir=eda_dir, driver_memory="2g")
    assert "yearly_event_counts" in saved
    assert saved["yearly_event_counts"].exists()
    assert saved["actor_interactions"].exists()
