# Synapse A6 (Harnesses: checkers, gates and calibration): BLOCKED, nothing built

Date: 2026-11-14. Agent: Claude Opus 5.5 (lane A subagent).

## Why
The lane worktree /home/user/wt/synapse-a and branch wt/synapse-a do not exist. The worktree setup step failed with precondition_failed and created no worktrees.
- /home/user/synapse is on claude/keen-ritchie-q2hgb2 at 40c7ece (the F7 tip).
- It still has staged, uncommitted work: brand/name-ledger.json (+7 lines, an entry re-adding the deleted app/src/components/HealthView.tsx). F7's hand-off says that change is not its own and was left staged.
- Checked now: `git worktree list` shows only /home/user/synapse and /home/user/wt/synapse-updates; branches wt/landing and wt/updates only.

The brief says to work only in the lane worktree and never touch the main checkout. Creating the worktree myself would settle the setup step's open decision about that staged file, so I did not. A6 also continues A5 (Y-16), and A1 to A5 are all BLOCKED for the same reason (see synapse-A1.md to synapse-A5.md).

## Needed to unblock
1. Someone decides on the staged brand/name-ledger.json in /home/user/synapse: commit it if real, or drop it (it points at a deleted file, so it is likely stale).
2. Rerun the worktree step (wt/synapse-a, -b, -c from 40c7ece) and npm ci in each app/.
3. Run lane A in order A1 to A5, then A6.

## Built / screenshots / gate / Unicron gaps / questions
None. No files changed, no commits, no servers started, no screenshots. Not verified: everything in the A6 Verify list.
