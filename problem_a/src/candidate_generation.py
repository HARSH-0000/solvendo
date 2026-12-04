"""Fast character n-gram blocking for candidate generation."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

class NameCandidateGenerator:
    def __init__(self, candidates: int = 30):
        self.candidates = candidates
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=1, sublinear_tf=True, dtype=np.float32)
        self.index = None

    def fit(self, names):
        matrix = self.vectorizer.fit_transform(names)
        self.index = NearestNeighbors(n_neighbors=min(self.candidates, matrix.shape[0]), metric="cosine", algorithm="brute", n_jobs=1).fit(matrix)
        return self

    def query(self, names, batch_size: int = 1024):
        if self.index is None: raise RuntimeError("Call fit() before query().")
        for start in range(0, len(names), batch_size):
            vectors = self.vectorizer.transform(names[start:start + batch_size])
            distances, indices = self.index.kneighbors(vectors)
            yield indices, 1.0 - distances
