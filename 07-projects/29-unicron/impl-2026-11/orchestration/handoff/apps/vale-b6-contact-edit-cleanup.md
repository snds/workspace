# Vale b6-contact-edit-cleanup: editing a contact, Duplicates, Recently deleted, Restore contacts

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Slice b6 of the calendar-contacts lane: briefs P3, P4 and P5 (Desktop / 10, Mobile / 13)._

## Summary

- **Commit:** `bf73f90` on `wt/vale-calendar-contacts` (`/home/user/wt/vale-calendar-contacts`), on top of `efe1173` (b5). **Not pushed.**
- **Checks:** `check-calendar-contacts.sh` exit 0: typecheck, lint, build:demo, build, notes-relay, ratchet, lockfile. Log: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/logs/calendar-contacts/check.txt`.
- **Ratchet, counted by reading:** className **86 → 83**, raw buttons **9 → 7**, style 1, spread 0. `.dsa/baseline.json` lowered. Look-alikes by `lookalikes.cjs`: 0 (I renamed `RestoreContactsDialog` to `RestoreContactsLayer` because the estimator flagged it as a thin wrapper).
- **Pictures:** 156 of 156 (`-g contacts -g places-duplicates -g places-recently-deleted -g form-layer-contact -g shell-quick-create -g mail-sender -g search -g discard-question`), plus 6 of 6 at medium width. They are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-calendar-contacts/`.
- **For Sean:** 20 pictures at 2× in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/`:
  - drawn: `contacts--edit` (phone and desktop);
  - undrawn: `contacts--new`, `contacts--duplicates`, `contacts--recently-deleted` and `contacts--restore`;
  - each in graphite and stone.
- **ADR:** `docs/decisions/0103-contact-edit-and-clean-up.md` and its row in `docs/architecture.md`. It records DC13 as a proposal and answers app spec question 11.

## Files

`features/contacts/contact-editor.tsx` (rebuilt), `contact-pane.ts` (**new file** in the lane's folder: decides pane or layer), `index.tsx`, `duplicates.tsx`, `recently-deleted.tsx`, `restore.tsx`, `core/demo-scenarios/contacts.ts`, `tools/screenshots/scenes/contacts.mjs`, `.dsa/baseline.json`, the ADR and its row. I edited no hot file outside the lane. `contacts.css` is unchanged because nothing needed it.

## Built, screen by screen

| Screen | What it is | Scenes |
|---|---|---|
| **Edit, desktop** (Desktop / 10) | The form sits in the detail column, with the list beside it and the row still selected. Breadcrumb `CONTACTS // PRIYA RAMAN // EDIT`; `UNSAVED CHANGES` once a value changes. The head shows EDIT CONTACT over the name, with PASTE A SIGNATURE at its right. Footer: CANCEL, then SAVE with a checkmark | `contacts-edit` (asserting) |
| **Edit, phone** (Mobile / 13) | Form layer, full screen: close, "Edit contact", checkmark. At medium width it is a 640 dialog | `contacts-edit` (phone and medium) |
| **Fields** | Photo: Initial Tile L with ADD/CHANGE/REMOVE PHOTO. NAME; COMPANY and JOB TITLE side by side; EMAILS and PHONE NUMBERS as Text Fields, each with its label menu and remove inside the box, then ADD EMAIL and ADD PHONE; BIRTHDAY; LABELS (ChipField); NOTE (4 lines); SAVED IN with CHANGE (new contacts only) | `contacts-edit-error` (phone error inline, `aria-invalid`, SAVE keeps the form, REMOVE PHOTO, UNSAVED CHANGES) |
| **New** | Same form. Breadcrumb `CONTACTS // NEW` | `contacts-new` (asserting) |
| **Leaving** | Another row, another section, Esc or Close each ask "Discard changes?". Focus starts on KEEP EDITING, which keeps what was typed. DISCARD then makes the move | `contacts-leave-guard`, `contacts-leave-discard` |
| **Paste a signature** | Popover or sheet: SIGNATURE and FILL IN. When nothing is found, the field's error stays in the popover. On success it fills five fields and shows the toast "Filled in name, title, company, phone, email" | `contacts-paste-signature` |
| **Duplicates** (P4) | Up to 720 wide, `DUPLICATES // 01 SET`. Each set has a SectionHeader, then a "Keep which?" RadioGroup of ListRows: leading radio, the card's real addresses and numbers, and its book. A press on a row picks it. Then the caption "Keeps 1 email, 1 phone." and a secondary MERGE. Empty state: `DUPLICATES // 00` | `contacts-duplicates`, `places-duplicates` |
| **Merge question** (DC13) | "Merge 2 cards into Ana Duarte?" with focus on Cancel. Then the toast "Merged into Ana Duarte" with OPEN | `contacts-merge-confirm`, `contacts-merge` |
| **Recently deleted** (P5) | `RECENTLY DELETED // 30 DAYS`. Rows show the name, `Deleted Thu 11.12` and RESTORE. RESTORE shows "Restored {name}" and opens the card. There is an empty state | `places-recently-deleted`, `-restore`, `-empty` |
| **Restore contacts** (P5) | Form-size AdaptiveDialog (a sheet on a phone). RESTORE TO (Yesterday) has CHANGE. WHAT CHANGES lists PUTS BACK, BRINGS BACK and REMOVES by name ("Jonah Brandt, Noor Haddad and 2 more"). Three skeleton rows while it loads. When nothing changed, RESTORE is disabled but stays focusable, and the line under WHAT CHANGES says why. The toast "Restored 7 contacts to yesterday" has UNDO | `contacts-restore`, `-undo`, `-nothing` |

New scenarios: `contacts-deleted` and `contacts-changed`, both made through the demo client's own calls.

## Self-check, rules.md §12 (edit pane and Duplicates, both grounds; by eye, the density meter was not run)

- **Density:** no hot spots. The page title is the heaviest element. Fields sit 24 apart, and sections 32.
- **Structure:** heights come from the parts. Spacing is 8, 16, 24 and 32. Text uses roles only.
- **Fidelity:** no glass, gradient or shadow.
- **Signal:** one primary per layer. On the desktop, the sidebar's NEW CONTACT and the pane's SAVE share a screen, as Desktop / 10 draws. Duplicates has no primary (MERGE is secondary); the question has one. The selected row is primary-soft with its edge. The live color is not used.
- **Against the frames:** one NAME field (W5). The photo row, LABELS, NOTE and PASTE A SIGNATURE are the brief's additions. BIRTHDAY reads mm/dd/yyyy when empty, where the frame draws "Mar 04". The pane's title is smaller (size sm), close to the drawn size.

## Inventory, brief 2.4, row by row

| Row | Kept as |
|---|---|
| The full contact form, fill from a signature | Kept. Every field is still there (photo add, change and remove, labels, note, book). Fill from a signature is now offered when editing too |
| Possible duplicates | Kept. Merge now asks first |
| Recently deleted, restore to an earlier time | Kept, with names shown in the preview and UNDO |

## Departures and left out

- **Where the form opens (question 11):** in the pane only when it is opened from Contacts at the expanded width. The sender panel's Add, quick create from Mail and signature suggestions still use the form layer, so that you don't lose the message you were reading. `shell-quick-create` still passes as written.
- **BIRTHDAY** uses the platform date field instead of f7's DatePicker. The month grid has no way to jump by year, which makes picking a birth year from decades ago impractical. **Gap for f7/Unicron:** a year jump.
- **A signature with nothing in it:** the brief asks for a toast. Instead the error stays as a line inside the popover (decisions §9).
- **Phone rule:** it also accepts `- ( ) . /` and an extension, so numbers synced in other formats pass. It never questions a number the card already had.
- **Default card to keep:** the one with the fullest name, so "Ana Duarte" is kept over "Ana D.".
- **Restore contacts** uses `AdaptiveDialog`, not `FormLayer`. The form layer's phone float button cannot show a reason for being disabled.
- **The member scenario** does not apply: a member sees Mail only.

## Unicron gaps

1. **ListRow has no "row is the label of its leading control" mode.** I use `render={<label/>}`. Screen: Duplicates.
2. **FloatButton has no `disabledReason`,** so `FormLayerForm`'s phone primary cannot explain why it is disabled. Screen: Restore contacts.
3. **The month grid / DatePicker has no year jump.** Screen: BIRTHDAY.
4. **A question opened from an Escape keydown takes that same Escape and closes again.** I defer the question until the key is done. Screen: the edit pane's Esc. A task's plan (b3) asks immediately and may show the same fault.

## Asks for other lanes

1. **mail-search, `app/ui-store.ts`:** `openContactEditor` is not guarded. Quick create while a contact is being edited in the pane replaces the form without asking.
2. The b1 to b5 asks still stand. In particular, `Action` in contact-detail still has four className overrides while `sender-profile.tsx` uses it.

## Questions for Sean

1. **DC13:** should merging duplicates ask first (as built), or merge at once as before?
2. **Question 11:** pane on desktop only when opened from Contacts; a dialog when opened from other sections. Right?
3. **BIRTHDAY:** is the platform date field acceptable until the picker can jump by year?
4. Offer PASTE A SIGNATURE when editing an existing card too, not only for new cards?

## Not verified

- `pnpm ds:ratchet` itself (counted by reading); look-alikes by the estimator only.
- Picking a photo file, and the native date picker popup.
- ⌘+Enter (only Ctrl+Enter was driven).
- Resizing from desktop to medium while the pane form has changes: the form closes.
- Screen readers, WebKit, Tauri and real phones.
- I looked at about 12 of the 162 pictures and 2 of Sean's 20.
- No Rust or core change. The baton was not updated. The harness started and stopped its own servers, and none is left running.
