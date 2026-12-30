<div align="center">

# Math Map

**An interactive atlas of mathematics.**

Find where a mathematical idea belongs — what it depends on, what it unlocks, and where human knowledge ends.

[**Open the map →**](https://shenhunyan.github.io/math-map/) · [中文](#中文) · [Use the data](#use-the-data) · [Offline copy](#get-a-copy)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24246636.svg)](https://doi.org/10.5281/zenodo.24246636)
[![License: AGPL v3](https://img.shields.io/badge/code-AGPL--3.0--or--later-b3541e)](LICENSE)
[![Content: CC BY-SA 4.0](https://img.shields.io/badge/content-CC%20BY--SA%204.0-2b4f81)](LICENSES.md)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-6a6155)](LICENSES.md)

[![The map — 171 cells, four stages, six strands](assets/map.png)](https://shenhunyan.github.io/math-map/math-map.html)

*24 course cells · 125 knowledge points · 171 catalogue cells (166 open into a draggable visual) · 216 definitions · 16 tables · 38 theorems and open problems placed by cell, tier and status · offline search, learning paths and a local knowledge graph.*

</div>

---

## What it is

Most math resources are organised as lists — by grade, by alphabet, by topic. **Math Map is organised by relationship**: what must come before what, what can be skipped, what is a special case of what, and where a result or an open problem sits in the whole field.

It is one static HTML file you can open offline, in Chinese or English, with no build step, no CDN and no tracking. A small Python package exposes the same data as JSON.

## What v1.26 adds: a reviewed relation network

- **484 confirmed relations** (from 117; later versions revise the count — see v1.30): the 78 machine candidates are now reviewed — **71 accepted and promoted, 7 deferred** with written reasons; 8 legacy prerequisite edges that merely encoded textbook order were reclassified as `recommended_before` or `related_to`; and the definition layer is linked with evidence-bearing curated relations (`requires`, `special_case_of`, `instance_of`, `equivalent_to`, `represented_by`, `part_of`, `related_to`).
- **No isolated nodes**: all 264 nodes sit in one connected component (was 199 isolated nodes, 75% of the graph).
- **A typed vocabulary** — `requires` vs `recommended_before` are now separate types (teaching order is no longer passed off as logical necessity); `special_case_of` points from the special to the general concept; inverse labels are generated in the UI. Every reviewed edge carries `provenance`, `review_status: human_reviewed`, a short evidence sentence and, where needed, an optional condition.
- **Every decision is traceable**: `data/candidate_reviews.json` holds all 78 verdicts and reasons; `data/relations_curated.json` holds the curated source and the 8 reclassifications; `data/data_audit.json` records the summary. The 7 deferred candidates stay visibly marked as unconfirmed leads inside the knowledge panel and local graph.
- **Knowledge panel** now shows typed sections for a definition (prerequisites, generalises, special cases, instances, equivalence, representations, applied-to, taught-in, related, and their reverse directions), and the local graph gained a fourth confirmed-relation category.
- **29 candidate `part_of` mappings are now confirmed**, so learning paths resolve definition targets through `confirmed:part_of` without a pending-review warning.

## What v1.43 adds: 14 definitions gain a course-cell home; the 114 without one are labelled by scope

- **14 evidenced `part_of` edges** (`curated:v1.43`, each with an evidence sentence) attach definitions that really are course-cell content: `d = 1` / `d = 2` → 一次与二次函数; `σ 改符号 · 一次项` (b changes sign, Viète) → 一元二次方程; `σ 改符号 · Δ 变号` (roots escape to ±i) → 复数与复平面; `系数 = 多项式系数 n!/(i!j!k!)` → 数列（二项式定理）; the 1–4 unknown linear equations → 用字母表示数 / 线性方程组解的结构 / 空间解析几何; `𝔽 换域 · 五次扩张` → 实数完备与数系结构; `σ 改符号 · 二次型符号差` → 线性代数; `ax + b` → 一次与二次函数; `R² 的元素` → 数对与坐标系; `紧致二次曲面` → 空间解析几何.
- **Resolvable definitions 88 → 102 of 216; `no_home` 128 → 114**, `part_of` 39 → **53**, confirmed relations 525 → **539**.
- **Scope label `sc` for the remaining 114** (`defs.json`, `search.json`, `get_concept`): `table2` 13, `table3` 16, `table5` 11, `table6` 9, `table9` 24, `table15` 3, `research` 38. These are definitions that belong to the map's other tables (operator level × nesting, topology × local model, finite groups, timeline, logic/computability/fractals/homology, packaged algebras) or are research-level objects — not items of the 24 course cells, so no course-cell home is invented.
- **Page**: a definition node without a course-cell home shows a 「归属域（不在 24 个课程格）」 block naming the table it belongs to; the `no_home` warning of the learning path now says the same in one line. `get_concept` returns `scope`.
- **Tests**: 128 unittest cases pass (new `test_v143_course_cell_homes_and_scope_labels`: 14 evidenced edges, each resolves to its cell, 114 remaining with allowed scope labels, scope only on homed-less definitions, `get_concept` exposes `scope`).

## What v1.42 adds: the 考研 overlay deepens — paper structure, weights, exclusions, typical questions, catch-up chain

- **`kaoyan._meta.paper`**: 150 points / 180 min; 10 single-choice × 5 = 50, 6 fill-ins × 5 = 30, 6 free-response = 70.
- **Per-paper `weights` / `excluded` / `excluded_note`**: 数一 高数 56 / 线代 22 / 概率 22; 数二 78 / 22 (no probability); 数三 56 / 22 / 22. 数二 excludes vector algebra & analytic geometry, directional derivatives, triple integrals, line/surface integrals, infinite series (with Fourier), probability and difference equations; 数三 excludes vector algebra & analytic geometry, triple integrals, line/surface integrals and Fourier series; 数一 only excludes difference equations.
- **Per-chapter `qtypes`** (typical exam questions): 3 per chapter, 15 chapters.
- **Page `renderKy`**: paper-structure bar, per-paper weight badges, "not on this paper" list, a `常见题型` line per chapter, and a **catch-up chain** — the prerequisite closure of the paper's chapters, minus the points already attached, grouped 小学/初中/高中/本科 with jump buttons and topological level order (数一 31, 数二 27, 数三 33).
- **Tools**: `get_knowledge_point{kaoyan}` now returns `paper` and per-chapter `qtypes`.
- **Tests**: 127 unittest cases pass (new `test_kaoyan_v142_structure` covers paper totals, weight sums, per-paper exclusions, qtypes and the 31/27/33 chain counts).

## What v1.41 adds: card prose typeset as MathML + implicit-error fix + 125-question diagnosis bank

- **Knowledge-card prose now goes through MathML** (`renderKp` in `math-map.html`): `point`, worked-example `q`/`steps`/`answer`, drill `q`/`opts`/`a`/`explain`, and `source` are rendered with `MM_MATH.rich()` (falling back to `esc()`), so inline fractions and relations in sentences are set as MathML too — 925 of 1,914 text fields contain math. A new `kpf()` helper keeps escaping intact; no Chinese character is swallowed into a formula (checked across all 125 points).
- **Implicit-curve error fix committed** (`fitting-lab.html` + `fit-engine.js`): `errorOf()` compared the gradient object `{x, y}` with a number (`g > 1e-9`), which is always false in JS, so every implicit fit (conic, cubic) reported `rmse = 0`. Now divides by `Math.hypot(g.x, g.y)`; a noisy ellipse reports a real, growing error (0.0042 → 0.0355), a perfect ellipse still ≈ 1e-4. Two regression tests added.
- **Diagnosis bank reaches 125 questions** (`diagnose.html`): the one missing item `g_mat#4` ("部分教材为选学") now has question 高中-25; `__QS` and `__ITEMS` both 125, one question per course item.
- **Tests**: 126 unittest cases pass (up from 122; `test_mathml.py` now 15 with the three page-wiring/item-text/implicit-error cases). Single file `数学地图_v1.41.html` rebuilt, headless run 0 errors.

## What v1.40 adds: knowledge points for every stage + a postgraduate-exam (考研) syllabus map + MathML on all tool pages

- **`data/knowledge.json` now covers all 24 course cells, 125 points** — the 30 primary points from v1.38 plus middle school (30), high school (31) and undergraduate (34). One point per `cells.json:items[i]` (ID `kp_<cell>_<i>`); each has a one-line `point`, `formula`, explicit `pre` prerequisites (178 edges, cross-stage included), one worked `example` with steps, two tier-1 `drills` (125 fill-in + 125 choice, answer + one-line explanation), and a textbook source (人教版 for K-12; 同济 高等数学/线性代数 and 浙大 概率论与数理统计 for undergraduate).
- **Postgraduate-exam syllabus overlay `kaoyan`** (top-level key in `knowledge.json`; no new course cell): 3 papers (数一 / 数二 / 数三) × 15 chapters (calculus 7, linear algebra 4, probability & statistics 4), each listing `topics`, the undergraduate knowledge-point IDs it maps to (`kp`), a one-line `note` and one warm-up `drill`. It is additive and validated by `build_dataset.py` (every `kp` reference must exist).
- **Page**: `renderKp` now renders on every cell; the course-map view gains a 「考研数学考纲对照」 panel (`#kyBox`) with three paper tabs, chapters, jump buttons that open the corresponding cell, and a collapsible answer per drill.
- **Tools**: `get_knowledge_point` reports points for all 24 cells and gains a `kaoyan` argument (`all` / `math1` / `math2` / `math3` / chapter ID such as `ky_hl_4`). `get_concept` now returns `knowledge_point_count` > 0 for undergraduate cells as well (e.g. `b_calc` → 7). MCP and HTTP expose the new argument automatically.
- **MathML on the other pages**: `variations.html` (1,998 form cards, seed badges, error table, fault-finder Q&A), `fitting-lab.html` (the multi-line `eqbox` expressions and the complex-circle `fxline`) and `diagnose.html` (question stems and options via `MM_MATH.rich`, with the old `<sup>` fallback) now load `mathml.js` and share the `math.mm` rules; `tools_cfg.json` adds `mathml.js` to the standalone packages. `index.html` has no formulas and was left alone.
- **`mathml.js` v1.40**: ASCII `-` / `?` / `'` join the formula character set (question-bank notation such as `(2 + i)(3 - i) = ?` and `f'(e)` no longer breaks); ASCII aliases `sqrt(...)`, `pi`, `oo`/`infty`, `int_/iint_/iiint_/oint_/sum_/prod_`, `->`, `<=`, `>=` are read as their Unicode operators; row-wise matrices `[[a, b], [c, d]]` and `det[[…],[…]]` become `mtable`; `split()` no longer drops the trailing space before a Chinese character ("把 0 到 1" stayed glued as "把 0到1").
- **Tests**: 122 unittest cases pass (`test_knowledge.py` 14: full 24-cell coverage, 125 points, the 考研 layer's 3 papers / 15 chapters and reference integrity; `test_mathml.py` 11 unchanged; `test_tools.py` 17 with Q68 now expecting 7 points for `b_calc`). `sync_defs --check` 216/216, `verify_closure` PASS.
- **Headless checks (single file `数学地图_v1.40.html`, 2,585 KB, 0 errors)**: eight sampled cells across stages show their cards (5–7 each) with `<math>` formulas (e.g. `b_calc` has 12 `mfrac`); the 考研 panel shows 3 tabs / 15 chapters / 42 jump buttons / 15 drills, 数二 tab shows 10 chapters, clicking a `b_calc` button opens the cell modal with 7 cards; `variations.html` 1,554 of 1,998 form cards contain `<math>`, 601 `mfrac`, 0 flat `digit/digit` slashes; `fitting-lab.html` `eqbox` renders 2 `<math>` after a row click; `diagnose.html` stem `解 2x² − 3x − 2 = 0` is MathML; 159 demos 0 errors 0 blanks; English-mode canvas texts 672 with 0 CJK; 556 path + 8 search outputs identical to v1.39.
- Data counts unchanged: 216 definitions / 278 nodes / 525 relations / 114 candidates / 24 cells. Not pushed; no Release / Zenodo.

## What v1.39 adds: journal-style math typesetting (MathML + bundled STIX Two fonts)

Formulas were plain text (`x = [−b ± √(b² − 4ac)] / 2a`, `∫ₐᵇ f`, `Σx / n`): fractions were set inline with a slash, the radical had no bar, limits sat on one line. They are now real MathML, rendered by the browser's math layout with **STIX Two**, the font family used by scientific publishers:

- **New `mathml.js`** (dependency-free): parses the project's plain-text formulas into MathML — `mfrac` for stacked fractions (nested ones too), `msqrt` with a vinculum, `munderover`/`munder`/`mover` so ∫, ∬, ∭, ∑, ∏ and `lim` carry their limits above/below, `msup`/`msub`/`msubsup`, `mover accent` for x̄ and x̂, `mtable` for `[a b; c d]` matrices, upright function names (sin, det, rank, …) and italic variables. It also finds formulas **inside prose** (Chinese and English), cutting runs into `buf + <math>` only where the span really is a formula.
- **Bundled fonts**: `assets/fonts/stix-two-math.woff2` (155 KB subset) plus STIX Two Text regular/italic. All pages declare them `@font-face` and put `'STIX Two Math'` / `'STIX Two Text'` first in every font stack (titles, `eq`, `eqv`, definitions, canvas labels); the single-file edition embeds the three fonts as base64 data URIs via `build_single.py`, so it stays offline. Fonts are OFL 1.1 (see `LICENSES.md`).
- **Where it applies**: the equation box in a cell modal, the equivalent-rewrites list, knowledge-point formulas (v1.38), the definition lead (one-sentence / why), the strict definition, key result, scope-and-limits, and cell/definition titles containing math.
- **Layout fixes found while testing**: never override `display` on `<math>` or its children (Chrome then falls back to block layout and stacks every symbol vertically); `d/dx ∫…` keeps the integral outside the denominator; `lim_{h→0} (f(a+h)−f(a))/h` sets `lim` in front of the fraction; English function words (`is`, `and`, `the`) are never absorbed into an inline formula.
- **Tests**: new `tests/test_mathml.py` 11 cases (fractions, limits, matrices, superscripts, the differential operator, prose splitting in both languages, `rich()` escaping, all 297 corpus formulas convert, fonts bundled/subset, page wiring, single-file inlining); unittest 110 → 121.

## What v1.38 adds: the knowledge-point layer (primary school first) — points, worked examples, tier-1 drills

The cells' `items` are now backed by real detail records, and they are chained to each other:

- **`data/knowledge.json`** — 30 knowledge points covering the six primary-school cells (5 per cell, one per `items[i]`, ID `kp_<cell>_<i>`). Each point has a one-line `point`, a `formula`, an explicit `pre` list of prerequisite knowledge points (33 edges; cross-cell links included), one worked `example` with numbered steps and an answer, and two tier-1 exam `drills` (30 fill-in + 30 choice, each with an answer and a one-line explanation), plus a 人教版 source line. `drills` accept only tier-1 items — single-step or direct formula substitution, no mid-tier or hard problems.
- **Checked by the build**: `validate_knowledge()` enforces one point per item, exact item text, stable IDs, valid choice options, prerequisite existence and acyclicity, and full coverage for each covered cell. The page gets `kp_data.js` (`window.MM_KP`); the data bundle, package mirror and a `knowledge.schema.json` (9 schemas now) carry the layer.
- **Page**: opening any primary-school cell now shows **知识点 · 经典例题 · 送分题** below the items — each point is a collapsible card with 要点 / 公式 / 先修（可点击跳转）/ 经典例题（分步）/ 送分题（答案默认收起，「查看答案」再展开）. Cells without a layer (middle school and above for now) hide the section; English mode keeps the Chinese content and labels it as Chinese only.
- **Tools**: ninth endpoint `get_knowledge_point` (`cell` / `cell`+`item_index` / `point_id` / `ref`); `get_concept` on a cell now returns `knowledge_point_count` and `knowledge_point_ids`. MCP/HTTP expose it automatically (9 tools); benchmark 63 → 70 questions, unittest 97 → 110 cases (`tests/test_knowledge.py` 13).
- Data counts unchanged: 216 definitions / 278 nodes / 525 relations / 114 candidates; 24 cells, 125 items.

## What v1.37 adds: two fixes found by real MCP calls (ambiguity coverage, partial-goal leak)

Both were found by calling the tools for real, not by reading code:

- **Ambiguity now lists every colliding node, not just one stage's hits.** `_resolve` used to stop at the first matching stage, so `get_concept{勾股定理}` warned about `res_001` but hid the course cell `j_pyth` (the name matches the definition's legacy key and the cell's Chinese name). Now `alternatives` is the union of all exact matches across ID / legacy key / name_zh / name_en / alias stages (primary unchanged, so page and tools still agree on what opens). `勾股定理` → `def_067` + `ambiguous` with `["j_pyth", "res_001"]`; `欧几里得几何` → `def_159` + `["def_042"]`; `RH` → `def_118` + `["res_015"]`.
- **An omitted goal no longer leaks its concept chain into the plan.** `plan_learning_path(["b_calc", "def_201"])` returned `status: partial`, `omitted_goals: [def_201]`, yet its `concept_steps` still contained the six 导出代数几何 concepts (层与茎 … 导出代数几何). Concepts are now built from goals that resolved to course cells only (Python and page KM.path both); the partial plan is 3 cell steps and nothing else, `concepts` holds only `b_calc`'s. A pure `no_home` goal keeps its hint `concepts` list (not turned into steps).
- Tests: `tests/test_tools.py` / `tests/test_data.py` assertions extended, benchmark Q53 alternatives = `["j_pyth", "res_001"]`; 97 → 97 cases pass (same count, stronger assertions).

## What v1.36 adds: one-line MCP client setup (launch by file path from any directory)

- **`mathmap/mcp_server.py` and `mathmap/http_server.py` now launch directly by file path** (`python <repo>/mathmap/mcp_server.py`), from any working directory, with no `cwd`, no `PYTHONPATH` and no install. MCP client configs point at a script, not a package; previously the docstring's `python -m mathmap.mcp_server` required `cwd` or `pip install`.
- **Tested path**: 97 unittest cases (+2: `test_launches_by_file_path_from_any_working_directory` for stdio and HTTP). First real config in WorkBuddy (`~/.workbuddy/mcp.json`, sibling to `quantclass`) launches the stdio server by absolute path and connects: 8 tools, `plan_learning_path{def_216, 高中}` → `complete`, `b_linsys → b_linalg` + concepts `def_215 → def_216`.
- **No data change**: 216 definitions / 278 nodes / 525 relations / 114 candidates.

## What v1.35 adds: a Streamable HTTP transport (remote AI platforms)

- **`python -m mathmap.http_server`** serves the same eight tools over MCP's **Streamable HTTP** transport, standard library only. One endpoint (`POST /mcp`), JSON-RPC 2.0 in the body, `200` with `application/json` response, `202` for notifications, `405` (`Allow: POST`) for `GET`/`DELETE` (no server-initiated stream, no sessions to delete), `GET /healthz` for a public readiness probe.
- **Hardening for a public host**: binds `127.0.0.1` by default; **refuses to bind a non-loopback address without a token**; optional bearer token (`--token` or `MATHMAP_HTTP_TOKEN`) on every endpoint except `/healthz` (`401` + `WWW-Authenticate: Bearer`); `Host` header must name loopback on a loopback bind (`403` otherwise, DNS-rebinding guard); `Origin` is validated and echoed in CORS headers only when it is the server's own origin or in `--allow-origin`; `MCP-Protocol-Version` must be supported (`400` otherwise); `Content-Type: application/json` required (`415`), `Accept` must admit JSON or SSE (`406`); body capped at 1 MiB (`413`); supports `Transfer-Encoding: chunked` (the official TypeScript SDK sends chunked bodies).
- **Same tools, same envelope**: `tools/list` and `tools/call` are the stdio server's handlers, so HTTP and stdio return byte-identical tool envelopes (tested); domain errors stay `isError: true` tool results, warnings stay `isError: false`.
- **Try it**:
  ```bash
  python -m mathmap.http_server --port 8765            # local, no token
  python -m mathmap.http_server --port 8765 --token s3cret
  python -m mathmap.http_server --selftest             # boot, handshake, one call, exit
  curl -s localhost:8765/healthz
  curl -s -X POST localhost:8765/mcp -H 'Content-Type: application/json' -H 'Accept: application/json' \
    -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"plan_learning_path","arguments":{"target":"def_216","known":"高中"}}}'
  ```
- **Interop**: verified with the official `@modelcontextprotocol/sdk` 1.32.3 `StreamableHTTPClientTransport` (bearer token, Chinese arguments, notices, error cases). unittest 70 → 95 cases (`tests/test_http.py` 25 new).

## What v1.34 adds: an MCP server — any AI client can use the graph

- **`python -m mathmap.mcp_server`** is a dependency-free **MCP (Model Context Protocol) server over stdio**. It exposes the eight read-only tool-layer endpoints as MCP tools, with `inputSchema` taken verbatim from `mathmap.tools.list_tools()`, so Cursor / Claude Desktop / IDE agents / MCP Inspector can call the map without writing code.
- **Protocol**: JSON-RPC 2.0, one message per line, UTF-8; `initialize` (protocol negotiation across `2025-06-18`, `2025-03-26`, `2024-11-05`, capabilities `{tools:{listChanged:false}}`, server instructions), `notifications/initialized` (no reply), `ping`, `tools/list`, `tools/call`. Only JSON-RPC goes to stdout; diagnostics go to stderr.
- **Error semantics**: malformed JSON→`-32700`; wrong `jsonrpc`/no method→`-32600`; unknown method→`-32601`; unknown tool / bad params→`-32602`. Domain errors are **tool results** with `isError: true` and the tool envelope inside (`not_found`, `invalid_argument`); warnings such as `ambiguous`, `no_home`, `no_visualization`, `no_match` stay in the envelope with `isError: false` and must be surfaced by the client.
- **Client config**:
  ```json
  {"mcpServers": {"math-map": {
    "command": "python",
    "args": ["-m", "mathmap.mcp_server"],
    "cwd": "<path to the math-map repository>"}}}
  ```
- **Windows encoding**: MCP mandates UTF-8 on the wire, but Windows stdio defaults to the ANSI code page; `serve()` reconfigures stdin/stdout to UTF-8 before reading (found by the real-client smoke test, covered by a regression test).
- **Tests**: `tests/test_mcp.py` (15 cases) drives the server as a subprocess over real stdio (handshake, version negotiation, all eight tools through `tools/call`, domain vs protocol errors, notifications never answered, malformed lines, batch arrays, stdout purity, `--selftest`, `--help`). A smoke test with the official `@modelcontextprotocol/sdk` 1.32.3 client (installed in a scratch directory, not a repository dependency) confirms interoperability. unittest 55 → 70 cases.
- Data unchanged: 216 definitions, 278 nodes, 525 relations, 114 candidates.

## What v1.33 adds: a tool layer (8 read-only endpoints for AI and code)

- **`mathmap.tools` — one call surface, eight tools.** `search_concepts`, `get_concept`, `get_prerequisites`, `get_dependents`, `get_relations`, `find_connection`, `plan_learning_path`, `get_visualization`. Every call returns the same envelope: `{"ok", "tool", "data_version", "data", "warnings", "error"}`; errors are structured (`unknown_tool` / `invalid_argument` / `not_found`) and never raise. Descriptions plus JSON-Schema parameters are exported by `list_tools()`.
- **Evidence, gaps and ambiguity are part of the contract.** Every relation carries `edge_id`, `provenance`, `evidence` and `review_status`; same-title collisions (e.g. 勾股定理 = cell + definition + result) return the primary node plus an `ambiguous` warning with `alternatives` and a `type` override; goals with no verifiable course-cell home come back as `status: "no_home"` with a `no_home` warning, never a guessed path; concepts with no demo return `no_visualization`. English mode uses a generated `data/english.json` mirror (definitions, layers, cell items and notes) and reports `fallback_fields` where no English source exists.
| `data/knowledge.json` | 125 points (all 24 cells) + `kaoyan` 15-chapter exam map | v1.38→v1.40 knowledge-point layer: point, formula, pre, worked example, tier-1 drills; 考研 syllabus overlay (v1.40) |
| `assets/fonts/*.woff2` | 3 fonts | v1.39 STIX Two Math / Text (OFL 1.1) for journal-style MathML typesetting |
- **Command line now.** `python -m mathmap.tools --list`; `python -m mathmap.tools plan_learning_path --target def_216 --known 高中`; or pass one JSON object.
- **Cross-endpoint consistency enforced.** The page's `KM.search` / `KM.path` (executed in Node, no browser) and the tool layer are checked to agree on a fixed query set and on every one of the 278 nodes at three known stages; search tie-breaking and concept topological order were made deterministic in the page so both ends return identical results (v1.33).
- **Benchmark.** `tests/tool_benchmark.json` holds 63 real user-style questions covering normal answers, ambiguity, unknown concepts, missing paths, partial goals, no-match searches, invalid arguments and connection gaps; `tests/test_tools.py` runs them all. Local baseline: unittest 38 → 55 cases (17 new), all passing.
- **Data counts unchanged**: 216 definitions, 278 nodes, 525 relations, 114 candidates (104 accepted / 7 deferred / 3 rejected).

## What v1.32 adds: the linear-space foundational layer

- **Nine new definitions, IDs `def_208`–`def_216`**: 向量空间 (vector space: axioms over a field), 线性子空间 (linear subspace), 线性组合 (linear combination), 张成空间 (span), 线性无关 (linear independence), 基 (basis), 维数 (dimension), 线性映射 (linear map), 线性同构 (linear isomorphism). Each has three Chinese layers, an English translation with English layers, and curated search aliases (`vector space`, `subspace`, `linear combination`, `basis`, `dimension`, `linear map`, `isomorphism`, …).
- **Wired into the graph, 43 curated edges (`curated:v1.32`)**: the nine definitions form a prerequisite chain (`子空间 / 组合 / 映射 → 向量空间`; `张成 → 组合`; `无关 → 组合`; `基 → 无关 + 张成`; `维数 → 基`; `同构 → 映射`; `映射 → 映射(def_204)`). 11 existing definitions now require them — 矩阵 → 线性映射 + 基, 泛函 / 算子 → 向量空间 + 映射 + 线性映射, 李代数 → 向量空间, 三阶 / 四阶张量 → 线性映射, 线性方程组解的结构 → 线性映射 + 维数, 线性代数 → 向量空间 + 线性映射, 一次型 → 线性映射, 矩阵代数 → 线性映射, 群代数 → 群 + 向量空间 + 基, 张量代数 → 向量空间 + 线性映射, 对称代数 → 基 + 线性映射, Clifford 代数 → 向量空间, 包络代数 → 线性映射, A∞-代数 → 向量空间 + 线性映射; `向量空间` is taught in 线性代数 (`part_of`).
- **36 new machine candidates reviewed in the same pass**: 33 accepted (32 `requires` + 1 `part_of` 向量空间→b_linalg, each matching a confirmed curated edge on the same ordered pair), 3 rejected (`平面上的点→向量空间` misread the subject R²; `线性同构→线性组合` and `线性同构→线性无关` are properties, not equivalence of concepts); together with the earlier 71 accepted, 7 deferred and the 3 new rejections the candidate pool is 114 (104 accepted / 7 deferred / 3 rejected). Candidate IDs are stable (old 78 keep `cand:0001`–`cand:0078`, new ones are `cand:0079`–`cand:0114`).
- **Counts**: definitions 207→216, nodes 269→278, relations 482→525, `requires` 129→171, `part_of` 38→39, `search.json` 489→532, candidates 78→114 (104 accepted, 7 deferred, 3 rejected), aliases 182 nodes / 621 terms → 191 / 661. Resolvable definitions 75→88 of 216 (128 remain).
- **Tests**: 38 unittest cases (+ `test_v132_linear_space_layer`), all passing; `sync_defs.py --check` 216/216; `verify_closure.js` PASS.

## What v1.31 adds: five foundational definitions (relation · map · group · homomorphism · group action)

- **Five new definitions, IDs `def_203`–`def_207`**: 关系 (binary relation, equivalence relations and partitions), 映射 (maps, injections/surjections/bijections), 群 (group axioms, Lagrange), 同态 (group homomorphisms, kernel, first isomorphism theorem), 群作用 (group actions, orbits, orbit–stabiliser, Burnside). Each has three Chinese layers, an English translation and an English layer, plus curated search aliases (`relation`, `bijection`, `homomorphism`, `orbit`, …).
- **Into the graph, not just the list**: 6 curated edges (`part_of` 关系→找规律与正比例, 映射→一次与二次函数; `special_case_of` 一次与二次函数→映射; `requires` 群→映射, 同态→群, 群作用→群). All five resolve to learning paths; no isolated nodes (269 nodes / 482 edges).
- **Counts (at v1.31)**: definitions 202→207, nodes 264→269, relations 476→482, `search.json` 483→489, aliases 177→182 nodes / 581→621 terms, candidates unchanged 78. 37 unittest cases (+ `test_v131_foundational_concepts`).

## What v1.30 adds: relation hygiene

- **One `related_to` per unordered pair.** Generic "related" edges are now deduplicated on the unordered pair; the 11 reverse duplicates and 9 edges already covered by a more specific relation on the same pair (in either direction) were removed. No specific relation was dropped. Confirmed edges: **496 → 476** (175 `related_to`, 173 after the refinements below); the reviewed count adjusted accordingly in the data audit.
- **Two more edges promoted from `related_to` to an exact type**: `辛几何 → 相空间轨道` is now `applies_to`; `黎曼面模空间 M_g → 代数叠` is now `instance_of`.
- **Tests and contracts**: a new `v1.30 relation hygiene` check enforces at most one `related_to` per unordered pair, no overlap with a specific relation, no self-loops and that accepted candidates remain represented. 36 unittest cases.

## What v1.29 adds: structural relations and 10 more resolvable definitions

- **Structural relation types.** `subgroup_of` (subgroup → ambient group, 7 edges replacing generic `related_to`, 3 of them flipped to correct direction: C₃⊂D₃, C₄⊂D₄, C₆⊂D₆) and `quotient_of` (quotient algebra → algebra it quotients, 4 edges: exterior / symmetric / Clifford / enveloping algebra → tensor algebra). A conditional `special_case_of` records that the exterior algebra is the `q = 0` case of the Clifford algebra. Both directions get UI labels and a dedicated knowledge-panel group.
- **10 more definitions get a learning path.** `part_of` homes were added with quoted evidence for `矩阵` (矩阵与行列式初步 + 线性代数), `幂级数`, `空间中的点`, `直线`, `平面` (空间解析几何), `sin 与 cos` (三角函数) and `牛顿–莱布尼茨微积分` (极限·导数·积分·级数), plus the `part_of` for `幂级数` feeds `级数反演` and `₂F₁ 超几何`; `矩阵代数` now resolves as well. Resolvable definitions rise from 60 to **70 of 202** (132 remain, mostly research-level objects with no `requires` chain yet).
- **Vocabulary and contracts.** `relations.schema.json` accepts `subgroup_of` / `quotient_of`; `build_dataset.py` gained the labels and supports direction-flipping reclassifications; at v1.29 `data/relations.json` was 496 edges / 0 isolated nodes (v1.30 revises to 476 after deduplication); `search.json` 503 edges then. 35 unittest cases at v1.29 (+ `test_v129_structural_relations`).

## What v1.28 adds: a learning path that actually ends at the goal

- **Mastered means mastered.** Ticking a cell as mastered now drops its own required prerequisites from the path (shown separately as "covered by a mastered cell"), so 「微积分已掌握」 yields zero steps instead of asking for fractions again. The panel has an opt-in "keep prerequisites of mastered cells" switch for reviewing gaps.
- **Definition layer in the plan.** Goal-related definitions not already covered by a required cell (or presupposed by a covered concept) become concept steps after the course cells, so a definition goal such as Clifford algebra now ends at the concept itself: 4 cells + 张量代数 + Clifford 代数. Concept steps can be ticked as mastered and persist separately.
- **Honest multi-goal status.** `status` is `complete`, `partial` (with `omitted_goals` listed) or `no_home` (`ok=false`); a partly unresolvable goal set is labelled as partial instead of silently dropping one goal.
- **Python and page in step**: `learning_path(..., prune_known=True)` returns `status`, `omitted_goals`, `pruned`, `concept_steps`, `plan`; `KM.path()` returns the same fields; `localStorage` key is now `mm_path_v128`. 34 unittest cases.

## What v1.27 adds: personalised learning paths

- **Several goals at once.** The learning-path panel accepts a set of goals (course cells, definitions, results) instead of one; shared prerequisite cells appear once and each step is tagged with the goal(s) it serves.
- **Definition-level concepts.** A definition goal resolves to its course cell(s) through a confirmed `part_of`, or — when it has none — through every confirmed `requires` ancestor that does (`requires_closure`). The panel lists the concept prerequisites (`concepts`, prerequisites first), e.g. Clifford algebra → 线性代数, 张量代数, 二次型. Goals whose closure reaches no cell are refused with a reason, never guessed.
- **Personal progress.** Tick “mastered” on any step; mastered cells are stored only in this browser (`localStorage`, key `mm_path_v127`), skipped on recomputation, and survive reloads. “Clear” resets them. No account, no upload, no network.
- **Same logic in Python**: `mathmap.learning_path(target_or_list, known=..., include_soft=...)` returns `goals`, per-goal `targets` (`home_cells`, `resolved_via`, `definition_chain`), `concepts`, and per-step `goals` / `concepts`; `mathmap.concepts_for(target)` lists concept prerequisites. The page's `KM.path()` returns the same fields.
- **Tests**: 33 unittest cases (multi-goal overlap, mastered skipping, `requires_closure`, `concepts_for`, refusal with no home).

## What v1.24 added: use the knowledge, not just read it

## What v1.25 adds: an audit of every demo (math + drawing + bilingual canvas)

*(v1.24.1 already fixed two graphics defects: the ODE demo dot now rides the highlighted solution curve, and the quartic / quintic / cubic / quadratic and straight-line plots extend with the viewport when zoomed out or panned. v1.25 audits all 159 demo functions systematically.)*

- **Every demo checked four ways.** Scripted runs over all 159 `D.*` demos at four animation times, five zoom/pan states, and every slider at min / mid / max: **0 exceptions, 0 blank canvases**; no text is drawn outside the canvas (the y-axis tick labels now sit on the right when the axis is near the left edge, and the three-layer continued-fraction cell no longer clips).
- **Math corrections found by the audit** — the Cassini-oval family had its two regimes swapped (`a > c` is one pinched oval, `a < c` is two separate ovals) in all four places (structure cell, legend, canvas readout, `defs.json`); the definite-integral sum was `n·dx·f((a+b)/2)` (one midpoint height times width — wrong); it now accumulates each midpoint rectangle and shows the exact value beside it; the elliptic-curve "degenerate" threshold (0.8) mislabelled ordinary one-branch curves near Δ≈0 — now 0.05; Taylor truncation and the normal σ note now state where the picture is honest.
- **Bilingual canvas — English mode now has zero Chinese inside every demo.** The 464 distinct Chinese strings drawn by demos (static labels plus 72 numeric templates such as `a = #　b = #　Δ = #　一支`) are matched against `MM_STR`; numeric templates substitute the actual numbers back, so English mode reads `a = -2.93　b = 2.00　Δ = -7.6　one branch`. Scanned across all demos × slider extremes: **0 CJK characters**.
- **Dead code removed.** Three demos were defined twice (the later definition silently overwrote the earlier one) and `D.pyth` (superseded by the four Pythagorean variants) was unreferenced; their orphaned helpers and the slider entry are gone. 159 unique demos, every referenced one drawn.
- **No new tables, no content removed**; 24 course cells · 202 definitions · 16 tables · 38 results · 264 nodes unchanged.


- **One offline search (`Ctrl K`).** Search by Chinese name, English name, permanent ID, acronym, alias or formula — `RH`, `zeta`, `ζ`, `Fourier`, `傅里叶`, `S_4`, `PSK`, `a²+b²=c²` all resolve. Results are grouped by type (course cells / definitions / results), keyboard-navigable (`↑ ↓ Enter Esc`), and show which layer matched (name / alias / description). Same-named nodes stay distinct: searching `勾股定理` returns the cell, the definition and the result.
- **Every knowledge node is a navigation hub.** Opening a cell or definition now shows a knowledge panel: required and suggested prerequisites, what it unlocks, results that land on it, its home course cells, related results, and a **separate, clearly-labelled list of machine-extracted candidate relations** (never counted as fact). One click opens the local graph or a learning path.
- **Placement jumps are by node ID.** The 12 result placements whose `go` text names a definition now open that definition directly (previously the page fuzzy-searched course-cell titles and missed). The 2 same-title collisions (勾股定理, 微积分基本定理) open the recorded node and offer the other candidate explicitly in the panel note.
- **Learning paths (local graph algorithm).** Pick a target and what you already know (a stage or nothing) → the page lists the course cells still missing, returned in a valid topological order (required prerequisites only by default; suggested prerequisites shown separately). If a target has no course-cell home in the data (for example `傅里叶级数`, `def_116`), the page says so and shows hints instead of inventing a path.
- **Local relation graph (native Canvas 2D).** Centre on any node, depth 1 or 2, toggle confirmed prerequisite edges, confirmed result edges and candidate edges; click a node to recenter, hover to read edge labels; back to the map in one click. No external libraries, fully offline.
- **78 reviewable candidate relations (`data/candidates.json`).** Machine-extracted with quoted evidence; in v1.26 all 78 were reviewed (71 accepted, 7 deferred). The 7 deferred stay apart from confirmed relations and never enter closure or paths as fact.
- **Developer examples**: `examples/` now ships a learning-path CLI, an Obsidian exporter (264 notes with wikilinks), an Anki TSV (202 cards), a RAG JSONL index and a six-strand dependency report — all standard library only.

## Three worked journeys

Every node has a permanent link (`#c/<cell>`, `#d/<definition>`, `#r/<result>`) — share it, cite it, or jump straight to it.

**1. A headline asks about a theorem.** Open the Riemann hypothesis directly: [math-map.html#r/黎曼猜想](https://shenhunyan.github.io/math-map/math-map.html#r/%E9%BB%8E%E6%9B%BC%E7%8C%9C%E6%83%B3). The row opens in **Table 16**: where it lands (ζ(s), table 2 · L4 · global), its tier (open), its status as of 2026-12-21, seven coordinates (field, to grasp, tools, to prove, history, impact, relations), sources and links. Follow a relation button to twin prime gaps or BSD; follow “open the cell” to the ζ(s) cell. Every row has a **copy link** button; the definition opens in **three layers** (one sentence → why it was needed → strict definition, key result, scope and limits, chapter-level sources).

**2. A student is stuck before calculus.** Open the cell directly: [math-map.html#c/b_calc](https://shenhunyan.github.io/math-map/math-map.html#c/b_calc). The popup shows the draggable visual, the definition, a key result and its limits, and the prerequisite box: what comes before, what it unlocks. The course map as a whole is 24 cells across four stages and six strands, each asking “can a student learn B without A?”.

**3. A teacher needs every equivalent rewrite of one expression.** [Variations](variations.html): 13 equivalence operators applied to 209 seed forms give 1,998 concrete forms, plus operator chains and error patterns — a closed catalogue checked by `verify_closure.js`; then [Diagnose](diagnose.html) to find which cell a student is actually stuck in, or the [fitting lab](fitting-lab.html) to turn a hand-drawn curve into the expression families that describe it, ranked by error × parsimony.

## Why not just another list

| | Khan Academy | Wikipedia | 3Blue1Brown | **Math Map** |
|---|---|---|---|---|
| Structure | Grade × subject | Alphabetical | One topic at a time | **Prerequisite graph + placement tables** |
| Answers "what next?" | By grade | No | No | **By dependency** |
| Depth | Video | Article | Intuition | **Definition + citation + interactive** |
| Can you see the whole? | No | No | No | **Yes — 171 cells in one view** |

## What's inside

| Module | What it does | Count |
|---|---|---|
| **[Math Map](math-map.html)** — the map itself | Sixteen views: course order, structure, operators, geometry, groups, physics, all tables, number systems, plus degree × variables, operators and nesting, structure order, forgetting, resources, boundary and placement, methods, guesses, packaged algebras, and **table 16: placing results**. | 24 cells · 125 points · 171 grid cells · 216 definitions · 16 tables |
| **[Variations](variations.html)** — supporting tool | Equivalence operators on algebraic seed forms, closed under composition; useful for diagnosis. | 1,998 variants |
| **[Fitting Lab](fitting-lab.html)** — supporting tool | Curve → equation families, ranked by error × parsimony. | 35 families |
| **[Diagnose](diagnose.html)** — supporting tool | Twelve questions that locate the cell you are actually stuck in, using prerequisite inference. | 124 items · ~12 questions |

Every definition opens in **three layers**: a one-sentence idea and why the object was needed; then the strict definition, a key result, scope and limits, and chapter-level sources.

**Language.** The whole site is bilingual (中文 / English), switched in place and remembered. All sixteen views were scanned in English mode with no Chinese left visible.

## How to read it honestly

The page carries three different kinds of statement, and separates them:

1. **Standard mathematics** — theorems and definitions as a textbook would print them.
2. **Classifications proposed by this map** — "structure order k", "packaging layers", the five tiers — marked *map classification*. They are this project's reading, not standard terminology.
3. **Intuitive explanations** — the one-sentence idea and why it was needed.

Two editorial principles shape the structure. *The structure is argued, not scraped*: every prerequisite edge was decided by asking "can a student learn B without A?", and three edges were reversed after review. *It refuses to draw what cannot be drawn*: number theory is deliberately absent from the degree × variables matrix rather than padded with empty cells.

## Use the data

`data/*.json` is the source of truth, and a small package reads it without a browser:

```python
import mathmap

mathmap.cells()        # 24 course cells: stage, strand, prerequisites, item list
mathmap.defs()         # 216 definitions: statement, key result, textbook source, layers
mathmap.tables()       # what each of the sixteen tables asks
mathmap.results()      # table 16: 38 results with placement, tier, status, coordinates
mathmap.nodes()        # 278 stable identities across all three node types, with aliases
mathmap.relations()    # 539 reviewed directed relations (v1.32 vocabulary)
mathmap.candidates()   # 114 machine-extracted candidates with review status (104 accepted, 7 deferred, 3 rejected)
mathmap.search("傅里叶") # unified ranked search: names, IDs, aliases, descriptions, symbols
mathmap.prerequisites("b_calc", recursive=True)
mathmap.neighborhood("b_calc", depth=2)   # local graph (confirmed + candidates, marked by status)
mathmap.learning_path("b_calc", "初中")   # missing course cells from a known stage to the target
mathmap.export("graphml") # json / csv / graphml; optional directory path
mathmap.frame("cells") # optional pandas DataFrame

# v1.33 tool layer (one JSON envelope for every call)
from mathmap.tools import call_tool, list_tools
call_tool("plan_learning_path", {"target": "def_216", "known": "高中"})
call_tool("get_relations", {"ref": "def_215", "types": ["requires"]})
call_tool("find_connection", {"source": "def_012", "target": "def_197"})
```

Download the self-contained data bundle from [`data/export/math-map-data.zip`](data/export/math-map-data.zip) (JSON + CSV + GraphML + schemas). The full file list and identity convention are in [`data/README.md`](data/README.md).

Permanent IDs are stored in [`data/ids.json`](data/ids.json): course cells keep their short IDs (`s_frac`), definitions are `def_001`–`def_216`, results are `res_001`–`res_038`. Legacy display names and all `#c/` `#d/` `#r/` links still work.

```bash
pip install "git+https://github.com/shenhunyan/math-map.git"
```

The Python package ships the same `cells`, `defs`, `results`, `nodes` and `relations` JSON files. Rebuild the derived data layer and run the supported checks with:

```bash
python build_dataset.py
python -m unittest discover -s tests -v
node verify_closure.js
```

v1.33 tool-layer smoke check (no third-party packages, no browser):

```bash
python -m mathmap.tools --list
python -m mathmap.tools plan_learning_path --target def_216 --known 高中
python -m mathmap.tools get_relations '{"ref": "def_215", "types": ["requires"]}'

# v1.34 MCP server smoke check (no client needed)
python -m mathmap.mcp_server --selftest

# v1.35 Streamable HTTP transport smoke check
python -m mathmap.http_server --selftest --port 0

# v1.38 knowledge-point layer smoke check
python -m mathmap.tools get_knowledge_point '{"cell": "s_frac", "item_index": 2}'
```

v1.39 math check (Node, no browser):

```bash
node -e "const fs=require('fs'),vm=require('vm');const sb={window:{}};vm.createContext(sb);vm.runInContext(fs.readFileSync('mathml.js','utf8'),sb);console.log(sb.window.MM_MATH.formula('x = [−b ± √(b² − 4ac)] / 2a'))"
```



Data is CC BY 4.0: use it freely, including commercially, with attribution.

| File | Contents |
|---|---|
| `data/cells.json` | 24 course cells, prerequisites, knowledge points |
| `data/defs.json` | 216 definitions with layered explanations |
| `data/results.json` | 38 results placed in table 16 |
| `data/nodes.json` | 278 unified identities (cells + definitions + results) |
| `data/relations.json` | 539 reviewed directed edges (legacy, promoted candidates, curated definition-layer links, structural relations) |
| `data/candidates.json` | 114 machine-extracted candidates with quoted evidence and review status |
| `data/candidate_reviews.json` | 114 review decisions with rationale (104 accepted, 7 deferred, 3 rejected) |
| `data/relations_curated.json` | curated definition-layer relation source and 8 legacy-edge reclassifications |
| `data/aliases.json` | Curated search aliases (191 nodes, 661 terms) |
| `data/search.json` / `search_data.js` | Offline search + local-graph index used by the page |
| `data/curriculum.json` | Stage / strand coordinates for learning-path ordering |
| `data/english.json` | English mirror (24 cells + 216 definitions, layers, items, notes) used by the Python tool layer |
| `examples/` | Learning-path CLI, Obsidian, Anki, RAG and branch-dependency scripts |
| `data/ids.json` | Permanent ID registry; never renumber existing nodes |
| `data/schema/*.schema.json` | JSON Schema 2020-12 contracts |
| `data/export/math-map-data.zip` | Nodes, relations, CSV, GraphML, schemas and manifest |
| `mathmap/mcp_server.py` | MCP stdio server (v1.34): the nine tools for any MCP client |
| `mathmap/http_server.py` | MCP Streamable HTTP transport (v1.35): the same nine tools for remote AI platforms |
| `mathmap/data/tables.json` | axes and question of each of the sixteen tables |

## Get a copy

No install and no build needed — pick any of:

```bash
# 1) clone the repository
git clone https://github.com/shenhunyan/math-map.git && cd math-map
#    then open index.html, or math-map.html directly

# 2) download the latest release bundle (source + single-file build)
#    https://github.com/shenhunyan/math-map/releases/latest

# 3) build the single-file version yourself
python build_single.py 1.30       # writes 数学地图_v1.30.html one level up (the repo folder is math-map/)
```

All pages are static: open the `.html` files in a browser, or serve the folder with `python -m http.server`. The single-file build inlines every script and works from a USB stick.

## Contributing

The highest-value contribution is **upper-division and graduate mathematics** — the map currently stops at undergraduate. Differential geometry, algebraic topology, commutative algebra, representation theory and measure theory are thin or missing.

You do not need to read 410,000 characters of JavaScript to contribute: adding a cell means editing one JSON object and writing one definition, then running `python sync_defs.py`. Corrections to prerequisite edges are especially welcome — that is where real errors hide. See **[CONTRIBUTING.md](CONTRIBUTING.md)**.

If the map saves you time, a ⭐ helps others find it; if something is wrong, open an issue — that is how the next correction happens.

## Verify locally

```bash
python build_dataset.py
python -m unittest discover -s tests -v
node verify_closure.js
python sync_defs.py --check
```

## Citation

```bibtex
@misc{mathmap2026,
  title     = {Math Map: An interactive atlas of mathematics},
  author    = {shenhunyan (神魂魇)},
  year      = {2026},
  publisher = {Zenodo},
  version   = {1.24.1},
  doi       = {10.5281/zenodo.24246636},
  url       = {https://doi.org/10.5281/zenodo.24246636}
}
```

Use the **concept DOI** above: it always resolves to the newest version. Each version also has its own DOI listed in [CHANGELOG.md](CHANGELOG.md).

## License

Split deliberately, because code, content and data need different protections:

- **Code** (HTML, CSS, JavaScript, Python) — [AGPL-3.0-or-later](LICENSE). Use it, fork it, build on it; if you run a modified version *as a network service*, publish your changes. Closed-source commercial use needs a separate licence — see [COMMERCIAL.md](COMMERCIAL.md).
- **Content** (definitions, prerequisite structure, variation catalogue, table text) — [CC BY-SA 4.0](LICENSE-CONTENT). Credit it, keep derivatives open.
- **Data** (`data/*.json`) — CC BY 4.0. Free to reuse, attribution only.

Version history is in [CHANGELOG.md](CHANGELOG.md).

---

<a id="中文"></a>

## 中文

**数学地图**：一部交互式数学地图集。

> 让任何人都能找到一个数学概念、定理或猜想在整个数学体系中的位置——知道它从哪里来、依赖什么、解决了什么、通向哪里。

**它是什么** 大多数数学资源按年级、字母或主题排成清单；这张图按**关系**排：什么必须在什么之前，什么可以跳过，什么是谁的特例，一项定理或一个未解问题落在整个领域的哪一处。它是一个离线可开的静态 HTML 文件，中英双语，没有构建步骤、没有 CDN、没有追踪；同一个数据层也以 JSON 与 Python 包的形式开放。

**三个典型问题**

| 你在问什么 | 去哪里看 |
|---|---|
| *黎曼猜想在整个数学里处在什么位置、算哪一档？* | **表 16 成果定位**：38 条定理与猜想，每条给出落点、地位、截至 2026-12-21 的状态、七个坐标、出处与链接；2026 年 AI 结果标明核验等级。 |
| *微积分到底靠什么撑着？* | **课程地图**：24 个课程格与先修箭头。点开任一格有教材级定义、关键结论、能力与限制、章节级出处。 |
| *一个式子能变成多少种等价形态？* | **变式图谱**：13 个等价算子作用于 209 个母式，得到 1998 个具体形态，外加算子链与错法，闭包性由 `verify_closure.js` 校验。 |

另有几何序、群论序、物理序等不同观察顺序，以及拟合实验室（手画一条曲线，反解出描述它的表达族，按误差 × 简约度排序）。

**内容规模** 24 个课程格 · 125 个知识点 · 171 个目录格（166 格点开是可拖动的图）· 216 条定义（分三层：一句话 / 为什么需要 / 严格定义·关键结论·能力与限制·出处）· 16 张表 · 表 16 收录 38 条成果。

**三类信息分开写** 页面同时含 ① 数学公认事实 ② 本图提出的分类（「结构阶数 k」「封装层数」「地位五档」——标有「本图分类」徽章）③ 帮助理解的直观解释。前两类不混读。

**v1.43 新增：14 条定义补上课程格归属 · 其余 114 条标「归属域」**

- **14 条带证据的 `part_of`**（`curated:v1.43`，每条一句 evidence）：`d = 1` / `d = 2`（一次 / 二次多项式）→ 一次与二次函数；`σ 改符号 · 一次项`（b 变号、韦达定理）→ 一元二次方程；`σ 改符号 · Δ 变号`（根跑到 ±i）→ 复数与复平面；`系数 = 多项式系数 n!/(i!j!k!)` → 数列（二项式定理）；1–4 个未知数的一次方程 → 用字母表示数 / 线性方程组解的结构 / 空间解析几何；`𝔽 换域 · 五次扩张` → 实数完备与数系结构；`σ 改符号 · 二次型符号差` → 线性代数；`ax + b` → 一次与二次函数；`R² 的元素` → 数对与坐标系；`紧致二次曲面` → 空间解析几何。
- **可解析定义 88 → 102 / 216；`no_home` 128 → 114**；`part_of` 39 → **53**；已确认关系 525 → **539**。
- **其余 114 条加 `sc` 归属域**（`defs.json` / `search.json` / `get_concept`）：表 2 运算层级×嵌套 13、表 3 拓扑×局部模型 16、表 5 有限群 11、表 6 历史 9、表 9 判位账本 24、表 15 封装代数 3、研究级 38。这些本就不是 24 个课程格的条目，不硬造课程格归属。
- **页面**：无课程格归属的定义节点显示「归属域（不在 24 个课程格）」区块并说明属于哪张表；学习路径的 `no_home` 警告同句说明；`get_concept` 返回 `scope`。
- **测试**：128 项 unittest 通过（新增 `test_v143_course_cell_homes_and_scope_labels`）。

**v1.42 新增：考研考纲层做深（试卷结构 · 分值权重 · 不考清单 · 常见题型 · 补课链）**

- 试卷结构：150 分 / 180 分钟，选择 10×5 + 填空 6×5 + 解答 6 题 = 70 分；三卷权重（数一 56/22/22、数二 78/22、数三 56/22/22）与各卷不考清单；15 章各 3 条常见题型。
- 页面 `#kyBox`：结构条、权重、不考清单、常见题型；新增 **补课链**（章节 `kp` 的先修闭包 − 已挂载，按四学段分组 + 层级排序 + 可点跳转）——数一 31、数二 27、数三 33。
- 工具 `get_knowledge_point{kaoyan}` 返回 `paper` 与每章 `qtypes`；schema 同步；unittest 127 项通过。

**v1.41 新增：知识点卡片正文 MathML · 隐式曲线误差修复 · 诊断 125 题**

- **卡片正文也走 MathML**：`renderKp` 的要点 / 例题题干·步骤·答案 / 送分题题干·选项·答案·解析 / 出处 全部经 `MM_MATH.rich()`（无 mathml.js 时退回 `esc()`），1914 条文本里 925 条含公式；新增 `kpf()` 兜底转义，125 条知识点逐条验证无中文被吞进公式。
- **隐式曲线误差修复**（`fitting-lab.html` + `fit-engine.js`）：`errorOf()` 原先把梯度对象 `{x,y}` 与数字比较（`g > 1e-9` 在 JS 恒 false），圆锥曲线/三次曲线误差恒为 0；改为 `Math.hypot(g.x, g.y)` 后噪声椭圆误差随噪声增长（0.0042 → 0.0355），完美椭圆仍 ≈1e-4；补 2 项回归测试。
- **诊断题库 125 题**：补上唯一缺题条目 `g_mat#4`（「部分教材为选学」，高中-25）；`__QS`/`__ITEMS` 均 125。
- **测试**：unittest 126 项通过（122→126）；单文件 `数学地图_v1.41.html` 重建，无头 0 异常。

**v1.40 新增：全学段知识点层（24 格 125 条）· 考研考纲对照层 · 其余三页接入 MathML**

- **知识点层补齐**：小学 30 条（v1.38）+ 初中 30 + 高中 31 + 本科 34 = **125 条，覆盖全部 24 格**，每格每个条目一张卡（要点 / 公式 / 先修 / 经典例题 / 两题送分题），先修 178 条边含跨学段；教材：人教版（小初高）、同济《高等数学》《线性代数》与浙大《概率论与数理统计》（本科）。
- **考研考纲对照层 `kaoyan`**（`knowledge.json` 顶层键，不新增课程格）：数一 / 数二 / 数三 × 15 章（高数 7、线代 4、概统 4），每章列考点、对应本科知识点 id、一句说明与 1 道送分题；`not_exam` 标出不在统考大纲的数学系打底条目（实数完备 5 条）。
- **页面**：`renderKp` 对任意格渲染；课程地图下方新增「考研数学考纲对照」面板（三卷切换、章列表、可点跳转打开知识点所在格的按钮、答案默认收起）。
- **工具**：`get_knowledge_point` 覆盖全部 24 格并新增 `kaoyan` 参数（`all`/`math1`/`math2`/`math3`/章 id）；`get_concept` 的 `knowledge_point_count` 对本科格不再为 0。
- **统一公式排版**：`variations.html`（1998 个形态块 + 母式 + 错法表 + 诊断问答）、`fitting-lab.html`（多行 `eqbox` 表达式、傅里叶圆行）、`diagnose.html`（题干/选项）也接入 `mathml.js` 与同一套 `math.mm` 样式；`tools_cfg.json` 独立包依赖加 `mathml.js`。
- **`mathml.js`**：补 ASCII `-` `?` `'`；支持 `sqrt(...)`、`pi`、`oo`/`infty`、`int_/sum_/prod_`、`->`、`<=`、`>=` 等 ASCII 别名；行式矩阵 `[[a,b],[c,d]]`；修 `split()` 丢尾随空格。
- **测试 / 验收**：unittest 122 项全过；`sync_defs --check` 216/216；`verify_closure` PASS；单文件 `数学地图_v1.40.html`（2585 KB）无头验收 0 异常；variations 1554/1998 个形态含 `<math>`、0 斜杠平铺；159 演示 0 异常；英文画布 CJK 0；556 路径 + 8 检索与 v1.39 全等。

**v1.39 新增：期刊式公式排版（MathML + 随页面分发的 STIX Two 字体）**

以前公式是纯文本（`x = [−b ± √(b² − 4ac)] / 2a`、`∫ₐᵇ f`、`Σx / n`）：分数用斜杠平铺、根号没有上横线、积分上下限挤在一行。现在全部是真正的 MathML，由浏览器按数学排版规则渲染，字体统一为学术出版用的 **STIX Two**：

- **新增 `mathml.js`**（零依赖）：把项目里的纯文本公式解析成 MathML——`mfrac` 上下堆叠分数（可嵌套）、`msqrt` 带根号线、`munderover`/`munder`/`mover` 让 ∫ ∬ ∭ ∑ ∏ 与 `lim` 的上下限上下排列、`msup`/`msub`/`msubsup`、`mover accent` 给 x̄ 与 x̂ 加上横线、`mtable` 排 `[a b; c d]` 矩阵、函数名正体（sin、det、rank…）变量斜体。它还能在**中文与英文正文里**识别行内公式，把一段文字切成「文本 + `<math>` + 文本」。
- **字体随页面分发**：`assets/fonts/stix-two-math.woff2`（子集 155 KB）与 STIX Two Text 正体/斜体。所有页面都用 `@font-face` 声明，并把 `'STIX Two Math'` / `'STIX Two Text'` 放在每个字体栈首位（标题、`eq`、`eqv`、定义、画布标签）；单文件版由 `build_single.py` 把三个字体以 base64 data URI 内联，仍然离线可用。字体许可 OFL 1.1（见 `LICENSES.md`）。
- **覆盖范围**：课程格弹窗里的公式框、等价变形列表、知识点公式（v1.38）、定义的前两层（一句话理解 / 为什么需要它）、严格定义、关键结论、能力与限制，以及含数学符号的课程格/定义标题。
- **实测中修掉的排版问题**：不能对 `<math>` 或其子元素写 `display`（Chrome 会退回块级布局、把每个符号竖着堆）；`d/dx ∫…` 积分不落入分母；`lim_{h→0} (f(a+h)−f(a))/h` 把 lim 放在分式前面；英文虚词（is、and、the）不会被吞进行内公式。
- **测试**：新增 `tests/test_mathml.py` 11 项（分数、上下限、矩阵、上标、微分算子、中英文正文切分、`rich()` 转义、297 条语料公式全部可转换、字体随包与子集化、页面接线、单文件内联）；unittest 110 → 121 项。

**v1.38 新增：知识点层（先做小学）——每条知识点有要点、经典例题、送分题，并互相连成先修链**

课程格的 `items` 不再是「只有条目名」，而是有详情记录、并且彼此连成依赖链：

- **`data/knowledge.json`**：30 个知识点，覆盖小学 6 格（每格 5 条，与 `items[i]` 一一对应，ID `kp_<格>_<i>`）。每条有：一句话 `point`、`formula`、显式先修 `pre`（共 33 条边，含跨格链接）、一道带分步的经典 `example`（题干 + 步骤 + 答案）、两道考试送分 `drills`（30 填空 + 30 选择，都带答案与一句解析）、人教出处。`drills` 只收送分级——单步计算或直接套公式，不收中难题。
- **构建时硬校验**：`validate_knowledge()` 检查每条 item 恰好一个知识点、item 文本一致、ID 稳定、选择题选项合法、先修存在且无环、被覆盖的格条目全覆盖。页面拿到 `kp_data.js`（`window.MM_KP`）；数据包、包内镜像、新增 `knowledge.schema.json`（schema 共 9 个）都带上这一层。
- **页面**：打开任一小学课程格，条目下方出现 **知识点 · 经典例题 · 送分题**——每条知识点是一张可展开的卡片：要点 / 公式 / 先修（可点击跳转）/ 经典例题（分步）/ 送分题（答案默认收起，点「查看答案」再展开）。没有知识点层的格（目前是初中及以上）不显示这一区；英文模式下内容保持中文并注明「只有中文版」。
- **工具**：第 9 个接口 `get_knowledge_point`（`cell` / `cell`+`item_index` / `point_id` / `ref`）；`get_concept` 取课程格时新增 `knowledge_point_count` 与 `knowledge_point_ids`。MCP/HTTP 自动多出第 9 个工具；基准 63 → 70 问，unittest 97 → 110 项（`tests/test_knowledge.py` 13 项）。
- 数据口径不变：216 条定义 / 278 个节点 / 525 条关系 / 114 条候选；24 格、125 条 items。

**v1.37 新增：真实 MCP 调用逼出的两处修复（歧义覆盖 · 部分目标泄漏）**

两处都是**真实调用**发现的，不是读代码发现的：

- **歧义现在列出全部同名节点，而不是只列一个匹配阶段的**。`_resolve` 原先停在第一个匹配阶段，所以 `get_concept{勾股定理}` 只警告 `res_001`，漏了同名课程格 `j_pyth`（这个名字同时命中定义的旧键与课程格的中文名）。现在 `alternatives` 是 ID / 旧键 / 中文名 / 英文名 / 别名各阶段全部精确匹配的并集（主节点不变，页面与工具仍开同一个）。`勾股定理` → `def_067` + `ambiguous`，alternatives `["j_pyth","res_001"]`；`欧几里得几何` → `def_159` + `["def_042"]`；`RH` → `def_118` + `["res_015"]`。
- **被忽略的目标不再把它的概念链漏进计划**。`plan_learning_path(["b_calc","def_201"])` 返回 `status: partial`、`omitted_goals:[def_201]`，但 `concept_steps` 里仍塞着导出代数几何那一串 6 个概念（层与茎……导出代数几何）。现在概念只来自真正解析到课程格的目标（Python 与页面 `KM.path` 同步修）；partial 计划只剩 3 个课程格步骤，`concepts` 只含 `b_calc` 的。纯 `no_home` 目标仍保留提示性 `concepts` 列表（不转成步骤）。
- 测试：`tests/test_tools.py` / `tests/test_data.py` 断言加强、基准 Q53 alternatives 改为 `["j_pyth","res_001"]`；97 项仍全过（数量不变，断言更强）。

**v1.36 新增：一行配置接入任意 MCP 客户端（按文件路径从任意目录启动）**

- **`mathmap/mcp_server.py` 与 `mathmap/http_server.py` 现在可以按文件路径直接启动**（`python <仓库>/mathmap/mcp_server.py`），任意工作目录、不需要 `cwd`、不需要 `PYTHONPATH`、不需要 `pip install`。MCP 客户端配置指向的是一个脚本而不是包；此前文档里的 `python -m mathmap.mcp_server` 依赖 `cwd` 或已安装。
- **验证路径**：unittest 95 → 97 项（stdio 与 HTTP 各加 1 项「任意目录按文件路径启动」）；在 WorkBuddy 的实际配置 `~/.workbuddy/mcp.json`（与 `quantclass` 并列）里以绝对路径接入 stdio 服务器并连通：8 个工具，`plan_learning_path{def_216, 高中}` → `complete`，`b_linsys → b_linalg` + 概念 `def_215 → def_216`。
- 数据口径不变：216 定义 / 278 节点 / 525 关系 / 114 候选。

**v1.35 新增：Streamable HTTP 传输（让远端 AI 平台能调用）**

- **`python -m mathmap.http_server`**：同一个 8 工具服务以 MCP 的 **Streamable HTTP** 传输对外提供，纯标准库。单端点 `POST /mcp`，请求体是 JSON-RPC 2.0：请求 → `200 application/json`；通知 → `202` 无正文；`GET`/`DELETE` → `405`（`Allow: POST`，不提供服务端发起的流，也没有会话可删）；`GET /healthz` 作为公开就绪探针。
- **对外托管所需的防护**：默认绑定 `127.0.0.1`；**非回环地址没有 token 时拒绝启动**；可选 Bearer token（`--token` 或环境变量 `MATHMAP_HTTP_TOKEN`），除 `/healthz` 外所有端点都要，失败回 `401` + `WWW-Authenticate: Bearer`；回环绑定时 `Host` 必须是本机（否则 `403`，防 DNS rebinding）；`Origin` 仅本机来源或在 `--allow-origin` 白名单内才接受并回 CORS 头；`MCP-Protocol-Version` 必须是受支持版本（否则 `400`）；`Content-Type` 必须 `application/json`（否则 `415`），`Accept` 必须接受 JSON 或 SSE（否则 `406`）；请求体上限 1 MiB（`413`）；支持 `Transfer-Encoding: chunked`（官方 TypeScript SDK 就发 chunked）。
- **工具与信封与 stdio 完全一致**：`tools/list` / `tools/call` 复用同一处理；HTTP 与 stdio 的工具信封逐字节相同（有测试）；领域错误仍是 `isError:true` 的工具结果，警告保持 `isError:false`。
- **怎么用**：
  ```bash
  python -m mathmap.http_server --port 8765            # 本机，无 token
  python -m mathmap.http_server --port 8765 --token s3cret
  python -m mathmap.http_server --selftest             # 起服务、握手、调一次、退出
  curl -s localhost:8765/healthz
  curl -s -X POST localhost:8765/mcp -H 'Content-Type: application/json' -H 'Accept: application/json' \
    -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"plan_learning_path","arguments":{"target":"def_216","known":"高中"}}}'
  ```
- **互通**：用官方 `@modelcontextprotocol/sdk` 1.32.3 的 `StreamableHTTPClientTransport` 实测（Bearer token、中文参数、通知、错误路径）。unittest 70 → 95 项（新增 `tests/test_http.py` 25 项）。

**v1.34 新增：MCP 服务器（任何 AI 客户端可直接调用）**

- **`python -m mathmap.mcp_server`**：零依赖的 **MCP（Model Context Protocol）stdio 服务器**，把工具层的 8 个只读接口暴露成 MCP 工具，`inputSchema` 直接取自 `mathmap.tools.list_tools()`；Cursor / Claude Desktop / IDE 智能体 / MCP Inspector 配置一行即可调用。
- **协议**：JSON-RPC 2.0，一行一条 JSON、UTF-8；`initialize`（在 `2025-06-18` / `2025-03-26` / `2024-11-05` 之间协商，能力 `{tools:{listChanged:false}}`，附 server instructions）、`notifications/initialized`（不回复）、`ping`、`tools/list`、`tools/call`。stdout 只输出 JSON-RPC，诊断信息走 stderr。
- **错误语义**：非法 JSON→`-32700`；`jsonrpc` 不对/缺 `method`→`-32600`；未知方法→`-32601`；未知工具或参数形状不对→`-32602`。领域错误是**工具结果**（`isError: true`，信封里是 `not_found` / `invalid_argument`）；`ambiguous`、`no_home`、`no_visualization`、`no_match` 等警告保持 `isError: false`，客户端应当展示而不是藏起来。
- **客户端配置**：
  ```json
  {"mcpServers": {"math-map": {
    "command": "python",
    "args": ["-m", "mathmap.mcp_server"],
    "cwd": "<math-map 仓库路径>"}}}
  ```
- **测试**：`tests/test_mcp.py` 以子进程方式走真实 stdio（握手、版本协商、8 个工具全量 `tools/call`、领域错误与协议错误的分界、通知不回复、坏行、批量数组、stdout 纯净、`--selftest`、`--help`）；另用官方 `@modelcontextprotocol/sdk` 客户端在临时目录做互通冒烟（不进入仓库依赖）。unittest 55 → 70 项。
- **Windows 编码**：MCP 规定线上是 UTF-8，Windows 的 stdio 默认 ANSI 代码页；`serve()` 在读写前把 stdin/stdout 切成 UTF-8（真实 SDK 冒烟发现，已有回归测试）。
- 数据口径不变：216 条定义、278 个节点、525 条关系、114 条候选。

**v1.33 新增：只读工具层（8 个接口）**

- **`mathmap.tools` 一套调用面 8 个工具**：`search_concepts` / `get_concept` / `get_prerequisites` / `get_dependents` / `get_relations` / `find_connection` / `plan_learning_path` / `get_visualization`。每次调用返回同一个信封：`{ok, tool, data_version, data, warnings, error}`；错误结构化（`unknown_tool` / `invalid_argument` / `not_found`）且不抛异常；`list_tools()` 导出工具说明与 JSON Schema 参数。
- **证据、缺口与歧义写进契约**：每条关系带 `edge_id` / `provenance` / `evidence` / `review_status`；同名冲突（如勾股定理 = 课程格 + 定义 + 成果）返回主节点 + `ambiguous` 警告 + `alternatives`，并可用 `type` 指定；没有可验证课程格归属的目标返回 `status: "no_home"` 与 `no_home` 警告，不猜路径；没有演示的概念返回 `no_visualization`。英文模式读生成的 `data/english.json` 镜像，没有英文来源的字段列入 `fallback_fields`。
- **命令行可用**：`python -m mathmap.tools --list`；`python -m mathmap.tools plan_learning_path --target def_216 --known 高中`；或传一个 JSON 对象。`ok=false` 退出码 1，命令行用法错误退出码 2。
- **跨端一致性**：页面 `KM.search` / `KM.path`（在 Node 中直接执行，无浏览器）与工具层在固定查询集以及全部 278 个节点、三个已知学段上的输出逐项一致；为此页面搜索的同分排序与概念层拓扑序改为确定规则（v1.33）。
- **基准**：`tests/tool_benchmark.json` 63 个真实用户问题，覆盖正常、歧义、未知概念、路径缺失、部分成功、无匹配、非法参数与连接缺口；`tests/test_tools.py` 全量执行。本地基线 unittest 38 → 55 项通过（新增 17 项）。
- **数据口径不变**：216 条定义、278 个节点、525 条关系、114 条候选（104 转正 / 7 暂缓 / 3 退回）。

**v1.32 新增：线性空间基础概念层**

- **新增 9 个基础定义**，永久 ID `def_208`–`def_216`：向量空间 / 线性子空间 / 线性组合 / 张成空间 / 线性无关 / 基 / 维数 / 线性映射 / 线性同构；每条有中文三层、英文译文与英文分层，并登记检索别名（`vector space`、`subspace`、`linear combination`、`basis`、`dimension`、`linear map`、`isomorphism` 等）。
- **接入关系图（43 条 `curated:v1.32`）**：九个新定义连成先修链（子空间 / 组合 / 映射 → 向量空间；张成 → 组合；无关 → 组合；基 → 无关 + 张成；维数 → 基；同构 → 映射；线性映射 → 映射 `def_204`）。11 个存量定义补上线性先修：矩阵 → 线性映射 + 基，泛函 / 算子 → 向量空间 + 映射 + 线性映射，李代数 → 向量空间，三阶 / 四阶张量 → 线性映射，线性方程组解的结构 → 线性映射 + 维数，线性代数 → 向量空间 + 线性映射，一次型 → 线性映射，矩阵代数 → 线性映射，群代数 → 群 + 向量空间 + 基，张量代数 → 向量空间 + 线性映射，对称代数 → 基 + 线性映射，Clifford 代数 → 向量空间，包络代数 → 线性映射，A∞-代数 → 向量空间 + 线性映射；`向量空间` 归属线性代数（`part_of`）。
- **新抽取 36 条候选一并复核**：33 条转正（32 条 `requires` + 1 条 `part_of` 向量空间→b_linalg，均与同序节点对上的已确认 curated 边对应），3 条退回（`平面上的点→向量空间` 原句主语是 R²；`线性同构→线性组合`、`线性同构→线性无关` 是同构的性质而非概念等价）；连此前 71 条转正与 7 条暂缓，候选池共 114 条（104 转正 / 7 暂缓 / 3 退回）。候选 ID 保持稳定：旧 78 条仍为 `cand:0001`–`cand:0078`，新 36 条为 `cand:0079`–`cand:0114`。
- **计数**：定义 207→216、节点 269→278、已确认关系 482→525、`requires` 129→171、`part_of` 38→39、`search.json` 489→532、候选 78→114（104 转正 / 7 暂缓 / 3 退回）、别名 182 节点 / 621 词→191 / 661。可解析定义 75→88 / 216。
- **测试**：38 项 unittest 通过（新增 `test_v132_linear_space_layer`）；`sync_defs.py --check` 216/216；`verify_closure.js` PASS。

**v1.31 新增：五个基础定义（关系 · 映射 · 群 · 同态 · 群作用）**

- **新增 5 个基础概念**，永久 ID `def_203`–`def_207`：关系 / 映射 / 群 / 同态 / 群作用；每条有中文三层、英文译文与英文分层，并登记检索别名（`relation`、`bijection`、`homomorphism`、`orbit` 等）。
- **进入关系图**：6 条 curated 边——关系归属「找规律与正比例」、映射归属「一次与二次函数」；一次与二次函数是映射的特例；群先修映射、同态先修群、群作用先修群。全部可生成学习路径，无孤立节点（269 节点 / 482 边）。
- **计数**：定义 202→207、节点 264→269、已确认关系 476→482、`search.json` 483→489、别名 177→182 节点 / 581→621 词；候选不变 78。37 项 unittest（新增 `test_v131_foundational_concepts`）。

**v1.30 新增：关系卫生（去泛化重复）**

- **同一无序对最多一条 `related_to`**：11 条方向相反（A~B 与 B~A 同时存在）的泛相关边、9 条同对已被具体关系（任一方向）覆盖的泛边删除；没有删除任何具体关系。已确认关系 **496 → 476**（`related_to` 175 条，下面两条改型后为 173）。
- **两条改型**：`辛几何 → 相空间轨道` 由 `related_to` 改为 `applies_to`；`黎曼面模空间 M_g → 代数叠` 改为 `instance_of`。
- **测试**：新增 `v1.30 relation hygiene`——无序对去重、与具体关系不重叠、无自环、已转正候选仍在对上；36 项 unittest。

**v1.29 新增：结构关系与 10 个新可解析定义**

- **两种结构关系**：`subgroup_of`（子群 → 母群，7 条替换原来的泛 `related_to`，其中 3 条翻转方向纠正为 C₃⊂D₃、C₄⊂D₄、C₆⊂D₆）；`quotient_of`（商代数 → 被商的代数，4 条：外代数 / 对称代数 / Clifford 代数 / 泛包络代数 → 张量代数）。外加一条带条件 `q ≡ 0` 的 `special_case_of`：外代数是 Clifford 代数在二次型为零时的特例。
- **10 个定义新获得学习路径**：矩阵（矩阵与行列式初步 + 线性代数）、幂级数（极限·导数·积分·级数）、空间中的点 / 直线 / 平面（空间解析几何）、sin 与 cos（三角函数）、牛顿–莱布尼茨微积分（极限·导数·积分·级数）补了带证据句的 `part_of`；幂级数的归属使级数反演、₂F₁ 超几何随之可解析，矩阵代数也可解析了。可解析定义从 60 个升到 **70 / 202**（剩 132 个，多为研究级对象，尚无 `requires` 链）。
- **词表与契约**：`relations.schema.json` 接受 `subgroup_of` / `quotient_of`；`build_dataset.py` 增加对应标签并支持翻转方向的改判；本版 `data/relations.json` 496 条 / 0 孤立节点（v1.30 去重后为 476）；`search.json` 503 条（现 483）。35 项 unittest（新增 `test_v129_structural_relations`）。

**v1.28 新增：学习路径真正走到目标**

- **已掌握即截断**：勾选某课程格为「已掌握」后，它的上游必修先修默认不再要求补（单独列为「已掌握覆盖的先修」）——「微积分已掌握」的结果是 0 步，而不是又把分数与小数排回来。面板提供可选开关「保留已掌握节点的上游先修」，用于查漏补缺。
- **定义层进入计划**：未被必修课程格覆盖（也未被已覆盖概念蕴含）的定义成为课程格之后的概念步骤，定义目标因此真正落到概念本身：Clifford 代数 = 4 个课程格 + 张量代数 + Clifford 代数。概念步骤可单独勾选已掌握并持久化。
- **多目标完整度如实报告**：`status` 为 `complete` / `partial`（列出 `omitted_goals`）/ `no_home`（`ok=false`）；部分目标无法解析时标为部分成功，而不是悄悄只给另一个目标的路径。
- **Python 与页面同步**：`learning_path(..., prune_known=True)` 返回 `status`、`omitted_goals`、`pruned`、`concept_steps`、`plan`；`KM.path()` 返回同名字段；`localStorage` 键改为 `mm_path_v128`。34 项 unittest。

**v1.27 新增：个性化学习路径**

- **多目标**：学习路径面板可一次添加多个目标（课程格 / 定义 / 成果）；共享的先修课程格只出现一次，每步标出它服务的目标。
- **定义级概念**：定义目标先经已确认 `part_of` 落到课程格；没有直接归属时，用已确认 `requires` 闭包中所有有归属的先修定义落到课程格（`requires_closure`），并列出概念先修（先修在前，如 Clifford 代数 → 线性代数、张量代数、二次型）。闭包仍到不了任何课程格时直接说明原因，不猜。
- **个人进度**：每步可勾「已掌握」，只存在本机浏览器（`localStorage`，键 `mm_path_v127`），重算时自动跳过，刷新仍在；「清空」可重置。不需要账号、不上传、不联网。
- **Python 同步**：`mathmap.learning_path(目标或目标列表, known=..., include_soft=...)` 返回 `goals`、每个目标的 `targets`（`home_cells` / `resolved_via` / `definition_chain`）、`concepts`，以及每步的 `goals` / `concepts` 标签；`mathmap.concepts_for(target)` 列出概念先修。页面 `KM.path()` 返回同一组字段。
- **测试**：33 项 unittest（多目标重叠、已掌握跳过、`requires_closure`、`concepts_for`、无归属时拒绝）。

**v1.26 新增：关系网络经过复核与补全**

- **已确认关系 117 → 484 条**：78 条机器候选逐条审核——**71 条转正、7 条暂缓**并写明理由；8 条只反映教材编排顺序的旧「先修」被改判为 `recommended_before` 或 `related_to`；定义层补入带证据的精选关系（`requires` / `special_case_of` / `instance_of` / `equivalent_to` / `represented_by` / `part_of` / `related_to`）。
- **孤立节点清零**：264 个节点全部落在同一个连通分量里（此前 199 个孤立，占 75%）。
- **关系词表分层**：`requires` 与 `recommended_before` 彻底分开（不再把教学顺序当成逻辑前提）；`special_case_of` 由特例指向一般，反向标签由界面生成。每条审核边都带 `provenance`、`review_status: human_reviewed`、证据句和可选条件。
- **每个判断可追溯**：`data/candidate_reviews.json` 记录 78 条裁定与理由；`data/relations_curated.json` 保存精选源与 8 条改判；`data/data_audit.json` 记录汇总。7 条暂缓候选仍在知识面板和局部关系图中单独标为未确认线索。
- **知识点面板按类型分区**（定义：先修 / 上位 / 特例 / 实例 / 等价 / 表示 / 应用 / 所在课程格 / 相关，及对应反向关系）；局部关系图新增「特例 / 归属 / 推广 / 相关」已确认分类。

**v1.25 新增：把 159 个数学演示逐个审一遍（数学 · 绘图 · 双语画布）**

- **每个演示四种方式核**：全部 159 个 `D.*` 演示在 4 个时间点 × 5 种缩放/平移 × 每个滑块最小/中点/最大下自动渲染——**0 异常、0 空白画布**；再扫所有画布文字是否越界。
- **审出来的数学错误**：卡西尼卵形线两段方向写反了（`a > c` 是一个收腰的连通卵形，`a < c` 才是两个分离的卵形——四处同步修正）；定积分演示把矩形总面积算成了 `n·dx·f(中点)`（错），改为逐块累加中点高度 × `dx` 并并列解析值；椭圆曲线「退化」阈值从 0.8 收紧到 0.05；泰勒部分和与正态 σ 读数注明适用范围。
- **英文模式画布 0 中文**：新增 `cvEn()`，画布文字整串查 `MM_STR`，带数字的按 `#` 折叠成模板查（`a = #　b = #　Δ = #　一支` → `one branch`），运行时把数字填回去；补 72 条模板译文（`data/_canvas_en.json`）。全部演示 × 滑块极端下 CJK 字符 = 0。
- **清理死代码**：三处被后来的同名定义覆盖的重复演示、无引用的 `D.pyth` 及其辅助函数/滑块项清掉；159 个唯一演示全部有引用。

**v1.24 新增：把已有知识用起来**

- **一个离线搜索（`Ctrl K`）**：中文名、英文名、永久 ID、缩写、别名、公式都能搜——`RH`、`zeta`、`ζ`、`Fourier`、`傅里叶`、`S_4`、`PSK`、`a²+b²=c²` 都能命中。结果按课程格 / 定义 / 成果分组，键盘 `↑ ↓ Enter Esc` 可选，并标出命中层（名称 / 别名 / 说明）。同名节点保持区分：搜「勾股定理」会同时给出课程格、定义和成果。
- **每个知识点都是导航入口**：打开课程格或定义，面板列出必修先修、建议先修、直接后继、落点指向它的成果、所在课程格、相关成果，以及**单列、标明待复核的机器候选关系**（不计入事实）。一键打开局部关系图或学习路径。
- **成果落点改为按节点 ID 打开**：12 条落点原文写的是定义名，现在直接打开该定义（旧版只按标题模糊搜索课程格，跳不到）；2 条同名歧义（勾股定理、微积分基本定理）打开数据登记的节点，并在面板里明确给出另一个同名候选。
- **学习路径（本地有向图）**：选目标和已知范围（学段或零基础），列出还缺的课程格，按合法拓扑序排列（默认只用必修先修，建议先修单独列出）。目标在数据里没有归属课程格时（如「傅里叶级数」`def_116`）直接说明并给出相邻提示，不硬造路径。
- **局部关系图（原生 Canvas 2D）**：以任意节点为中心，深度 1 或 2，可分别开关先修边、成果边和候选边；点击节点换中心，悬停看标签，一键回到数学表格。无第三方库、全离线。
- **78 条可复核候选关系（`data/candidates.json`）**：机器提取并附原文证据；v1.26 已逐条审核（71 条转正、7 条暂缓），暂缓项与已确认关系分开，不进入闭包与路径。
- **开发者示例**：`examples/` 提供学习路径命令行、Obsidian 导出（264 篇双链笔记）、Anki 卡片（202 张）、RAG 检索 JSONL、六分支依赖统计，全部只用标准库。

**怎么用数据**

```python
import mathmap
mathmap.cells(); mathmap.defs(); mathmap.tables(); mathmap.results()
mathmap.nodes(); mathmap.relations(); mathmap.candidates()
mathmap.search("傅里叶")                       # 名称 / 英文名 / ID / 别名 / 说明 / 符号
mathmap.prerequisites("b_calc", recursive=True)
mathmap.neighborhood("b_calc", depth=2)      # 局部关系图（已确认 + 候选）
mathmap.learning_path("b_calc", "初中")      # 学习路径
mathmap.learning_path(["b_linalg", "b_prob"]) # 多目标
mathmap.learning_path("b_calc", known=["b_calc"]) # v1.28 起：已掌握即截断上游先修
mathmap.concepts_for("def_197")               # 定义级概念先修
```

数据（`data/*.json` 与 `data/export/`）为 CC BY 4.0，可自由使用（含商用），只需署名。离线数据包见 [`data/export/math-map-data.zip`](data/export/math-map-data.zip)，字段说明见 [`data/README.md`](data/README.md)。永久 id 在 `data/ids.json`：课程格保留短 id，定义为 `def_001`–`def_216`，成果为 `res_001`–`res_038`。

**下载与运行** `git clone` 后直接打开 `index.html` 或 `math-map.html`；或到 [Releases](https://github.com/shenhunyan/math-map/releases/latest) 下载单文件版；或 `python build_single.py 1.30` 自行构建。

**每条知识都有自己的链接**　课程格 `#c/b_calc`、定义 `#d/勾股定理`、成果 `#r/黎曼猜想`——打开地图后点开任一格，弹窗底部有「复制链接」，表 16 每行也有「复制链接」；把链接发给别人，会直接落在那一格或那一行。

**想一起做** 最缺的是本科高年级以上的内容（微分几何、代数拓扑、交换代数、表示论、测度论）。加一格只需改一个 JSON 对象、写一段定义，再跑 `python sync_defs.py`，见 [CONTRIBUTING.md](CONTRIBUTING.md)。发现先修连边有误，直接开 Issue——那是最有价值的纠错。

**引用与协议** 引用请用概念 DOI 10.5281/zenodo.24246636（始终指向最新版），各版本 DOI 见 [CHANGELOG.md](CHANGELOG.md)。代码 AGPL-3.0-or-later，内容 CC BY-SA 4.0，数据 CC BY 4.0。
