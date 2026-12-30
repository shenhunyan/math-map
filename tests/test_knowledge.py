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

    def test_coverage_is_all_24_cells_and_aligned_with_cell_items(self):
        """v1.40: every course cell (primary → undergraduate) carries one point per item."""
        total = sum(len(c["items"]) for c in self.cells.values())
        self.assertEqual(total, 125)
        self.assertEqual(self.doc["_meta"]["count"], total)
        self.assertEqual(len(self.points), total)
        self.assertEqual(sorted({p["cell"] for p in self.points}), sorted(self.cells))
        self.assertEqual({self.cells[c]["stage"] for c in self.cells}, {"小学", "初中", "高中", "本科"})
        for cid in self.cells:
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
        self.assertEqual(sum(len(p["drills"]) for p in self.points), 250)
        self.assertEqual(sum(1 for p in self.points if p["example"]), 125)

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
        # cross-cell links exist (knowledge points chain across all cells)
        cross = [(p["id"], pre) for p in self.points for pre in p["pre"]
                 if self.by_id[pre]["cell"] != p["cell"]]
        self.assertGreater(len(cross), 0)

    def test_package_helpers(self):
        import mathmap as mm
        self.assertEqual(len(mm.knowledge_points()), 125)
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
        self.assertEqual(json.loads(z.read("knowledge.json"))["_meta"]["count"], 125)

    def test_kaoyan_syllabus_layer(self):
        """v1.40: exam-syllabus overlay — 3 exams, 15 chapters, every kp reference exists."""
        ky = self.doc["kaoyan"]
        self.assertEqual([e["id"] for e in ky["_meta"]["exams"]], ["math1", "math2", "math3"])
        self.assertEqual(len(ky["chapters"]), 15)
        subjects = {c["subject"] for c in ky["chapters"]}
        self.assertEqual(subjects, {"高等数学", "线性代数", "概率论与数理统计"})
        for ch in ky["chapters"]:
            self.assertTrue(ch["topics"])
            self.assertTrue(ch["kp"])
            for k in ch["kp"]:
                self.assertIn(k, self.by_id, ch["id"])
            d = ch["drill"]
            self.assertTrue(d["q"].strip() and d["a"].strip() and d["explain"].strip())
        # 数学二不考概率论；数学三不考假设检验（该章只标在 math1）
        for ch in ky["chapters"]:
            if ch["subject"] == "概率论与数理统计":
                self.assertNotIn("math2", ch["exams"], ch["id"])
        # 每章的考试编号都在三套卷内；数学二完全不出现在概率章
        exam_ids = {e["id"] for e in ky["_meta"]["exams"]}
        for ch in ky["chapters"]:
            self.assertTrue(set(ch["exams"]) <= exam_ids, ch["id"])
            self.assertTrue(ch["exams"])
        # 含 triple / 曲面积分 topics 的章只应标给 math1（数二数三不考）
        geo = [c for c in ky["chapters"] if any("三重积分" in t for t in c["topics"])][0]
        self.assertIn("math1", geo["exams"])
        # 数学二不考无穷级数：注明在级数章的 note 里
        series = [c for c in ky["chapters"] if "级数" in c["chapter"]][0]
        self.assertIn("数二不考无穷级数", series["note"])
        # not_exam list only cites real points
        for k in ky["not_exam"]["kp"]:
            self.assertIn(k, self.by_id)

    def test_kaoyan_v142_structure(self):
        """v1.42: paper structure, per-exam weights/exclusions, qtypes per chapter."""
        ky = self.doc["kaoyan"]
        paper = ky["_meta"]["paper"]
        self.assertEqual(paper["full_score"], 150)
        self.assertEqual(paper["duration_min"], 180)
        secs = {x["name"]: x for x in paper["sections"]}
        self.assertEqual(secs["单项选择题"]["count"], 10)
        self.assertEqual(secs["单项选择题"]["score"], 50)
        self.assertEqual(secs["填空题"]["count"], 6)
        self.assertEqual(secs["填空题"]["score"], 30)
        self.assertEqual(secs["解答题"]["count"], 6)
        self.assertEqual(secs["解答题"]["score"], 70)
        self.assertEqual(sum(x["score"] for x in paper["sections"]), 150)
        weights = {}
        for e in ky["_meta"]["exams"]:
            self.assertTrue(e.get("weights"), e["id"])
            self.assertEqual(sum(e["weights"].values()), 100, e["id"])
            weights[e["id"]] = e["weights"]
            self.assertTrue(e.get("excluded"), e["id"])
            self.assertTrue(e.get("excluded_note"), e["id"])
        self.assertNotIn("概率论与数理统计", weights["math2"])
        self.assertEqual(weights["math2"]["高等数学"], 78)
        self.assertEqual(weights["math1"]["高等数学"], 56)
        # math2 excludes series & probability; math3 excludes 傅里叶级数
        self.assertTrue(any("无穷级数" in x for x in ky["_meta"]["exams"][1]["excluded"]))
        self.assertIn("概率论与数理统计", ky["_meta"]["exams"][1]["excluded"])
        self.assertTrue(any("傅里叶级数" in x for x in ky["_meta"]["exams"][2]["excluded"]))
        # every chapter has typical question types
        for ch in ky["chapters"]:
            self.assertTrue(ch.get("qtypes"), ch["id"])
            self.assertTrue(all(isinstance(x, str) and x.strip() for x in ch["qtypes"]))
        # prerequisite-only counts per exam (computed from pre edges, direct kp excluded)
        expect = {"math1": 31, "math2": 27, "math3": 33}
        for eid, want in expect.items():
            direct = {}
            for ch in ky["chapters"]:
                if eid in ch["exams"]:
                    for k in ch["kp"]:
                        direct[k] = 1
            closure: dict[str, int] = {}
            stack = list(direct)
            while stack:
                x = stack.pop()
                for pre in self.by_id[x]["pre"]:
                    if pre in self.by_id and pre not in closure and pre not in direct:
                        closure[pre] = 1
                        stack.append(pre)
            self.assertEqual(len(closure), want, eid)
            # every prerequisite-only id is a real point and not directly attached
            for k in closure:
                self.assertIn(k, self.by_id)
                self.assertNotIn(k, direct)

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
            ({"cell": "b_calc", "item_index": 99}, "not_found"),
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
        b = self.T.call_tool("get_concept", {"ref": "b_calc"})["data"]["concept"]
        self.assertEqual(b["knowledge_point_count"], 7)
        self.assertEqual(b["knowledge_point_ids"], [f"kp_b_calc_{i}" for i in range(7)])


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
        # v1.40: middle / high / undergraduate cells carry the layer too
        got = out["j_quad"]
        self.assertTrue(got["shown"])
        self.assertEqual(got["details"], 5)
        self.assertEqual(got["examples"], 5)
        self.assertEqual(got["drills"], 10)
        self.assertEqual(got["answersHidden"], 10)
        self.assertFalse(got["unescaped"])


if __name__ == "__main__":
    unittest.main()
