"""CLI for Stage 7 Event Discovery & Advanced Analytics."""

import argparse
import pandas as pd
from src.config.settings import CLEANED_PARQUET_DIR, STAGE5_OUTPUT_DIR, STAGE7_OUTPUT_DIR
from src.event_discovery.actor_intelligence import compute_extended_actor_profiles
from src.event_discovery.anomaly_detection import detect_historical_anomalies
from src.event_discovery.emerging_patterns import detect_emerging_patterns
from src.event_discovery.event_detection import detect_significant_events
from src.event_discovery.event_relationships import compute_related_event_categories
from src.event_discovery.geospatial_intelligence import compute_geographic_hotspots
from src.spark_engine.spark_session import SparkSessionManager


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Stage 7 Event Discovery & Advanced Analytics.")
    parser.add_argument("--sample-limit", type=int, default=10000, help="Row limit for raw Parquet geo aggregation (0 = full)")
    parser.add_argument("--driver-memory", type=str, default="2g")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    temporal_df = pd.read_csv(STAGE5_OUTPUT_DIR / "temporal_cameo_trends.csv")
    edges_df = pd.read_csv(STAGE5_OUTPUT_DIR / "actor_interactions.csv")
    cat_df = pd.read_csv(STAGE5_OUTPUT_DIR / "event_category_counts.csv")

    for sub in [
        "significant_events", "emerging_patterns", "actor_intelligence",
        "geospatial_intelligence", "anomaly_detection", "event_relationships",
    ]:
        (STAGE7_OUTPUT_DIR / sub).mkdir(parents=True, exist_ok=True)

    detect_significant_events(temporal_df).to_csv(STAGE7_OUTPUT_DIR / "significant_events" / "significant_events.csv", index=False)
    detect_emerging_patterns(temporal_df).to_csv(STAGE7_OUTPUT_DIR / "emerging_patterns" / "emerging_event_categories.csv", index=False)
    compute_extended_actor_profiles(edges_df).to_csv(STAGE7_OUTPUT_DIR / "actor_intelligence" / "actor_activity_profiles.csv", index=False)
    detect_historical_anomalies(temporal_df, random_state=args.seed).to_csv(STAGE7_OUTPUT_DIR / "anomaly_detection" / "historical_anomalies.csv", index=False)
    compute_related_event_categories(cat_df).to_csv(STAGE7_OUTPUT_DIR / "event_relationships" / "related_event_categories.csv", index=False)

    try:
        spark = SparkSessionManager.get_session(driver_memory=args.driver_memory)
        df = spark.read.parquet(str(CLEANED_PARQUET_DIR))
        if args.sample_limit > 0:
            df = df.limit(args.sample_limit)
        geo_df = compute_geographic_hotspots(df).toPandas()
        geo_df.to_csv(STAGE7_OUTPUT_DIR / "geospatial_intelligence" / "geographic_event_hotspots.csv", index=False)
    finally:
        SparkSessionManager.stop_session()

    print(f"Stage 7 complete (geo sample_limit={args.sample_limit}) -> {STAGE7_OUTPUT_DIR}")


if __name__ == "__main__":
    main()
