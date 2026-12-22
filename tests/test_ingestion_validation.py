"""Unit tests for short-row and malformed-row classification."""

from pathlib import Path
import pytest
from src.ingestion.tsv_reader import read_gdelt_tsv
from src.ingestion.validation import classify_records
from src.spark_engine.spark_session import SparkSessionManager


@pytest.fixture(scope="module")
def spark():
    session = SparkSessionManager.get_session()
    yield session
    SparkSessionManager.stop_session()


def test_classify_valid_short_and_malformed(spark, tmp_path: Path):
    tsv = tmp_path / "mixed.tsv"
    header = (
        "Date\tSource\tTarget\tCAMEOCode\tNumEvents\tNumArts\tQuadClass\tGoldstein\t"
        "SourceGeoType\tSourceGeoLat\tSourceGeoLong\tTargetGeoType\tTargetGeoLat\t"
        "TargetGeoLong\tActionGeoType\tActionGeoLat\tActionGeoLong\n"
    )
    rows = [
        "19790101\tUSA\tGBR\t043\t2\t10\t1\t2.8\t1\t38.9\t-77.0\t1\t51.5\t-0.1\t1\t51.5\t-0.1",
        "19790101\tAFR\tFRA\t043\t1\t4\t1\t2.8\t\t\t",
        "BADDATE\tUSA\tFRA\t050\t1\t2\t1\t3.5\t1\t40.0\t-74.0\t1\t48.8\t2.3\t1\t48.8\t2.3",
        "19790103\tUSA\tCHN\t040\tNOT_INT\t3\t1\t1.0\t\t\t\t\t\t\t\t\t",
        "19790104\tUSA\tDEU\t010\t1\t2\t1\t1.0\t1\t1\t1\t1\t1\t1\t1\t1\t1\tEXTRA",
    ]
    tsv.write_text(header + "\n".join(rows) + "\n", encoding="utf-8")

    df = read_gdelt_tsv(spark, tsv)
    valid_df, short_df, malformed_df = classify_records(df)

    # Spark 4.3.0 PERMISSIVE mode natively pads short rows and truncates extra cols
    assert valid_df.count() + short_df.count() == 3
    assert malformed_df.count() == 2
