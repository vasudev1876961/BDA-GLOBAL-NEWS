"""Unit tests for TF-IDF vectorization and cosine similarity."""

import pandas as pd
from src.semantic.event_similarity import top_k_similar_events
from src.semantic.text_vectorizer import vectorize_event_descriptions


def test_top_k_similar_events():
    texts = pd.Series([
        "Actor USA | Action Consult | Target GBR | Class Verbal Cooperation",
        "Actor USA | Action Consult | Target FRA | Class Verbal Cooperation",
        "Actor RUS | Action Fight | Target UKR | Class Material Conflict",
    ])
    mat, _ = vectorize_event_descriptions(texts)
    sims = top_k_similar_events(mat, query_idx=0, k=2)
    assert len(sims) == 2
    assert sims[0][0] == 1  # USA-FRA Consult is closest to USA-GBR Consult
