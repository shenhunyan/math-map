"""v1.35 MCP Streamable HTTP transport for Math Map (standard library only).

A small HTTP front door for the same eight tools as ``mathmap.mcp_server``
(stdio).  Implements the *Streamable HTTP* transport of MCP 2025-06-18 in its
stateless single-endpoint form:

* one endpoint, default ``POST/GET/DELETE /mcp``;
* JSON-RPC 2.0 message in the request body; request -> ``200`` with
  ``Content-Type: application/json`` holding the JSON-RPC response; a
  notification (no ``id``) or a response-only body -> ``202 Accepted`` with no
  body; ``GET`` -> ``405`` (this server never opens server-initiated streams);
  ``DELETE`` -> ``405`` (no sessions to terminate);
* ``Accept`` must permit ``application/json`` or ``text/event-stream``
  (``*/*`` and a missing header are accepted);
* ``Origin``: when present it must be an allowed origin (this host's own
  origins plus ``--allow-origin``), otherwise ``403`` — DNS-rebinding guard;
* ``MCP-Protocol-Version``: when present it must be supported, otherwise
  ``400``; a missing header is tolerated (older clients);
* optional bearer token (``--token`` or ``MATHMAP_HTTP_TOKEN``): when set,
  every endpoint except ``/healthz`` requires ``Authorization: Bearer <token>``,
  otherwise ``401`` with ``WWW-Authenticate: Bearer``;
* binds ``127.0.0.1`` by default; a non-loopback ``--host`` without a token is
  refused at startup.

Run::

    python -m mathmap.http_server                       # 127.0.0.1:8765
    python -m mathmap.http_server --port 9000 --token s3cret
    python -m mathmap.http_server --port 0 --selftest

The server prints one JSON line on startup (``{"listening": "...", "port": N,
"token_required": bool}``) to stdout, then logs requests to stderr only.
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import sys
import threading
import urllib.error
import urllib.request
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import urlsplit

try:  # imported as a package: python -m mathmap.http_server
    from . import __version__
    from . import mcp_server as M
except ImportError:  # launched by file path from any working directory
    import pathlib as _pathlib
    sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent.parent))
    from mathmap import __version__  # noqa: E402
    from mathmap import mcp_server as M  # noqa: E402

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765
MCP_PATH = "/mcp"
HEALTH_PATH = "/healthz"
MAX_BODY_BYTES = 1 << 20  # 1 MiB is plenty for one JSON-RPC message
ACCEPT_JSON = "application/json"
ACCEPT_SSE = "text/event-stream"


def _is_loopback(host: str) -> bool:
    if host in ("localhost", "::1"):
        return True
    try:
        return socket.inet_aton(host)[0] == 127
    except OSError:
        return False


def _host_is_loopback_name(host: str) -> bool:
    """True when a Host header names this machine's loopback interface."""
    host = (host or "").strip().lower()
    if not host:
        return False
    if host.startswith("["):
        return host in ("[::1]",) or host.startswith("[::1]:")
    name, _, port = host.partition(":")
    if port and not port.isdigit():
        return False
    return name in ("localhost", "127.0.0.1", "::1") or (name.startswith("127.") and len(name.split(".")) == 4)


class _Payload:
    """Parsed request body ready for mcp_server.handle_message."""

    def __init__(self, raw: bytes):
        self.error: dict | None = None
        self.messages: list[Any] = []
        self.is_batch = False
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            self.error = M._error(None, M.PARSE_ERROR, f"invalid UTF-8: {exc}")
            return
        if not text.strip():
            self.error = M._error(None, M.PARSE_ERROR, "empty request body")
            return
        try:
            obj = json.loads(text)
        except json.JSONDecodeError as exc:
            self.error = M._error(None, M.PARSE_ERROR, f"parse error: {exc}")
            return
        if isinstance(obj, list):
            if not obj:
                self.error = M._error(None, M.INVALID_REQUEST, "empty batch")
                return
            self.is_batch = True
            self.messages = obj
        else:
            self.messages = [obj]


def _process_payload(raw: bytes) -> tuple[int, Any | None]:
    """Return (HTTP status, JSON body or None). 202 means 'accepted, no body'."""
    payload = _Payload(raw)
    if payload.error is not None:
        return HTTPStatus.OK, payload.error
    replies = [r for r in (M.handle_message(m) for m in payload.messages) if r is not None]
    if not replies:
        return HTTPStatus.ACCEPTED, None
    if payload.is_batch:
        return HTTPStatus.OK, replies
    return HTTPStatus.OK, replies[0]


class MathMapHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address: tuple[str, int], token: str | None = None,
                 allowed_origins: set[str] | None = None, path: str = MCP_PATH):
        self.token = token or None
        self.allowed_origins = {o.rstrip("/") for o in (allowed_origins or set())}
        self.mcp_path = path
        self._bind_host = address[0]
        super().__init__(address, _Handler)
        self.port = self.server_address[1]   # resolved port (address[1] may be 0)


class _Handler(BaseHTTPRequestHandler):
    server_version = "MathMapMCP/" + __version__
    protocol_version = "HTTP/1.1"

    # -- logging: stderr only, never leaks the token
    def log_message(self, fmt: str, *args: Any) -> None:  # noqa: D401
        sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))

    # -- helpers ---------------------------------------------------------
    def _send(self, status: int, body: Any | None = None,
              content_type: str = ACCEPT_JSON,
              extra_headers: dict[str, str] | None = None) -> None:
        data = b"" if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(int(status))
        if body is not None:
            self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        origin = self.headers.get("Origin")
        if origin and self._origin_allowed(origin):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Headers",
                             "Content-Type, Accept, Authorization, MCP-Protocol-Version")
            self.send_header("Access-Control-Allow-Methods", "POST, GET, DELETE, OPTIONS")
        for key, value in (extra_headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        if data:
            self.wfile.write(data)

    def _origin_allowed(self, origin: str) -> bool:
        srv: MathMapHTTPServer = self.server  # type: ignore[assignment]
        origin = origin.rstrip("/")
        if origin in srv.allowed_origins:
            return True
        try:
            parts = urlsplit(origin)
        except ValueError:
            return False
        if parts.scheme != "http":
            return False
        host = (parts.hostname or "").lower()
        port = parts.port or 80
        return _is_loopback(host) and port == srv.port

    def _host_ok(self) -> bool:
        srv: MathMapHTTPServer = self.server  # type: ignore[assignment]
        if not _is_loopback(srv._bind_host):
            return True  # operator deliberately bound a network interface
        return _host_is_loopback_name(self.headers.get("Host", ""))

    def _auth_ok(self) -> bool:
        srv: MathMapHTTPServer = self.server  # type: ignore[assignment]
        if not srv.token:
            return True
        header = self.headers.get("Authorization", "")
        scheme, _, value = header.partition(" ")
        return scheme.lower() == "bearer" and value.strip() == srv.token

    def _path_ok(self) -> bool:
        srv: MathMapHTTPServer = self.server  # type: ignore[assignment]
        return urlsplit(self.path).path in (srv.mcp_path, srv.mcp_path + "/")

    # -- methods ---------------------------------------------------------
    def do_OPTIONS(self) -> None:  # noqa: N802
        origin = self.headers.get("Origin", "")
        if origin and self._origin_allowed(origin):
            self.send_response(int(HTTPStatus.NO_CONTENT))
            self.send_header("Content-Length", "0")
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Headers",
                             "Content-Type, Accept, Authorization, MCP-Protocol-Version")
            self.send_header("Access-Control-Allow-Methods", "POST, GET, DELETE, OPTIONS")
            self.end_headers()
        else:
            self._send(HTTPStatus.FORBIDDEN, M._error(
                None, M.INVALID_REQUEST, "CORS origin not allowed for this server"))

    def do_GET(self) -> None:  # noqa: N802
        path = urlsplit(self.path).path
        if path == HEALTH_PATH:
            self._send(HTTPStatus.OK, {"ok": True, "service": "math-map", "version": __version__,
                                       "transport": "streamable-http", "tools": len(M._TOOL_BY_NAME)})
            return
        if not self._guard():
            return
        if not self._path_ok():
            self._send(HTTPStatus.NOT_FOUND, M._error(None, M.INVALID_REQUEST, "unknown path"))
            return
        # No server-initiated SSE stream is offered: 405 is the spec-blessed answer.
        self._send(HTTPStatus.METHOD_NOT_ALLOWED, M._error(
            None, M.INVALID_REQUEST,
            "GET on the MCP endpoint is not offered (no server-initiated stream); use POST"),
            extra_headers={"Allow": "POST"})

    def do_DELETE(self) -> None:  # noqa: N802
        if not self._guard():
            return
        if not self._path_ok():
            self._send(HTTPStatus.NOT_FOUND, M._error(None, M.INVALID_REQUEST, "unknown path"))
            return
        self._send(HTTPStatus.METHOD_NOT_ALLOWED, M._error(
            None, M.INVALID_REQUEST, "stateless server: no session to delete"),
            extra_headers={"Allow": "POST"})

    def do_POST(self) -> None:  # noqa: N802
        # Read the request body FIRST so that rejected requests do not leave
        # unread bytes on a keep-alive connection (which would be parsed as a
        # bogus next request line).
        raw, body_error = self._read_body()
        if not self._guard():
            return
        if not self._path_ok():
            self._send(HTTPStatus.NOT_FOUND, M._error(None, M.INVALID_REQUEST, "unknown path"))
            return
        ctype = (self.headers.get("Content-Type") or "").split(";", 1)[0].strip().lower()
        if ctype != ACCEPT_JSON:
            self._send(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, M._error(
                None, M.INVALID_REQUEST, "Content-Type must be application/json"))
            return
        accept = (self.headers.get("Accept") or "").lower()
        if accept and "*/*" not in accept and ACCEPT_JSON not in accept and ACCEPT_SSE not in accept:
            self._send(HTTPStatus.NOT_ACCEPTABLE, M._error(
                None, M.INVALID_REQUEST,
                "Accept must include application/json or text/event-stream"))
            return
        if body_error is not None:
            status, message = body_error
            self._send(status, M._error(None, M.INVALID_REQUEST, message))
            return
        assert raw is not None
        status, body = _process_payload(raw)
        if body is None:
            self._send(status, None)
            return
        self._send(status, body)

    def _parse_error(self, msg: str) -> dict:
        return M._error(None, M.PARSE_ERROR, msg)

    def _read_body(self) -> tuple[bytes | None, tuple[int, str] | None]:
        """Return (raw_bytes, None) or (None, (http_status, message))."""
        te = (self.headers.get("Transfer-Encoding") or "").lower()
        if "chunked" in te:
            try:
                raw = self._read_chunked_bytes()
            except ValueError as exc:
                return None, (HTTPStatus.BAD_REQUEST, str(exc))
            return raw, None
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return None, (HTTPStatus.BAD_REQUEST, "bad Content-Length")
        if length <= 0:
            return b"", None
        if length > MAX_BODY_BYTES:
            self.close_connection = True
            return None, (HTTPStatus.REQUEST_ENTITY_TOO_LARGE, f"body exceeds {MAX_BODY_BYTES} bytes")
        return self.rfile.read(length), None

    def _read_chunked_bytes(self) -> bytes:
        chunks: list[bytes] = []
        total = 0
        while True:
            line = self.rfile.readline(65536)
            if not line:
                raise ValueError("truncated chunked body")
            size_text = line.split(b";", 1)[0].strip()
            try:
                size = int(size_text, 16)
            except ValueError:
                raise ValueError("bad chunk size") from None
            if size == 0:
                while True:
                    trailer = self.rfile.readline(65536)
                    if not trailer or trailer in (b"\r\n", b"\n"):
                        break
                break
            total += size
            if total > MAX_BODY_BYTES:
                self.close_connection = True
                raise ValueError(f"body exceeds {MAX_BODY_BYTES} bytes")
            chunks.append(self.rfile.read(size))
            self.rfile.read(2)  # trailing CRLF after each chunk
        return b"".join(chunks)

    def _guard(self) -> bool:
        """Run the cross-cutting checks shared by GET / DELETE / POST."""
        if not self._host_ok():
            self._send(HTTPStatus.FORBIDDEN, M._error(None, M.INVALID_REQUEST, "host not allowed"))
            return False
        origin = self.headers.get("Origin")
        srv: MathMapHTTPServer = self.server  # type: ignore[assignment]
        if origin and srv.allowed_origins and not self._origin_allowed(origin):
            self._send(HTTPStatus.FORBIDDEN, M._error(None, M.INVALID_REQUEST, "origin not allowed"))
            return False
        if origin and not srv.allowed_origins:
            # No CORS configured: still reject obviously foreign browser origins,
            # but keep local tools (no Origin header) working.
            if not self._origin_allowed(origin):
                self._send(HTTPStatus.FORBIDDEN, M._error(None, M.INVALID_REQUEST, "origin not allowed"))
                return False
        if not self._auth_ok():
            self._send(HTTPStatus.UNAUTHORIZED,
                       M._error(None, M.INVALID_REQUEST, "missing or invalid bearer token"),
                       extra_headers={"WWW-Authenticate": 'Bearer realm="math-map"'})
            return False
        proto = self.headers.get("MCP-Protocol-Version")
        if proto and proto not in M.SUPPORTED_PROTOCOLS:
            self._send(HTTPStatus.BAD_REQUEST, M._error(
                None, M.INVALID_REQUEST,
                f"unsupported MCP-Protocol-Version: {proto}", {"supported": list(M.SUPPORTED_PROTOCOLS)}))
            return False
        return True


def make_server(host: str = DEFAULT_HOST, port: int = DEFAULT_PORT,
                token: str | None = None, allowed_origins: set[str] | None = None) -> MathMapHTTPServer:
    return MathMapHTTPServer((host, port), token=token, allowed_origins=allowed_origins)


def selftest(host: str = DEFAULT_HOST, port: int = 0) -> int:
    """Start a temporary server, exercise initialize + tools/list + tools/call over real HTTP."""
    srv = make_server(host, port)
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    base = f"http://{host}:{srv.server_address[1]}"
    try:
        def post(message: Any) -> tuple[int, Any]:
            data = json.dumps(message, ensure_ascii=False).encode("utf-8")
            req = urllib.request.Request(base + MCP_PATH, data=data, method="POST",
                                         headers={"Content-Type": "application/json",
                                                  "Accept": "application/json, text/event-stream",
                                                  "MCP-Protocol-Version": M.LATEST_PROTOCOL})
            try:
                with urllib.request.urlopen(req, timeout=20) as resp:
                    body = resp.read().decode("utf-8")
                    return resp.status, (json.loads(body) if body else None)
            except urllib.error.HTTPError as exc:
                body = exc.read().decode("utf-8")
                return exc.code, (json.loads(body) if body else None)

        st_init, init = post({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                              "params": {"protocolVersion": M.LATEST_PROTOCOL, "capabilities": {},
                                         "clientInfo": {"name": "http-selftest", "version": "1"}}})
        st_note, note = post({"jsonrpc": "2.0", "method": "notifications/initialized"})
        st_list, listed = post({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        st_call, called = post({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                                "params": {"name": "plan_learning_path",
                                           "arguments": {"target": "def_216", "known": "高中"}}})
        env = json.loads(called["result"]["content"][0]["text"])
        with urllib.request.urlopen(base + HEALTH_PATH, timeout=10) as resp:
            health = json.loads(resp.read().decode("utf-8"))
        summary = {
            "listening": base + MCP_PATH, "version": __version__,
            "initialize": st_init, "notification_status": st_note,
            "tools": [t["name"] for t in listed["result"]["tools"]],
            "call_status": st_call, "tool_ok": env["ok"],
            "status": env["data"]["status"],
            "steps": [s["id"] for s in env["data"]["steps"]],
            "health": health,
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0 if (st_init == 200 and st_note == 202 and env["ok"] and len(summary["tools"]) == 8) else 1
    finally:
        srv.shutdown()
        srv.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m mathmap.http_server",
        description="MCP Streamable HTTP transport for Math Map (8 read-only tools).")
    parser.add_argument("--host", default=DEFAULT_HOST, help="bind address (default 127.0.0.1)")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="port (0 = ephemeral)")
    parser.add_argument("--token", default=os.environ.get("MATHMAP_HTTP_TOKEN"),
                        help="require Authorization: Bearer <token> (or env MATHMAP_HTTP_TOKEN)")
    parser.add_argument("--allow-origin", action="append", default=[],
                        help="extra allowed Origin (repeatable), e.g. https://docs.example.com")
    parser.add_argument("--selftest", action="store_true",
                        help="start a temporary server, run initialize/tools/list/tools/call, exit")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest(args.host, args.port)
    if not _is_loopback(args.host) and not args.token:
        print("refusing to bind a non-loopback address without --token / MATHMAP_HTTP_TOKEN",
              file=sys.stderr)
        return 2
    origins = {o.rstrip("/") for o in args.allow_origin if o.strip()}
    srv = make_server(args.host, args.port, token=args.token, allowed_origins=origins)
    port = srv.server_address[1]
    base = f"http://{args.host}:{port}"
    print(json.dumps({"listening": base + MCP_PATH, "port": port, "version": __version__,
                      "token_required": bool(args.token)}, ensure_ascii=False), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
