# Implementation plan

## Project rule

Build one phase at a time. Do not start the next phase until this phase's Verify items pass.
Before coding a phase, list assumptions and the files you expect to touch.
A phase may run alongside another only if it says so ("Depends on:" names what it needs).

## Done means (every phase)

- Its Verify items pass, with evidence linked.
- The threat review covers what it changed.
- The docs match the build.

<!-- Every Verify item and work item has a permanent id (V1.2, 1.3) so a status page can link to
it. Larger plans may keep exit tests in one table instead of per-phase checkboxes:

## Exit tests

| # | Test | Phase |
|---|---|---|
| X1 | <test> · passed YYYY-MM-DD (<evidence link>) | 1 |

and work items in a table per phase: | # | Item | Depends on | Days |. The checker reads both,
derives each phase's status from its exit tests, and its dependencies from the Depends on column.
Phase headings in another shape (e.g. "### L0 · Model") need `phase_pattern` in DOC-PACK.md. -->

## Phase 0 — Setup
Status: planned

Tasks:
- 0.1 Stage start: this plan, the threat review, the tracker
- [HUMAN: repo, tooling, env template, CI skeleton]

Deliverable: [HUMAN: what works at the end, e.g. "fresh clone runs with the documented commands"]

Verify:
- [ ] V0.1 Fresh clone starts with the README commands -- measure: human: Sean on a clean checkout

## Phase 1 — [HUMAN: name]
Status: planned
Depends on: Phase 0

Tasks:
- [HUMAN]

Deliverable: [HUMAN]

Verify:
- [ ] V1.1 [HUMAN: check] -- measure: [HUMAN: command, or human: who]

## Out of scope

<!-- Ideas that show up mid-build land here, not in the current phase. -->
- [HUMAN: what V1 will not do]
