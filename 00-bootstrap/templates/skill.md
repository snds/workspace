---
name: <% tp.file.title.toLowerCase().replace(/ /g, "-") %>
description: >
  One or two sentences. What this skill is and the triggers it should fire on —
  this prose is how an agent decides to load the skill. Keep the trigger language rich.
aliases:
  - <% tp.file.title.toLowerCase().replace(/ /g, "-") %>
metadata:
  synapse.triggers: "keyword, another phrase, task shape"
  synapse.tier: "spoke"
  synapse.domain: "design"
  synapse.hub: "<parent-hub>"
  synapse.prerequisites: "<parent-hub>"
  synapse.rigor_role: "load-chain"
  synapse.surfaces: "*"
  synapse.spec_version: "3.0"
---

# <% tp.file.title %>

> **Frontmatter (contract 3.0):** graph keys live in `metadata` as `synapse.<key>`, each one
> string; a list is comma-separated. `synapse.tier` is foundation, hub, spoke or cross-cutting.
> `synapse.hub` and `synapse.prerequisites` are for spokes (0–2 hard edges). Add
> `synapse.related`, `synapse.governed_by` or `synapse.defers_to` when they apply; delete lines
> you don't use. No `[a, b]` lists. Spec: [[skill-frontmatter]].

> **Domain Rigor:** before shipping this skill, clear [[13-domain-rigor-stack]] acceptance
> checklist (L1–L5). Prefer connective tissue over volume. Hubs need `prerequisites`.
> Wrappers declare `defers_to` so plugins cannot override workspace doctrine.

## Purpose
What problem this solves. Why it exists separate from other skills. For a spoke, state the one
line: "Foundations: [[<foundation>]]. This spoke covers <medium>-specific application only."
Name which rigor layer this primarily realizes (L2 command, L3 measurement, L4 spoke, …).

## When to use
Specific triggers, keywords, or task shapes that warrant loading this skill.

## When NOT to use
Things this skill is near but shouldn't cover. Defer to [[other-skill]] for those.

## Behavior
Step-by-step what the skill does when loaded. For hubs: include **Execution protocol**,
**done-gates**, and **absolute bans** (L2). For measurement skills: name audit vs critique (L3).

## Outputs
What the agent produces when executing this skill. Name evidence artifacts (reports, contracts).

## Defers-to
<!-- Required for plugin wrappers / overlapping owners. Else delete this section. -->
- Workspace doctrine wins: [[13-domain-rigor-stack]] · [[framework or hub]]
- Plugin/base depth (if any): `<plugin skill path or name>` — technique only

## Related
<!-- Typed wikilinks (basenames, resolved via aliases). Reciprocity is mandatory + CI-checked.
     Vocab: foundation · hub · spoke · applies-in · governed-by · peer · encodes-into.
     Only `foundation →` carries load precedence; the rest are navigational. -->
- foundation → [[<foundation>]]
- hub → [[<parent-hub>]]
- peer ↔ [[<sibling-skill>]]
