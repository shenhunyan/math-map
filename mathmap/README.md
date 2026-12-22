# mathmap

《数学地图》的数据层。只读 JSON 与 Python 查询接口，不启动浏览器。

```python
import mathmap

mathmap.cells()       # 24 个课程格：学段 / 分支 / 前置 / 知识点清单 / 稳定 id
mathmap.defs()        # 202 条定义：定义 / 关键结论 / 教材出处 / 分层解释 e·w·l
mathmap.tables()      # 十六张表的行列语义，以及每张表回答什么问题
mathmap.results()     # 表 16 成果定位 38 条：落点 / 地位 / 状态 / 七坐标 / 出处
mathmap.nodes()       # 264 条统一知识身份（课程格 + 定义 + 成果），带别名
mathmap.relations()   # 117 条已确认、从现有字段抽取的有向关系
mathmap.candidates()  # 78 条机器提取、待复核的候选关系（与已确认层分开）
mathmap.aliases()     # 177 个节点的 581 个检索别名（同义、缩写、符号）
```

## 查询与导出

```python
mathmap.get("def_001")                       # 用永久 id 取记录
mathmap.search("Pythagorean")                # 统一检索：中文名 / 英文名 / 永久 id / 别名 / 说明与公式（希腊字母可写作拉丁名）
mathmap.prerequisites("b_calc", recursive=True) # 先修闭包（不包含软先修）
mathmap.successors("j_func")                 # 直接依赖它的课程格
mathmap.neighborhood("b_calc", depth=2)      # 局部关系图：已确认 + 候选（按 status 区分）
mathmap.learning_path("b_calc", "初中")      # 从已知学段到目标的缺失课程格（拓扑排序）
mathmap.learning_path("def_116")             # 目标没有归属课程格 → ok=False，不猜路径
mathmap.export("json")                       # json / csv / graphml 字符串
mathmap.export("graphml", "out/relations.graphml")
mathmap.export("csv", "out/mathmap-csv")     # 生成 nodes.csv 与 relations.csv
mathmap.frame("relations")                   # 需要 pandas
```

## 身份与关系

- 永久 id 存在 `data/ids.json`：课程格沿用短 id（如 `s_frac`），定义是 `def_001`–`def_202`，成果是 `res_001`–`res_038`。
- 旧函数 `cells()` / `defs()` / `results()` / `cell()` / `definition()` / `result()` 保持原有返回形状，只是每条记录增加 `id`；原来的名字键与 `#c/ #d/ #r/` 链接不变。
- `data/relations.json` 只抽取已有的 `pre`、`soft`、`rel`、`go`，没有新增数学断言。`data/data_audit.json` 列出两处同名歧义和十二处指向定义、原界面却只搜课程格的落点。
- `mathmap.frame("defs")` 的输出列名在 v1.23 明确定义为 `id / name / object / definition / key_result / sources / idea / why / limits / status / as_of`。
- `search()` 返回 `[{id,type,name,name_en,score,matched}]`，`matched` 列出命中层（`name`/`alias`/`extra`）。词序无关，空格分词按 AND；整句无结果时退回整串。
- `neighborhood()` 返回 `{center,depth,direction,truncated,nodes,edges}`；`direction` 可为 `both/in/out`，`include_candidates=False` 只看已确认边，`max_nodes` 确定性截断。
- `learning_path()` 返回 `{ok,target,home_cells,resolved_via,known,steps,skipped,suggested,warnings}`；`known` 可以是 `None`、学段名（`小学/初中/高中/本科`，接受英文）或节点引用列表；只用已确认的必修先修边（`include_soft=True` 才含建议先修）；目标没有课程格归属时 `ok=False` 并给出警告，不硬造路径。步骤含 `id/name/name_zh/name_en/stage/stage_en/strand/strand_en/depth/status`。
- 生成的文件与源数据一一对应（`data/search.json` ↔ `search_data.js`、`mathmap/data/*.json` 为只读镜像），`tests/test_data.py` 校验一致性。

## 数据是只读镜像

改这里不会改变页面。内容以 `data/*.json` 为准；修改后运行仓库根目录的 `python build_dataset.py` 重新生成派生关系与导出包。CI 会检查数据文件是否与生成结果完全一致。

## 许可

代码 AGPL-3.0-or-later，内容 CC BY-SA 4.0，**数据 CC BY 4.0**——数据可以自由使用（含商用），只需标注来源。见仓库根目录的 `LICENSES.md`。
