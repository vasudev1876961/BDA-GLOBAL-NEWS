# Ingestion Design Report

## 1. Ingestion Architecture
- **Source**: `GDELT.MASTERREDUCEDV2.TXT` (6.13 GB, 87,298,046 data rows, UTF-8, tab-delimited).
- **Reader**: `src/ingestion/tsv_reader.py` using PySpark `spark.read.format("csv")` with `sep="\t"`, `header=true`, `mode="PERMISSIVE"`, and `columnNameOfCorruptRecord="_corrupt_record"`.
- **Schema**: `src/ingestion/schema.py` defines an explicit 17-column `GDELT_RAW_SCHEMA` (`Date` and `CAMEOCode` kept as `StringType` to preserve leading zeros and defer date parsing to Stage 4).

## 2. Short & Malformed Row Handling
`src/ingestion/validation.py` classifies rows into three buckets:
1. **Valid 17-Column Rows**: `_corrupt_record IS NULL`, all 8 core fields non-null, and `Date` matches `^\d{8}$`.
2. **Short-Row Padded Records**: `_corrupt_record IS NOT NULL`, tab-split field count `< 17` (missing trailing geo fields), and all 8 core fields + `Date` parsed cleanly. Safely retained with trailing nulls.
3. **Malformed (Quarantined) Records**: Too many fields (`> 17`), invalid `Date`, or invalid/missing core numeric fields. Written to `data/quarantine/` with `malformed_reason`.

## 3. Parquet Storage Strategy
- **Format**: Apache Parquet with Snappy compression (`data/intermediate/gdelt_ingested.parquet`).
- **Partitioning**: Partitioned by `Year` (`substring(Date, 1, 4)`), retaining the original `Date` column. Configurable via `--no-partition`.

## 4. Manual Execution Commands (Windows PowerShell)
```powershell
# 1. Activate environment
.\.venv\Scripts\Activate.ps1

# 2. Run ingestion unit tests
python -m pytest tests/test_ingestion_schema.py tests/test_tsv_reader.py tests/test_ingestion_validation.py -v

# 3. Run synthetic smoke test
python -m scripts.run_ingestion_smoke_test

# 4. Run full 87.3M-record ingestion (manual execution)
python -m scripts.run_ingestion --driver-memory 4g --shuffle-partitions 16
```
