/* SPDX-License-Identifier: AGPL-3.0-or-later
 * MathML typesetter for Math Map (v1.39; ASCII aliases + row matrices v1.40).
 *
 * Turns the project's plain-text formulas (ASCII + Unicode math, e.g.
 * "x = [−b ± √(b² − 4ac)] / 2a", "∫ₐᵇ f = F(b) − F(a)", "[a b; c d]") into
 * real MathML so that the browser typesets them the way a mathematics journal
 * does: stacked fractions, radicals with a vinculum, limits above and below
 * ∫ / ∑ / lim, matrices with brackets — using the bundled STIX Two fonts.
 *
 * Public API (window.MM_MATH):
 *   formula(text)   -> '<math …>…</math>' for a standalone display formula
 *   inline(text)    -> '<math …>…</math>' for a formula inside a sentence
 *   rich(text)      -> escaped HTML with inline formulas embedded
 *   split(text)     -> [{math:bool, text}] segments (for tests/tools)
 */
(function (w) {
  'use strict';

  var FUNCS = {};  ('arcsin arccos arctan arsinh arcosh artanh sinh cosh tanh coth sin cos tan cot sec csc ' +
   'log ln lg exp lim limsup liminf max min sup inf argmax argmin det dim rank tr deg gcd lcm ' +
   'mod char ker im span adj sgn Var Cov Re Im Hom Ext Tor Gal Spec Frac Proj End Aut Res ann ' +
   'rank nullity trace sgn limsup liminf argmax argmin exp lp ' +
   'GL SL PGL PSL SO SU O U Sp').split(' ').forEach(function (f) { FUNCS[f] = 1; });

  var BIG = { '∑': '∑', 'Σ': '∑', '∫': '∫', '∬': '∬', '∭': '∭', '∮': '∮', '∏': '∏', '⋃': '⋃', '⋂': '⋂' };

  // v1.40: ASCII math words accepted inside a formula run (question bank / fitting lab).
  // They are turned into their Unicode operator tokens by the tokenizer and must
  // not count as unknown English words in looksLikeFormula().
  var ASCII_MATH = { sqrt: 1, pi: 1, int: 1, iint: 1, iiint: 1, oint: 1, sum: 1, prod: 1, oo: 1, infty: 1, det: 1 };

  // English function words that must never be swallowed into an inline formula
  // when a prose run is cut into space-separated tokens.
  var STOP_WORDS = {};
  ('an the is are was were be been being am of in on at to for from by with as and or but not ' +
   'if then than so such that this these those it its it’s we you they he she them his her our ' +
   'their there here where when while which who whom whose what how why all any each every some ' +
   'no nor only also both either neither very more most less least much many few other another ' +
   'same own too just can could may might must shall should will would do does did done have ' +
   'has had having into onto upon about above below over under between among through during ' +
   'before after until since because although though unless whether former latter one two ' +
   'mean means meant given let lets say says said see note call called case cases ' +
   'define defined definition theorem lemma proof hence thus therefore example examples ' +
   'holds hold iff then-then otherwise respectively indeed').split(' ').forEach(function (w) { STOP_WORDS[w] = 1; });

  var SUP = {
    '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9',
    '⁺': '+', '⁻': '−', '⁼': '=', '⁽': '(', '⁾': ')', 'ⁿ': 'n', 'ⁱ': 'i', 'ᵏ': 'k', 'ˡ': 'l',
    'ᵐ': 'm', 'ᵃ': 'a', 'ᵇ': 'b', 'ᶜ': 'c', 'ᵈ': 'd', 'ᵉ': 'e', 'ᶠ': 'f', 'ᵍ': 'g', 'ʰ': 'h',
    'ʲ': 'j', 'ᵒ': 'o', 'ᵖ': 'p', 'ʳ': 'r', 'ˢ': 's', 'ᵗ': 't', 'ᵘ': 'u', 'ᵛ': 'v', 'ʷ': 'w',
    'ˣ': 'x', 'ʸ': 'y', 'ᶻ': 'z', 'ᵀ': 'T', 'ᵝ': 'β', 'ᵞ': 'γ', 'ᵟ': 'δ', 'ᶿ': 'θ', 'ᵠ': 'φ', 'ᵡ': 'χ'
  };
  var SUB = {
    '₀': '0', '₁': '1', '₂': '2', '₃': '3', '₄': '4', '₅': '5', '₆': '6', '₇': '7', '₈': '8', '₉': '9',
    '₊': '+', '₋': '−', '₌': '=', '₍': '(', '₎': ')', 'ₐ': 'a', 'ₑ': 'e', 'ₒ': 'o', 'ₓ': 'x',
    'ₔ': 'ə', 'ₕ': 'h', 'ₖ': 'k', 'ₗ': 'l', 'ₘ': 'm', 'ₙ': 'n', 'ₚ': 'p', 'ₛ': 's', 'ₜ': 't',
    'ᵢ': 'i', 'ⱼ': 'j', 'ᵣ': 'r', 'ᵤ': 'u', 'ᵥ': 'v', 'ᵦ': 'β', 'ᵧ': 'γ', 'ᵨ': 'ρ', 'ᵩ': 'φ', 'ᵪ': 'χ'
  };
  var ACCENT = { '\u0300': '`', '\u0301': '´', '\u0302': 'ˆ', '\u0303': '˜', '\u0304': '¯', '\u0306': '˘', '\u0307': '˙', '\u0308': '¨', '\u20d7': '→' };
  var COMBINING = /\p{M}/u;

  var GREEK_LO = 'αβγδεζηθικλμνξοπρστυφχψωϕϵϑϖϱς';
  var GREEK_UP = 'ΓΔΘΛΞΠΣΦΨΩ';
  var LETTERLIKE = 'ℝℂℚℤℕℍℙℤ𝔸𝔹𝔻𝔼𝔽𝔾𝕂𝕃𝕄ℤ𝒜𝒟𝒰𝔄𝔭𝔽𝔭ℵ';

  var CLOSE_OF = { '(': ')', '[': ']', '{': '}', '⟨': '⟩', '⌊': '⌋', '⌈': '⌉' };

  // strong = characters that mark a run as mathematical (not merely a word)
  var STRONG = '=≠<>≤≥≈≅≃≡⇔→⇒↦∈∉⊂⊆⊃⊇∪∩±∓÷×·√∫∬∭∮∑Σ∏∂∇^_−+-';
  // characters allowed inside a mathematical run in prose
  // v1.40: ASCII - ? ' are admitted so that question-bank notation such as
  // "(2 + i)(3 - i) = ?" and "f'(e)" is not cut at the hyphen / question mark.
  var MATH_CHARS = (function () {
    var s = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ' +
      " +−-=<>≤≥≠≈≅≃≡⇔→⇒↦∈∉⊂⊆⊃⊇∪∩±∓÷×·∗∘√∫∬∭∮∑ΣΠ∏∂∇∀∃↔⋊⊕⊗∣‖^_()[]{}⟨⟩|/.,:;!?*\\%~′″'…⋯⋮⋱−∼\u2212⊢⊨⊬∘←⇀ħℏ∞𝒟∅⊊⊋⊏⊐⋂⋃⨁⨂";
    s += GREEK_LO + GREEK_UP + LETTERLIKE;
    Object.keys(SUP).forEach(function (c) { s += c; });
    Object.keys(SUB).forEach(function (c) { s += c; });
    Object.keys(ACCENT).forEach(function (c) { s += c; });
    return s;
  })();
  var MATH_CHAR_SET = {};
  Array.from(MATH_CHARS).forEach(function (c) { MATH_CHAR_SET[c] = 1; });

  function esc(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }
  function mo(v) { return '<mo>' + esc(v) + '</mo>'; }
  function mi(v, normal) { return '<mi' + (normal ? ' mathvariant="normal"' : '') + '>' + esc(v) + '</mi>'; }
  function mn(v) { return '<mn>' + esc(v) + '</mn>'; }
  function mrow(parts) {
    var list = (Array.isArray(parts) ? parts : Array.prototype.slice.call(arguments)).filter(function (x) { return x !== '' && x != null; });
    if (!list.length) return '';
    if (list.length === 1) return list[0];
    return '<mrow>' + list.join('') + '</mrow>';
  }
  function wrap(x) {
    if (!x) return '<mrow></mrow>';
    var depth = 0, roots = 0, i = 0;
    while (i < x.length) {
      var lt = x.indexOf('<', i);
      if (lt < 0) break;
      var gt = x.indexOf('>', lt);
      if (gt < 0) break;
      var tag = x.slice(lt + 1, gt);
      var closing = tag.charAt(0) === '/';
      var selfClose = tag.charAt(tag.length - 1) === '/';
      if (closing) depth--; else if (!selfClose) { if (depth === 0) roots++; depth++; }
      i = gt + 1;
    }
    return roots > 1 ? '<mrow>' + x + '</mrow>' : x;
  }
  function mfrac(num, den) { return '<mfrac>' + wrap(num) + wrap(den) + '</mfrac>'; }
  function msqrt(x) { return '<msqrt>' + wrap(x) + '</msqrt>'; }
  function isGreek(c) { return GREEK_LO.indexOf(c) >= 0 || GREEK_UP.indexOf(c) >= 0; }
  function isLetter(c) { return /[A-Za-z]/.test(c); }
  function isDigit(c) { return /[0-9]/.test(c); }
  function isLetterlike(c) { return LETTERLIKE.indexOf(c) >= 0; }

  // ------------------------------------------------------------------ tokenizer
  function tokenize(src) {
    var s = String(src == null ? '' : src).normalize('NFC');
    var toks = [];
    var i = 0;
    var pendingSpace = false;
    function push(kind, v, extra) {
      var t = { kind: kind, v: v, space: pendingSpace };
      pendingSpace = false;
      if (extra) for (var k in extra) t[k] = extra[k];
      toks.push(t);
    }
    while (i < s.length) {
      // read a full code point so astral script letters (𝒜 𝒟 𝔭 …) stay intact
      var cp = s.codePointAt(i);
      var step = cp > 0xFFFF ? 2 : 1;
      var ch = step === 2 ? String.fromCodePoint(cp) : s[i];
      if (step === 2) { push('var', ch, { normal: true }); i += 2; continue; }
      // combining accent attaches to the previous token
      if (ACCENT[ch]) {
        var prev = toks[toks.length - 1];
        if (prev && (prev.kind === 'var' || prev.kind === 'greek') && !prev.accent) {
          prev.accent = ACCENT[ch];
          i++;
          continue;
        }
        i++;
        continue;
      }
      if (ch === ' ' || ch === '\t' || ch === '\u00a0' || ch === '\u2009' || ch === '\u200a') { i++; pendingSpace = true; continue; }
      if (ch === '\u2061') { i++; continue; }
      // unicode superscript / subscript runs
      if (SUP[ch]) {
        var sup = '';
        while (i < s.length && SUP[s[i]]) { sup += SUP[s[i]]; i++; }
        push('sup', sup);
        continue;
      }
      if (SUB[ch]) {
        var sub = '';
        while (i < s.length && SUB[s[i]]) { sub += SUB[s[i]]; i++; }
        push('sub', sub);
        continue;
      }
      if (isDigit(ch)) {
        var num = '';
        while (i < s.length && (isDigit(s[i]) || (s[i] === '.' && isDigit(s[i + 1] || '')))) { num += s[i]; i++; }
        push('num', num);
        continue;
      }
      if (isLetter(ch)) {
        var rest = s.slice(i);
        var m = /^[A-Za-z]+/.exec(rest)[0];
        if (m.length > 1) {
          // v1.40: ASCII math aliases used by the question bank and the fitting
          // lab — sqrt(...), pi, int_a^b, sum, prod, oo/infty.  They are read
          // as their Unicode operators so the rest of the parser is unchanged.
          if (m === 'sqrt' && !isLetter(s[i + 4] || '')) { push('rad', '√'); i += 4; continue; }
          if (m === 'pi' && !isLetter(s[i + 2] || '')) { push('greek', 'π'); i += 2; continue; }
          if (m === 'infty' && !isLetter(s[i + 5] || '')) { push('var', '∞', { normal: true }); i += 5; continue; }
          if (m === 'oo' && !isLetter(s[i + 2] || '')) { push('var', '∞', { normal: true }); i += 2; continue; }
          if (m === 'int' && !isLetter(s[i + 3] || '')) { push('big', '∫'); i += 3; continue; }
          if (m === 'iint' && !isLetter(s[i + 4] || '')) { push('big', '∬'); i += 4; continue; }
          if (m === 'iiint' && !isLetter(s[i + 5] || '')) { push('big', '∭'); i += 5; continue; }
          if (m === 'oint' && !isLetter(s[i + 4] || '')) { push('big', '∮'); i += 4; continue; }
          if (m === 'sum' && !isLetter(s[i + 3] || '')) { push('big', '∑'); i += 3; continue; }
          if (m === 'prod' && !isLetter(s[i + 4] || '')) { push('big', '∏'); i += 4; continue; }
          if (FUNCS[m] && !isLetter(s[i + m.length] || '')) {
            push('func', m); i += m.length; continue;
          }
          // a function name glued to its argument: sinx, cosθ, limsup...
          var pref = null;
          for (var L = Math.min(m.length - 1, 8); L >= 2; L--) {
            if (FUNCS[m.slice(0, L)]) { pref = m.slice(0, L); break; }
          }
          if (pref) { push('func', pref); i += pref.length; continue; }
        }
        // differential d x  /  d y  /  d t : upright d, then the variable
        if ((ch === 'd' || ch === 'd') && i + 1 < s.length &&
            'xytsrVAzθσ'.indexOf(s[i + 1]) >= 0 && !/[A-Za-z]/.test(s[i + 2] || '')) {
          push('diff', 'd'); i++; continue;
        }
        push('var', ch); i++; continue;
      }
      if (ch === 'Σ') { push('big', '∑'); i++; continue; }
      if (ch === 'Π') { push('big', '∏'); i++; continue; }
      if (BIG[ch]) { push('big', BIG[ch]); i++; continue; }
      if (ch === '∂' || ch === '∇') { push('partial', ch); i++; continue; }
      if (ch === 'ħ' || ch === 'ℏ') { push('var', ch, { normal: true }); i++; continue; }
      if (isGreek(ch)) { push('greek', ch); i++; continue; }
      if (isLetterlike(ch)) { push('var', ch, { normal: true }); i++; continue; }
      if (ch === '√') { push('rad', '√'); i++; continue; }
      if (ch === '^') { push('caret', '^'); i++; continue; }
      if (ch === '_') { push('under', '_'); i++; continue; }
      if (ch === '/') { push('slash', '/'); i++; continue; }
      if (ch === '′' || ch === '″' || ch === '‴' || ch === "'") { push('prime', ch === "'" ? '′' : ch); i++; continue; }
      if (ch === '(' || ch === '[' || ch === '{' || ch === '⟨' || ch === '⌊' || ch === '⌈') { push('open', ch); i++; continue; }
      if (ch === ')' || ch === ']' || ch === '}' || ch === '⟩' || ch === '⌋' || ch === '⌉') { push('close', ch); i++; continue; }
      if (ch === '|' || ch === '∣') { push('bar', ch); i++; continue; }
      if (ch === '‖') { push('dbar', ch); i++; continue; }
      // v1.40: ASCII digraphs -> ≤ ≥ in the question bank
      if (ch === '-' && s[i + 1] === '>') { push('rel', '→'); i += 2; continue; }
      if (ch === '<' && s[i + 1] === '=') { push('rel', '≤'); i += 2; continue; }
      if (ch === '>' && s[i + 1] === '=') { push('rel', '≥'); i += 2; continue; }
      if ('=≠<>≤≥≈≅≃≡⇔→⇒↦∈∉⊂⊆⊃⊇∪∩↔∼←⇀⊢⊨⊬≃'.indexOf(ch) >= 0) { push('rel', ch); i++; continue; }
      if ('+−±∓×·∗÷⊕⊗∘'.indexOf(ch) >= 0) { push('bin', ch === '-' ? '−' : ch); i++; continue; }
      if (ch === '-' || ch === '~' || ch === '\\') { push('bin', ch === '-' ? '−' : ch === '~' ? '∼' : '∖'); i++; continue; }
      if (ch === ',' || ch === ';' || ch === ':' || ch === '.' || ch === '!' || ch === '?' ) { push('punct', ch); i++; continue; }
      if (ch === '…' || ch === '⋯' || ch === '⋮' || ch === '⋱') { push('dots', ch); i++; continue; }
      push('op', ch); i++;
    }
    return toks;
  }

  // ------------------------------------------------------------------ parser
  function Parser(toks) { this.t = toks; this.i = 0; }

  Parser.prototype.peek = function (k) { return this.t[this.i + (k || 0)]; };

  Parser.prototype.parseScriptArg = function () {
    var tk = this.peek();
    if (!tk) return '<mrow></mrow>';
    if (tk.kind === 'open' && tk.v === '{') {
      this.i++;
      var inner = this.parseSeq(function (t) { return t.kind === 'close' && t.v === '}'; });
      if (this.peek() && this.peek().kind === 'close') this.i++;
      return inner || '<mrow></mrow>';
    }
    if (tk.kind === 'open' && tk.v === '(') {
      this.i++;
      var arg = this.parseSeq(function (t) { return t.kind === 'close' && t.v === ')'; });
      if (this.peek() && this.peek().kind === 'close') this.i++;
      return arg || '<mrow></mrow>';
    }
    if (tk.kind === 'sup' || tk.kind === 'sub') {
      this.i++;
      var sub = new Parser(tokenize(tk.v));
      return sub.parseSeq(null);
    }
    if ((tk.kind === 'var' || tk.kind === 'num') && this.t[this.i + 1] &&
        this.t[this.i + 1].kind === 'var' && !this.t[this.i + 1].space) {
      // glued letters after a plain script marker: u_xx = u_{xx}
      var acc = '';
      var first = true;
      while (this.i < this.t.length) {
        var nx2 = this.peek();
        if (!nx2) break;
        if (!first && nx2.space) break;
        if (nx2.kind !== 'var') break;
        acc += mi(nx2.v);
        this.i++;
        first = false;
        if (acc.length > 24) break;
      }
      return '<mrow>' + acc + '</mrow>';
    }
    if (tk.kind === 'bin' && (tk.v === '−' || tk.v === '+')) {
      this.i++;
      var nx = this.peek();
      var head = mo(tk.v);
      if (!nx) return head;
      var body = this.parseFactor();
      return '<mrow>' + head + body + '</mrow>';
    }
    return this.parseFactor();
  };

  Parser.prototype.parseAtom = function () {
    var tk = this.t[this.i];
    if (!tk) return '';
    this.i++;
    switch (tk.kind) {
      case 'num': return mn(tk.v);
      case 'var': {
        var base = mi(tk.v, tk.normal);
        if (tk.accent) base = '<mover accent="true">' + base + mo(tk.accent) + '</mover>';
        return base;
      }
      case 'greek': {
        var up = GREEK_UP.indexOf(tk.v) >= 0;
        var g = mi(tk.v, up);
        if (tk.accent) g = '<mover accent="true">' + g + mo(tk.accent) + '</mover>';
        return g;
      }
      case 'func': return mi(tk.v, true);
      case 'diff': return mi(tk.v, true);
      case 'partial': return mi(tk.v, true);
      case 'word': return '<mtext>' + esc(tk.v) + '</mtext>';
      case 'big': return this.parseBig(tk);
      case 'rad': return this.parseRadical();
      case 'open': return this.parseDelimited(tk.v);
      case 'bar': case 'dbar': return this.parseBar(tk);
      case 'dots': return mo(tk.v);
      case 'punct': return mo(tk.v);
      case 'rel': return mo(tk.v);
      case 'bin': return mo(tk.v);
      case 'prime': return mo(tk.v);
      default: return mo(tk.v);
    }
  };

  Parser.prototype.parseBig = function (tk) {
    var base = '<mo largeop="true" movablelimits="false">' + esc(tk.v) + '</mo>';
    var lower = null, upper = null;
    var save = this.i;
    // limits written as _ / ^ or unicode sub/sup
    for (var pass = 0; pass < 2; pass++) {
      var nx = this.peek();
      if (!nx) break;
      if (nx.kind === 'under' || nx.kind === 'sub') {
        if (lower != null) break;
        this.i++;
        if (nx.kind === 'under') lower = this.parseScriptArg();
        else { var p = new Parser(tokenize(nx.v)); lower = p.parseSeq(null); }
      } else if (nx.kind === 'caret' || nx.kind === 'sup') {
        if (upper != null) break;
        this.i++;
        if (nx.kind === 'caret') upper = this.parseScriptArg();
        else { var q = new Parser(tokenize(nx.v)); upper = q.parseSeq(null); }
      } else break;
    }
    if (lower == null && upper == null) { this.i = save; return base; }
    if (lower != null && upper != null) return '<munderover>' + base + wrap(lower) + wrap(upper) + '</munderover>';
    if (lower != null) return '<munder>' + base + wrap(lower) + '</munder>';
    return '<mover>' + base + wrap(upper) + '</mover>';
  };

  Parser.prototype.parseRadical = function () {
    var nx = this.peek();
    if (!nx) return '<msqrt><mrow></mrow></msqrt>';
    if (nx.kind === 'open' && nx.v === '(') {
      this.i++;
      var inner = this.parseSeq(function (t) { return t.kind === 'close' && t.v === ')'; });
      if (this.peek() && this.peek().kind === 'close') this.i++;
      return msqrt(inner || '<mrow></mrow>');
    }
    if (nx.kind === 'num' || nx.kind === 'var' || nx.kind === 'greek' || nx.kind === 'func') {
      return msqrt(this.parseFactor());
    }
    return msqrt(this.parseFactor());
  };

  Parser.prototype.findBar = function () {
    var depth = 0;
    for (var j = this.i + 1; j < this.t.length; j++) {
      var tk = this.t[j];
      if (tk.kind === 'open') depth++;
      else if (tk.kind === 'close') { if (depth === 0) return -1; depth--; }
      else if (tk.kind === 'bar' && depth === 0) return j;
    }
    return -1;
  };

  Parser.prototype.parseBar = function (tk) {
    var closeAt = this.findBar();
    if (closeAt < 0) return mo(tk.v);
    var inner = this.parseSeq(function (t) { return t.kind === 'bar'; });
    if (this.peek() && this.peek().kind === 'bar') this.i++;
    return '<mrow>' + mo(tk.v) + inner + mo(tk.v) + '</mrow>';
  };

  Parser.prototype.parseDelimited = function (open) {
    var close = CLOSE_OF[open] || ')';
    // matrix: [...] containing a top-level ';'
    if (open === '[' && this.hasTopSemicolon(close)) return this.parseMatrix(close);
    // v1.40: row-wise matrix written as [[a, b], [c, d]] (question bank / JSON-like)
    if (open === '[' && this.isRowMatrix(close)) return this.parseRowMatrix(close);
    var inner = this.parseSeq(function (t) { return t.kind === 'close' && t.v === close; });
    if (this.peek() && this.peek().kind === 'close' && this.peek().v === close) this.i++;
    return '<mrow>' + mo(open) + inner + mo(close) + '</mrow>';
  };

  // [[a, b], [c, d]] — every top-level item of the outer bracket is itself a
  // bracketed list of cells; nothing else may appear at the top level.
  Parser.prototype.isRowMatrix = function (close) {
    var j = this.i, rows = 0;
    while (j < this.t.length) {
      var tk = this.t[j];
      if (tk.kind === 'close' && tk.v === close) { this._rowMatrixEnd = j; return rows > 0; }
      if (tk.kind === 'open' && tk.v === '[') {
        var depth = 0, k = j;
        for (; k < this.t.length; k++) {
          var t2 = this.t[k];
          if (t2.kind === 'open') depth++;
          else if (t2.kind === 'close') { depth--; if (depth === 0) break; }
        }
        if (k >= this.t.length) return false;
        j = k + 1;
        rows++;
        var nx = this.t[j];
        if (nx && nx.kind === 'punct' && nx.v === ',') { j++; continue; }
        if (nx && nx.kind === 'close' && nx.v === close) { this._rowMatrixEnd = j; return rows > 0; }
        return false;
      }
      return false;
    }
    return false;
  };

  Parser.prototype.parseRowMatrix = function (close) {
    var rows = [];
    while (this.i < this.t.length) {
      var tk = this.peek();
      if (!tk) break;
      if (tk.kind === 'close' && tk.v === close) { this.i++; break; }
      if (tk.kind === 'punct' && tk.v === ',') { this.i++; continue; }
      if (tk.kind === 'open' && tk.v === '[') {
        this.i++;
        var cells = [], guard = 0;
        while (this.i < this.t.length && guard++ < 200) {
          var t2 = this.peek();
          if (!t2) break;
          if (t2.kind === 'close' && t2.v === ']') { this.i++; break; }
          if (t2.kind === 'punct' && t2.v === ',') { this.i++; continue; }
          var inner = this.parseSeq(function (t) { return (t.kind === 'punct' && t.v === ',') || (t.kind === 'close' && t.v === ']'); });
          cells.push(inner || '<mrow></mrow>');
        }
        rows.push(cells);
        continue;
      }
      this.i++;
    }
    var body = rows.map(function (r) {
      return '<mtr>' + r.map(function (c) { return '<mtd>' + c + '</mtd>'; }).join('') + '</mtr>';
    }).join('');
    return '<mrow>' + mo('[') + '<mtable>' + body + '</mtable>' + mo(']') + '</mrow>';
  };

  Parser.prototype.hasTopSemicolon = function (close) {
    var depth = 0;
    for (var j = this.i; j < this.t.length; j++) {
      var tk = this.t[j];
      if (tk.kind === 'open') depth++;
      else if (tk.kind === 'close') { if (depth === 0) return false; depth--; }
      else if (tk.kind === 'punct' && tk.v === ';' && depth === 0) return true;
    }
    return false;
  };

  Parser.prototype.parseMatrix = function (close) {
    var rows = [], cells = [];
    var guard = 0;
    while (this.i < this.t.length && guard++ < 5000) {
      var tk = this.peek();
      if (!tk) break;
      if (tk.kind === 'close' && tk.v === close) { this.i++; break; }
      if (tk.kind === 'punct' && tk.v === ';') { rows.push(cells); cells = []; this.i++; continue; }
      if (tk.kind === 'punct' && tk.v === ',') { this.i++; continue; }
      // one cell = optional unary sign + one factor (with scripts)
      var sign = '';
      if (tk.kind === 'bin' && (tk.v === '−' || tk.v === '+')) { sign = mo(tk.v); this.i++; tk = this.peek(); }
      if (!tk) break;
      var dual = this.parseFactor();
      cells.push(sign ? '<mrow>' + sign + dual + '</mrow>' : dual);
    }
    if (cells.length) rows.push(cells);
    var cols = 0;
    rows.forEach(function (r) { if (r.length > cols) cols = r.length; });
    var body = rows.map(function (r) {
      var tds = r.map(function (c) { return '<mtd>' + c + '</mtd>'; }).join('');
      return '<mtr>' + tds + '</mtr>';
    }).join('');
    var table = '<mtable>' + body + '</mtable>';
    return '<mrow>' + mo('[') + table + mo(']') + '</mrow>';
  };

  var LIMIT_FUNCS = { lim: 1, limsup: 1, liminf: 1, max: 1, min: 1, sup: 1, inf: 1, argmax: 1, argmin: 1 };

  Parser.prototype.parseFactor = function () {
    var tk0 = this.peek();
    var isLimitFn = !!(tk0 && tk0.kind === 'func' && LIMIT_FUNCS[tk0.v]);
    var base = this.parseAtom();
    if (base === '') return '';
    var sub = null, sup = null, post = '';
    for (var guard = 0; guard < 12; guard++) {
      var tk = this.peek();
      if (!tk) break;
      if (tk.kind === 'prime') { post += mo(tk.v); this.i++; continue; }
      if (tk.kind === 'punct' && tk.v === '!' && !sub && !sup) { post += mo('!'); this.i++; continue; }
      if ((tk.kind === 'caret' || tk.kind === 'sup') && sup == null) {
        this.i++;
        if (tk.kind === 'caret') sup = this.parseScriptArg();
        else { var p = new Parser(tokenize(tk.v)); sup = p.parseSeq(null); }
        continue;
      }
      if ((tk.kind === 'under' || tk.kind === 'sub') && sub == null) {
        this.i++;
        if (tk.kind === 'under') sub = this.parseScriptArg();
        else { var q = new Parser(tokenize(tk.v)); sub = q.parseSeq(null); }
        continue;
      }
      break;
    }
    if (post) base = mrow([base, post]);
    if (isLimitFn) {
      if (sub != null && sup != null) return '<munderover>' + base + wrap(sub) + wrap(sup) + '</munderover>';
      if (sub != null) return '<munder>' + base + wrap(sub) + '</munder>';
      if (sup != null) return '<mover>' + base + wrap(sup) + '</mover>';
      return base;
    }
    if (sub != null && sup != null) return '<msubsup>' + base + wrap(sub) + wrap(sup) + '</msubsup>';
    if (sup != null) return '<msup>' + base + wrap(sup) + '</msup>';
    if (sub != null) return '<msub>' + base + wrap(sub) + '</msub>';
    return base;
  };

  function isFactorStart(tk) {
    if (!tk) return false;
    return tk.kind === 'num' || tk.kind === 'var' || tk.kind === 'greek' || tk.kind === 'func' ||
      tk.kind === 'diff' || tk.kind === 'partial' || tk.kind === 'big' || tk.kind === 'rad' ||
      tk.kind === 'open' || tk.kind === 'bar' || tk.kind === 'dbar';
  }

  Parser.prototype.parseDenom = function () {
    var parts = [];
    var guard = 0;
    while (this.i < this.t.length && guard++ < 400) {
      var tk = this.peek();
      if (!isFactorStart(tk)) break;
      parts.push(this.parseFactor());
    }
    if (parts.length === 1) return parts[0];
    return parts.length ? '<mrow>' + parts.join('') + '</mrow>' : '';
  };

  Parser.prototype.parseSeq = function (stopFn) {
    var out = [];
    var chain = [];
    var lastKind = 'open';
    var self = this;
    function flush() {
      if (!chain.length) return;
      out.push(chain.length === 1 ? chain[0] : '<mrow>' + chain.join('') + '</mrow>');
      chain = [];
    }
    var guard = 0;
    while (this.i < this.t.length && guard++ < 20000) {
      var tk = this.peek();
      if (!tk) break;
      if (stopFn && stopFn(tk)) break;
      if (tk.kind === 'slash') {
        this.i++;
        var numParts = chain;
        chain = [];
        // d/dx ∫ … : the denominator of a differential operator stops at "dx"
        var numTxt = '';
        for (var q0 = 0; q0 < numParts.length; q0++) numTxt += numParts[q0].replace(/<[^>]+>/g, '');
        var diffOp = /^[dD][a-zA-Z]?$/.test(numTxt) && numParts.length <= 3;
        // a limit operator prefixes the fraction rather than sitting in its
        // numerator: lim_{h→0} (f(a+h)−f(a))/h  ->  lim_{h→0}  +  frac
        var limAt = -1;
        for (var li = 0; li < numParts.length - 1; li++) {
          if (/^<m(?:under|over|underover)>/.test(numParts[li]) && /lim|max|min|sup|inf/.test(numParts[li])) limAt = li;
        }
        if (limAt >= 0 && limAt < numParts.length - 1) {
          out.push(numParts.slice(0, limAt + 1).join(''));
          numParts = numParts.slice(limAt + 1);
        }
        // numerator: current multiplicative run; if empty use previous node
        var num;
        if (numParts.length) num = numParts.length === 1 ? numParts[0] : '<mrow>' + numParts.join('') + '</mrow>';
        else num = out.length ? out.pop() : '<mrow></mrow>';
        var den;
        if (diffOp && this.peek() && (this.peek().kind === 'diff' || (this.peek().kind === 'var' && this.peek().v === 'd'))) {
          var d0 = this.parseFactor();
          den = d0;
          // consume a following variable that belongs to the differential (dx, dt…)
          var dnext = this.peek();
          if (dnext && dnext.kind === 'var') {
            var dx = mi(dnext.v);
            this.i++;
            den = '<mrow>' + d0 + dx + '</mrow>';
          }
        } else {
          den = this.parseDenom();
        }
        if (!den) { out.push(num); out.push(mo('/')); lastKind = 'op'; continue; }
        out.push(mfrac(num, den));
        lastKind = 'operand';
        continue;
      }
      if (tk.kind === 'bin') {
        var unary = (lastKind !== 'operand');
        if (unary) {
          // unary sign stays outside the fraction numerator
          flush();
          out.push(mo(tk.v));
          this.i++;
          lastKind = 'op';
          continue;
        }
        flush();
        out.push(mo(tk.v));
        this.i++;
        lastKind = 'op';
        continue;
      }
      if (tk.kind === 'rel' || tk.kind === 'punct' || tk.kind === 'dots') {
        flush();
        out.push(mo(tk.v));
        this.i++;
        lastKind = 'op';
        continue;
      }
      if (tk.kind === 'close') break;
      // factor
      var f = this.parseFactor();
      if (f === '') { this.i++; continue; }
      chain.push(f);
      lastKind = 'operand';
    }
    flush();
    return out.join('');
  };

  // ------------------------------------------------------------------ public conversion
  function toMathMLBody(src) {
    var p = new Parser(tokenize(src));
    return p.parseSeq(null);
  }

  function isStandalone(text) {
    var s = String(text == null ? '' : text);
    return !/[\u3400-\u9fff\uff00-\uffef\u3000-\u303f]/.test(s);
  }

  function formula(text) {
    var s = String(text == null ? '' : text);
    if (!isStandalone(s)) return rich(s);
    // A pure-ASCII label that is not a formula ("Maxwell · Navier–Stokes",
    // "Scheme") must stay text: an unknown multi-letter word with no relation
    // symbol is a name; the same words around "=" are a labelled equation.
    if (unknownWords(s).length && !/[=≠<>≤≥≈≅≃≡⇔→⇒↦∈∉⊂⊆]/.test(s) &&
        !/[\u00b9\u00b2\u00b3\u2070-\u209f]/.test(s)) return esc(s);
    var body = toMathMLBody(s);
    if (!body) return esc(s);
    return '<math class="mm disp" display="block">' + body + '</math>';
  }

  function inline(text) {
    var body = toMathMLBody(text);
    if (!body) return esc(text);
    return '<math class="mm inl">' + body + '</math>';
  }

  // ---- detection of mathematical runs inside prose -------------------------
  function hasStrong(run) {
    for (var i = 0; i < run.length; i++) if (STRONG.indexOf(run[i]) >= 0) return true;
    return false;
  }
  function simpleFraction(run) {
    if (run.indexOf('/') < 0) return false;
    if (!/^[A-Za-z0-9().√]+(\/[A-Za-z0-9().√]+)+$/.test(run)) return false;
    var words = run.match(/[A-Za-z]{3,}/g) || [];
    for (var i = 0; i < words.length; i++) {
      if (words[i] !== 'dx' && words[i] !== 'dy' && words[i] !== 'dt' && !FUNCS[words[i]]) return false;
    }
    return true;
  }
  function unknownWords(run) {
    var words = run.match(/[A-Za-z]{3,}/g) || [];
    var bad = [];
    for (var i = 0; i < words.length; i++) {
      if (!FUNCS[words[i]] && !ASCII_MATH[words[i]]) bad.push(words[i]);
    }
    return bad;
  }
  function looksLikeFormula(run) {
    var s = String(run).trim();
    if (!s) return false;
    if (s.length < 1) return false;
    if (/_{2,}/.test(s)) return false;          // fill-in blanks: 1 + ____
    if (/[A-Za-z]{3,}/.test(s.replace(/[A-Za-z]{3,}/g, function (w) { return (FUNCS[w] || ASCII_MATH[w]) ? '' : w; }))) return false;
    // a sub/superscript alone is already a formula: S², T², xᵢ, aₙ, Rⁿ
    // v1.40: a bracketed matrix — [a b; c d] or [[a, b], [c, d]] — is a formula
    // even without a relation sign (it has no STRONG character of its own).
    if (/^\[[^\[\]]*;[^\[\]]*\]$/.test(s) || /^(?:det|rank|tr)?\s*\[\[[^\[\]]*\](?:\s*,\s*\[[^\[\]]*\])+\]$/.test(s)) return true;
    if (!hasStrong(s) && !simpleFraction(s) && !/[\u00b9\u00b2\u00b3\u2070-\u209c\u1d62-\u1d6a]/.test(s)) return false;
    // a leading script has no base — leave it as text
    if (/^[\^_]/.test(s)) return false;
    if (/^[\u00b9\u00b2\u00b3\u2070-\u209f]/.test(s)) return false;
    if (unknownWords(s).length) return false;
    // require at least one operand character
    if (!/[A-Za-z0-9\u0370-\u03ff\u2115-\u214f]/.test(s)) return false;
    // ordinary function application is already a formula: f(x), P(A), g(x)
    // (but not prose in parentheses such as "Spec (R)" with a space)
    if (/^[A-Za-z][A-Za-z0-9]?(\([A-Za-z0-9, ]+\))([·^_′']?)$/.test(s)) return true;
    // reject runs that are clearly a single English sentence fragment
    if (/^[A-Za-z]+,\s+[A-Za-z]+$/.test(s)) return false;
    // a plain English function word inside the span means the run is prose,
    // not a formula: "is δ>0", "and x = 1"
    if (/\s/.test(s)) {
      var words = s.split(/\s+/);
      for (var wi = 0; wi < words.length; wi++) {
        var w0 = words[wi].replace(/^[^A-Za-z]+|[^A-Za-z]+$/g, '');
        if (w0 && STOP_WORDS[w0]) return false;
      }
    }
    // fragments cut off from a longer expression: "a₁x₁ +", "n ⇔", "→ 0", "· 2"
    var DANGLE = '+−±∓×·÷/=<>≤≥≠⇔⇒→↦∈∉⊂⊆∪∩,;:−';
    if (DANGLE.indexOf(s[s.length - 1]) >= 0) return false;
    if ('+−±∓×·÷/=<>≤≥≠⇔⇒→↦∈∉⊂⊆∪∩'.indexOf(s[0]) >= 0 && s.length <= 3) return false;
    // balanced brackets inside the span
    var bal = 0;
    for (var k = 0; k < s.length; k++) {
      if ('([{⟨'.indexOf(s[k]) >= 0) bal++;
      else if (')]}⟩'.indexOf(s[k]) >= 0) bal--;
      if (bal < 0) return false;
    }
    if (bal !== 0) return false;
    return true;
  }

  function split(text) {
    var s = String(text == null ? '' : text);
    var out = [], buf = '', run = '';
    function emitMath(core) {
      if (buf) { out.push({ math: false, text: buf }); buf = ''; }
      out.push({ math: true, text: core });
    }
    function flushRun() {
      if (!run) return;
      // trim edge spaces back into the buffer
      var lead = run.match(/^\s*/)[0], trail = run.match(/\s*$/)[0];
      var core = run.slice(lead.length, run.length - trail.length);
      if (core) {
        if (looksLikeFormula(core)) {
          if (buf + lead) { out.push({ math: false, text: buf + lead }); buf = ''; }
          else if (lead) { out.push({ math: false, text: lead }); }
          out.push({ math: true, text: core });
          if (trail) buf += trail;
        } else {
          // A long run (English prose contains letters, which are math chars)
          // is cut into space-separated tokens and the longest formula-looking
          // group inside it is typeset; the rest stays text.
          groupRun(lead + core + trail);
        }
      } else {
        buf += lead + core + trail;
      }
      run = '';
    }
    function groupRun(chunk) {
      var toks = chunk.split(/\s+/).filter(function (x) { return x !== ''; });
      var lead = chunk.match(/^\s*/)[0];
      var trail = chunk.match(/\s*$/)[0];
      buf += lead;
      var i = 0;
      while (i < toks.length) {
        var hit = -1;
        // longest group first (j down to i), but a sentence word ("is", "and",
        // "for", "the") must never end a formula — trim such words off the group
        for (var j = Math.min(toks.length - 1, i + 14); j >= i; j--) {
          var cut = j;
          while (cut >= i && STOP_WORDS[toks[cut].replace(/[.,;:)]+$/, '')]) cut--;
          if (cut < i) continue;
          var cand = toks.slice(i, cut + 1).join(' ');
          var tail = '';
          if (cand.length > 1 && cand[cand.length - 1] === '.' && !/[0-9]\.$/.test(cand)) {
            tail = '.'; cand = cand.slice(0, -1);
          }
          if (cand.length >= 1 && looksLikeFormula(cand)) {
            if (buf) { out.push({ math: false, text: buf }); buf = ''; }
            out.push({ math: true, text: cand });
            if (tail) buf += tail;
            i = cut + 1;
            hit = cut;
            break;
          }
        }
        if (hit < 0) {
          buf += toks[i];
          i++;
        }
        if (i < toks.length) buf += ' ';
      }
      // keep the trailing whitespace that separated this run from the next
      // Chinese character; dropping it glued words together ("把 0 到 1" → "把 0到 1").
      buf += trail;
    }
    for (var i = 0; i < s.length; i++) {
      var ch = s[i];
      if (MATH_CHAR_SET[ch] || COMBINING.test(ch)) {
        run += ch;
        continue;
      }
      flushRun();
      buf += ch;
    }
    flushRun();
    if (buf) out.push({ math: false, text: buf });
    return out;
  }

  function rich(text) {
    var s = String(text == null ? '' : text);
    if (!/<[a-zA-Z\/]/.test(s)) return richPlain(s);
    var out = '';
    var re = /<[^>]+>/g;
    var last = 0, m;
    while ((m = re.exec(s))) {
      out += richPlain(s.slice(last, m.index));
      out += m[0];
      last = m.index + m[0].length;
    }
    out += richPlain(s.slice(last));
    return out;
  }
  function richPlain(text) {
    var parts = split(text);
    if (!parts.some(function (p) { return p.math; })) return esc(text);
    var html = '';
    for (var i = 0; i < parts.length; i++) {
      var p = parts[i];
      if (p.math) {
        var body = toMathMLBody(p.text);
        html += '<math class="mm inl">' + body + '</math>';
      } else {
        html += esc(p.text);
      }
    }
    return html;
  }

  w.MM_MATH = {
    formula: formula, inline: inline, rich: rich, split: split,
    looksLikeFormula: looksLikeFormula, _tokenize: tokenize, _body: toMathMLBody
  };
})(window);
