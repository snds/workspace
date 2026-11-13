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

## State (2026-11-13, evening UTC)

1. **Discovery: done.** Seven agents. All files above are committed.
2. **Unicron round 1 (foundation): running.** Three worktrees: tokens and the 8 themes; type,
   styles and the playground shell; Carbon icons and the codemod. Then merge, three reviewers, fixes.
   A fourth agent restyles the core controls (Button, Float Button, Switch, Checkbox, Badge).
3. **App groundwork: running.** One agent per app: checks, a screenshot harness, baseline shots,
   and the bump to `@unicron/ui` 0.24.0 / tokens 0.16.0 where the app is behind.
4. **Undrawn areas: design running.** Sean asked (2026-11-13) that areas outside the Figma
   redesign be redesigned too. One design agent per app writes `app-<name>-undrawn.md`, checked by
   two critics.
5. **Next:** Unicron round 2 (all components and the shells), then the app rebuilds in slices,
   then review, pull requests, batons and the session record.

## Known limits of this session

- `snds/dsa` is not attached, so `pnpm ds:ratchet` cannot run here for Unicron, Vale and Lockdown.
  CI runs it on the pull requests.
- Unicron 1.0 is not released until Sean merges its pull request, so the app branches install a
  pre-release build pinned to a commit on the Unicron branch.
