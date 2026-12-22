# Stage 11 Initial Integration Audit (Read-Only)

## 1. Stage-to-Stage Dependency Graph
`GDELT.MASTERREDUCEDV2.TXT` (87,298,046 rows) → **Stage 3 Ingestion** (`data/intermediate/gdelt_ingested.parquet/`, 87,297,400 valid + 646 quarantined) → **Stage 4 Cleaning & EDA** (`data/processed/gdelt_cleaned.parquet/`, 86,487,552 rows; `data/processed/eda/`) → **Stage 5 Semantic & Actor Analytics** (`data/processed/stage5/`) → **Stage 6 Topic Modelling** (`data/processed/stage6/`, 10k sample) → **Stage 7 Event Discovery** (`data/processed/stage7/`) → **Stage 9 Storage** (`analytics.duckdb`, `metadata.sqlite`) → **Stage 10 Dashboard** (`src/dashboard/app.py`).

## 2. Data Consistency & Database Integrity
- Zero-copy DuckDB views match source CSVs 100% (`yearly_event_summary`: 36, `event_category_summary`: 24, `actor_activity`: 105, `topic_profiles`: 6, `geographic_hotspots`: 500).
- **Medium Finding**: `pipeline_runs` and `data_lineage` in `metadata.sqlite` have `0` rows (dashboard handles this gracefully with a warning).
- **Critical/High Findings**: **None** — all stage contracts connect cleanly.

## 3. Warning Classification (from 42-test `pytest -q` run)
- **Pandas/PySpark Compatibility (`FutureWarning` + `Pandas4Warning`)**: 42 warnings from `pyspark` testing/conversion utilities noting `pandas==3.1.2 >= 3.0.0`. Benign because `.toPandas()` is only used on small aggregated tables.
