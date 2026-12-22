"""Historical event anomaly detection comparing Isolation Forest and Robust Z-score."""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


def detect_historical_anomalies(
    temporal_df: pd.DataFrame,
    contamination: float = 0.05,
    random_state: int = 42,
) -> pd.DataFrame:
    """Detect unusual Year x CAMEO patterns using Isolation Forest on aggregated features."""
    if len(temporal_df) < 5:
        df = temporal_df.copy()
        df["is_anomaly_iforest"] = False
        df["anomaly_score"] = 0.0
        return df

    df = temporal_df.copy()
    feat_cols = [c for c in ["record_count", "total_events", "avg_goldstein"] if c in df.columns]
    X = np.nan_to_num(df[feat_cols].to_numpy(dtype=float), nan=0.0)

    iso = IsolationForest(contamination=contamination, random_state=random_state)
    preds = iso.fit_predict(X)
    scores = iso.decision_function(X)

    df["is_anomaly_iforest"] = preds == -1
    df["anomaly_score"] = np.round(scores, 4)
    return df.sort_values("anomaly_score").reset_index(drop=True)
