# Warpcore C2: the editor skin, slash menu, toolbar and diagrams

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane C, slice C2. Builds U-17's "In the editor" part (C1 owns U-17), the reader body of Desktop 09 `38:3257` (C1 owns the frame), and Warpcore's diagram theme that Chat workspace 06 `45:4070` shows (B5 owns that frame)._

Worktree `/home/user/wt/warpcore-docs`, branch `wt/warpcore-docs`, commit **`a7fa728`** on top of `bff230c` (C1). Port 5491 (artifact host 5492). **Not pushed.**

## Built, screen by screen

| Screen | What it is now |
|---|---|
| **Reader body** (Mobile 05, Desktop 09) | BlockNote's text sits on the page's own ground, flush with the head: no grey box, no rounded corners, no 54 px gutter (the phone gets the frame's 16 px inset through `AppFrameInset`). Text in the `response` role (17/28, as the frames draw it). Headings by level: H1 `lead`, H2 `subtitle`, H3 to H6 the `overline` in label ink, which is how Desktop 09 draws "WHY" and "WHAT CHANGES" (the shots scene now types `### Why`). 24 above a heading, 8 between blocks (knobs). Quotes with a 2 px rule, code blocks raised with a 1 px rule in `code-display`, inline code in `code-inline`, links in body ink underlined, selection `primary-soft`, placeholder `text-faint`. BlockNote's own colour variables (menus, tooltips, hover, border, side handle) point at roles. |
| **Slash menu** (undrawn) | Typing `/` opens the block kinds on Unicron's `Command` list (`CommandGroup` overlines, `CommandItem` rows with a Carbon glyph, the title, the one-line description in `meta`, the shortcut as `Kbd`), in a 320 px frame with a 1 px rule. The last group holds **Diagram**, "A flowchart or sequence, written as text" (found by "diagram", "mermaid", "flowchart", "sequence", "chart"). The text keeps focus: BlockNote's arrows, Enter and Escape move and pick; the picked row is `aria-selected`. "No block by that name." when nothing matches. A diagram picked on an empty line replaces that line, as BlockNote's own kinds do. |
| **Formatting toolbar** (undrawn) | Shows on a selection, on Unicron's `Toolbar` (`size="default"`, 40 px items, one tab stop, arrows between items) named "Formatting", in a raised frame with a 1 px rule; scrolls sideways on a phone. In BlockNote's order: block kind (Unicron `Select`), file actions when a file block is picked, **Bold**, **Italic** (`ToolbarToggle`, `aria-pressed`), **More formatting** (a menu: Underline, Strike as checkbox items; Nest block, Unnest block), the three alignments, **Colors**, **Create link**, **Add comment** (canvas only; opens C1's dock composer until C3). Every glyph is Carbon. No toolbar over a picked diagram block (it has its own buttons). |
| **Other people's cursors** | The caret in `text-body` and the name in an outlined label (1 px body-ink rule on the ground, `meta` role), whatever colour the other device sends. Never the identity colour. |
| **Diagram block** (undrawn; CW06's drawing) | A 1 px rule box, 16 in. The drawing is one `role="img"` named "Diagram". **Edit diagram** (ghost) opens a `TextField` "Diagram text" (focused) and turns into **Done**. Redraws 300 ms after typing stops. Text that can't be drawn: one `meta` line in `critical-text`, "This diagram can't be drawn yet. Check its text.", and the last good drawing stays. **Escape** leaves the field and puts focus back on Edit diagram. Redraws when the ground changes (graphite and stone). |
| **Diagram theme** (CW06) | From roles only, read off the page and converted to hex for Mermaid: boxes `surface-raised` with a `line-rule` edge and square corners, lifelines `line-rule`, a sequence's arrows `primary-fill` as CW06 draws them, other lines `text-label`, text `text-body`. Arrow and note labels are mono at the `meta` size, box names sans at the `ui` size (Mermaid measures in mono, the wider, so sans names always fit). No mirrored actors at the foot; labels start at the arrow's start, as drawn. |

The panel's editor (the chat's interim panel until B4) keeps a 54 px gutter of its own (`--c-editor-panel-gutter`), since it has no frame inset.

## Files

- New `src/canvas/editor-skin.tsx`: `EditorFormatting` (the toolbar: BlockNote's own action components, drawn through a swapped `ComponentsContext` with `FormatFrame` and `FormatAction`), `MoreFormats`, `EditorBlockKinds` (the slash menu). New `src/canvas/editor-skin.test.tsx` (4 tests). The brief named only `canvas-editor.tsx` for this; the parts are in their own file inside lane C's `canvas/` so the editor chunk's file stays readable.
- `src/canvas/canvas-editor.tsx`: skin and toolbar only: the two controllers, the inset wrapper, the diagram item's place. The sync layer, Yjs document, provider and `YjsThreadStore` are unchanged.
- `src/canvas/mermaid-block.tsx`: the theme, the block's look, the field, Escape, the critical line.
- `src/app-extension.css`: the "Editor skin" section and six `--c-editor-*` knobs. BlockNote's old stand-in rules are replaced.
- `e2e/canvas.e2e.ts`, `e2e/shots/scenes/docs.ts` (four new scenes: `docs-slash-menu`, `docs-toolbar`, `docs-diagram`, `docs-diagram-error`).

## Tests

- `canvas.e2e.ts`: "the slash menu and the formatting toolbar work" split in two and extended: the slash menu lists the kinds on Unicron's command list, the arrows move the pick while the text keeps focus, "diag" leaves one option, Diagram with its line, Escape closes; the toolbar is absent without a selection, shows on one as `toolbar` "Formatting" (`data-slot="toolbar"`), Bold toggles `aria-pressed` and makes `<strong>`, Underline through More formatting makes `<u>`, Add comment present. The diagram test adds: the drawing is `img` "Diagram"; Escape leaves the field and focuses Edit diagram; the text stays; Done closes. The two-device test adds: the other device's caret is the body ink, not the primary fill, and its label is outlined. Phone tests keep `.bn-formatting-toolbar` (the frame keeps BlockNote's class) and the select-trigger check.
- Unit: `editor-skin.test.tsx` (groups and Diagram's line, the picked row follows `selectedIndex`, a click hands the item back, the empty line).

## Pictures

- Agents' 1x: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/c2/` (every docs scene: list and reader at phone and medium, desktop list + reader, nothing open, empty, New doc, chat picker, reader edit, reconnecting, gone, slash menu, toolbar, diagram, diagram error; graphite and stone).
- Sean's 2x, in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore/`: `drawn/docs--reader__phone__*`, `drawn/docs--list-reader__desktop__*`, `undrawn/docs--{reader-edit (phone), reconnecting, gone, slash-menu, toolbar, diagram, diagram-error}__{phone,desktop}__{graphite,stone}.png`. 30 pictures.
- Beside the frames: the phone reader matches Mobile 05's type and rhythm (overline sections, 17/28 text, the head) without the drawn Owner / Reviewer / Status (no data, C1). Desktop 09: the text column starts under the title at 648 as drawn; sections are overlines as drawn. The diagram matches CW06's lifelines, primary arrows and mono numbered labels; differences: Mermaid's arrowheads (CW06 draws small squares), and a long label can run a character past the next lifeline (Mermaid places labels from its own measure).

## rules.md §12 self-check

- No colour carries meaning alone: the diagram error is a sentence; toggles carry `aria-pressed` and an inverted fill; the picked slash row is `aria-selected` with the hover wash; cursors are named.
- One primary per screen: nothing in the editor is a primary; the arrows' identity colour is the drawn diagram's, not a control.
- Type through roles only; spacing on the scale or in knobs; square 2 px corners; no glass, no shadows (BlockNote's shadow variable is transparent), no gradients. No yellow; no live colour.
- Not measured with the density meter.

## Left out, and why

- Comments' own look (the dock, column, composer, thread parts): C3. Add comment opens today's dock composer.
- The phone diagram as indexed steps (CW M3): needs a structured diagram; no data (app-warpcore.md).
- Square arrow ends as CW06 draws them: Mermaid's markers aren't themable without rewriting its output.
- BlockNote's side menu (the + and drag handle) keeps BlockNote's look, now in role colours; with no gutter in the reader it shows to the left of the text column, in the column's margin.

## Unicron gaps

1. **Toolbar items can't be menu or popover triggers without a props spread.** A `ToolbarButton` used as a Base UI trigger needs the trigger's props forwarded, which the DSA ratchet counts as `spreadProps`. So **Colors**, **Create link** and a file block's caption, rename and replace stay BlockNote's own ghost buttons (with Carbon glyphs): same look, but each is its own tab stop, not an arrow-key stop in the toolbar. Ask: `ToolbarButton` documented as a `render` target that accepts merged trigger props, or a `ToolbarMenuTrigger`. Screen: the formatting toolbar.
2. **Carbon glyphs missing from the curated set**: `text--underline`, `text--strikethrough`, `text--indent--more` / `--less` (Nest, Unnest), `add-comment`. Underline, Strike, Nest and Unnest sit in a "More formatting" menu meanwhile; Add comment uses `chat`. Screen: the formatting toolbar.
3. **`Select` has no size to match a `Toolbar`.** The block-kind select is 48 tall beside 40 px toolbar items. Screen: the formatting toolbar.
4. **No menu surface for a list driven from outside.** The slash menu needs a list whose highlight the editor owns while focus stays in the text. `Command` works (controlled `value`, no input), but it has no frame (rule, width) of its own, so a plain wrapper draws the rule and width. A `Command` `variant="menu"` would end that. Screen: the slash menu.
5. Carried from C1: count `mark` words, `Skeleton` sizing, `PageHead` actions wrapping.

## Questions for Sean

1. H3 to H6 as the overline (Desktop 09's sections), H2 subtitle, H1 lead. Or should the commonest Markdown section heading (`##`) be the overline?
2. The diagram's arrows in the identity colour, as CW06 draws them, while the cursors move away from it (U-17). Keep, or arrows in label ink?
3. Underline, Strike, Nest, Unnest in a "More formatting" menu until Unicron has the glyphs (gap 2). Fine?
4. Carried: the docs address (`?chat=` or a one-doc read).

## Verification

| Check | Result |
|---|---|
| `vitest run src/canvas` | 2 files, 15 tests, pass |
| `pnpm --filter @warpcore/web build && playwright test e2e/canvas.e2e.ts e2e/docs.e2e.ts` | 53 of 53 |
| `pnpm lint:tokens` | clean |
| `pnpm ds:ratchet` | OK: classNameOverrides 1 (baseline 2), spreadProps 0, lookAlikes 0, rawElements 0 |
| Look-alike script | 0 lines |
| `pnpm check > $SP/wc/c2-check.log 2>&1` | **exit=1, twice, only in the unit-test step and only from load** (load 15 to 36 on 4 cores): `apps/api` 6 files time out in their PGlite `beforeAll` (as C1 and F4 met), and `apps/web` `chat/conversation.test.tsx` 1 to 2 timing tests (lane B's file; this slice doesn't touch chat). Each step then run alone on this tree: `apps/web` vitest **433/433**, `apps/api` vitest `--maxWorkers=1` **636 passed, 1 skipped**, the manifest test, typecheck, `lint:tokens`, build, `perf:bundle` (initial JS 368.9/369.5, CSS 38.2/38.5, largest lazy 438.1/451.5, total 2263.5/2319.5: no budget raised), `ds:ratchet` OK, `a11y` **526/527**: the one failure was `notices.e2e.ts` "an expired sign-in is one critical banner…" (1 in 6 under `--repeat-each`), a real double banner, fixed (below) and then notices + canvas + docs + search + routes **159/159**. |
| `pnpm shots --out $SP/shots/after/warpcore/c2 -g 'library\|docs-\|canvas'` | 42 of 42; the slash, toolbar and diagram scenes re-taken after the last fix (16 of 16) |
| `pnpm shots --sean -g 'docs--reader\|docs--list-reader\|docs--reconnecting\|docs--gone\|docs--slash\|docs--toolbar\|docs--diagram'` (with `SHOTS_SEAN_OUT`) | 30 of 30; slash, toolbar, diagram re-taken after the last fix (16 of 16). Each looked at; reader beside Mobile 05, list + reader beside Desktop 09, diagram beside CW06 |
| Servers | Only Playwright's own on 5491/5492, stopped with each run. |

**Outside the slice's listed paths, inside lane C:** `src/docs/docs-list.tsx` (C1's), one change: a read answered 401 no longer marks the list failed, so the Docs section doesn't add its own "Canvases couldn't be loaded." banner beside the shell's sign-in banner (decisions §4, U-04). It was a race the foundation's `notices.e2e.ts` caught under load. A list whose very first read is a 401 stays in its loading rows under the sign-in banner.

The ratchet's className count dropped from 2 to 1 on this tree; the baseline file is untouched (the integrator may lower it).

## Not verified

- Real devices, iOS's keyboard with the toolbar above it (BlockNote's mobile controller), a screen reader on the slash menu (its options are not tied to the text with `aria-activedescendant`; BlockNote's own menu wasn't either).
- Images, video, audio and file blocks' toolbar actions (drawn with the fallback, not exercised).
- The density meter. CI. Windows.
