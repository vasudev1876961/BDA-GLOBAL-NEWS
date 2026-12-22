"""Unit tests for actor_network_analytics."""

import pandas as pd
from src.analytics.actor_network_analytics import compute_actor_centrality


def test_compute_actor_centrality():
    edges = pd.DataFrame([
        {"Source": "USA", "Target": "GBR", "interaction_count": 10},
        {"Source": "GBR", "Target": "USA", "interaction_count": 5},
    ])
    cent = compute_actor_centrality(edges)
    usa = cent[cent["actor"] == "USA"].iloc[0]
    assert usa["out_weight"] == 10
    assert usa["in_weight"] == 5
    assert usa["total_weight"] == 15
