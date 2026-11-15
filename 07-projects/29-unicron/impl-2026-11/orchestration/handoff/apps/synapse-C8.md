# Synapse C8 hand-off (First run, blocked states, the place that isn't there, tray words): BLOCKED, nothing built

Slice: C8 (undrawn Y-34, Y-35; no drawn frames).
Date: 2026-11-14. Agent: Claude Opus 5.5, lane C subagent.

## Why
The lane worktree /home/user/wt/synapse-c does not exist. The setup step failed its precondition and created no worktrees.
- Checked 2026-11-14: `git worktree list` shows only /home/user/synapse (claude/keen-ritchie-q2hgb2, 40c7ece) and /home/user/wt/synapse-updates (detached at 64fe52c).
- Branches: claude/keen-ritchie-q2hgb2, main, wt/landing, wt/updates. There is no wt/synapse-c branch.
- /home/user/synapse still has a staged, uncommitted change: `M  brand/name-ledger.json` (a ledger entry for app/src/components/HealthView.tsx, which commit 9770930 removed, so it may be stale).
- This slice may work only in the lane worktree and must not touch the main checkout. Creating the worktree myself would settle the open question about that staged file, so I did not.
- Lane C's earlier slices are blocked the same way (synapse-C2.md to C7.md; there is no synapse-C1.md). C8 depends on C6 (the connect review it opens from "Connect {n} apps") and on C2 (settings store and Controls), so it could not be finished even with a worktree until those land.

## Needed to unblock
1. Decide what happens to the staged brand/name-ledger.json in /home/user/synapse: commit it to claude/keen-ritchie-q2hgb2, or drop it if stale.
2. Rerun the setup step so /home/user/wt/synapse-c exists on wt/synapse-c from the F7 tip, with `npm ci` in its app/.
3. Run lane C in order: C1, C2, ..., C6, then C7 and C8.

## Built
Nothing. No files changed, no commits, no servers started, no screenshots saved, no cargo build.

## Left out and why
Everything in the slice scope (first run at /welcome, Connect your agents, the three blocked states, PlaceView NOT FOUND, tray words in sy-service): no worktree to build in.

## Unicron gaps
None assessed (no code read against the pre-release in this run).

## Questions for Sean
- The staged brand/name-ledger.json in the main checkout: commit or drop?
- Standing: the tray's disabled Lock line (Y-01, question 7).

## Not verified
GATE, cargo fmt/test, headless, a11y, shots: none run.
