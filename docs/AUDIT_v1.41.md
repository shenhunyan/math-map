# v1.41 审计：知识点卡片正文接入 MathML · 隐式曲线误差修复 · 诊断 125 题

日期：2026-12-30　父版本：v1.40（`00d66e8`）

## 问题

1. v1.40 只把「公式」那一行接进了 MathML；卡片正文（要点 / 例题 / 送分题 / 选项 / 答案 / 解析）还是 `esc()` 的纯文本——1914 条文本字段里 925 条含公式（`3/5`、`1/2`、`b ≠ 0`…），全站「统一公式排印」还没覆盖到这一层。
2. `fitting-lab.html` 与 `fit-engine.js` 的工作区改动（未提交）：`errorOf()` 把 `grad()` 返回的 `{x, y}` 对象拿去和数字比较（`g > 1e-9`，JS 恒 `false`），隐式曲线误差永远为 0。
3. 诊断题库 124 题：125 个条目里唯一缺 `g_mat#4`（「部分教材为选学」）。

## 做法

- **`renderKp` 正文走 MathML**（`math-map.html`）：新增 `kpf(x)`（`window.MM_MATH.rich(String(x))`，没有 `mathml.js` 时退回 `esc(x)`）；`item` / `point` / `example.q` / `steps` / `example.answer` / `drill.q` / `opts` / `drill.a` / `explain` / `source` / 先修按钮全部改用 `kpf`，`formula` 不变（原来就是 `MM_MATH.formula`）。`esc()` 仍保留给 `id` 等非数学字段。
- **隐式误差修复**：`var gm = Math.hypot(g.x, g.y); var d = gm > 1e-9 ? Math.abs(f.F(PTS[i])) / gm : 0;`（两处同改：`fitting-lab.html` 与 `fit-engine.js`，`make_fit_engine.py` 从页面切片保证同源）。
- **诊断 125 题**：`diagnose.html` 的 `__QS` 加 `高中-25`（`itemId: g_mat#4`，4 选 1，答案 C）；`__ITEMS` 加 `g_mat#4`（`idx:4`，`pre:["g_mat#2"]`）。用 JSON 解析 → 插入 → 序列化重建，避免手工拼 JSON 的括号错位；页内注释 124→125。
- **版本 1.41**：`build_dataset.py` / `mathmap/__init__.py` / `pyproject.toml` / `CITATION.cff` / `tools_cfg.json` / `math-map.html` 标题·页眉·页脚·Issue 预填 / `data/*.json` `_meta.version` / `tests/test_data.py` 断言；单文件 `数学地图_v1.41.html`；数据包换 `math-map-data-v1.41.zip`（删 v1.40 zip）；文档 README / CHANGELOG / mathmap/README 增 v1.41 段。

## 实测中修掉的问题

- `diagnose.html` 第一次插入用了字符串拼接，把 `},` 与下一项拼接成 `},"no"`、多了一个 `{` → JSON 解析失败；`git checkout -- diagnose.html` 还原后用 `json.loads` → 插入 → `json.dumps` 重建，再验证 125 题 / 125 个唯一 itemId。
- 新题先插在 `g_mat#3` 后、编号 `高中-25`，会让顺序变成 19→25→20…；移到高中学段末尾（`高中-24` 之后），顺序连续。

## 验收

| 检查 | 结果 |
|---|---|
| unittest | **126 项通过**（原 122 + `test_mathml.py` 新增 4：三页接入 / 卡片正文 MathML / 隐式误差测试 / 页面与引擎同源断言） |
| `test_mathml.py` | 15 项；`test_data.py` 版本断言 1.41 通过 |
| `sync_defs.py --check` | 216/216 |
| `verify_closure.js` | PASS |
| 单文件 | `数学地图_v1.41.html` 2585 KB |
| 无头 · 8 格抽检 | 卡片 `details` 5/5/6/5/7/6/6/5；`<math>` 数 j_quad 103、j_prob 35、g_conic 136、g_cplx 89、b_calc 149、b_linalg 74、b_prob 80、b_real 51（v1.40 时为个位数到 20）；0 异常 |
| 无头 · g_cplx 展开卡 | 摘要 height 35.8px、1 个 `<math>`；截图：总结「虚数单位 i² = −1」、要点里 `i² = −1`、公式行 `i⁴…`、例题/送分题里 `i⁶`、`z = 3 − 2i` 全部为 MathML，中文未被吞 |
| 无头 · 三页 MathML | variations 1554/1998 含 `<math>`，fitting-lab 点行 2 个 `<math>`，diagnose 题干 MathML；日志 0 |
| 隐式误差 | 噪声椭圆 rmse 0.00009 → 0.00420 → 0.01702 → 0.03551（随 noise 单调）；`test_implicit_fit_reports_nonzero_error_and_tracks_noise` 用 90 点椭圆同样断言 |
| 诊断题库 | 125 题 / 125 个唯一 itemId / 24 格；`g_mat` 5 题（高中-16…19 + 高中-25）；`KSTDiag.judge('choice: C','C')` = true |
| 旧回归 | audit_133 / audit_138 / audit_140 脚本在 v1.41 单文件上通过（知识点 kpCount 125；考研面板正常） |

## 边界

- `rich()` 只在「非公式文本」里切数学段；125 条知识点全部 1914 个文本字段扫描：公式段内 0 个中文字符、0 个纯数字误判。
- 隐式误差修复不改拟合算法与排序口径，只让误差数值从「恒 0」变成真实值；由此隐式族在候选排序里的 `rmse` 可能上升（多数情况它们仍在前列，测试覆盖了 4 档噪声）。
- 诊断题库仍以 125 题为上限，每题对应一个 item；题目本身不参与「知识点卡片」的展示（卡片来自 `data/knowledge.json`）。
- 未 push、未建 Release / Zenodo（本地 lead origin/main 22 提交）。
