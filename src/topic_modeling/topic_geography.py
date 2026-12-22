"""Topic-geography spatial grid aggregation (no unverified country inference)."""

import pandas as pd


def compute_topic_geography_grid(df: pd.DataFrame, grid_precision: int = 0) -> pd.DataFrame:
    """Aggregate topic counts by rounded ActionGeoLat/ActionGeoLong grid cells."""
    valid = df.dropna(subset=["ActionGeoLat", "ActionGeoLong"]).copy()
    if valid.empty:
        return pd.DataFrame(columns=["topic_id", "lat_grid", "lon_grid", "record_count", "avg_goldstein"])

    valid["lat_grid"] = valid["ActionGeoLat"].round(grid_precision)
    valid["lon_grid"] = valid["ActionGeoLong"].round(grid_precision)
    return (
        valid.groupby(["topic_id", "lat_grid", "lon_grid"], as_index=False)
        .agg(record_count=("Goldstein", "count"), avg_goldstein=("Goldstein", "mean"))
        .sort_values("record_count", ascending=False)
        .reset_index(drop=True)
    )
