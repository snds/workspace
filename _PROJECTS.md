---
title: Projects
tags: [moc, projects]
---

# Projects

All projects under `07-projects/`. Active ones also registered in [[06-context/project-context]].

## Active

```dataview
TABLE WITHOUT ID
  file.link AS "Project",
  status AS "Status",
  join(triggers) AS "Triggers",
  file.mtime AS "Last touched"
FROM "07-projects"
WHERE type = "project"
  AND (status = "building" OR status = "active")
SORT file.mtime DESC
```

## Planning

```dataview
TABLE WITHOUT ID
  file.link AS "Project",
  join(triggers) AS "Triggers",
  file.mtime AS "Last touched"
FROM "07-projects"
WHERE type = "project"
  AND status = "planning"
SORT file.mtime DESC
```

## Paused / Archived

```dataview
TABLE WITHOUT ID
  file.link AS "Project",
  status AS "Status",
  file.mtime AS "Last touched"
FROM "07-projects"
WHERE type = "project"
  AND (status = "paused" OR status = "archived")
SORT file.mtime DESC
```

## All project folders (fallback — includes unregistered)

```dataview
LIST
FROM "07-projects"
WHERE file.folder = file.link.folder AND file.name = "README"
SORT file.folder ASC
```

## Create a new project

Ask the agent to scaffold a project (Claude Code slash: `/new-project`). Same steps on Cursor
or any other surface: folder, SESSION-STATE, register in `06-context/project-context.md`. This
MOC picks it up on next refresh.

## Graph index (static — Dataview does not create graph edges)

Path-qualified so colliding stems (`SESSION-STATE`, `README`) resolve. Wikilinks are **git-tracked
files only** — gitignored Live handoffs stay machine-local (load-miss rec 8).

- [[07-projects/00-obsidian/SESSION-STATE|00-obsidian]] · [[07-projects/00-obsidian/README|00-obsidian README]]
- [[07-projects/01-mediaservices/canvases/README|01-mediaservices]] (SESSION-STATE is machine-local)
- `07-projects/02-centricPLM/` — machine-local SESSION-STATE / README
- [[07-projects/03-omni/README|03-omni]]
- `07-projects/04-claude-figma-plugin/` · `07-projects/05-C8-PLM/` · `07-projects/27-unraidTheme/` — machine-local (`27-unraidTheme` was `04-unraidTheme` until 2026-10-14, renumbered so no two projects share a number)
- `07-projects/06-context-aware-DS/` · `07-projects/07-algo-DS-tool/` · `07-projects/08-customDesk/` — machine-local
- `07-projects/09-figma-repo-sync-plugin/` · `07-projects/10-centric-UX-research/` · `07-projects/11-lexical-react-native/` — machine-local
- [[07-projects/12-MCS/SESSION-STATE|12-MCS]]
- `07-projects/13-legion/` · `07-projects/14-variable-icon-font-generator/` · `07-projects/15-DavinciRemake/` · `07-projects/16-CDS Figma-Code Audit/` · `07-projects/17-data table/` — machine-local
- [[07-projects/18-bootstrap-generator/SESSION-STATE|18-bootstrap-generator]] · [[07-projects/18-bootstrap-generator/README|18-bootstrap-generator README]]
- [[07-projects/19-workspace-brain/SESSION-STATE|19-workspace-brain]] · [[07-projects/19-workspace-brain/README|19-workspace-brain README]]
- [[07-projects/20-lcars-generative-interface/SESSION-STATE|20-lcars-generative-interface]] · [[07-projects/20-lcars-generative-interface/README|20-lcars README]]
- [[07-projects/21-shadegraph/SESSION-STATE|21-shadegraph]] · [[07-projects/21-shadegraph/README|21-shadegraph README]]
- [[07-projects/22-ai-design-systems-course/SESSION-STATE|22-ai-design-systems-course]] · [[07-projects/22-ai-design-systems-course/README|22-course README]]
- [[07-projects/23-subatomic-design-tokens-course/SESSION-STATE|23-subatomic-design-tokens-course]] · [[07-projects/23-subatomic-design-tokens-course/README|23-course README]]
- [[07-projects/24-vale/SESSION-STATE|24-vale]] · [[07-projects/24-vale/README|24-vale README]]
- [[07-projects/25-fontface/SESSION-STATE|25-fontface]] · [[07-projects/25-fontface/README|25-fontface README]]
- [[07-projects/26-synapse/SESSION-STATE|26-synapse]] · [[07-projects/26-synapse/README|26-synapse README]]
- [[07-projects/28-lockdown/SESSION-STATE|28-lockdown]] · [[07-projects/28-lockdown/README|28-lockdown README]]
- [[07-projects/29-unicron/SESSION-STATE|29-unicron]] · [[07-projects/29-unicron/README|29-unicron README]]

## Notes

- Legacy projects (those without `type: project` frontmatter in their README) won't appear in the Dataview tables. Run `/new-project` or manually add the frontmatter to register them.
- Status values: `planning`, `building`, `active`, `paused`, `archived`, lowercase. Stick to these for the queries to work; `python3 09-tools/validate-vocab.py` (check `vocab.closed`) warns on any other.
- Obsidian graph edges come from `[[wikilinks]]` (and markdown links to `.md` files), not from Dataview. Use the Graph index above when a project looks like an island.
