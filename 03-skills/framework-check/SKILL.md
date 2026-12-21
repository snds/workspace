---
name: framework-check
description: >
  Runs current work through every operating framework listed in 01-frameworks/00-README.md
  (nineteen as of 2026-10) as a structured critique pass — the six core lenses always, plus the
  situational lenses (Integration, Workspace Contribution, Component & Pattern, Perception
  Integrity, Anticipatory Failure Analysis, Realtime Photoreal, Domain Rigor Stack, Engineering,
  Analysis, Security, Intent Coordination, Design Systems × AI) when the work touches their domain. Invoked as /framework-check or "run through the frameworks" / "framework critique".
aliases:
  - framework-check
metadata:
  synapse.triggers: "/framework-check, framework check, run through the frameworks, framework critique"
  synapse.tier: "cross-cutting"
  synapse.domain: "workspace"
  synapse.related: "qa, close-out, failure-mode-premortem"
  synapse.surfaces: "*"
  synapse.spec_version: "3.0"
---

# /framework-check — Multi-framework critique

> Canonical home for every surface. The `.claude/skills/framework-check/` and `.agents/skills/framework-check/` copies (and the snds plugin's) are generated pointer wrappers (`09-tools/build-local-skill-plugin.py`); edit this file, never a wrapper.

Takes the current work-in-progress (the thing Sean is asking about, or the most
recent artifact) and runs it through the operating frameworks. Each produces a short
critique — what the framework values, what it sees here, what it flags.

The **six core lenses (01–06)** always run. The **situational lenses (07 onward — every other
framework in `01-frameworks/00-README.md`, nineteen total as of 2026-10)** run only when the work touches their domain — otherwise they're listed once under
"Not applicable" rather than padded with manufactured critique.

## Trigger phrases

`/framework-check`, "run through the frameworks", "framework critique",
"what do the frameworks say".

## Protocol

### Step 1 — Identify the target

If Sean has named a target (a file, a decision, a component), use that.
Otherwise: infer from the most recent artifact or the current conversation topic.
Confirm the target before critiquing.

### Step 2 — Load frameworks

`01-frameworks/00-README.md` carries compressed summaries of every framework — read it first if you
need the quick version, then load the full files for the lenses in scope.

**Core lenses — always read (or verify already loaded):**
- `01-frameworks/01-aesthetic-lens.md`
- `01-frameworks/02-ui-ux-operational-framework.md`
- `01-frameworks/03-collaboration-and-critique-framework.md`
- `01-frameworks/04-research-and-evidence-framework.md`
- `01-frameworks/05-last-mile-craft-framework.md`
- `01-frameworks/06-qa-operating-model.md`

**Situational lenses — read only if the target is in their domain:**
- `01-frameworks/07-integration-and-review-framework.md` — work headed for the repo (branching, PRs, merge order, consolidation).
- `01-frameworks/08-workspace-contribution-framework.md` — the target *is* a change to the workspace itself (a skill, framework, memory, reference, MOC).
- `01-frameworks/09-component-and-pattern-framework.md` — any component/pattern decision, component docs/schema, tokens, the AI-legible / `DESIGN.md` layer.
- `01-frameworks/10-perception-integrity.md` — any judgment of fine visual detail (a render, screenshot, artifact, reference, image asset).
- `01-frameworks/11-anticipatory-failure-analysis.md` — the target proposes or builds a technique with a visible failure surface (shader, post-process, render, generator, layout, motion), or claims a visual is "ready"/"matches the reference".
- `01-frameworks/12-realtime-photoreal-operational-framework.md` — realtime 3D / game / shader / lighting / material / post / LOD work, or any claim a scene matches film or AAA northstar reference.
- `01-frameworks/13-domain-rigor-stack.md` — the target creates or materially expands a skill foundation/hub/spoke, command hub, plugin wrapper, or domain operating framework, or asks whether a domain cluster is "complete".
- `01-frameworks/14-engineering-operating-model.md` — FE/BE/DevOps/mobile implementation, API or schema changes, CI/CD, migrations, incidents, performance, or an engineering-feasibility claim.
- `01-frameworks/15-analysis-operating-model.md` — any analysis, metric, experiment, model, forecast, dashboard, evaluation, or argument that leans on a quantitative claim.
- `01-frameworks/16-security-operating-model.md` — auth/authz, trust boundaries, multi-tenancy, untrusted input, secrets, dependencies, CI/CD pipeline, PII, integrations/webhooks, or incident response.
- `01-frameworks/17-intent-coordination-operating-model.md` — two or more agents/worktrees share the job, or a multi-file outcome needs a living spec rather than the chat thread.
- `01-frameworks/18-design-systems-ai-operating-model.md` — AI attaching to a design system: generated UI, AI-legible component contracts, or what must be true before generated UI ships.
- `01-frameworks/19-research-operating-model.md` — the target answers a question from sources, in any field: a literature review, a finding, a landscape scan, a claim that rests on outside evidence, or a choice of how deep to research.

(If a core file is missing, flag it and continue with the rest.)

### Step 3 — Critique structure

Output exactly this structure. One paragraph per framework, not more:

```markdown
## Framework critique: {target}

### Aesthetic Lens (philosophical ground)
- **Values:** {1 line}
- **Sees here:** {1–2 sentences}
- **Flags:** {concrete issues or omissions}

### UI/UX Operational
- **Values:** ...
- **Sees here:** ...
- **Flags:** ...

### Collaboration & Critique
- **Values:** ...
- **Sees here:** ...
- **Flags:** ...

### Research & Evidence
- **Values:** ...
- **Sees here:** ...
- **Flags:** ...

### Last-Mile Craft
- **Values:** ...
- **Sees here:** ...
- **Flags:** ...

### QA Operating Model
- **Values:** ...
- **Sees here:** ...
- **Flags:** ... (name the independent detector that ran, or `none (judgment only)`)

## Situational lenses

{Include a block here ONLY for each situational lens (07 Integration · 08 Workspace
Contribution · 09 Component & Pattern · 10 Perception Integrity · 11 Anticipatory Failure
Analysis · 12 Realtime Photoreal · 13 Domain Rigor Stack · 14 Engineering · 15 Analysis ·
16 Security · 17 Intent Coordination · 18 Design Systems × AI) whose domain the target touches — same Values / Sees here / Flags shape. List the rest on a single line:
"**Not applicable:** 07 Integration, 08 Workspace Contribution (target isn't repo-bound
or a workspace edit)." If none apply, replace this whole section with that one line.}

## Cross-framework tensions

{Only include this section if frameworks disagree on something important. Name the
disagreement explicitly — "Aesthetic Lens wants X but UI/UX Operational demands Y."
If no meaningful tensions, omit this section entirely.}

## Highest-leverage next action

{One specific thing Sean could do next, based on the combined critique.
Not a list — pick the single highest-leverage item and justify in one line.}
```

### Step 4 — No writing to disk

This skill produces output only. Don't write the critique anywhere — Sean will
decide whether to save, act, or discard.

## Notes

- **Keep it short.** Six core one-paragraph critiques + only the situational lenses
  that apply + one cross-tension paragraph + one next-action line. Don't run all nineteen
  by reflex — the situational gating is what keeps it on one screen.
- **Avoid hedging.** If a framework has nothing useful to say about the target,
  say "No specific flag — target is outside this framework's scope." Don't
  manufacture critique to fill space.
- **Cite framework sections** when the critique draws on a specific part.
  Example: "(04-research-and-evidence-framework.md §Median Persona)".
- **QA detector.** When the QA lens reports a verdict, Flags must name the independent
  detector that ran, or write `none (judgment only)`. Verified / matches / done language
  without a named detector is a failed #06 gate.

## Related
- peer ↔ [[qa]]
