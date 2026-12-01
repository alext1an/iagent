from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from harness.retrieval import Doc

HEADING = re.compile(r"^(#{1,3})\s+(.*\S)\s*$")


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def chunk_markdown(path, root) -> list[Doc]:
    path, root = Path(path), Path(root)
    rel = path.relative_to(root).as_posix()
    sections: list[tuple[list[str], str]] = []
    titles: list[str] = []
    body: list[str] = []
    in_code = False

    def flush():
        text = "\n".join(body).strip()
        if text:
            sections.append((list(titles), text))

    for line in path.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("```"):
            in_code = not in_code
            body.append(line)
            continue
        m = None if in_code else HEADING.match(line)
        if m:
            flush()
            body = []
            level = len(m.group(1))
            titles = titles[: level - 1] + [m.group(2)]
        else:
            body.append(line)
    flush()

    docs, seen = [], Counter()
    for t, text in sections:
        base = rel + ("#" + "/".join(_slug(x) for x in t) if t else "")
        seen[base] += 1
        doc_id = base if seen[base] == 1 else f"{base}-{seen[base]}"
        header = " > ".join([rel] + t)
        docs.append(Doc(doc_id, f"{header}\n{text}", {"source": rel, "kind": "doc"}))
    return docs


def load_corpus(roots) -> list[Doc]:
    """Recursively find *.md files in each root directory. The id is relative to the parent of the root directory, so include the root directory name to avoid conflicts between roots."""
    docs: list[Doc] = []
    for root in map(Path, roots):
        for p in sorted(root.rglob("*.md")):
            docs += chunk_markdown(p, root.parent)
    return docs