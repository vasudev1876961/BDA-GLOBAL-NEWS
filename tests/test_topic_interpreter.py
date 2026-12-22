"""Unit tests for topic_interpreter."""

import pandas as pd
from src.topic_modeling.topic_interpreter import build_topic_profiles


def test_build_topic_profiles():
    df = pd.DataFrame([
        {"topic_id": 0, "cameo_root_label": "Consult", "quadclass_label": "Verbal Cooperation", "Goldstein": 2.8, "Source": "USA", "Target": "GBR"},
        {"topic_id": 0, "cameo_root_label": "Consult", "quadclass_label": "Verbal Cooperation", "Goldstein": 3.2, "Source": "USA", "Target": "FRA"},
    ])
    profiles = build_topic_profiles(df, [["consult", "usa"]])
    assert len(profiles) == 1
    assert "Consult" in profiles.iloc[0]["topic_label"]
    assert profiles.iloc[0]["mean_goldstein"] == 3.0
