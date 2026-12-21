---
name: project-doc-pack
description: >
  Plan and gate any project with the five-document pack: TRD (how it works),
  APP_FLOW (how a person moves through it), IMPLEMENTATION_PLAN (build order in
  phases with Verify items), TESTING (how we prove it), and PRODUCTION_READINESS
  (the ship list). Use when starting or structuring a project, "new project",
  "plan this project", "TRD", "app flow", "implementation plan", "testing plan",
  "production ready", "ready to ship", "what's missing before launch", "which
  phase are we in", or when an agent is about to build a whole app in one pass.
  Runs 09-tools/project-docs-check.py for gates G0–G4. Starts after PROJECT.md
  intent; does not replace intent-coordination task specs.
aliases:
  - project-doc-pack
  - doc-pack
  - production-readiness
metadata:
  synapse.triggers: "doc pack, project docs, trd, app flow, implementation plan, testing plan, production ready, production readiness, ready to ship, release gate, which phase, plan this project, adopt the doc pack, ratchet the plan, plan the new work"
  synapse.tier: "cross-cutting"
  synapse.domain: "workspace"
  synapse.related: "plan-ahead, mission-fit, close-out"
  synapse.surfaces: "*"
  synapse.spec_version: "3.0"
---

# Project doc pack

Five documents and five gates for every project. Standard and grammar:
[[doc-pack-standard]]. Catalog:
`02-shared-references/production-readiness.json`. Templates: `00-bootstrap/templates/project-docs/`.

## Purpose

An agent given "build my app" will choose the architecture, skip the failure states, and call it
secure. The pack removes those choices from the agent. The gates make skipping ahead visible.

## When to use

- A project is starting, or an existing one has no plan an agent can follow.
- Someone asks what phase a project is in, or what is left before shipping.
- An agent is about to change code across more than one phase of work.
- Before any release: G4 is the ship check.

Not for: a one-file script, a single Figma task, or a multi-agent task graph (that is
[[intent-coordination]]'s spec, which can point at a plan phase).

## Procedure

1. **Resolve the context profile first** ([[00-context-profiles]]). Employer repo → stdout only, and any
   pack lands by branch → PR from an employer-approved surface. `init` refuses employer remotes.
2. **Find the gate.** `python3 09-tools/project-docs-check.py gate <dir>` (add `--infer` when there is
   no `DOC-PACK.md` yet). The lowest failing gate is the only work in scope.
3. **In-flight project (already building)?** Do not `init`. Run
   `project-docs-check.py adopt <dir> --kind <kind> --flags <a,b>` (add `--from-map … --map-key …`
   when the audit map already has a mapping, and `--phase-pattern` when phases aren't
   "## Phase N"). From then on use `gate --ratchet`: old gaps are DEBT, new gaps fail. New work is a
   new phase that meets the full standard from day one. Commit `DOC-PACK.md` and the baseline.
   **New project?** Pick kind and flags with Sean, then
   `project-docs-check.py init <dir> --kind <kind> --flags <a,b>`. Init never overwrites. If the repo
   already has architecture, roadmap, or test docs, map them in `DOC-PACK.md` `roles:` instead of
   creating new files.
4. **G1 Define.** Read the TRD and flow, then **list contradictions, missing requirements, and
   ambiguous decisions before rewriting anything.** Unknown stack choices go to `## Open questions` with
   `decide by:`. Never pick them silently.
5. **G2 Plan.** Small phases, each with Tasks, Deliverable, and Verify items in the
   `-- measure:` grammar (or an `## Exit tests` table). Give every exit test and item a permanent id.
   Write the phase's threat-review lines before its code. Record decisions with what was rejected;
   put questions for Sean in asks with a decide-by date. Out-of-scope ideas go to `## Out of scope`.
6. **G3 Build.** One phase at a time. Before editing, print the files you expect to touch
   ([[plan-ahead]]). After building, run that phase's Verify items and the matching TESTING checks.
   Mark `Status: done YYYY-MM-DD` only when every Verify item ran and passed.
7. **G4 Release.** Walk `PRODUCTION_READINESS.md`. Each line ends `[x] -- evidence:`,
   `[~] -- n/a: reason`, or `deferred: … -- revisit:`. Blockers cannot be deferred.
8. **Close out** with [[close-out]]: report what was verified and what was not. A checker PASS covers
   structure, not truth. Evidence still has to be real.

## Measurement

- Detector: `python3 09-tools/project-docs-check.py gate <dir> --require <G>` (exit 1 when not met).
- Cross-project view: `project-docs-check.py audit <dirs…>` prints a gap table.
- In-flight: `project-docs-check.py gate <dir> --ratchet` (exit 1 only on new gaps);
  `--update-baseline` after paying debt.
- Regression: `python3 09-tools/test-validators.py TestProjectDocsCheck`.

## Failure modes

- Treating a template as done: unreplaced `[HUMAN: …]` markers fail G1.
- Duplicating a mature repo's docs into new files: map roles instead.
- Ticking readiness from memory: `[x]` without `-- evidence:` fails G4.
- Flags left off: the checker warns when the docs mention login, a model API, or a database.
- Editing a plan without updating the TRD it contradicts: AGENTS write gate 4 (no zombies).

## Related
- peer ↔ [[plan-ahead]]
- peer ↔ [[mission-fit]]
- peer ↔ [[close-out]]
