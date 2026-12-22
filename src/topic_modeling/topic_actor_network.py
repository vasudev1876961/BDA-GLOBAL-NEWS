"""Topic-specific reduced actor interaction graphs."""

import pandas as pd


def compute_topic_actor_edges(df: pd.DataFrame, top_n_per_topic: int = 20) -> pd.DataFrame:
    """Aggregate top Source -> Target edges within each topic."""
    if df.empty:
        return pd.DataFrame(columns=["topic_id", "Source", "Target", "interaction_count", "avg_goldstein"])

    edges = (
        df.groupby(["topic_id", "Source", "Target"], as_index=False)
        .agg(interaction_count=("Goldstein", "count"), avg_goldstein=("Goldstein", "mean"))
        .sort_values(["topic_id", "interaction_count"], ascending=[True, False])
    )
    return edges.groupby("topic_id", as_index=False).head(top_n_per_topic).reset_index(drop=True)
