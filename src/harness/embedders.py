from __future__ import annotations

import hashlib
import math

from harness.retrieval import tokenize

def _normalize(vec: list[float]) -> list[float]:
    norm = math.sqrt(sum(x**2 for x in vec))
    return vec if norm == 0 else [x / norm for x in vec]


class HashEmbedder:

    def __init__(self, dim: int = 64):
        self.dim = dim
        self.name = f"hash_{dim}"

    def _embed(self, text: str) -> list[float]:
        v = [0.0] * self.dim
        for word in tokenize(text):
            h = hashlib.md5(word.encode()).digest()
            v[int.from_bytes(h[:4], 'little') %
              self.dim] += 1.0 if h[4] & 1 else -1.0
        return _normalize(v)

    def embed_doc(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]


class FastEmbedder:

    def __init__(self, model_name: str = "BAAI/bge-small-en-v1.5"):
        from fastembed import TextEmbedding
        self.model = TextEmbedding(model_name)
        self.name = model_name

    @staticmethod
    def _to_list(vec) -> list[float]:
        return _normalize([float(x) for x in vec])

    def embed_doc(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        fn = getattr(self.model,"passage_embed",None) or self.model.embed
        return [self._to_list(text) for text in fn(texts)]

    def embed_query(self, texts: list[str]) -> list[list[float]]:
        fn = getattr(self.model, "query_embed", None) or self.model.embed
        return [self._to_list(vec) for vec in fn(texts)]