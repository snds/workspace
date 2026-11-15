# Warpcore C3: New doc, the doc layers, and comments

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane C, slice C3. Builds U-16's New doc and U-17's layers (C1 owns both briefs) and all of U-18 (Comments). No drawn frames._

Worktree `/home/user/wt/warpcore-docs`, branch `wt/warpcore-docs`, commit **`2aef461`** on top of `a7fa728` (C2). Port 5491 (artifact host 5492). **Not pushed.** (This file replaces the 2026-11-14 "BLOCKED" note of the same name.)

## Built, screen by screen

| Screen | What it is now |
|---|---|
| **New doc** (`docs--new-doc`) | `AdaptiveDialog` `form`, a sheet on a phone, "New doc". Fields now in the brief's order: **Title** (optional, placeholder "Untitled canvas" / "Untitled note", 200 characters; first field, so it takes focus), **Kind** (single-choice chips Canvas / Note with the helper line that follows the choice), **Chat** (F4's picker; "New chat" makes a chat named after the doc, and the field switches to it). Footer Cancel + primary Create canvas / Create note. Cancel empties the draft; any other close keeps it for the session. **New:** the doc it makes opens ready to type in: editable on a phone too (Edit already pressed, so Done shows), and the editor takes focus once it is live (`markFresh` / `takeFresh` in `doc-layers.tsx`, `DocHandle.focus`). |
| **Rename** (`docs--rename`) | `RenameDocLayer`: `AdaptiveDialog` `question`, "Rename canvas" / "Rename note". `TextField` "Name", filled in and selected, 200 characters. Cancel (secondary) and Save (primary). Save is off while the name is empty, stays in the tab order, and says "A name is needed." (`disabledReason`). A refused save shows the server's words on the field. Closing any other way with a changed name asks `ConfirmDialog` "Discard changes?" with **Discard** and **Keep editing** (focus on Keep editing). Replaces C1's interim title field. |
| **Delete** (`docs--delete`) | `DeleteDocLayer`: `ConfirmDialog` "Delete this canvas?" / "Delete this note?", "<title> will be gone for good, on every device.", focus on Cancel, destructive Delete. A refused delete keeps the question open with the server's words (`error`). Then the list, re-read. |
| **Add to message** (note) | From Docs: `useConversation().open(sessionId)` then `setDraft` (the chat opens with the note's text in its box, after anything already typed there), then the toast "Added to your message, not sent". Beside its own chat: `setDraft` and the same toast. An empty note: the critical line "This note is empty." under the head. Replaces C1's interim status line and "Open chat" link. |
| **Comments column** (`docs--comments-column`, desktop) | When the reader's box (the detail column) is 880 px or wider: the text narrows to 600, then 16 + a 1 px rule + 16, then a 240 column (`--c-comments-column`, `box-content`), so the reading column grows from 648 to 872 (`--c-docs-reading-comments`). Headed `SectionHeader` "Comments" with the open count. The head's comments button (FloatButton m, `mark` "02 open", `aria-expanded`) shows or hides it, and the choice is kept on the device (`localStorage` `warpcore.comments-column`, shown by default). **Add comment**, or tapping commented text, brings a hidden column out. At 1440 the box is 894. |
| **Comments dock** (`docs--comments-dock`, phone; also medium and the beside pane) | Under the editor, at most half its height (on a phone half the screen, `--c-comments-dock-phone`, since the page scrolls there). A 48 px bar: ghost `Button lg block` "Comments" + count `02` + chevron, `aria-expanded`. On a phone a 36 × 4 grabber sits on it; dragging down 48 px shuts the dock (the bar's press is the non-gesture path). The head's comments button toggles the dock too (not on a phone, which has the bar). |
| **Views** (both layouts) | Writing: the selection as a two-line quote, `TextField` multiline "Write a comment", ghost Cancel, secondary Comment; tapping the canvas keeps the draft. List: open threads in document order as `ListRow size="compact"` (first comment one line, the quote one line or "The text this was on is gone."), then `SectionHeader` "Resolved" with its count and rows. Empty: "Select some text, then Add comment." |
| **One thread** (`docs--comment-thread`) | Ghost **All comments** with `arrow--left`, the quote, each comment as the app-level `Comment` part (#58): `YOU // NOV 12 // 14:26` meta, the text in body, ghost `trash-can` "Delete comment by <author>". Secondary Resolve / Reopen. Reply box (multiline `TextField` "Reply", secondary Reply), absent on a resolved thread. Choosing a thread scrolls its text to the middle and marks it (underline, C2's rule). Cmd/Ctrl+Enter sends; Enter makes a line. Sending nothing says "Write something first." on the field instead of a disabled button. |
| **Delete a comment** (`docs--comment-delete`) | `ConfirmDialog` "Delete this comment?", "It will be gone for good, on every device." or, for the last one, "It's the last one in its thread, so the thread goes too, on every device." Focus on Cancel. Replaces the hand-made `Dialog`. |

Region named "Comments" in both layouts. Names kept: Comment, Resolve, Reopen, Rename, Delete.

## Files

- New `src/docs/doc-layers.tsx` (`RenameDocLayer`, `DeleteDocLayer`, `markFresh`, `takeFresh`).
- `src/docs/doc-reader.tsx`: the layers, add to message through `open` + `setDraft` + `useToast`, the fresh-doc start, the reader-box width (`ResizeObserver` on the detail column) and the column choice. Props unchanged.
- `src/docs/new-doc.tsx`: field order; marks the doc fresh. Props unchanged.
- `src/canvas/comments-dock.tsx` rebuilt: `CanvasComments` with `layout` `column` or `dock` (`CommentsDock` is gone; only `canvas-editor.tsx` imported it). `src/canvas/comment-thread.tsx`: `Comment` (#58), `CommentBox` on `TextField`, `CommentQuote`, `CommentThread` with `onBack`, `commentMeta`. `comment-threads.ts` unchanged; `YjsThreadStore` and the sync layer untouched.
- **Outside the slice's listed paths, inside lane C:** `src/canvas/canvas-editor.tsx`: mounting only (`EditorMount.comments`, the text and the column side by side, `DocHandle.focus`). `src/app-extension.css`: three knobs (`--c-docs-reading-comments`, `--c-comments-column`, `--c-comments-dock-phone`).
- Tests: `e2e/canvas.e2e.ts`, `e2e/docs.e2e.ts`, `src/canvas/comment-thread.test.tsx`. Scenes: `e2e/shots/scenes/docs.ts` (`doc-new`'s screen is now `new-doc`; six new scenes). `world/docs.ts` unchanged (comments live in the sync doc).

## Tests

- `canvas.e2e.ts`: Rename as a layer (focused, selected, 200, Save off with "A name is needed.", Escape on a changed name asks Discard changes? with Keep editing / Discard, Cancel drops it), a note's layer is "Rename note"; delete asks with focus on Cancel (kept); add to message opens the note's chat with the text and the toast; comments in the **column at 1440 × 900** on two devices (beside the text, 256 incl. its gutter, list with quote, meta line, reply with Ctrl+Enter, All comments, resolve, Resolved, reopen, delete with focus on Cancel and the last-comment wording); the head button hides the column, the choice survives a reload, Add comment brings it back; **medium 820 × 1180**: the dock, 48 px bar, reply, resolve, close; **phone**: the dock fits, half the screen at most, and the grabber drags it shut; comments after a reload; axe (kept).
- `docs.e2e.ts`: New doc both kinds (kept); Rename and Delete from the reader's menu with focus on Cancel; a refused delete in the server's words; on a phone New doc's doc opens editable with Done.
- `comment-thread.test.tsx`: empty send says so; All comments; the meta line; Cmd+Enter and Cancel in `CommentBox`.

## Pictures

- Agents' 1x: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/c3/` (doc-new, docs--rename, docs--delete, docs--comment-thread, docs--comment-delete at phone, desktop, medium; docs--comments-column desktop; docs--comments-dock phone and medium; light and dark).
- Sean's 2x in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore/undrawn/`: `docs--{new-doc,rename,delete,comment-thread,comment-delete}__{phone,desktop}__{graphite,stone}.png`, `docs--comments-column__desktop__*`, `docs--comments-dock__phone__*`. 24 pictures, each looked at.

## rules.md §12 self-check

- One primary per layer: New doc (Create …), Rename (Save); ConfirmDialogs' yes is destructive, not primary. In the reader, nothing in the comments is primary (Comment and Reply are secondary) because the top bar's New doc is the screen's primary on desktop; a phone reader has none.
- No colour alone: counts are words too ("01 open"), Resolved is a heading, delete names its author. No live colour, no yellow. Spacing 4/8/12/16 steps and knobs; type through roles only; no className on Unicron parts; no literals (token lint clean).
- Not measured with the density meter.

## Left out, and why

- **From a chat's Artifacts tab, New canvas / New note** (skip the form): the tab is lane B's (B4).
- The beside-pane reader (`layout="beside"`) gets the dock and the toast, but nothing mounts it until B5; built, not run.
- The quote in the shots scenes is the whole paragraph (the scene selects a paragraph).

## Unicron gaps

1. **No exported sheet grabber.** The dock's phone grabber copies the sheet's look (`h-1 w-9 bg-(--c-sheet-handle)`) on a plain element. Ask: export `SheetGrabber` (with its drag handlers) for a docked panel. Screen: comments dock.
2. **Ghost `Button` with `aria-expanded="true"` takes a filled look**, so the open dock's bar reads as a raised strip. A disclosure bar part (or a `SectionHeader collapsible` that can be a 48 px bar with a trailing count) would fit the dock. Screen: comments dock.
3. **`Comment` (#58) is still app-level** (tracker w3-04); `comment-thread.tsx` is written to move as it is.
4. **`ListRow` title can't be held to one line**; the rows pass a `truncate` span as title and detail. A `titleLines={1}` would end that. Screen: the comments list.
5. Carried: count `mark` words (C1), `Skeleton` sizing (C1), `PageHead` action wrapping (C1), toolbar trigger props and missing glyphs (C2; Add comment still uses `chat`).

## Questions for Sean

1. Comments beside the text on a wide Docs screen (question 22): built, shown by default, hidden by the head button and remembered. Keep the default as shown?
2. Comment and Reply are secondary buttons (the top bar's New doc is the screen's primary). Fine, or should the writing view's Comment be the one primary while it is open?
3. Sending an empty comment says "Write something first." rather than a disabled button with a standing reason line. Fine?
4. A new doc from New doc now opens in Edit on a phone (C1's question 3). Fine?
5. Carried: the docs address (`?chat=` or a one-doc read); H3-H6 as overlines (C2).

## Verification

| Check | Result |
|---|---|
| `vitest run src/docs src/canvas` | 4 files, 29 tests, pass (before the last test additions; the web suite later 436/436) |
| `playwright test e2e/docs.e2e.ts e2e/canvas.e2e.ts` | docs 36/36; canvas 22/22 (after two test fixes, rerun) |
| `pnpm check > $SP/wc/c3-check.log 2>&1; echo exit=$?` | **exit=1, twice, only in `apps/api`'s vitest**: 1 then 3 files time out in their PGlite `beforeAll` (10 s) under load 12 to 20 on 4 cores, as C1 and C2 met. This slice changes nothing in `apps/api` or `packages/`. Logs `c3-check.log`, `c3-check2.log`. |
| Every step of `pnpm check`, in its order, on this tree (`$SP/wc/c3-steps.txt`) | typecheck and `lint:tokens` pass (inside the full runs); `apps/api` vitest `--maxWorkers=1` **636 passed, 1 skipped**; every other package's tests pass (web **436/436**); manifest test pass; build pass; `perf:bundle` pass, no budget raised (initial JS 368/369.5, CSS 38.3/38.5, largest lazy 438.1/451.5, total 2264.8/2319.5); `ds:ratchet` OK (classNameOverrides 1 of baseline 2, lookAlikes 0, spreadProps 0, rawElements 0); `a11y` **532/532** |
| Look-alike script | 0 lines |
| `pnpm shots --out $SP/shots/after/warpcore/c3 -g 'doc-new\|docs--'` | 36 of 36 |
| `pnpm shots --sean -g 'docs--new-doc\|docs--rename\|docs--delete\|docs--comment'` (with `SHOTS_SEAN_OUT`) | 24 of 24 |
| Servers | Only Playwright's own on 5491/5492, stopped with each run. Nothing of anyone else's touched. |

**For the orchestrator:** rerun `pnpm check` as one command in this worktree when the machine is quieter; the API's migration hooks need it.

## Not verified

- Real devices: the grabber drag with a finger (tested with a mouse on a touch viewport), iOS's keyboard over the dock, a screen reader on the column.
- The beside pane (`layout="beside"`): nothing mounts it until B5.
- The density meter. CI. Windows.
