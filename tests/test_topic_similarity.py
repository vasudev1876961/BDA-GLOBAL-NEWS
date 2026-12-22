"""Unit tests for topic_similarity."""

import numpy as np
from src.topic_modeling.topic_similarity import compute_topic_similarity_matrix, search_topics_by_vector


def test_topic_similarity_and_search():
    mat = np.array([[1.0, 0.0], [0.0, 1.0]])
    sim = compute_topic_similarity_matrix(mat)
    assert sim.shape == (2, 2)
    assert sim[0, 0] == 1.0
    assert sim[0, 1] == 0.0

    matches = search_topics_by_vector(np.array([0.9, 0.1]), mat, top_k=1)
    assert matches[0][0] == 0
