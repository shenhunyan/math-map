# v1.28 学习路径修复报告（2026-12-23）

对 v1.27 实测三项问题的直接修复：已掌握不截断上游、定义目标不进计划、多目标部分失败不报告。不新增表、不改数学定义、不引入第三方库，保持单文件离线。

## 1. 修了什么

| 问题（v1.27 实测） | v1.28 行为 |
|---|---|
| 勾选「已掌握」后仍要求学完全部上游（微积分已掌握 → 9 步 → 8 步） | 已掌握课程格默认截断自己的全部必修先修：`b_calc` 已掌握 → 0 步；被截断的先修记入 `pruned` 单独展示；新增开关可保留上游先修查漏补缺 |
| 定义目标的计划停在课程格，概念只在独立列表 | 未被覆盖的定义成为概念步骤排在课程格之后：`def_197` 计划结尾为矩阵 / 张量代数 / Clifford 代数；课程格目标不产生多余概念步骤 |
| 多目标中部分目标无法解析仍报整体成功 | 返回 `status`：`complete` / `partial` / `no_home`；部分成功列出 `omitted_goals`，页面显示「部分成功」 |

## 2. 规则细节

- **已掌握 → 先修截断**：`known` 中每个课程格沿必修先修向上取闭包，闭包中本来需要学的格子从 `missing` 移除，记入 `pruned`；`prune_known=False`（页面「保留已掌握节点的上游先修」）恢复旧行为。仍满足先修在后的拓扑序：缺失子图里每个格子的必修先修要么在子图内、要么已被掌握（含被截断的上游）。
- **概念层覆盖规则**：概念被「覆盖」当且仅当 ① 它的直接课程格归属属于已学（已掌握 / 前置学段）或待学课程格；② 有已学课程格直接 `requires` 该定义；或 ③ 它被某个已覆盖概念经定义级 `requires` 蕴含。被覆盖的概念不再重复，其余概念按 `_concept_order`（先修在前）成为 `concept_steps`。
- **计划 `plan`**：课程格步骤（`kind: "cell"`）按拓扑序在前，概念步骤（`kind: "concept"`）在后；定义目标因此总以自己收尾。
- **概念已掌握**：页面单独持久化 `concepts`，过滤 `concept_steps` 后重算；`localStorage` 键 `mm_path_v128`（v1.27 的 `mm_path_v127` 不迁移，直接新键）。

## 3. 接口变化（向后兼容）

`mathmap.learning_path(target, known=None, include_soft=False, prune_known=True)` 新增字段：

| 字段 | 说明 |
|---|---|
| `status` | `complete` / `partial` / `no_home` |
| `omitted_goals` | 无课程格归属、被省略的目标 ID |
| `pruned` | 被已掌握节点覆盖、默认不再要求的先修课程格 |
| `concept_steps` | 概念层步骤 `{id,name_zh,name_en,kind:"concept",home_cells}` |
| `plan` | 课程格步骤 + 概念步骤的有序合并列表 |

原有字段（`ok`、`steps`、`skipped`、`suggested`、`concepts`、`concept_count`、`edges`、`warnings`、`targets`、`goals`）逐一保留；`steps` 只含课程格，`concepts` 只含定义。页面 `KM.path(target, knownStage, includeSoft, masteredExtra, keepKnownAncestors, masteredConcepts)` 返回同构字段（`homeCells`/`via` 为页面原有命名）。

## 4. 实测

| 用例 | v1.27 | v1.28 |
|---|---|---|
| `b_calc` 零基础 | 9 步 | 9 步（无概念步骤） |
| `b_calc` 已掌握 | 8 步 | **0 步**，`pruned` 8，`skipped` 9 |
| `b_calc` 已掌握 + 保留上游开关 | — | 8 步 |
| `def_197` 零基础 | 6 格；概念 6 个只列不排 | 4 格 + 2 概念（张量代数、Clifford 代数）；`plan` 以 Clifford 代数收尾 |
| `def_197` 已掌握 `b_linalg` | — | 0 格 + 2 概念 |
| `def_116` | 闭包 12 格 | 12 格 + 1 概念（泰勒 · 傅里叶级数） |
| `["b_calc","def_201"]` | `ok=true` 无说明 | `status=partial`，`omitted_goals=["def_201"]`，页面「部分成功」 |
| `["b_linalg","b_prob"]` | 16 步 / 14 概念 | 16 步 / 0 概念步骤，`status=complete` |
| `def_197` 英文面板 | — | 标题、概念层、开关均英文，面板文本 CJK 0 |

## 5. 验证

| 检查 | 结果 |
|---|---|
| `python -m unittest discover -s tests` | 34 项通过（新增 `test_v128_path_truncation_and_concept_layer`） |
| `python sync_defs.py --check` | 202/202 |
| `node verify_closure.js` | PASS |
| `audit_demos.js`（单文件） | 159 演示 0 异常 0 空白 |
| `audit_canvas_en.js`（单文件） | 672 条画布文本 CJK 0 |
| 无头 Chrome `audit_128.js`（单文件） | 截断/开关/概念层/概念已掌握/部分成功/英文 全部符合，0 异常 |

## 6. 遗留

- 「已掌握」概念只能整条跳过，不能让概念层的概念步骤的依赖重排（概念层按定义先修序排在课程格之后，未做交错编排）。
- 142 个无归属定义仍不能进入路径（与 v1.27 相同）；`def_201` 类目标在 `partial` 中如实列出。
- 未 push / 未建 Release / Zenodo。
