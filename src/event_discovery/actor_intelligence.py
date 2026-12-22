"""Extended actor intelligence on bounded Stage 5 interaction networks."""

import pandas as pd


def compute_extended_actor_profiles(edges_df: pd.DataFrame) -> pd.DataFrame:
    """Compute weighted degree, net balance, and partner count on a reduced edge table."""
    if edges_df.empty:
        return pd.DataFrame(columns=["actor", "out_weight", "in_weight", "total_weight", "partner_count", "avg_goldstein"])

    out_agg = edges_df.groupby("Source").agg(
        out_weight=("interaction_count", "sum"),
        out_partners=("Target", "nunique"),
        out_goldstein=("avg_goldstein", "mean"),
    )
    in_agg = edges_df.groupby("Target").agg(
        in_weight=("interaction_count", "sum"),
        in_partners=("Source", "nunique"),
    )
    merged = out_agg.join(in_agg, how="outer").fillna(0.0)
    merged.index.name = "actor"
    merged = merged.reset_index()
    merged["total_weight"] = merged["out_weight"] + merged["in_weight"]
    merged["partner_count"] = (merged["out_partners"] + merged["in_partners"]).astype(int)
    merged["avg_goldstein"] = merged["out_goldstein"].round(3)
    return merged.sort_values("total_weight", ascending=False).reset_index(drop=True)
