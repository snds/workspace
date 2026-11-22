# Warpcore C1: the Docs list, and the reader out of the panel

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane C, slice C1 (briefs U-16 and U-17; frames Mobile 04 `37:367`, Mobile 05 `37:631`, Desktop 09 `38:3257`)._

Worktree `/home/user/wt/warpcore-docs`, branch `wt/warpcore-docs`, commit **`bff230c`** on top of `006c543`. Port 5491 (artifact host 5492). **Not pushed.**

## Built, screen by screen

| Screen | What it is now |
|---|---|
| **Docs list** (M04; phone and medium) | `AppFramePageHead`: overline `Docs // 06` (both kinds; a `+` when either read is capped), title Docs, **Check again** in the head's actions on a phone (ghost, keeps its label while working). Two reads, `GET /api/docs?kind=canvas` and `?kind=note`; sections **Canvases** and **Notes** (`SectionHeader` with `cappedCount(n, 100)`, inset on a phone), newest edit first, rows are F4's `DocRow` unchanged. A section at 100 ends "Showing the newest 100. Search finds older ones." The kind filter is gone (the sections cover it; Search covers finding). `useSectionRefresh` (pull to refresh on the list column + Check again) and `useReselect("docs")` registered. |
| **Nothing open** (desktop, undrawn) | From 1024 px: list in `AppFrameList size="default"` (432), the reader column (`AppFrameDetail size="fill"`) beside it. Nothing is picked for the person (decisions §9): `EmptyState` overline Docs, "Nothing open.", "Pick a doc to see it here." The open doc's row is `selected`. |
| **Empty** (undrawn) | `EmptyState` `Docs // 00`, "No docs yet.", "Canvases are shared with models. Notes are yours.", secondary **New doc** (F4's layer until C3). The list takes the whole width (`fill`), no reader beside it. |
| **Loading / failed** | Loading: the head with `Docs // Loading` and five `Skeleton variant="row"`. Nothing ever read and the read failed: `EmptyState tone="critical"` + **Try again**. One kind failed, or a refresh failed with a last good list: compact critical `Banner` ("Canvases couldn't be loaded." / "Notes…" / "Docs…") with **Try again** above the list. |
| **Reader** (`DocReader`, page and beside) | Head: overline `Canvas // <chat title> // edited 13:40` (clock today, `Nov 9` before), the title (`AppFramePageHead` md on desktop/medium, sm on a phone; `PageHead` sm beside). Nothing under the title. Actions are `FloatButton` m: a **Comments** button on a canvas (open count as its `mark`, `aria-expanded`; opens and closes today's dock until C3) and an overflow menu (`AdaptiveMenu`, a sheet on a phone): **Rename**, **Add to message** (notes), **Open chat**, **Delete**. Body: today's BlockNote editor, typable at once on desktop and medium, its text column at 648 (`--c-docs-reading`), head fixed and the text scrolling under it. Medium: the list alone; a row pushes the reader; the top bar's Back ("Back to Docs") is the way back. |
| **Reader on a phone** | `DetailChrome`: back "Back to Docs", **Edit** and the overflow menu (FloatButton l), no bottom row. Opens read-only (`editable=false`), so scrolling never raises the keyboard; **Edit** makes it editable and turns into a `checkmark` named **Done**. The page column scrolls under the chrome, so the head collapses into the top row as the frame does. The toolbar keeps today's sideways scroll. |
| **Reader states** | Opening (doc lookup or `connecting`): three skeleton rows (`canvas/opening.tsx`). `away`: one `type-meta` line `Reconnecting // edits sync when it's back` under the head; typing still works. `refused`, or not found after the chat's docs and both lists were asked: `EmptyState` "This doc isn't here any more." + **All docs**. A failed lookup: critical `EmptyState` "This doc couldn't be loaded." + **Try again**. |

Interim behaviour until C3 (as the scope says): **Rename** turns the title into today's field ("Title of this canvas"), saved on blur or Enter, Escape keeps the old name; **Add to message** does what F4's reader did (the box if its chat is open, else that chat's saved draft with an **Open chat** link); **Delete** is now `ConfirmDialog` ("Delete this canvas?", "<title> will be gone for good, on every device.", focus on Cancel, destructive **Delete**), then `/docs` in place. Rename and Delete also re-read the list beside it (`DocsListsReload` context).

## Files

- `src/docs/docs-section.tsx` (list + detail), `src/docs/docs-list.tsx` (rewritten: `useDocsLists`, `docsShape`, `docsOverline`, `DocsList`, `DocsListsReload`), `src/docs/doc-reader.tsx` (rewritten; props unchanged), new `src/docs/docs-list.test.tsx` (7 tests).
- `src/canvas/canvas-editor.tsx`: **mounting only**. New optional `mount` prop (`editable`, `scroll`, `onState`, `onComments`), the opening skeleton, the away line, the refused `EmptyState`. The Hocuspocus provider set-up, the Yjs document, the thread store and collaboration are byte-for-byte unchanged.
- `src/canvas/comments-dock.tsx`: one optional `onReport` prop (open count, expanded, toggle) for the head button. Outside the slice's listed paths but inside lane C's `canvas/`; C3 rebuilds this file anyway.
- `src/canvas/opening.tsx`: the shared skeleton, so `doc-reader` doesn't pull the editor chunk.
- `src/canvas/canvases.tsx`: unchanged. `Canvases` and `OpenCanvas` keep working for the panel until B4 (conversation-panel.e2e.ts untouched).
- `src/app-extension.css`: one knob, `--c-docs-reading: 40.5rem` (Desktop 09's 648).
- Tests: `e2e/docs.e2e.ts`, `e2e/canvas.e2e.ts`; scenes `e2e/shots/scenes/docs.ts`.
- **Foundation-owned file, two lines:** `e2e/routes.e2e.ts:153`, the `/docs/<id>?chat=` row now checks `heading "The plan"` instead of the title textbox (the title is no longer an open field); and its stand-in at line 90 answers `?kind=note` with nothing, since Docs now asks once per kind (it returned the one canvas for both and the list showed it twice). The integrator keeps both at merge.
- `perf-budgets.json`: initial JS 367.5 → 369.5 KB, with a `Perf-budget-raised:` line in the commit. Measured 364.6 before and 368.9 after: Docs' list and reader share more Unicron parts with the first load, and the build split five modules out of the entry into their own preloaded chunks (`app`, `banner`, `empty`, `notices`, `status`). No new component is in the first load (same `data-slot`s). Other numbers: CSS 37.3/38.5, largest lazy 438.1/451.5, all JS 2260.7/2319.5.

## Tests

- `docs.e2e.ts`: new: arriving at Docs opens no doc ("Nothing open.", no editor, no selected row, `Docs // 02`); two reads and two sections, no kind filter or search field (replaces "filters by kind", which named the removed control); the capped section line and `100+` / `101+`; a list that can't be read, then Try again; on a phone, the reader opens read-only, Edit → editable and Done, Done → read-only, and Back from a link is the list; Check again reads again. Changed: a doc opens beside the list with its row selected and its overline; picking another row replaces it; deep link with `?chat=` and without (the note's overline names its chat from the lists); the phone/medium "pushed, then Back" test checks the list is hidden while pushed. One mock fixed: the "New doc once" test's second route now honours `?kind=`.
- `canvas.e2e.ts`: all flows still at `/docs/<id>?chat=` (two devices on one canvas, reload keeps the text, slash menu and toolbar, diagram, comments on two devices, comments after reload). Rename and Delete go through the menu; Delete checks focus on Cancel; Add to message through the note's menu, and a note has no comments button; gone says "This doc isn't here any more."; phone tests press Edit before typing. New: the head's comments button ("Comments, 01 open", `aria-expanded` toggles); axe on a phone reader reading, editing and with its menu sheet open, both grounds.
- Unit: `src/docs/docs-list.test.tsx` (shape, overline, `editedAt`).

## Pictures

- Agents' 1x: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/c1/` (list at phone and medium, nothing open, empty, New doc, chat picker, reader phone/medium, list + reader desktop, reader edit, reconnecting, gone).
- Sean's 2x, in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore/`: `drawn/docs--list__phone__{graphite,stone}.png`, `undrawn/docs--nothing-open__desktop__{graphite,stone}.png`, `undrawn/docs--empty__{phone,desktop}__{graphite,stone}.png`.
- **Not sent, for C2:** `docs--reader` (phone, beside mobile-05), `docs--list-reader` (desktop, beside desktop-09, one doc picked), `docs--reader-edit`, `docs--reconnecting`, `docs--gone`. They show today's editor skin (the grey box BlockNote draws, its 54 px gutter). Run them with an anchored grep, e.g. `-g 'docs--(reader|list-reader|reconnecting|gone)'`; a plain `-g docs--list` also matches `docs--list-reader`.
- The docs scenes now use a world where nothing waits and nothing runs (`QUIET`), so Sean's pictures show the screen as drawn, without the shell's needs-you block or strip. `library` keeps its name and is taken at phone and medium only; its desktop counterpart is `docs-nothing-open` (and `docs-list-reader` for the drawn frame).
- Beside the frames: the phone list matches Mobile 04 (head, section headers with counts, rows title + meta, Docs tab active); differences by the brief: Canvases/Notes for the drawn groups, `06` from the data, no task id at the right, Check again in the head. Desktop: list at 432 + 48 margin (drawn 474 split), reader column with the overline and title as drawn, actions under the title (they wrap there at 648), no Owner/Reviewer/Status.

## rules.md §12 self-check

- Content first: the list's rows and the doc's text are the first read; the head is the only heavy element; one primary on screen (the top bar's New doc on desktop, the create button on a phone; the empty state's New doc is secondary).
- Spacing from the scale (4/16/24 steps; frame parts carry the rest); type through roles only; no glass, gradient, or literals (one knob). No yellow shape in Docs' own content. Live colour: none.
- Not measured with the density meter.

## Left out, and why

- Rename, Add to message and Delete layers (U-17 "Layers"), the comments column (U-18), and New doc's redesign: C3. The head's comments button drives today's dock.
- The editor skin, cursor labels, slash menu and toolbar look: C2.
- A new doc made from New doc opens on a phone for reading, not ready to type (U-16 says "ready to type in"). NewDocLayer is C3's; it can pass a hint once it owns the flow.
- The phone list's "Check again" sits in the head's actions; a second doc kind failing shows one compact banner, not one per section.

## Unicron gaps

1. **A count `mark`'s words don't match what it draws.** `FloatButton mark={1}` names itself "Comments, 1" while the corner shows `01`, and axe flags `label-content-name-mismatch`. With `{ count, label }`, the label replaces the count's words entirely. Worked around: `label: "01 open"` (the app formats the count as drawn). Screen: the reader's comments button. Likely the same on `NavItem`, `TabBarItem`, `RailItem` counts.
2. **`Skeleton` default (one bar) can't be sized without `className`**, which the ratchet counts. The reader's "skeleton lines" use `variant="row"` instead. A `lines` or `size` prop is the missing piece. Screen: reader opening.
3. **`PageHead` actions wrap under a long title** with a full 16 px gap even at a 648 reading width, so the reader's two float buttons stand on their own line on desktop. A head whose actions stay top-right beside a wrapping title (Desktop 09 draws none, so this is a proposal). Screen: reader.
4. Still open from F4: the selected `ListRow` contrast rule in `app-extension.css` (now on Docs' selected row too).

## Questions for Sean

1. Docs address: keep `/docs/<id>?chat=` or allow a one-doc read (`GET /api/docs/<id>`)? (Unchanged from F4; still open.)
2. The empty Docs page has no page head, only the empty state's overline and title, and no reader beside it. Fine, or keep the "Docs" title and the "Nothing open" column?
3. Phone: Edit then Done to type (question 19 in the brief). A new doc from New doc also opens read-only on a phone today. Should a new doc open in Edit?
4. The phone reader shows no head comments button (the dock's own bar is under the text). Fine until C3?

## Verification

| Check | Result |
|---|---|
| `vitest run src/docs src/canvas` | 3 files, 22 tests, pass |
| `playwright test e2e/docs.e2e.ts e2e/canvas.e2e.ts e2e/search.e2e.ts` | pass (docs 32 + canvas 20 after the last edits, search 19) |
| `pnpm check > $SP/wc/c1-check.log 2>&1; echo exit=$?` | **exit=1, every time, and only in `apps/api`'s vitest**: 2 to 6 of its files time out in `beforeAll` (PGlite `migrate`, "Hook timed out in 10000ms") while the machine's load was 21 to 35 on 4 cores (other lanes' browsers). This slice changes nothing under `apps/api` or `packages/` (`git diff 006c543 -- apps/api packages` is empty). F4 met the same. |
| The same tests, one worker: `cd apps/api && vitest run --maxWorkers=1` | **exit 0**, 24 files, 636 passed, 1 skipped (`$SP/wc/c1-api-serial.log`) |
| Every other step of `pnpm check`, in its order, on the committed tree (typecheck, lint:tokens, every other package's tests and the manifest test, build, perf:bundle, ds:ratchet, a11y) | typecheck, tokens, tests, build, perf, ratchet pass; browser tests 521 of 526, the 5 then fixed and rerun: 4 in `routes.e2e.ts` (the stand-in above) and `perf.e2e.ts`'s phone `readyMs` 4992/4650 under load 30; `routes.e2e.ts` + `perf.e2e.ts` rerun: **70 of 70** (`$SP/wc/c1-check-noapi.log`) |
| DSA ratchet | runs here: no growth (2 className overrides, 0 look-alikes) |
| Look-alike script | 0 lines |
| `pnpm shots --out $SP/shots/after/warpcore/c1 -g 'library\|docs-\|canvas\|doc-new\|chat-picker'` | 34 of 34 |
| `pnpm shots --sean -g 'docs--list$\|docs--nothing-open\|docs--empty'` | 8 of 8. The runner wrote them to `apps/web/shots-sean/` here (no `SHOTS_SEAN_OUT` set; the default in F1's hand-off did not apply); copied to Sean's folder and the in-repo folder removed. |
| Servers | Only Playwright's own on 5491/5492, stopped with each run. Nothing of anyone else's touched. |

**For the orchestrator:** rerun `pnpm check` in this worktree when the machine is quieter; the API's migration hooks need it.

## Not verified

- Real devices, a real keyboard on iOS (the toolbar above the keyboard), a screen reader.
- `DocReader layout="beside"` (nothing mounts it until B5; built, not run).
- The density meter (§12.2).
- A green `pnpm check` as one command (see Verification).
- CI. Windows (never run there).
