# Stage 5 Initial Audit

## 1. Current Architecture & Data
- **Cleaned Dataset**: `data/processed/gdelt_cleaned.parquet/` (`86,487,552` records, Snappy Parquet, partitioned by `Year`).
- **EDA Outputs**: `data/processed/eda/` (7 CSV summary tables) and `reports/eda/` (5 Plotly HTML charts).
- **CAMEO / Actor Dictionaries**: None present locally; `src/semantic/cameo_dictionary.py` will provide the standard CAMEO 20-root-code taxonomy and QuadClass labels.

## 2. Constraints & Plan
- **Hardware**: CPU-only (Intel Iris Xe), ~15.73 GiB RAM.
- **No Raw Text**: Structured GDELT events only. All text representations are explicitly labeled as *generated structured-event descriptions*.
- **Plan**: Implement `src/semantic/` (CAMEO enrichment, TF-IDF, cosine similarity, MiniBatchKMeans clustering) and `src/analytics/` (category, actor network, temporal semantic analytics), plus CLI scripts with `--sample-limit` defaults.
