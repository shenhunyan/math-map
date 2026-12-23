# v1.30 关系卫生与精细化报告（2026-12-23）

针对 v1.29 遗留的「related_to 泛关联多、方向重复、与具体关系重叠」，做一次纯数据清理：不改数学定义、不增减课程格、表或成果，保持单文件离线。

## 1. 做了什么

| 规则 | 处理 |
|---|---|
| `related_to` 在同一无序对上重复（A~B 与 B~A） | 保留先出现的优先序；删除后出现的一条（11 条） |
| `related_to` 的同一无序对已有任何具体关系（任一方向） | 删除泛边（9 条；未删除任何具体关系） |
| 两条泛边可精确改型 | `辛几何 → 相空间轨道` 改 `applies_to`；`黎曼面模空间 M_g → 代数叠` 改 `instance_of`（`provenance: curated:v1.30`） |

逻辑在 `build_dataset.py` 第 6 步（`related_to` 无序对去重），只作用于最终已确认边列表，不修改 `relations_curated.json` 的原始证据；`relations.json` ID 重新连续编号 `rel:0001..0476`。

## 2. 结果

| 指标 | v1.29 | v1.30 |
|---|---:|---:|
| 已确认关系 | 496 | **476**（删 20 条泛边） |
| `related_to` | 195 | **173** |
| `applies_to` | 0 | **1** |
| `instance_of` | 4 | **5** |
| 其它类型 | 不变 | 不变 |
| `review_status: human_reviewed` | 386 | 366 |
| `search.json` 边数 | 503 | 483 |
| 孤立节点 | 0 | 0 |

## 3. 验证

- `python -m unittest discover -s tests`：**36 项通过**（新增 `test_v130_relation_hygiene`：无序对唯一、不与具体关系重叠、无自环、已转正候选仍在对上、ID 连续）。
- `python sync_defs.py --check`：202/202 ×3（页面缺 / 仅页面有 / 分层解释落后均为 0）；`node verify_closure.js`：PASS。
- `audit_demos.js`：159 演示 0 异常 0 空白；`audit_canvas_en.js`：672 条文本 CJK 0。
- 无头 Chrome `audit_130.js`（单文件）：confirmed 476，related 173，dup 0，applies 1，instance 5，part 36，subgroup 7；标题 v1.30；新归属定义路径（def_012 / 022 / 099 / 161 等）全部 complete；`def_194` / `def_195` 面板结构关系正常；英文学习路径无 CJK；0 异常。

## 4. 遗留

- 173 条 `related_to` 仍是宽泛关联，后续可继续细化为 `applies_to` / `proved_by` / `instance_of` 等更精确类型；本轮只做卫生与两条改型，未大规模制造新数学断言。
- 无 push / Release / Zenodo。
