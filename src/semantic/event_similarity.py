"""Cosine similarity search on TF-IDF structured-event vectors."""

from typing import List, Tuple
import numpy as np
from scipy.sparse import csr_matrix
from sklearn.metrics.pairwise import cosine_similarity


def top_k_similar_events(
    matrix: csr_matrix,
    query_idx: int,
    k: int = 5,
) -> List[Tuple[int, float]]:
    """Return top-k (index, cosine_similarity) pairs excluding query_idx itself."""
    if matrix.shape[0] <= 1:
        return []
    sims = cosine_similarity(matrix[query_idx], matrix).ravel()
    sims[query_idx] = -1.0
    top_indices = np.argsort(sims)[::-1][:k]
    return [(int(idx), round(float(sims[idx]), 4)) for idx in top_indices if sims[idx] > -1.0]
