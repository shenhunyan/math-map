"""v1.38 knowledge-point layer tests: data contract, prerequisite graph, tool,
page rendering payload and English-mode behaviour.  Standard library only.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DATA = ROOT / "data"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


class KnowledgeDataTests(unittest.TestCase):
    def setUp(self):
        self.doc = load(DATA / "knowledge.json")
        self.points = self.doc["points"]
        self.cells = {c["id"]: c for c in load(DATA / "cells.json")["cells"]}
        self.by_id = {p["id"]: p for p in self.points}

    def test_coverage_is_primary_school_and_aligned_with_cell_items(self):
        self.assertEqual(self.doc["_meta"]["count"], 30)
        self.assertEqual(len(self.points), 30)
        self.assertEqual(sorted({p["cell"] for p in self.points}),
                         ["s_area", "s_coord", "s_frac", "s_letter", "s_prop", "s_stat"])
        for cid in {p["cell"] for p in self.points}:
            self.assertEqual(self.cells[cid]["stage"], "小学")
            rows = sorted((p for p in self.points if p["cell"] == cid), key=lambda p: p["item_index"])
            self.assertEqual([p["item_index"] for p in rows], list(range(len(self.cells[cid]["items"]))))
            for p in rows:
                self.assertEqual(p["item"], self.cells[cid]["items"][p["item_index"]], p["id"])
                self.assertEqual(p["id"], f"kp_{cid}_{p['item_index']}")

    def test_every_point_has_an_example_and_tier1_drills(self):
        for p in self.points:
            with self.subTest(point=p["id"]):
                self.assertTrue(p["point"].strip())
                self.assertTrue(p["formula"].strip())
                self.assertTrue(p["source"].strip())
                ex = p["example"]
                self.assertTrue(ex["q"].strip())
                self.assertGreaterEqual(len(ex["steps"]), 1)
                self.assertTrue(ex["answer"].strip())
                self.assertGreaterEqual(len(p["drills"]), 1)
                for d in p["drills"]:
                    self.assertIn(d["kind"], ("fill", "choice"))
                    self.assertTrue(d["q"].strip() and d["a"].strip() and d["explain"].strip())
                    if d["kind"] == "choice":
                        self.assertGreaterEqual(len(d["opts"]), 2)
                        self.assertIn(d["a"], "ABCD"[:len(d["opts"])])
                    else:
                        self.assertNotIn("opts", d)
        self.assertEqual(sum(len(p["drills"]) for p in self.points), 60)
        self.assertEqual(sum(1 for p in self.points if p["example"]), 30)

    def test_prerequisites_are_known_and_acyclic(self):
        for p in self.points:
            for pre in p["pre"]:
                self.assertIn(pre, self.by_id, p["id"])

        state: dict[str, int] = {}

        def visit(pid: str):
            state[pid] = 1
            for pre in self.by_id[pid]["pre"]:
                if state.get(pre) == 1:
                    self.fail(f"cycle through {pre}")
                if state.get(pre) is None:
                    visit(pre)
            state[pid] = 2

        for pid in self.by_id:
            if state.get(pid) is None:
                visit(pid)
        # every root in the layer is a real starting point, not a dead end
        roots = [p["id"] for p in self.points if not p["pre"]]
        self.assertGreaterEqual(len(roots), 5)
        self.assertGreaterEqual(sum(len(p["pre"]) for p in self.points), 25)
        # cross-cell links exist (knowledge points chain across the 6 cells)
        cross = [(p["id"], pre) for p in self.points for pre in p["pre"]
                 if self.by_id[pre]["cell"] != p["cell"]]
        self.assertGreater(len(cross), 0)

    def test_package_helpers(self):
        import mathmap as mm
        self.assertEqual(len(mm.knowledge_points()), 30)
        self.assertEqual(mm.knowledge_point("kp_s_frac_0")["item"], "自然数、整数、分数、小数")
        self.assertIsNone(mm.knowledge_point("kp_nope"))
        self.assertEqual(mm.knowledge_pre("kp_s_frac_2"), ["kp_s_frac_1", "kp_s_frac_3"])
        closure = set(mm.knowledge_pre("kp_s_frac_4", recursive=True))
        self.assertTrue({"kp_s_frac_0", "kp_s_frac_1", "kp_s_frac_3"} <= closure)
        with self.assertRaises(KeyError):
            mm.knowledge_pre("kp_nope")

    def test_mirror_and_bundle_contain_knowledge(self):
        self.assertEqual(load(ROOT / "mathmap" / "data" / "knowledge.json"), self.doc)
        import zipfile
        z = zipfile.ZipFile(DATA / "export" / "math-map-data.zip")
        self.assertIn("knowledge.json", z.namelist())
        self.assertEqual(json.loads(z.read("knowledge.json"))["_meta"]["count"], 30)

    def test_kp_data_js_is_in_sync(self):
        text = (ROOT / "kp_data.js").read_text(encoding="utf-8")
        marker = "window.MM_KP = "
        pos = text.index(marker) + len(marker)
        doc = json.JSONDecoder().raw_decode(text[pos:])[0]
        self.assertEqual(doc["version"], self.doc["_meta"]["version"])
        self.assertEqual(doc["points"], self.points)


class KnowledgeToolTests(unittest.TestCase):
    def setUp(self):
        from mathmap import tools
        self.T = tools

    def test_tool_is_registered_and_rejects_bad_shapes(self):
        names = [s["name"] for s in self.T.list_tools()]
        self.assertIn("get_knowledge_point", names)
        for args, code in [
            ({}, "invalid_argument"),
            ({"item_index": 0}, "invalid_argument"),
            ({"cell": 123}, "invalid_argument"),
            ({"cell": "s_frac", "bogus": 1}, "invalid_argument"),
            ({"cell": "b_calc"}, "not_found"),
            ({"cell": "s_frac", "item_index": 99}, "not_found"),
            ({"cell": "s_frac", "item_index": "x"}, "invalid_argument"),
            ({"point_id": "kp_nope"}, "not_found"),
        ]:
            env = self.T.call_tool("get_knowledge_point", args)
            self.assertFalse(env["ok"], args)
            self.assertEqual(env["error"]["code"], code, (args, env["error"]))

    def test_whole_cell_and_one_item(self):
        env = self.T.call_tool("get_knowledge_point", {"cell": "s_frac"})
        self.assertTrue(env["ok"])
        self.assertEqual(env["data"]["count"], 5)
        self.assertEqual([p["id"] for p in env["data"]["points"]],
                         ["kp_s_frac_0", "kp_s_frac_1", "kp_s_frac_2", "kp_s_frac_3", "kp_s_frac_4"])
        one = self.T.call_tool("get_knowledge_point", {"cell": "s_frac", "item_index": 3})
        self.assertEqual(one["data"]["count"], 1)
        p = one["data"]["points"][0]
        self.assertEqual(p["item"], "分数与除法的关系")
        self.assertEqual(p["pre"], ["kp_s_frac_0", "kp_s_frac_1"])
        self.assertTrue(p["example"]["steps"])
        self.assertEqual(len(p["drills"]), 2)
        by_ref = self.T.call_tool("get_knowledge_point", {"ref": "s_frac", "item_index": 3})
        self.assertEqual(by_ref["data"]["points"], one["data"]["points"])

    def test_point_id_and_cell_name_resolution(self):
        env = self.T.call_tool("get_knowledge_point", {"point_id": "kp_s_letter_4"})
        self.assertEqual(env["data"]["points"][0]["item"], "鸡兔同笼")
        by_name = self.T.call_tool("get_knowledge_point", {"ref": "统计三中心"})
        self.assertEqual(by_name["data"]["cell"], "s_stat")
        self.assertEqual(by_name["data"]["count"], 5)

    def test_english_mode_marks_chinese_only_content(self):
        env = self.T.call_tool("get_knowledge_point", {"cell": "s_frac", "lang": "en"})
        self.assertTrue(env["ok"])
        self.assertEqual(env["data"]["cell_name"], "Fractions and decimals")
        self.assertTrue(env["data"]["points"][0]["language_note"])
        self.assertEqual(env["data"]["points"][0]["point"], self.T.call_tool(
            "get_knowledge_point", {"cell": "s_frac"})["data"]["points"][0]["point"])

    def test_get_concept_cell_reports_knowledge_point_ids(self):
        env = self.T.call_tool("get_concept", {"ref": "s_frac"})
        c = env["data"]["concept"]
        self.assertEqual(c["knowledge_point_count"], 5)
        self.assertEqual(c["knowledge_point_ids"], [f"kp_s_frac_{i}" for i in range(5)])
        none = self.T.call_tool("get_concept", {"ref": "b_calc"})["data"]["concept"]
        self.assertEqual(none["knowledge_point_count"], 0)


class KnowledgePageTests(unittest.TestCase):
    def test_page_wires_kp_layer(self):
        page = (ROOT / "math-map.html").read_text(encoding="utf-8")
        for marker in ['<script src="kp_data.js"></script>', 'id="mKp"', "function renderKp(cell)",
                       "window.MM_KP", "data-kp-ans", "data-kp-jump"]:
            self.assertIn(marker, page)
        self.assertIn("kp_data.js", (ROOT / "build_single.py").read_text(encoding="utf-8"))

    @unittest.skipUnless(__import__("shutil").which("node"), "node is not available")
    def test_render_kp_payload_in_node(self):
        """Extract renderKp and run it against a stub DOM to confirm the six
        primary cells render 5 points each with answers hidden by default."""
        harness = r"""
const fs = require('fs');
const root = process.argv[2];
const html = fs.readFileSync(root + '/math-map.html', 'utf8');
const start = html.indexOf('/* v1.38：课程格的知识点详情');
const end = html.indexOf('function openModal(cell, coord)');
if (start < 0 || end < 0) { console.log(JSON.stringify({ error: 'renderKp not found' })); process.exit(0); }
const code = html.slice(start, end);
const box = { style: { display: 'none' }, innerHTML: '', querySelectorAll: () => [] };
const sandbox = {
  window: { MM_KP: null }, document: { getElementById: (id) => (id === 'mKp' ? box : null) },
  MM_LANG: () => 'zh', console,
};
const vm = require('vm');
sandbox.window = vm.createContext(sandbox);
vm.runInContext(fs.readFileSync(root + '/kp_data.js', 'utf8'), sandbox);
vm.runInContext(code, sandbox);
const out = {};
out.hasRender = typeof sandbox.renderKp === 'function';
for (const cid of ['s_frac', 's_letter', 's_area', 's_prop', 's_coord', 's_stat', 'j_quad']) {
  box.style.display = 'none'; box.innerHTML = '';
  sandbox.renderKp({ id: cid });
  const htmlOut = box.innerHTML;
  out[cid] = {
    shown: box.style.display === 'block',
    details: (htmlOut.match(/class="kp-item"/g) || []).length,
    examples: (htmlOut.match(/class="kp-ex"/g) || []).length,
    drills: (htmlOut.match(/class="kp-drill"/g) || []).length,
    answersHidden: (htmlOut.match(/kp-ansbox" style="display:none/g) || []).length,
    answersShown: (htmlOut.match(/kp-ansbox" style="display:inline/g) || []).length,
    preLinks: (htmlOut.match(/data-kp-jump=/g) || []).length,
    unescaped: /<script|onerror=/.test(htmlOut),
  };
}
console.log(JSON.stringify(out));
"""
        script = ROOT / "tests" / "_kp_harness.js"
        script.write_text(harness, encoding="utf-8")
        try:
            proc = subprocess.run(["node", str(script), str(ROOT)], cwd=ROOT,
                                  capture_output=True, text=True, timeout=120)
        finally:
            script.unlink(missing_ok=True)
        self.assertEqual(proc.returncode, 0, proc.stderr[-1000:])
        out = json.loads(proc.stdout)
        self.assertTrue(out.pop("hasRender"))
        for cid in ("s_frac", "s_letter", "s_area", "s_prop", "s_coord", "s_stat"):
            got = out[cid]
            self.assertTrue(got["shown"], cid)
            self.assertEqual(got["details"], 5, cid)
            self.assertEqual(got["examples"], 5, cid)
            self.assertEqual(got["drills"], 10, cid)
            self.assertEqual(got["answersHidden"], 10, cid)
            self.assertEqual(got["answersShown"], 0, cid)
            self.assertFalse(got["unescaped"], cid)
        # non-primary cells show nothing (no knowledge layer)
        self.assertFalse(out["j_quad"]["shown"])


if __name__ == "__main__":
    unittest.main()
