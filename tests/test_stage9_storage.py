"""Unit tests for Stage 9 DuckDB + SQLite analytical storage."""

from pathlib import Path
import pandas as pd
from src.storage.duckdb_manager import DuckDBManager
from src.storage.sqlite_manager import SQLiteMetadataManager
from src.storage.table_catalog import query_yearly_trends


def test_duckdb_csv_and_parameterized_query(tmp_path: Path):
    csv_path = tmp_path / "yearly.csv"
    pd.DataFrame([{"Year": 2000, "record_count": 100}, {"Year": 2005, "record_count": 200}]).to_csv(csv_path, index=False)

    duck = DuckDBManager(tmp_path / "test.duckdb")
    duck.register_csv_view("vw_yearly_trends", csv_path)
    res = query_yearly_trends(duck, 2001, 2010)
    assert len(res) == 1
    assert res.iloc[0]["Year"] == 2005
    duck.close()


def test_sqlite_metadata_and_lineage(tmp_path: Path):
    meta = SQLiteMetadataManager(tmp_path / "meta.sqlite")
    meta.register_dataset("ds_1", "yearly_event_summary", "Stage 4", "data/processed/eda/yearly.csv", "csv", 35)
    meta.register_dataset("ds_1", "yearly_event_summary", "Stage 4", "data/processed/eda/yearly.csv", "csv", 36)  # idempotent
    meta.record_lineage("lin_1", "yearly_event_summary", "gdelt_cleaned.parquet", "groupBy(Year)", "Stage 4")

    cnt = meta.conn.execute("SELECT record_count FROM dataset_registry WHERE dataset_id='ds_1'").fetchone()[0]
    assert cnt == 36
    meta.close()
