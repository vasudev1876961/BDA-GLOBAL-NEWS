# Workspace Environment Report

## 1. Operating System & Hardware
- **OS**: Microsoft Windows 11 Home Single Language (Version `10.0.22621`, 64-bit)
- **Total RAM**: 16,496,120 KB (~15.73 GiB)
- **Free RAM (at inspection)**: 4,466,196 KB (~4.26 GiB)
- **Disk Space (C:)**: 69,730,115,584 bytes (~64.94 GiB free)
- **GPU**: `Intel(R) Iris(R) Xe Graphics` (Driver `32.0.101.6874`)
- **NVIDIA GPU / CUDA**: **Not detected** (`nvidia-smi` not present; no NVIDIA adapter in `Win32_VideoController`). All processing must target CPU execution.

## 2. Software & Runtime
- **Python**: `3.12.8`
- **Java**: `OpenJDK 17.0.20.1` (LTS, 64-Bit Server VM) — compatible with PySpark
- **Apache Spark**: Not installed globally on `PATH` (will be installed via `pyspark` in a local `.venv`)
- **Virtual Environments**: None currently in workspace

## 3. Resource Constraints & Recommendations
- With ~15.73 GiB total RAM (~4.26 GiB free at inspection) and no NVIDIA GPU, Spark local mode should be configured conservatively (e.g., `spark.driver.memory` = `4g`–`6g`, `spark.sql.shuffle.partitions` = `16`–`32`) and heavy datasets must be processed via Spark streaming/partitioned Parquet rather than Pandas.
