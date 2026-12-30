"""v1.33 read-only tool layer for Math Map.

A single, dependency-free interface shared by the command line (now) and MCP /
HTTP adapters.  Nine read-only tools return one uniform JSON envelope:

    {"ok": bool, "tool": str, "data_version": str, "data": ..., "warnings": [...],
     "error": null | {"code": str, "message": str, "details": ...}}

Stable vocabularies:

* node IDs are the permanent IDs from ``data/ids.json`` (``s_frac``, ``def_215``,
  ``res_001`` ...);
* warning codes: ``ambiguous``, ``no_match``, ``no_home``, ``partial_goals``,
  ``requires_closure``, ``definition_target``, ``cycle``, ``no_connection``,
  ``no_visualization``, ``unknown_known_node``;
* error codes: ``unknown_tool``, ``invalid_argument``, ``not_found``.

Command line::

    python -m mathmap.tools --list
    python -m mathmap.tools search_concepts '{"query": "向量空间", "limit": 3}'
    python -m mathmap.tools get_concept --ref def_215
    python -m mathmap.tools plan_learning_path --target def_216 --known 高中

The command prints the JSON envelope to stdout and exits 0 when ``ok`` is true,
1 when ``ok`` is false and 2 on a command-line usage error.
"""
from __future__ import annotations

import copy
import html
import json
import re
import sys
from collections import Counter, deque
from functools import lru_cache
from typing import Any

import mathmap as mm

__all__ = ["TOOL_NAMES", "list_tools", "call_tool", "main"]

_TYPE_LABEL = {"cell": "课程格", "definition": "定义", "result": "成果"}
_NODE_TYPES = ("cell", "definition", "result")
_STRONG_DIRECTIONS = ("in", "out", "both")
_DATA_DIR = mm._D


# ---------------------------------------------------------------------------
# Envelope and validation helpers
# ---------------------------------------------------------------------------

def _dataset_version() -> str:
    return mm._load("search.json")["_meta"]["version"]


def _envelope(tool: str, data: Any = None, warnings: list[dict] | None = None,
              error: dict | None = None) -> dict:
    return {
        "ok": error is None,
        "tool": tool,
        "data_version": _dataset_version(),
        "data": data,
        "warnings": warnings or [],
        "error": error,
    }


def _error(tool: str, code: str, message: str, details: Any = None) -> dict:
    err: dict[str, Any] = {"code": code, "message": message}
    if details is not None:
        err["details"] = details
    return _envelope(tool, None, None, err)


def _warn(code: str, message: str, **extra: Any) -> dict:
    item: dict[str, Any] = {"code": code, "message": message}
    item.update({k: v for k, v in extra.items() if v not in (None, [], "")})
    return item


def _lang(value: Any, tool: str = "") -> str:
    if value is None:
        return "zh"
    if not isinstance(value, str):
        raise _ToolError("invalid_argument", f"lang 必须是字符串 'zh' 或 'en'，收到 {value!r}")
    low = value.strip().lower()
    if low in ("zh", "zh-cn", "zh-hans", "cn", ""):
        return "zh"
    if low in ("en", "en-us", "en-gb", "english"):
        return "en"
    raise _ToolError("invalid_argument", f"不支持的 lang: {value!r}（只支持 'zh' 或 'en'）")


class _ToolError(Exception):
    def __init__(self, code: str, message: str, details: Any = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details


def _check_args(tool: str, arguments: Any, allowed: tuple[str, ...],
                required: tuple[str, ...]) -> dict:
    if arguments is None:
        arguments = {}
    if not isinstance(arguments, dict):
        raise _ToolError("invalid_argument", "参数必须是一个 JSON 对象（key → value）")
    unknown = sorted(set(arguments) - set(allowed))
    if unknown:
        raise _ToolError("invalid_argument", "未知参数: " + ", ".join(unknown),
                         {"allowed": list(allowed)})
    missing = [name for name in required if name not in arguments or arguments[name] is None]
    if missing:
        raise _ToolError("invalid_argument", "缺少必需参数: " + ", ".join(missing),
                         {"required": list(required)})
    return arguments


def _as_str(value: Any, name: str, allow_empty: bool = False) -> str:
    if not isinstance(value, str):
        raise _ToolError("invalid_argument", f"参数 {name} 必须是字符串")
    text = value.strip()
    if not text and not allow_empty:
        raise _ToolError("invalid_argument", f"参数 {name} 不能为空")
    return text


def _as_ref(value: Any, name: str = "ref") -> str:
    return _as_str(value, name)


def _as_bool(value: Any, name: str) -> bool:
    if not isinstance(value, bool):
        raise _ToolError("invalid_argument", f"参数 {name} 必须是布尔值 true/false")
    return value


def _as_int(value: Any, name: str, minimum: int, maximum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise _ToolError("invalid_argument", f"参数 {name} 必须是整数")
    if not minimum <= value <= maximum:
        raise _ToolError("invalid_argument", f"参数 {name} 必须在 {minimum}–{maximum} 之间，收到 {value}")
    return value


def _as_str_list(value: Any, name: str) -> list[str]:
    if isinstance(value, str):
        return [value]
    if not isinstance(value, list) or not value:
        raise _ToolError("invalid_argument", f"参数 {name} 必须是非空字符串列表")
    out: list[str] = []
    for item in value:
        out.append(_as_str(item, name))
    return out


# ---------------------------------------------------------------------------
# Data access helpers
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _index():
    return mm._index()


def _by_id() -> dict[str, dict]:
    return _index()[1]


def _search_nodes() -> list[dict]:
    return _index()[0]["nodes"]


def _placements() -> dict[str, dict]:
    return _index()[3]


@lru_cache(maxsize=None)
def _defs_by_id() -> dict[str, dict]:
    return {row["id"]: row for row in mm.defs().values()}


@lru_cache(maxsize=None)
def _english() -> dict:
    """Derived English mirror generated by build_dataset.py from i18n / defs_en / layers_en."""
    path = _DATA_DIR / "english.json"
    if not path.exists():
        return {"definitions": {}, "cells": {}}
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


@lru_cache(maxsize=None)
def _defs_en() -> dict[str, dict]:
    return _english().get("definitions", {})


@lru_cache(maxsize=None)
def _cells_by_id() -> dict[str, dict]:
    return {row["id"]: row for row in mm.cells()}


@lru_cache(maxsize=None)
def _knowledge() -> dict:
    return mm._load("knowledge.json")


@lru_cache(maxsize=None)
def _kp_by_id() -> dict[str, dict]:
    return {row["id"]: row for row in _knowledge()["points"]}


@lru_cache(maxsize=None)
def _results_by_id() -> dict[str, dict]:
    return {row["id"]: row for row in mm.results()}


def _display_name(node: dict, lang: str) -> str:
    if lang == "en" and node.get("name_en"):
        return node["name_en"]
    return node.get("name_zh") or node.get("name_en") or node.get("id", "")


def _brief(node_id: str, lang: str) -> dict:
    node = _by_id()[node_id]
    return {
        "id": node_id,
        "type": node["type"],
        "name": _display_name(node, lang),
        "name_zh": node.get("name_zh"),
        "name_en": node.get("name_en"),
    }


def _resolve(ref: str, node_type: str | None = None) -> dict:
    """Resolve a reference the same way the page does (ID → key → zh → en → alias).

    Returns ``{"id": primary or None, "alternatives": [ids], "ambiguous": bool}``.
    The primary node comes from the first matching stage (so the page and this
    layer agree on what a bare reference opens).  ``alternatives`` lists **every
    other node** that also exactly matches any stage — a name can match a
    definition by its legacy key and a course cell by its Chinese name at the
    same time (勾股定理: cell j_pyth + definition def_067 + result res_001), and
    hiding the cell from the warning would understate the collision (fixed v1.37).
    """
    if node_type is not None and node_type not in _NODE_TYPES:
        raise _ToolError("invalid_argument",
                         f"type 必须是 cell / definition / result 之一，收到 {node_type!r}")
    if not ref:
        return {"id": None, "alternatives": [], "ambiguous": False}
    pool = [n for n in _search_nodes() if node_type is None or n["type"] == node_type]
    folded = mm._fold(ref)

    def matches(pred) -> list[str]:
        out: list[str] = []
        for n in pool:
            if n["id"] not in out and pred(n):
                out.append(n["id"])
        return out

    stages = [
        [n["id"] for n in pool if n["id"] == ref],
        matches(lambda n: n.get("source_key") == ref),
        matches(lambda n: n.get("name_zh") == ref),
        matches(lambda n: bool(folded) and bool(n.get("name_en")) and mm._fold(n["name_en"]) == folded),
        matches(lambda n: bool(folded) and any(mm._fold(a) == folded for a in (n.get("aliases") or []))),
    ]
    primary = next((ids[0] for ids in stages if ids), None)
    if primary is None:
        return {"id": None, "alternatives": [], "ambiguous": False}
    everything: list[str] = []
    for ids in stages:
        for nid in ids:
            if nid not in everything:
                everything.append(nid)
    # keep node order (course cells → definitions → results), as in search.json
    order = {n["id"]: i for i, n in enumerate(_search_nodes())}
    alternatives = sorted((x for x in everything if x != primary), key=lambda x: order.get(x, 10 ** 6))
    return {"id": primary, "alternatives": alternatives, "ambiguous": bool(alternatives)}


def _resolve_or_error(ref: str, node_type: str | None, tool: str,
                      warnings: list[dict] | None = None) -> str:
    res = _resolve(ref, node_type)
    if res["id"] is None:
        suggestions = [{"id": h["id"], "type": h["type"], "name": h["name"], "name_en": h["name_en"]}
                       for h in mm.search(ref, 5)]
        raise _ToolError("not_found", f"没有找到概念: {ref!r}", {"ref": ref, "suggestions": suggestions})
    if res["ambiguous"] and warnings is not None:
        alternatives = [b for b in (_brief(a, "zh") for a in res["alternatives"])]
        warnings.append(_warn(
            "ambiguous",
            f"“{ref}” 精确匹配 {1 + len(alternatives)} 个节点（"
            + "、".join([f"{res['id']}({_by_id()[res['id']]['type']})"]
                       + [f"{a['id']}({a['type']})" for a in alternatives])
            + f"）；已选取 {res['id']}，可用 type 参数（cell / definition / result）指定。",
            alternatives=[a["id"] for a in alternatives],
            selected=res["id"],
        ))
    return res["id"]


def _confirmed_edges() -> list[dict]:
    return mm.relations()


def _edge_extra(edge: dict) -> dict:
    out: dict[str, Any] = {}
    for key in ("provenance", "evidence", "rationale", "condition", "strength", "review_status"):
        if edge.get(key) not in (None, "", []):
            out[key] = edge[key]
    return out


def _clean_html(text: str) -> str:
    if not text:
        return ""
    s = re.sub(r"<br\s*/?>", "\n", text)
    s = re.sub(r"</?b>", "", s)
    s = re.sub(r"<[^>]+>", "", s)
    return html.unescape(s).strip()


# ---------------------------------------------------------------------------
# Tool 1: search_concepts
# ---------------------------------------------------------------------------

def search_concepts(arguments: dict) -> dict:
    tool = "search_concepts"
    args = _check_args(tool, arguments, ("query", "limit", "type", "lang"), ("query",))
    query = _as_str(args["query"], "query")
    limit = _as_int(args.get("limit", 10), "limit", 1, 50)
    node_type = args.get("type")
    if node_type is not None and node_type not in _NODE_TYPES:
        raise _ToolError("invalid_argument",
                         f"type 必须是 cell / definition / result 之一，收到 {node_type!r}")
    lang = _lang(args.get("lang"), tool)
    raw = mm.search(query, 200)
    if node_type:
        raw = [h for h in raw if h["type"] == node_type]
    hits = raw[:limit]
    results = []
    for h in hits:
        node = _by_id()[h["id"]]
        results.append({
            "id": h["id"], "type": h["type"],
            "name": _display_name(node, lang),
            "name_zh": node.get("name_zh"), "name_en": node.get("name_en"),
            "score": h["score"], "matched": h["matched"],
        })
    warnings = []
    if not results:
        warnings.append(_warn("no_match", f"“{query}” 没有检索到匹配的概念；可以换用中文名、英文名、永久 ID 或别名。"))
    data = {
        "query": query,
        "type_filter": node_type,
        "results": results,
        "count": len(results),
        "total_matches": len(raw),
    }
    return _envelope(tool, data, warnings)


# ---------------------------------------------------------------------------
# Tool 2: get_concept
# ---------------------------------------------------------------------------

def _localize_pair(zh: Any, en: Any, lang: str, field: str, fallbacks: list[str]) -> Any:
    if lang == "en":
        if isinstance(en, str) and en.strip():
            return en
        if isinstance(en, list) and en:
            return en
        if zh not in (None, "", []):
            fallbacks.append(field)
        return zh
    return zh


def get_concept(arguments: dict) -> dict:
    tool = "get_concept"
    args = _check_args(tool, arguments, ("ref", "type", "lang"), ("ref",))
    ref = _as_str(args["ref"], "ref")
    node_type = args.get("type")
    if node_type is not None and node_type not in _NODE_TYPES:
        raise _ToolError("invalid_argument",
                         f"type 必须是 cell / definition / result 之一，收到 {node_type!r}")
    lang = _lang(args.get("lang"), tool)
    warnings: list[dict] = []
    nid = _resolve_or_error(ref, node_type, tool, warnings)
    node = _by_id()[nid]
    aliases = list(node.get("aliases") or [])
    kind = node["type"]
    base: dict[str, Any] = {
        "id": nid, "type": kind,
        "name": _display_name(node, lang),
        "name_zh": node.get("name_zh"), "name_en": node.get("name_en"),
        "aliases": _localize_pair(aliases, aliases, lang, "aliases", []) if lang == "zh" else aliases,
        "url": f"math-map.html#{ {'cell': 'c', 'definition': 'd', 'result': 'r'}[kind] }/{nid}",
    }
    fallbacks: list[str] = []
    if kind == "cell":
        row = _cells_by_id()[nid]
        en_cell = _english().get("cells", {}).get(nid, {})
        stage = _localize_pair(row.get("stage") or node.get("stage"),
                               en_cell.get("stage") or node.get("stage_en"),
                               lang, "stage", fallbacks)
        strand = _localize_pair(node.get("strand") or row.get("strand"),
                                en_cell.get("strand") or node.get("strand_en"),
                                lang, "strand", fallbacks)
        items = _localize_pair(row.get("items") or [], en_cell.get("items") or [],
                               lang, "items", fallbacks)
        note = _localize_pair(row.get("note") or "", en_cell.get("note") or "",
                              lang, "note", fallbacks)
        kp_count = sum(1 for p in _knowledge()["points"] if p["cell"] == nid)
        base.update({
            "stage": stage, "strand": strand,
            "items": items, "note": note,
            "demo_key": row.get("draw"),
            "knowledge_point_count": kp_count,
            "knowledge_point_ids": [p["id"] for p in _knowledge()["points"] if p["cell"] == nid],
        })
    elif kind == "definition":
        key = node["source_key"]
        zh = mm.defs()[key]
        en = _defs_en().get(key, {})
        summary = _localize_pair(zh.get("k"), en.get("k"), lang, "summary", fallbacks)
        statement = _localize_pair(zh.get("d"), en.get("d"), lang, "statement", fallbacks)
        key_result = _localize_pair(zh.get("t"), en.get("t"), lang, "key_result", fallbacks)
        sources = _localize_pair(zh.get("s") or [], en.get("s") or [], lang, "sources", fallbacks)
        layers = {}
        for out_key, src_key in (("intuition", "e"), ("why", "w"), ("limits", "l")):
            layers[out_key] = _localize_pair(zh.get(src_key, ""), en.get(src_key, ""),
                                             lang, f"layers.{out_key}", fallbacks)
        homes, _via = mm._direct_home(nid)
        base.update({
            "summary": summary,
            "statement": statement,
            "key_result": key_result,
            "layers": layers,
            "sources": sources,
            "status": zh.get("st"), "as_of": zh.get("as"),
            "home_cells": homes,
            "scope": zh.get("sc"),
        })
    else:
        row = _results_by_id()[nid]
        placement = _placements().get(nid)
        group_zh = row.get("group")
        group_en = row.get("group_en")
        place_obj = None
        if placement:
            target = _by_id().get(placement["target"])
            if target:
                place_obj = {
                    "target_id": target["id"], "target_type": target["type"],
                    "target_name": _display_name(target, lang),
                    "ambiguous": bool(placement.get("ambiguous")),
                    "candidates": list(placement.get("candidates") or []),
                }
        base.update({
            "group": _localize_pair(group_zh, group_en, lang, "group", fallbacks),
            "era": _localize_pair(row.get("w"), row.get("we"), lang, "era", fallbacks),
            "tier": _localize_pair(row.get("tz"), row.get("te"), lang, "tier", fallbacks),
            "status": _localize_pair(row.get("sz"), row.get("se"), lang, "status", fallbacks),
            "placement": place_obj,
            "placement_label": row.get("go"),
            "detail": _clean_html(_localize_pair(row.get("dz"), row.get("de"), lang, "detail", fallbacks)),
            "sources": _localize_pair(row.get("srcz"), row.get("srce"), lang, "sources", fallbacks),
        })
    if kind != "result":
        base["prerequisites"] = [e["to"] for e in _confirmed_edges()
                                 if e["from"] == nid and e["type"] == "requires"]
    if fallbacks:
        base["fallback_fields"] = fallbacks
    data = {"concept": base}
    if warnings and warnings[0]["code"] == "ambiguous":
        data["alternatives"] = [_brief(a, lang) for a in warnings[0]["alternatives"]]
    return _envelope(tool, data, warnings)


# ---------------------------------------------------------------------------
# Tools 3 & 4: prerequisites and dependents
# ---------------------------------------------------------------------------

def _walk(node_id: str, edge_types: set[str], forward: bool, recursive: bool) -> list[dict]:
    """BFS over confirmed edges. Forward = prerequisites (from → to); else dependents."""
    adj: dict[str, list[tuple[str, dict]]] = {}
    for e in _confirmed_edges():
        if e["type"] not in edge_types:
            continue
        if forward:
            if e["from"] == node_id or recursive:
                adj.setdefault(e["from"], []).append((e["to"], e))
        else:
            if e["to"] == node_id or recursive:
                adj.setdefault(e["to"], []).append((e["from"], e))
    out: list[dict] = []
    seen = {node_id}
    queue: deque[tuple[str, int]] = deque([(node_id, 0)])
    while queue:
        cur, depth = queue.popleft()
        if depth >= 1 and not recursive:
            continue
        for other, edge in adj.get(cur, []):
            if other in seen:
                continue
            seen.add(other)
            out.append({"node": other, "edge": edge, "depth": depth + 1})
            if recursive:
                queue.append((other, depth + 1))
    return out


def _walk_item(edge: dict, other_id: str, depth: int, lang: str) -> dict:
    """One prerequisite / dependent row: the other node plus its edge evidence."""
    item: dict[str, Any] = {
        "node": _brief(other_id, lang),
        "relation": edge["type"],
        "label": edge.get("label_en" if lang == "en" else "label_zh") or edge["type"],
        "edge_id": edge["id"],
        "depth": depth,
    }
    item.update(_edge_extra(edge))
    return item


def prerequisites(arguments: dict) -> dict:
    tool = "get_prerequisites"
    args = _check_args(tool, arguments, ("ref", "recursive", "include_soft", "type", "lang"), ("ref",))
    ref = _as_str(args["ref"], "ref")
    recursive = _as_bool(args.get("recursive", False), "recursive")
    include_soft = _as_bool(args.get("include_soft", False), "include_soft")
    lang = _lang(args.get("lang"), tool)
    warnings: list[dict] = []
    nid = _resolve_or_error(ref, args.get("type"), tool, warnings)
    types = {"requires", "recommended_before"} if include_soft else {"requires"}
    found = _walk(nid, types, True, recursive)
    items = [_walk_item(row["edge"], row["edge"]["to"], row["depth"], lang) for row in found]
    node = _by_id()[nid]
    data = {
        "id": nid, "type": node["type"], "name": _display_name(node, lang),
        "recursive": recursive, "include_soft": include_soft,
        "prerequisites": items,
        "count": len(items),
        "direct_ids": [e["to"] for e in _confirmed_edges()
                       if e["from"] == nid and e["type"] == "requires"],
    }
    if recursive:
        data["depth"] = max((x["depth"] for x in items), default=0)
    else:
        data["depth"] = 1 if items else 0
    return _envelope(tool, data, warnings)


def dependents(arguments: dict) -> dict:
    tool = "get_dependents"
    args = _check_args(tool, arguments, ("ref", "recursive", "include_soft", "type", "lang"), ("ref",))
    ref = _as_str(args["ref"], "ref")
    recursive = _as_bool(args.get("recursive", False), "recursive")
    include_soft = _as_bool(args.get("include_soft", False), "include_soft")
    lang = _lang(args.get("lang"), tool)
    warnings: list[dict] = []
    nid = _resolve_or_error(ref, args.get("type"), tool, warnings)
    types = {"requires", "recommended_before"} if include_soft else {"requires"}
    found = _walk(nid, types, False, recursive)
    items = [_walk_item(row["edge"], row["edge"]["from"], row["depth"], lang) for row in found]
    node = _by_id()[nid]
    data = {
        "id": nid, "type": node["type"], "name": _display_name(node, lang),
        "recursive": recursive, "include_soft": include_soft,
        "dependents": items,
        "count": len(items),
        "direct_ids": sorted({e["from"] for e in _confirmed_edges()
                              if e["to"] == nid and e["type"] == "requires"}),
    }
    return _envelope(tool, data, warnings)


# ---------------------------------------------------------------------------
# Tool 5: get_relations
# ---------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _relation_vocabulary() -> dict[str, dict]:
    audit = mm._load("data_audit.json")
    vocab = audit.get("relation_vocabulary", {}).get("types", {})
    labels = {k: {"zh": v.get("zh", k), "en": v.get("en", k)} for k, v in vocab.items()}
    labels.setdefault("result_relation", {"zh": "成果关系", "en": "result relation"})
    labels.setdefault("placement_reference", {"zh": "落点指向", "en": "placement target"})
    return labels


def get_relations(arguments: dict) -> dict:
    tool = "get_relations"
    args = _check_args(tool, arguments, ("ref", "types", "direction", "type", "lang"), ("ref",))
    ref = _as_str(args["ref"], "ref")
    lang = _lang(args.get("lang"), tool)
    direction = args.get("direction", "both")
    if direction not in _STRONG_DIRECTIONS:
        raise _ToolError("invalid_argument", "direction 必须是 in / out / both 之一")
    vocab = _relation_vocabulary()
    type_filter: list[str] | None = None
    if args.get("types") is not None:
        type_filter = _as_str_list(args["types"], "types")
        bad = [t for t in type_filter if t not in vocab]
        if bad:
            raise _ToolError("invalid_argument", "未知关系类型: " + ", ".join(bad),
                             {"allowed": sorted(vocab)})
    warnings: list[dict] = []
    nid = _resolve_or_error(ref, args.get("type"), tool, warnings)
    items = []
    for e in _confirmed_edges():
        if type_filter and e["type"] not in type_filter:
            continue
        if e["from"] == nid and direction in ("out", "both"):
            other_id, rel_dir = e["to"], "out"
        elif e["to"] == nid and direction in ("in", "both"):
            other_id, rel_dir = e["from"], "in"
        else:
            continue
        item = {
            "edge_id": e["id"],
            "relation": e["type"],
            "label": e.get("label_en" if lang == "en" else "label_zh") or e["type"],
            "direction": rel_dir,
            "other": _brief(other_id, lang),
            "from": e["from"], "to": e["to"],
        }
        item.update(_edge_extra(e))
        items.append(item)
    node = _by_id()[nid]
    by_type = dict(sorted(Counter(x["relation"] for x in items).items()))
    data = {
        "id": nid, "type": node["type"], "name": _display_name(node, lang),
        "direction": direction, "types": type_filter,
        "relations": items, "count": len(items), "by_type": by_type,
    }
    return _envelope(tool, data, warnings)


# ---------------------------------------------------------------------------
# Tool 6: find_connection
# ---------------------------------------------------------------------------

def find_connection(arguments: dict) -> dict:
    tool = "find_connection"
    args = _check_args(tool, arguments,
                       ("source", "target", "max_depth", "include_related", "excluded_types", "lang"),
                       ("source", "target"))
    source_ref = _as_str(args["source"], "source")
    target_ref = _as_str(args["target"], "target")
    max_depth = _as_int(args.get("max_depth", 8), "max_depth", 1, 20)
    include_related = _as_bool(args.get("include_related", True), "include_related")
    lang = _lang(args.get("lang"), tool)
    vocab = _relation_vocabulary()
    excluded: set[str] = set()
    if not include_related:
        excluded.add("related_to")
    if args.get("excluded_types") is not None:
        excluded |= set(_as_str_list(args["excluded_types"], "excluded_types"))
    bad = [t for t in excluded if t not in vocab and t != "related_to"]
    if bad:
        raise _ToolError("invalid_argument", "未知关系类型: " + ", ".join(bad),
                         {"allowed": sorted(vocab)})
    warnings: list[dict] = []
    src = _resolve_or_error(source_ref, None, tool, warnings)
    dst = _resolve_or_error(target_ref, None, tool, warnings)
    src_brief, dst_brief = _brief(src, lang), _brief(dst, lang)
    if src == dst:
        data = {
            "source": src_brief, "target": dst_brief, "connected": True,
            "distance": 0, "max_depth": max_depth, "include_related": include_related,
            "excluded_types": sorted(excluded),
            "path": {"nodes": [src_brief], "steps": [], "edge_types": [],
                     "includes_weak_relation": False},
        }
        return _envelope(tool, data, warnings)
    adj: dict[str, list[tuple[str, dict]]] = {}
    for e in _confirmed_edges():
        if e["type"] in excluded:
            continue
        adj.setdefault(e["from"], []).append((e["to"], e))
        adj.setdefault(e["to"], []).append((e["from"], e))
    for key in adj:
        adj[key].sort(key=lambda pair: (pair[0], pair[1]["id"]))
    parent: dict[str, tuple[str, dict]] = {}
    seen = {src}
    queue: deque[tuple[str, int]] = deque([(src, 0)])
    found = False
    while queue:
        cur, depth = queue.popleft()
        if depth >= max_depth:
            continue
        for other, edge in adj.get(cur, []):
            if other in seen:
                continue
            seen.add(other)
            parent[other] = (cur, edge)
            if other == dst:
                found = True
                queue.clear()
                break
            queue.append((other, depth + 1))
        if found:
            break
    data: dict[str, Any] = {
        "source": src_brief, "target": dst_brief, "connected": found,
        "max_depth": max_depth, "include_related": include_related,
        "excluded_types": sorted(excluded),
    }
    if not found:
        data.update({"distance": None, "path": None})
        warnings.append(_warn(
            "no_connection",
            f"在已确认关系、最大深度 {max_depth} 内没有找到 {src} 与 {dst} 的连接；"
            "可提高 max_depth；若排除了 related_to，可设 include_related=true。",
            max_depth=max_depth, excluded_types=sorted(excluded)))
        return _envelope(tool, data, warnings)
    chain: list[str] = [dst]
    edges_rev: list[dict] = []
    cur = dst
    while cur != src:
        prev, edge = parent[cur]
        edges_rev.append(edge)
        chain.append(prev)
        cur = prev
    chain.reverse()
    edges = list(reversed(edges_rev))
    steps = []
    for i, edge in enumerate(edges):
        step = {
            "from": chain[i], "to": chain[i + 1],
            "relation": edge["type"],
            "label": edge.get("label_en" if lang == "en" else "label_zh") or edge["type"],
            "edge_id": edge["id"],
            "includes_weak": edge["type"] in ("related_to", "recommended_before"),
        }
        step.update(_edge_extra(edge))
        steps.append(step)
    edge_types: list[str] = []
    for s in steps:
        if s["relation"] not in edge_types:
            edge_types.append(s["relation"])
    data.update({
        "distance": len(steps),
        "path": {
            "nodes": [_brief(x, lang) for x in chain],
            "steps": steps,
            "edge_types": edge_types,
            "includes_weak_relation": any(s["includes_weak"] for s in steps),
        },
    })
    return _envelope(tool, data, warnings)


# ---------------------------------------------------------------------------
# Tool 7: plan_learning_path
# ---------------------------------------------------------------------------

def _path_warnings(res: dict, lang: str) -> list[dict]:
    warnings: list[dict] = []
    if res["status"] == "no_home":
        goals = res.get("omitted_goals") or res.get("goals") or []
        warnings.append(_warn(
            "no_home",
            "目标在数据中没有可验证的课程格归属（没有直接归属，也没有经先修关系闭包到有归属的定义），无法生成学习路径，不猜路径。",
            goals=goals))
        return warnings
    if res["status"] == "partial":
        warnings.append(_warn(
            "partial_goals",
            "部分目标没有可解析的课程格归属，已忽略并列入 omitted_goals。",
            omitted_goals=res.get("omitted_goals") or []))
    for info in res.get("targets", []):
        if not info.get("home_cells"):
            continue
        via = info.get("resolved_via") or ""
        if "requires_closure" in via:
            warnings.append(_warn(
                "requires_closure",
                f"目标 {info['id']} 经定义级先修关系闭包解析到课程格: " + ", ".join(info["home_cells"]),
                goal=info["id"], home_cells=info["home_cells"],
                definition_chain=info.get("definition_chain") or []))
        elif info.get("type") != "cell":
            warnings.append(_warn(
                "definition_target",
                f"目标是{_TYPE_LABEL.get(info['type'], info['type'])}，路径按它归属的课程格计算: "
                + ", ".join(info["home_cells"]),
                goal=info["id"], home_cells=info["home_cells"]))
    for raw in res.get("warnings", []):
        if "cycle" in raw:
            warnings.append(_warn("cycle", raw))
        if "ignored unknown known-node" in raw or "has no course cell" in raw:
            warnings.append(_warn("unknown_known_node", raw))
    return warnings


def plan_learning_path(arguments: dict) -> dict:
    tool = "plan_learning_path"
    args = _check_args(tool, arguments,
                       ("target", "known", "include_soft", "prune_known", "lang"), ("target",))
    raw_target = args["target"]
    if isinstance(raw_target, str):
        targets: Any = _as_str(raw_target, "target")
        refs_for_error = [targets]
    else:
        refs_for_error = _as_str_list(raw_target, "target")
        targets = refs_for_error
    include_soft = _as_bool(args.get("include_soft", False), "include_soft")
    prune_known = _as_bool(args.get("prune_known", True), "prune_known")
    lang = _lang(args.get("lang"), tool)
    known = args.get("known")
    if known is not None and not isinstance(known, (str, list)):
        raise _ToolError("invalid_argument", "known 必须是 null、学段名（小学/初中/高中/本科）或节点引用列表")
    if isinstance(known, list):
        known = _as_str_list(known, "known")
    try:
        res = mm.learning_path(targets, known, include_soft=include_soft, prune_known=prune_known)
    except KeyError as exc:
        missing = None
        msg = str(exc)
        m = re.search(r"unknown (?:target|known stage or node): (.*)$", msg)
        if m:
            missing = m.group(1).strip("'\"")
        suggestions = [h for h in mm.search(missing, 5)] if missing else []
        if "unknown known stage or node" in msg:
            raise _ToolError("invalid_argument",
                             f"known 不是可识别的学段（小学/初中/高中/本科）或节点引用: {msg}",
                             {"missing": missing, "suggestions": suggestions})
        raise _ToolError("not_found", f"无法解析目标或先修引用: {msg}",
                         {"missing": missing, "suggestions": suggestions})
    except (ValueError, TypeError) as exc:
        raise _ToolError("invalid_argument", str(exc))
    warnings = _path_warnings(res, lang)

    def step_view(s: dict) -> dict:
        node = _by_id()[s["id"]]
        out = {
            "id": s["id"], "type": node["type"], "kind": s.get("kind", "cell"),
            "name": _display_name(node, lang),
            "name_zh": s.get("name_zh") or node.get("name_zh"),
            "name_en": s.get("name_en") or node.get("name_en"),
        }
        for key in ("stage", "stage_en", "strand", "strand_en", "depth", "status", "goals", "concepts"):
            if s.get(key) not in (None, [], ""):
                out[key] = s[key]
        if s.get("home_cells") is not None:
            out["home_cells"] = list(s["home_cells"])
        return out

    goals = []
    for t in res.get("targets", []):
        item = _brief(t["id"], lang)
        item.update({"resolved_via": t.get("resolved_via"),
                     "home_cells": list(t.get("home_cells") or []),
                     "definition_chain": list(t.get("definition_chain") or [])})
        goals.append(item)
    plan = []
    for i, p in enumerate(res.get("plan", []), 1):
        node = _by_id()[p["id"]]
        entry = {"order": i, "kind": p.get("kind"), "id": p["id"], "type": node["type"],
                 "name": _display_name(node, lang), "name_zh": node.get("name_zh"),
                 "name_en": node.get("name_en")}
        if p.get("status") and p.get("kind") == "cell":
            entry["status"] = p["status"]
        plan.append(entry)
    steps = [step_view(s) for s in res.get("steps", [])]
    concept_steps = [step_view(s) for s in res.get("concept_steps", [])]
    data = {
        "status": res["status"],
        "path_available": bool(res["ok"]),
        "complete": res["status"] == "complete",
        "resolved_via": res.get("resolved_via"),
        "goals": goals,
        "home_cells": list(res.get("home_cells") or []),
        "known": list(res.get("known") or []),
        "steps": steps,
        "concept_steps": concept_steps,
        "plan": plan,
        "concepts": list(res.get("concepts") or []),
        "suggested": list(res.get("suggested") or []),
        "skipped": list(res.get("skipped") or []),
        "pruned": list(res.get("pruned") or []),
        "omitted_goals": list(res.get("omitted_goals") or []),
        "counts": {"steps": len(steps), "concept_steps": len(concept_steps), "plan": len(plan)},
    }
    return _envelope(tool, data, warnings)


# ---------------------------------------------------------------------------
# Tool 8: get_visualization
# ---------------------------------------------------------------------------

def _demos_for_cell(cell_id: str, relation: str, lang: str) -> list[dict]:
    row = _cells_by_id().get(cell_id)
    if not row or not row.get("draw"):
        return []
    node = _by_id()[cell_id]
    return [{
        "cell_id": cell_id,
        "cell_name": _display_name(node, lang),
        "demo_key": row["draw"],
        "relation": relation,
        "url": f"math-map.html#c/{cell_id}",
        "unlocks": "在网页中打开该课程格：主视图画布即用此演示键绘制（getDraw(demo_key)）。",
    }]


def get_visualization(arguments: dict) -> dict:
    tool = "get_visualization"
    args = _check_args(tool, arguments, ("ref", "type", "lang"), ("ref",))
    ref = _as_str(args["ref"], "ref")
    node_type = args.get("type")
    if node_type is not None and node_type not in _NODE_TYPES:
        raise _ToolError("invalid_argument",
                         f"type 必须是 cell / definition / result 之一，收到 {node_type!r}")
    lang = _lang(args.get("lang"), tool)
    warnings: list[dict] = []
    nid = _resolve_or_error(ref, node_type, tool, warnings)
    node = _by_id()[nid]
    kind = node["type"]
    demos: list[dict] = []
    if kind == "cell":
        demos = _demos_for_cell(nid, "cell", lang)
    elif kind == "definition":
        homes, _via = mm._direct_home(nid)
        for cid in homes:
            demos.extend(_demos_for_cell(cid, "direct_part_of", lang))
        if not demos:
            path = mm.learning_path(nid)
            for cid in path.get("home_cells", []):
                for d in _demos_for_cell(cid, "requires_closure_home", lang):
                    if all(x["cell_id"] != d["cell_id"] for x in demos):
                        demos.append(d)
    else:
        placement = _placements().get(nid)
        if placement:
            target = _by_id().get(placement["target"])
            if target and target["type"] == "cell":
                demos = _demos_for_cell(target["id"], "placement_reference", lang)
            elif target and target["type"] == "definition":
                homes, _ = mm._direct_home(target["id"])
                for cid in homes:
                    demos.extend(_demos_for_cell(cid, "placement_reference>direct_part_of", lang))
                if not demos:
                    for cid in mm.learning_path(target["id"]).get("home_cells", []):
                        for d in _demos_for_cell(cid, "placement_reference>requires_closure_home", lang):
                            if all(x["cell_id"] != d["cell_id"] for x in demos):
                                demos.append(d)
    if not demos:
        warnings.append(_warn(
            "no_visualization",
            "该节点在数据层没有可解析的交互演示：只有登记了 draw 演示键的课程格（24 格中的 18 格）"
            "会返回演示；定义经直接归属（或先修闭包）的课程格、成果经其落点解析；其余情况如实返回空列表，不编造演示。"))
    data = {
        "id": nid, "type": kind, "name": _display_name(node, lang),
        "demos": demos, "count": len(demos),
        "page": "math-map.html",
        "note": "演示键对应网页中的 D.<demo_key> 绘制函数；定义没有独立的演示登记，只能借用其课程格的演示。",
    }
    return _envelope(tool, data, warnings)


# ---------------------------------------------------------------------------
# Tool 9: get_knowledge_point
# ---------------------------------------------------------------------------

def _kp_public(row: dict, lang: str) -> dict:
    return {
        "id": row["id"], "cell": row["cell"], "item_index": row["item_index"],
        "item": row["item"], "point": row["point"], "formula": row["formula"],
        "pre": list(row.get("pre") or []),
        "example": row["example"], "drills": row["drills"], "source": row["source"],
        "language_note": "知识点、例题与送分题只有中文版（考试内容以中文为准）" if lang == "en" else None,
    }


def _kaoyan_answer(tool: str, raw, lang: str) -> dict:
    """v1.40: 考研考纲对照层（数一/数二/数三 → 章 → 考点 → 本科知识点 id）。"""
    ky = _knowledge().get("kaoyan")
    if not ky:
        raise _ToolError("not_found", "knowledge.json 里没有 kaoyan 考纲层")
    warnings: list[dict] = []
    key = _as_str(raw, "kaoyan").strip()
    exams = {e["id"]: e for e in ky["_meta"]["exams"]}
    chapters = ky["chapters"]
    if key in exams:
        chapters = [c for c in chapters if key in c["exams"]]
        scope = exams[key]["name"]
    elif key in {c["id"] for c in chapters}:
        chapters = [c for c in chapters if c["id"] == key]
        scope = chapters[0]["chapter"]
    elif key in ("all", "", "全部"):
        scope = "全部"
    else:
        raise _ToolError("not_found", f"没有这个考研卷别或章节: {key!r}",
                         {"exams": list(exams), "chapters": [c["id"] for c in chapters]})
    # 只暴露考点章节 + 引用的知识点 id；本科要点/例题用 point_id 再查
    rows = []
    for c in chapters:
        rows.append({
            "id": c["id"], "subject": c["subject"], "chapter": c["chapter"],
            "exams": c["exams"], "topics": c["topics"], "kp": c["kp"],
            "qtypes": c.get("qtypes") or [],
            "note": c["note"], "drill": c["drill"],
        })
    data = {
        "scope": scope,
        "exams": ky["_meta"]["exams"],
        "paper": ky["_meta"].get("paper"),
        "count": len(rows),
        "chapters": rows,
        "not_exam": ky.get("not_exam"),
        "language_note": "考研考纲层只有中文版（考试内容以中文为准）" if lang == "en" else None,
    }
    return _envelope(tool, data, warnings)


def get_knowledge_point(arguments: dict) -> dict:
    tool = "get_knowledge_point"
    args = _check_args(tool, arguments, ("cell", "item_index", "point_id", "ref", "kaoyan", "lang"),
                       ())
    lang = _lang(args.get("lang"), tool)
    warnings: list[dict] = []
    cells = _cells_by_id()
    # v1.40: 考研考纲对照层 —— kaoyan="all" 或 "math1"/"math2"/"math3" 或章 id
    if args.get("kaoyan") is not None:
        return _kaoyan_answer(tool, args["kaoyan"], lang)
    if not any(args.get(k) is not None for k in ("cell", "item_index", "point_id", "ref")):
        raise _ToolError("invalid_argument",
                         "至少给出 cell / item_index / point_id / ref 之一（例如 cell='s_frac' 或 item_index='kp_s_frac_0'）")
    if args.get("item_index") is not None and args.get("cell") is None and args.get("ref") is None:
        raise _ToolError("invalid_argument", "item_index 需要配合 cell（或 ref）使用")

    # resolve cell first when given; ``ref`` may be a point ID, a cell ref, or a cell name
    cell_id = None
    ref_point = None
    if args.get("cell") is not None:
        raw_cell = _as_str(args["cell"], "cell")
        cell_id = _resolve_or_error(raw_cell, "cell", tool, warnings)
    elif args.get("ref") is not None:
        raw_ref = _as_str(args["ref"], "ref")
        if raw_ref in _kp_by_id():
            ref_point = raw_ref
        else:
            cell_id = _resolve_or_error(raw_ref, "cell", tool, warnings)

    points = _knowledge()["points"]
    selected: list[dict] = []
    if args.get("point_id") is not None:
        pid = _as_str(args["point_id"], "point_id")
        if pid not in _kp_by_id():
            raise _ToolError("not_found", f"没有这个知识点: {pid!r}",
                             {"known_ids_sample": list(_kp_by_id())[:5]})
        selected = [_kp_by_id()[pid]]
    elif cell_id is not None and args.get("item_index") is not None:
        try:
            idx = int(args["item_index"])
        except (TypeError, ValueError):
            raise _ToolError("invalid_argument", "item_index 必须是整数") from None
        cell = cells[cell_id]
        if not (0 <= idx < len(cell["items"])):
            raise _ToolError("not_found", f"课程格 {cell_id} 只有 {len(cell['items'])} 个条目，item_index 越界",
                             {"cell": cell_id, "item_count": len(cell["items"])})
        hit = [p for p in points if p["cell"] == cell_id and p["item_index"] == idx]
        if not hit:
            raise _ToolError("not_found",
                             f"课程格 {cell_id} 的第 {idx} 个条目还没有知识点详情（v1.40 覆盖全部 24 格 125 条；该格只有 {len(cell['items'])} 个条目，item_index 应为 0..{len(cell['items'])-1}）",
                             {"cell": cell_id, "item_index": idx, "item": cell["items"][idx],
                              "covered": _knowledge()["_meta"].get("covered_cells", [])})
        selected = hit
    elif cell_id is not None:
        selected = [p for p in points if p["cell"] == cell_id]
    elif ref_point is not None:
        selected = [_kp_by_id()[ref_point]]

    if not selected:
        if cell_id and not any(p["cell"] == cell_id for p in points):
            raise _ToolError("not_found",
                             f"课程格 {cell_id} 还没有知识点详情",
                             {"cell": cell_id, "covered": _knowledge()["_meta"].get("covered_cells", [])})
        raise _ToolError("not_found", f"没有找到匹配的知识点: {args!r}")

    data = {
        "cell": selected[0]["cell"],
        "cell_name": _display_name(_by_id()[selected[0]["cell"]], lang),
        "count": len(selected),
        "points": [_kp_public(p, lang) for p in selected],
    }
    if not selected[0].get("drills"):
        warnings.append(_warn("no_drills", "该知识点没有登记送分题"))
    return _envelope(tool, data, warnings)


# ---------------------------------------------------------------------------
# Registry, specs and dispatch
# ---------------------------------------------------------------------------

_TOOL_FUNCS = {
    "search_concepts": search_concepts,
    "get_concept": get_concept,
    "get_prerequisites": prerequisites,
    "get_dependents": dependents,
    "get_relations": get_relations,
    "find_connection": find_connection,
    "plan_learning_path": plan_learning_path,
    "get_visualization": get_visualization,
    "get_knowledge_point": get_knowledge_point,
}
TOOL_NAMES = tuple(_TOOL_FUNCS)


def _obj(props: dict, required: list[str]) -> dict:
    return {"type": "object", "properties": props, "required": required,
            "additionalProperties": False}


def _str(desc: str) -> dict:
    return {"type": "string", "description": desc}


def _bool(desc: str) -> dict:
    return {"type": "boolean", "description": desc}


def _int(desc: str, minimum: int, maximum: int) -> dict:
    return {"type": "integer", "minimum": minimum, "maximum": maximum, "description": desc}


_LANG_SCHEMA = {"type": "string", "enum": ["zh", "en"], "default": "zh",
                "description": "返回名称与解释的语言（zh 中文 / en English）"}
_TYPE_SCHEMA = {"type": "string", "enum": ["cell", "definition", "result"],
                "description": "可选：限定节点类型以消除同名歧义（cell 课程格 / definition 定义 / result 成果）"}

_TOOL_SPECS = [
    {
        "name": "search_concepts",
        "description": "按中文名、英文名、永久 ID、别名或说明文字检索数学概念，返回按相关度排序的节点。",
        "parameters": _obj({
            "query": _str("检索词（中文、英文、缩写、符号或永久 ID）"),
            "limit": _int("最多返回条数（默认 10）", 1, 50),
            "type": _TYPE_SCHEMA,
            "lang": _LANG_SCHEMA,
        }, ["query"]),
    },
    {
        "name": "get_concept",
        "description": "取一个概念（课程格 / 定义 / 成果）的名称、别名、三层解释、关键结论、教材出处、所属课程格、落点与定位；课程格还带知识点的数量提示（详细要点/例题/送分题用 get_knowledge_point）。",
        "parameters": _obj({
            "ref": _str("节点引用：永久 ID、旧显示键、中文名、英文名或别名"),
            "type": _TYPE_SCHEMA,
            "lang": _LANG_SCHEMA,
        }, ["ref"]),
    },
    {
        "name": "get_prerequisites",
        "description": "查询一个概念的已确认先修（requires；可选含推荐先修 recommended_before），支持直接与递归闭包，带关系依据。",
        "parameters": _obj({
            "ref": _str("节点引用：永久 ID、中文名、英文名或别名"),
            "recursive": _bool("是否递归取全部传递先修（默认 false，只取直接先修）"),
            "include_soft": _bool("是否包含 recommended_before（默认 false）"),
            "type": _TYPE_SCHEMA,
            "lang": _LANG_SCHEMA,
        }, ["ref"]),
    },
    {
        "name": "get_dependents",
        "description": "查询学会一个概念之后直接/递归解锁哪些节点（哪些节点的先修包含它），带关系依据。",
        "parameters": _obj({
            "ref": _str("节点引用：永久 ID、中文名、英文名或别名"),
            "recursive": _bool("是否递归取全部传递后继（默认 false，只取直接后继）"),
            "include_soft": _bool("是否包含 recommended_before（默认 false）"),
            "type": _TYPE_SCHEMA,
            "lang": _LANG_SCHEMA,
        }, ["ref"]),
    },
    {
        "name": "get_relations",
        "description": "查询与一个概念相连的全部已确认关系（按 in/out/both 方向、可选按关系类型过滤），每条带 provenance 与证据句。",
        "parameters": _obj({
            "ref": _str("节点引用：永久 ID、中文名、英文名或别名"),
            "types": {"anyOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}}],
                      "description": "可选：关系类型过滤（如 requires / part_of / special_case_of / subgroup_of / equivalent_to / related_to ...）"},
            "direction": {"type": "string", "enum": ["in", "out", "both"], "default": "both",
                          "description": "相对查询节点的方向：out 从它出发，in 指向它，both 两者（默认）"},
            "type": _TYPE_SCHEMA,
            "lang": _LANG_SCHEMA,
        }, ["ref"]),
    },
    {
        "name": "find_connection",
        "description": "在已确认关系网络里寻找两个概念之间的最短无向路径，列出每一步的节点、关系类型与证据。",
        "parameters": _obj({
            "source": _str("起点节点引用"),
            "target": _str("终点节点引用"),
            "max_depth": _int("最大步数（默认 8）", 1, 20),
            "include_related": _bool("是否把弱关联 related_to 计入路径（默认 true；false 则排除）"),
            "excluded_types": {"type": "array", "items": {"type": "string"},
                               "description": "可选：额外排除的关系类型列表"},
            "lang": _LANG_SCHEMA,
        }, ["source", "target"]),
    },
    {
        "name": "plan_learning_path",
        "description": "根据已知学段/已掌握节点，为一个或多个目标计算学习顺序（课程格步骤 + 未被覆盖的定义概念步骤）；目标无归属时如实返回 no_home，不猜路径。",
        "parameters": _obj({
            "target": {"anyOf": [{"type": "string"}, {"type": "array", "items": {"type": "string"}, "minItems": 1}],
                       "description": "目标节点引用，或目标列表（多目标共享先修、每步标注服务的 goals）"},
            "known": {"anyOf": [{"type": "null"}, {"type": "string"}, {"type": "array", "items": {"type": "string"}}],
                      "description": "已知：null / 学段名（小学 初中 高中 本科，也接受英文）/ 已掌握的课程格或节点引用列表"},
            "include_soft": _bool("是否把 recommended_before 纳入必修路径（默认 false，只提示在 suggested）"),
            "prune_known": _bool("已掌握节点是否截断其上游先修（默认 true；false 保留上游供查漏）"),
            "lang": _LANG_SCHEMA,
        }, ["target"]),
    },
    {
        "name": "get_visualization",
        "description": "返回一个概念对应的交互演示入口（课程格 draw 演示键与网页锚点），没有可解析演示时如实返回空列表并提示。",
        "parameters": _obj({
            "ref": _str("节点引用：永久 ID、中文名、英文名或别名"),
            "type": _TYPE_SCHEMA,
            "lang": _LANG_SCHEMA,
        }, ["ref"]),
    },
    {
        "name": "get_knowledge_point",
        "description": "取课程格的知识点详情：一句话要点、公式/方法、先修知识点、一道分步经典例题与送分题（单步或直接套公式，只有中文版；v1.40 覆盖小学/初中/高中/本科全部 24 格 125 条）。可用 cell 取整格、cell+item_index 取一条，或 point_id 直接取（如 kp_s_frac_0）；另可用 kaoyan 取考研考纲对照层（数一/数二/数三）。",
        "parameters": _obj({
            "cell": _str("课程格引用（永久 ID、中文名等），如 s_frac"),
            "item_index": _int("条目序号（从 0 开始），配合 cell 使用", 0, 50),
            "point_id": _str("知识点永久 ID，如 kp_s_frac_0"),
            "ref": _str("兼容入口：知识点 ID 或课程格引用"),
            "kaoyan": _str("考研考纲对照层：all / math1 / math2 / math3 或章 id（如 ky_hl_1）"),
            "lang": _LANG_SCHEMA,
        }, []),
    },
]

for _spec in _TOOL_SPECS:
    _spec["name"] = _spec["name"]  # keep declared order (=TOOL_NAMES)


def list_tools() -> list[dict]:
    """Return deep copies of the nine tool specs (name, description, JSON-Schema parameters)."""
    return copy.deepcopy(_TOOL_SPECS)


def call_tool(name: str, arguments: Any = None) -> dict:
    """Run one tool and always return the standard envelope (never raises)."""
    if not isinstance(name, str) or name not in _TOOL_FUNCS:
        return _error(name if isinstance(name, str) else "", "unknown_tool",
                      f"未知工具: {name!r}；可用工具: " + ", ".join(TOOL_NAMES),
                      {"available": list(TOOL_NAMES)})
    try:
        return _TOOL_FUNCS[name](arguments)
    except _ToolError as exc:
        return _error(name, exc.code, exc.message, exc.details)
    except Exception as exc:  # pragma: no cover - defensive last resort
        return _error(name, "internal_error", f"工具内部错误: {type(exc).__name__}: {exc}")


# ---------------------------------------------------------------------------
# Command line
# ---------------------------------------------------------------------------

def _parse_cli_args(rest: list[str]) -> dict:
    if not rest:
        return {}
    if len(rest) == 1 and rest[0].lstrip().startswith("{"):
        parsed = json.loads(rest[0])
        if not isinstance(parsed, dict):
            raise ValueError("JSON 参数必须是一个对象")
        return parsed
    out: dict[str, Any] = {}
    i = 0
    while i < len(rest):
        token = rest[i]
        if not token.startswith("--"):
            raise ValueError(f"无法解析的参数: {token!r}（请用 --key value 或传一个 JSON 对象）")
        key = token[2:].replace("-", "_")
        if "=" in key:
            key, raw = key.split("=", 1)
            i += 1
        else:
            if i + 1 >= len(rest):
                raise ValueError(f"参数 --{key} 缺少值")
            raw = rest[i + 1]
            i += 2
        try:
            out[key] = json.loads(raw)
        except (json.JSONDecodeError, TypeError):
            out[key] = raw
    return out


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    if args[0] in ("--list", "list-tools", "list"):
        print(json.dumps(list_tools(), ensure_ascii=False, indent=2))
        return 0
    name, rest = args[0], args[1:]
    try:
        arguments = _parse_cli_args(rest)
    except (ValueError, json.JSONDecodeError) as exc:
        print(json.dumps(_error(name, "invalid_argument", f"命令行参数解析失败: {exc}"),
                         ensure_ascii=False, indent=2))
        return 2
    envelope = call_tool(name, arguments)
    print(json.dumps(envelope, ensure_ascii=False, indent=2))
    return 0 if envelope["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
