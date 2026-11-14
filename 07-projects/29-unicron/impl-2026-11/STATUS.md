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

## State (2026-11-14, 06:25 UTC)

0. **If this session is lost, start here.** Everything is pushed on `claude/keen-ritchie-q2hgb2`
   in all six repos, and the build scripts, app plans and hand-offs are backed up in
   [orchestration/](orchestration/README.md). Pull requests (all say "Do not merge yet"):
   [unicron#96](https://github.com/snds/unicron/pull/96),
   [warpcore#2](https://github.com/snds/warpcore/pull/2),
   [Vale#79](https://github.com/snds/Vale/pull/79),
   [lockdown#62](https://github.com/snds/lockdown/pull/62),
   [synapse#112](https://github.com/snds/synapse/pull/112).
   The container restarted twice on 2026-11-14 (about 01:00 and 02:45 UTC); each time the Unicron
   merge run was resumed from its journal (`u2-post.js`, run `wf_782c53dd-9a4`) with a note that
   told the cut-off step to keep the uncommitted work it found.
1. **Discovery: done.** Seven agents. All files above are committed.
2. **A usage limit stopped nine agents at about 21:00 UTC on 2026-11-13.** Sean turned on usage
   credits. Everything finished before the stop was kept.
3. **Unicron round 1: done** (local `5a7b148`, not pushed). Tokens and the 8 themes, type and
   styles, Carbon icons and the codemod, core controls. Merged, three reviewers, 17 findings, all
   fixed. 486 unit tests, 31 codemod tests and 71 browser checks pass. All 164 sampled colors match
   Figma in the 8 modes. 249 contrast misses from Figma's own values are kept as named exceptions
   for Sean. Pre-release `1.0.0-pre.1` packed.
4. **Unicron round 2: merged, reviewed, fixes under way** (`u2-post.js`, run `wf_782c53dd-9a4`).
   All nine areas and the 20 late parts of 5.1c are merged and pushed (`2e1b8cb`, CI green
   including the DSA ratchet). Six independent reviewers finished at 05:44 UTC on 2026-11-14:
   **24 must-fix, 43 should-fix, 18 notes.** The worst: Composer's Stop and Cancel buttons could
   send the draft; stone scrims at half the drawn strength; no focus ring on Chip's buttons and on
   toasts; the Toaster injects a style tag (breaks Lockdown's strict CSP); four shell behaviours
   (the detail row's fill slot, the scroll-minimize trade, no way back at medium width in the
   top-bar shell, the side panel as a sheet); rows 1 px off the 4 px grid when they hold a Badge or
   Kbd. Now: the must-fix pass, then should-fix, docs and changeset, a clean-copy consumer test
   under strict CSP, pre-release 2.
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

## Waiting on Sean (does not block the build)

1. **Lockdown: a new SQLite advisory.** `cargo-deny` on
   [lockdown#62](https://github.com/snds/lockdown/pull/62#issuecomment-6870715997) fails for
   RUSTSEC-2026-0459: `libsqlite3-sys 0.38.2` bundles a SQLite older than 3.54.0. The fix is
   `rusqlite 0.41`, a change to the vault's storage engine that `cargo-vet` must also accept. It
   came from outside this work (`main` would fail the same way today), so it was reported, not
   changed. That one check stays red until the upgrade lands.
2. The design questions: 8 in [cross-app-decisions.md](cross-app-decisions.md#questions-for-sean),
   the lists in each `app-<name>-undrawn.md` section 6, and the merged Unicron list that the docs
   step writes (`unicron-questions-for-sean.md`).

## CI on the five pull requests (2026-11-14, 03:20 UTC)

| Pull request | First result | What was done |
|---|---|---|
| [unicron#96](https://github.com/snds/unicron/pull/96) | ratchet: 2 look-alikes in the playground | fixed in `1ea6e81` (a local `Chip` renamed; the run-trace view restructured) |
| [synapse#112](https://github.com/snds/synapse/pull/112) | name ledger: plan 17 not recorded | fixed in `e847fc8` |
| [lockdown#62](https://github.com/snds/lockdown/pull/62) | 11 jobs: a new Rust lint; 1 job: the advisory above | lint fixed in `b901b4b`; advisory reported |
| [warpcore#2](https://github.com/snds/warpcore/pull/2), [Vale#79](https://github.com/snds/Vale/pull/79) | running | none needed yet |

## Known limits of this session

- `snds/dsa` is not attached, so `pnpm ds:ratchet` cannot run here for Unicron, Vale and Lockdown.
  CI runs it on the pull requests.
- Unicron 1.0 is not released until Sean merges its pull request, so the app branches install a
  pre-release build pinned to a commit on the Unicron branch.
