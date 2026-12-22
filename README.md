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

*24 course cells · 124 knowledge points · 171 catalogue cells (166 open into a draggable visual) · 202 definitions · 16 tables · 38 theorems and open problems placed by cell, tier and status.*

</div>

---

## What it is

Most math resources are organised as lists — by grade, by alphabet, by topic. **Math Map is organised by relationship**: what must come before what, what can be skipped, what is a special case of what, and where a result or an open problem sits in the whole field.

It is one static HTML file you can open offline, in Chinese or English, with no build step, no CDN and no tracking. A small Python package exposes the same data as JSON.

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
| **[Math Map](math-map.html)** — the map itself | Sixteen views: course order, structure, operators, geometry, groups, physics, all tables, number systems, plus degree × variables, operators and nesting, structure order, forgetting, resources, boundary and placement, methods, guesses, packaged algebras, and **table 16: placing results**. | 24 cells · 124 points · 171 grid cells · 202 definitions · 16 tables |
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
mathmap.defs()         # 202 definitions: statement, key result, textbook source, layers
mathmap.tables()       # what each of the sixteen tables asks
mathmap.results()      # table 16: 38 results with placement, tier, status, coordinates
mathmap.nodes()        # 264 stable identities across all three node types
mathmap.relations()    # 117 directed relations extracted from the source fields
mathmap.search("傅里叶") # name, English name and alias lookup
mathmap.prerequisites("b_calc", recursive=True)
mathmap.export("graphml") # json / csv / graphml; optional directory path
mathmap.frame("cells") # optional pandas DataFrame
```

Download the self-contained data bundle from [`data/export/math-map-data.zip`](data/export/math-map-data.zip) (JSON + CSV + GraphML + schemas). The full file list and identity convention are in [`data/README.md`](data/README.md).

Permanent IDs are stored in [`data/ids.json`](data/ids.json): course cells keep their short IDs (`s_frac`), definitions are `def_001`–`def_202`, results are `res_001`–`res_038`. Legacy display names and all `#c/` `#d/` `#r/` links still work.

```bash
pip install "git+https://github.com/shenhunyan/math-map.git"
```

The Python package ships the same `cells`, `defs`, `results`, `nodes` and `relations` JSON files. Rebuild the derived data layer and run the supported checks with:

```bash
python build_dataset.py
python -m unittest discover -s tests -v
node verify_closure.js
```

Data is CC BY 4.0: use it freely, including commercially, with attribution.

| File | Contents |
|---|---|
| `data/cells.json` | 24 course cells, prerequisites, knowledge points |
| `data/defs.json` | 202 definitions with layered explanations |
| `data/results.json` | 38 results placed in table 16 |
| `data/nodes.json` | 264 unified identities (cells + definitions + results) |
| `data/relations.json` | 117 directed edges extracted from existing fields |
| `data/ids.json` | Permanent ID registry; never renumber existing nodes |
| `data/schema/*.schema.json` | JSON Schema 2020-12 contracts |
| `data/export/math-map-data.zip` | Nodes, relations, CSV, GraphML, schemas and manifest |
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
python build_single.py 1.23     # writes 数学地图_v1.23.html one level up (the repo folder is math-map/)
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
  version   = {1.23},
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

**内容规模** 24 个课程格 · 124 个知识点 · 171 个目录格（166 格点开是可拖动的图）· 202 条定义（分三层：一句话 / 为什么需要 / 严格定义·关键结论·能力与限制·出处）· 16 张表 · 表 16 收录 38 条成果。

**三类信息分开写** 页面同时含 ① 数学公认事实 ② 本图提出的分类（「结构阶数 k」「封装层数」「地位五档」——标有「本图分类」徽章）③ 帮助理解的直观解释。前两类不混读。

**怎么用数据**

```python
import mathmap
mathmap.cells(); mathmap.defs(); mathmap.tables(); mathmap.results()
mathmap.nodes(); mathmap.relations(); mathmap.search("傅里叶")
mathmap.prerequisites("b_calc", recursive=True)
```

数据（`data/*.json` 与 `data/export/`）为 CC BY 4.0，可自由使用（含商用），只需署名。离线数据包见 [`data/export/math-map-data.zip`](data/export/math-map-data.zip)，字段说明见 [`data/README.md`](data/README.md)。永久 id 在 `data/ids.json`：课程格保留短 id，定义为 `def_001`–`def_202`，成果为 `res_001`–`res_038`。

**下载与运行** `git clone` 后直接打开 `index.html` 或 `math-map.html`；或到 [Releases](https://github.com/shenhunyan/math-map/releases/latest) 下载单文件版；或 `python build_single.py 1.23` 自行构建。

**每条知识都有自己的链接**　课程格 `#c/b_calc`、定义 `#d/勾股定理`、成果 `#r/黎曼猜想`——打开地图后点开任一格，弹窗底部有「复制链接」，表 16 每行也有「复制链接」；把链接发给别人，会直接落在那一格或那一行。

**想一起做** 最缺的是本科高年级以上的内容（微分几何、代数拓扑、交换代数、表示论、测度论）。加一格只需改一个 JSON 对象、写一段定义，再跑 `python sync_defs.py`，见 [CONTRIBUTING.md](CONTRIBUTING.md)。发现先修连边有误，直接开 Issue——那是最有价值的纠错。

**引用与协议** 引用请用概念 DOI 10.5281/zenodo.24246636（始终指向最新版），各版本 DOI 见 [CHANGELOG.md](CHANGELOG.md)。代码 AGPL-3.0-or-later，内容 CC BY-SA 4.0，数据 CC BY 4.0。
