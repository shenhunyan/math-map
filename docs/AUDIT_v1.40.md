# v1.40 审计：全学段知识点层（24 格 125 条）+ 考研考纲对照层 + 其余三页接入 MathML

日期：2026-12-28　父版本：v1.39（`1d758e5`）

## 问题

1. 知识点卡片只覆盖小学 6 格 30 条：初中 6 格、高中 6 格、本科 6 格（高数/线代/概统）点开没有「要点 · 经典例题 · 送分题」，也没有考研数学的对照。
2. 公式排版只在 `math-map.html` 统一了：`variations.html`、`fitting-lab.html`、`diagnose.html` 的公式仍是纯文本 / `^n` 上标。

## 做法

### A. 知识点层补齐到 24 格 125 条（`data/knowledge.json`）

| 学段 | 格 | 条数 | 教材依据 |
|---|---|---|---|
| 初中 | `j_real` `j_quad` `j_pyth` `j_func` `j_sys` `j_prob` | 30 | 人教版七–九年级 |
| 高中 | `g_cplx` `g_seq` `g_conic` `g_trig` `g_mat` `g_dist` | 31 | 人教版必修 / 选择性必修 |
| 本科 | `b_real` `b_linsys` `b_vec3` `b_calc` `b_linalg` `b_prob` | 34 | 同济《高等数学》《线性代数》、浙大《概率论与数理统计》 |
| 小学（v1.38） | 6 格 | 30 | 人教版 |

每条与 v1.38 同构：`id = kp_<格>_<i>` 对齐 `cells.json:items[i]`；`point` 一句话、`formula`、显式 `pre`（全层 178 条边，含跨学段）、`example{q,steps,answer}`、两条 `drills`（fill / choice，各 125 条，单步或直接套公式）、`source`。合计 **125 条 / 250 道送分题 / 125 道经典例题**。

### B. 考研考纲对照层 `kaoyan`（`knowledge.json` 顶层键，不新增课程格）

- `_meta.exams`：数学一 / 数学二 / 数学三（各带科目与适用门类说明）。
- `chapters` 15 章：高等数学 7、线性代数 4、概率论与数理统计 4。每章 `subject / chapter / exams（哪些卷考）/ topics（考点）/ kp（本科知识点 id）/ note / drill（1 道送分题）`。
- `not_exam`：本科 `b_real` 的 5 条数学系打底知识点，不在统考大纲内，单独标出而不是藏起来。
- `build_dataset.validate_knowledge()` 新增校验：章 `id/subject/chapter` 齐全、`kp` 必须指向已存在的知识点、`drill` 三字段齐全；`kp_data.js` 带上 `kaoyan`。

### C. 页面

- `renderKp` 对任意格渲染（原来只小学 6 格）。
- 课程地图视图下方新增 `#kyBox`「考研数学考纲对照」面板：数一 / 数二 / 数三 三个切换按钮，章列表（考点、说明、可跳转的知识点按钮、答案默认收起的送分题）；点知识点按钮走 `KM.openCellById` 打开对应课程格弹窗。英文模式整段标 Chinese only。
- 计数文案 124 → 125（`math-map.html`、`index.html`、`diagnose.html`、`README.md`、`glossary.json`）。

### D. 工具层

- `get_knowledge_point`：覆盖全部 24 格；新增 `kaoyan` 参数（`all` / `math1` / `math2` / `math3` / 章 id 如 `ky_hl_4`）。未知值 `not_found`（附可选列表）。
- `get_concept`：课程格的 `knowledge_point_count` 对本科格不再为 0（`b_calc` → 7）。

### E. 统一其余三页的公式排版

- `variations.html`：接入 `mathml.js` + `math.mm` 样式；1998 个形态块（`fb` 多行按行转）、母式种子（`rich`）、错法表 es/ew/ef（`fp`）、诊断问答（`fp`）。
- `fitting-lab.html`：`eqbox` 多行 `expr` 走 `mmBlock`（逐行 `formula`）、傅里叶复数圆行 `fxline` 走 `rich`。
- `diagnose.html`：`fmtMath` 改走 `MM_MATH.rich`，没有 `mathml.js` 时退回旧的 `^n → <sup>`。
- `index.html` 无公式未动。`tools_cfg.json` 的独立包 deps 加 `mathml.js`。

### F. `mathml.js` v1.40

1. 字符集补 ASCII `-`、`?`、`'`：诊断题库 `(2 + i)(3 - i) = ?`、`f'(e)` 不再被切碎。
2. ASCII 别名：`sqrt(...)`→√、`pi`→π、`oo`/`infty`→∞、`int_/iint_/iiint_/oint_/sum_/prod_`→∫ ∬ ∭ ∮ ∑ ∏、`->`→→、`<=` `>=`→≤ ≥；`ASCII_MATH` 白名单让 `looksLikeFormula` 不把它们当英文单词。
3. 行式矩阵 `[[a, b], [c, d]]` 与 `det[[…],[…]]` 出 `mtable`（`isRowMatrix` / `parseRowMatrix`）。
4. 修 `split()` 丢尾随空格：中文前「把 0 到 1」曾被粘成「把 0到 1」。

### G. 修掉的内容错误

- `kp_j_sys_1` 送分题：3x+y=7, x+y=3 ⇒ x=2, y=**1**（原写 2 并带疑问注记）。
- `kp_j_pyth_2` 面积拼补：`2ab + (b−a)² = 2ab + a² − 2ab + b² = a² + b²`。
- `kp_j_real_0` 措辞「理数」→「有理数」。
- `kp_g_conic_4` 措辞：椭圆看分母大的项定焦点轴，双曲线看哪项系数为正定实轴。

## 实测中修掉的问题

- 扩展字符集后 `(2 + i)(3 - i) = ?` 能被切成单个公式；但 `det[[2,1],[4,3]]` 仍被 `unknownWords` 拦住 → 加 `ASCII_MATH` 白名单；`[[…],[…]]` 无 STRONG 字符 → `looksLikeFormula` 显式放行。
- `sqrt(3)` 若当函数名输出为 `<mi>√</mi>` 不带根号线 → 改为 `push('rad', '√')`，走 `msqrt`。
- `split()` 发现 v1.39 遗留 bug：`groupRun` 丢失 `chunk` 尾随空格，中文前粘字；修后 `rich()` 输出恢复「把 0 到 1」。
- 英文画布与演示回归不受 mathml 字符集扩展影响（672 条画布文本 CJK 0、159 演示 0 异常）。

## 验收

| 检查 | 结果 |
|---|---|
| unittest | **122 项通过**（`test_knowledge` 14、`test_mathml` 11、`test_data`、`test_tools` 17、`test_mcp`、`test_http`） |
| `sync_defs.py --check` | 216/216 |
| `verify_closure.js` | PASS |
| 单文件 | `数学地图_v1.40.html` 2585 KB |
| 无头 · 主页面（8 格抽检） | j_quad/j_prob/g_conic/g_cplx/b_calc/b_linalg/b_prob/b_real 卡片 `shown=true`，`details` = 5/5/6/5/7/6/6/5；每格含 `<math>`（b_calc 12 个 `mfrac`）；0 异常 |
| 无头 · 考研面板 | 3 按钮 / 15 章 / 42 个跳转按钮 / 15 道送分题；数二切换 10 章；点 b_calc 按钮 → 弹出「极限 · 导数 · 积分 · 级数」7 张卡 |
| 无头 · variations | 1998 形态中 1554 个含 `<math>`、601 个 `mfrac`、`[0-9]/[0-9]` 平铺 0、`.sseed math` 236 个；0 异常；截图确认分数上下堆叠 |
| 无头 · fitting-lab | 点表行后 `eqbox` 2 个 `<math>`（傅里叶 `∑_{k}` 上下限）；0 异常；截图确认 |
| 无头 · diagnose | `?auto=1` 题干 `解 2x² − 3x − 2 = 0` 渲染为 `<math>`（mfrac/mroot/sup）；0 异常；截图确认 |
| 演示回归 | 159 个 0 异常 0 空白 |
| 英文画布 | 672 条文本 CJK 0 |
| 跨端一致性 | 556 组路径 + 8 条检索与 v1.39 输出全等；0 异常 |
| 旧验收脚本 | audit_133 / audit_138 在 v1.40 单文件上通过（知识点 kpCount 125；英文模式有 Chinese only 提示） |

## 边界

- 考研考纲层按 2026 版统考大纲框架整理（「具体年份以当年大纲为准」）；`math2` 不考概率论、`math3` 不考假设检验已在章 `exams` 与 `note` 中体现；`b_real` 的 5 条不在统考大纲（`not_exam`）。
- 诊断题库仍 124 题（诊断题数 ≠ 知识点数）；页面文案的知识点计数已改 125。
- `variations.html` 的公式是「一个形态一格」：多行形态按行转、同一行中「（D=…, E=…）」这类带中文括号的说明由 `formula()` 自动走 `rich()` 混排。
- 学科内容：本科条目以同济/浙大常用教材章节为纲，考研层不是押题，只是考纲章节到知识点卡片的索引。

## 未上传

未 push、未建 Release / Zenodo。旧 `math-map-data-v1.39.zip` 已删，数据包换 `math-map-data-v1.40.zip`。
