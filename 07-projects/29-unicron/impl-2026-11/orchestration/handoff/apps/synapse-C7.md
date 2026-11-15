# Synapse C7 hand-off (Settings: You and this device): BLOCKED, nothing built

Slice: C7 (undrawn Y-31, Y-33; no drawn frames).
Date: 2026-11-14. Agent: Claude Opus 5.5, lane C subagent.

## Why
The lane worktree /home/user/wt/synapse-c does not exist. The setup step failed its precondition and created no worktrees.
- Checked 2026-11-14: `git worktree list` shows only /home/user/synapse (claude/keen-ritchie-q2hgb2, 40c7ece) and /home/user/wt/synapse-updates (detached at 64fe52c).
- The wt/* branches are wt/landing and wt/updates only. There is no wt/synapse-c branch.
- /home/user/synapse still has a staged, uncommitted change: `M  brand/name-ledger.json`.
- This slice may work only in the lane worktree and must not touch the main checkout. Creating the worktree myself would settle the open question about that staged file, so I did not.
- Lane C's earlier slices are blocked the same way: synapse-C2.md to C6.md report this blocker, and there is no synapse-C1.md. C7 does not depend on C3 to C6. It does depend on C2, because C2 owns the Settings frame, SETTINGS_SECTIONS and Controls.tsx, and C7 fills sections inside that frame.

## Needed to unblock
1. Decide what happens to the staged brand/name-ledger.json in /home/user/synapse: commit it to claude/keen-ritchie-q2hgb2, or drop it if it is stale.
2. Rerun the setup step so it creates /home/user/wt/synapse-a, -b and -c from the F7 tip, then run npm ci in each app/.
3. Run lane C in order: C1, then C2, then C7. C3 to C6 can run before or after C7.

## Built
Nothing. No files changed, no commits, no servers started, no screenshots saved, no gate run.

## Left out and why
All of C7, because there is no worktree. That covers these sections: Profile, Region and language, Appearance, Notifications, Device and security, and About. It also covers the new "Settings: About with an update" entry with its lane-c.ts case, and the seven Sean pictures under settings--*.

## Unicron gaps
None assessed, because no screen was built.

## Questions for Sean
None new. The blocker is an orchestration decision, not a design question.

## Not verified
Everything in the slice's Verify list: the gate, region.test.ts, prefs.test.ts, updates.test.ts, the kept and new SCREENS entries, and the screenshots.
