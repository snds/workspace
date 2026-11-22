# Lockdown groundwork: screenshot harness, Unicron 0.24, baseline

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-13. For the agents who redesign Lockdown next. Follow the commands as written._

## Summary

- **Done:** one command, `pnpm shots` in `design/capture`, takes every state of today's app in a 1440×900 and a 390×844 window, light and dark. The baseline is saved. The desktop app, the web vault and the harness are on `@unicron/ui` 0.24.0 / `@unicron/tokens` 0.16.0. Every check that runs here is green.
- **Repo:** `/home/user/lockdown`, branch `claude/keen-ritchie-q2hgb2`, two new commits on top of `0a3f7f0`: `cae6165` (harness) and `3e314ec` (bump). **Not pushed.**
- **The extension did not move.** It stays on ui 0.12.0 / tokens 0.6.0. Why: [What is not done](#what-is-not-done).
- **Baseline:** 1,050 pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/before/lockdown/`, taken on the final commit.
- **Not started:** the redesign. No slice of the build plan has begun. Slice 0 of the plan is done except the extension; slice 2 (capture sizes) is done except new fixture items.

## What changed

### `cae6165` Design capture: `pnpm shots`

| File | What |
|---|---|
| `design/capture/scripts/capture.ts` | `--sizes WxH,…`: fixed windows, never grown to the content. A size is taken for a state drawn at a width of its class (phone under 600 px, or wider). `--strict`: exit 1 when a picture could not be taken, its state never reported ready, or its steps stopped; the failures are listed. |
| `design/capture/package.json` | `"shots": "vite build && node scripts/capture.ts --sizes 1440x900,390x844 --strict --out test-results/shots"` |
| `design/capture/src/harness/registry.ts` | Image ids may carry the height (`--w390x844-dark`); the page and the review build read them. |
| `design/capture/src/states/desktop-more.tsx` | Fixed a stale state that strict mode found (below). |
| `design/capture/README.md` | One line under "Run it" and one paragraph, "Shots". |

The harness is the repo's own review harness: the real desktop, web vault and extension components over its invented fixture (Sam Rivera, 43 items, `.example` brands) and a fake core. No product code or product data changed for it.

**A stale state, fixed.** `desktop-first-run-join-denied` refused `account_login`, but the desktop has joined through `account_login_sealed` since #39 (`e54598c`, doc 45). So the join went through and the state drew the vault, silently, because `pnpm capture` never fails. It now refuses the sealed sign-in and shows "The other device denied this request…".

### `3e314ec` `@unicron/ui` 0.22 → 0.24, tokens 0.14 → 0.16 (desktop, web vault, capture)

| Change | Files |
|---|---|
| Both tarball URLs, the tokens override, the patch entry, the lockfiles | `package.json`, `pnpm-workspace.yaml`, `pnpm-lock.yaml` in `apps/desktop`, `apps/web`, `design/capture` |
| The icon patch, moved unchanged: 0.24's `icon.js` and `icon.d.ts` are byte for byte 0.22's, and 0.24 still draws icons by ligature | `patches/@unicron__ui@0.22.0.patch` → `patches/@unicron__ui@0.24.0.patch` |
| The `--attention` collision (spec gap 14), resolved with no colour change | `apps/desktop/src/styles/app-extension.css`, `features/unlock/master-password-fields.tsx` |
| Three spinners inside a status with words made decorative | `devtools/reset-dialog.tsx` (two), `features/import/import-wizard.tsx` |
| One test that took the first status | `features/depth/depth.test.tsx` |
| Integrity hashes for the Unicron tarballs in all three lockfiles | the three `pnpm-lock.yaml` |
| Recorded | `docs/plan/10-desktop-shell.md` §4 (role table + a paragraph), `11-desktop-design-brief.md` §8 row, `38-mac-fixes.md` patch rows, and the commit title names the versions. No decision row: no colour or layout of Lockdown's own changes, what does change (spinners, reduced motion) is unicron's own 0.23 and 0.24 work, and the last bump (#59, `630b1de`) recorded none either. If Sean wants the spinners' new screen-reader behaviour on record, it takes the first redesign number (D700). |

**The `--attention` collision.** tokens 0.15 added core roles `success`, `attention`, `running`, each with `-foreground` and `-surface`, and `--color-*` entries. `app-extension.css` loads after the core and declared its own `--attention` (a fill, `var(--warning)`) and `--attention-foreground` (that fill's label), so it replaced the core's. The two `-foreground`s mean different things: the core's is the hue as words, Lockdown's was the label on the fill. Now the file declares neither. The one fill (the password meter's "fair") is `bg-warning`, which `--attention` always aliased. `--attention-text` is `var(--attention-foreground)`: the core's ink is amber 600 light / 300 dark, which is exactly what `--attention-text` was. The 20 `text-attention-text` uses are untouched.

**Spinners.** In 0.22 every `Spinner` was hidden from screen readers (the `Icon`'s `aria-hidden` won over its `aria-label`). From 0.23 each one is `role="status"` named "Loading". Effects:
- A spinner standing alone now says "Loading". Kept: that is unicron's fix.
- A spinner inside a `role="status"` that already says what is happening made two live regions. The three such spinners are `aria-hidden` now, as before.
- A busy button with a spinner and words now has "Loading" at the start of its accessible name. Not changed; no test or e2e selector looks at a busy button.
- `depth.test.tsx` "shows the phrase to say and reports the match" took the first status, which is now the waiting spinner. It now waits until the status says "verified", with the same 4 s limit. Same assertion, not weaker.

**Integrity hashes.** pnpm writes a tarball's `integrity` only when it downloads it. The store already held 0.24.0 and 0.16.0 (other sessions fetched them), so the bump dropped the desktop lock's hashes. They were written back with `scratchpad/tools/lockdown/lock_integrity.py` (sha512 of the release tarball, as pnpm computes it; it reproduces the committed 0.22.0 and 0.14.0 hashes exactly). The web vault's and the harness's lockfiles never had them and now do. A frozen install of the web lock from an empty store accepted them; the same install with one character changed failed with `ERR_PNPM_TARBALL_INTEGRITY`.

**Pictures, before and after the bump** (1,050 each, compared pixel by pixel): 723 identical and 261 within 4 pixels that moved more than 10 levels. Above that, three things, all checked by eye:
- The state fixed in `cae6165` (`desktop-first-run-join-denied`, 4 pictures).
- Spinners, in 11 states (`desktop-unlock-starting`, `desktop-item-loading`, `desktop-devices-add`, `desktop-devtools-reset-restarting`, `desktop-sharing-phrase`, `desktop-security-checking`, `desktop-recovery-emergency-sheet`, `desktop-item-setup-guide`, `web-starting`, `web-sign-in-email-wait`, `extension-popup-connecting`): under reduced motion, which the capture always uses, unicron 0.24 stops the spin and draws the glyph at lower opacity.
- The close mark (×) of a dialog sits 1 px lower, in 9 desktop-width dialog states. Most likely also the reduced-motion layer (dialogs now fade in place instead of zooming); I did not prove the cause.
- Everything else was noise. Re-taking the odd states twice on each version (a throwaway worktree at `cae6165` for the old one) showed it; see rule 9 below.

## Starting state (on `0a3f7f0`, before my commits)

Node 22.23.4, pnpm 10.28.0 (each package pins it; the global pnpm is 12.18). Rust 1.97. Every command run in `/home/user/lockdown`, with the environment under [Commands from now on](#commands-from-now-on).

| Package | Command | Result | Time |
|---|---|---|---|
| web | `pnpm install --frozen-lockfile` | pass | 1 s |
| capture | `pnpm install --frozen-lockfile` | pass | 1 s |
| desktop | `pnpm install --frozen-lockfile` | **fail:** 403 from codeload.github.com for `@snds/dsa` | 1 s |
| extension | `pnpm install --frozen-lockfile` | **fail:** same 403 | 1 s |
| desktop, extension | `upnpm.sh … install` (wrapper, below) | pass; lockfiles unchanged | 1 s |
| web | `pnpm typecheck` / `lint` / `build:wasm` / `test` / `build` | pass; 50 of 50 tests | 6 s / 0 s / 63 s / 7 s / 2 s |
| web | the four `cargo build` steps of the CI job | pass | 125 s |
| web | `pnpm e2e` | **pass: 13 of 13** | 328 s |
| capture | `pnpm typecheck` / `lint` / `build` | pass | 7 s / 1 s / 1 s |
| capture | `pnpm engine:check --engines chromium,firefox` | pass: 617 icons over 8 screens, 0 not one glyph, in each | 32 s |
| desktop | `pnpm typecheck` / `lint` / `test` / `build` | pass; 285 of 285 tests | 7 s / 0 s / 54 s / 2 s |
| desktop | `LOCKDOWN_DEVTOOLS=off pnpm typecheck && pnpm test && pnpm build && ../../packaging/devtools/check.sh absent dist` | pass | 50 s |
| extension | `build:wasm` / `build:native` / `typecheck` / `build` | pass | 1 s / 41 s / 4 s / 2 s |
| extension | `LOCKDOWN_REQUIRE_FIREFOX=1 pnpm test` | **pass: 80 of 80** | 146 s |
| root | `cargo fmt --all --check` | pass | 2 s |
| capture | `pnpm shots` (new; on 0.22, before the bump) | 1,050 pictures; strict mode failed 4, all one stale state (fixed in `cae6165`) | 12.5 min without axe |

## After my commits

On `3e314ec`, same environment.

| Package | Command | Result | Time |
|---|---|---|---|
| web, capture | `pnpm install --frozen-lockfile` | pass | 1 s |
| desktop | `pnpm install --frozen-lockfile --lockfile-only` | pass: the lockfile matches `package.json` (no fetch, so dsa's 403 doesn't arise) | 1 s |
| web | frozen install of the lockfile from an empty store, in a throwaway copy | pass; with one hash character changed, `ERR_PNPM_TARBALL_INTEGRITY` | 5 s |
| desktop | `pnpm typecheck` / `lint` / `test` / `build` | pass; 285 of 285 tests | 8 s / 1 s / 61 s / 2 s |
| desktop | the no-devtools build (as above) | pass | 74 s |
| web | `pnpm typecheck` / `lint` / `build:wasm` / `test` / `build` | pass; 50 of 50 tests | 7 s / 0 s / 1 s / 9 s / 2 s |
| web | the four `cargo build` steps | pass (already built) | 1 s |
| web | `pnpm e2e` | **pass: 13 of 13** | 345 s |
| capture | `pnpm typecheck` / `lint` / `build` | pass | 7 s / 0 s / 1 s |
| capture | `pnpm engine:check --engines chromium,firefox` | pass: 617 icons over 8 screens, 0 not one glyph, in each | 31 s |
| extension | `build:wasm` / `build:native` / `typecheck` / `build` / `test` | pass; **80 of 80** (nothing under `extension/` changed) | 1 s / 1 s / 4 s / 3 s / 157 s |
| root | `cargo fmt --all --check` | pass | 2 s |
| capture | `pnpm shots --out $S/shots/before/lockdown` | **1,050 pictures, strict: 0 failures** | 24 min with axe, beside the other suites |

## Commands from now on

**Environment, every shell:**

```sh
export S=/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad
export PLAYWRIGHT_BROWSERS_PATH=$S/pw            # Playwright 1.56.1's Chromium 1194 and Firefox; never `playwright install`
export CARGO_TARGET_DIR=$S/ld-copy/target        # already holds every Rust build of this checkout; see the disk warning
export PATH=$S/cargo-tools/bin:$PATH             # wasm-bindgen 0.2.129, for the extension's build:wasm
export LOCKDOWN_E2E_PORT=8811                    # a private port for the web e2e
```

**Disk warning.** The volume is shared with other sessions: it went from 8.6 GB free to 0 and back to 13 GB while I worked. Building this checkout into a cargo target that has not seen it adds about 8 GB (cargo's hashes include the workspace path, so another checkout's artifacts are not reused). `$S/ld-copy/target` already holds this checkout's builds, so the cargo steps take 0 s. Do not point `CARGO_TARGET_DIR` anywhere else and do not build into `/home/user/lockdown/target`. If the disk fills, `$S/ld-copy/target/debug/incremental` is a cache that is safe to delete.

**Install**

```sh
cd /home/user/lockdown/apps/web && pnpm install --frozen-lockfile
cd /home/user/lockdown/design/capture && pnpm install --frozen-lockfile
# desktop and extension depend on @snds/dsa, which this session cannot fetch (403):
$S/tools/lockdown/upnpm.sh /home/user/lockdown desktop install
$S/tools/lockdown/upnpm.sh /home/user/lockdown extension install
```

`upnpm.sh` removes the `@snds/dsa` line from that `package.json`, runs `pnpm install --no-frozen-lockfile`, puts the line back exactly, re-inserts dsa's blocks into the lockfile and checks every snapshot still resolves (`lock_dsa --check: ok`). To add or change a dependency in those two packages, put the change in `package.json` first, then run the same command. `pnpm install --frozen-lockfile --lockfile-only` in `apps/desktop` then proves the lockfile matches, without fetching. After any install that touches a Unicron tarball, run `python3 -I $S/tools/lockdown/lock_integrity.py $S/lockdown-gw/tgz <the pnpm-lock.yaml>` (download a new version's tarballs into `$S/lockdown-gw/tgz` first) so the lockfile keeps its hashes. Never clone or build snds/dsa.

**Check (before every commit)**

```sh
$S/lockdown-gw/checks.sh <label> > $S/lockdown-gw/logs/<label>.out 2>&1; cat $S/lockdown-gw/logs/<label>/summary.txt
```

- It runs every UI step of CI in order, one log per step under `$S/lockdown-gw/logs/<label>/`, and never stops early. Every line of `summary.txt` must say `exit=0`.
- Parts: `checks.sh <label> web capture desktop extension rust` (the default is all five). About 12 to 15 minutes for all; `desktop` alone is about 2.5 minutes, `web` about 6.5 (the e2e is 5.5 of them), `extension` about 3.
- The same steps by hand: CI's `desktop`, `desktop-bare`, `web`, `design-capture`, `engines` (Chromium and Firefox only) and `extension` jobs, as in `checks.sh`.
- **Not run here:** `pnpm ds:ratchet` in `apps/desktop` and `extension` (it is snds/dsa, which cannot be fetched and must not be built here; CI runs it); the Tauri shell's clippy and tests (no WebKitGTK); WebKit; the Rust workspace's clippy, tests, cargo-deny and cargo-vet. Count `className=` on a Unicron component yourself: the desktop baseline is 4, the popup's 0, and the ratchet fails CI if either rises.

**Screenshots (after every slice, and whenever you want to look)**

```sh
cd /home/user/lockdown/design/capture && pnpm shots --out $S/shots/after/lockdown
```

- It builds the harness from your working tree first, then takes the pictures. All 1,050 took 12.5 minutes with `--skip-axe` and 24 with axe on this shared 4-core machine, each beside other suites; a few states take under a minute.
- It exits 1 if any picture failed or any state's steps stopped, and prints which. A state whose steps stop usually means a slice renamed a control the state clicks: fix the state's steps in the same commit.
- A few states: `pnpm shots --out <dir> --only desktop-vault --only web-vault` (state id prefixes, repeatable). With `--only`, re-taken states replace their earlier pictures in that folder; the rest stay.
- Use an absolute `--out`; a relative one is taken from `design/capture`. Keep shots in their own folder (a `pnpm capture` run into the same folder with `--only` deletes the re-taken states' other pictures).
- **Do not run `pnpm shots` and `checks.sh … capture` at the same time:** both write `design/capture/dist`.

**Picture names:** `<state>--w1440x900-<light|dark>.png` (desktop), `<state>--w390x844-<light|dark>.png` (phone), `<state>--natural-<light|dark>.png` (the popup and the in-page frames, at their own size). The vault list also has `-compact` pictures (density). `manifest.json` lists every picture with its screen and state; `axe.json` has axe-core's violations per picture; `capture-log.json` has console errors and fixture misses. `light` and `dark` are the system scheme the page is given. After the theme slice, light should be stone and dark graphite.

## The states

283 states: 221 desktop, 25 web vault, 37 extension (popup and in-page frames). The five sidebar-tree states (`desktop-scope-vault-family`, `desktop-scope-folder-finance`, `desktop-nav-*`) are desktop-only and get no phone picture. `desktop-devtools-menu` is natural-size. The full list is `manifest.json` in the baseline, or `#/` in the review build (`pnpm review:build`).

Where the Figma frames are today:

| Figma frame | Nearest state(s) |
|---|---|
| Phone 01 / Desktop 01 Items list | `desktop-vault-filled` (also `-compact`), `web-vault` |
| 02 / D01 Login | `desktop-item-login-full`, `web-item-login` |
| 03 / D02 Passkey | `desktop-item-passkey`, `desktop-item-login-passkey-only` |
| 04 / D03 Card | `desktop-item-card` |
| 05 / D04 Secure note | `desktop-item-note` (Wi-Fi: `desktop-item-wifi`) |
| 06 type sheet, States 03 quick create | `desktop-vault-new-item-menu` |
| 07 / D05 New login | `desktop-editor-new-login` |
| 08 / D06 Codes | `desktop-codes-filled`, `web-codes` |
| 09 / D07 Health | `desktop-security-filled`, `web-security` |
| 10 / D08 Health fix | `desktop-security-playbook`, `desktop-item-playbook` |
| 11 / D09 Sign-in request | `desktop-approval-passkey`, `desktop-approval-browser-pairing` |
| 12 Vault switch | `desktop-scope-vault-family`, `desktop-nav-vault-menu` (desktop only) |
| 13 / D10 Locked | `desktop-unlock-locked`, `desktop-unlock-idle`, `web-unlock` |
| 14 / D11 Search, no results | `desktop-vault-search-none` |
| 15 Search results | `desktop-vault-search` |
| 16 / D12 Settings | `desktop-settings`, `web-settings` |
| States 04 Loading | `desktop-vault-loading`, `desktop-unlock-starting` |
| States 01 swipe, States 02 scrolled | none: new, add a state with the slice |

## Rules for the redesign agents

1. **Update the states in the same commit that changes a screen.** States reach their screen by accessible names ("I already use Lockdown", "Continue"). A renamed control stops the steps, and `pnpm shots` fails and names the state. Fix the steps; never delete the state.
2. **Keep a state's id when its screen changes,** so before and after pair up by file name. Add new states for new screens (the phone shell, swipes, the scrolled state, the sheets).
3. **New data goes in `design/capture/src/fixture/`, never in app code.** The fixture's brands are invented `.example` names on purpose; do not copy the Figma strings (Steam, Stripe) into it.
4. **The popup pictures are not the shipped popup.** The harness draws `extension/src/popup` with its own Unicron (now 0.24); the extension ships 0.12. The in-page frames do use the extension's own `static/tokens.css`.
5. **Desktop pictures are 900 px tall; the Figma desktop frames are 1024.** Compare layout, not height.
6. **No `className` on a Unicron component.** The ratchet cannot run here; CI will fail the PR if the count rises (desktop 4, popup 0).
7. **The disk is shared and has filled once today.** Use the `CARGO_TARGET_DIR` above. Delete your own scratch output when done.
8. **Decision numbers:** I used none. The last row is still D692; slice 61 holds D690–D699. Reserve the redesign's blocks from D700, one per lane, before starting.
9. **Noise.** Two runs of the same build differ. Treat a picture as unchanged when under about 50 pixels differ by small amounts, and know these: `extension-popup-code` follows the live clock (extension states are not clock-pinned) and differs every run, sometimes in height; `desktop-sharing-vault-held*` differ by up to about 800 pixels at the phone size; the "New item" button's top corners differ by 4 pixels on item screens; and under heavy load the sidebar behind the dialog in `desktop-settings-export` and `desktop-devices-from-pq` was once caught at the top instead of scrolled to the active entry (100,000 pixels). Re-take a surprising picture with `--only` before believing it.

## What is not done

- **The extension stays on ui 0.12.0 / tokens 0.6.0.** It is not a straightforward move:
  - It changes what people see. Regenerating `static/tokens.css` from tokens 0.16 changes the in-page frames' secondary text (light `neutral-600` → `neutral-550`, lighter; dark `neutral-200` → `neutral-250`) and destructive red (`red-600` → `red-700`, `red-300` → `red-200`). The popup takes twelve releases of look changes (text levels at 0.14 and 0.15, dialog widths, focus rings, pressed states). Under D38 that is Sean's call, and lighter light-mode secondary text needs his eye against R16.
  - Its ratchet (`pnpm ds:ratchet`, baseline 0) cannot run in this session.
  - ui 0.17 added `react-resizable-panels` to `@unicron/ui`'s dependencies, so the extension's lockfile (and the reproducible-zip workflow) gains a package.
  - So `patches/@unicron__ui@0.12.0.patch` stays, and the extension's lockfile still has no integrity hashes for its Unicron tarballs.
- **Not run here:** `pnpm ds:ratchet` (both packages), the Tauri shell build and its Rust tests, WebKit (the engine the icon patch exists for; CI's `engines` job runs it on Linux and macOS), the Rust workspace's clippy, tests, deny and vet. Nothing in Rust changed.
- **No fixture items in the Figma's shape** (slice 2's second half). The baseline is today's fixture.
- **No pixel diff gate.** `python3 -I $S/lockdown-gw/scripts/pxcmp.py <before-dir> <after-dir>` lists, per picture, how many pixels differ and where (`$S/tools/pxdiff.py` is a plainer one); neither passes or fails anything. The pre-bump set (0.22, no axe) is kept in `$S/lockdown-gw/shots-prebump/`.
- **The workspace baton is not updated** (`07-projects/28-lockdown/SESSION-STATE.md` still says 2026-10-29), and the status page is not rebuilt.
- **Nothing was pushed.**

## What the spec got wrong, and surprises

1. **Integrity hashes.** The spec says Unicron comes "with integrity hashes in the lockfile". Only `apps/desktop`'s lockfile had them. The web vault, the harness and the extension had none. Now the first three do.
2. **The `--attention` gap is narrower and sharper than written.** The core's `--attention-foreground` is the hue as words and equals Lockdown's `--attention-text` exactly; Lockdown's own `--attention-foreground` was a label on a fill. The light fill also differed (`warning` is amber 450, the core's `attention` amber 500).
3. **Spinners were silent before 0.23,** not just unnamed: `Icon`'s `aria-hidden` won. So 0.23 makes every spinner newly audible, and two desktop tests broke, not just selectors.
4. **The harness had a broken state since #39** (`desktop-first-run-join-denied`). `pnpm capture` never fails, so nothing noticed.
5. **The popup runs ui 0.12 on tokens 0.6,** but ui 0.12.0 was built against tokens 0.7.0. The extension's override pins it one release back.
6. **Reusing `ld-copy/target`.** The spec offers `ld-copy/` as "everything built". Its Rust artifacts do not serve another checkout: building `/home/user/lockdown` into it rebuilt everything and added about 8 GB, and the volume filled once (my own throwaway install then failed with `ENOSPC`, and a shots run lost its browser). I deleted its `incremental/` cache (3 GB) to recover. It now holds both checkouts' builds, so no more growth is expected unless Rust changes.
7. **Times.** Desktop component tests took 54–68 s here, not 142 s. The web wasm build took 63 s, not 303 s (warm target).
8. **`desktop-bare`** is a CI job the spec's command list leaves out (`LOCKDOWN_DEVTOOLS=off`, then `packaging/devtools/check.sh absent dist`). It passes, before and after.

## Orchestrator note (2026-11-14): CI on the pull request (lockdown#62)

- CI installs the newest stable Rust; this container has 1.97. A lint the newer compiler added broke
  `bins/server/src/local.rs` (fixed in `b901b4b`). A Rust error in CI that does not reproduce here
  is probably the same kind: read the job log, do not assume it is a flake.
- `cargo-deny` is red for RUSTSEC-2026-0459 (`libsqlite3-sys 0.38.2`, bundled SQLite before 3.54).
  That is a known, reported item waiting on Sean (upgrade `rusqlite` to 0.41). Do not bump it, do
  not add an ignore to `deny.toml`, and do not treat that one red check as yours to fix.
