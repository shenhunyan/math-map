/* 变式图谱 · 闭包校验（三条性质 + 形态覆盖）
   用法：node verify_closure.js        校验，退出码 0 表示全过
        node verify_closure.js --json  机器可读输出
   数据直接从 variations.html 的 <script> 里执行得到（OPS / SEEDS / CHAINS / ERRORS / NERRORS），
   不依赖浏览器。改完页面数据后跑一遍即可；规则见 docs/变式图谱_闭包校验与全集说明.md。 */
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const html = fs.readFileSync(path.join(__dirname, 'variations.html'), 'utf8');
const scripts = [...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);

// 只取「数据段」：含 const OPS = 与 const NERRORS = 的那一段，截到 NERRORS 的数组结尾
const dataSrc = scripts.find(s => s.includes('const OPS =') && s.includes('const NERRORS ='));
if (!dataSrc) { console.error('找不到数据段（OPS / NERRORS）'); process.exit(2); }
const cut = dataSrc.indexOf('const NERRORS =');
const end = dataSrc.indexOf('\n];', cut);
const seg = dataSrc.slice(0, end + 2) + '\n;this.__OUT={OPS,SEEDS,CHAINS,ERRORS,NERRORS};';
const ctx = {}; vm.createContext(ctx);
vm.runInContext(seg, ctx);
const { OPS, SEEDS, CHAINS, ERRORS, NERRORS } = ctx.__OUT;

const opKeys = new Set(OPS.map(o => o.k));
const forms = SEEDS.flatMap(s => s.forms || []);

// ① 算子合法
const badOps = [];
SEEDS.forEach(s => (s.forms || []).forEach(f => (f.o || []).forEach(k => {
  if (!opKeys.has(k)) badOps.push(s.n + ':' + k);
})));

// ② 链有落点
const combos = {};
forms.forEach(f => { const o = f.o || []; if (o.length) { const k = o.join('>'); combos[k] = (combos[k] || 0) + 1; } });
const two = CHAINS.filter(c => !c.dead && !c.nm && (c.p || []).length === 2);
const noHome = two.filter(c => !combos[(c.p || []).join('>')]);

// ③ 根唯一
const rootBad = SEEDS.filter(s => (s.forms || []).filter(f => (f.o || []).length === 0).length !== 1);

// 覆盖：每个算子出现在多少个母式里
const cov = {}; OPS.forEach(o => cov[o.k] = 0);
SEEDS.forEach(s => {
  const used = new Set();
  (s.forms || []).forEach(f => (f.o || []).forEach(k => used.add(k)));
  used.forEach(k => { if (k in cov) cov[k]++; });
});

const r = {
  seeds: SEEDS.length, forms: forms.length, ops: OPS.length, chains: CHAINS.length,
  two_step_chains: two.length, errors: ERRORS.length, nerrors: NERRORS.length,
  unknown_operators: badOps, no_home: noHome.map(c => c.n), root_not_one: rootBad.map(s => s.n),
  coverage: cov
};

if (process.argv.includes('--json')) { console.log(JSON.stringify(r, null, 2)); }
else {
  console.log(`母式 ${r.seeds} · 形态 ${r.forms} · 算子 ${r.ops} · 链 ${r.chains}（两步 ${r.two_step_chains}）· 算子错法 ${r.errors} · 非算子症状 ${r.nerrors}`);
  console.log(`① 算子合法 (unknown=${badOps.length}): ${badOps.length ? 'FAIL ' + badOps.slice(0, 5).join(',') : 'PASS'}`);
  console.log(`② 链有落点 (no_home=${noHome.length}): ${noHome.length ? 'FAIL ' + noHome.map(c => c.n).slice(0, 5).join(',') : 'PASS'}`);
  console.log(`③ 根唯一   (bad=${rootBad.length}): ${rootBad.length ? 'FAIL ' + rootBad.map(s => s.n).slice(0, 5).join(',') : 'PASS'}`);
  console.log('覆盖（母式数）：' + Object.keys(cov).map(k => k + '=' + cov[k]).join(' '));
}
process.exit((badOps.length || noHome.length || rootBad.length) ? 1 : 0);
