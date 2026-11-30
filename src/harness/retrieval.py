from __future__ import annotations

import math
import re
from collections import defaultdict, Counter
from dataclasses import dataclass, field

@dataclass
class Doc:
    id: str
    text: str
    metadata: dict = field(default_factory=dict)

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

    def add(self, doc_id: str, text: str) -> None:
        if doc_id in self.tf:
            raise ValueError(f"Document {doc_id} already exists")
        tokens = tokenize(text)
        self.avgdl = (self.avgdl * len(self.tf) +
                      len(tokens)) / (len(self.tf) + 1)
        self.tf[doc_id] = Counter(tokens)
        self.df.update(set(tokens))
        self.length[doc_id] = len(tokens)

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
        return sorted(scores.items(), key=lambda x: x[1], reverse=True)[:k]
