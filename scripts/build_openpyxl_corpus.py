"""Build docs/corpus/openpyxl/*.md from the docstrings of the installed openpyxl.

Run: uv run python scripts/build_openpyxl_corpus.py
Deterministic: running it twice produces identical files.
"""
from __future__ import annotations

import importlib
import inspect
from pathlib import Path

import openpyxl

OUT = Path(__file__).resolve().parents[1] / "docs" / "corpus" / "openpyxl"
TARGETS = [
    "openpyxl.load_workbook",
    "openpyxl.Workbook",
    "openpyxl.worksheet.worksheet.Worksheet",
    "openpyxl.cell.cell.Cell",
]
UTILS = "openpyxl.utils"


def resolve(dotted: str):
    mod, _, attr = dotted.rpartition(".")
    return getattr(importlib.import_module(mod), attr)


def signature(obj) -> str:
    target = obj.__func__ if isinstance(obj, (staticmethod, classmethod)) else obj
    try:
        return str(inspect.signature(target))
    except (TypeError, ValueError):
        return ""


def section(name: str, obj) -> str | None:
    doc = inspect.getdoc(obj)
    if not doc:
        return None
    is_callable = callable(obj) or isinstance(obj, (staticmethod, classmethod))
    sig = signature(obj) if is_callable else ""
    return f"## {name}\n\n`{name}{sig}`\n\n{doc}\n"


def page(title: str, obj, members: list[tuple[str, object]]) -> str:
    parts = [
        f"# {title}\n",
        f"_Generated from openpyxl {openpyxl.__version__}._\n",
        (inspect.getdoc(obj) or "") + "\n",
    ]
    parts += [s for name, m in members if (s := section(name, m))]
    return "\n".join(parts)


def class_members(cls) -> list[tuple[str, object]]:
    out = []
    for name in dir(cls):  # dir() is sorted, so output is deterministic
        if name.startswith("_"):
            continue
        try:
            out.append((name, inspect.getattr_static(cls, name)))
        except AttributeError:
            continue
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for dotted in TARGETS:
        obj = resolve(dotted)
        members = class_members(obj) if inspect.isclass(obj) else []
        name = dotted.rsplit(".", 1)[-1]
        (OUT / f"{name}.md").write_text(page(dotted, obj, members), encoding="utf-8", newline="\n")
    utils = importlib.import_module(UTILS)
    funcs = [
        (n, getattr(utils, n))
        for n in dir(utils)
        if not n.startswith("_") and inspect.isfunction(getattr(utils, n))
    ]
    (OUT / "utils.md").write_text(page(UTILS, utils, funcs), encoding="utf-8", newline="\n")
    print(f"wrote {len(list(OUT.glob('*.md')))} files to {OUT}")


if __name__ == "__main__":
    main()
