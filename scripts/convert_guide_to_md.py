"""One-off: convert docs/corpus/openpyxl-guide/*.rst to Markdown with pandoc.

Run:  uv run --with pypandoc_binary python scripts/convert_guide_to_md.py
Output: docs/corpus/openpyxl-guide-md/<same relative path>.md (committed; re-run only if the rst changes).
The rst sources stay as the record of what was fetched; load_corpus only reads *.md.
"""
from __future__ import annotations

from pathlib import Path

import pypandoc

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "docs" / "corpus" / "openpyxl-guide"
OUT = REPO / "docs" / "corpus" / "openpyxl-guide-md"


def doctest_to_literal(text: str) -> str:
    """Wrap '>>>' doctest runs (prompt + output lines up to a blank line) in rst literal
    blocks, so pandoc emits fenced code instead of escaped prose."""
    lines, out, i = text.splitlines(), [], 0
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith(">>>") and not (out and out[-1].startswith("    ")):
            indent = len(line) - len(line.lstrip())
            out += ["::", ""]
            while i < len(lines) and lines[i].strip():
                out.append("    " + lines[i][indent:])
                i += 1
            out.append("")
            continue
        out.append(line)
        i += 1
    return "\n".join(out) + "\n"


def main() -> None:
    n = 0
    for rst in sorted(SRC.rglob("*.rst")):
        dest = OUT / rst.relative_to(SRC).with_suffix(".md")
        dest.parent.mkdir(parents=True, exist_ok=True)
        src = doctest_to_literal(rst.read_text(encoding="utf-8"))
        md = pypandoc.convert_text(src, "gfm", format="rst",
                                   extra_args=["--wrap=none", "--markdown-headings=atx"])
        dest.write_text(md, encoding="utf-8", newline="\n")
        n += 1
    print(f"converted {n} pages -> {OUT}")


if __name__ == "__main__":
    main()
