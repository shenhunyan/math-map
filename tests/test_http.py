"""v1.35 Streamable HTTP transport tests (standard library only).

Starts ``mathmap.http_server`` in-process on an ephemeral loopback port and
drives it with ``http.client`` — the same wire a remote MCP client sees.
"""
from __future__ import annotations

import http.client
import json
import subprocess
import sys
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TOOLS = ("search_concepts", "get_concept", "get_prerequisites", "get_dependents",
         "get_relations", "find_connection", "plan_learning_path", "get_visualization", "get_knowledge_point")
MCP = "/mcp"


class _Server:
    def __init__(self, token: str | None = None, allowed_origins: set[str] | None = None):
        from mathmap.http_server import make_server
        self.srv = make_server("127.0.0.1", 0, token=token, allowed_origins=allowed_origins)
        self.port = self.srv.server_address[1]
        self.thread = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.thread.start()

    def request(self, method: str, path: str = MCP, body=None, headers: dict | None = None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=15)
        h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
        if headers:
            h.update(headers)
        data = body if isinstance(body, (bytes, str)) or body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
        conn.request(method, path, body=data, headers=h)
        resp = conn.getresponse()
        raw = resp.read()
        status, hdrs = resp.status, {k.lower(): v for k, v in resp.getheaders()}
        conn.close()
        return status, hdrs, raw

    def rpc(self, message, headers: dict | None = None, path: str = MCP):
        status, hdrs, raw = self.request("POST", path, message, headers)
        parsed = json.loads(raw.decode("utf-8")) if raw else None
        return status, hdrs, parsed

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


class HttpTransportTests(unittest.TestCase):
    def setUp(self):
        self.api = _Server()
        self.version = json.loads((ROOT / "data" / "search.json").read_text(encoding="utf-8"))["_meta"]["version"]

    def tearDown(self):
        self.api.close()

    # -- basics -----------------------------------------------------------
    def test_health_endpoint_is_open_and_reports_tool_count(self):
        status, hdrs, raw = self.api.request("GET", "/healthz", None, {"Accept": "application/json"})
        self.assertEqual(status, 200)
        self.assertIn("application/json", hdrs["content-type"])
        body = json.loads(raw)
        self.assertEqual(body["service"], "math-map")
        self.assertEqual(body["version"], self.version)
        self.assertEqual(body["transport"], "streamable-http")
        self.assertEqual(body["tools"], 9)

    def test_initialize_negotiation_and_server_info(self):
        status, hdrs, reply = self.api.rpc({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "unittest-http", "version": "1"}}})
        self.assertEqual(status, 200)
        self.assertEqual(hdrs["content-type"], "application/json; charset=utf-8")
        result = reply["result"]
        self.assertEqual(reply["id"], 1)
        self.assertEqual(result["protocolVersion"], "2025-06-18")
        self.assertEqual(result["serverInfo"]["name"], "math-map")
        self.assertEqual(result["serverInfo"]["version"], self.version)
        self.assertEqual(result["capabilities"]["tools"], {"listChanged": False})
        self.assertIn("instructions", result)
        # a newer client version (2025-11-25) is negotiated down to 2025-06-18
        _, _, newer = self.api.rpc({"jsonrpc": "2.0", "id": 2, "method": "initialize",
                                    "params": {"protocolVersion": "2025-11-25", "capabilities": {},
                                               "clientInfo": {"name": "x", "version": "1"}}})
        self.assertEqual(newer["result"]["protocolVersion"], "2025-06-18")

    def test_notification_gets_202_without_body(self):
        status, _, raw = self.api.request("POST", MCP, {"jsonrpc": "2.0", "method": "notifications/initialized"})
        self.assertEqual(status, 202)
        self.assertEqual(raw, b"")
        # notifications/cancelled and any unknown notification are accepted the same way
        for method in ("notifications/cancelled", "notifications/progress", "notifications/whatever"):
            st, _, body = self.api.request("POST", MCP, {"jsonrpc": "2.0", "method": method, "params": {}})
            self.assertEqual((st, body), (202, b""), method)

    def test_tools_list_matches_tool_layer(self):
        status, _, reply = self.api.rpc({"jsonrpc": "2.0", "id": 7, "method": "tools/list"})
        self.assertEqual(status, 200)
        tools = reply["result"]["tools"]
        self.assertEqual([t["name"] for t in tools], list(TOOLS))
        from mathmap.tools import list_tools
        specs = {s["name"]: s for s in list_tools()}
        for t in tools:
            self.assertEqual(t["inputSchema"], specs[t["name"]]["parameters"])
            self.assertTrue(t["description"])

    def test_ping_and_chinese_roundtrip_over_http(self):
        status, _, pong = self.api.rpc({"jsonrpc": "2.0", "id": "p", "method": "ping"})
        self.assertEqual((status, pong["result"]), (200, {}))
        status, _, reply = self.api.rpc({
            "jsonrpc": "2.0", "id": 9, "method": "tools/call",
            "params": {"name": "plan_learning_path", "arguments": {"target": "def_216", "known": "高中"}}})
        self.assertEqual(status, 200)
        self.assertFalse(reply["result"]["isError"])
        env = json.loads(reply["result"]["content"][0]["text"])
        self.assertTrue(env["ok"], env["error"])
        self.assertEqual(env["data_version"], self.version)
        self.assertEqual(env["data"]["status"], "complete")
        self.assertEqual([s["id"] for s in env["data"]["steps"]], ["b_linsys", "b_linalg"])
        self.assertEqual(env["data"]["goals"][0]["name"], "线性同构")
        self.assertEqual([c["id"] for c in env["data"]["concept_steps"]], ["def_215", "def_216"])

    def test_all_eight_tools_over_http(self):
        def call(rid, name, args):
            status, _, reply = self.api.rpc({"jsonrpc": "2.0", "id": rid, "method": "tools/call",
                                             "params": {"name": name, "arguments": args}})
            self.assertEqual(status, 200, name)
            result = reply["result"]
            return json.loads(result["content"][0]["text"]), result["isError"]
        checks = [
            ("search_concepts", {"query": "向量空间", "limit": 3}, lambda d: d["results"][0]["id"] == "def_208"),
            ("get_concept", {"ref": "def_215", "lang": "en"}, lambda d: d["concept"]["name"] == "Linear map"),
            ("get_prerequisites", {"ref": "def_215"}, lambda d: {r["node"]["id"] for r in d["prerequisites"]} == {"def_208", "def_204"}),
            ("get_dependents", {"ref": "def_205"}, lambda d: {r["node"]["id"] for r in d["dependents"]} >= {"def_206", "def_207"}),
            ("get_relations", {"ref": "def_215", "types": ["requires"]}, lambda d: d["count"] >= 15),
            ("find_connection", {"source": "def_012", "target": "def_197"}, lambda d: d["distance"] == 3),
            ("plan_learning_path", {"target": "def_216", "known": "高中"}, lambda d: d["status"] == "complete"),
            ("get_visualization", {"ref": "b_linalg"}, lambda d: d["demos"][0]["demo_key"] == "eigen"),
        ]
        for i, (name, args, ok) in enumerate(checks, 100):
            env, is_error = call(i, name, args)
            self.assertFalse(is_error, (name, env))
            self.assertTrue(env["ok"], (name, env.get("error")))
            self.assertTrue(ok(env["data"]), (name, env["data"]))

    # -- domain vs protocol errors ------------------------------------------
    def test_domain_errors_are_200_tool_results(self):
        status, _, reply = self.api.rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                         "params": {"name": "get_concept", "arguments": {"ref": "量子纠缠"}}})
        self.assertEqual(status, 200)
        result = reply["result"]
        self.assertTrue(result["isError"])
        env = json.loads(result["content"][0]["text"])
        self.assertEqual(env["error"]["code"], "not_found")
        # warnings stay non-error
        _, _, reply = self.api.rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                                    "params": {"name": "get_concept", "arguments": {"ref": "勾股定理"}}})
        self.assertFalse(reply["result"]["isError"])
        env = json.loads(reply["result"]["content"][0]["text"])
        self.assertEqual(env["warnings"][0]["code"], "ambiguous")
        _, _, reply = self.api.rpc({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                                    "params": {"name": "plan_learning_path", "arguments": {"target": "def_201"}}})
        self.assertFalse(reply["result"]["isError"])
        env = json.loads(reply["result"]["content"][0]["text"])
        self.assertEqual(env["data"]["status"], "no_home")

    def test_protocol_errors(self):
        _, _, r = self.api.rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/nope"})
        self.assertEqual(r["error"]["code"], -32601)
        _, _, r = self.api.rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                                "params": {"name": "rm_rf", "arguments": {}}})
        self.assertEqual(r["error"]["code"], -32602)
        _, _, r = self.api.rpc({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                                "params": {"name": "get_concept", "arguments": ["def_215"]}})
        # non-object arguments reach the tool layer as an invalid_argument tool error
        self.assertEqual(r["result"]["isError"], True)
        self.assertEqual(json.loads(r["result"]["content"][0]["text"])["error"]["code"], "invalid_argument")
        _, _, r = self.api.rpc({"jsonrpc": "2.0", "id": 4, "method": "tools/list", "params": ["bad"]})
        self.assertEqual(r["error"]["code"], -32602)
        _, _, r = self.api.rpc({"jsonrpc": "1.0", "id": 5, "method": "ping"})
        self.assertEqual(r["error"]["code"], -32600)
        _, _, r = self.api.rpc({"jsonrpc": "2.0", "id": 6})
        self.assertEqual(r["error"]["code"], -32600)

    def test_malformed_json_is_parse_error_with_200(self):
        status, _, raw = self.api.request("POST", MCP, b"{not json")
        self.assertEqual(status, 200)
        err = json.loads(raw)
        self.assertEqual(err["error"]["code"], -32700)
        self.assertIsNone(err["id"])

    def test_batch_array_answered_elementwise(self):
        status, _, raw = self.api.request("POST", MCP, [
            {"jsonrpc": "2.0", "id": "a", "method": "ping"},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": "b", "method": "tools/list"}])
        self.assertEqual(status, 200)
        replies = json.loads(raw)
        self.assertEqual([r["id"] for r in replies], ["a", "b"])
        self.assertEqual(len(replies[1]["result"]["tools"]), 9)

    def test_batch_of_only_notifications_is_202_and_empty_batch_is_invalid(self):
        status, _, raw = self.api.request("POST", MCP, [{"jsonrpc": "2.0", "method": "notifications/initialized"}])
        self.assertEqual((status, raw), (202, b""))
        status, _, raw = self.api.request("POST", MCP, b"[]")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)["error"]["code"], -32600)

    # -- HTTP-layer semantics ------------------------------------------------
    def test_get_and_delete_are_method_not_allowed_with_allow_header(self):
        for method in ("GET", "DELETE"):
            status, hdrs, raw = self.api.request(method, MCP)
            self.assertEqual(status, 405, method)
            self.assertEqual(hdrs.get("allow"), "POST", method)
            self.assertEqual(json.loads(raw)["error"]["code"], -32600)

    def test_unknown_path_is_404(self):
        status, _, _ = self.api.request("POST", "/nope", {"jsonrpc": "2.0", "id": 1, "method": "ping"})
        self.assertEqual(status, 404)
        status, _, _ = self.api.request("GET", "/other", None, {"Accept": "text/plain"})
        self.assertEqual(status, 404)

    def test_trailing_slash_and_content_type_parameters_accepted(self):
        status, _, reply = self.api.rpc({"jsonrpc": "2.0", "id": 1, "method": "ping"}, path=MCP + "/")
        self.assertEqual((status, reply["result"]), (200, {}))
        status, _, reply = self.api.rpc({"jsonrpc": "2.0", "id": 2, "method": "ping"},
                                        headers={"Content-Type": "application/json; charset=utf-8"})
        self.assertEqual((status, reply["result"]), (200, {}))

    def test_content_type_and_accept_validation(self):
        status, _, _ = self.api.request("POST", MCP, "{}", {"Content-Type": "text/plain"})
        self.assertEqual(status, 415)
        status, _, _ = self.api.request("POST", MCP, "{}", {"Content-Type": "application/json", "Accept": "text/html"})
        self.assertEqual(status, 406)
        status, _, _ = self.api.request("POST", MCP, {"jsonrpc": "2.0", "id": 1, "method": "ping"},
                                        {"Accept": "text/event-stream"})
        self.assertEqual(status, 200)
        status, _, _ = self.api.request("POST", MCP, {"jsonrpc": "2.0", "id": 2, "method": "ping"}, {"Accept": "*/*"})
        self.assertEqual(status, 200)

    def test_protocol_version_header_validation(self):
        msg = {"jsonrpc": "2.0", "id": 1, "method": "ping"}
        for good in ("2025-06-18", "2025-03-26", "2024-11-05"):
            status, _, reply = self.api.rpc(msg, {"MCP-Protocol-Version": good})
            self.assertEqual((status, reply["result"]), (200, {}), good)
        status, _, raw = self.api.request("POST", MCP, msg, {"MCP-Protocol-Version": "1999-01-01"})
        self.assertEqual(status, 400)
        self.assertEqual(json.loads(raw)["error"]["code"], -32600)

    def test_untrusted_host_and_origin_rejected(self):
        msg = {"jsonrpc": "2.0", "id": 1, "method": "ping"}
        status, _, _ = self.api.request("POST", MCP, msg, {"Host": "evil.example"})
        self.assertEqual(status, 403)
        status, _, _ = self.api.request("POST", MCP, msg, {"Origin": "https://evil.example"})
        self.assertEqual(status, 403)
        # own origin is echoed in CORS headers
        origin = f"http://127.0.0.1:{self.api.port}"
        status, hdrs, _ = self.api.request("POST", MCP, msg, {"Origin": origin})
        self.assertEqual(status, 200)
        self.assertEqual(hdrs.get("access-control-allow-origin"), origin)
        # preflight succeeds for own origin and fails for foreign
        status, hdrs, _ = self.api.request("OPTIONS", MCP, None, {"Origin": origin})
        self.assertEqual(status, 204)
        self.assertEqual(hdrs.get("access-control-allow-methods"), "POST, GET, DELETE, OPTIONS")
        status, _, _ = self.api.request("OPTIONS", MCP, None, {"Origin": "https://evil.example"})
        self.assertEqual(status, 403)

    def test_allowed_origin_whitelist(self):
        api = _Server(allowed_origins={"https://docs.example.com"})
        try:
            msg = {"jsonrpc": "2.0", "id": 1, "method": "ping"}
            status, hdrs, _ = api.request("POST", MCP, msg, {"Origin": "https://docs.example.com"})
            self.assertEqual(status, 200)
            self.assertEqual(hdrs.get("access-control-allow-origin"), "https://docs.example.com")
            status, _, _ = api.request("POST", MCP, msg, {"Origin": "https://other.example.com"})
            self.assertEqual(status, 403)
        finally:
            api.close()

    def test_bearer_token_required_on_every_endpoint_but_health(self):
        api = _Server(token="s3cret-token")
        try:
            msg = {"jsonrpc": "2.0", "id": 1, "method": "ping"}
            for headers in ({}, {"Authorization": "Bearer wrong"}, {"Authorization": "Basic s3cret-token"},
                            {"Authorization": "s3cret-token"}):
                status, hdrs, raw = api.request("POST", MCP, msg, headers)
                self.assertEqual(status, 401, headers)
                self.assertIn("Bearer", hdrs.get("www-authenticate", ""))
                self.assertEqual(json.loads(raw)["error"]["code"], -32600)
            self.assertEqual(api.request("GET", MCP)[0], 401)
            self.assertEqual(api.request("DELETE", MCP)[0], 401)
            self.assertEqual(api.request("GET", "/healthz", None, {"Accept": "application/json"})[0], 200)
            status, _, reply = api.rpc(msg, {"Authorization": "Bearer s3cret-token"})
            self.assertEqual((status, reply["result"]), (200, {}))
        finally:
            api.close()

    def test_chunked_request_body_is_supported(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.api.port, timeout=15)
        body = json.dumps({"jsonrpc": "2.0", "id": 11, "method": "tools/call",
                           "params": {"name": "get_concept", "arguments": {"ref": "def_215", "lang": "en"}}},
                          ensure_ascii=False).encode("utf-8")
        conn.putrequest("POST", MCP)
        conn.putheader("Content-Type", "application/json")
        conn.putheader("Accept", "application/json, text/event-stream")
        conn.putheader("Transfer-Encoding", "chunked")
        conn.endheaders()
        for i in range(0, len(body), 37):
            piece = body[i:i + 37]
            conn.send(("%x\r\n" % len(piece)).encode() + piece + b"\r\n")
        conn.send(b"0\r\n\r\n")
        resp = conn.getresponse()
        data = json.loads(resp.read().decode("utf-8"))
        conn.close()
        self.assertEqual(resp.status, 200)
        env = json.loads(data["result"]["content"][0]["text"])
        self.assertEqual(env["data"]["concept"]["name"], "Linear map")

    def test_oversized_body_rejected(self):
        # send only the header (declared length over the cap): the server must
        # answer 413 immediately and close instead of reading a megabyte
        conn = http.client.HTTPConnection("127.0.0.1", self.api.port, timeout=15)
        conn.putrequest("POST", MCP)
        conn.putheader("Content-Type", "application/json")
        conn.putheader("Accept", "application/json")
        conn.putheader("Content-Length", str((1 << 20) + 10))
        conn.endheaders()
        resp = conn.getresponse()
        raw = resp.read()
        conn.close()
        self.assertEqual(resp.status, 413)
        self.assertEqual(json.loads(raw)["error"]["code"], -32600)

    def test_concurrent_requests_all_succeed(self):
        results = []
        lock = threading.Lock()

        def worker(i):
            status, _, reply = self.api.rpc({"jsonrpc": "2.0", "id": i, "method": "tools/call",
                                             "params": {"name": "search_concepts",
                                                        "arguments": {"query": "基", "limit": 3}}})
            env = json.loads(reply["result"]["content"][0]["text"])
            with lock:
                results.append((status, reply["id"], env["data"]["results"][0]["id"]))

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(12)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)
        self.assertEqual(len(results), 12)
        self.assertEqual({r[0] for r in results}, {200})
        self.assertEqual({r[2] for r in results}, {"def_213"})

    # -- transport parity + CLI --------------------------------------------
    def test_http_and_stdio_return_the_same_envelope(self):
        payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": "plan_learning_path", "arguments": {"target": "def_197"}}}
        _, _, http_reply = self.api.rpc(payload)
        env_http = json.loads(http_reply["result"]["content"][0]["text"])
        proc = subprocess.run([sys.executable, "-m", "mathmap.mcp_server"], cwd=ROOT,
                              input=json.dumps(payload, ensure_ascii=False) + "\n",
                              capture_output=True, text=True, encoding="utf-8", timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        env_stdio = json.loads(json.loads(proc.stdout)["result"]["content"][0]["text"])
        self.assertEqual(env_http, env_stdio)

    def test_selftest_and_help_cli(self):
        proc = subprocess.run([sys.executable, "-m", "mathmap.http_server", "--selftest", "--port", "0"],
                              cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr[-600:])
        out = json.loads(proc.stdout)
        self.assertEqual(out["initialize"], 200)
        self.assertEqual(out["notification_status"], 202)
        self.assertEqual(len(out["tools"]), 9)
        self.assertTrue(out["tool_ok"])
        self.assertEqual(out["steps"], ["b_linsys", "b_linalg"])
        self.assertTrue(out["health"]["ok"])
        helptext = subprocess.run([sys.executable, "-m", "mathmap.http_server", "--help"], cwd=ROOT,
                                  capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(helptext.returncode, 0)
        self.assertIn("--token", helptext.stdout)

    def test_launches_by_file_path_from_any_working_directory(self):
        import tempfile
        script = ROOT / "mathmap" / "http_server.py"
        with tempfile.TemporaryDirectory() as elsewhere:
            proc = subprocess.run([sys.executable, str(script), "--selftest", "--port", "0"],
                                  cwd=elsewhere, capture_output=True, text=True,
                                  encoding="utf-8", timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr[-600:])
        out = json.loads(proc.stdout)
        self.assertEqual(len(out["tools"]), 9)
        self.assertTrue(out["tool_ok"])

    def test_refuses_public_bind_without_token(self):
        proc = subprocess.run([sys.executable, "-m", "mathmap.http_server", "--host", "0.0.0.0", "--port", "0"],
                              cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(proc.returncode, 2)
        self.assertIn("non-loopback", proc.stderr)


if __name__ == "__main__":
    unittest.main()
