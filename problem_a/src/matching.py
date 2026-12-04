"""End-to-end entity resolution with one-to-one assignment."""
import pandas as pd
from .candidate_generation import NameCandidateGenerator
from .scoring import score_pair

def match_records(a: pd.DataFrame, b: pd.DataFrame, *, top_k: int = 30, threshold: float = 0.84, min_margin: float = 0.025) -> pd.DataFrame:
    if a.empty or b.empty:
        return pd.DataFrame(columns=["a_record_id", "b_record_id"])
    generator = NameCandidateGenerator(top_k).fit(b["name_norm"].tolist())
    proposals = []
    for a_start in range(0, len(a), 1024):
        batch = a.iloc[a_start:a_start + 1024]
        indices, _ = next(generator.query(batch["name_norm"].tolist(), batch_size=1024))
        for row_offset, candidate_ids in enumerate(indices):
            ai = a_start + row_offset
            ar = a.iloc[ai]
            ranked = []
            for bi in candidate_ids:
                br = b.iloc[int(bi)]
                score, evidence_count, evidence = score_pair(ar, br)
                name_score = evidence.get("name", 0.0)
                if evidence_count < 2 and name_score < 0.97:
                    continue
                ranked.append((score, int(bi), evidence_count, name_score))
            ranked.sort(reverse=True)
            if not ranked:
                continue
            best = ranked[0]
            second = ranked[1][0] if len(ranked) > 1 else 0.0
            margin = best[0] - second
            best_b = b.iloc[best[1]]
            exact_ref = bool(ar["registry_ref_norm"]) and ar["registry_ref_norm"] == best_b["registry_ref_norm"]
            if exact_ref or (best[0] >= threshold and margin >= min_margin):
                proposals.append({"a_index": ai, "b_index": best[1], "score": best[0], "margin": margin, "exact_ref": exact_ref})
    proposals.sort(key=lambda x: (x["exact_ref"], x["score"], x["margin"]), reverse=True)
    used_a, used_b, accepted = set(), set(), []
    for proposal in proposals:
        ai, bi = proposal["a_index"], proposal["b_index"]
        if ai in used_a or bi in used_b:
            continue
        used_a.add(ai)
        used_b.add(bi)
        accepted.append((a.iloc[ai]["record_id"], b.iloc[bi]["record_id"]))
    return pd.DataFrame(accepted, columns=["a_record_id", "b_record_id"])
