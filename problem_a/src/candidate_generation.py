"""Bounded sorted-neighbourhood candidate generation.

This deliberately avoids all-pairs distance matrices and sparse matrix products.
Each query examines at most 3 * (2 * radius + 1) registry rows, independent of
registry size. Multiple sort keys improve recall for token-order variations.
"""
from bisect import bisect_left
import re

import numpy as np
from rapidfuzz import fuzz


def _compact(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value or "")


def _token_key(value: str) -> str:
    return " ".join(sorted((value or "").split()))


class NameCandidateGenerator:
    """Retrieve candidates with a fixed upper bound on comparisons per query."""

    def __init__(self, candidates: int = 30, radius: int = 15):
        self.candidates = max(1, int(candidates))
        self.radius = max(1, int(radius))
        self.names = []
        self.indices = []
        self.keys = []

    def fit(self, names):
        self.names = [str(name or "") for name in names]
        variants = [
            self.names,
            [_token_key(name) for name in self.names],
            [_compact(name) for name in self.names],
        ]
        self.keys = []
        self.indices = []
        for values in variants:
            pairs = sorted((key, idx) for idx, key in enumerate(values) if key)
            self.keys.append([item[0] for item in pairs])
            self.indices.append([item[1] for item in pairs])
        return self

    def _candidate_ids(self, name: str):
        found = set()
        variants = (name, _token_key(name), _compact(name))
        for keys, ids, key in zip(self.keys, self.indices, variants):
            if not key:
                continue
            pos = bisect_left(keys, key)
            left = max(0, pos - self.radius)
            right = min(len(keys), pos + self.radius + 1)
            found.update(ids[left:right])
        return found

    def query(self, names, batch_size: int = 512):
        if not self.names:
            raise RuntimeError("Call fit() before query().")
        width = min(self.candidates, len(self.names))
        for start in range(0, len(names), batch_size):
            batch = names[start:start + batch_size]
            out_ids = np.full((len(batch), width), -1, dtype=np.int32)
            out_scores = np.zeros((len(batch), width), dtype=np.float32)
            for row, raw_name in enumerate(batch):
                name = str(raw_name or "")
                if not name:
                    continue
                candidate_ids = self._candidate_ids(name)
                ranked = [
                    (fuzz.WRatio(name, self.names[idx]), idx)
                    for idx in candidate_ids
                ]
                ranked.sort(key=lambda item: (item[0], -item[1]), reverse=True)
                for col, (score, idx) in enumerate(ranked[:width]):
                    out_ids[row, col] = idx
                    out_scores[row, col] = score / 100.0
            yield out_ids, out_scores
