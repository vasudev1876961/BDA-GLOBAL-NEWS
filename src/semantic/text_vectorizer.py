"""TF-IDF vectorization on generated structured-event descriptions."""

from typing import Tuple
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer


def vectorize_event_descriptions(
    texts: pd.Series,
    max_features: int = 2000,
    ngram_range: Tuple[int, int] = (1, 2),
) -> tuple[csr_matrix, TfidfVectorizer]:
    """Fit and transform generated structured-event descriptions into TF-IDF matrix."""
    vectorizer = TfidfVectorizer(
        max_features=max_features,
        ngram_range=ngram_range,
        stop_words="english",
    )
    matrix = vectorizer.fit_transform(texts.fillna("").astype(str))
    return matrix, vectorizer
