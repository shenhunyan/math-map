# v1.24 实施记录与后续路线（2026-12-22）

上一轮（14:22 回复）给出 v1.24–v1.29 的分步建议；用户回复「全部照做」。本轮落地前六步，并保持
「不扩数学内容、不改 16 张表、不引入第三方库、离线可用、英文模式可见中文 0」的硬约束。

## 已完成（v1.24）

| # | 建议项 | 落地 |
|---|---|---|
| ① | 统一双语搜索索引 | `data/search.json` → `search_data.js`；`buildSearch()` 重写，`Ctrl K`、分组、键盘、命中层 |
| ② | 修复 14 条成果落点跳转 | 12 条定义目标按 ID 直开；2 条歧义保留登记目标 + 面板给出另一候选 |
| ③ | 别名、缩写、符号 | `data/aliases.json`（177 节点 / 581 词）；NFKC、希腊字母折叠、下标折叠 |
| ④ | 重构知识点详情弹窗 | `#mKnowHead` / `#mKnow`；先修 / 后继 / 成果 / 所在位置 / 相关成果 / 候选关系 |
| ⑤ | 自动提取候选关系 | `data/candidates.json` 78 条，附原文证据；不并入 `relations.json` |
| ⑥ | 关系一致性、循环、孤立审计 | `data_audit.json → graph_audit` + `pending_human_review` |
| ⑦ | 学习路径计算引擎 | `KM.path()` / `mathmap.learning_path()`；先修闭包 + 拓扑排序；无归属不猜 |
| ⑧ | 局部知识图谱 | `KM.drawGraph()` 原生 Canvas 2D；1–2 层；三类边开关；点击换中心 |
| ⑨ | 数据与语义终审 | 未做（人工任务）：候选关系 78 条逐条复核、两处同名落点的最终判定 |

## 开发者接口（示例）

`examples/` 五个脚本全部只用标准库，已验证运行：
`learning_path.py`、`obsidian_export.py`、`anki_cards.py`、`rag_index.py`、`branch_dependencies.py`。

## 下一步（未做）

- v1.25：对 78 条候选逐条人工复核，接受的以人工编辑写入 `relations.json`；拆分 `requires` 定义级关系（当前定义间统一为 `related_to`）。
- v1.26：`placements` 两处同名歧义的最终人工裁定；为 `part_of` 候选确立权威归属表（替代自动提取）。
- v1.27+：PyPI 发布、Zenodo 归档（v1.22 草稿 `25508347` 仍待处理；v1.23/v1.24 未上传）、外部投稿。
- GitHub 社交预览图仍需 Settings 手动上传 `assets/og.png`。


## v1.24.1（2026-12-22 晚）绘图勘误
- ODE 解曲线：高亮（橙红）那条解是 C = 0 的 y = x − 1；圆点原来按 C = 0.05 的未画出曲线算（偏移最大 ≈ 0.11 单位 / 7–11 px），自 v1.5 初始提交起就存在。现 `HOT_C = 0`，圆点沿高亮曲线。
- 四次方程（及三次/五次/二次函数、一元一次/两直线/直线）原先在固定 x 区间采样，缩小或平移后曲线半空断头；`mkView` 暴露 `cx / cy`，新增 `plotEView()` 按视口宽 ×1.5 取样，9 处无界曲线改用。
- 版本升 1.24.1：页面 / CITATION / pyproject / tools_cfg / mathmap 包 / 数据 `_meta.version` / 测试；重建 `math-map-data.zip`、`math-map-data-v1.24.1.zip`、`../数学地图_v1.24.1.html`。
