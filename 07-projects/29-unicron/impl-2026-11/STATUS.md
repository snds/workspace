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

## State (2026-11-14, 14:25 UTC): resumed

**Resumed at 14:25 UTC on 2026-11-14:** Sean reset the usage limits and said to resume. All four runs were resumed from their journals with the args in `orchestration/tools/app-runs.json` (Warpcore F2, Lockdown found-1 and Synapse F2 carry a note to finish the cut-off work in the working tree). The script now stops a run when a step fails, instead of going on. The account of the stop below is kept for the record.

**15:25 UTC: [unicron#96](https://github.com/snds/unicron/pull/96) was merged** (by Sean). The release workflow now versions and publishes 1.0.0. The apps keep the vendored pre-release 2 until the 1.0.0 release files exist; then each swaps to the release URLs and deletes `vendor/unicron/` (apps-contract section 7). Any further Unicron change needs a fresh branch from `main` and a new pull request.

### The stop (11:50 to 14:20 UTC)

**The four app rebuilds stopped at about 11:50 UTC on 2026-11-14.** Every agent failed with "You've
hit your monthly spend limit · your Fable limit resets Nov 20, 11pm (UTC). Switch to another model
to continue." The session had cost about $1,582 by then. Nothing was lost, and nothing is running.
**Continuing needs Sean's decision** (wait for the reset, raise the limit, or run the rest on
another model); the orchestrator did not switch models by itself, because that is his money.

### Where each piece stands

| Piece | State | Where |
|---|---|---|
| Unicron 1.0 | **Built, CI green, ready for review** | [unicron#96](https://github.com/snds/unicron/pull/96) at `ce4c4dc` |
| Pre-release 2 | Packed from `ce4c4dc` | vendored in Vale (`vendor/unicron/`) and Synapse (`app/vendor/unicron/`); re-pack with `orchestration/tools/pack-prerelease.sh 2` |
| Vale | Rebuild run done (2026-11-15): all lanes merged, reviewed and fixed twice, pushed (`e2e14f5`). Open: Unicron gaps (listed in `vale-fixes.md`), medium-width pictures, 13+ questions for Sean | [Vale#79](https://github.com/snds/Vale/pull/79) merged by Sean 2026-11-15 14:08 UTC |
| Synapse | Rebuild done (2026-11-15): three fix passes pushed (`e7a7535`); every screen on the new frames. Open: the ink block (Q22), New skill needs a backend call (gap 6), inner content of older flows (Projects work and asks, import steps, graph legend), Unicron gaps 9 to 11 | [synapse#112](https://github.com/snds/synapse/pull/112) merged by Sean 2026-11-15 14:01 UTC |
| Warpcore | Rebuild done (2026-11-15): lanes, three-lens review and two fix passes pushed (`c9e6eba`); CI green at `0bb103b`. Open: does Send count against one primary per screen; Unicron gaps (phone row strip, hidden wordmark) | [warpcore#4](https://github.com/snds/warpcore/pull/4) merged by Sean 2026-11-15 16:54 UTC |
| Lockdown | Rebuild done (2026-11-15): lanes, three-lens review and two fix passes pushed (`78e6447`); CI fixes for focus checks, the code test and a ratchet look-alike. Open: Unicron gaps 2, 19, 20 (tree count names, FilterChip open fill, AdaptiveMenu portal) | [lockdown#63](https://github.com/snds/lockdown/pull/63) merged by Sean 2026-11-15 18:02 UTC |
| No app screen is redesigned yet | The stopped steps were all re-skins; the redesigned screens (drawn and undrawn) come in the later foundation steps and the lanes | plans in [orchestration/plans/](orchestration/plans/) |

The partial work also still sits in the working trees of `/home/user/warpcore` and
`/home/user/lockdown` in the cloud container, if that container still exists. The patches are the
durable copy: each was made with `git add -A && git diff --cached --binary` on the base commit
named above, and applies with `git apply --index <patch>` on that commit. A third small patch,
`synapse-F2.patch`, holds two new files the next Synapse step had just written.

### How to resume

1. Decide the model and budget. To run the agents on another model, add `model: '<name>'` to the
   `agent()` options in `orchestration/tools/app-rebuild.js`, or switch the session's model.
2. Copy `orchestration/tools/` and `orchestration/handoff/` back to a scratch folder and replace
   the old scratchpad prefix (see [orchestration/README.md](orchestration/README.md)). Put the two
   pre-release tarballs in `<scratch>/prerelease/`.
3. In a fresh session the workflow journals are gone, so the runs cannot replay from cache. Start
   each app with `app-rebuild.js` and its args from `tools/app-runs.json`, and give the planner the
   saved plan in `orchestration/plans/plans-<app>.json` to reuse (do not re-plan). Skip the slices
   already pushed: Warpcore F1; Vale f0 and f1; Synapse F1.
4. For Warpcore F2 and Lockdown found-1, apply the patch first and tell the slice's agent to
   review and finish the uncommitted work it finds, not to start again.
5. In the same session (journals still on disk), resume each run with its id and exact args:
   warpcore `wf_415e6e2f-683`, vale `wf_2180e12d-7c4`, synapse `wf_42b14146-b7b`, lockdown
   `wf_0327cb42-941`.

### Before the stop

0. Everything is pushed on `claude/keen-ritchie-q2hgb2` in all six repos, and the build scripts,
   app plans and hand-offs are backed up in [orchestration/](orchestration/README.md). The
   container restarted three times on 2026-11-14 (about 01:00, 02:45 and 14:17 UTC); the working
   trees survived each time.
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

## Releases and auto-update (asked by Sean, 2026-11-14 17:50 UTC)

Sean asked that each updated release reaches the releases repo, so apps that update themselves get it.
Publishing runs in each app's CI **on a push to `main` only**, so nothing publishes until each pull request is merged. This session cannot merge or write to `snds/releases`. At hand-back, check each feed after its merge:

| App | Feed | Published by | Needs |
|---|---|---|---|
| Vale | `vale-main` on snds/releases | `release-main` job in `ci.yml` (snds/app-updates kit) | `RELEASES_TOKEN` and the two Tauri signing secrets; a dry run without them |
| Warpcore | `warpcore-main` on snds/releases (`latest.json`) | `images` job in `ci.yml` | `RELEASES_TOKEN` |
| Lockdown | `main-build` on snds/lockdown itself | `main-channel` job in `release.yml` | the repo's own token |
| Synapse | none by design: it updates from the Mac's own rebuild (D198) | no job | nothing |
| Unicron | GitHub release files (the apps' install URLs) | `release.yml` on `main` | **not released yet (17:55 UTC):** merging #96 only refreshed the version pull request, [unicron#92](https://github.com/snds/unicron/pull/92) "Version Packages". Sean merges #92, then the tag, release files and npm publish run. Merge #97 first if it should be in 1.0.0 |

**18:10 UTC: Sean asked for one release and update flow in every app, built by a separate set of agents.** Run `wf_5431d7d8-278` (`orchestration/tools/unified-updates.js`, no args): one audit writes `scratchpad/handoff/updates/contract.md`, then one builder and one reviewer per app work in `/home/user/wt/<app>-updates` on local branch `wt/updates`. Nothing is pushed by them. The orchestrator cherry-picks each app's commits onto `claude/keen-ritchie-q2hgb2` between rebuild steps, pushes, and watches CI. It follows the agreed plan in `07-projects/19-workspace-brain/notes/unified-updates-proposal_2026-11-07.md`.

**19:05 UTC: the monthly spend limit on the Fable model stopped every agent again.** Sean switched the session to Opus 5.5 at about 19:10 UTC and said to use only Opus from now on. The cut-off work of each app is saved in `orchestration/wip/` (`warpcore-F5`, `vale-f8-writing`, `synapse-F5`, `lockdown-found-3-places`), and all four rebuilds were resumed on Opus at 19:15 UTC with a note on the cut-off step (`orchestration/tools/app-runs.json`). Lockdown's note also carries the two red CI items (the spread prop and the three web-vault browser tests). The update-flow run was resumed so only its two missing reviewers (Synapse, Lockdown) run. Workflow agents take the session's model, so no script names a model.

**19:25 UTC: the shared release and update flow is built and reviewed for all four apps** (run `wf_5431d7d8-278`; contract and per-app notes in [orchestration/handoff/updates/](orchestration/handoff/updates/)). Every app pins the update kit at `snds/app-updates` commit `2a2a63f`; open web pages learn of a new build and reload only at a safe moment. Warpcore (`4935bf3`) and Lockdown (`9131998`) carry the commits and are pushed. Vale and Synapse have staged work from the rebuild in their checkouts, so their update commits (local branch `wt/updates` in `/home/user/wt/<app>-updates`) are cherry-picked after their current step commits.

Questions for Sean from the update-flow audit:
1. Lockdown's feed: (a) recommended: manifest on lockdown-main in snds/releases, the by-hand download page stays on snds/lockdown, main-build kept as the bridge; (b) move everything including the page and accept that the shared RELEASES_TOKEN can change what people download by hand; or (c) leave Lockdown on its own repo as a written exception and only mirror?
2. Vale's gateway feed: may it move from gateway-main on snds/Vale (ADR-0077 chose that so it needs no stored secret) to vale-gateway-main on snds/releases, with the old one kept as the bridge?
3. Synapse on Windows: start a Windows-only sy-main now (needs Synapse's key, RELEASES_TOKEN and paid Windows minutes), or wait with the Mac as D198 says?
4. Will you tag snds/app-updates commit 2a2a63f as v0.2.0? The kit's README tells apps to pin that tag and it does not exist; until then every app pins the commit.
5. The web 'new version ready' check is the same small module in Warpcore, Vale and Lockdown's web vault. Should it live once in Unicron beside UpdateStatusRow, or stay a copy in each app?
6. Quiet reload: may an open web page reload by itself when the tab has been hidden for a minute or idle for five and nothing is unsaved (Lockdown: only when locked), or should a page only ever offer Reload?
7. Is RELEASES_TOKEN set on snds/lockdown? It could not be read from here; lockdown-main is not published yet.

**20:10 UTC: Sean asked to be told when Warpcore can be updated through its web app, to try the new UI on his phone.** The path already works on `main`: a merge publishes images and `latest.json` on `warpcore-main`, and Settings → Updates on his server offers **Update to {version}** (owners only). The branch has no by-hand changes, so no paste command is needed. Tell him when the Warpcore rebuild run finishes with CI green on [warpcore#2](https://github.com/snds/warpcore/pull/2); he merges, then updates from Settings.

**21:25 UTC: Warpcore F6 (phone chrome) was not committed**: it put the first download at 356.8 KB, over the 354.5 KB budget, and the agent could not edit the budget file. Sean chose to raise it: `613c97a` sets 367.5 KB with a `Perf-budget-raised:` line. F6's work is still uncommitted in `/home/user/warpcore` under F7, so F7's commit will carry both. Sean merged warpcore#2 (20:13), updated his server by hand, and opened [warpcore#3](https://github.com/snds/warpcore/pull/3) items: the Updates row redesign (`50fcbd0`, `c7454ef`) and a phone chat scrolling fix (agent running in `/home/user/wt/warpcore-chat-scroll`).

**23:35 UTC: Warpcore's run was stopped and its foundation committed by hand.** F6 and F7 were built but not committed (a second budget, total JS, was 1.4 KB over). The run then went on to lane setup, which refused a dirty tree, and 15 lane steps came back BLOCKED. Sean chose to raise total JS to 2319.5 KB. `a6967b7` commits F6 and F7 together with that raise. Before the lanes restart, one agent in `/home/user/wt/warpcore-chat-scroll` lands the phone chat-scroll fix on top of it and fixes the offline-to-Spend bug that `notices.e2e.ts:211` catches. `app-rebuild.js` now stops a run on an uncommitted step, a failed lane setup, or a blocked lane step, and takes `setupNote` and `acceptUncommitted` args. To restart Warpcore: resume `wf_415e6e2f-683` with its args plus `acceptUncommitted: ["F6","F7"]` and a `setupNote` saying the foundation is committed at the branch tip.

## Waiting on Sean (does not block the build)

1. **Lockdown: a new SQLite advisory.** `cargo-deny` on
   [lockdown#62](https://github.com/snds/lockdown/pull/62#issuecomment-6870715997) fails for
   RUSTSEC-2026-0459: `libsqlite3-sys 0.38.2` bundles a SQLite older than 3.54.0. The fix is
   `rusqlite 0.41`, a change to the vault's storage engine that `cargo-vet` must also accept. It
   came from outside this work (`main` would fail the same way today). **Sean said to fix it
   (17:36 UTC): done in `33c89ed`** (rusqlite 0.41.1, bundled SQLite 3.54.1; the two existing
   exemptions moved to the new versions). Watch CI on that commit.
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
