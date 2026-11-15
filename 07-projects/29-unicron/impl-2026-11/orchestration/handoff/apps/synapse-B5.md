# Synapse B5 (Search, command menu, keys list): blocked, nothing built

Date: 2026-11-14. Agent: Claude Opus 5.5 (workflow subagent).

## Status
Not started. The lane B worktree does not exist.

- The setup step failed with `precondition_failed` and created no worktrees.
- Checked on 2026-11-14: `/home/user/wt/synapse-b` is missing and so is branch `wt/synapse-b`. `git worktree list` shows only `/home/user/synapse` (`claude/keen-ritchie-q2hgb2` at `40c7ece`) and `/home/user/wt/synapse-updates` (detached at `64fe52c`).
- The brief says to work only in the lane worktree and never touch the main checkout. Creating the worktree would write to the main repo's git state, and the setup step stopped on purpose. So I built nothing, ran no gate, made no commit and saved no screenshots.
- Same cause as `synapse-B3.md` and `synapse-B4.md`.

## Cause (confirmed)
`/home/user/synapse` still has an uncommitted staged change: `brand/name-ledger.json` (a ledger entry for `app/src/components/HealthView.tsx`). I left it alone. Commit `9770930` removed HealthView, so the entry looks stale, but that is for the owner or orchestrator to decide.

## Needed to unblock
1. Decide on the staged `brand/name-ledger.json`: commit it to `claude/keen-ritchie-q2hgb2` or drop it.
2. Run the worktree setup step again so `/home/user/wt/synapse-b` exists on `wt/synapse-b`.
3. Run lane B in order: B1, B2, B3, B4, then B5.

## Built screen by screen
None.

## Left out and why
All of B5: the Search page (drawn Desktop / 11 Search 43:3753), its states (before typing, a kind chip, no results, loading, phone), rank.ts and its chip-count test, the command menu (Cmd+K) with its commands, and the completed KeysList. Reason: no worktree.

## Unicron gaps
Not assessed. Not checked yet: Highlight (#45), FilterChipGroup with counts and phone scrolling, and a form Dialog for the command menu.

## Questions for Sean
None new.

## Not verified
Nothing. No gate, unit tests, a11y or screenshots ran for B5.
