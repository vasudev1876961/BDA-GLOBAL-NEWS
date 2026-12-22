# Data Quality Report

## 1. Ingestion Baseline (Verified Full Dataset)
- **Source**: `data/intermediate/gdelt_ingested.parquet/`
- **Valid/Padded Records**: `87,297,400`
- **Quarantined Records**: `646` (saved in `data/quarantine/`)
- **Missing Values (from Stage 3 Ingestion Metrics)**:
  - `Date`, `Source`, `Target`, `CAMEOCode`, `NumEvents`, `NumArts`, `QuadClass`, `Goldstein`: `0` missing (`0.00%`)
  - `SourceGeoType`: `5,414,830` missing | `SourceGeoLat/Long`: `5,417,737` missing
  - `TargetGeoType`: `4,230,694` missing | `TargetGeoLat/Long`: `4,233,424` missing

## 2. Cleaning Rules Implemented (`src/cleaning/`)
- **Date (`date_cleaner.py`)**: Uses Spark `try_to_date(Date, 'yyyyMMdd')` to derive `EventDate`, `Year`, `Month`, `Quarter`, `DayOfWeek`, and `is_valid_date` while preserving `Date`.
- **Actors (`actor_cleaner.py`)**: Trims whitespace on `Source` and `Target`; sets `is_valid_actors` without fabricating missing actor names.
- **Events (`event_cleaner.py`)**: Preserves `CAMEOCode` leading zeros; flags `is_valid_cameo`, `is_valid_counts` (`> 0`), `is_valid_quadclass` (`1..4`), and `is_valid_goldstein` (`-10..10`).
- **Geography (`geo_cleaner.py`)**: Flags `has_valid_source_geo`, `has_valid_target_geo`, and `has_valid_action_geo` (`lat` in `[-90, 90]`, `lon` in `[-180, 180]`) without dropping rows with missing optional coordinates.

## 3. Execution Status
- Unit & synthetic integration tests: **Executed** (`tests/test_data_quality.py`, `test_date_cleaner.py`, `test_event_cleaner.py`, `test_geo_cleaner.py`, `test_cleaning_pipeline.py`).
- Full 87.3M-record profiling & cleaning: **Pending manual execution** via `scripts/run_data_quality.py` and `scripts/run_cleaning.py`.
