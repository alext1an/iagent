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
