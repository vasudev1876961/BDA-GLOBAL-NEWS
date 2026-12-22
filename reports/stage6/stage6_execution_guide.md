# Stage 6 Execution Guide (Windows PowerShell)

```powershell
# 1. Activate environment
.\.venv\Scripts\Activate.ps1

# 2. Run Stage 6 unit tests
python -m pytest tests/test_topic_models.py tests/test_topic_interpreter.py tests/test_topic_evolution.py tests/test_topic_geography.py tests/test_topic_actor_network.py tests/test_topic_similarity.py -v

# 3. Run topic model comparison on 5,000-row sample
python -m scripts.run_topic_model_comparison --sample-limit 5000 --k-values 4 6 8

# 4. Run Stage 6 pipeline on 10,000-row safe sample (generates profiles, evolution, geo grid, actor edges, Plotly HTMLs)
python -m scripts.run_stage6_pipeline --sample-limit 10000 --n-topics 6
```
