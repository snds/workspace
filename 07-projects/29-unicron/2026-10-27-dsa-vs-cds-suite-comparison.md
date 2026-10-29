---
type: report
created: 2026-10-27
status: for-review
---

# DSA vs the CDS analytics suite: feature comparison

**Compared:** `snds/dsa` at `a9343c1` (main, 2026-10-16) against `cpes-software/cds` `tools/ds-analytics-suite` on `main` (last push 2026-10-20), plus its sibling `tools/system-usage`. Read-only. Nothing was changed in either repo.

## Bottom line

- **They are two different programs, not two versions of one.** They share the `dsa` command name and the subject. They share no code.
- **`snds/dsa`** is a small, clean library and CLI (about 2,000 lines, 49 tests). It does three things: inventory and adoption, composition-pattern candidates, and a CI ratchet.
- **The CDS suite** is a full application (about 19,000 lines of TypeScript, 133 tests, plus a React dashboard). It does findings with owners and GitHub issues, element-by-element migration review with screenshots and Storybook measurements, Figma usage, version and token metrics, history in DuckDB, a published dashboard, and an agent workbench.
- **Each has features the other lacks.** A straight swap in either direction is a regression. If CDS consumed today's `@snds/dsa`, it would lose almost everything it uses. If DSA simply absorbed the suite, DSA would inherit heavy CDS coupling.
- **The suite is CDS-coupled in about 40 files** (225 direct references), mostly through the `@centric/` package scope, CDS file conventions, and the `cds-bench` agent tools. Most of it is configurable in principle. Some of it is hard-coded.
- **Rights:** the suite's `package.json` says `"license": "UNLICENSED"` and `"private": true`. `snds/dsa` is public under Apache-2.0 and its README and NOTICE call it a clean-room build with no employer material. Copying the suite's code into `snds/dsa` needs Centric's clearance first, and the two files would have to change.

## Feature by feature

Legend: ✅ has it · ◐ partial or different approach · — missing.

### Finding the code and the system

| Feature | snds/dsa | CDS suite | Notes |
|---|---|---|---|
| Config file `dsa.config.json` | ✅ zod-validated, published JSON Schema | ✅ hand-typed, no schema | Different shapes. Same file name. |
| Config discovery | ✅ walks up to the nearest config | ✅ walks up to the host repo root (workspaces, then git) | |
| `init` (write a starter config) | — | ✅ guesses core packages from workspaces | |
| `where` (show resolved root and paths) | — | ✅ | |
| Design-system packages | ✅ `system.packages` | ✅ `designSystem.core.packages` | |
| shadcn-style in-repo DS source | ✅ `localAliases` + tsconfig paths + workspace names | ✅ local shims resolved (`export *` re-exports, wrapper components) | Suite counts use through shims as DS use. |
| Core / child libraries / consumers as separate tiers | — | ✅ | DSA has one system and "everything else". |
| Other repos (local path or git URL, cloned to `.dsa/remotes`) | — | ✅ `children[].path`, `extraRepos`, `git`, `--remote` | |
| Internal consumers (docs, Storybook) excluded from clusters | — | ✅ `internalConsumers` | |
| Per-app measure switches | — | ✅ `apps["name"]` | |
| Element-tag prefixes (`<ds-data-table>`) | — | ✅ `tagPrefixes` | For Angular, Vue globals, web components. |

### Code scanning

| Feature | snds/dsa | CDS suite | Notes |
|---|---|---|---|
| React JSX / TSX | ✅ ts-morph (type-aware) | ✅ Babel parser | |
| Vue single-file components | — | ✅ | |
| Angular templates (`.html` and inline) | — | ✅ | |
| Element kinds ds / local / html / external | ✅ | ◐ DS instances and natives | DSA's four-way split is the basis of its custom ratio. |
| Component inventory (uses and files per component) | ✅ | ✅ | |
| Adoption ratio | ✅ `(local + html) / total` per directory | ✅ `custom_ratio` per app | |
| `className` / `style` / spread overrides | ✅ counted | ✅ counted, with Tailwind drift filter | Suite counts `className` only when it carries drift, when Tailwind is configured. |
| Tailwind tier-leak and arbitrary-value drift | — | ✅ reads the host's tier-leakage spec and semantic CSS | |
| Token compliance (raw colors vs token refs) in new code | — | ✅ git-window based | |
| Raw HTML controls | ✅ `rawElements` (default `button`), skips elements passed through props | ✅ from the DS's own element map plus per-app exceptions | |
| Look-alikes: local components named like DS ones | ✅ name, near-name, thin wrapper, small rebuild, synonym (`Modal`→`Dialog`) | — | Suite's look-alikes are raw native elements, not named local components. |
| Look-alikes: native elements imitating a component | ◐ via raw elements | ✅ `lookalikes` map (`select`→`Select`) | |
| Deprecated component use | — | ✅ `deprecated` map | |
| Version currency from lockfiles (npm, pnpm, yarn v1) | — | ✅ plus `--registry` | |
| Pin currency (days behind a pinned SHA) | — | ✅ | |
| Reachability (unused code, render conditions, the control that opens it) | — | ✅ | |

### Pattern discovery

| Feature | snds/dsa | CDS suite | Notes |
|---|---|---|---|
| Composition graph | ✅ | — | |
| Pattern candidates (3+ occurrences, 2+ hosts) with tiers pattern / compound / variant / snowflake | ✅ | — | Suite lists this as a future "Beta discovery" phase. |
| Nearest existing pattern from a catalog | ✅ `data/pattern-catalog.json` | — | |
| Component families map | ✅ `data/component-families.json` | — | |
| Ignore a candidate, park after N ignores | ✅ `decisions.json` | — | |
| Group elements by shared style constant | — | ✅ `elements --patterns`, `decide --pattern` | Style patterns, not compositions. |

### Element migration review (suite only)

| Feature | snds/dsa | CDS suite |
|---|---|---|
| Per-element recommendation: component, variant, size, or gap, or keep native | — | ✅ |
| Confidence with weighted reasons, alternatives, accessibility notes | — | ✅ |
| 90% rule: below threshold, a human decides | — | ✅ |
| Component signatures generated from DS source (`signatures`) | — | ✅ |
| Rendered signatures measured in Storybook (`render`), cached by input hash | — | ✅ |
| App screenshots with a crawler that explores UI states (`shots`, `setup`) | — | ✅ Playwright |
| Placement evidence (landmarks, ARIA state, geometry) | — | ✅ |
| Parts and their containers (MenuItem needs Menu, etc.) | — | ✅ |
| Host copies of DS components detected | — | ✅ |
| Decisions file, `explain`, `decide`, `plan` with per-instance JSX | — | ✅ |
| Scanner hints (`dsa.hints.json`) | — | ✅ |

### Findings, workflow and output

| Feature | snds/dsa | CDS suite | Notes |
|---|---|---|---|
| CI gate | ✅ ratchet: exit 1 if any correct-use count grows; `--init`, `--update`; new metrics not compared until accepted | ◐ findings with thresholds; no build-failing gate | DSA's ratchet has no counterpart. |
| Metric catalog with thresholds | — | ✅ `catalog/metric-catalog.yaml` (18 metrics) | |
| Rules → findings routed to owners | — | ✅ 9 rules | |
| Finding lifecycle (stable IDs, hysteresis, merge, snooze) | — | ✅ | |
| Settings with change log | — | ✅ `settings`, `settings set` | |
| GitHub issue drafts and sync | — | ✅ templates, markers, weekly budget | |
| Action Queue with an agent prompt | — | ✅ | |
| Run history | — | ✅ DuckDB | DSA lists this as a roadmap item (snapshot pipeline). |
| Trends | — | ✅ | |
| Figma usage (instances, name-based detaches) | — | ✅ optional module | DSA lists a Figma adapter as planned. |
| Agent readiness (`cds-bench`, `check_usage`) | — | ✅ | |
| Agent workbench (briefed agent, sandbox worktree, MCP server) | — | ✅ | |
| Text summary in the terminal | ✅ | ◐ | |
| JSON reports with published schemas | ✅ `scan`, `patterns`, `ratchet`, `config`, `suggestion-record` | — | Suite writes HTML and DuckDB; no public JSON contract. |
| Library API (import and call from code) | ✅ | — | Suite is CLI and server only. |
| HTML report | — | ✅ single-file React app | |
| Live server with settings, secrets, run button | — | ✅ `serve` on 127.0.0.1 | |
| Static published dashboard (GitHub Pages) | — | ✅ `publish` | |

### Engineering

| | snds/dsa | CDS suite |
|---|---|---|
| Size | ~2,000 lines src | ~19,000 lines src + UI |
| Tests | 49 (vitest) | 133 (node:test, 2 browser suites) |
| Package manager | pnpm | npm |
| Node | ≥22 | ≥20 |
| Runtime deps | 5 light (ts-morph, commander, fast-glob, zod, picocolors) | 7 heavy (Babel, DuckDB native, Vue compiler, htmlparser2, Playwright, semver, yaml) |
| Install model | a package (git dep today, npm later) | a folder copied into the host repo |
| License | Apache-2.0, public | UNLICENSED, private |

## Where the suite is tied to CDS

Grouped by how hard each is to lift out.

**Hard-coded (code changes needed):**
- **`@centric/` package scope** in import checks (`scanners/features.ts`: `/^@centric\//`), the fallback role map (`roles.ts`: every `from: '@centric/ui/...'`), and the icon check.
- **CDS component names in classifier logic**: SidebarMenuButton, ToggleGroupItem, DropdownMenuItem, DataTable, GroupRow, ObjectThumb, FilterChip and others in `roles.ts`, `classify-parts.ts`, `classify-fields.ts`, `classify-semantics.ts`, `classify-region.ts`, `host-context.ts`.
- **"CDS" in user-facing text**: "No CDS home yet", "Import CDS X", "Host copies of CDS components" (`identity.ts`, UI views).
- **`cds-bench` and `.cds-bench/runs`** for Agent Readiness (`agent/readiness.ts`), with a `mode: 'cds' | 'host'` switch.
- **Reads the CDS design-system reference** (`design-system/components.json`, `api.json`) for component names (`host-context.ts`).
- **Lab-page rule** (`features/*Lab`) and the PLM prototype's layout assumptions.
- **Dashboard look**: a fixed shadcn preset in `ui/` with no theming hook.

**Convention defaults (configurable, but CDS-shaped):**
- `docs/consume/raw-elements.exceptions.json` and `raw-elements.decisions.json` (`config.ts`, `elements.ts`).
- `packages/ds-lint/raw-elements.json` and `tier-leakage.json`, `packages/tokens/semantic.css`.
- CI secrets named `PROTO_READ_TOKEN`, `CENTRIC_UI_READ_TOKEN`.
- Install by copying the folder into the host repo and walking up to its root.

**Already neutral:** the catalog, rules, lifecycle, store, issues, report shell, Figma scanner, version and token scanners, and the fixture monorepo (`acme`).

**Sibling to fold in:** `tools/system-usage/scan.mjs` (410 lines) overlaps the suite on token and tier-leak counts and feeds the docs site's `/system` page. The suite's own notes say the two haven't been merged.

## What "no regressions" means here

For CDS to switch to consuming DSA without losing anything, DSA has to gain every suite feature above, and CDS's behaviour has to come back through configuration and plug-ins instead of code. For DSA's current consumers (unicron, Mailbird) to lose nothing, DSA has to keep its pattern candidates, ratchet, library API, JSON schemas and named look-alikes.

## Decisions for the planning session

1. **Rights.** Get Centric's clearance before copying suite code into a public Apache-2.0 repo, or re-implement from this feature list. Either way, update `snds/dsa` README "Scope and provenance" and NOTICE.
2. **One package or a core plus plug-ins.** The suite's heavy pieces (Playwright crawler, DuckDB, React dashboard, agent workbench, Figma) could ship as optional packages so a consumer that only wants the ratchet doesn't install a browser.
3. **One config shape.** The two `dsa.config.json` formats conflict. Pick one, with a migration for the other.
4. **Where CDS knowledge lives.** The role map, component names, `cds-bench` hook and file conventions would move into a CDS config or CDS plug-in kept in the CDS repo.
5. **Command-name collision.** Both ship a `dsa` bin. Decide whether the suite's commands join DSA's CLI as subcommands.
6. **Parser.** ts-morph (DSA) vs Babel plus Vue and Angular parsers (suite).
7. **`tools/system-usage`.** Fold into DSA, or retire once the suite (or DSA) owns the numbers.

## Decisions (Sean, 2026-10-27)

1. **Rights:** Sean owns the suite's code. It may be copied into `snds/dsa`. README "Scope and provenance" and NOTICE get rewritten to say so.
2. **Packaging:** core plus add-ons, one repo, several packages.
3. **Config:** dsa's zod-checked format, extended with the suite's ideas. A converter migrates CDS's current file.
4. **CDS knowledge:** neutral plug-in points in dsa; a CDS profile (config plus a small plug-in) kept in the CDS repo. dsa never mentions CDS.
5. **CLI:** one `dsa` CLI. Add-on commands appear when the add-on is installed.
6. **Parser:** one internal element model with an adapter per language. ts-morph stays the React reader; Vue and Angular readers port from the suite.
7. **`tools/system-usage`:** retired. The docs `/system` page reads dsa's JSON.

## Migration plan

Each phase ends green: all existing tests pass, and dsa's current consumers (unicron, Mailbird) see unchanged numbers and an unchanged ratchet.

### Phase 0 — Groundwork in `snds/dsa`
- Turn the repo into a pnpm workspace. `packages/core` stays published as `@snds/dsa` (same exports, same CLI).
- Rewrite README provenance and NOTICE for the ownership decision.
- Define the plug-in interface (a "profile"): component-name source, role map, file-path conventions, readiness provider, UI wording, extra rules and metrics.
- Define the shared element model the language adapters feed.

### Phase 1 — Config
- Extend the schema: system tiers (core, children, consumers), other repos (path or git), internal consumers, per-app switches, tag prefixes, look-alike and deprecated maps, token patterns, Tailwind, modules, GitHub, Figma, review and screenshot settings, rule settings.
- `dsa config migrate <suite-config>` converts the suite's format.
- Old dsa configs keep working unchanged.

### Phase 2 — Core ports (light dependencies only)
- Host-root and workspace discovery, `where`, `init`, other-repo cloning.
- Vue and Angular adapters; local-shim resolution.
- Version currency (npm, pnpm, yarn lockfiles) and pin currency.
- Token compliance in new code; Tailwind drift; native look-alike map; deprecated components.
- Metric catalog, rules, findings with owners, lifecycle (stable IDs, hysteresis, merge, snooze), settings with change log.
- GitHub issue drafts and sync.
- Kept from dsa: pattern candidates, ratchet, library API, JSON schemas, named look-alikes.

### Phase 3 — Add-ons
- `@snds/dsa-review`: element review, signatures, Storybook rendering, screenshots and crawler, placement, reachability, decisions, plan (Playwright).
- `@snds/dsa-dashboard`: `serve`, HTML report, `publish`, Action Queue, Trends, the React UI.
- `@snds/dsa-history`: DuckDB run store (see open question A).
- `@snds/dsa-figma`: Figma usage module.
- `@snds/dsa-agent`: agent workbench, MCP server, readiness provider hook.

### Phase 4 — Neutralize
- Replace every hard-coded CDS item (the `@centric/` scope, component names in classifiers, "CDS" wording, `cds-bench`, `docs/consume` and `ds-lint` paths) with profile lookups and neutral defaults.
- A check in dsa's CI fails if `cds`, `centric` or `@centric` appears in dsa source.
- Port the suite's 133 tests against the neutral `acme` fixture.

### Phase 5 — CDS switch-over (in `cpes-software/cds`, Centric identity, branch → PR → human review)
- Add `@snds/dsa` and the add-ons CDS uses as dependencies.
- Add the CDS profile: config plus plug-in with the role map, component-name source, `cds-bench` readiness, file conventions.
- **Parity gate:** run the old suite and new dsa on the same CDS commit. Findings, counts, element recommendations and queue items must match, or each difference is explained and accepted.
- Remove `tools/ds-analytics-suite` and `tools/system-usage`; point the docs `/system` page and the Pages workflow at dsa.

### Open questions
- **A. Run history storage.** Recommendation: core keeps a plain JSON run log, so findings lifecycle works without a native database. DuckDB and Trends live in `@snds/dsa-history`.
- **B. How CDS installs dsa.** GitHub release tarballs now (like unicron), npm later.
- **C. Unmerged CDS branches.** `feat/system-usage-dashboard` and any open suite branches need to land or be folded in before the parity run.

## Not checked

- Neither tool was run against the other's fixtures, so behaviour differences inside a shared feature (for example, how each counts `className` overrides) are from reading code and docs, not measured.
- Only `main` was read. Open branches in `cpes-software/cds`, such as `feat/system-usage-dashboard`, weren't.
- Files skipped: the built dashboard bundle, the published `site/` folder, screenshots, and the vendored shadcn UI components.
