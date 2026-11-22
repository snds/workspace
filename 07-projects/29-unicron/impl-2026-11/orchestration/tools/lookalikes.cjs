// Emulates the DSA ratchet's documented look-alike rule (own code; reads source text only).
// usage: node lookalikes.cjs <path to typescript.js> <src dir> <component-families.json> [ds import prefixes, comma separated; default @unicron/ui,@/components/ui]
// Prints one line per local component the ratchet would count as a look-alike. It is an estimate: CI's ds:ratchet is the real check.
const ts = require(process.argv[2]);
const fs = require('fs'), path = require('path');
const root = process.argv[3];
const DS = (process.argv[5] || '@unicron/ui,@/components/ui').split(',');
const fam = JSON.parse(fs.readFileSync(process.argv[4], 'utf8'));
const norm = s => s.toLowerCase().replace(/[^a-z0-9]/g, '');
const byN = new Map();
for (const c of Object.keys(fam.components)) byN.set(norm(c), c);
for (const [a, c] of Object.entries(fam.aliases)) if (a !== '$comment' && !byN.has(norm(a))) byN.set(norm(a), c);
const keys = [...byN.keys()].sort((a, b) => b.length - a.length);
function canon(name) { const n = norm(name); if (!n) return; if (byN.has(n)) return byN.get(n); if (n.length <= 3) return;
  for (const k of keys) if (k.length >= 3 && n.startsWith(k)) return byN.get(k);
  for (const k of keys) if (k.length >= 4 && n.endsWith(k)) return byN.get(k); }
function lev(a, b) { let p = [...Array(b.length + 1).keys()]; for (let i = 1; i <= a.length; i++) { const c = [i]; for (let j = 1; j <= b.length; j++) c.push(Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] !== b[j - 1]))); p = c; } return p[b.length]; }
const files = []; (function walk(d) { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, e.name); if (e.isDirectory()) { if (e.name !== 'node_modules') walk(p); } else if (/\.tsx$/.test(e.name) && !/\.test\.tsx$/.test(e.name)) files.push(p); } })(root);
const dsUsed = new Set(), decls = [], localUse = new Set();
for (const f of files) {
  const sf = ts.createSourceFile(f, fs.readFileSync(f, 'utf8'), ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX);
  const bind = new Map();
  for (const st of sf.statements) if (ts.isImportDeclaration(st)) { const src = st.moduleSpecifier.text; const kind = DS.some(p => src === p || src.startsWith(p + '/')) ? 'ds' : (src.startsWith('.') ? 'local' : 'external'); const ic = st.importClause; if (!ic) continue; if (ic.name) bind.set(ic.name.text, kind); const nb = ic.namedBindings; if (nb && ts.isNamespaceImport(nb)) bind.set(nb.name.text, kind); if (nb && ts.isNamedImports(nb)) for (const el of nb.elements) bind.set(el.name.text, kind); }
  const isJsx = n => ts.isJsxElement(n) || ts.isJsxSelfClosingElement(n) || ts.isJsxFragment(n);
  const hasJsx = n => { let f = false; (function v(x) { if (f) return; if (isJsx(x)) { f = true; return; } ts.forEachChild(x, v); })(n); return f; };
  const declared = new Map();
  for (const st of sf.statements) {
    if (ts.isFunctionDeclaration(st) && st.name && /^[A-Z]/.test(st.name.text) && hasJsx(st)) declared.set(st.name.text, st);
    if (ts.isVariableStatement(st)) for (const d of st.declarationList.declarations) { const i = d.initializer; if (i && ts.isIdentifier(d.name) && /^[A-Z]/.test(d.name.text) && (ts.isArrowFunction(i) || ts.isFunctionExpression(i) || ts.isCallExpression(i)) && hasJsx(d) && !declared.has(d.name.text)) declared.set(d.name.text, d); }
  }
  const kindOf = tag => { const r = tag.split('.')[0]; const c = r[0]; if (!tag.includes('.') && c === c.toLowerCase() && c !== c.toUpperCase()) return 'html'; if (bind.has(r)) return bind.get(r); if (declared.has(r)) return 'local'; return 'external'; };
  const tagOf = n => ts.isJsxElement(n) ? n.openingElement.tagName.getText(sf) : ts.isJsxSelfClosingElement(n) ? n.tagName.getText(sf) : null;
  // tree: nested JSX elements; fragments transparent
  function build(n) { const tag = tagOf(n); const kids = []; (function v(x) { ts.forEachChild(x, c => { if (ts.isJsxElement(c) || ts.isJsxSelfClosingElement(c)) kids.push(build(c)); else v(c); }); })(ts.isJsxElement(n) ? n : n); return { tag, kind: kindOf(tag), kids }; }
  function firstRoot(n) { let out = null; (function v(x) { if (out) return; if (ts.isJsxElement(x) || ts.isJsxSelfClosingElement(x)) { out = build(x); return; } ts.forEachChild(x, v); })(n); return out; }
  (function v(x) { if (ts.isJsxElement(x) || ts.isJsxSelfClosingElement(x)) { const t = tagOf(x), k = kindOf(t); if (k === 'ds') dsUsed.add(t.split('.')[0]); if (k === 'local') localUse.add(t.split('.')[0]); } ts.forEachChild(x, v); })(sf);
  for (const [name, node] of declared) decls.push({ name, file: path.relative(root, f), root: firstRoot(node) });
}
const count = t => 1 + t.kids.reduce((a, k) => a + count(k), 0);
const hasDs = t => t.kind === 'ds' || t.kids.some(hasDs);
const dsN = new Map([...dsUsed].map(n => [norm(n), n]));
const seen = new Set(); const names = new Map(); for (const d of decls) if (!names.has(d.name)) names.set(d.name, d); for (const n of localUse) if (!names.has(n)) names.set(n, { name: n, file: '(used only)', root: null });
for (const [name, d] of [...names].sort()) {
  const n = norm(name); if (dsN.has(n)) { console.log('1.00', name, '=', dsN.get(n), d.file); continue; }
  const r = d.root, rc = r && r.kind !== 'html' ? canon(r.tag) : undefined, size = r ? count(r) : Infinity; let best = null;
  for (const [dn, orig] of dsN) { if (dn.length < 4) continue; let s = 0; const sim = 1 - lev(n, dn) / Math.max(n.length, dn.length, 1);
    if (sim >= 0.85) s = Math.round(sim * 100) / 100; else if (n.endsWith(dn) || n.startsWith(dn)) { const dc = canon(orig); if (r && r.kind === 'ds' && rc !== undefined && rc === dc && size <= 2) s = 0.8; else if (r && r.kind !== 'ds' && size <= 3 && !hasDs(r)) s = 0.7; }
    if (s > 0 && (!best || s > best.s)) best = { s, orig }; }
  if (best) { console.log(best.s.toFixed(2), name, '~', best.orig, d.file, 'root=<' + (r && r.tag) + '> size=' + size); continue; }
  const al = Object.entries(fam.aliases).find(([a]) => norm(a) === n); if (al && r && r.kind !== 'ds') { const hit = [...dsUsed].find(x => canon(x) === al[1]); if (hit) console.log('0.70', name, 'synonym of', hit, d.file); }
}
console.log('ds used:', dsUsed.size, 'declared:', decls.length);
