"""CLI to initialize Stage 9 DuckDB + SQLite analytical storage and register datasets."""

import time
from src.storage.duckdb_manager import DuckDBManager
from src.storage.sqlite_manager import SQLiteMetadataManager
from src.storage.table_catalog import create_dashboard_views, query_yearly_trends, register_all_datasets


def main() -> None:
    t0 = time.perf_counter()
    duck = DuckDBManager()
    meta = SQLiteMetadataManager()
    try:
        reg = register_all_datasets(duck, meta, include_full_parquet_view=True)
        create_dashboard_views(duck)
        trends = query_yearly_trends(duck, 2000, 2013)
        elapsed = round(time.perf_counter() - t0, 3)
        print(f"Stage 9 storage initialized in {elapsed}s | registered={len(reg)} datasets | 2000-2013 trend rows={len(trends)}")
    finally:
        duck.close()
        meta.close()


if __name__ == "__main__":
    main()
