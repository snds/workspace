# One release and update flow: the contract

_Audit date: 2026-11-14. Auditor: Claude (Fable 5.2), Claude Code, cloud. Read-only audit: nothing was changed in any app repo, in snds/app-updates or in snds/releases._

This is the one flow every app follows. It builds on the approved plan (`07-projects/19-workspace-brain/notes/unified-updates-proposal_2026-11-07.md`, choices U1 to U6) and the shared kit (`snds/app-updates`). Part A is the contract. Part B is each app's gaps. Part C is what only Sean can do. Part D is notes for the screen rebuild team. Part E is how it was checked.

Words used here:

- **Feed:** the public file an app reads to learn its newest build (`latest.json`).
- **Kit:** the shared repo `snds/app-updates` (a Rust library, a release workflow, release scripts, and the host helper).
- **Host helper:** the small service on the Docker host that pulls a new image and restarts a server when the server asks.
- **Bridge:** keeping an old feed alive so copies already installed can still find the next build.

## What is true today (measured, not assumed)

The public feeds were read on 2026-11-14:

| Feed | Where | State |
|---|---|---|
| `vale-main` | snds/releases | Published. Version `0.1.0-main.20261109004713`. Desktop shape. So Vale's three secrets are set. |
| `fontface-main` | snds/releases | Published. Desktop shape. |
| `warpcore-main` | snds/releases | Published. Version `0.1.0-main.20261110054900`. Server shape. So Warpcore's `RELEASES_TOKEN` is set. |
| `lockdown-main` | snds/releases | **Not there (404).** |
| `sy-main` | snds/releases | **Not there (404).** Expected: decision D198. |
| `main-build` | snds/lockdown (its own repo) | Published. Version `0.1.0-main.20261109021524`. Desktop shape. |
| `gateway-main` | snds/Vale (its own repo) | Published. Its own small shape (`version`, `image`, `digest`, `commit`). |

Kit versions pinned today (four different ones):

| Where | Pin |
|---|---|
| Vale desktop crate, Synapse crate | commit `24517a6` (crate 0.2.0) |
| Vale release workflow | commit `7173200` |
| Vale gateway rules, Lockdown rules | tag `v0.1.0` (crate 0.1.0) |
| Vale gateway and Lockdown host-helper client | commit `c0ff0bf` |
| Kit `main` today | commit `2a2a63f` (crate 0.2.0, host helper 0.1.0 with several images per stack) |

The kit's README tells apps to pin `tag = "v0.2.0"`. **That tag does not exist.** The only tag is `v0.1.0`.

---

## Part A. The contract

### A0. The kit version (one for all)

- [ ] Every pin names **commit `2a2a63f0f9a48c2e60e454307df237805fc14b20`** (kit crate 0.2.0). It is the newest commit. It holds everything any app needs: the rules, the local channel, the Tauri glue, the release workflow with the no-password key fix, and the host helper with several images per stack.
- [ ] That means four kinds of pin, all the same commit:
  - the crate: `snds-app-updates = { git = "https://github.com/snds/app-updates", rev = "2a2a63f0f9a48c2e60e454307df237805fc14b20", ... }`
  - the host-helper client: `snds-app-updates-host-helper = { git = ..., rev = "2a2a63f…", default-features = false }`
  - the workflow: `uses: snds/app-updates/.github/workflows/release-main.yml@2a2a63f…`
  - the workflow's scripts: `kit-ref: 2a2a63f…`
- [ ] When Sean tags that commit `v0.2.0` (Part C), the crate pins change to `tag = "v0.2.0"`. The workflow pins stay a full commit hash (a tag can be moved; a hash cannot).
- [ ] Going from 0.1.0 to 0.2.0 adds one channel, `Channel::Local`. Code that matches on `Channel` needs an arm for it. Nothing else in the rules changed (checked by diff).

### A1. Desktop apps

**Feed**

- [ ] The feed is the rolling pre-release **`<app>-main`** on the public repo **snds/releases**. App ids: `vale`, `lockdown`, `sy`, `fontface`.
- [ ] Manifest: `https://github.com/snds/releases/releases/download/<app>-main/latest.json`
- [ ] Download page: `https://github.com/snds/releases/releases/tag/<app>-main`
- [ ] Allowed hosts: the kit's `GITHUB_HOSTS` only (`github.com` and GitHub's three release-asset hosts), over https, on the usual port, with every redirect checked. No app adds a host.
- [ ] The release is always a pre-release and never marked "latest".

**Version**

- [ ] `<x.y.z>-main.<commit time, UTC, YYYYMMDDHHMMSS>`. `x.y.z` comes from `tauri.conf.json`. A rerun of a commit gets the same version. A later merge gets a higher one.
- [ ] Nothing older is ever published over something newer (the kit's `write-manifest.py --previous`).

**Manifest shape (desktop)**

```json
{
  "version": "0.1.0-main.20261108093000",
  "notes": "Built from <owner>/<repo>@<commit>.",
  "pub_date": "2026-11-08T09:30:00Z",
  "platforms": { "darwin-aarch64": { "signature": "…", "url": "https://github.com/snds/releases/releases/download/<app>-main/<file>" } }
}
```

- [ ] Platform keys are the kit's: `darwin-aarch64`, `darwin-x86_64` (one universal bundle), `windows-x86_64` (the NSIS installer), `linux-x86_64` (the deb, which the app only links to).
- [ ] Files go up first and `latest.json` last. Old files are removed after.

**Signing key (one per app, U3)**

- [ ] Each app has its own minisign key, made with `tauri signer generate`.
- [ ] The public half is committed as `<tauri dir>/updater.pub` and built in by `build.rs`. A test holds the file to the key's id.
- [ ] The private half lives in Sean's password manager and in that repo's CI secrets. It is never in a file in the repo.
- [ ] `tauri.conf.json` has `plugins.updater.requireSignedVersion: true` and, for Windows, `installMode: "passive"`. The web page gets no updater permission. The kit drives the updater from Rust.
- [ ] CI checks every signature against `updater.pub` before it publishes.

**Release workflow**

- [ ] The repo's CI calls the kit's reusable workflow:

```yaml
release-main:
  needs: [<the repo's own test jobs>]
  permissions:
    contents: read
  uses: snds/app-updates/.github/workflows/release-main.yml@2a2a63f0f9a48c2e60e454307df237805fc14b20
  with:
    app: <app id>
    tauri-dir: <path to src-tauri>
    platforms: '["macos-universal", "windows-x64"]'
    package-manager: <pnpm or npm>
    kit-ref: 2a2a63f0f9a48c2e60e454307df237805fc14b20
  secrets:
    TAURI_SIGNING_PRIVATE_KEY: ${{ secrets.TAURI_SIGNING_PRIVATE_KEY }}
    TAURI_SIGNING_PRIVATE_KEY_PASSWORD: ${{ secrets.TAURI_SIGNING_PRIVATE_KEY_PASSWORD }}
    RELEASES_TOKEN: ${{ secrets.RELEASES_TOKEN }}
```

- [ ] **One allowed exception.** A repo whose builds the kit's workflow cannot make keeps its own build jobs, and its own publish job must do the same steps in the same order: check every signature, write the manifest with the never-backwards check, upload files then `latest.json`, remove old files. Today that is Lockdown only (reproducible builds, deb, rpm and Flatpak, its stable self-signed Mac identity, its devtools check).

**The four commands plus reload**

- [ ] The app exposes exactly these to its page: `update_status`, `update_check`, `update_restart`, `update_auto_set`, and `app_reload`. They are the kit's (`shell::commands::*`) or thin wrappers around `shell::status`, `check_now`, `restart`, `set_auto_check`, `reload`.
- [ ] Every change of status reaches the page on the event `<app>://update` as the kit's `UpdateStatus`.
- [ ] The app wires four places: `.plugin(shell::plugin())`, `shell::start(...)` in setup, `shell::on_exit(...)` on exit, and the commands.
- [ ] The app's `Host` saves the **Check automatically** switch on the device (not synced) and does what must happen before closing (Lockdown locks the vault; Synapse stops its background service).

**When it checks**

- [ ] At launch, and every 6 hours while **Check automatically** is on (the kit's `CHECK_EVERY`). The switch is on by default.
- [ ] **Check for updates** checks now. It is in Settings → About, in the command palette, and on macOS in the app menu.
- [ ] A newer build downloads quietly. Its signature is checked. The app then offers **Restart to update**. It never restarts by itself. An update not taken installs when the app quits.
- [ ] Where the app cannot replace itself, it links to the download page instead.
- [ ] The local channel (Synapse today) checks every 5 minutes instead of every 6 hours. Everything else is the same.

**The row in the app**

- [ ] Settings → About uses Unicron's `UpdateStatusRow` and `AutoCheckSwitch` (`@unicron/ui`, `update-status`), fed the kit's `UpdateStatus` field for field. No app builds its own row.

### A2. Servers and web front ends

A server cannot swap its own image while it runs. A web page cannot install anything. So this part has two halves: how the **server** updates, and how an **open web page** learns about it and reloads safely.

#### A2a. The server

**Images**

- [ ] CI builds each image, tests that it starts, and pushes it to `ghcr.io/snds/<image>:<version>`. Only then does `:main` move to the same digest.
- [ ] The version is the same form as the desktop's: `<x.y.z>-main.<commit time, UTC>`. The running server knows its own version (built in or from an environment variable).
- [ ] A build without the stamp is "from source". It follows no channel and never checks. Settings says why.

**Feed**

- [ ] The server's feed is on **snds/releases** too. Name: `<app>-main` when the app is only a server (`warpcore-main`). Name: `<app>-<part>-main` when the app also has a desktop feed (`vale-gateway-main`, `lockdown-server-main`).
- [ ] `latest.json` is written **last**, after every image is in the registry. So it never names an image that isn't there. It never goes backwards.

**Manifest shape (server)**. Warpcore's shape is the standard, because the host helper wants every image's digest by repository:

```json
{
  "app": "warpcore",
  "version": "0.1.0-main.20261110054900",
  "commit": "<40 hex>",
  "pubDate": "2026-11-10T05:49:00Z",
  "images": { "<name>": { "repository": "ghcr.io/snds/<image>", "digest": "sha256:<64 hex>" } },
  "byHand": false,
  "byHandAt": null
}
```

- [ ] `byHand` and `byHandAt` are optional. They say a build changed files no image carries, so a person must act.

**Check, Update, Reload**

- [ ] **Check:** at start and every 6 hours while **Check automatically** is on, and on **Check for updates**. One `GET` of the fixed feed address. It sends nothing about the server. Same host rule as the desktop: GitHub's hosts only, https, redirects checked. Only a strictly newer version counts.
- [ ] **Update** and **Reload** go through the host helper, never through a Docker socket in the server. The server signs each request with its stack's key. Update names the version tag and every image's digest from the manifest (`expect_digest` or `expect_digests`). If a pulled digest differs, nothing restarts.
- [ ] The helper's settings are three environment variables: `HOST_HELPER_URL`, `HOST_HELPER_STACK`, `HOST_HELPER_KEY`. None set means off. The key is never logged or shown.
- [ ] Without the helper, or when the build is `byHand`, Settings shows the command to paste.
- [ ] Owners only. One Update or Reload at a time. The API answers `202` at once; the page then polls and follows the restart.
- [ ] **Update and Reload wait for a quiet moment on the server.** Work that a restart would break (Warpcore: a task holding a VM) is named, and the action waits for it. No new work starts while an update runs.
- [ ] Settings uses the same Unicron row, with the label "Server".

#### A2b. The open web page

This is the part every app is missing today. It applies to any front end loaded from a server: Warpcore's web app, Vale on the gateway, Lockdown's web vault. It does **not** run inside a Tauri desktop shell: there the page ships inside the app, and A1 is the only path.

**How the page learns there is a new build**

- [ ] The front end's build writes one small file at its web root: `build.json`, `{"build": "<id>"}`. The id is the front end's own build stamp (the commit it was built from). The same id is built into the bundle (a Vite `define`).
- [ ] The id is the **front end's**, not the server's version. A server release that did not change the front end must not ask anyone to reload.
- [ ] The server sends `build.json` with `Cache-Control: no-cache`. A service worker never caches it.
- [ ] The page fetches `build.json`: at load; when the tab becomes visible; when the device comes back online; every 15 minutes while visible; right after an owner's Update or Reload finishes; and when a lazy file fails to load (Vite's `vite:preloadError`).
- [ ] An answer that isn't JSON with a `build` string (a sign-in page, an error, a proxy page) means "can't tell". It never means "new".
- [ ] A different id means **a new version is ready**.

**What the page does then**

- [ ] It shows one quiet sign: a small badge or row in the shell, and in Settings → About the Unicron row in its `ready` state with **Reload** as the action. Never a dialog. Never a countdown.
- [ ] It reloads **by itself** only in a quiet moment. Quiet means all of:
  1. the tab has been hidden for at least 1 minute, or nobody has typed, clicked or touched for 5 minutes;
  2. the app's own `canReloadNow()` says yes: no unsaved text in a field or editor, no upload or send in flight, no answer streaming, no dialog open;
  3. it has not already reloaded for this id (kept in `sessionStorage`, so a bad deploy can't loop).
- [ ] Otherwise it waits and keeps offering **Reload**. Pressing it reloads at once.
- [ ] Before any reload, drafts the app keeps are saved first.
- [ ] If a lazy file fails to load and a new build is known: reload if quiet; if not, the row says "Reload to continue".
- [ ] **Lockdown's web vault is stricter.** A reload locks the vault. So it reloads by itself only when the vault is already locked. Unlocked, it only offers.

**Cache rules (every server)**

- [ ] `index.html`: `Cache-Control: no-cache`. A deploy shows on the next load.
- [ ] Hashed files (`/assets/*`): `public, max-age=31536000, immutable`.
- [ ] `build.json`, and `sw.js` if there is one: `no-cache`.

**Service worker rules (only if the app is a PWA; Warpcore today)**

- [ ] Page loads are network first. The kept page is used only with no connection.
- [ ] Hashed files are cache first.
- [ ] `/api/` and `build.json` are never answered by the worker.
- [ ] A new worker may take over at once (`skipWaiting`, `clients.claim`) only because of the two rules above: it never serves an old page while online.
- [ ] When a new page arrives the worker may drop the old build's files. An old tab that then misses a file falls under the lazy-file rule above.
- [ ] Cache names carry a version, and old ones are deleted on activate.

### A3. What each repo's CI does

**On a push to `main`**

- [ ] The repo's own tests run first. Publishing `needs` them.
- [ ] Desktop: the `release-main` job (A1) builds, signs with the app's key, checks signatures, writes `latest.json`, and publishes to `<app>-main` on snds/releases.
- [ ] Server: the image job pushes the version tag, moves `:main`, and then writes `latest.json` to its feed on snds/releases.
- [ ] One publish per feed at a time (a `concurrency` group, `cancel-in-progress: false`).
- [ ] A missing secret never fails the push. The run becomes a dry run and its summary names what is missing.
- [ ] Publish jobs get `contents: read` in the app repo. Writing to snds/releases uses `RELEASES_TOKEN` only.

**On a pull request (the dry run)**

- [ ] Nothing is published, and no real signing key is read. The kit's workflow already works this way: same builds, a throwaway key made in the job, the would-be `latest.json` kept as the run's `latest-json` artifact, and a summary that says why it didn't publish.
- [ ] Public repos (Vale, Lockdown) run the full dry run on pull requests that touch the release path: the Tauri folder, lock files, or the workflow.
- [ ] Private repos (Synapse, Warpcore) pay for minutes, so their pull-request dry run is the cheap one: the release scripts' own tests, and a manifest written from a throwaway-signed stand-in file. The full build dry run runs on demand or nightly.
- [ ] Servers on a pull request: build the images, check they start, run the manifest script's tests. No push.

### A4. Secrets Sean adds (names only)

| Repo | Secret | For | State today |
|---|---|---|---|
| Every repo that publishes | `RELEASES_TOKEN` | Writing to snds/releases. A fine-grained token: snds/releases only, Contents read and write. | Set on Vale and Warpcore (their feeds are published). Not known for Lockdown. Not needed on Synapse yet. |
| Each desktop app | `TAURI_SIGNING_PRIVATE_KEY` | That app's own updater key | Set on Vale and Lockdown (their feeds are signed and published). Synapse: no key exists. |
| Each desktop app | `TAURI_SIGNING_PRIVATE_KEY_PASSWORD` | Only if the key has a password. Leave it unset otherwise. | — |
| Lockdown | `MACOS_SELFSIGNED_CERTIFICATE`, `MACOS_SELFSIGNED_CERTIFICATE_PASSWORD` | Its stable Mac identity (already in use) | Its own, unchanged |
| Synapse, later | `APPLE_CERTIFICATE`, `APPLE_CERTIFICATE_PASSWORD`, `APPLE_SIGNING_IDENTITY`, plus a provisioning profile secret | Only with the paid Apple membership | Waits (D198) |

On the server, not in CI: `HOST_HELPER_KEY` (made by the helper's `keygen`, kept in the stack's env file), and for Warpcore a read-only registry sign-in held by the helper. `GITHUB_TOKEN` pushes the images; it needs no setup.

---

## Part B. Gaps, app by app

Each gap says **do now** (code can land in the app repo with no new secret) or **needs Sean**.

**Where to work.** Other agents are rebuilding screens in the main checkouts (`/home/user/Vale`, `/home/user/warpcore`, `/home/user/synapse`, `/home/user/lockdown`, branch `claude/keen-ritchie-q2hgb2`). Do not edit there. Use a separate worktree per app. Do not edit screens; see Part D.

### Vale

Vale is the closest to the contract on the desktop. Its gateway is on its own path.

| # | Gap | Where | Class |
|---|---|---|---|
| V1 | Three different kit pins. Move all to `2a2a63f`. | `apps/web/src-tauri/Cargo.toml:42` (`24517a6`), `apps/gateway/Cargo.toml:27` (`v0.1.0`) and `:32` (`c0ff0bf`), `.github/workflows/ci.yml:154` and its `kit-ref` (`7173200`), `Cargo.lock` | Do now. `cargo check -p vale-shell` and `-p vale-gateway` only. The gateway may need a `Channel::Local` arm. |
| V2 | No dry run on pull requests: the job has `if: github.event_name == 'push'`. | `.github/workflows/ci.yml` (`release-main`) | Do now. Run it on pull requests that touch `apps/web/src-tauri/**`, the lock files or `ci.yml`. The kit makes that a dry run by itself. |
| V3 | The gateway's feed is `gateway-main` on **snds/Vale**, not snds/releases, and in its own shape. ADR-0077 chose this on purpose (no stored secret). | `.github/workflows/gateway-image.yml`, `apps/gateway/src/updates.rs`, `docs/decisions/0077-gateway-updates.md` | Do now for the code; it needs a new ADR that replaces that one choice. `RELEASES_TOKEN` is already on the repo. Publish `vale-gateway-main` on snds/releases in the server shape, **and keep writing `gateway-main`** as the bridge. The gateway reads the new feed and accepts both shapes. Without the token: skip with a notice, never fail. |
| V4 | An open web page on the gateway never learns of a new build. Only the owner's Settings page follows a restart. | New: `apps/web` build writes `build.json`; a build-watch module; `apps/gateway/src/lib.rs` serves `build.json` with `no-cache` (near `app_page`, line 421) | Do now (logic and serving). The sign itself is a screen change: Part D. |
| V5 | Settings → About and Settings → Gateway updates are hand-built from `Button` and `Switch`, not Unicron's `UpdateStatusRow` and `AutoCheckSwitch`. ADR-0076 says this was waiting for Unicron's release. | `apps/web/src/features/updates/about-section.tsx`, `apps/web/src/features/gateway-updates.tsx` | Note for the rebuild team (Part D). |
| V6 | ADR-0078 (Update and Reload through the helper) is still "Proposed", and the real round trip has only been tested with a fake helper. | `docs/decisions/0078-gateway-update-and-reload.md` | Needs Sean: install the helper on Unraid, run its step 5, accept the ADR. |
| V7 | No Linux desktop build. | `ci.yml` platforms | Not a gap. Add `"linux-x64"` when wanted. |

Already right: feed address and hosts (`apps/web/src-tauri/src/updater.rs`), `updater.pub` with a key-id test, the five commands, `vale://update`, check at launch and every 6 hours, `requireSignedVersion`, index `no-cache`, no service worker.

### Warpcore

Warpcore is the closest to the contract on the server side. Its open pages are the gap.

| # | Gap | Where | Class |
|---|---|---|---|
| W1 | An open page never learns of a new build. Only owners see Settings → Updates. Everyone else keeps the old page until they reload by chance. | New: `apps/web/vite.config.ts` writes `build.json` and defines the id; a build-watch module under `apps/web/src/shell/`; `deploy/nginx.conf` adds `location = /build.json` with `no-cache` | Do now (logic and serving). The sign is a screen change: Part D. |
| W2 | After a deploy the service worker drops the old build's files. An old tab that then asks for a lazy file gets a miss, and nothing handles it. | `apps/web/src/main.tsx` (listen for `vite:preloadError`), `apps/web/public/sw.js` | Do now, with W1. |
| W3 | `sw.js` must never answer `build.json`. Today it wouldn't (it only handles page loads, `/assets/`, icons and the manifest), but nothing tests that. | `apps/web/public/sw.js`, `apps/web/e2e/offline.e2e.ts` | Do now: add the test. Note `AGENTS.md`: browser tests never run on Windows; wait for CI. |
| W4 | `canReloadNow()` does not exist: nothing says "a reply is streaming" or "a draft is unsent" in one place. | `apps/web/src/chat`, `apps/web/src/tasks` | Do now (a small function and its tests). |
| W5 | Settings → Updates is hand-built, not Unicron's row. | `apps/web/src/settings/server-updates.tsx` | Note for the rebuild team (Part D). |
| W6 | The helper round trip is unproven on the real host. | `deploy/updates.md` steps 3 to 7 | Needs Sean (Unraid, a read-only registry token for the helper, `WARPCORE_OWNERS` in `deploy/.env`). |
| W7 | Warpcore has its own TypeScript client for the helper, not the kit's. That is fine (the API is Node), but it must follow the helper's protocol version `/1`. | `apps/api/src/updates/helper.ts` | No change. Recheck when the kit pin moves. The helper at `2a2a63f` is the first with several images per stack, which Warpcore needs. |

Already right: images pushed before `:main` moves, `latest.json` last, on `warpcore-main` in snds/releases, never backwards (`deploy/release/manifest.mjs`, 6 tests pass), publish only after `check` and `backup` pass, pull requests build and test the images without pushing, check at start and every 6 hours, owners only, Update waits for tasks holding a VM, page loads network first, hashed files immutable, `index.html` and `sw.js` no-cache.

### Lockdown

Lockdown is where the flow came from. Its desktop feed is still on its own repo. **Moving it is a decision for Sean** (question 1 below). Read this first.

**What the move changes, in plain words**

- **The allowed-hosts rule does not change and is not weakened.** It checks the host, not the repo: `github.com` and GitHub's three asset hosts, https only, usual port, every redirect checked (`app_updates::allowed`, `GITHUB_HOSTS`). `snds/releases` is on those same hosts. The decision record D681 stays true word for word.
- **What does change is who can write the feed.** Today only one job in snds/lockdown can, with the repo's own short-lived token (D685). After the move, anything holding `RELEASES_TOKEN` can. That token is long-lived and is stored on every app repo that publishes.
- **An attacker with that token still cannot push an update.** The app needs Lockdown's own signature, bound to a strictly newer version. A swapped file is refused.
- **Two things they could do.** (1) Break the feed, so updates stop until it is fixed. (2) Put their own file on the download page. That page matters: on Linux, and where the app cannot replace itself, Lockdown says "Get it from GitHub" and opens that page. A person who downloads from it by hand gets **no signature check**. Today that page is on snds/lockdown. This is the real risk of the move.

**The safe way to prepare (recommended)**

1. Publish to **both** places from now on: `lockdown-main` on snds/releases (new) and `main-build` on snds/lockdown (as today). This is additive. No installed copy changes what it trusts.
2. Keep the **download page** (`main_page`) on snds/lockdown, where only Lockdown's own CI can write. Move only the **manifest** address (`main_endpoint`) to snds/releases, and only after Sean says yes.
3. Keep `main-build` as the bridge. Copies installed today read it. They update to a build that reads the new feed. **Never delete `main-build`**: a copy that was off for months would then never find an update. If it is ever retired, leave its last `latest.json` in place.

| # | Gap | Where | Class |
|---|---|---|---|
| L1 | The desktop feed is not on snds/releases (`lockdown-main` is 404). | `.github/workflows/release.yml` job `main-channel` (lines 970 to 1066) | **Do now, additive only:** add a second publish to `lockdown-main` on snds/releases, behind `RELEASES_TOKEN`, skipped with a notice when the token is missing. Keep the `main-build` publish unchanged. Its `--base-url` per target already exists in `packaging/update/write-manifest.py`. **Needs Sean:** `RELEASES_TOKEN` on snds/lockdown. |
| L2 | The app and the server read the old address. | `apps/desktop/src-tauri/src/updater.rs:35,40`; `bins/server/src/updates.rs:56-57`; tests and fixtures at `updater.rs:194,199`, `updater/shell.rs:355`, `apps/desktop/src/features/updates/about-section.test.tsx:141`, `packaging/update/test_update_scripts.py:37`, `.github/workflows/ci.yml:297` | **Needs Sean's decision first** (question 1). Then it is a small change: `main_endpoint` to snds/releases; `main_page` stays on snds/lockdown under the recommended option. Do it only after L1 has published at least once. |
| L3 | The docs and decision records name the old feed and the "one job, repo token" rule. | `docs/plan/60-auto-update.md` (§ endpoint, D681, D685), `docs/plan/61-server-updates.md`, `docs/self-host.md:245`, `README.md:80`, `docs/plan/decisions.md` | Do with L2: a new decision record that says where the feed is, who can write it, and why the page stayed. |
| L4 | Kit pins are old: rules at `v0.1.0`, helper client at `c0ff0bf`. | `Cargo.toml:80,85`, `Cargo.lock` | Do now. `cargo check -p lockdown-desktop` and `-p lockdown-server` only, then delete `target/`. Needs a `Channel::Local` arm where `Channel` is matched. Lockdown runs `cargo vet`: a changed git dependency may need its audit entry updated. Do not exempt it to get past. |
| L5 | Lockdown does not call the kit's reusable workflow. | `release.yml` | Not a gap: the allowed exception (A1). Its own job already does the same steps in the same order. The kit's workflow cannot make reproducible builds, deb, rpm and Flatpak, or use the self-signed Mac identity. |
| L6 | The server reads the **desktop** manifest and a `server_image.digest` field, not a server feed in the server shape. | `packaging/update/write-manifest.py` (`--server-image-digest`), `bins/server/src/updates.rs`, `release.yml` job `server-image` | Do now, with L1: also write `lockdown-server-main` on snds/releases in the server shape, after the image is pushed. Keep `server_image` in the old manifest as the bridge. The server switches with L2. Low priority: today's path is safe and tested. |
| L7 | The web vault never learns of a new build. | `apps/web` build writes `build.json`; `bins/server/src/web_vault.rs` already serves `.json` and already sends `no-store` for every file outside `assets/`, so it needs no change; a build-watch module in `apps/web/src` | Do now (logic). **No CSP change is needed or allowed:** `connect-src 'self'` already permits the fetch. Use the stricter rule: reload by itself only when locked. The sign is a screen change: Part D. |
| L8 | The real pull-request dry run of the dual publish. | `.github/workflows/ci.yml` near line 283 (throwaway key, signed stand-in, manifest) | Do now: write the manifest a second time with the snds/releases base address and check both. |

Already right: its own key and `updater.pub`, every signature checked before publishing, never backwards, files first and manifest last, the five commands, check at launch and every 6 hours, lock before restart, `UpdateStatusRow` and `AutoCheckSwitch` already in `apps/desktop/src/features/updates/about-section.tsx`, release.yml runs on pull requests as a dry run, 16 script tests pass.

### Synapse

D198 stands. Synapse's token storage needs a provisioning profile that only Xcode on Sean's Mac can make on the free Apple team. CI cannot build that bundle. So Synapse updates from the Mac's own rebuild, and `sy-main` stays empty. **Nothing here overrides that.**

**What can be the same today**

| # | Gap | Where | Class |
|---|---|---|---|
| S1 | Kit pin is `24517a6`. Move to `2a2a63f`. The app code it uses did not change between the two (the diff is the workflow, the scripts and the helper), so this is a pin change only. | `app/src-tauri/Cargo.toml:29`, `Cargo.lock` | Do now. `cargo check -p sy-app` only, then delete `target/`. |
| S2 | No release job at all, so nothing proves the release path still works. | `.github/workflows/ci.yml` (job `checks`, Linux, runs on every push and pull request) | Do now, cheap: a step that checks out the kit at the pinned commit and runs `python3 release/test_release.py`, then runs `stamp-version.py` on a copy of `app/src-tauri` and checks the stamped version. No Mac or Windows minutes. Add the real `release-main` call with **`publish: false`** on `workflow_dispatch` only, so it can be tried by hand. It turns to `publish: true` on the day of the paid membership. |
| S3 | The Mac rebuild writes the plain version (`0.1.0`) into `staged.json`, not the stamped form every other app shows. | `/home/user/workspace/09-tools/review-refresh.py` (`staged_record`, line 313), in Sean's workspace repo, not the app repo | Do now, small: write `<x.y.z>-main.<commit time>` from the commit time it already reads. The kit decides "newer" by commit and commit time, so this only changes what is shown. Its self-test (line 784) must be kept passing. |
| S4 | The feed address is already right (`sy-main` on snds/releases, GitHub hosts) but `key: None` and there is no `updater.pub` and no `plugins.updater` block. | `app/src-tauri/src/lib.rs:549-570`, `app/src-tauri/tauri.conf.json`, `app/src-tauri/build.rs` | Do now, partly: add `plugins.updater` (`requireSignedVersion: true`, Windows `installMode: "passive"`) and make `build.rs` build in `updater.pub` when the file exists (as Vale's does), with `key` reading it. With no file it stays off, as today. **Needs Sean:** make Synapse's key and commit `updater.pub`. |
| S5 | Same UI contract. | `app/src/components/settings/AboutSection.tsx` | Already met: it uses `UpdateStatusRow` and `AutoCheckSwitch`, the five commands, and Reload restarts the service. |

**What waits**

| # | What | Waits for |
|---|---|---|
| S6 | CI-built Mac bundles on `sy-main`. | The paid Apple membership (D198, U4). Then also a kit change: its workflow signs Macs ad hoc and has no step for a Developer ID or a provisioning profile. |
| S7 | Windows. Synapse builds an unsigned Windows app in CI nightly. On Windows there is no local channel, so the app has no update source at all. A Windows-only `sy-main` would not need Apple. | Sean's decision (question 3). D198 says the CI channel comes with the membership, so this is not done without him. It also costs paid Windows minutes on a private repo. |

---

## Part C. What needs Sean

In order of how much they unblock.

1. **Lockdown: say where its feed lives** (question 1). The dual publish can be prepared first.
2. **Add `RELEASES_TOKEN` to snds/lockdown** (the same token the other repos use).
3. **Tag the kit.** In snds/app-updates, tag commit `2a2a63f` as `v0.2.0`. The README already tells apps to pin that tag, and it doesn't exist.
4. **Kit changes** (a pull request in snds/app-updates; no agent here may write there):
   - `release/write-manifest.py`: let a caller name a base address and extra fields, so Lockdown can drop its own copy.
   - a server-shape manifest writer, so Vale's gateway, Lockdown's server and Warpcore stop carrying three.
   - later, for Synapse: Developer ID signing and a provisioning profile in the workflow.
5. **Install the host helper on Unraid** and run its check (the kit's `host-helper/README.md`, steps 1 to 5; Warpcore's `deploy/updates.md`, steps 3 to 7). Until then every server's Update and Reload are untested against a real host.
6. **Synapse:** make its updater key and commit `updater.pub` (no rush; nothing reads it until the membership).
7. **The paid Apple membership**, when wanted. It unblocks S6.

### Questions for Sean

1. **Lockdown's feed.** Pick one. (a) Recommended: the app reads its manifest from `lockdown-main` on snds/releases, the by-hand download page stays on snds/lockdown, and `main-build` stays as the bridge. (b) Move everything, page included, to snds/releases, and accept that the shared token can change the page people download from by hand. (c) Leave Lockdown on its own repo as a written exception, and only mirror to snds/releases.
2. **Vale's gateway feed.** ADR-0077 kept it on snds/Vale so it needs no stored secret. May it move to `vale-gateway-main` on snds/releases (with `gateway-main` kept as the bridge), so every feed is in one place?
3. **Synapse on Windows.** Should a Windows-only `sy-main` start now (it needs no Apple membership, but it needs Synapse's key, `RELEASES_TOKEN`, and paid Windows minutes), or wait with the Mac as D198 says?
4. **The web "new version" check** is the same sixty lines in three apps. Should it live once in Unicron (a hook beside `UpdateStatusRow`), or stay a copy in each app?
5. **Quiet reload.** Is reloading an open page by itself right when the tab has been hidden for a minute or idle for five and nothing is unsaved? Or should a page only ever offer **Reload**?

## Part D. Notes for the screen rebuild team (no screen was edited)

- **Every Settings → About (desktop):** use `UpdateStatusRow` and `AutoCheckSwitch` from `@unicron/ui`, fed the kit's `UpdateStatus` as is. Synapse and Lockdown already do. **Vale does not** (`apps/web/src/features/updates/about-section.tsx`).
- **Every server's updates section:** the same row with `words={{ label: "Server" }}`. Vale's `apps/web/src/features/gateway-updates.tsx` and Warpcore's `apps/web/src/settings/server-updates.tsx` are hand-built today.
- **New, in every web shell:** one quiet "new version ready" sign with a **Reload** action, shown when the build-watch module says so. A badge or a status-line item, not a dialog. It needs a home in each frame: Warpcore, Vale on a gateway, Lockdown's web vault. In Settings → About on the web, the same Unicron row in its `ready` state.
- **Each app owes one function,** `canReloadNow()`, that says whether a reload would lose work. The shell asks it; screens that hold unsaved work feed it.

## Part E. How this was checked

- Read: the proposal; the kit's README, `release/`, `src/lib.rs`, `src/shell.rs`, `src/local.rs`, `host-helper/README.md`, all three kit workflows; each app's workflows, updater code, feed constants, cache headers, service worker and decision records (Vale ADR-0076 to 0078, Lockdown docs 60 and 61, Synapse D198, Warpcore `deploy/updates.md`).
- Ran, touching no app file: the kit's `release/test_release.py` (15 pass), Lockdown's `packaging/update/test_update_scripts.py` (16 pass), Warpcore's `deploy/release/manifest.test.mjs` (6 pass).
- Read the seven public feeds over https (table at the top).
- Compared kit commits by diff: `v0.1.0` to `2a2a63f` (rules: one new channel) and `24517a6` to `2a2a63f` (no change to `src/`).
- **Not checked:** whether the kit's own CI is green at `2a2a63f` (no API access to that repo from this session). Whether `RELEASES_TOKEN` is set on snds/lockdown. Any publish job end to end: they run only on a push to `main`. No Rust was built. `actionlint` is not installed here.
