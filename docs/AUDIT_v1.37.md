# v1.37 真实 MCP 调用验收与两处修复（2026-12-28）

用户已在 WorkBuddy 里信任 `math-map` MCP 连接器。本轮直接在本机会话里调用全部 8 个工具验证 `data_version: 1.36` 的线上行为，发现两个只在真实调用中才暴露的问题并修复。

## 1. 真实调用记录（WorkBuddy 会话内，via mcp__math-map__*）

| 调用 | 结果 |
|---|---|
| `plan_learning_path{线性同构, 高中}` | `ok`，`complete`，2 课程格（`b_linsys` → `b_linalg`）+ 2 概念（`def_215` → `def_216`），`requires_closure` 警告带 `definition_chain` |
| `search_concepts{勾股定理}` | 3 个同名节点：`j_pyth:cell`、`res_001:result`、`def_067:definition` |
| `get_concept{勾股定理}` | 主节点 `def_067`、`ambiguous` 警告——**但 alternatives 只有 `res_001`，漏了 `j_pyth`**（问题 1） |
| `get_concept{把"高斯分布不存在的词"当查询}` | `ok:false`，`not_found`，`suggestions:[]` |
| `get_concept{def_215, en}` | 英文陈述/关键结论/分层全部英文；`summary`、`sources` 列在 `fallback_fields` |
| `get_prerequisites{def_012, recursive}` | 7 行，深度 1–2，每行带 `edge_id`/`provenance`/`evidence`，direct_ids `[def_215, def_213]` |
| `get_dependents{def_205}` | 3 个直接后继 `def_206`、`def_207`、`def_193` |
| `get_relations{def_215, requires, out}` | 2 条，带证据 |
| `find_connection{def_012, def_197}` | `connected`，距离 3：`def_012 → b_linalg → def_011 → def_197`，三边关系 `part_of / part_of / requires` |
| `get_visualization{b_linalg}` | `eigen`；`def_201` → 空 + `no_visualization` |
| `plan_learning_path{def_201}` | `status:no_home`、`path_available:false`、`plan:[]`、`no_home` 警告 |
| `search_concepts{香蕉}` | `count:0`、`no_match` 警告 |
| `get_concept{微积分基本}`（不完整词） | `not_found`，但 `suggestions:[res_002 微积分基本定理]` |
| `find_connection{def_001, def_216, max_depth:1}` | `connected:false`、`no_connection` 警告（不编路径） |
| `search_concepts{group action, en, type:definition}` | 1 条 `def_207 Group action` |
| `plan_learning_path{[b_calc, def_201], 初中}` | `status:partial`、`omitted_goals:[def_201]`——**但 concept_steps 含 6 个导出代数几何概念**（问题 2） |

8 个工具全部通、`data_version` 全是 1.36、警告语义正确、英文镜像生效、错误路径不崩。

## 2. 问题 1：歧义 alternatives 漏掉同名课程格

**现象**：`get_concept{勾股定理}` 警告只写「精确匹配 2 个节点（def_067、res_001）」，而 `search_concepts{勾股定理}` 明明返回 3 个节点（含课程格 `j_pyth`）。

**根因**：`mathmap/tools.py::_resolve` 按 `ID → source_key → name_zh → name_en → alias` 逐阶段短路。`勾股定理` 命中 `def_067.source_key`（旧键就是它）后直接返回，而 `j_pyth` 只有 `name_zh` 命中，永远看不到。

**修法**：主节点仍取第一个命中的阶段（页面 `KM.resolve` 与 Python 一致，开同一个节点）；`alternatives` 改为**所有阶段**精确匹配的并集、按节点顺序（cell → definition → result）排列，警告文案的计数随之正确。

**验证**：`勾股定理` → `["j_pyth","res_001"]`（消息「3 个节点」）；`欧几里得几何` → `["def_042"]`；`euclidean geometry` → `["def_159"]`；`RH` → `["res_015"]`；`Pythagorean theorem` → `["def_067"]`。

## 3. 问题 2：partial 目标的概念链漏进 plan

**现象**：`plan_learning_path(["b_calc","def_201"])` 返回 `status: partial`、`omitted_goals:[def_201]`（说法是「已忽略」），但 `concept_steps` 里仍有 6 个属于 `def_201` 的概念（层与茎 → Spec(R) → 概型 → 复形与链群 → 导出范畴 → 导出代数几何），`plan` 因此是「3 课程格 + 6 概念」。

**根因**：概念层用全部 `resolved` 目标（含被忽略的 no_home 目标）算 `_concept_order`，没有过滤到「真正解析到课程格的目标」。

**修法**：`mathmap/__init__.py` 与 `math-map.html` 的 `KM.path` 都改为只对 `home_cells` 非空的目标生成 concepts / concept_steps。纯 `no_home` 目标（只有一个目标且无归属）仍保留 `concepts` 作为提示，不转成步骤。

**验证**（页面与 Python 结果一致，Node 沙箱比对）：

| 场景 | 修前 | 修后 |
|---|---|---|
| `[b_calc, def_201]` | plan 3 格 + 6 概念，concepts 15 个 | plan 3 格，concept_steps 空，concepts 9 个（全是 b_calc 的） |
| `def_201` 单独 | `no_home`，concepts 6 个 | 不变（提示用） |
| `[b_linalg, b_prob]` | complete，concepts 正常 | 不变 |

## 4. 测试与验收

| 检查 | 结果 |
|---|---|
| `python -m unittest discover -s tests` | **97 项通过**（原 95 + 2：三节点歧义断言、partial 不泄漏断言） |
| `python sync_defs.py --check` | 216/216 |
| `node verify_closure.js` | PASS |
| `python build_single.py 1.37` | `数学地图_v1.37.html`（2147 KB） |
| 无头 Chrome `audit_137`（单文件） | 标题 v1.37；278 节点 / 532 边；556 路径 + 8 检索与工具层 0 差异；0 异常 |
| Node 沙箱 `KM.path` vs `plan_learning_path`（partial 场景） | 字符串级一致 |
| 基准 Q53 | alternatives 更新为 `["j_pyth","res_001"]` |

## 5. 版本与边界

- 版本全部 1.37（页面、`build_dataset.py`、`CITATION.cff`、`pyproject.toml`、`tools_cfg.json`、`mathmap/__init__.py`、数据 `_meta.version`、测试）；`localStorage` 键 `mm_path_v137`；数据包 `math-map-data-v1.37.zip`（v1.36 zip 删除）。
- **会话中的 `math-map` 连接器仍是 1.36 进程**：本轮改动落在仓库；要在线生效需用户重连/重启后重新加载 MCP 服务器（或断开再信任）。
- 未做：页面 `KM.resolve` 本身没有 `alternatives` 返回值概念（它只取主节点，提示层在 `_resolve` 侧；页面提示不涉及 alternatives 列表）——如需页面 UI 也显示三节点歧义提示，另议。
- 未 push / Release / Zenodo。
