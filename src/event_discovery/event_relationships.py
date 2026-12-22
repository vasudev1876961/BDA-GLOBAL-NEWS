"""Event relationship scoring across CAMEO categories using aggregated profiles."""

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler


def compute_related_event_categories(
    cat_df: pd.DataFrame,
    top_k: int = 3,
) -> pd.DataFrame:
    """Compute cosine similarity between CAMEO categories based on volume and Goldstein."""
    if len(cat_df) < 2:
        return pd.DataFrame(columns=["cameo_root_code", "related_cameo_root_code", "similarity_score"])

    feat_cols = [c for c in ["record_count", "total_events", "avg_goldstein"] if c in cat_df.columns]
    X = StandardScaler().fit_transform(np.nan_to_num(cat_df[feat_cols].to_numpy(dtype=float), nan=0.0))
    sim_mat = cosine_similarity(X)

    rows = []
    codes = cat_df["cameo_root_code"].astype(str).tolist()
    for i, code in enumerate(codes):
        sims = sim_mat[i].copy()
        sims[i] = -2.0
        top_idx = np.argsort(sims)[::-1][:top_k]
        for j in top_idx:
            rows.append({
                "cameo_root_code": code,
                "related_cameo_root_code": codes[j],
                "similarity_score": round(float(sims[j]), 4),
            })
    return pd.DataFrame(rows)
