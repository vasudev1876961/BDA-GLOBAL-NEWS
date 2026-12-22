"""CLI for Stage 5 semantic enrichment, category/network/temporal analytics (defaults to 10k sample)."""

import argparse
import json
from pathlib import Path
from src.analytics.actor_network_analytics import compute_actor_centrality, compute_reduced_actor_network
from src.analytics.event_category_analytics import compute_cameo_hierarchy_counts
from src.analytics.temporal_semantic_analytics import compute_temporal_cameo_trends
from src.config.settings import CLEANED_PARQUET_DIR, STAGE5_OUTPUT_DIR, STAGE5_REPORTS_DIR
from src.semantic.semantic_enrichment import enrich_with_cameo
from src.spark_engine.spark_session import SparkSessionManager


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Stage 5 semantic analytics.")
    parser.add_argument("--input", type=Path, default=CLEANED_PARQUET_DIR)
    parser.add_argument("--output", type=Path, default=STAGE5_OUTPUT_DIR)
    parser.add_argument("--sample-limit", type=int, default=10000, help="Row limit (0 = full 86.5M dataset)")
    parser.add_argument("--driver-memory", type=str, default="4g")
    args = parser.parse_args()

    try:
        spark = SparkSessionManager.get_session(driver_memory=args.driver_memory)
        df = spark.read.parquet(str(args.input))
        if args.sample_limit > 0:
            df = df.limit(args.sample_limit)

        enriched = enrich_with_cameo(df)
        args.output.mkdir(parents=True, exist_ok=True)
        STAGE5_REPORTS_DIR.mkdir(parents=True, exist_ok=True)

        cat_df = compute_cameo_hierarchy_counts(enriched).toPandas()
        cat_df.to_csv(args.output / "event_category_counts.csv", index=False)

        net_df = compute_reduced_actor_network(enriched, top_n=500).toPandas()
        net_df.to_csv(args.output / "actor_interactions.csv", index=False)
        compute_actor_centrality(net_df).to_csv(args.output / "actor_centrality.csv", index=False)

        temp_df = compute_temporal_cameo_trends(enriched).toPandas()
        temp_df.to_csv(args.output / "temporal_cameo_trends.csv", index=False)

        summary = {"sample_limit": args.sample_limit, "categories": len(cat_df), "edges": len(net_df)}
        (STAGE5_REPORTS_DIR / "stage5_run_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        print(f"Stage 5 complete (sample_limit={args.sample_limit}): outputs in {args.output}")
    finally:
        SparkSessionManager.stop_session()


if __name__ == "__main__":
    main()
