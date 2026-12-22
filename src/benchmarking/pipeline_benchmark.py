"""Historical end-to-end pipeline performance summary."""

import pandas as pd
from src.benchmarking.benchmark_utils import compute_retention_pct, compute_throughput


def build_historical_pipeline_summary() -> pd.DataFrame:
    """Return verified historical runtime and throughput baselines (not re-executed)."""
    rows = [
        {
            "stage": "Stage 3: Ingestion (Full 87.3M)",
            "scope": "Full Dataset (Historical)",
            "input_records": 87_298_046,
            "output_records": 87_297_400,
            "duration_seconds": 1289.06,
            "throughput_rec_per_sec": compute_throughput(87_297_400, 1289.06),
            "retention_pct": compute_retention_pct(87_297_400, 87_298_046),
        },
        {
            "stage": "Stage 4: Cleaning (Full 87.3M)",
            "scope": "Full Dataset (Historical)",
            "input_records": 87_297_400,
            "output_records": 86_487_552,
            "duration_seconds": 322.09,
            "throughput_rec_per_sec": compute_throughput(86_487_552, 322.09),
            "retention_pct": compute_retention_pct(86_487_552, 87_297_400),
        },
    ]
    return pd.DataFrame(rows)
