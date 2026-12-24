# v1.34 MCP 服务器报告（2026-12-24）

按 v1.33 收尾给出的「v1.34 接一个真实 AI 客户端」方向，把已经做好的 8 个只读工具通过 **Model Context Protocol（MCP）** 暴露出去。不新增数学内容、不引入第三方依赖、不改数据结构；数学口径与 v1.33 完全一致（216 定义 / 278 节点 / 525 关系 / 114 候选）。

## 1. 起始审计

| 项 | v1.33 状态 | v1.34 处置 |
|---|---|---|
| 工具调用 | `mathmap.tools.call_tool` + CLI，只能进程内或命令行用 | 加 MCP 协议适配层（stdio），任何 MCP 客户端可调 |
| 官方 SDK 互通 | 未验证 | 用 `@modelcontextprotocol/sdk` 1.32.3 真实客户端握手 + 调用 |
| 协议字段 | 无 `protocolVersion` / `capabilities` / `inputSchema` | 按 MCP 2025-06-18 输出 |
| 返回形状 | 工具信封 | `tools/call` 单 `text` 内容块包信封，`isError` 区分领域错误 |
| Windows 编码 | 未考虑 | 实测发现并修复（见 §4） |

## 2. 协议实现（`mathmap/mcp_server.py`，纯标准库）

- **传输**：stdio，一行一条 JSON-RPC 2.0、UTF-8、不嵌换行；stdout 只写 JSON-RPC，诊断走 stderr。
- **方法**：`initialize`（协商 `2025-06-18` / `2025-03-26` / `2024-11-05`；不支持时回落最新并回显；`capabilities.tools = {listChanged:false}`；`serverInfo = {name:"math-map", title:"Math Map", version:"1.34"}`；`instructions` 用中文说明 8 个工具与「警告必须展示」）、`notifications/initialized`（不回复）、`ping`、`tools/list`、`tools/call`。
- **工具映射**：`tools/list` 的 8 条 `name / description / inputSchema` 逐字取自 `mathmap.tools.list_tools()`（测试断言全等）；`tools/call` 把参数交给 `call_tool`，结果放进一个 `text` 内容块。
- **错误语义**：
  - JSON-RPC 层：`-32700` 解析失败、`-32600` 非法请求（`jsonrpc` 非 2.0 / 缺 `method` / 空批量）、`-32601` 未知方法、`-32602` 未知工具 / 缺 name / params 非对象；
  - 工具层：领域错误（`not_found` / `invalid_argument`）是**工具结果** `isError:true`，信封原样带出；`ambiguous`、`no_home`、`no_visualization`、`no_match`、`no_connection`、`partial_goals` 保持 `isError:false`（调用成功但有警告，客户端应展示）。
- **通知与批量**：无 `id` 的消息（含 `notifications/initialized`、`notifications/cancelled`）一律不回复；数组批量逐元素回复，混合通知时只回请求项。
- **命令行**：`python -m mathmap.mcp_server`、`--selftest`（进程内握手 + 一次 `plan_learning_path` 摘要）、`--help`（含客户端配置片段）。
- **客户端配置**：`{"mcpServers": {"math-map": {"command": "python", "args": ["-m", "mathmap.mcp_server"], "cwd": "<仓库根目录>"}}}`。

## 3. 互通验证

官方 SDK 1.32.3（装在 `_tools/mcp_smoke/`，**不是仓库依赖**）以 `StdioClientTransport` 启动本服务器，真实 MCP 客户端冒烟输出（`_tools/mcp_smoke/smoke_out.json`）：

| 检查 | 结果 |
|---|---|
| `getServerVersion()` | `{"name":"math-map","title":"Math Map","version":"1.34"}` |
| `listTools()` | 8 个工具，名称正确 |
| `search_concepts{向量空间,2}` | `["def_208","b_linalg"]` |
| `get_concept{def_215,en}` | `Linear map` |
| `plan_learning_path{def_216,高中}` | `complete`，步骤 `b_linsys → b_linalg`，概念 `def_215 → def_216` |
| `get_relations{def_215,requires}` | 15 条 |
| `find_connection{def_012→def_197}` | 距离 3 |
| `get_visualization{b_linalg}` | `["eigen"]` |
| `get_concept{量子纠缠}` | `isError:true`，`not_found` |
| `get_concept{勾股定理}` | `isError:false`，`ambiguous`，选中 `def_067` |
| `plan_learning_path{def_201}` | `isError:false`，`no_home` |
| 未知工具 `no_such_tool` | 协议错误 `-32602` |

## 4. 实测发现并修复的 Windows 编码缺陷

真实 SDK 客户端第一次调用 `plan_learning_path{known:"高中"}` 失败：Windows 的 Python stdio 默认用 ANSI 代码页（本机 cp936），客户端按协议写 UTF-8 的「高中」到服务器 stdin 后被解成乱码 → `unknown known stage or node`。MCP 规范要求 UTF-8，修复：`serve()` 在读写前对 stdin/stdout 调 `reconfigure(encoding="utf-8")`（不支持时退到 `errors="replace"`）。回归测试 `test_utf8_on_wire_even_with_ansi_stdio_encoding` 用 `PYTHONIOENCODING=cp1252` 强制 ANSI 编码启动，断言中文参数与中文返回均为正确 UTF-8。修复后 SDK 冒烟恢复通过。

## 5. 测试与验收

| 检查 | 结果 |
|---|---|
| `python -m unittest discover -s tests` | **70 项通过**（原 55 + 新增 `tests/test_mcp.py` 15） |
| `python sync_defs.py --check` | 216/216 |
| `node verify_closure.js` | PASS |
| `python -m mathmap.mcp_server --selftest` | 8 工具、协议 2025-06-18、路径 `complete`、`isError=false` |
| 单文件 | `数学地图_v1.34.html`（2147 KB） |
| 无头 Chrome | 标题 v1.34；278 节点 / 532 边；556 路径 + 8 检索与工具层 0 差异；路径弹层/面板正常；英文模式无 CJK；0 异常 |
| `audit_demos.js` | 159 演示 0 异常 0 空白 |
| `audit_canvas_en.js` | 672 条文本 CJK 0 |

## 6. 未做与下一步

- 未做 HTTP（Streamable HTTP）传输，仅 stdio（本地客户端够用；托管给远端 AI 平台是 v1.35 的事）。
- 未做 MCP `resources` / `prompts`：本版只有 `tools` 能力；工具已足够回答问题，资源和提示词留给后续按真实使用再定。
- 未注册到任何具体客户端配置；用户按 README 的 JSON 片段自行添加即可。
- 未 push / Release / Zenodo；`assets/og.png` 未重绘。
