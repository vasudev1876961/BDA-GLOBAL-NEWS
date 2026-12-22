"""Reusable Apache Spark session factory for local CPU execution."""

import os
import sys
from typing import Optional
from pyspark.sql import SparkSession

from src.config.logging_config import get_logger
from src.config.settings import DEFAULT_SPARK_CONFIG, TEMP_DATA_DIR, SparkConfig

logger = get_logger(__name__)


class SparkSessionManager:
    """Manages a singleton SparkSession with resource-aware configuration."""

    _session: Optional[SparkSession] = None

    @classmethod
    def get_session(
        cls,
        config: SparkConfig = DEFAULT_SPARK_CONFIG,
        driver_memory: Optional[str] = None,
        shuffle_partitions: Optional[int] = None,
    ) -> SparkSession:
        """Return an active SparkSession or create one with the given settings."""
        if cls._session is not None:
            return cls._session

        TEMP_DATA_DIR.mkdir(parents=True, exist_ok=True)
        os.environ["PYSPARK_PYTHON"] = sys.executable
        os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
        default_hadoop = r"C:\Users\vasud\OneDrive\Desktop\BDA\tools\hadoop"
        if "HADOOP_HOME" not in os.environ and os.path.isdir(default_hadoop):
            os.environ["HADOOP_HOME"] = default_hadoop
            os.environ["PATH"] = os.path.join(default_hadoop, "bin") + os.pathsep + os.environ.get("PATH", "")
        mem = driver_memory or config.driver_memory
        parts = shuffle_partitions or config.shuffle_partitions

        try:
            builder = (
                SparkSession.builder.appName(config.app_name)
                .master(config.master)
                .config("spark.driver.memory", mem)
                .config("spark.driver.host", "127.0.0.1")
                .config("spark.driver.bindAddress", "127.0.0.1")
                .config("spark.sql.shuffle.partitions", str(parts))
                .config("spark.sql.adaptive.enabled", str(config.adaptive_enabled).lower())
                .config("spark.sql.parquet.compression.codec", config.parquet_compression)
                .config("spark.ui.enabled", str(config.ui_enabled).lower())
                .config("spark.local.dir", str(TEMP_DATA_DIR))
            )
            session = builder.getOrCreate()
            session.sparkContext.setLogLevel(config.log_level)
            cls._session = session
            logger.info(
                "SparkSession initialized | version=%s | master=%s | driver_memory=%s | shuffle_partitions=%s",
                session.version,
                config.master,
                mem,
                parts,
            )
            return session
        except Exception as exc:
            logger.error("Failed to initialize SparkSession: %s", exc)
            raise

    @classmethod
    def stop_session(cls) -> None:
        """Gracefully stop the active SparkSession if running."""
        if cls._session is not None:
            try:
                cls._session.stop()
                logger.info("SparkSession stopped cleanly.")
            finally:
                cls._session = None
