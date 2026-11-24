#!/usr/bin/env node
// specs-conform.mjs — validate Spectacular spec files against the real schema.
//
// The Spectacular CLI ships the JSON Schema but has no `specs validate` command.
// This is that command. It reads the schema installed with the CLI, so it always
// checks against the version that generated the specs.
//
//   node 09-tools/specs-conform.mjs <spec-dir> [--tool-dir <dir>] [--strict-empty]
//
// <tool-dir> holds node_modules with @directededges/specs-schema, ajv, ajv-formats
// and yaml (default: the current directory). Set it up once per spec workspace:
//   npm i -D @directededges/specs-cli ajv@8 ajv-formats@3 yaml
//
// Exit codes: 0 all valid · 1 a file failed · 2 could not run (deps or no files)
//             3 refusal probe failed (the validator accepted a broken spec, so a
//               pass from this run would mean nothing)
//
// Schema by Nathan Curtis, Directed Edges (CC BY 4.0):
// https://github.com/DirectedEdges/spectacular
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const opt = (name) => { const i = args.indexOf(name); return i >= 0 ? args.splice(i, 2)[1] : null; };
const toolDir = path.resolve(opt('--tool-dir') ?? process.cwd());
const specDir = args[0];

if (!specDir || !fs.existsSync(specDir)) {
  console.error('usage: specs-conform.mjs <spec-dir> [--tool-dir <dir>]');
  process.exit(2);
}

let Ajv, addFormats, YAML, schemaDir, schemaVersion;
try {
  const req = createRequire(path.join(toolDir, 'noop.js'));
  Ajv = req('ajv').default ?? req('ajv');
  addFormats = req('ajv-formats').default ?? req('ajv-formats');
  YAML = req('yaml');
  const root = path.join(toolDir, 'node_modules/@directededges/specs-schema');
  schemaDir = path.join(root, 'schema');
  schemaVersion = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8')).version;
} catch (e) {
  console.error(`SKIP: dependencies not found under ${toolDir}\n  ${e.message}`);
  console.error('Run: npm i -D @directededges/specs-cli ajv@8 ajv-formats@3 yaml');
  process.exit(2);
}

const ajv = new Ajv({ allErrors: true, strict: false, allowUnionTypes: true });
addFormats(ajv);
for (const name of fs.readdirSync(schemaDir)) {
  const schema = JSON.parse(fs.readFileSync(path.join(schemaDir, name), 'utf8'));
  delete schema.$id; // the schemas cross-reference by file name, so register them by file name
  ajv.addSchema(schema, name);
}

const CONCERN = 'component-concern.schema.json#/definitions/';
const validators = {
  api: ajv.getSchema(`${CONCERN}ComponentApiDocument`),
  variants: ajv.getSchema(`${CONCERN}ComponentVariantsDocument`),
  examples: ajv.getSchema(`${CONCERN}ComponentExamplesDocument`),
  whole: ajv.getSchema('component.schema.json'),
};

// Route by the document's own shape, never by guessing from loose matches.
function kindOf(file, doc) {
  const concern = doc?.metadata?.concern;
  if (validators[concern]) return concern;
  const base = path.basename(file).replace(/\.(ya?ml|json)$/, '');
  if (validators[base]) return base;
  if (doc?.title && doc?.anatomy && doc?.default) return 'whole';
  return null;
}

const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).flatMap((e) => {
  if (e.isDirectory()) return e.name === 'node_modules' || e.name === 'analysis' ? [] : walk(path.join(dir, e.name));
  return /\.(ya?ml|json)$/.test(e.name) ? [path.join(dir, e.name)] : [];
});

const parse = (file) => {
  const text = fs.readFileSync(file, 'utf8');
  return file.endsWith('.json') ? JSON.parse(text) : YAML.parse(text);
};

const files = walk(specDir);
let checked = 0, failed = 0, skipped = 0, probeDoc = null;
for (const file of files) {
  const rel = path.relative(specDir, file);
  let doc;
  try { doc = parse(file); } catch (e) { failed++; console.log(`FAIL ${rel}\n     not parseable: ${e.message}`); continue; }
  const kind = kindOf(file, doc);
  if (!kind) { skipped++; continue; }
  checked++;
  if (kind === 'api' && !probeDoc) probeDoc = doc;
  const validate = validators[kind];
  if (validate(doc)) { console.log(`PASS ${rel}`); continue; }
  failed++;
  console.log(`FAIL ${rel} (${kind})`);
  const seen = new Set();
  for (const e of validate.errors) {
    const line = `${e.instancePath || '/'} ${e.message} ${JSON.stringify(e.params).slice(0, 70)}`;
    if (!seen.has(line) && seen.size < 8) { seen.add(line); console.log(`     ${line}`); }
  }
}

if (checked === 0) {
  console.error(`SKIP: no spec files found under ${specDir} (${files.length} other files ignored)`);
  process.exit(2);
}

// Refusal probe: a validator that cannot reject a broken spec proves nothing.
if (probeDoc) {
  const broken = structuredClone(probeDoc);
  broken.anatomy = { root: { type: 'not-a-real-element-type' } };
  broken.notARealField = true;
  if (validators.api(broken)) {
    console.error('PROBE FAILED: the validator accepted a deliberately broken spec.');
    process.exit(3);
  }
}

console.log(JSON.stringify({ schema: schemaVersion, checked, failed, skippedNonSpecFiles: skipped, refusalProbe: probeDoc ? 'rejected broken spec' : 'not run (no api document)' }));
process.exit(failed ? 1 : 0);
