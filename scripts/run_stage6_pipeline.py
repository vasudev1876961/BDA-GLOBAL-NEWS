"""CLI for Stage 6 Topic Modelling, Evolution, Geography, Actor Network & Plotly charts."""

import argparse
import plotly.express as px
from src.config.settings import CLEANED_PARQUET_DIR, STAGE6_OUTPUT_DIR, STAGE6_REPORTS_DIR
from src.semantic.semantic_enrichment import enrich_with_cameo
from src.spark_engine.spark_session import SparkSessionManager
from src.topic_modeling.topic_actor_network import compute_topic_actor_edges
from src.topic_modeling.topic_evolution import compute_topic_evolution
from src.topic_modeling.topic_geography import compute_topic_geography_grid
from src.topic_modeling.topic_interpreter import build_topic_profiles
from src.topic_modeling.topic_models import fit_nmf_topics
from src.topic_modeling.topic_similarity import compute_topic_similarity_matrix


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Stage 6 topic intelligence pipeline.")
    parser.add_argument("--sample-limit", type=int, default=10000, help="Row limit (default 10k safe sample)")
    parser.add_argument("--n-topics", type=int, default=6)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    try:
        spark = SparkSessionManager.get_session(driver_memory="2g")
        df = enrich_with_cameo(spark.read.parquet(str(CLEANED_PARQUET_DIR)).limit(args.sample_limit))
        pdf = df.select(
            "Year", "Source", "Target", "cameo_root_label", "quadclass_label",
            "Goldstein", "ActionGeoLat", "ActionGeoLong", "structured_event_description"
        ).toPandas()

        assignments, top_terms, term_mat = fit_nmf_topics(
            pdf["structured_event_description"], n_topics=args.n_topics, random_state=args.seed
        )
        pdf["topic_id"] = assignments

        profiles = build_topic_profiles(pdf, top_terms)
        evolution = compute_topic_evolution(pdf)
        geo_grid = compute_topic_geography_grid(pdf)
        actor_edges = compute_topic_actor_edges(pdf)
        sim_mat = compute_topic_similarity_matrix(term_mat)

        for sub in ["topic_profiles", "topic_evolution", "topic_geography", "topic_actor_relationships", "topic_similarity"]:
            (STAGE6_OUTPUT_DIR / sub).mkdir(parents=True, exist_ok=True)

        profiles.to_csv(STAGE6_OUTPUT_DIR / "topic_profiles" / "topic_profiles.csv", index=False)
        evolution.to_csv(STAGE6_OUTPUT_DIR / "topic_evolution" / "topic_evolution.csv", index=False)
        geo_grid.to_csv(STAGE6_OUTPUT_DIR / "topic_geography" / "topic_geo_grid.csv", index=False)
        actor_edges.to_csv(STAGE6_OUTPUT_DIR / "topic_actor_relationships" / "topic_actor_edges.csv", index=False)

        viz_dir = STAGE6_REPORTS_DIR / "visualizations"
        viz_dir.mkdir(parents=True, exist_ok=True)
        px.bar(profiles, x="topic_label", y="record_count", title="Topic Distribution").write_html(str(viz_dir / "topic_distribution.html"))
        px.line(evolution, x="Year", y="prevalence", color="topic_id", title="Topic Prevalence Over Time").write_html(str(viz_dir / "topic_evolution.html"))
        px.imshow(sim_mat, title="Topic Cosine Similarity Heatmap").write_html(str(viz_dir / "topic_similarity_heatmap.html"))

        print(f"Stage 6 pipeline complete (sample={len(pdf)}, topics={args.n_topics}) -> {STAGE6_OUTPUT_DIR}")
    finally:
        SparkSessionManager.stop_session()


if __name__ == "__main__":
    main()
