# Vale on the shared release and update flow: hand-off

_2026-11-14. Claude (Fable 5.2), Claude Code, cloud. Worktree `/home/user/wt/vale-updates`, branch `wt/updates`, four commits on top of `eb782e9`. Nothing was pushed. The main checkout `/home/user/Vale` was only read._

## In short

- Vale's desktop app already followed the shared flow. Its gateway and its open web pages did not. They do now, in code, on this branch.
- Every kit pin names one commit (`2a2a63f`).
- Pull requests that touch the desktop release path now dry-run it.
- The gateway's image is also announced on snds/releases (`vale-gateway-main`), and a gateway reads both the new feed and the old one.
- A browser tab left open on a gateway now learns of a new build and reloads by itself when that is safe.
- No screen was edited. Three things wait for Sean (bottom).

## The commits

| Commit | Gap | What |
|---|---|---|
| `3789777` | V1 | Every kit pin at `2a2a63f`: `apps/web/src-tauri/Cargo.toml`, `apps/gateway/Cargo.toml` (rules and helper client), `ci.yml` (`uses:` and `kit-ref`), `Cargo.lock`. The lock file changes only for the kit. No `Channel::Local` arm was needed (Vale matches no `Channel`). What was needed: the helper's request and reply gained fields; the gateway sends `expect_digests: None` (it has one image) and the test's fake helper fills the new reply fields. |
| `1d48838` | V2 | `ci.yml`: new job `release-plan`; `release-main` runs on a push to main, and on a pull request that touches `apps/web/src-tauri/`, `Cargo.lock`, `pnpm-lock.yaml` or `ci.yml`. The kit makes a pull-request run a dry run by itself. |
| `fb56e1a` | V3 | `gateway-image.yml` writes the bridge (`gateway-main` on snds/Vale, unchanged) and then the feed (`vale-gateway-main` on snds/releases, server shape). New `tools/gateway-feed/manifest.py` with tests. New `apps/gateway/src/feed.rs`: reads both shapes, offers the newer of the two. ADR-0090 (Proposed). |
| `a3732ac` | V4 | `apps/web/build-stamp.ts` (the build's id in the page and in `build.json`), `lib/build-watch.ts` (rules), `lib/build-watch-dom.ts` (wiring), `lib/can-reload.ts`, the gateway's `/build.json`, tests, ADR-0091. |

## Three choices that differ from the brief, and why

1. **The gateway reads both feeds, not only the new one.** `RELEASES_TOKEN` is a fine-grained token, and those expire. The day it does, the new feed stops moving while the old one keeps going. A gateway reading only the new feed would say "up to date" forever, with no error. Reading both and taking the newer costs one more small `GET` every six hours and has no such hole. Both are on GitHub's hosts; the hosts rule is unchanged.
2. **The build id is a hash of the built files, kept in a `<meta>` tag, not a commit in a Vite `define`.** The contract wants an id that is the front end's own, so a gateway release that didn't touch the front end asks nobody to reload. A commit id changes on every push. Also, the Docker build has no git. A hash of the output can't be inside the scripts it is made from, so it sits in the page. Same purpose, same file name (`build.json`), same shape.
3. **ADR numbers 0090 and 0091, not 0088.** The rebuild team has an uncommitted `0088-date-parts.md` in the main checkout. I left 0088 and 0089 free.

## How it was checked

| Check | Result |
|---|---|
| `cargo check --locked -p vale-gateway --all-targets` | passes |
| `cargo clippy --locked -p vale-gateway --all-targets -- -D warnings` | clean |
| `cargo check --locked -p vale-shell` and `--tests` | passes on the new pin |
| `rustfmt --check` on `feed.rs`, `updates.rs`, `tests/updates.rs` | clean |
| `feed.rs` tests, run on their own in a small scratch crate (the file needs nothing of the gateway) | 5 pass, plus 1 one-off test that read the file the workflow script wrote |
| `python3 tools/gateway-feed/test_manifest.py` | 7 pass |
| The new publish step, run against a stand-in `gh` | 8 cases as expected: no token (skipped, exit 0), a token that can't read (fails), first publish, rerun, older run, newer run, unreadable published manifest (fails, nothing uploaded), release with no manifest |
| `pnpm --filter web test` (`node --test`) | 18 pass |
| `tsc -b`, `oxlint`, `vite build` | pass; two builds of the same source gave the same id |
| The build watch in real Chrome against the built app, clock driven | 12 of 12: one ask at load; another after 15 minutes; no reload on the same build; none on an HTML answer; none after 16 idle minutes with unsent words in a text box, and the words were still there; one reload once they were gone; no second reload for the same id |
| Both workflows: YAML parse, `bash -n` on every `run:` block | pass |
| The `release-plan` filter | tried by hand on sample path lists |
| `Cargo.lock` | `cargo metadata --locked` accepts it |

## What was not checked

- **`cargo test -p vale-gateway` was not run** (the machine rule: no full Rust builds). So these compile but did not run here: the new unit test in `updates.rs` (both feeds through `Updates`), the changed assertions in `tests/updates.rs`, and the `/build.json` part of `gateway_end_to_end`. CI's `core` job runs them.
- **No publish ran.** They run only on a push to main. The first push is the end-to-end test of the `vale-gateway-main` step.
- **The pull-request dry run has not run on GitHub.** It first runs on the pull request that carries this branch (it touches `ci.yml`).
- **`actionlint` and `shellcheck` are not installed here.**
- **`pnpm ds:ratchet`** was not run (the dsa tool can't be fetched in this session). No component file was touched.
- **Docker image checks** (`images` job, `gateway-image.yml`): the new `/build.json` lines were not run; no Docker build here.
- Whether the kit's own CI is green at `2a2a63f`.

## Notes for the rebuild team

No screen file was edited. `apps/web/src/main.tsx` got two lines (it starts the watch).

1. **Settings → About** (`apps/web/src/features/updates/about-section.tsx`) is hand-built. Use Unicron's `UpdateStatusRow` and `AutoCheckSwitch`, fed the kit's `UpdateStatus` as it is.
2. **Settings → Gateway updates** (`apps/web/src/features/gateway-updates.tsx`) is hand-built. Use the same row with `words={{ label: "Server" }}`.
3. **New: the "new version ready" sign on the web.** One quiet mark in the shell and, in Settings → About on the web, the Unicron row in its `ready` state with **Reload**. Never a dialog, never a countdown. From `@/lib/build-watch-dom`:
   - `useBuildWatch()` gives `{ current, latest, ready, needed, checkedAt }`, or `null` where the watch doesn't run (Tauri, `vite dev`).
   - `ready` means offer **Reload**. `needed` means say "Reload to continue".
   - `reloadForNewBuild()` is the Reload action.
   - `app/update-mark.ts` (`useUpdateMark`) is the natural place for the mark: add `useBuildWatch()?.ready`.
4. **After an owner's Update or Reload finishes** (Settings → Gateway updates, when the gateway is back), call `checkBuildNow()`.
5. **`canReloadNow()` needs feeding** (`@/lib/can-reload`). It already asks: unsaved writing in a pane form (the leave guard), a focused field or editor with text, anything with `role="dialog"`, `role="alertdialog"` or `aria-modal="true"`, and any mutation in flight. A screen with other work in flight (an upload, an answer still arriving) wraps it in `const release = holdReload("why")` and calls `release()` after. A screen that keeps drafts registers `beforeReload(save)`.
6. **If the form layer does not render `role="dialog"`,** tell `canReloadNow()` another way, or a reload could close a form with unsaved writing.
7. **Cherry-pick:** the four commits apply in order. Expect one small conflict in `docs/architecture.md` (two new table rows after 0087; the rebuild branch also adds there). `apps/web/package.json` gains one script line (`test`).

## What Sean must do

No new secret. `TAURI_SIGNING_PRIVATE_KEY` and `RELEASES_TOKEN` are already set on snds/Vale.

1. **Say yes or no to ADR-0090:** may the gateway's feed live on snds/releases (`vale-gateway-main`), with `gateway-main` on snds/Vale kept as the bridge? Merging the branch is the yes. The trade is in the ADR ("Who can write the feed now"): anyone holding `RELEASES_TOKEN` could break that feed or show a version that doesn't exist; they could not make a gateway run another image or go back to an old one. If no: drop commit `fb56e1a`, or keep it and delete the last step of `gateway-image.yml`; gateways then read the bridge alone and nothing else changes.
2. **Check `RELEASES_TOKEN`'s expiry date** and note it somewhere. When it expires, the desktop release turns into a dry run and the gateway's feed step fails loudly. Gateways keep updating through the bridge.
3. **Install the host helper on Unraid, run its step 5, then accept ADR-0078.** Update and Reload are still tested only against a fake helper. The helper to install is the one at kit commit `2a2a63f`.
4. **Tag the kit** `v0.2.0` at `2a2a63f` in snds/app-updates (its README already names that tag). The crate pins then become `tag = "v0.2.0"`; the workflow stays pinned by commit.
5. **Later, in the kit:** a shared server-shape manifest writer, so Vale's `tools/gateway-feed/manifest.py`, Lockdown's and Warpcore's copies can go.

## Left open

- **Hashed files are served with no `Cache-Control`.** The contract wants `immutable` on `/assets/*`, and a missing asset should be a 404, not the app page. Not done: it changes how the gateway serves files, and the gateway's tests could not be run here. Small, in `router` in `apps/gateway/src/lib.rs`.
- **The quiet-reload rule itself** is question 5 in the contract. The times are constants at the top of `lib/build-watch.ts`. To only ever offer, make `reloadIfQuiet` return `false`.

## Review

_2026-11-14. Independent review by Claude (Fable 5.2), Claude Code, cloud. Same worktree and branch. One commit added: `7e2e248`. Nothing was pushed. `/home/user/Vale` was only read._

**Verdict: good to merge once Sean answers ADR-0090.** The publish paths hold up. Two things were wrong and are fixed.

### Fixed (commit `7e2e248`)

1. **A gateway test would have failed in CI.** `the_manifest_digest_is_read_only_when_well_formed` (`apps/gateway/src/updates.rs`) used the version `"1"`. Since this branch, `digest_of` reads a whole manifest, and `"1"` is not a version. The first assertion would have failed in the `core` job. The author could not see it: `cargo test` was not run. The fixtures now use `"1.0.0"`, and two assertions were added (no readable version means no digest; the server shape's digest is read). No assertion was removed. Publishing does not `need` the `core` job, so this would have made CI red without stopping a release.
2. **A hidden tab could reload and drop typed words.** The reload was held only by a field that had the caret. A field typed in and then left did not hold it: a visitor's name on the booking page, or half of a new account's settings. Now any field with words in it holds the reload (`fieldHoldsWords` in `lib/can-reload.ts`, one new test, 19 in all). An editor still counts only while it has the caret. ADR-0091 was updated.
3. **Docs:** the 0078 row in `docs/architecture.md` named the old helper pin.

### Checked by the reviewer

| Check | Result |
|---|---|
| `python3 tools/gateway-feed/test_manifest.py` | 7 pass |
| `pnpm --filter web test` (`node --test`) | 19 pass after the fix (18 before) |
| `tsc` on `apps/web`, `oxlint` on the changed files | pass (run against the main checkout's installed packages, read only) |
| `feed.rs` tests in a scratch crate, plus the changed `digest_of` test | 6 pass; the old fixture was shown to read as `None` first |
| The `vale-gateway-main` step against a stand-in `gh`, written afresh | 8 cases as the author said: no token (skipped, exit 0), token can't read (fails), first publish, rerun, older run, newer run, unreadable published manifest (fails, nothing written), release with no manifest |
| Both workflows: YAML parse, `bash -n` on every `run:` block | pass |
| `curl -fsI … \| grep -q` under `pipefail` (the new image check) | 300 runs against a local server, no failure |
| Kit `7173200` to `2a2a63f`: workflow, scripts and `src/` | no difference, so the pin move changes nothing in the desktop publish |
| Kit workflow on a pull request | read: it never passes the real key to a build unless the run publishes, and it publishes only on a push to the default branch |
| Kit `Feed`, `Channel::endpoint`, `UpdateRequest`, `UpdateReply` against the gateway's use | match |
| Docker build | `COPY apps/web` takes `build-stamp.ts`; `dist/` (with `build.json`) is copied whole |
| The form layer on a desktop and a phone | both are Base UI dialogs (`role="dialog"`), so an open composer or editor holds the reload. Note 6 above is not a live risk today. |
| Secrets in the diff | none |
| Hosts rule, signature checks, CSP | not touched |
| Screen files | none touched; `main.tsx` gains two lines |

### Not checked

- `cargo check` and `cargo test -p vale-gateway` were not run (4.9 GB of disk left on a shared machine). The Rust change is test text only. CI's `core` job is the first real run of the gateway's tests on this branch.
- The widened field check was not tried in a browser. Its rule is tested in `node --test`; the DOM part is six lines.
- No publish ran, and `actionlint` is not installed.

### Questions (judgment calls, not fixed)

1. **An expired `RELEASES_TOKEN` fails the Gateway image run** (after the bridge is written and `:main` has moved). A missing one only skips. The contract says a missing secret never fails a push; it does not speak of an expired one. Loud seems right. Say if it should be a warning instead.
2. **Filled fields now hold the reload on any screen**, saved text too (a Settings page full of fields). The page still offers Reload there. This trades fewer reloads by itself for no lost words. If that is too careful, screens can mark fields that hold only saved text.
3. **The static demo reloads by itself too.** A reload there may reset what a visitor did in the demo. Should the demo only offer?
4. **Files in `public/` are not in the build id.** A deploy that changes only one of them asks nobody to reload.
5. **Still open from the author:** hashed files have no `Cache-Control: immutable`, and a missing asset gets the app page, not a 404. It pins nothing, so it was left. It needs a gateway build to test.
6. **The sign does not exist yet.** Until the rebuild team adds it, an open page reloads by itself when quiet but shows nothing when it cannot. `checkBuildNow()` after an owner's Update is also theirs to wire.

For the rebuild team, one addition to the notes above: the cherry-pick is now five commits.
