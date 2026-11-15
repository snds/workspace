# Synapse C6 hand-off: BLOCKED, nothing built

Slice: C6 (Personas and Agents; drawn 42:1888, 43:3137, 42:2021, 43:3393; undrawn Y-27, Y-28).
Date: 2026-11-14. Agent: Claude Opus 5.5, lane C subagent.

## Status
Not started, because the lane worktree does not exist.

- The setup step reported `precondition_failed` and created no worktrees. /home/user/synapse (claude/keen-ritchie-q2hgb2, HEAD 40c7ece) still has a staged, uncommitted change: `M  brand/name-ledger.json`, which adds a ledger entry for app/src/components/HealthView.tsx.
- Checked 2026-11-14: `git worktree list` shows only /home/user/synapse and /home/user/wt/synapse-updates. /home/user/wt/synapse-c and the branch wt/synapse-c do not exist. The only wt/* branches are wt/landing and wt/updates.
- This slice may work only in /home/user/wt/synapse-c and must not touch the main checkout. If I created the worktree myself, I would be deciding the open question about that staged file, so I did not.
- Lane C's earlier slices are blocked the same way. synapse-C2.md to C5.md each report this blocker, and there is no synapse-C1.md. C6 has no hard dependency on C1 to C5, but C4 owns the keep-tools switch and Disconnect all at /settings?section=agent-tools, and C6's TOOLS IN EVERY APP row links there. C8 also imports C6's connect review.

## Needed to unblock
1. Decide what happens to the staged brand/name-ledger.json in /home/user/synapse: commit it to claude/keen-ritchie-q2hgb2, or drop it if it is stale.
2. Rerun the setup step so it creates /home/user/wt/synapse-a, -b and -c from the F7 tip, then run npm ci in each app/.
3. Run lane C in order: C1 to C5, then C6.

## Built
Nothing: no commit, no screenshots, no gate run.

## Left out and why
All of C6, because there is no worktree. That covers:
- Personas: the list, the detail, New and Edit dialogs, and the phone detail.
- Agents: the list, the detail, the connect review, the hosted detail, the none-found state and the phone layout.
- hosted.ts and its tests, and the screens entries.

## Unicron gaps
None assessed, because no screen was built.

## Questions for Sean
None new. The blocker is an orchestration decision about the staged ledger file, not a design question.

## Not verified
Everything in the slice's Verify list.
