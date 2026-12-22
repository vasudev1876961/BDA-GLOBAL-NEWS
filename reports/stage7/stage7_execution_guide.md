# Stage 7 Execution Guide (Windows PowerShell)

```powershell
# 1. Activate environment
.\.venv\Scripts\Activate.ps1

# 2. Run Stage 7 unit tests
python -m pytest tests/test_stage7_event_discovery.py -v

# 3. Run Stage 7 pipeline (10,000-row geo sample + full Stage 5 aggregates)
python -m scripts.run_stage7_pipeline --sample-limit 10000 --driver-memory 2g

# 4. Run Stage 7 pipeline with FULL 86.5M-row Spark geo aggregation (manual execution)
python -m scripts.run_stage7_pipeline --sample-limit 0 --driver-memory 4g
```
