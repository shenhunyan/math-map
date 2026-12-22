"""Learning path as plain text or JSON.

    python examples/learning_path.py 概率论与数理统计 高中
    python examples/learning_path.py 勾股定理
    python examples/learning_path.py --json b_linalg 初中

Target may be a course-cell ID, a legacy definition key, a result name, or an
English name / alias. "known" is an optional stage (小学 / 初中 / 高中 / 本科).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mathmap as mm  # noqa: E402


def main(argv: list[str]) -> int:
    as_json = "--json" in argv
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    target = args[0]
    known = args[1] if len(args) > 1 else None
    include_soft = "--soft" in argv
    try:
        result = mm.learning_path(target, known, include_soft=include_soft)
    except (KeyError, ValueError) as exc:
        print(f"error: {exc}")
        return 1
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1
    node = mm.get(result["target"])
    title = result["target_name"] + " (" + result["target"] + ")"
    if not result["ok"]:
        print(f"{title}: no learning path")
        for warning in result["warnings"]:
            print("  -", warning)
        return 1
    print(title)
    if result["resolved_via"] and "definition" in str(result["resolved_via"]):
        pass
    print(f"  via: {result['resolved_via']}  home cells: {', '.join(result['home_cells'])}")
    for warning in result["warnings"]:
        print("  !", warning)
    print(f"  {len(result['steps'])} course cell(s) still to learn:")
    for i, step in enumerate(result["steps"], 1):
        mark = "  <- target" if step["status"] == "target" else ""
        print(f"  {i:2d}. [{step['stage']} · {step['strand']}] {step['name']} ({step['id']}){mark}")
    if result["suggested"]:
        print("  suggested only (not in path):", ", ".join(result["suggested"]))
    if result["skipped"]:
        print("  skipped (already known):", ", ".join(result["skipped"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
