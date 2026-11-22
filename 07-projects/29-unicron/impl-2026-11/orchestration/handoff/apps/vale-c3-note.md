# Vale c3-note: the note, its toolbar, links, reminders and colors

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Lane notes-settings, slice c3. It covers brief N2, as drawn in Mobile / 15 and in the detail column of Desktop / 11._

## Summary

- **Commit:** `b51d340`, "The note on unicron: top line, title field, chips, checklist and its layers (ADR-0106)". It is on `wt/vale-notes-settings` in `/home/user/wt/vale-notes-settings`, on top of `6d9053e`. **Not pushed.**
- **Checks:** `check-notes-settings.sh` exits 0. That covers typecheck, lint with no warnings, build:demo, build, the notes-relay tests, the ratchet and the lockfile.
- **Ratchet, counted by reading the source:** className goes from **106 to 92** and style from **1 to 0**. Spread stays at 0 and plain buttons at 12. I lowered `.dsa/baseline.json`. The look-alike estimator finds 0.
- **Pictures:** the full `pnpm shots` run passed 622 of 622, in `$SP/shots/after/vale-notes-settings/`. Compared with `shots/before/vale-foundation`, the only scenes that differ are notes scenes, c1's settings scenes and `status-copy-blocked` (it copies a note). No mail, calendar, contacts, search or shell scene changed.
- **For Sean:** 30 pictures at 2× in `$SP/shots/built/vale/`. I looked at them.
  - Drawn: `drawn/notes--note__phone__{graphite,stone}` and `drawn/notes--list-note__desktop__{graphite,stone}`.
  - Undrawn: `undrawn/notes--{link-form,rename-banner,remind,color,readonly}__{phone,desktop}__*`, `notes--add-line__phone__*`, and a retake of `notes--format-bar__*`. On a phone, the format bar now shows only while you write.
- **ADR-0106** has its row in `docs/architecture.md`.

## Built, screen by screen

- **The note** (`note-detail.tsx`, `note-editor.tsx`, `.note-body` in `styles/notes.css`). `NoteDetailPane` keeps its props `{id, fresh, onClosed}`.
  - **Top line.** The overline reads `NOTE // EDITED 07:16`. It adds `// SHARED`, `// SHARED // YOU CAN READ|EDIT`, `// LOCKED` or `// ARCHIVED` when they apply.
  - **Who is here.** Each person shows as an Initial Tile S. `PeopleHere` has a new optional `tiles` prop; the team views are unchanged.
  - **Toolbar (desktop and medium).** Pin (a toggle), Remind, Color, and More (named "Note actions"). It is one Tab stop.
  - **More menu.** Archive or Unarchive, Share…, Keep as my own note, Copy as Markdown, Show on the map, then Lock note, Lock now or Remove lock, then Delete.
  - **Title.** It is a separate field named "Title", 48 px on desktop and 32 px on a phone, with the placeholder "Title". It still writes the note's first line, so nothing stored changes (details in the ADR). The text below is a second field, named "Text".
  - **Chips row.** It holds the reminder (with DONE), the links, the tags, and then TAG and LINK. LINKED FROM sits under it.
  - **Checklists.** Each item uses unicron's `Checkbox`, through a React node view. Rows are 52 px with a hairline under each. Done items are struck through in the label ink.
  - **Links.** A `[[link]]` to a note that does not exist uses the label ink.
  - **`[[` list.** It is restyled as a solid, square menu.
  - **Format bar.** It is docked on desktop.
- **Phone.**
  - The TopBar holds back and More. More opens one sheet: Pin, Remind me…, Color…, and then the rest of the More list.
  - The add button continues the note with a line of the same kind as the last one: a checklist item, a list item or a paragraph.
  - While you write, the format bar takes the bottom row's place.
- **Small layers.**
  - **Remind:** a menu headed REMIND ME on desktop, or a sheet on a phone, with Pick a date and time….
  - **Color:** a popover or sheet holding `SwatchChoice kind="note"`, which offers No color and the ten colors. The tints and `noteFill` are gone, which completes DC3.
  - **Link this note:** an `AdaptiveDialog`, 640 px on desktop and full screen on a phone. It has a SearchField and EVENTS, PEOPLE and CONVERSATIONS, built from the f4 adapters. Rows already linked show LINKED, and pressing one unlinks it. With no match it says "Nothing matches "…"".
  - **Rename banner:** a compact info Banner with UPDATE LINKS and a dismiss button. It is stored in `useRenameQuestions`, so it comes back if you reopen the note.
- **States.**
  - An empty new note is thrown away when you leave it.
  - A note shared for reading shows its banner and no format bar; its title, text and checkboxes are read-only.
  - "Nothing open." is unchanged.
  - A deleted note says "That note is gone.". A failed read shows a critical EmptyState with TRY AGAIN. Loading shows skeleton rows.
  - Archive and delete toasts have UNDO.
- **Keys.**
  - Esc leaves the text or the title, and a second Esc closes the note.
  - ↑ on the first line, or Backspace at the start, moves to the title. Enter in the title moves to the text.
- **Scenario:** `notes-shared-read`.
- **Scenes.**
  - Kept names: `notes-note`, `notes-note-actions`, `notes-link`, `notes-format-bar`. `notes-format-bar` and `notes-sketch` now start writing on a phone, and `notes-remind-time` now runs on a phone too.
  - New: `notes-note-list`, `notes-checklist`, `notes-esc`, `notes-pin-remind-color`, `notes-tag-link`, `notes-archive-delete`, `notes-link-none`, `notes-add-line`, `notes-rename-banner`, `notes-rename-update`, `notes-readonly`, `notes-color`, `notes-remind`. All of them assert something.
  - `noteAction()` now also drives the phone sheet. `shell.mjs` imports it and still passes.

## Self-check, rules.md §12 (by eye; the density meter was not run)

- **Density.** No hot spot. The title is the heaviest element and the checklist reads first, as drawn. Two inverted "on" squares compete with it: Pin, and Checklist on the bar.
- **Structure.**
  - Text uses the body role (16/24) and the rows are 52 px. Spacing between parts is 4, 12, 16 and 24 px.
  - The title is 4 px under the overline, which lines up with the list's head.
  - The title field snaps to whole lines.
- **Fidelity.** No glass, gradient, shadow or round shape. The old pill chips and the shadowed `[[` popover are gone.
- **Signal.**
  - The primary color appears only on the phone's add button and the sidebar's create button. A layer's own primary is the only one in that layer.
  - Swatches appear only as 8 px squares.
- **Against Mobile / 15.** The overline, the large title, the hairlined checklist, the struck-through done rows and the add button match. Differences:
  - The done box is ink with a check (unicron's Checkbox), not an indigo fill.
  - A chips row appears because the demo note has a link and a tag.
- **Against Desktop / 11.** The layout matches. The toolbar and the docked bar are additions from the brief.

## Inventory, brief 2.5 row N2 (kept, item by item)

- **note-detail:**
  - Pin is kept.
  - The reminder chip (due and Done) is kept.
  - Links with open and unlink are kept.
  - Tags are kept; adding one now goes through a TAG layer.
  - LINKED FROM, Archive, Share, Keep as my own note, Copy as Markdown, Lock, Lock now, Remove lock, Delete with undo, Passphrase, Share and Relay dialogs are all kept.
  - Show on the map is new.
- **note-editor:** Yjs live sync, guest shares, saving, images (paste, drop, add), scans, sketches, the `[[` picker, Enter on a link, the format bar, and moving checked items down are all kept.
- **The other N2 files:**
  - `link-picker`: kept, now with the adapters.
  - `remind-menu`: kept, now with a phone sheet.
  - `note-color-menu`: kept, now with swatches.
  - `wiki-suggest`: kept.
  - `people-here`: kept.
  - `rename-links`: kept, now as a banner.

## Left out, and why

- **The rename question when a note closes inside 1.5 s of typing.** The check runs on unmount and the store keeps the answer, but no banner shows until the note is reopened.
- **LinkedNotes and SharedNoteCards.** Both are in my owned paths, but no brief item in this slice restyles them.
- **Asking before Remove lock (N5).** That is c6's.
- **Lock and Share layouts.** Those are c6 and c7.

## Unicron gaps

1. **The f4 row adapters have no status or tag slot.** LINKED stands beside the row, in a flex wrapper. Screen: Link this note. This also needs an ask of the adapters' owners (mail-search and calendar-contacts): an optional `status` or `tag` prop on `MessageRow`, `PersonRow` and `OccurrenceCard`.
2. **A layer opened from another layer's row has no trigger.** On a phone, Remind and Color come from the More sheet, so a hidden `Button` stands in as the trigger, and focus falls to the page when they close. Screen: the phone note.
3. **`ToolbarToggle` "on" is inverted ink.** That makes Pin and Checklist the heaviest marks on a resting note.
4. **`TextField` with `list` becomes a combobox, with no styled suggestion list.** It falls back to the browser's datalist. Screen: the TAG layer.

## Questions for Sean

1. Is the title as its own field over the first line (stored format unchanged) right? Or should a note get a real title field? That would be a core change.
2. Should the chips row always show TAG and LINK, as built, or only appear when there is something in it?
3. The phone's add button is named "Add line" and continues the note with a line of the same kind. Is that right?
4. Pressing a LINKED row in Link this note unlinks it. Is that OK, or should it do nothing?
5. The done checkbox is unicron's ink check, not Figma's indigo fill. Is that OK?

## Not verified

- **`pnpm ds:ratchet` itself.** I counted by reading, and look-alikes come from the estimator only.
- **"Stays after a reload".** The demo keeps notes in memory, so I tested close and reopen, which re-reads from the core. I did not test a page reload against a real core.
- **Live sync of a title edit with a second device.** I did not run the relay end to end.
- **A real on-screen keyboard, iOS, Tauri and WebKit.** The scenes ran in Chromium only.
- **Screen readers.** The names and roles are asserted by the scenes; I did not hear them with a screen reader.
- **Servers.** `pnpm shots` and my debug driver use port 0 and stop themselves, so nothing of mine is left running. The debug driver is in `$SP/c3dbg/`.
