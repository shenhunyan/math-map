"""v1.33 tool-layer tests: envelope contract, 8 endpoints against a 63-question
benchmark, cross-endpoint consistency (Python tool layer ↔ page KM logic) and
basic CLI behaviour.  Standard library only.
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

DATA = ROOT / "data"
BENCH = ROOT / "tests" / "tool_benchmark.json"

TOOLS = ("search_concepts", "get_concept", "get_prerequisites", "get_dependents",
         "get_relations", "find_connection", "plan_learning_path", "get_visualization",
         "get_knowledge_point")


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


class ToolEnvelopeTests(unittest.TestCase):
    def setUp(self):
        from mathmap import tools
        self.T = tools

    def test_registry_has_exactly_nine_wellformed_tool_specs(self):
        specs = self.T.list_tools()
        self.assertEqual(len(specs), 9)
        self.assertEqual(tuple(s["name"] for s in specs), TOOLS)
        for spec in specs:
            self.assertTrue(spec["description"])
            params = spec["parameters"]
            self.assertEqual(params["type"], "object")
            self.assertIn("required", params)
            for req in params["required"]:
                self.assertIn(req, params["properties"], spec["name"])

    def test_success_envelope_shape(self):
        env = self.T.call_tool("search_concepts", {"query": "向量空间"})
        self.assertEqual(set(env), {"ok", "tool", "data_version", "data", "warnings", "error"})
        self.assertTrue(env["ok"])
        self.assertEqual(env["tool"], "search_concepts")
        self.assertEqual(env["data_version"], load(DATA / "search.json")["_meta"]["version"])
        self.assertIsNone(env["error"])
        self.assertIsInstance(env["warnings"], list)

    def test_error_envelopes_never_raise(self):
        cases = [
            ("no_such_tool", {}, "unknown_tool"),
            ("get_concept", {"ref": 123}, "invalid_argument"),
            ("get_concept", {"ref": "def_215", "bogus": True}, "invalid_argument"),
            ("get_concept", {"ref": "def_215", "type": "widget"}, "invalid_argument"),
            ("get_concept", {"ref": "def_215", "lang": "fr"}, "invalid_argument"),
            ("get_concept", {}, "invalid_argument"),
            ("search_concepts", {"query": ""}, "invalid_argument"),
            ("search_concepts", {"query": "x", "limit": 0}, "invalid_argument"),
            ("get_relations", {"ref": "def_215", "types": ["is_married_to"]}, "invalid_argument"),
            ("get_relations", {"ref": "def_215", "direction": "up"}, "invalid_argument"),
            ("find_connection", {"source": "def_215"}, "invalid_argument"),
            ("find_connection", {"source": "def_215", "target": "nope_xyz"}, "not_found"),
            ("plan_learning_path", {"target": "复分析"}, "not_found"),
            ("plan_learning_path", {"target": "def_215", "known": "研究生"}, "invalid_argument"),
            ("plan_learning_path", {"target": "def_215", "known": 3}, "invalid_argument"),
            ("get_visualization", {"ref": "不存在"}, "not_found"),
            ("get_knowledge_point", {"cell": "b_calc", "item_index": 99}, "not_found"),
            ("get_knowledge_point", {"cell": "s_frac", "item_index": 99}, "not_found"),
            ("get_knowledge_point", {"point_id": "kp_nope"}, "not_found"),
            ("get_knowledge_point", {"item_index": 0}, "invalid_argument"),
            ("get_knowledge_point", {}, "invalid_argument"),
        ]
        for name, args, code in cases:
            env = self.T.call_tool(name, args)
            self.assertFalse(env["ok"], (name, args))
            self.assertEqual(set(env), {"ok", "tool", "data_version", "data", "warnings", "error"})
            self.assertEqual(env["error"]["code"], code, (name, args, env["error"]))
            self.assertTrue(env["error"]["message"])
            self.assertIsNone(env["data"])

    def test_call_does_not_mutate_cached_data(self):
        before = json.dumps(self.T.call_tool("get_concept", {"ref": "def_215"}), sort_keys=True,
                            ensure_ascii=False)
        env = self.T.call_tool("get_concept", {"ref": "def_215"})
        env["data"]["concept"]["statement"] = "mutated"
        after = json.dumps(self.T.call_tool("get_concept", {"ref": "def_215"}), sort_keys=True,
                           ensure_ascii=False)
        self.assertEqual(before, after)


def _warning_codes(env):
    return [w["code"] for w in env["warnings"]]


def check_expect(test: unittest.TestCase, env: dict, expect: dict) -> list[str]:
    """Check one benchmark expectation. Returns human-readable failures."""
    fails: list[str] = []
    data = env.get("data") or {}
    if "ok" in expect:
        test.assertEqual(env["ok"], expect["ok"], env.get("error"))
    if "error" in expect:
        test.assertFalse(env["ok"])
        test.assertEqual(env["error"]["code"], expect["error"])
        if expect.get("suggestions") == "list":
            test.assertIsInstance(env["error"].get("details", {}).get("suggestions"), list)
    if "warning" in expect:
        test.assertIn(expect["warning"], _warning_codes(env), env["warnings"])
    if "not_warning" in expect:
        test.assertNotIn(expect["not_warning"], _warning_codes(env))
    tool = env["tool"]
    if tool == "search_concepts" and "first_id" in expect:
        test.assertEqual(data["results"][0]["id"], expect["first_id"])
        if "type" in expect:
            test.assertEqual(data["results"][0]["type"], expect["type"])
    if "ids_superset" in expect:
        if tool == "search_concepts":
            ids = [r["id"] for r in data["results"]]
        elif tool == "get_concept":
            ids = [data["concept"].get("id")]
        elif tool == "get_prerequisites":
            ids = [r["node"]["id"] for r in data["prerequisites"]]
        elif tool == "get_dependents":
            ids = [r["node"]["id"] for r in data["dependents"]]
        elif tool == "get_relations":
            ids = [r["other"]["id"] for r in data["relations"]]
        else:
            ids = []
        for want in expect["ids_superset"]:
            test.assertIn(want, ids, (want, ids))
    if "count" in expect:
        if tool in ("get_prerequisites", "get_dependents"):
            test.assertEqual(data["count"], expect["count"])
        elif tool == "get_visualization":
            test.assertEqual(data["count"], expect["count"])
        elif tool == "search_concepts":
            test.assertEqual(data["count"], expect["count"])
    if "id" in expect:
        if tool == "get_concept":
            test.assertEqual(data["concept"]["id"], expect["id"])
        elif tool in ("get_prerequisites", "get_dependents", "get_relations", "get_visualization"):
            test.assertEqual(data["id"], expect["id"])
    if "has" in expect:
        obj = data["concept"] if tool == "get_concept" else (
            data["points"][0] if tool == "get_knowledge_point" else data)
        for key in expect["has"]:
            test.assertIn(key, obj)
            test.assertTrue(obj[key] is not None and obj[key] != [], key)
    if "all_have" in expect:
        for item in data["relations"]:
            for key in expect["all_have"]:
                test.assertTrue(item.get(key), (item["edge_id"], key))
    if "statement_contains" in expect:
        test.assertIn(expect["statement_contains"], data["concept"]["statement"])
    if "stage" in expect:
        test.assertEqual(data["concept"]["stage"], expect["stage"])
    if "items_contains" in expect:
        test.assertIn(expect["items_contains"], " | ".join(data["concept"]["items"]))
    if "direction" in expect:
        test.assertEqual(data["direction"], expect["direction"])
    if "connected" in expect:
        test.assertEqual(data["connected"], expect["connected"])
        if expect["connected"]:
            test.assertIsNotNone(data["path"])
    if "distance" in expect:
        test.assertEqual(data["distance"], expect["distance"])
    if "nodes" in expect:
        test.assertEqual([n["id"] for n in data["path"]["nodes"]], expect["nodes"])
    if "weak" in expect:
        test.assertEqual(data["path"]["includes_weak_relation"], expect["weak"])
    if "status" in expect:
        test.assertEqual(data["status"], expect["status"])
    if "available" in expect:
        test.assertEqual(data["path_available"], expect["available"])
    if "steps" in expect:
        test.assertEqual([s["id"] for s in data["steps"]], expect["steps"])
    if "csteps" in expect:
        test.assertEqual([s["id"] for s in data["concept_steps"]], expect["csteps"])
    if "csteps_count" in expect:
        test.assertEqual(len(data["concept_steps"]), expect["csteps_count"])
    if "omitted" in expect:
        test.assertEqual(data["omitted_goals"], expect["omitted"])
    if "not_steps" in expect:
        got = [s["id"] for s in data["steps"]]
        for item in expect["not_steps"]:
            test.assertNotIn(item, got)
    if "lang_en" in expect:
        names = [p["name"] for p in data["plan"]]
        test.assertTrue(names)
        for nm in names:
            test.assertNotRegex(nm, r"[\u4e00-\u9fff]", nm)
    if "demo_key" in expect:
        test.assertEqual(data["demos"][0]["demo_key"], expect["demo_key"])
        test.assertEqual(data["demos"][0]["cell_id"], expect["cell"])
    if "alternatives" in expect:
        test.assertEqual(env["warnings"][0]["alternatives"], expect["alternatives"])
    if "kp_count" in expect:
        test.assertEqual(data["count"], expect["kp_count"])
        test.assertEqual([p["id"] for p in data["points"]].__len__(), expect["kp_count"])
    if "kp_id" in expect:
        test.assertEqual(data["points"][0]["id"], expect["kp_id"])
        test.assertEqual(data["points"][0]["cell"], expect["cell"])
    return fails


class ToolBenchmarkTests(unittest.TestCase):
    def setUp(self):
        from mathmap import tools
        self.T = tools
        self.cases = load(BENCH)

    def test_benchmark_has_at_least_30_questions_with_required_coverage(self):
        self.assertGreaterEqual(len(self.cases), 30)
        ids = [c["id"] for c in self.cases]
        self.assertEqual(len(ids), len(set(ids)))
        used_tools = {c["tool"] for c in self.cases}
        self.assertEqual(used_tools, set(TOOLS) | {"__unknown__"})
        # coverage: normal answers, ambiguity, unknown concepts, missing paths
        blob = json.dumps(self.cases, ensure_ascii=False)
        for marker in ("ambiguous", "not_found", "no_home", "partial", "no_visualization",
                       "no_connection", "no_match", "unknown_tool"):
            self.assertIn(marker, blob, marker)
        # every position of a benchmark question states a tool and expected outcome
        for c in self.cases:
            self.assertTrue(c["question"])
            self.assertIn(c["tool"], TOOLS + ("__unknown__",))
            self.assertIsInstance(c["expect"], dict)

    def test_all_benchmark_questions(self):
        for case in self.cases:
            with self.subTest(case=case["id"], question=case["question"]):
                env = self.T.call_tool(case["tool"], case["arguments"])
                check_expect(self, env, case["expect"])


class ToolContractTests(unittest.TestCase):
    def setUp(self):
        from mathmap import tools
        self.T = tools

    def test_english_mode_uses_english_mirror_and_reports_fallbacks(self):
        env = self.T.call_tool("get_concept", {"ref": "def_215", "lang": "en"})
        c = env["data"]["concept"]
        self.assertEqual(c["name"], "Linear map")
        self.assertIn("A map T: V→W", c["statement"])
        self.assertNotRegex(c["statement"], r"[\u4e00-\u9fff]")
        self.assertNotRegex(c["layers"]["intuition"], r"[\u4e00-\u9fff]")
        # no English summary exists for definitions; the tool must say so
        self.assertIn("summary", c["fallback_fields"])
        cell = self.T.call_tool("get_concept", {"ref": "b_linalg", "lang": "en"})["data"]["concept"]
        self.assertEqual(cell["stage"], "Undergraduate")
        self.assertTrue(cell["items"])
        self.assertNotRegex(cell["note"], r"[\u4e00-\u9fff]")
        self.assertNotIn("fallback_fields", cell)
        result = self.T.call_tool("get_concept", {"ref": "res_001", "lang": "en"})["data"]["concept"]
        self.assertEqual(result["name"], "Pythagorean theorem")
        self.assertNotRegex(result["detail"], r"[\u4e00-\u9fff]")
        # English path step names
        plan = self.T.call_tool("plan_learning_path", {"target": "def_216", "known": "high school",
                                                       "lang": "en"})["data"]
        self.assertTrue(all(not any("\u4e00" <= ch <= "\u9fff" for ch in p["name"])
                            for p in plan["plan"]))

    def test_relations_cover_all_confirmed_vocabulary_and_carry_evidence(self):
        rels = self.T.call_tool("get_relations", {"ref": "def_215"})["data"]
        self.assertGreater(rels["count"], 10)
        types = {r["relation"] for r in rels["relations"]}
        self.assertIn("requires", types)
        sample = next(r for r in rels["relations"] if r["edge_id"] == "rel:0427")
        self.assertEqual(sample["provenance"], "curated:v1.32")
        self.assertTrue(sample["evidence"])
        self.assertEqual(sample["review_status"], "human_reviewed")
        # direction filtering is exact
        out_only = self.T.call_tool("get_relations", {"ref": "def_215", "direction": "out"})["data"]
        self.assertTrue(all(r["direction"] == "out" for r in out_only["relations"]))
        in_only = self.T.call_tool("get_relations", {"ref": "def_215", "direction": "in"})["data"]
        self.assertEqual(out_only["count"] + in_only["count"], rels["count"])

    def test_prerequisites_exclude_soft_by_default_and_are_evidence_backed(self):
        hard = self.T.call_tool("get_prerequisites", {"ref": "b_linalg"})["data"]
        self.assertEqual([r["node"]["id"] for r in hard["prerequisites"]], ["b_linsys"])
        soft = self.T.call_tool("get_prerequisites", {"ref": "b_linalg", "include_soft": True})["data"]
        self.assertIn("b_vec3", [r["node"]["id"] for r in soft["prerequisites"]])
        self.assertTrue(all(r["edge_id"].startswith("rel:") for r in soft["prerequisites"]))
        # recursion is complete: every direct prerequisite appears once
        closure = self.T.call_tool("get_prerequisites", {"ref": "def_012", "recursive": True})["data"]
        ids = [r["node"]["id"] for r in closure["prerequisites"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(closure["depth"], 2)
        self.assertEqual(closure["direct_ids"], ["def_215", "def_213"])

    def test_dependents_are_inverse_of_prerequisites(self):
        for nid in ("def_208", "def_215", "def_206"):
            deps = self.T.call_tool("get_dependents", {"ref": nid})["data"]
            for row in deps["dependents"]:
                other = row["node"]["id"]
                pres = self.T.call_tool("get_prerequisites", {"ref": other})["data"]
                self.assertIn(nid, [r["node"]["id"] for r in pres["prerequisites"]], (nid, other))

    def test_connection_is_symmetric_and_simple(self):
        a = self.T.call_tool("find_connection", {"source": "def_012", "target": "def_197"})["data"]
        b = self.T.call_tool("find_connection", {"source": "def_197", "target": "def_012"})["data"]
        self.assertEqual(a["distance"], b["distance"])
        self.assertEqual(len(a["path"]["nodes"]), a["distance"] + 1)
        self.assertEqual(len(a["path"]["steps"]), a["distance"])
        self.assertEqual(a["path"]["nodes"][0]["id"], "def_012")
        self.assertEqual(a["path"]["nodes"][-1]["id"], "def_197")
        self.assertEqual(a["path"]["steps"][0]["from"], "def_012")
        # excluding related_to may lengthen or disconnect the path
        no_weak = self.T.call_tool("find_connection", {"source": "s_frac", "target": "res_001",
                                                        "include_related": False})["data"]
        self.assertTrue(no_weak["connected"])
        self.assertTrue(all(s["relation"] != "related_to" for s in no_weak["path"]["steps"]))
        # identical endpoints are trivially connected
        same = self.T.call_tool("find_connection", {"source": "def_215", "target": "线性映射"})["data"]
        self.assertEqual(same["distance"], 0)
        self.assertEqual(len(same["path"]["steps"]), 0)

    def test_path_contract_is_self_consistent(self):
        env = self.T.call_tool("plan_learning_path", {"target": "def_197"})
        data = env["data"]
        self.assertTrue(data["path_available"])
        self.assertEqual(data["status"], "complete")
        self.assertEqual([p["id"] for p in data["plan"]],
                         [p["id"] for p in data["steps"]] + [p["id"] for p in data["concept_steps"]])
        # concepts are prerequisites-first; the goal concept is last
        self.assertEqual(data["concepts"][-1], "def_197")
        # every cell step comes after its prerequisite cells in the plan
        order = {s["id"]: i for i, s in enumerate(data["steps"])}
        for i, s in enumerate(data["steps"]):
            pre = self.T.call_tool("get_prerequisites", {"ref": s["id"], "type": "cell"})["data"]
            for p in pre["prerequisites"]:
                pid = p["node"]["id"]
                if pid in order:
                    self.assertLess(order[pid], i, (pid, s["id"]))
        # no_home answers carry an explicit warning and no invented steps
        empty = self.T.call_tool("plan_learning_path", {"target": "def_201"})
        self.assertEqual(empty["data"]["status"], "no_home")
        self.assertFalse(empty["data"]["path_available"])
        self.assertEqual(empty["data"]["plan"], [])
        self.assertEqual([w["code"] for w in empty["warnings"]], ["no_home"])

    def test_visualization_never_invents_a_demo(self):
        unknown = self.T.call_tool("get_visualization", {"ref": "def_201"})
        self.assertEqual(unknown["data"]["count"], 0)
        self.assertEqual([w["code"] for w in unknown["warnings"]], ["no_visualization"])
        cell = self.T.call_tool("get_visualization", {"ref": "b_linalg"})["data"]
        self.assertEqual(cell["demos"][0]["demo_key"], "eigen")
        self.assertEqual(cell["demos"][0]["relation"], "cell")
        # every definition demo resolves to a course cell that is a confirmed home or closure home
        definition = self.T.call_tool("get_visualization", {"ref": "def_213"})["data"]
        for demo in definition["demos"]:
            self.assertIn(demo["cell_id"], ("b_linalg",))
            self.assertIn(demo["relation"], ("direct_part_of", "requires_closure_home"))

    def test_ambiguous_reference_exposes_alternatives_and_type_override(self):
        env = self.T.call_tool("get_concept", {"ref": "欧氏几何"})
        self.assertTrue(env["ok"])
        self.assertEqual(env["data"]["concept"]["id"], "def_042")
        env2 = self.T.call_tool("get_concept", {"ref": "euclidean geometry"})
        self.assertIn("ambiguous", _warning_codes(env2))
        alts = env2["warnings"][0]["alternatives"]
        self.assertEqual(set(alts) | {env2["data"]["concept"]["id"]}, {"def_042", "def_159"})
        typed = self.T.call_tool("get_concept", {"ref": "勾股定理", "type": "result"})
        self.assertEqual(typed["data"]["concept"]["id"], "res_001")
        # v1.37: a title shared by a course cell, a definition and a result lists
        # ALL three — the cell must not be hidden just because the legacy key
        # resolves to the definition.
        three = self.T.call_tool("get_concept", {"ref": "勾股定理"})
        warn = three["warnings"][0]
        self.assertEqual(warn["code"], "ambiguous")
        self.assertEqual(set(warn["alternatives"]) | {three["data"]["concept"]["id"]},
                         {"j_pyth", "def_067", "res_001"})
        self.assertEqual([a["id"] for a in three["data"]["alternatives"]], ["j_pyth", "res_001"])
        self.assertIn("3 个节点", warn["message"])


class CrossEndpointConsistencyTests(unittest.TestCase):
    """The page's KM.* logic and the Python tool layer must agree.

    A tiny Node harness loads search_data.js + the KM block of math-map.html in a
    sandbox (no browser), then compares results with the tool layer for every
    node and a fixed query set.
    """

    def setUp(self):
        from mathmap import tools
        self.T = tools

    @unittest.skipUnless(__import__("shutil").which("node"), "node is not available")
    def test_km_and_tools_agree_on_all_basic_calls(self):
        harness = r"""
const fs = require('fs'), vm = require('vm');
const root = process.argv[2];
const html = fs.readFileSync(root + '/math-map.html', 'utf8');
const start = html.indexOf('const KM = (function () {');
const end = html.indexOf('window.KM = KM;', start) + 'window.KM = KM;'.length;
const code = html.slice(start, end);
const sandbox = { window: {}, MM_LANG: () => 'zh', console };
vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(root + '/search_data.js', 'utf8'), sandbox);
vm.runInContext(code, sandbox);
const KM = sandbox.window.KM, S = sandbox.window.MM_SEARCH;
const out = { path: {}, search: {}, resolve: {} };
const QS = ['RH', 'zeta', 'ζ(s)', 'S_4', 'S₄', 's4', 'PSPACE', 'Fourier', '傅里叶', 'Riemann hypothesis',
            'Pythagorean', 'a²+b²=c²', '勾股定理', '欧氏几何', 'subspace', '向量空间', 'linear map', 'linear map',
            '群作用', '线性同构', '外代数', '辛几何', 'C₃', '特征值', 'K3 曲面', '费马大定理', '微积分基本定理',
            'basis', 'dimension', 'vector space', '同态', '张量代数', 'def_208', 's_frac', '不存在的东西'];
for (const q of QS) out.search[q] = KM.search(q, 10).map(x => x.id);
for (const id of S.nodes.map(n => n.id)) {
  for (const known of ['none', '高中', '本科']) {
    const r = KM.path(id, known, false, [], [], []);
    out.path[id + '|' + known] = {
      ok: r.ok, status: r.status, steps: r.steps.map(s => s.id),
      csteps: r.concept_steps.map(s => s.id), concepts: r.concepts,
      plan: r.plan.map(p => p.id + ':' + p.kind), via: r.via, home: r.homeCells
    };
  }
}
out.path['multi|none'] = (function () { const r = KM.path(['b_calc', 'def_201'], 'none', false, [], [], []);
  return { ok: r.ok, status: r.status, omitted: r.omitted_goals, steps: r.steps.map(s => s.id),
           csteps: r.concept_steps.map(s => s.id), via: r.via }; })();
for (const q of ['def_208', '线性映射', '向量空间', '子空间', 'b_linalg', '勾股定理', '欧氏几何', '不存在']) {
  const n = KM.resolve(q);
  out.resolve[q] = n ? n.id : null;
}
console.log(JSON.stringify(out));
"""
        script = ROOT / "tests" / "_km_harness.js"
        script.write_text(harness, encoding="utf-8")
        try:
            proc = subprocess.run(["node", str(script), str(ROOT)], cwd=ROOT,
                                  capture_output=True, text=True, timeout=120)
        finally:
            script.unlink(missing_ok=True)
        self.assertEqual(proc.returncode, 0, proc.stderr[-2000:])
        js = json.loads(proc.stdout)
        import mathmap as mm
        # search parity
        for q, ids in js["search"].items():
            env = self.T.call_tool("search_concepts", {"query": q, "limit": 10})
            got = [r["id"] for r in env["data"]["results"]]
            self.assertEqual(got, ids, q)
        # path parity for every node against two known stages
        for key, want in js["path"].items():
            if key == "multi|none":
                continue
            nid, known = key.split("|")
            env = self.T.call_tool("plan_learning_path",
                                   {"target": nid, "known": None if known == "none" else known})
            d = env["data"]
            got = {
                "ok": d["path_available"], "status": d["status"],
                "steps": [s["id"] for s in d["steps"]],
                "csteps": [s["id"] for s in d["concept_steps"]],
                "concepts": d["concepts"],
                "plan": [f"{p['id']}:{p['kind']}" for p in d["plan"]],
                "via": d["resolved_via"], "home": d["home_cells"],
            }
            self.assertEqual(got, want, key)
        # resolve parity through get_concept
        for q, want_id in js["resolve"].items():
            env = self.T.call_tool("get_concept", {"ref": q})
            if want_id is None:
                self.assertFalse(env["ok"], q)
            else:
                self.assertEqual(env["data"]["concept"]["id"], want_id, q)


class ToolCliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "mathmap.tools", *args], cwd=ROOT,
                              capture_output=True, text=True, timeout=120)

    def test_list_and_single_call(self):
        listed = self.run_cli("--list")
        self.assertEqual(listed.returncode, 0)
        specs = json.loads(listed.stdout)
        self.assertEqual([s["name"] for s in specs], list(TOOLS))
        called = self.run_cli("search_concepts", '{"query": "群作用", "limit": 2}')
        self.assertEqual(called.returncode, 0, called.stderr)
        env = json.loads(called.stdout)
        self.assertTrue(env["ok"])
        self.assertEqual(env["data"]["results"][0]["id"], "def_207")
        # key-value form works too
        kv = self.run_cli("get_concept", "--ref", "def_215", "--lang", "en")
        env2 = json.loads(kv.stdout)
        self.assertEqual(env2["data"]["concept"]["name"], "Linear map")

    def test_failures_and_usage_errors_have_nonzero_exit(self):
        not_found = self.run_cli("get_concept", '{"ref": "量子纠缠"}')
        self.assertEqual(not_found.returncode, 1)
        self.assertEqual(json.loads(not_found.stdout)["error"]["code"], "not_found")
        bad = self.run_cli("get_concept", '{"ref":')
        self.assertEqual(bad.returncode, 2)
        self.assertFalse(json.loads(bad.stdout)["ok"])
        bad_flag = self.run_cli("get_concept", "--bogus")
        self.assertEqual(bad_flag.returncode, 2)


if __name__ == "__main__":
    unittest.main()
