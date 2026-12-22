# Contributing

The most valuable thing you can do here is **disagree with the structure**.

Definitions and visuals can be improved incrementally, but a wrong prerequisite edge quietly poisons everything downstream — the diagnostic engine, the learning paths, and every student who gets sent back to the wrong chapter.

---

## The three kinds of contribution, ranked by value

### 1. Fix a prerequisite edge ← highest value

Every cell has a `pre` array: the cells that must come before it.

```json
{
  "id": "j_quad",
  "name": "一元二次方程",
  "pre": ["s_letter", "j_real"],
  "note": "解析式 × 等式变形"
}
```

If you think an edge is wrong, open an issue with the **Wrong prerequisite edge** template:

> **Edge**: `j_sys → j_func`
> **Claim**: this is reversed in Chinese textbooks. Systems of two linear equations are taught in Grade 7, linear functions in Grade 8.
> **Evidence**: 人教版七年级下册 §8, 八年级下册 §19.

That's it. Evidence from an actual syllabus settles it faster than any argument.

**Three edges have already been reversed or removed this way.** It is not a theoretical request.

### 2. Add a cell for upper-division or graduate mathematics

The map currently stops at undergraduate. Differential geometry, algebraic topology,
commutative algebra, representation theory, measure theory are all thin or missing.

A cell needs seven fields in the source data:

| Field | What goes in it | Standard |
|---|---|---|
| `id` | unique short ID, stage-prefixed | e.g. `b_calc` (never reuse or rename) |
| `name` | 中文名 | Use the term from a standard textbook, not a paraphrase |
| `pre` / `soft` | IDs of prerequisite cells | Hard = can B be learned without A? Soft = recommended context |
| `items` | 4–7 knowledge points, in teaching order | Each must be testable in one diagnostic question |
| `note` | 说明 | Concrete, not a formula placeholder |
| `draw` | visual key or `null` | Drawing key from the existing canvas engine |
| `stage` | 学段 | One of the four existing stages |

A matching strict definition (60–120 字, real sources) is added to `data/defs.json`;
its three-layer explanation (`e` / `w` / `l`) is required for every definition.

An English name, an English note and the three-layer explanation (`e` / `w` / `l`)
follow the same entry in `data/defs.json` and `layers_en.js`; after editing source
JSON, run `python build_dataset.py` so the package's `nodes.json`, `relations.json`
and exports stay in sync.

### 3. Correct a definition, a source, or a placement

Table 16 rows (`data/results.json`) carry placement, tier, status, seven coordinates
and links. A wrong source, a mis-filed result, or a missing verification level is a
real improvement. Use the **Content error** template.

Disagreeing with a classification marked **map classification** (结构阶数 k, 封装层数,
地位五档) is also a valid issue — say what the classification gets wrong and, if you
can, what it should be instead.

### 4. Review a candidate relation (v1.24 review queue)

`data/candidates.json` holds 78 machine-extracted, **unreviewed** proposals
(29 `part_of` definition → course cell; 49 `related_to` sentence mentions).
Each has a `review_status: pending`, a confidence level and an `evidence.quote`.
To accept one (review queue unchanged since v1.24):

1. Check the quoted sentence in `data/defs.json` (or the cell item for `part_of`).
2. Add the edge by hand to the confirmed layer: either the structured source
   (`pre` / `soft` in `data/cells.json`, `go` in `data/results.json`) or an entry
   in `data/candidates.json` with `review_status: accepted` and a note.
   Accepted edges are promoted to `relations.json` only by a deliberate edit —
   the build script never auto-promotes.
3. Run `python build_dataset.py` and the test suite; `data_audit.json` records
   how many candidates remain pending.

Rejected proposals should be documented (issue or a `rejected` status with a reason)
rather than silently deleted.

### 5. Translate or fix bilingual text

The site is bilingual (中文 / English). A sentence that is still only in one language,
or a term translated against a glossary instead of a textbook, is worth fixing. Terms
follow Stewart, Strang, Axler, Rudin and Durrett.

---

## What is *not* wanted

- **More cells for the sake of count.** 171 is enough to make the point. A padded cell is worse than an empty one.
- **Speculative edges** ("these feel related"). Every edge must survive the question *can B be learned without A?*
- **Reformatting PRs.** The files are hand-written single-file HTML on purpose. Running a formatter over them creates diffs nobody can review.
- **Unverified claims about AI results.** Anything added to table 16 must name its verification level and a source that can be checked.

---

## How to actually submit

The page and the JSON are kept in sync by a script — `data/defs.json` is the source
of truth for definitions and the page receives them through `DEF6`:

1. Edit `data/defs.json` (for a definition), `data/cells.json` (for a course cell), or
   `data/results.json` (for table 16) — not the HTML directly. Leave `data/ids.json`
   untouched for existing nodes; the build script assigns a new ID to any new definition
   or result.
2. Run `python build_dataset.py` to assign permanent IDs, rebuild `nodes.json` /
   `relations.json`, regenerate `candidates.json`, `aliases`-augmented `nodes.json`,
   `search.json` / `search_data.js`, `results_data.js` and refresh both the package
   mirror and CSV/GraphML/zip exports. New English display names for definitions
   go in `data/names_en.json` when `mm_strings.js` has none; search aliases go in
   `data/aliases.json`.
3. Run `python sync_defs.py` to inject definition changes into `math-map.html`.
4. For English, update `defs_en.js` / `layers_en.js` (or add the English name to
   `i18n.js` for a new cell).
5. Run `python -m unittest discover -s tests -v` and `node verify_closure.js`, then
   commit. The pre-commit hook compares `data/defs.json` with `math-map.html`.
6. Open a PR with a one-line description of what changed and why.

Definitions are bilingual; keep both languages in sync. Never renumber an existing ID.
Display names remain the legacy `#d/<display key>` / `#r/<display name>` routes.

If you'd rather not deal with git at all: open an issue with the JSON object pasted in a code block. That works too.

---

## Style rules (the ones that actually matter)

**Definitions.** Write the definition a textbook would print, not the explanation
a teacher would give. "A group is a set with an associative binary operation,
an identity, and inverses" — not "a group is like a dance where everyone has a partner."

**Chinese typography.** Use full-width punctuation in Chinese text. Math symbols
stay in Unicode (χ, π₁, ≅, ⊗), not LaTeX.

**No images.** Every visual must be generated by code. This is what keeps the
whole thing a single file that works offline.

**Three kinds of statement stay apart.** A standard theorem, a classification this
map proposes (mark it), and an intuitive explanation are different claims. Do not
write one as another.

---

## Code of conduct

Be useful. Correct errors directly, without softening them into vagueness, and
without making it personal. The goal is a map that is *right*, not one that is
pleasant to edit. See [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
