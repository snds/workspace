# Synapse C5 hand-off: BLOCKED, nothing built

Slice: C5 (Import into this workspace, Y-24; New workspace, Y-25).
Date: 2026-11-14. Agent: Claude Opus 5.5, lane C subagent.

## Status
Not started. The lane worktree does not exist.

- The setup step reported `precondition_failed` and created no worktrees: /home/user/synapse (claude/keen-ritchie-q2hgb2, HEAD 40c7ece) still has a staged, uncommitted change to brand/name-ledger.json (`M  brand/name-ledger.json`, a ledger entry for app/src/components/HealthView.tsx).
- Checked 2026-11-14: `git worktree list` shows only /home/user/synapse and /home/user/wt/synapse-updates; /home/user/wt/synapse-c and branch wt/synapse-c are absent.
- This slice may work only in /home/user/wt/synapse-c and must not touch the main checkout. Creating the worktree myself would override the open decision on that staged file, so I did not.
- Lane C's earlier slices are blocked the same way: synapse-C2.md, -C3.md and -C4.md report this blocker, and no synapse-C1.md exists. C5 builds on C1 (Imports, the /import?new=1 Step 0 that reaches /merge?path=) and on C2's Settings frame, so it cannot run before them.

## Needed to unblock
1. Decide on the staged brand/name-ledger.json in /home/user/synapse: commit it to claude/keen-ritchie-q2hgb2, or drop it if stale.
2. Rerun the setup step to create /home/user/wt/synapse-a, -b, -c from the F7 tip, and run npm ci in each app/.
3. Run lane C in order: C1, C2, C3, C4, then C5.

## Built
Nothing. No commit, no screenshots, no gate run.

## Left out and why
All of C5 (Merge: plan, choice sheet, plan failed, nothing to bring in, apply failed, Discard changes?; New workspace: seven steps, review, missing field, phone step, scorecard). Reason: no worktree.

## Unicron gaps
None assessed; no screen was built.

## Questions for Sean
None new. The blocker is an orchestration decision (the staged ledger file), not a design question.

## Not verified
Everything in the slice's Verify list: the gate, merge.test.ts, create.test.ts, the Step 0 route test, the headless syDev.calls() checks, the SCREENS entries and the --sean shots.
