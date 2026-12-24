# v1.35 MCP Streamable HTTP 传输报告（2026-12-24）

按上一轮给出的两个方向中的第 2 项，把 v1.34 的 stdio MCP 服务器扩成 **MCP Streamable HTTP** 传输，让远端 AI 平台也能调用同一套 8 个只读工具。不改任何数学内容、不新增依赖、不改数据结构；数据口径仍为 216 定义 / 278 节点 / 525 关系 / 114 候选（104 转正 / 7 暂缓 / 3 退回）。

## 1. 为什么需要这一层

v1.34 的 stdio 服务器只能被同一台机器上的客户端启动。要给「远端 AI 平台」用，必须有 HTTP 入口：MCP 2025-06-18 把 **Streamable HTTP** 定为标准远程传输（单端点、POST 收发 JSON-RPC、GET 可选开 SSE 流、DELETE 可选结束会话）。

## 2. 实现（`mathmap/http_server.py`，纯标准库）

- **端点**：`POST /mcp`（默认路径）接收 JSON-RPC 2.0：
  - 请求 → `200` + `Content-Type: application/json; charset=utf-8` 的 JSON-RPC 响应；
  - 通知（无 `id`）或纯响应体 → `202 Accepted`，无正文；
  - 批量数组 → 200，逐元素响应；空批量 → `-32600`；
  - 非法 JSON → 200 + `-32700`（协议层错误按 JSON-RPC 约定回在 body 里）；
  - `GET /mcp`、`DELETE /mcp` → `405`，`Allow: POST`（本服务器不提供服务端发起的流，也没有会话可删；规范允许）；
  - `GET /healthz` → `200`，公开就绪探针（`service` / `version` / `transport` / `tools`）。
- **复用同一处理核心**：`mcp_server.handle_message`，不重复实现工具分发；因此 HTTP 与 stdio 的 `tools/list`、`tools/call`、错误码、警告语义完全相同（有测试断言两种传输返回的工具信封逐字节相等）。
- **托管防护**（对外暴露需要的几道闸）：
  | 项 | 行为 |
  |---|---|
  | 绑定地址 | 默认 `127.0.0.1`；`--host` 非回环且无 token 时拒绝启动（退出码 2） |
  | Bearer token | `--token` 或 `MATHMAP_HTTP_TOKEN`；除 `/healthz` 外所有请求都校验，失败 `401` + `WWW-Authenticate: Bearer` |
  | Host | 回环绑定时 `Host` 必须是本机回环（`127.0.0.1` / `localhost` / `127.*`），否则 `403`（防 DNS rebinding） |
  | Origin | 只有本机来源或 `--allow-origin` 白名单才接受（否则 `403`），接受时回显 CORS 头、`OPTIONS` 预检 `204` |
  | 协议版本头 | `MCP-Protocol-Version` 若出现必须是 `2025-06-18` / `2025-03-26` / `2024-11-05`，否则 `400`；缺省容忍（旧客户端） |
  | Content-Type / Accept | 必须 `application/json`（`415`）；`Accept` 必须接受 JSON 或 SSE（`406`），`*/*` 或缺省放行 |
  | 请求体 | 上限 1 MiB（`413` 并关闭连接）；支持 `Transfer-Encoding: chunked` |
- **命令行**：`python -m mathmap.http_server [--host] [--port] [--token] [--allow-origin URL ...] [--selftest]`；启动后在 stdout 打一行 JSON（`listening` / `port` / `version` / `token_required`），之后请求日志只写 stderr。

## 3. 真实 SDK 互通时发现并修掉的两个问题

用官方 `@modelcontextprotocol/sdk` 1.32.3 的 `StreamableHTTPClientTransport` 连接时暴露：

1. **chunked 请求体**：SDK 发的是 `Transfer-Encoding: chunked` 而没有 `Content-Length`，原实现按 `Content-Length` 读长度=0 → `400`。修复：新增 `_read_body()`，支持 chunked 解码（含大小上限、截断检测）。
2. **先鉴权后读体导致 keep-alive 错位**：SDK 把带 token 的连接复用，第一次无 token 请求被 `401` 拒绝时请求体没被读走，残余字节被 `BaseHTTPRequestHandler` 当成下一条请求行 → `501 Unsupported method ('{"method":...')`。修复：`do_POST` 先完整读请求体再做权限/路径/内容类型校验。

另外：SDK 客户端初始化发送 `protocolVersion: "2025-11-25"`，服务器按既有协商逻辑回落到 `2025-06-18`，SDK 接受并继续（说明协商逻辑正确）。

修复后 SDK 真实客户端完整通过：无 token → 401；带 token → 握手、`listTools` 8 个、`search_concepts`、`get_concept(en)`、`plan_learning_path{def_216, 高中}` → `complete`（`b_linsys → b_linalg` + 概念 `def_215 → def_216`）、`get_relations` 15、`find_connection` 3、`get_visualization` `eigen`、`量子纠缠` → `isError:true/not_found`、`勾股定理` → `ambiguous` 非错误、`def_201` → `no_home` 非错误。

## 4. 测试与验收

| 检查 | 结果 |
|---|---|
| `python -m unittest discover -s tests` | **95 项通过**（原 70 + 新增 `tests/test_http.py` 25） |
| `python sync_defs.py --check` | 216/216 |
| `node verify_closure.js` | PASS |
| `python -m mathmap.http_server --selftest --port 0` | 200/202/200；8 工具；路径 `complete`；`/healthz` ok |
| 单文件 `数学地图_v1.35.html`（2147 KB）无头 Chrome | 标题 v1.35；278 节点 / 532 边；556 路径 + 8 检索与工具层 0 差异；0 异常 |
| `audit_demos.js` / `audit_canvas_en.js` | 159 演示 0 异常 0 空白；672 文本 CJK 0 |

`tests/test_http.py` 覆盖：健康检查、初始化字段与版本回落、通知 202、`tools/list` 与 `list_tools()` 全等、中文参数往返、8 工具全量、领域错误 vs 协议错误、未知方法/工具、批量数组、空批量、GET/DELETE 405、未知路径 404、尾斜杠与 `charset` 参数、Content-Type/Accept 校验、协议头校验、Host/Origin 拒绝与回显、白名单、Bearer 全端点、chunked 请求体、413 超限、12 路并发、HTTP↔stdio 信封逐字节相等、`--selftest`、`--help`、非回环无 token 拒绝启动。

## 5. 边界与下一步

- 未做鉴权体系建设（只有单一共享 Bearer token，没有多租户/逐用户配额/审计日志）；对外托管前需要放在反向代理（HTTPS 终止、速率限制）或再加一层。
- 未实现服务端主动发起的 SSE 流（GET 回 405）；我们的工具全部是一次请求-响应的短调用，无长任务，不存在需要流式推送的场景。
- 未部署到公网主机；`--host 0.0.0.0 --token ...` 的命令已可用但需要用户自己的服务器与域名。
- 未 push / Release / Zenodo；`assets/og.png` 未重绘。
