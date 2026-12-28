# v1.38 审计：知识点层（小学 6 格 30 条）

日期：2026-12-28　父版本：v1.37（`724b097`）

## 目标

课程格原来只有 `items`（条目名）与一条整格综述定义。v1.38 给每个条目配上真实详情：**要点 · 公式 · 先修 · 一道分步经典例题 · 两道考试送分题**，让「点进卡片」能看到可学、可练的内容，并把知识点连成先修链。本轮只做**小学 6 格**，标准为人教版，英文模式只标「仅中文」。

## 数据：`data/knowledge.json`

| 项 | 值 |
|---|---:|
| 知识点 | 30（6 格 × 5） |
| 经典例题 | 30（每题 2–3 步 + 答案） |
| 送分题 | 60（30 填空 + 30 选择，每题带答案与一句解析） |
| 先修边 `pre` | 33（含跨格，如 `kp_s_coord_2` ← `kp_s_frac_1`） |
| 出处 | 30 条人教章节 |

- ID：`kp_<格>_<i>`，与 `cells.json:items[i]` 严格一一对应（`validate_knowledge()` 校验 item 文本一致）。
- 无环、先修全部存在、被覆盖格全条目覆盖；任何一条不满足 `build_dataset.py` 直接报错。
- `cells.json` 未改：24 格 / 125 items 不变；216 定义 / 278 节点 / 525 关系 / 114 候选不变。
- 新增 `data/schema/knowledge.schema.json`（schema 8 → 9）。

## 页面

- `math-map.html` 新增 `<script src="kp_data.js">`、`#mKp` 容器、`renderKp(cell)` 与样式；`openModal` 在条目下方调用它。
- 每条知识点是可折叠卡片：序号 + 条目名 → 展开见 要点 / 公式 / 先修（可点击跳转）/ 经典例题（分步）/ 送分题 ×2（答案默认 `display:none`，点「查看答案」展开）。
- 无知识点层的格（初中及以上）隐藏该区。英文模式保留中文内容并在标题与页脚注明「Chinese」。

## 工具与协议

- 第 9 个工具 `get_knowledge_point`：`cell`（整格）/ `cell+item_index`（单条）/ `point_id` / `ref`；错误：无知识点层 `not_found`（附已覆盖格列表）、越界 `not_found`、`item_index` 单独给 `invalid_argument`。
- `get_concept` 取课程格新增 `knowledge_point_count`、`knowledge_point_ids`。
- MCP（stdio）与 Streamable HTTP 自动暴露 9 个工具；`--selftest` 断言 9；`tools/list` 与 `list_tools()` 仍全等。
- 基准 63 → 70 问（Q64 整格、Q65 单条、Q66 point_id、Q67 中文名、Q68 无知识点层 not_found、Q69 越界、Q70 未知 ID）。

## 验收

| 检查 | 结果 |
|---|---|
| unittest | **110 项通过**（原 97 + `tests/test_knowledge.py` 13） |
| `sync_defs.py --check` | 216/216，页面与定义同步 |
| `verify_closure.js` | PASS |
| 单文件 `数学地图_v1.38.html` | 2182 KB；无头 Chrome：6 个小学格各 5 张卡片 / 10 道题 / 答案收起，展开首条并点「查看答案」可见答案与解析，`j_quad` 不显示该区，英文标题注明 Chinese，0 异常 |
| 跨端一致性 | 556 组路径 + 8 检索与工具层 **0 差异**，日志 0 |
| 演示回归 | 159 个演示 0 异常 0 空白 |
| 英文画布 | 672 条文本 CJK 0 |
| 数据包 | `math-map-data-v1.38.zip` 含 `knowledge.json` 与 `schema/knowledge.schema.json`，manifest 1.38 |

## 边界

- 目前只覆盖**小学 6 格**；初中、高中 12 格与本科 3 格尚无 `knowledge.json` 记录，`get_knowledge_point` 对其返回 `not_found` 并列出已覆盖格。
- 知识点层是独立文件，未并入 `nodes.json` / `relations.json`（避免改动 278 节点 / 525 关系的口径）；`pre` 只存于 `knowledge.json`，暂未进入搜索索引与关系图。
- 教材标准为人教 A 版口径（出处行按人教章节标注）；江苏/苏教等其他版本未覆盖。
- 未做：中考/高考真题卷、考研数一/二/三考纲层、难度分级筛选、错题本。

## 未上传

未 push、未建 Release / Zenodo。
