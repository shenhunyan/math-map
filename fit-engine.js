/* fit-engine.js — 曲线拟合内核（从 fitting-lab.html 自动抠出，勿手改）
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
/* ===== 线代 ===== */
function solve(A, b) {
  var n = b.length, i, j, k, r, c, p;
  var M = [];
  for (i = 0; i < n; i++) M.push(A[i].slice().concat([b[i]]));
  for (c = 0; c < n; c++) {
    p = c;
    for (r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
    if (Math.abs(M[p][c]) < 1e-13) return null;
    var t = M[c]; M[c] = M[p]; M[p] = t;
    for (r = 0; r < n; r++) {
      if (r === c) continue;
      var f = M[r][c] / M[c][c];
      if (!f) continue;
      for (k = c; k <= n; k++) M[r][k] -= f * M[c][k];
    }
  }
  var out = [];
  for (i = 0; i < n; i++) out.push(M[i][n] / M[i][i]);
  return out;
}
function lstsq(B, y) {
  var m = B.length, k = B[0].length, i, j, r, s;
  var A = [], b = [];
  for (i = 0; i < k; i++) { A.push(new Array(k).fill(0)); b.push(0); }
  for (i = 0; i < k; i++) {
    for (j = i; j < k; j++) {
      s = 0;
      for (r = 0; r < m; r++) s += B[r][i] * B[r][j];
      A[i][j] = s; A[j][i] = s;
    }
    s = 0;
    for (r = 0; r < m; r++) s += B[r][i] * y[r];
    b[i] = s;
  }
  for (i = 0; i < k; i++) A[i][i] += 1e-11;
  var out = solve(A, b);
  /* 病态的基（比如两列几乎相同）会把解推到 inf/nan。宁可判失败，
     也不要让一条 NaN 曲线混进表格——它会污染增益、维数和排序。 */
  if (out) {
    for (i = 0; i < out.length; i++) if (!isFinite(out[i])) return null;
  }
  return out;
}

/* 正规方程会把条件数平方。二次 (5 个系数) 还能凑合，
   三次 9 个系数就会崩——解出来全是 1e-6 量级的假零。
   这里补一个 Householder QR，直接解超定方程组。 */

/* 齐次最小二乘：求 B 的零空间向量（BᵀB 最小特征值对应的特征向量）。
   拟合隐式曲线必须用这个，而不是「把常数项钉成 1 再解」——
   曲线一旦经过归一化原点，常数项本来就是 0，钉成 1 会得到完全错误的结果。 */
function jacobiEigenSym(Ain, n) {
  var A = Ain.map(function (r) { return r.slice(); });
  var V = [], i, j;
  for (i = 0; i < n; i++) { V.push(new Array(n).fill(0)); V[i][i] = 1; }
  for (var sweep = 0; sweep < 80; sweep++) {
    var off = 0;
    for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) off += A[i][j] * A[i][j];
    if (off < 1e-22) break;
    for (var p = 0; p < n; p++) for (var q = p + 1; q < n; q++) {
      if (Math.abs(A[p][q]) < 1e-18) continue;
      var theta = (A[q][q] - A[p][p]) / (2 * A[p][q]);
      var t = (theta >= 0 ? 1 : -1) / (Math.abs(theta) + Math.sqrt(theta * theta + 1));
      var c = 1 / Math.sqrt(t * t + 1), sn = t * c;
      for (var k1 = 0; k1 < n; k1++) {
        var akp = A[k1][p], akq = A[k1][q];
        A[k1][p] = c * akp - sn * akq; A[k1][q] = sn * akp + c * akq;
      }
      for (var k2 = 0; k2 < n; k2++) {
        var apk = A[p][k2], aqk = A[q][k2];
        A[p][k2] = c * apk - sn * aqk; A[q][k2] = sn * apk + c * aqk;
      }
      for (var k3 = 0; k3 < n; k3++) {
        var vkp = V[k3][p], vkq = V[k3][q];
        V[k3][p] = c * vkp - sn * vkq; V[k3][q] = sn * vkp + c * vkq;
      }
    }
  }
  return { values: A.map(function (r, i2) { return r[i2]; }), vectors: V };
}

function nullVector(B) {
  var m = B.length, n = B[0].length, i, j, r;
  var M = [], d = new Array(n).fill(0);
  for (i = 0; i < n; i++) M.push(new Array(n).fill(0));
  for (r = 0; r < m; r++) {
    for (i = 0; i < n; i++) {
      d[i] += B[r][i] * B[r][i];
      for (j = i + 1; j < n; j++) M[i][j] += B[r][i] * B[r][j];
    }
  }
  for (i = 0; i < n; i++) for (j = 0; j < i; j++) M[i][j] = M[j][i];
  for (i = 0; i < n; i++) M[i][i] = d[i];
  var e = jacobiEigenSym(M, n);
  var k = 0;
  for (i = 1; i < n; i++) if (Math.abs(e.values[i]) < Math.abs(e.values[k])) k = i;
  var v = [];
  for (i = 0; i < n; i++) v.push(e.vectors[i][k]);
  var nrm = 0;
  for (i = 0; i < n; i++) nrm += v[i] * v[i];
  nrm = Math.sqrt(nrm) || 1;
  for (i = 0; i < n; i++) v[i] /= nrm;
  return v;
}


/* 最小二乘仿射：找 A(2×2) 与 b，使 Σ‖A·p + b − q‖² 最小。
   闭式解——先各自减去质心，A = Cov(q,p)·Cov(p,p)⁻¹，b 由质心对齐给出。
   两组点必须一一对应，所以调用方要先按弧长把两条曲线重采样到同样点数。 */
function procrustesAffine(src, dst) {
  var n = Math.min(src.length, dst.length);
  if (n < 3) return null;
  var i, px = 0, py = 0, qx = 0, qy = 0;
  for (i = 0; i < n; i++) { px += src[i].x; py += src[i].y; qx += dst[i].x; qy += dst[i].y; }
  px /= n; py /= n; qx /= n; qy /= n;
  var sxx = 0, sxy = 0, syy = 0, txx = 0, txy = 0, tyx = 0, tyy = 0;
  for (i = 0; i < n; i++) {
    var u = src[i].x - px, v = src[i].y - py;
    var w = dst[i].x - qx, z = dst[i].y - qy;
    sxx += u*u; sxy += u*v; syy += v*v;
    txx += w*u; txy += w*v; tyx += z*u; tyy += z*v;
  }
  var det = sxx*syy - sxy*sxy;
  if (Math.abs(det) < 1e-12) return null;
  /* A = T · S⁻¹，S = [[sxx,sxy],[sxy,syy]] */
  var a11 = (txx*syy - txy*sxy) / det;
  var a12 = (txy*sxx - txx*sxy) / det;
  var a21 = (tyx*syy - tyy*sxy) / det;
  var a22 = (tyy*sxx - tyx*sxy) / det;
  return { a: a11, b: a12, c: a21, d: a22,
           tx: qx - (a11*px + a12*py), ty: qy - (a21*px + a22*py) };
}

function applyAffine(M, p) {
  return { x: M.a*p.x + M.b*p.y + M.tx, y: M.c*p.x + M.d*p.y + M.ty };
}

/* 按弧长把折线重采样成 n 个等距点——两条曲线点数不一致时先做这一步 */
function cumLen(pts) {
  var out = [0];
  for (var i = 1; i < pts.length; i++)
    out.push(out[i-1] + Math.hypot(pts[i].x - pts[i-1].x, pts[i].y - pts[i-1].y));
  return out;
}

function resampleEven(pts, n) {
  if (!pts || pts.length < 2) return [];
  var i, acc = [0];
  for (i = 1; i < pts.length; i++)
    acc.push(acc[i-1] + Math.hypot(pts[i].x-pts[i-1].x, pts[i].y-pts[i-1].y));
  var total = acc[acc.length-1];
  if (!(total > 1e-9)) return pts.slice(0, n);
  var out = [], k = 0;
  for (var j = 0; j < n; j++) {
    var target = total * j / (n - 1);
    while (k < acc.length-2 && acc[k+1] < target) k++;
    var seg = acc[k+1] - acc[k] || 1;
    var r = (target - acc[k]) / seg;
    out.push({ x: pts[k].x + (pts[k+1].x - pts[k].x) * r,
               y: pts[k].y + (pts[k+1].y - pts[k].y) * r });
  }
  return out;
}


/* 动态时间规整：给两条按顺序排列的折线找单调的一一对应。
   最近点贪心会多对一，把 Procrustes 带偏；DTW 强制顺序一致，
   对「弧长与参数严重不成比例」的曲线（摆线）尤其重要。 */
function dtwPair(src, dst) {
  var n = src.length, m = dst.length, i, j;
  var C = [], D = [];
  for (i = 0; i < n; i++) { C.push(new Array(m).fill(0)); D.push(new Array(m).fill(0)); }
  for (i = 0; i < n; i++) for (j = 0; j < m; j++) {
    var dx = src[i].x - dst[j].x, dy = src[i].y - dst[j].y;
    C[i][j] = Math.sqrt(dx*dx + dy*dy);
  }
  for (i = 0; i < n; i++) for (j = 0; j < m; j++) {
    if (i === 0 && j === 0) D[i][j] = C[i][j];
    else if (i === 0) D[i][j] = C[i][j] + D[i][j-1];
    else if (j === 0) D[i][j] = C[i][j] + D[i-1][j];
    else D[i][j] = C[i][j] + Math.min(D[i-1][j], D[i][j-1], D[i-1][j-1]);
  }
  var pi = n - 1, pj = m - 1, ps = [], pd = [];
  while (pi >= 0 || pj >= 0) {
    ps.push(src[pi]); pd.push(dst[pj]);
    if (pi === 0 && pj === 0) break;
    var best = Infinity, ni = pi, nj = pj;
    if (pi > 0 && pj > 0 && D[pi-1][pj-1] < best) { best = D[pi-1][pj-1]; ni = pi-1; nj = pj-1; }
    if (pi > 0 && D[pi-1][pj] < best) { best = D[pi-1][pj]; ni = pi-1; nj = pj; }
    if (pj > 0 && D[pi][pj-1] < best) { nj = pj-1; ni = pi; }
    pi = ni; pj = nj;
  }
  return { s: ps.reverse(), d: pd.reverse() };
}

/* DTW 配对 + 最小二乘仿射（迭代两轮，用搬过去之后的曲线重新规整） */
function pairAffineDTW(src, dst, rounds) {
  /* 先用原始顺序给一个粗解，再在「已经搬过去」的坐标系里做 DTW。
     直接在原始坐标上跑 DTW 没有意义——两条曲线还没对齐，代价矩阵全是噪声。 */
  var M = procrustesAffine(src, dst);
  if (!M) return null;
  for (var r = 0; r < (rounds || 2); r++) {
    var moved = src.map(function (q) { return applyAffine(M, q); });
    var p2 = dtwPair(moved, dst);
    var M2 = procrustesAffine(p2.s, p2.d);
    if (!M2) break;
    M = M2;
  }
  return M;
}

function lstsqQR(B, y) {
  var m = B.length, n = B[0].length, i, j, k;
  var R = B.map(function (r) { return r.slice(); });
  var qty = y.slice();
  for (k = 0; k < n; k++) {
    var norm = 0;
    for (i = k; i < m; i++) norm += R[i][k] * R[i][k];
    norm = Math.sqrt(norm);
    /* 这一列已经被前面的列消光了（秩亏）。跳过，回代时该系数取 0。 */
    if (norm < 1e-14) continue;
    var alpha = R[k][k] > 0 ? -norm : norm;
    var v = new Array(m).fill(0);
    for (i = k; i < m; i++) v[i] = R[i][k];
    v[k] -= alpha;
    var vn = 0;
    for (i = k; i < m; i++) vn += v[i] * v[i];
    if (vn < 1e-20) continue;
    for (j = k; j < n; j++) {
      var s2 = 0;
      for (i = k; i < m; i++) s2 += v[i] * R[i][j];
      s2 = 2 * s2 / vn;
      for (i = k; i < m; i++) R[i][j] -= s2 * v[i];
    }
    var s3 = 0;
    for (i = k; i < m; i++) s3 += v[i] * qty[i];
    s3 = 2 * s3 / vn;
    for (i = k; i < m; i++) qty[i] -= s3 * v[i];
  }
  var out = new Array(n).fill(0);
  for (i = n - 1; i >= 0; i--) {
    var acc = qty[i];
    for (j = i + 1; j < n; j++) acc -= R[i][j] * out[j];
    /* 数据恰好落在一条三次曲线上时矩阵秩亏（这一列由其余列线性组合得到），
       此时该系数取 0 仍是一个有效解，不必判失败 */
    if (Math.abs(R[i][i]) < 1e-14) { out[i] = 0; continue; }
    out[i] = acc / R[i][i];
  }
  for (i = 0; i < n; i++) if (!isFinite(out[i])) return null;
  return out;
}

function binom(n, k) {
  var r = 1, i;
  for (i = 0; i < k; i++) r = r * (n - i) / (i + 1);
  return r;
}
function linearFit(xs, ys) {
  var i, sxx = 0, sxy = 0, sy = 0, sx = 0, n = 0;
  for (i = 0; i < xs.length; i++) {
    if (!isFinite(xs[i]) || !isFinite(ys[i])) continue;
    sx += xs[i]; sy += ys[i]; sxx += xs[i]*xs[i]; sxy += xs[i]*ys[i]; n++;
  }
  if (n < 3) return null;
  var den = n * sxx - sx * sx;
  if (Math.abs(den) < 1e-12) return null;
  var b = (n * sxy - sx * sy) / den;
  return { a: (sy - b * sx) / n, b: b };
}

/* ===== 点集 ===== */
function resample(raw, n) {
  if (raw.length < 2) return [];
  var i, cum = [0];
  for (i = 1; i < raw.length; i++)
    cum.push(cum[i-1] + Math.hypot(raw[i].x - raw[i-1].x, raw[i].y - raw[i-1].y));
  var total = cum[cum.length-1];
  if (total < 1e-9) return [];
  var out = [], j = 0;
  for (i = 0; i < n; i++) {
    var tg = total * i / (n - 1);
    while (j < cum.length - 2 && cum[j+1] < tg) j++;
    var seg = cum[j+1] - cum[j];
    var f = seg > 1e-12 ? (tg - cum[j]) / seg : 0;
    out.push({ x: raw[j].x + (raw[j+1].x - raw[j].x) * f,
               y: raw[j].y + (raw[j+1].y - raw[j].y) * f });
  }
  return out;
}

function trimClosed(raw) {
  var n = raw.length, i;
  if (n < 8) return { pts: raw, closed: false };
  var per = 0;
  for (i = 1; i < n; i++) per += Math.hypot(raw[i].x - raw[i-1].x, raw[i].y - raw[i-1].y);
  var thr = 0.06 * per, cut = -1;
  for (i = Math.floor(n * 0.25); i < n; i++)
    if (Math.hypot(raw[i].x - raw[0].x, raw[i].y - raw[0].y) < thr) cut = i;
  if (cut < 0) return { pts: raw, closed: false };
  var best = cut, bd = Math.hypot(raw[cut].x - raw[0].x, raw[cut].y - raw[0].y);
  var lo = Math.max(1, cut - 60), hi = Math.min(n - 1, cut + 60), j, dj;
  for (j = lo; j <= hi; j++) {
    dj = Math.hypot(raw[j].x - raw[0].x, raw[j].y - raw[0].y);
    if (dj < bd) { bd = dj; best = j; }
  }
  return { pts: raw.slice(0, best + 1), closed: true };
}

function monoX() {
  if (PTS.length < 6) return false;
  var dir = 0, i;
  for (i = 1; i < PTS.length; i++) {
    var dv = PTS[i].x - PTS[i-1].x;
    if (Math.abs(dv) < 1e-9) continue;
    var sg = dv > 0 ? 1 : -1;
    if (dir === 0) dir = sg;
    else if (sg !== dir) return false;
  }
  return true;
}

/* ===== 误差 ===== */
/* 点到折线段的最短距离。之前用「点到最近采样点」，误差被采样步长系统性抬高：
   320 段的折线，点即使正好落在曲线上，也会被判成半个步长的距离。 */
function nearestOnPoly(pts, p) {
  var best = Infinity, bx = 0, by = 0, i;
  for (i = 1; i < pts.length; i++) {
    var a = pts[i - 1], b = pts[i];
    var dx = b.x - a.x, dy = b.y - a.y;
    var L2 = dx * dx + dy * dy;
    var t = L2 > 1e-18 ? ((p.x - a.x) * dx + (p.y - a.y) * dy) / L2 : 0;
    if (t < 0) t = 0; else if (t > 1) t = 1;
    var qx = a.x + t * dx, qy = a.y + t * dy;
    var d = Math.hypot(p.x - qx, p.y - qy);
    if (d < best) { best = d; bx = qx; by = qy; }
  }
  return { d: best, x: bx, y: by };
}

function sampleCurve(f, n) {
  var out = [], i;
  for (i = 0; i < n; i++) out.push(f.eval(i / (n - 1)));
  return out;
}
function errorOf(f) {
  var maxd = 0, ss = 0, i, j;
  if (f.implicit) {
    for (i = 0; i < PTS.length; i++) {
      var g = f.grad(PTS[i]); var gm = Math.hypot(g.x, g.y);
      var d = gm > 1e-9 ? Math.abs(f.F(PTS[i])) / gm : 0;
      maxd = Math.max(maxd, d); ss += d * d;
    }
  } else if (f.xmin !== undefined) {
    for (i = 0; i < PTS.length; i++) {
      var u = (PTS[i].x - f.xmin) / (f.xmax - f.xmin), dd;
      if (u < -0.02 || u > 1.02) dd = Math.abs(PTS[i].y);
      else dd = Math.abs(f.eval(u) - PTS[i].y);
      maxd = Math.max(maxd, dd); ss += dd * dd;
    }
  } else {
    var pts = sampleCurve(f, 280);
    for (i = 0; i < PTS.length; i++) {
      var nd = nearestOnPoly(pts, PTS[i]);
      maxd = Math.max(maxd, nd.d); ss += nd.d * nd.d;
    }
  }
  return { max: maxd, rmse: Math.sqrt(ss / PTS.length) };
}
/* 参数对齐的快速残差：O(N) 而不是 O(N·M)，只用于内部搜索的排序。
   最终报给用户的误差一律用 errorOf（最近点距离），两件事不能混。 */
function quickErr(f) {
  var ss = 0, i;
  for (i = 0; i < PTS.length; i++) {
    var q = f.eval(TT[i]);
    var dx = q.x - PTS[i].x, dy = q.y - PTS[i].y;
    ss += dx * dx + dy * dy;
  }
  return Math.sqrt(ss / PTS.length);
}

/* ===== 排序 =====
   评分 = 误差 × 参数个数的 0.1 次方。参数翻十倍，相当于误差要求紧 26%。

   为什么不用 AIC / BIC：它们把复杂度和误差放在同一个加法里，而这个场景里是乘法关系——
   「用两倍的参数换一半的误差」值不值，跟误差的绝对量级有关。
   试过的两个都出过荒唐结果：
     AIC 让 112 个参数的折线靠小数点后第五位，压过 30 个参数的切比雪夫；
     BIC 反过来让 2 个参数的玫瑰线用 3.9% 的误差，赢过误差 2.0% 的折线。
   乘性惩罚没有这个问题：它永远偏好「误差明显更小」的那个，只在误差接近时比较参数。

   另外给误差设了地板：手绘输入本身的抖动就在 0.1% 量级，两条曲线都做到 0.01% 时，
   谁更小只是数值噪声，这时候该让参数个数说话。 */
var RMSE_FLOOR = 0.0006;   /* 约 0.2 个像素，低于这个的差别画在屏幕上看不出来 */

function fitScore(rmse, k) {
  var r = Math.max(rmse, RMSE_FLOOR);
  return r * Math.pow(Math.max(k, 1), 0.1);
}

/* ===== 参数式 ===== */
function fitPoly(n) {
  var B = TT.map(function (t) {
    var r = [], i, v = 1;
    for (i = 0; i <= n; i++) { r.push(v); v *= t; }
    return r;
  });
  var ax = lstsq(B, PTS.map(function (p) { return p.x; }));
  var ay = lstsq(B, PTS.map(function (p) { return p.y; }));
  if (!ax || !ay) return null;
  return {
    name: '多项式 ' + n + ' 阶', k: 2 * (n + 1),
    eval: function (t) {
      var x = 0, y = 0, i, vx = 1, vy = 1;
      for (i = 0; i <= n; i++) { x += ax[i]*vx; y += ay[i]*vy; vx *= t; vy *= t; }
      return { x: x, y: y };
    },
    expr: 'x(t) = ' + ax.slice(0,4).map(function(v){return v.toFixed(3);}).join(' + ') + ' + …\n' +
          'y(t) = ' + ay.slice(0,4).map(function(v){return v.toFixed(3);}).join(' + ') + ' + …'
  };
}

function fitFourier(m) {
  var B = TT.map(function (t) {
    var r = [1], i;
    for (i = 1; i <= m; i++) {
      r.push(Math.cos(2*Math.PI*i*t)); r.push(Math.sin(2*Math.PI*i*t));
    }
    return r;
  });
  var ax = lstsq(B, PTS.map(function (p) { return p.x; }));
  var ay = lstsq(B, PTS.map(function (p) { return p.y; }));
  if (!ax || !ay) return null;
  return {
    name: '傅里叶 ' + m + ' 项', k: 2 * (2*m + 1),
    eval: function (t) {
      var x = ax[0], y = ay[0], i;
      for (i = 1; i <= m; i++) {
        var c = Math.cos(2*Math.PI*i*t), s = Math.sin(2*Math.PI*i*t);
        x += ax[2*i-1]*c + ax[2*i]*s;
        y += ay[2*i-1]*c + ay[2*i]*s;
      }
      return { x: x, y: y };
    },
    expr: 'x(t) = a₀ + Σₖ[aₖcos2πkt + bₖsin2πkt]\ny(t) = c₀ + Σₖ[cₖcos2πkt + dₖsin2πkt]\n' + m + ' 个频率，' + (2*m+1) + ' 个系数 × 2'
  };
}


/* 贝塞尔 + 仿射 —— 实测这个组合是错的，暂时不挂到表里。
   原因：贝塞尔的控制点是自由的，它本身就能表示任意仿射像；
   再套一层 A 只是在拟合已经拟合好的东西，反而引入重采样的错位。
   仿射只对「形状受限」的族有意义（真椭圆、摆线、Lissajous）。
   贝塞尔本身是参数式，A 能把整条曲线旋转、切变、缩放、平移过去。 */
function fitBezierAffine(n) {
  var base = fitBezier(n);
  if (!base || !base.bezier) return null;
  var ax = base.bezier.ax, ay = base.bezier.ay, nn = base.bezier.n;
  function ev(t) {
    var x = 0, y = 0;
    for (var i = 0; i <= nn; i++) {
      var b = binom(nn, i) * Math.pow(1 - t, nn - i) * Math.pow(t, i);
      x += b * ax[i]; y += b * ay[i];
    }
    return { x: x, y: y };
  }
  var N = 180, src = [], j;
  for (j = 0; j < N; j++) src.push(ev(j / (N - 1)));
  var dst = resampleEven(PTS, N);
  if (dst.length < 3) return null;
  var M = procrustesAffine(src, dst);
  if (!M) return null;
  return {
    name: '贝塞尔 ' + n + ' 阶 + 仿射', k: 2 * (n + 1) + 6,
    eval: function (t) { return applyAffine(M, ev(t)); },
    expr: 'B(t) 为 ' + n + ' 阶贝塞尔，外包一层仿射\n' +
      'A = [' + M.a.toFixed(3) + '  ' + M.b.toFixed(3) + ';  ' +
      M.c.toFixed(3) + '  ' + M.d.toFixed(3) + ']　平移 (' +
      M.tx.toFixed(2) + ', ' + M.ty.toFixed(2) + ')\n' +
      'det(A) = ' + (M.a * M.d - M.b * M.c).toFixed(3) +
      '（>0 保向，<0 翻面）'
  };
}


/* 单位圆 + 仿射 —— 加了 ICP 之后残差从 0.37 降到 0.024（半长轴 2.4，约 1%），
   仍不到「精确」，原因是最近点配对是多对一，Procrustes 会被轻微带偏。
   暂不挂到结果表：同样的图形隐式二次能精确解，这一族目前只是重复。
   真正需要它的是摆线、Lissajous 这类非代数曲线——1% 在那里是可接受的。
   原设计：形状锁死成一个圆，半径并入矩阵，位置姿态全交给 A。
   这是「形状受限族 + 仿射」的最小可用样本，用来验证重采样与配对这条链。
   注意它和隐式二次曲线覆盖同一批图形（都是圆锥），但参数化方式不同，
   两条路径给出同一个倾角才算配对正确。 */
function fitCircleAffine() {
  var N = 180, dense = [], j;
  /* 配对必须迭代（ICP）：切变/非等比缩放下，弧长等分的对应关系是错的，
     圆心角等分也不对。先给一个初值，再按「最近点」重配对几轮。 */
  for (j = 0; j <= 720; j++) {
    var a = j / 720 * Math.PI * 2;
    dense.push({ x: Math.cos(a), y: Math.sin(a) });
  }
  src = resampleEven(dense, N);
  var loop = PTS.slice();
  if (loop.length > 3) {
    var gap = Math.hypot(loop[0].x - loop[loop.length-1].x, loop[0].y - loop[loop.length-1].y);
    var per = 0;
    for (var q1 = 1; q1 < loop.length; q1++) per += Math.hypot(loop[q1].x-loop[q1-1].x, loop[q1].y-loop[q1-1].y);
    if (gap < 0.25 * per) loop.push({ x: loop[0].x, y: loop[0].y });  /* 补上闭合那一段 */
  }
  dst = resampleEven(loop, N);
  var M = procrustesAffine(src, dst);
  if (!M) return null;
  /* ICP：把手绘点重新配到「已经搬过去的那条曲线」的最近采样点上 */
  for (var it = 0; it < 14; it++) {
    var moved = src.map(function (p) { return applyAffine(M, p); });
    var pairS = [], pairD = [];
    for (var d2 = 0; d2 < dst.length; d2++) {
      var best = 0, bd = Infinity;
      for (var s2 = 0; s2 < moved.length; s2++) {
        var dd = (moved[s2].x - dst[d2].x) * (moved[s2].x - dst[d2].x) +
                 (moved[s2].y - dst[d2].y) * (moved[s2].y - dst[d2].y);
        if (dd < bd) { bd = dd; best = s2; }
      }
      pairS.push(src[best]); pairD.push(dst[d2]);
    }
    var M2 = procrustesAffine(pairS, pairD);
    if (!M2) break;
    M = M2;
  }
  var det = M.a * M.d - M.b * M.c;
  if (Math.abs(det) < 1e-9) return null;
  return {
    name: '单位圆 + 仿射', k: 6,
    eval: function (t) {
      var th = t * Math.PI * 2;
      return applyAffine(M, { x: Math.cos(th), y: Math.sin(th) });
    },
    expr: 'p(t) = A·(cos t, sin t) + b\n' +
      'A = [' + M.a.toFixed(3) + '  ' + M.b.toFixed(3) + ';  ' +
      M.c.toFixed(3) + '  ' + M.d.toFixed(3) + ']　b = (' +
      M.tx.toFixed(2) + ', ' + M.ty.toFixed(2) + ')\n' +
      'det(A) = ' + det.toFixed(3) + '，主轴的倾角与长度由 A 的奇异值给出'
  };
}


/* 摆线 + 仿射 —— 换 DTW 配对后残差反而涨到 5.2，明显发散，暂不挂表。
   DTW 在两条尚未对齐的曲线上没有意义（代价矩阵全是错的），
   先粗解再 DTW 也没救回来。这一族需要先把配对问题单独做对。
   三个族（贝塞尔/圆/摆线）都卡在同一步：点对点的对应关系。
   原设计：形状只有一个拱（r 已并入矩阵），姿态位置全交给 A。
   摆线不是代数曲线，二次/三次隐式都吃不到它——这一族才真正需要仿射。 */
function fitCycloidAffine() {
  var N = 160, dense = [], j;
  for (j = 0; j <= 720; j++) {
    var t = j / 720 * Math.PI * 2;
    dense.push({ x: (t - Math.sin(t)), y: (1 - Math.cos(t)) });
  }
  var src = resampleEven(dense, N);
  var dst = resampleEven(PTS, N);
  if (src.length < 3 || dst.length < 3) return null;
  var M = pairAffineDTW(src, dst, 3);
  if (!M) return null;
  var det = M.a * M.d - M.b * M.c;
  if (Math.abs(det) < 1e-9) return null;
  return {
    name: '摆线 + 仿射', k: 6,
    eval: function (t) {
      var u = t * Math.PI * 2;
      return applyAffine(M, { x: u - Math.sin(u), y: 1 - Math.cos(u) });
    },
    expr: 'p(u) = A·(u − sin u, 1 − cos u) + b，u ∈ [0, 2π]\n' +
      'A = [' + M.a.toFixed(3) + '  ' + M.b.toFixed(3) + ';  ' +
      M.c.toFixed(3) + '  ' + M.d.toFixed(3) + ']　b = (' +
      M.tx.toFixed(2) + ', ' + M.ty.toFixed(2) + ')\n' +
      'det(A) = ' + det.toFixed(3) + '：负值表示镜像——摆线被翻过来'
  };
}


/* 曲率驱动：κ(s) = c0 + c1·s + c2·s²，θ = ∫κ，p = ∫(cosθ, sinθ)。
   独立原型（_curv_proto.js）在已知曲线上能恢复到 3% 以内，
   但接进页面后 LM 停在 12% 的次优点（疑似正规方程奇异后直接 break）。
   未挂表，下一步先换成带线搜索的 LM 再启用。
   手绘点的弧长直接由累积弦长给出，所以「谁配谁」不需要搜索——
   这正是仿射那几条路一直过不去的那一关。 */
/* 手绘点带噪声时，折线长会系统性大于真实弧长：
   相邻两点真距 d、噪声 ε，折长约 d + ε²/d。段越短偏得越多，
   而 κ(s) 整个体系都建立在这条弧长上，偏差会顺着积分放大。
   先平滑再用它量弧长，是最便宜的修正。 */
function smoothPts(pts, win) {
  var out = [], i, j;
  for (i = 0; i < pts.length; i++) {
    var sx = 0, sy = 0, c = 0;
    for (j = -win; j <= win; j++) {
      var t2 = i + j;
      if (t2 >= 0 && t2 < pts.length) { sx += pts[t2].x; sy += pts[t2].y; c++; }
    }
    out.push({ x: sx / c, y: sy / c });
  }
  return out;
}

function fitCurvaturePoly(deg, lam) {
  deg = deg || 2;
  if (lam === undefined) lam = 0.1;
  if (PTS.length < 8) return null;
  /* 弧长用隔点求和：弦长偏差约 ε²/d，弦长加倍偏差降到四分之一。
     点本身不动，只在求 s 时降采样，避免平滑把形状也一起缩掉。 */
  var sT, L;
  if (PTS.length >= 40) {
    var sparse = [], idx = [], q;
    for (q = 0; q < PTS.length; q += 2) { sparse.push(PTS[q]); idx.push(q); }
    var sS = cumLen(sparse);
    sT = new Array(PTS.length);
    for (q = 0; q < PTS.length; q++) {
      var half = Math.floor(q / 2);
      if (half >= sS.length - 1) { sT[q] = sS[sS.length-1]; continue; }
      var r = (q - idx[half]) / (idx[half+1] - idx[half] || 1);
      sT[q] = sS[half] + (sS[half+1] - sS[half]) * r;
    }
    L = sS[sS.length - 1];
  } else {
    sT = cumLen(PTS); L = sT[sT.length - 1];
  }
  if (!(L > 1e-6)) return null;
  var NC = deg + 1;                       /* κ 的系数个数 */
  var NP = NC + 3;                        /* 再加 θ₀、x₀、y₀ */

  function kap(p, s) {
    var v = 0, q = 1, i;
    for (i = 0; i < NC; i++) { v += p[i] * q; q *= s; }
    return v;
  }
  function integ(p, N) {
    var ds = L / N, th = p[NC], x = p[NC+1], y = p[NC+2], out = [], ss = [0], sAcc = 0, i;
    out.push({ x: x, y: y });
    for (i = 0; i < N; i++) {
      var sMid = sAcc + ds / 2;
      var thMid = th + kap(p, sMid) * ds / 2;
      th += kap(p, sAcc + ds) * ds;
      x += Math.cos(thMid) * ds; y += Math.sin(thMid) * ds;
      sAcc += ds; ss.push(sAcc);
      out.push({ x: x, y: y });
    }
    return { pts: out, ss: ss };
  }
  function atS(c, s) {
    var ss = c.ss, lo = 0, hi = ss.length - 1;
    if (s <= 0) return c.pts[0];
    if (s >= ss[hi]) return c.pts[hi];
    while (hi - lo > 1) { var m = (lo + hi) >> 1; if (ss[m] <= s) lo = m; else hi = m; }
    var r = (s - ss[lo]) / (ss[hi] - ss[lo] || 1);
    return { x: c.pts[lo].x + (c.pts[hi].x - c.pts[lo].x) * r,
             y: c.pts[lo].y + (c.pts[hi].y - c.pts[lo].y) * r };
  }
  /* 残差 = 数据点偏差 + 曲率变化的惩罚。
     惩罚项用 8 个采样点的 κ′(s) 拼出来，等价于 ∫κ′²ds 的数值积分；
     Spiro 样条的核心就是这个量——曲率变得越少，曲线看起来越顺。 */
  var LAM = lam;
  function costOf(p, N) {
    var c = integ(p, N), ss = 0, r = [], i;
    for (i = 0; i < PTS.length; i++) {
      var q = atS(c, sT[i]);
      r.push(q.x - PTS[i].x, q.y - PTS[i].y);
      ss += (q.x - PTS[i].x) * (q.x - PTS[i].x) + (q.y - PTS[i].y) * (q.y - PTS[i].y);
    }
    if (deg >= 1) {
      var w = Math.sqrt(LAM * L / 8);
      for (i = 1; i <= 8; i++) {
        var sv = L * i / 9, dv = 0, q2 = 1, k;
        for (k = 1; k < NC; k++) { dv += k * p[k] * q2; q2 *= sv; }
        r.push(w * dv);
      }
    }
    return { cost: ss, r: r };
  }

  var th0 = Math.atan2(PTS[1].y - PTS[0].y, PTS[1].x - PTS[0].x);
  var rows = [], rhs = [], i3;
  for (i3 = 1; i3 < PTS.length - 1; i3++) {
    var a1 = Math.atan2(PTS[i3].y - PTS[i3-1].y, PTS[i3].x - PTS[i3-1].x);
    var a2 = Math.atan2(PTS[i3+1].y - PTS[i3].y, PTS[i3+1].x - PTS[i3].x);
    var dth = a2 - a1;
    while (dth > Math.PI) dth -= 2 * Math.PI;
    while (dth < -Math.PI) dth += 2 * Math.PI;
    var dsl = sT[i3+1] - sT[i3-1];
    if (dsl < 1e-9) continue;
    var sm = (sT[i3+1] + sT[i3-1]) / 2, row = [], pw = 1, kk;
    for (kk = 0; kk < NC; kk++) { row.push(pw); pw *= sm; }
    rows.push(row); rhs.push(dth / dsl);
  }
  var ini = rows.length >= NC ? lstsq(rows, rhs) : null;
  var p = [];
  for (i3 = 0; i3 < NC; i3++) p.push(ini ? ini[i3] : 0);
  p.push(th0); p.push(PTS[0].x); p.push(PTS[0].y);

  var N = 300, cur = costOf(p, N).cost, lambda = 1e-3, it, j2, k2;
  for (it = 0; it < 60; it++) {
    var base = costOf(p, N).r, m = base.length;
    var Jc = [], i2;
    for (j2 = 0; j2 < NP; j2++) {
      var h = 1e-6 * (Math.abs(p[j2]) + 1);
      var q3 = p.slice(); q3[j2] += h;
      var rq = costOf(q3, N).r, col = [];
      for (i2 = 0; i2 < m; i2++) col.push((rq[i2] - base[i2]) / h);
      Jc.push(col);
    }
    var A = [], g = [];
    for (i2 = 0; i2 < NP; i2++) { A.push(new Array(NP).fill(0)); g.push(0); }
    for (i2 = 0; i2 < NP; i2++) {
      for (j2 = 0; j2 < NP; j2++) {
        var s1 = 0;
        for (k2 = 0; k2 < m; k2++) s1 += Jc[i2][k2] * Jc[j2][k2];
        A[i2][j2] = s1;
      }
      var s2 = 0;
      for (k2 = 0; k2 < m; k2++) s2 += Jc[i2][k2] * base[k2];
      g[i2] = -s2;
    }
    for (i2 = 0; i2 < NP; i2++) A[i2][i2] += lambda;
    var d = solve(A, g);
    if (!d) { lambda *= 8; if (lambda > 1e7) break; continue; }
    var trial = p.map(function (v, idx) { return v + d[idx]; });
    var tc = costOf(trial, N).cost;
    if (tc < cur) { p = trial; cur = tc; lambda = Math.max(lambda * 0.5, 1e-9); }
    else lambda *= 4;
  }

  var finalC = integ(p, 600);
  var total = finalC.ss[finalC.ss.length - 1];
  var terms = [], q4, pw2 = 1;
  for (q4 = 0; q4 < NC; q4++) {
    var co = p[q4];
    var txt = (Math.abs(co) < 1e-9 ? '' : ((co >= 0 ? (q4 ? ' + ' : '') : ' − ') + Math.abs(co).toFixed(3) + (q4 === 0 ? '' : (q4 === 1 ? 's' : 's' + q4))));
    if (txt) terms.push(txt);
  }
  return {
    name: 'κ(s) ' + (deg === 1 ? '一次' : deg === 2 ? '二次' : '三次'), k: NP,
    eval: function (t) { return atS(finalC, t * total); },
    expr: 'κ(s) = ' + (terms.join('') || '0') + '\n' +
      'θ₀ = ' + p[NC].toFixed(3) + ' rad　起点 (' + p[NC+1].toFixed(2) + ', ' + p[NC+2].toFixed(2) + ')\n' +
      '弧长 L = ' + total.toFixed(3) + '　已含 ∫κ′² 惩罚，曲率变化越少得分越高'
  };
}


/* 三点外接圆的曲率，用于找「最凸的点」 */
function curv3(p0, p1, p2) {
  var a = Math.hypot(p1.x-p0.x, p1.y-p0.y), b = Math.hypot(p2.x-p1.x, p2.y-p1.y),
      c = Math.hypot(p2.x-p0.x, p2.y-p0.y);
  var ar = Math.abs((p1.x-p0.x)*(p2.y-p0.y) - (p2.x-p0.x)*(p1.y-p0.y));
  if (ar < 1e-12) return 0;
  return 2*ar/(a*b*c);
}
function curvSmooth(pts, win) {
  var raw = [], i, out = [];
  for (i = 0; i < pts.length; i++) raw.push(0);
  for (i = 1; i < pts.length-1; i++) raw[i] = curv3(pts[i-1], pts[i], pts[i+1]);
  for (i = 0; i < pts.length; i++) {
    var s = 0, c = 0;
    for (var j = -win; j <= win; j++) {
      var t2 = i + j;
      if (t2 > 0 && t2 < pts.length-1) { s += raw[t2]; c++; }
    }
    out.push(c ? s/c : 0);
  }
  return out;
}

/* 抛物线·定轴：曲率最大处即顶点，该点切线垂直对称轴。
   轴先给初值，再在 ±6° 内扫一遍取残差最小——顶点定位受噪声影响会差一两度，
   而两度的轴偏差会让残差涨一个数量级。 */
function fitParabolaAxis() {
  if (PTS.length < 10) return null;
  var kv = curvSmooth(PTS, 4), best = -1, bv = -1, i;
  for (i = 3; i < PTS.length - 3; i++) if (kv[i] > bv) { bv = kv[i]; best = i; }
  if (best < 0 || bv <= 0) return null;
  var p0 = PTS[Math.max(0, best-3)], p2 = PTS[Math.min(PTS.length-1, best+3)];
  var tang = Math.atan2(p2.y-p0.y, p2.x-p0.x);
  var axis0 = tang + Math.PI/2;
  var vx = PTS[best].x, vy = PTS[best].y;
  var cosA = Math.cos(axis0 - Math.PI/2), sinA = Math.sin(axis0 - Math.PI/2);

  function frame(ax) {
    var d = ax - Math.PI/2, cd = Math.cos(d), sd = Math.sin(d);
    var q = [], j;
    for (j = 0; j < PTS.length; j++) {
      var dx = PTS[j].x - vx, dy = PTS[j].y - vy;
      q.push({ x: dx*cd + dy*sd, y: -dx*sd + dy*cd });
    }
    return q;
  }
  function fitAt(ax) {
    var q = frame(ax), j, sxx = 0, sxy = 0, sy = 0, syy = q.length, sxy2 = 0;
    for (j = 0; j < q.length; j++) {
      var xx = q[j].x*q[j].x;
      sxx += xx*xx; sxy += xx; sxy2 += xx*q[j].y; sy += q[j].y;
    }
    var det = sxx*syy - sxy*sxy;
    if (Math.abs(det) < 1e-12) return null;
    var a = (sxy2*syy - sxy*sy)/det, c = (sy*sxx - sxy*sxy2)/det;
    var ss = 0;
    for (j = 0; j < q.length; j++) { var e = q[j].y - (a*q[j].x*q[j].x + c); ss += e*e; }
    return { a: a, c: c, rms: Math.sqrt(ss/q.length) };
  }
  var bestFit = null, bestAx = axis0, off, f;
  for (off = -6; off <= 6.001; off += 0.5) {
    f = fitAt(axis0 + off*Math.PI/180);
    if (f && (!bestFit || f.rms < bestFit.rms)) { bestFit = f; bestAx = axis0 + off*Math.PI/180; }
  }
  if (!bestFit) return null;
  for (off = -0.5; off <= 0.5001; off += 0.05) {
    f = fitAt(bestAx + off*Math.PI/180);
    if (f && f.rms < bestFit.rms) { bestFit = f; bestAx = bestAx + off*Math.PI/180; }
  }

  var q = frame(bestAx), xmin = Infinity, xmax = -Infinity, j2;
  for (j2 = 0; j2 < q.length; j2++) { if (q[j2].x < xmin) xmin = q[j2].x; if (q[j2].x > xmax) xmax = q[j2].x; }
  var dF = bestAx - Math.PI/2, cF = Math.cos(dF), sF = Math.sin(dF);

  return {
    name: '抛物线·定轴', k: 5,
    eval: function (t) {
      var x = xmin + (xmax - xmin)*t;
      var y = bestFit.a*x*x + bestFit.c;
      return { x: vx + x*cF - y*sF, y: vy + x*sF + y*cF };
    },
    expr: '顶点 (' + vx.toFixed(2) + ', ' + vy.toFixed(2) + ')，对称轴倾角 ' +
      (bestAx*180/Math.PI).toFixed(1) + '°\n' +
      'y = ' + bestFit.a.toFixed(4) + '·x² ' + (bestFit.c >= 0 ? '+ ' : '− ') + Math.abs(bestFit.c).toFixed(4) +
      '（x 沿轴旋转后的横坐标）\n' +
      '开口' + (bestFit.a > 0 ? '向上' : '向下') + '，顶点由曲率极值点定位，轴角由 ±6° 扫描细化'
  };
}


/* 带符号曲率：三点叉积的符号决定弯向，用来找「κ 变号」的地方，也就是拐点 */
function signedCurv(pts, i) {
  var a = pts[i-1], b = pts[i], c = pts[i+1];
  var cr = (b.x-a.x)*(c.y-b.y) - (b.y-a.y)*(c.x-b.x);
  var l1 = Math.hypot(b.x-a.x, b.y-a.y), l2 = Math.hypot(c.x-b.x, c.y-b.y);
  if (l1 < 1e-12 || l2 < 1e-12) return 0;
  return cr / (l1 * l2);
}

/* 三次·定拐点：拐点是 κ 变号处（不是极值），用它的切线定初值，
   再扫一遍角度，每个角度做一次四系数线性拟合，取残差最小。 */
function fitCubicAxis() {
  if (PTS.length < 12) return null;
  var i, ksign = [], win = 3;
  for (i = 0; i < PTS.length; i++) ksign.push(0);
  for (i = 1; i < PTS.length-1; i++) {
    var sum = 0, c2 = 0;
    for (var j = -win; j <= win; j++) {
      var t2 = i+j;
      if (t2 > 0 && t2 < PTS.length-1) { sum += signedCurv(PTS, t2); c2++; }
    }
    ksign[i] = c2 ? sum/c2 : 0;
  }
  var infl = -1;
  for (i = 4; i < PTS.length-4; i++) {
    if (ksign[i] === 0) continue;
    for (var m = 1; m <= 6 && i+m < PTS.length-4; m++) {
      if (ksign[i+m] !== 0 && ksign[i+m]*ksign[i] < 0) { infl = i + (m>>1); break; }
    }
    if (infl > 0) break;
  }
  if (infl < 0) return null;

  var p0 = PTS[Math.max(0, infl-3)], p2 = PTS[Math.min(PTS.length-1, infl+3)];
  var th0 = Math.atan2(p2.y-p0.y, p2.x-p0.x);
  var cx0 = PTS[infl].x, cy0 = PTS[infl].y;

  function fitAt(th) {
    var cd = Math.cos(-th), sd = Math.sin(-th), rows = [], ys = [], j2;
    for (j2 = 0; j2 < PTS.length; j2++) {
      var dx = PTS[j2].x - cx0, dy = PTS[j2].y - cy0;
      var u = dx*cd - dy*sd, v = dx*sd + dy*cd;
      rows.push([u*u*u, u*u, u, 1]); ys.push(v);
    }
    var c = lstsq(rows, ys);
    if (!c) return null;
    var ss = 0;
    for (j2 = 0; j2 < rows.length; j2++) {
      var r = rows[j2];
      var e = c[0]*r[0] + c[1]*r[1] + c[2]*r[2] + c[3] - ys[j2];
      ss += e*e;
    }
    return { c: c, rms: Math.sqrt(ss/rows.length) };
  }

  var best = null, bestTh = th0, off, f;
  for (off = -40; off <= 40.001; off += 1) {
    f = fitAt(th0 + off*Math.PI/180);
    if (f && (!best || f.rms < best.rms)) { best = f; bestTh = th0 + off*Math.PI/180; }
  }
  if (!best) return null;
  for (off = -1; off <= 1.0001; off += 0.1) {
    f = fitAt(bestTh + off*Math.PI/180);
    if (f && f.rms < best.rms) { best = f; bestTh = bestTh + off*Math.PI/180; }
  }

  var cd2 = Math.cos(-bestTh), sd2 = Math.sin(-bestTh);
  var umin = Infinity, umax = -Infinity, q;
  for (q = 0; q < PTS.length; q++) {
    var dx2 = PTS[q].x - cx0, dy2 = PTS[q].y - cy0;
    var uu = dx2*cd2 - dy2*sd2;
    if (uu < umin) umin = uu; if (uu > umax) umax = uu;
  }
  var cf = Math.cos(bestTh), sf = Math.sin(bestTh), cc = best.c;

  return {
    name: '三次·定拐点', k: 6,
    eval: function (t) {
      var u = umin + (umax - umin)*t;
      var v = cc[0]*u*u*u + cc[1]*u*u + cc[2]*u + cc[3];
      return { x: cx0 + u*cf - v*sf, y: cy0 + u*sf + v*cf };
    },
    expr: '拐点 (' + cx0.toFixed(2) + ', ' + cy0.toFixed(2) + ')，参考轴倾角 ' +
      (bestTh*180/Math.PI).toFixed(1) + '°\n' +
      'v = ' + cc[0].toFixed(4) + 'u³ ' + (cc[1]>=0?'+ ':'− ') + Math.abs(cc[1]).toFixed(4) + 'u² ' +
      (cc[2]>=0?'+ ':'− ') + Math.abs(cc[2]).toFixed(4) + 'u ' +
      (cc[3]>=0?'+ ':'− ') + Math.abs(cc[3]).toFixed(4) + '\n' +
      '拐点由 κ 变号处定位；角度在 ±40° 内扫描，每个角度解一次线性最小二乘'
  };
}

function fitBezier(n) {
  var B = TT.map(function (t) {
    var r = [], i;
    for (i = 0; i <= n; i++) r.push(binom(n,i)*Math.pow(1-t,n-i)*Math.pow(t,i));
    return r;
  });
  var ax = lstsq(B, PTS.map(function (p) { return p.x; }));
  var ay = lstsq(B, PTS.map(function (p) { return p.y; }));
  if (!ax || !ay) return null;
  var ctr = [], i;
  for (i = 0; i < ax.length; i++) ctr.push('(' + ax[i].toFixed(2) + ',' + ay[i].toFixed(2) + ')');
  return {
    name: '贝塞尔 ' + n + ' 阶', k: 2*(n+1), bezier: { ax: ax, ay: ay, n: n },
    eval: function (t) {
      var x = 0, y = 0, i, b;
      for (i = 0; i <= n; i++) {
        b = binom(n,i)*Math.pow(1-t,n-i)*Math.pow(t,i);
        x += ax[i]*b; y += ay[i]*b;
      }
      return { x: x, y: y };
    },
    expr: 'P(t) = Σ C(' + n + ',i)(1−t)^(' + n + '−i) t^i Pᵢ\n控制点：' + ctr.join(' ')
  };
}

/* 单隐层 ReLU：等价于 N 段折线 */
function fitReLUnet(n) {
  if (!monoX()) {
    return { name: '神经网络 ReLU ' + n + ' 单元', k: 0, skip: true,
      why: '这一行是 y=f(x) 的单值网络，要求 x 单调。你这条曲线的 x 会折返，所以它不是函数图像。' +
        '但它照样是「线段堆砌」——去看「样条」组里的折线（分段线性）：那等于把 ReLU 网络用两次，x(t) 一条、y(t) 一条，拐点位置自由，不受 x 单调的限制。' };
  }
  var xs = [], ys = [], i;
  for (i = 0; i < PTS.length; i++) { xs.push(PTS[i].x); ys.push(PTS[i].y); }
  var xa = Math.min.apply(null, xs), xb = Math.max.apply(null, xs);
  var span = xb - xa;
  if (span < 1e-9) return null;
  var knots = [];
  for (i = 1; i <= n; i++) knots.push(xa + span * i / (n + 1));
  var B = xs.map(function (x) {
    var r = [1], j;
    for (j = 0; j < knots.length; j++) r.push(Math.max(0, x - knots[j]));
    return r;
  });
  var c = lstsq(B, ys);
  if (!c) return null;
  function yAt(x) {
    var y = c[0], j;
    for (j = 0; j < knots.length; j++) y += c[j+1] * Math.max(0, x - knots[j]);
    return y;
  }
  var terms = [];
  for (i = 0; i < knots.length && i < 4; i++)
    terms.push(c[i+1].toFixed(2) + '·ReLU(x−' + knots[i].toFixed(2) + ')');
  return {
    name: '神经网络 ReLU ' + n + ' 单元', k: n + 1, yfun: yAt,
    eval: function (t) { var x = xa + span * t; return { x: x, y: yAt(x) }; },
    expr: 'y = ' + c[0].toFixed(3) + ' + ' + terms.join(' + ') + (knots.length > 4 ? ' + …' : '') +
          '\n' + (n + 1) + ' 段折线：每个 ReLU 在断点处拐一次弯。' +
          '这就是「多层线性代数嵌套」在二维下的样子——没有激活函数就还是直线，加了 ReLU 才有折角。'
  };
}

/* ===== 极坐标 ===== */
function polarData(cx, cy) {
  var th = [], r = [], i, prev = null, acc = 0;
  for (i = 0; i < PTS.length; i++) {
    var ux = PTS[i].x - cx, uy = PTS[i].y - cy;
    var a0 = Math.atan2(uy, ux);
    if (prev === null) acc = a0;
    else {
      var d = a0 - prev;
      while (d > Math.PI) d -= 2*Math.PI;
      while (d < -Math.PI) d += 2*Math.PI;
      acc += d;
    }
    prev = a0; th.push(acc); r.push(Math.hypot(ux, uy));
  }
  return { th: th, r: r, th0: th[0], th1: th[th.length-1] };
}
function centerCandidates() {
  var cx = 0, cy = 0, i, out = [], span = 0;
  for (i = 0; i < PTS.length; i++) { cx += PTS[i].x; cy += PTS[i].y; }
  cx /= PTS.length; cy /= PTS.length;
  for (i = 0; i < PTS.length; i++) span = Math.max(span, Math.hypot(PTS[i].x-cx, PTS[i].y-cy));
  out.push({x:cx,y:cy});
  out.push({x:PTS[0].x,y:PTS[0].y});
  out.push({x:PTS[PTS.length-1].x,y:PTS[PTS.length-1].y});
  out.push({x:cx+span*0.25,y:cy});
  out.push({x:cx-span*0.25,y:cy});
  out.push({x:cx,y:cy+span*0.25});
  out.push({x:cx,y:cy-span*0.25});
  return out;
}
function polarBasis(kind, u) {
  if (kind === 'rose') return Math.cos(u);
  if (kind === 'cardioid') return Math.cos(u);
  if (kind === 'log') return Math.exp(u);
  if (kind === 'arch') return u;
  if (kind === 'fermat') return Math.sqrt(Math.max(u, 0));
  return 1 / Math.max(u, 0.06);
}

/* 给定形状参数，A 与 B 是线性的：r = A·f(u) + B */
function polarAB(kind, d, kk, phi) {
  /* 对数螺线必须在 ln r 空间拟合：r 指数增长，在 r 空间做最小二乘会被大 r 段主导，
     而且加 B 偏置就不再是等角螺线了 */
  if (kind === 'log') {
    var xs0 = [], ys0 = [], j;
    for (j = 0; j < d.r.length; j++) {
      if (d.r[j] > 1e-9) { xs0.push(kk * d.th[j]); ys0.push(Math.log(d.r[j])); }
    }
    var f0 = linearFit(xs0, ys0);
    if (!f0) return null;
    return { A: Math.exp(f0.a), B: 0 };
  }
  var B = [], y = [], i, u;
  for (i = 0; i < d.th.length; i++) {
    if (kind === 'log') u = kk * d.th[i];
    else if (kind === 'arch') u = d.th[i] - d.th0;
    else if (kind === 'fermat') u = d.th[i] - d.th0;
    else if (kind === 'hyp') u = d.th[i];
    else u = kk * d.th[i] + phi;
    var fv = polarBasis(kind, u);
    if (!isFinite(fv)) return null;
    B.push([fv, 1]);
    y.push(d.r[i]);
  }
  var c = lstsq(B, y);
  return c ? { A: c[0], B: c[1] } : null;
}

function polarErr(d, kind, kk, phi) {
  var ab = polarAB(kind, d, kk, phi);
  if (!ab) return Infinity;
  if (kind === 'log') {
    var e0 = 0, j0, pr0;
    for (j0 = 0; j0 < d.r.length; j0++) {
      if (d.r[j0] <= 1e-9) continue;
      pr0 = Math.log(Math.max(ab.A * Math.exp(kk * d.th[j0]), 1e-9));
      e0 += (pr0 - Math.log(d.r[j0])) * (pr0 - Math.log(d.r[j0]));
    }
    return e0;
  }
  var e = 0, i, u, fv, pr;
  for (i = 0; i < d.th.length; i++) {
    if (kind === 'log') u = kk * d.th[i];
    else if (kind === 'arch') u = d.th[i] - d.th0;
    else if (kind === 'fermat') u = d.th[i] - d.th0;
    else if (kind === 'hyp') u = d.th[i];
    else u = kk * d.th[i] + phi;
    fv = polarBasis(kind, u);
    if (!isFinite(fv)) return Infinity;
    pr = ab.A * fv + ab.B;
    e += (pr - d.r[i]) * (pr - d.r[i]);
  }
  return e;
}

/* 在给定中心上搜索形状参数：k 与相位 φ */
function polarSearch(d, kind) {
  var best = null, k, phi, e;
  if (kind === 'rose') {
    for (k = 0.2; k <= 10.01; k += 0.2) {
      for (phi = 0; phi < Math.PI; phi += Math.PI / 8) {
        e = polarErr(d, kind, k, phi);
        if (!best || e < best.e) best = { e: e, k: k, phi: phi };
      }
    }
    /* 局部精修 */
    var bk = best.k, bp = best.phi, it;
    for (it = 0; it < 2; it++) {
      for (k = bk - 0.1; k <= bk + 0.101; k += 0.02) {
        for (phi = bp - 0.26; phi <= bp + 0.261; phi += 0.05) {
          e = polarErr(d, kind, k, phi);
          if (e < best.e) best = { e: e, k: k, phi: phi };
        }
      }
      bk = best.k; bp = best.phi;
    }
  } else if (kind === 'cardioid') {
    for (phi = 0; phi < 2 * Math.PI; phi += Math.PI / 16) {
      e = polarErr(d, kind, 1, phi);
      if (!best || e < best.e) best = { e: e, k: 1, phi: phi };
    }
  } else if (kind === 'log') {
    for (k = -2; k <= 2.001; k += 0.04) {
      e = polarErr(d, kind, k, 0);
      if (!best || e < best.e) best = { e: e, k: k, phi: 0 };
    }
  } else {
    e = polarErr(d, kind, 1, 0);
    best = { e: e, k: 1, phi: 0 };
  }
  return best;
}

function fitPolar2(kind) {
  var cands = centerCandidates(), best = null, i;
  /* 先按 r 空间误差粗筛，再按几何误差定稿——
     两者在 r 很大时不一致，必须用几何误差收尾 */
  cands.forEach(function (c) {
    var d = polarData(c.x, c.y);
    var b = polarSearch(d, kind);
    if (!b || !isFinite(b.e)) return;
    if (!best || b.e < best.b.e) best = { c: c, d: d, b: b };
  });
  if (!best) return null;

  var kk = best.b.k, ph = best.b.phi;
  function geoScore(cx, cy) {
    var d2 = polarData(cx, cy);
    var ab2 = polarAB(kind, d2, kk, ph);
    if (!ab2) return null;
    var cv2 = polarCurve2(kind, ab2, kk, ph, d2, cx, cy);
    return { rmse: errorOf(cv2).rmse, max: 0, ab: ab2, d: d2 };
  }

  var cur = geoScore(best.c.x, best.c.y);
  if (!cur) return null;

  var cx0 = 0, cy0 = 0, span = 0;
  for (i = 0; i < PTS.length; i++) { cx0 += PTS[i].x; cy0 += PTS[i].y; }
  cx0 /= PTS.length; cy0 /= PTS.length;
  for (i = 0; i < PTS.length; i++) span = Math.max(span, Math.hypot(PTS[i].x - cx0, PTS[i].y - cy0));

  var it, a, b2, bx, by, step, g2;
  for (it = 0; it < 3; it++) {
    step = span * 0.055 * Math.pow(0.36, it);
    bx = best.c.x; by = best.c.y;
    for (a = -1; a <= 1; a++) {
      for (b2 = -1; b2 <= 1; b2++) {
        if (!a && !b2) continue;
        g2 = geoScore(bx + a * step, by + b2 * step);
        if (g2 && g2.rmse < cur.rmse) {
          best.c = { x: bx + a * step, y: by + b2 * step };
          cur = g2;
        }
      }
    }
  }

  var finalCv = polarCurve2(kind, cur.ab, kk, ph, cur.d, best.c.x, best.c.y);
  var finalE = errorOf(finalCv);
  return { A: cur.ab.A, B: cur.ab.B, k: kk, phi: ph,
           cx: best.c.x, cy: best.c.y, d: cur.d,
           rmse: finalE.rmse, max: finalE.max };
}

function polarCurve2(kind, ab, kk, phi, d, cx, cy) {
  var th0 = d.th0, th1 = d.th1;
  return {
    eval: function (t) {
      var th = th0 + (th1 - th0) * t, u;
      if (kind === 'log') u = kk * th;
      else if (kind === 'arch') u = th - th0;
      else if (kind === 'fermat') u = th - th0;
      else if (kind === 'hyp') u = th;
      else u = kk * th + phi;
      var r = ab.A * polarBasis(kind, u) + ab.B;
      return { x: cx + r * Math.cos(th), y: cy + r * Math.sin(th) };
    }
  };
}

function polarCandidate(kind, label, kc) {
  var f = fitPolar2(kind);
  if (!f) return null;
  var d = f.d, th0 = d.th0, th1 = d.th1;
  var evalFn = function (t) {
    var th = th0 + (th1 - th0) * t, u;
    if (kind === 'log') u = f.k * th;
    else if (kind === 'arch') u = th - th0;
    else if (kind === 'fermat') u = th - th0;
    else if (kind === 'hyp') u = th;
    else u = f.k * th + f.phi;
    var r = f.A * polarBasis(kind, u) + f.B;
    return { x: f.cx + r * Math.cos(th), y: f.cy + r * Math.sin(th) };
  };
  var ex = '';
  if (kind === 'rose') {
    ex = 'r = A·cos(kθ + φ) + B\nA = ' + f.A.toFixed(4) + '，k = ' + f.k.toFixed(3) +
         '，φ = ' + f.phi.toFixed(3) + '，B = ' + f.B.toFixed(4) +
         '\n花瓣数 ≈ ' + Math.round(2 * Math.abs(f.k)) + '　中心 (' + f.cx.toFixed(3) + ', ' + f.cy.toFixed(3) + ')';
  } else if (kind === 'log') {
    ex = 'r = A·e^(bθ) + B\nA = ' + f.A.toFixed(4) + '，b = ' + f.k.toFixed(4) + '，B = ' + f.B.toFixed(4) +
         '\n中心 (' + f.cx.toFixed(3) + ', ' + f.cy.toFixed(3) + ')';
  } else if (kind === 'cardioid') {
    ex = 'r = A·cos(θ + φ) + B\nA = ' + f.A.toFixed(4) + '，φ = ' + f.phi.toFixed(3) + '，B = ' + f.B.toFixed(4);
  } else if (kind === 'arch') {
    ex = 'r = A·(θ−θ₀) + B\nA = ' + f.A.toFixed(4) + '，B = ' + f.B.toFixed(4);
  } else if (kind === 'fermat') {
    ex = 'r = A·√(θ−θ₀) + B\nA = ' + f.A.toFixed(4) + '，B = ' + f.B.toFixed(4);
  } else {
    ex = 'r = A/θ + B\nA = ' + f.A.toFixed(4) + '，B = ' + f.B.toFixed(4);
  }
  return { name: label, k: kc, eval: evalFn, expr: ex, max: f.max, rmse: f.rmse };
}

/* ===== 直角函数族 ===== */
/* 直角函数族：y = A·f(x) + B
   形状参数（幂次 p 或指数率 b）网格搜索，A 与 B 线性解。
   这是「不改变结构、只让参数自由」在直角坐标下的形式。 */
function fitBaseFamily(kind) {
  var xs = [], ys = [], i;
  for (i = 0; i < PTS.length; i++) { xs.push(PTS[i].x); ys.push(PTS[i].y); }
  var xa = Math.min.apply(null, xs), xb = Math.max.apply(null, xs);
  var span = Math.max(xb - xa, 1e-9);
  var x0 = xa - span * 0.001;

  function basis(x, sh) {
    var u = x - x0;
    if (u <= 1e-9) u = 1e-9;
    if (kind === 'power') return Math.pow(u, sh);
    if (kind === 'exp') return Math.exp(sh * u);
    if (kind === 'log') return Math.log(u);
    return 1 / u;
  }
  function solveAB(sh) {
    var B = [], y = [], j, fv;
    for (j = 0; j < xs.length; j++) {
      fv = basis(xs[j], sh);
      if (!isFinite(fv)) return null;
      B.push([fv, 1]);
      y.push(ys[j]);
    }
    var c = lstsq(B, y);
    return c ? { A: c[0], B: c[1] } : null;
  }
  function errOf(sh) {
    var ab = solveAB(sh);
    if (!ab) return Infinity;
    var e = 0, j, pr;
    for (j = 0; j < xs.length; j++) {
      pr = ab.A * basis(xs[j], sh) + ab.B;
      if (!isFinite(pr)) return Infinity;
      e += (pr - ys[j]) * (pr - ys[j]);
    }
    return e;
  }

  var best = null, sh, e, it;
  if (kind === 'power') {
    for (sh = -3; sh <= 3.001; sh += 0.02) {
      e = errOf(sh);
      if (!best || e < best.e) best = { e: e, sh: sh };
    }
    /* 局部精修 */
    var b0 = best.sh;
    for (it = 0; it < 2; it++) {
      for (sh = b0 - 0.02; sh <= b0 + 0.0201; sh += 0.004) {
        e = errOf(sh);
        if (e < best.e) best = { e: e, sh: sh };
      }
      b0 = best.sh;
    }
  } else if (kind === 'exp') {
    for (sh = -8; sh <= 8.001; sh += 0.05) {
      e = errOf(sh);
      if (!best || e < best.e) best = { e: e, sh: sh };
    }
    var b1 = best.sh;
    for (it = 0; it < 2; it++) {
      for (sh = b1 - 0.05; sh <= b1 + 0.0501; sh += 0.01) {
        e = errOf(sh);
        if (e < best.e) best = { e: e, sh: sh };
      }
      b1 = best.sh;
    }
  } else {
    best = { e: errOf(1), sh: 1 };
  }
  if (!best || !isFinite(best.e)) return null;

  var ab = solveAB(best.sh);
  if (!ab) return null;
  var A = ab.A, Bv = ab.B, SH = best.sh;

  function yAt(x) { return A * basis(x, SH) + Bv; }
  var nm, ex;
  if (kind === 'power') {
    nm = '幂律 y=A(x−x₀)^p+B';
    ex = 'y = ' + A.toFixed(4) + '·(x−' + x0.toFixed(3) + ')^(' + SH.toFixed(4) + ') + ' + Bv.toFixed(4);
  } else if (kind === 'exp') {
    nm = '指数 y=A·e^(b(x−x₀))+B';
    ex = 'y = ' + A.toFixed(4) + '·e^(' + SH.toFixed(4) + '(x−' + x0.toFixed(3) + ')) + ' + Bv.toFixed(4);
  } else if (kind === 'log') {
    nm = '对数 y=A·ln(x−x₀)+B';
    ex = 'y = ' + A.toFixed(4) + '·ln(x−' + x0.toFixed(3) + ') + ' + Bv.toFixed(4);
  } else {
    nm = '反比例 y=A/(x−x₀)+B';
    ex = 'y = ' + A.toFixed(4) + '/(x−' + x0.toFixed(3) + ') + ' + Bv.toFixed(4);
  }
  return {
    name: nm, k: (kind === 'log' || kind === 'inv') ? 2 : 3,
    eval: function (t) { var x = xa + span * t; return { x: x, y: yAt(x) }; },
    expr: ex, yfun: yAt
  };
}

/* ===== 圆锥 ===== */
function fitConic() {
  var i0, cx = 0, cy = 0;
  for (i0 = 0; i0 < PTS.length; i0++) { cx += PTS[i0].x; cy += PTS[i0].y; }
  cx /= PTS.length; cy /= PTS.length;
  var sc = 0;
  for (i0 = 0; i0 < PTS.length; i0++)
    sc = Math.max(sc, Math.abs(PTS[i0].x-cx), Math.abs(PTS[i0].y-cy));
  if (sc < 1e-9) return null;

  /* 齐次最小二乘：不钉常数项，直接找零空间方向。
     旧写法钉成 1，曲线一经过归一化原点（弧线重心落在弧上）就会解出垃圾，
     半圆弧那条路径实测得到 NaN。 */
  var B = PTS.map(function (p) {
    var u = (p.x-cx)/sc, v = (p.y-cy)/sc;
    return [u*u, u*v, v*v, u, v, 1];
  });
  var cf = nullVector(B);
  if (!cf) return null;
  var qn = Math.hypot(cf[0], cf[1], cf[2]);
  if (!(qn > 1e-12)) return null;
  for (i0 = 0; i0 < cf.length; i0++) cf[i0] /= qn;

  var A = cf[0], Bb = cf[1], C = cf[2], D = cf[3], E = cf[4], F0 = cf[5];
  var disc = Bb*Bb - 4*A*C;
  var type = Math.abs(disc) < 1e-6 ? '抛物线' : (disc > 0 ? '双曲线' : '椭圆');
  if (Math.abs(A-C) < 1e-6 && Math.abs(Bb) < 1e-6) type = '圆';

  function Fv(p) {
    var u = (p.x-cx)/sc, v = (p.y-cy)/sc;
    return A*u*u + Bb*u*v + C*v*v + D*u + E*v + F0;
  }
  function grad(p) {
    var u = (p.x-cx)/sc, v = (p.y-cy)/sc;
    var gu = 2*A*u + Bb*v + D, gv = 2*C*v + Bb*u + E;
    return { x: gu/sc, y: gv/sc };
  }

  return { name: '圆锥曲线（' + type + '）', k: 5, implicit: true, F: Fv, grad: grad,
    coef: { A: A, B: Bb, C: C, D: D, E: E, F0: F0, cx: cx, cy: cy, sc: sc, type: type },
    expr: 'Ax² + Bxy + Cy² + Dx + Ey + F = 0\nA=' + A.toFixed(3) + ' B=' + Bb.toFixed(3) +
      ' C=' + C.toFixed(3) + ' D=' + D.toFixed(3) + ' E=' + E.toFixed(3) +
      ' F=' + F0.toFixed(3) +
      '\n判别式 B²−4AC = ' + disc.toFixed(3) + ' → ' + type };
}

/* 一般三次曲线：9 个系数，同样含交叉项 x²y、xy²，所以旋转与切变都在里面。
   和圆锥一样，一次线性最小二乘解完，不需要迭代。 */
function fitCubic() {
  if (PTS.length < 12) return null;
  var i0, cx = 0, cy = 0;
  for (i0 = 0; i0 < PTS.length; i0++) { cx += PTS[i0].x; cy += PTS[i0].y; }
  cx /= PTS.length; cy /= PTS.length;
  var sc = 0;
  for (i0 = 0; i0 < PTS.length; i0++)
    sc = Math.max(sc, Math.abs(PTS[i0].x - cx), Math.abs(PTS[i0].y - cy));
  if (sc < 1e-9) return null;

  var Bm = PTS.map(function (p) {
    var u = (p.x - cx) / sc, v = (p.y - cy) / sc;
    return [u*u*u, u*u*v, u*v*v, v*v*v, u*u, u*v, v*v, u, v, 1];
  });
  var c = nullVector(Bm);
  if (!c) return null;
  /* 尺度归一：让二次部分的 Frobenius 范数为 1，系数大小才有可比性 */
  var q = Math.hypot(c[0], c[1], c[2], c[3]) || 1;
  for (i0 = 0; i0 < c.length; i0++) c[i0] /= q;
  if (!isFinite(c[9]) || Math.abs(c[9]) < 1e-12) {
    /* 曲线经过归一化原点时常数项为 0，仍然可以画，只是不能除它 */
  }

  function Fv(p) {
    var u = (p.x - cx) / sc, v = (p.y - cy) / sc;
    return c[0]*u*u*u + c[1]*u*u*v + c[2]*u*v*v + c[3]*v*v*v +
           c[4]*u*u + c[5]*u*v + c[6]*v*v + c[7]*u + c[8]*v + c[9];
  }
  function grad(p) {
    var u = (p.x - cx) / sc, v = (p.y - cy) / sc;
    var fu = 3*c[0]*u*u + 2*c[1]*u*v + c[2]*v*v + 2*c[4]*u + c[5]*v + c[7];
    var fv = c[1]*u*u + 2*c[2]*u*v + 3*c[3]*v*v + c[5]*u + 2*c[6]*v + c[8];
    return { x: fu / sc, y: fv / sc };
  }
  return { name: '一般三次曲线', k: 9, implicit: true, F: Fv, grad: grad,
    expr: 'u = (x−' + cx.toFixed(2) + ')/' + sc.toFixed(2) + '，v 同理\n' +
      'c₁u³ + c₂u²v + c₃uv² + c₄v³ + c₅u² + c₆uv + c₇v² + c₈u + c₉v + c₁₀ = 0\n' +
      '系数：' + c.map(function (x) { return x.toFixed(3); }).join(', ') +
      '\n交叉项 u²v、uv² 非零即说明图形被转过或切过' };
}


/* ================= NURBS 解析权重 =================
   圆锥的有理二次表示不是拟合出来的，是算出来的。两种情形：

   ① 整圈椭圆/圆 → 拆成 4 段 90° 圆弧，每段权重 [1, √2/2, 1]，
      中间控制点是两端切线交点。权重就是 cos45°。
   ② 任意开弧（椭圆弧、抛物线、双曲线一支）→ 单段有理二次 Bézier：
      端点 P₀、P₂ 处的切线交于 P₁，肩点 M 是直线 S→P₁ 与圆锥的交点（S 为 P₀P₂ 中点），
      则 w = |M−S| / |P₁−M| = σ/(1−σ)，σ 是 M 在 S→P₁ 上的参数。
      抛物线会算出 σ=1/2，即 w=1——于是退化成普通二次 Bézier，正好对上
      「抛物线本身就是多项式曲线」这个事实。 */
function conicArcNURBS(G) {
  var A = G.A, B = G.B, C = G.C, D = G.D, E = G.E;
  function Fdat(x, y) {
    var u = (x - G.cx) / G.sc, v = (y - G.cy) / G.sc;
    return A*u*u + B*u*v + C*v*v + D*u + E*v + (G.F0 !== undefined ? G.F0 : 1);
  }
  function tang(p) {
    var u = (p.x - G.cx) / G.sc, v = (p.y - G.cy) / G.sc;
    var fx = 2*A*u + B*v + D, fy = 2*C*v + B*u + E;
    return { x: -fy, y: fx };
  }

  var P0 = PTS[0], P2 = PTS[PTS.length - 1];
  var t0 = tang(P0), t2 = tang(P2);
  var den = t0.x * t2.y - t0.y * t2.x;
  if (Math.abs(den) < 1e-14) return null;
  var dx = P2.x - P0.x, dy = P2.y - P0.y;
  var k0 = (dx * t2.y - dy * t2.x) / den;
  var P1 = { x: P0.x + t0.x * k0, y: P0.y + t0.y * k0 };
  if (!isFinite(P1.x) || !isFinite(P1.y)) return null;

  var S = { x: (P0.x + P2.x) / 2, y: (P0.y + P2.y) / 2 };
  var ex = P1.x - S.x, ey = P1.y - S.y;
  if (Math.hypot(ex, ey) < 1e-12) return null;

  /* F(S + σe) 是 σ 的二次式，采样三点定系数 */
  var c0 = Fdat(S.x, S.y);
  var c1 = Fdat(S.x + 0.5 * ex, S.y + 0.5 * ey);
  var c2 = Fdat(P1.x, P1.y);
  var bq = 4 * c1 - c2 - 3 * c0;
  var aq = c2 - c0 - bq;

  var roots = [];
  if (Math.abs(aq) < 1e-14) {
    if (Math.abs(bq) > 1e-14) roots.push(-c0 / bq);
  } else {
    var disc = bq * bq - 4 * aq * c0;
    if (disc >= 0) {
      var sq = Math.sqrt(disc);
      roots.push((-bq - sq) / (2 * aq), (-bq + sq) / (2 * aq));
    }
  }
  var sig = null, r, i;
  for (i = 0; i < roots.length; i++) {
    r = roots[i];
    if (r > 0.02 && r < 0.98 && (sig === null || Math.abs(r - 0.5) < Math.abs(sig - 0.5))) sig = r;
  }
  if (sig === null) return null;

  var w = sig / (1 - sig);
  if (!(w > 0.02) || w > 60) return null;

  var isParab = Math.abs(w - 1) < 0.02;
  var wLine = isParab ? ' 权重 w = 1.000（σ = 0.500）——抛物线退化成普通二次 Bézier'
                      : ' 权重 w = ' + w.toFixed(4) + '（σ = ' + sig.toFixed(4) + '，肩点位置）';

  return {
    name: 'NURBS 解析权重（' + (isParab ? '抛物线' : (G.type === '双曲线' ? '双曲线' : '椭圆') + '弧') + '）',
    k: 5,
    eval: function (t) {
      var m = 1 - t;
      var b0 = m*m, b1 = 2*t*m*w, b2 = t*t;
      var dn = b0 + b1 + b2;
      return { x: (b0*P0.x + b1*P1.x + b2*P2.x) / dn,
               y: (b0*P0.y + b1*P1.y + b2*P2.y) / dn };
    },
    expr: 'C(t) = [(1−t)²P₀ + 2t(1−t)w·P₁ + t²P₂] / [(1−t)² + 2t(1−t)w + t²]\n' +
      'P₀ = (' + P0.x.toFixed(3) + ', ' + P0.y.toFixed(3) + ')\n' +
      'P₁ = (' + P1.x.toFixed(3) + ', ' + P1.y.toFixed(3) + ')　← 两端切线的交点\n' +
      'P₂ = (' + P2.x.toFixed(3) + ', ' + P2.y.toFixed(3) + ')\n' + wLine + '\n' +
      'w 由肩点唯一确定，不是搜出来的。这条曲线精确落在那条圆锥上，残留的误差全部来自圆锥本身'
  };
}

function fitNURBSanalytic(conic) {
  if (!conic || conic.skip || !conic.coef) return null;
  /* 圆锥本身贴不住，基于它构造的解析 NURBS 也就没有意义 */
  if (errorOf(conic).rmse > 0.12) return null;
  var G = conic.coef;
  var A = G.A, B = G.B, C = G.C, D = G.D, E = G.E;
  var det = 4 * A * C - B * B;

  /* 开弧：任何圆锥的一段都能用单段有理二次表示 */
  if (!isClosedNow()) return conicArcNURBS(G);

  /* 整圈：只有椭圆/圆做得了 4 段圆弧 */
  if (!(det > 0)) return null;

  var u0 = (B * E - 2 * C * D) / det;
  var v0 = (B * D - 2 * A * E) / det;
  var Fp = A*u0*u0 + B*u0*v0 + C*v0*v0 + D*u0 + E*v0 + 1;
  var tr = A + C, det2 = A*C - B*B/4;
  var disc = Math.sqrt(Math.max(tr*tr/4 - det2, 0));
  var l1 = tr/2 + disc, l2 = tr/2 - disc;
  if (!(l1 * l2 > 0)) return null;
  var a2 = -Fp / l1, b2 = -Fp / l2;
  if (!(a2 > 0) || !(b2 > 0)) return null;

  var sa = Math.sqrt(a2) * G.sc, sb = Math.sqrt(b2) * G.sc;
  var vx = B/2, vy = l1 - A;
  if (Math.hypot(vx, vy) < 1e-12) { vx = l1 - C; vy = B/2; }
  if (Math.hypot(vx, vy) < 1e-12) { vx = 1; vy = 0; }
  var phi = Math.atan2(vy, vx);
  var Cx = G.cx + u0 * G.sc, Cy = G.cy + v0 * G.sc;

  var ca = Math.cos(phi), sn = Math.sin(phi);
  function ep(t) {
    var ux = sa * Math.cos(t), vy2 = sb * Math.sin(t);
    return { x: Cx + ca*ux - sn*vy2, y: Cy + sn*ux + ca*vy2 };
  }
  function corner(t) {
    var ux = sa * (Math.cos(t) - Math.sin(t)), vy2 = sb * (Math.sin(t) + Math.cos(t));
    return { x: Cx + ca*ux - sn*vy2, y: Cy + sn*ux + ca*vy2 };
  }

  var W1 = Math.SQRT1_2, Q = [], kk;
  for (kk = 0; kk < 4; kk++) {
    var th = kk * Math.PI / 2;
    Q.push([ep(th), corner(th), ep(th + Math.PI / 2)]);
  }

  var evalN = function (t) {
    var u = t * 4, a = Math.floor(u);
    if (a > 3) a = 3; if (a < 0) a = 0;
    var s2 = u - a, m = 1 - s2;
    var P0 = Q[a][0], P1 = Q[a][1], P2 = Q[a][2];
    var b0 = m*m, b1 = 2*s2*m*W1, b2 = s2*s2;
    var den2 = b0 + b1 + b2;
    return { x: (b0*P0.x + b1*P1.x + b2*P2.x) / den2,
             y: (b0*P0.y + b1*P1.y + b2*P2.y) / den2 };
  };

  var isCircle = Math.abs(sa - sb) < 1e-4 * Math.max(sa, sb);
  var geomLine = isCircle
    ? '半径 r=' + ((sa + sb) / 2).toFixed(4) + '，中心 (' + Cx.toFixed(3) + ', ' + Cy.toFixed(3) + ')'
    : '半轴 a=' + sa.toFixed(4) + '，b=' + sb.toFixed(4) + '，中心 (' +
      Cx.toFixed(3) + ', ' + Cy.toFixed(3) + ')，转角 ' + (phi*180/Math.PI).toFixed(2) + '°';

  return {
    name: 'NURBS 解析权重（' + (isCircle ? '圆' : '椭圆') + '）', k: 5, nurbsAnalytic: true,
    eval: evalN,
    expr: 'C(u) = Σ Nᵢ(u)·wᵢ·Pᵢ ／ Σ Nᵢ(u)·wᵢ\n' +
      '4 段 90° 圆弧，9 个控制点，权重 [1, 0.707, 1, 0.707, 1, 0.707, 1, 0.707, 1]\n' +
      geomLine + '\n' +
      '0.707 就是 cos45°——不是拟合出来的，是圆弧的解析值\n' +
      '存储 18 个坐标 + 4 个权重，但独立自由度只有 5：「这是一条圆锥曲线」这个先验把其余全定死了'
  };
}

/* ===== CST ===== */
function fitCST(n) {
  if (!monoX()) {
    return { name: 'CST n=' + n, k: 0, skip: true,
      why: 'CST 只描述 y=f(x) 的单值函数，x 必须单调。你这条曲线的 x 会折返（闭合或绕回），所以用不了。要描述闭合轮廓，得把它拆成上下两支分别拟合——翼型就是这么做的。' };
  }
  var xs = PTS.map(function (p) { return p.x; });
  var xmin = Math.min.apply(null, xs), xmax = Math.max.apply(null, xs);
  if (xmax - xmin < 1e-6) return null;
  var B = PTS.map(function (p) {
    var u = (p.x-xmin)/(xmax-xmin);
    var cls = Math.sqrt(Math.max(u,0)) * (1-u), r = [], j;
    for (j = 0; j <= n; j++) r.push(cls*binom(n,j)*Math.pow(u,j)*Math.pow(1-u,n-j));
    return r;
  });
  var ay = lstsq(B, PTS.map(function (p) { return p.y; }));
  if (!ay) return null;
  return { name: 'CST n=' + n, k: n + 1, xmin: xmin, xmax: xmax,
    eval: function (u) {
      var uu = Math.max(0, Math.min(1, u));
      var cls = Math.sqrt(uu)*(1-uu), y = 0, j;
      for (j = 0; j <= n; j++) y += ay[j]*cls*binom(n,j)*Math.pow(uu,j)*Math.pow(1-uu,n-j);
      return y;
    },
    expr: 'y(ψ) = √ψ(1−ψ) · Σ aᵢ C(n,i) ψⁱ(1−ψ)^(n−i)\na = [' + ay.map(function(v){return v.toFixed(3);}).join(', ') + ']' };
}

/* ===== 傅里叶圆链：对复序列做 DFT ===== */
function dftChain(m) {
  if (PTS.length < 8) return null;
  var N = PTS.length, k, n, co = [], half = Math.floor(N/2);
  for (k = -half; k <= half; k++) {
    var re = 0, im = 0;
    for (n = 0; n < N; n++) {
      var ang = -2*Math.PI*k*n/N;
      re += PTS[n].x*Math.cos(ang) - PTS[n].y*Math.sin(ang);
      im += PTS[n].x*Math.sin(ang) + PTS[n].y*Math.cos(ang);
    }
    co.push({ k: k, re: re/N, im: im/N, mag: Math.hypot(re,im)/N });
  }
  var dc = null, rest = [];
  co.forEach(function (o) { if (o.k === 0) dc = o; else rest.push(o); });
  rest.sort(function (a, b) { return b.mag - a.mag; });
  return { dc: dc, terms: rest.slice(0, m) };
}



/* ================= B 样条 / NURBS（权重全 1 的特例） ================= */
function makeKnots(n, p) {
  var m = n + p + 1, knots = [], i, inner = n - p;
  for (i = 0; i <= p; i++) knots.push(0);
  for (i = 1; i < inner; i++) knots.push(i / inner);
  for (i = 0; i <= p; i++) knots.push(1);
  while (knots.length < m) knots.push(1);
  return knots;
}

function bsBasis(i, p, u, K) {
  /* clamped 节点在 u=1 处有 p+1 个重复值，p=0 层会同时命中多个基函数，
     导致 ΣN ≠ 1（单位分解被破坏）。把端点往内推一点点即可。 */
  if (u >= 1) u = 1 - 1e-9;
  if (u < 0) u = 0;
  if (p === 0) return (u >= K[i] && u < K[i + 1]) ? 1 : 0;
  var a = 0, b = 0;
  if (K[i + p] > K[i]) a = (u - K[i]) / (K[i + p] - K[i]) * bsBasis(i, p - 1, u, K);
  if (K[i + p + 1] > K[i + 1]) b = (K[i + p + 1] - u) / (K[i + p + 1] - K[i + 1]) * bsBasis(i + 1, p - 1, u, K);
  return a + b;
}

function fitBSpline(nCtrl, deg) {
  if (nCtrl <= deg) return null;
  var K = makeKnots(nCtrl, deg);
  var B = TT.map(function (t) {
    var row = [], i;
    for (i = 0; i < nCtrl; i++) row.push(bsBasis(i, deg, t, K));
    return row;
  });
  var ax = lstsq(B, PTS.map(function (p) { return p.x; }));
  var ay = lstsq(B, PTS.map(function (p) { return p.y; }));
  if (!ax || !ay) return null;
  var ctr = [], i;
  for (i = 0; i < nCtrl; i++) ctr.push('(' + ax[i].toFixed(2) + ',' + ay[i].toFixed(2) + ')');
  var isPoly = (deg === 1);
  return {
    name: isPoly ? ('折线 ' + (nCtrl - 1) + ' 段（分段线性）')
                 : ('B 样条 ' + deg + ' 次 · ' + nCtrl + ' 控制点'),
    k: 2 * nCtrl, spline: { ax: ax, ay: ay, K: K, deg: deg, n: nCtrl },
    eval: function (t) {
      var x = 0, y = 0, i, b;
      for (i = 0; i < nCtrl; i++) {
        b = bsBasis(i, deg, t, K);
        x += ax[i] * b; y += ay[i] * b;
      }
      return { x: x, y: y };
    },
    expr: isPoly
      ? ('折线的顶点就是控制点，段与段之间只有 G0 连续（切向会跳）：\n' + ctr.join(' ') +
         '\n它等价于把 ReLU 网络用两次——x(t) 一条折线、y(t) 一条折线。' +
         '\n所以「分段线性」这类曲线（科赫、海岸线、锯齿）该用它，不是用 y=f(x) 的 ReLU 网络。')
      : ('C(u) = Σ Nᵢ,ₚ(u)·Pᵢ　（' + deg + ' 次 B 样条，NURBS 在权重全为 1 时的特例）\n控制点：' + ctr.join(' '))
  };
}


/* ================= NURBS（权重自动优化） =================
   关键性质：权重 w 固定时，控制点是线性的。
   把曲线写成 x = Σ N·w·Px / Σ N·w，两边乘分母 S=ΣN·w：
       x·S = Σ N·(w·Px)
   所以 (w·Px) 可由线性最小二乘解出，再除以 w 得到控制点。
   权重本身用坐标下降在 {0.2…3} 里逐个搜。 */
function fitNURBS(nCtrl, deg, rounds) {
  if (nCtrl <= deg) return null;
  var K = makeKnots(nCtrl, deg);
  var N = TT.map(function (t) {
    var row = [], i;
    for (i = 0; i < nCtrl; i++) row.push(bsBasis(i, deg, t, K));
    return row;
  });
  var w = [], i;
  for (i = 0; i < nCtrl; i++) w.push(1);

  function solve() {
    var B = [], S = [], j;
    for (j = 0; j < N.length; j++) {
      var row = [], ssum = 0, k;
      for (k = 0; k < nCtrl; k++) {
        var v = N[j][k] * w[k];
        row.push(v);
        ssum += v;
      }
      B.push(row);
      S.push(ssum);
    }
    var rhsX = [], rhsY = [];
    for (j = 0; j < N.length; j++) {
      rhsX.push(PTS[j].x * S[j]);
      rhsY.push(PTS[j].y * S[j]);
    }
    var Ax = lstsq(B, rhsX), Ay = lstsq(B, rhsY);
    if (!Ax || !Ay) return null;
    var px = [], py = [];
    for (i = 0; i < nCtrl; i++) {
      px.push(Ax[i] / Math.max(w[i], 1e-6));
      py.push(Ay[i] / Math.max(w[i], 1e-6));
    }
    /* 必须把权重快照下来：坐标下降会继续改 w，
       旧解如果引用外部 w，画出来的就不是当初那条曲线了 */
    return { px: px, py: py, w: w.slice() };
  }

  function curveOf(sol) {
    var ww = sol.w;
    return function (t) {
      var nx = 0, ny = 0, den = 0, k;
      for (k = 0; k < nCtrl; k++) {
        var b = bsBasis(k, deg, t, K) * ww[k];
        nx += b * sol.px[k];
        ny += b * sol.py[k];
        den += b;
      }
      if (Math.abs(den) < 1e-12) return { x: 0, y: 0 };
      return { x: nx / den, y: ny / den };
    };
  }

  var sol = solve();
  if (!sol) return null;
  var best = quickErr({ eval: curveOf(sol) });

  /* 坐标下降：逐个权重试几个档位，谁降误差就用谁 */
  var grid = [0.2, 0.35, 0.55, 0.8, 1, 1.3, 1.8, 2.5, 3.2];
  var r, g, old, e;
  for (r = 0; r < (rounds || 2); r++) {
    for (i = 0; i < nCtrl; i++) {
      old = w[i];
      var bestW = old;
      for (g = 0; g < grid.length; g++) {
        w[i] = grid[g];
        var s2 = solve();
        if (!s2) continue;
        e = quickErr({ eval: curveOf(s2) });
        if (e < best) { best = e; bestW = grid[g]; sol = s2; }
      }
      w[i] = bestW;
    }
  }

  var ctr = [], ws = [];
  for (i = 0; i < nCtrl; i++) {
    ctr.push('(' + sol.px[i].toFixed(2) + ',' + sol.py[i].toFixed(2) + ')');
    ws.push(sol.w[i].toFixed(2));
  }
  return {
    name: 'NURBS ' + deg + ' 次 · ' + nCtrl + ' 控制点',
    k: 3 * nCtrl, nurbs: { px: sol.px, py: sol.py, w: w, K: K, deg: deg, n: nCtrl },
    eval: curveOf(sol),
    expr: 'C(u) = Σ Nᵢ,ₚ(u)·wᵢ·Pᵢ ／ Σ Nᵢ,ₚ(u)·wᵢ\n控制点：' + ctr.join(' ') +
      '\n权重：[' + ws.join(', ') + ']\n权重自动优化（坐标下降），' + (3 * nCtrl) + ' 个参数 = 控制点 ×2 + 权重'
  };
}

/* ================= 弹性样条（自然三次样条 = 最小弯曲能量） ================= */
function thomas(a, b, c, d) {
  var n = d.length, i;
  var cp = [], dp = [], x = [];
  cp[0] = c[0] / b[0];
  dp[0] = d[0] / b[0];
  for (i = 1; i < n; i++) {
    var m = b[i] - a[i] * cp[i - 1];
    if (Math.abs(m) < 1e-14) return null;
    cp[i] = c[i] / m;
    dp[i] = (d[i] - a[i] * dp[i - 1]) / m;
  }
  x[n - 1] = dp[n - 1];
  for (i = n - 2; i >= 0; i--) x[i] = dp[i] - cp[i] * x[i + 1];
  return x;
}

function naturalSpline(ts, ys) {
  var n = ts.length, i;
  if (n < 3) return null;
  var h = [], al = [], l = [], mu = [], z = [], c = [], b = [], d = [], a = [];
  for (i = 0; i < n - 1; i++) h.push(ts[i + 1] - ts[i]);
  for (i = 1; i < n - 1; i++) al.push(3 * ((ys[i + 1] - ys[i]) / h[i] - (ys[i] - ys[i - 1]) / h[i - 1]));
  l[0] = 1; mu[0] = 0; z[0] = 0;
  for (i = 1; i < n - 1; i++) {
    l[i] = 2 * (ts[i + 1] - ts[i - 1]) - h[i - 1] * mu[i - 1];
    mu[i] = h[i] / l[i];
    z[i] = (al[i - 1] - h[i - 1] * z[i - 1]) / l[i];
  }
  l[n - 1] = 1; z[n - 1] = 0; c[n - 1] = 0;
  for (i = n - 2; i >= 0; i--) {
    c[i] = z[i] - mu[i] * c[i + 1];
    b[i] = (ys[i + 1] - ys[i]) / h[i] - h[i] * (c[i + 1] + 2 * c[i]) / 3;
    d[i] = (c[i + 1] - c[i]) / (3 * h[i]);
  }
  a[0] = ys[0];
  for (i = 1; i < n; i++) a[i] = ys[i];
  return { ts: ts, a: a, b: b, c: c, d: d, h: h, n: n };
}

function evalNS(sp, t) {
  var n = sp.n, i = n - 2;
  while (i > 0 && t < sp.ts[i]) i--;
  var dt = t - sp.ts[i];
  return sp.a[i] + sp.b[i] * dt + sp.c[i] * dt * dt + sp.d[i] * dt * dt * dt;
}

function fitSpline(nKnots) {
  if (PTS.length < nKnots + 2) return null;
  var idx = [], i;
  for (i = 0; i < nKnots; i++) idx.push(Math.round(i * (PTS.length - 1) / (nKnots - 1)));
  var ts = idx.map(function (j) { return TT[j]; });
  var xs = idx.map(function (j) { return PTS[j].x; });
  var ys = idx.map(function (j) { return PTS[j].y; });
  var sx = naturalSpline(ts, xs), sy = naturalSpline(ts, ys);
  if (!sx || !sy) return null;
  return {
    name: '弹性样条 ' + nKnots + ' 节点',
    k: 2 * nKnots, xmin2: null,
    eval: function (t) { return { x: evalNS(sx, t), y: evalNS(sy, t) }; },
    expr: 'S(t) = 三次样条，节点 ' + nKnots + ' 个\n它等于「弯曲能量 ∫(κ′)² dt 取极小」的解——肥皂膜和弹性梁就是这个形状'
  };
}

/* ================= 径向基网络 RBF ================= */
function fitRBF(n) {
  var xs = [], ys = [], i;
  for (i = 0; i < PTS.length; i++) { xs.push(PTS[i].x); ys.push(PTS[i].y); }
  var xa = Math.min.apply(null, xs), xb = Math.max.apply(null, xs);
  var span = xb - xa;
  if (span < 1e-9) return null;
  var sig = span / (n - 1) * 0.9;
  var cen = [];
  for (i = 0; i < n; i++) cen.push(xa + span * i / (n - 1));
  var B = xs.map(function (x) {
    var row = [], j;
    for (j = 0; j < n; j++) {
      var z = (x - cen[j]) / sig;
      row.push(Math.exp(-z * z));
    }
    row.push(1);
    return row;
  });
  var c = lstsq(B, ys);
  if (!c) return null;
  function yAt(x) {
    var y = c[n], j;
    for (j = 0; j < n; j++) {
      var z = (x - cen[j]) / sig;
      y += c[j] * Math.exp(-z * z);
    }
    return y;
  }
  var terms = [];
  for (i = 0; i < n && i < 4; i++) terms.push(c[i].toFixed(2) + '·G(x;' + cen[i].toFixed(2) + ')');
  return {
    name: 'RBF 网络 ' + n + ' 核', k: n + 1, yfun: yAt,
    eval: function (t) { var x = xa + span * t; return { x: x, y: yAt(x) }; },
    expr: 'y = ' + c[n].toFixed(3) + ' + ' + terms.join(' + ') + (n > 4 ? ' + …' : '') +
      '\nG(x;c) = exp(−((x−c)/' + sig.toFixed(3) + ')²)，每个核只管自己附近一段'
  };
}

/* ================= 切比雪夫逼近 ================= */
function chebT(k, u) {
  if (k === 0) return 1;
  if (k === 1) return u;
  var t0 = 1, t1 = u, i, t2;
  for (i = 2; i <= k; i++) { t2 = 2 * u * t1 - t0; t0 = t1; t1 = t2; }
  return t1;
}

function fitCheb(n) {
  var B = TT.map(function (t) {
    var u = 2 * t - 1, row = [], i;
    for (i = 0; i <= n; i++) row.push(chebT(i, u));
    return row;
  });
  var ax = lstsq(B, PTS.map(function (p) { return p.x; }));
  var ay = lstsq(B, PTS.map(function (p) { return p.y; }));
  if (!ax || !ay) return null;
  return {
    name: '切比雪夫 ' + n + ' 阶', k: 2 * (n + 1),
    eval: function (t) {
      var u = 2 * t - 1, x = 0, y = 0, i, tk;
      for (i = 0; i <= n; i++) {
        tk = chebT(i, u);
        x += ax[i] * tk; y += ay[i] * tk;
      }
      return { x: x, y: y };
    },
    expr: 'x(t) = Σ aₖ Tₖ(2t−1)，y(t) = Σ bₖ Tₖ(2t−1)\nTₖ 是切比雪夫多项式：T₀=1，T₁=u，Tₖ₊₁=2uTₖ−Tₖ₋₁\n' +
      '在所有 n 阶多项式里，它的最大误差最小——这叫「最佳一致逼近」'
  };
}


/* ================= 符号回归（贪心前向选择） =================
   不预设基，而是从一个函数库里逐个挑「最能解释残差」的那一个。
   比遗传编程简单，但给出的是可读的式子。 */
function fitSymbolic(maxT) {
  if (!monoX()) return null;
  var xs = [], ys = [], i;
  for (i = 0; i < PTS.length; i++) { xs.push(PTS[i].x); ys.push(PTS[i].y); }
  var xa = Math.min.apply(null, xs), xb = Math.max.apply(null, xs);
  var span = Math.max(xb - xa, 1e-9);
  function z(x) { return (x - xa) / span; }

  var lib = [];
  function L(nm, fn) { lib.push({ name: nm, f: fn }); }
  L('1', function (u) { return 1; });
  L('u', function (u) { return u; });
  L('u²', function (u) { return u * u; });
  L('u³', function (u) { return u * u * u; });
  L('√u', function (u) { return Math.sqrt(Math.max(u, 0)); });
  L('1/u', function (u) { return 1 / Math.max(u, 0.06); });
  L('sin2πu', function (u) { return Math.sin(2 * Math.PI * u); });
  L('cos2πu', function (u) { return Math.cos(2 * Math.PI * u); });
  L('sin4πu', function (u) { return Math.sin(4 * Math.PI * u); });
  L('cos4πu', function (u) { return Math.cos(4 * Math.PI * u); });
  L('e^u', function (u) { return Math.exp(u); });
  L('ln u', function (u) { return Math.log(Math.max(u, 1e-6)); });
  L('tanh3u', function (u) { return Math.tanh(3 * u); });

  var chosen = [], res = ys.slice(), bestIC = Infinity, coef = null, bestSet = null;
  for (var t = 0; t < maxT; t++) {
    var bi = -1, bScore = 0, j, k;
    for (i = 0; i < lib.length; i++) {
      if (chosen.indexOf(i) >= 0) continue;
      var num = 0, den = 0;
      for (j = 0; j < xs.length; j++) {
        var g = lib[i].f(z(xs[j]));
        num += g * res[j]; den += g * g;
      }
      if (den < 1e-9) continue;
      var sc = num * num / den;
      if (sc > bScore) { bScore = sc; bi = i; }
    }
    if (bi < 0) break;
    chosen.push(bi);

    var B = xs.map(function (x) {
      return chosen.map(function (ci) { return lib[ci].f(z(x)); });
    });
    var c = lstsq(B, ys);
    if (!c) { chosen.pop(); break; }
    var bad2 = false, q0;
    for (q0 = 0; q0 < c.length; q0++) if (!isFinite(c[q0])) bad2 = true;
    if (bad2) { chosen.pop(); break; }

    var ss = 0;
    for (j = 0; j < xs.length; j++) {
      var pr = 0;
      for (k = 0; k < chosen.length; k++) pr += c[k] * lib[chosen[k]].f(z(xs[j]));
      res[j] = ys[j] - pr;
      if (!isFinite(res[j])) { ss = Infinity; break; }
      ss += res[j] * res[j];
    }
    var kk = chosen.length;
    var a = xs.length * 2 * Math.log(Math.max(ss / xs.length, 1e-12)) + kk * Math.log(xs.length * 2);
    /* 必须把「这一轮选了哪些项」跟着系数一起存下来。
       以前只存 coef，最后却拿末尾的 chosen 去配对——一旦中途 pop 过，
       两者长度就对不上，式子里会冒出 NaN·cos 这样的项。 */
    if (a < bestIC) { bestIC = a; coef = c.slice(); bestSet = chosen.slice(); }
  }
  if (!coef || !bestSet || !bestSet.length) return null;
  var chosen2 = bestSet;

  var terms = [];
  for (i = 0; i < chosen2.length; i++) {
    var v = coef[i];
    terms.push((v >= 0 ? ' + ' : ' − ') + Math.abs(v).toFixed(3) + '·' + lib[chosen2[i]].name);
  }
  function yAt(x) {
    var u = z(x), y = 0;
    for (var q = 0; q < chosen2.length; q++) y += coef[q] * lib[chosen2[q]].f(u);
    return y;
  }
  return {
    name: '符号回归 ' + chosen2.length + ' 项', k: chosen2.length, yfun: yAt,
    eval: function (t) { var x = xa + span * t; return { x: x, y: yAt(x) }; },
    expr: 'y =' + terms.join('') + '\n其中 u = (x − ' + xa.toFixed(3) + ') / ' + span.toFixed(3) +
      '\n从 13 个候选里贪心挑出 ' + chosen2.length + ' 个，BIC 决定停在哪一步'
  };
}

/* ================= 盒计数分形维数 ================= */
function boxDim(pts) {
  if (!pts || pts.length < 30) return null;
  /* 必须先把点加密到远多于格子数，否则小格子阶段「每点一格」，
     N 饱和、斜率被压到 0.7，光滑曲线会被误判成分形 */
  var densePts = pts.length >= 2000 ? pts : resample(pts, 2400);
  if (!densePts || densePts.length < 30) return null;
  pts = densePts;
  var xa = Infinity, xb = -Infinity, ya = Infinity, yb = -Infinity, i;
  for (i = 0; i < pts.length; i++) {
    if (pts[i].x < xa) xa = pts[i].x;
    if (pts[i].x > xb) xb = pts[i].x;
    if (pts[i].y < ya) ya = pts[i].y;
    if (pts[i].y > yb) yb = pts[i].y;
  }
  var w = Math.max(xb - xa, yb - ya);
  if (w < 1e-9) return null;
  var logs = [], k;
  for (k = 0; k < 7; k++) {
    var sz = w / Math.pow(2, k + 2);
    var set = {};
    var cnt = 0;
    for (i = 0; i < pts.length; i++) {
      var gx = Math.floor((pts[i].x - xa) / sz);
      var gy = Math.floor((pts[i].y - ya) / sz);
      var key = gx + ',' + gy;
      if (!set[key]) { set[key] = 1; cnt++; }
    }
    logs.push({ X: Math.log(1 / sz), Y: Math.log(cnt), n: cnt });
  }
  var n = logs.length, sx = 0, sy = 0, sxx = 0, sxy = 0;
  for (i = 0; i < n; i++) {
    sx += logs[i].X; sy += logs[i].Y;
    sxx += logs[i].X * logs[i].X; sxy += logs[i].X * logs[i].Y;
  }
  var den = n * sxx - sx * sx;
  if (Math.abs(den) < 1e-12) return null;
  var d = (n * sxy - sx * sy) / den;
  return { dim: d, pts: logs };
}

/* ===== 闭合曲线拆成上下两支 =====
   单值族要求 x 单调。闭合轮廓的 x 会折返，
   但若从 x 最小点切到 x 最大点，上下两条弧各自都满足单值。 */
function isClosedNow() {
  if (PTS.length < 8) return false;
  var per = 0, i;
  for (i = 1; i < PTS.length; i++)
    per += Math.hypot(PTS[i].x - PTS[i - 1].x, PTS[i].y - PTS[i - 1].y);
  return Math.hypot(PTS[0].x - PTS[PTS.length - 1].x,
                    PTS[0].y - PTS[PTS.length - 1].y) < 0.07 * per;
}

function splitArcs() {
  var n = PTS.length, i, i0 = 0, i1 = 0;
  for (i = 0; i < n; i++) {
    if (PTS[i].x < PTS[i0].x) i0 = i;
    if (PTS[i].x > PTS[i1].x) i1 = i;
  }
  if (i0 === i1) return null;
  var a1 = [], a2 = [], k;
  for (k = i0; ; k = (k + 1) % n) { a1.push(PTS[k]); if (k === i1 || a1.length > n) break; }
  for (k = i0; ; k = (k - 1 + n) % n) { a2.push(PTS[k]); if (k === i1 || a2.length > n) break; }
  if (a1.length < 5 || a2.length < 5) return null;
  return [a1, a2];
}

function withPts(pts, fn) {
  var sP = PTS, sT = TT;
  PTS = pts;
  TT = pts.map(function (_, i) { return i / (pts.length - 1); });
  var r = fn();
  PTS = sP; TT = sT;
  return r;
}

function fitSplit(name, kEach, fn) {
  var arcs = splitArcs();
  if (!arcs) return null;
  var parts = [], ss = 0, mx = 0, ok = true;
  arcs.forEach(function (arc) {
    var res = withPts(arc, function () {
      var f = fn();
      if (!f || f.skip) return null;
      return { f: f, e: errorOf(f) };
    });
    if (!res) { ok = false; return; }
    parts.push(res.f);
    ss += res.e.rmse * res.e.rmse * arc.length;
    mx = Math.max(mx, res.e.max);
  });
  if (!ok || parts.length !== 2) return null;
  return { name: name, k: kEach * 2, parts: parts,
           rmse: Math.sqrt(ss / PTS.length), max: mx };
}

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
