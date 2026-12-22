# Math Map · examples

Small, dependency-free scripts that use the `mathmap` package on the atlas data.
Run them from the repository root (`python examples/<name>.py`); they write only
to the target path you pass (default `out/`).

| Script | What it shows | Try |
|---|---|---|
| `learning_path.py` | Local graph algorithm: what course cells are still missing between "known" and "target" | `python examples/learning_path.py 概率论与数理统计 高中` |
| `obsidian_export.py` | 264 Markdown notes with `[[wikilinks]]` for Obsidian; confirmed and candidate edges kept apart | `python examples/obsidian_export.py out/obsidian` |
| `anki_cards.py` | 202 review cards (one per definition) as a tab-separated Anki import | `python examples/anki_cards.py out/anki_cards.tsv` |
| `rag_index.py` | One JSONL record per node, ready as a retrieval corpus for a question-answering system | `python examples/rag_index.py out/rag.jsonl --include-results` |
| `branch_dependencies.py` | Six-strand dependency statistics: cross-strand prerequisite edges and closure depth | `python examples/branch_dependencies.py` |

Shared rules:

- Every node has a permanent ID (`s_frac`, `def_001`…`def_202`, `res_001`…`res_038`).
  Use the ID in programs and citations; names are display labels.
- `relations.json` is the confirmed layer. `candidates.json` is machine-extracted,
  unreviewed, and never enters prerequisite closure or a learning path as fact.
- `learning_path.py` refuses a target that has no course-cell binding instead of
  guessing a path; read its warning lines.

For a learning path as JSON (handy in other programs):

```bash
python examples/learning_path.py --json b_linalg 初中
```
