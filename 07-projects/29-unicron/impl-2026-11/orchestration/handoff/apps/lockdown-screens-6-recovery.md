# Lockdown screens-6-recovery: the kit, the drill, the kit page shown once, the emergency sheet

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane "screens", worktree `/home/user/wt/lockdown-screens`, branch `wt/lockdown-screens`. Commit `dd50db0`. Record in the repo: `docs/plan/81-redesign-recovery.md` (D890–D899). Not pushed._

## Summary

Settings → Recovery rebuilt from brief T3: rows instead of cards, NEW KIT that asks before it replaces a kit, the drill as a form of SecretFields, and the kit page and the emergency sheet as viewers with the page on paper (black on the stone ground in both themes), printed through the existing path. No drawn frame.

## Built, screen by screen

Pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/undrawn/`, phone and desktop, graphite and stone.

| Picture | What |
|---|---|
| `settings-recovery--kit__*` | RECOVERY KIT "Tested 2026.06.01" / NEW KIT; RECOVERY DRILL "Passed 2026.06.01" / RUN DRILL; MASTER PASSWORD REMINDER chips 7 · 14 · 30 DAYS; EMERGENCY SHEET / OPEN; EMERGENCY ACCESS / OPEN (no "later", R5); WHAT THE DRILL CHECKS 04 with OK / CHECK badges. |
| `settings-recovery--drill__*` | RECOVERY DRILL "Type your recovery kit": Secret Key, Recovery code, Master password (optional), "Record a passing check as the drill" on, CHECK KIT waiting with "Type both lines from your kit first." A sheet on a phone. |
| `settings-recovery--drill-failed__*` | The form stays; the core's sentence ("the recovery code didn't open this identity…") under Recovery code. |
| `settings-recovery--kit-replace__*` | "Replace your recovery kit?" / "Your old kit page stops working." Focus on CANCEL, REPLACE KIT the default yes. |
| `settings-recovery--once-page__*` | After REPLACE KIT and the master password: RECOVERY KIT // SHOWN ONCE, the core's note, Secret Key and Recovery code in LargeTypeView print on paper, "The page as text" shut, PRINT · SAVE AS PDF… · I HAVE IT. Capture-protected. |
| `settings-recovery--emergency-sheet__*` | EMERGENCY SHEET // NO SECRETS ON IT, the core's title and intro, "Made 2026.10.29", sections and blanks on paper, PRINT · DONE. |

Looked at 768×1024 for every state (rail shell, one column). 844×390 not taken.

## Left out, and why

1. EMERGENCY ACCESS "2 contacts": the core sends no count; counting drill checks would count "No emergency contact" too.
2. A date for a kit that was made but never tested: the core keeps none.
3. "Find a setting" does not find "Emergency access": `features/settings/settings-index.ts` is not in this slice's paths (integrator or a later screens slice: add it to `recovery`).
4. True edge-to-edge viewers on a phone: unicron's `Dialog` keeps its margin (gap 1).

## Files

`features/recovery/recovery-view.tsx` + test; `features/account/kit-dialog.tsx`; `features/depth/reminders.tsx` (new `useRecoveryFacts`, `DrillSection`, `PasswordReminderSetting`; `RemindersPrompt` untouched) + `reminders.test.tsx` (drill part added); `features/status/once-page.tsx` (+ `OnPaper`) + test; `features/bridges/emergency-sheet.tsx` (`EmergencySheetRow`, `EmergencySheetViewer`; `EmergencySheetButton` gone, nobody else used it) + test; `design/capture/src/states/screens.tsx` (five ids kept, `desktop-recovery-kit-page` new, all with `built`); `docs/plan/81-redesign-recovery.md`. No frozen or other-lane file edited. `RecoveryView`, `OncePage` and `KitDialog` keep their exports and props (KitDialog gains `replace`).

## For the integrator

- `settings-view.tsx` still wraps `RecoveryView` in `Embedded`; harmless, no longer needed.
- `RemindersPrompt` (found-6) opens the drill with `hasAccount` always true; the optional password then shows on a local account (the core ignores it).
- The fixture's `status().recovery` is still a sentence (screens-4's note); the Recovery states answer the core word through `settingsAnswers`.

## Unicron gaps

1. `Dialog size="full"` keeps the margin on a phone; viewers are not full bleed. Screens: kit page, emergency sheet at 390.
2. No paper surface: black on white borrows the `light` scope (stone ground). Screens: kit page, emergency sheet (also the Wi-Fi card).
3. `LargeTypeView print` writes "October 29, 2026", not `2026.10.29` (§13). Screen: kit page.
4. `ListRow` side padding sits 16 px in from Field Rows; no `inset={false}`. Screen: WHAT THE DRILL CHECKS.
5. `AdaptiveDialog` passes no data attributes, so a printable viewer uses `Dialog` directly (no sheet form).
6. `SecretField mode="edit"` is controlled only: typed kit values and the password sit in React state while the form is open (cleared on close and after each answer). Conflicts with "nothing secret in React state"; same as screens-5 gap 1.

## Questions for Sean

1. D891: REPLACE KIT as the default (not red) yes, per X5. Right?
2. D893: a new kit no longer toasts its notes (they are on the page). OK?
3. D894: on screen the paper is the stone ground, not pure white; print is pure white. Enough?
4. D898: the password interval as chips (cross-app §5) instead of the brief's CHANGE. OK?
5. D892 / gap 6: the drill takes SecretFields (secrets only through SecretField) at the cost of React state while open, or plain masked inputs read by FormData until unicron has an uncontrolled mode?
6. Q2 (standing): Recovery inside Settings.

## Checks

- `LANE=1 LOCKDOWN_REPO=/home/user/wt/lockdown-screens LOCKDOWN_E2E_PORT=8831 checks.sh screens-6 desktop web capture`: **all 20 steps exit=0** (desktop lockfile, typecheck, lint, test 466 of 466, build, classname, desktop-bare 466 of 466; web install, build-wasm, typecheck, lint, test, build, cargo, e2e on 8831; capture install, typecheck, lint, build, engines). Load 9 to 20 from the other lanes. Logs: `$S/lockdown-gw/logs/screens-6/`.
- `count-classname.mjs`: desktop 0 (baseline 4), popup 0. `lookalikes.cjs` over `apps/desktop/src`: 0 (baseline 0).
- Strict `pnpm shots --sizes 1440x900,390x844,768x1024 --only desktop-recovery` (skip-axe): 36 of 36, exit 0, in `$S/shots/after/lockdown-screens-s6/` (the two viewers retaken after the focus fix, also exit 0).
- `pnpm shots:built --only desktop-recovery`: 24 files (6 screens × phone/desktop × graphite/stone), exit 0. The print pages are black on the stone ground in both themes.

## Not verified

- `pnpm ds:ratchet` (snds/dsa answers 403): counted with `count-classname.mjs` (desktop 0, baseline 4; popup 0) and `lookalikes.cjs` over desktop src (0). The Tauri shell's clippy and tests (no WebKitGTK), the WebKit engine check (where print is proven in CI), cargo deny and vet. No Rust changed; lane mode ran no cargo.
- A real print and a real Save as PDF; a real account's slot check; a screen reader on the viewer's first focus (the dialog, named by its title).
- rules.md §12 by eye: one primary per layer (NEW ITEM in chrome, none in the section; CHECK KIT, CREATE KIT, REPLACE KIT, I HAVE IT, DONE in their layers); rows on the 4 px grid (52/64 rows, 32 between groups); no glass or gradient; the selected chip is inverted ink, and the identity color is only on the switch and the primaries; no live color; no needs-you added. axe was not run (`--skip-axe`).
- Servers: none of mine left running (shots on an ephemeral port, closed; e2e on 8831 stops itself). `$S/shots/after/lockdown-screens-s6/` is mine; delete after the merge.
