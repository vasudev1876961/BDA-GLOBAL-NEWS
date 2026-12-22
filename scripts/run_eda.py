"""CLI for distributed EDA aggregation and Plotly chart generation."""

import argparse
from src.analytics.eda_engine import run_eda_pipeline
from src.analytics.eda_plots import generate_eda_plots
from src.spark_engine.spark_session import SparkSessionManager


def main() -> None:
    parser = argparse.ArgumentParser(description="Run distributed EDA and generate Plotly charts.")
    parser.add_argument("--driver-memory", type=str, default="4g")
    args = parser.parse_args()

    try:
        saved = run_eda_pipeline(driver_memory=args.driver_memory)
        plots = generate_eda_plots()
        print(f"EDA complete: {len(saved)} summary tables, {len(plots)} Plotly charts generated.")
    finally:
        SparkSessionManager.stop_session()


if __name__ == "__main__":
    main()
