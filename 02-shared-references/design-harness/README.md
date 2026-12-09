---
title: Design harness — one policy for the ux, ds, and ops harnesses
status: canonical
date: 2026-12-09
tags: [design-harness, design-ops, design-systems, ux, ui, gates, evaluator]
links:
  - "[[component-contract-schema]]"
  - "[[06-research-and-design-artifacts]]"
  - "[[05-validation-harness]]"
---

# Design harness

The workspace owns the design harnesses; projects only connect to them, the same pattern as the
review harness. Three harnesses share one gate spine and one set of artifact contracts:

- **ux**: UX, UI, content, IA, and research. Checks VD, UI, UX, CD, IA, UR.
- **ds**: design systems. Checks DS-0 to DS-R.
- **ops**: design ops. Owns the gate spine, ledger, sign-offs, triage, and learning.

Spec (architecture, trigger map, evaluator): https://claude.ai/artifact/WoifbL27Apu9t1xHvGwjLE

## Files

| File | What it is |
|---|---|
| `design-harness.json` | The policy: gates C0, P0 to P2, G0 to G8; every check ID bound to one gate; artifact contracts; triggers; routines; enforcement mode |
| `templates/` | Starting files for a project's `design/` folder and the context digest |
| `critic-rubric.md` | What the G6 critic scores, and how |

The tool is `09-tools/design-harness.py`. Run `check` after editing the policy.

## Phase 1 (this release)

Read-only evaluation, warn-only until the date in `enforcement.until`. The evaluator runs the
structured checks marked `"runner": "evaluator"` and reports every other check as `not-run`
with the phase that will run it. Rendering, linting, and walkthroughs arrive in phase 2.

**Existing work is adopted, not redone.** The policy's `equivalents` list what a built project
usually has in its own form: research docs, a theme or token package, a design system package,
an app-flow doc, route files. When the harness file is missing but one of those exists, the
check warns and the plan calls `ux.adopt` or `ds.adopt` with the files found. `existing_runners`
lists the package scripts that already do a gate's job (lint, screenshots, accessibility), so
phase 2 wires those instead of adding a second runner. First tested on Warpcore (2026-12-09).

**Projects that consume a design system.** In `.design-harness.json`, a `tokens` entry of the form
`pkg:<package>:<glob>` reads token files inside a package, from `node_modules` or a vendored
`npm pack` tarball; `tokens_exclude` drops files such as a Figma parity snapshot. `upstream_ds`
names the component packages whose contracts live in the design system's own repo, so DS-0.5 is
a reasoned skip there. A built route in `routes` with no screen brief (`nav:` in the brief) fails
UX-01, and the plan asks for an inferred brief, top-level places first.

**Briefs people can read.** A brief's frontmatter is for the checks, and GitHub shows it as a
table of codes. `render PROJECT --write` writes a `README.md` beside each brief, with jobs,
roles, places and research quoted in words, and an overview of all screens at
`design/screens/README.md`. Both are generated; edit `brief.md` and render again. Added after
Sean found the Warpcore briefs hard to read (2026-12-09).

## Rules every harness follows

Listed in the policy's `rules`. The short version: makers never approve their own work, critics
never see the maker's reasoning, and a check no tool can run stays `human-only` until a person
signs it off.
