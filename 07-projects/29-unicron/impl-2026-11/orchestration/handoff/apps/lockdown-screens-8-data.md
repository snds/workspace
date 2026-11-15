# Lockdown screens-8-data: Import, export and backups

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane "screens", worktree `/home/user/wt/lockdown-screens`, branch `wt/lockdown-screens`. Commit `3615202`. Record in the repo: `docs/plan/83-redesign-data.md` (D910–D919). Not pushed._

## Summary

Settings → Import and export and Settings → Backups, rebuilt from briefs T7 and T8. Neither has a drawn frame.

- **Import and export** is two Field Rows, IMPORT and EXPORT.
- **Import** is a Form in three steps, with the step in the overline. The file shows as a chip once it is chosen. The last step offers FIND DUPLICATES.
- **Export** is one Form. The kinds of file are Radio Rows. A field's problem shows under that field.
- **Backups, off:** a short form. Its one primary is TURN ON BACKUPS. On a phone it is the extended FloatButton at the end of the bottom row.
- **Backups, on:** rows that save themselves. TURN OFF BACKUPS asks first.
- **A failed backup** shows the critical Banner at the top, with BACK UP NOW.
- **The web vault** draws none of the three. A new test proves it.

## Built, screen by screen

Pictures: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/undrawn/`. Each one is phone and desktop, graphite and stone.

| Picture | What |
|---|---|
| `settings-import--choose__*` | IMPORT // STEP 01 // 03, "Import from another app". WHERE IS IT FROM? and INTO WHICH VAULT, the file as a FileChip (CSV, logins-export.csv, 28 bytes), CHOOSE ANOTHER FILE…, the plain-text caption, CANCEL and CHECK FILE. A 640 dialog; full height on a phone. |
| `settings-import--password__*` | "This file has its own password": the file's name, a SecretField with the hint for its kind, and OPEN FILE, which waits with "Type the file's password first." |
| `settings-import--preview__*` | STEP 02 // 03. The core's summary is the title ("26 items in this file: 24 new, 2 already here as they are."). WHAT THE FILE HOLDS has a compact row per kind with its count (22, 03, 01). Then WHAT CAN'T COME ALONG 02 and BRING IN 24 ITEMS. |
| `settings-import--done__*` | STEP 03 // 03. The report is the title: "24 items brought in, 2 items already here." Under it: "You can delete the file you imported now.", one line about duplicates, FIND DUPLICATES and DONE. |
| `settings-import--restore__*` | RESTORE // 2026.10.29 06:44, at the preview: "41 items in this file: 0 new, 1 changed since the backup was made, 40 already here as they are.", and BRING IN 1 ITEM. |
| `settings-export--form__*` | EXPORT, "Export your vault". WHAT TO EXPORT, then KIND OF FILE as six Radio Rows with their sentences (recommended first, age second). Then WHAT THE FILE WILL HOLD, the password twice in SecretFields, and CHOOSE WHERE TO SAVE…. On desktop, the footer sits below the dialog's scroll (Unicron gap 6). |
| `settings-backups--off__*` | "Backups are off. …". FOLDER "None chosen yet" with CHOOSE…, HOW OFTEN and KEEP with CHANGE, and the backup password twice. TURN ON BACKUPS waits with "Choose a folder first." On a phone it is the extended FloatButton in the bottom row. |
| `settings-backups--on__*` | BACKUPS On with BACK UP NOW (secondary). LAST BACKUP "Backed up 9 hours ago" and "Next … while Lockdown is unlocked." Then Include crown jewels (on), FOLDER, HOW OFTEN, KEEP and BACKUP PASSWORD Set with CHANGE…. Then IN THE FOLDER 06 with RESTORE… on each file, and TURN OFF BACKUPS at the foot. |
| `settings-backups--crown-waiting__*` | The switch on, with D565's line under it: "Your next backup will be the first to include your 2 crown jewels." |
| `settings-backups--crown-off__*` | The switch off, D564's off sentence, and "2 crown jewels aren't in your backups. …". |
| `settings-backups--failed__*` | The critical Banner "The last backup didn't work" with the core's reason and BACK UP NOW. LAST BACKUP says "Backed up 4 days ago". |
| `first-run--import__*` | Screens-2's first-run step, re-taken. It is unchanged here; the wizard it opens is the new Form. |

Also taken, but not sent: `desktop-settings-export-plain` (a CSV: NOT IN THIS KIND OF FILE, the warning Banner, the Checkbox, and the yes waiting with its reason) and `desktop-settings-backups-turn-off` (the question, focus on CANCEL, the Checkbox, TURN OFF). I looked at every state at 768×1024. I did not take 844×390.

## Left out, and why

1. **FIND DUPLICATES lands on Health, not on the review.** The duplicates review is a dialog inside Health, with no place of its own (vault lane). The first run does not show the button, because it has no Health yet.
2. **Phone Forms keep the AdaptiveDialog's full-height sheet.** CANCEL and the yes share the foot. There is no top bar with a checkmark, and back does not go one step (4.0, T7).
3. **"Where is it from?" and "What to export" stay NativeSelects.** Each choice is a name, not a sentence. The kind of file is now Radio Rows.
4. **The import report's notes** (`ImportReport.notes`) are still not shown, as before.

## Files

- `apps/desktop/src/features/import/{import-wizard.tsx, import-model.ts, import-export-section.tsx (new)}` + `import-wizard.test.tsx`
- `apps/desktop/src/features/export/{export-dialog.tsx, export-model.ts}` + `export-dialog.test.tsx`, and `export-dialog-age.test.tsx`. The age test picks the age kind by the control that changed (a Radio Row), so it had to change in this slice. It is in my folder, not in my path list. `age-export.ts` itself is unchanged.
- `apps/desktop/src/features/backups/{backups-section.tsx, backups-model.ts}` + `backups-section.test.tsx`
- `apps/desktop/src/features/settings/settings-view.tsx` (screens lane): renders `ImportExportSection`, and no longer mounts the two Forms itself.
- `apps/web/src/features/web-settings-view.test.tsx` (screens lane): the new web test.
- `design/capture/src/states/screens.tsx`, `states/steps/screens.ts` (`pickImportFile`; `toBackups` now centers its row).
- `docs/plan/83-redesign-data.md`

`ImportWizard` keeps its export and props; it only gains `restoreMadeAt` and `onFindDuplicates`. `ExportDialog` and `BackupsSection` keep theirs. I edited no frozen file and no file owned by another lane.

## For the integrator and the other lanes

- **Vault lane:** a place for the duplicates review (`health-duplicates`, or an `openDuplicates` on Health) would let FIND DUPLICATES land on the review itself. Today it lands on Health.
- **Shell (found-5):** Backups draws its own failed-backup Banner from its own status, with BACK UP NOW. The shell's `BannerSlot place="backups"` offers OPEN BACKUPS, which would open the page it already sits on. The `backups` place in `banners.tsx` now has no consumer. Keep it, or drop it at the fold.
- **States:** the ids are kept, and `built` is on 11 states. New states: `desktop-settings-import-password`, `-import-preview`, `-import-done`, `-export-plain`, `-backups-on`, `-backups-turn-off` and `-backups-failed`.

## Unicron gaps

1. **`SecretField mode="edit"` is controlled only.** The file's, the export's and the backup's passwords sit in React state while their Form is open. They are emptied after every try and on close. Screens: import step 1b, export, Backups off, and CHANGE….
2. **`FloatButton` has no `disabledReason`.** The phone's TURN ON BACKUPS gives its reason only through a caption above the bottom row.
3. **`FieldRow`'s action slot is drawn for a text action.** T8 puts a secondary BACK UP NOW there. Screen: Backups.
4. **There is no file-picking part.** The window's file input is hidden and opened by a Button, and the chosen file shows as a FileChip. Screen: import step 1.
5. **`AdaptiveDialog` has no step or folio slot.** The overline carries "STEP 01 // 03" as words.
6. **`AdaptiveDialog` cannot make its footer sticky.** `DialogFooter` has a `sticky` option, but `AdaptiveDialog` does not pass it through. In the long export Form at 1440×900, CHOOSE WHERE TO SAVE… sits below the dialog's scroll. Screens: export, and any long Form.

## Questions for Sean

1. **D912:** with nothing new in a file, the yes stays BRING IN, off, with "Nothing to bring in" under it. Before, a disabled button said "Nothing to bring in". Is that right?
2. **D917:** LAST BACKUP says "Backed up 9 hours ago", a relative time (Q20: rows elsewhere use clock dates). The files in the folder use clock times. OK?
3. **D918:** turning backups off now asks first, with "Also forget the backup password" inside the question. Before, it turned off at once. OK?
4. **D919:** the crown-jewel toast lost its second sentence ("Backups you already have keep what they hold.") to fit the toast rule. D564's switch words are unchanged. OK?
5. **D138:** built as today. Crown jewels are in locked backups by default (your 2026-11-04 decision, D560). The orchestrator still lists D138 as open, so nothing here changes it.
6. **The export Form is long on desktop:** six Radio Rows with sentences. Should KIND OF FILE show the three locked kinds first and fold the unprotected ones under "More kinds"?

## Checks

- `LANE=1 LOCKDOWN_REPO=/home/user/wt/lockdown-screens LOCKDOWN_E2E_PORT=8831 checks.sh screens-8 desktop web capture`: 19 of 20 steps exit=0, covering web (including e2e on 8831, with web-vault's crown-jewel opt-in spec), capture and engines. Logs: `$S/lockdown-gw/logs/screens-8/`.
  - **desktop-test** failed on 5 s timeouts. The load average was 16 to 21 on 4 cores while the other lanes ran.
  - I re-ran the desktop set alone as `checks.sh screens-8-desktop desktop`. The first re-run still timed out under the same load. In it, my own "turns backups on" test also took over 5 s, so I made it lighter (shorter typed passwords, and HOW OFTEN moved into its own new test) and shortened the export test's passwords. No assertion was dropped.
  - The final re-run, at load about 7 to 14: **all 7 desktop steps exit=0, 478 of 478 tests pass**. Logs: `$S/lockdown-gw/logs/screens-8-desktop/`.
  - The first-run test that timed out takes the same time with and without this slice's changes (2.1 s and 2.3 s alone). It is load-sensitive on its own.
- Strict `pnpm shots --sizes 1440x900,390x844,768x1024 --only desktop-settings-import --only desktop-settings-export --only desktop-settings-backup --only desktop-first-run-import`: exit 0 once fixed.
  - The first run failed 6 pictures: the off state waited for a value that is cut in the middle. It now waits for TURN ON BACKUPS.
  - I re-took that state and two others. 84 pictures are in `$S/shots/after/lockdown-screens-s8/`.
- `pnpm shots:built` for the same states: 48 files (12 screens × phone/desktop × graphite/stone), exit 0. They were taken before the last test-only edits; the app code did not change after them.
- `count-classname.mjs /home/user/wt/lockdown-screens`: desktop 0 (baseline 4), popup 0. `lookalikes.cjs` over desktop src: 0 (baseline 0).

## Not verified

- **Not runnable here:** `pnpm ds:ratchet` (snds/dsa answers 403); I counted by hand, as above. Also not runnable: the Tauri shell's clippy and tests (no WebKitGTK), the WebKit engine check, cargo deny and vet. No Rust changed.
- **Not proven:** the OS file, folder and save dialogs; a real core's previews and refusals; the bottom row with the keyboard up on a real phone; a screen reader on the steps; axe beyond the capture's own run.
- **rules.md §12, by eye:**
  - One primary per layer: NEW ITEM in chrome. In content, TURN ON BACKUPS only while backups are off. In each dialog, its one yes. The Banner's BACK UP NOW is secondary.
  - A state is said once: BACKUPS "On" has no badge. The switch shows its own state.
  - No glass and no gradient. The live tone is not used. No needs-you was added.
  - Counts are written 02, 03, 06, 22. The text sits on the type roles.
- **Servers:** the shots used an ephemeral port and closed it. The e2e on 8831 stops itself. `ss` is missing on this machine, so I could not check the port first. `$S/shots/after/lockdown-screens-s8/` is mine; delete it after the merge.
