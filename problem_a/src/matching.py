"""End-to-end entity resolution with one-to-one assignment."""
import pandas as pd
from .candidate_generation import NameCandidateGenerator
from .scoring import score_pair

def match_records(a: pd.DataFrame, b: pd.DataFrame, *, top_k: int = 30, threshold: float = 0.84, min_margin: float = 0.025) -> pd.DataFrame:
    if a.empty or b.empty:
        return pd.DataFrame(columns=["a_record_id", "b_record_id"])

    # Name is the primary blocking key. Records without it are left unmatched
    # rather than compared with arbitrary zero-vector neighbours.
    b_candidates = b[b["name_norm"].astype(bool)].reset_index(drop=True)
    if b_candidates.empty:
        return pd.DataFrame(columns=["a_record_id", "b_record_id"])

    generator = NameCandidateGenerator(top_k).fit(b_candidates["name_norm"].tolist())
    proposals = []
    for a_start in range(0, len(a), 1024):
        batch = a.iloc[a_start:a_start + 1024]
        indices, _ = next(generator.query(batch["name_norm"].tolist(), batch_size=1024))
        for row_offset, candidate_ids in enumerate(indices):
            ai = a_start + row_offset
            ar = a.iloc[ai]
            if not ar["name_norm"]:
                continue
            ranked = []
            for candidate_id in candidate_ids:
                if candidate_id < 0:
                    continue
                br = b_candidates.iloc[int(candidate_id)]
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
            best_b = b_candidates.iloc[best[1]]
            exact_ref = bool(ar["registry_ref_norm"]) and ar["registry_ref_norm"] == best_b["registry_ref_norm"]
            if exact_ref or (best[0] >= threshold and margin >= min_margin):
                proposals.append({"a_index": ai, "b_id": best_b["record_id"], "score": best[0], "margin": margin, "exact_ref": exact_ref})

    proposals.sort(key=lambda item: (item["exact_ref"], item["score"], item["margin"]), reverse=True)
    used_a, used_b, accepted = set(), set(), []
    for proposal in proposals:
        ai, b_id = proposal["a_index"], proposal["b_id"]
        if ai in used_a or b_id in used_b:
            continue
        used_a.add(ai)
        used_b.add(b_id)
        accepted.append((a.iloc[ai]["record_id"], b_id))
    return pd.DataFrame(accepted, columns=["a_record_id", "b_record_id"])
