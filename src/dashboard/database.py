"""Read-only DuckDB and SQLite connection helpers for the Streamlit dashboard."""

import sqlite3
from pathlib import Path
from typing import Any, List, Optional
import duckdb
import pandas as pd

from src.storage.storage_config import DUCKDB_PATH, SQLITE_PATH


def check_storage_ready(
    duck_path: Path = DUCKDB_PATH,
    sqlite_path: Path = SQLITE_PATH,
) -> tuple[bool, str]:
    """Verify that Stage 9 DuckDB and SQLite files exist."""
    if not duck_path.exists():
        return False, f"Missing DuckDB file: {duck_path}. Run `python -m scripts.run_stage9_pipeline` first."
    if not sqlite_path.exists():
        return False, f"Missing SQLite metadata file: {sqlite_path}."
    return True, "OK"


def run_duckdb_query(
    sql: str,
    params: Optional[List[Any]] = None,
    duck_path: Path = DUCKDB_PATH,
) -> pd.DataFrame:
    """Execute a read-only parameterized DuckDB query and return a DataFrame."""
    if not duck_path.exists():
        raise FileNotFoundError(f"DuckDB file not found: {duck_path}")
    con = duckdb.connect(str(duck_path), read_only=True)
    try:
        if params:
            return con.execute(sql, params).df()
        return con.execute(sql).df()
    finally:
        con.close()


def run_sqlite_query(
    sql: str,
    sqlite_path: Path = SQLITE_PATH,
) -> pd.DataFrame:
    """Execute a read-only SQLite metadata query."""
    if not sqlite_path.exists():
        return pd.DataFrame()
    con = sqlite3.connect(f"file:{sqlite_path}?mode=ro", uri=True)
    try:
        return pd.read_sql_query(sql, con)
    finally:
        con.close()
