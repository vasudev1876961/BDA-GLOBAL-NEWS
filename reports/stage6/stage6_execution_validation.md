# Stage 6 Execution Validation Report

## 1. Execution Scope
- **5,000-Row Topic Model Comparison (`scripts.run_topic_model_comparison`)**: **Executed** (`k=4, 6, 8` across `MiniBatchKMeans`, `NMF`, `LDA`).
- **10,000-Row Stage 6 Pipeline (`scripts.run_stage6_pipeline`)**: **Executed** (`n_topics=6`, NMF).
- **Full 86.5M-Record Topic Modelling**: **Not executed** (sample-only as designed).

## 2. Output Verification (`data/processed/stage6/`)
| File | Rows | Status | Notes |
|---|---|---|---|
| `benchmarks/topic_model_comparison.csv` | 9 | Valid, non-empty | 3 models × 3 `k` values |
| `topic_profiles/topic_profiles.csv` | 6 | Valid, non-empty | Sums to **10,000** assigned records across topics `0–5` |
| `topic_evolution/topic_evolution.csv` | 6 | Valid, non-empty | Covers `Year=2013` only (due to `df.limit(10000)` reading first Parquet partition) |
| `topic_geography/topic_geo_grid.csv` | 3,154 | Valid, non-empty | Covers **9,845** geo-valid records across all 6 topics |
| `topic_actor_relationships/topic_actor_edges.csv` | 120 | Valid, non-empty | Top 20 `Source -> Target` edges × 6 topics |

## 3. Topic Distribution (10,000-Row Sample)
- `Topic 00 — Consult (Verbal Cooperation)`: `3,193` (mean Goldstein `2.807`)
- `Topic 02 — Coerce (Material Cooperation)`: `2,522` (mean Goldstein `-1.311`)
- `Topic 01 — Make public statement (Verbal Cooperation)`: `1,377` (mean Goldstein `0.022`)
- `Topic 05 — Disapprove (Verbal Conflict)`: `1,298` (mean Goldstein `-3.408`)
- `Topic 03 — Engage in diplomatic cooperation (Verbal Cooperation)`: `858` (mean Goldstein `4.454`)
- `Topic 04 — Express intent to cooperate (Verbal Cooperation)`: `752` (mean Goldstein `4.291`)

## 4. Visualizations & Tests
- **Visualizations (`reports/stage6/visualizations/`)**: `topic_distribution.html`, `topic_evolution.html`, `topic_similarity_heatmap.html` all generated and non-empty.
- **Unit Tests**: `6 passed in 8.37s`.
- **Stage 5 Outputs**: Unchanged.
- **Warnings**: PySpark `FutureWarning` for `pandas==3.1.2` remains benign (only small aggregated/sampled tables use `.toPandas()`).
