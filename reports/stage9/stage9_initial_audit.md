# Stage 9 Initial Audit

## 1. Existing Analytical Outputs
- **Cleaned Parquet (86,487,552 rows)**: `data/processed/gdelt_cleaned.parquet/` (partitioned by `Year`, Snappy).
- **Stage 4 EDA CSVs**: `data/processed/eda/` (`yearly_event_counts.csv`, `monthly_event_counts.csv`, `quadclass_distribution.csv`, `cameo_distribution.csv`, `top_source_actors.csv`, `top_target_actors.csv`, `actor_interactions.csv`).
- **Stage 5 CSVs**: `data/processed/stage5/` (`event_category_counts.csv`, `actor_interactions.csv`, `actor_centrality.csv`, `temporal_cameo_trends.csv`).
- **Stage 6 CSVs (10k sample)**: `data/processed/stage6/` (`topic_profiles.csv`, `topic_evolution.csv`, `topic_geo_grid.csv`, `topic_actor_edges.csv`).
- **Stage 7 CSVs**: `data/processed/stage7/` (`significant_events.csv`, `emerging_event_categories.csv`, `actor_activity_profiles.csv`, `geographic_event_hotspots.csv`, `historical_anomalies.csv`, `related_event_categories.csv`).

## 2. Hybrid Storage Design
- **DuckDB (`data/storage/stage9/analytics.duckdb`)**: Embedded columnar SQL engine; registers `gdelt_cleaned.parquet/` as a zero-copy **view** (`event_analytics`) and registers compact Stage 4–7 CSVs as views/tables + dashboard-ready `vw_*` views.
- **SQLite (`data/storage/stage9/metadata.sqlite`)**: Operational metadata (`dataset_registry`, `pipeline_runs`, `table_registry`, `data_lineage`) with primary keys and transactions.
