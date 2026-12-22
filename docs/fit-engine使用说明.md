# fit-engine.js · 拟合内核单独使用说明

> 从 `fitting-lab.html` 抠出来的**纯计算**部分，零依赖、无界面、无画布。
> 给「沿曲线识别文字并翻译」这类下游工具直接拿去用。

## 文件

| 文件 | 说明 |
|---|---|
| `fit-engine.js` | 内核（约 80 KB）：35 族拟合 + 误差 + 排序 + 采样 |
| `fit-engine.d.ts` | TypeScript 类型 |
| `make_fit_engine.py` | 生成脚本：改完 `fitting-lab.html` 后重跑，引擎与页面永远同源 |

**不要手改 `fit-engine.js`**，改页面里的内核再 `python make_fit_engine.py`。

## 能做什么

输入一条曲线的点集（手写路径、扫描轮廓、任何描出来的折线），得到一族候选描述：

- 隐式族：圆锥曲线 / 一般三次（`F(x,y)=0` 与梯度）
- 参数式：多项式 / 傅里叶 / 贝塞尔 / 抛物线轴 / 三次轴 / 极坐标（6 种）/ 直角函数族
- 样条：B 样条 / NURBS（自动权重）/ 自然三次样条 / 分段折线
- 级数：切比雪夫
- 神经网络：ReLU 网 / RBF；符号回归
- 曲率多项式；闭合曲线的上下两支拆分

每条都带 `rmse`、`max`、`k`（参数个数）和排序分 `scorev`。

## 接入方式

**浏览器（无模块）**

```html
<script src="fit-engine.js"></script>
<script>
  var res = FitEngine.fit(points);          // [{x,y},...]
  var best = res.filter(r => !r.skip)[0];
  var line = FitEngine.polyline(best, 300); // 沿曲线采样 300 点
</script>
```

**Node**

```js
const FE = require('./fit-engine.js');
const res = FE.fit(points);
```

## 两种用法，别混

### 1) 「找出它是什么曲线」（原来的拟合实验室）

```js
const res = FE.fit(pts);
const ok = res.filter(r => !r.skip);
ok[0].name;    // '圆锥曲线（椭圆）' ...
ok[0].expr;    // 人读方程
ok[0].k;       // 参数个数；越少越好
ok[0].scorev;  // max(rmse,0.0006)*k^0.1
```

### 2) 「沿着这条曲线走」——你要的识别 / 翻译工具

识别连笔、弯排文字时，**不要用「找一族曲线」当参数化**——那是解析它，不是走它。
应当直接用引擎里的**弧长重采样**：

```js
const pts = FE.resample(rawPoints, 200);   // 按弧长等分 → 200 个 {x,y}
const line = pts;                           // 这就是「沿线行进」的采样序列
```

- `resample(raw, n)`：按弧长等分，n 个点，顺序与原笔画一致（首尾保留）
- 如果闭合：`trimClosed(raw)` 找首尾相接点，给出 `{pts, closed:true}`
- 给「沿曲线扫文字」一个**均匀步长**的序列，比按 x 切（`monoX`）可靠
- 要「曲线形状」再拟合时再把同一批点喂 `fit()`，两头共用同一套输入，不会歧义

每族结果的**可求值性**分两类：

| 类别 | 字段 | 用途 |
|---|---|---|
| 参数式（多项式/傅里叶/贝塞尔/极坐标/样条/级数/RBF/神经网络/半解析/曲率/直角函数） | `eval(t∈[0,1]) → {x,y}` | 沿曲线取任意参数点；`polyline(r, n)` 等价批量 |
| 隐式（圆锥/三次） | `F(p)`、`grad(p)`，无显式参数化 | 只能算「点到曲线的距离」或求隐式解；`polyline` 对它是把输入点投影回去（保留顺序） |

## 排序规则（别改）

`score = max(rmse, 0.0006) × k^0.1`。不用 AIC（112 参数折线靠小数第五位赢）、不用 BIC（2 参数玫瑰线用 3.9% 误差赢过 2.0% 折线）。
误差用「点到折线段」距离，不是「点到最近采样点」。

## 已知边界

- 单值族（CST / ReLU / RBF / 符号回归 / 直角函数）要求 `x` 严格单调（`FE.monoX()` 内判，不满足时那些族 `skip:true`）。
- 点集少于 2 个：返回 `[]`。
- 所有点重合、`resample` 得 0 点：返回 `[]`。
- 极坐标 / 隐式族的 `polyline` 语义不同：前者按参数采样，后者是投影。
- `FE.OPT.{poly,bez,fou,net,seg}` 可改（多项式阶数/贝塞尔段数/傅里叶项/ReLU 单元/分段数），默认 `{6,4,5,6,32}`。

## 验证记录（2026-12-22）

- 用 4 组点集（单位圆 / 抛物线 / 蛇形 / 直线）对照页面 `runFit()` 与 `fit-engine.js` 的输出：**逐项 diff = 0**（名字、k、score、rmse、max、skip 全一致）
- 边界：2 点 / 全重合 / NaN 输入均不抛异常
- `node` 与浏览器双入口均可用（UMD）

## 跑一遍核对

```bash
python make_fit_engine.py     # 重新生成
node -e "const FE=require('./fit-engine.js'); const p=[]; for(let i=0;i<120;i++){const t=i/120*6.283;p.push({x:Math.cos(t),y:Math.sin(t)})}; const r=FE.fit(p); console.log(r.length, r[0].name)"
```

## 最小独立样例（fit-engine-demo.html）

`fit-engine-demo.html` 只引用 `fit-engine.js` 这一个脚本，手画或点预设曲线即出排名表 —— 证明引擎脱离原页面可用。
无头浏览器验证：0 报错 0 资源失败，点「画个圆」得到 32 族结果（265 ms）。

## 和「沿曲线识别文字」配合

1. 识别出文字所在的一条笔画/弧线 → 点集 `raw`（顺序沿笔画）
2. `FE.resample(raw, 200)` 得到沿弧长等分的 200 点
3. 用这些点切字（按曲率/间距/包围盒）→ OCR
4. 需要「这是条什么线」时再 `FE.fit(raw)`；需要「顺着线读」时只用 `resample` 的序列
5. 换了坐标系（屏幕坐标 → 图像坐标）时记得先做与 `fit` 相同的归一化（引擎按 `[-1.15,1.15]` 量级工作最好，虽然它是尺度无关的）
