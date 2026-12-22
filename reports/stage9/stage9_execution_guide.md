# Stage 9 Execution Guide (Windows PowerShell)

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest tests/test_stage9_storage.py -v
python -m scripts.run_stage9_pipeline
```
