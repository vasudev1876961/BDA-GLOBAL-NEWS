"""Unit tests for topic_evolution."""

import pandas as pd
from src.topic_modeling.topic_evolution import compute_topic_evolution


def test_compute_topic_evolution():
    df = pd.DataFrame([
        {"Year": 1979, "topic_id": 0, "Goldstein": 2.0},
        {"Year": 1980, "topic_id": 0, "Goldstein": 3.0},
        {"Year": 1980, "topic_id": 0, "Goldstein": 4.0},
    ])
    evo = compute_topic_evolution(df)
    assert len(evo) == 2
    assert evo.iloc[1]["yoy_pct_change"] == 100.0
