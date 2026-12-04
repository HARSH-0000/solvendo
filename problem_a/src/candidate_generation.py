"""Sparse character n-gram retrieval for scalable candidate generation."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


class NameCandidateGenerator:
    """Retrieve top-k name candidates without materializing a dense distance matrix."""

    def __init__(self, candidates: int = 30):
        self.candidates = max(1, int(candidates))
        self.vectorizer = TfidfVectorizer(
            analyzer="char_wb",
            ngram_range=(2, 5),
            min_df=1,
            sublinear_tf=True,
            dtype=np.float32,
            norm="l2",
        )
        self.matrix = None

    def fit(self, names):
        self.matrix = self.vectorizer.fit_transform(names).tocsr()
        return self

    def query(self, names, batch_size: int = 256):
        if self.matrix is None:
            raise RuntimeError("Call fit() before query().")

        width = min(self.candidates, self.matrix.shape[0])
        for start in range(0, len(names), batch_size):
            vectors = self.vectorizer.transform(names[start : start + batch_size]).tocsr()
            # TF-IDF rows are L2-normalized, so sparse dot products are cosine
            # similarities. Unlike kneighbors(), this never creates a dense
            # batch_size x registry_size distance array.
            similarities = (vectors @ self.matrix.T).tocsr()
            indices = np.full((vectors.shape[0], width), -1, dtype=np.int32)
            scores = np.zeros((vectors.shape[0], width), dtype=np.float32)

            for row_number in range(similarities.shape[0]):
                row = similarities.getrow(row_number)
                if row.nnz == 0:
                    continue
                take = min(width, row.nnz)
                if row.nnz > take:
                    selected = np.argpartition(row.data, -take)[-take:]
                    selected = selected[np.argsort(row.data[selected])[::-1]]
                else:
                    selected = np.argsort(row.data)[::-1]
                indices[row_number, :take] = row.indices[selected]
                scores[row_number, :take] = row.data[selected]

            yield indices, scores
