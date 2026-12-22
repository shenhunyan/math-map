"""Build the normalized, read-only knowledge data layer from existing sources.

Run from the repository root:

    python build_dataset.py

This does not invent mathematical assertions. Existing cells, definitions,
results, tables and their references are the only input. The generated
``nodes.json`` and ``relations.json`` expose a unified identifier convention
while every legacy field remains valid for the website and old Python callers.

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
from collections import Counter
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
PKG = HERE / "mathmap" / "data"
EXPORT = DATA / "export"
VERSION = "1.23"
XMLNS = "{http://graphml.graphdrawing.org/xmlns}"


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


def main() -> None:
    cells_raw = read(DATA / "cells.json")
    defs_raw = read(DATA / "defs.json")
    results_raw = read(DATA / "results.json")
    tables_raw = read(PKG / "tables.json")
    cells = cells_raw["cells"]
    defs = defs_raw["defs"]
    groups = results_raw["groups"]
    rows = [row for group in groups for row in group["rows"]]
    en_cells = cell_names_en(HERE / "i18n.js")
    en_defs = read_js_object(HERE / "defs_en.js", "window.MM_DEFS =")

    cell_ids = {row["id"] for row in cells}
    for row in cells:
        if row["id"] not in en_cells:
            raise ValueError(f"missing English cell name: {row['id']}")
        for old in row["pre"] + row["soft"]:
            if old not in cell_ids:
                raise ValueError(f"unknown cell reference {row['id']} -> {old}")
    if len({row["n"] for row in rows}) != len(rows):
        raise ValueError("duplicate result name; refusing ambiguous result identities")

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
    for row in cells:
        nodes.append({
            "id": row["id"], "type": "cell", "name_zh": row["name"],
            "name_en": en_cells[row["id"]], "aliases": [],
            "source": "data/cells.json", "source_key": row["id"],
        })
    for key, value in defs.items():
        nodes.append({
            "id": value["id"], "type": "definition", "name_zh": key,
            "name_en": en_defs.get(key, {}).get("t") or None, "aliases": [],
            "source": "data/defs.json", "source_key": key,
        })
    for row in rows:
        nodes.append({
            "id": row["id"], "type": "result", "name_zh": row["n"],
            "name_en": row.get("ne") or None, "aliases": [],
            "source": "data/results.json", "source_key": row["n"],
        })

    node_ids = {node["id"] for node in nodes}
    if len(node_ids) != len(nodes):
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
                "cells.json:pre", strength="required")
        for target in cell["soft"]:
            add(cell["id"], target, "requires", "建议先修", "suggested prerequisite",
                "cells.json:soft", strength="soft")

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
            # v1.22 jumpTo() searches .cell titles and stops on an exact title
            # match, so the course cell is the observable website target.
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
                "issue": "go names a definition, but the v1.22 jumpTo() searches only course-cell titles",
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

    nodes_doc = {
        "_meta": {
            "version": VERSION, "count": len(nodes),
            "id_scheme": "course cells keep their short stage ID; definitions are def_NNN; results are res_NNN; see data/ids.json",
            "license": "CC BY 4.0",
        },
        "nodes": nodes,
    }
    relations_doc = {
        "_meta": {
            "version": VERSION, "count": len(unique), "license": "CC BY 4.0",
            "note": "Extracted only from existing source fields; no new mathematical claims. See data_audit.json.",
        },
        "relations": unique,
    }

    cells_raw["_meta"] = {**cells_raw.get("_meta", {}), "version": VERSION, "count": len(cells),
                          "identity": "id is the permanent course-cell ID; pre/soft reference it"}
    defs_raw["_meta"] = {**defs_raw.get("_meta", {}), "version": VERSION, "count": len(defs),
                         "identity": "dictionary key is the legacy route; id is the permanent node ID (see ids.json)"}
    results_raw["_meta"] = {**results_raw.get("_meta", {}), "version": VERSION, "count": len(rows),
                            "identity": "n is the legacy route; id is the permanent node ID (see ids.json)"}

    write(DATA / "nodes.json", nodes_doc)
    write(DATA / "relations.json", relations_doc)
    write(DATA / "cells.json", cells_raw, 2)
    write(DATA / "defs.json", defs_raw, 1)
    write(DATA / "results.json", results_raw, 2)
    for name in ["cells.json", "defs.json", "results.json", "nodes.json", "relations.json", "ids.json"]:
        write(PKG / name, read(DATA / name), 1 if name == "defs.json" else 2)
    for schema in (DATA / "schema").glob("*.json"):
        raw = schema.read_text(encoding="utf-8").replace("\r\n", "\n")
        pkg_schema = PKG / "schema" / schema.name
        pkg_schema.parent.mkdir(parents=True, exist_ok=True)
        with pkg_schema.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(raw if raw.endswith("\n") else raw + "\n")

    EXPORT.mkdir(parents=True, exist_ok=True)
    with (EXPORT / "nodes.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        fields = ["id", "type", "name_zh", "name_en", "aliases", "source", "source_key"]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for node in nodes:
            writer.writerow({**{k: node.get(k) or "" for k in fields}, "aliases": "|".join(node["aliases"])})
    with (EXPORT / "relations.csv").open("w", encoding="utf-8-sig", newline="") as fh:
        fields = ["id", "from", "to", "type", "strength", "label_zh", "label_en",
                  "relation_kind_zh", "relation_kind_en", "provenance", "resolution", "review_status"]
        writer = csv.DictWriter(fh, fieldnames=fields)
        writer.writeheader()
        for rel in unique:
            writer.writerow({k: rel.get(k, "") for k in fields})

    graphml = ET.Element(f"{XMLNS}graphml")
    for spec in [
        {"id": "name_zh", "for": "node", "attr.name": "name_zh", "attr.type": "string"},
        {"id": "node_type", "for": "node", "attr.name": "type", "attr.type": "string"},
        {"id": "edge_type", "for": "edge", "attr.name": "type", "attr.type": "string"},
        {"id": "label_zh", "for": "edge", "attr.name": "label_zh", "attr.type": "string"},
        {"id": "provenance", "for": "edge", "attr.name": "provenance", "attr.type": "string"},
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
        "nodes": len(nodes), "relations": len(unique),
    }
    audit = {
        "version": VERSION,
        "as_of": "2026-12-22",
        "baseline": baseline,
        "relations_by_type": dict(counts),
        "placement_resolution": dict(Counter(rel.get("resolution") for rel in unique
                                             if rel["type"] == "placement_reference")),
        "ambiguous_placement": ambiguous,
        "placement_definition_targets": placement_notes,
        "unresolved_relation_targets": unresolved,
        "name_overlap_definitions_results": sorted(set(defs) & result_names),
    }
    write(DATA / "data_audit.json", audit)
    write(PKG / "data_audit.json", audit)

    # A self-contained, deterministic data bundle for people who do not use git.
    bundle = EXPORT / "math-map-data.zip"
    files = {
        "README.md": (EXPORT / "README.md").read_bytes(),
        "nodes.json": (DATA / "nodes.json").read_bytes(),
        "relations.json": (DATA / "relations.json").read_bytes(),
        "ids.json": (DATA / "ids.json").read_bytes(),
        "nodes.csv": (EXPORT / "nodes.csv").read_bytes(),
        "relations.csv": (EXPORT / "relations.csv").read_bytes(),
        "relations.graphml": (EXPORT / "relations.graphml").read_bytes(),
        **{f"schema/{p.name}": p.read_bytes() for p in sorted((DATA / "schema").glob("*.json"))},
    }
    manifest = {
        "version": VERSION, "counts": {"nodes": len(nodes), "relations": len(unique)},
        "files": {name: hashlib.sha256(data).hexdigest() for name, data in sorted(files.items())},
    }
    files["manifest.json"] = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    with zipfile.ZipFile(bundle, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 22, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, data)
    (EXPORT / f"math-map-data-v{VERSION}.zip").write_bytes(bundle.read_bytes())

    print(json.dumps(audit, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
