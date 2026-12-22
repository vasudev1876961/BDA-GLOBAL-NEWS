"""Evidence-based topic interpretation and neutral descriptive labeling."""

from typing import List
import pandas as pd


def build_topic_profiles(
    df: pd.DataFrame,
    top_terms_per_topic: List[List[str]],
) -> pd.DataFrame:
    """Summarize each topic_id with actual CAMEO, QuadClass, Goldstein, and actor evidence."""
    profiles = []
    for topic_id, grp in df.groupby("topic_id"):
        top_cameo = grp["cameo_root_label"].mode().iloc[0] if "cameo_root_label" in grp else "Unknown"
        dom_qc = grp["quadclass_label"].mode().iloc[0] if "quadclass_label" in grp else "Unknown"
        top_src = grp["Source"].value_counts().head(3).index.tolist() if "Source" in grp else []
        top_tgt = grp["Target"].value_counts().head(3).index.tolist() if "Target" in grp else []
        terms = top_terms_per_topic[int(topic_id)] if int(topic_id) < len(top_terms_per_topic) else []

        profiles.append({
            "topic_id": int(topic_id),
            "topic_label": f"Topic {int(topic_id):02d} — {top_cameo} ({dom_qc})",
            "record_count": int(len(grp)),
            "dominant_cameo_label": top_cameo,
            "dominant_quadclass": dom_qc,
            "mean_goldstein": round(float(grp["Goldstein"].mean()), 3),
            "median_goldstein": round(float(grp["Goldstein"].median()), 3),
            "top_source_actors": ", ".join(map(str, top_src)),
            "top_target_actors": ", ".join(map(str, top_tgt)),
            "top_terms": ", ".join(terms),
        })
    return pd.DataFrame(profiles).sort_values("record_count", ascending=False).reset_index(drop=True)
