# Environment Setup Report

## 1. Verified Runtime & Hardware
- **OS**: Microsoft Windows 11 Home Single Language (64-bit, Build 22621)
- **Python**: `3.12.8` (inside `.venv\Scripts\python.exe`)
- **Java**: `OpenJDK 17.0.20.1` (LTS, 64-Bit Server VM)
- **PySpark**: `4.3.0`
- **CPU/GPU**: CPU-only execution (`Intel(R) Iris(R) Xe Graphics`; no NVIDIA CUDA)
- **RAM**: ~15.73 GiB total

## 2. Installed Foundation Dependencies (`requirements.txt`)
- `pyspark==4.3.0`
- `pandas==3.1.2`
- `numpy==2.5.5`
- `pyarrow==26.0.1`
- `psutil==7.2.2`
- `pytest==9.2.0`

## 3. Spark Configuration (`src/config/settings.py`)
- **Master**: `local[4]`
- **Driver Memory**: `2g` (configurable)
- **Shuffle Partitions**: `16` (configurable)
- **Adaptive Query Execution**: `true`
- **Parquet Compression**: `snappy`
- **Log Level**: `WARN`

## 4. Compatibility Issues & Resolutions
1. **Python Worker Version Mismatch**: Spark initially attempted to launch Windows Store Python 3.9 on `PATH`, causing a `KeyError` in `pyspark.zip`. **Fix**: Set `PYSPARK_PYTHON` and `PYSPARK_DRIVER_PYTHON` to `sys.executable` in `src/spark_engine/spark_session.py`.
2. **Windows `HADOOP_HOME` / `winutils.exe`**: Parquet writes on Windows failed with `HADOOP_HOME and hadoop.home.dir are unset`. **Fix**: Detected existing `C:\Users\vasud\OneDrive\Desktop\BDA\tools\hadoop\bin\winutils.exe` and configured `HADOOP_HOME` and `PATH` in `src/spark_engine/spark_session.py`.

## 5. Test Execution Results (`tests/test_spark_session.py`)
- `test_spark_initialization`: **PASSED**
- `test_dataframe_operations`: **PASSED**
- `test_spark_sql`: **PASSED**
- `test_parquet_roundtrip`: **PASSED**
- `test_resource_monitoring`: **PASSED**
- **Summary**: `5 passed, 1 warning in 56.97s` (warning: PySpark notes `pandas >= 3.0.0` is newer than its tested baseline).
