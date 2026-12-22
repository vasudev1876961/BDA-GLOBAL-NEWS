"""SQLite metadata, dataset registry, pipeline runs, and data lineage manager."""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from src.storage.storage_config import SQLITE_PATH


class SQLiteMetadataManager:
    """Manages operational metadata tables in SQLite with transactions and primary keys."""

    def __init__(self, db_path: Path = SQLITE_PATH) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self._init_schema()

    def _init_schema(self) -> None:
        with self.conn:
            self.conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS dataset_registry (
                    dataset_id TEXT PRIMARY KEY,
                    dataset_name TEXT NOT NULL,
                    source_stage TEXT NOT NULL,
                    source_path TEXT NOT NULL,
                    storage_format TEXT NOT NULL,
                    record_count INTEGER,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS table_registry (
                    table_name TEXT PRIMARY KEY,
                    storage_location TEXT NOT NULL,
                    storage_format TEXT NOT NULL,
                    record_count INTEGER,
                    registered_at TEXT NOT NULL,
                    last_refreshed TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS pipeline_runs (
                    run_id TEXT PRIMARY KEY,
                    stage TEXT NOT NULL,
                    execution_mode TEXT NOT NULL,
                    status TEXT NOT NULL,
                    runtime_seconds REAL,
                    completed_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS data_lineage (
                    lineage_id TEXT PRIMARY KEY,
                    output_dataset TEXT NOT NULL,
                    input_dataset TEXT NOT NULL,
                    transformation_name TEXT NOT NULL,
                    source_stage TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )

    def register_dataset(
        self,
        dataset_id: str,
        dataset_name: str,
        source_stage: str,
        source_path: str,
        storage_format: str,
        record_count: Optional[int] = None,
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO dataset_registry (dataset_id, dataset_name, source_stage, source_path, storage_format, record_count, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(dataset_id) DO UPDATE SET
                    record_count=excluded.record_count,
                    source_path=excluded.source_path
                """,
                (dataset_id, dataset_name, source_stage, source_path, storage_format, record_count, now),
            )
            self.conn.execute(
                """
                INSERT INTO table_registry (table_name, storage_location, storage_format, record_count, registered_at, last_refreshed)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(table_name) DO UPDATE SET
                    record_count=excluded.record_count,
                    last_refreshed=excluded.last_refreshed
                """,
                (dataset_name, source_path, storage_format, record_count, now, now),
            )

    def record_lineage(
        self,
        lineage_id: str,
        output_dataset: str,
        input_dataset: str,
        transformation_name: str,
        source_stage: str,
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        with self.conn:
            self.conn.execute(
                """
                INSERT OR REPLACE INTO data_lineage (lineage_id, output_dataset, input_dataset, transformation_name, source_stage, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (lineage_id, output_dataset, input_dataset, transformation_name, source_stage, now),
            )

    def close(self) -> None:
        self.conn.close()
