# mathmap

《数学地图》的数据层。只读 JSON 与 Python 查询接口，不启动浏览器。

```python
import mathmap

mathmap.cells()       # 24 个课程格：学段 / 分支 / 前置 / 知识点清单 / 稳定 id
mathmap.defs()        # 216 条定义：定义 / 关键结论 / 教材出处 / 分层解释 e·w·l
mathmap.tables()      # 十六张表的行列语义，以及每张表回答什么问题
mathmap.results()     # 表 16 成果定位 38 条：落点 / 地位 / 状态 / 七坐标 / 出处
mathmap.nodes()       # 278 条统一知识身份（课程格 + 定义 + 成果），带别名
mathmap.relations()   # 525 条已确认有向关系（含证据与复核状态）
mathmap.candidates()  # 114 条机器提取候选（104 转正 / 7 暂缓 / 3 退回）
mathmap.aliases()     # 191 个节点的 661 个检索别名（同义、缩写、符号）
```

## 查询与导出

```python
mathmap.get("def_001")                       # 用永久 id 取记录
mathmap.search("Pythagorean")                # 统一检索：中文名 / 英文名 / 永久 id / 别名 / 说明与公式（希腊字母可写作拉丁名）
mathmap.prerequisites("b_calc", recursive=True) # 先修闭包（不包含软先修）
mathmap.successors("j_func")                 # 直接依赖它的课程格
mathmap.neighborhood("b_calc", depth=2)      # 局部关系图：已确认 + 候选（按 status 区分）
mathmap.learning_path("b_calc", "初中")      # 从已知学段到目标的缺失课程格（拓扑排序）
mathmap.learning_path("def_201")             # 目标没有归属课程格 → ok=False，不猜路径
mathmap.export("json")                       # json / csv / graphml 字符串
mathmap.export("graphml", "out/relations.graphml")
mathmap.export("csv", "out/mathmap-csv")     # 生成 nodes.csv 与 relations.csv
mathmap.frame("relations")                   # 需要 pandas
```

## v1.33 工具层（`mathmap.tools`）

给 AI 与外部程序用的只读调用层：8 个工具、统一信封 `{ok, tool, data_version, data, warnings, error}`、不抛异常。

```python
from mathmap.tools import call_tool, list_tools

list_tools()                                        # 8 个工具的名称、说明与 JSON Schema 参数
call_tool("search_concepts", {"query": "向量空间", "limit": 3})
call_tool("get_concept", {"ref": "def_215", "lang": "en"})
call_tool("get_prerequisites", {"ref": "def_012", "recursive": True})
call_tool("get_dependents", {"ref": "def_205"})
call_tool("get_relations", {"ref": "def_215", "types": ["requires"]})
call_tool("find_connection", {"source": "def_012", "target": "def_197"})
call_tool("plan_learning_path", {"target": "def_216", "known": "高中"})
call_tool("get_visualization", {"ref": "def_215"})
```

```bash
python -m mathmap.tools --list
python -m mathmap.tools plan_learning_path --target def_216 --known 高中
python -m mathmap.tools get_concept '{"ref": "def_215", "lang": "en"}'
```

- 错误码：`unknown_tool` / `invalid_argument` / `not_found`；`ok=false` 时退出码 1，命令行用法错误退出码 2。
- 警告码：`ambiguous`、`no_match`、`no_home`、`partial_goals`、`requires_closure`、`definition_target`、`cycle`、`no_connection`、`no_visualization`、`unknown_known_node`。
- 英文模式读 `mathmap/data/english.json`（由 `build_dataset.py` 从 `i18n.js` / `defs_en.js` / `layers_en.js` 汇总）；无英文来源的字段列入 `fallback_fields`。
- 基准：仓库 `tests/tool_benchmark.json`（63 问）由 `tests/test_tools.py` 全量执行，并与页面 `KM.search` / `KM.path` 做跨端一致性比对。

## v1.34 MCP 服务器（`mathmap.mcp_server`）

把上面 8 个工具原样暴露给 MCP 客户端（Cursor、Claude Desktop、IDE 智能体等），零依赖、走 stdio：

```bash
python -m mathmap.mcp_server            # 启动 stdio 服务（一行一条 JSON-RPC 2.0）
python -m mathmap.mcp_server --selftest # 进程内握手冒烟，打印摘要
python -m mathmap.mcp_server --help
```

客户端配置（`cwd` 指向仓库根目录，或先 `pip install` 后再去掉 `cwd`）：

```json
{"mcpServers": {"math-map": {
  "command": "python",
  "args": ["<math-map 仓库路径>/mathmap/mcp_server.py"]}}}
```

（v1.36：按文件路径直接启动，任意工作目录、不需要 `cwd`、不需要安装；`python -m mathmap.mcp_server` 也仍可用。）

- 方法：`initialize`（协议版本协商 `2025-06-18` / `2025-03-26` / `2024-11-05`，`capabilities.tools = {listChanged:false}`，`serverInfo.name = "math-map"`，附 `instructions`）、`notifications/initialized`（不回复）、`ping`、`tools/list`、`tools/call`。
- `tools/call` 返回一个 `text` 内容块（格式化 JSON 信封）；领域错误（`not_found` / `invalid_argument`）返回 `isError: true`；警告（`ambiguous` / `no_home` / `no_visualization` / `no_match`）保持 `isError: false`，应在回答里展示。
- 协议错误：`-32700` 解析、`-32600` 非法请求、`-32601` 未知方法、`-32602` 未知工具 / 参数形状不对。通知（无 `id`）一律不回复；批量数组按元素逐个回复。

## v1.35 Streamable HTTP 传输（`mathmap.http_server`）

给远端 AI 平台用的同一套 8 个工具，纯标准库实现：

```bash
python -m mathmap.http_server --port 8765
python -m mathmap.http_server --port 8765 --token s3cret
python -m mathmap.http_server --selftest --port 0
```

- `POST /mcp`（JSON-RPC 2.0）：请求 `200 application/json`；通知 `202` 空正文；`GET`/`DELETE` `405`（`Allow: POST`）；`GET /healthz` 公开探针。
- 安全：默认绑 `127.0.0.1`；非回环地址无 token 拒绝启动；`--token` / `MATHMAP_HTTP_TOKEN` 的 Bearer 校验（除 `/healthz`）；回环绑定时 `Host` 必须本机（`403`）；`Origin` 白名单（`--allow-origin` 或本机来源）并回 CORS 头；`MCP-Protocol-Version` 校验（`400`）；`Content-Type`（`415`）、`Accept`（`406`）、1 MiB 上限（`413`）、chunked 请求体。
- HTTP 与 stdio 的工具信封逐字节一致（有测试）；领域错误 / 警告的 `isError` 语义与 stdio 相同。

## v1.38 知识点层（`get_knowledge_point`）

第 9 个只读工具：课程格的知识点详情（要点 / 公式 / 先修 / 经典例题 / 送分题，仅中文）。v1.40 起覆盖全部 24 格 125 个知识点（小学 30 / 初中 30 / 高中 31 / 本科 34），另可通过 `kaoyan` 参数取考研考纲对照层（数一/数二/数三 × 15 章）。

```python
call_tool("get_knowledge_point", {"cell": "s_frac"})                    # 整格 5 条
call_tool("get_knowledge_point", {"cell": "s_frac", "item_index": 2})   # 单条（同分母/异分母加减）
call_tool("get_knowledge_point", {"point_id": "kp_s_letter_4"})        # 鸡兔同笼
call_tool("get_knowledge_point", {"ref": "统计三中心"})                # 按课程格中文名
```

- 返回 `{cell, cell_name, count, points:[{id, cell, item_index, item, point, formula, pre, example, drills, source, language_note}]}`；`pre` 是知识点先修（`kp_*`），`example` 有 `q/steps/answer`，`drills` 每项 `kind(fill|choice)/q/(opts)/a/explain`。
- 课程格没有知识点层（初中及以上）或序号越界 → `not_found`（附已覆盖格列表）；`item_index` 单独给 → `invalid_argument`。
- `get_concept` 取课程格时新增 `knowledge_point_count` 与 `knowledge_point_ids`。
- `mathmap.knowledge_points()` / `knowledge_point(id)` / `knowledge_pre(id, recursive)` 也可直接调用。

## v1.41 方向（2026-12-30）

- 知识点卡片正文（要点 / 例题 / 送分题）也走 MathML（`MM_MATH.rich()`），不再只公式一行；
- `fitting-lab.html` / `fit-engine.js` 隐式误差修复（梯度取模）；
- 诊断题库补到 125 题（`g_mat#4`）。

## v1.43 无课程格归属的定义：补证据边 + 标归属域

- `relations_curated.json` 增 14 条 `part_of`（`provenance: curated:v1.43`，带 evidence），可解析定义 88 → 102 / 216，`no_home` 128 → 114，`part_of` 39 → 53，已确认关系 525 → 539。
- 其余 114 条定义带 `sc`（归属域）：`table2` / `table3` / `table5` / `table6` / `table9` / `table15` / `research`，表示它们属于地图其他表的格子或研究级对象，不硬挂课程格。
- `get_concept` 返回新增 `scope` 字段（无归属定义才有值）。
- 页面：节点面板多一节「归属域（不在 24 个课程格）」；学习路径 `no_home` 警告附归属域说明。

## v1.42 考研考纲层扩展

`get_knowledge_point{kaoyan}` 返回增加 `paper`（150 分 / 180 分钟 / 题型结构）与每章 `qtypes`（常见题型）；`kaoyan._meta.exams` 每卷带 `weights`（科目占比，和 100）与 `excluded`（本卷不考）与 `excluded_note`。页面 `#kyBox` 增加试卷结构、权重徽章、不考清单、常见题型、以及按先修边自动推出的「补课链」（数一 31 / 数二 27 / 数三 33 个先修知识点，按小学 / 初中 / 高中 / 本科分组）。

## v1.40 全学段知识点 + 考研考纲层

```python
call_tool("get_knowledge_point", {"cell": "b_calc"})                   # 本科高数 7 条
call_tool("get_knowledge_point", {"cell": "j_quad", "item_index": 2})  # 求根公式
call_tool("get_knowledge_point", {"kaoyan": "math2"})                  # 数二考纲：10 章
call_tool("get_knowledge_point", {"kaoyan": "ky_hl_4"})                # 单章（向量代数与空间解析几何）
call_tool("get_knowledge_point", {"kaoyan": "all"})                    # 全部 15 章
```

- `knowledge.json`：`points` 125 条覆盖 24 格（`kp_<格>_<i>` 与 `cells.json:items[i]` 对齐）；顶层新增 `kaoyan`（`_meta.exams` 三卷 + `chapters` 15 章：`id/subject/chapter/exams/topics/kp/note/drill` + `not_exam`）。
- `kaoyan` 参数未知值 → `not_found`（附可选卷别与章 id）。
- `get_concept` 取课程格时 `knowledge_point_count` 对全部 24 格返回该格条目数（本科格不再是 0）。

## v1.39 公式排版（MathML + 随包字体）

页面里的公式全部改为 MathML，字体用随包分发的 STIX Two（`assets/fonts/`），离线与单文件版一致：

- `mathml.js` 暴露 `window.MM_MATH`：`formula(text)`（整条公式 → `<math display="block">`）、`rich(text)`（正文里嵌行内公式）、`split(text)`（切成 `{math, text}` 段）；不含公式的中文标签按文本原样返回。
- 分式 `mfrac` 上下堆叠、根号 `msqrt` 带上横线、∫ ∑ lim 的上下限用 `munderover`/`munder`/`mover`、矩阵用 `mtable`；函数名正体、变量斜体。
- 字体子集：STIX Two Math 155 KB，STIX Two Text 正体 24 KB / 斜体 15 KB（OFL 1.1，见 `LICENSES.md`）；单文件构建把它们以 base64 内联。
- 注意：不要给 `<math>` 或其子元素写 `display`（Chrome 会退回块级布局把符号竖排）；该规则的回归测试在 `tests/test_mathml.py`。

## 身份与关系

- 永久 id 存在 `data/ids.json`：课程格沿用短 id（如 `s_frac`），定义是 `def_001`–`def_216`，成果是 `res_001`–`res_038`。
- 旧函数 `cells()` / `defs()` / `results()` / `cell()` / `definition()` / `result()` 保持原有返回形状，只是每条记录增加 `id`；原来的名字键与 `#c/ #d/ #r/` 链接不变。
- `data/relations.json` 只抽取已有的 `pre`、`soft`、`rel`、`go`，没有新增数学断言。`data/data_audit.json` 列出两处同名歧义和十二处指向定义、原界面却只搜课程格的落点。
- `mathmap.frame("defs")` 的输出列名在 v1.23 明确定义为 `id / name / object / definition / key_result / sources / idea / why / limits / status / as_of`。
- `search()` 返回 `[{id,type,name,name_en,score,matched}]`，`matched` 列出命中层（`name`/`alias`/`extra`）。词序无关，空格分词按 AND；整句无结果时退回整串。
- `neighborhood()` 返回 `{center,depth,direction,truncated,nodes,edges}`；`direction` 可为 `both/in/out`，`include_candidates=False` 只看已确认边，`max_nodes` 确定性截断。
- `learning_path()` 返回 `{ok,target,home_cells,resolved_via,known,steps,skipped,suggested,warnings}`；`known` 可以是 `None`、学段名（`小学/初中/高中/本科`，接受英文）或节点引用列表；只用已确认的必修先修边（`include_soft=True` 才含建议先修）；目标没有课程格归属时 `ok=False` 并给出警告，不硬造路径。步骤含 `id/name/name_zh/name_en/stage/stage_en/strand/strand_en/depth/status`。
- 生成的文件与源数据一一对应（`data/search.json` ↔ `search_data.js`、`mathmap/data/*.json` 为只读镜像），`tests/test_data.py` 校验一致性。

## 数据是只读镜像

改这里不会改变页面。内容以 `data/*.json` 为准；修改后运行仓库根目录的 `python build_dataset.py` 重新生成派生关系与导出包。CI 会检查数据文件是否与生成结果完全一致。

## 许可

代码 AGPL-3.0-or-later，内容 CC BY-SA 4.0，**数据 CC BY 4.0**——数据可以自由使用（含商用），只需标注来源。见仓库根目录的 `LICENSES.md`。
