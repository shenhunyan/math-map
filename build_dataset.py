"""Build the normalized, read-only knowledge data layer from existing sources.

Run from the repository root:

    python build_dataset.py

This does not invent mathematical assertions. Existing cells, definitions,
results, tables and their references are the only input. The generated
``nodes.json`` and ``relations.json`` expose a unified identifier convention
while every legacy field remains valid for the website and old Python callers.

v1.24 adds a read-only knowledge-usage layer derived from the same sources:

* ``aliases.json`` — curated search aliases (synonyms, acronyms, symbols)
* ``curriculum.json`` — stage / strand coordinates used for path ordering
* ``candidates.json`` — machine-extracted, **unreviewed** relation proposals
* ``search.json`` + ``search_data.js`` — unified offline search/graph index

Stable IDs live in ``data/ids.json``. Adding an item allocates the next free
numeric ID for its type; existing mappings are never rewritten by this script.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict, deque
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
PKG = HERE / "mathmap" / "data"
EXPORT = DATA / "export"
VERSION = "1.43"
AS_OF = "2026-12-28"
XMLNS = "{http://graphml.graphdrawing.org/xmlns}"

# Relation kinds reserved for future human-confirmed multi-type relations.
CANDIDATE_TYPES = {
    "requires", "recommended", "part_of", "generalizes",
    "special_case_of", "equivalent_to", "applies_to", "related_to",
}

# v1.26 reviewed relation vocabulary (see data/schema/relations.schema.json).
RELATION_LABELS = {
    "requires": ("先修", "prerequisite"),
    "recommended_before": ("建议先修", "suggested prerequisite"),
    "part_of": ("归属课程格", "part of course cell"),
    "generalizes": ("推广", "generalizes"),
    "special_case_of": ("特例", "special case of"),
    "instance_of": ("实例", "instance of"),
    "equivalent_to": ("等价", "equivalent to"),
    "applies_to": ("应用于", "applies to"),
    "proved_by": ("证明工具", "proved by"),
    "represented_by": ("表示", "represented by"),
    "related_to": ("相关", "related to"),
    "quotient_of": ("商代数", "quotient of"),
    "subgroup_of": ("子群", "subgroup of"),
    "result_relation": ("成果关系", "result relation"),
    "placement_reference": ("落点指向", "placement target"),
}
PREREQUISITE_TYPES = {"requires", "recommended_before"}


def read(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, obj: Any, indent: int = 2) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(obj, ensure_ascii=False, indent=indent) + "\n")


def read_js_object(path: Path, prefix: str) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    pos = text.find(prefix)
    if pos < 0:
        raise ValueError(f"{prefix!r} not found in {path.name}")
    return json.JSONDecoder().raw_decode(text[text.index("{", pos):])[0]


def cell_names_en(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    start = text.index("var NAMES = {")
    start = text.index("{", start) + 1
    end = text.index("};", start)
    return dict(re.findall(r"(\w+):\s*'([^']*)'", text[start:end]))


def read_js_single_quoted(path: Path, prefix: str) -> dict[str, str]:
    """Parse a JS object literal of ``key: 'single-quoted string'`` entries."""
    text = path.read_text(encoding="utf-8")
    pos = text.find(prefix)
    if pos < 0:
        raise ValueError(f"{prefix!r} not found in {path.name}")
    start = text.index("{", pos) + 1
    end = text.index("};", start)
    out: dict[str, str] = {}
    for m in re.finditer(r"(\w+):\s*'((?:[^'\\]|\\.)*)'", text[start:end]):
        out[m.group(1)] = m.group(2).replace("\\'", "'")
    return out


def load_or_create_ids(cells: list[dict[str, Any]], defs: dict[str, Any],
                       rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Read the ID registry, preserving IDs across display-key renames.

    Existing source records may carry their ``id``. If a display key is renamed
    and the record keeps that id, the old key is recorded in ``aliases`` and the
    id is never changed. New records without an id receive the next free number.
    """
    path = DATA / "ids.json"
    if path.exists():
        reg = read(path)
    else:
        reg = {"_meta": {}, "cells": {}, "definitions": {}, "results": {},
               "aliases": {"definition": {}, "result": {}},
               "next": {"definition": 1, "result": 1}}
    reg.setdefault("aliases", {"definition": {}, "result": {}})
    for key in ("definition", "result"):
        reg["aliases"].setdefault(key, {})
    reg.setdefault("next", {"definition": 1, "result": 1})

    for row in cells:
        key = row["id"]
        if not re.match(r"^[a-z]_[a-z0-9]+$", key):
            raise ValueError(f"course-cell id must keep the short form: {key!r}")
        reg["cells"].setdefault(key, key)

    for field, prefix, items in (
        ("definitions", "definition", [(key, row) for key, row in defs.items()]),
        ("results", "result", [(row["n"], row) for row in rows]),
    ):
        mapping: dict[str, str] = reg[field]
        used = set(mapping.values())
        reverse = {value: key for key, value in mapping.items()}
        if len(reverse) != len(mapping):
            raise ValueError(f"duplicate IDs in registry for {field}")
        max_used = max([int(v.rsplit("_", 1)[1]) for v in used
                        if re.fullmatch(rf"{'def' if field == 'definitions' else 'res'}_[0-9]+", v)] + [0])
        nxt = max(int(reg["next"].get(prefix, 1)), max_used + 1)
        for key, record in items:
            explicit = record.get("id")
            if key in mapping:
                if explicit and explicit != mapping[key]:
                    raise ValueError(f"conflicting id for {key!r}: {explicit!r} vs {mapping[key]!r}")
                continue
            if explicit:
                if not re.fullmatch(rf"{'def' if field == 'definitions' else 'res'}_\d{{3,}}", explicit):
                    raise ValueError(f"invalid id for {key!r}: {explicit!r}")
                if explicit in reverse:
                    old_key = reverse[explicit]
                    reg["aliases"][prefix][old_key] = explicit
                    mapping.pop(old_key, None)
                    reverse[explicit] = key
                mapping[key] = explicit
            else:
                while f"{'def' if field == 'definitions' else 'res'}_{nxt:03d}" in used:
                    nxt += 1
                explicit = f"{'def' if field == 'definitions' else 'res'}_{nxt:03d}"
                nxt += 1
            mapping[key] = explicit
            used.add(explicit)
            reverse[explicit] = key
        reg["next"][prefix] = nxt

    reg["_meta"] = {
        "version": VERSION,
        "note": "Stable node identities. Keys are legacy display keys; never edit an existing ID. Keep a record's id when renaming it; old keys go to aliases.",
    }
    write(path, reg)
    return reg


# ---------------------------------------------------------------------------
# Candidate relations (machine-extracted, never merged into relations.json)
# ---------------------------------------------------------------------------

# Short or formula-like titles produce too many incidental matches to be useful
# as free-text mention targets. They remain in aliases and structured fields.
MENTION_SKIP = {
    "定点", "直线", "平面", "矩阵", "概型", "椭球", "数列",
    "一次", "二次", "三次", "四次", "五次", "六次",
    "一元一次", "一元二次", "二元一次", "三元一次",
}

SIGNAL_PATTERNS = [
    (re.compile(r"推广|一般化"), "generalizes"),
    (re.compile(r"特例|特殊情形|退化|分别退回"), "special_case_of"),
    (re.compile(r"等价|同构|一一对应|视为同一个"), "equivalent_to"),
    (re.compile(r"应用于|用于|用来|可作为|工具"), "applies_to"),
]


def _mentionable(title: str) -> bool:
    """A reliable free-text target: a CJK title of at least three characters."""
    if title in MENTION_SKIP:
        return False
    if not re.search(r"[\u4e00-\u9fff]", title):
        return False
    return len(title.replace(" ", "")) >= 3


def _normal_label(text: str) -> str:
    return " ".join(text.replace("\u3000", " ").split())


def build_candidates(cells: list[dict[str, Any]], defs: dict[str, Any],
                     nodes: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Extract candidate relations from existing text with an audit trail.

    Two deterministic, evidence-bearing signals are used:

    1. ``part_of`` (status ``extracted``): a definition title equals a course
       cell's name or one of its listed items exactly, or (for titles of three
       or more characters) is a substring of such an item.
    2. ``related_to`` (status ``proposed``): a definition's strict statement or
       key result mentions another definition title. A sentence-level keyword
       may add a ``suggested_type`` hint, but the edge itself stays
       ``related_to`` and is marked pending review.

    Nothing here is merged into ``relations.json``. A human must promote an
    edge before it becomes a confirmed relation.
    """
    order = {node["id"]: i for i, node in enumerate(nodes)}
    out: list[dict[str, Any]] = []
    seen: set[tuple[str, str, str]] = set()

    def push(from_id: str, to_id: str, kind: str, label_zh: str, label_en: str,
             provenance: str, method: str, evidence: dict[str, Any], status: str,
             confidence: str, suggested_type: str | None = None) -> None:
        key = (from_id, to_id, kind)
        if key in seen:
            return
        seen.add(key)
        item: dict[str, Any] = {
            "from": from_id, "to": to_id, "type": kind,
            "label_zh": label_zh, "label_en": label_en,
            "status": status, "provenance": provenance, "method": method,
            "evidence": evidence, "confidence": confidence,
            "review_status": "pending",
        }
        if suggested_type and suggested_type != "related_to":
            item["suggested_type"] = suggested_type
        out.append(item)

    # 1) definition -> course cell (deterministic text containment)
    for key, record in defs.items():
        nk = _normal_label(key)
        for cell in cells:
            options = [("cells.json:name", cell["name"])]
            options += [(f"cells.json:items[{i}]", text) for i, text in enumerate(cell["items"])]
            best: tuple[int, str, str] | None = None
            for location, text in options:
                nt = _normal_label(text)
                if nk == nt:
                    cand = (0, location, text)
                elif len(nk) >= 3 and nk in nt:
                    cand = (1, location, text)
                else:
                    continue
                if best is None or cand[0] < best[0]:
                    best = cand
            if best is None:
                continue
            rank, location, text = best
            push(record["id"], cell["id"], "part_of", "归属课程格", "part of course cell",
                 location, "exact_name" if rank == 0 else "substring_name",
                 {"location": location, "quote": _normal_label(text)},
                 "extracted", "high" if rank == 0 else "medium")

    # 2) definition -> definition (mention in strict definition / key result)
    targets = [(key, record) for key, record in defs.items() if _mentionable(key)]
    for a_key, a_rec in defs.items():
        text = ((a_rec.get("d") or "") + " " + (a_rec.get("t") or "")).strip()
        if not text:
            continue
        sentences = [s.strip() for s in re.split(r"(?<=[。；;！？])", text) if s.strip()]
        for b_key, b_rec in targets:
            if b_key == a_key:
                continue
            quote = None
            for sentence in sentences:
                if b_key in sentence:
                    quote = _normal_label(sentence)
                    break
            if quote is None:
                continue
            suggested = None
            for pattern, kind in SIGNAL_PATTERNS:
                if pattern.search(quote):
                    suggested = kind
                    break
            push(a_rec["id"], b_rec["id"], "related_to", "正文提及", "mentioned in text",
                 "defs.json:d+t", "sentence_mention",
                 {"location": "defs.json:d|t", "quote": quote[:220]},
                 "proposed", "medium" if suggested else "low", suggested)

    out.sort(key=lambda e: (order.get(e["from"], 10**6), order.get(e["to"], 10**6), e["type"]))
    # v1.32: candidate IDs are permanent once reviewed.  New definitions can
    # change the sorted position of old candidates, so keep the previously
    # assigned ID for any extracted (from, to, type) that already exists and
    # allocate fresh IDs after the highest one in use.
    known: dict[tuple[str, str, str], str] = {}
    highest = 0
    candidates_path = DATA / "candidates.json"
    if candidates_path.exists():
        for old in read(candidates_path).get("candidates", []):
            key = (old["from"], old["to"], old["type"])
            known.setdefault(key, old["id"])
            if old["id"].startswith("cand:"):
                highest = max(highest, int(old["id"].split(":", 1)[1]))
    for item in out:
        key = (item["from"], item["to"], item["type"])
        if key in known:
            item["id"] = known[key]
        else:
            highest += 1
            item["id"] = f"cand:{highest:04d}"
    out.sort(key=lambda item: int(item["id"].split(":", 1)[1]))
    return out


# ---------------------------------------------------------------------------
# Audit helpers
# ---------------------------------------------------------------------------

def _has_cycle(edges: list[dict[str, Any]]) -> bool:
    adj: dict[str, list[str]] = defaultdict(list)
    indeg: dict[str, int] = defaultdict(int)
    for e in edges:
        adj[e["from"]].append(e["to"])
        indeg[e["to"]] += 1
        indeg.setdefault(e["from"], 0)
    queue = deque(n for n in indeg if indeg[n] == 0)
    visited = 0
    while queue:
        cur = queue.popleft()
        visited += 1
        for nxt in adj[cur]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    return visited != len(indeg)


def _components(ids: list[str], edges: list[dict[str, Any]]) -> list[int]:
    adj: dict[str, set[str]] = defaultdict(set)
    for e in edges:
        adj[e["from"]].add(e["to"])
        adj[e["to"]].add(e["from"])
    seen: set[str] = set()
    sizes: list[int] = []
    for node in ids:
        if node in seen:
            continue
        stack = [node]
        seen.add(node)
        size = 0
        while stack:
            cur = stack.pop()
            size += 1
            for nxt in adj.get(cur, ()):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        sizes.append(size)
    return sorted(sizes, reverse=True)


def audit_graph(nodes: list[dict[str, Any]], relations: list[dict[str, Any]],
                candidates: list[dict[str, Any]]) -> dict[str, Any]:
    ids = [n["id"] for n in nodes]
    node_set = set(ids)
    confirmed_ids = [e["id"] for e in relations]
    confirmed_dupes = sorted(k for k, v in Counter(confirmed_ids).items() if v > 1)

    def invalid(edges: list[dict[str, Any]]) -> list[str]:
        bad = []
        for e in edges:
            if e["from"] not in node_set or e["to"] not in node_set:
                bad.append(e["id"])
        return bad

    strong = [e for e in relations if e["type"] == "requires" and e.get("strength") == "required"]
    deg_c: dict[str, int] = defaultdict(int)
    for e in relations:
        deg_c[e["from"]] += 1
        deg_c[e["to"]] += 1
    combined = relations + candidates
    deg_all: dict[str, int] = defaultdict(int)
    for e in combined:
        deg_all[e["from"]] += 1
        deg_all[e["to"]] += 1
    comp_c = _components(ids, relations)
    comp_all = _components(ids, combined)
    return {
        "confirmed": {
            "edges": len(relations),
            "duplicate_ids": confirmed_dupes,
            "invalid_targets": invalid(relations),
            "self_loops": [e["id"] for e in relations if e["from"] == e["to"]],
            "required_requires_cycle": _has_cycle(strong),
            "isolated_count": sum(1 for i in ids if deg_c.get(i, 0) == 0),
            "isolated_nodes": [i for i in ids if deg_c.get(i, 0) == 0],
            "components": len(comp_c),
            "largest_component": comp_c[0] if comp_c else 0,
            "component_sizes": comp_c,
        },
        "with_candidates": {
            "edges": len(combined),
            "duplicate_ids": sorted(k for k, v in Counter(e["id"] for e in combined).items() if v > 1),
            "invalid_targets": invalid(combined),
            "self_loops": [e["id"] for e in combined if e["from"] == e["to"]],
            "isolated_count": sum(1 for i in ids if deg_all.get(i, 0) == 0),
            "isolated_nodes": [i for i in ids if deg_all.get(i, 0) == 0],
            "components": len(comp_all),
            "largest_component": comp_all[0] if comp_all else 0,
            "candidate_cycles_ignored_as_unconfirmed": True,
        },
    }


# ---------------------------------------------------------------------------
# Search index
# ---------------------------------------------------------------------------

def build_search_doc(nodes: list[dict[str, Any]], cells: list[dict[str, Any]],
                     defs: dict[str, Any], rows: list[dict[str, Any]],
                     relations: list[dict[str, Any]], candidates: list[dict[str, Any]],
                     curriculum: dict[str, Any], en_items: dict[str, list[str]],
                     en_layers: dict[str, dict[str, str]]) -> dict[str, Any]:
    cur_by_id = {x["id"]: x for x in curriculum["cells"]}
    cells_by_id = {c["id"]: c for c in cells}
    rows_by_id = {r["id"]: r for r in rows}
    defs_by_id = {v["id"]: (k, v) for k, v in defs.items()}
    type_label = {
        "placement_reference": ("落点指向", "placement target"),
        "result_relation": ("成果关系", "result relation"),
    }
    out_nodes: list[dict[str, Any]] = []
    for n in nodes:
        rec: dict[str, Any] = {
            "id": n["id"], "type": n["type"], "name_zh": n["name_zh"],
            "name_en": n["name_en"], "aliases": list(n.get("aliases") or []),
            "source_key": n["source_key"],
        }
        if n["type"] == "cell":
            cur = cur_by_id[n["id"]]
            c = cells_by_id[n["id"]]
            rec.update({
                "stage": cur["stage"], "stage_en": cur["stage_en"],
                "strand": cur["strand"], "strand_en": cur["strand_en"],
                "sub_zh": cur["stage"] + " · " + cur["strand"],
                "sub_en": cur["stage_en"] + " · " + cur["strand_en"],
                "extra_zh": " ".join(c.get("items") or []),
                "extra_en": " ".join(en_items.get(n["id"], [])),
            })
        elif n["type"] == "definition":
            key, d = defs_by_id[n["id"]]
            lay = en_layers.get(key, {})
            rec.update({
                "sub_zh": d.get("k", ""),
                "sub_en": "",
                "extra_zh": " ".join([d.get("k", ""), d.get("e", "")]),
                "extra_en": " ".join([lay.get("e", ""), lay.get("w", "")]),
            })
            if d.get("sc"):
                rec["sc"] = d["sc"]
        elif n["type"] == "result":
            r = rows_by_id[n["id"]]
            rel_zh = " ".join(x.get("kz", "") for x in r.get("rel", []))
            rel_en = " ".join(x.get("ke", "") for x in r.get("rel", []))
            rec.update({
                "sub_zh": r.get("at", ""), "sub_en": r.get("ate", ""),
                "sub_zh_short": r.get("tz", ""), "sub_en_short": r.get("te", ""),
                "extra_zh": " ".join([r.get("w", ""), r.get("tz", ""), r.get("at", ""),
                                      r.get("srcz", ""), rel_zh]),
                "extra_en": " ".join([r.get("we", ""), r.get("te", ""), r.get("ate", ""),
                                      r.get("srce", ""), rel_en]),
            })
        out_nodes.append(rec)

    edges: list[dict[str, Any]] = []
    for rel in relations:
        e = {
            "id": rel["id"], "from": rel["from"], "to": rel["to"],
            "type": rel["type"], "label_zh": rel.get("label_zh", ""),
            "label_en": rel.get("label_en", ""), "status": "confirmed",
            "provenance": rel.get("provenance", ""),
        }
        if rel.get("strength"):
            e["strength"] = rel["strength"]
        if rel.get("relation_kind_zh"):
            e["relation_kind_zh"] = rel["relation_kind_zh"]
        if rel.get("relation_kind_en"):
            e["relation_kind_en"] = rel["relation_kind_en"]
        if rel.get("review_status"):
            e["review_status"] = rel["review_status"]
        if rel.get("condition"):
            e["condition"] = rel["condition"]
        if rel.get("evidence"):
            e["evidence"] = rel["evidence"]
        if rel.get("review_rationale"):
            e["rationale"] = rel["review_rationale"]
        edges.append(e)
    for c in candidates:
        if c.get("review_status") in ("accepted", "rejected"):
            continue  # promoted into confirmed relations, or withdrawn by review
        edges.append({
            "id": c["id"], "from": c["from"], "to": c["to"], "type": c["type"],
            "label_zh": c["label_zh"], "label_en": c["label_en"],
            "status": c["status"], "provenance": c.get("provenance", ""),
            "confidence": c.get("confidence", "low"),
            "suggested_type": c.get("suggested_type"),
            "review_status": c.get("review_status", "pending"),
        })

    placements: dict[str, dict[str, Any]] = {}
    for rel in relations:
        if rel["type"] != "placement_reference":
            continue
        cands = [rel["to"]] + list(rel.get("alternate_candidates") or [])
        placements[rel["from"]] = {
            "target": rel["to"],
            "ambiguous": rel.get("review_status") == "ambiguous_label",
            "candidates": cands,
            "resolution": rel.get("resolution", ""),
            "review_status": rel.get("review_status", ""),
        }

    alias_terms = sum(len(n.get("aliases") or []) for n in nodes)
    return {
        "_meta": {
            "version": VERSION, "as_of": AS_OF, "license": "CC BY 4.0",
            "counts": {
                "nodes": len(nodes), "aliases": alias_terms, "edges": len(edges),
                "confirmed_relations": len(relations), "candidates": len(candidates),
                "pending_candidates": sum(1 for c in candidates if c.get("review_status") != "accepted"),
                "placements": len(placements),
            },
            "note": "Offline search and local-graph index. Confirmed edges come from relations.json (v1.26 reviewed vocabulary); only deferred/unreviewed candidate edges are kept.",
        },
        "nodes": out_nodes,
        "edges": edges,
        "placements": placements,
    }


def validate_knowledge(knowledge: dict, cells: list[dict], cell_ids: set[str]) -> dict:
    """v1.38: check the knowledge-point layer against the course cells.

    Every point must follow an existing (cell, item_index) and match that cell's
    item text; IDs are stable ``kp_<cell>_<i>``; ``pre`` only cites known points
    and stays acyclic.  The layer is additive: cells.json keeps its 125 items.
    """
    pts = knowledge.get("points") or []
    by_id: dict[str, dict] = {}
    by_cell: dict[str, list[dict]] = {}
    for pt in pts:
        pid = pt.get("id")
        cid = pt.get("cell")
        idx = pt.get("item_index")
        if not isinstance(pid, str) or pid != f"kp_{cid}_{idx}" or pid in by_id:
            raise ValueError(f"bad or duplicate knowledge-point id: {pid!r}")
        if cid not in cell_ids:
            raise ValueError(f"knowledge point {pid} refers to unknown cell {cid!r}")
        cell = next(c for c in cells if c["id"] == cid)
        if not isinstance(idx, int) or not (0 <= idx < len(cell["items"])):
            raise ValueError(f"knowledge point {pid} has out-of-range item_index {idx!r}")
        if cell["items"][idx] != pt.get("item"):
            raise ValueError(f"knowledge point {pid} item mismatch: {pt.get('item')!r} != {cell['items'][idx]!r}")
        for field in ("point", "formula", "source"):
            if not isinstance(pt.get(field), str) or not pt[field].strip():
                raise ValueError(f"knowledge point {pid} lacks {field}")
        ex = pt.get("example") or {}
        if not ex.get("q") or not ex.get("answer") or not ex.get("steps"):
            raise ValueError(f"knowledge point {pid} example incomplete")
        drills = pt.get("drills") or []
        if not drills:
            raise ValueError(f"knowledge point {pid} has no drills")
        for d in drills:
            if d.get("kind") not in ("fill", "choice"):
                raise ValueError(f"knowledge point {pid} drill kind {d.get('kind')!r}")
            if not d.get("q") or not d.get("a") or not d.get("explain"):
                raise ValueError(f"knowledge point {pid} drill incomplete")
            if d["kind"] == "choice":
                opts = d.get("opts") or []
                if len(opts) < 2 or d["a"] not in ("A", "B", "C", "D"):
                    raise ValueError(f"knowledge point {pid} choice drill malformed")
                if ord(d["a"]) - 65 >= len(opts):
                    raise ValueError(f"knowledge point {pid} answer {d['a']} out of range")
        by_id[pid] = pt
        by_cell.setdefault(cid, []).append(pt)
    # pre references + acyclicity
    color: dict[str, int] = {}
    def visit(pid: str) -> None:
        color[pid] = 1
        for pre in by_id[pid].get("pre") or []:
            if pre not in by_id:
                raise ValueError(f"knowledge point {pid} pre references unknown {pre!r}")
            if pre == pid:
                raise ValueError(f"knowledge point {pid} pre references itself")
            if color.get(pre) == 1:
                raise ValueError(f"knowledge-point pre cycle through {pre}")
            if color.get(pre) is None:
                visit(pre)
        color[pid] = 2
    for pid in by_id:
        if color.get(pid) is None:
            visit(pid)
    # coverage: for each covered cell, item_index must be 0..n-1 exactly once
    covered = sorted(by_cell)
    for cid in covered:
        cell = next(c for c in cells if c["id"] == cid)
        got = sorted(pt["item_index"] for pt in by_cell[cid])
        if got != list(range(len(cell["items"]))):
            raise ValueError(f"cell {cid} knowledge coverage {got} != full range of {len(cell['items'])} items")
        # pre may point into other cells (that is how knowledge points are chained
        # across course cells); only existence + acyclicity are enforced above.
    ky = knowledge.get("kaoyan")
    if ky is not None:
        for ch in ky.get("chapters") or []:
            if not ch.get("id") or not ch.get("subject") or not ch.get("chapter"):
                raise ValueError(f"kaoyan chapter malformed: {ch!r}")
            for k in ch.get("kp") or []:
                if k not in by_id:
                    raise ValueError(f"kaoyan chapter {ch['id']} references unknown knowledge point {k!r}")
            drill = ch.get("drill") or {}
            if not drill.get("q") or not drill.get("a") or not drill.get("explain"):
                raise ValueError(f"kaoyan chapter {ch['id']} drill incomplete")
    return {
        "points": len(pts),
        "covered_cells": covered,
        "examples": sum(1 for p in pts if p.get("example")),
        "drills": sum(len(p.get("drills") or []) for p in pts),
        "choice_drills": sum(1 for p in pts for d in p.get("drills") or [] if d.get("kind") == "choice"),
        "fill_drills": sum(1 for p in pts for d in p.get("drills") or [] if d.get("kind") == "fill"),
        "pre_edges": sum(len(p.get("pre") or []) for p in pts),
        "items_matched": len(pts),
    }


def build_english_mirror(cells, en_cells, en_items, en_notes, curriculum, en_defs, en_layers, mm_str, names_en):
    """English mirror for the Python tool layer (v1.33, kept in v1.34)."""
    cell_rows = {}
    cur_by_id = {c["id"]: c for c in curriculum["cells"]}
    for row in cells:
        cur = cur_by_id[row["id"]]
        note = en_notes.get(row["id"])
        if not note:
            raise ValueError(f"missing English note for {row['id']}")
        cell_rows[row["id"]] = {
            "stage": cur["stage_en"], "strand": cur["strand_en"],
            "items": list(en_items.get(row["id"], [])),
            "note": note,
        }
    def_rows = {}
    for key in en_defs:
        d = en_defs.get(key) or {}
        lay = en_layers.get(key) or {}
        rec = {}
        for src, dst in (("k", "k"), ("d", "d"), ("t", "t"), ("s", "s"),
                         ("e", "e"), ("w", "w"), ("l", "l")):
            if d.get(src) not in (None, "", []):
                rec[dst] = d[src]
            elif lay.get(src) not in (None, "", []):
                rec[dst] = lay[src]
        if not rec:
            continue
        name = mm_str.get(key) or names_en.get(key)
        if name:
            rec["name"] = name
        def_rows[key] = rec
    return {
        "_meta": {
            "version": VERSION,
            "license": "CC BY-SA 4.0",
            "note": "English mirror assembled from i18n.js (cells), defs_en.js and layers_en.js (definitions) by build_dataset.py; read-only, for the Python tool layer.",
            "counts": {"cells": len(cell_rows), "definitions": len(def_rows)},
        },
        "cells": cell_rows,
        "definitions": def_rows,
    }


def main() -> None:
    cells_raw = read(DATA / "cells.json")
    defs_raw = read(DATA / "defs.json")
    results_raw = read(DATA / "results.json")
    tables_raw = read(PKG / "tables.json")
    cells = cells_raw["cells"]
    knowledge_raw = read(DATA / "knowledge.json")
    knowledge = knowledge_raw["points"]
    knowledge_stats = validate_knowledge(knowledge_raw, cells, {c["id"] for c in cells})
    defs = defs_raw["defs"]
    groups = results_raw["groups"]
    rows = [row for group in groups for row in group["rows"]]
    en_cells = cell_names_en(HERE / "i18n.js")
    en_items = read_js_object(HERE / "i18n.js", "var ITEMS =")
    en_defs = read_js_object(HERE / "defs_en.js", "window.MM_DEFS =")
    en_layers = read_js_object(HERE / "layers_en.js", "window.MM_LAYERS =")
    mm_str = read_js_object(HERE / "mm_strings.js", "window.MM_STR =")
    names_en_doc = read(DATA / "names_en.json")
    en_notes = read_js_single_quoted(HERE / "i18n.js", "var NOTES =")
    curriculum = read(DATA / "curriculum.json")
    aliases_doc = read(DATA / "aliases.json")
    aliases_map: dict[str, list[str]] = aliases_doc["aliases"]

    cell_ids = {row["id"] for row in cells}
    for row in cells:
        if row["id"] not in en_cells:
            raise ValueError(f"missing English cell name: {row['id']}")
        # b_real splits one Chinese item ("戴德金分割 / 柯西序列") into two English
        # items; English item lists are search text only, so only presence is required.
        if not en_items.get(row["id"]):
            raise ValueError(f"missing English items for {row['id']}")
        for old in row["pre"] + row["soft"]:
            if old not in cell_ids:
                raise ValueError(f"unknown cell reference {row['id']} -> {old}")
    if len({row["n"] for row in rows}) != len(rows):
        raise ValueError("duplicate result name; refusing ambiguous result identities")

    # Complete English display names for definitions: existing names first,
    # then the curated supplement. Never fall back to the key-result text.
    def_en_name: dict[str, str] = {}
    for key in defs:
        if mm_str.get(key):
            def_en_name[key] = mm_str[key]
    for key, name in names_en_doc.get("names", {}).items():
        if key in defs:
            def_en_name[key] = name
    missing_en = [key for key in defs if not def_en_name.get(key)]
    if missing_en:
        raise ValueError(f"missing English definition names: {missing_en[:5]}")
    if len({n for n in def_en_name.values()}) < 150:
        raise ValueError("English definition names suspiciously duplicated")

    reg = load_or_create_ids(cells, defs, rows)
    def_ids: dict[str, str] = reg["definitions"]
    res_ids: dict[str, str] = reg["results"]
    if len(set(def_ids.values())) != len(def_ids) or len(set(res_ids.values())) != len(res_ids):
        raise ValueError("duplicate IDs in registry")

    for key, value in defs.items():
        value["id"] = def_ids[key]
    for row in rows:
        row["id"] = res_ids[row["n"]]

    nodes: list[dict[str, Any]] = []
    cell_by_name = {row["name"]: row["id"] for row in cells}
    node_ids: set[str] = set()
    for row in cells:
        node_ids.add(row["id"])
    for key, value in defs.items():
        node_ids.add(value["id"])
    for row in rows:
        node_ids.add(row["id"])
    for key in aliases_map:
        if key not in node_ids:
            raise ValueError(f"alias target is not a node ID: {key!r}")

    def clean_aliases(node_id: str) -> list[str]:
        out: list[str] = []
        for term in aliases_map.get(node_id, []):
            term = str(term).strip()
            if term and term not in out:
                out.append(term)
        return out

    for row in cells:
        nodes.append({
            "id": row["id"], "type": "cell", "name_zh": row["name"],
            "name_en": en_cells[row["id"]], "aliases": clean_aliases(row["id"]),
            "source": "data/cells.json", "source_key": row["id"],
        })
    for key, value in defs.items():
        nodes.append({
            "id": value["id"], "type": "definition", "name_zh": key,
            "name_en": def_en_name[key], "aliases": clean_aliases(value["id"]),
            "source": "data/defs.json", "source_key": key,
        })
    for row in rows:
        nodes.append({
            "id": row["id"], "type": "result", "name_zh": row["n"],
            "name_en": row.get("ne") or None, "aliases": clean_aliases(row["id"]),
            "source": "data/results.json", "source_key": row["n"],
        })

    if len(node_ids) != len(nodes) or len({n["id"] for n in nodes}) != len(nodes):
        raise ValueError("node IDs must be globally unique")

    relations: list[dict[str, Any]] = []
    unresolved: list[dict[str, Any]] = []

    def add(from_id: str, to_id: str, kind: str, label_zh: str, label_en: str,
            provenance: str, **extra: Any) -> None:
        relations.append({
            "from": from_id, "to": to_id, "type": kind,
            "label_zh": label_zh, "label_en": label_en,
            "provenance": provenance, **extra,
        })

    for cell in cells:
        for target in cell["pre"]:
            add(cell["id"], target, "requires", "先修", "prerequisite",
                "cells.json:pre")
        for target in cell["soft"]:
            add(cell["id"], target, "recommended_before", "建议先修", "suggested prerequisite",
                "cells.json:soft")

    result_names = {row["n"] for row in rows}
    for row in rows:
        for rel in row.get("rel", []):
            target = rel.get("r", "")
            if target not in result_names:
                unresolved.append({"from": row["n"], "to": target, "reason": "missing result target"})
                continue
            kz, ke = rel.get("kz", ""), rel.get("ke", "")
            add(row["id"], res_ids[target], "result_relation", kz, ke, "results.json:rel",
                relation_kind_zh=kz.split("：")[0], relation_kind_en=ke.split(":")[0])

    ambiguous: list[dict[str, Any]] = []
    placement_notes: list[dict[str, Any]] = []
    for row in rows:
        if not row.get("go"):
            continue
        target = row["go"]
        cell_hit = cell_by_name.get(target)
        def_hit = def_ids.get(target)
        candidates = sorted({x for x in (cell_hit, def_hit) if x})
        if not candidates:
            unresolved.append({"from": row["n"], "to": target, "reason": "missing placement target"})
            continue
        extra: dict[str, Any] = {}
        if len(candidates) > 1:
            ambiguous.append({"from": row["n"], "to": target, "candidates": candidates})
            # v1.22 jumpTo() searched .cell titles only; keep the recorded cell target.
            to_id = cell_hit or candidates[0]
            extra = {
                "review_status": "ambiguous_label",
                "resolution": "cell-name-preferred (same as jumpTo)",
                "alternate_candidates": [x for x in candidates if x != to_id],
            }
        elif cell_hit:
            to_id = cell_hit
            extra = {"resolution": "cell-name", "review_status": "resolved"}
        else:
            to_id = candidates[0]
            extra = {"resolution": "definition-key", "review_status": "definition_target_not_cell"}
            placement_notes.append({
                "from": row["n"], "to": target, "definition_id": def_hit,
                "issue": "go names a definition; the pre-v1.24 page searched only course-cell titles. v1.24 opens the recorded definition node.",
            })
        add(row["id"], to_id, "placement_reference", "落点指向", "placement target",
            "results.json:go", **extra)

    unique: list[dict[str, Any]] = []
    seen = set()
    for rel in relations:
        key = (rel["from"], rel["to"], rel["type"], rel.get("strength", ""),
               rel["label_zh"], rel["label_en"], rel["provenance"])
        if key in seen:
            continue
        seen.add(key)
        unique.append({"id": f"rel:{len(unique) + 1:04d}", **rel})

    for rel in unique:
        if rel["type"] != "result_relation":
            continue
        reverse = next((x for x in unique if x["type"] == "result_relation"
                        and x["from"] == rel["to"] and x["to"] == rel["from"]), None)
        if reverse:
            rel["pair_key"] = ":".join(sorted([rel["from"], rel["to"]]))
            rel["reciprocal"] = True

    # ---- v1.26: review legacy edges, promote accepted candidates, add curated edges ----
    reviews_path = DATA / "candidate_reviews.json"
    curated_path = DATA / "relations_curated.json"
    reviews_doc = read(reviews_path) if reviews_path.exists() else {"reviews": {}}
    curated_doc = read(curated_path) if curated_path.exists() else {"reclassify": [], "relations": []}
    node_by_id = {n["id"]: n for n in nodes}
    node_types = {n["id"]: n["type"] for n in nodes}

    def set_type(rel: dict[str, Any], new_type: str, why: str) -> None:
        rel["type"] = new_type
        rel["label_zh"], rel["label_en"] = RELATION_LABELS[new_type]
        rel["provenance"] = "curated:v1.26"
        rel["review_status"] = "human_reviewed"
        rel["review_rationale"] = why
        rel.pop("strength", None)

    # 1) reclassify legacy edges whose type was only a teaching order or a
    #    generic related_to that can now be stated precisely
    reclass_map = {(r["from"], r["to"], r["old_type"]): r for r in curated_doc.get("reclassify", [])}
    for rel in unique:
        key = (rel["from"], rel["to"], rel["type"])
        if key in reclass_map:
            item = reclass_map[key]
            set_type(rel, item["new_type"], item["rationale"])
            if item.get("provenance"):
                rel["provenance"] = item["provenance"]
            if item.get("flip"):
                rel["from"], rel["to"] = rel["to"], rel["from"]
                rel["label_zh"], rel["label_en"] = RELATION_LABELS[item["new_type"]]

    # 2) promote accepted candidates (direction may be flipped for canonical form)
    candidates_raw = build_candidates(cells, defs, nodes)
    cand_by_id = {c["id"]: c for c in candidates_raw}
    cand_review_status: dict[str, str] = {}
    promoted: list[dict[str, Any]] = []
    for cid, decision in reviews_doc.get("reviews", {}).items():
        cand = cand_by_id.get(cid)
        if cand is None:
            continue
        cand_review_status[cid] = decision["decision"]
        if decision["decision"] != "accepted" or not decision.get("resolved_type"):
            continue
        a, b = cand["from"], cand["to"]
        if decision.get("flip"):
            a, b = b, a
        new_type = decision["resolved_type"]
        if new_type not in RELATION_LABELS:
            raise ValueError(f"unknown reviewed type {new_type!r} for {cid}")
        promoted.append({
            "from": a, "to": b, "type": new_type,
            "label_zh": RELATION_LABELS[new_type][0],
            "label_en": RELATION_LABELS[new_type][1],
            "provenance": f"candidate:{cid}",
            "review_status": "human_reviewed",
            "review_rationale": decision.get("rationale", ""),
            "evidence": cand.get("evidence", {}).get("quote", ""),
        })

    # 3) curated definition-layer edges
    curated_edges = []
    for item in curated_doc.get("relations", []):
        new_type = item["type"]
        if new_type not in RELATION_LABELS:
            raise ValueError(f"unknown curated type {new_type!r}")
        curated_edges.append({
            "from": item["from"], "to": item["to"], "type": new_type,
            "label_zh": item.get("label_zh") or RELATION_LABELS[new_type][0],
            "label_en": item.get("label_en") or RELATION_LABELS[new_type][1],
            "provenance": item.get("provenance", "curated:v1.26"),
            "review_status": item.get("review_status", "human_reviewed"),
            "evidence": item.get("evidence", ""),
        })
        if item.get("condition"):
            curated_edges[-1]["condition"] = item["condition"]

    # Existing pair+type keys: exact duplicates are skipped.  For the same ordered
    # pair with a different type, a curated/promoted specific relation replaces a
    # generic related_to; otherwise both are kept (they say different things).
    def pair_key(e: dict[str, Any]) -> tuple[str, str]:
        return (e["from"], e["to"])

    existing_exact = {(e["from"], e["to"], e["type"]) for e in unique}
    generic_by_pair = {pair_key(e): e for e in unique if e["type"] == "related_to"}

    def merge_candidate(edge: dict[str, Any], source_rank: int) -> None:
        exact = (edge["from"], edge["to"], edge["type"])
        if exact in existing_exact:
            return
        # same pair already has a stronger reviewed relation?
        existing_specific = [e for e in unique if (e["from"], e["to"]) == (edge["from"], edge["to"]) and e["type"] != "related_to"]
        if existing_specific and edge["type"] == "related_to":
            return
        if edge["type"] != "related_to" and edge["from"] in node_types and edge["to"] in node_by_id:
            gen = generic_by_pair.get((edge["from"], edge["to"]))
            if gen is not None:
                gen.update({
                    "type": edge["type"], "label_zh": edge["label_zh"], "label_en": edge["label_en"],
                    "provenance": edge["provenance"], "review_status": edge.get("review_status", "human_reviewed"),
                    "evidence": edge.get("evidence", ""), "review_rationale": edge.get("review_rationale", ""),
                })
                existing_exact.add((gen["from"], gen["to"], gen["type"]))
                return
        new_id = f"rel:{len(unique) + 1:04d}"
        unique.append({"id": new_id, **edge})
        existing_exact.add(exact)

    for edge in curated_edges:
        if edge["from"] not in node_types or edge["to"] not in node_types:
            raise KeyError(f"curated relation target missing: {edge['from']} -> {edge['to']}")
        if edge["from"] == edge["to"]:
            raise ValueError(f"curated self-loop: {edge['from']}")
        merge_candidate(edge, 1)
    for edge in promoted:
        if edge["from"] not in node_types or edge["to"] not in node_types:
            raise KeyError(f"promoted candidate target missing: {edge['from']} -> {edge['to']}")
        merge_candidate(edge, 2)

    # 4) candidates already promoted are no longer "unreviewed"; keep the review
    # decision on the record.
    for c in candidates_raw:
        c["review_status"] = cand_review_status.get(c["id"], "pending")
        c["review_decision"] = c["review_status"]

    # 5) one generic related_to never coexists with a more specific relation on
    # the same ordered pair (different types on a pair are redundant).
    specific = {(e["from"], e["to"]) for e in unique if e["type"] != "related_to"}
    unique = [e for e in unique if not (e["type"] == "related_to" and (e["from"], e["to"]) in specific)]

    # 6) v1.31 relation hygiene: related_to is undirected in meaning.  Keep one
    #    edge per unordered pair and drop it when a specific relation already
    #    describes the same pair in either direction.
    undirected_specific = {
        frozenset((e["from"], e["to"])) for e in unique if e["type"] != "related_to"
    }
    seen_related: set[frozenset[str]] = set()
    kept: list[dict[str, Any]] = []
    removed_related: list[str] = []
    for rel in unique:
        if rel["type"] == "related_to":
            u = frozenset((rel["from"], rel["to"]))
            if u in undirected_specific or u in seen_related:
                removed_related.append(rel["id"])
                continue
            seen_related.add(u)
        kept.append(rel)
    unique = kept
    for i, rel in enumerate(unique, 1):
        rel["id"] = f"rel:{i:04d}"

    candidates = candidates_raw
    graph_audit = audit_graph(nodes, unique, candidates)

    nodes_doc = {
        "_meta": {
            "version": VERSION, "count": len(nodes),
            "id_scheme": "course cells keep their short stage ID; definitions are def_NNN; results are res_NNN; see data/ids.json",
            "license": "CC BY 4.0",
            "note": "name_en for definitions is a display name, never a key result; aliases are curated search terms (see data/aliases.json).",
        },
        "nodes": nodes,
    }
    relations_doc = {
        "_meta": {
            "version": VERSION, "count": len(unique), "license": "CC BY 4.0",
            "note": "Confirmed edges extracted only from existing source fields; no new mathematical claims. Machine candidates live in candidates.json. See data_audit.json.",
        },
        "relations": unique,
    }
    candidates_doc = {
        "_meta": {
            "version": VERSION, "count": len(candidates), "license": "CC BY 4.0",
            "note": "Machine-extracted relation proposals with quoted evidence. In v1.26 71 were reviewed and promoted into relations.json; 7 remain deferred and are not confirmed mathematics.",
            "status_legend": {
                "extracted": "deterministic text containment from structured fields (part_of)",
                "proposed": "sentence mention / keyword hint from definition prose (related_to)",
            },
            "review_workflow": "data/candidate_reviews.json records each decision and rationale; accepted candidates are promoted by build_dataset.py, deferred ones stay pending.",
        },
        "candidates": candidates,
    }
    candidates_by_type = Counter(c["type"] for c in candidates)
    candidates_by_status = Counter(c["status"] for c in candidates)
    candidates_by_confidence = Counter(c["confidence"] for c in candidates)
    candidates_by_review = Counter(c.get("review_status", "pending") for c in candidates)
    relations_by_provenance = Counter("curated" if rel.get("provenance", "").startswith("curated:") or rel.get("provenance", "").startswith("candidate:") else "legacy" for rel in unique)

    knowledge_raw["_meta"] = {**knowledge_raw.get("_meta", {}), "version": VERSION,
                              "count": len(knowledge), "stats": knowledge_stats}
    cells_raw["_meta"] = {**cells_raw.get("_meta", {}), "version": VERSION, "count": len(cells),
                          "identity": "id is the permanent course-cell ID; pre/soft reference it"}
    defs_raw["_meta"] = {**defs_raw.get("_meta", {}), "version": VERSION, "count": len(defs),
                         "identity": "dictionary key is the legacy route; id is the permanent node ID (see ids.json)"}
    results_raw["_meta"] = {**results_raw.get("_meta", {}), "version": VERSION, "count": len(rows),
                            "identity": "n is the legacy route; id is the permanent node ID (see ids.json)"}

    search_doc = build_search_doc(nodes, cells, defs, rows, unique, candidates,
                                  curriculum, en_items, en_layers)

    english_doc = build_english_mirror(
        cells, en_cells, en_items, en_notes, curriculum, en_defs, en_layers,
        mm_str, names_en_doc.get("names", {}))

    # ---- write source-of-truth / derived files ----
    write(DATA / "english.json", english_doc)
    write(DATA / "nodes.json", nodes_doc)
    write(DATA / "relations.json", relations_doc)
    write(DATA / "candidates.json", candidates_doc)
    write(DATA / "cells.json", cells_raw, 2)
    write(DATA / "defs.json", defs_raw, 1)
    write(DATA / "results.json", results_raw, 2)
    write(DATA / "search.json", search_doc)
    write(DATA / "knowledge.json", knowledge_raw, 2)
    with (HERE / "kp_data.js").open("w", encoding="utf-8", newline="\n") as fh:
        kp_payload = {"version": VERSION, "points": knowledge}
        if knowledge_raw.get("kaoyan"):
            kp_payload["kaoyan"] = knowledge_raw["kaoyan"]
        fh.write("/* SPDX-License-Identifier: CC-BY-4.0 */\n"
                 "/* Generated by build_dataset.py from data/knowledge.json — do not edit by hand. */\n"
                 "window.MM_KP = " + json.dumps(kp_payload, ensure_ascii=False, separators=(",", ":")) + ";\n")
    with (HERE / "results_data.js").open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("// SPDX-License-Identifier: CC-BY-4.0\n"
                 "// 表 16 成果定位数据（由 data/results.json 生成；页面经 window.MM_RESULTS 读取）\n"
                 "window.MM_RESULTS = " + json.dumps(results_raw, ensure_ascii=False) + ";\n")
    with (HERE / "search_data.js").open("w", encoding="utf-8", newline="\n") as fh:
        fh.write("/* SPDX-License-Identifier: CC-BY-4.0 */\n"
                 "/* Generated by build_dataset.py from data/search.json — do not edit by hand. */\n"
                 "window.MM_SEARCH = " + json.dumps(search_doc, ensure_ascii=False, separators=(",", ":")) + ";\n")
    mirror = ["cells.json", "defs.json", "results.json", "nodes.json", "relations.json", "ids.json",
              "candidates.json", "candidate_reviews.json", "relations_curated.json",
              "aliases.json", "search.json", "curriculum.json", "names_en.json", "english.json",
              "knowledge.json"]
    for name in mirror:
        obj = read(DATA / name)
        write(PKG / name, obj, 1 if name == "defs.json" else 2)
    for schema in (DATA / "schema").glob("*.json"):
        raw = schema.read_text(encoding="utf-8").replace("\r\n", "\n")
        pkg_schema = PKG / "schema" / schema.name
        pkg_schema.parent.mkdir(parents=True, exist_ok=True)
        with pkg_schema.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(raw if raw.endswith("\n") else raw + "\n")

    # ---- export bundle ----
    EXPORT.mkdir(parents=True, exist_ok=True)
    with (EXPORT / "nodes.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        fields = ["id", "type", "name_zh", "name_en", "aliases", "source", "source_key"]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for node in nodes:
            writer.writerow({**{k: node.get(k) or "" for k in fields}, "aliases": "|".join(node["aliases"])})
    with (EXPORT / "relations.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        fields = ["id", "from", "to", "type", "strength", "label_zh", "label_en",
                  "relation_kind_zh", "relation_kind_en", "provenance", "resolution", "review_status",
                  "condition", "evidence"]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for rel in unique:
            writer.writerow({k: rel.get(k, "") for k in fields})
    with (EXPORT / "candidates.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        fields = ["id", "from", "to", "type", "status", "confidence", "method", "provenance",
                  "label_zh", "label_en", "suggested_type", "evidence_quote"]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for c in candidates:
            writer.writerow({"id": c["id"], "from": c["from"], "to": c["to"], "type": c["type"],
                             "status": c["status"], "confidence": c["confidence"], "method": c["method"],
                             "provenance": c["provenance"], "label_zh": c["label_zh"], "label_en": c["label_en"],
                             "suggested_type": c.get("suggested_type", ""),
                             "evidence_quote": c.get("evidence", {}).get("quote", "")})

    graphml = ET.Element(f"{XMLNS}graphml")
    for spec in [
        {"id": "name_zh", "for": "node", "attr.name": "name_zh", "attr.type": "string"},
        {"id": "node_type", "for": "node", "attr.name": "type", "attr.type": "string"},
        {"id": "edge_type", "for": "edge", "attr.name": "type", "attr.type": "string"},
        {"id": "label_zh", "for": "edge", "attr.name": "label_zh", "attr.type": "string"},
        {"id": "provenance", "for": "edge", "attr.name": "provenance", "attr.type": "string"},
        {"id": "status", "for": "edge", "attr.name": "status", "attr.type": "string"},
    ]:
        ET.SubElement(graphml, f"{XMLNS}key", spec)
    graph = ET.SubElement(graphml, f"{XMLNS}graph", edgedefault="directed")
    for node in nodes:
        item = ET.SubElement(graph, f"{XMLNS}node", id=node["id"])
        ET.SubElement(item, f"{XMLNS}data", key="name_zh").text = node["name_zh"]
        ET.SubElement(item, f"{XMLNS}data", key="node_type").text = node["type"]
    for rel in unique:
        edge = ET.SubElement(graph, f"{XMLNS}edge", id=rel["id"], source=rel["from"], target=rel["to"])
        ET.SubElement(edge, f"{XMLNS}data", key="edge_type").text = rel["type"]
        ET.SubElement(edge, f"{XMLNS}data", key="label_zh").text = rel["label_zh"]
        ET.SubElement(edge, f"{XMLNS}data", key="provenance").text = rel["provenance"]
        ET.SubElement(edge, f"{XMLNS}data", key="status").text = "confirmed"
    ET.indent(graphml, space="  ")
    ET.ElementTree(graphml).write(EXPORT / "relations.graphml", encoding="utf-8", xml_declaration=True)

    counts = Counter(rel["type"] for rel in unique)
    baseline = {
        "cells": len(cells), "definitions": len(defs), "results": len(rows),
        "tables": len(tables_raw.get("tables", [])),
        "strong_prerequisite_edges": sum(len(c["pre"]) for c in cells),
        "soft_prerequisite_edges": sum(len(c["soft"]) for c in cells),
        "result_relations": sum(len(x.get("rel", [])) for x in rows),
        "placement_references": sum(1 for x in unique if x["type"] == "placement_reference"),
        "nodes": len(nodes), "relations": len(unique), "candidates": len(candidates),
    }
    audit = {
        "version": VERSION,
        "as_of": AS_OF,
        "baseline": baseline,
        "relations_by_type": dict(counts),
        "candidates_by_type": dict(candidates_by_type),
        "candidates_by_status": dict(candidates_by_status),
        "candidates_by_confidence": dict(candidates_by_confidence),
        "candidates_by_review": dict(candidates_by_review),
        "relations_by_provenance": dict(relations_by_provenance),
        "isolated_nodes": graph_audit["confirmed"]["isolated_count"],
        "deferred_candidates": sorted(cid for cid, dec in reviews_doc.get("reviews", {}).items() if dec.get("decision") == "deferred"),
        "rejected_candidates": sorted(cid for cid, dec in reviews_doc.get("reviews", {}).items() if dec.get("decision") == "rejected"),
        "placement_resolution": dict(Counter(rel.get("resolution") for rel in unique
                                             if rel["type"] == "placement_reference")),
        "ambiguous_placement": ambiguous,
        "placement_definition_targets": placement_notes,
        "unresolved_relation_targets": unresolved,
        "name_overlap_definitions_results": sorted(set(defs) & result_names),
        "graph_audit": graph_audit,
        "pending_human_review": {
            "ambiguous_placements": [x["from"] for x in ambiguous],
            "placement_definition_targets_resolved_in_ui": len(placement_notes),
            "candidate_relations_total": len(candidates),
            "candidate_relations_reviewed": sum(1 for c in candidates if c.get("review_status") != "pending"),
            "candidate_relations_accepted": sum(1 for c in candidates if c.get("review_status") == "accepted"),
            "candidate_relations_deferred": sum(1 for c in candidates if c.get("review_status") == "deferred"),
            "candidate_relations_rejected": sum(1 for c in candidates if c.get("review_status") == "rejected"),
            "candidate_relations_pending": sum(1 for c in candidates if c.get("review_status") not in ("accepted", "rejected")),
            "candidate_relations_pending_note": "deferred candidates are already reviewed and deliberately not promoted; true unreviewed = 0",
            "knowledge_points": len(knowledge),
            "knowledge_points_with_example": knowledge_stats["examples"],
            "knowledge_drills": knowledge_stats["drills"],
            "knowledge_covered_cells": knowledge_stats["covered_cells"],
            "note": "v1.39 keeps the v1.32 review outcome unchanged: 114 candidates = 104 accepted and promoted, 7 deferred and 3 rejected (v1.26: 71 accepted / 7 deferred; v1.32: 33 accepted / 3 rejected). Placement links retain the v1.24 resolution; see data/candidate_reviews.json for every decision and rationale.",
        },
        "relation_vocabulary": {
            "version": "1.26",
            "types": {k: {"zh": v[0], "en": v[1]} for k, v in RELATION_LABELS.items()},
            "note": "v1.26 separates mathematical dependence from teaching order and from weak association. Special-case/instance directions point from the special object to the general object; their inverse labels are generated in the UI only.",
        },
        "candidate_review_summary": {
            "total": len(candidates),
            "accepted": sum(1 for c in candidates if c.get("review_status") == "accepted"),
            "deferred": sum(1 for c in candidates if c.get("review_status") == "deferred"),
            "rejected": sum(1 for c in candidates if c.get("review_status") == "rejected"),
            "pending": sum(1 for c in candidates if c.get("review_status") == "pending"),
            "deferred_ids": sorted(cid for cid, dec in reviews_doc.get("reviews", {}).items() if dec.get("decision") == "deferred"),
            "rejected_ids": sorted(cid for cid, dec in reviews_doc.get("reviews", {}).items() if dec.get("decision") == "rejected"),
            "reclassified_legacy": len(curated_doc.get("reclassify", [])),
        },
    }
    write(DATA / "data_audit.json", audit)
    if (PKG / "data_audit.json").exists():
        write(PKG / "data_audit.json", audit)

    # A self-contained, deterministic data bundle for people who do not use git.
    bundle = EXPORT / "math-map-data.zip"
    files = {
        "README.md": (EXPORT / "README.md").read_bytes(),
        "nodes.json": (DATA / "nodes.json").read_bytes(),
        "relations.json": (DATA / "relations.json").read_bytes(),
        "relations_curated.json": (DATA / "relations_curated.json").read_bytes(),
        "candidates.json": (DATA / "candidates.json").read_bytes(),
        "candidate_reviews.json": (DATA / "candidate_reviews.json").read_bytes(),
        "aliases.json": (DATA / "aliases.json").read_bytes(),
        "search.json": (DATA / "search.json").read_bytes(),
        "curriculum.json": (DATA / "curriculum.json").read_bytes(),
        "ids.json": (DATA / "ids.json").read_bytes(),
        "english.json": (DATA / "english.json").read_bytes(),
        "knowledge.json": (DATA / "knowledge.json").read_bytes(),
        "nodes.csv": (EXPORT / "nodes.csv").read_bytes(),
        "relations.csv": (EXPORT / "relations.csv").read_bytes(),
        "candidates.csv": (EXPORT / "candidates.csv").read_bytes(),
        "relations.graphml": (EXPORT / "relations.graphml").read_bytes(),
        **{f"schema/{p.name}": p.read_bytes() for p in sorted((DATA / "schema").glob("*.json"))},
    }
    manifest = {
        "version": VERSION,
        "counts": {"nodes": len(nodes), "relations": len(unique), "candidates": len(candidates)},
        "files": {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())},
    }
    files["manifest.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with zipfile.ZipFile(bundle, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 22, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 0  # pin: ZipInfo defaults to 3 on POSIX, 0 on Windows → CI zip bytes differed
            info.external_attr = 0o644 << 16
            zf.writestr(info, data)
    (EXPORT / f"math-map-data-v{VERSION}.zip").write_bytes(bundle.read_bytes())

    print(json.dumps({
        "version": VERSION,
        "baseline": baseline,
        "candidates_by_type": dict(candidates_by_type),
        "candidates_by_status": dict(candidates_by_status),
        "candidates_by_confidence": dict(candidates_by_confidence),
        "confirmed_isolated": graph_audit["confirmed"]["isolated_count"],
        "combined_isolated": graph_audit["with_candidates"]["isolated_count"],
        "search_nodes": len(search_doc["nodes"]),
        "search_edges": len(search_doc["edges"]),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
