import importlib.util

import pytest

from harness.embedders import HashEmbedder
from harness.retrieval import BM25Index, Doc, HybridRetriever, rrf, tokenize


# ---------- BM25 ----------
def test_tokenize():
    assert tokenize("INV-2041 Revenue!") == ["inv", "2041", "revenue"]


def test_bm25_literal_and_positive_idf():
    idx = BM25Index()
    idx.add_many([
        Doc("a", "revenue east region"),
        Doc("b", "revenue west region inv 2041"),
        Doc("c", "revenue north"),
    ])
    hits = idx.search("inv 2041")
    assert hits[0][0] == "b" and len(hits) == 1
    common = idx.search("revenue")
    assert len(common) == 3 and all(s > 0 for _, s in common)


def test_bm25_tf_saturation():
    one, ten = BM25Index(), BM25Index()
    for idx, n in ((one, 1), (ten, 10)):
        idx.add_many([
            Doc("d", " ".join(["revenue"] * n + ["x"] * (10 - n))),
            Doc("other", "cost x x x x x x x x x"),
        ])
    s1, s10 = one.search("revenue")[0][1], ten.search("revenue")[0][1]
    assert s1 < s10 < 10 * s1


# ---------- RRF and hybrid ----------
def test_rrf():
    out = rrf([["a", "b", "c"], ["c", "a", "d"]])
    assert [d for d, _ in out] == ["a", "c", "b", "d"]
    assert abs(dict(out)["a"] - (1 / 61 + 1 / 62)) < 1e-12
    assert rrf([["a", "b", "c"], ["c", "a", "d"]], weights=[1, 3])[0][0] == "c"


DOCS = [
    Doc("save", "load_workbook data_only keeps cached values instead of formulas"),
    Doc("rows", "iter_rows yields each row of a worksheet"),
    Doc("merge", "merge_cells combines a range into one cell"),
]


def test_hybrid_modes_share_index():
    r = HybridRetriever(DOCS, HashEmbedder(), candidates=10)
    for mode in ("bm25", "dense", "hybrid"):
        assert r.search("iter_rows", k=1, mode=mode)[0].id == "rows"
    with pytest.raises(ValueError):
        r.search("x", mode="nope")


# ---------- Real models ----------
@pytest.mark.skipif(
    importlib.util.find_spec("fastembed") is None, reason="fastembed not installed"
)
def test_fastembed_is_semantic():
    from harness.embedders import FastEmbedder

    e = FastEmbedder()
    q = e.embed_query(["cancel an upload"])[0]
    a, b = e.embed_doc(
        ["abort a multipart transfer", "quarterly revenue report"]
    )
    cos = lambda x, y: sum(i * j for i, j in zip(x, y))
    assert len(q) == 384 and abs(cos(q, q) - 1) < 1e-5
    assert cos(q, a) > cos(q, b)


# ---------- regression: RRF constant is not a top-k cutoff ----------
def test_rrf_returns_all_ids_beyond_k_constant():
    ranking = [[f"d{i:03d}" for i in range(100)]]
    assert len(rrf(ranking)) == 100


# ---------- regression: hybrid fuses `candidates` per list, not `k` ----------
class _RankedEmbedder:
    """Test double: query vector is [1, 0]; each doc's dense score is fixed by its text."""

    def __init__(self, scores: dict[str, float]):
        self.scores = scores
        self.name = "ranked-stub"

    def embed_doc(self, texts):
        return [[self.scores[t], (1 - self.scores[t] ** 2) ** 0.5] for t in texts]

    def embed_query(self, texts):
        return [[1.0, 0.0] for _ in texts]


def test_hybrid_uses_candidates_not_k():
    # Nine fillers beat the target on dense; only the target matches the query in BM25.
    docs = [Doc(f"a{i}", f"filler text {i}") for i in range(9)] + [Doc("zz", "invoice 2041")]
    dense = {d.text: 0.9 - 0.05 * i for i, d in enumerate(docs[:9])}
    dense["invoice 2041"] = 0.1                                  # dense rank 10
    r = HybridRetriever(docs, _RankedEmbedder(dense), candidates=20)
    assert r.search("invoice 2041", k=1, mode="hybrid")[0].id == "zz"
    # With only k=1 fetched per list, a0 (dense #1) and zz (bm25 #1) would tie and a0 would win by id.
