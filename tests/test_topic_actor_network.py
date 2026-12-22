"""Unit tests for topic_actor_network."""

import pandas as pd
from src.topic_modeling.topic_actor_network import compute_topic_actor_edges


def test_compute_topic_actor_edges():
    df = pd.DataFrame([
        {"topic_id": 0, "Source": "USA", "Target": "GBR", "Goldstein": 2.8},
        {"topic_id": 0, "Source": "USA", "Target": "GBR", "Goldstein": 3.0},
    ])
    edges = compute_topic_actor_edges(df)
    assert len(edges) == 1
    assert edges.iloc[0]["interaction_count"] == 2
