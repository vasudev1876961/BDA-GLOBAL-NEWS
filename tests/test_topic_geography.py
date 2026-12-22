"""Unit tests for topic_geography."""

import pandas as pd
from src.topic_modeling.topic_geography import compute_topic_geography_grid


def test_compute_topic_geography_grid():
    df = pd.DataFrame([
        {"topic_id": 0, "ActionGeoLat": 38.9, "ActionGeoLong": -77.0, "Goldstein": 2.8},
        {"topic_id": 0, "ActionGeoLat": None, "ActionGeoLong": None, "Goldstein": 1.0},
    ])
    grid = compute_topic_geography_grid(df, grid_precision=0)
    assert len(grid) == 1
    assert grid.iloc[0]["lat_grid"] == 39.0
