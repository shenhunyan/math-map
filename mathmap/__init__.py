"""Math Map — a data-only entry point to the interactive atlas of mathematics.

The package exposes the same JSON data as the website without starting a
browser. Data is licensed CC BY 4.0; see LICENSE-CONTENT and LICENSES.md.

    cells()            24 course cells (id / stage / name / pre / soft / items / note)
    defs()             202 definitions keyed by their legacy display key
    tables()           16 table definitions
    results()          38 placed results (table 16)
    nodes()            264 unified identity records
    relations()        484 reviewed directed relations (v1.26 vocabulary)
    candidates()       114 machine-extracted candidates with review status (104 accepted, 7 deferred, 3 rejected)
    aliases()          curated search aliases (synonyms, acronyms, symbols)
    export(format)     write a self-contained JSON, CSV or GraphML dataset

v1.24 query layer (ID-aware, bilingual, symbol-tolerant):

    search(query)                       unified ranked search over the offline index
    prerequisites(node_id)              direct required prerequisites
    successors(node_id)                 nodes that directly require the given node
    recommended(node_id)                direct suggested-before prerequisites
    neighbours_by_type(node_id, type)   confirmed in/out neighbours of one relation type
    neighborhood(node_id, depth=1)      local confirmed + candidate graph around a node
    learning_path(target, known=None)   ordered cells for one goal or a goal set (v1.32 concepts)

v1.33 tool layer (read-only, uniform JSON envelope; see ``mathmap.tools``):

    from mathmap.tools import call_tool, list_tools
    call_tool("plan_learning_path", {"target": "def_216", "known": "高中"})

Nine tools: search_concepts, get_concept, get_prerequisites, get_dependents,
get_relations, find_connection, plan_learning_path, get_visualization,
get_knowledge_point.
Command line: ``python -m mathmap.tools --list``.

Legacy functions keep their historical return shapes.
"""
from __future__ import annotations

import csv
import io
import json
import unicodedata
import xml.etree.ElementTree as ET
from collections import deque
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

__version__ = "1.42"
__all__ = [
    "cells", "defs", "tables", "results", "frame", "cell", "definition", "result",
    "nodes", "relations", "candidates", "aliases", "get", "search",
    "prerequisites", "successors", "recommended", "neighbours_by_type",
    "neighborhood", "learning_path", "concepts_for", "export",
    "knowledge_points", "knowledge_point", "knowledge_pre", "tools",
]

_D = Path(__file__).parent / "data"
_XMLNS = "{http://graphml.graphdrawing.org/xmlns}"
_TYPE_ORDER = {"cell": 0, "definition": 1, "result": 2}

# Greek letters are folded to their Latin names so "ζ" searches as "zeta" and
# "ω" as "omega". Applied after NFKC + casefold.
_GREEK = {
    "α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta", "ε": "epsilon",
    "ζ": "zeta", "η": "eta", "θ": "theta", "ι": "iota", "κ": "kappa",
    "λ": "lambda", "μ": "mu", "ν": "nu", "ξ": "xi", "ο": "omicron",
    "π": "pi", "ρ": "rho", "σ": "sigma", "ς": "sigma", "τ": "tau",
    "υ": "upsilon", "φ": "phi", "χ": "chi", "ψ": "psi", "ω": "omega",
}


@lru_cache(maxsize=None)
def _load(name: str) -> Any:
    with open(_D / name, encoding="utf-8") as f:
        return json.load(f)


def cells() -> list[dict]:
    """24 course cells: permanent id, stage, name, pre, soft, items, note."""
    return _load("cells.json")["cells"]


def defs() -> dict[str, dict]:
    """202 definitions: {key: {id, k, d, t?, s, e, w, l, st?, as?}}"""
    return _load("defs.json")["defs"]


def tables() -> list[dict]:
    """16 table metadata records: no, name, axes, question, note."""
    return _load("tables.json")["tables"]


def results() -> list[dict]:
    """38 results from table 16, grouped in display order."""
    groups = _load("results.json")["groups"]
    out = []
    for group in groups:
        for row in group["rows"]:
            out.append({**row, "group": group["gz"], "group_en": group["ge"]})
    return out


def cell(name: str) -> dict | None:
    """Find a course cell by permanent ID or legacy display name."""
    for item in cells():
        if item["id"] == name or item["name"] == name:
            return item
    return None


def definition(name: str) -> dict | None:
    """Find a definition by legacy display key or permanent id."""
    values = defs()
    if name in values:
        return values[name]
    for value in values.values():
        if value.get("id") == name:
            return value
    return None


def result(name: str) -> dict | None:
    """Find a placed result by legacy name, English name, or permanent id."""
    for row in results():
        if row.get("n") == name or row.get("ne") == name or row.get("id") == name:
            return row
    return None


def nodes() -> list[dict]:
    """264 unified identity records: id, type, names, aliases, source_key."""
    return _load("nodes.json")["nodes"]


def relations() -> list[dict]:
    """Reviewed directed relations (v1.26 vocabulary; CC BY 4.0)."""
    return _load("relations.json")["relations"]


def candidates() -> list[dict]:
    """114 machine-extracted relation candidates with their review status."""
    return _load("candidates.json")["candidates"]


def aliases(node_id: str | None = None):
    """Curated search aliases: the whole mapping, or the list for one node ID."""
    mapping = _load("aliases.json")["aliases"]
    if node_id is None:
        return {key: list(value) for key, value in mapping.items()}
    return list(mapping.get(node_id, []))


def knowledge_points() -> list[dict]:
    """Knowledge-point detail records (v1.38: 30 primary-school points)."""
    return _load("knowledge.json")["points"]


def knowledge_point(pk_id: str) -> dict | None:
    """Find one knowledge point by permanent ID (``kp_s_frac_0``)."""
    for row in knowledge_points():
        if row["id"] == pk_id:
            return row
    return None


def knowledge_pre(pk_id: str, recursive: bool = False) -> list[str]:
    """Prerequisite knowledge-point IDs of one point (direct, or full closure)."""
    by_id = {row["id"]: row for row in knowledge_points()}
    if pk_id not in by_id:
        raise KeyError(f"unknown knowledge point: {pk_id}")
    if not recursive:
        return list(by_id[pk_id].get("pre") or [])
    seen: list[str] = []
    stack = list(by_id[pk_id].get("pre") or [])
    while stack:
        cur = stack.pop()
        if cur in seen or cur not in by_id:
            continue
        seen.append(cur)
        stack.extend(by_id[cur].get("pre") or [])
    return seen


def get(node_id: str) -> dict | None:
    """Return a legacy data record by permanent node ID or legacy key."""
    for item in cells():
        if item["id"] == node_id or item["name"] == node_id:
            return item
    if node_id in defs():
        return defs()[node_id]
    for key, value in defs().items():
        if value.get("id") == node_id:
            return value
    for row in results():
        if node_id in (row.get("id"), row.get("n"), row.get("ne")):
            return row
    return None


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------

def _fold(text: Any) -> str:
    """Normalise for matching: NFKC, case, Greek names, keep letters/digits/CJK."""
    s = unicodedata.normalize("NFKC", str(text or "")).casefold()
    s = "".join(_GREEK.get(ch, ch) for ch in s)
    return "".join(ch for ch in s if ch.isalnum())


@lru_cache(maxsize=None)
def _index():
    doc = _load("search.json")
    by_id = {n["id"]: n for n in doc["nodes"]}
    edges = doc["edges"]
    placements = doc["placements"]
    return doc, by_id, edges, placements


def _node_primary(node: Mapping[str, Any]) -> list[str]:
    return [v for v in (node.get("name_zh"), node.get("name_en"), node.get("id"),
                        node.get("source_key")) if v]


def _node_extra(node: Mapping[str, Any]) -> str:
    return _fold(" ".join(str(node.get(k) or "") for k in
                          ("sub_zh", "sub_en", "extra_zh", "extra_en")))


def _score_tokens(node: Mapping[str, Any], tokens: Sequence[str]) -> tuple[int, list[str]] | None:
    primary = [v for v in (_fold(x) for x in _node_primary(node)) if v]
    alias = [v for v in (_fold(x) for x in node.get("aliases", [])) if v]
    extra = _node_extra(node)
    total = 0
    how: set[str] = set()
    for token in tokens:
        best = 0
        where = ""
        for value in primary:
            if value == token:
                score = 100
            elif value.startswith(token):
                score = 70
            elif token in value:
                score = 45
            else:
                score = 0
            if score > best:
                best, where = score, "name"
        for value in alias:
            if value == token:
                score = 90
            elif value.startswith(token):
                score = 64
            elif token in value:
                score = 40
            else:
                score = 0
            if score > best:
                best, where = score, "alias"
        if best == 0 and token in extra:
            best, where = 15, "extra"
        if best == 0:
            return None
        total += best
        how.add(where)
    return total, sorted(how)


def _rank(tokens: Sequence[str]) -> list[dict[str, Any]]:
    _, by_id, _, _ = _index()
    found: list[tuple[int, int, int, str, dict[str, Any]]] = []
    for node in by_id.values():
        scored = _score_tokens(node, tokens)
        if scored is None:
            continue
        total, how = scored
        total += {"cell": 8, "result": 6, "definition": 4}.get(node["type"], 0)
        found.append((-total, _TYPE_ORDER.get(node["type"], 9), len(node["name_zh"]),
                      node["name_zh"], {
                          "id": node["id"], "type": node["type"],
                          "name": node["name_zh"], "name_en": node.get("name_en"),
                          "score": total, "matched": how,
                      }))
    found.sort(key=lambda x: x[:4])
    return [item[4] for item in found]


def search(query: str, limit: int = 30) -> list[dict[str, Any]]:
    """Ranked search across names, IDs, aliases, descriptions and symbols.

    The query is folded (NFKC, case-insensitive, Greek letter names, symbol
    punctuation removed). Space-separated words are treated as AND terms; if
    that yields nothing the whole phrase is tried as one term.

    ``matched`` lists the layers that produced the hit: ``name`` / ``alias`` /
    ``extra``. ``score`` is an internal relevance number, higher is better.
    """
    if not query or not str(query).strip():
        return []
    tokens = [_fold(t) for t in str(query).split()]
    tokens = [t for t in tokens if t]
    if not tokens:
        return []
    hits = _rank(tokens)
    if not hits and len(tokens) > 1:
        hits = _rank([_fold(query)])
    return hits[:limit]


# ---------------------------------------------------------------------------
# Graph helpers
# ---------------------------------------------------------------------------

def _adjacency(*types: str, strength: str | None = None) -> dict[str, list[str]]:
    graph: dict[str, list[str]] = {}
    for rel in relations():
        if rel["type"] in types:
            if strength is not None and rel.get("strength") != strength:
                continue
            graph.setdefault(rel["from"], []).append(rel["to"])
    return graph


def prerequisites(node_id: str, recursive: bool = False) -> list[str]:
    """Permanent IDs of direct (or transitive) required prerequisites.

    Soft prerequisites (recommended_before) are not included. The return order is
    deterministic (breadth-first, deduplicated).
    """
    graph = _adjacency("requires")
    start = node_id
    found: list[str] = []
    seen = {start}
    queue: deque[str] = deque([start])
    while queue:
        current = queue.popleft()
        for item in graph.get(current, []):
            if item in seen:
                continue
            seen.add(item)
            found.append(item)
            if recursive:
                queue.append(item)
    return found


def successors(node_id: str) -> list[str]:
    """Nodes that directly require the given node."""
    return sorted(key for key, values in _adjacency("requires").items() if node_id in values)


def recommended(node_id: str) -> list[str]:
    """Direct recommended-before prerequisites (not required for a learning path)."""
    return _adjacency("recommended_before").get(node_id, [])


def neighbours_by_type(node_id: str, rel_type: str, direction: str = "out") -> list[str]:
    """Confirmed neighbours of one relation type (inner graph inspection)."""
    out: list[str] = []
    for rel in relations():
        if rel["type"] != rel_type:
            continue
        if direction in ("out", "both") and rel["from"] == node_id and rel["to"] not in out:
            out.append(rel["to"])
        if direction in ("in", "both") and rel["to"] == node_id and rel["from"] not in out:
            out.append(rel["from"])
    return out


def _resolve_node_id(ref: str) -> str | None:
    """Resolve a permanent ID, legacy key, Chinese or English name to a node ID.

    Exact matches on permanent ID win, then course cell names, definition keys,
    result names and English names. Same-title nodes of different types stay
    distinct: the caller should pass an ID when the type matters.
    """
    if not ref:
        return None
    ref = str(ref).strip()
    _, by_id, _, _ = _index()
    if ref in by_id:
        return ref
    for node in by_id.values():
        if node.get("source_key") == ref:
            return node["id"]
    for node in by_id.values():
        if node["name_zh"] == ref:
            return node["id"]
    folded = _fold(ref)
    for wanted in ("name_en",):
        for node in by_id.values():
            if node.get(wanted) and _fold(node[wanted]) == folded:
                return node["id"]
    for node in by_id.values():
        if any(_fold(a) == folded for a in node.get("aliases", [])):
            return node["id"]
    return None


def _edge_pairs() -> list[dict[str, Any]]:
    _, _, edges, _ = _index()
    return edges


def neighborhood(node_id: str, depth: int = 1, include_candidates: bool = True,
                 direction: str = "both", max_nodes: int = 40) -> dict[str, Any]:
    """Local graph around one node, up to ``depth`` hops.

    ``direction`` is ``"both"`` (default), ``"out"`` (follow edges from the
    centre) or ``"in"`` (edges pointing at the centre). Confirmed edges are
    always included; machine-extracted candidate edges are included unless
    ``include_candidates`` is False and always carry ``status`` /
    ``confidence`` so callers can filter them. ``max_nodes`` truncates a wide
    neighbourhood deterministically (breadth-first, lowest node ID first).
    """
    if depth < 1:
        raise ValueError("depth must be >= 1")
    if direction not in ("both", "in", "out"):
        raise ValueError("direction must be 'both', 'in' or 'out'")
    resolved = _resolve_node_id(node_id)
    if resolved is None:
        raise KeyError(f"unknown node: {node_id!r}")
    _, by_id, _, _ = _index()
    edges = [e for e in _edge_pairs()
             if include_candidates or e.get("status") == "confirmed"]
    incident: dict[str, list[dict[str, Any]]] = {}
    for edge in edges:
        incident.setdefault(edge["from"], []).append(edge)
        incident.setdefault(edge["to"], []).append(edge)

    def neighbours(nid: str) -> list[str]:
        out: set[str] = set()
        for edge in incident.get(nid, []):
            if direction in ("both", "out") and edge["from"] == nid:
                out.add(edge["to"])
            if direction in ("both", "in") and edge["to"] == nid:
                out.add(edge["from"])
        out.discard(nid)
        return sorted(out)

    order = [resolved]
    seen = {resolved}
    frontier = [resolved]
    truncated = False
    for _ in range(depth):
        nxt: list[str] = []
        for cur in frontier:
            for nb in neighbours(cur):
                if nb in seen:
                    continue
                if len(order) >= max_nodes:
                    truncated = True
                    continue
                seen.add(nb)
                order.append(nb)
                nxt.append(nb)
        frontier = nxt
    used = [e for e in edges if e["from"] in seen and e["to"] in seen and e["from"] != e["to"]]
    return {
        "center": resolved,
        "depth": depth,
        "direction": direction,
        "truncated": truncated,
        "nodes": [{
            "id": nid, "type": by_id[nid]["type"], "name_zh": by_id[nid]["name_zh"],
            "name_en": by_id[nid].get("name_en"),
        } for nid in order],
        "edges": [{
            "id": e["id"], "from": e["from"], "to": e["to"], "type": e["type"],
            "label_zh": e.get("label_zh", ""), "label_en": e.get("label_en", ""),
            "status": e.get("status", "confirmed"),
            "confidence": e.get("confidence"),
            "strength": e.get("strength"),
        } for e in used],
    }


# ---------------------------------------------------------------------------
# Learning path
# ---------------------------------------------------------------------------

_STAGE_ORDER = ["小学", "初中", "高中", "本科"]
_STAGE_ALIASES = {
    "小学": "小学", "primary": "小学", "elementary": "小学",
    "初中": "初中", "middle": "初中", "middle school": "初中", "junior": "初中",
    "高中": "高中", "high": "高中", "high school": "高中", "senior": "高中",
    "本科": "本科", "undergraduate": "本科", "college": "本科", "university": "本科",
}


@lru_cache(maxsize=None)
def _curriculum():
    rows = _load("curriculum.json")["cells"]
    by_id = {r["id"]: r for r in rows}
    order = {r["id"]: i for i, r in enumerate(rows)}
    stage_index = {name: i for i, name in enumerate(_STAGE_ORDER)}
    return by_id, order, stage_index


def _direct_home(node_id: str) -> tuple[list[str], str | None]:
    """Course cells directly bound to a node (no prerequisite closure)."""
    _, by_id, edges, placements = _index()
    node = by_id[node_id]
    if node["type"] == "cell":
        return [node_id], "cell"
    if node["type"] == "definition":
        homes: list[str] = []
        for edge in edges:
            if edge.get("status") == "confirmed" and edge["type"] == "part_of" \
                    and edge["from"] == node_id and by_id[edge["to"]]["type"] == "cell":
                if edge["to"] not in homes:
                    homes.append(edge["to"])
        homes.sort(key=lambda cid: _curriculum()[1].get(cid, 10 ** 6))
        return homes, ("confirmed:part_of" if homes else None)
    if node["type"] == "result":
        place = placements.get(node_id)
        if not place:
            return [], None
        target = place["target"]
        if by_id[target]["type"] == "cell":
            return [target], "placement_reference"
        if by_id[target]["type"] == "definition":
            homes, via = _direct_home(target)
            return homes, (("placement_reference>definition>" + via) if homes else None)
    return [], None


def _requires_ancestors(node_id: str) -> list[str]:
    """All confirmed ``requires`` ancestors of a node (BFS order)."""
    graph: dict[str, list[str]] = {}
    for edge in _edge_pairs():
        if edge.get("status") == "confirmed" and edge["type"] == "requires":
            graph.setdefault(edge["from"], []).append(edge["to"])
    out: list[str] = []
    seen: set[str] = set()
    queue = deque([node_id])
    while queue:
        cur = queue.popleft()
        for pre in sorted(graph.get(cur, ())):
            if pre in seen:
                continue
            seen.add(pre)
            out.append(pre)
            queue.append(pre)
    return out


def _goal_cells(node_id: str) -> tuple[list[str], str | None, list[str]]:
    """Course cells a goal is bound to, plus how it was resolved.

    A course cell maps to itself, a definition maps through its confirmed
    ``part_of`` home, and a result maps through its placement target.  A
    definition without a direct home falls back to every confirmed ``requires``
    ancestor that does have a direct home; nothing is guessed.
    Returns ``(cells, via, definition_chain)``.
    """
    _, by_id, _, placements = _index()
    node = by_id[node_id]
    if node["type"] == "cell":
        return [node_id], "cell", []
    start = node_id
    prefix = ""
    if node["type"] == "result":
        place = placements.get(node_id)
        if not place:
            return [], None, []
        start = place["target"]
        if by_id[start]["type"] == "cell":
            return [start], "placement_reference", []
        prefix = "placement_reference>"
    direct, dvia = _direct_home(start)
    if direct:
        return direct, prefix + (dvia or ""), []
    chain: list[str] = []
    homes: list[str] = []
    for anc in _requires_ancestors(start):
        if by_id[anc]["type"] == "definition":
            chain.append(anc)
            h, _ = _direct_home(anc)
            for cid in h:
                if cid not in homes:
                    homes.append(cid)
    if homes:
        order = _curriculum()[1]
        homes.sort(key=lambda cid: order.get(cid, 10 ** 6))
        return homes, prefix + "requires_closure", chain
    return [], None, chain


def _home_cells(node_id: str) -> tuple[list[str], str | None]:
    """Backward-compatible wrapper returning ``(cells, via)``."""
    cells, via, _ = _goal_cells(node_id)
    return cells, via


def _known_cells(known: Any, warnings: list[str]) -> set[str]:
    _, by_id, _, _ = _index()
    by_cur = _curriculum()[0]
    stage_index = _curriculum()[2]
    if known is None:
        return set()
    if isinstance(known, str):
        low = known.strip().lower()
        if low in ("", "none", "无", "零"):
            return set()
        if low in ("all", "全部", "本科", "undergraduate", "college", "university"):
            return {cid for cid in by_cur}
        stage = _STAGE_ALIASES.get(known.strip()) or _STAGE_ALIASES.get(low)
        if stage is None:
            # A single cell / node name may also be passed directly.
            if _resolve_node_id(known):
                known = [known]
            else:
                raise ValueError(f"unknown known stage or node: {known!r}")
        else:
            limit = stage_index[stage]
            return {cid for cid, row in by_cur.items()
                    if stage_index.get(row["stage"], 99) <= limit}
    if isinstance(known, (str, bytes)) or not isinstance(known, Iterable):
        raise TypeError("known must be None, a stage name, or an iterable of node references")
    out: set[str] = set()
    for ref in known:
        nid = _resolve_node_id(str(ref))
        if nid is None:
            warnings.append(f"ignored unknown known-node: {ref!r}")
            continue
        node = by_id[nid]
        if node["type"] == "cell":
            out.add(nid)
        else:
            homes, _ = _home_cells(nid)
            if homes:
                out.update(homes)
            else:
                warnings.append(f"known node {ref!r} has no course cell; ignored")
    return out


def _definition_requires_map() -> dict[str, list[str]]:
    """Definition -> definition ``requires`` edges (confirmed only)."""
    _, by_id, _, _ = _index()
    graph: dict[str, list[str]] = {}
    for edge in _edge_pairs():
        if edge.get("status") != "confirmed" or edge["type"] != "requires":
            continue
        if by_id[edge["from"]]["type"] == "definition" and by_id[edge["to"]]["type"] == "definition":
            graph.setdefault(edge["from"], []).append(edge["to"])
    for key in graph:
        graph[key] = sorted(set(graph[key]))
    return graph


def _concept_order(targets: list[str]) -> list[str]:
    """Definition concepts relevant to goals, prerequisites before dependents."""
    _, by_id, edges, placements = _index()
    def_graph = _definition_requires_map()
    seeds: list[str] = []
    for tid in targets:
        node = by_id[tid]
        if node["type"] == "definition":
            seeds.append(tid)
        elif node["type"] == "result":
            place = placements.get(tid)
            if place and by_id[place["target"]]["type"] == "definition":
                seeds.append(place["target"])
            elif place and by_id[place["target"]]["type"] == "cell":
                for e in edges:
                    if e.get("status") == "confirmed" and e["type"] == "part_of" and e["to"] == place["target"] and by_id[e["from"]]["type"] == "definition":
                        seeds.append(e["from"])
        else:
            for e in edges:
                if e.get("status") == "confirmed" and e["type"] == "part_of" and e["to"] == tid and by_id[e["from"]]["type"] == "definition":
                    seeds.append(e["from"])
    ordered: list[str] = []
    state: dict[str, int] = {}

    def visit(nid: str) -> None:
        if state.get(nid) == 2:
            return
        if state.get(nid) == 1:
            return
        state[nid] = 1
        for pre in def_graph.get(nid, ()):
            visit(pre)
        state[nid] = 2
        if nid not in ordered:
            ordered.append(nid)

    for seed in seeds:
        visit(seed)
    return ordered


def _concept_steps(concepts: Sequence[str],
                   concept_homes: Mapping[str, Sequence[str]],
                   required_cells: set[str],
                   known_cells: set[str] | None = None) -> list[dict[str, Any]]:
    """v1.32: definition-layer steps not already covered by the cell path.

    A concept is covered when one of its direct course-cell homes is required
    by the cell path, when a required cell directly requires the concept as a
    definition (the concept is studied inside that cell), or when a concept
    in that position presupposes it (definition-level ``requires`` closure).
    Concepts whose home cell is already known (mastered / prior stage) count
    as covered together with everything they presuppose.  The remaining
    concepts become steps in prerequisite order (``_concept_order``).
    """
    _, by_id, _, _ = _index()
    studied_cells = set(required_cells) | set(known_cells or ())
    cell_req_pairs = set()
    for edge in _edge_pairs():
        if edge.get("status") == "confirmed" and edge["type"] == "requires" \
                and edge["to"] in studied_cells:
            cell_req_pairs.add((edge["from"], edge["to"]))
    covered: set[str] = set()
    for cid in concepts:
        homes = concept_homes.get(cid, ())
        if any(h in studied_cells for h in homes) or any(src == cid for src, _ in cell_req_pairs):
            covered.add(cid)
    def_graph = _definition_requires_map()
    stack = list(covered)
    while stack:
        cur = stack.pop()
        for pre in def_graph.get(cur, ()):
            if pre not in covered:
                covered.add(pre)
                stack.append(pre)
    out: list[dict[str, Any]] = []
    for cid in concepts:
        homes = concept_homes.get(cid, ())
        if cid in covered:
            continue
        node = by_id[cid]
        out.append({
            "id": cid, "name": node["name_zh"], "name_zh": node["name_zh"],
            "name_en": node.get("name_en"), "kind": "concept",
            "home_cells": list(homes),
        })
    return out


def _merge_plan(steps: Sequence[Mapping[str, Any]],
                concept_steps: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Course-cell steps in order, then uncovered definition concepts."""
    plan = [dict(s, kind="cell") for s in steps]
    plan.extend(dict(cs) for cs in concept_steps)
    return plan


def learning_path(target: Any, known: Any = None,
                  include_soft: bool = False,
                  prune_known: bool = True) -> dict[str, Any]:
    """Ordered course cells that lead from what is known to one or more goals.

    ``target`` may be a single node reference or an iterable of references
    (node ID, legacy key, Chinese or English name; v1.32 personal goal set).
    A course cell maps to itself, a definition maps through confirmed
    ``part_of``, and a result maps through its placement target.  When a
    definition has no direct course-cell home, every confirmed ``requires``
    ancestor that has a direct home contributes its cell(s) (``requires_closure``);
    if none exists the result has ``ok=False`` and a warning, never a guessed path.

    ``known`` may be ``None``, a stage name (``"小学"`` / ``"初中"`` /
    ``"高中"`` / ``"本科"``, English equivalents accepted), or an iterable of
    node references (cell IDs, names).  Stage names mean "everything up to and
    including this stage".

    v1.32 personalisation rules:

    * A known cell subsumes its own required prerequisites.  With
      ``prune_known=True`` (default) the required ancestors of a known cell
      are dropped from the path as well; ``prune_known=False`` keeps them so
      the learner can review gaps.
    * A definition layer follows the course cells: every goal-related
      definition that is not already covered by a course cell in the path
      (or directly required by one) becomes a ``concept_steps`` entry, and
      ``plan`` merges course cells and uncovered concept steps in order.  A
      definition goal therefore always appears in ``plan`` as its last step.
    * ``status`` reports goal coverage: ``"complete"`` (every goal resolved
      and present in the plan), ``"partial"`` (some goals omitted, listed in
      ``omitted_goals``) or ``"no_home"`` (nothing resolved, ``ok=False``).

    Only confirmed ``requires`` edges drive the cell order unless
    ``include_soft=True``; ``recommended_before`` edges are the suggested layer
    and are reported in ``suggested`` when not requested.  The order is a valid
    topological order (prerequisites first), ties broken by curriculum order.

    Returned fields (v1.32): ``targets`` (per-goal resolution), ``goals``
    (id/name), ``concepts`` (definition-level goals and prerequisites,
    prerequisites first), per-step ``concepts`` and ``goals`` tags.
    """
    warnings: list[str] = []
    if isinstance(target, str):
        refs = [target]
    elif isinstance(target, (list, tuple, set, frozenset)):
        refs = list(target)
    else:
        raise TypeError("target must be a node reference or an iterable of references")
    if not refs:
        raise KeyError("unknown target: empty goal set")
    resolved: list[str] = []
    for ref in refs:
        rid = _resolve_node_id(str(ref))
        if rid is None:
            raise KeyError(f"unknown target: {ref!r}")
        if rid not in resolved:
            resolved.append(rid)

    _, by_id, _, _ = _index()
    cur_by_id, cur_order, stage_index = _curriculum()

    target_info: list[dict[str, Any]] = []
    for tid in resolved:
        node = by_id[tid]
        cells, via, chain = _goal_cells(tid)
        target_info.append({
            "id": tid, "type": node["type"], "name_zh": node["name_zh"],
            "name_en": node.get("name_en"), "home_cells": cells,
            "resolved_via": via, "definition_chain": chain,
        })

    primary = by_id[resolved[0]]
    home_all: list[str] = []
    for info in target_info:
        for cid in info["home_cells"]:
            if cid not in home_all:
                home_all.append(cid)
    home_all.sort(key=lambda cid: cur_order.get(cid, 10 ** 6))

    result: dict[str, Any] = {
        "ok": False, "target": resolved[0], "target_type": primary["type"],
        "target_name": primary["name_zh"], "target_name_en": primary.get("name_en"),
        "targets": target_info, "goals": list(resolved),
        "home_cells": home_all,
        "resolved_via": target_info[0]["resolved_via"] if len(target_info) == 1 else "multi",
        "status": "no_home", "omitted_goals": [],
        "known": [], "steps": [], "skipped": [], "suggested": [], "warnings": warnings,
        "concepts": [], "concept_count": 0,
        "concept_steps": [], "plan": [],
    }
    if not home_all:
        if len(target_info) == 1:
            warnings.append(
                f"{resolved[0]} is a {primary['type']} with no course-cell binding in the data; "
                "no learning path can be derived without guessing")
        else:
            warnings.append(
                "none of the goals has a course-cell binding in the data; "
                "no learning path can be derived without guessing")
        result["known"] = sorted(_known_cells(known, warnings),
                                 key=lambda cid: cur_order.get(cid, 10 ** 6))
        result["omitted_goals"] = list(resolved)
        result["concepts"] = _concept_order(resolved)
        result["concept_count"] = len(result["concepts"])
        return result

    # Warnings for goals resolved indirectly or failed
    for info in target_info:
        if not info["home_cells"]:
            warnings.append(f"goal {info['id']} ({info['name_zh']}) has no course-cell home; omitted")
        elif info["resolved_via"] and "requires_closure" in info["resolved_via"]:
            warnings.append(
                f"goal {info['id']} resolved through prerequisite definitions (requires_closure): "
                + ", ".join(info["home_cells"]))
        elif info["resolved_via"] == "requires_closure":
            warnings.append(
                f"goal {info['id']} resolved through prerequisite definitions (requires_closure): "
                + ", ".join(info["home_cells"]))
    if len(target_info) == 1 and primary["type"] != "cell":
        warnings.append(
            f"target {resolved[0]} is a {primary['type']}; the path is computed to its course cell(s) "
            + ", ".join(target_info[0]["home_cells"]))

    known_set = _known_cells(known, warnings)
    # required / suggested prerequisite maps (cell -> prerequisite cells)
    req: dict[str, set[str]] = {}
    soft: dict[str, set[str]] = {}
    for edge in _edge_pairs():
        if edge["type"] not in ("requires", "recommended_before"):
            continue
        target_is_cell = edge["from"] in cur_by_id and edge["to"] in cur_by_id
        if not target_is_cell:
            continue
        if edge["type"] == "requires":
            req.setdefault(edge["from"], set()).add(edge["to"])
        else:
            soft.setdefault(edge["from"], set()).add(edge["to"])

    def ancestors(start: str, graph: Mapping[str, set[str]]) -> set[str]:
        out: set[str] = set()
        stack = list(graph.get(start, ()))
        while stack:
            cur = stack.pop()
            if cur in out:
                continue
            out.add(cur)
            stack.extend(graph.get(cur, ()))
        return out

    required: set[str] = set(home_all)
    for h in home_all:
        required |= ancestors(h, req)
    frontier_soft = set(required)
    if include_soft:
        while frontier_soft:
            extra: set[str] = set()
            for cur in frontier_soft:
                extra |= ancestors(cur, soft)
            new = extra - required
            required |= new
            frontier_soft = new
    suggested: set[str] = set()
    for cur in required:
        suggested |= ancestors(cur, soft)
    suggested -= required

    # per-goal required cell sets, for tagging which goals a step serves
    goal_cells_map: dict[str, set[str]] = {}
    for info in target_info:
        if not info["home_cells"]:
            continue
        gset: set[str] = set(info["home_cells"])
        for h in info["home_cells"]:
            gset |= ancestors(h, req)
        goal_cells_map[info["id"]] = gset

    missing = required - known_set
    subsumed: set[str] = set()
    if prune_known:
        # v1.32: a known cell subsumes its own required prerequisites
        for k in known_set:
            subsumed |= ancestors(k, req)
        subsumed &= required
        subsumed -= known_set
        missing = required - known_set - subsumed
    skipped = sorted(required - missing, key=lambda cid: cur_order.get(cid, 10 ** 6))
    result["known"] = sorted(known_set, key=lambda cid: cur_order.get(cid, 10 ** 6))
    result["skipped"] = skipped
    result["pruned"] = sorted(subsumed, key=lambda cid: cur_order.get(cid, 10 ** 6))
    result["suggested"] = sorted(suggested, key=lambda cid: cur_order.get(cid, 10 ** 6))
    result["omitted_goals"] = [info["id"] for info in target_info if not info["home_cells"]]
    result["status"] = "partial" if result["omitted_goals"] else "complete"

    # v1.37: only goals that actually resolved to course cells contribute
    # concepts; an omitted (no-home) goal must not leak its definition chain
    # into concept_steps / plan while being reported as ignored.
    active_goals = [info["id"] for info in target_info if info["home_cells"]]
    concepts = _concept_order(active_goals)
    result["concepts"] = concepts
    result["concept_count"] = len(concepts)
    concept_homes: dict[str, list[str]] = {}
    for cid in concepts:
        cells, _ = _direct_home(cid)
        concept_homes[cid] = cells

    concept_steps = _concept_steps(concepts, concept_homes, required, known_set)
    result["concept_steps"] = concept_steps

    if not missing:
        result["ok"] = True
        result["warnings"] = warnings
        result["steps"] = []
        result["plan"] = [dict(cs, kind="concept") for cs in concept_steps]
        return result

    # Kahn topological sort on the induced subgraph of missing cells.
    indeg = {cid: 0 for cid in missing}
    children: dict[str, list[str]] = {cid: [] for cid in missing}
    edges_out: list[list[str]] = []
    for cid in missing:
        for pre in sorted(req.get(cid, ())):
            if pre in missing:
                indeg[cid] += 1
                children[pre].append(cid)
                edges_out.append([pre, cid])

    def sort_key(cid: str):
        row = cur_by_id.get(cid, {})
        return (stage_index.get(row.get("stage"), 99), cur_order.get(cid, 10 ** 6), cid)

    ready = sorted([cid for cid, deg in indeg.items() if deg == 0], key=sort_key)
    order: list[str] = []
    depth: dict[str, int] = {cid: 0 for cid in missing}
    while ready:
        cur = ready.pop(0)
        order.append(cur)
        for child in children[cur]:
            depth[child] = max(depth.get(child, 0), depth[cur] + 1)
            indeg[child] -= 1
            if indeg[child] == 0:
                ready.append(child)
                ready.sort(key=sort_key)
    if len(order) != len(missing):
        leftovers = sorted(missing - set(order), key=sort_key)
        warnings.append("a prerequisite cycle was detected; affected cells were appended: "
                        + ", ".join(leftovers))
        order.extend(leftovers)
        if include_soft:
            warnings.append("the cycle was probably introduced by include_soft=True")

    steps = []
    home_set = set(home_all)
    for cid in order:
        row = cur_by_id.get(cid, {})
        steps.append({
            "id": cid, "name": by_id[cid]["name_zh"], "name_zh": by_id[cid]["name_zh"],
            "name_en": by_id[cid].get("name_en"),
            "stage": row.get("stage"), "stage_en": row.get("stage_en"),
            "strand": row.get("strand"), "strand_en": row.get("strand_en"),
            "depth": depth.get(cid, 0),
            "status": "target" if cid in home_set else "learn",
            "kind": "cell",
            "goals": sorted(gid for gid, gset in goal_cells_map.items() if cid in gset),
            "concepts": [d for d in concepts if cid in concept_homes.get(d, ())
                         or any(e.get("status") == "confirmed" and e.get("type") == "requires"
                                and e.get("from") == d and e.get("to") == cid for e in _edge_pairs())],
        })
    result.update({"ok": True, "steps": steps, "edges": edges_out,
                   "missing_count": len(missing), "warnings": warnings})
    result["plan"] = _merge_plan(steps, concept_steps)
    return result



def concepts_for(target: Any) -> list[dict[str, Any]]:
    """Definition concepts relevant to one or more goals (v1.32)."""
    refs = [target] if isinstance(target, str) else list(target)
    ids = []
    for ref in refs:
        rid = _resolve_node_id(str(ref))
        if rid is None:
            raise KeyError(f"unknown target: {ref!r}")
        ids.append(rid)
    _, by_id, _, _ = _index()
    req = _definition_requires_map()
    out = []
    for cid in _concept_order(ids):
        homes, _ = _direct_home(cid)
        out.append({
            "id": cid, "name_zh": by_id[cid]["name_zh"], "name_en": by_id[cid].get("name_en"),
            "home_cells": homes, "requires": req.get(cid, []),
        })
    return out


# ---------------------------------------------------------------------------
# Export helpers
# ---------------------------------------------------------------------------

def frame(kind: str = "cells"):
    """Return a DataFrame (requires pandas)."""
    import pandas as pd

    if kind == "cells":
        return pd.DataFrame(cells())
    if kind == "defs":
        return pd.DataFrame([
            {"id": value.get("id"), "name": key, "object": value.get("k"),
             "definition": value.get("d"), "key_result": value.get("t"),
             "sources": value.get("s", []), "idea": value.get("e"),
             "why": value.get("w"), "limits": value.get("l"),
             "status": value.get("st"), "as_of": value.get("as")}
            for key, value in defs().items()
        ])
    if kind == "tables":
        return pd.DataFrame(tables())
    if kind == "results":
        return pd.DataFrame(results())
    if kind == "nodes":
        return pd.DataFrame(nodes())
    if kind == "relations":
        return pd.DataFrame(relations())
    if kind == "candidates":
        return pd.DataFrame([{k: v for k, v in c.items() if k != "evidence"} | {
            "quote": c.get("evidence", {}).get("quote", "")} for c in candidates()])
    raise ValueError("kind must be cells / defs / tables / results / nodes / relations / candidates")


def _graphml() -> str:
    root = ET.Element(f"{_XMLNS}graphml")
    for spec in [
        {"id": "name_zh", "for": "node", "attr.name": "name_zh", "attr.type": "string"},
        {"id": "entity_type", "for": "node", "attr.name": "type", "attr.type": "string"},
        {"id": "rel_type", "for": "edge", "attr.name": "type", "attr.type": "string"},
        {"id": "label_zh", "for": "edge", "attr.name": "label_zh", "attr.type": "string"},
    ]:
        ET.SubElement(root, f"{_XMLNS}key", spec)
    graph = ET.SubElement(root, f"{_XMLNS}graph", edgedefault="directed")
    for node in nodes():
        item = ET.SubElement(graph, f"{_XMLNS}node", id=node["id"])
        ET.SubElement(item, f"{_XMLNS}data", key="name_zh").text = node["name_zh"]
        ET.SubElement(item, f"{_XMLNS}data", key="entity_type").text = node["type"]
    for rel in relations():
        edge = ET.SubElement(graph, f"{_XMLNS}edge", id=rel["id"],
                             source=rel["from"], target=rel["to"])
        ET.SubElement(edge, f"{_XMLNS}data", key="rel_type").text = rel["type"]
        ET.SubElement(edge, f"{_XMLNS}data", key="label_zh").text = rel.get("label_zh", "")
    return ET.tostring(root, encoding="unicode")


def export(fmt: str = "json", target: str | None = None) -> str:
    """Serialise nodes and relations. Formats: json, csv, graphml.

    When ``target`` is omitted the serialised string is returned. For ``csv``,
    the string contains two RFC 4180 sections separated by a blank line:
    nodes then relations; pass a directory target to receive separate files.
    """
    if fmt == "json":
        data = json.dumps({
            "nodes": nodes(), "relations": relations(),
            "candidates": candidates(),
            "counts": {"nodes": len(nodes()), "relations": len(relations()),
                       "candidates": len(candidates())},
        }, ensure_ascii=False, indent=2) + "\n"
    elif fmt == "graphml":
        data = _graphml()
    elif fmt == "csv":
        out = io.StringIO()
        out.write("[nodes]\n")
        writer = csv.DictWriter(out, fieldnames=["id", "type", "name_zh", "name_en", "aliases", "source_key"])
        writer.writeheader()
        for node in nodes():
            writer.writerow({**{k: node.get(k) or "" for k in writer.fieldnames},
                             "aliases": "|".join(node.get("aliases", []))})
        out.write("\n[relations]\n")
        fields = ["id", "from", "to", "type", "strength", "label_zh", "label_en", "provenance"]
        rel_writer = csv.DictWriter(out, fieldnames=fields)
        rel_writer.writeheader()
        for rel in relations():
            rel_writer.writerow({k: rel.get(k, "") for k in fields})
        data = out.getvalue()
    else:
        raise ValueError("format must be json / csv / graphml")

    if target is None:
        return data
    path = Path(target)
    if fmt == "csv":
        path.mkdir(parents=True, exist_ok=True)
        for name, text in _csv_bundle().items():
            (path / name).write_text(text, encoding="utf-8-sig", newline="")
        return str(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data, encoding="utf-8", newline="")
    return str(path)


def _csv_bundle() -> dict[str, str]:
    node_out = io.StringIO()
    nw = csv.DictWriter(node_out, fieldnames=["id", "type", "name_zh", "name_en", "aliases", "source_key"])
    nw.writeheader()
    for node in nodes():
        nw.writerow({**{k: node.get(k) or "" for k in nw.fieldnames},
                     "aliases": "|".join(node.get("aliases", []))})
    rel_out = io.StringIO()
    rw = csv.DictWriter(rel_out, fieldnames=["id", "from", "to", "type", "strength", "label_zh", "label_en", "provenance"])
    rw.writeheader()
    for rel in relations():
        rw.writerow({k: rel.get(k, "") for k in rw.fieldnames})
    return {"nodes.csv": node_out.getvalue(), "relations.csv": rel_out.getvalue()}


def __getattr__(name: str):
    """Lazy alias so ``mathmap.tools`` works after a plain ``import mathmap``."""
    if name == "tools":
        import importlib
        module = importlib.import_module(".tools", __name__)
        globals()["tools"] = module
        return module
    raise AttributeError(name)
