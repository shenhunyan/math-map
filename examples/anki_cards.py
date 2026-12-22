"""Write an Anki import file (TSV: front, back, tags) for the 202 definitions.

    python examples/anki_cards.py out/anki_cards.tsv

One basic card per definition:
  front = 名称 + 类型（如「矩阵 · 线性映射的坐标表示」）
  back  = 一句话理解 + 为什么需要 + 关键结论 + 能力与限制
  tags  = math-map::definition

Import in Anki: File → Import → choose the TSV, field separator Tab, allow HTML.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mathmap as mm  # noqa: E402


def main(argv: list[str]) -> int:
    out = Path(argv[0] if argv else "out/anki_cards.tsv")
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for key, d in mm.defs().items():
        front = key + (f"　·　{d.get('k')}" if d.get("k") else "")
        parts = []
        if d.get("e"):
            parts.append(f"<b>一句话</b>　{d['e']}")
        if d.get("w"):
            parts.append(f"<b>为什么需要</b>　{d['w']}")
        if d.get("t"):
            parts.append(f"<b>关键结论</b>　{d['t']}")
        if d.get("l"):
            parts.append(f"<b>能力与限制</b>　{d['l']}")
        back = "<br>".join(parts).replace("\t", " ").replace("\n", " ")
        rows.append("\t".join([front.replace("\t", " "), back, f"math-map::definition::{d.get('id')}"]))
    out.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"wrote {len(rows)} cards to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
