---
title: Synapse and updates — autonomous build plan
date: 2026-11-08
status: approved by Sean 2026-11-08 ("Can you do the same? … run through as much of the work in the tracker as possible before you're blocked by me")
related:
  - "[[unified-updates-proposal_2026-11-07]]"
---

# Synapse and updates — autonomous build plan (2026-11-08)

_Asked by Sean on 2026-11-08, after the media player's plan (snds/media-player,
`product/06-autonomous-build-plan.md`): the same multi-lane setup, working through every item on the
[Synapse tracker](https://claude.ai/artifact/CzVLy4QuUmCKgTPCDCziSB) that doesn't need him. Written by
Claude Opus 5.5 · Claude Code · cloud._

## The answer first

**Four lanes of agents work in parallel, each on its own branch, one item (a "slice") at a time.**
Claude coordinates: it reviews every slice, merges it once CI is green and it has no conflicts, updates
the tracker, and starts the lane's next slice. Sean isn't asked along the way. Anything that truly
needs him is **parked** below with one line on why, and the lane moves on.

**How to stop it:** say "stop the lanes". Each agent finishes or drops its slice; nothing more merges.

## How work gets to `main`

Standing approval (Sean, 2026-11-08: "merge … when green", "merge any other items once they are green
and free of merge conflicts", and this plan): commit, push lane branches, open pull requests, and merge
them after the checks below. It doesn't cover tags, releases outside Unicron's Version Packages, store
submissions, money, or anything only Sean's machines can do.

1. **One slice, one branch, one pull request.** Lane branches are `lane/<lane>/<slice>`, cut from the
   latest `main`, in their own worktree when a repo has two lanes.
2. **The lane agent proves its slice:** the repo's own fast checks (fmt, clippy, tests, the page's tests,
   build, ratchet, name ledger), then a PR with what it ran and what only a Mac or a person can test.
3. **Claude reviews it:** reads the diff, reruns what matters, confirms CI is green.
4. **Claude merges (squash), updates the tracker, starts the next slice.** A red slice goes back to its
   lane with the failure. Nothing is reported as passed that wasn't seen passing; Mac-only behaviour
   stays marked "first run on Sean's Mac".

## Rules every lane agent gets

- Plain-language docs and PR bodies; decisions recorded in the repo's own way (Synapse: a `D###` row).
- Synapse's name ledger: no product name as a literal in identifiers or strings.
- Unicron components and tokens only; no hard-coded colours, spacing or radii.
- No secrets read or printed; no access weakened to make something work (stop and report instead).
- Disk is shared (one container): Synapse lanes share one Cargo target folder
  (`CARGO_TARGET_DIR=/home/user/synapse/target`), builds wait on its lock, and every lane runs
  `cargo clean` only for folders it owns.

## The lanes

### Lane A — Synapse personas and access (Stage 4)
1. Answering "ask first" prompts in the app (B). _In progress._
2. Item 6: secure storage, the access process as a signed bundle (code and tests; the keychain run is
   Sean's Mac).
3. Item 7's rest: SSH keys, pinning, refresh on the new storage.
4. Item 8's rest: commit identity, `sy ssh`, `sy run`, `sy as`, `sy explain`.
5. Item 10's rest: add, reconnect and remove in Identities.
6. Item 11's rest: app configs in install and uninstall.

### Lane B — Synapse surfaces and placement (Stage 4)
1. Item 13's rest: the hosted-surfaces checklist and project `.mcp.json` files.
2. Item 14: persona-aware placement.
3. Item 16: the Integrations screen, with externals.
4. Item 15: sealed facts (the persona store, sealed slots, the write guard).

### Lane C — The update service in the apps
1. Fontface and Vale on the kit. _In progress._
2. The release workflow (snds/app-updates#3) merged; Fontface's and Vale's release jobs switched on,
   dry-running until Sean's secrets are in.
3. Lockdown and Synapse move their About sections onto `@unicron/ui` 0.22's update components.

### Lane D — Servers (U5)
Warpcore last: its own session (Enterprise PC) is building it now, and its deploy is `git pull` plus a
compose build on Unraid, so its update form is agreed through its baton before any code.
1. The Lockdown server: CI already builds its image; publish it, and show Check for updates, Update and
   Reload in its admin UI, reading the release index.
2. The Vale gateway: the same server form.
3. The restart helper for the Unraid host (code, tests, install notes; installing it is Sean's).
4. Warpcore: the same, once its baton says how it wants its image and deploy to work.

## Parked: needs Sean

Waits in the tracker's "Needs you" filter. No lane blocks on it.
- **Secrets and tokens:** `RELEASES_TOKEN` and the key secrets on snds/fontface and snds/Vale.
- **His Mac:** Start at login once; trusting workspace-harness and nightly; the "Keep these tools in
  every agent app" switch; the first runs of the keychain storage and the staged update.
- **His Windows PC:** SP6 and Windows parity (items 17).
- **Sign-ins:** SP4's two real Linear workspaces.
- **Time and use:** rollout and two weeks of daily use (item 18).
- **Money:** the paid Apple membership (signing, the CI-built Synapse channel).
- **Decisions:** Stage 5's go (H4, task replay, the agent bridge), Stage 7's commercial go.

## Order and limits

- **About four agents at once,** plus Claude coordinating. Lanes A and B both touch `crates/sy-access`
  and `app/`; each rebases before its PR, and Claude merges one at a time.
- **When a lane runs out of work** that needs nothing from Sean, it stops, and Claude says so.
- **Progress shows in** the tracker, the PRs, and this project's baton.
