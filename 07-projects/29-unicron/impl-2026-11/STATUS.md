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

## State (2026-11-14, 10:40 UTC)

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
4. **Unicron 1.0: built** (`ce4c4dc`, pushed; CI green; [unicron#96](https://github.com/snds/unicron/pull/96)
   is ready for Sean's review, and merging it starts the release). Round 1, round 2 (nine areas),
   the 20 late parts of [5.1c](unicron-contract.md#51c-round-2-late-additions-the-revised-briefs-new-asks),
   six independent reviewers (24 must-fix and 43 should-fix, all fixed), docs and the migration
   guide, the changeset, and a clean-copy consumer test under a strict CSP (no must-fix). 1,475
   unit tests and 557 browser checks. Not checked anywhere: WebKit, Firefox, real devices.
   **Pre-release 2** is in `scratchpad/prerelease/` and `/home/user/unicron/prerelease/`
   (`unicron-ui-1.0.0-pre.2.tgz` sha256 `46679046…`, `unicron-tokens-1.0.0-pre.2.tgz` sha256
   `7f6591f5…`), packed from `ce4c4dc` by `scratchpad/tools/pack-prerelease.sh 2`.
   The questions for Sean are merged in [unicron-questions-for-sean.md](unicron-questions-for-sean.md) (115).
5. **App groundwork: done** for all four (local commits). Each repo has a one-command screenshot
   harness of its real screens and a "before" set in `scratchpad/shots/before/<app>/`.
6. **Undrawn areas: done.** Four briefs, each critiqued from the system and product side and
   revised against [cross-app-decisions.md](cross-app-decisions.md). Every finding has a line in
   each brief's section 8.
7. **App rebuilds: running since 10:30 UTC on 2026-11-14**, one `app-rebuild.js` run per app,
   resumed from its plan (run ids and exact args in `scratchpad/tools/app-runs.json`, backed up in
   [orchestration/tools/](orchestration/README.md)): foundation steps one after another in the main
   checkout, then three lanes in worktrees, a merge, three reviewers, fixes and a re-check.

   | App | Run | Foundation steps | Lanes | Lane slices | Started at |
   |---|---|---|---|---|---|
   | Warpcore | `wf_415e6e2f-683` | 7 (F1 done) | tasks and spend; chat workspace; docs and settings | 16 | F2 |
   | Vale | `wf_2180e12d-7c4` | 9 (f0 done) | mail and search; calendar and contacts; notes and settings | 23 | f1-theme |
   | Lockdown | `wf_0327cb42-941` | 6 | vault; screens; edges (requests, devices, extension, codes, sharing) | 24 | found-1-unicron |
   | Synapse | `wf_42b14146-b7b` | 7 | checks and projects; knowledge and graph; workspaces and settings | 21 | F1 |

   Plans are in `scratchpad/plans-<app>.json` (backed up in orchestration/plans/). Screenshots for
   Sean land in `scratchpad/shots/built/<app>/<drawn|undrawn>/`; `tools/watch-shots.sh` tells the
   orchestrator when new ones exist, and sent files are listed in `shots/sent/list.txt`.
8. **Next:** watch the four runs (a restart kills them: resume each with its run id and exact
   args); push each app's branch as steps finish; send Sean screenshots; then the cross-app
   review, pull request descriptions, batons and the session record.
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
