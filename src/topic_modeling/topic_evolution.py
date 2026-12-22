"""Topic evolution over time: yearly prevalence, YoY % change, and z-score anomalies."""

import pandas as pd


def compute_topic_evolution(df: pd.DataFrame) -> pd.DataFrame:
    """Compute yearly counts, prevalence, YoY % change, and z-score anomaly flags per topic."""
    if df.empty:
        return pd.DataFrame(columns=["Year", "topic_id", "record_count", "prevalence", "yoy_pct_change", "z_score", "is_anomaly"])

    yearly = (
        df.groupby(["Year", "topic_id"], as_index=False)
        .agg(record_count=("Goldstein", "count"), avg_goldstein=("Goldstein", "mean"))
        .sort_values(["topic_id", "Year"])
    )
    year_totals = yearly.groupby("Year")["record_count"].transform("sum")
    yearly["prevalence"] = (yearly["record_count"] / year_totals).round(4)

    yearly["prev_count"] = yearly.groupby("topic_id")["record_count"].shift(1)
    yearly["yoy_pct_change"] = (
        (yearly["record_count"] - yearly["prev_count"]) / yearly["prev_count"] * 100.0
    ).round(2)

    mean_c = yearly.groupby("topic_id")["record_count"].transform("mean")
    std_c = yearly.groupby("topic_id")["record_count"].transform("std").replace(0, 1.0)
    yearly["z_score"] = ((yearly["record_count"] - mean_c) / std_c).round(3)
    yearly["is_anomaly"] = yearly["z_score"].abs() >= 2.0
    return yearly.drop(columns=["prev_count"]).reset_index(drop=True)
