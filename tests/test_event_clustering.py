"""Unit tests for MiniBatchKMeans event clustering."""

import numpy as np
import pandas as pd
from src.semantic.event_clustering import cluster_events
from src.semantic.text_vectorizer import vectorize_event_descriptions


def test_cluster_events_deterministic():
    texts = pd.Series([
        "Actor USA | Action Consult | Target GBR",
        "Actor USA | Action Appeal | Target FRA",
        "Actor RUS | Action Fight | Target UKR",
        "Actor RUS | Action Assault | Target GEO",
    ])
    mat, _ = vectorize_event_descriptions(texts)
    nums = np.array([[2.8, 1, 2, 10], [3.0, 1, 1, 5], [-9.0, 4, 5, 20], [-8.5, 4, 3, 15]])
    res = cluster_events(mat, nums, n_clusters=2, random_state=42)
    assert res["n_clusters"] == 2
    assert len(res["labels"]) == 4
    assert "silhouette_score" in res
