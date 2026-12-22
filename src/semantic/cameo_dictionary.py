"""Standard CAMEO 20-root-code and QuadClass taxonomy (preserves leading zeros)."""

from typing import Dict

CAMEO_ROOT_CODES: Dict[str, str] = {
    "01": "Make public statement",
    "02": "Appeal",
    "03": "Express intent to cooperate",
    "04": "Consult",
    "05": "Engage in diplomatic cooperation",
    "06": "Engage in material cooperation",
    "07": "Provide aid",
    "08": "Yield",
    "09": "Investigate",
    "10": "Demand",
    "11": "Disapprove",
    "12": "Reject",
    "13": "Threaten",
    "14": "Protest",
    "15": "Exhibit force posture",
    "16": "Reduce relations",
    "17": "Coerce",
    "18": "Assault",
    "19": "Fight",
    "20": "Use unconventional mass violence",
}

QUADCLASS_LABELS: Dict[int, str] = {
    1: "Verbal Cooperation",
    2: "Material Cooperation",
    3: "Verbal Conflict",
    4: "Material Conflict",
}


def lookup_cameo_root(cameo_code: str | None) -> tuple[str, str]:
    """Return (root_code, description) for a CAMEO code, preserving leading zeros."""
    if not cameo_code:
        return "UNKNOWN", "Unmapped CAMEO event"
    code = str(cameo_code).strip()
    root = code[:2].zfill(2) if len(code) >= 2 else code.zfill(2)
    return root, CAMEO_ROOT_CODES.get(root, "Unmapped CAMEO event")
