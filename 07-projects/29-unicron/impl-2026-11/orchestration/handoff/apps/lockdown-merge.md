# Lockdown merge: the vault, screens and edges lanes into one app

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. The integrator for the Lockdown rebuild on Unicron 1.0 (pre.2)._

## Summary

- **Branch** `claude/keen-ritchie-q2hgb2` in `/home/user/lockdown`. It is clean and **not pushed**. Five new commits sit on `11209fc`:
  - `8d33c26` merges `wt/lockdown-vault` (docs 69 to 75).
  - `82b086f` merges `wt/lockdown-screens` (docs 76 to 83).
  - `8b7f66a` merges `wt/lockdown-edges` (docs 84 to 91).
  - `96328a2` integrates the lanes: the hosts now pass what each lane asked for.
  - `276ac75` is a harness fix.
- **Conflicts:** none in the text. All three merges applied cleanly. The work at the seams is in `96328a2`.
- **Checks:** `checks.sh merge1`, 26 of 26 steps `exit=0`, on `96328a2`'s tree.
- **Pictures:** 1,130 files in `$S/shots/built/lockdown/` (`drawn/` and `undrawn/`). This includes the landscape pair. A strict `shots:built` run took all 1,120 states with 0 failures. Every screen was re-taken, so no older file is left behind.

## Merge notes and integration fixes (`96328a2`)

| Ask | Done |
|---|---|
| vault-5: Quick access needs the app's go, lock and surface | Passed in `App.tsx` and `web-app.tsx`. `palette-routes.ts` and its `useOfferRoutes()` calls are deleted. |
| screens-1: the unlock screen should say "locked after 3 tries" | The gate keeps `triesLocked`, which clears when the vault opens. `UnlockScreen` gets it. |
| screens-1: web start-up, session ended, sign-out | `WebStarting` and `WebCantStart` (with Try again) are mounted. The unlock screen gets `sessionEnded`, which replaces the toast. `NotSyncedQuestion` replaces the "Sign out anyway" toast. `built` is set on `web-starting` and `web-cant-start` (`276ac75`). |
| screens-7: a revoked device was offered SIGN IN | The sign-in Banner keeps its words but offers SEE STATUS. `AccountDialog` gets `hasKit`. |
| screens-6: the drill's optional password showed on a local vault | `RemindersPrompt` gets `hasAccount` (an account that is not local). |
| edges-5: Codes needs a way to open an item | `CodesView` gets `onOpenItem` on desktop and web. |
| edges-8: needs-you row 4 on every screen | `EmergencyWatch` is inside `AppShell`, enabled off Sharing. Sharing keeps its own `EmergencyRequests` while it shows, so the two never register the same ids at once, and Sharing's STOP IT still updates Sharing's own detail. |
| edges-6: pass rows to the create menu; the type sheet's title | `CreateMenu` passes `rows`. The phone sheet's title is "What are you saving?" (Mobile 06). The desktop menu is still "New item". `shell.test.tsx` was updated in the same commit (2 lines, same assertions). |
| screens-5: Codes settings repeated the section name | `ClockSetting` drops its own "One-time codes" header. The frame's head names the section. |
| screens-4: two loose ends | About's line moved into `places.ts`. The fixture's `status().recovery` is now the core's word (`drilled`). |
| edges-3: the test page's frame corner | The test page's frame corner is 2 px. `hostCorner()` is deleted. |
| edges-2: the joining sentence named the wrong button | It now reads "choose Add device", as the button says. |

## Check results

- **`checks.sh merge1`:** 26 of 26 steps `exit=0` (logs: `$S/lockdown-gw/logs/merge1/`).
  - Desktop: 702 of 702 tests, and desktop-bare 702 of 702.
  - Web: 103 unit tests, and the end-to-end suite 16 of 16 on port 8851.
  - Capture and engines (Chromium and Firefox) passed.
  - Extension: wasm, a fresh **native endpoint build**, and **ext-test 86 of 86 with Firefox**. This is the first full run of edges-3 and edges-4's specs.
  - `cargo fmt` passed.
- **DSA, counted by reading:**
  - `className` on a Unicron component: desktop 0 (baseline 4), popup 0 (baseline 0).
  - `lookalikes.cjs` over `apps/desktop/src` and `extension/src/popup`: 0 and 0 (baseline 0).
- **Reproducible extension zips:** `build && SOURCE_DATE_EPOCH=1700000000 package` was run twice and gave identical files:
  - chromium `b6c9037a…409f`
  - firefox `244d4801…d4d9`
- **Pictures:**
  - `shots:built`: 1,120 of 1,120 (strict).
  - The walk: `pnpm shots --sizes 768x1024,844x390` over all states, 1,380 pictures, in `$S/ld-merge/walk/`. 12 did not finish:
    - `web-cant-start`, at both sizes: a stale wait, fixed in `276ac75` and re-taken clean.
    - `desktop-codes-search*` at 844×390: by design. A phone on its side uses the phone's Codes, which has no search field (brief C1).
    - `shell-sidebar-more-open` at 844×390: by design. There is no sidebar on a phone on its side.
    - `desktop-idle-toast` at 844×390: a real gap, listed under open issues.
- **Landscape:** `drawn/items--list__landscape__{graphite,stone}.png` (844×390 at 2×).
- **Servers:** none of mine are left running. Port 8851 is free again.

## What a reviewer should distrust

1. **The desktop component tests and the frozen e2e specs passed on a lightly loaded machine.** The lanes saw 5 s timeouts under load, so CI may still flake there.
2. **`EmergencyWatch` and Sharing each read the overview on their own.** Leaving Sharing hands row 4 back to the watch, which reads within a minute but not at once.
3. **The revoked Banner's SEE STATUS is my reading of screens-7's note.** Hiding the Banner instead would have left Items saying nothing.
4. **No test covers the new App/web-app wiring:** `triesLocked`, `sessionEnded`, `NotSyncedQuestion`, the revoked action and `EmergencyWatch`. Only typecheck and e2e reach them.
5. **WebKit, the Tauri shell, `ds:ratchet`, clippy, Rust tests, deny and vet were not run here.** cargo-deny is known red for RUSTSEC-2026-0459, which waits on Sean.
6. **The in-page fill menu's iframe stays at the test page's fixed height** in the harness (empty dark space under short lists). The real host sizes it. Check this in a browser.

## Open issues

- **Idle lock on a phone on its side (844×390):** the live strip shows LOCKING IN but no STAY button. `AppFrameAccessory` drops its action in the short-screen trailing column. This is a Unicron gap. Activity still resets the timer.
- **Head actions are lost in the rail/collapsed head at 844×390:** sync / Check again on Items, and CHECK NOW on Health. This is edges-5's Unicron gap 5.
- **Not folded (they need test changes or more work):**
  - Share… is still the detail's own button rather than a row in the item's ⋯ menu (vault-1 / edges-8).
  - `use-code-host.ts` still repeats `ItemCodeDisplay` (edges-5 #2).
  - The generator is a select, not CHARACTERS · WORDS tabs, because a frozen e2e uses `selectOption`.
  - The device digits are not yet on `DigitGroups` (edges-2 #3).
  - There is no `retryTemplates` (edges-6 #4).
  - `qrPath` is used only by its own test.
  - `labelled-actions` is still used by `join-device.tsx`.
  - The `backups` Banner place has no consumer.
  - FIND DUPLICATES lands on Health, not on the duplicates review.
- **Hand-offs that are incomplete:**
  - screens-2 (first run) never wrote a hand-off. Its `first-run--*` pictures now exist from this run.
  - vault-4's Checks section is still a placeholder. The merged checks cover it.
- **Phone chip row:** the 4th chip sits half under MORE. The row scrolls by design (`scroll`), but at 390 it reads as "PASSKEY".
- **The baton** (`07-projects/28-lockdown/SESSION-STATE.md`) is not updated.
