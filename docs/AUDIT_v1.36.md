# v1.36 一行配置接入任意 MCP 客户端报告（2026-12-24）

v1.34/35 给了 MCP 的 stdio 与 Streamable HTTP 两个服务器，但启动方式写成 `python -m mathmap.mcp_server`，需要 `cwd` 在仓库或先 `pip install`。真实 MCP 客户端的配置是**指向一个脚本文件**的，用户的 WorkBuddy 配置里也是同类条目（`quantclass` 用 `command: qc.exe, args: ["mcp"]`）。v1.36 只做一件事：让服务器按文件路径从任意目录启动，把「贴一行配置」的门槛降到零。

## 1. 改动（3 个文件）

| 文件 | 改动 |
|---|---|
| `mathmap/mcp_server.py` | 包内相对导入失败时（脚本被直接执行、无父包上下文），把仓库根插入 `sys.path` 再以 `mathmap` 包导入 `__version__` / `tools`；`python -m` 路径行为不变 |
| `mathmap/http_server.py` | 同样的兜底，导入 `mcp_server` 也兼容按文件启动 |
| `tests/test_mcp.py` / `tests/test_http.py` | 各加 1 项：以**临时空目录为 cwd** 直接执行脚本文件，stdio 完成 `initialize` 握手、HTTP `--selftest` 通过 |

## 2. 验证

| 检查 | 结果 |
|---|---|
| `python -m unittest discover -s tests` | **97 项通过**（95 + 2） |
| `python -m mathmap.mcp_server --selftest` | 8 工具、1.36 |
| 按文件路径 + 任意 cwd（Node 官方 SDK 客户端） | `connected`，`serverInfo={name:"math-map",version:"1.36"}`，`tools: 8` |
| 用 WorkBuddy `~/.workbuddy/mcp.json` 里的**原样** command/args 启动 | 同上，且 `plan_learning_path{def_216, 高中}` → `complete`，`b_linsys → b_linalg`，概念 `def_215 → def_216` |
| 单文件 `数学地图_v1.36.html`（2147 KB）无头 Chrome | 标题 v1.36；556 路径 + 8 检索与工具层 0 差异；0 异常 |
| `node verify_closure.js` | PASS |

## 3. 本机真实接入（已写入，需用户批准/重启后生效）

- 文件：`C:\Users\Administrator\.workbuddy\mcp.json`（先备份为 `mcp.json.bak.20261224`），与既有 `quantclass` 并列新增：

```json
"math-map": {
  "command": "C:\\Users\\Administrator\\.workbuddy\\binaries\\python\\versions\\3.13.12\\python.exe",
  "args": ["C:\\Users\\Administrator\\WorkBuddy\\2026-10-22-19-03-23\\math-map\\mathmap\\mcp_server.py"]
}
```

- **未做的事**：没有重启 WorkBuddy、没有写 `mcp-approvals.json`（那是客户端自己的状态文件，按规则应走界面里的批准流程）；WorkBuddy 读 `mcp.json` 后会在连接器管理页出现 `math-map` 条目，点击信任/启用才会进入工具列表。这个客户端侧的生效与否需要用户在 UI 里确认。

## 4. 「真实提问」走查（SDK 客户端模拟 AI 按 instructions 自主调用）

| 用户问题 | 调用链 | 结果 |
|---|---|---|
| 高中毕业想理解线性同构 | `plan_learning_path{线性同构, 高中}` | `complete`：`b_linsys → b_linalg` + 概念 `def_215 → def_216`；带 `requires_closure` 警告 |
| 查「勾股定理」 | `search_concepts` → `get_concept` | 3 个同名节点（cell / result / definition）分列；`get_concept` 返回 `def_067` + `ambiguous` 警告 `alternatives:["res_001"]`，`isError:false` |
| 查「量子纠缠」 | `get_concept` | `isError:true`，`not_found`，`suggestions:[]` |
| 导出代数几何有路径吗 | `plan_learning_path{def_201}` | `status:no_home`、`path_available:false`、`no_home` 警告、`isError:false`，不编造步骤 |
| 矩阵与 Clifford 代数怎么连 | `find_connection{def_012, def_197}` | 3 步：`def_012 → b_linalg → def_011 → def_197` |
| 线性映射能看什么演示 | `get_visualization{def_215}` | `j_func:linearfn`、`b_linalg:eigen` |
| 英文提问 | `plan_learning_path{linear isomorphism, high school, en}` | 步骤名全英文，无 CJK |

结论：在「AI 只拿到工具清单 + 一句自然语言」的条件下，8 个工具能组合出完整的回答链，且缺口/歧义/未知都能如实体现在返回值里而不是编造。

## 5. 边界

- `mcp-approvals.json` 与客户端是否把 `math-map` 显示出来，取决于 WorkBuddy 的加载与用户批准；本版只负责「配置正确 + 服务器能被该配置启动并应答」。
- 未做：把 `mcp.json` 的路径改成相对/可移植（目前是绝对路径，换机器需改）；未 push / Release / Zenodo。
- 仓库里 `docs/对照_外来math-map.zip_2026-12-24.md` 是外部对照记录（非本次改动），未纳入本次提交。
