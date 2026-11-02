---
tags: [design-systems, ontology, abstraction, tokens, components, patterns, scanner, dsa, ai-legibility, measurement]
created: 2026-10-29
updated: 2026-10-29
status: working
confidence: medium
sources:
  - "Seven research lenses, 2026-10-29: /Users/sean.sands/Projects/dsa-corpus/research/*.md (tokens-foundations, component-code, design-and-governance, ia-ontology-patterns, backend-platform, measurement-metamodels, ai-legibility); ~50k words, URLs and [verified/known/unverified] marks inline"
  - "Ten-system scanner corpus with hand-built ground truth: /Users/sean.sands/Projects/dsa-corpus (report: findings/report.md, gaps: findings/gaps.md)"
  - "Primary sources read on Medium 2026-10-29 (Sean's subscription): Curtis on token naming, tiers, contributions and component API; Airbnb Ghost Platform; Kozakiewicz on graph retrieval; Vaeghi on a design-system MCP; Ouriach on adoption — summaries in /Users/sean.sands/Projects/dsa-corpus/research/medium-verification.md"
related_skills: [ds, ds-advisor, ux-component-library, ai-design-systems]
related_projects: [29-unicron]
relations:
  builds-on: ["[[09-component-and-pattern-framework]]", "[[design-token-architecture]]", "[[component-contracts-and-schemas]]", "[[ds-analytics-measurement-and-tooling]]"]
  relates-to: ["[[agentic-ds-context-model]]", "[[ai-and-design-systems]]", "[[interaction-state-semantics]]", "[[ds-native-theming-survey]]"]
---

# The design-system abstraction model — kinds, concepts, realizations, uses

## For future agent

- **TL;DR:** A design system is a graph of **abstractions** and the **relationships** between them.
  At every layer — intent, foundations, tokens, behaviour, components, parts, variants, patterns,
  templates, domain objects — the same four levels repeat:
  **Kind** (universal, name-free: "dialog", "danger tone", "title part") →
  **System concept** (this system's named decision: `Modal`, `color.bg.danger`) →
  **Realization** (an artifact in a medium: `<Modal>`, `.modal`, `<sl-dialog>`, a Figma component set,
  a CSS variable, a CMS block, a wire type string) →
  **Use** (an instance in consumer code or a design file).
  Typed edges join levels within a layer (aliases, composes, has-part, broader) and across layers
  (binds-token, realizes-ARIA-pattern, represents-object, maps-to-design). Every edge carries
  **evidence**: where it was read, by which extractor, how reliable that source class is.
- **Why it matters for tooling:** a scanner that recognises a system by one realization form (an
  import, a JSX root, a `cva` call) is blind to every other form. The ten-system corpus proved it:
  dsa found almost nothing outside import-based React + cva. A general scanner resolves *any*
  realization up to the system concept, and the system concept up to the kind.
- **Key claims:** §2 (the four levels), §3 (the layer stack and its edges), §4 (the five joins
  measurement needs), §5 (source reliability order), §6 (where the field disagrees), §7 (what
  scanners must do), §8 (legibility: what to read and emit).
- **As of:** 2026-10 · **Status:** working — research synthesis, not yet tested against the corpus.
- **Audience:** `for: agent` + Sean.

## 1. Already in the workspace (extend, don't duplicate)

- [[09-component-and-pattern-framework]] owns the layered model (§3), the Universal Component
  Schema and its 18 facets (§5), lineages (§10), the AI-legible layer (§11), DESIGN.md (§12).
- [[design-token-architecture]] owns token tiers and the Curtis-vs-Frost split.
- [[component-contracts-and-schemas]] owns contracts and DSDS. **Update:** DSDS (Design System
  Documentation Schema) is at **v0.23.1** (draft) as of 2026-10; that entry records 0.20.
  DSDS guidelines carry `checkedBy: automated|assisted|manual` — the only format that links a prose
  rule to the check that verifies it.
- [[ds-analytics-measurement-and-tooling]] owns metrics and tool choice.

This entry adds the **cross-layer graph**: what the abstractions are at each layer, how they connect,
and how each appears in real artifacts across roles and construction methods.

## 2. The four levels (the repeating unit)

| Level | What it is | Lives | Example (dialog) | Example (danger tone) |
|---|---|---|---|---|
| **Kind** | A universal, name-free concept the whole field shares | Research, specs (ARIA, APG, Open UI, DTCG types) | dialog: root role `dialog`, parts title/description/close, modal trait | tone.danger: "something went wrong or is destructive" |
| **System concept** | One system's named decision about a kind | The system's docs, design file, contract | `Modal` with sizes sm/md/lg | `color.feedback.danger.bg` |
| **Realization** | An artifact that carries the concept in one medium | Code, design files, docs, data, agent surfaces | `<Modal>`, `.modal`, `<sl-dialog>`, `mat-dialog`, Figma set "Modal", `govukX()` macro, CMS block | `--bs-danger-bg-subtle`, `$danger`, `theme.palette.error`, Figma variable, `colorDanger` |
| **Use** | A realization placed in a product | Consumer code, design files, payloads | `<Modal size="sm">` in `settings.tsx:42` | `var(--x)` on line 12 of `card.css` |

Rules that follow:

1. **Names belong to the system level, never to the kind.** "Toggle" is a switch in one system and a
   toggle button in another; "primary" is an emphasis in one and a tone in another. Type by behaviour
   (roles, parts, states, relationships), name last.
2. **One concept, many realizations.** A Carbon Button is a React export, a web component tag, a set of
   `cds--btn` classes and a Figma set; GOV.UK's is a Nunjucks macro and the `govuk-button` classes it
   emits. These are one concept, not several components. Merge them and keep the evidence.
3. **Mappings between realizations are parity.** Code Connect (Figma ↔ code), variable `codeSyntax`
   (Figma ↔ token name), renderer maps (wire type ↔ component), docs embeds (page ↔ story/frame) all
   say "these two realizations are the same concept". Their coverage is a measure.
4. **Uses connect to realizations, not to kinds.** Counting adoption means resolving each use to a
   realization and then to the concept. A use that matches a kind but no realization is a
   **look-alike** (local UI doing a system component's job).

## 3. The layer stack and its edges

Each layer is a set of kinds and system concepts. Lower layers constrain higher ones.

| Layer | Kinds (examples) | System concepts | Common realizations |
|---|---|---|---|
| Intent | principle, brand attribute, voice | principles page, brand guide | prose, DESIGN.md, docs pages |
| Foundations | color, type, space, size, radius, elevation, motion, grid, breakpoints, iconography, focus, density | the system's scales and rules | docs pages, token groups |
| Tokens | primitive, semantic, component tier; type (color, dimension, typography…); axis (scheme, brand, density, contrast) | named tokens, collections, modes, themes | DTCG JSON, Style Dictionary, Figma variables, CSS vars, Sass, JS themes, Tailwind theme, native assets |
| Behaviour and semantics | ARIA role, APG pattern, state model, behaviour trait (selection, disclosure, modality, typeahead) | primitives, hooks, machines | headless libraries, ARIA attributes, `data-state`, keyboard handlers |
| Components | component kind (dialog, tabs, button…) | the system's components | exports, tags, selectors, classes, macros, Figma sets, manifest entries |
| Parts | part kind (title, trigger, panel, label, hint) | sub-components, slots, parts | `Dialog.Title`, `data-slot`, `data-part`, `::part()`, BEM `__element`, Figma layers |
| Variants and states | variant concept (emphasis, tone, size, shape, density) and state (hover, open, selected, invalid) | axes and values | props, cva/tv keys, recipes, modifier classes, `data-*`, Figma variant properties |
| Compositions | recipe, pattern, block | named patterns and recipes | docs pattern pages, blocks, examples, templates, CMS blocks |
| Templates and pages | template, region, page type, navigation system, layout primitive | app shells, layouts | layout components, routes, landmarks |
| Domain | object, attribute, CTA, content type | product models | schemas (GraphQL, JSON Schema, Zod), CMS models, view models |
| Delivery | package, entry point, platform, catalog, renderer | releases | npm packages, registries, SDUI catalogs, A2UI catalogs |
| Governance | status, version, owner, deprecation, contribution | lifecycle decisions | CHANGELOG, changesets, CODEOWNERS, `@deprecated`, codemods |
| Legibility | manifest, agent file, MCP tool, eval | the system's agent surface | CEM, web-types, registry.json, docs.json, llms.txt, AGENTS.md, skills, MCP servers |

### 3.1 The edges that carry the system

Within a layer:

- **Token —aliases→ Token** (DTCG `{a.b}`, Figma `VARIABLE_ALIAS`, `var(--x, fallback)`, `$a: $b`,
  `@color/x`). Tiers are almost never declared; infer from the alias graph (literal = primitive,
  alias of a literal = semantic), then folder or collection, then name words.
- **Theme = one chosen value per axis** (scheme × brand × density × contrast × …), resolved by a
  resolver file, Figma modes, CSS selectors, `values-night/`, iOS appearances.
- **Component —has part→ Part**, with required/max; **Part —labels / describes / controls / owns →
  Part** through ID references, not nesting (popups are portalled).
- **Component —composes→ Component**; **Recipe —composes→ Component**; **Recipe —graduates to→ Core**.
- **Kind —broader→ Kind** (alert-dialog → dialog → overlay) and **Name —denotes→ Kind**, with false
  friends scoped by lineage. W3C SKOS fits this synonym graph exactly.

Across layers (the interconnection):

- **Component property / state / variant —binds→ Token** — the key cross-layer edge. Forms: `var()`
  in styles, theme access, Tailwind classes, Figma `boundVariables`, component tokens, state layers,
  computed colours (`color-mix`). A hard-coded value is the inverse edge and measures drift.
- **Component kind —has root role→ ARIA role**; **—realizes→ APG pattern**; **State —exposed as→
  ARIA attribute / `data-state` / pseudo-class / prop**. This is the strongest name-free typing edge.
- **Variant value —denotes→ Variant concept** (danger/critical/error/negative/destructive →
  tone.danger) and **Variant axis —maps to→ Figma property / code prop / modifier class**.
- **Object —represented by→ Component** at four depths: reference (link, chip, avatar), summary
  (card, row), detail (page, panel), edit (form). **Attribute data type —edited by→ input component**
  (enum small → radio, medium → select, large → combobox).
- **Pattern —composes→ Component kinds in roles** (login: text input as username, password input,
  submit button, forgot link). **Template —has region→ Region —accepts→ Component | Pattern**.
  **Route —maps to→ Page type** (`[id]` detail, `new` create, `edit` edit).
- **Wire type —instance of→ Catalog entry —maps to (renderer)→ Component —binds→ Token** — how
  servers, CMSs and agents meet the system. Join across repos by the type string.
- **Design component —maps to→ Code component** (Code Connect), **Variable —has code syntax→ Token
  name**, **Doc page —embeds→ Story / frame**, **Typed schema —projects to→ MCP / CLI / skill /
  DESIGN.md**.

## 4. The five joins measurement needs

Every measurement tool fills part of one shape (system publishes assets; consumers contain instances;
rules check sites; records are dated). Five joins carry it; every existing tool is strong on one or
two and blind on the rest:

1. **Use → Realization → Concept** (identity resolution). Imports alone miss global registration,
   attribute selectors, class conventions, macros, relative imports in the system's own stories.
2. **Design realization ↔ Code realization** (Code Connect is the only explicit form; DSDS
   `sourceFiles` another).
3. **Site → Token or hard-coded value** (token compliance), plus **hard-coded value —could be→ Token**
   (only linters with autofix compute it).
4. **Consumer → Version** (currency, from lockfiles).
5. **Measure → Time** (trend).

An adoption number is defined by its **numerator and denominator** (instances, rendered nodes, pixel
area, design layers). Store the definition with the number; never compare numbers with different
definitions.

Two more joins that code analysis alone can't supply:

6. **Concept → Intended scope.** Each artifact deserves its own success definition, set when it is
   created: which surfaces (marketing, app, auth, settings), which consumers, what expected use. A
   table built for three dashboards and used three times is a success (Ouriach). Measure uses against
   intent, by artifact kind, by surface, by audience — never one universal adoption number.
7. **Need → Missing concept** (demand). Searches for components that don't exist, logged by a design-
   system MCP server, are the most honest backlog (Aparat). Pair with look-alikes (local UI that
   imitates a kind) for the supply side of the same gap.

Where the measurement runs matters too: an agent already working inside a product repo can run the
scan locally and report only numbers (Aparat's planned `report_adoption`), so adoption no longer
needs repo access. A server that serves system context can also record **which commit answered each
read**, so teams that last read an old contract can be warned when it changes.

## 5. Where to read each abstraction (reliability order)

1. **Published manifests:** Custom Elements Manifest, web-types, shadcn `registry.json`, per-component
   API JSON (`*.docs.json`, MUI API pages), GOV.UK `macro-options.json` + `fixtures.json`, Primer
   `arguments.json` / `statuses.json`, Storybook component manifest (preview), DTCG token files and
   resolver, Code Connect, Figma REST/Plugin data (when credentials exist; report "not visible", not
   "absent", when they don't).
2. **Compiled type declarations:** Angular `ɵcmp` declarations (selector, inputs, outputs, content
   selectors), `HTMLElementTagNameMap`, Vue `GlobalComponents`, `.d.ts` prop unions.
3. **Style sources:** cva / tailwind-variants / Panda recipes and slot recipes, BEM blocks, elements
   and modifiers, CSS-module class maps, `:host([variant])`, `data-*` selectors.
4. **Typed signatures** across ecosystems (React props, Vue `defineProps`, Lit `@property`, Angular
   `input()`, Svelte props, Compose parameters, SwiftUI initialisers).
5. **Stories and docs examples** (variant names in story ids, argTypes).
6. **Rendered DOM and accessibility tree** (best evidence for typing; needs a render step).
7. **Naming conventions** (lowest; always labelled as inferred).

## 6. Where the field disagrees (pick per system; don't pretend it's settled)

- Source of truth: design file or code (Curtis: a Figma extraction is testimony, not contract).
- Configuration (many props) vs composition (slots; Curtis's "configuration collapse").
- Component tokens: everywhere (Material) vs earned (Frost).
- Component vs pattern boundary, and whether patterns need code at all.
- Naming: platform-literal (HTML/ARIA), product vocabulary, or plain language (GOV.UK).
- Brand and mode as orthogonal axes vs inherited child themes.
- Lockstep vs per-package versioning; centralised vs federated teams.
- Content free of layout (structured content) vs content stored as component trees (page builders).
- Contrast method: WCAG 2 ratios vs APCA (out of WCAG 3 drafts since 2023; undecided as of 2026).

## 7. What a general scanner must do

1. **Build a system model**, not a component list: kinds, concepts, realizations, uses and typed edges,
   each with evidence (source, extractor, reliability tier, confidence).
2. **Read every markup language into one element model** (tag, attributes, classes, children, location,
   ID references): JSX, Vue SFC, Svelte, Angular templates, HTML (also inside Markdown, MDX, Astro),
   Lit `html` templates, template macros (Nunjucks and kin), and native call sites. Skip unclaimed
   files; never guess a parser.
3. **Resolve identity through every realization form**: import symbol (including relative imports into
   the system's own source), tag name and prefix, attribute selector, class block, macro name, wire
   type string. **Host element + system marker = an instance, not a raw element** (`<button matButton>`,
   `class="btn"`, `render={<button/>}`).
4. **Type concepts by behaviour against name-free archetypes** (§9 of the IA research): root roles,
   part roles, ID-reference relations, state model, traits, keyboard, variant vocabulary with
   synonyms; keep an explicit "ambiguous" outcome for known confusions (switch/toggle-button,
   select/combobox, tag/badge/chip, tooltip/popover, alert/banner, menu/navigation).
5. **Recover the relationship graph**: token aliases and tiers, token bindings, composition, part
   relations, pattern co-occurrence, page types from routes.
6. **Merge realizations into one concept** (wrapper outputs, web-component wrappers, Compose
   `OutlinedButton` siblings, Flutter named constructors, `mat-button` selector families) and keep the
   evidence for each merge. Don't count wrappers, vendored copies or story helpers as new concepts.
7. **Store measurement definitions as data**; count `eslint-disable` / `stylelint-disable` comments that
   name system rules, so gaming shows.

## 8. Legibility: what to read, and what to emit

Practitioners are converging on a small set of agent-facing signals. Mature systems **generate** them
from one typed source (Atlassian's schemas → MCP, CLI, skill, DESIGN.md; Primer `*.docs.json` →
`components.json` → `@primer/mcp`; Storybook stories → manifest → MCP); hand-written ones drift.
A scanner should both read and emit:

1. An inventory of agent-facing files, each tagged by **audience** (contributor vs consumer — the same
   `AGENTS.md` filename means opposite things in different repos) and **channel** (repo file, docs URL,
   package, MCP, registry).
2. One record per concept: name, import/invocation forms, description, typed props, examples, status.
3. Design ↔ code links and their coverage.
4. Tokens as DTCG 2025.10 (stable since 2025-10-28; Format, Color, Resolver modules).
5. `llms.txt` plus a Markdown twin per docs page.
6. MCP / CLI tools mapped to the shared verbs: list, search, get, examples, guidance, tokens, install, verify.
7. Version-pinned skills.
8. Provenance and freshness of every generated agent file.
9. A checking loop: token lint, lint exposed as a tool, evals, test runner.
10. Optionally, a generative-UI catalog (A2UI JSON Schema) generated from the concept records.

Evidence that structure beats prose for agents: Sanity measured agent build success rising from 20%
to 90% with a structured UI library plus MCP; plain Markdown docs did worst (2026-08).

## 9. Name-free archetypes (the signal library)

One archetype per component kind, as data, carrying no system's name: SKOS labels (preferred,
alternative, false friends by lineage), broader kind, native elements, APG patterns, root roles, parts
(aliases, role, required, cardinality), ID-reference relations, state model and prop triad
(`value`/`defaultValue`/`onValueChange`), traits, keyboard, variant vocabulary with axis-name and value
synonyms, "distinguish from" tests, and evidence weights (rendered role highest, name lowest). Worked
examples for toast, tabs and dialog are in the IA research file. The same shape extends to token
kinds (color roles, type roles, space steps), pattern kinds (field group, collection view, auth form)
and page kinds (collection, detail, create, edit, settings).

## 10. Verified against primary sources (2026-10-29)

- **Token names are parsed by level vocabulary, not position** (Curtis, *Naming Tokens*, 2020):
  namespace (system, theme, domain) · object (component group, component, element) · base (category,
  concept, property) · modifiers (variant, state, scale, mode). No prevailing order across systems;
  namespaces tend to come first and modifiers last. His "preferred term, aka variants" lists at each
  level are the starting vocabulary for token kinds. Theme is orthogonal to mode.
- **Promote by the rule of three:** record a token inside a component; promote it to a group or
  global token once three or more components need it — the same rule as pattern candidates.
- **Polyhierarchy:** one decision may belong to a concept set (feedback error) and an object set
  (form-control error text); keep both sets complete and alias one to the other. A scanner should
  expect parallel token sets joined by aliases, not flag them as duplicates.
- **Tiers, corrected** (Curtis, *Design System Tiers*, 2019): a **core** (highest quality, everyone,
  owned by a core team) plus **feature sets** below it, either within a business unit or across
  units (a shared editor). Quality criteria tighten with each tier; contribution means promotion
  through tiers. A token "domain" level was anticipated, not observed (2020). Signals: a sibling
  library depending on the core, per-unit kits, "experimental" status.
- **Contributions, corrected** (Curtis, *Defining Design System Contributions*, 2020): a tangible,
  released change by someone outside the core team, on a scale fix → small enhancement → large
  enhancement → new feature. "Light/medium/heavy" is other systems' vocabulary. Signal: merged
  change by an author outside CODEOWNERS, sized by its changeset type.
- **Design ↔ code properties split three ways** (Curtis, *Crafting Component API*, 2021): Figma-only,
  both, code-only. Figma folds prop- and interaction-driven states into one `State` property; code
  splits them into props and interaction. Expect this mapping; it isn't drift. Anatomy drafts diverge
  on part names, hierarchy and subcomponents — the part-alias problem archetypes solve.
- **Server-driven UI** (Airbnb Ghost Platform, 2021): one shared GraphQL schema for all platforms;
  sections as a union of types; `SectionComponentType` lets one data model render several ways.
- **Graph retrieval for agents** (Kozakiewicz, 2026, a stated hypothesis): agents invent components
  when retrieval returns a part without its dependencies; expanding along requires / composes /
  must-not-contain edges returns whole working units. The graph in this model is that index.

## 11. Open questions

- Generalisation, not fit: archetypes should come from research and the [[ux-component-library]]
  dataset, then be tested on corpus systems held out from their construction.
- The rendered accessibility tree is the best typing evidence but needs a render step; which systems
  can be rendered cheaply (stories, docs demos) decides how much is static vs rendered.
- Patterns have the weakest machine signal: co-occurrence in consumer code is a heuristic; documented
  pattern pages and CMS allowlists are the only declared forms.
