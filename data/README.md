# Math Map data

Source of truth for the atlas. License: **CC BY 4.0** (attribution only).

| File | Count | What it holds |
|---|---:|---|
| `cells.json` | 24 | Course cells, prerequisites, items |
| `defs.json` | 216 | Definitions, key conclusions, layers, sources |
| `results.json` | 38 | Table 16 placements grouped by status tier |
| `nodes.json` | 278 | Stable identities for all three node types, with aliases |
| `relations.json` | 525 | Confirmed directed edges (v1.26 review + v1.29 structural relations) |
| `candidates.json` | 114 | Machine-extracted, **unreviewed** relation proposals with quoted evidence |
| `aliases.json` | 191 nodes / 661 terms | Curated search aliases (synonyms, acronyms, symbols) |
| `curriculum.json` | 24 | Stage / strand coordinates used for learning-path ordering |
| `names_en.json` | 49 | English display names supplied where the string dictionary had none |
| `search.json` | 278 nodes / 532 edges | Offline search + local-graph index (mirrored as `search_data.js`) |
| `english.json` | 24 cells / 216 definitions | English mirror (statements, layers, items, notes) used by the Python tool layer |
| `knowledge.json` | 30 points (6 primary cells) | v1.38 knowledge-point layer: point, formula, pre, worked example, tier-1 drills (人教版) |
| `../assets/fonts/*.woff2` | 3 files | v1.39 STIX Two Math / Text (OFL 1.1) bundled for journal-style MathML typesetting |
| `data_audit.json` | — | Baseline and unresolved/ambiguous references |
| `schema/*.schema.json` | 8 | JSON Schema 2020-12 contracts |
| `export/nodes.csv` | 278 | Tabular node index (UTF-8 BOM) |
| `export/relations.csv` | 525 | Tabular directed edges (UTF-8 BOM) |
| `export/relations.graphml` | 525 | Confirmed directed graph for network software |
| `export/candidates.csv` | 114 | Review queue: machine candidates with status, confidence, quoted evidence |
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

## Relations (v1.23, extended in v1.26 and v1.29)

Every edge has `from`, `to`, `type`, `label_zh`, `label_en`, `provenance`:

- `requires` — `cells.json:pre` (strong) and `cells.json:soft` (weak).
- `result_relation` — exact targets from `results.json:rel` (64 edges; 58 have `reciprocal` + `pair_key`).
- `placement_reference` — exact targets from `results.json:go` (14 edges: 2 with a display-name collision resolved like the v1.22 cell search, 12 pointing to a definition key).
- `part_of` — definition → course cell (36 edges; 29 promoted candidates + 7 curated in v1.29).
- `requires` / `recommended_before` — definition-layer prerequisites and teaching-order hints (definition → definition).
- `special_case_of` / `instance_of` / `equivalent_to` / `represented_by` / `related_to` — reviewed semantics; `special_case_of` points from special to general.
- `subgroup_of` (7) / `quotient_of` (4) — v1.29 structural relations: subgroup → ambient group, quotient algebra → algebra it quotients. A `condition` field may qualify an edge (e.g. `q ≡ 0`).

`relations.json` is a reproducible output of `python build_dataset.py`; it adds
no new mathematical claims. Check `data_audit.json` for known ambiguities.

### Candidate relations (v1.24)

`candidates.json` is a **separate, unconfirmed** layer — never merged into
`relations.json` and never used in prerequisite closure or learning paths as fact:

- `part_of` (29, status `extracted`): a definition title equals a course-cell
  name / item, or (for titles of 3+ characters) is contained in an item.
- `related_to` (49, status `proposed`): a definition's strict statement or key
  result mentions another definition title. A keyword may add
  `suggested_type` (`generalizes` / `special_case_of` / `equivalent_to` /
  `applies_to`) as a machine hint only.

Every candidate carries `review_status: pending`, `confidence`,
`provenance` and an `evidence.quote`. Reviewers promote or reject by editing
source data deliberately; `data_audit.json → pending_human_review` records the
count still waiting. Graph audit: with candidates included, isolated nodes
drop from 199 to 121; candidate cycles are never treated as confirmed facts.
