# Lockdown found-6: the needs-you slot, the gate, Lock and the Question rule

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Branch `claude/keen-ritchie-q2hgb2`, main checkout `/home/user/lockdown`. Commit `11209fc`. Not pushed._

## Summary

- **Commit:** `11209fc`. Record: `docs/plan/68-redesign-needs-you.md`.
- **Numbering departs from the slice text:** doc 67 and D750–D759 were taken by found-5. This slice is **doc 68, D760–D764**.
- **Checks:** `checks.sh found-6 desktop web capture`: 20 of 20 steps `exit=0` (desktop 407+ tests, desktop-bare, web unit, **web e2e incl. device-link through the new steps/gate.ts**, capture, engines). E2E port 8861; its server stopped by itself.
- **Counts:** className on a unicron part: desktop 0 (baseline 4), popup 0. Look-alikes 0 (renamed `NeedsYouHost` → `WaitingHost`, `NeedsYouUnderHead` → `UnderPageHead`, dropped an `ActionButton` wrapper).
- **Shots:** strict `pnpm shots --only desktop-reminder --only desktop-item-wallet-gate --only desktop-unlock-locked --only shell-` (plus `desktop-locked-wash`): 0 failures; the same at 768×1024: 26 of 26. `pnpm shots:built`: 16 files.

## Built, screen by screen (`$S/shots/built/lockdown/undrawn/`, graphite and stone)

| Picture | What |
|---|---|
| `needs-you--block__desktop__*` | RECOVERY KIT // NOT TESTED // +1, "Test your recovery kit.", TEST IT NOW solid, SKIP text, at the top of the detail pane over an open login. Beside `desktop-01-items-login-sign-in.png`: same column (744–1392) and size (648 × 160). Difference: Figma puts it under the item's own title; the slice places it at the top of the detail pane, as the slice text says. |
| `needs-you--strip__phone__*` | The needs-you Accessory above the bottom row, title over line, OPEN. Matches `mobile-01-items-list.png`'s strip in place and size. |
| `needs-you--under-dialog__*` | Desktop: the compact line (SIGN-IN REQUEST // 01:57 LEFT // +1, REVIEW) on the top edge of the keys dialog. Phone: on the top edge of the Switch vault sheet; the strip behind steps aside. |
| `gate--master-password__*` | Unicron's CrownJewelGate: a question-size dialog on desktop, a sheet on a phone, "To show Cold wallet.", field focused, CANCEL / CONFIRM. |

Also built, not sent as a screen: the window-route question (ConfirmDialog, the action's verb), the reminders' Skip question and one-field password form, the phone sheet for rows 5–9, `WaitingOnYou` rows, Lock (unlock screen alone; `desktop-locked-wash-narrow` and `desktop-unlock-locked` show no wash), the quick window hiding on lock.

## Outside the owned paths (small, needed for the block's places)

`components/master-detail.tsx` (slot in detail / single column; `PageColumn` wraps `UnderPageHead`), `app/page-head.tsx` (the block in `below` on a page), `features/settings/settings-places.tsx` (top of the section). Tests that named the old window confirm ("Are you sure?" / "Confirm") or "Password incorrect" were updated: keys, labelled-actions (moved to the unicron group), alias-field, export ×3, quick-palette, place-panel, backups-section, crown-jewel.

## Left out, and why

- **Rows 1–6 sources** (edges-1, edges-8, vault-7, edges-7). The under-dialog state's sign-in request is the fixture's `PASSKEY_REQUEST`, added by the harness with `addNeedsYou`; edges-1 should replace it with the real source. `WaitingOnYou` must be dropped into the item detail and Sharing by those lanes.
- **The lock screen's sentence after three wrong tries:** `UnlockScreen` only takes a `LockReason`; it says "Locked." The thrown error carries "The password was wrong three times, so the vault locked." Screens lane (F1).
- **The doc 68 §3 Question table** is the rule; each lane applies it to its own confirms. `LabelledActions` stays until the fold.
- `locked-wash.tsx` and its test are untouched (screens-1 deletes them); no app code imports it now.
- The drill's and kit test's longer explanation sentences now live in the Skip question and the phone sheet's title, not on the block.

## Unicron gaps

1. `CrownJewelGate` hard-codes overline "Crown jewel", title "Confirm it's you", field "Account password"; X5 wants CONFIRM IT'S YOU, the reason as title, "Master password". Needs `overline`, `title`, `fieldLabel`. Screen: the gate.
2. The compact line over a layer is a portal outside the layer's focus trap: a keyboard cannot Tab to REVIEW while the layer is open (pointer and announcement work). Needs a frame-level notice every open Dialog/Sheet draws by itself. Screen: a request under any dialog.
3. No needs-you place in `AppFrame`; the app inserts the block in the detail, page head and Settings itself.

## Questions for Sean

1. D760: the reminders as needs-you rows, not a dialog after unlock (Q4).
2. D761: the block on every screen (cross-app question 1).
3. D762: the strip stays yellow scrolled (Q6); the compact line over a layer.
4. D764: no wash while locked (Q15, changes D107).
5. The block sits at the top of the detail pane, above the item's title; Figma draws it under the title. Which?

## Not verified

- The ratchet itself (counted by reader), axe (shots ran `--skip-axe`), WebKit, the Tauri shell, the extension and Rust parts.
- The over-layer portal against Base UI's modal in a real browser beyond the pictures (jsdom test confirms a press on REVIEW leaves the dialog open; Chromium pictures show it placed right). Not tried in WebKit.
- The quick-access window hiding on lock (no test drives the Tauri window).
- A real screen reader hearing the needs-you once and again at 30 s.
- rules.md §12 by eye: one needs-you per picture, one solid action in it, no solid primary within 96 px in the content (NEW ITEM and the rail's create are chrome), no glass or gradient.
