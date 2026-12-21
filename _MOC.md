---
tags: [moc]
title: Workspace Map of Content
---

# 🗺️ Workspace — Map of Content

The layered index of the whole workspace. Start here in Obsidian. Machine entry point for agents is
`llms.txt` → [[AGENTS]]; the routing map for *where things go* is [[workspace-ontology]].

## Layers (the skill graph)

Skills load **foundation → hub → spoke**, with cross-cutting lenses applied sideways. The lists below
are auto-generated from each skill's `synapse.tier` value in frontmatter `metadata` (single source of
truth = the frontmatter graph). Spokes are not listed here; [[_SKILLS]] lists every skill.

### Foundations — load first
> Context-free first principles per domain. A specialty skill always loads its foundation before itself.

```dataview
LIST rows.file.link
FROM "03-skills"
WHERE metadata["synapse.tier"] = "foundation"
GROUP BY metadata["synapse.domain"]
SORT key ASC
```

### Discipline hubs
```dataview
LIST rows.file.link
FROM "03-skills"
WHERE metadata["synapse.tier"] = "hub"
GROUP BY metadata["synapse.domain"]
SORT key ASC
```

### Cross-cutting lenses (accessibility, visual QA)
> Applied sideways/after at every layer — they `govern` output, they aren't ancestors.

```dataview
LIST rows.file.link
FROM "03-skills"
WHERE metadata["synapse.tier"] = "cross-cutting"
SORT file.name ASC
```

### Spokes missing a foundation path (migration backlog)
```dataview
LIST file.link
FROM "03-skills"
WHERE metadata["synapse.tier"] = "spoke" AND !metadata["synapse.hub"]
SORT file.name ASC
```

## Domain entry points
- **Design** → [[design-foundations]] → [[lead-ui-designer]] · [[lead-graphic-designer]] · [[lead-ux-designer]] · [[lead-type-designer]] · [[lead-motion-designer]] · [[lead-information-designer]] · [[lead-3d-designer]]
- **Engineering** → [[eng-foundations]] → [[lead-frontend-engineer]] · [[lead-backend-engineer]] · [[lead-devops-engineer]]
- **Product** → [[product-foundations]] → [[lead-product-manager]]
- **Data / science** → [[data-foundations]] · [[science-foundations]] → [[lead-data-scientist]]
- **Game** → [[game-foundations]] → [[lead-game-designer]] · [[lead-game-developer]] · [[lead-art-director]]
- **Imaging** → [[imaging-foundations]]
- **Vision** → [[vision-foundations]]
- **Content** → [[content-foundations]] → [[lead-content-designer]]
- **Research** → [[research-foundations]] → [[lead-research]]
- **Accessibility** → [[lead-accessibility-architect]] · **Security** → [[lead-security-architect]]
- **Visual QA** → [[lead-visual-qa]] · [[visual-qa-toolkit]]
- **Command hubs** (`/name` entry points) → [[ds]] · [[qa]] · [[eng]] · [[figma]] · [[motion]] · [[type]] · [[redesign]]
- **Job-context constitutions** → [[domain-constitutions]] · [[constitution-spec]] · [[dsds-constitution]]

## Other maps
- [[_HOME]] — daily front door · [[_SKILLS]] — full skill list (every `SKILL.md` via Dataview, static links to every hub and foundation, the ten workflow commands) · [[_FRAMEWORKS]] — operating frameworks
- [[_CONTEXT]] — role/project/session/memory · [[_PROJECTS]] — projects · [[_CHEATSHEET]] — quick reference
- [[00-bootstrap/BOOTSTRAP|BOOTSTRAP]] · [[00-bootstrap/OBSIDIAN-SETUP|OBSIDIAN-SETUP]] · [[00-bootstrap/SURFACES|SURFACES]]

## The system layer
- **Contract:** [[AGENTS]] (universal) · adapters [[CLAUDE]] · [[CURSOR]] · [[PERPLEXITY]]
- **Governance:** [[08-workspace-contribution-framework]] (how/when/where/what/why to edit) · [[workspace-ontology]] (routing map)
- **Generated graph:** `03-skills/skills.registry.json` ← `09-tools/build-registry.py` + `build-related.py`
- **Memory:** [[06-context/memory/MEMORY|MEMORY]] · **Archive:** [[_archive/ARCHIVE-LOG|ARCHIVE-LOG]]
