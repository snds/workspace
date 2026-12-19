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
| `design-harness.json` | The policy: gates C0, PI, P0 to P2, G0 to G8; every check ID bound to one gate; artifact contracts; triggers; routines; enforcement mode |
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

## Phase 2, step 1: the project's own checks

Many projects already run scripts that do a phase-2 check: a token lint, a word lint, a contrast
check, axe in the browser tests. `.design-harness.json` maps each script to the check IDs it covers
under `runs`, with `covers` saying what it tests and `partial: true` when that is less than the
whole check. `run PROJECT` executes them with the project's package manager and keeps the last
result per script in `<results>/runs.json`. `evaluate` reports each mapped check from it: pass,
fail, or warn when partial or when the commit has moved since the run. A whole-app result counts
toward every screen's gate. Unmapped phase-2 checks stay `not-run`. The map is a person's claim,
reviewed in the project's PR; the tool refuses unknown IDs and the evaluator's own checks.

**Task walkthroughs (UX-03, UX-04).** A walkthrough is a browser test that does one brief task as a
person would and counts the steps against the brief's `step_target`. It can live with the
project's other browser tests: the task names it (`walkthrough: <path>`), which counts toward the
spec. Its script maps with `"subject": "SCR-x"` (or a list, for a script that walks several screens) so the result lands on each, and
`"skip_exit": <code>` so a run skipped on one platform reports skip, never pass. First built for
Warpcore's Home (2026-12-09), whose step counter reads the target from the brief itself.

## Validity, step 1: intent and claims

Existence checks ask "is it there?" Validity checks ask "does it hold up, and does it serve what
the project is for?" Sean asked for them after Warpcore's research and IA passed on files alone
(2026-12-10). Proposal: https://claude.ai/artifact/EXBDy4bNT2AKFgZLKizLNo. Every validity check is
marked `pilot`: it warns where it would fail, until Sean decides which ones block.

**Intent (gate PI).** `design/intent.yaml` opens with the **concept**: what the project is (`is`,
`kind`) and what it isn't (`is_not`, each with an ID). Everything else follows from it: outcomes
with a measure and a date, principles, non-goals, limits, and the audience in order. A non-goal is a
feature the project won't build; an `is_not` is an identity it won't take on. An agent may draft
the intent (`origin: inferred`). Only a person confirms it, with `design-harness.py confirm
<project>`, which records the concept's fingerprint. If the concept later changes, INT-01 warns
until a person re-reads the rest and confirms again (Sean, 2026-12-10). `render` writes
`design/intent.md` in words, concept first, with the jobs that serve each outcome.

| Check | Gate | Warns when |
|---|---|---|
| INT-01 Intent confirmed | PI | No intent, a part or the concept is empty, no person has confirmed it, or the concept changed since they did |
| INT-02 Traceability | PI | A job (`serves:` in jobs.yaml) serves nothing in the intent, a non-goal, or something the project isn't; a screen or flow names an unknown job; an outcome nothing serves |
| UR-13 Source diversity | P0 | No insight is stronger than the owner's word, or a group the owner is not part of is described only by the owner |
| UR-14 Overdue tests | P0 | An open assumption is past its `test_by` date |
| UR-15 Test plan ready | P0 | An open assumption lacks a method, `sample`, `pass_rule`, date or owner |
| UR-16 Confirmations are backed | P0 | An assumption is confirmed with no `confirmed_by: SIG-…`, or refuted with no `test_result` |
| UR-17 Weight at risk | G0 | Every citation of a brief decision is an untested guess, or evidence too weak for the screen's role |

**Competition (P0, UR-18 to UR-20).** `design/competition.yaml` names the tools that do the same
jobs, free and paid, with price, status (active, sunsetting, dead) and the date checked. It points at
a feature map (surfaces × features, each cell full, partial, flag, absent or unknown) and lists each
job's features. The harness scores every job 0 to 3 for the project, the best free tool and the
best paid tool, and flags jobs a free tool already does as well. Each job with a gap gets an effort
size (S, M, L, XL). Differentiators name features that only this project has, and UR-20 warns when
a free tool matches one. The verdict (continue, narrow, adopt, stop) is drafted by an agent and
decided only by a person (`decided_by: SIG-…`), with a review date (Sean, 2026-12-10). `render`
writes `design/competition.md`. The search must go past the popular tools: `discovery` lists the
sources (at least two kinds, one a directory or awesome list), every candidate screened in or out with
a reason (20 or more), and at least 3 rivals marked `reach: niche`. A tool the feature map lacks
carries its own `cells`, read from its README or docs (Sean, 2026-12-10).

| Check | Gate | Warns when |
|---|---|---|
| UR-18 Competition mapped | P0 | No record; no free or no paid tool; a tool lacks price, status, date or source; older than `competition_max_age_days` (120) |
| UR-19 Features scored | P0 | A job has no scored features, or names a feature or tool the map lacks |
| UR-20 Worth continuing | P0 | A job with a gap has no effort size; a free tool matches a differentiator; no person's verdict, or its review date passed |

**Information architecture (P2 and G1, IA-12 to IA-17).** Existence checks only asked for a
sitemap and a vocabulary. These ask whether the structures hold together (Sean, 2026-12-10).
`render` writes `design/ia.md` (the inventory and every finding) and `design/flows/README.md`
(each flow as a diagram, with steps the app gives no path to drawn dashed).

| Check | Gate | Warns when |
|---|---|---|
| IA-12 Structure inventory | P2 | A reference between structures points at nothing |
| IA-13 Coverage gaps | P2 | A job with no place, screen or flow; an object no screen shows; a place nothing leads to |
| IA-14 Dead weight | P2 | A place or screen that serves no job; an unused object or term; prose elements; state copy over 14 words |
| IA-15 Tightening | P2 | Proposals: address and sitemap disagree, too deep, one-child branches, siblings on the same job, repeated or banned labels |
| IA-16 Flows walk the structure | G1 | A job with no flow; a step with no path from the one before; a flow that ends off its job |
| IA-17 Adversarial IA review | P2 | No fresh-context review of this version of the IA, or an open high finding (see the critic rubric) |

**Evidence strength.** An insight's `strength` is E0 (none) to E4 (tested with the people it is
about); missing reads as E1, the owner's own word. The owner's word counts for a role only when the
intent's `audience` marks it `owner_is_one: true`. Whether a measured test whose pass rule was set
in advance may confirm an assumption is `defaults.confirm_by_test`, true since Sean chose it on 2026-12-10.

## Validity, step 2: does the built app match the design?

The design files say what should exist. These checks compare them with what the project measured
in its own built app. The harness stays generic: it reads plain JSON files, and the project writes
them with its own tools (Warpcore: `pnpm build && pnpm measure` in `apps/web`).

**Measured results.** Everything goes under `<results_dir>/measured/`, stamped with the commit it
measured. A result from another commit, or from uncommitted app code, warns "measure again".

| File | Holds |
|---|---|
| `routes.json` | `{commit, dirty, routes: ["/", "/items/:id", …]}`: every address the code answers |
| `crawl.json` | `{commit, start, pages: [{route, url, depth, way_back, names, text}]}`: each place a person can click to from the start, its depth in clicks (null when no click reaches it), whether it offers a way back, its accessible names and its visible text |
| `flows/FLOW-xx.json` | `{commit, flow, kind: "walk", status, steps, reached, jumps, error}`: one flow walked end to end |
| `flows/FLOW-xx.failure.STEP-xx.json` | the same with `kind: "failure"` and `step`: the step broken on purpose, and whether the person recovered |

A crawl should press buttons and open menus, not only follow links: in Warpcore, Search, Settings
and project settings sit behind buttons. A place that opens as a layer over another (New task over
the Board) counts when the layer opens. A flow test that opens a place by its address, because no
click leads there, lists it in `jumps`.

| Check | Gate | Warns when |
|---|---|---|
| IA-18 Sitemap matches the code | P2 | The code answers an address the sitemap lacks, or the reverse |
| IA-19 Reachability | P2 | A place no click reaches, one deeper than `reach_max_steps` (3) or its nav's `max_steps`, or one with no way back |
| CD-13 Vocabulary in use | P2 | A banned word shows on a screen; a term never shows anywhere |
| UX-16 Brief matches the build | G0 | A brief's required element isn't on its rendered screen. A capitalised label is looked for as written; a description ("the box at the foot") needs `find:` with the text to look for |
| UX-17 Flow walkthrough | G1 | A flow never run, failed, over its step target, opened a place by address, or skipped a step |
| UX-18 Failure paths | G1 | A step the flow lists as able to fail has no failure walkthrough, or the person couldn't recover |

## Validity, step 3: judged checks and correction records

Two checks need judgment, so a fresh-context critic makes it. The critic never sees the maker's
reasoning: `critic --lens cite|intent` writes a bundle to `<results>/critic/<lens>/bundle.md` with
only the decision, the cited evidence (or the intent and the crawled screen) and a rubric.

| Lens | Critic writes | Verdicts |
|---|---|---|
| `cite` | `design/reviews/CITE-<date>.yaml` | per (screen, decision, citation): `supports`, `partly`, `unrelated`, `contradicts` |
| `intent` | `design/reviews/INTENT-<date>.yaml` | per screen: `serves`, `drifts`, `conflicts`, with `against: [INT-xx]` |

Each review carries the bundle's fingerprint. When briefs, insights, intent or the crawl change,
the fingerprint changes and the check warns "review again".

| Check | Gate | Warns when |
|---|---|---|
| UR-21 Citation supports the decision | G0 | No current review, or a citation is `unrelated` or `contradicts` (`partly` passes with a note) |
| UX-19 Serves the intent | G6 | No current review, or a screen `drifts` from or `conflicts` with the intent |
| INT-03 Findings routed to an owner | G6 | A finding from a routed check has no open correction record |

**Correction records.** `design-harness.py correct PROJECT --write` keeps `design/corrections.yaml`:
one `COR-xxxx` record per finding, with the check, subject, route, owner, status (`open` or
`resolved`), date opened and evidence. A record resolves itself when its finding is gone; nothing
is deleted. Routes come from the policy's `corrections.routes` (first match wins):

| Route | Owner | Typical findings |
|---|---|---|
| `build` | an agent's PR | the app doesn't match the design (sitemap, reachability, vocabulary, flows) |
| `brief` | Sean, on a card | a brief asks for something wrong or vague; a screen drifts |
| `research` | `ux.research` | a citation doesn't support its decision; evidence too weak |
| `intent` | Sean only | the intent is unclear or a screen conflicts with it |

Agents may fix `build` records. They never change intent, confirm a claim, or close a `brief`
or `intent` record by editing the design to match the build.

**Deliberate breaks.** `design-harness.py faults PROJECT` proves the validity checks work on a
real project. It copies the design and measured results to a throwaway folder, breaks one thing at a
time (an extra route, a place no click reaches, a banned word on screen, a failed flow, a deleted
failure walk, an `unrelated` citation, an intent that no longer says what the project isn't, and
more), and reports which check noticed. An unbroken copy runs first as a control: if anything
changes there, a check flickers on its own. Exit 1 when a check misses its fault.

## Rules every harness follows

Listed in the policy's `rules`. The short version: makers never approve their own work, critics
never see the maker's reasoning, and a check no tool can run stays `human-only` until a person
signs it off.

## Pictures on every visual PR

A reviewer can't approve a look they never saw. A project lists the paths that change how its
screens look in `.design-harness.json`:

```json
"pictures": { "paths": ["apps/web/src/**", "design/drift-baseline/**"], "how": "the pictures CI job links contact sheets" }
```

A pull request that touches one of those paths needs a `## Pictures` section in its description:
images, a link to contact sheets (a workflow artifact works), or `none:` and why nothing visible
changed. The review harness's `pictures` check (`09-tools/pictures-check.py`) blocks the PR until
it has one, and editing the description re-runs it. Projects without a `pictures` block are not checked.

Prefer a review canvas over PDF sheets: Claude's file viewer can't zoom a PDF. `09-tools/shots-canvas.py`
lays the pictures on a Design canvas, one artboard per screen (every size, light over dark) and one page
per area: `compose` builds the composites, upload them to the canvas, then `write` the canvas files and
publish. Link the canvas in the `## Pictures` section.

## Visible grouping (VD-17)

A box only groups what's in it if a person can see the box. Agents build correct DOM structure that still reads
as a wall of text on a phone: the container has no fill, or its fill matches the page, while its padding still
nudges the text. VD-17 measures the rendered screen. Each piece of text belongs to the nearest box with a visible
fill, line, or shadow, and three findings follow:

- **mass**: ten or more pieces of text (or 20 lines) spanning half the screen on one surface, with nothing visible
  splitting them. Fix with the design system's grouped surfaces (Unicron's `row-group`, cards, field rows).
- **edges**: text on one surface starting at left edges 3 to 16 px apart. An unseen box pads some of it.
- **heading**: a heading whose space above isn't at least 1.5 times the space below, so it floats between sections.

Field labels and hints, folded sections, and the second line of a title are left out. Warpcore runs it as
`pnpm structure` (a Playwright probe beside the shots); the findings can go on the review canvas as notes.
Warn-only during the pilot.
