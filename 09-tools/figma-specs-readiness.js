// figma-specs-readiness.js — read-only check: will this Figma page produce a good Spectacular spec?
//
// Paste into use_figma (or a plugin console) and set PAGE_ID. It changes nothing.
// Rules come from https://spectacular.systems/plugin/best-practices/
// Run one page per call. Page context resets on each call.
//
// Severity is ours, based on what the generator was seen doing on 2026-11-06:
//   siblingDuplicates  CONFIRMED LOSS   same-named siblings collapse into one spec element
//   hiddenModeAxes     CONFIRMED LOSS   axes held in component-scoped modes never become props
//   genericNames       Must             `Frame`, `Vector` become element keys
//   contentAsName      Must             a text layer named after its copy becomes the key
//   collapsedState     Should           fixable in config through the `states` convention
//   rawFills           Should           the spec reports a literal instead of a token
//   partialLayers      INFO ONLY        layers absent from some variants. Usually fine
//                                       (a focus ring appears in focus variants). A human
//                                       decides whether any is a rename.
const PAGE_ID = 'REPLACE_ME';

const page = await figma.getNodeByIdAsync(PAGE_ID);
await figma.setCurrentPageAsync(page);

const everything = page
  .findAllWithCriteria({ types: ['COMPONENT_SET', 'COMPONENT'] })
  .filter((n) => !(n.type === 'COMPONENT' && n.parent && n.parent.type === 'COMPONENT_SET'));
const owners = everything.filter((o) => !/^Deprecated/i.test(o.name));

const collections = await figma.variables.getLocalVariableCollectionsAsync();
const nameOf = (id) => (collections.find((c) => c.id === id) || {}).name || null;
const isFoundation = (name) => !name || /^Foundations/i.test(name);

const GENERIC = /^(Frame|Group|Rectangle|Vector|Ellipse|Line|Text|Layer|Instance|Union|Subtract|Polygon|Star)( \d+)?$/i;
const STATE_PROP = /^(state|status|interaction)$/i;
const NOT_INTERACTION = /^(disabled|selected|loading|error|invalid|checked|read ?only|locked)$/i;

const out = {
  page: page.name,
  componentsOnPage: everything.length,
  deprecatedSkipped: everything.length - owners.length,
  audited: owners.length,
  variants: 0,
  readyForDev: 0,
  withDescription: 0,
  siblingDuplicates: [],
  hiddenModeAxes: [],
  genericNames: [],
  contentAsName: [],
  collapsedState: [],
  rawFills: [],
  partialLayers: [],
};

for (const owner of owners) {
  const variants = owner.type === 'COMPONENT_SET' ? owner.children.filter((c) => c.type === 'COMPONENT') : [owner];
  out.variants += variants.length;
  if (owner.description) out.withDescription++;
  if (owner.devStatus && owner.devStatus.type === 'READY_FOR_DEV') out.readyForDev++;

  const defs = owner.componentPropertyDefinitions || {};
  for (const [key, def] of Object.entries(defs)) {
    if (def.type !== 'VARIANT' || !STATE_PROP.test(key.split('#')[0])) continue;
    const mixed = (def.variantOptions || []).filter((v) => NOT_INTERACTION.test(v));
    if (mixed.length) out.collapsedState.push(`${owner.name}: ${mixed.join('/')}`);
  }

  const dup = new Set(); const generic = new Set(); const content = new Set();
  const axes = new Set(); const nameSets = []; let raw = false;
  for (const variant of variants) {
    for (const id of Object.keys(variant.explicitVariableModes || {})) {
      const name = nameOf(id);
      if (!isFoundation(name)) axes.add(name);
    }
    // Stay in this component's own layers. Instance internals belong to the other component.
    const nodes = variant.findAll((n) => {
      for (let p = n.parent; p && p !== variant; p = p.parent) if (p.type === 'INSTANCE') return false;
      return true;
    });
    const names = new Set(); const seen = new Set();
    for (const n of nodes) {
      names.add(n.name);
      const siblingKey = `${n.parent.id}|${n.name}`;
      if (seen.has(siblingKey)) dup.add(n.name);
      seen.add(siblingKey);
      if (GENERIC.test(n.name)) generic.add(n.name);
      if (n.type === 'TEXT' && n.name === n.characters && /[\s.,!?*]|^\d+$/.test(n.name)) content.add(n.name.slice(0, 32));
      if ('fills' in n && Array.isArray(n.fills) && n.type !== 'INSTANCE') {
        for (const f of n.fills) {
          if (f.type === 'SOLID' && f.visible !== false && !(f.boundVariables && f.boundVariables.color) && !n.fillStyleId) raw = true;
        }
      }
    }
    nameSets.push(names);
  }

  if (dup.size) out.siblingDuplicates.push(`${owner.name}: ${[...dup].slice(0, 3).join(', ')}`);
  if (axes.size) out.hiddenModeAxes.push(`${owner.name}: ${[...axes].join(', ')}`);
  if (generic.size) out.genericNames.push(`${owner.name}: ${[...generic].slice(0, 3).join(', ')}`);
  if (content.size) out.contentAsName.push(`${owner.name}: ${[...content].slice(0, 2).join(' | ')}`);
  if (raw) out.rawFills.push(owner.name);
  if (nameSets.length > 1) {
    const union = new Set(nameSets.flatMap((s) => [...s]));
    const partial = [...union].filter((x) => nameSets.some((s) => !s.has(x)));
    if (partial.length) out.partialLayers.push(`${owner.name}: ${partial.slice(0, 3).join(', ')}`);
  }
}

return {
  counts: Object.fromEntries(Object.entries(out).map(([k, v]) => [k, Array.isArray(v) ? v.length : v])),
  ...out,
};
