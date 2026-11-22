# Lockdown vault-6: an item's Details, its files and its history

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `vault`, worktree `/home/user/wt/lockdown-vault`, branch `wt/lockdown-vault`. Not pushed._

## Summary

- **Commit on `wt/lockdown-vault`:** `6861749`.
- **Numbering:** doc **74** (`docs/plan/74-redesign-item-details.md`) with **D820 to D828**. The slice text said doc 73 with D810–D819, but vault-5 took both. The vault lane still runs two slots late; the integrator settles the numbers at the fold.
- **Counts, by reading:** className on a unicron part: desktop 0 (baseline 4), popup 0 (`count-classname.mjs`). `lookalikes.cjs` over `apps/desktop/src`: 0 look-alikes.
- **Checks:** `LANE=1 … checks.sh vault-6 desktop web capture`, all at exit=0 across two runs. In the second run every web step passed, including the e2e (530 s, among them the crown-jewel opt-in), and every capture step and engines passed. Its desktop-bare failed 3 tests in other lanes' suites, `first-run` and `template-designer`: each hit the 5 s limit while the load average was about 30. `checks.sh vault-6-desktop desktop`, run again straight after, passed every step (test 166 s, bare 156 s). No timeout was raised. The first run's web e2e failed on the editor's tags box; that is fixed (see the edges ask).

## Built, screen by screen

Pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/undrawn/`, scale 2, phone 390×844 and desktop 1440×900, graphite and stone. No drawn frame covers this slice, so nothing was compared with a Figma PNG; each was checked against briefs I4–I6 and rules.md §12.

| Picture | State | What it shows |
|---|---|---|
| `item--details__*` | `desktop-item-login-away` | Details open on a login: VAULT (MOVE), FOLDER and TAGS (CHANGE; tags as chips), WHO CAN GET ITS VALUES, FILLING ON THIS SITE, SIGNED IN ELSEWHERE (`Hotel TV in Lisbon // reminds 2026.10.28` with DUE and SIGNED OUT), CROWN JEWEL, VERSION (HISTORY) |
| `item--organize__*` | `desktop-vault-organize` | Folder and tags: Folder select, Tags ChipField, Favorite Toggle Row, CANCEL and SAVE; a sheet on the phone |
| `item--fill-fix__*` | `desktop-item-login-away-fill-fix` (new) | "Filling on watch.meadowlark.example": Never fill on this site, FIELDS FIXED 02 with REMOVE, a new fix (focus in the name field), DONE |
| `item--protection__*` | `desktop-item-login-away-protection` (new) | The tier picker: a popover with its header (a sheet on the phone), three RadioRows with their sentences, the usual one marked |
| `item--away__*` | `desktop-item-away-dialog` | "Signing in on a TV?": Where, Remind me, CANCEL and REMIND ME |
| `item--files__*` | `desktop-item-insurance` | FILES 02 with ATTACH, two FileChips (PDF, XLSX: name, size, ×), "412 MB of 2 GB used for files on your server.", Details shut with its one line `Family // Home // Fill freely` |
| `item--files-remove__*` | `desktop-item-file-remove` | "Remove policy-2026.pdf?" with the history sentence, CANCEL focused, REMOVE destructive |
| `item--history__*` | `desktop-item-history` | "5 versions" for Northwind Mail (the fixture's item given seven saves; the fixture lists the last five): one ListRow per version, CURRENT, the mono line, "Changed: …", SHOW and RESTORE |
| `item--history-version__*` | `desktop-item-history-version` (new) | Version 6 shown under its row: plain values as Field Rows, the password and the code's set-up as fill-only SecretFields ("Hidden here. Restore this version to use it.") |
| `item--crown-jewel-ask__*` | `desktop-item-jewel-on` | "Keep as a crown jewel?", which Details' CROWN JEWEL → CHANGE also opens |

- **Other widths:** looked at 768×1024 for every state (in `$S/shots/after/lockdown-vault/`). 844×390 was taken too (`pnpm shots … --sizes 1440x900,390x844,768x1024,844x390`, strict, 0 failures after the history-version fix).
- **rules.md §12, by eye:** one primary per layer (SAVE, DONE, REMIND ME, REMOVE, RESTORE in their layers; the pane itself adds none); the row actions are quiet text; the value is the first read in each row; no glass or gradient; the live colour is not used; DUE is a warning Badge beside a date (the state said once). Spacing comes from the parts' own rows.

## What changed

- `features/vault/detail-pane.tsx` (the Details zone only): one list of rows; the shut line names the vault, folder and tier (`useExposure`, read once); `useItemMenu` returns `askJewel` (an addition) so the CROWN JEWEL row opens the menu's own question.
- `features/organization/place-panel.tsx`: rebuilt as the VAULT, FOLDER and TAGS rows; MOVE through the gate; CHANGE opens OrganizePrompt. Gains `size` and `canEdit` props; its jewel question moved to the menu's.
- `features/organization/organize-prompt.tsx`: AdaptiveDialog, ChipField tags, Favorite Toggle Row, failure as a compact critical Banner. Props unchanged.
- `features/organization/tags-editor.tsx`: with a `label` (the Folder and tags Form) it is unicron's ChipField; without one (the item editor, edges' file) it keeps today's chips over a plain input. ChipField adds a `role="status"` region, and edges' `apps/web/e2e/steps/editor.ts` `generatorStrength` reads the dialog's only status: the web e2e's Wi-Fi test failed on it in my first run. Props kept, `label` and `helper` added.
- `features/depth/item-protection.tsx`: `ItemProtection` is the tier row with the picker (props kept, `size`, `canEdit`, `exposure`, `onExposure`, `itemTitle` added; `crownJewel` and `onNotice` now optional); new `EmergencyAccess` Toggle Row and `useExposure`.
- `features/export/export-opt-in.tsx`: a Toggle Row in the "Exports and backups" region; on the web the switch stays still with its reason.
- `features/bridges/fill-fix.tsx`: the FILLING ON THIS SITE row and its Form; gains `host` and `size`.
- `features/vault/away-block.tsx`: the SIGNED IN ELSEWHERE rows; `LogAwayDialog` on AdaptiveDialog. Gains `size`.
- `features/organization/files-panel.tsx`: FileChips, ATTACH, the Question, nothing on the web.
- `features/organization/history-view.tsx`: the I6 dialog. Props unchanged (row-menu-layers uses it too).
- Tests: `place-panel.test.tsx` (rewritten, 3), `files-panel.test.tsx` (+3), `history-view.test.tsx` (new, 4), `item-protection.test.tsx` (4), `export-opt-in.test.tsx` (+1), `fill-fix.test.tsx` (rewritten case, +1), `detail-pane.test.tsx` (+6, and the Security-box test counts the tier row), `vault-depth-detail.test.tsx` (the sign-in row, ATTACH).
- Harness: `states/vault.tsx` (`built` on 10 states, 3 new states, `sevenVersions`, `restFocus`); `states/steps/vault.ts` (`bringIntoView`, `detailsRowAction`).

## Left out, and why

- **SHARED WITH** (I4): the item carries no list of its sent shares; sharing's list is edges-8's. ItemShare keeps its button.
- **FROM** on a view-only share: no sender on the item. `AccessNote` stays.
- **Files right after a Document's first section**: the Use zone's order is vault-1's; Files stays after the fields.
- **ADD with sign-ins already logged**: the row shows ADD only on "Nowhere"; the ⋯ menu's "Signing in on a TV?" logs more (D823).
- **The export switch on the web**: kept, still, with "Exports and backups are made in the desktop app.", because the foundation's frozen web e2e reads its words (D827, a question).
- **The card's Use-zone caption** now repeats the Details row; it is vault-1's part.

## Unicron gaps

1. No picker that closes on a choice: the tier picker is AdaptivePopover + RadioGroup + RadioRow, closed by the app. Screen: Details → Who can get its values.
2. FileChip's main button is named by its content with no verb; the app passes `mainRender` with "Save {name}". A `mainLabel` would keep the size in the name. Screen: Files.
3. SecretField has no "never revealable" read mode; History uses `fillOnly` with its own sentence. Screen: History → a version.
4. ListRow in a dialog sits 16 px in from the Section Header above it (the fixes list in "Filling on …"). Screen: the fill-fix Form.

## Asks for the edges lane and the integrator

1. `apps/web/e2e/steps/editor.ts`: scope `generatorStrength` to the generator's own status (by its text or a name), so the item editor can pass `label` to `TagsEditor` and use ChipField too.

## Questions for Sean

1. D823: ADD only on "Nowhere", with the ⋯ menu for more. Or ADD on every sign-in row?
2. D827: draw the export switch in the web vault (still, with a reason) or not at all, as the brief says (the web e2e would change)?
3. D822: no toast for the tier, the fill fix and the two crown-jewel switches. Is the row enough?
4. D828: the core's default tier is marked "(usual)" in the picker. Is that the word?
5. DUE as a warning Badge, not the needs-you yellow (at most one needs-you per screen). Right tone?

## Not verified

- Not runnable here: `pnpm ds:ratchet` (counted by reading), WebKit, the Tauri shell's clippy and tests, cargo deny and vet.
- The OS save dialog for a file and the shell's chunked attach in a real window.
- The gate's own prompt (Touch ID) over the tier picker and the restore question.
- A screen reader through the tier popover and the history list.
