"""Unit tests for distributed TSV reader."""

from pathlib import Path
import pytest
from src.ingestion.tsv_reader import read_gdelt_tsv
from src.spark_engine.spark_session import SparkSessionManager


@pytest.fixture(scope="module")
def spark():
    session = SparkSessionManager.get_session()
    yield session
    SparkSessionManager.stop_session()


def test_read_gdelt_tsv_preserves_leading_zeros(spark, tmp_path: Path):
    tsv = tmp_path / "sample.tsv"
    tsv.write_text(
        "Date\tSource\tTarget\tCAMEOCode\tNumEvents\tNumArts\tQuadClass\tGoldstein\t"
        "SourceGeoType\tSourceGeoLat\tSourceGeoLong\tTargetGeoType\tTargetGeoLat\t"
        "TargetGeoLong\tActionGeoType\tActionGeoLat\tActionGeoLong\n"
        "19790101\tUSA\tGBR\t043\t2\t10\t1\t2.8\t1\t38.9\t-77.0\t1\t51.5\t-0.1\t1\t51.5\t-0.1\n",
        encoding="utf-8",
    )
    df = read_gdelt_tsv(spark, tsv)
    row = df.collect()[0]
    assert row["CAMEOCode"] == "043"
    assert row["Date"] == "19790101"
    assert row["_corrupt_record"] is None
