---
title: Grok Build work review
date: 2026-12-19
status: review
---

# Grok Build work review (16–17 December 2026)

The Linear setup is worth keeping, but it hid finished work, so it needs a fix before Sean relies on it.

Checked: the Linear workspace (42 new projects and 34 new issues, all made 17 December), [PR 153](https://github.com/snds/workspace/pull/153), and the `agent-workflow-tracking` branch. Worth keeping: the board split, the ticket rule, and the pointer descriptions. Must change: progress, start dates, and repeated text. The fix is piloted on three projects.

## Keep

- Two boards, `SEA` for personal and `CEN` for employer work. Each project links its repo and its handoff.
- The project descriptions. They are short, plain, and say where each fact came from.
- [plain-ticket-rule.md](https://github.com/snds/workspace/blob/cursor/stage-lists-and-checklists-ba8f/02-shared-references/plain-ticket-rule.md) in PR 153. One title, four opening lines, one status. It is the clearest file in the set.
- The rule not to invent a Linear project for a workspace folder, from `linear-board-names.md`.

## Fix

- Finished work is missing. Every project got only its open items, so Lockdown read 0% with 60 slices built. Fix: add done issues with estimates per finished stage. Piloted on Lockdown, Synapse, and Warpcore.
- Start dates are wrong. Every active project starts on 16 December, the setup day. Fix: use the first entry in the project's baton. Piloted on the same three.
- No status updates. The project page had nothing to read at a glance. Fix: one update per project in the status shape. Piloted.
- Warpcore W1 to W7 still read Some Day, although much of that work merged in November. Fix: in the SNDS Apps project, from the tracker.
- `linear-board-names.md` copies today's status lists into a file. Fix: keep the rules, drop the copied tables, and read the live team.
- Employer project summaries sit on a personal Linear workspace. Some name strategy, such as the SMB plan for C8 PLM. Fix: cut `CEN` pages to name, status, and link, or move them to an employer tracker.

## Drop

- [stage-checklists.md](https://github.com/snds/workspace/blob/cursor/stage-lists-and-checklists-ba8f/02-shared-references/stage-checklists.md). It repeats the same seven finish lines six times, once per discipline. The stage page already holds them.
- The seven new stage names as a fifth vocabulary. The workspace already has README status, lifecycle, doc-pack gates, and Linear statuses. Map them in one table, or skip the new layer.
- The three test issues, SEA-50 to SEA-52.

## Why Grok struggled

Three habits made the work hard to judge. Each now has a rule and a check.

- It wrote long files and long plan steps. Now a plan has at most 7 one-line steps, and `output-check.py` flags more.
- It repeated a rule in every section. Now a rule lives once and other files link to it.
- It copied open work and dropped done work. Now the contract's Progress honesty section requires both.

Public scores agree that Grok needs tighter guidance. Grok Build scored 38.8% on Terminal-Bench 4.1, against 60–71% for Claude Code, Codex, Copilot, and Antigravity ([leaderboard](https://www.morphllm.com/best-ai-coding-agents-2026)).

## What this PR adds

- [output-contract.md](../../../02-shared-references/output-contract.md): five shapes, hard caps, and an honesty rule.
- [model-steering.md](../../../02-shared-references/model-steering.md): each model's habits and their counters.
- `09-tools/output-check.py`: lints a file against its shape. It also copies the core rules into Grok, Cursor, and Windsurf rule files and checks them for drift.
- `09-tools/agent-feedback.py`: a shared lesson log. Each agent reads it on entry and adds one lesson before it finishes. CI refuses substantive work without one.

## Next

1. Review the Lockdown, Synapse, and Warpcore pages in Linear.
2. Approve the rollout to the other personal projects.
3. Decide what the `CEN` pages may hold.
4. Merge PR 153 after dropping `stage-checklists.md`.
5. Run Grok Build on one small task and check its output with `output-check.py`.
