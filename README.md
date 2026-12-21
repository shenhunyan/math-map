<div align="center">

# Math Map

by shenhunyan（神魂魇）

**A prerequisite graph of mathematics — 24 course cells, 124 knowledge points, 171 catalogue cells, 202 definitions, 16 tables.**
Each cell carries a textbook-level definition and a citation to the exact chapter; 166 of the 171 open into a visual you can drag.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24246636.svg)](https://doi.org/10.5281/zenodo.24246636)

[![License: AGPL v3](https://img.shields.io/badge/code-AGPL--3.0--or-later-b3541e)](LICENSE) [![Content: CC BY-SA 4.0](https://img.shields.io/badge/content-CC%20BY--SA%204.0-2b4f81)](LICENSES.md) [![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-6a6155)](LICENSES.md)

[**Open it →**](https://shenhunyan.github.io/math-map/) · [中文说明](#中文)

[![The map — 171 cells, four stages, six strands](assets/map.png)](https://shenhunyan.github.io/math-map/math-map.html)

</div>

---

## What it is

Most math resources are organised as lists — by grade, by alphabet, by topic.
This one is organised by **dependency**: what must come before what, and what can be skipped.

When a student fails at conic sections, the problem is almost never conic sections. It is usually completing-the-square, or the distance formula, or the very idea of a locus. No textbook index will tell you that. A dependency graph will.

## What's different

| | Khan Academy | Wikipedia | 3Blue1Brown | **Math Map** |
|---|---|---|---|---|
| Structure | Grade × subject | Alphabetical | One topic at a time | **Prerequisite DAG** |
| Answers "what next?" | By grade | No | No | **By dependency** |
| Depth | Video | Article | Intuition | **Definition + citation + interactive** |
| Can you see the whole? | No | No | No | **Yes — 171 cells in one view** |

## What's inside

| Module | What it does | Count |
|---|---|---|
| **[Math Map](math-map.html)** | The whole territory. Sixteen views — eight map views (course order, structure, operators, geometry, groups, physics, all tables, number systems) and eight table views covering sixteen tables, from degree × variables to guesses and how they die, plus **table 16: placing results** — which cell a theorem or conjecture lands in, its tier, and its status (2026 AI results flagged with verification level and as_of). Tables 7·8·15, 11·12 and 13·14 share grouped tabs with sub-tabs; table 9 is a placement ledger inside all tables. Every drawn cell opens into a draggable visual. | 24 cells · 124 points · 171 grid cells · 202 definitions · 16 tables |
| **[Variations](variations.html)** | Every algebraic transformation, closed under composition. 13 equivalence operators applied to 209 seed forms → 1998 concrete variants, plus 66 operator chains, 82 operator error patterns and 81 non-operator symptoms. The three closure properties (legal operators, every 2-step chain has a home form, unique root per seed) are documented in `docs/` and verified by `verify_closure.js`. | 1998 variants |
| **[Fitting Lab](fitting-lab.html)** | Draw a curve by hand; get back every mathematical language that can describe it — conic, polar, Bézier, NURBS, Fourier, Chebyshev, spline, RBF, symbolic regression — ranked by parsimony, not just fit. | 35 families |
| **[Diagnose](diagnose.html)** | 12 questions to locate which cell you're actually stuck in. Uses knowledge-space theory: if you can do B and B requires A, then you can do A. Two inference rules collapse 2²⁴ possibilities into a handful of questions. | 124 items · 12 questions |

Everything is a **single HTML file, zero dependencies, works offline**. No build step, no CDN, no tracking, no server.

**Language.** The site is bilingual: Chinese and English, switched from any page, with the choice remembered. Definitions, table text, panel labels, the legend and canvas annotations all follow the switch. All sixteen views are fully English — a headless scan of every view finds no Chinese left in English mode. The English edition is translated against Stewart, Strang, Axler, Rudin and Durrett, not against a translated glossary, because half the terms in a Chinese maths curriculum do not survive a literal translation.

![Fitting Lab — one curve in, every family of equations that can describe it out, ranked by error × parsimony](assets/fitting.png)

## How the structure was built

**1. The structure is argued, not scraped.**
Every prerequisite edge was decided by asking "can a student learn B without A?" — and then checked by an independent reviewer. Three cells turned out to be *parallel* rather than sequential (conic sections: ellipse/hyperbola/parabola don't depend on each other), and one edge was reversed after review. That kind of judgement is the actual content here.

**2. It refuses to draw what can't be drawn.**
Number theory is deliberately absent as a matrix. Class groups, Galois groups, étale cohomology — these have no picture. Forcing them into a grid of "degree × dimension" would be dishonest. The map says so explicitly rather than padding cells.

## Roadmap

- **v1.20** — content and information-architecture pass, no new tables, nothing removed: five top-level doors (whole map / structure / how maths works / boundaries / discoveries) replace the wall of stats at the top; controls, scale and typesetting notes fold into one "how to read" panel; every one of the 202 definitions now opens with a one-sentence idea and why it was needed, with the strict definition, key result, scope-and-limits and sources one click deeper; table 16 rows gain seven coordinates (field, understanding threshold, proof tools, proof threshold, historical position, impact, relations) plus links and in-page relation jumps; the misleading "a result in a textbook cell is usually old news" note is replaced by the three-coordinate reading (where posed / tools used / what changes) and the explicit separation of understanding threshold from proof threshold; Layer/Hurwitz/Frobenius/FTC statements tightened; global search now covers results, table 15/9 entries and every definition; table 16 data moved to `data/results.json`; "map classification" badges mark the categories this project proposes; table 16 and badges raised to the 11.5px floor; number-systems view made fully bilingual
- **v1.19** — table 16, placing results: 38 theorems and conjectures laid out by location → tier → status, with 2026 AI results in their own groups (established with papers / exact certificates / Lean checks vs still-claimed), each row expandable to its statement, why it matters and sources; 14 rows deep-link into the map cell they land in; a closing note separates 'open' from 'claimed' so release speed is not mistaken for mathematical settlement; sixteen views, sixteen tables
- **v1.18** — compression without loss: twenty views → fifteen. Tables 7·8·15 (frame: order, forgetting, packaging), 11·12 (boundaries and placement) and 13·14 (methods and guesses) now share grouped tabs with sub-tabs; table 9's 41 KB of card markup became a placement ledger inside all tables (definitions still open from DEF, so nothing is duplicated or dropped); header and overview no longer enumerate the same view list three times
- **v1.17** — table 15, packaged algebras: eleven ways a new layer gets wrapped into an algebra (matrix, group, tensor, exterior, symmetric, Clifford, enveloping, derived category, plus three frontier entries — A∞, derived algebraic geometry, condensed algebra) with a status field (`curriculum` / `textbook` / `frontier`) and an `as_of` date; it is a separate table, not an "L5" row of table 2, because table 2's L/D axis sorts functions, not layers; 202 definitions, twenty views, fifteen tables. Also fixes the timeline not re-rendering when the language is switched
- **v1.13** — every number on the page measured rather than remembered: nineteen views, fourteen tables, 191 definitions, 171 cells of which 166 are drawn
- **v1.12** — the last 155 Chinese strings cleared out of English mode; all nineteen views switch cleanly. Two mechanism bugs: the localiser skipped inline `<i>/<b>` blocks, and CSS `::before` labels never pass through the DOM at all
- **v1.11** — four more tables: the four boundaries, where each open problem sits against them, methods sorted by fidelity, and guesses sorted by how they die. Table 9 went fully bilingual, down to its source lines
- **v1.10** — a seventh table: the order of structure. Every cell so far is a first-order object, and this table makes that visible — 165 of 167 cells sit in column one, two are named after maps, none reach the third order
- **v1.9** — English edition completed across all four tools: 4,500 strings on the variations page, 96 in the fitting lab, and the diagnostic page turned out to need two. Three layout defects fixed: sentences that came out half translated, English grid columns spilling on a phone, and a paragraph duplicated by a bad earlier wrap
- **v1.8** — fitting engine: a cubic family, a conic that no longer collapses on arcs whose centroid lies on the curve, and five families that name their own axis (parabola, cubic, curvature), all ranked together; plus upper-division and graduate cells: differential geometry, algebraic topology, commutative algebra, representation theory, measure theory
- **v1.7** — English edition: 24 cells, 124 knowledge points, 166 definitions, a 127-entry timeline, and a switch on every tool page
- **v1.6** — a language switch on the landing page, Chinese by default; screenshots; a corrected DOI inside the archive
- **Later** — an export path from the fitting lab to DXF and SVG, so a traced curve can go straight into CAD

## Contributing

The highest-value contribution right now is **upper-division and graduate mathematics** — the map currently stops at undergraduate. Differential geometry, algebraic topology, commutative algebra, representation theory, measure theory are all thin or missing.

You do not need to read 410,000 characters of JavaScript to contribute. See **[CONTRIBUTING.md](CONTRIBUTING.md)** — adding a cell means editing one JSON object and writing one definition.

For anything else: open an issue. Corrections to prerequisite edges are especially welcome — that is where the real errors hide.

## Citation

If you use this in teaching, research, or a syllabus, please cite the DOI.

```bibtex
@misc{mathmap2026,
  title     = {Math Map: A prerequisite graph of K--16 mathematics},
  author    = {shenhunyan (神魂魇)},
  year      = {2026},
  publisher = {Zenodo},
  version   = {v1.19},
  doi       = {10.5281/zenodo.24246636},
  url       = {https://doi.org/10.5281/zenodo.24246636}
}
```

One DOI, not two. Zenodo mints a second DOI per version, but the concept DOI below always resolves to the newest one, so it never goes stale — the version DOI would, and a README that pins one goes stale with it. If you need to cite an exact version, the current version DOI is on the record page.

## License

Split deliberately, because code and content need different protections:

- **Code** (HTML, CSS, JavaScript, Python) — [AGPL-3.0-or-later](LICENSE). Use it, fork it, build a product on it; if you run a modified version *as a network service*, publish your changes. Closed-source commercial use needs a separate licence — see [COMMERCIAL.md](COMMERCIAL.md).
- **Content** (definitions, prerequisite structure, variation catalogue, table text) — [CC BY-SA 4.0](LICENSE-CONTENT). Use it, but credit it, and keep derivatives open.
- **Data** (`data/*.json`) — CC BY 4.0. Use it freely, including commercially; attribution only.

The point of the split: you should be free to *build with* this, but not free to *enclose* it.

---

<a id="中文"></a>

## 中文

**数学地图**：一张从数数到概型的数学先修关系图。

24 个课程格、124 个知识点、171 个目录格（已画 166 格）与 202 条定义，每一格都有教材级定义、章节出处，和一个可以拖着动的图。另有十六张交叉表（八个标签组）：按对象、按结构阶数、按遗忘方向、按资源、按边界、按方法、按猜法，表 15 封装代数（把一个新层包成可计算的代数：11 次封装，含 3 条带 `as_of` 的未教材化前沿条目），以及**表 16 成果定位**（38 条定理与猜想，按「落点 → 地位 → 状态」排，含 2026 年 AI 结果并标明核验等级与 `as_of`）；表 9 判位账本并入全表对照。

**为什么做这个**：现在的数学资源大多按年级、字母或主题排列，不写前置关系。学生卡住时，问题常常不在当前这一格，而在前面某一格。这张图把前置关系画出来。

**四个模块**：数学地图（全局结构）／变式图谱（1998 个等价变形）／拟合实验室（一条曲线的 35 种写法）／诊断（12 题定位你卡在哪）。

**全部是单文件 HTML，零依赖，离线可用。** 没有构建步骤、没有 CDN、没有追踪、没有服务器。

**想一起做**：现在最缺的是本科高年级以上的内容——微分几何、代数拓扑、交换代数、表示论、测度论，要么很薄要么没有。加一格不需要读 41 万字符的代码，只要改一个 JSON 对象、写一段定义，见 [CONTRIBUTING.md](CONTRIBUTING.md)。

**协议**：代码 AGPL-3.0-or-later，内容 CC BY-SA 4.0，数据 CC BY 4.0。你可以拿它去做产品，但改了之后作为网络服务提供，要把改动同样开源；不想承担这个义务，可以单独买商业授权。

---

## Use the data in Python

The map's contents are also a small package, so the data can be read without a browser:

```python
import mathmap
mathmap.cells()    # 24 course cells: stage, strand, prerequisites, item list
mathmap.defs()     # 202 definitions: statement, key result, textbook source
mathmap.tables()   # what each of the sixteen tables asks
```

`pip install "git+https://github.com/shenhunyan/math-map#subdirectory=."` then `import mathmap`.
The data itself is CC BY 4.0 — use it freely, credit the source.

---

## Get a copy to run or package

Three ways, all offline after download:

```bash
# 1) clone the whole repository
git clone https://github.com/shenhunyan/math-map.git && cd math-map

# 2) download the release bundle (source + single-file build, no git needed)
#    https://github.com/shenhunyan/math-map/releases/latest  → math-map_v1.19_*.zip
#    unzip → open index.html

# 3) single file only — one HTML, zero dependencies, works from a USB stick
python build_single.py 1.19      # writes 数学地图_v1.19.html next to the repo
```

Every page is static: open the `.html` files directly in a browser, or serve the folder with
`python -m http.server` and point any static host at it.

### Single-tool bundles

`variations.html` and `fitting-lab.html` are self-contained tools: each needs only itself plus
`i18n.js` and `mm_strings.js`, and nothing else from this repository.

```bash
python pack_tool.py variations 1.19    # → variations_v1.19.zip     (0.5 MB, 5 files)
python pack_tool.py fitting-lab 1.19   # → fitting-lab_v1.19.zip    (0.4 MB, 4 files)
```

Each zip unzips flat: the page, its two dependencies, a per-tool `README.md`, and (for
Variations) `verify_closure.js`. The same archives are on the releases:
`variations-v1.19` and `fitting-lab-v1.19`. The tool list lives in `tools_cfg.json` — add an
entry there and `pack_tool.py` picks it up, which is also the starting point if a tool is ever
split into its own repository.

---

## Working on the content

Three scripts, in the order they are needed:

```bash
python sync_defs.py          # data/defs.json → 页面内联（DEF6），幂等
node verify_closure.js       # 变式图谱闭包校验：算子合法 / 链有落点 / 根唯一
python build_single.py 1.19  # 生成 数学地图_v1.19.html
python release.py 1.19 "改了什么"   # 打包 + 传 Zenodo + 发布
```

`sync_defs.py --check` 只报告两份定义是否分叉，不改文件。它已挂在 pre-commit 上：

```bash
cp hooks/pre-commit .git/hooks/pre-commit && chmod +x .git/hooks/pre-commit
```

**约定：`data/defs.json` 为准。** 页面里的 DEF1–DEF5 是历史手写块，新增内容一律进 defs.json，
由 DEF6 注入——不再手改两处。
