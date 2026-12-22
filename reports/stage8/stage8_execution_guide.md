# Stage 8 Execution Guide (Windows PowerShell)

```powershell
# 1. Activate environment
.\.venv\Scripts\Activate.ps1

# 2. Run Stage 8 unit tests
python -m pytest tests/test_stage8_benchmarking.py -v

# 3. Run Stage 8 sample benchmarks (100k/250k scalability, partitions 4/8/16/32, snappy vs gzip)
python -m scripts.run_stage8_benchmark --sample-limit 100000 --scalability-sizes 100000 250000 --driver-memory 2g

# 4. Run larger scalability benchmark (manual execution)
python -m scripts.run_stage8_benchmark --sample-limit 500000 --scalability-sizes 100000 500000 1000000 --driver-memory 4g
```
