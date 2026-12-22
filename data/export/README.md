# Math Map data bundle

A static, read-only mathematical knowledge network. License: **CC BY 4.0**.

- `nodes.json` — 264 identity records for course cells, definitions and placed results
- `relations.json` — 117 confirmed directed relations extracted from existing fields
- `candidates.json` — 78 machine-extracted, unreviewed relation proposals (separate layer; never prerequisite facts)
- `aliases.json`, `curriculum.json`, `search.json` — aliases, stage/strand order and the offline search index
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

The bundle contains no new mathematical claims. Confirmed relationships only
restate `pre`, `soft`, `rel` and `go` already present in the source data. Read
`relations.json` edge fields (`resolution`, `review_status`) before using
`placement_reference` edges; 12 point at definition keys and 2 involve a
same-title cell/definition collision — since v1.24 the page opens both by
node ID. `candidates.json` is machine text-extraction for review only: do not
count it as confirmed mathematics.
