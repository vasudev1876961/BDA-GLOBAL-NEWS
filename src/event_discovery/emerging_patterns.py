"""Emerging event pattern detection: rolling averages and YoY growth."""

import pandas as pd


def detect_emerging_patterns(
    temporal_df: pd.DataFrame,
    window: int = 3,
    min_growth_pct: float = 15.0,
) -> pd.DataFrame:
    """Compute rolling mean, YoY % change, and flag emerging (newly increasing) categories."""
    if temporal_df.empty:
        return pd.DataFrame(columns=["Year", "cameo_root_code", "record_count", "rolling_mean", "yoy_pct_change", "is_emerging"])

    df = temporal_df.sort_values(["cameo_root_code", "Year"]).copy()
    df["rolling_mean"] = (
        df.groupby("cameo_root_code")["record_count"]
        .transform(lambda s: s.rolling(window, min_periods=1).mean())
        .round(2)
    )
    prev = df.groupby("cameo_root_code")["record_count"].shift(1)
    df["yoy_pct_change"] = ((df["record_count"] - prev) / prev.replace(0, pd.NA) * 100.0).round(2)
    df["is_emerging"] = df["yoy_pct_change"].fillna(0.0) >= min_growth_pct
    return df.reset_index(drop=True)
