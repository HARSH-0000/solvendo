"""Evidence-aware pair scoring for company records."""
from rapidfuzz import fuzz

WEIGHTS = {
    "name": 0.62,
    "jurisdiction": 0.08,
    "city": 0.08,
    "address_line": 0.08,
    "incorporated_year": 0.08,
    "registry_ref": 0.06,
}
NORMALIZED_COLUMNS = {
    "name": "name_norm",
    "jurisdiction": "jurisdiction_norm",
    "city": "city_norm",
    "address_line": "address_line_norm",
    "incorporated_year": "incorporated_year",
    "registry_ref": "registry_ref_norm",
}

def _similarity(left: str, right: str):
    if not left or not right:
        return None
    return max(fuzz.ratio(left, right), fuzz.WRatio(left, right), fuzz.token_sort_ratio(left, right)) / 100.0

def score_pair(a, b):
    evidence = {}
    for field, weight in WEIGHTS.items():
        column = NORMALIZED_COLUMNS[field]
        left = str(a.get(column, "") or "")
        right = str(b.get(column, "") or "")
        if not left or not right:
            continue
        if field in ("incorporated_year", "registry_ref"):
            similarity = 1.0 if left == right else 0.0
        else:
            similarity = _similarity(left, right)
        evidence[field] = similarity
    available_weight = sum(WEIGHTS[field] for field in evidence)
    if not available_weight:
        return 0.0, 0, evidence
    score = sum(WEIGHTS[field] * value for field, value in evidence.items()) / available_weight
    return score, len(evidence), evidence
