---
type: decision
description: Every limit stays, and names how something grows past it — tier it (move the older or rarer part to a place read on demand), grant a named allowance (one item, a reason, who, when, when to look again), or raise it on purpose (measured size plus about 5%, in a reviewed diff). A fix for one limit runs every other limit's check before it commits. Shared triggers are priced in tokens against a budget, not counted.
created: 2026-11-07
confidence: high
relations:
  builds-on: ["[[decision-lint-narrow-or-not-at-all]]", "[[decision-memory-tiers]]", "[[decision-gate-override-by-sean]]"]
  relates-to: ["[[decision-indexes-are-queried-not-read]]"]
---

## For future agent
- **TL;DR:** A limit is how the workspace notices growth, so none goes away. When something needs to
  grow past one, use the limit's growth path, never a quiet raise and never a red build left
  standing. There are three paths:
  1. **Tier it.** Move the older or rarer part, word for word, to a place read only on demand
     (batons → `history/YYYY-MM.md`; the session log → `session-log-archive.md`; a skill's long
     guidance → its body, not its description).
  2. **Grant an allowance.** One line in `02-shared-references/limit-allowances.jsonl` gives one
     named item room past one limit, with `reason`, `by`, `date` and `review_by`
     (`09-tools/limit_allowances.py`). The limit holds for everything else. A line past its review
     date still counts and shows as due a look.
  3. **Raise it on purpose.** Only for what every session needs (the standing rules, the token
     floors): a reviewed diff, by the measured size plus about 5%, rounded up, with the reason in a
     dated comment beside the limit.
- **Check limits together.** A fix for one limit must pass the others before it commits. On
  2026-11-06 a fix for skill description length moved phrases into triggers and broke the
  shared-trigger ceiling (23 → 58); nothing ran both checks.
- **As of:** 2026-11 · **Status:** current

## Each limit and its path

| Limit | Where | Path |
|---|---|---|
| Shared triggers | `workspace-harness.py` `TRIGGER_OVERLAP_BUDGET_TOKENS` | Allowance (limit `trigger-overlap`, granted in tokens), else raise on purpose |
| Skill description length (1,024 characters, the Agent Skills format's own maximum) | Synapse `skills.description-length` | Tier: the detail moves to a "When to use" section in the body. Phrases never move into `triggers` to keep them reachable |
| Baton size (12 KB) | `validate-batons.py` | Tier: history by month (`history/`), and standing reference text to `reference.md` beside the baton, linked from the Live handoff |
| Live session log (48 KB) | `compact-sessions.py` | Tier: archives itself |
| Always-loaded files, token floors | `workspace-harness.py` pins and `BUDGETS` | Raise on purpose, after naming a cut that was tried |
| Employer-substance baseline, rule-of-three | their baseline files | Only shrink; a signed gate override for one item (safety gates stay signed) |
| Routing caps, area index | `prompt_route.py`, `build-area-index.py` | Already graceful: truncate and say how many were left out |

## Why
Sean, 2026-11-07: "Some projects, skills, batons, context, content etc may need to breach the
limits, but that doesn't mean limits shouldn't exist, it means we need solutions that allow for
graceful and helpful growth for the workspace." Approved the same day ("Go on all G1-G6"). Full
reasoning and the survey of every limit:
[graceful-growth-proposal_2026-11-07](../../07-projects/19-workspace-brain/notes/graceful-growth-proposal_2026-11-07.md).

Rejected: raising a ceiling whenever the build goes red (that is how a limit stops meaning
anything); failing at zero (some shared vocabulary is real); counting pairs of skills that share a
trigger (two under one hub cost nothing, two unrelated chains cost a whole chain).
