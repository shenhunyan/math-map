# Math Map data bundle

A static, read-only mathematical knowledge network. License: **CC BY 4.0**.

- `nodes.json` — 278 identity records for course cells, definitions and placed results
- `relations.json` — 525 confirmed directed relations (v1.32 vocabulary; legacy edges, promoted candidates, curated definition-layer links, structural relations)
- `candidate_reviews.json` — 114 review decisions (104 accepted, 7 deferred, 3 rejected) with rationale
- `candidates.json` — 114 machine-extracted relation proposals with their v1.26 review status
- `relations_curated.json` — curated relation source and legacy-edge reclassifications
- `aliases.json`, `curriculum.json`, `search.json` — aliases, stage/strand order and the offline search index
- `english.json` — English mirror for the Python tool layer (v1.33)
- `knowledge.json` — knowledge-point layer for the six primary-school cells: 30 points with worked examples and tier-1 drills (v1.38)
- `ids.json` — ID registry plus historical display-key aliases
- `schema/*.schema.json` — JSON Schema 2020-12 contracts
- `nodes.csv`, `relations.csv`, `candidates.csv` — UTF-8 tables (BOM included for Excel)
- `relations.graphml` — directed graph for Gephi and network tools
- `math-map-data.zip` — this bundle plus `manifest.json`

Identity is permanent: course cells keep their stage-prefixed short IDs, while
definitions are `def_NNN` and results are `res_NNN`. Display names are kept in
`name_zh` / `name_en`; the legacy route key is in `source_key`. The current mapping
is in `ids.json`; existing IDs are never renumbered.

Old URL fragments (`#c/…`, `#d/…`, `#r/…`) keep using the original display
names; they do not change when a node gets a permanent numeric ID.

The bundle contains reviewed relations. v1.26 promoted 71 accepted machine candidates and added evidence-bearing curated definition-layer links; v1.29 adds 12 curated edges (part_of, quotient_of, special_case_of) and refines 7 generic edges into subgroup_of; every reviewed edge carries a rationale and review status. Read
`relations.json` edge fields (`resolution`, `review_status`) before using
`placement_reference` edges; 12 point at definition keys and 2 involve a
same-title cell/definition collision — since v1.24 the page opens both by
node ID. `candidates.json` is machine text-extraction for review only: do not
count it as confirmed mathematics.
