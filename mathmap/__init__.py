"""Math Map — a data-only entry point to the interactive atlas of mathematics.

The package exposes the same JSON data as the website without starting a
browser. Data is licensed CC BY 4.0; see LICENSE-CONTENT and LICENSES.md.

    cells()            24 course cells (id / stage / name / pre / soft / items / note)
    defs()             202 definitions keyed by their legacy display key
    tables()           16 table definitions
    results()          38 placed results (table 16)
    nodes()            264 unified identity records
    relations()        117 directed relations extracted from the source data
    export(format)     write a self-contained JSON, CSV or GraphML dataset

Legacy functions keep their historical return shapes. Use ``get()``,
``search()``, ``prerequisites()`` and ``successors()`` for ID-aware queries.
"""
from __future__ import annotations

import csv
import io
import json
import xml.etree.ElementTree as ET
from collections import deque
from pathlib import Path
from typing import Any, Iterable

__version__ = "1.23"
__all__ = [
    "cells", "defs", "tables", "results", "frame", "cell", "definition", "result",
    "nodes", "relations", "get", "search", "prerequisites", "successors", "export",
]

_D = Path(__file__).parent / "data"
_XMLNS = "{http://graphml.graphdrawing.org/xmlns}"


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
    """117 directed edges extracted from the source data (CC BY 4.0)."""
    return _load("relations.json")["relations"]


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


def __norm(text: Any) -> str:
    return "".join(str(text or "").split())


def search(query: str) -> list[dict[str, Any]]:
    """Case-insensitive, whitespace-insensitive search across IDs, names and aliases."""
    needle = __norm(query).casefold()
    if not needle:
        return []
    found: list[dict[str, Any]] = []
    for node in nodes():
        fields = [node.get("id", ""), node.get("name_zh", ""), node.get("name_en", "") or ""]
        fields += node.get("aliases", [])
        texts = [__norm(value).casefold() for value in fields]
        if needle not in " ".join(texts) and not any(needle in value for value in texts):
            continue
        exact = any(value == needle for value in texts)
        prefix = any(value.startswith(needle) for value in texts)
        found.append({
            "id": node["id"], "type": node["type"], "name": node["name_zh"],
            "name_en": node["name_en"], "score": 3 if exact else 2 if prefix else 1,
        })
    found.sort(key=lambda item: (-item["score"], item["name"]))
    return found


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

    Soft prerequisites are not included. The return order is deterministic
    (breadth-first, deduplicated).
    """
    graph = _adjacency("requires", strength="required")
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
    """Direct results whose prerequisite graph requires the given node."""
    return sorted(key for key, values in _adjacency("requires").items() if node_id in values)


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
    raise ValueError("kind must be cells / defs / tables / results / nodes / relations")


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
            "counts": {"nodes": len(nodes()), "relations": len(relations())},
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
