# Stage 5 Execution Validation Report

## 1. Execution Scope
- **Full-Dataset Spark Aggregations (`scripts.run_stage5_pipeline --sample-limit 0`)**: **Executed** on all **86,487,552** cleaned records (`stage5_run_summary.json` confirms `sample_limit: 0`).
- **TF-IDF + MiniBatchKMeans Benchmark (`scripts.run_semantic_benchmark --sample-limit 5000`)**: **Executed** on a **5,000-row** sample.
- **Event Similarity (`top_k_similar_events`)**: **Implemented & unit-tested** (`tests/test_event_similarity.py`), not executed on the full 86.5M dataset.

## 2. Generated Outputs & Record Counts
| File | Format | Records / Size | Scope |
|---|---|---|---|
| `data/processed/stage5/event_category_counts.csv` | CSV | 24 rows (1,704 B) | Full (86,487,552 records summed) |
| `data/processed/stage5/actor_interactions.csv` | CSV | 500 rows (20,609 B) | Full (Top 500 edges) |
| `data/processed/stage5/actor_centrality.csv` | CSV | 105 rows (3,307 B) | Full (105 unique actors in top 500 edges) |
| `data/processed/stage5/temporal_cameo_trends.csv` | CSV | 730 rows (38,825 B) | Full (1979–2013 yearly trends) |
| `reports/stage5/stage5_run_summary.json` | JSON | 63 B | Full run metadata |
| `reports/stage5/semantic_benchmark.json` | JSON | 261 B | 5,000-row sample benchmark |

## 3. CAMEO Mapping Coverage
- **Distinct CAMEO root codes observed**: 21
- **Category-QuadClass rows**: 24 (of which 4 rows are `Unmapped CAMEO event`).

## 4. Clustering & Benchmark Metrics (5,000-Row Sample)
- **Duration**: `29.8s` | **RAM Used**: `74.4%`
- **TF-IDF Matrix Shape**: `(5000, 2000)`
- **MiniBatchKMeans (`k=8`)**:
  - Silhouette Score: `0.1135`
  - Davies-Bouldin Score: `2.0539`
  - Calinski-Harabasz Score: `1244.34`

## 5. Unit Test Results
- **7 passed, 1 warning in 49.18s** (`test_cameo_dictionary.py`, `test_semantic_enrichment.py`, `test_event_similarity.py`, `test_event_clustering.py`, `test_actor_network_analytics.py`, `test_temporal_semantic_analytics.py`).
- **Missing/Empty Files**: None. All 6 output/report files are non-empty and valid.
