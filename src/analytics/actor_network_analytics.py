"""Reduced actor-interaction network analytics."""

import pandas as pd
from pyspark.sql import DataFrame
from pyspark.sql import functions as F


def compute_reduced_actor_network(df: DataFrame, top_n: int = 500) -> DataFrame:
    """Aggregate Source -> Target edges in Spark before any driver-side network analysis."""
    return (
        df.groupBy("Source", "Target")
        .agg(
            F.count("*").alias("interaction_count"),
            F.sum("NumEvents").alias("total_events"),
            F.avg("Goldstein").alias("avg_goldstein"),
        )
        .orderBy(F.desc("interaction_count"))
        .limit(top_n)
    )


def compute_actor_centrality(edges_df: pd.DataFrame) -> pd.DataFrame:
    """Compute weighted out-degree, in-degree, and total degree on a reduced edge table."""
    if edges_df.empty:
        return pd.DataFrame(columns=["actor", "out_weight", "in_weight", "total_weight"])
    out_w = edges_df.groupby("Source")["interaction_count"].sum().rename("out_weight")
    in_w = edges_df.groupby("Target")["interaction_count"].sum().rename("in_weight")
    res = pd.concat([out_w, in_w], axis=1).fillna(0).reset_index().rename(columns={"index": "actor"})
    res["total_weight"] = res["out_weight"] + res["in_weight"]
    return res.sort_values("total_weight", ascending=False).reset_index(drop=True)
