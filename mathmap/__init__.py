"""Math Map — 一份从数数走到八元数的数学知识地图。

三样东西，各自独立：

    cells()    24 个课程格（学段 / 分支 / 前置 / 知识点清单）
    defs()     202 格定义（定义 / 关键结论 / 教材出处 / 分层解释 e·w·l）
    tables()   十六张表的行列语义
    results()  表 16 成果定位 38 条（落点 / 地位 / 状态 / 七坐标 / 出处）

    frame("cells")   需要 pandas 时用它，一行 DataFrame

数据是只读镜像，改这里不会改变页面。页面在 math-map.html。
"""
from __future__ import annotations

import json
from pathlib import Path

__version__ = "1.21"
__all__ = ["cells", "defs", "tables", "results", "frame", "cell", "definition", "result"]

_D = Path(__file__).parent / "data"


def _load(name: str):
    with open(_D / name, encoding="utf-8") as f:
        return json.load(f)


def cells() -> list[dict]:
    """24 个课程格：id / stage / name / pre / soft / items / note"""
    return _load("cells.json")["cells"]


def defs() -> dict[str, dict]:
    """202 格定义：{名称: {k: 数学对象, d: 定义, t: 关键结论, s: [出处], e/w/l: 分层解释}}"""
    return _load("defs.json")["defs"]


def tables() -> list[dict]:
    """十六张表的行列语义与它回答的问题"""
    return _load("tables.json")["tables"]


def cell(name: str) -> dict | None:
    """按格名取一个课程格"""
    for c in cells():
        if c["name"] == name or c["id"] == name:
            return c
    return None


def definition(name: str) -> dict | None:
    """按格名取一条定义"""
    return defs().get(name)


def results() -> list[dict]:
    """表 16 成果定位：38 条（n 名称 / w 谁何时 / at 落点 / tz 地位 / sz 状态 / 七坐标 / srcz 出处）"""
    groups = _load("results.json")["groups"]
    out: list[dict] = []
    for g in groups:
        for r in g["rows"]:
            row = dict(r)
            row["group"] = g["gz"]
            out.append(row)
    return out


def result(name: str) -> dict | None:
    """按名称取一条表 16 条目"""
    for r in results():
        if r.get("n") == name or r.get("ne") == name:
            return r
    return None


def frame(kind: str = "cells"):
    """把数据摊成 DataFrame。需要 pandas。"""
    import pandas as pd

    if kind == "cells":
        return pd.DataFrame(cells())
    if kind == "defs":
        d = defs()
        return pd.DataFrame(
            [{"name": k, "object": v.get("k"), "def": v.get("d"),
              "key": v.get("t"), "sources": v.get("s", [])} for k, v in d.items()]
        )
    if kind == "tables":
        return pd.DataFrame(tables())
    if kind == "results":
        return pd.DataFrame(results())
    raise ValueError("kind 只能是 cells / defs / tables / results")
