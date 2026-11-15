# synapse-A5 — Harnesses: list, detail and runs — BLOCKED, nothing built

Status: not started. No code changed, no commit, no screenshots, no server started.

Why: the lane worktree /home/user/wt/synapse-a and branch wt/synapse-a do not exist.
The worktree setup step failed with precondition_failed: /home/user/synapse
(branch claude/keen-ritchie-q2hgb2, HEAD 40c7ece) has a staged, uncommitted change to
brand/name-ledger.json (7 added lines, a ledger entry for app/src/components/HealthView.tsx).
The brief says to work only in the lane worktree and never touch the main checkout, so I did
not create the worktree myself, commit, stash or discard that change. Lane A slices A1 to A4
(which A5 builds on) also have no worktree, so they have not run either.

Checked on 2026-11-14: `git worktree list` shows only /home/user/synapse and
/home/user/wt/synapse-updates; branches wt/landing and wt/updates only.

To unblock:
1. Decide on brand/name-ledger.json in /home/user/synapse: commit it to
   claude/keen-ritchie-q2hgb2 if it is real F-slice output, or drop it if it is a stale generated file.
2. Rerun the worktree step (synapse-a, -b, -c from the F7 tip) and npm ci in each app/.
3. Run lane A in order A1 to A4, then rerun A5.
