---
title: Unicron 2026-11 build — live status
type: status
status: Active
date: 2026-11-13
related_projects: [29-unicron, 24-vale, 26-synapse, 28-lockdown, 32-warpcore]
---

# Live status — Unicron 1.0 and the four app rebuilds

_Kept current by the orchestrating session (Claude · Claude Code · cloud). Newest state first.
If the session is lost, a new agent picks up from here._

## Where everything is

| Thing | Place |
|---|---|
| Sean's decisions | [design-direction-2026-11.md](../design-direction-2026-11.md) |
| What was read out of Figma and the docs | this folder: `figma-tokens.*`, `figma-components.md`, `rules.md` |
| The code maps and per-app plans | `unicron-repo-map.md`, `app-vale.md`, `app-warpcore.md`, `app-lockdown.md`, `app-synapse.md` |
| The two contracts every build agent follows | [unicron-contract.md](unicron-contract.md), [apps-contract.md](apps-contract.md) |
| Branch in every repo | `claude/keen-ritchie-q2hgb2` (Unicron agents use `wt/<area>` worktree branches, local only) |

## State (2026-11-13, late evening UTC)

1. **Discovery: done.** Seven agents. All files above are committed.
2. **A usage limit stopped nine agents at about 21:00 UTC.** Sean turned on usage credits and the
   session moved to Claude Opus 5.5. Everything finished before the stop was kept.
3. **Unicron round 1: done** (local `5a7b148`, not pushed). Tokens and the 8 themes, type and
   styles, Carbon icons and the codemod, core controls. Merged, three reviewers, 17 findings, all
   fixed. 486 unit tests, 31 codemod tests and 71 browser checks pass. All 164 sampled colors match
   Figma in the 8 modes. 249 contrast misses from Figma's own values are kept as named exceptions
   for Sean. Pre-release `1.0.0-pre.1` packed.
4. **Unicron round 2: building** in eight worktrees, as three parallel runs
   (`scratchpad/tools/u2-build-a.js` shell chrome → frame and chat; `-b.js` primitives, overlays,
   data-a; `-c.js` foundation, security, data-b). Then `u2-post.js`: merge, six reviewers, fixes,
   docs and the changeset, a clean-copy verify, and pre-release `1.0.0-pre.2` for the apps. Scope:
   contract sections 5.1, 5.1a and 5.1b.
   **Late additions:** the revised briefs asked for 31 more things; merged into 20 parts as
   [contract 5.1c](unicron-contract.md#51c-round-2-late-additions-the-revised-briefs-new-asks),
   built in two lanes after the round-2 merge and before its reviewers.
   Pull request: [snds/unicron#96](https://github.com/snds/unicron/pull/96), opened early so CI
   (including the DSA ratchet) checks each push; it says "Do not merge yet".
5. **App groundwork: done** for all four (local commits; Lockdown's last pass finishing). Each
   repo has a one-command screenshot harness of its real screens.
6. **Undrawn areas: done.** Four briefs, each critiqued from the system and product side and
   revised against [cross-app-decisions.md](cross-app-decisions.md). Every finding has a line in
   each brief's section 8.
7. **App rebuild plans: running** for all four (plan, then a plan critic; no code changes). The
   build resumes the same runs with pre-release 2; run ids and exact args are in
   `scratchpad/tools/app-runs.json` (warpcore `wf_415e6e2f-683`, vale `wf_2180e12d-7c4`, synapse
   `wf_42b14146-b7b`, lockdown `wf_0327cb42-941`). Lockdown's run carries a note that its browser
   extension is in scope (its brief, question 13: "Designed").
8. **Next:** pre-release 2, then the four app rebuilds (foundation, parallel lanes, merge, three
   reviewers, fixes, a re-check), with screenshots sent to Sean as screens are built; then pull
   requests, batons and the session record.
9. **Disk:** the session's disk had 1.8 GB left at 23:05 UTC. Synapse's Rust build cache (9.9 GB)
   and round 1's review copies were deleted; Synapse's agents skip `cargo` unless Rust changes.

## Known limits of this session

- `snds/dsa` is not attached, so `pnpm ds:ratchet` cannot run here for Unicron, Vale and Lockdown.
  CI runs it on the pull requests.
- Unicron 1.0 is not released until Sean merges its pull request, so the app branches install a
  pre-release build pinned to a commit on the Unicron branch.
