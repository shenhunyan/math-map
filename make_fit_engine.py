# -*- coding: utf-8 -*-
"""把 fitting-lab.html 里的「拟合引擎」抠出来，生成 fit-engine.js + fit-engine.d.ts。

    python make_fit_engine.py

做法：直接把 fitting-lab.html 的内核代码切片（不手抄），保证与页面永远同源。
- 切出 287–2414 行：线代 / 点集 / 误差 / 排序 / 各族的 fit*（至 fitSplit）
- 去掉 drawFourier（画布专用，页面里调到）
- 头部换成 UMD 外壳：浏览器里挂 window.FitEngine，Node/打包器走 module.exports

拟合函数读写页面全局 PTS / TT / RAW，外壳里补一份同名的模块级变量；
对外只暴露数据 + 结果，不暴露画布。
"""
import io, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'fitting-lab.html')
OUT = os.path.join(HERE, 'fit-engine.js')
OUT_DTS = os.path.join(HERE, 'fit-engine.d.ts')

# 切片边界：'/* ===== 线代 ===== */' 开始，'function fitSplit' 的闭合 '}' 结束
START_MARK = '/* ===== 线代 ===== */'
END_MARK = 'function fitSplit(name, kEach, fn) {'


def slice_engine():
    lines = io.open(SRC, encoding='utf-8').read().splitlines()
    i0 = next(i for i, l in enumerate(lines) if l.strip() == START_MARK)
    # 找 fitSplit 开始，再向后找它自己的闭合 '}'（行首 '}'）
    i1 = next(i for i, l in enumerate(lines) if l.startswith(END_MARK))
    j = i1
    while j < len(lines) and lines[j].rstrip() != '}':
        j += 1
    if j >= len(lines):
        raise SystemExit('fitSplit 闭合括号没找到')
    return lines[i0:j + 1]


def strip_fourier_draw(lines):
    """去掉 drawFourier 函数（页面画布专用）。"""
    out, skip, depth = [], False, 0
    for l in lines:
        if not skip and re.match(r'^function drawFourier\s*\(', l):
            skip = True
            depth = 0
        if skip:
            depth += l.count('{') - l.count('}')
            if depth <= 0 and l.rstrip().endswith('}'):
                skip = False
            continue
        out.append(l)
    return out


HEADER = '''/* fit-engine.js — 曲线拟合内核（从 fitting-lab.html 自动抠出，勿手改）
 *
 * 由 make_fit_engine.py 生成：切片「线代 → fitSplit」，去掉画布相关函数。
 * 与页面永远同源；改内核请改 fitting-lab.html 再重跑脚本。
 *
 * 用法（零依赖，浏览器 / Node / 打包器通用）：
 *   <script src="fit-engine.js"></script>
 *   FitEngine.fit(pts)                  // pts: [{x,y},...] → 排序后的结果表
 *   FitEngine.fitScore(rmse, k)
 *   FitEngine.params(result)            // 把某条结果变成「可求值」的参数包
 *
 * Node:
 *   const FE = require('./fit-engine.js');
 *   const res = FE.fit(points);
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else if (typeof define === 'function' && define.amd) define([], factory);
  else root.FitEngine = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  /* ---- 页面全局的同名状态（拟合函数读写它们） ---- */
  var PTS = [], TT = [], RAW = [], OPT = { poly: 6, bez: 4, fou: 5, net: 6, seg: 32 };
  var RMSE_FLOOR = 0.0006;

  /* ---- 下面到 fitSplit 结束：从 fitting-lab.html 切出来的内核 ---- */
'''

FOOTER = '''

  /* ================= 对外接口 ================= */
  /**
   * 输入点集（任意顺序、任意数量，内部会重采样到 160 点）。
   * 返回：按 score 升序的结果数组，每项 {name, group, k, rmse, max, dim, gain, scorev, eval, expr, ...}
   *  - r.eval(t)  参数式：t∈[0,1] → {x,y}
   *  - r.F(p), r.grad(p) 隐式：曲线方程与梯度
   *  - r.xmin/r.xmax + r.eval(u) 单值族
   *  - r.skip=true 表示这一族对这条曲线不适用（含 why）
   */
  function fit(points) {
    var raw = (points || []).map(function (p) { return { x: +p.x, y: +p.y }; })
      .filter(function (p) { return isFinite(p.x) && isFinite(p.y); });
    if (raw.length < 2) return [];
    RAW = raw;
    /* 与页面同一口径：先按弧长重采样到 160 点 */
    PTS = resample(raw, 160);
    TT = PTS.map(function (_, i) { return i / (PTS.length - 1); });
    if (PTS.length < 8) return [];
    return runCandidates();
  }

  /* runCandidates 是下方定义的 runFit 的内核版（无 UI / 无画布）——
     从页面 runFit 里取出「候选收集 + 误差计算 + 排序」三段。 */
  function runCandidates() {
    var cands = [];
    function add(gp, c, tag) { if (c) { c.group = gp; if (tag) c.tag = tag; cands.push(c); } }

    var cc = fitConic();
    add('隐式', cc);
    add('隐式', fitCubic());
    add('参数式', fitParabolaAxis());
    add('参数式', fitCubicAxis());
    add('曲率', fitCurvaturePoly(2));
    add('曲率', fitCurvaturePoly(3));
    add('样条', fitNURBSanalytic(cc), 'nurbs');
    add('参数式', fitPoly(OPT.poly), 'poly');
    add('参数式', fitPoly(3));
    add('参数式', fitFourier(OPT.fou), 'fou');
    add('参数式', fitBezier(OPT.bez), 'bez');
    add('参数式', fitBezier(3));
    add('半解析', fitCST(5));
    add('神经网络', fitReLUnet(OPT.net), 'net');
    add('神经网络', fitReLUnet(3));
    add('样条', fitBSpline(6, 3));
    add('样条', fitBSpline(9, 3));
    add('样条', fitBSpline(8, 1), 'seg');
    add('样条', fitBSpline(OPT.seg, 1), 'seg');
    add('样条', fitBSpline(56, 1), 'seg');
    add('样条', fitNURBS(6, 3, 2));
    add('样条', fitNURBS(8, 3, 2));
    add('样条', fitSpline(8));
    add('样条', fitSpline(14));
    add('级数', fitCheb(8));
    add('级数', fitCheb(14));
    if (monoX()) {
      add('神经网络', fitRBF(6), 'rbf');
      add('神经网络', fitRBF(10));
      add('符号回归', fitSymbolic(5));
      add('符号回归', fitSymbolic(8));
    }

    var PL = [['log', '对数螺线 r=ae^(bθ)', 4], ['arch', '阿基米德 r=a+bθ', 2], ['fermat', '费马 r=a√θ', 2],
              ['hyp', '双曲 r=a/θ', 1], ['rose', '玫瑰 r=a·cos(kθ)', 2], ['cardioid', '心形 r=a(1−cosθ)', 1]];
    PL.forEach(function (p) { add('极坐标', polarCandidate(p[0], p[1], p[2])); });

    if (monoX()) {
      ['power', 'exp', 'log', 'inv'].forEach(function (k) { add('直角函数', fitBaseFamily(k)); });
    } else if (isClosedNow()) {
      add('半解析', fitSplit('CST 上下两支', 6, function () { return fitCST(5); }));
      add('神经网络', fitSplit('ReLU 上下两支', 7, function () { return fitReLUnet(6); }));
    }

    var out = [];
    cands.forEach(function (c) {
      if (c.skip) { out.push(c); return; }
      if (c.rmse !== undefined) {
        c.scorev = fitScore(c.rmse, c.k);
        out.push(c);
        return;
      }
      var e = errorOf(c);
      if (!isFinite(e.rmse) || !isFinite(e.max)) {
        c.skip = true;
        c.why = '这一族的拟合数值溢出了（病态的基函数把解推到了无穷大），换一条曲线再看。';
        out.push(c);
        return;
      }
      c.rmse = e.rmse; c.max = e.max;
      c.scorev = fitScore(c.rmse, c.k);
      out.push(c);
    });
    out.sort(function (a, b) {
      if (a.skip !== b.skip) return a.skip ? 1 : -1;
      if (a.skip) return 0;
      return a.scorev - b.scorev;
    });
    return out;
  }

  /** 按名字精确找结果；找不到返回 null */
  function byName(name) {
    var res = runCandidates();
    for (var i = 0; i < res.length; i++) if (res[i].name === name) return res[i];
    return null;
  }


  /* ================= 求值辅助：把任意一族变成「可采样」 ================= */
  /**
   * 把结果条目转成统一的可求值对象：
   *   { kind, eval(t) -> {x,y} | null, F(p), grad(p), notes }
   * kind: 'param' | 'implicit' | 'mono' | 'parts'
   * 参数式直接用 r.eval；隐式族只有 F/grad（无显式参数化），返回 null。
   */
  function accessor(r) {
    if (!r || r.skip) return null;
    if (typeof r.eval === 'function' && r.parts === undefined) {
      return { kind: 'param', eval: r.eval };
    }
    if (r.parts) {
      return { kind: 'parts', parts: r.parts.map(function (p) { return accessor(p); }) };
    }
    if (r.implicit) {
      return { kind: 'implicit', F: r.F, grad: r.grad };
    }
    return null;
  }

  /**
   * 把曲线按弧长采样成折线：适合「沿着曲线走」的用途（OCR / 标注 / 导出）。
   *   const line = FitEngine.polyline(result, 300);   // → [{x,y},...]
   * 参数式/极坐标/样条/级数/神经网络/半解析 → 直接采样；
   * 隐式族（圆锥/三次）→ 用隐式距离做一轮「最近点」细化后采样（形状好，但点序要靠投影）。
   */
  function polyline(r, n) {
    n = n || 300;
    var a = accessor(r);
    if (!a) return null;
    if (a.kind === 'param') {
      var out = [];
      for (var i = 0; i < n; i++) {
        var p = a.eval(i / (n - 1));
        if (p && isFinite(p.x) && isFinite(p.y)) out.push(p);
      }
      return out;
    }
    if (a.kind === 'parts') {
      var all = [];
      a.parts.forEach(function (pa) {
        if (!pa) return;
        var seg = pa.kind === 'param' ? polyline({ eval: pa.eval, skip: false }, Math.max(2, Math.floor(n / 2)))
                                      : null;
        if (seg) all = all.concat(seg);
      });
      return all;
    }
    /* implicit：F=0 的点集不像参数式那样有「顺序」，这里只从输入点集上投影：
       对每个输入点沿梯度走一步到 F≈0，再按原顺序返回。 */
    if (a.kind === 'implicit') {
      var out2 = [];
      for (var j = 0; j < PTS.length; j++) {
        var q = { x: PTS[j].x, y: PTS[j].y };
        for (var it = 0; it < 6; it++) {
          var g = a.grad(q), fv = a.F(q);
          var d = g.x * g.x + g.y * g.y;
          if (d < 1e-18) break;
          var st = fv / d;
          q.x -= st * g.x; q.y -= st * g.y;
        }
        out2.push(q);
      }
      return out2;
    }
    return null;
  }

  /** 生成一串参数化的采样点（只要 0..1 上的点）；隐式族返回 null */
  function sample(r, n) {
    n = n || 300;
    var a = accessor(r);
    if (!a) return null;
    if (a.kind === 'param') {
      var out = [];
      for (var i = 0; i < n; i++) {
        var p = a.eval(i / (n - 1));
        if (p && isFinite(p.x) && isFinite(p.y)) out.push(p);
      }
      return out;
    }
    return null;
  }

  return {
    version: '1.0',
    fit: fit,
    byName: byName,
    accessor: accessor,
    polyline: polyline,
    sample: sample,
    fitScore: fitScore,
    errorOf: errorOf,
    monoX: monoX,
    resample: resample,
    trimClosed: trimClosed,
    nearestOnPoly: nearestOnPoly,
    sampleCurve: sampleCurve,
    boxDim: boxDim,
    dftChain: dftChain,
    RMSE_FLOOR: RMSE_FLOOR,
    OPT: OPT
  };
});
'''


def main():
    lines = strip_fourier_draw(slice_engine())
    body = '\n'.join(lines)
    # 去掉 body 里的 RMSE_FLOOR 重复声明（外壳已有，var 重复是合法的，保留也行）
    txt = HEADER + body + FOOTER
    io.open(OUT, 'w', encoding='utf-8', newline='').write(txt)
    print('wrote', OUT, len(txt), 'bytes,', len(lines), 'kernel lines')


if __name__ == '__main__':
    main()
