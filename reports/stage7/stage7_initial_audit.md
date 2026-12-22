# Stage 7 Initial Audit

## 1. Reusable Datasets & Modules
- **Cleaned Parquet**: `data/processed/gdelt_cleaned.parquet/` (`86,487,552` records, partitioned by `Year`).
- **Stage 5 Full-Dataset Summaries**: `data/processed/stage5/temporal_cameo_trends.csv` (730 rows), `actor_interactions.csv` (500 edges), `actor_centrality.csv` (105 actors), `event_category_counts.csv` (24 rows).
- **Stage 6 Sample Outputs**: `data/processed/stage6/topic_profiles/topic_profiles.csv` (6 topics, 10k sample).

## 2. Missing Functionality (To Build in `src/event_discovery/`)
- Significant event detection & composite analytical significance scoring (`event_detection.py`).
- Emerging event pattern detection (`emerging_patterns.py`).
- Extended actor intelligence (`actor_intelligence.py`).
- Geospatial hotspot grid aggregation (`geospatial_intelligence.py`).
- Historical anomaly detection with Isolation Forest + Robust Z-score (`anomaly_detection.py`).
- Event relationship scoring (`event_relationships.py`).

## 3. Resource & Execution Policy
- CPU-only, ~15.73 GiB RAM. All full-data operations use Spark aggregations or pre-aggregated Stage 5 CSVs; `--sample-limit` defaults to `10000` for raw Parquet reads.
