"""Build a retrieval-style question/answer JSONL from the atlas.

    python examples/rag_index.py out/math-map-rag.jsonl
    python examples/rag_index.py out/math-map-rag.jsonl --include-results

Each line is {"id", "type", "title", "text", "source", "meta"} — one item per
definition (and optionally per placed result). The text is assembled only from
fields already in data/*.json, so answers stay traceable to the atlas.

Use it as a retriever corpus for a RAG / question-answering setup: chunk = one
node, cite "id" and the page anchor (#d/<id> or #r/<name>).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mathmap as mm  # noqa: E402


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    include_results = "--include-results" in argv
    out = Path(args[0] if args else "out/math-map-rag.jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    records = []
    cells = {c["id"]: c for c in mm.cells()}
    for key, d in mm.defs().items():
        homes = [c["id"] for c in mm.candidates()
                 if c["type"] == "part_of" and c["from"] == d["id"] and c["to"] in cells]
        text = "\n".join(
            filter(None, [
                f"名称：{key}" + (f"（{d.get('k')}）" if d.get("k") else ""),
                f"一句话理解：{d['e']}" if d.get("e") else "",
                f"为什么需要：{d['w']}" if d.get("w") else "",
                f"严格定义：{d['d']}" if d.get("d") else "",
                f"关键结论：{d['t']}" if d.get("t") else "",
                f"能力与限制：{d['l']}" if d.get("l") else "",
                f"教材出处：{'；'.join(d.get('s') or [])}",
            ]))
        records.append({
            "id": d["id"], "type": "definition", "title": key, "text": text,
            "source": "data/defs.json", "anchor": "#d/" + d["id"],
            "meta": {"homes_candidate": homes, "status": "extracted_pending_review" if homes else "none"},
        })
    for c in mm.cells():
        text = "\n".join([
            f"课程格：{c['name']}", f"学段：{c['stage']}",
            "知识点：" + "；".join(c["items"]), f"说明：{c['note']}",
            "必修先修：" + ("、".join(c["pre"]) or "无"),
        ])
        records.append({
            "id": c["id"], "type": "cell", "title": c["name"], "text": text,
            "source": "data/cells.json", "anchor": "#c/" + c["id"], "meta": {},
        })
    if include_results:
        for r in mm.results():
            text = "\n".join(filter(None, [
                f"成果：{r['n']}（{r['ne']}）", f"谁何时：{r['w']}", f"落点：{r['at']}",
                f"地位：{r['tz']}", f"状态：{r['sz']}", f"陈述：{r.get('dz', '')}",
                f"出处：{r.get('srcz', '')}",
            ]))
            records.append({
                "id": r["id"], "type": "result", "title": r["n"], "text": text,
                "source": "data/results.json", "anchor": "#r/" + r["id"], "meta": {"go": r.get("go")},
            })
    with out.open("w", encoding="utf-8", newline="\n") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"wrote {len(records)} records to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
