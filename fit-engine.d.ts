/* fit-engine.d.ts — 类型声明（手写，与 fit-engine.js 对应） */

export interface Pt { x: number; y: number; }

/** 拟合结果的一项。只有 eval / F / grad / parts 之一有值，取决于族 */
export interface FitResult {
  name: string;
  group?: string;        // 隐式 / 参数式 / 样条 / 级数 / 极坐标 / 直角函数 / 神经网络 / 符号回归 / 半解析 / 曲率
  tag?: string;
  k: number;             // 参数个数
  rmse: number;          // 均方根误差（坐标单位）
  max: number;           // 最大误差
  scorev: number;        // 排序分 = max(rmse, 0.0006) * k^0.1
  expr?: string;         // 方程/参数的人读写法
  skip?: boolean;        // 这一族对这条曲线不适用
  why?: string;
  /** 参数式：t∈[0,1] → 点 */
  eval?: (t: number) => Pt | null;
  /** 隐式族：曲线方程 F(x,y)=0 与梯度 */
  implicit?: boolean;
  F?: (p: Pt) => number;
  grad?: (p: Pt) => Pt;
  /** 上下两支的拆分（闭合曲线） */
  parts?: FitResult[];
  /** 单值族：定义在 [xmin,xmax] 上，eval(u∈[0,1]) 给 y（用 y=eval(u) 解模） */
  xmin?: number; xmax?: number;
}

export interface Accessor {
  kind: 'param' | 'implicit' | 'parts';
  eval?: (t: number) => Pt | null;
  F?: (p: Pt) => number;
  grad?: (p: Pt) => Pt;
  parts?: (Accessor | null)[];
}

export interface FitEngine {
  version: string;
  /** 主入口：输入点集（任意顺序）→ 按 score 升序的结果表 */
  fit(points: Pt[]): FitResult[];
  /** 精确按名字取一条结果 */
  byName(name: string): FitResult | null;
  /** 排序分：max(rmse, floor) * k^0.1 */
  fitScore(rmse: number, k: number): number;
  /** 某条结果的统一访问器（param / implicit / parts） */
  accessor(r: FitResult | null): Accessor | null;
  /** 按弧长采样成折线（参数式族可用；隐式族返回投影点） */
  polyline(r: FitResult, n?: number): Pt[] | null;
  /** 只对参数式族：取 n 个参数采样点；隐式族返回 null */
  sample(r: FitResult, n?: number): Pt[] | null;
  errorOf(f: FitResult): { rmse: number; max: number };
  monoX(): boolean;
  resample(raw: Pt[], n: number): Pt[];
  trimClosed(raw: Pt[]): { pts: Pt[]; closed: boolean };
  nearestOnPoly(pts: Pt[], p: Pt): { d: number; x: number; y: number };
  sampleCurve(f: FitResult, n: number): Pt[];
  boxDim(pts: Pt[]): { dim: number } | null;
  dftChain(m: number): unknown;
  RMSE_FLOOR: number;
  OPT: { poly: number; bez: number; fou: number; net: number; seg: number };
}

declare const FitEngine: FitEngine;
export default FitEngine;
export = FitEngine;
