"""MiniBatchKMeans clustering and evaluation on structured-event representations."""

from typing import Any, Dict
import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.cluster import MiniBatchKMeans
from sklearn.metrics import calinski_harabasz_score, davies_bouldin_score, silhouette_score
from sklearn.preprocessing import StandardScaler


def cluster_events(
    tfidf_matrix: csr_matrix,
    numeric_features: np.ndarray,
    n_clusters: int = 8,
    random_state: int = 42,
) -> Dict[str, Any]:
    """Cluster structured events using MiniBatchKMeans and compute quality metrics."""
    n_samples = tfidf_matrix.shape[0]
    if n_samples < 3:
        raise ValueError("Need at least 3 samples for clustering.")

    k = min(n_clusters, n_samples - 1)
    scaled_num = StandardScaler().fit_transform(np.nan_to_num(numeric_features, nan=0.0))
    combined = hstack([tfidf_matrix, csr_matrix(scaled_num)]).tocsr()

    model = MiniBatchKMeans(n_clusters=k, random_state=random_state, n_init="auto")
    labels = model.fit_predict(combined)

    dense_for_metrics = combined.toarray() if combined.shape[0] <= 5000 else combined[:5000].toarray()
    labels_for_metrics = labels if combined.shape[0] <= 5000 else labels[:5000]

    unique_labels = len(set(labels_for_metrics))
    metrics: Dict[str, Any] = {"n_clusters": k, "labels": labels.tolist()}
    if unique_labels > 1:
        metrics["silhouette_score"] = round(float(silhouette_score(dense_for_metrics, labels_for_metrics)), 4)
        metrics["davies_bouldin_score"] = round(float(davies_bouldin_score(dense_for_metrics, labels_for_metrics)), 4)
        metrics["calinski_harabasz_score"] = round(float(calinski_harabasz_score(dense_for_metrics, labels_for_metrics)), 2)
    return metrics
