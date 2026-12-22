# Stage 11 Integration Test Plan

1. **Cross-Stage Contract Integration (`tests/test_stage11_integration.py`)**:
   - **Ingestion → Cleaning → EDA**: Synthetic TSV → `read_gdelt_tsv` → `classify_records` → `apply_cleaning_transformations` → `compute_yearly_trends` → verify accounting (`input = valid + quarantined`) and output schema.
   - **Analytics → Topic Modelling → Event Discovery**: Synthetic structured events → `enrich_with_cameo` → `fit_nmf_topics` → `build_topic_profiles` → `detect_significant_events` → `detect_emerging_patterns`.
   - **Storage → Dashboard Query Service**: Temporary DuckDB + SQLite → register CSV views → `create_dashboard_views` → `get_yearly_trends` / `get_topic_overview` / `get_significant_events` (mutating only `tmp_path`, never production DBs).
2. **Optional Metadata Enhancement**:
   - Update `scripts/run_stage9_pipeline.py` to record an actual `pipeline_runs` row and `data_lineage` rows when executed (without backfilling fake historical runs).
