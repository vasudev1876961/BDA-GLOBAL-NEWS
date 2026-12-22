"""Distributed PySpark EDA engine generating summary tables for 1979-2013 GDELT events."""

from pathlib import Path
from typing import Dict
from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F

from src.config.logging_config import get_logger
from src.config.settings import CLEANED_PARQUET_DIR, EDA_OUTPUT_DIR
from src.spark_engine.spark_session import SparkSessionManager

logger = get_logger(__name__)


def compute_yearly_trends(df: DataFrame) -> DataFrame:
    """Compute yearly event counts, article counts, avg Goldstein, and YoY % change."""
    w = Window.orderBy("Year")
    yearly = (
        df.groupBy("Year")
        .agg(
            F.count("*").alias("record_count"),
            F.sum("NumEvents").alias("total_events"),
            F.sum("NumArts").alias("total_articles"),
            F.avg("Goldstein").alias("avg_goldstein"),
        )
        .withColumn("prev_records", F.lag("record_count").over(w))
        .withColumn(
            "yoy_pct_change",
            F.when(
                F.col("prev_records") > 0,
                F.round((F.col("record_count") - F.col("prev_records")) / F.col("prev_records") * 100.0, 2),
            ),
        )
        .drop("prev_records")
        .orderBy("Year")
    )
    return yearly


def compute_monthly_trends(df: DataFrame) -> DataFrame:
    return (
        df.groupBy("Year", "Month")
        .agg(
            F.count("*").alias("record_count"),
            F.sum("NumEvents").alias("total_events"),
            F.avg("Goldstein").alias("avg_goldstein"),
        )
        .orderBy("Year", "Month")
    )


def compute_quadclass_distribution(df: DataFrame) -> DataFrame:
    return (
        df.groupBy("QuadClass")
        .agg(
            F.count("*").alias("record_count"),
            F.sum("NumEvents").alias("total_events"),
            F.avg("Goldstein").alias("avg_goldstein"),
        )
        .orderBy("QuadClass")
    )


def compute_top_cameo_codes(df: DataFrame, limit: int = 50) -> DataFrame:
    return (
        df.groupBy("CAMEOCode")
        .agg(
            F.count("*").alias("record_count"),
            F.sum("NumEvents").alias("total_events"),
            F.avg("Goldstein").alias("avg_goldstein"),
        )
        .orderBy(F.desc("record_count"))
        .limit(limit)
    )


def compute_top_actors(df: DataFrame, col_name: str, limit: int = 50) -> DataFrame:
    return (
        df.groupBy(col_name)
        .agg(
            F.count("*").alias("record_count"),
            F.sum("NumEvents").alias("total_events"),
            F.avg("Goldstein").alias("avg_goldstein"),
        )
        .orderBy(F.desc("record_count"))
        .limit(limit)
    )


def compute_actor_interactions(df: DataFrame, limit: int = 1000) -> DataFrame:
    """Aggregate Source -> Target interaction network table."""
    return (
        df.groupBy("Source", "Target")
        .agg(
            F.count("*").alias("interaction_count"),
            F.sum("NumEvents").alias("total_events"),
            F.avg("Goldstein").alias("avg_goldstein"),
            F.min("Date").alias("first_observed_date"),
            F.max("Date").alias("last_observed_date"),
        )
        .orderBy(F.desc("interaction_count"))
        .limit(limit)
    )


def run_eda_pipeline(
    input_dir: Path = CLEANED_PARQUET_DIR,
    output_dir: Path = EDA_OUTPUT_DIR,
    driver_memory: str = "4g",
) -> Dict[str, Path]:
    """Run all distributed EDA aggregations and save CSV summary tables."""
    spark = SparkSessionManager.get_session(driver_memory=driver_memory)
    df = spark.read.parquet(str(input_dir))
    output_dir.mkdir(parents=True, exist_ok=True)

    outputs = {
        "yearly_event_counts": compute_yearly_trends(df),
        "monthly_event_counts": compute_monthly_trends(df),
        "quadclass_distribution": compute_quadclass_distribution(df),
        "cameo_distribution": compute_top_cameo_codes(df, limit=100),
        "top_source_actors": compute_top_actors(df, "Source", limit=100),
        "top_target_actors": compute_top_actors(df, "Target", limit=100),
        "actor_interactions": compute_actor_interactions(df, limit=1000),
    }

    saved: Dict[str, Path] = {}
    for name, agg_df in outputs.items():
        csv_path = output_dir / f"{name}.csv"
        agg_df.toPandas().to_csv(csv_path, index=False)
        saved[name] = csv_path
        logger.info("Saved EDA summary %s -> %s", name, csv_path)

    return saved
