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
4. **Unicron round 2: built; merge run going** (`scratchpad/tools/u2-post.js`, run `wf_35bc3a30-1cd`).
   All nine areas are done in their worktrees with their own gates green: foundation (swatches,
   plain-CSS sheet, edges, icons), primitives, overlays, security (incl. QR code with
   `qrcode-generator` 2.0.4 pinned), data-a, data-b, chat, shell chrome and shell frame (four
   width classes, phone chrome with scroll-minimize, sidebar and top-bar shells, SettingsFrame,
   ContextPanel). The merge run: merge, the 5.1c late additions in two lanes, six reviewers,
   fixes, docs and changeset, a clean-copy consumer test under strict CSP, pre-release 2.
   **Late additions:** the revised briefs asked for 31 more things; merged into 20 parts as
   [contract 5.1c](unicron-contract.md#51c-round-2-late-additions-the-revised-briefs-new-asks),
   built in two lanes after the round-2 merge and before its reviewers.
   Pull request: [snds/unicron#96](https://github.com/snds/unicron/pull/96), opened early so CI
   (including the DSA ratchet) checks each push; it says "Do not merge yet".
5. **App groundwork: done** for all four (local commits). Each repo has a one-command screenshot
   harness of its real screens and a "before" set in `scratchpad/shots/before/<app>/`.
6. **Undrawn areas: done.** Four briefs, each critiqued from the system and product side and
   revised against [cross-app-decisions.md](cross-app-decisions.md). Every finding has a line in
   each brief's section 8.
7. **App rebuild plans: done** for all four (a planner, then a plan checker that corrected the
   draft). Plans are saved in `scratchpad/plans-<app>.json`; run ids and exact args in
   `scratchpad/tools/app-runs.json`.

   | App | Foundation steps | Lanes | Lane slices | Checker fixes |
   |---|---|---|---|---|
   | Warpcore | 7 | tasks and spend; chat workspace; docs and settings | 16 | 12 gaps, 11 overlaps |
   | Vale | 9 | mail and search; calendar and contacts; notes and settings | 23 | 16 gaps, 15 overlaps |
   | Lockdown | 6 | vault; screens; edges (requests, devices, extension, codes, sharing) | 24 | 19 gaps, 14 overlaps |
   | Synapse | 7 | checks and projects; knowledge and graph; workspaces and settings | 21 | 24 gaps, 13 overlaps |

   Warpcore's and Vale's first steps (test and screenshot tooling, no Unicron change) are running
   now; every other step waits for pre-release 2. Lockdown's plan includes its browser extension
   (its brief, question 13: "Designed").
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
