"""Unit tests for topic_models."""

import numpy as np
import pandas as pd
from src.topic_modeling.topic_models import compare_topic_models, fit_nmf_topics


def test_compare_topic_models_and_fit_nmf():
    texts = pd.Series([
        "Actor USA | Action Consult | Target GBR | Class Verbal Cooperation",
        "Actor USA | Action Appeal | Target FRA | Class Verbal Cooperation",
        "Actor RUS | Action Fight | Target UKR | Class Material Conflict",
        "Actor RUS | Action Assault | Target GEO | Class Material Conflict",
        "Actor CHN | Action Protest | Target JPN | Class Verbal Conflict",
        "Actor IND | Action Provide aid | Target NPL | Class Material Cooperation",
    ])
    nums = np.array([[2.8, 1, 2, 10], [3.0, 1, 1, 5], [-9.0, 4, 5, 20], [-8.5, 4, 3, 15], [-5.0, 3, 2, 8], [7.0, 2, 4, 12]])
    comp = compare_topic_models(texts, nums, k_values=[2], random_state=42)
    assert set(comp["model"]) == {"MiniBatchKMeans", "NMF", "LDA"}

    assignments, top_terms, term_mat = fit_nmf_topics(texts, n_topics=2, random_state=42)
    assert len(assignments) == 6
    assert len(top_terms) == 2
    assert term_mat.shape[0] == 2
