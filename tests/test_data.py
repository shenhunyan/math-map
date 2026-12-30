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
from collections import Counter, deque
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
        self.assertEqual(len(self.defs), 216)
        self.assertEqual(len(self.results), 38)
        self.assertEqual(len(self.nodes), 278)
        self.assertEqual(len(self.edges), 539)
        self.assertEqual(sum(len(row["pre"]) for row in self.cells), 31)
        self.assertEqual(sum(len(row["soft"]) for row in self.cells), 7)
        self.assertEqual(sum(len(row["rel"]) for row in self.results), 64)
        by_type = Counter(edge["type"] for edge in self.edges)
        self.assertEqual(by_type["requires"], 171)
        self.assertEqual(by_type["recommended_before"], 10)
        self.assertEqual(by_type["part_of"], 53)
        self.assertEqual(by_type["special_case_of"], 31)
        self.assertEqual(by_type["subgroup_of"], 7)
        self.assertEqual(by_type["quotient_of"], 4)
        self.assertEqual(by_type["related_to"], 173)
        self.assertEqual(by_type["applies_to"], 1)
        self.assertEqual(by_type["instance_of"], 5)
        self.assertEqual(by_type["result_relation"], 64)
        self.assertEqual(by_type["placement_reference"], 14)
        self.assertEqual(len(self.node_ids), 278)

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
        allowed = {"requires", "recommended_before", "part_of", "special_case_of", "instance_of",
                   "equivalent_to", "represented_by", "related_to", "subgroup_of", "quotient_of", "applies_to",
                   "result_relation", "placement_reference"}
        seen_ids = set()
        for edge in self.edges:
            self.assertIn(edge["type"], allowed)
            self.assertIn(edge["from"], self.node_ids, edge)
            self.assertIn(edge["to"], self.node_ids, edge)
            self.assertNotEqual(edge["from"], edge["to"], edge)
            self.assertNotIn(edge["id"], seen_ids)
            seen_ids.add(edge["id"])
        self.assertEqual(len(seen_ids), 539)
        self.assertEqual([edge["id"] for edge in self.edges], [f"rel:{i:04d}" for i in range(1, 540)])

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
        strong = [e for e in self.edges if e["type"] == "requires" and e["from"] in {c["id"] for c in self.cells} and e["to"] in {c["id"] for c in self.cells}]
        weak = [e for e in self.edges if e["type"] == "recommended_before" and e["from"] in {c["id"] for c in self.cells} and e["to"] in {c["id"] for c in self.cells}]
        self.assertEqual(len(strong), 31)
        self.assertEqual(len(weak), 7)
        # the full definite-dependency layer must be acyclic too
        deps = {}
        for edge in self.edges:
            if edge["type"] in ("requires", "recommended_before"):
                deps.setdefault(edge["from"], []).append(edge["to"])
                deps.setdefault(edge["to"], [])
        indeg = {key: 0 for key in deps}
        for parent, children in deps.items():
            for child in children:
                indeg[child] += 1
        q = deque(key for key, value in indeg.items() if value == 0)
        seen = 0
        while q:
            cur = q.popleft()
            seen += 1
            for nxt in deps[cur]:
                indeg[nxt] -= 1
                if indeg[nxt] == 0:
                    q.append(nxt)
        self.assertEqual(seen, len(deps))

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
        self.assertEqual(len(schemas), 9)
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
        self.assertEqual(len(self.mm.defs()), 216)
        self.assertEqual(len(self.mm.results()), 38)
        self.assertEqual(len(self.mm.tables()), 16)
        self.assertEqual(len(self.mm.nodes()), 278)
        self.assertEqual(len(self.mm.relations()), 539)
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
        self.assertEqual(data["counts"], {"nodes": 278, "relations": 539, "candidates": 114})
        self.assertEqual(len(data["candidates"]), 114)
        csv_text = self.mm.export("csv")
        self.assertIn("[nodes]", csv_text)
        self.assertIn("[relations]", csv_text)
        zip_path = DATA / "export" / "math-map-data.zip"
        with zipfile.ZipFile(zip_path) as zf:
            self.assertIn("manifest.json", zf.namelist())
            manifest = json.loads(zf.read("manifest.json"))
            self.assertEqual(manifest["counts"], {"nodes": 278, "relations": 539, "candidates": 114})
            self.assertIsNone(zf.testzip())
            for name in ("nodes.json", "relations.json", "candidates.json", "search.json",
                         "aliases.json", "curriculum.json", "candidates.csv",
                         "candidate_reviews.json", "relations_curated.json"):
                self.assertIn(name, zf.namelist())
            import hashlib
            for name, digest in manifest["files"].items():
                self.assertEqual(hashlib.sha256(zf.read(name)).hexdigest(), digest, name)
            self.assertEqual(manifest["version"], "1.43")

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
            self.assertEqual(len(nodes), 278)
            self.assertEqual(len(rels), 539)

    def test_relations_cover_existing_semantics(self):
        strong = [r for r in self.mm.relations() if r["type"] == "requires"]
        soft = [r for r in self.mm.relations() if r["type"] == "recommended_before"]
        res = [r for r in self.mm.relations() if r["type"] == "result_relation"]
        place = [r for r in self.mm.relations() if r["type"] == "placement_reference"]
        self.assertEqual((len(strong), len(soft), len(res), len(place)), (171, 10, 64, 14))
        reciprocal = [r for r in res if r.get("reciprocal")]
        self.assertEqual(len(reciprocal), 58)
        for edge in self.mm.relations():
            self.assertTrue(edge["label_zh"] and edge["label_en"] and edge["provenance"])
        reviewed = [r for r in self.mm.relations() if r.get("review_status") == "human_reviewed"]
        self.assertEqual(len(reviewed), 429)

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
        self.assertIn("<title>数学地图 · v1.43</title>", page)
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

    def test_page_wires_v124_knowledge_layer(self):
        page = self.mm.read_text(encoding="utf-8")
        for marker in ["<title>数学地图 · v1.43</title>", '<script src="search_data.js"></script>',
                       'const KM = (function () {', 'id="mKnowHead"', 'id="mKnow"',
                       "KM.openNodeRef = function (kind, val)", "data-km-graph", "data-km-path",
                       "Ctrl K", "window.MM_SEARCH"]:
            self.assertIn(marker, page)
        # old DOM-scraping search and name-based placement jump are gone
        self.assertNotIn("querySelectorAll('#t15 .k[data-k], #t9ledger .n[data-k]')", page)
        self.assertIn("KM.openPlacement(rid)", page)
        # legacy name-based jump remains only as a last-resort fallback
        self.assertLess(page.index("KM.openPlacement(rid)"), page.index("jumpTo(a.getAttribute('data-go'))"))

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



class KnowledgeUsageTests(unittest.TestCase):
    """v1.24: search, aliases, local graph, learning path and candidate audit."""

    def setUp(self):
        import mathmap
        self.mm = mathmap
        self.nodes = load(DATA / "nodes.json")["nodes"]
        self.edges = load(DATA / "relations.json")["relations"]
        self.cands = load(DATA / "candidates.json")["candidates"]
        self.search = load(DATA / "search.json")
        self.aliases = load(DATA / "aliases.json")["aliases"]
        self.node_ids = {n["id"] for n in self.nodes}

    def test_v130_relation_hygiene(self):
        edges = self.mm.relations()
        related = [e for e in edges if e["type"] == "related_to"]
        # max one related_to per unordered pair, and never alongside a specific relation
        pairs = [frozenset((e["from"], e["to"])) for e in related]
        self.assertEqual(len(pairs), len(set(pairs)))
        spec = {frozenset((e["from"], e["to"])) for e in edges if e["type"] != "related_to"}
        self.assertFalse(set(pairs) & spec)
        # no self loops, ids contiguous
        self.assertFalse(any(e["from"] == e["to"] for e in edges))
        self.assertEqual([e["id"] for e in edges], [f"rel:{i:04d}" for i in range(1, 540)])
        # promoted candidates still represented on their ordered pair
        for c in self.cands:
            if c["review_status"] == "accepted":
                self.assertTrue(any({e["from"], e["to"]} == {c["from"], c["to"]} for e in edges), c["id"])
        # requires closure of cells still acyclic
        self.assertEqual(len(self.mm.learning_path("def_197")["plan"]) > 0, True)

    def test_v143_course_cell_homes_and_scope_labels(self):
        """v1.43: 14 definitions gain a documented part_of home; the rest carry a scope label."""
        defs = self.mm.defs()
        edges = self.mm.relations()
        # the 14 added part_of edges all carry evidence and the v1.43 provenance
        added = [e for e in edges if e["type"] == "part_of" and e.get("provenance") == "curated:v1.43"]
        self.assertEqual(len(added), 14)
        for e in added:
            self.assertTrue(e.get("evidence"), e["id"])
            self.assertTrue(e["from"].startswith("def_"))
            self.assertIn(self.mm._index()[1][e["to"]]["type"], {"cell"})
        # each resolves to its home cell
        expect = {"def_083": "j_func", "def_084": "j_func", "def_087": "s_letter", "def_088": "b_linsys",
                  "def_089": "b_vec3", "def_090": "b_linsys", "def_096": "b_real", "def_097": "g_cplx",
                  "def_098": "j_quad", "def_100": "b_linalg", "def_105": "j_func", "def_138": "g_seq",
                  "def_002": "s_coord", "def_038": "b_vec3"}
        for nid, cell in expect.items():
            homes, via = self.mm._home_cells(nid)
            self.assertEqual(homes, [cell], (nid, homes))
            self.assertEqual(via, "confirmed:part_of", (nid, via))
            self.assertTrue(self.mm.learning_path(nid)["ok"], nid)
        # remaining 114 have no home and carry one of the seven scope labels
        no_home = [nid for nid in (f"def_{i:03d}" for i in range(1, 217)) if not self.mm.learning_path(nid)["ok"]]
        self.assertEqual(len(no_home), 114)
        allowed = {"table2", "table3", "table5", "table6", "table9", "table15", "research"}
        got = {v.get("sc") for k, v in defs.items() if v["id"] in set(no_home)}
        self.assertTrue(got <= allowed, got - allowed)
        for k, v in defs.items():
            if v.get("sc"):
                self.assertIn(v["sc"], allowed, k)
        # scope labels are only on definitions without a home
        for k, v in defs.items():
            if v.get("sc"):
                self.assertEqual(self.mm._home_cells(v["id"])[0], [], v["id"])
        # get_concept exposes the scope
        from mathmap import tools as _tools
        env = _tools.call_tool("get_concept", {"ref": "def_201"})
        self.assertEqual(env["data"]["concept"]["scope"], "table15")
        self.assertEqual(env["data"]["concept"]["home_cells"], [])

    def test_v129_structural_relations(self):
        edges = self.mm.relations()
        by_type = {}
        for e in edges:
            by_type.setdefault(e["type"], 0)
            by_type[e["type"]] += 1
        self.assertEqual(by_type["quotient_of"], 4)
        self.assertEqual(by_type["subgroup_of"], 7)
        self.assertEqual(by_type["part_of"], 53)
        self.assertEqual(by_type["special_case_of"], 31)
        # direction: subgroup -> ambient group; quotient -> algebra it quotients
        for e in edges:
            if e["type"] == "subgroup_of":
                self.assertRegex(e["from"], r"^def_\d+$")
                self.assertRegex(e["to"], r"^def_\d+$")
                self.assertIn("子群", e.get("evidence") or "")
            if e["type"] == "quotient_of":
                self.assertEqual(e["to"], "def_194")
        # the old generic edges on those pairs are gone
        self.assertFalse(any(e["type"] == "related_to" and (e["from"], e["to"]) == ("def_147", "def_149") for e in edges))
        # v1.29 newly resolvable definitions
        for t in ("def_012", "def_022", "def_099", "def_161"):
            r = self.mm.learning_path(t)
            self.assertTrue(r["ok"], t)
        steps012 = [s["id"] for s in self.mm.learning_path("def_012")["steps"]]
        self.assertIn("g_mat", steps012)
        self.assertEqual(steps012[-1], "b_linalg")
        # v1.29: only 132 definitions remain without a path
        unresolved = [f"def_{i:03d}" for i in range(1, 217) if not self.mm.learning_path(f"def_{i:03d}")["ok"]]
        self.assertEqual(len(unresolved), 114)

    def test_v131_foundational_concepts(self):
        # v1.31 adds five foundational definitions with IDs def_203..def_207
        defs = self.mm.defs()
        for key, nid in [("关系", "def_203"), ("映射", "def_204"), ("群", "def_205"),
                         ("同态", "def_206"), ("群作用", "def_207")]:
            self.assertIn(key, defs)
            self.assertEqual(defs[key]["id"], nid)
            self.assertTrue(defs[key].get("e") and defs[key].get("w") and defs[key].get("l"))
            self.assertTrue(self.mm.learning_path(nid)["ok"], nid)
            self.assertTrue(self.mm.search(key))
        # each new concept is linked into the confirmed graph
        edges = self.mm.relations()
        for nid in ["def_203", "def_204", "def_205", "def_206", "def_207"]:
            self.assertTrue(any(e["from"] == nid or e["to"] == nid for e in edges), nid)
        # no isolated nodes, and the new concepts are reachable from a cell
        self.assertEqual(len(self.mm.learning_path("def_206")["concept_steps"]), 2)
        self.assertEqual(self.mm.learning_path("def_206")["concept_steps"][-1]["id"], "def_206")
        self.assertEqual(len(self.mm.defs()), 216)
        self.assertEqual(len(self.mm.nodes()), 278)

    def test_every_node_has_a_real_english_name(self):
        for node in self.nodes:
            self.assertTrue(node.get("name_en"), node["id"])
            self.assertNotRegex(node["name_en"], r"[\u4e00-\u9fff]", node["id"])
            self.assertLess(len(node["name_en"]), 80, node["id"])
        # the old defect: key-result prose leaking into name_en
        d = self.mm.get("def_015")
        self.assertEqual(self.mm.nodes()[[n["id"] for n in self.nodes].index("def_015")]["name_en"], "Elliptic curves")
        self.assertNotIn("Mordell", next(n for n in self.nodes if n["id"] == "def_015")["name_en"])

    def test_aliases_are_known_nodes_and_searchable(self):
        self.assertEqual(len(self.aliases), 191)
        self.assertEqual(sum(len(v) for v in self.aliases.values()), 661)
        self.assertTrue(set(self.aliases) <= self.node_ids)
        for term in ("RH", "Riemann hypothesis", "zeta", "ζ", "Pythagorean", "Fourier", "傅里叶", "S_4", "PSPACE"):
            self.assertTrue(self.mm.search(term), term)
        top = self.mm.search("RH")[0]
        self.assertEqual(top["id"], "res_015")
        self.assertIn("alias", top["matched"])
        self.assertEqual(self.mm.search("Pythagorean")[0]["id"], "res_001")
        self.assertEqual(self.mm.search("ζ(s)")[0]["id"], "def_118")
        # symbol folding: S_4, S₄ and s4 all reach the same node
        for q in ("S_4", "S₄", "s4", "S4"):
            self.assertEqual(self.mm.search(q)[0]["id"], "def_155", q)
        # English query in Chinese mode and vice versa
        self.assertTrue(any(x["id"] == "def_116" for x in self.mm.search("Fourier")))
        self.assertTrue(any(x["id"] == "res_015" for x in self.mm.search("黎曼")))
        # same-name nodes stay distinct
        ids = {x["id"] for x in self.mm.search("勾股定理")}
        self.assertTrue({"j_pyth", "def_067", "res_001"} <= ids)

    def test_search_index_is_consistent_with_sources(self):
        self.assertEqual(self.search["_meta"]["version"], "1.43")
        self.assertEqual(len(self.search["nodes"]), 278)
        self.assertEqual(len(self.search["edges"]), 546)
        self.assertEqual(self.search["_meta"]["counts"]["confirmed_relations"], 539)
        self.assertEqual(self.search["_meta"]["counts"]["candidates"], 114)
        self.assertEqual({n["id"] for n in self.search["nodes"]}, self.node_ids)
        built = (ROOT / "search_data.js").read_text(encoding="utf-8")
        prefix = "window.MM_SEARCH = "
        payload = built[built.index(prefix) + len(prefix):].rstrip().rstrip(";")
        self.assertEqual(json.loads(payload), self.search)
        for edge in self.search["edges"]:
            self.assertIn(edge["from"], self.node_ids)
            self.assertIn(edge["to"], self.node_ids)
            self.assertIn(edge["status"], {"confirmed", "extracted", "proposed"})

    def test_candidates_are_unconfirmed_and_audited(self):
        audit = load(DATA / "data_audit.json")
        self.assertEqual(audit["baseline"]["candidates"], 114)
        self.assertEqual(audit["candidates_by_type"], {"part_of": 30, "related_to": 84})
        self.assertEqual(audit["candidates_by_status"], {"extracted": 30, "proposed": 84})
        self.assertEqual(len(self.cands), 114)
        self.assertEqual(sum(1 for c in self.cands if c["review_status"] == "accepted"), 104)
        self.assertEqual(sum(1 for c in self.cands if c["review_status"] == "deferred"), 7)
        self.assertEqual(sum(1 for c in self.cands if c["review_status"] == "rejected"), 3)
        self.assertTrue(all(c["evidence"]["quote"] for c in self.cands))
        self.assertTrue(set(c["from"] for c in self.cands) <= self.node_ids)
        self.assertTrue(set(c["to"] for c in self.cands) <= self.node_ids)
        # accepted candidates are promoted into confirmed relations; deferred stay out
        confirmed_pairs = {(e["from"], e["to"], e["type"]) for e in self.edges}
        for c in self.cands:
            if c["review_status"] == "accepted":
                # an accepted candidate must be represented on its ordered pair (possibly reclassified)
                self.assertTrue(any((e["from"], e["to"]) == (c["from"], c["to"]) for e in self.edges) or
                                any((e["from"], e["to"]) == (c["to"], c["from"]) for e in self.edges), c["id"])
            elif c["review_status"] == "rejected":
                # rejected proposals never appear as confirmed edges
                self.assertNotIn((c["from"], c["to"], c["type"], "candidate:" + c["id"]),
                                 {(e["from"], e["to"], e["type"], e["provenance"])
                                  for e in self.edges})
            else:
                self.assertEqual(c["review_status"], "deferred")
                # deferred proposal itself is never promoted as-is;
                # a distinct curated relation on the same pair may exist but must not be the raw edge
                self.assertNotIn((c["from"], c["to"], c["type"], "candidate:" + c["id"]),
                                 {(e["from"], e["to"], e["type"], e["provenance"])
                                  for e in self.edges if e.get("review_status") == "human_reviewed"
                                  and e["provenance"].startswith("candidate:")})
        # edge targets of candidates use the reserved vocabulary
        for c in self.cands:
            self.assertIn(c["type"], {"part_of", "related_to"})
            if c["type"] == "related_to":
                self.assertEqual(c["method"], "sentence_mention")
        reviews = load(DATA / "candidate_reviews.json")["reviews"]
        self.assertEqual(len(reviews), 114)
        deferred = {cid for cid, v in reviews.items() if v["decision"] == "deferred"}
        self.assertEqual(deferred, {"cand:0005", "cand:0013", "cand:0014", "cand:0017",
                                    "cand:0061", "cand:0065", "cand:0067"})
        rejected = {cid for cid, v in reviews.items() if v["decision"] == "rejected"}
        self.assertEqual(rejected, {"cand:0079", "cand:0112", "cand:0113"})
        self.assertEqual(audit["candidate_review_summary"]["accepted"], 104)
        self.assertEqual(audit["candidate_review_summary"]["deferred"], 7)
        self.assertEqual(audit["candidate_review_summary"]["rejected"], 3)

    def test_candidate_graph_proposal_is_acyclic_where_structured(self):
        # part_of edges always go definition -> cell, so they can never create a definition cycle
        for c in self.cands:
            if c["type"] == "part_of":
                self.assertEqual(next(n for n in self.nodes if n["id"] == c["from"])["type"], "definition")
                self.assertEqual(next(n for n in self.nodes if n["id"] == c["to"])["type"], "cell")

    def test_neighborhood_contract(self):
        one = self.mm.neighborhood("b_calc")
        self.assertEqual(one["center"], "b_calc")
        self.assertGreater(len(one["nodes"]), 5)
        self.assertEqual(len(one["edges"]), 12)
        self.assertFalse(one["truncated"])
        out_only = self.mm.neighborhood("b_calc", direction="out", include_candidates=False)
        self.assertTrue({"b_calc", "g_seq", "g_trig", "j_func"} <= {n["id"] for n in out_only["nodes"]})
        self.assertTrue(all(e["from"] != "b_prob" for e in out_only["edges"]))
        in_only = self.mm.neighborhood("b_calc", direction="in", include_candidates=False)
        self.assertTrue({"b_calc", "b_prob", "res_002"} <= {n["id"] for n in in_only["nodes"]})
        # v1.26: def_011 is connected through confirmed curated relations
        no_cand = self.mm.neighborhood("def_011", include_candidates=False)
        self.assertGreater(len(no_cand["edges"]), 0)
        with_cand = self.mm.neighborhood("def_011", include_candidates=True)
        self.assertGreaterEqual(len(with_cand["edges"]), len(no_cand["edges"]))
        # deferred candidates are still visibly unresolved
        d = self.mm.neighborhood("def_140", include_candidates=True)
        self.assertTrue(any(e["id"] == "cand:0061" for e in d["edges"]))
        self.assertTrue(any(e["status"] == "confirmed" for e in d["edges"]))
        # max_nodes truncates deterministically
        small = self.mm.neighborhood("s_frac", depth=2, max_nodes=5)
        self.assertTrue(small["truncated"])
        self.assertEqual(len(small["nodes"]), 5)
        with self.assertRaises(KeyError):
            self.mm.neighborhood("no_such_node")

    def test_learning_path_contract(self):
        p = self.mm.learning_path("b_calc", "初中")
        self.assertTrue(p["ok"])
        self.assertEqual([s["id"] for s in p["steps"]], ["g_seq", "g_trig", "b_calc"])
        self.assertIn("j_func", p["skipped"])
        # every step is ordered after its prerequisites
        idx = {s["id"]: i for i, s in enumerate(p["steps"])}
        for pre, child in p["edges"]:
            self.assertLess(idx[pre], idx[child])
        # definition targets resolve through confirmed part_of
        pd = self.mm.learning_path("勾股定理")
        self.assertTrue(pd["ok"])
        self.assertEqual(pd["resolved_via"], "confirmed:part_of")
        self.assertEqual([s["id"] for s in pd["steps"]], ["s_area", "j_pyth"])
        # v1.28: a definition without a direct part_of home resolves through requires closure
        pf = self.mm.learning_path("def_116")
        self.assertTrue(pf["ok"])
        self.assertEqual(pf["resolved_via"], "requires_closure")
        self.assertIn("b_calc", [s["id"] for s in pf["steps"]])
        self.assertEqual(pf["concepts"][-1], "def_116")
        self.assertTrue(any("requires_closure" in w for w in pf["warnings"]))
        # a goal whose closure reaches no course cell is still refused with a warning
        pr = self.mm.learning_path("res_006")
        self.assertFalse(pr["ok"])
        pz = self.mm.learning_path("def_201")
        self.assertFalse(pz["ok"])
        # soft prerequisites are excluded by default and only added on request
        hard = self.mm.learning_path("b_linalg")
        soft = self.mm.learning_path("b_linalg", include_soft=True)
        self.assertNotIn("b_vec3", [s["id"] for s in hard["steps"]])
        self.assertIn("b_vec3", [s["id"] for s in soft["steps"]])
        # already-known stage yields no new cells
        done = self.mm.learning_path("b_calc", "本科")
        self.assertTrue(done["ok"])
        self.assertEqual(done["steps"], [])
        with self.assertRaises(KeyError):
            self.mm.learning_path("复分析")

    def test_personalised_learning_path_contract(self):
        # multiple goals share prerequisites and tag steps by goal
        multi = self.mm.learning_path(["b_linalg", "b_prob"])
        self.assertTrue(multi["ok"])
        self.assertEqual(multi["goals"], ["b_linalg", "b_prob"])
        self.assertEqual(len(multi["targets"]), 2)
        step_by_id = {s["id"]: s for s in multi["steps"]}
        for sid, step in step_by_id.items():
            self.assertTrue(step["goals"])
            self.assertTrue(set(step["goals"]) <= {"b_linalg", "b_prob"})
        self.assertIn("b_linalg", step_by_id["b_linsys"]["goals"])
        self.assertIn("b_prob", step_by_id["b_calc"]["goals"])
        # mastered cells are excluded from the path
        partial = self.mm.learning_path("b_calc", known=["g_seq"])
        self.assertNotIn("g_seq", [s["id"] for s in partial["steps"]])
        self.assertIn("g_seq", partial["skipped"])
        # definition closure and concept prerequisites
        clifford = self.mm.learning_path("def_197")
        self.assertTrue(clifford["ok"])
        self.assertEqual(clifford["resolved_via"], "requires_closure")
        self.assertIn("def_011", clifford["concepts"])
        self.assertEqual(clifford["concepts"][-1], "def197" if False else "def_197")
        first = self.mm.concepts_for("def_197")
        self.assertEqual(first[0]["id"], "def_011")
        self.assertEqual(first[-1]["id"], "def_197")
        # a concept tag on a step names the definition served at that cell
        linalg_step = next(s for s in clifford["steps"] if s["id"] == "b_linalg")
        self.assertIn("def_011", linalg_step["concepts"])
        # the last concept of the goal is always included
        self.assertIn("def_197", clifford["concepts"])

    def test_v128_path_truncation_and_concept_layer(self):
        # v1.28: a mastered cell subsumes its own prerequisites
        done = self.mm.learning_path("b_calc", known=["b_calc"])
        self.assertTrue(done["ok"])
        self.assertEqual(done["steps"], [])
        self.assertEqual(done["status"], "complete")
        self.assertIn("g_seq", done["pruned"])
        self.assertIn("g_seq", done["skipped"])
        # ... unless the caller asks to review gaps
        review = self.mm.learning_path("b_calc", known=["b_calc"], prune_known=False)
        self.assertEqual([s["id"] for s in review["steps"]],
                         ["s_frac", "s_letter", "s_area", "s_coord", "j_pyth", "j_func", "g_seq", "g_trig"])
        # v1.28: uncovered definition concepts become plan steps, after the cells
        clifford = self.mm.learning_path("def_197")
        self.assertEqual([s["id"] for s in clifford["steps"]][-1], "b_linalg")
        cs = {c["id"]: c for c in clifford["concept_steps"]}
        self.assertIn("def_197", cs)
        self.assertIn("def_194", cs)
        self.assertEqual(clifford["plan"][-1]["id"], "def_197")
        self.assertEqual(clifford["plan"][-1]["kind"], "concept")
        self.assertEqual([p["kind"] for p in clifford["plan"][:len(clifford["steps"])]], ["cell"] * len(clifford["steps"]))
        # a concept already covered by a required course cell (or presupposed by covered concepts) is not repeated
        self.assertNotIn("def_011", cs)
        self.assertNotIn("def_012", cs)
        # course-cell goals without uncovered definitions have no concept steps
        calc = self.mm.learning_path("b_calc")
        self.assertEqual(calc["concept_steps"], [])
        self.assertEqual([p["kind"] for p in calc["plan"]], ["cell"] * len(calc["steps"]))
        # knowing the home cell covers the concept layer as well; v1.32 adds
        # def_215 -> def_204 -> j_func, so the mastered set must cover j_func too
        known_linalg = self.mm.learning_path("def_197", known=["b_linalg", "j_func"])
        self.assertEqual([c["id"] for c in known_linalg["concept_steps"]], ["def_194", "def_197"])
        self.assertEqual(known_linalg["steps"], [])
        # v1.28: multi-goal coverage is reported, not silently partial
        mixed = self.mm.learning_path(["b_calc", "def_201"])
        self.assertTrue(mixed["ok"])
        self.assertEqual(mixed["status"], "partial")
        self.assertEqual(mixed["omitted_goals"], ["def_201"])
        full = self.mm.learning_path(["b_linalg", "b_prob"])
        self.assertEqual(full["status"], "complete")
        self.assertEqual(full["omitted_goals"], [])
        # v1.37: an omitted goal must not leak its definition chain into the plan
        self.assertNotIn("def_201", mixed["concepts"])
        self.assertNotIn("def_189", mixed["concepts"])
        self.assertTrue(all(s["id"] != "def_201" for s in mixed["plan"]))
        self.assertEqual({s["id"] for s in mixed["plan"]},
                         {s["id"] for s in mixed["steps"]} | {s["id"] for s in mixed["concept_steps"]})

    def test_v132_linear_space_layer(self):
        # v1.32 adds nine linear-space definitions def_208..def_216
        defs = self.mm.defs()
        for key, nid in [("向量空间", "def_208"), ("线性子空间", "def_209"),
                         ("线性组合", "def_210"), ("张成空间", "def_211"),
                         ("线性无关", "def_212"), ("基", "def_213"),
                         ("维数", "def_214"), ("线性映射", "def_215"),
                         ("线性同构", "def_216")]:
            self.assertIn(key, defs)
            self.assertEqual(defs[key]["id"], nid)
            self.assertTrue(defs[key].get("e") and defs[key].get("w") and defs[key].get("l"))
            self.assertTrue(self.mm.learning_path(nid)["ok"], nid)
            self.assertTrue(self.mm.search(key))
        edges = self.mm.relations()
        for nid in ["def_208", "def_209", "def_210", "def_211", "def_212",
                    "def_213", "def_214", "def_215", "def_216"]:
            self.assertTrue(any(e["from"] == nid or e["to"] == nid for e in edges), nid)
        # every new concept sits above the linear-algebra course cells
        self.assertEqual(self.mm.learning_path("def_208")["resolved_via"], "confirmed:part_of")
        self.assertEqual(self.mm.learning_path("def_215")["concepts"][-1], "def_215")
        self.assertIn("def_204", self.mm.learning_path("def_215")["concepts"])
        # existing definitions now list their linear prerequisites
        for t in ("def_012", "def_034", "def_081", "def_192"):
            req = [e["to"] for e in edges if e["from"] == t and e["type"] == "requires"]
            self.assertIn("def_215", req, t)
        # candidates keep stable IDs: 78 old IDs unchanged, 36 new appended
        ids = [c["id"] for c in self.cands]
        self.assertEqual(ids[:78], [f"cand:{i:04d}" for i in range(1, 79)])
        self.assertEqual(ids[78:], [f"cand:{i:04d}" for i in range(79, 115)])
        self.assertEqual(sum(1 for c in self.cands if c["review_status"] == "accepted"), 104)
        self.assertEqual(sum(1 for c in self.cands if c["review_status"] == "rejected"), 3)

    def test_candidate_part_of_schema_and_registry_invariants(self):
        schemas = sorted((DATA / "schema").glob("*.json"))
        self.assertEqual(len(schemas), 9)
        for path in schemas:
            doc = load(path)
            self.assertIn("$schema", doc)
            self.assertIn("$id", doc)
        self.assertEqual(load(DATA / "schema" / "candidates.schema.json")["properties"]["candidates"]["items"]["required"][0], "id")

    def test_curriculum_file_matches_cells(self):
        cur = load(DATA / "curriculum.json")["cells"]
        self.assertEqual([c["id"] for c in cur], [c["id"] for c in load(DATA / "cells.json")["cells"]])
        self.assertEqual({c["stage"] for c in cur}, {"小学", "初中", "高中", "本科"})
        self.assertEqual(len({c["strand"] for c in cur}), 6)


if __name__ == "__main__":
    unittest.main()
