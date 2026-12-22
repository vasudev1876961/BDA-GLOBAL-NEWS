# Stage 10 Execution Guide (Windows PowerShell)

```powershell
# 1. Activate environment
.\.venv\Scripts\Activate.ps1

# 2. Launch Streamlit dashboard
streamlit run src/dashboard/app.py
```
- **URL**: `http://localhost:8501`
- **Stop Server**: Press `Ctrl+C` in PowerShell.
- **Prerequisite**: `data/storage/stage9/analytics.duckdb` and `metadata.sqlite` must exist (run `python -m scripts.run_stage9_pipeline` if missing).
