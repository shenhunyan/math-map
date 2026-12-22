# v1.26 关系网络复核与补全报告（2026-12-22）

对 v1.24 遗留的「117 条已确认关系 + 78 条机器候选」做逐条审核，并把定义层补成可用的知识图谱。
不改 16 张表骨架、不增删数学内容（24 课程格 · 202 定义 · 16 表 · 38 成果 · 264 节点不变）。

## 1. 结果总览

| 指标 | v1.25 | v1.26 | 说明 |
|---|---:|---:|---|
| 节点 | 264 | 264 | 不变 |
| 已确认关系 | 117 | **484** | 旧 117 条中 8 条改判；转正 71 条候选；新增 308 条精选定义层关系（含去重替换） |
| 机器候选 | 78 待审 | 78 全部有裁定 | 71 转正 / 7 暂缓 |
| 孤立节点 | 199（75.4%） | **0** | 264 节点在同一个连通分量 |
| 定义节点覆盖率 | 6/202（3.0%） | **202/202** | 每个定义至少一条已确认关系（v1.25 端仅 6 个定义有落点类已确认边） |
| 教材型先修（`recommended_before`） | 混在 `requires(strength=soft)` | 独立类型 10 条 | 不再进入必修闭包 |
| 人类复核边（`human_reviewed`） | 0 | **374** | 每条带 `provenance`、证据句、审核理由 |

关系词表 11 类（另有 `result_relation`、`placement_reference` 2 种原有类型）：

| 类型 | 含义 | 条数 | 方向约定 |
|---|---|---:|---|
| `requires` | 数学上必要 | 126 | 被依赖 → 前提 |
| `recommended_before` | 推荐先学（非必要） | 10 | 被依赖 → 推荐前提 |
| `special_case_of` | 特例 | 29 | 特例 → 一般 |
| `part_of` | 归属课程格 / 组成 | 29 | 定义 → 课程格 |
| `instance_of` | 实例 | 4 | 实例 → 类 |
| `equivalent_to` | 等价 | 2 | — |
| `represented_by` | 表示 | 4 | 对象 → 表示 |
| `related_to` | 相关（弱关联） | 202 | — |
| `result_relation` | 成果关系（原有） | 64 | — |
| `placement_reference` | 落点（原有） | 14 | 成果 → 节点 |

`generalizes` / `applies_to` / `proved_by` 已在 schema 预留，当前数据 0 条；反向标签由界面生成。

## 2. 78 条候选的逐条裁定

裁定表在 `data/candidate_reviews.json`（每条含 `decision` / `resolved_type` / `flip` / `rationale`）。

### 2.1 转正 71 条

| 处理 | 条数 | 说明 |
|---|---:|---|
| 原类型/方向直接转正 | 52 | 29 条 `part_of`（定义→课程格）全部转正；其余为 `related_to` |
| 改型：`related_to` → `special_case_of` | 8 | 5 条直接改型（椭圆曲线、高次曲线、三次曲面、尖点三次曲线→各自上位；椭球→二次曲面）；3 条同时翻转方向（三项式定理→多项式定理、二次型→d 次型、经典代数几何→导出代数几何） |
| 改型：`related_to` → `requires` | 7 | 级数反演→幂级数、椭圆纤维化曲面→椭圆曲线、可判定性→图灵机、停机问题→图灵机、P 与 NP→图灵机、NP 完全性→多一归约、Clifford 代数→二次型 |
| 改型：`related_to` → `recommended_before` | 3 | 二次曲面→二次型、切触几何→超平面、泰勒·傅里叶级数→三角函数 |
| 改型：`related_to` → `instance_of` | 1 | 莫比乌斯带→纤维丛与扭转（翻转方向） |

其中 `flip=true` 的 4 条（莫比乌斯带、二项式定理、二次型、导出代数几何）在写入时反转 from/to，使方向符合「特例 → 一般」或「实例 → 类」。

### 2.2 暂缓 7 条（不进入已确认层）

| 候选 | 起点 → 终点 | 暂缓原因（先修原文再加边） |
|---|---|---|
| cand:0005 | 三次型 → 三次曲面 | 「27 条直线构型在双有理等价下不变」表述有误 |
| cand:0013 | 高次曲面 → K3 曲面 | 「四次曲面就是 K3」缺光滑性等条件 |
| cand:0014 | 环面 T² → 椭圆曲线 | 赋复结构后还需基点，条件不完整 |
| cand:0017 | 射影几何 → 圆锥曲线 | 射影等价缺底域等条件 |
| cand:0061 | 一次型 → 超平面 | 「一一对应」缺相差非零标量倍的条件 |
| cand:0065 | 光滑椭圆曲线 → 椭圆曲线 | 标准定义已含非奇异，需理顺 |
| cand:0067 | 欧几里得几何 → 勾股定理 | 「证明只用前四个公设」不正确 |

这 7 条在 `search.json` 中保留为 `status` 非 confirmed 的候选边，在知识面板的「候选关系」区与局部关系图中显示为未确认线索；`data_audit.json` 的 `deferred_candidates` 列出。

### 2.3 旧 117 条中的改判（8 条）

| 边 | 旧类型 | 新类型 | 理由 |
|---|---|---|---|
| 周长与面积 → 分数与小数 | `requires` | `recommended_before` | 分数不是数学前提，只是教材先出现 |
| 频率与概率 → 统计三中心 | `requires` | `recommended_before` | 可并行 |
| 复数与复平面 → 三角函数 | `requires(soft)` | `recommended_before` | 代数定义不需要三角函数 |
| 数列 → 一次与二次函数 | `requires` | `recommended_before` | 离散函数不以函数为逻辑前提 |
| 实数完备与数系结构 → 复数与复平面 | `requires` | `related_to` | 并列话题，非先后依赖 |
| 线性代数 → 空间解析几何 | `requires(soft)` | `recommended_before` | 两种教学路径都成立 |
| 一元二次方程 → 无理数与实数 | `requires` | `recommended_before` | 基础学习只需实数运算 |
| 空间解析几何 → 圆锥曲线 | `requires(soft)` | `recommended_before` | 空间几何不依赖圆锥曲线 |

## 3. 定义层新增关系（`data/relations_curated.json`）

308 条精选关系全部带中文证据句，覆盖：基础点/线/面/超平面；曲线与曲面；几何学派；多元微积分与 PDE；复分析、级数与特殊函数；抽象代数、群论与 Galois；数理逻辑、可计算性与复杂度；分形与动力系统；同调、层与代数。每条均经过方向检查与去重：

- 同一有序对只保留一条关系：具体关系（`requires` / `special_case_of` 等）替换泛化的 `related_to`。
- `requires` 全图（含定义层）无环：脚本用 Kahn 拓扑排序检查，0 环。
- 29 条定义→课程格 `part_of` 来自候选转正；课程先修边由 `cells.json` 的 `pre`/`soft` 生成（31 / 7）。

## 4. 前端

- `math-map.html` 知识面板对定义节点按类型分组显示：前置知识（先修）、建议先修、被后续概念需要、特殊情形/特例、所推广的上位概念、进一步推广、实例、属于、等价表述、表示方式、被表示、应用方向、应用到此概念、证明工具、所在课程格、包含的定义、相关概念、被相关、建议先学它。空组不渲染。
- 局部关系图新增第 4 个已确认分类「特例 / 归属 / 推广 / 相关（`core`）」，与先修（`req`）、成果（`res`）、候选（`cand`）并列；边着色与虚线规则更新：`recommended_before` 虚线，候选虚线。
- 学习路径与 `homesOf()` 只使用已确认 `requires` / `recommended_before` / `part_of`；定义目标不再提示「待复核」。
- 中文/英文标签统一由 `EDGE_ZH` / `EDGE_EN` 与 `reverse` 逻辑生成：

| 正向 | 反向 |
|---|---|
| 先修 / prerequisite | 后续 / required by |
| 建议先修 / suggested prerequisite | 建议先于 / suggested before |
| 特殊情形 · 特例 / special case of | 推广 / generalises |
| 所推广的上位概念 / generalises | — |
| 实例 / instances | 实例 / has instance |
| 归属课程格 / part of | 包含定义 / has part |
| 表示 / represented by | 被表示 / represents |
| 应用于 / applies to | 应用到此 / applied to |
| 证明工具 / proved by | 用于证明 / proves |
| 等价 / equivalent to | 等价 / equivalent |

## 5. 验证

| 检查 | 结果 |
|---|---|
| `python -m unittest discover -s tests` | 32 项全部通过 |
| `python sync_defs.py --check` | 202/202，分层解释滞后 0 |
| `node verify_closure.js` | 母式 209 · 形态 1998 · 算子 13 · 链 66，三条性质 PASS |
| 演示回归 `audit_demos.js`（源码页 + 单文件） | 159 演示，0 异常，0 空白 |
| 英文画布 `audit_canvas_en.js` | 672 条文本，CJK 0 |
| 无头 Chrome 关系面板验收 | 484 confirmed / 7 deferred；def_011 显示「被后续概念需要 / 所推广的上位概念 / 所在课程格 / 被相关 / 建议先学它」；def_140 显示先修 + 1 条暂缓候选；b_linalg 显示必修先修 + 建议先懂；中英文标签双向正确 |
| 单文件构建 `python build_single.py 1.26` | `数学地图_v1.26.html` 2079 KB，file:// 打开无错 |

## 6. 数据文件

- `data/relations.json` — 484 条已确认边，`rel:0001..0484` 连续无重复；字段含 `type`、`provenance`、`review_status`、`evidence`、可选 `condition`。
- `data/candidate_reviews.json` — 78 条裁定。
- `data/relations_curated.json` — 308 条精选源 + 8 条改判 + 词表标签。
- `data/candidates.json` — 保留 78 条原始候选与审核状态（71 accepted / 7 deferred）。
- `data/data_audit.json` — 汇总指标与 `relation_vocabulary`。
- `data/schema/relations.schema.json` — 11+2 类词表与新增字段；`candidates.schema.json`、`search.schema.json` 同步。

## 7. 未做 / 后续

- 第 7 条暂缓候选需要改写 `defs.json` 原文后才能转正（本轮未改数学定义文本，只记录裁定理由）。
- `generalizes` / `applies_to` / `proved_by` 类型已预留，但本轮精选关系未使用（避免制造空壳类型；可后续在有明确证据时补边）。
- 78 条候选中的 2 处同名歧义（勾股定理、微积分基本定理）沿用 v1.24 的落点处理，未在本轮重新裁定。
