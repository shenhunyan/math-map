# v1.33 工具层报告（2026-12-24）

按上一轮结论「从建设数学知识库转向交付数学知识能力」，v1.33 不改任何数学内容、不新增定义或关系，只把已有的数据与查询能力收成一个只读工具层：8 个接口、统一信封、结构化错误与警告、命令行、63 问基准、以及页面与 Python 两端的全量一致性验证。

## 1. 起始审计（缺口在哪）

| 能力 | v1.32 状态 | v1.33 处置 |
|---|---|---|
| 数据读取与查询 | Python 包（`search` / `learning_path` / `neighborhood` 等）已有，但返回形状各不相同、异常直接抛出 | 收敛到 `mathmap.tools` 的统一信封 |
| 工具描述与参数契约 | 无 | `list_tools()` 导出 8 条说明 + JSON Schema 参数 |
| 命令行 | 无 | `python -m mathmap.tools`（`--list` / `--key value` / JSON 对象） |
| 关系证据 | 数据里有，接口不保证带出 | 每条关系固定带 `edge_id` / `provenance` / `evidence` / `review_status` |
| 歧义 | 页面 `resolve` 先到先得，静默 | 返回主节点 + `ambiguous` 警告 + `alternatives` + `type` 覆盖 |
| 路径缺口 | `ok=false` | `status: no_home` + `no_home` 警告，`plan` 为空，不猜路径 |
| 英文 | 页面有英文（`i18n.js` / `defs_en.js` / `layers_en.js`），Python 端没有 | 生成 `data/english.json` 镜像；缺英文来源的字段列入 `fallback_fields` |
| 端点间一致性 | 未验证 | 页面 `KM` 与工具层逐项比对（见 §5） |

## 2. 八个工具

| 工具 | 作用 | 关键输出 |
|---|---|---|
| `search_concepts` | 中英文、别名、缩写、符号、永久 ID 检索 | `results[{id,type,name,name_zh,name_en,score,matched}]` |
| `get_concept` | 取一个课程格 / 定义 / 成果的全部信息 | 课程格：`stage/strand/items/note/demo_key`；定义：`summary/statement/key_result/layers/sources/home_cells`；成果：`placement/tier/status/detail/sources` |
| `get_prerequisites` | 已确认先修，直接或递归，可选软先修 | `prerequisites[{node,relation,label,edge_id,depth,provenance,evidence,...}]` |
| `get_dependents` | 学会它之后解锁什么 | 同上结构，方向相反；与 `get_prerequisites` 互逆 |
| `get_relations` | 全部已确认关系，`in/out/both` + 类型过滤 | `relations[{other,relation,label,direction,from,to,edge_id,provenance,evidence,...}]`、`by_type` |
| `find_connection` | 两概念之间最短路径（无向 BFS，确定顺序） | `distance`、`path{nodes,steps,edge_types,includes_weak_relation}` |
| `plan_learning_path` | 单/多目标学习顺序 | `status/path_available/goals/steps/concept_steps/plan/concepts/suggested/skipped/pruned/omitted_goals` |
| `get_visualization` | 交互演示入口 | `demos[{cell_id,demo_key,relation,url}]`，无则 `no_visualization` |

## 3. 契约

- 信封：`{"ok": bool, "tool": str, "data_version": str, "data": ..., "warnings": [...], "error": null | {code, message, details}}`；`data_version` 取自 `search.json._meta.version`（1.33）。
- 错误码：`unknown_tool` / `invalid_argument` / `not_found`；任何错误都返回信封，不抛异常；未知参数会被拒绝（`additionalProperties: false`）。
- 警告码：`ambiguous`、`no_match`、`no_home`、`partial_goals`、`requires_closure`、`definition_target`、`cycle`、`no_connection`、`no_visualization`、`unknown_known_node`。
- 引用解析顺序与页面 `KM.resolve` 一致：永久 ID → 旧显示键 → 中文名 → 英文名（折叠）→ 别名；同名节点按节点顺序选主（课程格 → 定义 → 成果）。
- 语言：`lang=zh|en`；`en` 下名称、陈述、分层、课程条目与说明来自 `english.json`；没有英文来源的字段（如定义的一句话概括 `summary`、英译出处）留在中文并在 `concept.fallback_fields` 列出。

## 4. 基准（63 问）

`tests/tool_benchmark.json`：每条含 `id / question / tool / arguments / expect`。覆盖：

| 类别 | 例 |
|---|---|
| 正常检索与归属 | 向量空间的 ID、subspace 英文检索、RH 别名、ζ(s)、S₄ 折叠、`C₃ ⊂ C₆` |
| 定义 / 课程格 / 成果读取 | `def_215` 中英文、`b_linalg` 条目、`res_015` 落点 |
| 先修 / 后继 | `def_215` 直接先修、`def_012` 递归、`b_linalg` 含软先修、`def_205` 后继 |
| 关系与证据 | requires / subgroup_of / quotient_of / applies_to、方向 `in` |
| 连接路径 | 矩阵→Clifford 代数 3 步、概率→线性代数 6 步、分数→勾股定理（含 related_to）、深度不足时如实 `no_connection` |
| 学习路径 | 高中→线性同构、零基础→微积分、初中→线性代数、Clifford 代数、多目标部分成功、`def_201` / `def_015` 无路径、已掌握跳过 |
| 演示 | `b_linalg` → `eigen`、`def_215` → 2 个、`def_201` 无演示 |
| 歧义与非法输入 | 勾股定理默认返回 `def_067` + `ambiguous` + `alternatives:[res_001]`、`type` 覆盖、未知名 `not_found` 带 suggestions、未知工具、参数类型错、多余参数 |

本地基线：**63/63 通过**（见 §6）。

## 5. 跨端一致性（页面 ↔ Python）

页面 `KM.search` / `KM.path` 与工具层原来有 66 处不一致：搜索同分时用 `localeCompare` 排序（JS 与 Python 区域规则不同，4 条查询顺序不同）；概念层 `conceptOrder` 的定义 `requires` 邻接未排序、未去重（62 条路径概念顺序不同，4 条 `plan` 的概念步骤顺序不同）。

修复（`math-map.html`，两处小改，行为语义不变）：

1. 搜索末级排序改为码点比较（`a < b ? -1 : a > b ? 1 : 0`）。
2. `conceptOrder` 的定义邻接表按键排序并去重，与 Python `_definition_requires_map` 一致。

验证：`tests/test_tools.py` 在 Node 中直接执行 `math-map.html` 的 `KM` 块（无浏览器），比对两条：

- 固定 34 条查询的 `KM.search(q,10)` 与 `search_concepts{q,limit:10}` 全等；
- 278 个节点 × 3 个已知学段（none / 高中 / 本科）= **834 组** `KM.path` 与 `plan_learning_path` 的 `ok/status/steps/concept_steps/concepts/plan/via/home` 全等。

单文件 `数学地图_v1.33.html` 经无头 Chrome 再验：标题 v1.33、278 节点 / 532 边、556 组路径 + 8 条检索与工具层 0 差异、路径弹层与知识面板正常、英文模式无中文、0 异常。

## 6. 验收结果

| 检查 | 结果 |
|---|---|
| `python build_dataset.py` | 生成 `data/english.json`（24 课格 + 216 定义，216 条全有 `d` 与分层 `e/w/l`），镜像到 `mathmap/data/`，数据包含 `english.json`，版本 1.33 |
| `python sync_defs.py --check` | 216/216（缺 0 / 仅页面 0 / 分层落后 0） |
| `python -m unittest discover -s tests` | **55 项通过**（原 38 项 + 新增 `tests/test_tools.py` 17 项） |
| `node verify_closure.js` | PASS |
| `tests/test_tools.py` 基准 | 63/63 通过 |
| `tests/test_tools.py` 跨端 | 34 查询 + 834 路径全等 |
| 单文件 | `数学地图_v1.33.html`（2147 KB） |
| 无头 Chrome `audit_133.js` | 标题 v1.33；556 路径 + 8 检索与工具层 0 差异；路径弹层显示「还需 8 个课程格 + 2 个概念」；`def_215` 面板含向量空间 / 映射；英文模式第三步起无 CJK；0 异常 |
| `audit_demos.js` | 159 演示 × 4 时间点 × 5 视口：0 异常 0 空白 |
| `audit_canvas_en.js` | 672 条画布文本 CJK 0 |

## 7. 未做与边界

- 未实现 MCP server 或 HTTP 服务；v1.33 只交付可被二者复用的工具函数与 CLI（下一步 v1.34 接 MCP）。
- 定义的一句话概括（`summary=k`）与英译出处没有英文来源：`lang=en` 时留在中文并列入 `fallback_fields`，没有机器翻译。
- `get_visualization` 只能解析课程格登记的 18 个 `draw` 演示键；定义借其归属课程格或先修闭包课程格的演示，不另造演示（91 个演示函数在页面内但没有数据层登记，未接）。
- 128 个研究级定义仍无学习路径（数据缺口，不在本版范围）。
- 未 push、未建 Release / Zenodo；`assets/og.png` 未重绘。
