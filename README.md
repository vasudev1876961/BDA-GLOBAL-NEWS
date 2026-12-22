# Global News Intelligence & Event Discovery Platform

Distributed Event Detection, Topic Evolution, and Geospatial Narrative Analysis using Apache Spark (PySpark) on the GDELT 1.0 Reduced Event Dataset (`GDELT.MASTERREDUCEDV2.TXT`, 87.3M records).

## Environment Requirements
- **OS**: Windows 11 (64-bit)
- **Python**: 3.12.8
- **Java**: OpenJDK 17 (LTS)

## Setup & Activation (Windows PowerShell)
```powershell
# 1. Run automated setup (creates .venv, installs pinned dependencies, runs Spark tests)
.\scripts\setup_environment.ps1

# 2. Or activate manually
.\.venv\Scripts\Activate.ps1

# 3. Run Spark verification tests
python -m pytest tests/test_spark_session.py -v

# 4. Deactivate when done
deactivate
```

## Stage 3: Data Ingestion
```powershell
# Run ingestion unit tests
.\.venv\Scripts\python.exe -m pytest tests/test_ingestion_schema.py tests/test_tsv_reader.py tests/test_ingestion_validation.py -v

# Run synthetic smoke test
.\.venv\Scripts\python.exe -m scripts.run_ingestion_smoke_test

# Run full 87.3M-record ingestion manually
.\.venv\Scripts\python.exe -m scripts.run_ingestion --driver-memory 4g --shuffle-partitions 16
```

## Stage 10: Interactive Streamlit Dashboard
```powershell
.\.venv\Scripts\Activate.ps1
streamlit run src/dashboard/app.py
```

# BDA-GLOBAL-NEWS
