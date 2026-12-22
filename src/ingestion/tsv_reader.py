"""Distributed PySpark TSV reader for GDELT 1.0 Reduced Event Dataset."""

from pathlib import Path
from pyspark.sql import DataFrame, SparkSession

from src.config.logging_config import get_logger
from src.ingestion.schema import CORRUPT_RECORD_COLUMN, GDELT_READER_SCHEMA

logger = get_logger(__name__)


def read_gdelt_tsv(spark: SparkSession, input_path: Path) -> DataFrame:
    """Read a tab-delimited GDELT file using Spark's distributed CSV reader.

    Uses PERMISSIVE mode with `_corrupt_record` so that short rows (missing
    trailing fields) and genuinely malformed rows are captured rather than
    silently dropped.
    """
    if not input_path.exists():
        raise FileNotFoundError(f"Input dataset not found: {input_path}")

    logger.info("Reading TSV dataset from %s", input_path)
    df = (
        spark.read.format("csv")
        .option("sep", "\t")
        .option("header", "true")
        .option("encoding", "UTF-8")
        .option("mode", "PERMISSIVE")
        .option("columnNameOfCorruptRecord", CORRUPT_RECORD_COLUMN)
        .option("nullValue", "")
        .option("emptyValue", "")
        .schema(GDELT_READER_SCHEMA)
        .load(str(input_path))
    )
    return df
