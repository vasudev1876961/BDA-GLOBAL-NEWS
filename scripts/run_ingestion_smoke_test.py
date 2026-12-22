"""Synthetic smoke test for the GDELT ingestion pipeline."""

import shutil
from pathlib import Path

from src.config.settings import TEMP_DATA_DIR
from src.ingestion.ingestion_pipeline import run_ingestion_pipeline
from src.spark_engine.spark_session import SparkSessionManager

SAMPLE_TSV = "\n".join(
    [
        "Date\tSource\tTarget\tCAMEOCode\tNumEvents\tNumArts\tQuadClass\tGoldstein\tSourceGeoType\tSourceGeoLat\tSourceGeoLong\tTargetGeoType\tTargetGeoLat\tTargetGeoLong\tActionGeoType\tActionGeoLat\tActionGeoLong",
        "19790101\tUSA\tGBR\t043\t2\t10\t1\t2.8\t1\t38.9\t-77.0\t1\t51.5\t-0.1\t1\t51.5\t-0.1",
        "19790101\tAFR\tFRA\t043\t1\t4\t1\t2.8\t\t\t",
        "19790102\tRUS\tUSA\t100\t1\t5\t3\t-5.0\t\t\t\t\t\t\t\t\t",
        "BADDATE\tUSA\tFRA\t050\t1\t2\t1\t3.5\t1\t40.0\t-74.0\t1\t48.8\t2.3\t1\t48.8\t2.3",
        "19790103\tUSA\tCHN\t040\tNOT_INT\t3\t1\t1.0\t\t\t\t\t\t\t\t\t",
        "19790104\tUSA\tDEU\t010\t1\t2\t1\t1.0\t1\t1\t1\t1\t1\t1\t1\t1\t1\tEXTRA_COL",
    ]
)


def main() -> None:
    smoke_dir = TEMP_DATA_DIR / "ingestion_smoke"
    shutil.rmtree(smoke_dir, ignore_errors=True)
    smoke_dir.mkdir(parents=True, exist_ok=True)

    tsv_path = smoke_dir / "sample.tsv"
    tsv_path.write_text(SAMPLE_TSV + "\n", encoding="utf-8")

    try:
        metrics = run_ingestion_pipeline(
            input_path=tsv_path,
            output_dir=smoke_dir / "out.parquet",
            quarantine_dir=smoke_dir / "quarantine.parquet",
            metrics_json=smoke_dir / "metrics.json",
            metrics_md=smoke_dir / "metrics.md",
            expected_records=6,
            check_disk_space=False,
        )
        print(
            f"Smoke Test OK | valid={metrics.valid_records} | "
            f"short_padded={metrics.short_padded_records} | "
            f"malformed={metrics.malformed_records} | "
            f"parquet_files={metrics.parquet_file_count}"
        )
    finally:
        SparkSessionManager.stop_session()
        shutil.rmtree(smoke_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
