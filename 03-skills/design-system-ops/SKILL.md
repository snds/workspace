---
name: design-system-ops
description: >-
  Design system operations command spoke of the `ds` hub — token audits, drift detection, governance,
  deprecation, design-system health, stakeholder briefs. Use when running a design system
  (not merely consuming one): "audit tokens", "drift check", "DS governance",
  "deprecation plan", "design-system health", "theme audit", "docs coverage". Wraps the
  vendored skills/commands in this directory. Not for component specs
  (ds-component-spec), token naming (token-architecture) or DS strategy (ds-advisor).
aliases:
  - design-system-ops
metadata:
  synapse.triggers: "design system ops, token audit, audit my tokens, drift detection, ds governance, ds health, design system health, deprecation plan, theme audit, docs coverage, plan the deprecation, deprecate this component, deprecation of this component"
  synapse.tier: "spoke"
  synapse.domain: "design"
  synapse.hub: "ds"
  synapse.prerequisites: "ds"
  synapse.related: "ds-advisor, design-engineer, ux-component-library, figma, qa"
  synapse.defers_to: "framework-09, framework-13, ds"
  synapse.rigor_role: "command-hub"
  synapse.surfaces: "*"
  synapse.spec_version: "3.0"
---

# Design System Ops — Operations Spoke

A command spoke of [[ds]] (a hub of its own until 2026-10-22). **Wrapper (L2)** over the vendored pack in this directory (`skills/`, `commands/`,
`knowledge-notes/`). Owns triggers and doctrine. Nested skills hold procedure depth.
Pack landing page: [[03-skills/design-system-ops/README|design-system-ops README]].

## Owns vs defers

| This spoke | Defer to |
|---|---|
| Token/drift/governance/ops workflows | — |
| DS strategy / which system to build | [[ds-advisor]] |
| Component spec | [[ds-component-spec]] |
| Token tiers and naming | [[token-architecture]] |
| Code-side component questions | [[design-engineer]] (lens) |
| Component schema / DESIGN.md | framework #09 |
| Pixel QA of UI | `/qa` + [[visual-qa-toolkit]] |
| AI×DS mortar / steel curtain / org arc | [[18-design-systems-ai-operating-model]] + [[ai-design-systems]] |

**Govern from day one of a still-living AI pilot** (Frost Ch6): dual-file issues on
the product repo *and* the DS repo; cron or hook-fired inspection; new tools must
earn a place; steel curtain makes the system default, not goodwill. People/process
is a stool leg — take care of humans; curated signal, not every-model pings.

## Operation grammar

```
/ds-ops <verb> [target]
```

| Verb / command | Nested entry |
|---|---|
| `token-audit` | `commands/token-audit.md` → `skills/token-audit` |
| `theme-audit` | `commands/theme-audit.md` → `skills/theme-audit` |
| `docs-coverage` | `commands/docs-coverage.md` → `skills/docs-coverage` |
| `drift-check` | `commands/drift-check.md` |
| `system-health` | `commands/system-health.md` |
| `governance-review` | `commands/governance-review.md` |
| `component-audit` | `commands/component-audit.md` |
| `full-diagnostic` | `commands/full-diagnostic.md` (five-skill core; add theme/docs when those surfaces exist) |

Prefer the command file's instructions; do not paste entire nested skills into context unless needed.

## Knowledge note

- Token audits ("audit my tokens", theme audit): run `python3 09-tools/token-audit.py` (tiers, aliases, tier-3 budget, naming, theme API parity, Figma↔code parity, component CSS, output drift). Architecture decisions it surfaces → [[token-architecture]].

Vendored `knowledge-notes/` are pack-local. Durable workspace insight belongs in
`08-knowledge/design/` (see [[ds-ops-governance-notes]] when present). Do not treat
vendored notes as overriding #09.

## Defers-to

- [[09-component-and-pattern-framework]] · [[13-domain-rigor-stack]] · [[ds-advisor]] · [[design-engineer]]

## Related
- hub → [[ds]]
- peer ↔ [[ds-advisor]] · [[design-engineer]] · [[qa]] · [[figma]] · [[ai-design-systems]]
