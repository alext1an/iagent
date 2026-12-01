from __future__ import annotations

import math
import re
from collections import defaultdict, Counter
from dataclasses import dataclass, field

@dataclass
class Doc:
    id: str
    text: str
    meta: dict = field(default_factory=dict)

def tokenize(text: str) -> list[str]:
    return re.findall(r'[a-z0-9]+', text.lower())


class BM25Index:

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b
        self.avgdl = 0
        self.tf: dict[str, Counter] = {}
        self.df: Counter = Counter()
        self.length: dict[str, int] = {}

    def add_many(self, docs: list[Doc]) -> None:
        for doc in docs:
            doc_id = doc.id
            text = doc.text
            if doc_id in self.tf:
                raise ValueError(f"Document {doc_id} already exists")
            tokens = tokenize(text)
            self.tf[doc_id] = Counter(tokens)
            self.df.update(set(tokens))
            self.length[doc_id] = len(tokens)
        if self.length:
            self.avgdl = sum(self.length.values()) / len(self.length)
        else:
            self.avgdl = 0

    def idf(self, term: str) -> float:
        N = len(self.tf)
        df = self.df.get(term, 0)
        return math.log((N - df + 0.5) / (df + 0.5) + 1.0)

    def search(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        if not self.tf:
            return []
        tokens = tokenize(query)
        scores = defaultdict(float)
        for doc_id, tf in self.tf.items():
            for token in tokens:
                if token not in self.df:
                    continue
                idf = self.idf(token)
                tf_t = tf[token]
                dl = self.length[doc_id]
                k1 = self.k1
                b = self.b
                avgdl = self.avgdl
                scores[doc_id] += idf * (tf_t *
                                         (k1 + 1)) / (tf_t + k1 *
                                                      (1 - b + b * dl / avgdl))
            if scores[doc_id] <= 0:
                scores.pop(doc_id, None)
        return sorted(scores.items(), key=lambda x: (-x[1], x[0]))[:k]


class DenseIndex:

    def __init__(self, embedder):
        self.embedder = embedder
        self.ids: list[str] = []
        self.vecs: list[list[float]] = []

    def add_many(self, docs: list[Doc]) -> None:
        if not docs:
            return
        self.ids.extend(doc.id for doc in docs)
        self.vecs.extend(self.embedder.embed_doc([doc.text for doc in docs]))

    def search(self, query: str, k: int = 10) -> list[tuple[str, float]]:
        query_vec = self.embedder.embed_query([query])[0]
        scores = {
            doc_id: dot(query_vec, vec)
            for doc_id, vec in zip(self.ids, self.vecs)
        }
        return sorted(scores.items(), key=lambda x: (-x[1], x[0]))[:k]


def dot(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


def rrf(ranking: list[list[str]],
        k: int = 60,
        weights: list[float] | None = None) -> list[tuple[str, float]]:
    if weights is None:
        weights = [1.0] * len(ranking)
    if len(weights) != len(ranking):
        raise ValueError("Weight and ranking must have the same length")
    scores = defaultdict(float)
    for doc_ids, w in zip(ranking, weights):
        for i, doc_id in enumerate(doc_ids, start=1):
            scores[doc_id] += w / (k + i)
    # k is the RRF smoothing constant, not a top-k cutoff: return every fused id.
    return sorted(scores.items(), key=lambda x: (-x[1], x[0]))


class HybridRetriever:
    MODES = ('bm25', 'dense', 'hybrid')

    def __init__(self, docs: list[Doc], embedder, candidates: int = 20):
        self.by_id = {d.id: d for d in docs}
        if len(self.by_id) != len(docs):
            raise ValueError("Duplicate document IDs")
        self.candidates = candidates
        self.bm25 = BM25Index()
        self.bm25.add_many(docs)
        self.dense = DenseIndex(embedder)
        self.dense.add_many(docs)

    def search(self, query: str, *, k: int = 5, mode: str = 'hybrid') -> list[Doc]:
        if mode not in self.MODES:
            raise ValueError(f"Invalid mode: {mode}")
        if mode == 'bm25':
            ids = [i for i, _ in self.bm25.search(query, k)]
        elif mode == 'dense':
            ids = [i for i, _ in self.dense.search(query, k)]
        else:
            lists = [
                [i for i, _ in self.bm25.search(query, self.candidates)],
                [i for i, _ in self.dense.search(query, self.candidates)],
            ]
            ids = [i for i, _ in rrf(lists)][:k]
        return [self.by_id[i] for i in ids]