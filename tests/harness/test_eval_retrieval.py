import math

import pytest

from harness.eval_retrieval import (
    evaluate,
    load_qrels,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)


# ---------- Metrics ----------
def test_precision_recall():
    r, rel = ["a", "x", "b", "y"], {"a", "b", "c"}
    assert precision_at_k(r, rel, 2) == 0.5
    assert precision_at_k(["a"], {"a"}, 5) == 0.2
    assert recall_at_k(r, rel, 1) == pytest.approx(1 / 3)
    assert recall_at_k(r, rel, 4) == pytest.approx(2 / 3)
    assert recall_at_k(r, set(), 4) == 0.0


def test_reciprocal_rank():
    assert reciprocal_rank(["a", "x"], {"a"}) == 1.0
    assert reciprocal_rank(["x", "a"], {"a"}) == 0.5
    assert reciprocal_rank(["x", "y"], {"a"}) == 0.0


def test_ndcg():
    g = {"a": 3, "b": 2, "c": 1}
    dcg = 2 / math.log2(2) + 3 / math.log2(3)
    idcg = 3 / math.log2(2) + 2 / math.log2(3) + 1 / math.log2(4)
    assert ndcg_at_k(["b", "a", "x"], g, 3) == pytest.approx(dcg / idcg)
    assert ndcg_at_k(["a", "b", "c"], g, 3) == pytest.approx(1.0)
    assert ndcg_at_k(["x"], {}, 3) == 0.0


def test_evaluate_and_slices():
    qrels = [
        {"qid": "q1", "query": "alpha", "kind": "literal", "gold": {"d1": 2}},
        {"qid": "q2", "query": "beta", "kind": "paraphrase", "gold": {"d2": 1, "d3": 0}},
    ]
    fake = {"alpha": ["d1", "d9"], "beta": ["d9", "d2"]}
    out = evaluate(lambda q, k: fake[q][:k], qrels, k=5)
    assert out["mean"]["MRR"] == pytest.approx(0.75) and out["mean"]["n"] == 2
    assert out["by_kind"]["literal"]["R@5"] == 1.0
    assert out["by_kind"]["paraphrase"]["MRR"] == 0.5


def test_load_qrels_reports_line(tmp_path):
    p = tmp_path / "q.jsonl"
    p.write_text('{"qid": "q1", "query": "a", "gold": {"d": 1}}\n\n{"qid": "q2"}\n')
    with pytest.raises(ValueError, match="line 3"):
        load_qrels(p)