# Synapse on the shared release and update flow: hand-off

_2026-11-14. Claude (Fable 5.2), Claude Code, cloud. Nothing was pushed. Nothing was written to snds/app-updates or snds/releases. No file in `/home/user/synapse` or `/home/user/workspace` was edited._

## The short version

- Gaps S1 to S4 are closed in code. S5 needed nothing.
- **D198 stands.** Synapse still updates from the Mac's own rebuild. Nothing publishes to `sy-main`.
- The web feed is ready to turn on, and stays off until Sean makes the key.
- Synapse has no web front end on a server. Its page ships inside the app, so contract part A2b (the open web page) does not apply. A new page arrives with a new build.

## Where the work is

| Repo | Worktree | Branch | Base |
|---|---|---|---|
| snds/synapse | `/home/user/wt/synapse-updates` | `wt/updates` | `9837556` (the rebuild branch's head when I started) |
| snds/workspace | `/home/user/wt/workspace-synapse-updates` | `wt/synapse-updates` | `18c36731` |

### Synapse commits (oldest first)

| Commit | Gap | What |
|---|---|---|
| `98ada47` | S1 | Kit pin `24517a6` to `2a2a63f` in `app/src-tauri/Cargo.toml`, and the one matching line in `Cargo.lock` |
| `14ed5ba` | S4 | `build.rs` builds in `updater.pub` when the file exists. `tauri.conf.json` gets `plugins.updater` (signed versions only, passive Windows installer). `lib.rs` reads the key (`key: built_in_key()`), registers the kit's updater plugin, and has three new tests |
| `8fb45d5` | S4 | Took the app's name out of the new code, so the name ledger passes with no ledger change |
| `70f3084` | S2 | `scripts/release-dry-run.py`, run at the end of the Linux `checks` job. The kit's `release-main` workflow with `publish: false`, by hand only |
| `05603f8` | docs | `docs/updates.md`: how the app updates, what CI proves, how the web feed turns on |

### Workspace commit

| Commit | Gap | What |
|---|---|---|
| `9b0e5ca8` | S3 | `09-tools/review-refresh.py`: `staged.json`'s version is now `<x.y.z>-main.<commit time, UTC>`. Display only. Three new self-test lines |

Files touched in Synapse: `.github/workflows/ci.yml`, `Cargo.lock`, `app/src-tauri/Cargo.toml`, `app/src-tauri/build.rs`, `app/src-tauri/src/lib.rs`, `app/src-tauri/tauri.conf.json`, `docs/updates.md`, `scripts/release-dry-run.py`. No screen file. No decision-log row (the rebuild branch is adding rows there, so a new row would collide).

## What changed, in plain words

**S1, the pin.** Every app now pins the same kit commit. The kit's `src/` is the same at both commits, so only the pin moved. I edited the one lock line by hand: `cargo update` also rewrote 12 unrelated `windows-sys` lines, which I did not want.

**S4, the key.**
- With no `updater.pub`, the build has no key and the web feed is off. That is today.
- With the file, the key is built in. A build then follows `sy-main` only if its version is a stamped `-main.` one and it has no local channel. So the Mac's rebuild never follows the web feed.
- I added `.plugin(updates_kit::plugin())`. The task did not list it, but the kit's web path needs it: without it a keyed build would fail the first time it checked.
- `RELEASE_KEY_ID` is `None`. A test fails if `updater.pub` is committed and the ID is not set, or the other way round. So the key and its ID land together.
- The window gets no updater permission. A test holds that, and the two config rules.

**S2, the dry run.** `scripts/release-dry-run.py <kit checkout> --tauri <CLI>` does this in about 3 seconds, with no build:
1. Refuses a kit checkout that is not the pinned commit. Checks the three kit pins in `ci.yml` match it.
2. Runs the kit's own script tests.
3. Works out the version a push would get, the way the kit's workflow does.
4. Runs the kit's `stamp-version.py` on a copy of the repo's tracked files. Checks the version in `tauri.conf.json`, that nothing else in that file moved, that all 14 workspace crates took the version, and that `cargo metadata --locked` still agrees. Checks a second stamp is refused.
5. Makes a throwaway key, signs a stand-in installer bound to the version, and checks the signature (and that a changed file fails). Runs the kit's `write-manifest.py`, checks the `latest.json`, and checks the same version twice is refused.

The by-hand job is `release-dry-run` in `ci.yml`. It runs only from "Run workflow" with **Release dry run** ticked. It passes no secret. Windows by default; the platform list is an input.

**S3, the version.** The Mac's rebuild wrote `0.1.0`. It now writes `0.1.0-main.20261114184624`, like every other app. A version that is not a plain `x.y.z`, or a commit with no time, is left as it is.

## How it was checked

| Check | Result |
|---|---|
| `cargo check -p sy-app --tests --locked` | Passed. `target/` deleted after |
| `cargo clippy -p sy-app --all-targets --locked -- -D warnings` | Passed |
| `cargo fmt --all --check` | Passed |
| `cargo metadata --locked` (the hand-edited lock agrees) | Passed |
| `python3 scripts/release-dry-run.py /home/user/snds/app-updates --tauri <the CLI>` | Passed, all five parts. The kit's 15 script tests pass inside it |
| The same script against the kit at another commit (`7173200`) | Refused, as it should |
| `python3 scripts/name-ledger.py` | OK, no ledger change |
| `python3 scripts/check-schemas.py` | OK |
| YAML parse of `ci.yml` | OK: 5 jobs, 2 inputs |
| `python3 09-tools/review-refresh.py --self-test` (workspace worktree) | All 44 pass (41 before) |
| The page's update tests, `src/lib/updates.test.ts` | 8 pass. Run read-only in the main checkout, where the two files are the same as mine. It proves the five commands and the event |

## What was not checked

- **The three new Rust tests were not run.** They compile. Running them needs a full build of the app crate, which the machine rules forbid. CI's `cargo test -p sy-app` runs them.
- **The app was not run.** So the updater plugin's start-up with the new config is unproven here. Vale ships the same config block and the same plugin call.
- **No workflow was run.** `actionlint` is not installed, and a try at fetching it was refused, so `ci.yml` had a YAML parse and a careful read only.
- **The by-hand release job may fail early.** See "Known gaps" below.
- **`cryptography==50.0.2`** is what CI installs for the signature check. I ran the check here with 50.0.1.
- **The engine's name ledger** (`cargo run -p sy -- names .`) was not run; the Python one passes.
- **The workspace harness** (`09-tools/workspace-harness.py`) did not finish in three minutes on this machine, so I stopped it. The change is one tool file; its self-test passes.
- Whether the kit's own CI is green at `2a2a63f`.

## Notes for the rebuild team

- **Nothing to change in a screen.** `AboutSection.tsx` already uses `UpdateStatusRow` and `AutoCheckSwitch`, the five commands, and Reload restarts the service.
- **No "new version" badge for a web page is needed.** Synapse has no served page.
- **One wording the row will start to show.** Once a key exists, a Windows or Linux build with a plain version says the stable channel is not built yet, where today it says the build has no key. Both come from the kit's words. No screen work.
- **The event is `sy:update`**, not `sy://update` as the contract's pattern would give. That is on purpose: `sy://` is the secret-reference scheme. Leave it.
- **Cherry-pick order:** the five Synapse commits apply in order. They touch no file under `app/src/`. `Cargo.lock` and `ci.yml` are the two places a conflict could come from.
- **If you add a file that names the app,** the name ledger wants it listed. My new files avoid the name for that reason.

## What Sean must do

Nothing is needed to keep today's updates working. These turn the web feed on, when he wants it.

1. **Make the key** (from `app/`): `npm run tauri signer generate -- -w ~/.tauri/sy-updater.key`. Keep the private half in the password manager. Never commit it.
2. **Commit the public half** as `app/src-tauri/updater.pub`, and set `RELEASE_KEY_ID` in `app/src-tauri/src/lib.rs` to the ID the command printed. A test fails until both are there.
3. **Add repo secrets on snds/synapse:**
   - `TAURI_SIGNING_PRIVATE_KEY`
   - `TAURI_SIGNING_PRIVATE_KEY_PASSWORD`, only if the key has a password
   - `RELEASES_TOKEN`: a fine-grained token, snds/releases only, Contents read and write
4. **Turn the job on** in `ci.yml`: run `release-dry-run` on a push to `main`, make it need `checks`, pass the three secrets, remove `publish: false`.
5. **Merge the workspace commit** (`9b0e5ca8`) so the Mac's rebuild writes the new version form. The Mac picks it up on its next pull.

### Decisions that are his

- **D198 is not overridden.** CI-built Mac bundles wait for the paid Apple membership. They then also need a kit change: its workflow signs ad hoc and has no step for a Developer ID or a provisioning profile.
- **Should a Windows-only `sy-main` start now?** Windows has no local channel, so the Windows build has no update source at all today. It needs no Apple membership. It needs steps 1 to 4, paid Windows minutes on a private repo, and the installer fix below.

### Known gaps before publishing can work (none are fixed here)

- **The kit's workflow may not find the lock file.** It turns on npm caching with no path, and Synapse's `package-lock.json` is in `app/`, not at the root. I think the by-hand run stops at that step. The fix belongs in the kit (an input for the lock file's path), which I could not write to.
- **The Windows installer has no service in it.** CI builds the app and `sy-service.exe` as two loose programs today. An installer must carry the service beside the app.
- **The Mac's helper app is built for one chip.** `app/scripts/tauri.mjs` builds the service for the machine's own chip; the kit builds a universal bundle.

## Review

_2026-11-14. Independent review: Claude (Opus 5.5), Claude Code, cloud. Read the contract, every patch on `wt/updates` since `9837556`, and the workspace commit `9b0e5ca8`. Nothing pushed. No file in the main checkouts was touched (reads only)._

**Verdict: sound. No must-fix.** One wrong instruction in the docs, fixed. Nothing publishes, so nothing can publish the wrong thing on the first push to `main`.

### Checked myself

| Check | Result |
|---|---|
| `scripts/release-dry-run.py <kit> --tauri <CLI>` | Passed, all five parts, 3 s. Kit's 15 tests pass inside it |
| `actionlint` 1.7.7 on `ci.yml` (installed in a scratch venv) | Clean |
| Kit `release-main.yml` at `2a2a63f`: every input the caller passes exists; all three secrets are `required: false`; it asks only `contents: read` | Yes. So the by-hand job can't break the file for every other run |
| `cargo metadata --locked` (the hand-edited lock line) | Passed |
| `cargo fmt --all --check`, `scripts/name-ledger.py` | Passed |
| `review-refresh.py --self-test` (workspace worktree) | All passed |
| `cryptography==50.0.2` exists, released 2026-09-30 (over two weeks) | Yes |
| Tauri updater plugin 2.14.1: empty `endpoints` and empty `pubkey` load without error; setup does no check | Yes (read its config parser) |
| Kit `start`: the local channel wins over the web feed; with no key and no local channel nothing runs | Yes |
| Kit `staged.json` reader: `version` is never parsed or compared | Yes, so S3 is display only |
| `AboutSection.tsx` already uses `UpdateStatusRow` and `AutoCheckSwitch` (S5) | Yes |
| Rebuild branch moved any file this branch touches since `9837556` | No. The commits apply cleanly |
| No secret or key in any file; no check, CSP or test weakened | None found |

### Fixed (commit `3229e71`)

- **The docs told Sean to copy a key ID the command doesn't print.** I ran `tauri signer generate`: it prints only the two file paths. The ID is on the decoded `updater.pub`'s first line. `docs/updates.md` step 2 now gives `base64 -d app/src-tauri/updater.pub | head -1`. The comment on `RELEASE_KEY_ID` in `lib.rs` said the same wrong thing; fixed (comment only, no code). Your "What Sean must do" step 2 above has the same wrong words.
- **The turn-on steps missed the cancel rule.** `ci.yml`'s workflow-level `concurrency` cancels a running run on a new push. The kit's job-level group can't stop that. Step 4 now says to give pushes to `main` a group that doesn't cancel, as the contract (A3) asks. Harmless today: nothing publishes.

### Not must-fix, noted

- `build.rs` watches the whole `src-tauri` folder while `updater.pub` is missing. So the build script now reruns on every source edit (before, it didn't). A second or two per dev build. A fair trade against rerunning on every build; leave it.
- The three new Rust tests still haven't been run (needs a full build). CI's `cargo test -p sy-app` runs them.

### Questions (judgment, not fixed)

1. The by-hand `release-dry-run` job will likely stop at the kit's npm cache step (lock file in `app/`). Should the kit get a lock-path input now, or wait until Synapse publishes?
2. Windows has no update source at all today. Same as contract question 3: start a Windows-only `sy-main`, or wait with the Mac (D198)?
