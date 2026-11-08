---
title: One update service for every app — proposal
date: 2026-11-07
status: approved by Sean 2026-11-08, U1–U6 as recommended
related:
  - "[[decision-graceful-growth]]"
---

# One update service for every app — proposal (2026-11-07)

_Asked by Sean on 2026-11-07: "evaluate my personal projects like Vale, Synapse, Lockdown (use as
reference or wholesale), Warpcore, etc. to create a unified update service for each of the apps.
Each will also need a way to force check for updates and an app-reload request for the user which
triggers a close and re-open of the app." Written by Claude Opus 5.5 · Claude Code · cloud, from a
read-only survey of the seven repos. **Approved 2026-11-08:** U1 public `snds/releases` ("Agreed"), U2 `snds/app-updates` ("Agreed"), U3 one key per app ("Agreed"), U4 Synapse through the Mac's rebuild until the paid membership ("Makes sense"), U5 servers as a second step ("Agreed"), U6 the order ("Approved")._

## The short version

- **Only Lockdown updates itself today.** Synapse, Vale and Fontface are desktop apps on the same
  stack (Tauri 2) with no updater. Warpcore and the Vale gateway are servers you update with
  `git pull` and Docker. Media-player and Picard aren't released yet.
- **Lockdown's updater is the base.** Its rules (channels, version order, which hosts a download may
  come from, when an app can replace itself and when it should send you to a download page instead)
  are one tested file with no Lockdown in it. They lift into a shared library almost as they are.
- **One shared kit, three parts:**
  1. a Rust library every desktop app links, with the update rules and the in-app commands;
  2. one place every app publishes its signed releases;
  3. one release workflow every repo calls.
- **Every app gets the same two actions:** **Check for updates** (in the app menu, Settings → About
  and the command palette) and **Reload app** (closes and reopens the app; in Synapse it restarts its
  background service too). When an update is downloaded, the same row offers **Restart to update**.
- **Every app gets the same behavior:** it checks at launch and every 6 hours (a setting turns this
  off), downloads quietly, checks the signature, and asks before restarting. An update you don't
  take installs when you quit. Where the app can't replace itself (Linux packages, a Windows install
  outside your user folder, a Mac folder you can't write to), it links to the download instead.

## What each app gets

| App | What it is | How it updates under this plan |
|---|---|---|
| Lockdown | Tauri desktop app (+ CLI, extension, server) | Moves onto the shared kit; its own updater becomes the kit's first user |
| Synapse | Tauri desktop app + background service | The kit, with **Reload app** restarting the service too. On the free Apple team, see U4 |
| Vale | Tauri desktop app (+ PWA, gateway) | The kit; its demo pre-release becomes a real main channel |
| Fontface | Tauri desktop app (Mac) | The kit |
| Warpcore | Web app + API on Unraid (Docker) | U5: a server path, not the desktop kit |
| Vale gateway, Lockdown server | Docker services | U5 |
| Media-player | Planned: SwiftUI on Apple, Tauri on Windows and Linux | The kit for its Tauri apps when they ship; Sparkle or the App Store for the Apple apps |
| Picard | Planned Chromium-based browser | Its own update server, as its research recommends; out of scope |

## The choices

**U1 — Where every app publishes its releases.** An updater fetches its manifest and installer
without signing in, so they must be publicly reachable. Lockdown is public, so its GitHub Releases
work. Synapse, Warpcore, media-player and Picard are private, so theirs can't. (Synapse's open ask
`a-updates-published` is this question.)
- **a. One public repo, `snds/releases` (recommended).** Each app's signed installers and
  `latest.json` are published there by its CI. It needs no new service, it works with Lockdown's
  rule that downloads come only from GitHub, and the apps' source stays private. Only built
  binaries and release notes become public.
- **b. A Cloudflare R2 bucket at `updates.snds.design`.** Nothing about the apps shows on GitHub,
  and the URLs stay yours if you ever leave GitHub. It's one more thing to run: a bucket, a domain,
  and keys in CI.
- Either way, the signature check means a swapped file is refused, whoever serves it.

**U2 — Where the shared kit lives.** A new public repo, `snds/app-updates`, holding:
- the Rust crate (Lockdown's rules, with its addresses and key made into settings);
- the Tauri glue: four commands (`update_status`, `update_check`, `update_restart`,
  `update_auto_set`), one event, and `app_reload`;
- the reusable release workflow and its scripts (stamping the version, writing the manifest,
  refusing to go backwards).

Each app pins the kit by tag. The **Restart to update** row and the **Check for updates** button
become Unicron components, so they look the same in every app.

**U3 — One signing key per app.** Each app gets its own updater key (minisign, as Lockdown uses),
kept in your password manager and in that repo's CI secrets. A leaked key can then sign updates
for one app only. Lockdown keeps its key.

**U4 — Synapse on the free Apple team.** Synapse's token storage now needs a provisioning profile
(SP3b), and a free-team profile can only be made in Xcode on your Mac. CI can't build that bundle.
So until the paid membership:
- Synapse's update channel is your Mac's own rebuild: the review-refresh timer you already have
  builds it after a merge. The app learns a newer build is ready and offers **Restart to update**
  the same way.
- With the paid membership, Synapse moves to the same CI-built channel as the others.

Lockdown, Vale and Fontface don't need a profile, so CI builds them now. On the Mac, Lockdown's
stable self-signed certificate keeps the keychain from asking again after each update; the other
apps reuse that certificate. macOS still asks you to "Open Anyway" on first install, until Developer
ID (D94).

**U5 — Servers (Warpcore, the Vale gateway, the Lockdown server).** A server can't swap its own
binary while it runs, so it gets the same two actions in a different form:
- **Check for updates:** the server compares its running version with the latest one in the same
  release index (U1) and shows it in its web UI.
- **Update:** pulls the new image and restarts it.
- **Reload:** restarts the containers.

This needs each server's images built and published by CI (none are today). It also needs a
small helper on the Unraid host to restart containers when asked. **Recommendation:** do the
desktop kit first, then servers as a second step.

**U6 — Order of work.**
1. The kit, extracted from Lockdown, with Lockdown moved onto it (its behavior unchanged; its
   tests prove it).
2. Synapse (U4's local channel, Reload restarting the service), then Fontface and Vale.
3. The release index (U1) and per-app keys (U3) as each app joins.
4. Servers (U5).
5. Media-player's Tauri apps when they exist.

## What you'd be asked for

- Make one updater key per app (one command each) and save it in your password manager.
- Add each key as a CI secret on its repo.
- If U1b: create the R2 bucket and its domain.
- Nothing on the Mac beyond what the review-refresh timer already does.
