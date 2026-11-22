# Synapse A3 (Projects: the list, a project, and Resume): BLOCKED, nothing built

Date: 2026-11-14. Agent: Claude Opus 5.5 (lane A subagent).

## Why
The lane worktree /home/user/wt/synapse-a does not exist. The setup step failed its precondition and created no worktrees and no wt/synapse-a branch. Checked on 2026-11-14:
- /home/user/synapse is on claude/keen-ritchie-q2hgb2 at 40c7ece.
- It still has staged, uncommitted work: brand/name-ledger.json (+7 lines, a ledger entry for app/src/components/HealthView.tsx).
- `git worktree list` shows only /home/user/synapse and /home/user/wt/synapse-updates. Branches: wt/landing, wt/updates.
- A1 (synapse-A1.md) is also blocked for the same reason, so lane A has no earlier slice to build on. B3 and C2 are blocked the same way.

The brief says to work only in the lane worktree and never touch the main checkout. Creating the worktree myself would override the setup step's open decision about that staged file. So I did not.

## Built
Nothing. No commits, no servers started, no screenshots saved, no files changed in any repo.

## Needed to unblock
1. Decide on the staged brand/name-ledger.json in /home/user/synapse: commit it to claude/keen-ritchie-q2hgb2, or drop it if stale.
2. Rerun the worktree setup step (wt/synapse-a, -b, -c from the F7 tip; npm ci in each app/).
3. Run lane A in order: A1, A2, then A3.

## Unicron gaps, questions for Sean
None new from this slice; nothing was examined beyond the blocker.

## Not verified
Everything in the A3 scope: the split, Y-17, Y-21, tests, GATE, shots.
