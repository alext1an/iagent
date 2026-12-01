from harness.chunkers import chunk_markdown

# ---------- Chunking ----------
MD = """intro before headings
# Spreadsheet
Overview text.
```bash
# this is a comment, not a heading
uv run sheetagent
```
## Saving
Use data_only=False to keep formulas.
## Empty
### Deep
deep text
## Saving
second saving section
"""


def test_chunk_markdown(tmp_path):
    (tmp_path / "skills").mkdir()
    f = tmp_path / "skills" / "s.md"
    f.write_text(MD, encoding="utf-8")
    docs = chunk_markdown(f, root=tmp_path)
    assert [d.id for d in docs] == [
        "skills/s.md",
        "skills/s.md#spreadsheet",
        "skills/s.md#spreadsheet/saving",
        "skills/s.md#spreadsheet/empty/deep",
        "skills/s.md#spreadsheet/saving-2",
    ]
    assert "this is a comment" in docs[1].text
    assert docs[3].text.splitlines()[0] == "skills/s.md > Spreadsheet > Empty > Deep"
    assert docs[2].meta == {"source": "skills/s.md", "kind": "doc"}