---
title: Unicron 2026-11 direction — implementation record
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 24-vale, 26-synapse, 28-lockdown, 32-warpcore]
---

# Unicron 2026-11 direction — implementation record

_By Claude · Claude Code (cloud), 2026-11-13. Source decisions: [design-direction-2026-11.md](../design-direction-2026-11.md)._

This folder holds what was read out of Figma and the four design docs so the code work in
Unicron, Vale, Warpcore, Lockdown and Synapse builds from one written source.

| File | Holds |
|---|---|
| `figma-tokens.json` / `figma-tokens.md` | every Figma variable and its value in each of the 8 theme modes; type roles |
| `figma-components.md` | each Figma component: anatomy, variants, sizes, bound tokens |
| `rules.md` | the rules from the four design docs (style, UX patterns, test plan, brand) |
| `unicron-repo-map.md` | how the Unicron code is built today |
| `app-<name>.md` | per app: Figma screens and flows, the code today, and the build plan |
| `unicron-contract.md` | the Unicron 1.0 build contract: names, theme model, icons, components, ownership |
| `apps-contract.md` | the rules every app build agent follows |
| `cross-app-decisions.md` | one answer for the same job in all four apps |
| `unicron-questions-for-sean.md` | every open question and flagged exception from the Unicron 1.0 build, in one numbered list |
| `app-<name>-undrawn.md` | per app: the redesign of every area Figma does not draw |
| `critique/` | the critics' findings, as JSON |
| `STATUS.md` | live status |
