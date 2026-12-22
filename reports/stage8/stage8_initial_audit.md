# Stage 8 Initial Audit

## 1. Recovered Historical Full-Data Baselines
- **Stage 3 Ingestion** (`reports/ingestion_metrics.json`):
  - Source records: `87,298,046` | Valid/padded: `87,297,400` | Quarantined: `646`
  - Duration: `1,289.06 s` | Throughput: `67,721.89 rec/s`
- **Stage 4 Cleaning**:
  - Input: `87,297,400` | Output: `86,487,552` | Removed: `809,848`
  - Duration: `322.09 s`

## 2. Stage 8 Benchmarking Architecture (`src/benchmarking/`)
- `benchmark_utils.py`: Throughput, retention %, and compression ratio helpers.
- `resource_monitor.py`: Lightweight `psutil` process RSS, CPU %, and elapsed time monitor.
- `pipeline_benchmark.py`: Historical end-to-end stage runtime summary.
- `spark_scalability.py`: Controlled sample-size Spark aggregation benchmarks (`100k`, `500k`, `1M`, etc.).
- `partition_benchmark.py`: Shuffle partition (`4, 8, 16, 32`) comparison.
- `parquet_benchmark.py`: Parquet codec (`snappy`, `gzip`) write/read/size comparison.
- `benchmark_visualizations.py`: Plotly HTML charts under `reports/stage8/visualizations/`.
