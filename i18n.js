// SPDX-License-Identifier: AGPL-3.0-or-later
// Copyright (C) 2026 shenhunyan — https://github.com/shenhunyan/math-map
/* 数学地图 · 双语数据层
   ------------------------------------------------------------------
   静态文案走 HTML 里的 .zh / .en 两个 span，由 <html class="lang-xx"> 控制显隐；
   动态内容（课程格的名字与说明）走这里的两张表。
   语言来源优先级：地址栏 ?lang= → localStorage → 默认中文。 */
(function (w) {
  var KEY = 'math-map-lang';

  var NAMES = {
    s_frac: 'Fractions and decimals',
    s_letter: 'Using letters to represent numbers',
    s_area: 'Perimeter and area',
    s_prop: 'Patterns and direct proportion',
    s_coord: 'Number pairs and coordinate systems',
    s_stat: 'Mean, median and mode',
    j_real: 'Irrational numbers and real numbers',
    j_quad: 'Quadratic equations in one unknown',
    j_pyth: 'The Pythagorean theorem',
    j_func: 'First- and second-degree functions',
    j_sys: 'Systems of linear equations in two unknowns',
    j_prob: 'Frequency and probability',
    g_cplx: 'Complex numbers and the complex plane',
    g_seq: 'Number sequences',
    g_conic: 'Conic sections',
    g_trig: 'Trigonometric functions',
    g_mat: 'Matrices and determinants (introductory)',
    g_dist: 'Distribution tables and expectation',
    b_real: 'Completeness of the real numbers and the structure of number systems',
    b_linsys: 'Structure of the solution set of linear systems',
    b_vec3: 'Analytic geometry in space',
    b_calc: 'Limits, derivatives, integrals and series',
    b_linalg: 'Linear algebra',
    b_prob: 'Probability theory and mathematical statistics'
  };

  var NOTES = {
    s_frac: 'What matters in primary school is not speed. It is knowing that every number has one fixed place on the number line, and that a fraction and a decimal are two spellings of that place.',
    s_letter: 'A balance is the original picture of an equation: add the same thing to both sides and it stays level. The chickens-and-rabbits trick and a system of equations are the same move written two ways — both count the extra legs.',
    s_area: 'Area is not a formula. It is how many unit squares it takes to cover the shape. The formula is only a fast way of counting them.',
    s_prop: 'Direct proportion is a straight line through the origin. It is the first function graph a child can actually read.',
    s_coord: 'Coordinates are the foundation of the whole map. Linear algebra, analytic geometry, function graphs — all of it grows from here.',
    s_stat: 'One set of numbers, three kinds of middle: the mean reads the total, the median reads the position, the mode reads the frequency. They agree only on symmetric data.',
    j_real: 'The gap between the rationals and the reals is not simply that there are holes. It is three separate facts: a cut with no point at it, an uncountable set, an approximation that never arrives.',
    j_quad: 'Solving the equation means finding where the curve meets the x-axis. The moment those crossings vanish, real roots become complex ones.',
    j_pyth: 'One theorem, four ways to see it: conservation of area, similar triangles, a rearranged trapezium, numerical search. Knowing two of them is what understanding means here.',
    j_func: 'Functions are the dividing line of middle school: before it you study numbers, after it you study relations.',
    j_sys: '"No solution" is not a mistake in the arithmetic. It is two parallel lines. The structure of the system decides whether a solution exists — this is where linear algebra starts.',
    j_prob: 'Toss enough times and the frequency settles near the probability. That settling is not proved until university, under the law of large numbers.',
    g_cplx: 'A complex number is not imaginary. It is a point on the plane. The price of i² = −1 is that you can no longer compare two of them.',
    g_seq: 'Arithmetic sequences are read by the first difference, geometric ones by the ratio, polynomial ones by how many differences it takes to reach a constant. That sentence is the whole classification.',
    g_conic: 'One family of curves, four languages: eccentricity gives the shape, the general form carries the discriminant, the standard form gives the position after completing the square, the parametric form shows how it moves.',
    g_trig: 'Trigonometric functions are circular motion projected onto a line. Every periodic phenomenon is described with them.',
    g_mat: 'A matrix is not a table of numbers. It is an action: it takes the whole plane and pulls it somewhere.',
    g_dist: 'Expectation is not the most likely value. It is the long-run average. The two get confused constantly.',
    b_real: 'Every extension has a price. The rationals to the reals loses countability; the reals to the complex numbers loses order. That line of prices is the hidden axis of the whole map.',
    b_linsys: 'Whether a solution exists, and how many, is decided by rank rather than by the particular numbers. This is the step from solving problems to seeing structure.',
    b_vec3: 'The cross product exists only in three dimensions. That is a privilege of 3D, and the reason it does not generalise.',
    b_calc: 'A definite integral is infinitely many infinitely thin rectangles added up. The more rectangles, the closer they hug the curve — that is what a limit looks like.',
    b_linalg: 'Eigenvectors are the directions a transformation does not turn. Find them and a complicated transformation becomes a few simple stretches.',
    b_prob: 'Central limit theorem: whatever the original distribution, adding many independent copies approaches the normal. This is why statistics works at all.'
  };


  var ITEMS = {
    "s_frac": [
      "Natural numbers, integers, fractions, decimals",
      "Position on the number line",
      "Adding fractions with the same denominator / with different denominators",
      "Fractions and division",
      "Percent, first pass"
    ],
    "s_letter": [
      "Letters for unknowns",
      "Properties of equalities",
      "Simple equations",
      "Using equations on word problems",
      "Chickens and rabbits in one cage"
    ],
    "s_area": [
      "Rectangles and squares",
      "Triangles and parallelograms",
      "Circumference and area of a circle",
      "Composite figures",
      "Unit conversion"
    ],
    "s_prop": [
      "Patterns in number sequences",
      "Direct and inverse proportion",
      "Table → graph",
      "First look at coordinates",
      "Reading a relation off a graph"
    ],
    "s_coord": [
      "Rows and columns",
      "Number pairs",
      "The Cartesian plane",
      "Translating a point",
      "Direction and distance"
    ],
    "s_stat": [
      "Tables and bar charts",
      "Mean, median and mode",
      "When to use which",
      "The effect of an outlier",
      "Grouping and reading data"
    ],
    "j_real": [
      "Rational and irrational numbers",
      "Dense but not complete",
      "Countable vs uncountable",
      "Reals and the number line, one to one",
      "Approximation and significant figures"
    ],
    "j_quad": [
      "Factoring",
      "Completing the square",
      "The quadratic formula",
      "Discriminant Δ = b²−4ac",
      "Vieta's formulas"
    ],
    "j_pyth": [
      "Congruent triangles",
      "Similar triangles",
      "Proof by rearranging areas",
      "Pythagorean triples",
      "Properties of circles"
    ],
    "j_func": [
      "Linear functions",
      "Inverse proportion",
      "Quadratic functions",
      "Opening, vertex, axis of symmetry",
      "Solving equations and inequalities graphically"
    ],
    "j_sys": [
      "Substitution",
      "Elimination",
      "The solution is where two lines meet",
      "No solution and infinitely many",
      "Word problems"
    ],
    "j_prob": [
      "Random events",
      "Estimating probability from frequency",
      "Equally likely outcomes",
      "Tree diagrams and tables",
      "Probability of simple events"
    ],
    "g_cplx": [
      "The imaginary unit i² = −1",
      "What a complex number means geometrically",
      "Arithmetic on complex numbers",
      "Modulus and conjugate",
      "Trigonometric form"
    ],
    "g_seq": [
      "Arithmetic and geometric sequences",
      "General term and sum",
      "Levels of difference",
      "Mathematical induction",
      "Binomial theorem"
    ],
    "g_conic": [
      "Ellipse",
      "Hyperbola",
      "Parabola",
      "Eccentricity and directrix",
      "Standard form and general form",
      "Parametric equations"
    ],
    "g_trig": [
      "Radians",
      "Unit circle definition",
      "Reduction formulas",
      "Sum-to-product formulas",
      "Transforming the sine curve"
    ],
    "g_mat": [
      "2×2 determinants",
      "Matrix addition and multiplication",
      "Matrices as linear transformations",
      "Inverse matrices",
      "(optional in some textbooks)"
    ],
    "g_dist": [
      "Discrete random variables",
      "Distribution tables",
      "Expectation and variance",
      "Binomial distribution",
      "First look at the normal"
    ],
    "b_real": [
      "Completeness (least upper bound)",
      "Dedekind cuts",
      "Cauchy sequences",
      "The complex field and algebraic closure",
      "Cardinality and countability",
      "Ordered fields and the loss of order"
    ],
    "b_linsys": [
      "Gaussian elimination",
      "Rank and existence of solutions",
      "Fundamental system and general solution",
      "Homogeneous and inhomogeneous",
      "Dimension of the solution space"
    ],
    "b_vec3": [
      "Coordinates in space",
      "Equations of planes and lines",
      "Dot, cross and scalar triple product",
      "Surfaces and curves",
      "Quadric surfaces"
    ],
    "b_calc": [
      "Limits and continuity",
      "Derivatives and differentials",
      "Mean value theorems",
      "Indefinite and definite integrals",
      "Multivariable calculus and multiple integrals",
      "Series and convergence tests",
      "Ordinary differential equations"
    ],
    "b_linalg": [
      "Vector spaces and subspaces",
      "Linear dependence and bases",
      "Linear maps and matrix representation",
      "Eigenvalues and eigenvectors",
      "Diagonalisation",
      "Quadratic forms and definiteness"
    ],
    "b_prob": [
      "Random variables and distribution functions",
      "Expectation, variance, covariance",
      "Law of large numbers and the central limit theorem",
      "Parameter estimation",
      "Hypothesis testing",
      "Regression"
    ]
  };

  function pick() {
    var q = null;
    try { q = new URLSearchParams(location.search).get('lang'); } catch (e) {}
    if (q === 'en' || q === 'zh') return q;
    var s = null;
    try { s = localStorage.getItem(KEY); } catch (e) {}
    return (s === 'en') ? 'en' : 'zh';
  }

  var CUR = pick();

  function applyClass(l) {
    document.documentElement.className = 'lang-' + l;
    document.documentElement.lang = (l === 'zh') ? 'zh-CN' : 'en';
  }
  applyClass(CUR);

  document.addEventListener('DOMContentLoaded', function () {
    if (CUR === 'en') { try { localize(document.body); } catch (e) {} }
    /* 如果这份 HTML 不在 math-map/ 目录里（比如复制到别处单独打开），
       导航里的相对链接会指到不存在的文件，这里补上前缀。 */
    if (!/\/math-map\//.test(location.pathname)) {
      var as = document.querySelectorAll('nav a[href$=".html"]');
      for (var k = 0; k < as.length; k++) {
        if (as[k].getAttribute('href').indexOf('math-map/') !== 0) {
          as[k].setAttribute('href', 'math-map/' + as[k].getAttribute('href'));
        }
      }
    }
    var ins = document.querySelectorAll('[data-ph-zh]');
    for (var i = 0; i < ins.length; i++) {
      ins[i].setAttribute('placeholder',
        (CUR === 'en') ? (ins[i].getAttribute('data-ph-en') || '') : (ins[i].getAttribute('data-ph-zh') || ''));
    }
  });

  w.MM_ITEMS = function (id, zhArr) {
    return (CUR === 'en' && ITEMS[id]) ? ITEMS[id] : zhArr;
  };

  /* ---- 逐串替换：把页面里残余的中文文本节点换成英文 ----
     只做「整段完全相等」的替换，避免错切；跳过 .zh/.en 包裹的节点，
     否则切回中文时会把英文留在中文格里。 */
  function inLangSpan(node) {
    var p = node.parentNode;
    while (p && p !== document.body) {
      if (p.classList && (p.classList.contains('zh') || p.classList.contains('en'))) return true;
      p = p.parentNode;
    }
    return false;
  }

  function localize(root) {
    var D = w.MM_STR || {};
    if (!D || !Object.keys(D).length) return 0;
    /* 全角空格 / 多空格是主要的不匹配来源，查表前统一归一化 */
    var NORM = null;
    function norm(x) { return x.replace(/\u3000/g, ' ').replace(/\s+/g, ' ').trim(); }
    function lookup(t) {
      if (D[t]) return D[t];
      if (!NORM) { NORM = {}; for (var q in D) { NORM[norm(q)] = D[q]; } }
      var v = NORM[norm(t)];
      return (v && v !== t) ? v : null;
    }
    var hits = 0;
    var touched = [];

    /* 第一遍：整块元素完全匹配 → 换成纯文本。
       带 <b> 等内联标签的段落只能这样处理，否则会把一句话拆成
       前半英文后半中文。 */
    /* 块级容器 + i/b。i 与 b 必须包含进来：说明段整段写在 <i> 里、
       强调词写在 <b> 里，若排除它们，字典里即使有整段译文也命中不了
       （症状：英文模式下长段落仍是中文，重跑 localize 也不变）。
       仍是"整块 textContent 完全匹配才替换"，不会把一句话拦腰截断。 */
    var SEL = 'div,p,li,td,th,h1,h2,h3,h4,figcaption,footer,section,aside,blockquote,dt,dd,summary,label,i,b';
    var els = root.querySelectorAll(SEL);
    for (var i = 0; i < els.length; i++) {
      var e = els[i];
      if (inLangSpan(e)) continue;
      var t = (e.textContent || '').trim();
      var tr = t ? lookup(t) : null;
      if (!tr) continue;
      if (e.querySelector && e.querySelector('canvas')) continue;
      e.textContent = tr;
      touched.push(e);
      hits++;
    }

    function insideTouched(node) {
      var p = node.parentNode;
      while (p && p !== root) {
        for (var k = 0; k < touched.length; k++) if (touched[k] === p) return true;
        p = p.parentNode;
      }
      return false;
    }

    /* 第二遍：剩下的文本节点，只在「父元素里只有这一个文本节点」时替换，
       避免把一句话切一半。 */
    var it = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        var p = n.parentNode;
        if (!p) return NodeFilter.FILTER_REJECT;
        var tag = p.nodeName;
        if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'CANVAS') return NodeFilter.FILTER_REJECT;
        if (!n.nodeValue || !n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    var n;
    while ((n = it.nextNode())) {
      if (insideTouched(n) || inLangSpan(n)) continue;
      /* 只在「这个文本节点就是父元素的全部内容」时替换。
         否则一句话会被 <b> 切成三段，只换中间那段，就成了半英半中。 */
      var par = n.parentNode;
      var raw = n.nodeValue, t2 = raw.trim();
      if (!par || (par.textContent || '').trim() !== t2) continue;
      /* 行内元素经常是「一句话被拆成几个兄弟节点」的一段，
         单独替换它就会得到半中半英。整段没被包进块级容器时，宁可不翻。 */
      if (/^(B|I|EM|STRONG|SPAN|A|SMALL|CODE)$/.test(par.nodeName)) continue;
      var tr2 = lookup(t2);
      if (!tr2) continue;
      n.nodeValue = raw.replace(t2, tr2);
      hits++;
    }

    /* 第三遍：整段匹配不到的，多半是「固定词 + 运行时变量」拼出来的，
       例如「小学　·　数系与运算」「分母从 3 变到 10」。
       只对短节点做「长词优先」的子串替换，长度上限 40 字，
       避免把长句拆碎——那是比不翻更糟的结果。 */
    var SHORT = null;
    if (!SHORT) {
      SHORT = [];
      for (var kk in D) {
        var klen = kk.length;
        if (klen >= 2 && klen <= 6 && !/[。！？；，、]/.test(kk)) SHORT.push(kk);
      }
      SHORT.sort(function (a, b) { return b.length - a.length; });
    }
    var it3 = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        var p3 = n.parentNode;
        if (!p3) return NodeFilter.FILTER_REJECT;
        var tg = p3.nodeName;
        if (tg === 'SCRIPT' || tg === 'STYLE' || tg === 'CANVAS') return NodeFilter.FILTER_REJECT;
        var v3 = (n.nodeValue || '').trim();
        if (!v3 || v3.length > 40) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    var n3;
    while ((n3 = it3.nextNode())) {
      if (insideTouched(n3) || inLangSpan(n3)) continue;
      var v4 = n3.nodeValue, changed = false;
      for (var si = 0; si < SHORT.length; si++) {
        var key = SHORT[si];
        if (v4.indexOf(key) >= 0) { v4 = v4.split(key).join(D[key]); changed = true; }
      }
      /* 只有整段彻底变干净才采用。留下半个汉字的（例如「二次型」→「Degree 2型」）
         一律回退——那比不翻更难看，也更误导。 */
      if (changed && !/[\u4e00-\u9fff]/.test(v4)) { n3.nodeValue = v4; hits++; }
    }

    var attrs = root.querySelectorAll('[title],[placeholder],[aria-label]');
    for (var j = 0; j < attrs.length; j++) {
      var el = attrs[j];
      ['title', 'placeholder', 'aria-label'].forEach(function (a) {
        var v = el.getAttribute(a);
        var tv = v ? lookup(v.trim()) : null;
        if (tv) { el.setAttribute(a, tv); hits++; }
      });
    }
    return hits;
  }


  /* 图表里的字是画布画上去的，DOM 替换碰不到。钩住 fillText，
     英文模式下先查一次表——这一处能一次覆盖所有小图里的标签。 */
  (function () {
    if (typeof CanvasRenderingContext2D === 'undefined') return;
    var orig = CanvasRenderingContext2D.prototype.fillText;
    CanvasRenderingContext2D.prototype.fillText = function (t, x, y, mw) {
      try {
        if (CUR === 'en' && typeof t === 'string') {
          var D = w.MM_STR || {};
          if (D[t]) t = D[t];
        }
      } catch (e) {}
      return orig.call(this, t, x, y, mw);
    };
  })();

  w.MM_LOCALIZE = localize;
  w.MM_LANG = function () { return CUR; };
  w.MM_NAME = function (id, zh) { return (CUR === 'en' && NAMES[id]) ? NAMES[id] : zh; };
  w.MM_NOTE = function (id, zh) { return (CUR === 'en' && NOTES[id]) ? NOTES[id] : zh; };
  /* 原地切换，不跳转：预览服务器不接受带查询串的地址（会 403），
     而且刷新会丢掉滚动位置和已展开的视图。 */
  w.MM_SWITCH = function (l) {
    if (l !== 'zh' && l !== 'en') return;
    CUR = l;
    try { localStorage.setItem(KEY, l); } catch (e) {}
    applyClass(l);
    var ins = document.querySelectorAll('[data-ph-zh]');
    for (var i = 0; i < ins.length; i++) {
      ins[i].setAttribute('placeholder',
        (l === 'en') ? (ins[i].getAttribute('data-ph-en') || '') : (ins[i].getAttribute('data-ph-zh') || ''));
    }
    if (typeof w.MM_ONLANG === 'function') w.MM_ONLANG(l);
    if (l === 'en') localize(document.body);
  };
})(window);
