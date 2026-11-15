# Synapse A4 (Project work and asks, sessions, timeline and connections): BLOCKED, nothing built

Date: 2026-11-14. Agent: Claude Opus 5.5 (lane A subagent).

## Why
The lane worktree /home/user/wt/synapse-a does not exist. The setup step failed its precondition and created no worktrees and no wt/synapse-a branch. Checked on 2026-11-14:
- /home/user/synapse is on claude/keen-ritchie-q2hgb2 at 40c7ece.
- It still has staged, uncommitted work: brand/name-ledger.json (+7 lines, a ledger entry for app/src/components/HealthView.tsx).
- `git worktree list` shows only /home/user/synapse and /home/user/wt/synapse-updates. Lane branches: none (only wt/landing, wt/updates).
- A1 and A3 are blocked for the same reason (synapse-A1.md, synapse-A3.md). A4 builds on A3 (the project page that hosts work, sessions, timeline and connections), so even with a worktree it would need A3 first. No A2 hand-off exists.

The brief says to work only in the lane worktree and never touch the main checkout. Creating the worktree myself would override the setup step's open decision about that staged file. So I did not.

## Built
Nothing. No commits, no servers started, no screenshots saved, no files changed in any repo.

## Needed to unblock
1. Someone decides on the staged brand/name-ledger.json in /home/user/synapse: commit it to claude/keen-ritchie-q2hgb2, or drop it if stale.
2. Rerun the worktree setup step (wt/synapse-a, -b, -c from the F7 tip; npm ci in each app/).
3. Run lane A in order: A1, A2, A3, then A4.

## Left out and why
All of A4 scope (Y-18 work and asks, Y-19 sessions, Y-20 timeline, connections, notes; ask and session peeks; work.ts ordering and tests; screens/projects.mjs entries; Sean shots). Reason: no worktree.

## Unicron gaps
Not assessed (no checkout to build in).

## Questions for Sean
None new. The blocker above is for the orchestrator.

## Not verified
Gate, unit tests, headless syDev.calls() checks, a11y, screenshots: none run.
