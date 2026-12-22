"""Branch dependency statistics from the confirmed prerequisite graph.

    python examples/branch_dependencies.py              # markdown table
    python examples/branch_dependencies.py --json

For each of the six course strands (分支): how many cells it has, how many
required edges it shares with other strands, its fan-in after transitive
closure, and how many other strands must be finished before each of its cells.
This is a description of the map as drawn, not a claim about mathematics.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mathmap as mm  # noqa: E402


def main(argv: list[str]) -> int:
    cur = {c["id"]: c for c in json.loads((Path(__file__).resolve().parents[1] / "data" / "curriculum.json").read_text(encoding="utf-8"))["cells"]}
    cells = mm.cells()
    strand_of = {c["id"]: cur[c["id"]]["strand"] for c in cells}
    strands = list(dict.fromkeys(cur[c["id"]]["strand"] for c in cells))
    out_edges = defaultdict(set)
    for e in mm.relations():
        if e["type"] == "requires" and e.get("strength") == "required":
            out_edges[e["from"]].add(e["to"])

    cross = defaultdict(int)
    cross_pairs = defaultdict(int)
    for a, pres in out_edges.items():
        for b in pres:
            if strand_of[a] != strand_of[b]:
                cross[(strand_of[a], strand_of[b])] += 1
                cross_pairs[frozenset((strand_of[a], strand_of[b]))] += 1

    rows = []
    for s in strands:
        ids = [c["id"] for c in cells if strand_of[c["id"]] == s]
        other_needed = set()
        for cid in ids:
            for pre in mm.prerequisites(cid, recursive=True):
                if pre in strand_of and strand_of[pre] != s:
                    other_needed.add(strand_of[pre])
        rows.append({
            "strand": s, "cells": len(ids),
            "cross_edges_out": sum(cross[(s, t)] for t in strands),
            "cross_edges_in": sum(cross[(t, s)] for t in strands),
            "depends_on_strands": sorted(other_needed),
            "max_depth": max(len(mm.prerequisites(cid, recursive=True)) for cid in ids),
        })
    if "--json" in argv:
        print(json.dumps({"strands": rows, "cross_pairs": {",".join(sorted(k)): v for k, v in sorted(cross_pairs.items(), key=lambda kv: -kv[1])}}, ensure_ascii=False, indent=2))
        return 0
    print("| 分支 strand | 课程格 | 跨分支先修边（出） | 跨分支先修边（入） | 传递闭包依赖的分支 | 必修链最长 |")
    print("|---|---:|---:|---:|---|---:|")
    for r in rows:
        print(f"| {r['strand']} | {r['cells']} | {r['cross_edges_out']} | {r['cross_edges_in']} | {'、'.join(r['depends_on_strands']) or '—'} | {r['max_depth']} |")
    print("\n跨分支先修边（对称合计，前 8）：")
    for k, v in sorted(cross_pairs.items(), key=lambda kv: -kv[1])[:8]:
        print(f"- {' × '.join(sorted(k))}: {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
