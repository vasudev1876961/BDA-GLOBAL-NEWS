"""Topic modelling comparison framework: MiniBatchKMeans, NMF, and LDA on structured-event descriptions."""

import time
from typing import Any, Dict, List
import numpy as np
import pandas as pd
from sklearn.decomposition import LatentDirichletAllocation, NMF
from sklearn.feature_extraction.text import CountVectorizer

from src.semantic.event_clustering import cluster_events
from src.semantic.text_vectorizer import vectorize_event_descriptions


def _extract_top_terms(components: np.ndarray, feature_names: np.ndarray, top_n: int = 8) -> List[List[str]]:
    return [
        [str(feature_names[i]) for i in comp.argsort()[::-1][:top_n]]
        for comp in components
    ]


def compare_topic_models(
    texts: pd.Series,
    numeric_features: np.ndarray,
    k_values: List[int] = (4, 6, 8),
    max_features: int = 1500,
    random_state: int = 42,
) -> pd.DataFrame:
    """Benchmark MiniBatchKMeans, NMF, and LDA across multiple topic counts k."""
    tfidf_mat, tfidf_vec = vectorize_event_descriptions(texts, max_features=max_features)
    tfidf_terms = tfidf_vec.get_feature_names_out()

    count_vec = CountVectorizer(max_features=max_features, ngram_range=(1, 2), stop_words="english")
    bow_mat = count_vec.fit_transform(texts.fillna("").astype(str))

    rows: List[Dict[str, Any]] = []
    for k in k_values:
        # 1. MiniBatchKMeans on TF-IDF + scaled numeric features
        t0 = time.perf_counter()
        km_res = cluster_events(tfidf_mat, numeric_features, n_clusters=k, random_state=random_state)
        rows.append({
            "model": "MiniBatchKMeans",
            "k": k,
            "runtime_sec": round(time.perf_counter() - t0, 3),
            "silhouette": km_res.get("silhouette_score"),
            "davies_bouldin": km_res.get("davies_bouldin_score"),
            "calinski_harabasz": km_res.get("calinski_harabasz_score"),
            "reconstruction_err": None,
            "perplexity": None,
        })

        # 2. NMF on TF-IDF
        t0 = time.perf_counter()
        nmf = NMF(n_components=k, random_state=random_state, init="nndsvda", max_iter=200)
        nmf.fit(tfidf_mat)
        rows.append({
            "model": "NMF",
            "k": k,
            "runtime_sec": round(time.perf_counter() - t0, 3),
            "silhouette": None,
            "davies_bouldin": None,
            "calinski_harabasz": None,
            "reconstruction_err": round(float(nmf.reconstruction_err_), 4),
            "perplexity": None,
        })

        # 3. LDA on Bag-of-Words
        t0 = time.perf_counter()
        lda = LatentDirichletAllocation(n_components=k, random_state=random_state, max_iter=10)
        lda.fit(bow_mat)
        rows.append({
            "model": "LDA",
            "k": k,
            "runtime_sec": round(time.perf_counter() - t0, 3),
            "silhouette": None,
            "davies_bouldin": None,
            "calinski_harabasz": None,
            "reconstruction_err": None,
            "perplexity": round(float(lda.perplexity(bow_mat)), 2),
        })

    return pd.DataFrame(rows)


def fit_nmf_topics(
    texts: pd.Series,
    n_topics: int = 6,
    max_features: int = 1500,
    random_state: int = 42,
) -> tuple[np.ndarray, List[List[str]], np.ndarray]:
    """Fit NMF and return (topic_assignments, top_terms_per_topic, topic_term_matrix)."""
    tfidf_mat, tfidf_vec = vectorize_event_descriptions(texts, max_features=max_features)
    nmf = NMF(n_components=n_topics, random_state=random_state, init="nndsvda", max_iter=200)
    doc_topic = nmf.fit_transform(tfidf_mat)
    assignments = doc_topic.argmax(axis=1)
    top_terms = _extract_top_terms(nmf.components_, tfidf_vec.get_feature_names_out(), top_n=8)
    return assignments, top_terms, nmf.components_
