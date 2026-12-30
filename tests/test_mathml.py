"""v1.39 math typesetting tests: the MathML converter (mathml.js), bundled
STIX Two fonts and the page wiring.  Standard library only; the converter is
exercised in Node (skipped when node is not installed).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

HAS_NODE = shutil.which("node") is not None


def run_node(body: str, *args: str) -> str:
    """Run a JS snippet with mathml.js loaded as window.MM_MATH.

    With ``node -e`` the first script argument lands at ``process.argv[1]``
    (not argv[2] as with a script file), so the repo root is passed first.
    """
    harness = (
        "const fs = require('fs'), vm = require('vm');\n"
        "const ROOT = process.argv[1];\n"
        "const sb = { window: {}, console };\n"
        "vm.createContext(sb);\n"
        "vm.runInContext(fs.readFileSync(ROOT + '/mathml.js', 'utf8'), sb);\n"
        "const M = sb.window.MM_MATH;\n"
        + body
    )
    proc = subprocess.run(["node", "-e", harness, str(ROOT), *args],
                          capture_output=True, text=True, encoding="utf-8", timeout=120)
    if proc.returncode != 0:
        raise AssertionError(proc.stderr[-2000:])
    return proc.stdout


class MathmlConverterTests(unittest.TestCase):
    @unittest.skipUnless(HAS_NODE, "node is not available")
    def test_fraction_is_stacked(self):
        out = run_node("console.log(M.formula('x = [−b ± √(b² − 4ac)] / 2a'));")
        self.assertIn("<mfrac>", out)
        self.assertIn("<msqrt>", out)
        # numerator and denominator wrapped as single children
        self.assertRegex(out, r"<mfrac><mrow>.*</mrow><mrow><mn>2</mn><mi>a</mi></mrow></mfrac>")
        # the old linear form must be gone
        self.assertNotIn("] / 2a", out)
        self.assertIn('display="block"', out)

    @unittest.skipUnless(HAS_NODE, "node is not available")
    def test_integral_sum_and_limit_use_limits_above_below(self):
        integral = run_node("console.log(M.formula('∫ₐᵇ f = F(b) − F(a)'));")
        self.assertIn('<munderover><mo largeop="true" movablelimits="false">∫</mo><mi>a</mi><mi>b</mi></munderover>', integral)
        summ = run_node("console.log(M.formula('x̄ = Σx / n'));")
        self.assertIn(">∑</mo>", summ)
        self.assertIn("<mfrac>", summ)
        lim = run_node("console.log(M.formula('lim_{h→0} (f(a+h)−f(a))/h'));")
        # lim with its subscript is set as munder, and stays in front of the fraction
        self.assertIn("<munder><mi mathvariant=\"normal\">lim</mi>", lim)
        self.assertIn("<mfrac>", lim)
        self.assertLess(lim.index("lim"), lim.index("<mfrac>"))
        self.assertIn("<mover accent=\"true\"><mi>x</mi><mo>¯</mo></mover>", summ)

    @unittest.skipUnless(HAS_NODE, "node is not available")
    def test_matrix_and_superscripts(self):
        mat = run_node("console.log(M.formula('[a b; c d]'));")
        self.assertIn("<mtable><mtr><mtd><mi>a</mi></mtd><mtd><mi>b</mi></mtd></mtr>", mat)
        self.assertIn("<mo>[</mo>", mat)
        sup = run_node("console.log(M.formula('aₙ = a₁q^{n−1}'));")
        self.assertIn("<msub><mi>a</mi><mi>n</mi></msub>", sup)
        self.assertIn("<msup><mi>q</mi><mrow><mi>n</mi><mo>−</mo><mn>1</mn></mrow></msup>", sup)
        acc = run_node("console.log(M.formula('e^{iS/ħ}𝒟y'));")
        self.assertIn("<mfrac><mrow><mi>i</mi><mi>S</mi></mrow>", acc)
        self.assertIn("𝒟", acc)

    @unittest.skipUnless(HAS_NODE, "node is not available")
    def test_differential_operator_and_partials(self):
        ddx = run_node("console.log(M.formula('d/dx ∫ₐˣ f = f(x)'));")
        # d/dx keeps the integral outside the denominator
        self.assertRegex(ddx, r"<mfrac><mi>d</mi><mrow><mi mathvariant=\"normal\">d</mi><mi>x</mi></mrow></mfrac><mrow><munderover>")
        part = run_node("console.log(M.formula('∇×E = −∂B/∂t'));")
        self.assertIn("<mfrac>", part)
        self.assertIn("∂", part)

    @unittest.skipUnless(HAS_NODE, "node is not available")
    def test_prose_splitting_finds_formulas_and_skips_blanks(self):
        out = run_node(r"""
const show = s => M.split(s).map(p => p.math ? '⟦' + p.text + '⟧' : p.text).join('');
console.log(JSON.stringify([
  show('尖点 y² = x³'), show('球面 S²'), show('1 + ____ = 5'),
  show('若 f 在 [a,b] 上连续，则 F(x) = ∫ₐˣ f 可导'),
  show('Limit: the ε-δ definition, lim_{x→a} f(x) = L means that for every ε>0 there is δ>0'),
  show('char K ≠ 2, 3'), show('a₁x₁ + ⋯ + aₙxₙ = b')
]));
""")
        lines = json.loads(out.strip())
        self.assertEqual(lines[0], "尖点 ⟦y² = x³⟧")
        self.assertEqual(lines[1], "球面 ⟦S²⟧")
        # fill-in blanks are not a formula
        self.assertEqual(lines[2], "1 + ____ = 5")
        self.assertIn("⟦F(x) = ∫ₐˣ f⟧", lines[3])
        self.assertIn("⟦lim_{x→a} f(x) = L⟧", lines[4])
        # English function words must stay outside the formula
        self.assertIn("is ⟦δ>0⟧", lines[4])
        self.assertNotIn("⟦is", lines[4])
        self.assertIn("⟦char K ≠ 2, 3⟧", lines[5])
        self.assertIn("⟦a₁x₁ + ⋯ + aₙxₙ = b⟧", lines[6])

    @unittest.skipUnless(HAS_NODE, "node is not available")
    def test_rich_keeps_html_tags_and_escapes_plain_text(self):
        out = run_node(r"""
console.log(JSON.stringify([
  M.rich('<b>定理</b>：F(x) = ∫ₐˣ f 可导 < y'),
  M.rich('no math here, just words')
]));
""")
        a, b = json.loads(out.strip())
        self.assertIn("<b>定理</b>：", a)
        self.assertIn("<math class=\"mm inl\">", a)
        self.assertIn("&lt; y", a)
        self.assertEqual(b, "no math here, just words")

    @unittest.skipUnless(HAS_NODE, "node is not available")
    def test_every_corpus_formula_converts_without_leftover_fallback(self):
        """Formulas (ASCII/Unicode math) must all become <math>; Chinese labels
        used as cell 'eq' captions ("四种写法，同一个对象") are not formulas."""
        src = (ROOT / "math-map.html").read_text(encoding="utf-8")
        i = src.find("const EQUIV = {")
        j = src.find("\n};", i)
        eqv = re.findall(r"\['((?:[^'\\]|\\.)*)'", src[i:j + 3])
        eqs = re.findall(r"eq: '((?:[^'\\]|\\.)*)'", src)
        kp = json.loads((ROOT / "data" / "knowledge.json").read_text(encoding="utf-8"))["points"]
        forms = eqs + eqv + [p["formula"] for p in kp]
        payload = json.dumps(forms, ensure_ascii=False)
        out = run_node(r"""
const forms = JSON.parse(process.argv[2]);
const bad = [];
for (const f of forms) {
  const h = M.formula(f);
  const hasCjk = /[\u3400-\u9fff\u3000-\u303f\uff00-\uffef]/.test(f);
  if (hasCjk || !f.trim()) continue;   // mixed labels / empty captions are not standalone formulas
  if (h.indexOf('<math') !== 0) bad.push('no-math: ' + f);
  else if (/\/ [^<]/.test(h.replace(/<[^>]+>/g, ''))) bad.push('slash: ' + f);
}
console.log(JSON.stringify({ total: forms.length, bad }));
""", payload)
        res = json.loads(out)
        self.assertGreater(res["total"], 250)
        # 'Scheme' is a cell-eq caption (a word), not a formula: allowlist it
        self.assertEqual([b for b in res["bad"] if b != 'no-math: Scheme'], [])
        # knowledge 'formula' entries are pure math or Chinese method notes;
        # every one must convert to non-empty, non-broken HTML
        kp_forms = json.dumps([p["formula"] for p in kp], ensure_ascii=False)
        chk = json.loads(run_node(r"""
const forms = JSON.parse(process.argv[2]);
const out = { pure: 0, mixed: 0, broken: [] };
for (const f of forms) {
  const h = M.formula(f);
  if (!h || !h.trim()) out.broken.push('empty: ' + f);
  else if (/^<math/.test(h)) out.pure++;
  else if (h.indexOf('<math') >= 0) out.mixed++;
  else out.mixed++;                    // pure Chinese note stays text
  if (/undefined|NaN|<math[^>]*><\/math>/.test(h)) out.broken.push('bad-html: ' + f);
}
console.log(JSON.stringify(out));
""", kp_forms))
        self.assertEqual(chk["broken"], [])
        self.assertGreaterEqual(chk["pure"], 5)


class FontAndWiringTests(unittest.TestCase):
    def test_bundled_fonts_exist_and_are_woff2(self):
        for name in ("stix-two-math.woff2", "stix-two-text-regular.woff2", "stix-two-text-italic.woff2"):
            path = ROOT / "assets" / "fonts" / name
            self.assertTrue(path.is_file(), name)
            self.assertEqual(path.read_bytes()[:4], b"wOF2", name)
            self.assertGreater(path.stat().st_size, 10_000, name)
            self.assertLess(path.stat().st_size, 200_000, name)   # subset, not full font

    def test_page_declares_fonts_and_mathml_script(self):
        page = (ROOT / "math-map.html").read_text(encoding="utf-8")
        self.assertIn('<script src="mathml.js"></script>', page)
        for marker in ("/*__font-face__*/", "/*__font-face-text__*/", "/*__font-face-italic__*/"):
            self.assertIn(marker, page)
        self.assertIn("font-family:'STIX Two Math'", page)
        # no CSS display override on <math> (breaks Chrome MathML layout)
        self.assertNotRegex(page, r"math\.mm[^{]*\{[^}]*display\s*:")
        self.assertIn("window.MM_MATH", (ROOT / "mathml.js").read_text(encoding="utf-8"))

    def test_single_file_build_inlines_fonts_and_converter(self):
        src = (ROOT / "build_single.py").read_text(encoding="utf-8")
        self.assertIn("'mathml.js'", src)
        self.assertIn("data:font/woff2;base64,", src)
        self.assertIn("assets/fonts/stix-two-math.woff2", src)

    def test_other_pages_share_the_font_declaration(self):
        for name in ("variations.html", "fitting-lab.html", "diagnose.html", "index.html"):
            page = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("stix-two-math.woff2", page, name)

    def test_other_pages_load_mathml(self):
        """v1.40: variations / fitting-lab / diagnose typeset formulas with mathml.js too."""
        for name in ("variations.html", "fitting-lab.html", "diagnose.html"):
            page = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn('<script src="mathml.js"></script>', page, name)
            self.assertIn("window.MM_MATH", page, name)
            self.assertIn("math.mm{font-family:'STIX Two Math'", page, name)
            # never set CSS display on <math> (same rule as the main page)
            self.assertNotRegex(page, r"math\.mm[^{]*\{[^}]*display\s*:")

    @unittest.skipUnless(HAS_NODE, "node is not available")
    def test_knowledge_card_prose_uses_mathml(self):
        """v1.41: renderKp runs prose (point / example / drills / options) through rich()."""
        out = run_node(r"""
const html = fs.readFileSync(ROOT + '/math-map.html', 'utf8');
const start = html.indexOf('/* v1.38：课程格的知识点详情');
const end = html.indexOf('function openModal(cell, coord)');
const code = html.slice(start, end);
const box = { style: { display: 'none' }, innerHTML: '', querySelectorAll: () => [] };
const sandbox = { document: { getElementById: (id) => (id === 'mKp' ? box : null) }, MM_LANG: () => 'zh', console };
const ctx = vm.createContext(sandbox);
sandbox.window = ctx;
vm.runInContext(fs.readFileSync(ROOT + '/mathml.js', 'utf8'), ctx);
vm.runInContext(fs.readFileSync(ROOT + '/kp_data.js', 'utf8'), ctx);
vm.runInContext(code, ctx);
ctx.renderKp({ id: 's_frac' });
const h = box.innerHTML;
const math = (h.match(/<math/g) || []).length;
const mfrac = (h.match(/<mfrac>/g) || []).length;
// prose must keep its text around the inline math: "3/5 = 3 ÷ 5 = 0.6" is a formula, the sentence stays
const keepsText = h.indexOf('哪些是整数') >= 0 && h.indexOf('查看答案') >= 0;
// no formula may swallow a Chinese character
const bad = [];
for (const m of h.matchAll(/<math[^>]*>([\s\S]*?)<\/math>/g)) {
  if (/[\u4e00-\u9fff]/.test(m[1])) bad.push(m[1].slice(0, 40));
}
// escape check: data has no HTML, but rich() must not pass through raw tags from data
const injected = /<script|onerror=/.test(h);
console.log(JSON.stringify({ math, mfrac, keepsText, bad, injected, kpf: code.indexOf('function kpf') >= 0 }));
""", )
        res = json.loads(out)
        self.assertTrue(res["kpf"])
        self.assertGreaterEqual(res["math"], 30)
        self.assertGreaterEqual(res["mfrac"], 20)
        self.assertTrue(res["keepsText"])
        self.assertEqual(res["bad"], [])
        self.assertFalse(res["injected"])


class FitEngineRegressionTests(unittest.TestCase):
    """v1.41: implicit-family error must not be silently zero.

    Before v1.41 errorOf() compared the {x,y} gradient object with a number
    (`g > 1e-9`), which is always false in JS, so every implicit fit reported
    rmse = 0.  The fix divides by |grad| (Math.hypot).
    """

    @unittest.skipUnless(HAS_NODE, "node is not available")
    def test_implicit_fit_reports_nonzero_error_and_tracks_noise(self):
        harness = r"""
const FE = require(process.argv[1] + '/fit-engine.js');
function ellipse(noise) {
  const pts = [];
  for (let i = 0; i < 90; i++) {
    const t = i / 90 * Math.PI * 2;
    pts.push({ x: 0.6 * Math.cos(t) + noise * Math.sin(5 * t), y: 0.4 * Math.sin(t) });
  }
  return pts;
}
const out = {};
for (const noise of [0, 0.01, 0.04, 0.08]) {
  const res = FE.fit(ellipse(noise));
  const imp = res.filter(r => r.implicit);
  out[noise] = imp.map(r => ({ name: r.name, rmse: r.rmse, max: r.max }));
}
console.log(JSON.stringify(out));
"""
        proc = subprocess.run(["node", "-e", harness, str(ROOT)],
                              capture_output=True, text=True, encoding="utf-8", timeout=180)
        self.assertEqual(proc.returncode, 0, proc.stderr[-1500:])
        out = json.loads(proc.stdout)
        conic = {float(k): [r for r in v if r["name"].startswith("圆锥曲线")][0] for k, v in out.items()}
        # a perfect ellipse fits to ~0 ...
        self.assertLess(conic[0.0]["rmse"], 1e-3)
        # ... but a noisy one must report a real, growing error (the old bug gave 0 for every noise level)
        self.assertGreater(conic[0.01]["rmse"], 1e-4)
        self.assertGreater(conic[0.04]["rmse"], conic[0.01]["rmse"])
        self.assertGreater(conic[0.08]["rmse"], conic[0.04]["rmse"])
        self.assertGreater(conic[0.04]["max"], 0)

    def test_fitting_lab_and_engine_agree_on_the_fixed_line(self):
        """The page and the extracted engine must carry the same errorOf fix."""
        page = (ROOT / "fitting-lab.html").read_text(encoding="utf-8")
        eng = (ROOT / "fit-engine.js").read_text(encoding="utf-8")
        for text in (page, eng):
            self.assertIn("Math.hypot(g.x, g.y)", text)
            self.assertNotIn("var d = g > 1e-9", text)
            self.assertNotIn("var d = gm > 1e-9 ? Math.abs(f.F(PTS[i])) / g : 0", text)


if __name__ == "__main__":
    unittest.main()
