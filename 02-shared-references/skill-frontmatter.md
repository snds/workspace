---
title: Skill Frontmatter Spec (v3)
spec_version: "3.0"
status: canonical
---

# Skill Frontmatter Spec — v3

> **v3.0** (2026-12-21) puts the file on the [Agent Skills](https://agentskills.io) standard. The
> top level holds the six spec keys plus the declared client keys. Every graph key below lives in
> `metadata` as `synapse.<key>`, its value one string. **v2.1** added `requires`, **v2.2** added
> `defers_to` and `rigor_role`. The keys and their meanings are unchanged; only where they live moved.

## Where each key lives (contract 3.0)

| Place | Keys | Who reads them |
|---|---|---|
| Top level, spec keys | `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools` | every agent that supports Agent Skills |
| Top level, client keys | `aliases` (Obsidian), `argument-hint`, `user-invocable`, `disable-model-invocation` (Claude Code) | the named client only; declared in [skill-client-keys.json](skill-client-keys.json) |
| `metadata`, `synapse.<key>` | every key in the Fields table below except `name`, `description`, `aliases` | `build-registry.py` and the tools that read the registry |
| Body | prose that tells the agent how to act (was `migration_note`) | the agent, when it loads the skill |

Rules for `metadata`:

- One level of `key: "string"` pairs. No nested maps.
- A list is one comma-separated string: `synapse.triggers: "design token, semantic token"`.
  No item may hold a comma.
- No flow lists (`[a, b]`) anywhere in frontmatter. The reference validator parses with strictyaml,
  which refuses them. `aliases` is a block list (`aliases:` then `  - name` lines).
- Keys without the `synapse.` prefix (such as `family`, `version`) belong to whoever wrote the skill.
  The registry ignores them.

**Why the move changes nothing for agents.** Agents pick a skill by `name` and `description`, then
read the body. They ignore frontmatter keys they don't know, so the graph keys never steered them
at the top level either. Only the workspace router read them, and it now reads `metadata`. Trigger
language that should help a native agent belongs in `description`, which this move leaves alone.

**Checks.** `python3 09-tools/skill-spec-check.py` runs the reference validator (`skills-ref`) when
it is installed and a stdlib mirror of the same rules when it is not.
`python3 09-tools/migrate-skill-fields.py --check` fails on a graph key at the top level, and
`--apply` moves it (mechanical, lossless, re-read before write). Both run in the harness.

Every `03-skills/<name>/SKILL.md` opens with a YAML frontmatter block. These keys are
the **single source of truth** for the skill graph: `09-tools/build-registry.py` reads
them to generate `03-skills/skills.registry.json`, and any agent reads them (directly or via the
registry) to decide what to load and in what order. See [[workspace-ontology]] for the
vocabulary and [[AGENTS]] → "Skill loading precedence" for the algorithm.

v2 is a **backward-compatible superset** of v1: `name` + `description` still suffice. The
added keys are optional but make the graph explicit instead of buried in prose. A skill
without them still loads (the agent falls back to matching `description`) — it just isn't
ordered or cross-linked until migrated.

## Fields

Types below are the logical type a reader gets. In the file, every `synapse.*` value is a string.

| Key | Type | Required | Meaning |
|---|---|---|---|
| `name` | string | always | Identity. **Must equal the directory name.** Kebab-case. |
| `description` | string | always | Routing prose. The zero-cost matching surface (already in the system prompt). Keep the trigger language rich. |
| `aliases` | list | recommended | Obsidian wikilink targets. Set to `[<dir-name>]` so `[[name]]` resolves despite every file being `SKILL.md`. |
| `triggers` | list | hubs, foundations and spokes | Lowercased keyword/phrase list — the deterministic half of `description`. Drives machine routing. **Required for hubs and foundations** — empty list fails `build-registry.py`. Quote multi-word phrases. Use domain phrases, not bare everyday words: `matrix`, `seed`, `smoke` or `exposure` fire on "RACI matrix", "seed data", "smoke test", "risk exposure". `evaluate-skill-routing.py --lint` refuses filler-only and article+noun phrases; for a trigger word with an everyday meaning, add a `forbid_skills` case to `skill-routing-cases.jsonl` (2026-10-14 trigger review). |
| `tier` | enum | migrated skills | `foundation` \| `hub` \| `spoke` \| `cross-cutting`. The load-order class. |
| `area` | string | hubs that own a subspecialty area | The area this hub owns (`design-system`, `ux`, `information-architecture`, `research` …). **One hub per area**: `09-tools/build-area-index.py` generates [[skill-areas]] from it and fails when two hubs claim one area. The harness compiler adopts the hub whose `area` matches before guessing by words. |
| `domain` | string | optional | `design` \| `engineering` \| `product` \| `data` \| `game` \| … Facet for grouping + dedupe. |
| `hub` | string | spokes | The hub this spoke belongs to (creates a spoke→hub load edge). |
| `prerequisites` | list | where order matters | **Hard** "load before me" edges. Keep to 0–2; the resolver walks the chain transitively (so a spoke names only its hub; the hub names the foundation). |
| `related` | list | optional | **Soft** cross-references. Surfaced as suggestions, never auto-loaded. |
| `governed_by` | list | design/eng spokes | Cross-cutting lenses (e.g. `a11y-visual`, `visual-qa-ui-design`) applied *after* this skill produces output. |
| `governs` | list | cross-cutting skills | Inverse of `governed_by`. |
| `surfaces` | list | optional | Where the skill is valid. Default `["*"]`. Use e.g. `["claude-code","mcp"]` for tool-specific skills. |
| `requires` | list | tool-dependent skills | Capability ids ([[capability-registry]]) for external tools (MCP servers / CLIs) the skill needs. The agent **preflights** these before use — see "Capability requirements" below. |
| `defers_to` | list | wrappers / overlaps | Names of workspace skills or framework ids (`framework-13`, `qa`, `eng-foundations`, …) that win on conflict. Used by plugin wrappers and overlapping spokes so shallow marketplace skills cannot override doctrine. Pair with a body **Defers-to** section when human-readable detail is needed. |
| `rigor_role` | enum | optional | Which Domain Rigor Stack layer this skill primarily realizes: `operating-model` \| `command-hub` \| `measurement` \| `load-chain` \| `multi-voice`. Informational; see [[13-domain-rigor-stack]]. |
| `spec_version` | string | optional | Frontmatter contract version. Stamp `"3.0"`. |
| `pinned_version` | string | rare | Keep as-is on framework skills (`fw-*`). Orthogonal to loading. |

## Load-precedence rule

`tier` ranks load order: `foundation` (0) → `hub` (1) → `spoke` (2) → `cross-cutting` (3).
`prerequisites` and the implicit spoke→`hub` edge are the only **hard** edges. The transitive
chain `spoke → hub → foundation` is what guarantees principles load before specialty work —
**without restating the foundation on every spoke.**

## Capability requirements (`requires`)

A skill that depends on an external tool — an MCP server or a CLI — declares it by **capability
id**, not by hard-coding detection or install steps:

```yaml
metadata:
  synapse.requires: "figma-mcp"      # ids defined in 02-shared-references/capability-registry.md
```

The id resolves in [[capability-registry]], which holds the **detection probe**, **per-surface
install command**, and **fallback** for that capability. Before invoking the tool, the agent
**preflights** the capability (see [[AGENTS]] → "Capability preflight") and, if it's absent on the
current surface, follows the registry's fallback (`degrade` / `block` / `route`) instead of failing
opaquely. Reciprocity is enforced: the capability's `powers` list must name the skill, and vice
versa (`09-tools/validate-capabilities.py`).

This keeps skills portable — the same `synapse.requires: "figma-mcp"` works on Claude Code, Cursor, or any
MCP client, because *how* to detect/install lives in one surface-agnostic place.

**Declare it only where the skill *drives* the tool.** `requires` is for skills whose execution
**invokes** the MCP/CLI (e.g. `figma-canvas-designer` calls `use_figma`; `reference-video-review` runs
ffmpeg). It is **not** for: lenses/hubs that orchestrate or merely reference a tool (`design-engineer`,
the `figma` hub, `/qa`), Plugin-API skills that run *inside* the host app rather than via an MCP the agent
calls (`figma-component-generation`, `figma-variable-creation`), or methodology/theory skills that mention
a tool as one option among many (`vis-video-pipelines` discussing ffmpeg; `3d-*` skills citing Blender
Cycles). When a tool is *optional* to a skill that does drive it, still declare it and let the capability's
`fallback: degrade` express the optional path (e.g. `vfx-volumetrics` → `blender-mcp`, degrading to
procedural).

## Examples

**Foundation** (`design-foundations/SKILL.md`):
```yaml
---
name: design-foundations
description: >
  Context-free visual + UX first principles — perception, hierarchy, contrast,
  color, type, composition. Load before any specialty design hub or spoke.
aliases:
  - design-foundations
metadata:
  synapse.triggers: "design, ui, ux, visual, layout, color, type, composition, critique"
  synapse.tier: "foundation"
  synapse.domain: "design"
  synapse.surfaces: "*"
  synapse.spec_version: "3.0"
---
```

**Hub** (`lead-ui-designer/SKILL.md`):
```yaml
---
name: lead-ui-designer
description: >
  Staff/Principal IC visual designer for digital interfaces. Hub for 7 spokes …
aliases:
  - lead-ui-designer
metadata:
  synapse.triggers: "ui design, visual design, color palette, type hierarchy, dark mode, elevation"
  synapse.tier: "hub"
  synapse.domain: "design"
  synapse.prerequisites: "design-foundations"
  synapse.related: "lead-ux-designer, ds-advisor, lead-graphic-designer"
  synapse.spec_version: "3.0"
---
```

**Spoke** (`uid-color-for-ui/SKILL.md`). The hub already requires design-foundations, so the
spoke doesn't restate it:
```yaml
---
name: uid-color-for-ui
description: >
  Color design decisions for digital UI — palettes, dark mode, semantic roles …
aliases:
  - uid-color-for-ui
metadata:
  synapse.triggers: "ui color palette, dark mode color, oklch, semantic color, colorblind-safe"
  synapse.tier: "spoke"
  synapse.domain: "design"
  synapse.hub: "lead-ui-designer"
  synapse.prerequisites: "lead-ui-designer"
  synapse.related: "ds-advisor, uid-surface-depth"
  synapse.governed_by: "a11y-visual"
  synapse.spec_version: "3.0"
---
```

The chain resolves transitively: `uid-color-for-ui` → `lead-ui-designer` → `design-foundations`.

## The `## Related` block (body convention)

Below the frontmatter, each skill ends with one canonical `## Related` block using **typed**
wikilinks (basenames, resolved via `aliases`). This is the human/Obsidian-facing mirror of the
frontmatter edges and the only cross-link format permitted:

```markdown
## Related
- foundation → [[found-color]]
- hub → [[lead-ui-designer]]
- applies-in ← [[gd-color-theory]] · [[infod-encoding-theory]]
- governed-by → [[a11y-visual]]
- peer ↔ [[uid-surface-depth]]
```

Relation vocabulary: `foundation` · `hub` · `spoke` · `applies-in` · `governed-by` · `peer` ·
`encodes-into`. **Reciprocity is mandatory** (A `foundation→` B ⟹ B `applies-in←` A) and is
checked by `.github/workflows/link-validator.yml`. Only `foundation →` carries load precedence;
the rest are navigational.

## Doctrine edges (`defers_to`)

When a skill wraps a plugin or overlaps another owner, declare who wins:

```yaml
metadata:
  synapse.defers_to: "framework-13, qa, design-foundations"
  synapse.spec_version: "3.0"
```

Resolution order for conflicts is fixed in [[AGENTS]] → "Doctrine precedence": frameworks >
workspace skills > plugins. `defers_to` makes the edge explicit for wrappers (e.g. `/motion`,
`arch-guild`, `process-plugins`, Figma Defers-to skills).

## Domain rigor

New hubs and material expansions must clear the acceptance checklist in
[[13-domain-rigor-stack]] (L1–L5). Prefer connective tissue (operating model, command hub,
measurement, linkage) over adding volume to already-deep spokes.

## Rules

- **Never rename a `SKILL.md` file or its directory** without re-pointing every loader path and
  wikilink — 200+ files hardcode `03-skills/<name>/SKILL.md`. Add `aliases` instead.
- **Every spoke has triggers of its own** (taken from the asks its description lists, never a bare everyday word), and **every hub with spokes declares an `area`**. A spoke without triggers is reached only if an agent reads its hub ([[decision-routing-every-domain]]).
- **One prefix, one domain.** A spoke's name prefix names its domain; two domains never share one. `ds-` always means design system and data science is `dsci-` — the template for any future collision ([[decision-skill-prefixes]]).
- After editing frontmatter, run `python3 09-tools/build-registry.py` (or let CI catch the drift).
- `prerequisites` is a DAG: no cycles. The generator hard-fails on a cycle or a dangling reference.
- Hubs must declare `prerequisites` (usually a `*-foundations`). Orphan hubs fail Domain Rigor L4.
