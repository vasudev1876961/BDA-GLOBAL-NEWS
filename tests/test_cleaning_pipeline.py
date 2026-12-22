"""Synthetic integration test for cleaning_pipeline."""

from pathlib import Path
import pytest
from src.cleaning.cleaning_pipeline import run_cleaning_pipeline
from src.ingestion.schema import GDELT_RAW_SCHEMA
from src.spark_engine.spark_session import SparkSessionManager


@pytest.fixture(scope="module")
def spark():
    session = SparkSessionManager.get_session()
    yield session
    SparkSessionManager.stop_session()


def test_cleaning_pipeline_roundtrip(spark, tmp_path: Path):
    in_dir = tmp_path / "in.parquet"
    out_dir = tmp_path / "out.parquet"
    stg_dir = tmp_path / "stg.parquet"
    metrics_json = tmp_path / "metrics.json"

    rows = [
        ("19790101", "USA", "GBR", "043", 2, 10, 1, 2.8, 1, 38.9, -77.0, 1, 51.5, -0.1, 1, 51.5, -0.1),
        ("19790102", "RUS", "USA", "100", 1, 5, 3, -5.0, None, None, None, None, None, None, None, None, None),
        ("BADDATE", "USA", "FRA", "050", 1, 2, 1, 3.5, None, None, None, None, None, None, None, None, None),
    ]
    spark.createDataFrame(rows, schema=GDELT_RAW_SCHEMA).write.parquet(str(in_dir))

    metrics = run_cleaning_pipeline(
        input_dir=in_dir,
        output_dir=out_dir,
        staging_dir=stg_dir,
        metrics_json=metrics_json,
        driver_memory="2g",
        shuffle_partitions=4,
    )

    assert metrics["input_records"] == 3
    assert metrics["output_records"] == 2
    assert metrics["removed_records"] == 1
    assert spark.read.parquet(str(out_dir)).count() == 2
