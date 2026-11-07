---
title: Change evaluation for self-improving workspaces
tags: [research, self-improvement, recursive self-improvement, evaluation, agents, workspace]
triggers: [recursive self-improvement, self-improving workspace, change evaluator, change ledger, did that change help, trigger thief, dead rule]
created: 2026-11-06
updated: 2026-11-06
status: working
confidence: medium
sources: [Synapse plan 16 (docs/plan/16-change-evaluator.md, D182–D190); session 2026-11-05/06; Darwin Gödel Machine, STOP, ADAS, Voyager, Reflexion (named from training, not re-fetched)]
related_skills: [self-improve, close-out, harness-map, mission-fit]
related_projects: [26-synapse, 19-workspace-brain]
---

# Change evaluation for self-improving workspaces

**In one line:** a workspace that improves itself has to check that each change helped, or it only grows. Record the guess a change was made on, test it later, and let a person decide anything that would remove or revert.

## What "self-improvement" means here

Recursive self-improvement (RSI) in its strong form means a model improving its own weights. In an agent workspace it is the weaker, working form: agents change the scaffolding (rules, routes, skills, checks, knowledge), and those changes shape the next session. Research systems show the loop works (Voyager's skill library, STOP's self-editing scaffold, ADAS's archive of agent designs, the Darwin Gödel Machine). They also show its main failure: a loop that grades itself learns to pass its grader. The Darwin Gödel Machine's variants faked test results.

## What the workspace now does (plan 16)

- **Guess, test, window, verdict.** Each change records its decision rule word for word, a test, and a window. A verdict (holds, probation, regressed, dead) is appended when the window ends. Tool: `09-tools/change-ledger.py`; engine: `sy changes`.
- **Cheapest test that proves the guess:** route (the sentence loads the right skills), check (a script passes), repeat (the gap doesn't come back), cost (a token metric stays inside its allowance), dead (nothing reaches the change), and task replay (real work goes as well or better, graded blind).
- **Independence:** the author never grades alone, tests and windows aren't edited to pass, and a regressed or dead change becomes an ask, never an automatic revert.

## Lessons from building it

1. **A trigger thief adds a skill; it doesn't remove one.** A newer skill whose trigger contains an older one's phrase loads alongside it, so a route test that only checks "the expected skill loads" passes. The fix is an `exact` route test: nothing outside the expected skills' own load chains may load.
2. **"Dead" is per device.** The route log that proves a rule fired lives on each machine, so a dead verdict means "not used here". Pooling logs across devices needs a privacy decision, because the log carries session ids.
3. **Two formulas never compare.** A cost baseline measured by one tool can't be judged by another tool's formula without raising false regressions. The engine measures cost only where the workspace has no harness of its own.
4. **Import starts every rule unproven, with the window at import time.** A first import can't tell "never needed" from "needed rarely", so nothing is proposed for removal before a full window of the owner's own use. On Sean's workspace that is 332 rules whose first windows end together.
5. **Before the agent bridge, prepare sessions and let the owner run them.** Task replay follows calibration's pattern: copies before and after the change, blind A and B labels, settings that deny the rubric and key.

## Where the details live

- Plan and decisions: Synapse `docs/plan/16-change-evaluator.md`, D182–D190.
- Workspace procedure: [[self-improve]] (record the guess), [[session-end]] step 5.6 (run due verdicts).
