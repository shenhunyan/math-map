"""Checks for Math Map's identity, relationship and compatibility contracts.

Run with either ``python -m pytest tests -q`` or ``python -m unittest discover -s tests -v``.
No third-party test runner or JSON Schema package is required.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from collections import deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

DATA = ROOT / "data"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def read_js_object(path: Path, prefix: str):
    text = path.read_text(encoding="utf-8")
    pos = text.index(prefix)
    return json.JSONDecoder().raw_decode(text[text.index("{", pos):])[0]


class SourceDataTests(unittest.TestCase):
    def setUp(self):
        self.cells = load(DATA / "cells.json")["cells"]
        self.defs = load(DATA / "defs.json")["defs"]
        self.results = [row for group in load(DATA / "results.json")["groups"] for row in group["rows"]]
        self.nodes = load(DATA / "nodes.json")["nodes"]
        self.edges = load(DATA / "relations.json")["relations"]
        self.ids = load(DATA / "ids.json")
        self.node_ids = {node["id"] for node in self.nodes}

    def test_baseline_counts_are_preserved(self):
        self.assertEqual(len(self.cells), 24)
        self.assertEqual(len(self.defs), 202)
        self.assertEqual(len(self.results), 38)
        self.assertEqual(len(self.nodes), 264)
        self.assertEqual(len(self.edges), 117)
        self.assertEqual(sum(len(row["pre"]) for row in self.cells), 36)
        self.assertEqual(sum(len(row["soft"]) for row in self.cells), 3)
        self.assertEqual(sum(len(row["rel"]) for row in self.results), 64)

    def test_all_nodes_have_unique_permanent_ids(self):
        self.assertEqual(len(self.node_ids), len(self.nodes))
        self.assertEqual(set(self.ids["cells"]), {row["id"] for row in self.cells})
        self.assertEqual(set(self.ids["definitions"]), set(self.defs))
        self.assertEqual(set(self.ids["results"]), {row["n"] for row in self.results})
        for row in self.defs.values():
            self.assertRegex(row["id"], r"^def_\d{3}$")
        for row in self.results:
            self.assertRegex(row["id"], r"^res_\d{3}$")

    def test_every_edge_target_exists_and_relation_is_legal(self):
        allowed = {"requires", "result_relation", "placement_reference"}
        seen_ids = set()
        for edge in self.edges:
            self.assertIn(edge["type"], allowed)
            self.assertIn(edge["from"], self.node_ids, edge)
            self.assertIn(edge["to"], self.node_ids, edge)
            self.assertNotIn(edge["id"], seen_ids)
            seen_ids.add(edge["id"])

    def test_prerequisite_graph_is_acyclic_and_soft_is_marked(self):
        graph = {}
        for row in self.cells:
            graph[row["id"]] = list(row["pre"])
        indegree = {key: 0 for key in graph}
        children = {key: [] for key in graph}
        for parent, children_list in graph.items():
            for child in children_list:
                indegree[parent] += 1
                children[child].append(parent)
        queue = deque(key for key, value in indegree.items() if value == 0)
        visited = 0
        while queue:
            parent = queue.popleft()
            visited += 1
            for child in children[parent]:
                indegree[child] -= 1
                if not indegree[child]:
                    queue.append(child)
        self.assertEqual(visited, len(graph), "cycle in cell prerequisites")
        strong = [e for e in self.edges if e["type"] == "requires" and e.get("strength") == "required"]
        weak = [e for e in self.edges if e["type"] == "requires" and e.get("strength") == "soft"]
        self.assertEqual(len(strong), 36)
        self.assertEqual(len(weak), 3)

    def test_placement_targets_are_literal_and_documented(self):
        audit = load(DATA / "data_audit.json")
        self.assertEqual(len(audit["ambiguous_placement"]), 2)
        self.assertEqual(len(audit["placement_definition_targets"]), 12)
        self.assertEqual(audit["relations_by_type"]["placement_reference"], 14)
        self.assertEqual(audit["unresolved_relation_targets"], [])
        placement = [e for e in self.edges if e["type"] == "placement_reference"]
        self.assertEqual(len(placement), 14)
        ambiguous = {e["from"] for e in placement if e.get("review_status") == "ambiguous_label"}
        self.assertEqual(len(ambiguous), 2)
        definition_only = {e["from"] for e in placement if e.get("review_status") == "definition_target_not_cell"}
        self.assertEqual(len(definition_only), 12)
        self.assertEqual(audit["placement_resolution"],
                         {"cell-name-preferred (same as jumpTo)": 2, "definition-key": 12})

    def test_schema_files_are_well_formed_json(self):
        schemas = sorted((DATA / "schema").glob("*.json"))
        self.assertEqual(len(schemas), 6)
        for path in schemas:
            doc = load(path)
            self.assertIn("$schema", doc)
            self.assertIn("$id", doc)


class PythonPackageTests(unittest.TestCase):
    def setUp(self):
        import mathmap
        self.mm = mathmap

    def test_legacy_api_shape_and_one_extra_id_field(self):
        self.assertEqual(len(self.mm.cells()), 24)
        row = self.mm.cells()[0]
        self.assertEqual(row["id"], "s_frac")
        self.assertEqual(len(self.mm.defs()), 202)
        self.assertEqual(len(self.mm.results()), 38)
        self.assertEqual(len(self.mm.tables()), 16)
        self.assertEqual(len(self.mm.nodes()), 264)
        self.assertEqual(len(self.mm.relations()), 117)
        self.assertIn("id", self.mm.defs()["定点"])

    def test_lookup_by_legacy_key_and_permanent_id(self):
        self.assertEqual(self.mm.cell("s_frac")["name"], "分数与小数")
        self.assertEqual(self.mm.cell("分数与小数")["id"], "s_frac")
        self.assertEqual(self.mm.definition("def_001")["k"], "0 维仿射簇")
        self.assertEqual(self.mm.result("res_001")["n"], "勾股定理")
        self.assertEqual(self.mm.get("def_001")["k"], "0 维仿射簇")

    def test_search_aliases_and_case(self):
        self.assertEqual(self.mm.search("s_frac")[0]["id"], "s_frac")
        self.assertIn("勾股定理", [r["name"] for r in self.mm.search("Pythagorean") if r["type"] == "result"])
        self.assertTrue(self.mm.search("  riemann  "))

    def test_prerequisite_and_successor_traversal(self):
        direct = self.mm.prerequisites("b_calc")
        self.assertEqual(set(direct), {"j_func", "g_seq", "g_trig"})
        closure = set(self.mm.prerequisites("b_calc", recursive=True))
        self.assertIn("s_letter", closure)
        self.assertIn("b_calc", self.mm.successors("j_func"))

    def test_soft_requirements_are_not_in_required_closure(self):
        self.assertEqual(self.mm.prerequisites("b_linalg"), ["b_linsys"])
        self.assertNotIn("b_vec3", self.mm.prerequisites("b_linalg", recursive=True))
        self.assertNotIn("g_conic", self.mm.prerequisites("b_linalg", recursive=True))

    def test_moving_display_key_keeps_permanent_id_and_alias(self):
        import importlib.util
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "data"
            copy.mkdir()
            for name in ["cells.json", "defs.json", "results.json", "ids.json"]:
                (copy / name).write_bytes((DATA / name).read_bytes())
            spec = importlib.util.spec_from_file_location("mathmap_build", ROOT / "build_dataset.py")
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            mod.DATA = copy
            defs = load(copy / "defs.json")["defs"]
            old = defs.pop("定点")
            defs["点（改名）"] = old
            old_id = old["id"]
            (copy / "defs.json").write_text(json.dumps({"defs": defs}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            reg = mod.load_or_create_ids(load(copy / "cells.json")["cells"], defs,
                                         [r for g in load(copy / "results.json")["groups"] for r in g["rows"]])
            self.assertEqual(reg["definitions"]["点（改名）"], old_id)
            self.assertEqual(reg["aliases"]["definition"]["定点"], old_id)

    def test_export_formats_and_data_bundle(self):
        graph = ET.fromstring(self.mm.export("graphml"))
        self.assertTrue(graph.tag.endswith("graphml"))
        data = json.loads(self.mm.export("json"))
        self.assertEqual(data["counts"], {"nodes": 264, "relations": 117})
        csv_text = self.mm.export("csv")
        self.assertIn("[nodes]", csv_text)
        self.assertIn("[relations]", csv_text)
        zip_path = DATA / "export" / "math-map-data.zip"
        with zipfile.ZipFile(zip_path) as zf:
            self.assertIn("manifest.json", zf.namelist())
            manifest = json.loads(zf.read("manifest.json"))
            self.assertEqual(manifest["counts"], {"nodes": 264, "relations": 117})
            self.assertIsNone(zf.testzip())

    def test_csv_and_graphml_exports_are_writable(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            self.mm.export("json", out / "graph.json")
            self.mm.export("graphml", out / "graph.graphml")
            self.mm.export("csv", out / "csv")
            self.assertEqual((out / "graph.json").read_text(encoding="utf-8"), self.mm.export("json"))
            self.assertTrue((out / "graph.graphml").is_file())
            with (out / "csv" / "nodes.csv").open(encoding="utf-8-sig") as fh:
                nodes = list(csv.DictReader(fh))
            with (out / "csv" / "relations.csv").open(encoding="utf-8-sig") as fh:
                rels = list(csv.DictReader(fh))
            self.assertEqual(len(nodes), 264)
            self.assertEqual(len(rels), 117)

    def test_relations_cover_existing_semantics(self):
        strong = [r for r in self.mm.relations() if r["type"] == "requires" and r.get("strength") == "required"]
        soft = [r for r in self.mm.relations() if r["type"] == "requires" and r.get("strength") == "soft"]
        res = [r for r in self.mm.relations() if r["type"] == "result_relation"]
        place = [r for r in self.mm.relations() if r["type"] == "placement_reference"]
        self.assertEqual((len(strong), len(soft), len(res), len(place)), (36, 3, 64, 14))
        reciprocal = [r for r in res if r.get("reciprocal")]
        self.assertEqual(len(reciprocal), 58)
        for edge in self.mm.relations():
            self.assertTrue(edge["label_zh"] and edge["label_en"] and edge["provenance"])

    def test_derived_files_match_package_copies(self):
        for name in ["cells.json", "defs.json", "results.json", "nodes.json", "relations.json", "ids.json"]:
            self.assertEqual(load(DATA / name), load(ROOT / "mathmap" / "data" / name), name)
        for schema in sorted((DATA / "schema").glob("*.json")):
            pkg = ROOT / "mathmap" / "data" / "schema" / schema.name
            self.assertTrue(pkg.is_file(), schema.name)
            self.assertEqual(load(schema), load(pkg), schema.name)


class BrowserContractTests(unittest.TestCase):
    def setUp(self):
        self.mm = ROOT / "math-map.html"
        self.index = ROOT / "index.html"

    def test_page_version_and_links(self):
        page = self.mm.read_text(encoding="utf-8")
        self.assertIn("<title>数学地图 · v1.23</title>", page)
        self.assertIn('meta name="description"', page)
        self.assertIn('property="og:title"', page)
        self.assertIn("three worked journeys", (ROOT / "README.md").read_text(encoding="utf-8").lower())

    def test_legacy_titles_and_ids_remain_consistent(self):
        cells = load(DATA / "cells.json")["cells"]
        by_id = {row["id"]: row for row in cells}
        self.assertEqual(len(by_id), 24)
        self.assertEqual(by_id["s_frac"]["name"], "分数与小数")
        for row in cells:
            for old in row["pre"] + row["soft"]:
                self.assertIn(old, by_id)
        rows = [row for group in load(DATA / "results.json")["groups"] for row in group["rows"]]
        self.assertEqual(set(load(DATA / "ids.json")["results"]), {row["n"] for row in rows})

    def test_page_definition_sync(self):
        import subprocess
        proc = subprocess.run([sys.executable, str(ROOT / "sync_defs.py"), "--check"],
                              cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_route_parser_recognizes_legacy_fragments(self):
        page = self.mm.read_text(encoding="utf-8")
        for marker in ["if (h.indexOf('c/') === 0)", "if (h.indexOf('d/') === 0)", "if (h.indexOf('r/') === 0)"]:
            self.assertIn(marker, page)
        for marker in ["c/", "d/", "r/", "openNode"]:
            self.assertIn(marker, page)

    def test_schema_matches_actual_node_and_relation_fields(self):
        nodes = load(DATA / "nodes.json")["nodes"]
        relations_doc = load(DATA / "relations.json")
        schema = load(DATA / "schema" / "relations.schema.json")
        required = set(schema["properties"]["relations"]["items"]["required"])
        for node in nodes:
            self.assertEqual({"id", "type", "name_zh", "name_en", "aliases", "source", "source_key"} - set(node), set())
        for edge in relations_doc["relations"]:
            self.assertLessEqual(required, set(edge), edge)


class NodeRunnerTests(unittest.TestCase):
    @unittest.skipUnless(__import__("shutil").which("node"), "node is not available")
    def test_var_closure_runner(self):
        import subprocess
        proc = subprocess.run(["node", str(ROOT / "verify_closure.js")], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
