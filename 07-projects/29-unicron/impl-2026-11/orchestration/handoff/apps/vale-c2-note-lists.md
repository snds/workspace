# Vale c2-note-lists: the list, cards, the map and smart folders

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Lane notes-settings, slice c2 (brief N1; Mobile / 14 and Desktop / 11's list column)._

## Summary

- **Commit:** `6d9053e` "Note lists: rows, cards, the map and smart folders on unicron (ADR-0105)" on `wt/vale-notes-settings` in `/home/user/wt/vale-notes-settings`, on top of `242f8c6`. **Not pushed.**
- **Checks:** `check-notes-settings.sh` exit 0 (typecheck, lint, build:demo, build, notes-relay tests, ratchet, lockfile). One earlier run failed only the relay test, on `EADDRINUSE 127.0.0.1:41234`: another lane's relay test held the fixed port at that moment. The rerun passed.
- **Ratchet, counted by reading:** className **108 → 106**, plain buttons **14 → 12**, style 1, spread 0. `.dsa/baseline.json` is lowered. The look-alike estimator finds **0**.
- **Pictures:** `pnpm shots` full run 572 of 572 passed (`$SP/shots/after/vale-notes-settings/`). `-g notes -g smart-folder` 114 of 114, medium included (`$SP/shots/after/vale-notes-settings-c2/`). Against `shots/before/vale-foundation`, only notes scenes, `form-layer-smart-folder`, `status-copy-blocked` (a note copy, over the new list) and c1's settings scenes differ.
- **For Sean:** 16 new pictures, plus the retaken `notes--folders-sheet` and `notes--format-bar`, in `$SP/shots/built/vale/`. I looked at each one.
  - `drawn/notes--list__{phone,desktop}__{graphite,stone}.png`
  - `undrawn/notes--{cards,map,smart-folder-form}__{phone,desktop}__{graphite,stone}.png`
- **ADR:** 0105. DC3 is recorded as Proposed, with Q6.

## Built, screen by screen

**The list** (`features/notes/index.tsx`, `note-row.tsx`, new `note-meta.ts`)
- **Page head.** The overline reads `NOTES // 04`, `{FOLDER} // NN` or `NOTES // #TAG // NN`. It drops the count while loading or after an error.
- **Title.** Notes, the folder's name, Pinned or Archive.
- **Head actions.** From medium width up, the head holds LIST · CARDS · MAP (a single `FilterChipGroup` "View") and More. On a phone the head holds More only, and the view choice stays in f3's Folders sheet.
- **Status line.** The fact is the relay's state, then the last edit: `SYNC OFF // EDITED 07:16`. The four states are SYNCED, SYNC OFF, CONNECTING and NOT SYNCED.
- **Relay error.** The section `Banner` "Notes didn't sync" shows the relay's words and OPEN SYNC, which calls `openSyncSetup()`.
- **Sections.** DUE, PINNED and RECENT, each with a `SectionHeader` count.
- **Rows.** `NoteRow` has a new optional `list` prop that renders the drawn row:
  - `ListRow` inline with plain meta.
  - The meta reads `Edited 07:16`, then at most one of `// 4 items` (from `noteTasks(true)`), `// 1 linked`, or the time glyph with the reminder's time.
  - One tag at the end: DUE, PINNED, LOCKED, SHARED or the first tag.
  - No snippet.
  - The 8 px swatch square stands after the title (see gaps), and the color is said after the name.
- **Search's row** is unchanged when `list` is not passed.
- **Other states.** Empty states per 5.2 (with IMPORT on an empty Notes), three skeleton rows while loading, and `LoadState` when the read fails.
- `components/list-row.tsx` is no longer imported by Notes.

**Cards**
- `Tile`s in 2 columns (phone, or beside an open note), 3 (medium) or 4 (desktop).
- Each tile has a 4 px swatch edge (no edge without a color), the cover image, the title, up to six caption lines of the snippet, an `Edited WED` foot and the one tag.
- The list fills the width until a note opens. Then list and detail stand side by side with Back.

**The map** (`note-graph.tsx`)
- Notes are small squares, and a note's color is its square's edge.
- Links are 1 px faint hairlines.
- Linked items are outlined squares with their glyph, dashed when they are not on this device.
- The open note gets a 2 px primary-fill outline on a primary-soft square, never a solid fill.
- Bottom right is unicron's `Toolbar` "Map": Zoom in, Zoom out, Fit and the toggle Unlinked notes. The frosted rounded capsule is gone.
- The kind filters became a `FilterChipGroup` legend at the top left.
- The map has one Tab stop. Arrows go to linked squares first, and Enter opens.
- The map now fills its column to the foot. It used to stop at 320 px.
- Empty: "Nothing to show." / "Turn on unlinked notes."

**The smart folder form** (`note-folders.tsx`, new `swatch-picker.tsx` `SwatchChoice`)
- It sits in f6's form layer, with the brief's title rule and line.
- Fields:
  - NAME and HAS THE WORDS: `TextField`.
  - HAS ANY OF THESE TAGS: `ChipField`, with the tags in use as its helper line.
  - LINKED TO: a `FieldRow` with CHANGE opening an `AdaptiveMenu`. The row is stacked on a phone.
  - COLOR: a `RadioGroup` of It doesn't matter, Any color and the ten colors, each with its 8 px square and its name.
  - Two `ToggleRow`s.
- **Footer:** DELETE, Cancel, and CREATE FOLDER or SAVE.
- **Delete** raises the toast "Deleted {name}" with "Its notes are still in Notes" and UNDO. UNDO re-saves the same rules (the core has no undelete). If the folder was the place, it becomes the place again.

**DC3:** `detailTint` is no longer passed, and cards draw no tint. The cards' unused radius and width knobs are removed from `notes.css`.

**Scenarios** (`core/demo-scenarios/notes.ts`): `notes-due`, `notes-empty`, `notes-read-fails`.

**Scenes** (`scenes/notes.mjs`). Kept names: `notes`, `notes-cards`, `notes-map`, `notes-smart-folder`, `notes-folders-sheet` and `form-layer-smart-folder`. New: `notes-map-keys`, `notes-due`, `notes-tag`, `notes-archive`, `notes-relay-error`, `notes-empty`, `notes-error`, `notes-more` and `notes-smart-folder-save`. Every new scene asserts. Here is what they check:

| Scene | What it checks |
|---|---|
| `notes` | PINNED 01 and RECENT 03. The drawn row: detail, tag, no snippet, the square, no tint. The status line's relay state |
| `notes-cards` | 2, 3 and 4 columns at the three widths |
| `notes-map` | The toolbar, one Tab stop, no round node |
| `notes-map-keys` | Unlinked notes turns off and back. An arrow reaches a linked square, and Enter opens the note. The selection is an outline on primary-soft, with no solid square |
| `notes-smart-folder-save` | Create with LINKED TO changed, and the folder becomes the place. DELETE says the notes stay. UNDO restores the folder and the place |
| `notes-more` | Import, Export, Sync and the two switches all work |
| `notes-due`, `notes-tag`, `notes-archive`, `notes-relay-error`, `notes-empty`, `notes-error` | Their states, with their actions |

## Self-check, rules.md §12 (the list; by eye, no density meter)

- **Density:** no hot spot. The page title is the heaviest element, and the rows read first.
- **Structure:** rows are 92 px (inline, plain meta), on the 4 px grid. Sections are 16 px apart. The header-to-row spacing is the parts' own.
- **Fidelity:** no glass, blur, gradient or round shape. The map's frosted capsule and round nodes are gone.
- **Signal:** the identity color shows only on the create button, the current nav item's soft tile and the map's selection outline. Swatches appear only as 8 px squares, 4 px edges and square edges, never behind text.
- **One primary per screen:** the create button. In the form layer, CREATE FOLDER.
- **Against Mobile / 14:** the head, section headers, row anatomy and tag match. Differences:
  - The square sits after the title.
  - The count reads `04` where the frame has `024`: real data.
  - Times are real (`07:16`).
- **Flaws:**
  - With a long folder name, the head's chips wrap under the title.
  - The map's legend chips are "on", so they draw in inverted ink and weigh more than the old outline.

## Inventory (brief 2.5, row N1), kept row by row

- Cards: kept.
- The map: kept, including drag, pan, pinch, zoom keys and the kind filters.
- Smart folders: kept (create, edit, delete, now with undo).
- Tags combined with a folder: kept.
- Archive: kept.
- Due notes: kept.
- Lock and share marks: kept, as the LOCKED and SHARED tags in rows and on cards.
- Sync state: kept, as the status line, the banner and the More menu.
- The More menu's set-up items: Import, Export, Sync, Move checked items down and Find text in images. All are kept and asserted.

## Left out, and why

- **The note pane's own tint:** `note-detail.tsx` still paints its color, and the color menu still uses the tints. Both belong to c3 (N2).
- **The status line's fact as a button** to open sync set-up: `app/status.tsx` is mail-search's file. The set-up is reachable from More and from the banner.
- **AdaptiveMenu for More:** it stays a `DropdownMenu` until c8 moves its items to Settings.

## Unicron gaps

1. **`ListRow` `leading` is the 40 px index column.** An 8 px swatch square there moves colored titles 48 px right of the others. The square goes in `marks` instead. Ask: a leading slot that hugs small marks. Screen: the Notes list.
2. **A list column gives no height to fill.** The map measures its scroller to fill it. Ask: a fill mode on `AppFrameList`. Screen: the Notes map.
3. **`AppFrameStatusLine`'s fact cannot be made a button from a lane.** Ask: a `useScreenFact` action (shell owner). Screen: Notes on desktop.

## Asks for other lanes

- **mail-search** (`app/screen.ts`, `app/status.tsx`): let a screen's fact carry an action, so Notes' relay state can open `openSyncSetup()`.

## Questions for Sean

1. **Q6 / DC3:** color as a square, a tile edge and a map edge only, with no tinted pane?
2. The swatch square sits after the title, not before it, so titles line up. Fine?
3. UNDO on a deleted smart folder re-creates it with the same rules (the core has no undelete). Fine?
4. Should the map's legend chips (Events, People) stay as on/off filters, or go?

## Not verified

- `pnpm ds:ratchet` itself (counted by reading; look-alikes by the estimator only).
- LOCKED and SHARED tags, a reminder time in a row, and the cover image on a card: no demo note shows them. Read and type-checked only.
- Touch drag, pan and pinch on the map. A real relay's SYNCED and CONNECTING states.
- Tauri, WebKit, a real phone and screen readers.
- No server of mine is left running. The harness stops its own.
