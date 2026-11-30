from harness.retrieval import BM25Index, tokenize


# ---------- BM25 ----------
def test_tokenize():
    assert tokenize("INV-2041 Revenue!") == ["inv", "2041", "revenue"]


def test_bm25_literal_and_positive_idf():
    idx = BM25Index()
    idx.add("a", "revenue east region")
    idx.add("b", "revenue west region inv 2041")
    idx.add("c", "revenue north")
    hits = idx.search("inv 2041")
    assert hits[0][0] == "b" and len(hits) == 1
    common = idx.search("revenue")
    assert len(common) == 3 and all(s > 0 for _, s in common)


def test_bm25_tf_saturation():
    one, ten = BM25Index(), BM25Index()
    for idx, n in ((one, 1), (ten, 10)):
        idx.add("d", " ".join(["revenue"] * n + ["x"] * (10 - n)))
        idx.add("other", "cost x x x x x x x x x")
    s1, s10 = one.search("revenue")[0][1], ten.search("revenue")[0][1]
    assert s1 < s10 < 10 * s1
