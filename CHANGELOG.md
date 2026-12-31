# Changelog

## 许可变更说明

| 版本 | 代码许可 | 内容许可 | 说明 |
|---|---|---|---|
| v1.5 | **MIT**（当时声明，仓库尚无 LICENSE 文件） | CC BY-SA 4.0 | 已按 MIT 分发的副本，仍适用 MIT |
| v1.6 起 | **AGPL-3.0-or-later** | CC BY-SA 4.0 | 仓库加入 `LICENSE`，`LICENSES.md` 说明分层 |
| 数据（全部版本） | — | CC BY 4.0 | `data/*.json` 与 `mathmap/` 中的数据 |

**协议不能追溯。** v1.5 发布时声明 MIT，那些副本保持 MIT；从 v1.6 起的版本才适用 AGPL。

## Zenodo 编号对照

| 版本 | Zenodo 记录 | DOI |
|---|---|---|
| v1.5.1 | 24246637 | 10.5281/zenodo.24246637 |
| v1.6 | 24247939 | 10.5281/zenodo.24247939 |
| v1.7 | 24249778 | 10.5281/zenodo.24249778 |
| v1.8 | 24295473 | 10.5281/zenodo.24295473 |
| v1.9 | 24310667 | 10.5281/zenodo.24310667 |
| v1.10 | 24410732 | 10.5281/zenodo.24410732 |
| v1.11 | 24969887 | 10.5281/zenodo.24969887 |
| v1.12 | 24970358 | 10.5281/zenodo.24970358 |
| v1.13 | 24976557 | 10.5281/zenodo.24976557 |
| v1.14 | 24990362 | 10.5281/zenodo.24990362 |
| v1.15 | 25376504 | 10.5281/zenodo.25376504 |
| v1.16 | 25400517 | 10.5281/zenodo.25400517 |
| v1.17 | 25437810 | 10.5281/zenodo.25437810 |
| v1.18 | 25478503 | 10.5281/zenodo.25478503 |
| v1.19 | 25487551 | 10.5281/zenodo.25487551 |
| v1.20 | 25494549 | 10.5281/zenodo.25494549 |
| v1.21 | 25495851 | 10.5281/zenodo.25495851 |
| v1.22 | 25508388（挂在独立概念 24238704；v1.22 的条目另记在 v1.43 行） | 10.5281/zenodo.25508388 |
| v1.43 | 25508347 | 10.5281/zenodo.25508347 |
| v1.23 | 未上传（本版本新增 264 节点 / 117 关系 / 数据导出；待确认后再生成 Release） | — |
| v1.24 / v1.24.1 | 未上传 | — |
| v1.25 / v1.26 / v1.27 / v1.28 / v1.29 / v1.30 / v1.31 / v1.32 / v1.33 / v1.34 / v1.35 / v1.36 / v1.37 / v1.38 / v1.39 / v1.40 / v1.41 / v1.42 | 未上传（待确认） | — |

概念 DOI（永远指向最新版）：**10.5281/zenodo.24246636**

> 注：v1.22 另有一条记录 `25508388` 挂在独立概念 `24238704` 下（GitHub Release webhook 自动归档产生，与官方概念链并行）；官方链上的 v1.22 条目未单独保留，v1.43 起恢复手动归档（`release.py` / API）并暂停了 webhook 防重复。

GitHub 上的 Release `v1.5` 对应的是 Zenodo 的 **v1.5.1**——原始 v1.5 记录当时被删除，
后以 v1.5.1 重建，编号差一个 `.1` 是这个原因。

## 版本

## 版本

### v1.43 · 2026-12-30 F 项：给无课程格归属的定义补证据边 + 标「归属域」

承接 v1.29/v1.31/v1.32 的遗留（128 条 `no_home` 定义，`plan_learning_path` 返回 `status:no_home`）：

- **`relations_curated.json` 加 14 条带证据的 `part_of`**（`provenance: curated:v1.43`，每条一句 evidence，`review_status: human_reviewed`）：`def_083 d=1` / `def_084 d=2` → `j_func`；`def_087 n=1,d=1` → `s_letter`；`def_088` → `b_linsys`；`def_089` → `b_vec3`；`def_090` → `b_linsys`；`def_096 𝔽 换域` → `b_real`；`def_097 σ 改符号·Δ 变号` → `g_cplx`；`def_098 σ 改符号·一次项` → `j_quad`；`def_100 σ 改符号·二次型符号差` → `b_linalg`；`def_105 ax+b` → `j_func`；`def_138 系数=多项式系数` → `g_seq`；`def_002 R² 的元素` → `s_coord`；`def_038 紧致二次曲面` → `b_vec3`。全部先查过无同对冲突、不产生环。
- **口径变化**：可解析定义 **88 → 102 / 216**（`no_home` **128 → 114**）；`part_of` **39 → 53**；已确认关系 **525 → 539**；`search.json` edges 532 → 546。
- **其余 114 条加 `sc` 归属域**（`defs.json` 每条定义、schema 增 `sc` 枚举；`search.json` 节点带 `sc`；`get_concept` 返回 `scope`）：`table2` 13、`table3` 16、`table5` 11、`table6` 9、`table9` 24、`table15` 3、`research` 38 —— 这些是地图其他表的格子或研究级对象（结构序 / 几何序 / 群论序 / 物理序），本就不是 24 个课程格所授内容，**不硬造课程格归属**。
- **页面**：定义节点无课程格归属时，节点面板多一节「归属域（不在 24 个课程格）」写明它属于哪张表；学习路径 `no_home` 警告附一句归属域说明；`renderKp` 等不动。
- **工具**：`get_concept` 增加可选字段 `scope`（`table2`…`research`）；`mcp_server.py` 说明数字改 539。
- **测试**：unittest **128 项通过**（新增 `test_v143_course_cell_homes_and_scope_labels`：14 条边带 evidence、逐条 `_home_cells` 命中预期格、剩余 114 条只带允许的 7 种 sc、sc 只出现在无归属定义上、`get_concept` 暴露 scope）；`sync_defs --check` 216/216；`verify_closure` PASS。
- **无头**：单文件 `数学地图_v1.43.html`（2603 KB）0 异常；`KM.path('def_105')` complete（`via: confirmed:part_of`，home `j_func`，steps `s_frac → s_letter → s_coord → j_func`）；`KM.path('def_201')` 仍 `no_home` 且提示含归属域；`def_201` 节点面板出现「归属域（不在 24 个课程格）／表 15 · 封装代数」；`def_105` 面板「所在课程格：一次与二次函数」。
- **已发布（2026-12-31）**：push `main` → CI 通过（`data` + `pages`）；GitHub Release `v1.43`（附件 `math-map_v1.43.zip` + `math-map_v1.43_single.html`）；Zenodo DOI **10.5281/zenodo.25508347**（挂在官方概念 10.5281/zenodo.24246636 下）；线上 Pages 已是 v1.43。

## 版本

### v1.42 · 2026-12-30 考研考纲层做深：试卷结构 · 分值权重 · 不考清单 · 常见题型 · 补课链

v1.40 的考研层只有「卷别 → 章 → 考点 → 本科知识点」；v1.42 把一张卷子该有的信息补全，并把「从哪补起」算出来。

- **`kaoyan._meta.paper`**：150 分 / 180 分钟；单项选择题 10 题 × 5 分 = 50 分 · 填空题 6 题 × 5 分 = 30 分 · 解答题 6 题 = 70 分（三类卷题型结构相同）。
- **每卷 `weights` + `excluded` + `excluded_note`**：数一 高数 56 / 线代 22 / 概率 22；数二 高数 78 / 线代 22（不考概率论）；数三 高数 56 / 线代 22 / 概率 22。数学二不考向量代数与空间解析几何、方向导数与梯度、三重积分、曲线积分与曲面积分、无穷级数（含傅里叶级数）、概率论与数理统计、差分方程；数学三不考向量代数与空间解析几何、三重积分、曲线积分与曲面积分、傅里叶级数（备注：数三考差分方程与微积分经济应用、不考假设检验）；数学一范围最全，只不考差分方程。
- **每章 `qtypes`（常见题型）**：15 章各 3 条，如「求极限（等价无穷小 / 洛必达）」「中值定理证明题」「交换积分次序」「求特征值与特征向量」等。
- **页面 `renderKy`（`#kyBox`）**：顶部试卷结构条、三卷切换、科目权重徽章、`本卷不考` 清单、每章常见题型一行；末尾新增 **补课链** —— 把本卷所有章节的 `kp` 沿先修边做闭包、排除已直接挂载的知识点，按小学 / 初中 / 高中 / 本科分组列出按钮（点开对应课程格），并按先修边拓扑层级排序。实测：数一 31 个、数二 27 个、数三 33 个（与独立计算一致）；v1.40 只有 42 个跳转按钮，v1.42 为 97 个。
- **工具层**：`get_knowledge_point{kaoyan}` 的返回增加 `paper`，每章增加 `qtypes`。
- **schema**：`knowledge.schema.json` 的 `kaoyan` 增 `paper`、`weights`、`excluded`、`excluded_note`、`qtypes`。
- **测试**：unittest **127 项通过**（+`test_kaoyan_v142_structure`：试卷结构分段求和 150、三卷权重和为 100、数二不含概率、数二排除无穷级数 / 数三排除傅里叶级数、每章 qtypes 非空、三卷补课链 31/27/33 与数据一致）；`sync_defs --check` 216/216；`verify_closure` PASS。
- **无头**：单文件 `数学地图_v1.42.html`（2593 KB）0 异常；三卷切换：章数 15/10/14，权重条 56-22-22 / 78-22 / 56-22-22，补课链 31/27/33；截图确认补课链按四学段分组的按钮排版正常。
- **一处修正**：补课链初版闭包没排除「已直接挂载」的知识点（数一显示 55 个），改为 `!direct[pre]` 后 31 个；首次替换 `renderKy` 时按字符串 `index` 匹配到前面的同名片段把页面截短，已 `git checkout` 还原后改为按行号边界替换（净 +89/-4 行）。
- 未 push / Release / Zenodo。

## 版本

### v1.41 · 2026-12-30 知识点卡片正文 MathML + 隐式曲线误差修复 + 诊断 125 题

- **`renderKp` 正文接入 MathML**：`point`、例题 `q/steps/answer`、送分题 `q/opts/a/explain`、`source` 走 `MM_MATH.rich()`（无 `mathml.js` 时退回 `esc()`）；新增 `kpf()`。1914 条文本字段里 925 条含公式（分式 `3/5`、`1/2`、`b ≠ 0`…），逐条验证无中文被吞进 `<math>`。
- **隐式曲线误差修复**：`fitting-lab.html` 与 `fit-engine.js` 的 `errorOf()` 原先 `var d = g > 1e-9 ? Math.abs(f.F(PTS[i])) / g : 0`——`g` 是 `grad()` 返回的 `{x, y}` 对象，与数字比较恒 `false`，隐式曲线（圆锥曲线、一般三次）误差永远是 0；改为 `Math.hypot(g.x, g.y)`。实测噪声椭圆 rmse 0.0042 → 0.0170 → 0.0355 随噪声递增，完美椭圆 ≈1e-4。新增 2 项回归测试（`tests/test_mathml.py` 的 `FitEngineRegressionTests`）。
- **诊断题库 125 题**：补 `g_mat#4`（「部分教材为选学」，题号 高中-25，答案 C）；`__QS` 与 `__ITEMS` 均为 125，itemId 覆盖 125 个 item 一一对应；页面注释 124→125。
- **测试**：unittest 126 项通过（122→126）；`sync_defs --check` 216/216；`verify_closure` PASS；单文件 `数学地图_v1.41.html` 重建，无头 Chrome 8 格抽检 0 异常（卡片内 `<math>` 数 b_calc 20→149、g_cplx 16→89）。
- 未 push / Release / Zenodo。

## 版本

### v1.40 · 2026-12-28 全学段知识点层（24 格 125 条）+ 考研考纲对照 + 其余三页接入 MathML

小学 6 格 30 条 → **初中 6 格 30 条 + 高中 6 格 31 条 + 本科 6 格 34 条 + 考研考纲对照层**，每格每个条目都有一张可展开的知识点卡片（要点 / 公式 / 先修 / 经典例题 / 两题送分题），并在课程地图下方新增「考研数学考纲对照」面板；variations / fitting-lab / diagnose 三页的公式也改为 MathML。

- **`data/knowledge.json` v1.40：125 条知识点覆盖全部 24 格**（`kp_<格>_<i>` 与 `cells.json:items[i]` 一一对应，每格条目数=卡片数）。初中（人教版七–九年级：实数、一元二次方程、勾股定理、一次/二次函数、二元一次方程组、频率与概率 30 条）、高中（人教版必修/选择性必修：复数、数列、圆锥曲线、三角函数、矩阵与行列式、分布列与期望 31 条）、本科（同济《高等数学》/《线性代数》、浙大《概率论与数理统计》：实数完备、线性方程组解的结构、空间解析几何、极限导数积分级数 ODE、线性代数、概率统计 34 条）；每条：一句话 `point`、`formula`、显式先修 `pre`（全层 178 条边，含跨学段，如 j_real ← s_frac、b_linalg ← g_mat）、一道分步 `example`、两道 `drills`（125 填空 + 125 选择，均带 `a` 与一句 `explain`，只收单步/直接套公式的送分题）、教材出处。
- **考研考纲对照层 `kaoyan`（`knowledge.json` 顶层键，不新增课程格）**：3 张卷（数一 / 数二 / 数三）× 15 章（高等数学 7 章、线性代数 4 章、概率统计 4 章），每章列 `topics` 考点、`kp` 对应的本科知识点 id、一句 `note` 与 1 道 `drill` 送分题；`not_exam` 标出不在统考大纲内的数学系打底知识点（实数完备 5 条）。`build_dataset.py` 校验全部 `kp` 引用存在；`kp_data.js` 带上 `kaoyan`。
- **页面**：`renderKp` 对任意格都渲染（原来只小学 6 格）；课程地图视图下方新增 `#kyBox`「考研数学考纲对照」面板——数一 / 数二 / 数三 三个切换按钮、每章列出考点与可点击跳转的知识点按钮（点了打开对应课程格弹窗）、每章送分题答案默认收起；英文模式整段标「Chinese only」。
- **工具层**：`get_knowledge_point` 新增 `kaoyan` 参数（`all` / `math1` / `math2` / `math3` / 章 id，如 `ky_hl_4`），旧参数不变；`get_knowledge_point` 对全部 24 格可用；`get_concept` 的 `knowledge_point_count` 对本科格不再为 0（如 b_calc → 7）。MCP / HTTP 自动带出新参数。
- **其余三页接入 MathML（统一）**：`variations.html`（1998 个形态块的公式、母式种子、错法表的 es/ew/ef、诊断问答）、`fitting-lab.html`（方程框 `eqbox` 的多行 expr、傅里叶复数圆行 `fxline`）、`diagnose.html`（题干与选项走 `MM_MATH.rich`，退回 `<sup>` 兜底）；三页都引入 `mathml.js` 与同一套 `math.mm` 样式（仍禁写 CSS `display`）；`tools_cfg.json` 的独立包 deps 加上 `mathml.js`。`index.html` 无公式，未动。
- **`mathml.js` v1.40**：① 字符集补 ASCII `-` `?` `'`（诊断题库 `(2 + i)(3 - i) = ?`、`f'(e)` 不再被切碎）② ASCII 别名 `sqrt(...)`→√、`pi`→π、`oo`/`infty`→∞、`int_/iint_/iiint_/oint_/sum_/prod_`→∫∑∏、`->`→→、`<=` `>=`→≤ ≥；③ 行式矩阵 `[[a, b], [c, d]]` 与 `det[[…],[…]]` 出 `mtable`；④ 修复 `split()` 丢掉中文前尾随空格（「把 0 到 1」不再变「把 0到 1」）。
- **修掉的内容错误**：j_sys_1 的 y 值 2→1（3x+y=7, x+y=3 ⇒ x=2,y=1）；j_pyth_2 面积拼补代数式改为 `2ab + (a² − 2ab + b²)`；j_real_0 措辞「理数」→「有理数」。
- **测试**：unittest **122 项通过**（`test_knowledge` 14：全 24 格覆盖/125 条/考研层 3 卷 15 章与引用完整/数学二不出现在概率章；`test_mathml` 11 未回归；`test_tools` 17 的 Q68 改为本科 b_calc 7 条、错误信封用例改越界 `item_index: 99`）；`sync_defs --check` 216/216；`verify_closure` PASS。
- **无头验收**：单文件 `数学地图_v1.40.html`（2585 KB，0 异常）：抽检 j_quad/j_prob/g_conic/g_cplx/b_calc/b_linalg/b_prob/b_real 八格知识点卡 `shown=true`（6/5/6/5/7/6/6/5 张，注：g_conic 6 条、j_quad 5 条等），每格都有 `<math>`（fraction 如 b_calc 12 个 `mfrac`）；考研面板 3 按钮 / 15 章 / 42 个跳转按钮 / 15 道送分题，数二切换 10 章，点击 b_calc 按钮弹出「极限 · 导数 · 积分 · 级数」7 张卡；variations 1998 形态里 1554 个含 `<math>`、601 个 `mfrac`、`[0-9]/[0-9]` 斜杠平铺 0；fitting-lab 点表行 eqbox 出 2 个 `<math>`；diagnose 题干 `解 2x² − 3x − 2 = 0` 为 MathML；159 演示 0 异常 0 空白；英文画布文本 672 条 CJK 0；556 组路径 + 8 检索与 v1.39 输出全等。
- **边界**：考研考纲层以 2026 版大纲框架整理（「具体年份以当年大纲为准」）；本科 b_real 的 5 条不在统考大纲内（已在 `not_exam` 标出）；诊断题库仍 124 题（诊断题≠知识点卡片），页面文案的知识点计数改 125。
- 未 push / Release / Zenodo。

### v1.39 · 2026-12-28 期刊式公式排版：MathML + STIX Two 字体

公式不再是斜杠平铺的纯文本：分数上下堆叠、根号带上横线、积分与求和的上下限放在正上正下、矩阵带括号，字体统一为 STIX Two。

- **新增 `mathml.js`（零依赖）**：把项目里的纯文本/Unicode 公式解析为 MathML。`mfrac` 上下堆叠（含嵌套，如 1/(2+1/(2+…))）、`msqrt` 根号线上横、`munderover`/`munder`/`mover` 让 ∫ ∬ ∭ ∑ ∏ 与 lim 的上下限真正排在符号上下、`msup`/`msub`/`msubsup`、`mover accent` 加横线（x̄）与帽（x̂）、`mtable` 矩阵 `[a b; c d]`；函数名（sin、det、rank、nullity…）正体、变量斜体。另含 `split()` 在中文/英文正文里识别行内公式（遇到英文虚词、填空下划线、残缺片段不硬排）。
- **字体**：`assets/fonts/` 放 STIX Two Math（子集 155 KB）、STIX Two Text（正体 24 KB、斜体 15 KB），OFL 1.1（`LICENSES.md` 新增字体行）；`math-map.html` 以 `@font-face` 声明（占位符 `/*__font-face__*/` 等），样式里所有数学字体栈改为 STIX 优先；`variations.html` / `fitting-lab.html` / `diagnose.html` / `index.html` 同步声明共享字体；`build_single.py` 把三个字体以 base64 data URI 内联（单文件 2467 KB，仍离线）。
- **接入点**：`setMath()`/`texify()` 改走 MathML；课程格公式框、等价变形 `eqv`、知识点公式（`kp-formula`）、定义前两层（一句话/为什么）、严格定义、关键结论、能力与限制、含数学符号的标题，全部经 `MM_MATH` 渲染。
- **实测修复**：①`display` 不能写在 `<math>` 或子元素上（Chrome 的 MathML 布局会被打回块级、符号竖排）②`d/dx ∫…` 的积分不能落进分母 ③`lim_{h→0} (f(a+h)−f(a))/h` 的 lim 放在分式前面 ④英文正文里 `is δ>0` 会被并进公式，用虚词表阻止 ⑤`⋯` 等省略号补进字符集 ⑥纯英文名（Maxwell · Navier–Stokes、Scheme）不被误排成公式。
- **测试**：新增 `tests/test_mathml.py` 11 项（分数/上下限/矩阵/上标/微分算子/中英文切分/`rich()` 转义/297 条语料公式全通/字体子集与随包/页面接线/单文件内联）；unittest 110 → 121 项。无头 Chrome 验收：j_quad 公式出 `mfrac`+`msqrt`、b_calc 出 `munderover`、知识点 7 处 `math`、0 异常；556 路径 + 8 检索与工具层 0 差异；159 演示 0 异常；英文画布 CJK 0。
- **版本**：全部 1.39；`localStorage` 键 `mm_path_v139`；数据包换 `math-map-data-v1.39.zip`（并删除遗留的 v1.37 / v1.38 zip）；未 push / Release / Zenodo。
- 数据口径不变：216 定义 / 278 节点 / 525 关系 / 114 候选 / 24 格 / 125 items / 30 知识点。

### v1.38 · 2026-12-28 知识点层（小学 6 格 30 条）：要点 · 公式 · 先修 · 经典例题 · 送分题

从「课程格只有 5 个条目名」进到「每个条目是一条知识点，带要点、公式、先修、一道分步例题、两道送分题，并在页面卡片里直接可读」。按用户定的标准：人教版、英文模式只标「仅中文」、先做小学 6 格。

- **`data/knowledge.json`（新）**：30 个知识点覆盖小学 6 格（`s_frac` `s_letter` `s_area` `s_prop` `s_coord` `s_stat`；每格 5 条，`kp_<格>_<i>` 与 `cells.json:items[i]` 一一对应）。每条：一句话 `point`、`formula`、显式先修 `pre`（33 条边，含跨格，如 数轴上的位置 ← 自然数/分数；坐标系 ← 分数的数轴），一道经典 `example`（`q` + 分步 `steps` + `answer`），两道送分 `drills`（30 填空 + 30 选择，均带 `a` 与一句 `explain`），`source` 标人教章节。送分题只收单步或直接套公式，不收中难题。
- **构建硬校验 `validate_knowledge()`**：每条 item 恰一个知识点、文本与 `cells.json` 一致、ID 稳定、选择题选项合法、先修存在且无环、被覆盖格全条目覆盖；任何一条不满足 `build_dataset.py` 直接失败。同时生成 `kp_data.js`（`window.MM_KP`）、镜像进 `mathmap/data/knowledge.json`、写进数据包与 `data_audit.json`、新增 `data/schema/knowledge.schema.json`（schema 8 → 9）。
- **页面**：`openModal` 在条目下方渲染 `#mKp`「知识点 · 经典例题 · 送分题（N 条）」；每条是折叠卡片：序号 + 条目名，展开见 要点 / 公式 / 先修（可点跳转并展开对应条目）/ 经典例题（题干 + 有序步骤 + 答案）/ 送分题 ×2（答案默认 `display:none`，点「查看答案」展开）；无知识点层的格隐藏该区；英文模式保留中文内容并注明「只有中文版」。`renderKp` 自包含（局部 `esc`），有 Node 沙箱测试断言 6 格各 5 卡、各 10 题、答案默认隐藏、无注入。
- **工具第 9 个 `get_knowledge_point`**：`cell`（整格）/ `cell+item_index`（单条）/ `point_id` / `ref`（知识点 ID 或课程格引用）；`pre` 用 `kp_*`；未知/越界/无知识点层 `not_found`，非法参数 `invalid_argument`；英文模式 `language_note` 标注仅中文。`get_concept` 取课程格增 `knowledge_point_count` / `knowledge_point_ids`。MCP / HTTP 自动暴露 9 个工具（`--selftest` 计数 9，`tools/list` 与 `list_tools()` 全等）。
- **测试**：新增 `tests/test_knowledge.py` 13 项（数据对齐、例题/送分题完整性、先修无环与跨格、包函数、镜像与数据包、`kp_data.js` 同步、工具契约与错误、英文说明、`get_concept` 计数、页面接线、Node 沙箱渲染）；MCP/HTTP/tools 测试由 8 工具改为 9；基准 63 → 70 问（Q64–Q70 覆盖整格/单条/point_id/中文名/越界/未知）；unittest 97 → 110 全过。
- **版本**：页面、`build_dataset.py`、`CITATION.cff`、`pyproject.toml`、`tools_cfg.json`、`mathmap/__init__.py`、数据 `_meta.version`、测试全部 1.38；`localStorage` 键 `mm_path_v138`；数据包换 `math-map-data-v1.38.zip`（v1.37 zip 删除）；未 push / Release / Zenodo。
- 数据口径不变：216 定义 / 278 节点 / 525 关系 / 114 候选；24 格 / 125 items（`cells.json` 未改）。

### v1.37 · 2026-12-28 真实 MCP 调用逼出的两处修复：歧义覆盖 · 部分目标泄漏

在 WorkBuddy 里真正用上 math-map MCP（用户已信任，8 个工具 `data_version: 1.36` 实测通过）后，两个问题只有在真实调用里才暴露出来：

- **歧义覆盖不全（`mathmap/tools.py::_resolve`）**：原实现按「ID → 旧键 → 中文名 → 英文名 → 别名」逐阶段短路，`get_concept{勾股定理}` 命中旧键 `def_067` 就停，警告只列 `res_001`，漏了同名课程格 `j_pyth`。改为：主节点仍取第一个命中阶段（页面与工具开同一个节点），但 `alternatives` 取**所有阶段**的精确匹配并集并按节点顺序排列。实测：`勾股定理` → `def_067` + `["j_pyth","res_001"]`（消息写「3 个节点」）；`欧几里得几何` → `def_159` + `["def_042"]`；`euclidean geometry` → `def_042` + `["def_159"]`；`RH` → `def_118` + `["res_015"]`；`Pythagorean theorem` → `res_001` + `["def_067"]`。
- **partial 目标概念链泄漏（`mathmap/__init__.py` 与 `math-map.html` KM.path）**：`learning_path(["b_calc","def_201"])` 的 `status=partial`、`omitted_goals=[def_201]` 正确，但 `concept_steps` 仍含 6 个导出代数几何概念（def_189/028/027/186/199/201），等于把「已忽略」的目标塞进计划。改为只从解析到课程格的目标生成 concepts / concept_steps；partial 计划只剩 3 个课程格，`concepts` 9 个全是 b_calc 的。纯 no_home 目标保留提示性 `concepts`（不转步骤）。页面与 Python 结果一致（Node 沙箱比对）。
- **测试**：`tests/test_tools.py` 增加三节点歧义断言（alternatives 含 `j_pyth`、`data.alternatives`、消息含「3 个节点」）；`tests/test_data.py` 增加 partial 不泄漏断言（`def_201`/`def_189` 不在 concepts、plan 只含 steps ∪ concept_steps）；基准 Q53 alternatives 改为 `["j_pyth","res_001"]`；unittest 97 项全过。
- **版本**：全部升至 1.37；`localStorage` 键 `mm_path_v137`；数据包 `math-map-data-v1.37.zip`；未 push / Release / Zenodo。

### v1.36 · 2026-12-24 一行配置接入任意 MCP 客户端：按文件路径从任意目录启动

v1.34/35 的服务器此前只能用 `python -m mathmap.mcp_server`（需要 `cwd` 在仓库或先 `pip install`）；而 MCP 客户端配置实际指向一个脚本文件。v1.36 这一版把启动方式修成「贴一行配置就能用」：

- **`mathmap/mcp_server.py`、`mathmap/http_server.py`**：包内相对导入失败时（直接运行文件，无父包上下文），把仓库根加入 `sys.path` 再以 `mathmap` 包导入；任意工作目录启动均可。`python -m mathmap.mcp_server`、`python -m mathmap.http_server`、`--selftest`、`--help` 行为不变。
- **验证**：`tests/test_mcp.py` / `tests/test_http.py` 各加 `test_launches_by_file_path_from_any_working_directory`（临时空目录为 cwd 直接跑脚本，握手 8 工具、`--selftest` 通过）；unittest 95 → 97 项全过。
- **本机真实接入**：`~/.workbuddy/mcp.json`（与 `quantclass` 并列，先备份为 `mcp.json.bak.20261224`）加入由绝对路径 Python 解释器 + 脚本路径组成的 `math-map` 条目；官方 `@modelcontextprotocol/sdk` 读取该条目原样启动并连通（`getServerVersion` math-map 1.36，8 工具，中文参数路径 `complete`）。WorkBuddy 自身需重启或在连接器页批准后生效。
- **真实提问走查**（SDK 客户端模拟）：`plan_learning_path{线性同构, 高中}` → 2 课程格 + 2 概念并带 `requires_closure` 警告；`search_concepts{勾股定理}` → 3 个同名节点且类型不同；`get_concept{勾股定理}` → `def_067` + `ambiguous` 警告 `alternatives:["res_001"]`；`get_concept{量子纠缠}` → `isError:true / not_found`；`plan_learning_path{def_201}` → `status:no_home` + `no_home` 警告、`isError:false`；`find_connection{def_012→def_197}` → 3 步 `def_012→b_linalg→def_011→def_197`；`get_visualization{def_215}` → 2 个演示；英文提问 → 英文步骤名。
- **版本**：全部升至 1.36（页面、`build_dataset.py`、`CITATION.cff`、`pyproject.toml`、`tools_cfg.json`、`mathmap/__init__.py`、数据 `_meta.version`、测试）；`localStorage` 键 `mm_path_v136`；数据包换 `math-map-data-v1.36.zip`（v1.35 zip 删除）；未 push / Release / Zenodo。

### v1.35 · 2026-12-24 MCP Streamable HTTP 传输：让远端 AI 平台能调用 · 托管防护

在 v1.34 stdio 服务器旁加 MCP 的 **Streamable HTTP** 传输（无状态单端点形态），不改任何数学内容与工具语义，纯标准库：

- **`mathmap/http_server.py`（新）**：`POST /mcp` 收 JSON-RPC 2.0（`application/json` 回复；通知或纯响应体回 `202` 空正文；批量数组逐元素回复），`GET`/`DELETE` 回 `405` 且 `Allow: POST`（不提供服务端发起的 SSE 流、无会话可删），`GET /healthz` 公开探针（服务名 / 版本 / 传输 / 工具数）。复用 `mcp_server.handle_message`，因此 HTTP 与 stdio 的工具信封逐字节一致（测试比对）。
- **托管防护**：默认绑 `127.0.0.1`；非回环 `--host` 且无 token 时启动失败（退出码 2）；`--token` 或 `MATHMAP_HTTP_TOKEN` 启用 Bearer 校验（除 `/healthz` 外全部端点，失败 `401` + `WWW-Authenticate: Bearer`）；回环绑定时 `Host` 必须指向本机回环（否则 `403`，防 DNS rebinding）；`Origin` 仅本机来源或 `--allow-origin` 白名单内接受，并在响应里回显 CORS 头 + `OPTIONS` 预检 `204`；`MCP-Protocol-Version` 若出现必须受支持（否则 `400`）；`Content-Type` 必须 `application/json`（`415`）；`Accept` 必须接受 JSON 或 SSE（`406`）；请求体上限 1 MiB（`413`）；`Transfer-Encoding: chunked` 支持（官方 TS SDK 发 chunked）。请求体先读完再判权限/路径，避免 keep-alive 连接残留字节被当成下一条请求行（真实 SDK 冒烟中遇到并修复）。
- **命令行**：`python -m mathmap.http_server [--host 127.0.0.1] [--port 8765] [--token T] [--allow-origin URL ...] [--selftest]`；启动后在 stdout 打印一行 JSON（`listening` / `port` / `version` / `token_required`），请求日志只写 stderr。
- **互通验证**：官方 `@modelcontextprotocol/sdk` 1.32.3 的 `StreamableHTTPClientTransport` 连接本服务器：无 token `401`、带 token 握手成功、8 工具、中文参数 `高中` 路径返回 `complete`，`量子纠缠` → `isError:true/not_found`、`勾股定理` → `ambiguous` 非错误、`def_201` → `no_home` 非错误。SDK 客户端会先发 `protocolVersion: 2025-11-25`，服务器按 v1.34 协商逻辑回落到 `2025-06-18`，SDK 接受。
- **测试**：新增 `tests/test_http.py` 25 项（健康检查、初始化字段与版本回落、通知 202、tools/list 与 list_tools() 全等、中文往返、8 工具全量、领域错误 vs 协议错误、未知方法/工具、批量、空批量、GET/DELETE 405、未知路径 404、尾斜杠与 `charset` 参数、Content-Type/Accept 校验、协议头校验、Host/Origin 拒绝与回显、白名单、Bearer 全端点、chunked 请求体、超限 413、12 路并发、HTTP↔stdio 信封逐字节相等、`--selftest`、`--help`、非回环无 token 拒绝启动）；unittest 70 → 95 项。
- **版本**：页面标题/页眉/页脚/Issue、`build_dataset.py`、`CITATION.cff`、`pyproject.toml`、`tools_cfg.json`、`mathmap/__init__.py`、数据 `_meta.version`、测试断言全部 1.35；`localStorage` 键 `mm_path_v135`；数据包换 `math-map-data-v1.35.zip`（v1.34 zip 删除）；未 push / Release / Zenodo。

### v1.34 · 2026-12-24 MCP stdio 服务器：8 个工具接入任意 AI 客户端

在 v1.33 工具层之上加一层协议适配，不改任何数学内容、不新增定义 / 关系 / 数据表，仍零依赖：

- **`mathmap/mcp_server.py`（新）**：纯标准库的 MCP（Model Context Protocol）服务器，stdio 传输（一行一条 JSON-RPC 2.0，UTF-8，不嵌换行），只把 JSON-RPC 写 stdout、诊断写 stderr。方法：`initialize`（协议版本协商 `2025-06-18` / `2025-03-26` / `2024-11-05`，不支持时回落最新并回显；`capabilities.tools = {listChanged:false}`；`serverInfo = {name:"math-map", title:"Math Map", version}`；中文使用说明 `instructions`，提示优先用永久 ID、必须展示警告）、`notifications/initialized`（不回复）、`ping`、`tools/list`、`tools/call`。
- **工具原样暴露**：8 个工具名、说明与 `inputSchema` 逐字取自 `mathmap.tools.list_tools()`；`tools/call` 返回单个 `text` 内容块（格式化 JSON 信封）。领域错误（`not_found` / `invalid_argument`）按 MCP 约定作为工具结果返回 `isError:true`；协议级错误用 JSON-RPC 码（`-32700` 解析 / `-32600` 非法请求 / `-32601` 未知方法 / `-32602` 未知工具或参数非对象）；通知（无 `id`）不回复；批量数组逐元素回复（含通知时只回请求项）。
- **命令行**：`python -m mathmap.mcp_server`（启动）、`--selftest`（进程内握手并打印工具清单与一次 `plan_learning_path` 结果）、`--help`（含客户端配置示例）。
- **Windows 编码坑（实测修复）**：真实 SDK 客户端运行时发现 Windows 的 stdio 默认 ANSI 代码页（本机 cp936），中文参数 `高中` 到服务器变成乱码导致 `invalid_argument`；`serve()` 现在在读写前把 stdin/stdout `reconfigure(encoding="utf-8")`，并加回归测试（`PYTHONIOENCODING=cp1252` 强制 ANSI 下仍正确）。
- **客户端配置**：`{"mcpServers": {"math-map": {"command": "python", "args": ["-m", "mathmap.mcp_server"], "cwd": "<仓库路径>"}}}`。
- **测试**：新增 `tests/test_mcp.py` 15 项——以子进程走真实 stdio：握手字段、版本协商（旧版回显 / 未知回落）、ping、`tools/list` 与 `list_tools()` 全等、8 个工具逐个 `tools/call` 结果、领域错误与协议错误的分界、非对象 arguments、未知方法/工具/缺 name/params 非对象、通知不回复、坏 JSON 后仍存活、`jsonrpc` 非 2.0 / 缺 method、stdout 只含 JSON-RPC、批量数组与空数组、`--selftest`、`--help`。unittest 55 → 70 项。
- **互通冒烟**：在临时目录安装官方 `@modelcontextprotocol/sdk` 1.32.3 作为真实 MCP Client 连接本服务器（不进仓库依赖），完成 initialize → tools/list → tools/call 往返。
- **版本**：页面标题/页眉/页脚/Issue 预填、`build_dataset.py`、`CITATION.cff`、`pyproject.toml`、`tools_cfg.json`、`mathmap/__init__.py`、数据 `_meta.version`、测试断言全部 1.34；`localStorage` 键 `mm_path_v134`；数据包换 `math-map-data-v1.34.zip`（v1.33 zip 删除）；未 push / Release / Zenodo。

### v1.33 · 2026-12-24 工具层：8 个只读接口 · 统一信封 · 63 问基准 · 跨端一致性

打磨「别人怎么用」：不新增定义/课程格/关系，把已有的数据与查询能力收成一个 AI 与外部程序可直接调用的只读工具层。

- **`mathmap/tools.py`（新）**：8 个工具——`search_concepts`、`get_concept`、`get_prerequisites`、`get_dependents`、`get_relations`、`find_connection`、`plan_learning_path`、`get_visualization`；每次调用返回同一个信封 `{ok, tool, data_version, data, warnings, error}`，错误不抛异常（`unknown_tool` / `invalid_argument` / `not_found`）；`list_tools()` 导出说明与 JSON Schema 参数；`python -m mathmap.tools` 提供命令行（`--list`、`--key value` 或单个 JSON 对象；`ok=false` 退出码 1，用法错误退出码 2）。
- **契约**：每条关系带 `edge_id` / `provenance` / `evidence` / `review_status`；同名歧义返回主节点 + `ambiguous` 警告（含 `alternatives`，可用 `type` 指定）；无课程格归属的目标返回 `status: "no_home"` + `no_home` 警告，不猜路径；无演示返回 `no_visualization`；无匹配返回 `no_match`；连接缺口返回 `no_connection`；多目标部分成功返回 `partial_goals` + `omitted_goals`；未知 `known` 节点/学段返回 `invalid_argument` / `not_found`。
- **英文镜像**：`build_dataset.py` 新增 `data/english.json`（24 课程格 + 216 定义的英文陈述、分层、条目、说明，由 `i18n.js` / `defs_en.js` / `layers_en.js` 汇总）及 `mathmap/data/english.json` 镜像；英文模式用它，无英文来源的字段列入 `fallback_fields`；纳入 `math-map-data.zip` 与 manifest。
- **跨端一致性修复**：页面 `KM.search` 的同分排序改为码点比较（去掉 `localeCompare` 的区域差异）、`conceptOrder` 的定义邻接表排序并去重。在 Node 沙箱中直接执行页面 `KM` 代码与工具层比对：固定 34 条查询的搜索结果全等；278 个节点 × 3 个已知学段（none / 高中 / 本科）共 834 组学习路径的 `ok/status/steps/concept_steps/plan/concepts/via/home` 全等（修复前有 62 处概念序、4 处概念步骤差异）。
- **基准与测试**：`tests/tool_benchmark.json` 63 个真实用户问题（8 个工具全覆盖 + 正常、歧义、未知概念、路径缺失、部分成功、无匹配、非法参数、连接缺口）；新增 `tests/test_tools.py` 17 项（信封形状、16 类错误、不污染缓存、63 问、英文镜像、关系证据、先修/后继互逆、连接对称、路径自洽、演示不编造、歧义与 `type` 覆盖、跨端一致性、CLI 退出码）；unittest 38 → 55 项。测试中的跨端比对用 Node 直接执行 `math-map.html` 内的 `KM` 代码（不启浏览器）。
- **版本**：全部升至 1.33（`build_dataset.py`、`mathmap/__init__.py`、`pyproject.toml`、`CITATION.cff`、`tools_cfg.json`、页面标题/页眉/页脚/Issue 预填、候选说明、数据 `_meta.version`、测试）；`localStorage` 键 `mm_path_v133`；`data_audit.json` 的候选说明修正为真实的 104 转正 / 7 暂缓 / 3 退回。数据包换为 `math-map-data-v1.33.zip`（v1.32 zip 删除）。
- **未改**：定义 216、课程格 24、成果 38、表 16、节点 278、关系 525、候选 114（104 / 7 / 3）均不变；未 push / Release / Zenodo。

### v1.32 · 2026-12-23 线性空间基础概念层

按 v1.31 收尾提出的方向，补齐线性代数此前缺失的九个基础概念，并让存量定义接到这些概念上（不新增课程格、不改既有数学定义与界面结构）：

- **新增定义** `def_208`–`def_216`：向量空间、线性子空间、线性组合、张成空间、线性无关、基、维数、线性映射、线性同构；每条含中文字段 `k/d/t/s/e/w/l` + 英文 `MM_DEFS` / `MM_LAYERS` 三层 + 检索别名（`vector space`、`subspace`、`basis`、`dimension`、`linear map`、`isomorphism` 等）。
- **43 条 `curated:v1.32` 关系**：新定义内部先修链（子空间/组合/映射→向量空间，张成→组合，无关→组合，基→无关+张成，维数→基，同构→映射，映射→映射 `def_204`）；11 个存量定义补线性先修（矩阵→线性映射+基，泛函/算子→向量空间+映射+线性映射，李代数→向量空间，三阶/四阶张量→线性映射，线性方程组解的结构→线性映射+维数，线性代数→向量空间+线性映射，一次型→线性映射，矩阵代数→线性映射，群代数→群+向量空间+基，张量代数→向量空间+线性映射，对称代数→基+线性映射，Clifford 代数→向量空间，包络代数→线性映射，A∞-代数→向量空间+线性映射）；`part_of` 向量空间→线性代数。
- **候选关系**：新增定义触发的 36 条候选逐条复核——33 条转正（32 `requires` + 1 `part_of`，均与已确认 curated 边对应）、3 条退回（`cand:0079` 平面上的点→向量空间、`cand:0112`/`cand:0113` 线性同构→线性组合/线性无关）；候选池 78→114（104 转正 / 7 暂缓 / 3 退回）。`build_dataset.candidates` 改为保持已分配 ID（旧 78 条仍 `cand:0001`–`cand:0078`，新 36 条为 `cand:0079`–`cand:0114`），并按候选 ID 输出，避免新增定义导致旧 ID 漂移。`search.json` 不再收录 rejected 候选。
- **计数**：定义 207→216、节点 269→278、已确认关系 482→525、`requires` 129→171、`part_of` 38→39、`related_to` 173、`search.json` 483→532、别名 182 节点/621 词→191 节点/661 词；`ids.json` next.definition 217；可解析定义 75→88 / 216（128 个仍无路径）。孤立节点 0，`requires` 无环。
- **页面与条目**：`sync_defs.py` 把 9 条补入 DEF6 与 DEF_LAYER；`defs_en.js` / `layers_en.js` 追加 9 条；页眉/搜索说明计数改 216 定义 / 278 节点 / 525 关系；面板候选说明更新为 114 条（104 转正、7 暂缓、3 退回）；`localStorage` 键 `mm_path_v132`。
- **验证**：38 项 unittest 通过（新增 `test_v132_linear_space_layer`，更新基线计数、候选裁定、别名/搜索计数与一条概念路径测试为已知 `b_linalg + j_func`）；`sync_defs.py --check` 216/216；`verify_closure.js` PASS；待跑单文件构建与无头浏览器验收。

### v1.31 · 2026-12-23 五个基础定义：关系 · 映射 · 群 · 同态 · 群作用

按 v1.30 收尾提出的方向，补齐基础概念层里此前完全缺失的五个概念（不新增课程格、不改既有数学定义）：

- **新增定义** `def_203`–`def_207`：关系（二元关系、等价关系与划分、商集）、映射（单射 / 满射 / 双射、复合）、群（公理、Abel 群、Lagrange 定理）、同态（核、像、第一同构定理）、群作用（轨道、稳定子、轨道—稳定子定理、Burnside 引理）。每条含中文字段 `k/d/t/s/e/w/l` + 英文 `MM_DEFS` / `MM_LAYERS` 三层 + 别名。
- **关系**：6 条 curated:v1.31——`part_of` 关系→s_prop、映射→j_func；`special_case_of` 一次与二次函数→映射；`requires` 群→映射、同态→群、群作用→群。五个新定义全部可生成学习路径（如 `def_206` = 4 格 + 群 + 同态）。
- **数据与检索**：`defs` 202→207、`nodes` 264→269、`relations` 476→482、`search.json` 483→489、`aliases` 177 节点/581 词 → 182 节点/621 词；`ids.json` next.definition 208；`candidates` 保持 78（刻意避免新增条目触发候选抽取）。
- **页面与条目**：`sync_defs.py` 把 5 条补入 DEF6 与 DEF_LAYER；`defs_en.js` / `layers_en.js` 追加 5 条；页眉/搜索说明计数改 207 定义 / 269 节点。
- **验证**：37 项 unittest 通过（新增 `test_v131_foundational_concepts`）；`sync_defs.py --check` 207/207；`verify_closure.js` PASS；待跑单文件验收与演示回归。
### v1.30 · 2026-12-23 关系卫生：related_to 无序对去重 + 两条改型

接 v1.29，只做数据清理与一致性，不新增课程格/定义/表、不改数学定义：

- **去重规则**：`build_dataset.py` 第 6 步——`related_to` 语义上无方向，同一无序对最多保留一条（保留先出现者，目前均为 curated:v1.26 边）；若同一无序对已被任何具体关系覆盖（含方向相反），删掉泛边。共删 20 条（11 条 A↔B 重复 + 9 条被具体关系覆盖），未删任何具体关系，孤立节点仍 0。
- **计数**：`relations.json` **496 → 476**；`related_to` 195 → **173**；`applies_to` 0 → 1；`instance_of` 4 → 5；`review_status: human_reviewed` 366；`search.json` 483 条边；`data_audit.json` 同步。
- **两条精细化**：`def_047 辛几何 → def_056 相空间轨道` 改判 `applies_to`；`def_133 黎曼面模空间 M_g → def_132 代数叠` 改判 `instance_of`（`curated:v1.30`）。
- **测试**：新增 `test_v130_relation_hygiene`；更新基线计数断言；**36 项通过**。`sync_defs.py --check` 202/202、`verify_closure.js` PASS。
- 版本 1.30：页面标题/页眉/页脚、`CITATION.cff`、`pyproject.toml`、`tools_cfg.json`、`mathmap/__init__.py`、`build_dataset.py`、数据 `_meta.version`、测试；`localStorage` 键 `mm_path_v130`。

### v1.29 · 2026-12-23 结构关系（subgroup_of / quotient_of）与 10 个新可解析定义

在 v1.28 学习路径之上，按「先建立关系的数学语义规范，再扩规模」的思路只做一层：带证据地细化结构关系、把能确定归属的定义接进课程格。仍不新增表、不改数学定义、不引入第三方库、离线可用。

- **两种结构关系加入词表与数据**：
  - `subgroup_of`（子群 → 母群）7 条：`C₃ ⊂ C₆`、`C₃ ⊂ D₃`、`C₄ ⊂ D₄`、`C₆ ⊂ D₆`、`D₄ ⊂ S₄`、`V₄ ⊂ A₄`（正规子群）、`A₄ ⊂ S₄`（偶置换子群）。这 7 条原是 curated 源里的泛 `related_to`，并改正 3 条被记反的方向（原记为母群→子群）。
  - `quotient_of`（商代数 → 被商的代数）4 条：`外代数 Λ(V) → 张量代数 T(V)`、`对称代数 S(V) → T(V)`、`Clifford 代数 Cl(V,q) → T(V)`、`泛包络代数 U(g) → T(g)`。
  - 一条带 `condition: "q ≡ 0"` 的 `special_case_of`：外代数是 Clifford 代数在二次型为零时的特例（注意不另存 `specializes_to`，避免重复含义）。
  - 页面 `EDGE_ZH` / `EDGE_EN` 增加 `subgroup_of`「子群」/`quotient_of`「商代数」；`edgeLabel` 增加反向「包含子群 / has subgroup」「被商得 / quotiented from」；知识面板新增「是其子群 / 包含子群」「是其商代数 / 有商代数」四组；局部关系图把两类并入绿色「结构」类别和图例。
- **10 个定义补齐 `part_of` 归属（带证据句）**：矩阵（→ 线性代数；并已另有高中矩阵与行列式初步归属）、幂级数（→ 极限·导数·积分·级数）、空间中的点 / 直线 / 平面（→ 空间解析几何）、sin 与 cos（→ 三角函数）、牛顿–莱布尼茨微积分（→ 极限·导数·积分·级数）。幂级数归属使 `级数反演`、`₂F₁ 超几何` 经 `requires_closure` 可解析，`矩阵代数` 也随之可解析：可解析定义 **60 → 70 / 202**，无路径定义 142 → **132**。
- **数据层与契约**：`build_dataset.py` 的 `RELATION_LABELS` / `relations.schema.json` 增加 `subgroup_of`、`quotient_of`；`reclassify` 支持 `provenance` 与 `flip`（方向翻转时同步刷新标签）。`relations.json` **496 条**（+12），`search.json` 503 条（+12），孤立节点仍 **0**；`data_audit.json` 同步计数。`data/export/README.md` 口径更新。
- **版本**：页面标题/页眉/页脚/Issue 预填 `v1.29`，`CITATION.cff`、`pyproject.toml`、`tools_cfg.json`、`mathmap/__init__.py`（`__version__`）、`build_dataset.py`、数据 `_meta.version`、测试全部升至 1.29；`localStorage` 键改 `mm_path_v129`。
- **验证**：`python -m unittest discover -s tests` **35 项通过**（新增 `test_v129_structural_relations`：结构关系计数、方向、旧泛边清除、新可解析定义、132 个无路径定义）；`sync_defs.py --check` 202/202；`node verify_closure.js` PASS（三性质全 PASS）；待跑：单文件构建与无头浏览器验收。

### v1.28 · 2026-12-23 学习路径修复：已掌握截断 · 概念层进入计划 · 多目标状态

按对上轮实测三项问题的诊断，修学习路径算法本身，不新增表、不改数学定义：

- **已掌握截断上游先修**：`learning_path(..., prune_known=True)` 与页面 `KM.path(..., keepKnownAncestors)` 默认把已掌握课程格的全部必修先修从待学中移除，记入 `pruned`；实测 `b_calc` 已掌握由 9 步降为 0 步。页面新增开关「保留已掌握节点的上游先修」（默认关）用于查漏补缺，打开后恢复 8 步。
- **定义层概念进入计划**：`_concept_steps`（Python）/ `conceptSteps`（页面）把未被覆盖的定义列为概念步骤，排在课程格之后；已学课程格（含已掌握/前置学段）承载的概念及其 `requires` 闭包视为已覆盖。`def_197` 计划结尾为「矩阵 / 张量代数 / Clifford 代数」，课程格目标 `b_calc`、`b_linalg` 概念步骤为空。概念步骤可单独勾选已掌握并持久化。
- **多目标完整度**：返回 `status`（`complete`/`partial`/`no_home`）、`omitted_goals`、`plan`（含 `kind: cell|concept`）、`concept_steps`、`pruned`；`["b_calc","def_201"]` 标为 `partial` 并列出 `def_201`，页面显示「部分成功」。
- **Python / 页面同步**：`KM.path()` 增加 `masteredConcepts`、`keepKnownAncestors` 参数与同名字段；`localStorage` 键改为 `mm_path_v128`（含 `concepts` 列表）；概念步骤蓝底样式 `.km-step.concept`。
- **测试与验证**：34 项 unittest 通过（新增 `test_v128_path_truncation_and_concept_layer`）；`sync_defs.py --check` 202/202；`verify_closure.js` PASS；159 个演示回归 0 异常/0 空白；英文画布 CJK 0；无头 Chrome `audit_128.js`：`b_calc` 已掌握 9→0 步且 pruned 8、开关恢复 8 步、`def_197` 4 格+2 概念、12→11 概念、部分成功、英文无 CJK、0 异常。

### v1.27 · 2026-12-23 个性化学习路径（多目标 · 定义级概念 · 本机掌握记录）

在 v1.24 单目标、仅课程格的学习路径上，按 v1.27 路线做成个性化版本，仍保持单文件离线、不加第三方库：

- **多目标**：`learning_path()` 与页面 `KM.path()` 接受目标列表；共享先修只学习一次，每步输出 `goals`（它服务哪些目标）。
- **定义级概念与归属闭包**：新增 `_direct_home` / `_requires_ancestors` / `_goal_cells`（Python）与 `directHome` / `requiresAncestors` / `goalCells`（页面）：定义目标先查已确认 `part_of`；没有时沿已确认 `requires` 向上取所有有 `part_of` 归属的先修定义，课程格按课程顺序合并；返回 `resolved_via`（`confirmed:part_of` / `requires_closure` / `placement_reference...`）与 `definition_chain`，闭包仍为空时 `ok=false` 并给出 `no_home`，不猜。覆盖从 v1.26 的 29 个有直接归属定义扩到 60/202 个目标可解析（`def_116`、`def_197`、`def_125`、`def_129` 等）。
- **概念先修**：`concepts`（定义级，按 `requires` 拓扑序、先修在前）；`concepts_for(target)`（Python）；步骤级 `concepts` 标出该课程格承载的定义或直接先修定义。例：`def_197` Clifford 代数 → 矩阵、线性方程组解的结构、线性代数、张量代数、二次型、Clifford 代数。
- **已掌握 / 进度（本机）**：页面学习路径弹层新增 `pGoals`（目标 chips，可移除）、`pClearMastered`、每步「已掌握」勾选与已掌握列表；状态写入 `localStorage['mm_path_v127']`，只用本机，不上传；重算时已掌握格从路径中跳过并进入 `skipped`。
- **界面**：路径弹层标题「个性化学习路径」、提示说明多目标与概念先修；目标输入回车添加、自动补全；概念先修、闭合说明、目标服务标签；中文/英文全部双语（英文测试通过）；700px 以下每步勾选换行。
- **测试与接口**：`mathmap.learning_path` 向后兼容单目标字符串；新增 `concepts_for()`、`__all__` 更新；33 项 unittest（多目标、已掌握跳过、闭包、`concepts_for`、拒绝无归属目标）；`_goal_cells`、`_home_cells` 兼容包装。
- **版本**：页面标题/页眉/页脚/Issue、`CITATION.cff`、`pyproject.toml`、`tools_cfg.json`、`mathmap/__init__.py`、`build_dataset.py`、`data/*.json` 的 `_meta.version`、测试断言全部 1.27；保留 `curated:v1.26` 等历史出处标签。
- **验证**：`python -m unittest discover -s tests` 33 项通过；`sync_defs.py --check` 202/202；`node verify_closure.js` PASS；159 个演示回归 0 异常 / 0 空白；英文画布 CJK 0；无头 Chrome 实测 `def_197` 闭包 + 6 个概念、`b_calc` 勾选已掌握后 9→8 步并持久化、清空恢复 9 步、多目标 16 步 / 14 概念、`def_201` 正确拒绝、英文面板正常。

### v1.26 · 2026-12-22 关系网络复核与补全（484 条已确认关系 · 0 孤立节点）

按 v1.26 计划，把 v1.24 的 117 条已确认关系 + 78 条机器候选升级成经过复核、分类型、可追溯的知识图谱：

- **候选审核**：`data/candidate_reviews.json` 记录 78 条逐条裁定——**71 条转正**（52 条保持原类型/方向；19 条按语义改型，其中 `special_case_of` 8 条、`requires` 7 条、`recommended_before` 3 条、`instance_of` 1 条；其中 4 条同时反转方向以符合「特例 → 一般」/「实例 → 上位」约定）、**7 条暂缓**（`cand:0005/0013/0014/0017/0061/0065/0067`，均因原文需先加条件或修正表述，例如「一次型与超平面一一对应」缺「相差非零标量倍」、「《几何原本》命题 47 只用前四个公设」表述有误）。
- **旧先修改判**：7 条原 `requires` 中，6 条只反映教材编排顺序者改为 `recommended_before`（周长与面积←分数；频率与概率←统计三中心；数列←函数；一元二次←无理数；空间解析几何←圆锥曲线；线性代数←空间解析几何），1 条并列话题改为 `related_to`（实数完备性 ← 复数）；`cells.json` 的 `pre/soft` 同步为 31 / 7。
- **定义层补入精选关系**：`data/relations_curated.json`（308 条带证据句的精选关系）覆盖 202 个定义与 38 个成果：`requires`、`recommended_before`、`special_case_of`、`instance_of`、`equivalent_to`、`represented_by`、`related_to`、`part_of`（29 条同名/文本归属由候选转正）。
- **关系词表 11 类**：`requires`、`recommended_before`、`part_of`、`generalizes`、`special_case_of`、`instance_of`、`equivalent_to`、`applies_to`、`proved_by`、`represented_by`、`related_to`（再加 `result_relation` / `placement_reference` 两种原有类型）；方向约定：先修从被依赖者指向前提，`special_case_of` 从特例指向一般。所有精选/审核边带 `review_status: human_reviewed`、证据句与可选条件。
- **数据层**：`build_dataset.py` 增加 `VERSION = "1.26"`；合并逻辑做三件事——重分类旧边、按审核结果转正候选（同一对节点若已有更具体关系则用具体关系替换泛化 `related_to`；`related_to` 与具体关系不在同一对并存）、为所有新边补 `evidence`/`review_status`，重编号 `rel:0001..0484`；`search.json` 只保留未转正的候选（7 条 deferred）；`data_audit.json` 增加 `candidates_by_review`、`relations_by_provenance`、`isolated_nodes`、`deferred_candidates`、`relation_vocabulary`、`candidate_review_summary`；`candidate_reviews.json`、`relations_curated.json` 镜像进 `mathmap/data/` 与导出包。
- **图指标**：264 节点 / 484 边 / 单一连通分量 / 孤立 0（此前 199）；`requires` 126 条、`recommended_before` 10 条、`special_case_of` 29、`part_of` 29、`instance_of` 4、`equivalent_to` 2、`represented_by` 4、`related_to` 202、`result_relation` 64、`placement_reference` 14。任意一对有序节点至多一条关系。
- **前端**：`math-map.html` 知识面板按类型分组（先修、建议先修、被后续需要、特例、推广、实例、等价、表示、应用、证明、所在课程格、相关及各自反向）；局部关系图新增「特例 / 归属 / 推广 / 相关（已确认）」分类（`core`）与对应图例；学习路径与闭包只认 `requires`（建议层 `recommended_before` 不进必修闭包）；`homesOf()` 使用已确认的 `part_of`，不再显示「待复核」；候选折叠区改为「v1.26 已审核 71 条，余 7 条暂缓」。英文标签同步（`special case of` / `generalises` / `suggested prerequisite` 等）。
- **契约与文档**：`relations.schema.json`、`candidates.schema.json`、`search.schema.json` 升至 v1.26 词表；新增 `docs/AUDIT_v1.26.md`；README/CHANGELOG 更新；`CITATION.cff`、`pyproject.toml`、`tools_cfg.json`、`mathmap/__init__.py`、`data/*.json` 的 `_meta.version` 同步 1.26。
- **验证**：`python -m unittest discover -s tests` 32 项通过；`sync_defs.py --check` 202/202；`node verify_closure.js` PASS；全部 159 个演示 × 4 时间点 × 5 视口 × 滑块极值 **0 异常 / 0 空白**；英文画布 CJK 残留 0；无头 Chrome 面板/中英文标签验收通过；`python build_single.py 1.26` 生成 `数学地图_v1.26.html`（2079 KB）。

### v1.25 · 2026-12-22 全量演示审计（数学 · 绘图 · 双语画布）

按 v1.25 计划对页面全部 159 个 `D.*` 演示做系统排查：脚本驱动每个演示在 4 个时间点、5 种缩放/平移状态、每个滑块 la min/中点/max 下渲染——**0 异常、0 空白画布**；再对所有 `fillText` 做越界与中文残留扫描。修掉的是查出来的问题，不是猜的：

- **数学正确性**：
  - **卡西尼卵形线方向写反**（结构表说明、变体名、`casFam` 画布读数、`data/defs.json` 与英文译文四处）：`a > c` 是**一个**连通卵形（中间收腰不断开），`a < c` 才是**两个**分离的卵形。以 `(x²+y²)² − 2c²(x²−y²) = a⁴ − c⁴` 核验：`a=1.32, c=1` 过原点方向有解（连通），`a=0.74` 在原点处无解（两个分支）。
  - **定积分演示的求和公式错**：`n·dx·f((a+b)/2)` 把所有矩形的高度都当成同一个中点值（`n` 再大也收敛到 `(b−a)·f(中点)` 而非真积分）。改为逐块累加中点高度 × `dx`，并在读数里并列解析值 `0.26(b³−a³)/3 + 0.35(b−a)`。
  - **椭圆曲线退化阈值过宽**：`|Δ| < 0.8` 会把 `a=−3, b=2`（真结点）附近 Δ≈−0.7 的普通一支曲线标成「← 退化」；改 `< 0.05`。
  - **泰勒部分和与正态说明**：标注「低阶只在 |x|<2 / 0 附近贴合」「68.3% 是标准正态」的适用范围。
- **视觉越界**：`axes()` 的 y 轴刻度数字右对齐时，若 y 轴贴近左边界会被画出画布——左侧空位不足 34px 时改放 y 轴右侧。tL0a 左端刻度因此不再被裁。
- **英文模式画布中文归零**：演示直接 `ctx.fillText` 的中文不经 DOM，旧的 `MM_STR` 逐串字典盖不全，而且缺「带数字的模板」。新增 `cvEn()`（`txt()` 与两处直接 `fillText` 接入）：整串先查 `MM_STR`，再按数字折叠成 `#` 查模板（如 `a = #　b = #　Δ = #　一支` → `a = #　b = #　Δ = #　one branch`），运行时把 `#` 还原成实际数字。新增 `data/_canvas_en.json`（72 条模板/整串译文），`data/merge_strings.py` 合并进 `mm_strings.js`（合并时丢弃含换行的历史脏键 173 条——多行代码片段被当成整段文案，占了 59 KB）。全部演示 × 滑块极端下英文模式画布 CJK 字符 = **0**。
- **死代码清理**：三个演示被定义了两次（`gSpec`、`ecOne/ecCusp/ecNode` 的旧 `implCell` 版）被后面同名定义静默覆盖；`D.pyth` 未被任何数据引用（已被四个勾股变体取代）。删掉重复定义与其专属辅助函数 `implCell`、`casF`，及 `CTL.pyth` 滑块项。剩 159 个唯一演示，全部被引用且可画。
- **不改数学内容**：24 课程格 · 202 定义 · 16 表 · 38 成果 · 264 节点不变；`sync_defs.py --check` 202/202（双纽线 t/l 同步）、32 项 unittest、`verify_closure.js` 通过。
- 版本 1.25：页面标题/页眉/页脚/Issue 预填、`CITATION.cff`、`pyproject.toml`、`tools_cfg.json`、`mathmap/__init__.py`、`build_dataset.py`、数据 `_meta.version`、`tests/test_data.py`。

### v1.24.1 · 2026-12-22 绘图勘误：ODE 圆点回到高亮解曲线上 + 无界曲线随视口延伸

- **ODE 解曲线（表 1 微分行）**：方向场 y′ = x − y 的五条解曲线是 y = x − 1 + C·e⁻ˣ（C = −1.7, −0.85, 0, 0.85, 1.7），中间高亮（橙红）那条是 **C = 0 的特解 y = x − 1**（恰好是直线）。旧代码圆点用 `px − 1 + 0.05·e^(−px)`（C = 0.05 的未画出曲线），偏移最大约 0.11 单位（≈ 7–11 px），看起来浮在红线外。改为 `HOT_C = 0`，圆点严格沿高亮曲线运动。此缺陷自 v1.5 初始提交起存在。
- **四次方程（及同类无界曲线）**：原先 `plotE` 只在固定 x 区间采样（四次方程 −2.2…2.2，五次方程 −1.7…1.7，三次方程 −2.4…2.4，二次函数 −2.2…4.2），缩小或横向平移后曲线会在半空「断头」；`mkView` 也不暴露中心。新增 `v.cx / v.cy` 与 `plotEView(ctx, v, f, …)`：横坐标按当前视口宽度 × 1.5、以视口中心为中心取样，曲线始终延伸到画布之外。用于四次方程、五次方程、三次方程、二次函数，以及同样无界的直線族（一元一次 `linearfn`、`twolines`、`line`）。
- 版本：`math-map.html` 标题/页眉/页脚/Issue 预填 v1.24.1；`CITATION.cff`、`pyproject.toml`、`tools_cfg.json`、`mathmap/__init__.py`、`build_dataset.py`（数据 `_meta.version`）、`examples/` 同步 1.24.1；数据文件由 `python build_dataset.py` 重新生成（仅版本号字符串变化，节点/关系/候选数字不变）；重新生成 `data/export/math-map-data-v1.24.1.zip` 与单文件 `../数学地图_v1.24.1.html`。

### v1.24 · 2026-12-22 知识使用层：统一搜索、节点面板、学习路径、局部关系图、候选关系审计

按 2026-12-22「下一步 v1.24–v1.29」建议，先做 ①–⑥ 六步（不改 16 张表、不扩充数学内容、不重画界面骨架；页面结构是原布局上加面板）：

- **统一离线搜索**：`build_dataset.py` 生成 `data/search.json`（264 节点 / 195 边 / 14 落点）并镜像为 `search_data.js`（单文件版内联）；`math-map.html` 的 `buildSearch()` 重写为使用统一索引——中英文名、永久 ID、别名、缩写、希腊字母（ζ→zeta、ω→omega）、NFKC 下标（S₄→s4）、空格 AND 分词；结果按 课程格 / 定义 / 成果 分组，标出命中层（名称 / 别名 / 说明），支持 `↑ ↓ Enter Esc` 与 `Ctrl K`。删除旧的 DOM 抓取搜索。
- **别名登记表**：新增 `data/aliases.json`（177 个节点、581 个检索别名：同义、缩写如 RH/FLT/FTC/CH、符号如 ζ、∇、特征值与特征向量等），并入 `nodes.json` 的 `aliases` 字段与搜索结果。
- **所有节点双语显示名**：新增 `data/names_en.json` 补齐 49 条定义英文名；原来 `nodes.json` 的 4 条 `name_en` 为空、另有 5 条与成果同名而误抓了「关键结论」当名字的问题一并修正（定义英文名只来自 i18n/`mm_strings`/人工补充表，绝不取 `d`/`t`）。
- **知识点详情面板**：弹窗内新增 `#mKnowHead` / `#mKnow`。课程格：必修先修、建议先修、直接后继、被列为建议先修、本格涉及的定义（候选，待复核）；定义：所在课程格（候选）、落点指向它的结果；成果：落点（含同名歧义另一候选）、相关成果；底部单列「候选关系 · 机器提取，尚未确认」（含状态、置信度、机器提示、出处字段），以及「复制节点链接」「关系图」「学习路径」。旧 `renderPre()` 保留为兜底。
- **成果落点按 ID 打开**：表 16 的「打开地图格」改走 `KM.openPlacement()`：12 条指向定义键的落点直接打开那个定义（不再按标题模糊搜课程格）；2 条同名歧义（勾股定理、微积分基本定理）打开数据登记的节点，并在面板顶部说明 + 给出另一个同名节点的直链；`jumpTo()` 改为先精确匹配课程格 ID、再 `KM.resolve`。
- **节点链接统一为永久 ID**：弹窗地址栏写入 `#c/<课程格id>` / `#d/<def_NNN>`；`openNode()` 兼容旧 `#d/<名字>`、`#r/<名字>`，`showResult()` 同时接受 `res_NNN` 与源码键；复制链接给出 `#d/def_118` 形式的绝对 URL。
- **学习路径**：纯本地有向图算法（必修先修闭包 + 按课程顺序的 Kahn 拓扑排序），目标可为课程格 / 定义 / 成果 / 英文名 / 别名；已知范围可选 零基础 / 小学 / 初中 / 高中 / 本科；定义与成果的目标经 `part_of` 候选归属解析并明确提示「待复核」；无归属课程格（如 `def_116` 傅里叶级数、`res_006` 格罗滕迪克概型）返回 `ok=false`、说明原因并给出相邻提示，不硬造路径；建议先修单独列出，`include_soft` 可并入。`mathmap` 包同名 API 已对齐（`learning_path()`）。
- **局部关系图**：弹窗内「关系图」和表 16 每行的「关系图」按钮打开 `#gOvl`（原生 Canvas 2D）：以节点为中心 1–2 层，三类边开关（先修 / 成果 / 候选），虚线区分建议与候选，箭头分色，点击节点换中心、悬停显示边标签，右侧栏列出已确认与候选邻接，一键返回；390px 下自动改为单列。
- **候选关系层**：`build_dataset.py` 从既有字段/正文提取 78 条候选并写入 `data/candidates.json`（附原文 `evidence.quote`、`confidence`、`review_status: pending`）：29 条 `part_of`（定义 → 课程格，精确/包含匹配，`extracted`）、49 条 `related_to`（定义正文提及另一条定义，`proposed`；关键词只作 `suggested_type` 提示）。**不并入 `relations.json`**，`data_audit.json` 新增 `candidates_by_type/status/confidence`、`graph_audit`（已确认孤立 199 → 含候选 121；重复 ID / 无效目标 / 自环均为 0）与 `pending_human_review`。
- **数据契约与导出**：新增 `data/schema/candidates.schema.json`、`search.schema.json`（共 8 份 Schema）；`relations.schema.json` 扩展允许 `part_of / related_to` 等候选词表与 `review_status` 取值；新增 `export/candidates.csv`；数据包 `math-map-data.zip`（v1.24）加入 `candidates.json / aliases.json / search.json / curriculum.json / candidates.csv` 与新的 SHA-256 manifest。新增 `data/curriculum.json`（学段/分支坐标，供路径排序）。
- **Python 包 1.24**：`search()` 与网页同分同序；新增 `candidates()`、`aliases()`、`neighborhood(node_id, depth, include_candidates, direction, max_nodes)`、`learning_path(target, known, include_soft)`；`export("json")` 与 `frame("candidates")`；旧 API 形状不变。
- **开发者示例**：`examples/` 新增 `learning_path.py`、`obsidian_export.py`、`anki_cards.py`、`rag_index.py`、`branch_dependencies.py` 与 `README.md`（全部只用标准库；已实际运行验证）。
- **英文模式修复**：弹窗动态文本（live 说明、等价变形的公式/说明两列、定义类型标签、出处、滑块标签、变体按钮、旋转提示、复位、诊断条）改为从 `MM_STR` + `KM.enText()` 取英文；新增 `EN_EXTRA` 补 60 余条旧标签/出处的英文。逐个打开 24 个课程格扫描英文模式弹窗：中文残留从 159 条降到 **0**；英文模式页面可见汉字 0。
- **测试/CI**：`tests/test_data.py` 32 项（新增 10 项：双语名完整性、别名可检索、搜索索引与源一致、候选未并入事实层、邻接契约、学习路径契约、Schema 与坐标文件等）；`verify_closure.js`、`sync_defs.py --check` 通过；`.github/workflows/data.yml` 仍为构建一致性 + 单测 + 闭包检查（`search_data.js`、`results_data.js` 由 `build_dataset.py` 生成，避免漂移）。
- **版本**：页面标题/页眉/页脚 `v1.24`，`pyproject.toml`、`CITATION.cff`、`tools_cfg.json`、`mathmap/__init__.py` 同步 1.24；`build_single.py` 内联 `search_data.js`；未推送 GitHub、未动 Zenodo 草稿。

### v1.23 · 2026-12-22 稳定知识身份 + 独立关系层 + 数据规范与自动检查（不加新表、不删内容）

按 2026-12-22 接续的八项数据基线工作执行；不改页面布局，不改数学分类，不生成未经确认的关系：

- **永久知识身份**：新增 `data/ids.json` 登记 264 个节点（24 课程格原地保留短 id，202 定义 `def_001`–`def_202`，38 成果 `res_001`–`res_038`）；`cells.json`、`defs.json`、`results.json` 每条记录增加 `id`，原来的名字键和展示字段不动。`build_dataset.py` 追加新节点时只分配下一个空闲编号，不重排已有 id。
- **独立关系层**：新增 `data/relations.json`，117 条有向边从现有字段逐条抽取——39 条先修（36 必修 + 3 建议）、64 条成果关系（已标双向对）、14 条落点指向。每条带 `id / from / to / type / label_zh / label_en / provenance`，没有新增数学断言。
- **审计**：`data/data_audit.json` 保留基线计数、两处同名落点歧义（勾股定理、微积分基本定理）和十二条指向定义而旧 `jumpTo()` 只搜索课程格的落点。
- **数据规范**：`data/schema/` 增加 6 份 JSON Schema 2020-12 契约（课程格、定义、成果、表、节点、关系）。
- **开放导出**：`data/export/` 提供 `nodes.csv`、`relations.csv`、`relations.graphml` 和自包含数据包 `math-map-data.zip`（带 SHA-256 manifest 和 README）；`mathmap` 包新增 `nodes()` / `relations()` / `get()` / `search()` / `prerequisites()` / `successors()` / `export()`，旧的 `cells()` / `defs()` / `results()` 形状兼容。
- **自动检查**：新增 `tests/test_data.py`（22 项标准库 unittest）和 `.github/workflows/data.yml`；检查 ID 唯一、边目标存在、必修图无环、包与源数据一致、导出包有效、页面 `#c/#d/#r` 路由仍在。重建派生文件与测试全部通过后提交。
- **真实值**：24 课程格、202 定义、16 张表、38 成果、264 节点、117 关系；`sync_defs.py --check` 202/202；`verify_closure.js` 通过；v1.22 的永久链接和浏览器行为未改动。

### v1.22 · 2026-12-22 知识节点永久链接 + 三条完整体验路径（不加新表、不删内容）
按 `docs/工作计划_2026-12-21.md` 路线表第二步：
- **节点深链**：课程格 `#c/<id>`（如 `#c/b_calc`）、定义 `#d/<定义键>`（如 `#d/勾股定理`）、成果 `#r/<成果名>`（如 `#r/黎曼猜想`）均可直接打开——课程格自动切所在视图、滚动并弹窗；定义直接弹三层解释；成果切表 16、展开并高亮该行。打开弹窗时地址栏写节点链接，关闭时回到 `window.__view` 对应的视图链接；`hashchange`（前进/后退）同步处理三类节点。
- **复制链接**：定义弹窗底部新增「复制链接」（`navigator.clipboard` + `execCommand` 回退，带「已复制 ✓」反馈）；表 16 每条成果说明底部也加「复制链接」，生成 `#r/<名称>` 的绝对 URL。中文「复制链接」/ 英文「Copy link」双语。
- **首页**：三个问题改为「三条完整体验路径」并直链节点（`math-map.html#r/黎曼猜想`、`#c/b_calc`、`variations.html`）；文案写明打开后直接落在哪一行/哪一格与复制链接方式；英文模式可见中文 0。
- **README**：新增「Three worked journeys」（黎曼猜想定位 / 微积分格的前置与解锁 / 变式图谱与诊断），说明三种永久链接与复制按钮；中文段补永久链接说明；版本 1.22。
- **版本**：`math-map.html`、`CITATION.cff`、`pyproject.toml`、`mathmap/__init__.py`、`tools_cfg.json` 同步 1.22。
- **实测**：`#c/b_calc` / `#d/勾股定理` / `#r/黎曼猜想` 三类链接正确打开；点格写入 `#c/s_frac`、关弹窗回 `#cur`；表 16 38 个复制按钮齐全；英文模式英文文案；390px 无溢出；`sync_defs --check` 202/202、`verify_closure` 通过、`mathmap` 1.22 导入正常。

### v1.21 · 2026-12-21 重新定位与入口整顿（不加新表、不删内容）
按 `docs/工作计划_2026-12-21.md` 的第一步执行，先把「别人怎么看这个项目」修好：
- **定位**：从「prerequisite graph」改为 **An interactive atlas of mathematics / 一部交互式数学地图集**——找任何一个数学概念、定理或猜想在整个体系中的位置（依赖什么、解开什么、边界在哪）。先修关系回到「地图的一种关系」的位置。
- **首页重写**（`index.html`）：一个主入口「打开地图 →」+ 离线下载 + 数据三按钮；首屏改为「三个问题」并直达 `math-map.html#t16` / `#cur` / `variations.html`；原来的四个并列模块改为「一个地图 + 三个支撑工具」，数据/贡献/版本三张卡片上移到首页；**删掉过期说明**（「四个工具页目前都是中文，英文版正在做」——实际已完成双语）；修掉 footer 的 `Code: MIT` 与 AGPL-3.0 冲突（现为 AGPL-3.0-or-later + CC BY-SA 4.0 + CC BY 4.0）；英文模式可见中文清零（卡片与页脚改双语）。
- **README 重写**（英为主、中文紧随）：一句话定位 → 截图 → 三个问题 → 为什么不是又一个清单 → 内容 → 三类信息分开写 → 用数据（Python / JSON 表）→ 获取与运行 → 贡献（加 ⭐ 与 Issue 引导）→ 引用（概念 DOI 单一来源）→ 许可；**v1.5–v1.20 的逐版长日志从 README 移除**（改指向 `CHANGELOG.md`）；版本号、下载与构建示例统一到 1.21（原来停在 1.19）。
- **视图深链**：`setView()` 写 `location.hash`（`#t16` / `#cur` / `#t7w` …），加载与 `hashchange` 时按 hash 切视图；首页「三个问题」因此可直达。
- **纠错入口**：定义弹窗底部加链接「这一格有错？去开 Issue →」，预填 `content.yml` 模板与格名；不打扰正文。
- **英文残留修复**：表 16 关系按钮（`rmName` 取英文名）与出处链接标签（Clay Millennium Problems / arXiv audit / alpo.ge archive）在英文模式归零；38 行逐行展开实测可见中文 0。
- **信任文件**：新增 `CODE_OF_CONDUCT.md`、`SECURITY.md`、`.github/ISSUE_TEMPLATE/{edge,content,bug}.yml + config.yml`、`.github/PULL_REQUEST_TEMPLATE.md`；`CONTRIBUTING.md` 重写（去掉「英文版正在做」「maintainer 手动同步」等过期说明，写清 `data/*.json → sync_defs.py → sync` 工作流与 4 类贡献）。
- **元信息**：`math-map.html` 与 `index.html` 补 `description / og:* / twitter:card`；`CITATION.cff` 标题改「an interactive atlas of mathematics」、版本 1.21；`pyproject.toml` 1.21 + 新描述；`tools_cfg.json` 1.21。
- 未动：16 视图 / 16 表 / 202 定义 / 171 格 / 38 条成果 不变。
- 验证：`sync_defs.py --check` 202/202、`verify_closure.js` 通过、`mathmap` 1.21 导入 24/202/16/38；首页中英 1280/390 无横向溢出、英文可见汉字 0；`#t16` / `#cur` 深链打开对应视图；弹窗纠错链接中英文正确；表 16 英文逐行展开可见中文 0。

### v1.20 · 2026-12-21 内容与信息架构整顿（不加新表、不删内容）
按外部审阅意见逐条修改（P0 严谨性 → P1 信息架构 → P2 解释体系 → P3 数据与扩充准备）：
- **P0 数学陈述修正**：勾股定理不再把「a²+b²=c²」与「x²+y²=z² 有整数解族」写成等价（改写为边界段：整数边长另开勾股数问题，是费马大定理的起点）；微积分基本定理补条件（f 连续、∫ₐᵇ f′ = f(b)−f(a) 需 f′ 连续、不定积分到常数）；数系视图与页脚不再写「第十三级不存在」——改为「再往上仍可构造代数，但可除性在 8 维到顶」并给 Hurwitz 定理补上「实赋范」限定、写明 Frobenius 只针对有限维结合代数；表 16 结尾判断整体重写（见下）；Hodge 猜想补「有理系数」边界；「任何一本……教材」类出处改为具体书名。
- **P0 表 16 核验与出处**：每行不再重复 `as_of`，页眉统一「核验截至 2026-12-21」；Hodge / 黎曼 ζ / 微积分基本定理 / 指标定理出处具体化；22 条补官方链接（Clay、arXiv、GitHub、DOI），其余仍为文本出处。
- **P1 信息架构**：页头统计墙 → **五个一级入口**（数学全景 / 数学结构 / 数学原理 / 数学边界 / 数学发现：问题 → 收纳的表），16 个表格标签原样保留并降为坐标；页脚十一段长说明拆走——操作/刻度/滑块/定义/排印收进可折叠「读图说明」，表 2·5·6·16、数系、全表对照、有限群的就地说明挂到各自视图底部；页脚只留版本、许可、引用、主页与更新日志；`as_of` 等内部字段在中文界面改为「核验截至」；表 16 / 表 15 徽章与表 16 出处链接字号提到 11.5px 下限。
- **P1 全局搜索**：覆盖三类对象——158 个格子、表 16 的 38 条成果（含落点/谁何时/出处）、表 15 与表 9 的条目及全部 202 条定义（含无格的词条，点开直接弹定义）；结果标注来源（格子 / 表 16 / 定义），中英文模式各自用对应语言索引。
- **P2 分层解释**：202 条定义全部补 **一句话理解（e）/ 为什么需要它（w）/ 能力与限制（l）**；弹窗首屏只显示前两层，第三层改名「严格定义 · 关键结论 · 能力与限制 · 出处」折叠在下一级（默认收起，每次开格重置）。中文在 `DEF_LAYER`（`sync_defs.py` 由 `data/defs.json` 生成并 `--check` 校验），英文在 `layers_en.js`（`MM_LAYERS`）。
- **P2 成果定位升级**：表 16 每条补**七个坐标**——问题归属、理解门槛、证明工具、证明门槛、历史位置、学术影响（前六项）与关系（`rel`，64 条，可点击跳转并展开目标行）；理解门槛与证明门槛分开写，结尾改为「三个坐标（在哪提出 / 用什么工具 / 改变了什么）」的读法，明确「理解门槛低不等于解决门槛低」。
- **P2 三类信息分开写**：表 7 的「结构阶数 k」、表 15 的「封装层数」、表 16 的「五档地位」、表 9 的判位均加 **本图分类** 徽章；表 7 注文「167 格定义…165 格对象、2 格映射」按 `MX` 实测改为「171 格（已画 166）中名称带映射/同态/同构/同胚的 3 格（切触同胚群、微分同胚群、双有理映射群），其余为对象、第 3 阶以上为空」；读图说明写明页面同时含 数学公认事实 / 本图分类 / 直观解释 三种性质。
- **P3 数据与扩充准备**：表 16 数据从 HTML 抽到 `data/results.json`（页面经 `results_data.js` 读取，单文件版内联）；`mathmap` 包加 `results()` / `result()` / `frame("results")`，`defs()` 带 e/w/l；版本 1.20；`build_single.py` 内联新增两个脚本。
- **双语**：数系视图（台阶、性质矩阵、四条分支、两条定理）改为 L2 双语；英文模式 16 视图可见中文 = 0。
- **验证**：16 视图切换正常；表 16 38 行 6 坐标齐全、64 个关系按钮、22 条链接、14 条深链跳转实测（t16 → cur 并弹「勾股定理」）；关系按钮点击展开目标行；搜索「黎曼」返回 4 条表 16 成果在前、「ellipse」「riemann」英文正常；弹窗首屏只显示一句话+为什么，展开后限制与出处齐备（中英文各测）；390px `docW=390` 不溢出；`sync_defs.py --check` 202/202、分层滞后 0。

### v1.19 · 2026-12-21 表 16 成果定位：定理与猜想落在哪、算哪档、是否已确立
- **新表 16「成果定位」**（第 16 个视图 `t16`，`buildT16()`）：38 条，四列「成果（谁·何时）→ 落点（哪张表·哪一格）→ 地位（五档）→ 状态（截至 as_of）」；每条 `<details>` 可展开看陈述 / 为什么重要 / 出处；14 条带 `.t16go` 深链，点了跳到对应视图并打开该格（复用 `jumpTo`）
- **分组**：A 已进教材的基石（7）· B 20 世纪攻下的世纪悬案（8）· C 千禧题仍悬（6）· D 2026 年 AI 已有论文 / 精确证书 / 外部核验的结果（12）· E 2026 年 AI 声称、核验中（5）
- **状态口径**：蓝＝已确立、棕＝悬而未决、橙＝前沿 / 声称；每条 `as_of 2026-12-21`。D 与 E 同时收录同一问题（黎曼猜想、纳维–斯托克斯、BSD）：E 组为 2026-11-20 Lean 归档、2026-09-08 Navier–Stokes、2026-12-14 比尔猜想、2026-12-19 BSD 秩猜想、722 篇批量手稿；表注写明「猜想的地位由数学界共同体确认，不由发布速度决定」
- **数字**：16 视图 · 16 表 · 202 定义 · 171 格（166 已画）不变；页眉 / 概览 / 页脚 / index / README / CITATION / `mathmap` 包（1.19、16 表）同步
- **验证**：16 视图逐个切换无异常；表 16 38 行在中文与英文模式均 0 汉字残留；390px 壳内横向滚动（`scrollWidth 860 / clientWidth 370`，页面 `docW = 390` 不溢出）；`sync_defs.py --check` 202/202
- 版本：`math-map.html` 标题 `v1.19`；`tools_cfg.json` 指向 `v1.19`

### v1.18 · 2026-12-21 压缩视图（20 → 15），信息不减少
- **去重导航**：页眉与概览不再三处重复列出全部 20 个视图名；概览按七组一句话说清（内容 1–6 / 骨架 7·8·15 / 资源 10 / 边界 11·12 / 推演 13·14）
- **标签 20 → 15**：表 7·8·15「骨架三表」、表 11·12「边界与定位」、表 13·14「方法与猜」三组合并为分组标签，组内子标签切换（`.vgrp` / `.subtabs` / `.subpane`）；三组 7 张表原样保留
- **表 9 改为判位账本**：41 KB 静态卡片（24 张，其中 20 张正文与 `DEF` 逐字重复）→ `buildT9()` 紧凑账本（组 / 候选格 / 去向 / 为什么放这儿），挂在全表对照 `#mx` 末尾；24 格仍点开弹窗读 `DEF`，不复制第二份；定义/结论此前有 4 条卡片版与 `DEF` 不一致（一阶逻辑与量词、可判定性、命题逻辑、完备性与紧致性）已回并到 `DEF`（`data/defs.json` 同步 `defs_en.js`），不丢一句
- **体量**：`math-map.html` 432,637 → 399,226 字符（-33.4 KB）；删除废弃 `.c9*` CSS 与 `#t9` 静态块
- **兼容**：`setView('t8')` 等旧叶子键仍可用（`VIEW_GROUP` 映射到所在组并切到对应子页）；`jumpTo()` 不变
- **验证**：15 视图逐个 `setView` 正常；账本 24 行全部可在 `DEF` 找到并打开弹窗；`sync_defs.py --check` 202/202 缺 0；英文模式 15 视图可见中文 0；390px 无页面级横向溢出（账本壳内滚动 640px）
- 数字：15 视图 · 15 表 · 202 定义；README / index / CITATION / CHANGELOG / `mathmap` 包（1.18）同步

### v1.17 · 2026-12-20 表 15「封装代数」+ 前沿层 status / as_of
- **新表 15 · 封装代数**（`data-view="t15"`，第 20 个视图）：把「越来越抽象的东西封装为代数」落成实体表——输入层（封装自）/ 前置 / 新乘法法则 / 阶 k（表 7）/ 封装层数，11 行：
  - E1 矩阵代数（已入课标：选修 A 类「空间向量与代数」含三阶矩阵与等距变换）· E2 群代数 · E3 张量代数 · E4 外代数 · E4′ 对称代数 · E5 Clifford 代数 · E6 包络代数 · E7 导出范畴（已进教材）；F1 A∞-代数 · F2 导出代数几何 · F3 凝聚代数（前沿 · 尚未教材化）
- **为什么不是表 2 的「L5」**：表 2 的 L/D 判据（有限次四则 + 根式 + exp/log）只筛一元函数；封装的对象是一整个层。另立表 15，并在表 2 底部加指针块（点开跳表 15）
- **前沿层**：定义条目新增 `st`（curriculum / textbook / frontier）与 `as`（as_of 日期）→ `data/defs.json` 与 `defs_en.js` 各 +11 条（191 → 202）；弹窗定义类型标签显示 `as_of`；表 15 行头有状态徽章（已入课标 / 已进教材 / 前沿 · 尚未教材化）
- **三处出处与日期**：前沿条目全部带 `as_of 2026-12-20` 与来源（Keller 2001 / Stasheff 1963；Toën–Vezzosi 2008 / Lurie 2017；Clausen–Scholze 2019）
- **修复**：切换语言时时间轴（表 6）不重绘、英文模式残留 84 处中文 → `MM_ONLANG` 补 `buildT6()`
- **联动**：`sync_defs.py` 增 `st` / `as` 字段透传（DEF6）；`mathmap` 包 202 定义 / 15 表 / 1.17；README / index / CITATION 数字同步；标题 v1.17

### v1.16 · 2026-12-19 变式图谱 + 字体 + 打包
- **改名**：变式全集 → **变式图谱**（页面 title / h1 / 导航 / 入口卡片 / README / tools_cfg / docs / 字典键；英文名仍 Variations）
- **数学字体**：六页公式与符号元素改用数学衬线栈 `"Cambria Math","STIX Two Math","Latin Modern Math","Times New Roman",serif`；正文与画布文字（math-map `txt()`、fitting-lab 6 处 ctx.font、curves）同步前置数学字体
- **非算子症状 50 → 81**（+31）：三角函数与解三角形 7 · 排列组合与二项式定理 8 · 立体几何 6 · 解析几何 6 · 概率与统计 4；页面第四节与 index 卡片口径同步「82 算子错法 + 81 非算子症状」
- **新增 `verify_closure.js`**：Node 版闭包校验（算子合法 / 链有落点 / 根唯一 + 13 算子覆盖）
- **新增 `pack_tool.py` + `tools_cfg.json`**：按工具切包（variations / fitting-lab），生成 `<tool>_v<ver>.zip`
- 修复：variations 旧链接指向不存在的 `数学地图_v0.5.html`；`math-map.html` 标题 v1.15 → v1.14 与页眉统一
- README 增「Get a copy to run or package」与「Single-tool bundles」两段
- 新增 `docs/会话开题_变式图谱.md` / `docs/会话开题_数学地图.md`（会话分工）
- 数字：母式 209 · 形态 1998 · 算子 13 · 链 66（两步 32）· 错法 82 + 81 · 学段 小学18 初中21 高中121 本科49

### v1.15 · 2026-12-18 竖屏适配

> 归档说明：2026-12-18 Zenodo 大文件上传故障（>1.24MB 返回 500），源码包拆为 3 个 part，合并方法见 README_v1.15.txt

### v1.14 · 2026-12-09（补：竖屏适配）
- 数学地图窄屏（≤700px）专项：
  - 视图标签栏 19 个按钮不再换行叠成 807px 高的墙 → 单行横向滚动 + scroll-snap
  - 搜索框原挂在 .tabs 里，标签栏一滚动会被推到 3800px 外 → 窄屏移到标签栏上方单独一行并撑满宽度（宽屏不变）
  - 表 7/10/11/12/14 的网格在窄屏按 min-content 撑破容器（417/377/490px）→ 加 .tscroll 横向滚动壳，列宽保留不挤字
  - 课程网格 7 列在 370px 里放不下（第 6 列被裁一半）→ 中文 6 列均分（24px + 6×55px），不再滚动；英文保持 92px 可滚动
  - 表头「学段 \ 分支」字号 8px → 9px
- 其余页面：
  - fitting-lab 表格 7 列列头「参数/维数/增益」在窄屏被挤成两行 → 不换行 + 略缩字号；≤400px 顶栏减间距
  - variations 吸顶导航 7 个胶囊溢出（582px）→ 缩间距 + 显示细滚动条
  - 六个页面 viewport 统一加 viewport-fit=cover + 安全区内边距
- 验证：390×844 与 360×780 双尺寸下 19 视图 docW=视口宽、0 溢出元素；1280 桌面无回归；英文模式中文残留仍 0；单文件版同样通过

### v1.14 · 2026-12-09 · 文档数字对齐
README、首页与 GitHub 简介按实测重写，全部数字只保留一套口径：
- 「166 个目录条目」→ 171 格（六张内容表），其中已画 166 格；「146 格可点开」→ 166 格
- 「eleven tables」→ 十四张表；「十一种切法」→ 十九个视图，并区分八个地图视图与十一个表视图
- 「35 家族」经核对仍成立（拟合实验室 RESULT 26 条，含分组别名共 35 个族名）
- Roadmap 按版本倒序重排，补 v1.12 / v1.13；bibtex 版本号 v1.11 → v1.14
- 英文完成度段落：删掉「旧视图还剩 155 处中文」，改为十九个视图全部英文（实测 0 残留）
- 页内「前九张表 / 八表」改为「此前的表」——总数已到十四张，相对表述会误导
- 「360KB / 36 万字符」按实际 41.1 万字符更新

### v1.13 · 2026-12-08
- 页眉副标题的数字全部按实测重算：v1.10 → v1.13，十二视图 → 十九视图，146 格 → 191 条定义 / 六张内容表 171 格（已画 166 格）
- 副标题补上元结构八张表（表 7–14）的清单；中英双段同步
- footer「全表对照」的格数从 166/71 格改为 171/166 格，与运行时 `buildMatrix()` 统计一致
- 验证：19 视图英文模式中文残留仍为 0；单文件脚本语法通过

### v1.12 · 2026-12-08
- 英文模式最后 155 处可见中文全部清零，覆盖 19 个视图（此前仅 cur 与 t9–t14 干净）
- 根因：`localize` 第一遍的块级选择器不含 `<i>/<b>`，说明段与强调词即使字典里有译文也命中不了；已把 `i,b` 加入选择器
- 新增 `data/_leftover_en.json`：127 条整段译文（28 条复用已有译文，99 条新译），`merge_strings.py` 纳入合并
- CSS 伪元素 `::before` 的「得到/失去」标签用 `html.lang-en` 覆盖为 Gain/Loss——伪元素不经过 DOM 遍历与字典
- canvas 的「每往外一层，都付出一个代价」补入字典；数字/下标变体（degree 0–8、C₃–C₁₂）一并补齐
- 验证：Chrome 无头逐视图扫描，19 视图中文节点 0；中文模式各视图内容量不变；单文件脚本 5 段语法通过

### v1.11 · 2026-12-08
- 表 9 全英文化：四个分组标题、两张卡的双语标题、24 条出处行、24 条英文定义（`defs_en.js` 补到 191 条）
- 「可判定性与判定问题」「完备性与紧致性定理」两张卡改用 `data-def` 指向原定义键，弹窗不再空白
- 页脚与图例面板（操作 / 刻度 / 数系 / 全表对照 / 有限群 / 排印 / 定义 / 滑块）双语化
- `mathmap` 包内数据补齐：定义 167 → 191 条，表 8 → 14 张
- `release.py`：提交被 pre-commit 拦下时立即停止（以前会把旧代码按新版本号上传）；归档后校验版本号；按格式而不是行号认 token；单文件版随档上传；Zenodo 文件上传统一 `application/octet-stream`
- README 的许可段落原先写「代码 MIT」，与 `LICENSE`（AGPL）冲突，已改正

### v1.10 · 2026-11-21
- 表 7（结构阶数）、表 8（遗忘方向）两张元结构表
- 表 9 候选区：逻辑、可计算性、分形、同调四支共 24 格，已逐格判位
- 表 2 的运算层级轴向下延伸出「逻辑层」，并注明该维在此失效
- 首页八表总览条
- `mathmap` Python 数据包，`release.py` 一键发版

### v1.9 · 2026-11-17
- 英文版完成：变式页 4500 条、拟合页 96 条
- 修复半句翻译、手机端英文溢出、段落重复三处结构问题

### v1.8 · 2026-11-17
- 拟合引擎：三次族、抛物线定轴、三次定拐点、κ(s) 族
- 修复圆锥曲线在半圆弧上返回 NaN
