"""DuckDB embedded analytical SQL engine manager."""

from pathlib import Path
from typing import Any, List, Optional
import duckdb
import pandas as pd

from src.storage.storage_config import DUCKDB_PATH


class DuckDBManager:
    """Manages DuckDB connections, zero-copy Parquet/CSV views, and parameterized queries."""

    def __init__(self, db_path: Path = DUCKDB_PATH) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = duckdb.connect(str(self.db_path))

    def register_parquet_view(self, view_name: str, parquet_dir: Path) -> None:
        """Register a Parquet directory as a zero-copy DuckDB view."""
        glob_path = str(parquet_dir / "**" / "*.parquet").replace("\\", "/")
        self.conn.execute(
            f"CREATE OR REPLACE VIEW {view_name} AS SELECT * FROM read_parquet('{glob_path}', hive_partitioning=true)"
        )

    def register_csv_view(self, view_name: str, csv_path: Path) -> None:
        """Register a CSV file as a DuckDB view."""
        norm_path = str(csv_path).replace("\\", "/")
        self.conn.execute(
            f"CREATE OR REPLACE VIEW {view_name} AS SELECT * FROM read_csv_auto('{norm_path}', header=true)"
        )

    def query_df(self, sql: str, params: Optional[List[Any]] = None) -> pd.DataFrame:
        """Execute a parameterized SQL query and return a Pandas DataFrame."""
        if params:
            return self.conn.execute(sql, params).df()
        return self.conn.execute(sql).df()

    def close(self) -> None:
        self.conn.close()
