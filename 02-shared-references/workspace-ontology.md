---
title: Workspace Ontology + Routing Map
spec_version: "1.0"
status: canonical
---

# Workspace Ontology + Routing Map

The shared vocabulary this workspace's governance depends on, plus the **routing map** that
answers the one question every contributor (human or LLM) must answer before writing:
**"where does this belong?"** Keep the rules here unambiguous — the contribution framework
([[08-workspace-contribution-framework]]) and [[AGENTS]] both point back to this file.

## Vocabulary

### Skill layers (the load-order model)
- **foundation** — a hub that owns *context-free principle* for a domain. Loaded **before** any
  specialty work in that domain. "The specialty is a special case of me." Example: `design-foundations`.
- **hub** — a discipline lead skill that routes to spokes. Loads after its foundation, before its spokes.
  Example: `lead-ui-designer`.
- **spoke** — a specialty skill that owns *applied-in-context* knowledge. Loads after its hub.
  Example: `uid-color-for-ui`.
- **cross-cutting** — a governance/quality *lens* (accessibility, visual-QA, some tooling) applied
  **sideways/after** at every layer. Not an ancestor of anything; attached by `governed_by`/`governs`
  + reciprocal links. "I check your output; I'm not your origin." Example: `a11y-visual`.

### Content-ownership rule (resolves duplication)
> **Foundations own "why it's true anywhere." Specialty spokes own "how it applies here."**
> If a statement is equally true for print, screen, data, motion, and 3D, it belongs in the
> foundation. If it names a medium-specific constraint (pixel grid, CMYK gamut, dark-mode surface
> lightness, frame rate), it belongs in the specialty spoke.

### Knowledge vs. memory vs. context vs. preference (the non-skill layers)
- **knowledge** (`08-knowledge/`) — durable domain insight *learned from real work*: "here's what we
  found out about X." Validated patterns, working theories, research synthesis. Domain-scoped.
- **memory** (`06-context/memory/`) — durable *non-project* facts about Sean's world and the working
  relationship: tools, accounts, environment, recurring guidance, decisions-and-why. Not domain how-to.
- **context** (`06-context/`) — operational state: who Sean is (`role-and-context`), active projects
  (`project-context`), what happened (`session-log`), structural file index (`artifact-registry`).
- **preference** (`04-preferences/`) — stable, *deliberately set* behavioral defaults (tone, format,
  terminology). Changed only on an explicit user signal.

### Delivery vocabulary (context, audience, medium, evidence)
Defined in `02-shared-references/delivery-playbooks/` ([[02-shared-references/delivery-playbooks/README|README]]):
- **context profile** — the declared fact of who owns/reviews a piece of work (`personal-solo` /
  `centric-engineering` / `centric-design`). Resolves **before** any delivery or repo action; never
  guessed. Spec + resolution order: [[00-context-profiles]].
- **forward test** · **three altitudes** · **Proofboard** — the audience bar (forwardable without
  translation), the explanation model (plain english → how it works → full detail, caveats at the top),
  and the visual validation harness for code-heavy work. See [[01-audience-contract]] and
  [[05-validation-harness]].

### Edge types (cross-links)
`foundation` (load-before, precedence) · `hub` · `spoke` · `applies-in` · `governed-by` · `peer` ·
`encodes-into`. Only `foundation →` carries load precedence; the rest are navigational. All edges are
**reciprocal** (CI-enforced).

### Three graphs (do not cross)
1. **Skill-load** — `## Related` on skills (`foundation` / `hub` / `spoke` / `governed-by` / …).
2. **Epistemic** — `relations:` on knowledge and decisions (`builds-on` / `refutes` / …).
3. **Domain artifact** — documentation-as-data for a job context. Design-systems uses DSDS 0.20
   (`system` / `component` / `token` / `theme` / `entry` / `shared`) at [[dsds-constitution]].
   Other job contexts use `domain-constitution/1.0` at [[domain-constitutions]] (same intents;
   do not force DSDS token/theme kinds onto engines or datasets). Do not mix edge vocabularies.

### Idempotent methods (method, not style)
A **method** that stays true if the brand, engine, repo, or study changes. Not a hex, radius,
engine version, or dataset path. Design-systems canonical: [[idempotent-design-decisions]]
(APCA/role-scale color, overlay emphasis, one-light elevation). Other domains keep methods in
their `dc-*.yaml` `shared[]` ([[constitution-spec]]). A project's `DESIGN.md` / `RENDER.md` /
ADR still owns values and look. Audience stamps (`for: human | agent | all`) live on
constitution sections and on `## For future agent` blocks; see [[vault-graph-conventions]].

## The routing map — "where does this belong?"

Consult before any write. Mirrored (compressed) in [[AGENTS]] and expanded with rationale in
[[08-workspace-contribution-framework]].

| If the thing is… | It goes to… | Write rule |
|---|---|---|
| Active project state / pending work | `06-context/project-context.md` + project `SESSION-STATE.md` | per-project, operational |
| A baton's older history (past 12 KB) | `history/YYYY-MM.md` beside the `SESSION-STATE.md` (a project's, or a scoped one deeper in it); `history/README.md` is its generated index | moved word for word (the app does it by itself); `validate-batons.py` gates it; search with `project-recall.py` |
| What happened this session | `06-context/sessions/<id>.md` fragment (compaction folds it into `session-log.md`) | one fragment per session; never append to the log directly |
| A durable, non-project fact about Sean's world (tools, accounts, environment, working relationship) | `06-context/memory/` (typed entry) | one fact/file + `MEMORY.md` index |
| A stable, deliberate behavioral default (tone, format, terminology) | `04-preferences/user-preferences.md` | only on explicit user signal |
| A validated domain pattern/insight learned from real work | `08-knowledge/<domain>/` | entry + `_INDEX.md` |
| A reusable "when X, do Y" capability | `03-skills/<name>/SKILL.md` | frontmatter v2 + `## Related` |
| A cross-cutting method / lens / operating model | `01-frameworks/` | new framework only if 3+ consumers |
| A durable standard / spec / vocabulary | `02-shared-references/` | additive |
| A Linear, Jira, or GitHub ticket, and a mirrored Linear copy of one | `02-shared-references/plain-ticket-rule.md` | shared plain shape; same title and first lines; Linear holds the status |
| A living intent spec (multi-agent plan) | owning project `docs/INTENT.md` or the code repo; shape [[intent-spec]] | not Linear; not chat |
| A project's intent (problem, audience, knowns/unknowns, scope) | `<repo>/PROJECT.md` + one `AGENTS.md` pointer line; vault-only projects: a README `## Project intent` block; shape [[intent-spec]] | the repo holds it, the vault points (never copies); employer repos: neutral render by PR, from an employer-approved surface (Claude, Cursor or Codex) |
| A project's planning docs (requirements, flow, build phases, tests, ship list) | beside `PROJECT.md` in the repo or `07-projects/<id>/`, mapped by `DOC-PACK.md`; shape [[doc-pack-standard]] | the repo holds them, the vault points; map existing docs instead of copying; employer repos by PR only |
| A project's plain page (stage, next step, parts, links) | template `00-bootstrap/templates/project-page.md`; filled page `07-projects/<id>/project-page.md` | readable as plain markdown outside Obsidian; full web links; no ticket bodies, customer detail, or hostnames |
| The seven project stage names and the map from older status and gate names | `02-shared-references/project-stages.md` | keep the older names in the files that already use them; the project page points here |
| Short stage checklists for product, user research, information architecture, design, development, and data | `02-shared-references/stage-checklists.md` | each item uses a stage finish check and points at a skill or framework that already exists; the project page points here |
| A standing design *method* (not a project's look) | `02-shared-references/idempotent-design-decisions.md` + DSDS `shared[]` | method here; values in the target system |
| A portable DS documentation view | `02-shared-references/dsds/` (DSDS 0.20) | view of facets 1–17; not a contract |
| A job-context constitution (UX, eng, game, vision, …) | `02-shared-references/domain-constitutions/` | methods + complements; not project values; spec [[constitution-spec]] |
| Why a structural choice was made | `06-context/memory/` (`type: decision`) | decision record |
| What a memory helper captured (claude-mem session summaries and saved notes) | `06-context/agent-memory/<helper>/<project>/YYYY-MM.md`; `README.md` is its generated index | generated by `python3 09-tools/memory-mirror.py` (helpers declared in `memory-helpers.json`; nightly fold), never hand-edited; each record marked as also stored by the helper; employer code, files and paths masked; customer or critical data dropped ([[decision-memory-helpers-mirrored]]) |
| A generated deliverable | `05-artifacts/` | versioned, never overwrite |
| A vendor-surface artifact (Claude Artifact, ChatGPT/Gemini canvas, HTML preview, chat-generated doc) | owning `07-projects/NN-*/` (project-scoped) or `05-artifacts/` (generated deliverable); name per [[artifact-standards]] | filesystem: write the vault file as the original — do not treat the vendor panel as source of truth. Web/no-FS: emit a copy-ready block + suggested path. HTML stays HTML when it is a rich deliverable. Never copy employer-repo canvases into this vault. [[decision-vendor-surface-artifacts]] |
| A Cursor canvas (`.canvas.tsx`) | personal: git-tracked copy under the owning `07-projects/…/canvases/`; employer: that repo's `canvases/`; live file stays in `~/.cursor/projects/<slug>/canvases/` | dual-home: IDE compiles only the live path; `python3 09-tools/cursor-externalize.py` at session-end. Never copy employer-repo canvases into this vault |
| An actual repo / codebase / non-Figma working file or asset | the platform-relative `Projects/` dir (resolve to the local checkout per device) | never inside this workspace; never hardcode the path |
| Machine-local agent config (`~/.claude`, `~/.cursor` — per-device) | owned by `00-bootstrap/` (canonical copies in `dist/`, installed/verified by the doctor); per-machine install state recorded as a `06-context/memory/` fact | never hand-edit the installed copy — change `dist/`, rerun the doctor |
| Hook / adapter code (`.claude/hooks/`, surface shims) | versioned in-workspace at its consumption path; canonical machine-layer copies + install notes in `00-bootstrap/` | edit in-workspace; machine layer flows through `dist/` + doctor |
| Environment / bootstrap logic (installers, doctors, beacons) | `00-bootstrap/` | doctor (`00-bootstrap/doctor/`) is the verifier; keep idempotent |
| Something being retired | `_archive/` + `ARCHIVE-LOG.md` | tombstone + provenance |

> **Externalize everything.** Nothing durable lives *only* in an agent's private/internal memory (Claude
> Code's `.claude` store, a Chat/Design session, any per-tool memory, a vendor Canvas/Artifact/HTML
> panel) — it routes to one of the rows above. A memory helper may keep its own copy, as long as
> what it captures is mirrored here ([[decision-memory-helpers-mirrored]]). This is an [[AGENTS]] Core rule; rationale in [[decision-externalize-everything-to-workspace]]
> and [[decision-vendor-surface-artifacts]].

## Foundations: when a domain earns one

A domain earns a `*-foundations` hub when **3+ sibling specialty hubs provably re-derive the same
context-free principle.** One consumer → it's just that hub's core principles, not a foundation. A
principle applied everywhere but owned by no single layer → it's **cross-cutting**, not a foundation.

## Tooling pointers (workspace-native, no external dependency)
- `09-tools/build-registry.py` → generates `03-skills/skills.registry.json` from frontmatter. Stdlib-only.
- `09-tools/vault-retrieve.py` → Layer-1 lexical FTS over the personal vault (paths + TL;DR snippets). Complements trigger routing; does not replace it. Stdlib-only.
- `09-tools/generate-display-svg.py` → emit live HUD/schematic SVG from a JSON grammar. Refuses raster cutouts. Driven by [[gd-generation-tooling]]. Stdlib-only.
- Which model on which surface for which work: [[model-routing]] (canonical; load when picking a
  model, onboarding a surface, or switching work kind mid-session).
- Frontmatter contract: [[skill-frontmatter]]. · Loading algorithm: [[AGENTS]].
