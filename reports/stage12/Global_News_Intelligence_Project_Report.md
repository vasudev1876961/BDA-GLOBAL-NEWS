# Global News Intelligence & Event Discovery Platform
**Subtitle:** Distributed NLP-Based Event Detection, Topic Evolution and Geospatial Narrative Analysis

**Student:** [Student Name] | **Roll No:** [Roll Number] | **Department:** [Department of AI & Data Science]  
**Institution:** [Institution Name] | **Guide:** [Guide Name] | **Academic Year:** [2025–2026]

---

## Declaration
I hereby declare that this project report titled *"Global News Intelligence & Event Discovery Platform"* is a bona fide record of work carried out under the guidance of [Guide Name].

## Certificate
Certified that this project report is a bonafide work of [Student Name] submitted in partial fulfillment of the requirements for the degree of Bachelor of Technology.

## Acknowledgement
I express my sincere gratitude to [Guide Name] and the Department of [Department Name] for their support and guidance.

## Abstract
This project presents a modular Big Data Analytics platform built on Apache Spark (PySpark 4.3.0), Apache Parquet, DuckDB (2.0.1), SQLite, Scikit-learn, Plotly, and Streamlit (1.68.0) to process the GDELT 1.0 Reduced Event Dataset (`GDELT.MASTERREDUCEDV2.TXT`, 6.13 GB, 87,298,046 records, 1979–2013). Using a resource-aware local Windows 11 CPU-only environment (15.73 GiB RAM), the platform ingests 87,297,400 valid records (quarantining 646 malformed rows in 1,289.06s), cleans 86,487,552 records (322.09s), performs distributed CAMEO/actor/geospatial aggregations, benchmarks structured-event topic modelling (NMF, MiniBatchKMeans, LDA) on a 10,000-row sample, detects significant/anomalous event patterns, and serves an interactive 7-page Streamlit dashboard backed by zero-copy DuckDB views.

**Keywords:** Big Data Analytics, PySpark, GDELT, Parquet, DuckDB, Topic Modelling, Event Discovery, Streamlit.

---

## Chapter 1 — Introduction
### 1.1 Background & Motivation
Global event datasets such as GDELT record millions of structured geopolitical interactions across decades. Processing 87.3 million records on a single consumer laptop requires distributed, out-of-core engines like Apache Spark and columnar formats like Parquet.
### 1.2 Problem Statement & Objectives
Design a reproducible, resource-aware Big Data pipeline that ingests, cleans, enriches, models, stores, and visualizes 87.3M structured GDELT events without exhausting 15.73 GiB RAM.

## Chapter 2 — Dataset and Problem Analysis
`GDELT.MASTERREDUCEDV2.TXT` (6,581,409,407 bytes, 87,298,046 data rows, 17 tab-delimited UTF-8 columns: `Date`, `Source`, `Target`, `CAMEOCode`, `NumEvents`, `NumArts`, `QuadClass`, `Goldstein`, `SourceGeoType/Lat/Long`, `TargetGeoType/Lat/Long`, `ActionGeoType/Lat/Long`).
**Critical Limitation:** This is a structured event dataset, **not** raw news article text or headlines. `Goldstein` (-10 to +10) is an event-level cooperation/conflict indicator, not article sentiment.

## Chapter 3 — System Requirements and Technology Stack
- **OS & Hardware:** Windows 11 (64-bit), ~15.73 GiB RAM, Intel Iris Xe (CPU-only, no NVIDIA GPU).
- **Runtime & Libraries:** Python 3.12.8, OpenJDK 17.0.20.1, PySpark 4.3.0, Pandas 3.1.2, NumPy 2.5.5, PyArrow 26.0.1, Scikit-learn 1.10.0, DuckDB 2.0.1, SQLite, Plotly 7.2.0, Streamlit 1.68.0.

## Chapter 4 — System Architecture and Methodology
The 11-stage modular architecture (`src/config`, `spark_engine`, `ingestion`, `cleaning`, `semantic`, `analytics`, `topic_modeling`, `event_discovery`, `benchmarking`, `storage`, `dashboard`) separates heavy Spark batch processing from lightweight DuckDB/Streamlit serving.

## Chapter 5 — Big Data Ingestion and Preprocessing
- **Stage 3 Ingestion:** PySpark `PERMISSIVE` TSV reader with explicit 17-column schema (`CAMEOCode` as `StringType` to preserve leading zeros). Accounted for all 87,298,046 rows: `87,297,400` valid/padded + `646` quarantined in `1,289.06s` (`67,721.9 rec/s`).
- **Stage 4 Cleaning:** `date_cleaner.py` (`try_to_date`), `actor_cleaner.py`, `event_cleaner.py`, `geo_cleaner.py`. Retained `86,487,552` cleaned records (`809,848` removed) in `322.09s` as Year-partitioned Snappy Parquet.

## Chapter 6 — Exploratory Data Analysis
Generated 7 distributed EDA CSVs (`yearly_event_counts.csv`, `monthly_event_counts.csv`, `quadclass_distribution.csv`, `cameo_distribution.csv`, `top_source_actors.csv`, `top_target_actors.csv`, `actor_interactions.csv`) and 5 Plotly HTML charts under `reports/eda/`.

## Chapter 7 — Structured Event Intelligence and NLP Techniques
- **Full-Dataset Spark Aggregations (86.5M rows):** `event_category_counts.csv` (24 rows across 21 CAMEO root codes, including 4 unmapped rows), `actor_interactions.csv` (500 top edges), `actor_centrality.csv` (105 actors), `temporal_cameo_trends.csv` (730 rows).
- **5,000-Row Semantic Benchmark:** TF-IDF (`5,000 × 2,000`) + MiniBatchKMeans (`k=8`) in `29.8s` (Silhouette `0.1135`, Davies-Bouldin `2.0539`, Calinski-Harabasz `1244.34` — indicating weak cluster separation).

## Chapter 8 — Topic Modelling and Semantic Analysis
Compared MiniBatchKMeans (`Silhouette=0.1865` at `k=4`), NMF (`reconstruction_err` `63.08 → 59.39`), and LDA (`perplexity` `107.39 → 96.72`) on a 5,000-row sample.
**Sample Limitation:** The Stage 6 pipeline (`--sample-limit 10000 --n-topics 6`) assigned 10,000 records (`3193, 2522, 1377, 1298, 858, 752`) from the first Parquet partition (`Year=2013` only); it is not representative of 1979–2013.

## Chapter 9 — Event Discovery and Advanced Analytics
Implemented 6 modules (`src/event_discovery/`): `event_detection.py` (730 rows), `emerging_patterns.py` (730 rows), `actor_intelligence.py` (105 rows), `anomaly_detection.py` (Isolation Forest, 730 rows), `event_relationships.py` (72 rows) on Stage 5 aggregates, plus `geospatial_intelligence.py` (500 1°-grid hotspots) executed via Spark on the 86.5M cleaned Parquet dataset.

## Chapter 10 — Storage and Database Architecture
Hybrid storage: Year-partitioned Snappy Parquet (`gdelt_cleaned.parquet/`), DuckDB (`analytics.duckdb`, 13 zero-copy views + 8 bounded `vw_*` dashboard views), and SQLite (`metadata.sqlite`, 13 entries in `dataset_registry` and `table_registry`; `pipeline_runs` and `data_lineage` currently 0 rows).

## Chapter 11 — Interactive Dashboard
7-page Streamlit application (`src/dashboard/app.py`): Executive Overview, Temporal Event Intelligence, Event Categories & CAMEO, Actor Network Intelligence, Geographic Event Intelligence, Topic Modelling & Semantics, and Event Discovery & Anomalies. Uses `st.cache_data(ttl=300)` and bounded parameterized DuckDB queries. Verified HTTP 200 launch.

## Chapter 12 — Testing and Validation
Full `pytest -q` regression suite: **45 passed, 0 failed, 0 skipped, 61 warnings in 118.99s** (including 3 Stage 11 synthetic end-to-end integration tests). All 5 checked DuckDB views match source CSVs 100%.

## Chapter 13 — Results and Discussion
Full-dataset Spark pipelines processed 87.3M raw / 86.5M cleaned records reliably on a 15.73 GiB CPU laptop. Sample-based topic modelling and unexecuted Stage 8 scalability benchmarks are clearly separated from full-data results.

## Chapter 14 — Limitations and Future Work
- **Limitations:** Structured events only (no article text); Stage 6 10k-sample (2013-only); Stage 8 benchmarks unit-tested but not executed across all configurations; `pipeline_runs`/`data_lineage` empty; HTTP 200 launch verified without interactive browser clicking.
- **Future Work:** Multi-year stratified topic sampling, automated SQLite run/lineage logging, Stage 8 full benchmark execution, and integration of a raw news-text corpus.

## Chapter 15 — Conclusion
The platform demonstrates an end-to-end, reproducible, resource-aware Big Data Analytics architecture capable of processing 87.3M GDELT events on consumer hardware.

## References (IEEE)
[1] K. Leetaru and P. A. Schrodt, "GDELT: Global Data on Events, Location, and Tone, 1979–2012," *ISA Annual Convention*, 2013.  
[2] M. Zaharia et al., "Apache Spark: A Unified Engine for Big Data Processing," *Communications of the ACM*, vol. 59, no. 11, pp. 56–65, 2016.  
[3] M. Raasveldt and H. Mühleisen, "DuckDB: an Embeddable Analytical Database," *Proc. ACM SIGMOD*, 2019.  
[4] F. Pedregosa et al., "Scikit-learn: Machine Learning in Python," *JMLR*, vol. 12, pp. 2825–2830, 2011.

## Appendices
- **Appendix A:** 17-column GDELT schema (`Date` through `ActionGeoLong`).
- **Appendix B:** Key commands (`scripts.run_ingestion`, `scripts.run_cleaning`, `scripts.run_eda`, `scripts.run_stage5_pipeline`, `scripts.run_stage6_pipeline`, `scripts.run_stage7_pipeline`, `scripts.run_stage9_pipeline`, `streamlit run src/dashboard/app.py`, `pytest -q`).
