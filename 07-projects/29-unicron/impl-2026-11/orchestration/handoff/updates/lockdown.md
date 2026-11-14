# Lockdown on the shared release and update flow: hand-off

_2026-11-14. Claude (Fable 5.2), Claude Code, cloud. Worktree `/home/user/wt/lockdown-updates`, branch `wt/updates`, three commits on top of `648b893`. Nothing was pushed. The main checkout `/home/user/lockdown` was only read._

## In short

- Every merge will now publish Lockdown's update files to snds/releases too, once the secret `RELEASES_TOKEN` is on the repo. Until then those steps skip with a notice and the run passes.
- `main-build` on snds/lockdown is published first, exactly as before. It was not touched and must never be removed.
- **Nothing was switched.** The app and the server still read `main-build`. Moving that address is Sean's decision.
- Both kit pins name one commit (`2a2a63f`).
- An open web vault tab now learns of a new build. It reloads by itself only when nobody is signed in.
- No screen was edited. No word on any screen was added.

The full write-up is in the repo: `docs/plan/66-shared-feed.md` (proposed decisions D740 to D746).

## The commits

| Commit | Gap | What |
|---|---|---|
| `ed0aa9b` | L4 | `Cargo.toml`: both kit pins at `2a2a63f0f9a4` (was tag `v0.1.0` and commit `c0ff0bf`). `Cargo.lock`: the kit's two entries only. `bins/server/src/updates.rs`: a `Channel::Local` arm, and `expect_digests: None` on the helper's request. `apps/desktop/src-tauri/src/updater/shell.rs`: `local: None`. Test stand-ins fill the helper's new reply fields. `deny.toml`: a comment. |
| `75cb910` | L1, L6, L8 | `release.yml`: three new steps at the end of `main-channel` (publish to `lockdown-main` on snds/releases), and a new job `server-feed` (`lockdown-server-main`, server shape). `ci.yml` `updater`: the pull-request dry run writes the manifest for both addresses and compares them. New `packaging/update/publish-feed.sh` and `write-server-manifest.py`, with tests. `updater.rs`: the hosts rule's test also names the shared feed's addresses. `docs/plan/66-shared-feed.md`, and one pointer line each in docs 60 and 61. |
| `63238e8` | L7 | `apps/web/build-stamp.ts` (the build's id in the page and in `build.json`), `src/core/build-watch.ts` (rules), `src/core/build-watch-dom.ts` (wiring), tests, `e2e/build-watch.spec.ts`. `main.tsx` starts the watch. |

## Three choices that differ from the brief, and why

1. **The web vault reloads by itself only when nobody is signed in, not "when locked".** A reload kills the worker, and with it the tab's device key and its sign-in (`docs/plan/17-web-vault.md` §4). A locked tab unlocks with the password alone. After a reload it needs the password and the Secret Key again, as a new device. So "locked" is not a safe moment. Signed in, open or locked, the page only offers. This is stricter than the contract, not looser. It is D743, flagged for Sean.
2. **Only the three signed update files go to the shared feed, not everything in `dist`.** The dmg, rpm, Flatpak and `SHA256SUMS` stay on snds/lockdown. The shared token is held by several repos. What the app downloads is checked by its signature. What a person downloads by hand is not. This matches the recommended option (the download page stays on snds/lockdown). D741, flagged for Sean.
3. **The build id is a hash of the built files in a `<meta>` tag, not a commit in a Vite `define`.** Same reason as Vale: the id must be the page's own, so a server-only release asks nobody to reload. It is also the same on every reproducible build. Same file name and shape as the contract (`build.json`, `{"build": "<id>"}`).

Two smaller ones: the doc is number 66 and the decisions start at D740, leaving 65 and D730 to D739 free for the redesign slices. And `Cargo.lock` was edited by hand for the kit's two entries, because `cargo update -p` also moved nine unrelated `windows-sys` lines; `cargo metadata --locked` and `cargo check --locked` accept the result.

## How it was checked

| Check | Result |
|---|---|
| `cargo check --locked --all-targets -p lockdown-server` | passes |
| `cargo check --locked --all-targets -p lockdown-desktop --features shell` | passes (the `shell` feature is where the updater code is) |
| `rustfmt --check` on the four changed Rust files | clean |
| `python3 packaging/update/test_update_scripts.py` | 32 pass (16 old, 16 new) |
| The new workflow steps, run as written (taken out of the YAML) against a stand-in `gh` | 23 cases as expected: first publish; only 6 files and `latest.json` go up; urls on snds/releases; pre-release, never latest; rerun refused; newer run replaces and removes old files; older run refused; a manifest that differs from `main-build`'s fails the step; a token that can't read fails before anything is written; server feed first run, rerun (stays, passes), newer, older, unreadable published manifest (fails, nothing uploaded), no digest, a fork's image; the `ci.yml` dry run, and a wrong address failing it |
| Both workflows: YAML parse, `bash -n` on every `run:` block | pass (`release.yml` 14 jobs, `ci.yml` 19 jobs) |
| `apps/web`: `pnpm test` (vitest) | 94 pass (34 new) |
| `apps/web`: `pnpm typecheck`, `pnpm lint`, `pnpm build` | pass; two builds gave the same id; `build.json` and the tag agree; `packaging/devtools/check.sh absent` passes |
| One safety test, checked that it bites | With the signed-in rule taken out, 4 tests fail. Put back. |
| `e2e/build-watch.spec.ts` in real Chromium | 3 of 3, against a stand-in server that sends the policy read from `web_vault.rs`: `build.json` is `no-store` and matches the page's tag; an idle sign-in page reloads once for a new build; with a login name typed it does not, and the words are still there; no second reload for the same id; no request refused by the policy; an HTML error page where `build.json` should be changes nothing |

## What was not checked

- **No publish ran.** They run only on a push to main. The first merge with `RELEASES_TOKEN` set is the real test of both shared feeds.
- **`cargo test`, `cargo clippy`, `cargo vet`, `cargo deny` were not run** (no full Rust builds here; `cargo-vet` and `cargo-deny` are not installed). The changed tests compile. CI runs them. `cargo vet` should need no new entry: the kit is a git dependency (it had no entry before), and its one new dependency, `serde_json`, was already in the lock file. Nothing was exempted.
- **The browser spec did not run against `lockdown-server` itself,** only against the stand-in. CI's `web` job runs it against the real server.
- **The pull-request dry run has not run on GitHub.**
- **`actionlint` and `shellcheck` are not installed here.**
- **The desktop app's front-end tests were not run.** No desktop front-end file was touched.
- Whether the kit's own CI is green at `2a2a63f`. Whether `RELEASES_TOKEN` is set on snds/lockdown.

## One thing I tried and was stopped from doing

I began to draft the address switch (the app's `MAIN_ENDPOINT`) so it could be saved as a patch for later. The session's safety check refused the edit, and I did not work around it. So the switch is written as steps, not as a patch: `docs/plan/66-shared-feed.md` §6. It is about ten lines in `updater.rs`, one test fixture in `updater/shell.rs`, and words in docs 60, `docs/self-host.md` and `README.md`. The server side is more than a constant: it must learn the server shape (`images.server.digest`).

## Notes for the rebuild team

No screen file was edited. `apps/web/src/main.tsx` got a few lines (it makes the session once and starts the watch).

1. **New: the "new version ready" sign in the web vault.** One quiet mark in the shell, and in Settings a row with **Reload**. Never a dialog, never a countdown. From `apps/web/src/core/build-watch-dom`:
   - `useBuildWatch()` gives `{ current, latest, ready, needed, checkedAt }`, or `null` where the watch doesn't run (`vite dev`, tests, link pages).
   - `ready` means offer **Reload**. `needed` means say "Reload to continue".
   - `reloadForNewBuild()` is the Reload action.
2. **The row needs words about the cost.** In the web vault a reload signs the tab out. The person then needs the password and the Secret Key. Say so beside the button, the way the desktop says "Restarting locks Lockdown".
3. **The sign must also show on the locked screen** (`web-unlock-screen.tsx`). A locked tab never reloads by itself, so that is where a person most often meets it.
4. **Unicron's `UpdateStatusRow` fits loosely here.** It wants the kit's whole `UpdateStatus` (version, channel, check switch). The web vault has only "a new page is ready". Either feed it `state: "ready"` with `words` changed to Reload, or use a plain row. Your call.
5. **Call `holdReload(why)` around work a reload would lose** on a signed-out screen, and call the function it returns when done. Today the page is only "at rest" when it shows at least one typing field and all are empty, so the two waiting sign-in screens (security key, emailed link) are already left alone. If you add a field to either, add a hold.
6. **Keep `role="form"`/`aria-label="Sign in"` on the sign-in form** (the browser spec finds it through `e2e/steps/unlock.ts`), and the label "Login name".
7. **Desktop Settings → About already uses `UpdateStatusRow` and `AutoCheckSwitch`.** Nothing to change. The kit's channel can now also be `"local"`; Lockdown never reports it, so `update-client.ts` can keep its two.
8. **Cherry-pick:** the three commits apply in order on `648b893`. They touch no file the main checkout has open (`settings-view.tsx`, `web-settings-view.tsx`, `page-head.tsx`, `shell.test.tsx`, doc 64).

## What Sean must do

1. **Add the secret `RELEASES_TOKEN` to snds/lockdown** (Settings → Secrets and variables → Actions). The same fine-grained token the other repos use: snds/releases only, Contents read and write. Until it is there, the shared feeds are not written and the run says so.
2. **After the next merge, look at two pages:** `https://github.com/snds/releases/releases/tag/lockdown-main` (three update files, three `.sig` files, `latest.json`) and `.../tag/lockdown-server-main` (`latest.json` only).
3. **Decide where Lockdown's feed lives** (D745; `docs/plan/66-shared-feed.md` §6):
   - (a) Recommended. The app reads its manifest from `lockdown-main` on snds/releases. The by-hand download page stays on snds/lockdown. `main-build` stays as the bridge. A holder of the shared token could stop updates, and nothing more.
   - (b) Move the page too. A holder could then change what people download by hand, which nothing checks.
   - (c) Leave Lockdown on its own repo as a written exception. The shared feed is a mirror.
   The hosts rule is not weakened by any of these: it checks GitHub's hosts, not the repository.
4. **Say yes or no to D743** (the web vault reloads by itself only when signed out) and **D741** (only the signed update files go to the shared feed).
5. **Note the token's expiry date.** On that day the shared-feed steps turn red. Installed apps keep updating from `main-build`.
6. **Tag the kit** `v0.2.0` at `2a2a63f` in snds/app-updates. The two lines in `Cargo.toml` then become `tag = "v0.2.0"`.
7. **Later, in the kit:** a base address and extra fields in `release/write-manifest.py`, and one server-shape writer, so Lockdown's `write-manifest.py` and `write-server-manifest.py` can go.

## Left open

- The server does not read `lockdown-server-main` yet. It reads `server_image` in `main-build`'s manifest, which stays.
- A rerun of a merge whose shared-feed step failed does not retry it: the `main-build` step refuses a version already published and stops the job first. The shared feed catches up at the next merge.
- A reload right after sign-out, when a new build is known, would be a safe and useful moment. Not built.
- The docs that name the old address (doc 60 § endpoint, doc 61 §2, `docs/self-host.md` §13, `README.md` row 59) are still right, because nothing was switched. They change with the switch.

## Review

_2026-11-14. Independent review, Claude Opus 5.5, Claude Code, cloud. Read the contract, every patch on `wt/updates` from `648b893`, the kit at `2a2a63f`, and the main checkout (read only). Nothing was pushed. Nothing in `/home/user/lockdown` was touched._

**Verdict: sound. One must-fix found and fixed.** The first push to main publishes `main-build` exactly as before, then the shared feeds. A missing `RELEASES_TOKEN` skips with a notice and passes. No check was weakened, no secret is in a file, the hosts rule is unchanged (only a test line was added), and no screen file was touched.

### Fixed

| Commit | What |
|---|---|
| `abe6ac5` | `publish-feed.sh previous` took **any** failed `gh release view` (network, rate limit, 502) as "no release yet". It then wrote the manifest with no never-backwards check. For `lockdown-main` the `main-build` check covers it. For `lockdown-server-main` nothing did: a rerun of an old run during a GitHub blip could take that feed backwards. Now only GitHub's own "release not found" counts as a first run, and anything else stops the step. New test; it fails against the old script. Doc 66 §2 has the row. |

### Checked myself

| Check | Result |
|---|---|
| `python3 packaging/update/test_update_scripts.py` | 33 pass (32 before, 1 new) |
| Both workflows: YAML parse; `bash -n publish-feed.sh` | pass |
| vitest: `build-watch`, `build-watch-dom`, `build-stamp` tests | 34 pass (run with the main checkout's `node_modules` linked in for the run, then the link removed) |
| `tsc --noEmit -p tsconfig.node.json` (`build-stamp.ts`, `vite.config.ts`, the e2e spec) | pass |
| Kit at `2a2a63f` has every field the Rust patch uses (`local`, `expect_digests`, `images`, `before`, `after`) | yes |
| `supply-chain/` has no entry for the kit; `deny.toml` `allow-git` unchanged | yes, so no vet or deny change is needed |
| Files the branch touches vs. files the rebuild team has changed or open in `/home/user/lockdown` | no overlap |
| `web_vault.rs` serves `build.json` `no-store`, a missing file as 404; `index.html` `no-store`; `assets/` immutable; no service worker | yes, so no old build is pinned |
| Shared publish steps match the kit's own proven publish (`release-main.yml` lines 486 to 504) | same calls, same order |

Not run: `cargo check` (the author ran it; I changed no Rust), the browser spec, `actionlint`, `shellcheck`.

### Questions (judgment calls, not changed)

1. **A rerun can't repair the shared feed.** If the first shared publish fails (say the token isn't scoped to snds/releases), "Re-run" stops at the `main-build` step, which refuses a version it already has. The shared feed waits for the next merge. Fine as is? Or should the `main-build` step pass when the exact same manifest is already there, so a rerun reaches the shared steps?
2. **The decision ledger.** D740 to D746 live only in doc 66. Earlier slices (D690 to D692) added their rows to `docs/plan/decisions.md` in the same pull request. The redesign slices on this branch (D700 and up) haven't either. Add them all at merge, in one place, so the rebuild team and this branch don't both append to the table's last line?
3. **Where the token runs.** `main-channel` runs `pnpm install` before the steps that get `RELEASES_TOKEN`. The kit keeps its publish job free of any install. This is not a real widening: the same job already holds the signing key and `contents: write`. But a separate small job (download the `shared/` folder as an artifact, then publish) would keep the long-lived cross-repo token away from install scripts. Worth it?
4. **The contract says "reload only when locked" (A2b).** This branch reloads only when signed out (D743), because a reload turns a locked tab into a full sign-in with the Secret Key. That is stricter and right. The contract's Lockdown line should be changed to match.
5. **The build id** is a hash in a `<meta>` tag, not a commit in a Vite `define` as the contract says. It is the page's own id and stays reproducible. Change the contract to allow either?

### For the rebuild team

The notes above (1 to 8) stand. Nothing to add.
