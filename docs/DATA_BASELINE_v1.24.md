# v1.24 知识使用层：数据基线、审计与验证（2026-12-22）

本文件记录 v1.24 新增的数据层与使用层的实测事实；数学内容（24 课程格 / 202 定义 / 38 成果 / 16 表 / 171 格）不变。

## 1. 数量基线

| 项目 | 数值 |
|---|---:|
| 统一节点（`nodes.json`） | 264（cell 24 · definition 202 · result 38） |
| 已确认关系（`relations.json`） | 117（requires 39 = 必修 36 + 建议 3；result_relation 64；placement_reference 14） |
| 候选关系（`candidates.json`） | 78（part_of 29 · related_to 49；extracted 29 · proposed 49；high 26 · medium 12 · low 40） |
| 别名（`aliases.json`） | 177 个节点 · 581 个检索词 |
| 节点英文名 | 264/264 非空且不含汉字（`names_en.json` 补 49 条） |
| 搜索索引（`search.json`） | nodes 264 · edges 195（117 已确认 + 78 候选）· placements 14 |
| Schema | 8 份（新增 candidates / search） |
| 课程坐标（`curriculum.json`） | 24 行（4 学段 × 6 分支） |

## 2. 关系与图审计（`data/data_audit.json → graph_audit`）

| 指标 | 已确认层 | 含候选层（仅供核查） |
|---|---:|---:|
| 边数 | 117 | 195 |
| 重复边 ID | 0 | 0 |
| 无效目标 | 0 | 0 |
| 自环 | 0 | 0 |
| 必修 requires 有环 | 否 | —（候选边不参与闭包） |
| 孤立节点 | 199 / 264 | 121 / 264 |
| 连通分量 | 203（最大 54） | 132（最大 108） |

- 候选层与已确认层物理分开：`relations.json` 不包含任何候选；`tests/test_data.py` 断言 `(from,to,type)` 不重叠。
- 候选边带 `review_status: pending`、`confidence`、`method`、`evidence.location/quote`、`suggested_type`（关键词提示，仅对 related_to）。
- 审计中 `pending_human_review`：78 条候选待复核；12 条定义目标落点已在界面按 ID 修复；2 处同名歧义（勾股定理、微积分基本定理）仍按原登记、界面显式给出另一候选，最终裁定仍需人工。

## 3. 成果落点（14 条）在 v1.24 的实际行为

| 类别 | 条数 | 数据状态 | v1.24 行为 |
|---|---:|---|---|
| 指向课程格（标题=b_calc 专属名） | 0 | — | — |
| 同名歧义 | 2 | `ambiguous_label` | 打开登记节点（课程格），面板说明并给出另一同名节点（定义）按钮 |
| 指向定义键 | 12 | `definition_target_not_cell` | 直接打开该定义（`def_028` / `def_119` / `def_118` / `def_015` / `def_057` / `def_123` 等），面板说明原委 |

## 4. 英文模式

- 逐个打开 24 个课程格的弹窗，扫描可见文本节点里的汉字：v1.24 之前 159 条残留 → 现在 **0**。
- 英文搜索结果 / 关系图 / 学习路径弹层：可见汉字 **0**。
- 页面首页（16 视图导航 + 卡片）英文模式：可见汉字 **0**。

## 5. 浏览器实测（Chrome headless，真实页面）

- 搜索：`椭圆` → 课程格 1 / 定义 7 / 成果 3，键盘 `↓` 选中、`Enter` 打开、`Esc` 关闭；`Ctrl K` 聚焦；`勾股定理` 三类节点同列；`zeta`/`RH`/`S_4`/`Pythagorean` 命中正确。
- 深链：`#d/def_118` 打开定义并写入 `#d/def_118`；`#c/b_calc` 打开课程格；`#r/黎曼猜想` 切到表 16 并展开对应行；旧 `#d/勾股定理` 兼容。
- 落点：表 16 的 14 个「打开地图格」全部走 `KM.openPlacement`：12 条定义目标打开定义、2 条歧义打开课程格并提示另一候选。
- 学习路径：`极限·导数·积分·级数` 从零基础得到 9 步（分数与小数 → … → 目标）；`概率论与数理统计` 从高中得到 2 步（b_calc → b_prob）；`def_116` 明确提示无课程格归属并给相邻提示。
- 局部关系图：`def_118` 2 层得 9 节点 16 边；`b_calc` 1 层 7 节点 8 边；桌面 1080px 弹层、390px 宽自动单列，无页面横向溢出。
- 单文件版 `数学地图_v1.24.html`（file://，无网络）：搜索、路径、图全部可用。

## 6. 可复现命令

```bash
python build_dataset.py
python -m unittest discover -s tests -v
node verify_closure.js
python sync_defs.py --check
python examples/learning_path.py 概率论与数理统计 高中
python build_single.py 1.24
```
