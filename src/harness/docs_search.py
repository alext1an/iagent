"""Search and evaluate the harness docs corpus.

    uv run python -m harness.docs_search ids
    uv run python -m harness.docs_search search "keep formulas when saving" -k 5 --mode hybrid
    uv run python -m harness.docs_search eval eval/qrels/docs_qrels.jsonl -k 5 --out eval/qrels/last_run.json

Global options (--root, --embedder) go before the subcommand.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from harness.chunkers import load_corpus
from harness.eval_retrieval import evaluate, load_qrels
from harness.retrieval import HybridRetriever

REPO = Path(__file__).resolve().parents[2]
DEFAULT_ROOTS = [REPO / "src" / "skills", REPO / "docs" / "corpus"]


def make_embedder(kind: str):
    if kind == "hash":
        from harness.embedders import HashEmbedder
        return HashEmbedder()
    from harness.embedders import FastEmbedder
    return FastEmbedder()


def corpus(args):
    roots = [Path(r) for r in args.root] if args.root else DEFAULT_ROOTS
    docs = load_corpus([r for r in roots if r.is_dir()])
    if not docs:
        sys.exit(f"no markdown documents under {[str(r) for r in roots]}")
    return docs


def retriever(args) -> HybridRetriever:
    docs = corpus(args)
    emb = make_embedder(args.embedder)
    print(f"indexed {len(docs)} chunks with {emb.name}", file=sys.stderr)
    return HybridRetriever(docs, emb)


def cmd_ids(args) -> None:
    for d in corpus(args):
        first = next((line for line in d.text.splitlines()[1:] if line.strip()), "")
        print(f"{d.id}\t{first[:80]}")


def cmd_search(args) -> None:
    hits = retriever(args).search(args.query, k=args.k, mode=args.mode)
    for i, d in enumerate(hits, 1):
        print(f"{i:2d}. {d.id}\n    {' '.join(d.text.split())[:120]}")


def cmd_eval(args) -> None:
    r, qrels, k = retriever(args), load_qrels(args.qrels), args.k
    results = {
        mode: evaluate(lambda q, kk, m=mode: [d.id for d in r.search(q, k=kk, mode=m)], qrels, k)
        for mode in HybridRetriever.MODES
    }
    cols = [f"P@{k}", f"R@{k}", "MRR", f"nDCG@{k}"]

    def table(title, pick):
        print(f"\n{title}\n{'mode':8s}" + "".join(f"{c:>9s}" for c in cols) + f"{'n':>5s}")
        for mode, res in results.items():
            m = pick(res)
            if m:
                print(f"{mode:8s}" + "".join(f"{m[c]:9.3f}" for c in cols) + f"{m['n']:5d}")

    table("ALL", lambda res: res["mean"])
    for kind in sorted({kd for res in results.values() for kd in res["by_kind"]}):
        table(f"kind={kind}", lambda res, kd=kind: res["by_kind"].get(kd))
    if args.out:
        Path(args.out).write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(f"\nper-query results written to {args.out}")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="docs_search")
    p.add_argument("--root", action="append", help="corpus root (repeatable)")
    p.add_argument("--embedder", choices=["fastembed", "hash"], default="fastembed")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ids").set_defaults(fn=cmd_ids)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("-k", type=int, default=5)
    s.add_argument("--mode", choices=HybridRetriever.MODES, default="hybrid")
    s.set_defaults(fn=cmd_search)
    e = sub.add_parser("eval")
    e.add_argument("qrels")
    e.add_argument("-k", type=int, default=5)
    e.add_argument("--out")
    e.set_defaults(fn=cmd_eval)
    args = p.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
