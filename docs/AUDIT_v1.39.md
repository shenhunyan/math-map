# v1.39 审计：期刊式公式排版（MathML + STIX Two 字体）

日期：2026-12-28　父版本：v1.38（`a624d34`）

## 问题

公式按纯文本平铺：`x = [−b ± √(b² − 4ac)] / 2a`、`∫ₐᵇ f = F(b) − F(a)`、`x̄ = Σx / n`、`[a b; c d]`。
分数用斜杠、根号没有上横线、积分与求和上下限挤在一行、矩阵写成 `[a b; c d]`；字体在各处混用 Cambria / Times / 系统字体。

## 做法

- **`mathml.js`（新，零依赖）**：把纯文本/Unicode 公式转成 MathML。`window.MM_MATH`：
  - `formula(text)` 整条公式 → `<math class="mm disp" display="block">`；含中文的标签转入 `rich()`。
  - `rich(text)` 正文混排 → 文本 + `<math class="mm inl">`；保留 `<b>` 等 HTML 标签。
  - `split(text)` → `{math, text}` 段，供测试与工具复用。
  - 语法覆盖：`mfrac`（嵌套，如 `1/(2+1/(2+…))`）、`msqrt`（根号线）、`munderover`/`munder`/`mover`（∫ ∬ ∭ ∑ ∏ lim 上下限）、`msup`/`msub`/`msubsup`、`mover accent`（x̄、x̂）、`mtable`（`[a b; c d]`）、函数名正体 / 变量斜体、`e^{iθ}`、`aₙ`、`xᵀ`、`∂`、`∇`、`ħ`、花体 `𝒜 𝒟 𝔭`。
- **字体**：`assets/fonts/stix-two-math.woff2`（155 KB 子集）、`stix-two-text-regular.woff2`（24 KB）、`stix-two-text-italic.woff2`（15 KB）。STIX Two，SIL OFL 1.1。
  - `@font-face` 用占位符 `/*__font-face__*/`，单文件构建时替换为 base64 data URI（3 处）。
  - 全站所有数学字体栈改为 `'STIX Two Math'` / `'STIX Two Text'` 优先（含 canvas 的 `ctx.font`）。
- **接入点**：`setMath`/`texify` → MathML；课程格公式框、等价变形、知识点公式、定义前两层、严格定义、关键结论、能力与限制、含数学符号的标题。

## 实测中修掉的问题

1. **`display` 不能写在 `<math>` / 子元素上**：写了 `display:inline-block` 后 Chrome 的 MathML 布局失效，所有符号竖着堆。删除所有 `math.mm … {display:…}`，改用 `display` 属性。
2. **`d/dx ∫ₐˣ f`**：积分被吸进分母。改为微分算子只吃紧跟的 `dx`。
3. **`lim_{h→0} (f(a+h)−f(a))/h`**：lim 被排进分子。改为极限算子提到分式前。
4. **英文正文 `is δ>0`** 被并进公式：加英文虚词表（is/and/the/…）阻止；同时拒绝以关系符/二元符结尾、括号不平衡的残缺片段。
5. **`⋯` 等省略号**不在字符集，公式在中间被切断；补入。
6. **纯英文名**（`Maxwell · Navier–Stokes`、`Scheme`）被误排成公式：`formula()` 对「有多字母非函数单词且无关系符号、无上下标」的内容按文本返回。
7. **`rank` / `nullity`** 不是函数名，被排成斜体；加入正体函数名表。

## 验收

| 检查 | 结果 |
|---|---|
| unittest | **121 项通过**（原 110 + `tests/test_mathml.py` 11） |
| `sync_defs.py --check` | 216/216 |
| `verify_closure.js` | PASS |
| 单文件 `数学地图_v1.39.html` | 2467 KB；3 处 base64 字体；标题 v1.39；0 异常 |
| 无头 Chrome · 公式 | `j_quad`：`mfrac` + `msqrt`、7 个 `<math>`（eqv）+ 3 个（定义），文本里不再有斜杠平铺；`b_calc`：`munderover` 积分与 lim；`b_linalg`：`mover accent`、矩阵；知识点 7 个 `<math>` |
| 无头 Chrome · 英文模式 | 英文定义正文的行内公式正常渲染，无虚词被吞；英文画布 CJK 0 |
| 跨端一致性 | 556 组路径 + 8 检索与工具层 **0 差异**，日志 0 |
| 演示回归 | 159 个演示 0 异常 0 空白 |
| 语料 | 297 条 `eq`/`equiv`/知识点公式：含数学符号的全部转为 `<math>`；纯中文标签按文本返回 |

## 边界

- 转换器只做**排版**，不改公式语义；无法解析的片段（如中文说明）按原文本显示。
- 变式图谱等其它页面只共享了字体声明，未接入 MathML 转换（它们的公式量小、暂不影响）。
- 数学花体 `𝒜 𝒟 …` 由 STIX Two Math 提供，子集已包含 U+1D400–1D7FF。
- `⋯`、`∮`、`∭` 等已有；`⨁ ⨂` 不在字体子集中（当前语料未使用）。

## 未上传

未 push、未建 Release / Zenodo。
