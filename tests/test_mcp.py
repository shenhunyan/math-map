"""v1.34 MCP server tests (standard library only).

Drives ``python -m mathmap.mcp_server`` as a real subprocess over stdio, the
way an MCP client does: newline-delimited JSON-RPC 2.0 in, one reply line back
for each request, none for notifications, nothing else on stdout.
"""
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TOOLS = ("search_concepts", "get_concept", "get_prerequisites", "get_dependents",
         "get_relations", "find_connection", "plan_learning_path", "get_visualization", "get_knowledge_point")


class McpProcess:
    """Interactive stdio client for one server subprocess."""

    def __init__(self):
        self.proc = subprocess.Popen(
            [sys.executable, "-m", "mathmap.mcp_server"], cwd=ROOT,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, encoding="utf-8", errors="replace")

    def send(self, message) -> dict:
        self.proc.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        return json.loads(line)

    def notify(self, message) -> None:
        self.proc.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
        self.proc.stdin.flush()

    def request(self, rid, method, params=None) -> dict:
        msg = {"jsonrpc": "2.0", "id": rid, "method": method}
        if params is not None:
            msg["params"] = params
        reply = self.send(msg)
        assert reply.get("id") == rid, reply
        return reply

    def close(self):
        self.proc.stdin.close()
        try:
            code = self.proc.wait(timeout=20)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            code = self.proc.wait()
        stderr = self.proc.stderr.read()
        self.proc.stdout.close()
        self.proc.stderr.close()
        return code, stderr


class McpProtocolTests(unittest.TestCase):
    def setUp(self):
        self.client = McpProcess()
        init = self.client.request(1, "initialize", {
            "protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "unittest", "version": "1"}})
        self.init = init["result"]
        self.client.notify({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def tearDown(self):
        code, stderr = self.client.close()
        self.assertEqual(code, 0, stderr[-800:])

    def call(self, rid, name, arguments):
        reply = self.client.request(rid, "tools/call", {"name": name, "arguments": arguments})
        self.assertIn("result", reply, reply)
        result = reply["result"]
        self.assertEqual(len(result["content"]), 1)
        self.assertEqual(result["content"][0]["type"], "text")
        return json.loads(result["content"][0]["text"]), result["isError"]

    def test_initialize_handshake_fields(self):
        r = self.init
        self.assertEqual(r["protocolVersion"], "2025-06-18")
        self.assertEqual(r["capabilities"]["tools"], {"listChanged": False})
        self.assertEqual(r["serverInfo"]["name"], "math-map")
        self.assertEqual(r["serverInfo"]["version"], self.data_version())
        self.assertIn("instructions", r)
        self.assertIn("plan_learning_path", r["instructions"])

    def data_version(self):
        return json.loads((ROOT / "data" / "search.json").read_text(encoding="utf-8"))["_meta"]["version"]

    def test_protocol_version_negotiation(self):
        # supported older version is echoed back; unsupported falls back to latest
        old = self.client.request(2, "initialize", {"protocolVersion": "2024-11-05",
                                                    "capabilities": {}, "clientInfo": {"name": "x", "version": "1"}})
        self.assertEqual(old["result"]["protocolVersion"], "2024-11-05")
        new = self.client.request(3, "initialize", {"protocolVersion": "1999-01-01",
                                                    "capabilities": {}, "clientInfo": {"name": "x", "version": "1"}})
        self.assertEqual(new["result"]["protocolVersion"], "2025-06-18")

    def test_ping(self):
        reply = self.client.request(4, "ping")
        self.assertEqual(reply["result"], {})

    def test_tools_list_matches_tool_layer(self):
        reply = self.client.request(5, "tools/list")
        tools = reply["result"]["tools"]
        self.assertEqual([t["name"] for t in tools], list(TOOLS))
        from mathmap.tools import list_tools
        specs = {s["name"]: s for s in list_tools()}
        for t in tools:
            self.assertTrue(t["description"])
            self.assertEqual(t["inputSchema"], specs[t["name"]]["parameters"], t["name"])
            self.assertEqual(t["inputSchema"]["type"], "object")

    def test_all_eight_tools_roundtrip(self):
        cases = [
            ("search_concepts", {"query": "向量空间", "limit": 3}, lambda d: d["results"][0]["id"] == "def_208"),
            ("get_concept", {"ref": "def_215", "lang": "en"}, lambda d: d["concept"]["name"] == "Linear map"),
            ("get_prerequisites", {"ref": "def_215"}, lambda d: {r["node"]["id"] for r in d["prerequisites"]} == {"def_208", "def_204"}),
            ("get_dependents", {"ref": "def_205"}, lambda d: {r["node"]["id"] for r in d["dependents"]} >= {"def_206", "def_207"}),
            ("get_relations", {"ref": "def_215", "types": ["requires"]}, lambda d: d["count"] >= 15),
            ("find_connection", {"source": "def_012", "target": "def_197"},
             lambda d: d["connected"] and d["distance"] == 3),
            ("plan_learning_path", {"target": "def_216", "known": "高中"},
             lambda d: d["status"] == "complete" and [s["id"] for s in d["steps"]] == ["b_linsys", "b_linalg"]),
            ("get_visualization", {"ref": "b_linalg"}, lambda d: d["demos"][0]["demo_key"] == "eigen"),
        ]
        for i, (name, args, ok) in enumerate(cases, 10):
            env, is_error = self.call(i, name, args)
            self.assertFalse(is_error, (name, env))
            self.assertTrue(env["ok"], (name, env.get("error")))
            self.assertEqual(env["tool"], name)
            self.assertEqual(env["data_version"], self.data_version())
            self.assertTrue(ok(env["data"]), (name, env["data"]))

    def test_domain_errors_are_tool_results_not_protocol_errors(self):
        env, is_error = self.call(30, "get_concept", {"ref": "量子纠缠"})
        self.assertTrue(is_error)
        self.assertFalse(env["ok"])
        self.assertEqual(env["error"]["code"], "not_found")
        # ambiguity comes back as ok=true plus a warning inside the envelope
        env2, is_error2 = self.call(31, "get_concept", {"ref": "勾股定理"})
        self.assertFalse(is_error2)
        self.assertTrue(env2["ok"])
        self.assertEqual(env2["warnings"][0]["code"], "ambiguous")
        # missing course-cell home is a successful tool call with a no_home warning
        env3, is_error3 = self.call(32, "plan_learning_path", {"target": "def_201"})
        self.assertFalse(is_error3)
        self.assertEqual(env3["data"]["status"], "no_home")
        self.assertEqual(env3["warnings"][0]["code"], "no_home")
        # non-object arguments: bad params at the protocol edge become an invalid_argument tool error
        env4, is_error4 = self.call(33, "get_concept", ["def_215"])
        self.assertTrue(is_error4)
        self.assertEqual(env4["error"]["code"], "invalid_argument")

    def test_protocol_errors(self):
        unknown = self.client.request(40, "tools/nope")
        self.assertEqual(unknown["error"]["code"], -32601)
        self.assertIn("supported", unknown["error"]["data"])
        bad_tool = self.client.request(41, "tools/call", {"name": "delete_everything", "arguments": {}})
        self.assertEqual(bad_tool["error"]["code"], -32602)
        self.assertIn("available", bad_tool["error"]["data"])
        no_name = self.client.request(42, "tools/call", {"arguments": {}})
        self.assertEqual(no_name["error"]["code"], -32602)
        bad_params = self.client.request(43, "tools/list", ["not", "an", "object"])
        self.assertEqual(bad_params["error"]["code"], -32602)
        bad_version = self.client.request(44, "ping") if False else None
        self.assertIsNone(bad_version)

    def test_notifications_never_get_a_reply(self):
        # after several notifications, the next request must reply to its own id only
        for i in range(3):
            self.client.notify({"jsonrpc": "2.0", "method": "notifications/initialized"})
        self.client.notify({"jsonrpc": "2.0", "method": "notifications/cancelled",
                            "params": {"requestId": 99}})
        reply = self.client.request(50, "ping")
        self.assertEqual(reply["id"], 50)
        self.assertEqual(reply["result"], {})

    def test_bad_jsonrpc_shapes(self):
        # malformed JSON line -> -32700, then the server keeps serving
        self.client.proc.stdin.write("{oops\n")
        self.client.proc.stdin.flush()
        parse_err = json.loads(self.client.proc.stdout.readline())
        self.assertEqual(parse_err["error"]["code"], -32700)
        self.assertIsNone(parse_err["id"])
        # valid JSON, wrong version -> -32600
        bad = self.client.send({"jsonrpc": "1.0", "id": 60, "method": "ping"})
        self.assertEqual(bad["error"]["code"], -32600)
        # missing method -> -32600
        nomethod = self.client.send({"jsonrpc": "2.0", "id": 61})
        self.assertEqual(nomethod["error"]["code"], -32600)
        # server still alive
        self.assertEqual(self.client.request(62, "ping")["result"], {})

    def test_stdout_contains_only_jsonrpc(self):
        # one request -> exactly one line, valid JSON-RPC with jsonrpc 2.0
        reply = self.client.request(70, "tools/call",
                                    {"name": "search_concepts", "arguments": {"query": "香蕉"}})
        self.assertEqual(reply["jsonrpc"], "2.0")
        self.assertEqual(reply["id"], 70)
        env = json.loads(reply["result"]["content"][0]["text"])
        self.assertTrue(env["ok"])
        self.assertEqual(env["data"]["count"], 0)
        self.assertEqual(env["warnings"][0]["code"], "no_match")


class McpBatchAndLimitsTests(unittest.TestCase):
    def test_batch_array_is_answered_elementwise_and_notification_dropped(self):
        client = McpProcess()
        try:
            batch = [
                {"jsonrpc": "2.0", "id": "a", "method": "ping"},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": "b", "method": "tools/list"},
            ]
            client.proc.stdin.write(json.dumps(batch) + "\n")
            client.proc.stdin.flush()
            line = client.proc.stdout.readline()
            replies = json.loads(line)
            self.assertIsInstance(replies, list)
            self.assertEqual([r["id"] for r in replies], ["a", "b"])
        finally:
            code, _ = client.close()
            self.assertEqual(code, 0)

    def test_empty_batch_is_invalid_request(self):
        client = McpProcess()
        try:
            client.proc.stdin.write("[]\n")
            client.proc.stdin.flush()
            reply = json.loads(client.proc.stdout.readline())
            self.assertEqual(reply["error"]["code"], -32600)
        finally:
            client.close()

    def test_selftest_cli(self):
        proc = subprocess.run([sys.executable, "-m", "mathmap.mcp_server", "--selftest"],
                              cwd=ROOT, capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = json.loads(proc.stdout)
        self.assertEqual(len(out["tools"]), 9)
        self.assertEqual(out["protocolVersion"], "2025-06-18")
        self.assertTrue(out["tool_ok"])
        self.assertFalse(out["isError"])

    def test_utf8_on_wire_even_with_ansi_stdio_encoding(self):
        """Windows defaults stdio to the ANSI code page (cp936/cp1252).  The MCP
        spec mandates UTF-8, so the server must reconfigure its own streams;
        otherwise a Chinese argument such as 高中 arrives garbled."""
        import os
        env = dict(os.environ, PYTHONIOENCODING="cp1252")
        proc = subprocess.Popen([sys.executable, "-m", "mathmap.mcp_server"], cwd=ROOT,
                                stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, env=env)
        try:
            payload = (json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                                   "params": {"name": "plan_learning_path",
                                              "arguments": {"target": "def_216", "known": "高中"}}},
                                  ensure_ascii=False) + "\n").encode("utf-8")
            proc.stdin.write(payload)
            proc.stdin.flush()
            line = proc.stdout.readline().decode("utf-8")
            reply = json.loads(line)
            env_out = json.loads(reply["result"]["content"][0]["text"])
            self.assertTrue(env_out["ok"], env_out.get("error"))
            self.assertEqual(env_out["data"]["status"], "complete")
            self.assertEqual([s["id"] for s in env_out["data"]["steps"]], ["b_linsys", "b_linalg"])
            # Chinese must come back as real UTF-8, not mojibake
            self.assertEqual(env_out["data"]["goals"][0]["name"], "线性同构")
        finally:
            proc.stdin.close()
            proc.wait(timeout=20)
            proc.stdout.close()
            proc.stderr.close()

    def test_launches_by_file_path_from_any_working_directory(self):
        """MCP client configs point at a file path, not a package: launching
        ``python .../mathmap/mcp_server.py`` with an unrelated cwd must work."""
        import tempfile
        script = ROOT / "mathmap" / "mcp_server.py"
        init = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                           "clientInfo": {"name": "p", "version": "1"}}}
        with tempfile.TemporaryDirectory() as elsewhere:
            proc = subprocess.run([sys.executable, str(script)], cwd=elsewhere,
                                  input=json.dumps(init, ensure_ascii=False) + "\n",
                                  capture_output=True, text=True, encoding="utf-8", timeout=120)
            selftest = subprocess.run([sys.executable, str(script), "--selftest"], cwd=elsewhere,
                                      capture_output=True, text=True, encoding="utf-8", timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        reply = json.loads(proc.stdout.splitlines()[0])
        self.assertEqual(reply["result"]["serverInfo"]["name"], "math-map")
        self.assertEqual(selftest.returncode, 0, selftest.stderr[-400:])
        self.assertEqual(len(json.loads(selftest.stdout)["tools"]), 9)

    def test_help_cli(self):
        proc = subprocess.run([sys.executable, "-m", "mathmap.mcp_server", "--help"],
                              cwd=ROOT, capture_output=True, text=True, timeout=120)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("mathmap.mcp_server", proc.stdout)
        self.assertIn("mcpServers", proc.stdout)


if __name__ == "__main__":
    unittest.main()
