"""Automated pytest verification for SparkSession, DataFrame ops, SQL, Parquet, and psutil."""

import shutil
from pathlib import Path
import psutil
import pytest
from pyspark.sql import functions as F

from src.spark_engine.spark_session import SparkSessionManager


@pytest.fixture(scope="module")
def spark():
    """Provide a SparkSession for tests and stop it cleanly afterward."""
    session = SparkSessionManager.get_session()
    yield session
    SparkSessionManager.stop_session()


def test_spark_initialization(spark):
    """Verify Spark version, master, and parallelism."""
    assert spark.version
    assert spark.sparkContext.master.startswith("local")
    assert spark.sparkContext.defaultParallelism >= 1


def test_dataframe_operations(spark):
    """Verify DataFrame creation, filtering, grouping, aggregation, and sorting."""
    data = [
        (1, "19790101", "USA", "GBR", "043", 2.8),
        (2, "19790101", "USA", "FRA", "050", 3.5),
        (3, "19790102", "RUS", "USA", "100", -5.0),
    ]
    cols = ["event_id", "date", "source", "target", "cameo_code", "goldstein"]
    df = spark.createDataFrame(data, cols)

    assert df.count() == 3
    filtered = df.filter(F.col("goldstein") > 0)
    assert filtered.count() == 2

    grouped = (
        df.groupBy("source")
        .agg(F.count("*").alias("cnt"), F.avg("goldstein").alias("avg_goldstein"))
        .orderBy(F.desc("cnt"))
    )
    rows = grouped.collect()
    assert rows[0]["source"] == "USA"
    assert rows[0]["cnt"] == 2


def test_spark_sql(spark):
    """Verify Spark SQL temporary view and aggregation query."""
    data = [
        (1, "19790101", "USA", "GBR", "043", 2.0),
        (2, "19790101", "USA", "FRA", "050", 4.0),
        (3, "19790102", "RUS", "USA", "100", -3.0),
    ]
    df = spark.createDataFrame(
        data, ["event_id", "date", "source", "target", "cameo_code", "goldstein"]
    )
    df.createOrReplaceTempView("test_events")

    summary = spark.sql(
        """
        SELECT
            COUNT(*) AS total_events,
            COUNT(DISTINCT source) AS unique_sources,
            AVG(goldstein) AS avg_goldstein
        FROM test_events
        """
    ).collect()[0]

    assert summary["total_events"] == 3
    assert summary["unique_sources"] == 2
    assert pytest.approx(summary["avg_goldstein"], 0.01) == 1.0


def test_parquet_roundtrip(spark, tmp_path: Path):
    """Verify Parquet write, read, schema preservation, and record count."""
    data = [
        (1, "19790101", "USA", "GBR", "043", 2.8),
        (2, "19790102", "RUS", "USA", "100", -5.0),
    ]
    df = spark.createDataFrame(
        data, ["event_id", "date", "source", "target", "cameo_code", "goldstein"]
    )
    out_dir = tmp_path / "test_parquet"
    df.write.mode("overwrite").parquet(str(out_dir))

    read_df = spark.read.parquet(str(out_dir))
    assert read_df.count() == 2
    assert set(read_df.columns) == set(df.columns)

    shutil.rmtree(out_dir, ignore_errors=True)


def test_resource_monitoring():
    """Verify psutil can read RAM, CPU, and disk metrics."""
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage(".")
    cpu = psutil.cpu_percent(interval=0.1)

    assert mem.total > 0
    assert mem.available > 0
    assert disk.free > 0
    assert cpu >= 0.0
