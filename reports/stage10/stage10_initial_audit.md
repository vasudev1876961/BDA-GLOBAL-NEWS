# Stage 10 Initial Audit — Interactive Streamlit Dashboard

## 1. Existing Architecture & Storage
- **DuckDB (`data/storage/stage9/analytics.duckdb`)**: 13 zero-copy views + 8 bounded dashboard views (`vw_*`).
- **SQLite (`data/storage/stage9/metadata.sqlite`)**: `dataset_registry` (13 rows), `table_registry` (13 rows), `pipeline_runs` (0 rows), `data_lineage` (0 rows).
- **Dependencies**: `duckdb==2.0.1`, `pandas==3.1.2`, `plotly==7.2.0` installed; `streamlit` needs to be installed.

## 2. Dashboard View Schemas (`analytics.duckdb`)
- `vw_yearly_trends`: `Year`, `record_count`, `total_events`, `total_articles`, `avg_goldstein`, `yoy_pct_change` (36 rows)
- `vw_event_categories`: `cameo_root_code`, `cameo_root_label`, `quadclass_label`, `record_count`, `total_events`, `avg_goldstein` (24 rows)
- `vw_actor_leaderboard`: `actor`, `out_weight`, `in_weight`, `total_weight` (50 rows)
- `vw_geographic_hotspots`: `lat_grid`, `lon_grid`, `record_count`, `total_events`, `avg_goldstein` (500 rows)
- `vw_topic_overview`: `topic_id`, `topic_label`, `record_count`, `dominant_cameo_label`, `dominant_quadclass`, `mean_goldstein`, `median_goldstein`, `top_source_actors`, `top_target_actors`, `top_terms` (6 rows, 10k sample)
- `vw_significant_events`: `Year`, `cameo_root_code`, `cameo_root_label`, `record_count`, `total_events`, `avg_goldstein`, `robust_z`, `significance_score`, `is_significant` (100 rows)
- `vw_anomaly_overview`: `Year`, `cameo_root_code`, `cameo_root_label`, `record_count`, `total_events`, `avg_goldstein`, `is_anomaly_iforest`, `anomaly_score` (37 rows)
- `vw_emerging_patterns`: `Year`, `cameo_root_code`, `cameo_root_label`, `record_count`, `total_events`, `avg_goldstein`, `rolling_mean`, `yoy_pct_change`, `is_emerging` (100 rows)

## 3. Proposed 7-Page-to-Dataset Mapping
1. **Executive Overview**: `vw_yearly_trends`, `vw_event_categories`, `vw_actor_leaderboard`, `vw_geographic_hotspots`, `vw_anomaly_overview`, SQLite `dataset_registry`.
2. **Temporal Event Intelligence**: `vw_yearly_trends`, `monthly_event_summary`, `significant_events` (for `Year × CAMEO` trends).
3. **Event Categories & CAMEO Intelligence**: `vw_event_categories`, `event_relationships`.
4. **Actor Network Intelligence**: `vw_actor_leaderboard`, `actor_interactions` (500 edges).
5. **Geographic Event Intelligence**: `vw_geographic_hotspots` (500 grid cells, `lat_grid`/`lon_grid`).
6. **Topic Modelling & Semantic Intelligence**: `vw_topic_overview`, `topic_evolution` (explicitly marked as 10k-sample / 2013-only), `topic_geo_grid`, `topic_actor_edges`.
7. **Event Discovery & Anomaly Intelligence**: `vw_significant_events`, `vw_emerging_patterns`, `vw_anomaly_overview`, `event_relationships`.

## 4. Data Limitations & Performance Safeguards
- **No Raw Article Text**: `Goldstein` is an event cooperation/conflict indicator, not article sentiment.
- **Stage 6 Sample Scope**: `topic_evolution` covers `2013` only (10k sample); Page 6 will display a clear notice rather than a misleading multi-year trend.
- **Performance**: All queries use bounded DuckDB views (`vw_*`) with `st.cache_data` and parameterized SQL; never scanning the 86.5M-row Parquet file on page load.
