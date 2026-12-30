"""v1.34 MCP server for Math Map — JSON-RPC 2.0 over stdio (standard library only).

Exposes the nine read-only tools of :mod:`mathmap.tools` to any MCP client
(Claude Desktop, Cursor, IDE agents, ...).  One tool per ``mathmap.tools``
endpoint; the JSON-Schema ``inputSchema`` is exactly ``list_tools()[i]["parameters"]``.

Wire protocol (MCP 2025-06-18, stdio transport):

* one JSON-RPC message per line on stdin / stdout, UTF-8, no embedded newlines;
* nothing but JSON-RPC messages is written to stdout (diagnostics go to stderr);
* server methods: ``initialize``, ``notifications/initialized`` (notification,
  no reply), ``ping``, ``tools/list``, ``tools/call``;
* ``tools/call`` returns the tool envelope as a single ``text`` content item
  (pretty JSON).  Argument / domain errors are **tool results** with
  ``isError: true`` (the envelope carries ``ok: false``); JSON-RPC errors are
  reserved for malformed requests, unknown methods / tools and bad params.

Run::

    python -m mathmap.mcp_server
    python -m mathmap.mcp_server --selftest

Client configuration (launch from the repository root, or install first)::

    {"mcpServers": {"math-map": {
        "command": "python", "args": ["-m", "mathmap.mcp_server"],
        "cwd": "<path to math-map repository>"}}}
"""
from __future__ import annotations

import json
import sys
from typing import Any, Callable, Iterable, TextIO

try:  # imported as a package: python -m mathmap.mcp_server
    from . import __version__
    from . import tools as T
except ImportError:  # launched by file path from any working directory (MCP client config)
    import pathlib as _pathlib
    sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent.parent))
    from mathmap import __version__  # noqa: E402
    from mathmap import tools as T  # noqa: E402

SERVER_NAME = "math-map"
SUPPORTED_PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")
LATEST_PROTOCOL = SUPPORTED_PROTOCOLS[0]

# JSON-RPC 2.0 reserved error codes
PARSE_ERROR = -32700
INVALID_REQUEST = -32600
METHOD_NOT_FOUND = -32601
INVALID_PARAMS = -32602
INTERNAL_ERROR = -32603

_TOOL_BY_NAME = {spec["name"]: spec for spec in T.list_tools()}


class RpcError(Exception):
    def __init__(self, code: int, message: str, data: Any = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.data = data


def _result(req_id: Any, result: dict) -> dict:
    return {"jsonrpc": "2.0", "id": req_id, "result": result}


def _error(req_id: Any, code: int, message: str, data: Any = None) -> dict:
    err: dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return {"jsonrpc": "2.0", "id": req_id, "error": err}


def _text_result(envelope: dict, is_error: bool = False) -> dict:
    payload = json.dumps(envelope, ensure_ascii=False, indent=2)
    return {"content": [{"type": "text", "text": payload}], "isError": is_error}


def _initialize(params: dict) -> dict:
    requested = params.get("protocolVersion") if isinstance(params, dict) else None
    negotiated = requested if requested in SUPPORTED_PROTOCOLS else LATEST_PROTOCOL
    return {
        "protocolVersion": negotiated,
        "capabilities": {"tools": {"listChanged": False}},
        "serverInfo": {"name": SERVER_NAME, "title": "Math Map", "version": __version__},
        "instructions": (
            "Math Map — a reviewed knowledge graph of mathematics (24 course cells, 216 definitions, "
            "38 placed results; 278 nodes, 539 confirmed relations). Use search_concepts to find a "
            "concept, get_concept for its statement and context, get_prerequisites / get_dependents / "
            "get_relations for structure, find_connection for paths between concepts, "
            "plan_learning_path for an ordered learning route, get_visualization for interactive demos, "
            "get_knowledge_point for a cell's knowledge points, worked examples and tier-1 exam drills. "
            "Every result is a JSON envelope {ok, tool, data_version, data, warnings, error}; "
            "warnings such as ambiguous / no_home / no_visualization / no_connection are meaningful "
            "and must be surfaced, not hidden. All tools are read-only and offline. Prefer permanent "
            "IDs (e.g. def_215) in follow-up calls."
        ),
    }


def _tools_list(params: dict) -> dict:
    return {"tools": [{"name": spec["name"], "description": spec["description"],
                       "inputSchema": spec["parameters"]} for spec in _TOOL_BY_NAME.values()]}


def _tools_call(params: dict) -> dict:
    if not isinstance(params, dict):
        raise RpcError(INVALID_PARAMS, "tools/call params must be an object")
    name = params.get("name")
    arguments = params.get("arguments")
    if not isinstance(name, str) or not name:
        raise RpcError(INVALID_PARAMS, "tools/call requires a tool name", {"name": name})
    if name not in _TOOL_BY_NAME:
        raise RpcError(INVALID_PARAMS, f"unknown tool: {name}",
                       {"available": list(_TOOL_BY_NAME)})
    if arguments is None:
        arguments = {}
    if not isinstance(arguments, dict):
        # JSON-RPC-level bad params: the tool layer only accepts objects
        envelope = T._error(name, "invalid_argument", "arguments must be a JSON object")
        return _text_result(envelope, is_error=True)
    envelope = T.call_tool(name, arguments)
    return _text_result(envelope, is_error=not envelope["ok"])


_METHODS: dict[str, Callable[[dict], dict]] = {
    "initialize": _initialize,
    "ping": lambda params: {},
    "tools/list": _tools_list,
    "tools/call": _tools_call,
}


def _handle_error(req_id: Any, code: int, message: str, data: Any = None) -> dict:
    return _error(req_id, code, message, data)


def handle_message(message: Any) -> dict | None:
    """Handle one decoded JSON-RPC message. Returns a response dict, or None
    for notifications (messages without an ``id``)."""
    if not isinstance(message, dict):
        return _error(None, INVALID_REQUEST, "message must be a JSON object")
    if message.get("jsonrpc") != "2.0":
        return _error(message.get("id"), INVALID_REQUEST, 'jsonrpc must be "2.0"')
    method = message.get("method")
    is_notification = "id" not in message
    if is_notification:
        # notifications (notifications/initialized, notifications/cancelled, ...) get no reply
        return None
    req_id = message.get("id")
    if isinstance(req_id, (dict, list)):
        return _error(None, INVALID_REQUEST, "id must be a string, number or null")
    if not isinstance(method, str) or not method:
        return _error(req_id, INVALID_REQUEST, "method must be a non-empty string")
    if method not in _METHODS:
        return _error(req_id, METHOD_NOT_FOUND, f"method not found: {method}",
                      {"supported": sorted(list(_METHODS) + ["notifications/initialized"])})
    params = message.get("params", {})
    if params is None:
        params = {}
    if not isinstance(params, dict):
        return _error(req_id, INVALID_PARAMS, "params must be an object")
    try:
        result = _METHODS[method](params)
    except RpcError as exc:
        return _error(req_id, exc.code, exc.message, exc.data)
    except Exception as exc:  # defensive: never crash the server loop
        return _error(req_id, INTERNAL_ERROR, f"internal error: {type(exc).__name__}: {exc}")
    return _result(req_id, result)


def handle_line(line: str) -> str | None:
    """Process one input line; return the response line (without newline) or None."""
    text = line.strip()
    if not text:
        return None
    try:
        message = json.loads(text)
    except json.JSONDecodeError as exc:
        return json.dumps(_error(None, PARSE_ERROR, f"parse error: {exc}"), ensure_ascii=False)
    # JSON-RPC batch (2025-03-26 and earlier allowed arrays; 2025-06-18 dropped them).
    # Answer each element in one array; notifications inside are dropped.
    if isinstance(message, list):
        if not message:
            return json.dumps(_error(None, INVALID_REQUEST, "empty batch"), ensure_ascii=False)
        replies = [r for r in (handle_message(item) for item in message) if r is not None]
        if not replies:
            return None
        return json.dumps(replies, ensure_ascii=False)
    reply = handle_message(message)
    if reply is None:
        return None
    return json.dumps(reply, ensure_ascii=False)


def _force_utf8(stream: TextIO) -> TextIO:
    """MCP mandates UTF-8 on the wire; on Windows the default stdio encoding is the
    ANSI code page (cp936 / cp1252), which mangles Chinese arguments from clients."""
    reconfigure = getattr(stream, "reconfigure", None)
    if reconfigure is not None:
        try:
            reconfigure(encoding="utf-8", errors="strict")
        except (ValueError, OSError):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass
    return stream


def serve(stdin: Iterable[str] | None = None,
          stdout: TextIO | None = None) -> int:
    """Read newline-delimited JSON-RPC from ``stdin`` and write replies to ``stdout``."""
    if stdin is None:
        stdin = _force_utf8(sys.stdin)
    if stdout is None:
        stdout = _force_utf8(sys.stdout)
    for raw in stdin:
        out = handle_line(raw)
        if out is not None:
            stdout.write(out + "\n")
            stdout.flush()
    return 0


def selftest() -> int:
    """Run a short in-process handshake; print a summary (used by docs/CI checks)."""
    messages = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": LATEST_PROTOCOL, "capabilities": {},
                    "clientInfo": {"name": "selftest", "version": "1"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
         "params": {"name": "plan_learning_path", "arguments": {"target": "def_216", "known": "高中"}}},
    ]
    replies = []
    for msg in messages:
        out = handle_line(json.dumps(msg, ensure_ascii=False))
        if out is not None:
            replies.append(json.loads(out))
    init, listed, called = replies
    tools = [t["name"] for t in listed["result"]["tools"]]
    env = json.loads(called["result"]["content"][0]["text"])
    print(json.dumps({
        "server": init["result"]["serverInfo"],
        "protocolVersion": init["result"]["protocolVersion"],
        "tools": tools,
        "called": called["result"]["content"][0]["type"],
        "tool_ok": env["ok"],
        "status": env["data"]["status"],
        "steps": [s["id"] for s in env["data"]["steps"]],
        "isError": called["result"]["isError"],
    }, ensure_ascii=False, indent=2))
    return 0 if (env["ok"] and len(tools) == 9) else 1


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if any(a in ("-h", "--help") for a in args):
        print(__doc__)
        return 0
    if "--selftest" in args:
        return selftest()
    if args:
        print(f"unknown argument: {args[0]} (use --help)", file=sys.stderr)
        return 2
    return serve()


if __name__ == "__main__":
    raise SystemExit(main())
