# v1.29 结构关系与归属补全报告（2026-12-23）

对 v1.28 之后遗留的「关系只有泛 related_to、可解析定义停在 60/202」做一层定向修复：把结构关系说不清的地方改成精确类型，把能由原文明确归属的定义接到课程格。不新增表、不改数学定义、不引入第三方库，保持单文件离线。

## 1. 结构关系（+11 条，改判 7 条）

| 关系 | 方向约定 | 条数 | 内容 |
|---|---|---:|---|
| `subgroup_of` | 子群 → 母群 | 7 | C₃⊂C₆、C₃⊂D₃、C₄⊂D₄、C₆⊂D₆、D₄⊂S₄、V₄⊂A₄（正规子群）、A₄⊂S₄（偶置换子群） |
| `quotient_of` | 商代数 → 被商的代数 | 4 | 外代数 Λ(V)、对称代数 S(V)、Clifford 代数 Cl(V,q)、泛包络代数 U(g) → 张量代数 T(V) |
| `special_case_of`（带条件） | 特例 → 一般 | 1 | 外代数 Λ(V) 是 Clifford 代数在 `q ≡ 0` 时的特例（不另存 specializes_to，避免重复语义） |

- 7 条 `subgroup_of` 原先是 curated 源里的泛 `related_to`，同时纠正 3 条记反的方向（原记为母群→子群）：C₃→D₃、C₄→D₄、C₆→D₆，现统一为子群→母群。
- 数据层：`build_dataset.py` 新增 `subgroup_of` / `quotient_of` 标签；`reclassify` 支持 `provenance` 与 `flip`（翻转时同步改写标签）。`relations.schema.json` 接受两种新类型。
- 页面：`EDGE_ZH`/`EDGE_EN` 增加新标签；`edgeLabel(e, reverse)` 增加反向「包含子群 / has subgroup」「被商得 / quotiented from」；定义知识面板新增「是其子群 / 包含子群 / 是其商代数 / 有商代数」四组；局部关系图把它们并入绿色「结构」类别与图例。

## 2. 归属补全（+7 条 part_of，+10 个可解析定义）

带证据句的 `part_of`（`provenance: curated:v1.29`）：

| 定义 | 课程格 | 依据 |
|---|---|---|
| `def_012` 矩阵 | `b_linalg` 线性代数 | 线性变换与矩阵表示 |
| `def_022` 幂级数 | `b_calc` 极限·导数·积分·级数 | 级数与收敛判别 |
| `def_003` 空间中的点 | `b_vec3` 空间解析几何 | 空间直角坐标系 |
| `def_006` 直线 | `b_vec3` 空间解析几何 | 平面与直线方程 |
| `def_007` 平面 | `b_vec3` 空间解析几何 | 平面与直线方程 |
| `def_099` sin 与 cos | `g_trig` 三角函数 | 诱导公式、图像变换 |
| `def_161` 牛顿–莱布尼茨微积分 | `b_calc` 极限·导数·积分·级数 | 微积分主干 |

连带的 `requires_closure` 收益：`def_023` 级数反演、`def_120` ₂F₁ 超几何（依赖幂级数归属）和 `def_192` 矩阵代数（依赖矩阵归属）现在都可以解析。

| 指标 | v1.28 | v1.29 |
|---|---:|---:|
| 已确认关系 | 484 | **496**（+7 part_of、+1 special_case_of、+4 quotient_of；7 条 related_to → subgroup_of） |
| `part_of` | 29 | 36 |
| `special_case_of` | 29 | 30 |
| `subgroup_of` / `quotient_of` | 0 / 0 | 7 / 4 |
| `related_to` | 202 | 195 |
| 可解析定义 | 60 / 202 | **70 / 202** |
| 无路径定义 | 142 | **132** |
| 孤立节点 | 0 | 0 |

## 3. 实测（无头 Chrome，单文件版）

| 用例 | 结果 |
|---|---|
| 页面标题 / 页眉计数 | `数学地图 · v1.29`，已确认关系 496 |
| `KM.S.edges` 统计 | confirmed 496：subgroup 7 / quotient 4 / part_of 36 / special_case 30 |
| `def_012` 路径 | `complete`，6 格，末步 `b_linalg` |
| `def_022` / `def_161` 路径 | `complete`，9 格，末步 `b_calc` |
| `def_099` 路径 | `complete`，7 格，末步 `g_trig` |
| `def_023` / `def_120` / `def_192` | `complete`，9 / 9 / 6 格，概念步骤 1 |
| 多目标 `["b_linalg","b_prob"]` | `complete`，16 格 |
| `def_194` 知识面板 | 显示「有商代数」4 组（外/对称/Clifford/包络代数） |
| `def_195` 知识面板 | 显示「是其商代数 → 张量代数」与「所推广的上位概念 → Clifford 代数」 |
| 反向标签 | `subgroup_of` 反向 =「包含子群」；`quotient_of` 反向 =「被商得」 |
| 英文模式学习路径 | 标题 `Personalised learning path`，面板 CJK 0 |
| 异常/控制台错误 | 0 |

## 4. 验证

| 检查 | 结果 |
|---|---|
| `python -m unittest discover -s tests` | 35 项通过（新增 `test_v129_structural_relations`） |
| `python sync_defs.py --check` | 202/202 |
| `node verify_closure.js` | PASS |
| `audit_demos.js`（单文件） | 159 演示 0 异常 0 空白 |
| `audit_canvas_en.js`（单文件） | 672 条画布文本 CJK 0 |
| `audit_129.js`（单文件） | 全部符合，0 异常 |

## 5. 遗留

- 132 个定义仍无路径：多为研究级对象（代数几何、代数叠、导出范畴、同调与层等），尚无通向课程格的 `requires` 链；不强行归属。
- `subgroup_of` 只覆盖有限群的 7 条例子；同构 `isomorphic_to`、正规性 `normal_subgroup_of`、一般同态等尚未单列（必要时用 `condition`/`evidence` 表达）。
- 未 push / 未建 GitHub Release / Zenodo / 新版本数据包之外的上传。
