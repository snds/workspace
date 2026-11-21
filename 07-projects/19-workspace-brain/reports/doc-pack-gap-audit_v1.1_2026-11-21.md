---
title: Doc pack gap audit — personal projects
type: report
status: current
created: 2026-11-21
author: Claude Opus 5.5 / Claude Code (web) / cloud session
relations:
  builds-on: [doc-pack-standard]
---

# Doc pack gap audit v1.1 — personal projects (Synapse and Warpcore excluded)

**What changed from v1.0.** [v1.0](doc-pack-gap-audit_v1.0_2026-11-21.md) covered six repos. This
version adds legion, lcars, omni, picard, app-updates and dsa, drops Synapse and Warpcore (Sean's
scope, 2026-11-21), and gives one entry per project with a first move. Employer projects are not in
this file: the workspace is public, and they are reviewed from the employer side.

**How.** `project-docs-check.py audit --map doc-pack-audit-map.json` over shallow clones taken today:
app-updates `a45ed84`, dsa `874a586`, fontface `63ea6f6`, lcars `e76a999`, legion `de6be85`, lockdown
`d3d2215`, omni `22c3527`, picard `c44a848`, unicron `204eaa3`, vale `cd5fda9`; vault at `a0066c5`.
The checker reads structure, not truth. Kinds, flags and role mappings are my judgment in the map;
correct them there.

**Everywhere:** no repo has `PROJECT.md`, so every repo stops at G0 ([GAP-01](doc-pack-gap-audit_v1.0_2026-11-21.md#gap-01)).
Fix each with `python3 09-tools/intent-run.py init --frame --repo <path>`.

## Code repos

<a name="p-lockdown"></a>**Lockdown** (app; accounts, data-store, deployed, desktop). Ships signed
releases. Exit criteria live in the roadmap's milestone table, so nothing can be ticked. No testing
doc. 36 readiness items apply, 12 of them blockers; `24-release.md` already proves the signing and
supply-chain half. **First move:** generate the readiness list and mark what `24-release.md` proves.

<a name="p-vale"></a>**Vale** (app; accounts, email, data-store, desktop, mobile). 49 phases merged,
but the phase plan lives in the vault baton, not the repo. No flow doc or testing doc in the repo.
27 readiness items apply (10 blockers), including email auth (SPF, DKIM, DMARC). **First move:**
bring the phase list into the repo as the plan, with exit tests per open phase.

<a name="p-unicron"></a>**Unicron** (library; publishes packages). Strong design docs; no plan,
testing or readiness doc despite a release workflow. 9 items apply (3 blockers). **First move:**
a readiness list tied to `release.yml`, then a testing doc naming what each suite guards.

<a name="p-dsa"></a>**DSA** (library; publishes). `docs/checklist.md` fills the plan role but has
no phases or checkboxes. Large test suite, no testing doc. 9 items apply (3 blockers). **First
move:** turn the checklist into phases with checkable exits.

<a name="p-app-updates"></a>**app-updates** (library; signs and verifies updates for every desktop
app). A README and about 130 Rust unit tests, but no requirements, plan, testing or readiness doc.
It is the security boundary for Lockdown, Vale and Fontface updates, so its 5 blocker items
(signed updates, secrets, rollback, signing, key rotation) matter beyond this repo. **First move:**
a short TRD naming the trust model (keys, signature check, rollback), plus the readiness list.

<a name="p-fontface"></a>**Fontface** (app; desktop). Intent and a four-phase list sit in the vault
README; the repo has `ARCHITECTURE.md` and one feature test doc. Phases have no exit tests. No flow
doc. **First move:** move the intent to `PROJECT.md`, and the phases into the repo with exits for
phase 2 (organizing).

<a name="p-legion"></a>**Legion** (game; deploys to Pages). `RENDER.md` and `BUDGET.md` are good
technical requirements; `NORTHSTAR.md` exists. The plan docs are research and single-feature plans,
not phases. No player-flow doc, no testing doc despite tests. **First move:** one plan with phases
that the research docs feed.

<a name="p-lcars"></a>**LCARS** (app; ai). The plan is in task format with 40 checkboxes (checkable,
good), but has no phases. Last commit 2026-08-10 while the vault says "building": status drift.
The spec lives only in the vault. **First move:** confirm the status, then either park it or add a
TRD pointer and phase the task list.

<a name="p-omni"></a>**Omni** (app). The repo is a Tauri scaffold with no docs or tests, last commit
2026-09-04; the vault says "active". **First move:** decide park or plan. Planning it starts at G0.

<a name="p-picard"></a>**Picard** (browser; nothing built). Good product brief, feature list and
engineering plan. Roadmap milestones (Phase 0, Alpha, Beta, 1.0) have no tasks or checkable exits
in the plan grammar. No flow doc. Only G0–G2 matter until code starts. **First move:** exits for
Phase 0 and a flow doc for first-run and tab basics.

## Vault-only projects

<a name="p-18"></a>**18 Bootstrap generator** — passes G1 (`SPEC.md`). Needs a phased plan.
`VALIDATION.md` fills testing but names no critical journey or release blockers.

<a name="p-21"></a>**21 ShadeGraph** — no intent block. `DESIGN-PLAN.md` fills the TRD role. No plan,
flow or testing doc.

<a name="p-00-19"></a>**00 Obsidian, 19 Workspace brain** — infrastructure. Intent passes. The real
testing is `workspace-harness.py`; map it as the testing role rather than writing a doc. The
brain's `docs/INTENT.md` has no phases.

<a name="p-courses"></a>**22 and 23 courses** — pass G1. Their curricula need phase headings to count
as plans. Nothing else is required.

<a name="p-research"></a>**30 Media player, 33 Session monitor, 01 Mediaservices** — research kind:
intent and a plan only. None has either; `01-mediaservices` has no README at all.

## Not covered

Synapse and Warpcore (excluded), 04 Claude Figma plugin (paused), and every employer project.
