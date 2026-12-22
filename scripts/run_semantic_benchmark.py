"""CLI for Stage 5 TF-IDF + MiniBatchKMeans sample benchmark."""

import argparse
import json
import time
import psutil
from src.config.settings import CLEANED_PARQUET_DIR, STAGE5_REPORTS_DIR
from src.semantic.event_clustering import cluster_events
from src.semantic.semantic_enrichment import enrich_with_cameo
from src.semantic.text_vectorizer import vectorize_event_descriptions
from src.spark_engine.spark_session import SparkSessionManager


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark TF-IDF + MiniBatchKMeans on a sample.")
    parser.add_argument("--sample-limit", type=int, default=5000)
    parser.add_argument("--clusters", type=int, default=8)
    args = parser.parse_args()

    try:
        t0 = time.perf_counter()
        spark = SparkSessionManager.get_session(driver_memory="2g")
        df = enrich_with_cameo(spark.read.parquet(str(CLEANED_PARQUET_DIR)).limit(args.sample_limit))
        pdf = df.select("structured_event_description", "Goldstein", "QuadClass", "NumEvents", "NumArts").toPandas()

        tfidf_mat, _ = vectorize_event_descriptions(pdf["structured_event_description"])
        num_feats = pdf[["Goldstein", "QuadClass", "NumEvents", "NumArts"]].to_numpy(dtype=float)
        cluster_res = cluster_events(tfidf_mat, num_feats, n_clusters=args.clusters)

        duration = round(time.perf_counter() - t0, 2)
        report = {
            "sample_limit": len(pdf),
            "duration_seconds": duration,
            "tfidf_shape": list(tfidf_mat.shape),
            "n_clusters": cluster_res["n_clusters"],
            "silhouette_score": cluster_res.get("silhouette_score"),
            "davies_bouldin_score": cluster_res.get("davies_bouldin_score"),
            "calinski_harabasz_score": cluster_res.get("calinski_harabasz_score"),
            "memory_used_percent": psutil.virtual_memory().percent,
        }
        STAGE5_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        out_path = STAGE5_REPORTS_DIR / "semantic_benchmark.json"
        out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(f"Benchmark complete in {duration}s -> {out_path}")
    finally:
        SparkSessionManager.stop_session()


if __name__ == "__main__":
    main()
