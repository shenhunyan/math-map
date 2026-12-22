# Math Map data

Source of truth for the atlas. License: **CC BY 4.0** (attribution only).

| File | Count | What it holds |
|---|---:|---|
| `cells.json` | 24 | Course cells, prerequisites, items |
| `defs.json` | 202 | Definitions, key conclusions, layers, sources |
| `results.json` | 38 | Table 16 placements grouped by status tier |
| `nodes.json` | 264 | Stable identities for all three node types |
| `relations.json` | 117 | Directed edges extracted from existing fields |
| `data_audit.json` | — | Baseline and unresolved/ambiguous references |
| `schema/*.schema.json` | 6 | JSON Schema 2020-12 contracts |
| `export/nodes.csv` | 264 | Tabular node index (UTF-8 BOM) |
| `export/relations.csv` | 117 | Tabular directed edges (UTF-8 BOM) |
| `export/relations.graphml` | 117 | Directed graph for network software |
| `export/math-map-data.zip` | — | Self-contained data bundle with manifest |

## Identity convention (v1.23)

Stable node IDs replace display names as program keys. The mapping lives in
`ids.json`; existing entries are never renumbered. Keep a record's existing `id`
when renaming its display key: the old key is preserved under
`aliases.definition` / `aliases.result` for compatibility.

- Course cell: `s_frac`
- Definition: `def_001` (for the key `定点`)
- Result: `res_001` (for `勾股定理`)

The legacy display fields (`name` / dictionary keys / `n`) and `#c/ #d/ #r/`
routes remain keyed by the original human-facing names. A definition and a result
sharing the same Chinese title (for example `勾股定理`) remain distinct nodes.

## Relations (v1.23)

Every edge has `from`, `to`, `type`, `label_zh`, `label_en`, `provenance`:

- `requires` — `cells.json:pre` (strong) and `cells.json:soft` (weak).
- `result_relation` — exact targets from `results.json:rel` (64 edges; 58 have `reciprocal` + `pair_key`).
- `placement_reference` — exact targets from `results.json:go` (14 edges: 2 with a display-name collision resolved like the v1.22 cell search, 12 pointing to a definition key).

`relations.json` is a reproducible output of `python build_dataset.py`; it adds
no new mathematical claims. Check `data_audit.json` for known ambiguities.
