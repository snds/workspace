---
title: Graceful growth — limits that stay, and room to grow past them
date: 2026-11-07
status: approved by Sean 2026-11-07 ("Go on all G1-G6"); applied the same day
related:
  - "[[decision-lint-narrow-or-not-at-all]]"
  - "[[decision-memory-tiers]]"
  - "[[decision-gate-override-by-sean]]"
---

# Graceful growth — proposal (2026-11-07)

_Asked by Sean on 2026-11-07: "come up with solutions that allow the Workspace to grow where it needs
to necessarily, but retains token conservation where possible. Some projects, skills, batons,
context, content etc may need to breach the limits, but that doesn't mean limits shouldn't exist."
Written by Claude Opus 5.5 · Claude Code · cloud, from a read-only survey of every limit the
workspace enforces. Approved in full the same day; what was applied is under "Applied" at the end.
The policy lives in [[decision-graceful-growth]]._

## The short version

- **Keep every limit.** A limit is how the workspace notices growth. What changes is what happens
  when something grows past one.
- **Every limit gets a growth path, chosen once, written beside the limit.** There are three:
  1. **Tier it.** Move the older or rarer part to a place read only on demand, word for word. Batons
     already do this (history by month). Cost to the reader: nothing.
  2. **Grant an allowance.** A named item may sit over the limit, with a reason, who allowed it, the
     date, and when to look again. The limit holds for everything else. Cost: what was granted, and
     no more.
  3. **Raise it on purpose.** For content every session needs (the standing rules), raise the
     ceiling in a reviewed change, by the measured size plus about 5%. This is the rule the token
     budgets already follow.
- **Check limits together.** The current red build is one fix breaking another limit (below). A fix
  for one limit must pass the others before it's committed.
- **Measure cost, not counts, where cost is the point.** Two skills sharing a trigger costs tokens
  only when it pulls in a second chain. The trigger limit should count those tokens, not the pairs.

## What broke the build, in plain words

On 2026-11-06 Synapse's agent fixes shortened 55 skill descriptions to fit the 1,024-character limit
(the Agent Skills format's own maximum, so it's real for exported skills). To keep every phrase the
descriptions quoted reachable, the fix moved those phrases into each skill's `triggers`. The
triggers grew from 2,654 to 3,368, and skills that now share a trigger across unrelated load chains
went from 23 to 58, over the ceiling of 25. Fixing one limit broke another, and nothing checked both.

Of the 58 shared triggers:

| Kind | About | Example | What it needs |
|---|---|---|---|
| A missing edge in the skill graph | 26 | `color contrast`: the accessibility hub and its visual spoke, but the spoke doesn't name its hub | Add the edge. Then it's one chain, and free. |
| Words two fields really share | 30 | `rbac`: backend and security both own it | Allow it, and count its cost. |
| One word, two meanings | 2–3 | `tracking`: letter-spacing, or following an object in video | Rename the trigger ("letter tracking", "object tracking"). |

The check itself has two flaws: it calls skills under the same hub "unrelated", and when the count is
over it fails the alphabetically first ones, not the newest.

## Each limit, and its growth path

| Limit | Today | Growth path | Proposed change |
|---|---|---|---|
| Shared triggers across chains | 58 of 25, CI red | Allowance, by cost | **G1** |
| Skill description length (Synapse) | 0 over | Tier: long guidance moves to the skill's body, read when it loads | **G2** |
| Baton size (12 KB) | 5 batons over; warns | Tier (history by month), plus a reference tier inside the baton | **G3** |
| Live session log (48 KB) | 58 KB; archives itself | Tier (already), fix the splitter | **G4** |
| Always-loaded files and token floors | All under, some with 0–48 bytes left | Raise on purpose, with a cut named first | No change; written down in **G6** |
| Employer-substance baseline, rule-of-three | Only shrink | Signed allowance (exists) | No change |
| Routing caps, area index | Truncate and say how many | Already graceful | No change |

## The choices

**G1 — Shared triggers: count the cost, name the exceptions.** <a name="g1"></a>
1. Fix the check: skills under the same hub, or sharing an ancestor, are one family and cost
   nothing extra.
2. Add the missing edges (about 26). These are real modelling gaps the fix exposed.
3. Rename the 2–3 ambiguous triggers.
4. Replace "at most 25 shared triggers" with "at most N extra tokens across all shared triggers".
   The check names each shared trigger and its cost (about 3,400 tokens on average today). New
   shared vocabulary must fit the budget, or come with a named allowance in
   `02-shared-references/limit-allowances.jsonl` (see G5).
5. Undo the trigger dumping where a phrase was only descriptive. Synapse's routing suite counts a
   phrase as reachable through the description too, so it no longer pushes phrases into triggers.

_Recommendation: all five. Steps 1–3 alone should bring the count back under 25; step 4 stops it
recurring in a way that tracks the real cost._

**G2 — Descriptions: short summary, rich body.** <a name="g2"></a>
The 1,024-character limit stays. A description says what the skill is for and when to load it. The
detail a long description held moves to a "When to use" section in the body, which costs nothing
until the skill loads. Synapse's agent fix for long descriptions follows this rule, and its prompt
says not to move phrases into triggers.

**G3 — Batons: a reference tier inside the baton.** <a name="g3"></a>
Batons already move old history to `history/` by month. Two of the five big batons are big for
another reason: standing reference text inside the Live handoff (Lockdown's handoff is 20 KB;
bootstrap-generator has a 17 KB roadmap section). Proposal:
- Each project may keep a `reference.md` beside its baton. Standing material that the next agent
  reads only when needed (roadmaps, long specs) moves there, linked from the Live handoff.
- The baton check counts only the Live handoff and recent history.
- Warpcore (57 KB, never split) gets its first history move.
- The workspace app proposes the move. A person confirms, since what's "reference" is a judgment.

**G4 — Session log: fix the archiver.** <a name="g4"></a>
Some session blocks start with `##` instead of `###`. The archiver splits on `###` only, so those
blocks never leave. Teach it both, and make the session-end skill write `###`. No limit changes.

**G5 — One allowances file for every limit.** <a name="g5"></a>
`02-shared-references/limit-allowances.jsonl`: one line per allowance, with `limit`, `item`,
`granted` (how far over), `reason`, `by`, `date` and `review_by`. Every check that has a limit reads
it. An allowance past its review date shows up as a notice, not a failure. Allowances are listed in
the session card's notices, so they stay visible. This generalizes what `routing-exceptions.jsonl`
and the signed gate overrides already do. Gate overrides stay separate and signed, because they
cover safety gates.

**G6 — Write the policy down once.** <a name="g6"></a>
A short decision, `decision-graceful-growth.md`, in `06-context/memory/`:
- the three growth paths;
- that every limit names its path where the limit is defined;
- that a fix for one limit runs every other limit's check before it commits. Synapse's
  before-commit run (D191) grows to run the harness's connection lane on the staged files.

It replaces nothing. It ties together the four decisions that each cover part of this today.

## Order of work, if approved

1. **G1 steps 1–3, and G4.** These turn CI green, change no limit, and are reviewable in one PR.
2. **G5 and G6.** The allowances file, the policy, and the wider before-commit run.
3. **G1 steps 4–5, and G2.** The cost-based budget, and the Synapse changes (Synapse PRs).
4. **G3.** The reference tier, then one baton at a time, each confirmed.

The first step that could break something later: changing the collision check (G1.1) alters what
CI counts. Its PR will show the before and after counts for every shared trigger, so nothing
disappears unseen.

## Applied (2026-11-07)

- **G1.** `a11y-visual` names its hub. Ambiguous triggers renamed: `tracking` (letter, object),
  `flux` (radiant, luminous, fluxcd), `leading` (line leading). The 31 triggers the 2026-11-06
  description fix added to a second skill came off that skill; the 4 that were new to both went to
  one owner. Shared triggers went from 58 costing 220,415 tokens to 25 costing 54,302; routing
  stays 151 of 151. The harness now prices shared triggers against a budget of 57,100 tokens
  (`TRIGGER_OVERLAP_BUDGET_TOKENS`) instead of counting them.
- **G2.** Synapse: the description-length fix keeps detail in the body and never adds triggers
  (Synapse PR).
- **G3.** `reference.md` beside a baton is the reference tier (`validate-batons.py` says so;
  [[decision-memory-tiers]] lists it). Warpcore's history move is the workspace app's, which makes
  it by itself; the reference moves for Lockdown and bootstrap-generator need a person to say what
  is reference, so the app proposes them.
- **G4.** `compact-sessions.py` splits on `##` and `###` block headings. Simulated on the live
  log: 58.7 KB to 47.8 KB, no line lost; the next compaction applies it.
- **G5.** `02-shared-references/limit-allowances.jsonl` and `09-tools/limit_allowances.py`
  (`--check`, `--self-test`, in CI and the harness); the shared-trigger check reads it, and the
  session card lists allowances due a look.
- **G6.** [[decision-graceful-growth]]. The harness has a `before-commit` run (its connection
  checks), so a Synapse fix can't commit a break in another limit once the tool is trusted.
