---
name: design-harness
description: >
  The one design harness for every project: ux (UX, UI, content, IA, research), ds (design
  systems) and ops (design ops) share one gate spine (C0 project context, P0 research base, P1
  system foundations, P2 IA base, then G0 to G8 per screen), one set of artifact contracts
  (screen brief, insight, assumption, job, object model, sitemap, flow, aria-template, fixtures,
  walkthrough, baseline, component contract, gap, finding, request, sign-off) and a context
  evaluator that reads a project, finds each screen's earliest unmet gate and plans which
  harness runs next. Use before designing or building any screen, flow, IA or design-system
  work in any repo, to evaluate or improve existing work, or when a step or input is missing
  (no brief, no research, no tokens, an off-system component). The measured half is
  `09-tools/design-harness.py`; the policy is 02-shared-references/design-harness/.
aliases:
  - design-harness
  - context-evaluator
  - design-gates
metadata:
  synapse.triggers: "design harness, context evaluator, design gates, screen brief, evaluate the design state, earliest unmet gate, design ops gates, gate spine, design harness evaluate, missing screen brief"
  synapse.tier: "cross-cutting"
  synapse.domain: "design"
  synapse.rigor_role: "command-hub"
  synapse.related: "lead-ux-designer, lead-ui-designer, design-system-ops, lead-research, lead-visual-qa, visual-prove-engine, why-check, qa"
  synapse.surfaces: "*"
  synapse.spec_version: "3.0"
---

# Design harness

**The directive: no screen is designed, built or called done on the agent's word. The evaluator
says what is missing, the right harness fills it, and the gates decide.**

Policy: `02-shared-references/design-harness/design-harness.json`. Tool:
`09-tools/design-harness.py`. Spec: https://claude.ai/artifact/WoifbL27Apu9t1xHvGwjLE.

## Use it in this order

1. **Understand the project first (C0).** `design-harness.py context <project> --write`, then
   fill `.design-harness/context.md`: purpose, users and roles, jobs, constraints, decisions, in
   flight, conflicts. End every claim with its `[source]`. Read the repo's agent files
   (`AGENTS.md`, `CLAUDE.md`, batons, rules) and the workspace's notes on the project, not only
   the design files.
2. **Evaluate.** `design-harness.py evaluate <project>` prints each check's result, the ledger
   state of every screen, and per-harness readiness. Add `--write` to save results and requests.
3. **Plan.** `design-harness.py plan <project>` lists the steps in order. Same group number means
   the steps can run in parallel.
   A project that already has its own research, theme, design system package or app-flow doc
   gets `warn`, not `fail`, and the plan calls `ux.adopt` or `ds.adopt` with the files found.
   Adopt means turning that work into the harness's records with a source on each. Never
   redo research, tokens or IA that the project already has.
4. **Do the step, in the right harness.** Each step names a routine, such as `ux.brief` or
   `ds.contract`. Use the matching template in the policy folder and the depth skill below, then
   evaluate again.
5. **Missing something mid-task? Request it; never invent it.** Run
   `design-harness.py call <harness.routine> --project P --subject SCR-x --from <check>`. A
   decision with no research becomes an ASM (named guess), not a claim.
6. **Render for people.** After any brief changes, run `design-harness.py render <project> --write`.
   It writes a `README.md` beside each brief, with every code turned into words, and an overview at
   `design/screens/README.md`. Briefs are for the checks; a person reads the README. Without
   `--write` it lists stale pages and exits 1. Give each role a `label` in `roles.yaml`.
7. **Use the project's own checks.** Map package scripts that already do a phase-2 check under
   `runs` in `.design-harness.json` (`{"lint:tokens": {"checks": ["VD-01"], "covers": "...",
   "partial": true}}`), then `design-harness.py run <project>`. `evaluate` reports those checks from
   the last run: pass, fail, or warn when the script covers only part of the check or the code changed
   since. Map a script only to checks it really tests; `partial` when it tests less.
8. **Walkthroughs.** One browser test per brief task does the task as a person would and counts the
   steps (a click, a tap, a key that submits; typing isn't a step) against `step_target`, read from
   the brief. Name it on the task (`walkthrough: <path>`), map its script with `"subject": "SCR-x"` (or a list of screens)
   to UX-03 and UX-04, and give a platform skip its own exit code (`skip_exit`) so it never passes.
9. **Check that it holds up, against the intent (PI, UR-13 to UR-17).** Draft `design/intent.yaml`
   from the template and the context digest (`origin: inferred`, a source on every entry), starting
   with the concept: what the project is and what it isn't. Give each
   job `serves: [INT-..]`, each insight a `strength` (E1 = the owner's own word), and each open
   assumption a `sample` and `pass_rule`. Never set `origin: authored`, `confirmed_concept`,
   `status: confirmed` or `confirmed_by`, and never run `confirm`: a person does. A weak finding is a reason to propose a test or a change, not to
   reword the record until it passes.
   Draft `design/competition.yaml` too (UR-18 to UR-20): free and paid tools doing the same jobs,
   each with price, status and date checked, scored from a feature map, with effort left per job
   and a recommended verdict. Never write `decided_by`: whether to continue is a person's call.
   For IA (IA-12 to IA-17), read `design/ia.md` after `render`, fix broken references and gaps, and
   take tightening proposals to the person. Never write the adversarial review yourself: run
   `critic --lens ia --write` and give the bundle to a fresh session with no other context.

## Who fills what

| Routine | Depth skills |
|---|---|
| `ux.adopt`, `ds.adopt` | The same skills as the routine they stand in for; cite the adopted file on every record |
| `ux.research-intake`, `ux.find-or-assume`, `ux.plan-study` | `lead-research`, `research-synthesis`, `ux-research-synthesis` |
| `ux.ia-model`, `ux.flow` | `ia-mental-models`, `ia-navigation-systems`, `ux-interaction-design`, delivery playbook 06 |
| `ux.brief`, `ux.spec`, `ux.critic` | `lead-ux-designer`, `lead-ui-designer`, `lead-content-designer` |
| `ds.foundations`, `ds.contract`, `ds.gate`, `ds.add-pattern` | `design-system-ops`, `ds-component-spec`, `fe-design-tokens`; contract shape is `component-contract-schema` v0.2 |
| `ops.context`, `ops.triage`, `ops.learn` | this skill; `why-check` before adopting a reference's structure |
| `ops.intent` | this skill; draft only, from the context digest and the owner's words. A person confirms |
| `ux.compete` | this skill; draft only, from a teardown or feature map plus current prices. A person decides the verdict |
| `ops.approve`, `ops.signoff`, `ops.decide` | A person only. Never write a SIG record from an agent session |

## Rules

- A maker never approves its own work. Baselines and sign-offs need a SIG from a named person.
- A PR that changes how a screen looks carries a `## Pictures` section: images, or a link to contact
  sheets. The review harness's `pictures` check blocks it otherwise, where the project lists
  `pictures.paths` in `.design-harness.json`. Pictures that stay on the agent's machine were never shown.
- A G6 critic sees only the brief, fixtures, screenshots and walkthrough output.
- A check no tool can run is `human-only` until a person signs it, never skipped silently.
- Employer repos: results stay in the untracked `.design-harness/` folder; nothing is copied into
  the workspace. Tool config goes in only by a feature branch and PR.

## Measurement

`design-harness.py check` validates the policy; `--self-test` proves the evaluator on a sample
project. Phase 1 runs the structured checks (C0, P0 to P2, G0, G1, the ledger, baseline
sign-offs). Rendered, linted and judged checks report `not-run` until phase 2. Enforcement is
warn-only until the policy's `enforcement.until` date.
