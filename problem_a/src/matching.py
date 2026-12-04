"""Bounded entity resolution with one-to-one assignment."""
import pandas as pd

from .candidate_generation import NameCandidateGenerator
from .scoring import score_pair


def match_records(
    a: pd.DataFrame,
    b: pd.DataFrame,
    *,
    top_k: int = 30,
    threshold: float = 0.84,
    min_margin: float = 0.025,
    radius: int = 15,
) -> pd.DataFrame:
    if a.empty or b.empty:
        return pd.DataFrame(columns=["a_record_id", "b_record_id"])

    a_rows = a.to_dict("records")
    b_rows = [row for row in b.to_dict("records") if row.get("name_norm")]
    if not b_rows:
        return pd.DataFrame(columns=["a_record_id", "b_record_id"])

    generator = NameCandidateGenerator(top_k, radius).fit(
        [row["name_norm"] for row in b_rows]
    )
    proposals = []
    names = [row.get("name_norm", "") for row in a_rows]

    for start in range(0, len(a_rows), 512):
        batch_rows = a_rows[start:start + 512]
        candidate_batches = generator.query(names[start:start + 512], batch_size=512)
        indices, _ = next(candidate_batches)
        for offset, candidate_ids in enumerate(indices):
            ar = batch_rows[offset]
            if not ar.get("name_norm"):
                continue
            ranked = []
            for candidate_id in candidate_ids:
                if candidate_id < 0:
                    continue
                br = b_rows[int(candidate_id)]
                score, evidence_count, evidence = score_pair(ar, br)
                name_score = evidence.get("name", 0.0)
                if evidence_count < 2 and name_score < 0.97:
                    continue
                ranked.append((score, int(candidate_id), evidence_count, name_score))
            ranked.sort(reverse=True)
            if not ranked:
                continue
            best = ranked[0]
            second = ranked[1][0] if len(ranked) > 1 else 0.0
            margin = best[0] - second
            best_b = b_rows[best[1]]
            exact_ref = bool(ar.get("registry_ref_norm")) and (
                ar.get("registry_ref_norm") == best_b.get("registry_ref_norm")
            )
            if exact_ref or (best[0] >= threshold and margin >= min_margin):
                proposals.append({
                    "a_index": start + offset,
                    "b_id": best_b["record_id"],
                    "score": best[0],
                    "margin": margin,
                    "exact_ref": exact_ref,
                })

    proposals.sort(
        key=lambda item: (item["exact_ref"], item["score"], item["margin"]),
        reverse=True,
    )
    used_a, used_b, accepted = set(), set(), []
    for proposal in proposals:
        ai, b_id = proposal["a_index"], proposal["b_id"]
        if ai in used_a or b_id in used_b:
            continue
        used_a.add(ai)
        used_b.add(b_id)
        accepted.append((a_rows[ai]["record_id"], b_id))
    return pd.DataFrame(accepted, columns=["a_record_id", "b_record_id"])
