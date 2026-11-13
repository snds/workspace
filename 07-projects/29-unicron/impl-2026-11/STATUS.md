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
5. **App groundwork:** Warpcore done (`66b54f0`, local). Vale, Synapse and Lockdown resumed.
6. **Undrawn areas:** four first-draft briefs written. The cross-app critic's 27 findings are
   settled in [cross-app-decisions.md](cross-app-decisions.md). Five remaining critics, then four
   revisions, are running.
7. **Next:** the four app rebuilds in slices (drawn and undrawn screens), with screenshots sent to
   Sean as each undrawn screen is built; then review, pull requests, batons and the session record.

## Known limits of this session

- `snds/dsa` is not attached, so `pnpm ds:ratchet` cannot run here for Unicron, Vale and Lockdown.
  CI runs it on the pull requests.
- Unicron 1.0 is not released until Sean merges its pull request, so the app branches install a
  pre-release build pinned to a commit on the Unicron branch.
