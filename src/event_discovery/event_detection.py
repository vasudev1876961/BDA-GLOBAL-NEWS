"""Significant event detection using robust z-score and composite analytical significance."""

import numpy as np
import pandas as pd


def detect_significant_events(
    temporal_df: pd.DataFrame,
    z_threshold: float = 2.0,
) -> pd.DataFrame:
    """Identify statistically unusual Year x CAMEO category activity and compute significance score.

    Composite analytical significance score (0..1) combines normalized:
    - frequency_z (robust median/MAD z-score)
    - relative_volume (record_count / max)
    - goldstein_intensity (|avg_goldstein| / 10)
    """
    if temporal_df.empty:
        return pd.DataFrame(columns=["Year", "cameo_root_code", "record_count", "robust_z", "significance_score", "is_significant"])

    df = temporal_df.copy()
    med = df.groupby("cameo_root_code")["record_count"].transform("median")
    mad = (df["record_count"] - med).abs().groupby(df["cameo_root_code"]).transform("median")
    mad_safe = mad.replace(0, 1.0)
    df["robust_z"] = (0.6745 * (df["record_count"] - med) / mad_safe).round(3)

    z_norm = np.clip(df["robust_z"] / 5.0, 0.0, 1.0)
    vol_norm = df["record_count"] / max(float(df["record_count"].max()), 1.0)
    gold_norm = df["avg_goldstein"].abs() / 10.0 if "avg_goldstein" in df else 0.0

    df["significance_score"] = (0.5 * z_norm + 0.3 * vol_norm + 0.2 * gold_norm).round(4)
    df["is_significant"] = df["robust_z"] >= z_threshold
    return df.sort_values("significance_score", ascending=False).reset_index(drop=True)
