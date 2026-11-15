# Lockdown screens-4-settings: the Settings frame, This Mac, About, the developer tools

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane "screens", worktree `/home/user/wt/lockdown-screens`, branch `wt/lockdown-screens`. Commit `60bdf1d`. Record in the repo: `docs/plan/79-redesign-settings.md` (D870–D879). Not pushed._

## Summary

- **Built:** Settings on unicron's `SettingsFrame` (14 sections, four groups, "Find a setting", marks on Recovery and About, `SETTINGS // THIS MAC` crumb, the version on the status line); This Mac in one column (Security, Passkeys, Devices NN, Account) from Field Rows, Toggle Rows and Radio Rows with silent saves and a critical line on a refused save; the web vault's This browser with THIS WEB VAULT; About with THIS APP and SERVER; the demo notice as a compact info Banner; the developer reset as a ConfirmDialog armed by the typed word.
- **Note:** `SettingsFrame` is in pre.2 (the plan note listed it as a gap; it is not).
- **Checks, counts, pictures:** see "Checks" at the end.

## Built, screen by screen

Pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/`, graphite and stone.

| Picture | What |
|---|---|
| `drawn/settings--this-mac__{phone,desktop}__*` | Desktop / 12 and Mobile / 16. Desktop: sidebar Settings current, `SETTINGS // THIS MAC`, `LOCKDOWN // 1.8.0` at the right, the page head "Settings", Find a setting, the grouped section list, and This Mac: AUTO-LOCK / CHANGE, the out-of-view switch, TOUCH ID "Not yet" with the core's reason, APPROVALS, CLIPBOARD / CHANGE, REVEAL radios, YOUR NAME / CHANGE, the sleep caption; Passkeys, Devices and Account below the fold (`desktop-settings-this-mac` shows them). Phone: back, "Settings", Lock; the same rows stacked, as Mobile / 16. Compared beside `desktop-12-settings.png` and `mobile-16-settings.png`: one column instead of two (Q10), and the 6.3 word changes. |
| `undrawn/settings--find__*` | "lock" typed: FOUND 03 (This Mac, Auto-lock, the out-of-view lock), each a way to its section; the list below. |
| `undrawn/settings--section-list__phone__*` | Phone, below the drawn rows: Find a setting, ALL SETTINGS 13, the sections under THIS MAC, ACCOUNT, VAULT, LOCKDOWN; Recovery carries its mark (kit made, not tested). |
| `undrawn/settings--about__*` | THIS APP: Lockdown 1.8.0 · stable channel, "Version 1.8.1 is ready…", CHECK FOR UPDATES, RESTART TO UPDATE, the restart note, the automatic check; SERVER: the host with OPEN. The update mark on About and on Settings. |
| `undrawn/devtools--demo__*` | The compact info Banner above the app with LEAVE THE DEMO; the frame now starts below it (before this slice the bar covered the phone's top row and the desktop lockup). |
| `undrawn/devtools--reset__*` | The reset Question: Erased, Your identity, Kept, "Type reset to confirm" typed, ERASE AND RESTART armed. Phone: a sheet with a fixed header. |

Also built, not sent: `desktop-settings-theme-{system,stone,graphite}` (Appearance: Theme chips and Density chips), `web-settings` (This browser), `desktop-settings-compact`, the 17 demo kinds, the developer menu (unicron roles), reset-restarting. Looked at 768×1024 (This Mac's rows, then the list; a section pushes) and the reset sheet at 390; 844×390 not taken.

## Left out, and why

1. **Devices mark "when a device is new":** the core has no such fact (gap).
2. **Touch ID switch:** no core call turns quick unlock on; a read-only row with the core's reason (D874).
3. **Kit date and PRINT:** a kit is shown once and never kept.
4. **Last-seen times on device rows:** none in the core; "Now" for this device, "Added {row date}" for others.
5. **The demo notice under the phone's top row** (brief T10): it sits above the frame at every width; the frame has no slot for it (gap).
6. **Other slices' sections** (Browsers, Quick access, Status, Server, Recovery, Devices, import/export, backups, aliases, codes, security checks) keep their components and props; I only removed the old card wrappers around Backups, Import and export and the no-frc Server form so they don't double the frame's section head. Appearance's rows (inline in my file) are now the Theme row plus Density chips; screens-5 owns the section from here.

## Files

Owned: `features/settings/{settings-view, settings-places, settings-index, setting-rows, this-device, density-setting}.tsx|ts` + `settings-view.test.tsx`; `features/updates/about-section.tsx` + test; `devtools/{demo-bar.tsx, reset-dialog.tsx, devtools.css}` + `reset-dialog.test.tsx`; `apps/web/src/features/web-settings-view.tsx` + test; `design/capture/src/states/{screens.tsx, devtools.tsx, developer-menu.tsx, steps/screens.ts}`, `fixture/lane-screens.ts`; `docs/plan/79-redesign-settings.md`. No frozen or other-lane file edited. `apps/web/e2e/steps/settings.ts` needed no change (Theme radios, "Sign out of this tab" and the server lines keep their names).

## For the integrator

- `fixture/story.ts` `status().recovery` is a sentence, not the core's `none|made|drilled`; Settings' states answer the core word themselves (`kitState`). Fix in the fixture so Recovery's mark and the kit row read right everywhere.
- places.ts's About line says "licenses", which nothing shows; SettingsPlaces overrides it ("The version that runs, and its updates."). Fold into places.ts.

## Unicron gaps

1. `AppFrame` has no slot for an app-wide notice (the demo) under the phone's top row / above the status line. Screen: every screen in the demo.
2. `SettingsFrame` has no filtered-list mode; filtering `sections` hides the search under ten. Screen: Find a setting.
3. `SettingsFrame` shows `search` only from ten sections, so a short list (web, 4) cannot carry an ALL SETTINGS header. Screen: web phone Settings.
4. A long `ConfirmDialog` body scrolls with its header on desktop; the reset's title leaves a 900 px window. Screen: developer reset.
5. `NavItem` with `description` names itself by `label` only, so axe reports `label-content-name-mismatch`. Screen: Find a setting's results.
6. `UpdateStatusRow` draws RESTART TO UPDATE as a text button even when it is the one thing to do. Screen: About.

## Questions for Sean

1. D870 / Q10: This Mac in one column inside the shared frame (your page as the first section)?
2. D873: "Offer Lockdown's passkeys in browsers" in place of the drawn "Lockdown as passkey provider" (D122)?
3. D875: device rows show "Added NOV 02" (no last-seen data) and REVOKE (a gated revoke from here)?
4. D876: RECOVERY KIT with OPEN (no Print, no date) and OTHER SESSIONS / END ALL?
5. D877 / Q11: About's SERVER group only points to Settings → Server; the server's version isn't known to the app. Enough?
6. The status line's end on Settings reads `LOCKDOWN // 1.8.0` (the drawn "Lockdown 1.8"): full version, or major.minor?
7. Find a setting matches word starts and ignores the word "Lockdown". OK?
8. Medium width: the brief says "the section list, then the section pushed"; Settings keeps found-3's form (This Mac's rows first, then the list), because the foundation's frozen `app/shell.test.tsx` checks it. I first built the brief's form; that test failed, so I put it back. Integrator: change the test and `drawsOverview` in `settings-places.tsx` together if Sean wants the list first.

## Checks

- `LANE=1 … checks.sh screens-4 desktop web capture` (port 8831, load 20 to 30 from the other lanes): web typecheck, lint, test (incl. the new This browser test), build, cargo and **web e2e exit=0** (live.spec's server lines through steps/settings.ts; web-vault.spec's Theme and sign-out); capture typecheck, lint, build and engines exit=0. Desktop typecheck, lint, build, classname exit=0. Desktop test and desktop-bare failed: one real failure, mine (`app/shell.test.tsx` at 800 px expects This Mac's rows as the medium overview; I had built the brief's list-first medium form; reverted to found-3's form, question 8), the rest 5 s load timeouts.
- `checks.sh screens-4b desktop` after the fix: **desktop-bare exit=0, 438 of 438 tests** (the same suite, devtools off, and `check.sh absent`). desktop-test in the same run: 425 of 438, the 13 failures in join-device, unlock-screen, first-run, row-menu, editor-organize, template-designer (none touched by this slice), 11 "Test timed out in 5000ms" and 2 `waitFor` misses, at load 20 to 24. The same files failed and passed the same way in screens-3's runs. **Re-run `checks.sh <label> desktop` when the machine is quiet before trusting the branch.** No timeout raised, no test skipped.
- `count-classname.mjs`: desktop 0 (baseline 4), popup 0. `lookalikes.cjs` over desktop and web src: 0.
- Strict `pnpm shots --sizes 1440x900,390x844,768x1024 --only desktop-settings --only web-settings --only desktop-devtools` (with axe): 244 of 244, exit 0, in `$S/shots/after/lockdown-screens-s4/` (taken before the last two fixes: the phone's Find a setting now finds This Mac's own rows, and the reset state pauses before it opens the menu; both retaken with `shots:built`).
- `pnpm shots:built`: 22 files (settings this-mac, find, section-list, about; devtools demo, reset).
- axe on my states: heading-order on the phone groups (fixed after the run: groups are h2 on a phone), NavItem description mismatch (gap 5); the rest are the shell's (rail and sidebar counts, nav lists).

## Not verified

- `pnpm ds:ratchet` (snds/dsa answers 403): counted by reading. The Tauri shell's clippy and tests (no WebKitGTK), the WebKit engine check, cargo deny and vet; no Rust changed and lane mode ran no cargo.
- A real Mac (the harness says Mac through `navigator.platform`), the real updater, real sessions ending, a screen reader in the menus.
- rules.md §12 by eye only: one primary per layer (NEW ITEM in chrome; none in This Mac; ERASE AND RESTART / REVOKE / END ALL in their questions), rows on the 4 px grid (52/64/72 rows, 32 between groups), no glass or gradient, the identity color only on switches and the current nav item, no needs-you.
- Servers: none of mine left running (shots served on an ephemeral port and closed; the e2e on 8831 stops itself). `$S/shots/after/lockdown-screens-s4/` is mine; delete with the lane's other `after` folders after the merge.
