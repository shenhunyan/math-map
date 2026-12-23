# v1.27 个性化学习路径报告（2026-12-23）

在 v1.24 的单目标、仅课程格的学习路径上，做成可用的个性化版本；不新增表、不改数学定义内容、不引入第三方库，保持单文件离线。

## 1. 做了什么

| 能力 | 说明 |
|---|---|
| 多目标 | `learning_path([目标...])` / 页面「添加目标」：共享先修只学一次，每步标 `goals`（服务哪些目标） |
| 定义级概念 | 定义目标可经已确认 `requires` 闭包落到课程格（`requires_closure`），并列出 `concepts`（先修在前） |
| 已掌握 / 进度 | 页面每步可勾「已掌握」，只存 `localStorage['mm_path_v127']`；重算时跳过，刷新保留，可清空 |
| 拒绝猜测 | 闭包仍到不了课程格的目标（如 `def_201`、`res_006`）返回 `ok=false` + `no_home` 原因 |
| 双语 | 弹层标题、提示、目标 chips、概念先修、勾选、列表、警告全部中英文 |
| Python 同步 | `mathmap.learning_path()` 返回同名新字段；新增 `mathmap.concepts_for()` |

## 2. 数据侧的解析规则

- `_direct_home(node)`：课程格→自身；定义→已确认 `part_of` 的课程格；成果→落点目标（课程格直接，定义再取 direct home）。
- `_goal_cells(node)`：先 direct home；没有时沿**已确认 requires** 向上取所有```
  - 有 direct home 的先修定义（贡献其课程格，记录进 `definition_chain`）
  - 课程格类型的先修直接并入
```
  结果按课程顺序排序；`resolved_via` 记 `confirmed:part_of` / `requires_closure` / `placement_reference>...`。
- `concepts`：目标集合的相关定义（目标本身、成果落点定义、课程格下 `part_of` 的定义），按定义级 `requires` 拓扑序，先修在前。
- 步骤 `concepts`：该课程格是某概念的直接归属格，或该概念直接 `requires` 它（如 `def_011` 二次型 → `b_linalg`，`def_197` → `b_linalg`）。

覆盖：202 个定义中 60 个可经直接归属或先修闭包解析到课程格（v1.26 直接归属仅 29 个）；142 个仍无归属（如 `def_201` 导出代数几何只有前沿定义，不进入教材课程格），页面/接口如实拒绝。

## 3. 接口

Python（`mathmap/__init__.py`）：

```python
r = mathmap.learning_path(["b_linalg", "b_prob"], known=None, include_soft=False)
r["goals"]        # ['b_linalg', 'b_prob']
r["targets"]      # 每目标 {id,type,name_zh,home_cells,resolved_via,definition_chain}
r["concepts"]     # 相关定义 id（先修在前）
r["steps"]        # 每个 {id, name, stage, strand, depth, status, goals[], concepts[]}
r["warnings"]     # [{code, ...}]（requires_closure / target_definition / no_home / ...）
mathmap.concepts_for("def_197")  # [{id,name_zh,name_en,home_cells,requires}]
```

页面 `KM.path(target, knownStage, includeSoft, masteredExtra)`、`KM.goalCells(id)`、`KM.conceptOrder(ids)` 与 Python 同构；`KM.homesOf(id)` 保留旧返回形状。

## 4. 验证结果

| 检查 | 结果 |
|---|---|
| `python -m unittest discover -s tests` | 33 项通过（新增多目标、已掌握跳过、闭包、`concepts_for` 等断言） |
| `python sync_defs.py --check` | 202/202 |
| `node verify_closure.js` | PASS |
| 全部演示回归 `audit_demos.js` | 159 演示 0 异常 0 空白（源码页与单文件） |
| 英文画布 `audit_canvas_en.js` | 672 条文本 CJK 0 |
| 无头 Chrome `audit_127.js` | `def_197` → 6 步、6 个概念、闭包说明；`b_calc` 勾选已掌握后 9→8 步并持久化；清空恢复；多目标 `["b_linalg","b_prob"]` 16 步 / 14 概念 / 有目标标签；`def_201`/`res_006` 拒绝；英文标题与文案正常；0 异常 |

## 5. 遗留

- 「已掌握」只在本机浏览器；没有账号/云端同步（按项目约束不做用户系统）。
- 没有做「按已掌握重排到最快路径」「按时间估算」等，只做结构上正确的依赖路径。
- 142 个无归属定义需要后续逐条补 `part_of` 或先修链，才可进入课程格路径；本轮不新增数学断言。
- 未 push / 未建 Release / Zenodo。

