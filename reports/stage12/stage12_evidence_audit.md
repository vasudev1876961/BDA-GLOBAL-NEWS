# Stage 12 Evidence Audit

| Stage / Component | Evidence Files Inspected | Implementation & Test Status | Verified Metrics / Scope |
|---|---|---|---|
| Stage 1: Dataset Intelligence | `reports/dataset_inspection_report.md`, `dataset_inventory.csv` | Completed | `GDELT.MASTERREDUCEDV2.TXT`: 6,581,409,407 B (~6.13 GB), 87,298,046 data rows, 17 tab-delimited columns. |
| Stage 2: Environment | `reports/environment_setup_report.md` | Completed, 5/5 tests | Windows 11, Python 3.12.8, OpenJDK 17.0.20.1, PySpark 4.3.0, CPU-only (~15.73 GiB RAM). |
| Stage 3: Ingestion | `reports/ingestion_metrics.json`, `ingestion_design_report.md` | Full-dataset executed | 87,298,046 source → 87,297,400 valid/padded + 646 quarantined (`1,289.06s`, `67,721.9 rec/s`). |
| Stage 4: Cleaning & EDA | `reports/data_quality_report.md`, `exploratory_data_analysis_report.md`, `data/processed/eda/` | Full-dataset executed | 86,487,552 cleaned records (`809,848` removed, `322.09s`), 7 EDA CSVs, 5 Plotly HTMLs. |
| Stage 5: Semantic & Actor | `reports/stage5/stage5_execution_validation.md`, `semantic_benchmark.json` | Full agg + 5k sample | 24 category rows (21 root codes + 4 unmapped rows), 500 edges, 105 actors, 730 trends; 5k TF-IDF/KMeans (`29.8s`, Silhouette `0.1135`). |
| Stage 6: Topic Modelling | `reports/stage6/stage6_execution_validation.md`, `topic_model_comparison.csv` | 10k sample + 5k comp | NMF recon err `63.08→59.39`; KMeans Silhouette `0.1865` (`k=4`); LDA perplexity `107.39→96.72`; 10k sample (2013-only). |
| Stage 7: Event Discovery | `reports/stage7/stage7_execution_validation.md`, `data/processed/stage7/` | 5/5 tests + full/agg | 5 modules on Stage 5 aggregates + Spark geo hotspots (`500` grid cells) on 86.5M Parquet. |
| Stage 8: Benchmarking | `reports/stage8/stage8_implementation_report.md`, `tests/test_stage8_benchmarking.py` | Implemented & unit-tested | **Planned scalability/partition/codec benchmarks not verified as executed.** |
| Stage 9: Storage | `reports/stage9/stage9_execution_validation.md`, `analytics.duckdb`, `metadata.sqlite` | Executed & validated | 13 zero-copy DuckDB views, 8 `vw_*` views; `pipeline_runs` & `data_lineage` empty (0 rows). |
| Stage 10: Dashboard | `reports/stage10/stage10_execution_validation.md`, `src/dashboard/` | HTTP 200 verified | Streamlit 1.68.0, 7 pages, `st.cache_data(ttl=300)`; interactive browser clicking not performed. |
| Stage 11: Integration | `reports/stage11/stage11_test_report.md`, `tests/test_stage11_integration.py` | 45/45 `pytest -q` passed | 45 passed, 0 failed, 61 benign Pandas 3.1.2 warnings, `118.99s`. |
