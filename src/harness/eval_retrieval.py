from __future__ import annotations

import json
import math
from pathlib import Path


def precision_at_k(retrieved: list[str], relevant: list[str], k: int) -> float:
    return sum(1 for r in retrieved[:k] if r in relevant) / k


def recall_at_k(retrieved: list[str], relevant: list[str], k: int) -> float:
    if not relevant:
        return 0.0
    return sum(1 for r in retrieved[:k] if r in relevant) / len(relevant)


def reciprocal_rank(retrieved: list[str], relevant: list[str]) -> float:
    for i, r in enumerate(retrieved):
        if r in relevant:
            return 1 / (i + 1)
    return 0.0


def ndcg_at_k(retrieved: list[str], grades: dict[str, int], k: int) -> float:
    dcg = sum(
        grades.get(d, 0) / math.log2(i + 1)
        for i, d in enumerate(retrieved[:k], start=1)
    )
    ideal = sorted((g for g in grades.values() if g > 0), reverse=True)[:k]
    idcg = sum(g / math.log2(i + 1) for i, g in enumerate(ideal, start=1))
    return dcg / idcg if idcg else 0.0


def evaluate(search, qrels: list[dict], k: int = 5) -> dict:
    """search(query, k) -> list[str] document id."""
    per = []
    for q in qrels:
        grades = q["gold"]
        relevant = {d for d, g in grades.items() if g > 0}
        got = list(search(q["query"], k))[:k]
        per.append({
            "qid": q["qid"],
            "kind": q.get("kind", "other"),
            f"P@{k}": precision_at_k(got, relevant, k),
            f"R@{k}": recall_at_k(got, relevant, k),
            "RR": reciprocal_rank(got, relevant),
            f"nDCG@{k}": ndcg_at_k(got, grades, k),
            "retrieved": got,
        })

    def summarize(rows: list[dict]) -> dict:
        n = len(rows)
        avg = lambda key: sum(r[key] for r in rows) / n
        return {
            f"P@{k}": avg(f"P@{k}"),
            f"R@{k}": avg(f"R@{k}"),
            "MRR": avg("RR"),
            f"nDCG@{k}": avg(f"nDCG@{k}"),
            "n": n,
        }

    groups: dict[str, list] = {}
    for r in per:
        groups.setdefault(r["kind"], []).append(r)
    return {
        "mean": summarize(per) if per else {},
        "by_kind": {
            kind: summarize(rows)
            for kind, rows in groups.items()
        },
        "per_query": per,
    }


def load_qrels(path: str | Path) -> list[dict]:
    out = []
    for n, line in enumerate(
        Path(path).read_text(encoding="utf-8").splitlines(), start=1
    ):
        if not line.strip():
            continue
        try:
            q = json.loads(line)
        except json.JSONDecodeError as e:
            raise ValueError(f"line {n}: invalid JSON: {e}") from e
        missing = [f for f in ("qid", "query", "gold") if f not in q]
        if missing:
            raise ValueError(f"line {n}: missing {missing}")
        out.append(q)
    return out
