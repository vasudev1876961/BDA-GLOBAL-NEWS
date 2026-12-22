# Stage 5 Execution Guide (Windows PowerShell)

```powershell
# 1. Activate environment
.\.venv\Scripts\Activate.ps1

# 2. Run Stage 5 unit tests
python -m pytest tests/test_cameo_dictionary.py tests/test_semantic_enrichment.py tests/test_event_similarity.py tests/test_event_clustering.py tests/test_actor_network_analytics.py tests/test_temporal_semantic_analytics.py -v

# 3. Run TF-IDF + MiniBatchKMeans sample benchmark (5,000 rows)
python -m scripts.run_semantic_benchmark --sample-limit 5000 --clusters 8

# 4. Run Stage 5 analytics on a 10,000-row sample (default safe mode)
python -m scripts.run_stage5_pipeline --sample-limit 10000 --driver-memory 4g

# 5. Run Stage 5 Spark aggregations on the FULL 86.5M dataset (manual execution)
python -m scripts.run_stage5_pipeline --sample-limit 0 --driver-memory 4g
```
