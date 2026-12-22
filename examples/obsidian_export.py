"""Write one Markdown note per knowledge node, with Obsidian [[wikilinks]].

    python examples/obsidian_export.py out/obsidian

- File name: "<id> <display name>.md" so names stay unique and sortable.
- Links use "[[<display name>|<label>]]" — rename a note in Obsidian and links update,
  but the stable ID at the top of each note is what program queries should use.
- Confirmed relations and candidate relations are written in separate sections;
  candidates are prefixed "~" and labelled as unverified.
- Requires no third-party library.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mathmap as mm  # noqa: E402

TYPE_LABEL = {"cell": "课程格", "definition": "定义", "result": "成果"}


def safe(name: str) -> str:
    for ch in '\\/:*?"<>|#^[]':
        name = name.replace(ch, " ")
    return " ".join(name.split())[:80]


def main(argv: list[str]) -> int:
    out = Path(argv[0] if argv else "out/obsidian")
    out.mkdir(parents=True, exist_ok=True)
    nodes = {n["id"]: n for n in mm.nodes()}
    by_id = {}
    for node in nodes.values():
        by_id[node["id"]] = node
    edges = mm.relations()
    candidates = mm.candidates()
    inc: dict[str, list[dict]] = {}
    for e in edges:
        inc.setdefault(e["from"], []).append(e)
        inc.setdefault(e["to"], []).append(e)
    cand: dict[str, list[dict]] = {}
    for c in candidates:
        cand.setdefault(c["from"], []).append(c)
        cand.setdefault(c["to"], []).append(c)

    def filename(nid: str) -> str:
        return safe(nid + " " + by_id[nid]["name_zh"]) + ".md"

    def link(nid: str, label: str | None = None) -> str:
        node = by_id[nid]
        target = safe(nid + " " + node["name_zh"])
        return f"[[{target}|{label or node['name_zh']}]]"

    def describe(edge: dict, center: str) -> str:
        other = edge["to"] if edge["from"] == center else edge["from"]
        arrow = "→" if edge["from"] == center else "←"
        return f"- {arrow} {link(other)} — {edge.get('label_zh', edge['type'])}"

    for nid, node in by_id.items():
        lines = ["---", f"id: {nid}", f"type: {node['type']}", "tags: [math-map]", "---", ""]
        lines += [f"# {node['name_zh']}", ""]
        if node.get("name_en"):
            lines += [f"*{node['name_en']}*", ""]
        if node.get("aliases"):
            lines += ["别名 / aliases: " + "、".join(node["aliases"]), ""]
        if node["type"] == "cell":
            cell = mm.cell(nid)
            if cell:
                lines += ["## 课程格", "", f"- 学段 / 分支：{cell['stage']}", f"- 知识点：{'；'.join(cell['items'])}", f"- 说明：{cell['note']}", ""]
        elif node["type"] == "definition":
            d = mm.get(nid) or {}
            lines += ["## 定义", "", f"- 类型：{d.get('k', '')}", f"- 一句话：{d.get('e', '')}", f"- 为什么需要：{d.get('w', '')}",
                      f"- 严格定义：{d.get('d', '')}", f"- 关键结论：{d.get('t', '')}", f"- 能力与限制：{d.get('l', '')}",
                      f"- 参考：{'；'.join(d.get('s', []))}", ""]
        else:
            r = mm.result(nid) or mm.get(nid) or {}
            lines += ["## 成果", "", f"- 谁何时：{r.get('w', '')}", f"- 落点：{r.get('at', '')}", f"- 地位：{r.get('tz', '')}",
                      f"- 状态：{r.get('sz', '')}", ""]
        inc_edges = inc.get(nid, [])
        req_out = [e for e in inc_edges if e["type"] == "requires" and e["from"] == nid and e.get("strength") == "required"]
        req_soft = [e for e in inc_edges if e["type"] == "requires" and e["from"] == nid and e.get("strength") == "soft"]
        succ = [e for e in inc_edges if e["type"] == "requires" and e["to"] == nid and e.get("strength") == "required"]
        other_conf = [e for e in inc_edges if e["type"] not in ("requires",)]
        if req_out:
            lines += ["## 先修（必修，已确认）", ""] + [describe(e, nid) for e in req_out] + [""]
        if req_soft:
            lines += ["## 建议先修（已确认）", ""] + [describe(e, nid) for e in req_soft] + [""]
        if succ:
            lines += ["## 解锁（已确认）", ""] + [describe(e, nid) for e in succ] + [""]
        if other_conf:
            lines += ["## 其他已确认关系", ""] + [describe(e, nid) for e in other_conf] + [""]
        if cand.get(nid):
            lines += ["## 候选关系（自动提取，未确认）", ""]
            for c in cand[nid]:
                other = c["to"] if c["from"] == nid else c["from"]
                arrow = "→" if c["from"] == nid else "←"
                quote = c.get("evidence", {}).get("quote", "")
                lines.append(f"- ~ {arrow} {link(other)} — {c.get('label_zh', c['type'])} ({c['status']}, {c['confidence']}) — 原句：“{quote}”")
            lines += [""]
        (out / filename(nid)).write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {len(by_id)} notes to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
