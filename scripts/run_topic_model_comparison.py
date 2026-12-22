"""CLI to compare MiniBatchKMeans, NMF, and LDA on a representative sample."""

import argparse
from src.config.settings import CLEANED_PARQUET_DIR, STAGE6_OUTPUT_DIR
from src.semantic.semantic_enrichment import enrich_with_cameo
from src.spark_engine.spark_session import SparkSessionManager
from src.topic_modeling.topic_models import compare_topic_models


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare topic models on a GDELT sample.")
    parser.add_argument("--sample-limit", type=int, default=5000)
    parser.add_argument("--k-values", type=int, nargs="+", default=[4, 6, 8])
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    try:
        spark = SparkSessionManager.get_session(driver_memory="2g")
        df = enrich_with_cameo(spark.read.parquet(str(CLEANED_PARQUET_DIR)).limit(args.sample_limit))
        pdf = df.select("structured_event_description", "Goldstein", "QuadClass", "NumEvents", "NumArts").toPandas()

        comp_df = compare_topic_models(
            pdf["structured_event_description"],
            pdf[["Goldstein", "QuadClass", "NumEvents", "NumArts"]].to_numpy(dtype=float),
            k_values=args.k_values,
            random_state=args.seed,
        )
        out_dir = STAGE6_OUTPUT_DIR / "benchmarks"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_csv = out_dir / "topic_model_comparison.csv"
        comp_df.to_csv(out_csv, index=False)
        print(f"Topic model comparison saved -> {out_csv}\n{comp_df.to_string(index=False)}")
    finally:
        SparkSessionManager.stop_session()


if __name__ == "__main__":
    main()
