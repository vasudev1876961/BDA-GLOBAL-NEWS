"""Topic-to-topic cosine similarity and searchable topic interface."""

from typing import List, Tuple
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


def compute_topic_similarity_matrix(topic_term_matrix: np.ndarray) -> np.ndarray:
    """Compute pairwise cosine similarity between topic term-weight vectors."""
    if topic_term_matrix.shape[0] == 0:
        return np.empty((0, 0))
    return np.round(cosine_similarity(topic_term_matrix), 4)


def search_topics_by_vector(
    query_vec: np.ndarray,
    topic_term_matrix: np.ndarray,
    top_k: int = 3,
) -> List[Tuple[int, float]]:
    """Return top_k (topic_id, similarity_score) matches for a query TF-IDF vector."""
    if topic_term_matrix.shape[0] == 0:
        return []
    sims = cosine_similarity(query_vec.reshape(1, -1), topic_term_matrix).ravel()
    top_idx = np.argsort(sims)[::-1][:top_k]
    return [(int(i), round(float(sims[i]), 4)) for i in top_idx]
