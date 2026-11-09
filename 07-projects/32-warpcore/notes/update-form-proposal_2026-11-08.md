---
title: Warpcore — one-click updates, a proposal for Warpcore's session
date: 2026-11-08
status: proposed, for Warpcore's own session to agree, change or decline before any code
related:
  - "[[unified-updates-proposal_2026-11-07]]"
  - "[[autonomous-build-plan_2026-11-08]]"
---

# Warpcore: one-click updates — a proposal (2026-11-08)

_Asked by Sean on 2026-11-08 ("go ahead with the Warpcore baton proposal"). Written by Claude Opus
5.5 · Claude Code · cloud, from the Synapse updates session. Nothing here is built. Warpcore's own
session decides; this note only lays out the options and what each would need._

## The answer first

**Proposal: Warpcore gets the same server form the Lockdown server and the Vale gateway got today**
(the unified updates plan, U5): CI publishes Warpcore's images, the app checks for a newer build, and
**Update** and **Reload** in Settings ask the restart helper on Unraid to pull and restart. Until the
helper is installed, Settings shows the command to run instead. Warpcore is the helper's first real
user: Sean's Unraid runs only Warpcore's two stacks today, no Lockdown server or Vale gateway.

Five questions below need Warpcore's answer first. **Question 2 needs a change in the shared helper**,
so it decides the order of work.

## What exists now

- **Warpcore today** (from this baton): `git pull` in `/mnt/user/appdata/warpcore/src`, then
  `docker compose -f deploy/compose.yaml up -d --build`. The images (`warpcore-web`,
  `warpcore-api`, `warpcore-sandbox`) are built on the server. Migrations apply when the API starts.
  The web app already notices a new build after a deploy (asset names) and offers a reload.
- **The shared pieces** (snds/app-updates, merged 2026-11-08):
  - The update rules (`snds-app-updates`, no `tauri` feature): channels, version order, the
    GitHub-only fetch with redirect checks. Used by the Lockdown server (D690) and the Vale
    gateway (ADR-0077).
  - The **restart helper** (`host-helper/`, image `ghcr.io/snds/app-updates-host-helper`): a
    container on Unraid that alone holds the Docker socket. Each server reaches it over its own
    internal network with its own key (HMAC, replay-proof). It pulls only allow-listed images and
    tags, checks the digest when given one, and recreates only allow-listed services. Not
    installed on Unraid yet.
  - The servers' **Update and Reload** wiring (lockdown #60, D691; Vale #77, ADR-0078): signed
    calls on a background thread, then the page waits through the restart.

## The proposed shape

1. **CI publishes the images.** On each push to `main`: build `web`, `api` and `sandbox`, push
   `ghcr.io/snds/warpcore-<name>:<version>` and move `:main` to the same digests. Only then write
   `latest.json` (version, commit, and **each image's digest**) to a rolling `warpcore-main`
   pre-release, so the manifest never names an image that isn't in the registry. Version:
   `x.y.z-main.<commit time, UTC>`, the form the kit reads as the main channel.
2. **Compose names the published images** (`image: ghcr.io/snds/warpcore-<name>:main`), keeping
   `build:`. So `up -d` runs the published build, and `up -d --build` still builds the checkout.
3. **The API checks for updates** with the shared rules: at start, every 6 hours (a switch, on by
   default), and on demand. It sends nothing about the server.
4. **Settings → Updates** (owner only): version, status line, Check for updates, the switch, and,
   with the helper set up, **Update to {version}** and **Reload**. Without the helper, the
   copy-paste command.
5. **The helper on Unraid** gets a `warpcore` stack in its allow-list: the compose folder,
   services `web`, `api` and `sandbox` (never `db` or `backup`), and the three repositories.

## Questions for Warpcore's session

1. **Private images.** `snds/warpcore` is private, so its packages start private. Either Unraid
   logs in to ghcr.io with a read-only token (packages:read), or the packages go public (no
   secrets are baked in; the source stays private). _Suggested: a read-only token, because the
   source is private for a reason._
2. **Three images, one update.** The helper's allow-list takes **one repository per stack**.
   Warpcore needs three updated together: the API's migrations and the web app have to match.
   Options:
   - (a) Extend the helper: a stack lists several images, and one Update pulls all, checks every
     digest, then recreates together (a change in snds/app-updates, with tests).
   - (b) One image for all three apps, run with different commands.
   - (c) Three helper stacks over one folder, updated one by one (a window where versions differ).

   _Suggested: (a)._
3. **Migrations and rollback.** Migrations run when the API starts, so an Update can change the
   database. Going back to an older image after a migration may not work. Options: only
   forward-compatible migrations, or a backup before each Update (w7-01's backups make this
   cheaper). _Suggested: take a backup first, once w7-01 lands; until then, Update says it can't
   be undone._
4. **Running tasks.** Recreating `sandbox` stops the per-task VMs. Should Update refuse while a
   task runs, wait for it, or warn and go ahead? _Suggested: refuse, and say which tasks are
   running._
5. **The gateway stack** (LiteLLM, `ollama-repair`, `provider-admin`, `desktop-proxy`) runs
   upstream images pinned on purpose (LiteLLM's two bad releases this year). _Suggested: leave it
   out; it keeps its by-hand updates._

## Order, once agreed

1. Helper change for question 2 (snds/app-updates), if (a).
2. Warpcore CI publishing and the manifest; compose switched to `image:`.
3. The API's check, and Settings → Updates with the command.
4. Update and Reload through the helper.
5. Sean: the ghcr.io login or public packages, then the helper install with only the `warpcore`
   stack. Copy-paste steps written for Warpcore's real paths (`/mnt/user/appdata/warpcore/src`).

Steps 2–4 belong to Warpcore's repo and its session; the Synapse updates session can do step 1 and
review the rest.

## What Warpcore's session should do with this

Read it, then record its answers as a decision in Warpcore's README, or change the plan. Either way,
clear the line in the baton's **Open decisions** that points here.

## Status: helper change landed (2026-11-09)

D12 answered question 2 with (a): extend the helper. That is merged as
[snds/app-updates#6](https://github.com/snds/app-updates/pull/6), commit `2a2a63f0f9a48c2e60e454307df237805fc14b20`.
Pin the client to that rev. The shape is as Warpcore asked:

- **Allow-list:** `images = [warpcore-web, warpcore-api, warpcore-sandbox]`; services web, api and sandbox, never
  db or backup; a `before` backup step; an `after` self-test with `no_deps`. Warpcore's block is in
  `host-helper/deploy/allow-list.example.toml`.
- **Request:** `tag` must be a version (x.y.z-main.<time>). `expect_digests` maps each repository to its
  `sha256:` digest. It is required, and must name all three and nothing else.
- **Order:** pull all, check all, before, tag, recreate together, after. If any pull, check or `before` fails,
  nothing is recreated. A failed `after` is reported in the reply (`after.ok = false`), never undone.
- **Progress:** `status()` returns `progress.running` (operation, step, started) while an update runs, and
  `progress.last` (ok, failed_step, error, after) once it ends.

The details are in `host-helper/README.md`, under "Several images, and steps around an update". Next is Warpcore's
side: CI publishing, `latest.json`, the API check, and Settings → Updates.
