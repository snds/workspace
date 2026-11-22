# Warpcore on the shared update flow

_2026-11-14. Claude (Fable 5.2), Claude Code, cloud. Worktree `/home/user/wt/warpcore-updates`, branch `wt/updates`, cut from `540e77b`. Nothing pushed. The main checkout was only read._

## The short version

Open pages now learn of a new front end and reload for it at a safe moment. The server side was already on the contract and did not change.

One correction to the audit: W1 said open pages never learn of a new build. They did, in a simpler way. `apps/web/src/shell/new-version.tsx` fetched the page's own HTML and compared the hashed file names. It reloaded the moment the tab came back into view, and did not know about streaming replies or sends. That is now replaced by the contract's way.

## What changed (5 commits)

| Commit | What |
|---|---|
| `4cb56ab` | **W1, build name.** `apps/web/vite.config.ts` writes `build.json` and puts the same name in the page. `deploy/nginx.conf` serves `/build.json` with `no-cache`, and as a 404 when missing (never the app's fallback page). `.github/workflows/ci.yml` checks both on the built web image, plus `sw.js` no-cache. |
| `c856b20` | **W4.** `apps/web/src/shell/can-reload.ts`: `canReloadNow()`, `reloadHolds()`, `holdReload()`, `useReloadHold()`. Fed by `chat/conversation-state.tsx` (reply being written, message waiting to send, draft that failed to save) and `chat/api.ts` (anything being sent, which covers every task call). |
| `71c5463` | **W1 and W2, the watch.** `apps/web/src/shell/build-watch.ts`. `main.tsx` starts it and listens for `vite:preloadError`. `new-version.tsx` keeps its exports; `useNewerBuild()` now reads the watch. `e2e/settings.e2e.ts` moved to the new way, with two new tests. |
| `f9cf939` | **W3.** `e2e/offline.e2e.ts`: the service worker never answers `build.json` or `/api/`, online or offline, and keeps neither in any cache. `sw.js` itself needed no change. |
| `f7f19eb` | `deploy/updates.md`: what an open page does, and the helper protocol note (W7). |

## Where I chose differently from the contract's words

1. **The build name is a meta tag, not a Vite `define`.** A name inside the bundle changes the bundle it names. It would also need the commit, and the Docker build has no `.git`. A commit id would also ask every page to reload after an API-only release, which the contract forbids. So the name is a hash of the built files' names, written into `index.html` and `build.json` after bundling. It changes only when the front end changes. The wire format (`build.json`, `{"build": "<id>"}`) is the contract's.
2. **An unsent chat draft does not block a reload.** Drafts are saved on every keystroke and come back after a reload (a browser test proves it). A draft blocks only when saving failed (a private window). Typing in any field still blocks.
3. **A lazy file that fails to load skips the "idle" part of the quiet rule.** The person just clicked, so they are never idle. The page reloads as soon as `canReloadNow()` says yes and it has not already reloaded for that build. Otherwise it sets `blocked: true` for the "Reload to continue" sign.
4. **The existing "Update automatically" switch is kept.** Off means the page only offers Reload. This is Sean's question 5.
5. **`assetsIn()` and its 3 unit tests were removed** with the old way they tested. 26 new unit tests replace them.

## How it was checked

- `tsc --noEmit` in `apps/web`: clean.
- `vitest run` in `apps/web`: 28 files, 335 tests pass (new: `build-watch.test.ts`, `can-reload.test.tsx`, `chat/reload-holds.test.ts`).
- `vite build`: `dist/build.json` and the meta tag carry the same name.
- Browser tests, Linux Chrome, port 5391: the full suite, 434 pass. This includes the new ones: a glance away only offers; a lazy file gone with the old build reloads onto the new one; the worker never answers `build.json` or the API.
- The worker test was tried against a worker changed to keep `build.json`. It failed, as it should. The change was undone.
- `pnpm lint:tokens`, `pnpm perf:bundle`, `pnpm ds:ratchet`: pass. `deploy/release/manifest.test.mjs`: 6 pass.
- `ci.yml` parses as YAML.
- **W7:** read `apps/api/src/updates/helper.ts` against the kit's `host-helper/src/protocol.rs` at `2a2a63f`. Domain string, paths, the four headers, both signing inputs and `expect_digests` match.

## What was not checked

- `deploy/nginx.conf` on a real nginx. There is no Docker daemon or nginx here. The new CI step proves it on the next run that builds the web image.
- The new CI step itself, and the publish job. They run only in CI. `actionlint` is not installed.
- `pnpm check` as one command. Each of its steps was run by hand instead, the API and other packages' tests excepted (not touched).
- Update and Reload against the real helper on Unraid (W6).
- A real deploy seen from a real open tab or the installed phone app.

## Notes for the rebuild team (no screen was edited)

- **The sign.** `useBuildWatch()` from `shell/build-watch.ts` gives `{ running, offered, blocked }`. Show one quiet "New version ready · Reload" item in the shell when `offered` is set. When `blocked` is true the words are "Reload to continue". The action is `buildWatch.reload()`. Today's `NewVersionBanner` still works and can stay until then; `useNewerBuild()` returns `offered`.
- **W5.** `settings/server-updates.tsx` is hand-built. Use Unicron's `UpdateStatusRow` with `words={{ label: "Server" }}` and `AutoCheckSwitch`. In Settings on the web, the same row in its `ready` state with **Reload** for the page's own build.
- **After an owner's Update or Reload ends,** `server-updates.tsx` reloads the page itself. Keep that, or call `buildWatch.checkNow()`.
- **Screens that hold unsaved work** add one line: `useReloadHold("words", held)` from `shell/can-reload.ts`. Known ones not covered while unfocused: the free-text answer in `tasks/task-question.tsx`. New Task is covered while its dialog is open. Docs editors are covered while focused.
- **Settings copy.** "A new version loads when you come back to the app, unless you're typing" is now a little off. It loads after a minute away or five minutes untouched, and never mid-reply or mid-send.
- `can-reload.ts` holds a reload on `/settings` and `/spend` by path, as the old code did. If those addresses change, change it there.
- `thisVersion()` in `new-version.tsx` still names the build from the script's hash. `useBuildWatch().running` is the build's real name if Settings should show that instead.

## What Sean must do

- **No new CI secret.** `RELEASES_TOKEN` is already set on snds/warpcore.
- **On Unraid (W6):** `deploy/updates.md` steps 3 to 7, and `WARPCORE_OWNERS=<sign-in email>` in `deploy/.env`. The helper needs a read-only registry token (`read:packages`) in its own Docker config, and `keygen` writes `HOST_HELPER_STACK` and `HOST_HELPER_KEY` into `deploy/.env`. Until then Update and Reload are unproven on the real host.
- **After the next deploy of the web image:** open pages on the old build learn of it through the old check one last time. From then on they use `build.json`.
- **Answer question 5** in the contract (reload by itself, or only offer). The switch already lets each person choose.
- **Merge:** cherry-pick `540e77b..81caea7` (six commits: the author's five and the review's one) onto the rebuild branch. They touch no file the rebuild has open today.

## Review

_2026-11-14. Independent reviewer: Claude (Fable 5.2), Claude Code, cloud. Same worktree and branch. Nothing pushed. The main checkout was only read._

**Verdict: good to merge, with one review commit added (`81caea7`).** The author's summary holds up. I reran the checks myself.

### What I fixed (commit `81caea7`)

1. **An open doc could be reloaded with edits not yet sent.** The live editor keeps edits only in the page until they reach the server. While the connection is away it even says "Keep this open, and your edits will sync when it's back". The hold only counted an editor that had focus. Now any editable region on the page holds a reload (`shell/can-reload.ts`, one line, with a test). No screen file was touched. The cost: a tab with a doc open for editing never reloads by itself. It still shows **Reload**.
2. **Wheel scrolling did not count as use.** Someone reading down a long reply with the wheel, with no key or click for five minutes, counted as away and could be reloaded mid-read. `wheel` is now one of the inputs (`shell/build-watch.ts`, with a test).
3. **A change to `index.html` alone did not change the build name.** The name was a hash of the built files' names only. It now also covers the page as it stands before the name goes in (`vite.config.ts`). Open tabs learn of such a build too.
4. `deploy/updates.md` says all three.

### What I checked and found right

- **Publish path:** not changed by this work. `deploy/release/publish.sh` still pushes images, writes `latest.json` last, and moves `:main` first. Without `RELEASES_TOKEN` it writes a summary and exits 0. It does not fail. `needs: [check, backup]`, one publish at a time, `contents: read`.
- **The new CI step** only runs when the web image is built, and only reads from a local container. It fails if `build.json` is missing, names another build than the page, or is cacheable. `ci.yml` parses as YAML. `plan.sh` already counts `apps/web` and `deploy/nginx.conf` as web inputs, so this change rebuilds the web image on the first push.
- **No weakened check.** No CSP, signature or supply-chain rule changed. No test was skipped. The three `assetsIn` tests left with the code they tested. The old browser tests were moved to the new signal, not loosened.
- **No secret or key** in any changed file.
- **No host rule widened.** The page fetches only its own `/build.json`, with `redirect: "manual"`, so an expired Cloudflare Access sign-in reads as "can't tell".
- **No old-feed bridge needed.** The feed did not move. Pages on the old build learn of the new one through the old check (it compares `index.html`), once.
- **Caching:** `build.json`, `index.html`, `sw.js` are `no-cache`. `/build.json` is a 404 when missing, never the app page. The service worker has no rule that matches `build.json`, and a browser test proves it.
- **No reload loop:** once per build per tab, kept in `sessionStorage`.
- **Collision with the rebuild:** the rebuild branch is still at `540e77b`, with uncommitted work in 13 files and 9 new ones. None is a file this branch touches. The closest are `shell/shell.tsx` and `shell/keys.ts`, which this branch does not edit.

### Checks I ran (after my commit)

- `tsc --noEmit` in `apps/web`: clean.
- `vitest run` in `apps/web`: 28 files, 337 tests pass (2 new).
- `vite build`: `build.json` and the meta tag carry the same name.
- Browser tests `settings`, `offline`, `reload-safe` on port 5397, Linux Chrome: 33 pass. Server stopped, `dist` removed.
- `deploy/release/manifest.test.mjs`: 6 pass.
- Not run: the full browser suite, `pnpm check` as one command, nginx itself, the CI step, the publish job. `actionlint` is not installed.

### Questions left open (judgment calls)

1. **Text typed into a field and then left** (the free-text answer in `tasks/task-question.tsx`) still does not hold a reload once focus moves away. This is the old behavior, not new. The fix is one line in that screen: `useReloadHold("an answer is half written", text !== "")`. It is a note for the rebuild team, because it is a screen file.
2. **The editor hold is the broad kind.** The exact one is in `canvas/canvas-editor.tsx`: hold while `provider.hasUnsyncedChanges` or while the state is "away". If the rebuild team adds that, the broad rule in `can-reload.ts` can go, and tabs with a synced doc open will reload by themselves again. Sean's call whether that matters.
3. **Files in `apps/web/public/`** (`sw.js`, the manifest, icons) are not part of the build name. A change to `sw.js` alone reaches browsers through the browser's own worker check, not through a reload. That seems right. Say so if not.
4. **Sean's question 5** stands: reload by itself, or only offer. The switch lets each person choose; the default is on.
5. **The Settings copy** ("A new version loads when you come back to the app, unless you're typing") is now a little off. It is screen text, so it is left for the rebuild team.
