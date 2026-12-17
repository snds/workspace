---
title: Project doc pack + gates
spec_version: "1.0"
status: canonical
aliases: [doc-pack-standard]
---

# Project doc pack + gates

**What this is.** Every project gets the same five planning documents and the same five gates. The
documents tell an agent what to build and how to prove it. The gates stop an agent from skipping
ahead. The checker (`09-tools/project-docs-check.py`) reads both and says which gate a project has
reached and what is missing.

**What it is not.** It is not a second intent system. [[intent-spec]] still owns `PROJECT.md`
(problem, audience, knowns and unknowns) and multi-agent task specs. The doc pack starts where
`PROJECT.md` stops: it turns intent into requirements, a journey, a build order, tests, and a ship list.

Sources (paraphrased, not copied): the *Project Docs for Vibe Coding* guide
([Drive](https://docs.google.com/document/d/1tHTMgoahnyQX0x6xYqGAJvU5tQzfZVAiCNunAGWXyGE/edit)) and
Paige's *Vibe Coder's Production Ready Checklist*
([Drive](https://docs.google.com/document/d/1tr20MWyp7Qzqkhbl269z8bFqjk4ZBbP4fWeI49z7LbQ/edit)).
Both describe a sequence. This file makes the sequence checkable.

## The five documents (roles, not filenames)

A role is a job a document does. A project may fill a role with a file it already has. The
manifest (`DOC-PACK.md`) says which file fills each role, so a mature repo never duplicates its plan.

| Role | Default file | Answers | Required when |
|---|---|---|---|
| `trd` | `TRD.md` | How must it work technically? | every kind except `content` and `research` |
| `app_flow` | `APP_FLOW.md` | How does a person move through it? | flag `ui` |
| `plan` | `IMPLEMENTATION_PLAN.md` | In what order do we build it? | always (for `content` and `research`, the only required role) |
| `testing` | `TESTING.md` | How do we prove it works? | every kind except `content` and `research` |
| `readiness` | `PRODUCTION_READINESS.md` | Is it safe to put in front of people? | flag `deployed`, or kind `library` / `plugin` that ships |
| `decisions` | `DECISIONS.md` | What did we decide, why, and what did we reject? | optional; WARN once a phase is active |
| `asks` | `ASKS.md` | What is waiting on a person, and by when? | optional; WARN on asks over 14 days old with no date |
| `threats` | `THREATS.md` | What can go wrong, and what proves we handled it? | optional; WARN once active with a risky flag; readiness item PR-SEC-09 at G4 |

Templates: `00-bootstrap/templates/project-docs/`. Scaffold with
`python3 09-tools/project-docs-check.py init <dir> --kind <kind> --flags <a,b>`. Init never overwrites.

**Several files for one role.** A role may list paths with commas
(`trd: docs/plan/02-architecture.md, docs/plan/06-security.md, docs/plan/14-open-decisions.md`) or name
a folder. Every listed path must exist.

**Where the pack meets what projects already have.**

| Existing thing | Relationship |
|---|---|
| `PROJECT.md` / README `## Project intent` | G0. The pack starts after it and never restates it. |
| `SESSION-STATE.md` Live handoff | The baton says *where we are now*. The plan says *what order the work goes in*. The baton points at the active phase; it does not copy it. |
| `checklist.md` work items (`sy:goal` / `sy:item`, Synapse plan 13) | Items are tasks under a phase. A phase's Verify items are its exit tests. Link items to the phase by goal id. |
| `roadmap.html` / the published status page | A rendered view of the plan. The markdown plan is the source; regenerate the page from it. |
| `docs/INTENT.md` task specs | Multi-agent work inside one phase. The spec points at the phase; the phase does not hold the task graph. |

**Small projects.** A small project may point two roles at one file (for example `trd` and `plan` at
`README.md`). The checker then looks for both roles' sections in that file. Fewer files is fine.
Missing sections are not.

## Practices taken from Synapse

Synapse's stage plans worked better than the guide's templates in five ways, so the pack now
supports them everywhere. None is required; each one the checker reads.

1. **Exit tests in one table.** `## Exit tests` with `| # | Test | Phase |`. A row containing
   "passed YYYY-MM-DD" counts as ticked. Each phase's status is *derived* from its rows, so the plan
   cannot claim done while a test is open.
2. **Work items in tables with dependencies.** `| # | Item | Depends on | Days |` under each phase.
   Item ids like `L6.1` depending on `L5.2` make L6 depend on L5. Ordering is checked against those
   dependencies, not just file order, so side-by-side phases are legal.
3. **Permanent ids on everything.** Exit tests, items, decisions and asks carry ids and anchors, so
   a status page or a reply links to the exact line. The checker warns on exit tests without one.
4. **A threat review per stage.** Written at stage start, before the code, as item 0.1 alongside
   the plan and the tracker. Its own role (`threats`) and a release blocker (PR-SEC-09).
5. **A decision log that records what was rejected,** and an **asks** file for questions waiting on
   a person, each with who, since, options, and the agent's recommendation.

Also: **"Done means (every phase)"** counts as the plan's project rule; one list applies to every
phase. Phase headings in another shape are read with `phase_pattern` in the manifest
(Synapse: `"^(L\d+)\s*·\s*(.*)$"`).

## In-flight work: adopt and ratchet

A project already mid-build should not stop to rewrite its plans, and should not be allowed to add
new gaps either. That is what `adopt` and `--ratchet` are for.

- `project-docs-check.py adopt <repo> --kind … --flags … [--from-map FILE --map-key NAME]` writes
  `DOC-PACK.md` pointing at the docs the project already has (no templates), adds `adopted:` with
  today's date, creates the readiness list when one is required, and records every current FAIL
  in `DOC-PACK.baseline.json`.
- `gate --ratchet` reports baseline gaps as **DEBT** and fails only on new ones. A new phase must
  therefore meet the full standard: exits with ids, a threat review, no unanswered dated asks. A
  debt whose count grew (say, more readiness items open) is new.
- `gate --update-baseline` removes paid-off debt. It never adds. Debt only burns down.
- `reached` stays honest: the strict gate is still printed. The ratchet says *nothing got worse*;
  it does not say *done*.

New work in an existing project follows the same loop as a new project, scoped to the new phase:
add the phase (with its exit tests and items) and its threat-review lines first, run
`gate --ratchet`, then build.

## Kinds and flags

`kind` picks which documents are required. `flags` pick which readiness items apply. Both live in
the `DOC-PACK.md` frontmatter.

- **kind** — `app` · `service` · `library` · `tool` · `plugin` · `game` · `content` · `research`
- **flags** — `ui` (people see screens) · `accounts` (sign-in) · `ai` (calls a model) · `public-web`
  (pages on the open internet) · `email` (sends mail) · `data-store` (keeps user data) · `payments` ·
  `deployed` (has a production that real people use) · `desktop` (installed app) · `mobile`

Applicability is computed from the catalog [production-readiness.json](production-readiness.json).
A flag you forgot makes items silently not apply, so the checker warns when the plan or TRD mentions
a flag's keywords (for example "login", "OpenAI", "Postgres") but the flag is off.

## The five gates

Gates follow the `PROJECT.md` lifecycle. A gate passes only when every gate before it passes.

The shared stage names, and which gate usually means which stage, are in [project-stages.md](project-stages.md). A gate letter here is not a design-harness gate letter.

| Gate | Lifecycle | Passes when | Blocks |
|---|---|---|---|
| **G0 Intent** | discover | `PROJECT.md` (or the README intent block) exists. Full lint stays with `intent-run.py lint`. | defining requirements |
| **G1 Define** | define | Required `trd` / `app_flow` have every required section, no `[HUMAN: …]` markers, and no open question without `decide by:`. | writing the plan |
| **G2 Plan** | define → build | `plan` has a project rule, ≥1 phase, and every phase has Tasks, Deliverable, and ≥1 Verify item. `## Out of scope` is not empty. | coding a phase |
| **G3 Build** | build | Phases run in order. A phase marked `done` has every Verify item ticked. `testing` exists with a critical journey and release blockers once any phase is `active`. | the next phase |
| **G4 Release** | operate | Every release blocker in `testing` is ticked. Every applicable readiness item is `[x]` with evidence, `n/a:` with a reason, or `deferred:` with `revisit:`. Items marked `blocker` cannot be deferred. | shipping |

**Phase status grammar.** Each phase heading is `## Phase N — Name` and the next line is
`Status: planned | active | done YYYY-MM-DD | dropped (reason)`. Verify items use the intent grammar:
`- [ ] label -- measure: <command | human: who checks>`.

**Readiness grammar.** One line per catalog id:
`- [x] PR-SEC-01 Check auth on every endpoint -- evidence: <test, link, or commit>` ·
`- [~] PR-WEB-01 … -- n/a: <reason>` ·
`- [ ] PR-OPS-04 … -- deferred: <reason> -- revisit: YYYY-MM-DD`.

## Working sequence (what agents do)

This is the guide's ten-step loop, bound to the gates.

1. Read the pack and summarize it back. **List contradictions, gaps, and assumptions before editing
   anything.** (Ask first; the guide's strongest rule.)
2. Sean resolves the questions. Answers land in the doc, not the chat.
3. Run `project-docs-check.py gate <dir>`. Work only inside the gate it reports.
4. Take **one phase**. List the files you expect to touch before touching them ([[plan-ahead]]).
5. Build the phase. Do not start work outside it; new ideas go to `## Out of scope`.
6. Run the phase's Verify items and the matching `testing` checks. Report what was verified and what
   was not ([[06-qa-operating-model]] honesty: never mark a check passed that did not run).
7. Fix failures before moving on. Mark the phase `done` with the date.
8. If a decision changed, update the TRD or flow in the same change. A stale plan is a zombie
   (AGENTS write gate 4).
9. Before release, walk `readiness` with the checker until G4 passes.

## Failure modes this catches

- **The giant prompt.** No phases means G2 fails, so "build the whole app" has nowhere to start.
- **Silent architecture.** A `TBD` stack choice must sit in `## Open questions` with `decide by:`.
  An agent may not pick it quietly.
- **Template cosplay.** Unreplaced `[HUMAN: …]` markers or the template's sample product fail G1.
- **Happy-path testing.** `testing` must name failure, permission, device, and accessibility checks.
- **"It's secure" as evidence.** A readiness `[x]` without `-- evidence:` is a WARN at G3 and a FAIL at G4.
- **Forgotten flags.** Keyword sniffing warns when the docs describe accounts, AI, or a database the
  flags do not declare.
- **Plans that live in a chat panel.** A role must point at a file in the repo. A claude.ai artifact
  or tracker is a view of the plan, never the plan; export it first.
- **Debt growing behind adoption.** `--ratchet` fails any new gap, and a debt whose count rises.

## Employer work

The pack shape is neutral, so it may be used in employer repos, but only per
[[00-context-profiles]]: branch → PR → human review, rendered from an employer-approved surface.
Never copy employer docs into this vault, and never copy this vault's text into an employer repo.
The checker run against an employer repo prints to stdout only.

## Related

- Intent and multi-agent specs: [[intent-spec]] · [[17-intent-coordination-operating-model]]
- Engineering and security gates the readiness items point to: [[14-engineering-operating-model]] ·
  [[16-security-operating-model]]
- QA honesty: [[06-qa-operating-model]] · [[mission-fit]]
- Sequence: [[plan-ahead]]
- Skill: [[project-doc-pack]]
