---
title: Workspace
tags: [moc, home]
---
# Workspace — Home

The front door. From here you can reach everything. Any agent enters via [[AGENTS]].
Each tool has a thin adapter over that one contract — full matrix in [[00-bootstrap/SURFACES|SURFACES]]:
Claude Code reads [[CLAUDE]] at session start; Cursor reads [[CURSOR]] + `.cursor/rules/`;
Perplexity and generic MCP clients use [[PERPLEXITY]]; Codex reads `AGENTS.md` (workflow wrappers in
`.agents/skills/`); Gemini / Copilot / Warp / Aider / Windsurf have thin native-filename pointers;
web chats paste `00-bootstrap/adapters/web-session.md`. You read this.

## Operating layer

- [[_MOC|Map of Content]] — the layered index: skill tiers, domain entry points, the system layer
- [[_FRAMEWORKS|Frameworks]] — the eighteen that govern every project
- [[_CONTEXT|Context]] — who, what, where, when (role, preferences, sessions, artifacts)
- [[_SKILLS|Skills]] — 300+ skill library (exact count: `skills.registry.json` → `counts.total`), hub and spokes, plus the ten workflow slash commands
- [[_PROJECTS|Projects]] — active work across all domains
- [[_CHEATSHEET|Cheatsheet]] — slash commands, trigger phrases, Obsidian shortcuts

## Daily flow

1. **Start the day** — open the most recent daily note in `05-artifacts/active/daily/`, or ask the agent to draft one (Claude Code: `/today`)
2. **Work** — edit notes, create artifacts; any agent reads context from this checkout
3. **End the day** — close out the session (Claude Code: `/session-end`; Cursor: ask to session-end). Writes the session block, commits, pushes.

If you worked on multiple machines today, run `/reconcile` to merge the session blocks into one day entry.

## 📋 Open tasks

Items tagged `#task` across the vault, soonest due first. Add one anywhere with `- [ ] something #task`.

Open work lives in each project's `SESSION-STATE.md` Live handoff and on the Linear board. Warpcore's Home and Board show it as a live list; in Obsidian, the Tasks plugin still finds `- [ ] … #task` items.

## Navigation shortcuts

- **Command palette:** `⌘P` / `Ctrl+P`
- **Open quickly:** `⌘O` / `Ctrl+O`
- **Search everywhere:** `⌘⇧F` / `Ctrl+Shift+F` (Omnisearch)
- **Graph view:** `⌘G` / `Ctrl+G`

## Recent changes

Run `git log --since=14.days --stat` for the full list, or open Warpcore's Home. (A list by file date would differ on every device, so this page doesn't keep one.)

## Pending — from project-context.md

See [[06-context/project-context]] for the authoritative list. Its top block is the current list.

## Anatomy of this vault

- **`.claude/`** — Claude Code config, hooks, slash-command skills. Don't edit in Obsidian; it's ignored.
- **`.obsidian/`** — Vault config. Also ignored.
- **`00-bootstrap/`** — Getting-started + setup. Contract lives in `AGENTS.md`.
- **`01-frameworks/`** — The eighteen operating frameworks (08 governs editing the workspace itself; 10 is the native-resolution perception-integrity precondition; 11 is the anticipatory failure/pre-mortem lens; 12 realtime photoreal; 13 domain rigor; 14–16 engineering / analysis / security ops; **17 living-spec agent coordination**; **18 Frost/Southleft DS×AI**).
- **`02-shared-references/`** — Standards: ontology + routing map, frontmatter spec, reasoning/artifact standards.
- **`03-skills/`** — Skill library (hub/spoke). Graph in `skills.registry.json` (generated from frontmatter).
- **`04-preferences/`** — User preferences file (how Sean wants to collaborate).
- **`05-artifacts/`** — Deliverables. `active/` is WIP; `archive/` is done.
- **`06-context/`** — Role, project context, session log, artifact registry, and `memory/` (durable non-project memory).
- **`07-projects/`** — Active projects, numbered.
- **`08-knowledge/`** — Learned domain insight.
- **`09-tools/`** — Portable scripts, generators, validators.
- **`_archive/`** — Retired files + `ARCHIVE-LOG.md` provenance.
