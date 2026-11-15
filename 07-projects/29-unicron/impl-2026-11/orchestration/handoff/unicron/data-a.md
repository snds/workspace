# Hand-off: data-a (Unicron 1.0, round 2)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14._

**Branch** `wt/data-a`, worktree `/home/user/wt/unicron-data-a`, 2 commits on top of `5a7b148`
(the tip of `claude/keen-ritchie-q2hgb2` after the round-1 fixes). Nothing pushed. Working tree clean.

```
91b1c4d ListRow: on touch the menu goes under the status, so a phone row gives its title the width
9b08571 Data rows and blocks: ListRow, SwipeRow, FilterChip, SectionHeader, LogRow, DiffBlock, FileChip, Table, Highlight
```

29 files, all new: 9 components + 9 test files in `packages/ui/src/components/ui/`, 9 playground views,
`packages/tokens/tokens/component/data-a.json`, `packages/tokens/scripts/recipes/data-a.mjs`. I edited no
file another area owns. `names.json` unchanged (every icon I use is already curated).

## 1. State in one screen

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test` | **Pass.** Lint: the same 3 warnings as before (run-trace, agent-prompt ×2). Token lint: 236 tokens, 3 component files. Contrast: 1305 gated measures pass, 261 named exceptions (unchanged: **I add none**, so no SUMMARY patch is needed). Vitest **45 files / 582 tests** (92 new). |
| Browser checks (`PW_PORT=4583 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium pnpm --filter playground test:motion`) | **84 / 84** (my 9 views mount with no page error). |
| Real swipes in Chromium (my script, not checked in) | Mouse drag on a 3-tile row opens it to −240; a full mouse swipe archives (reversible). Touch (CDP touch events, phone emulation) opens the row; a right swipe starting 10 px from the left edge does nothing; a vertical touch drag over the rows still scrolls the page (500 → 744). |
| Measured row heights (Chromium) | ListRow 88 / 92 / 100 / 128 (title on two lines, with progress, as Figma measures); message 100, 120 with two preview lines; compact 56, collapsed message 44; with a detail line 112 / 116; LogRow 40; SectionHeader 32; FilterChip 24; FileChip 44. Every one on the 4 px grid; a wrapped title keeps the index and status on its **first** line. |
| `pnpm ds:ratchet` | Not run (cannot here). By reading: views put no `className`/`style` on a system component and use no raw `button`/`input`; components put no `className` on another system component (Button, Icon, Badge, Progress, DropdownMenu*) and use Base UI's Button, not a raw `<button>`. |

**Screenshots** (temporary): `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2/data-a/`
- 36 view pictures: 9 views × `warpcore-graphite`, `vale-stone` × 1440x900 and 390x844.
- 14 state pictures (`states__*`): row hover (menu over the status), row keyboard focus (inset ring), row menu from Shift+F10, filter chip focus and hover, collapsible section open, file chip hover, log row focus and hover; both modes.
- **The 390 pictures were not taken with `shots.mjs`.** Its `fullPage` capture loses the coarse-pointer layout in Chromium's mobile emulation (a row's touch-only menu button vanishes during the capture although `matchMedia("(pointer: coarse)")` is true before and after). I took them with `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/data-a/scripts/phone-shots.mjs`, which makes the viewport as tall as the page instead. See request to styles (section 7).

## 2. What I built (props)

### ListRow (`list-row.tsx`, Figma 9:181, contract 5.1 + 5.1b #21)
| Prop | Values / notes |
|---|---|
| `layout` | `inline` (default), `message` |
| `selected`, `current` | primary-soft + 2 px `edge-l` (inset shadow), default text colours; the main control says `aria-current` (`current`, default `"true"`) |
| `tone` | `neutral`, `live` (status in `secondary-live`) |
| `metaStyle` | `label` (overline, 20/20, gap 4 → 88), `plain` (meta, 20/16, gap 6 + 2 → 92) |
| `size` | `default`, `compact` (56; title `ui`; a collapsed message is one 44 line) |
| inline | `index` (folio, 40 px column), `title` (subtitle, wraps), `meta` (one line, ellipsis), `status` (overline, hugs), `badge`, `detail` (caption, 2 lines), `progress` (share 0–1, or `{ value, min, max, tone, segments }` → segmented Progress, max 360, named by the title) |
| message | `sender`, `time`, `subject`, `preview`, `unread` (6 px ink square, "Unread" read in the name), `count` (§13 digits), `tag`, `account` ("PERSONAL // 08:02"), `previewLines` 1–3 (default 2) |
| both | `leading` (Checkbox, Initial Tile, swatch square, status mark, in place of the index), `marks` (after title / sender), `action` (one trailing control), `menu` (`DropdownMenuItem`s), `menuLabel` ("More actions"), `disabled`, `disabledReason` |
| interaction | `href` (+ `target`, `rel`) → link; `onClick` → button; `mainRender` (router link); `render` (root, e.g. `<li />`) |

- The title (message: unread + sender + subject) is the main control, stretched over the row by `::after`; meta, status, detail, time, preview and reason **describe** it. Action and menu are sibling controls above it (never nested).
- A button row is a Base UI non-native button (`span role="button"`): a native `<button>` is an inline block, which put the row's baseline on a wrapped title's **last** line.
- Hover/pressed washes are laid over the fill as an image layer, so they show on a selected row too. The focus ring is redrawn on the row, **inset** 2 px (the main control writes `outline-none` for that).
- Menu: overflow button `overflow-menu--horizontal`, named "More actions {title}". Mouse: shown on hover and focus, over the status (which hides) when there is no action, else after the action. Touch: always shown, stacked **under** the status. Menu key, Shift+F10 and a right click open it. Inside a SwipeRow it also lists the swipe actions (one button, not two).
- `formatListCount(n)`: decisions §13 (`07`, `146`, `1,204`), shared by SectionHeader, FilterChip, ListRow.

### SwipeRow, SwipeAction (`swipe-row.tsx`, Figma 25:2042, contract §6.4)
- `SwipeRow` props: `leading?: SwipeRowAction`, `trailing?: SwipeRowAction[]` (inner → outer; the last is the outermost), `onOpenChange(side | null)`, `defaultOpen` (`"leading" | "trailing"`), `menuLabel`, `children` (a ListRow).
- `SwipeRowAction`: `{ label, icon, tone?, disabled?, onAction, reversible? }` or `{ label, icon, tone?, disabled?, confirm: true, onReview }`.
- Rules, each unit-tested with synthetic pointer events: nothing moves under 24 px (and the press stays a tap); the 24 is taken off the travel (no jump); a mostly-down drag never swipes; let go under half the tiles' width → closes, past half → opens; a full swipe past 60 % of the row runs the outermost **only when `reversible`**, else the row opens and stops; a `confirm` action only ever calls `onReview` (full swipe, tile tap, menu item); a right swipe from rest that starts within 24 px of the screen's left edge never reaches the leading action (an open row can still be dragged back from there); past the furthest the row resists with `rubberBand()` (never past tiles + half a tile); the click that ends a drag is swallowed; a tap on an open row closes it and does nothing else; Escape and a press outside close it; a disabled action never runs; settle on `--motion-spring-settle` / `-duration`, no transition under reduced motion; `touch-action: pan-y`.
- Defaults: outermost trailing and the leading tile `primary`, others `neutral`. The outermost tile grows past 80 during a full swipe, so the swipe shows what it reaches.
- Tiles are `tabIndex=-1` in an `aria-hidden` layer: the row's menu is the keyboard and screen-reader path. Content that draws no menu (not a ListRow) gets SwipeRow's own button and menu keys.
- `SwipeAction` props: `tone` (`primary`, `neutral` with a left hairline, `needs-you`), `icon` (20), `label` (overline), `grow`, Base UI Button props. 80 wide (knob), stretches to the row.
- Also exported for ListRow: `useSwipeRowActions`, `SwipeRowMenuItems`, `swipeActionVariants`.

### FilterChip, FilterChipGroup (`filter-chip.tsx`, Figma 15:503, 5.1b #25)
- `FilterChip`: `children` (label), `value`, `count` (after a real space: "All 12"), standalone `active` / `defaultActive` / `onActiveChange` (a toggle, `aria-pressed`). 24 tall, 4/8, square, overline; off = label ink + washes; on = inverted ink (90 % / 80 % on hover / press). `hit-area` → 44 on touch.
- `FilterChipGroup`: `type` `single` (default; `radiogroup`, `aria-checked`, one Tab stop, ←→↑↓ move **and choose**, Home/End, skip disabled, wrap) or `multiple` (`group` of toggles); `value` / `defaultValue` / `onValueChange`; `label` (or `aria-label(ledby)`); `scroll` (one line, sideways scroll, no fade, scrollbar hidden, room above and below for the 44 px touch target); `action` (outside the scroll). Chips 8 apart.
- `filterChipVariants({ active })`.

### SectionHeader (`section-header.tsx`, Figma 32:60, 5.1b #26)
Props: `title` (overline, label ink), `count` (meta; numbers per §13), `level` 2–6 (default 2; title + count are the heading, the rule is `aria-hidden`), `variant` `default` / `index` (sticky top-0 on the ground, for A–Z letters), `inset` (Figma's 16 at the sides; default **off**), `action` (after the rule), `collapsible` + `summary` + `open` / `defaultOpen` / `onOpenChange` + `children` (Base UI Collapsible; the heading's words are the trigger, `aria-expanded`; shut, the one summary line describes it). 32 tall, 12 gaps.

### LogRow (`log-row.tsx`, 5.1a + 5.1b #38)
Props: `time` (meta, label ink), `dateTime` (→ `<time>`), `children` (ui role; wraps, never cut), `href` (the whole line is a link, washes, ring), `link` (a link drawn by `render`), `render` (e.g. `<li />`). 40 tall (10 + 20 + 10), 16 between time and words, one baseline.

### DiffBlock (`diff-block.tsx`, 5.1a + 5.1b #43)
- Props: `path` (as typed, meta role), `previousPath` ("old → new"), `state` (`added` / `modified` / `deleted` / `renamed` → Badge ADDED, MODIFIED, DELETED, RENAMED), `lines` (`DiffLine[]`) or `diff` (unified text), `stats` (`+n −n`), `additions` / `deletions` (counts when the lines are not all loaded), `lineNumbers` (gutter, outside the wash), `foldable` + `open` / `defaultOpen` / `onOpenChange` (the path is the disclosure button), `maxLines` (default 40, then "Show n more lines"), `wrap` / `defaultWrap` / `onWrapChange`, `wrapToggle` (Wrap, `aria-pressed`), `copy` (Copy → "Copied" 2 s + a polite status, no toast), `copyText`, `actions`.
- Look: raised box, hairline, 10 top and bottom, lines 28 (code-inline 15/20 + 4 + 4), mark column 16 in, code 6 after the mark; added on `bg-diff-added` (**the neutral wash; the foundation agent changes that token in parallel — I only use `bg-diff-added`**), removed on `bg-diff-removed`; the `+` / `−` always show and are also read ("Added: ", "Removed: ").
- Helpers: `parseDiffLines(text)`, `parseUnifiedDiff(patch)` → `DiffFile[]` (`path`, `previousPath`, `state`, `lines`). For many files: one DiffBlock per file, the first open and the rest folded (the view does this with a real patch from this repo, commit `7566c00`).

### FileChip (`file-chip.tsx`, 5.1a + 5.1b #30)
Props: `name` (ui), `type` (tag, default the extension, 4 chars), `size` (meta), `thumbnail` (20 px image in place of the tag; a URL, never `data:`), `busy` (spinner in place of the size, `aria-busy`, "Working on it"), `critical` (reason in critical ink in place of the size, 2 px critical edge, tag in the critical fill), `href` / `download` / `target` / `rel` (link) or `onClick` (button) or `mainRender`, `action` (Save / Remove beside, never inside). Raised, hairline, 12 in and between, 44 tall, 2 px corners.

### Table (`table.tsx`, 5.1b #31, and 5.1c C16 early)
`Table` (`stickyHeader`, `containerClassName`, `label` → a named region; the box scrolls sideways and takes focus **only while it scrolls**), `TableHeader`, `TableBody`, `TableFooter`, `TableRow` (`selected` → primary-soft, `edge-l` on the first cell, `aria-selected`), `TableHead` (overline label ink, 32, `scope="col"`, `numeric`), `TableCell` (body role, 40 a line; `numeric` → code-inline mono tabular, right), `TableCaption`. Rows sit under a hairline (inset shadow on the cells).

### Highlight (`highlight.tsx`, 5.1b #45)
`<Highlight text query />` marks every match (case and accents aside, longest first, joins back exactly); `<Highlight>words</Highlight>` marks its children. `<mark>` with `primary-soft` and the text's own colour; on a selected row (itself primary-soft) the match also gets the 2 px primary edge under it. `highlightParts(text, query)` exported.

### Knobs (`tokens/component/data-a.json`) and recipes (`scripts/recipes/data-a.mjs`)
- `--c-list-row-leading-width` 2.5rem (40), `--c-list-row-progress-max-width` 22.5rem (360), `--c-list-row-unread-size` 0.375rem (6), `--c-swipe-action-width` 5rem (80), `--c-swipe-row-reveal` 1.5rem, `--c-swipe-row-edge` 1.5rem, `--c-swipe-row-snap` 0.5, `--c-swipe-row-full` 0.6. SwipeRow reads the thresholds at press time and falls back to the same values.
- 8 recipes (filter chip on / hover / against ground and raised; unread square on ground, soft, hover; swipe neutral label): **all pass, no exceptions**. A header comment maps every other paint to the core, controls or data-b recipe that already gates or reports it, so nothing is measured twice.

## 3. Exports to add to `packages/ui/src/index.ts`

```ts
export * from "./components/ui/diff-block"
export * from "./components/ui/file-chip"
export * from "./components/ui/filter-chip"
export * from "./components/ui/highlight"
export * from "./components/ui/list-row"
export * from "./components/ui/log-row"
export * from "./components/ui/section-header"
export * from "./components/ui/swipe-row"
export * from "./components/ui/table"
```

I checked the names against every export in my tree: no collisions. Then rewrite my nine views' imports from
`../../../../packages/ui/src/components/ui/<name>` to `"@unicron/ui"` (as data-b's).

## 4. Rows for `docs/03-components.md`

| Module | Exports | Family | Base |
|---|---|---|---|
| `list-row` | `ListRow` (`layout` inline / message, `selected`, `tone` neutral / live, `metaStyle` label / plain, `size` default / compact, index, title, meta, status, badge, detail, `progress`, sender, time, subject, preview, `unread`, `count`, `tag`, `account`, `previewLines`, `leading`, `marks`, `action`, `menu`, `disabled`, `disabledReason`, `href` / `onClick` / `mainRender`, `render`), `formatListCount` | Data Display | div + a or Base UI Button |
| `swipe-row` | `SwipeRow` (`leading`, `trailing`, `defaultOpen`, `onOpenChange`), `SwipeAction` (`tone` primary / neutral / needs-you), `swipeActionVariants`, `useSwipeRowActions`, `SwipeRowMenuItems`, types `SwipeRowAction`, `SwipeRowRunAction`, `SwipeRowConfirmAction` | Data Display | pointer events + Base UI Menu |
| `filter-chip` | `FilterChip` (`value`, `count`, `active`), `FilterChipGroup` (`type` single / multiple, `scroll`, `action`, `label`), `filterChipVariants` | Form | Base UI Button |
| `section-header` | `SectionHeader` (`title`, `count`, `level`, `variant` default / index, `inset`, `action`, `collapsible`, `summary`) | Layout | h2–h6 + Base UI Collapsible |
| `log-row` | `LogRow` (`time`, `dateTime`, `href`, `link`) | Data Display | div or a (useRender) |
| `diff-block` | `DiffBlock` (`path`, `previousPath`, `state`, `lines` / `diff`, `stats`, `additions`, `deletions`, `lineNumbers`, `foldable`, `maxLines`, `wrap`, `wrapToggle`, `copy`, `actions`), `parseDiffLines`, `parseUnifiedDiff` | Data Display | section |
| `file-chip` | `FileChip` (`name`, `type`, `size`, `thumbnail`, `busy`, `critical`, `href` / `onClick`, `action`) | Data Display | div + a or button |
| `table` | `Table` (`stickyHeader`, `label`), `TableHeader`, `TableBody`, `TableFooter`, `TableRow` (`selected`), `TableHead` (`numeric`), `TableCell` (`numeric`), `TableCaption` | Data Display | table |
| `highlight` | `Highlight` (`text` + `query`, or children), `highlightParts` | Data Display | mark |

Conventions to add: a list row's whole surface is its main control, but its action and menu are separate
controls; row actions without a gesture are the row's menu (overflow button, Menu key, Shift+F10, right
click); a full swipe runs only a reversible action and never an approval; the diff marks always show.

## 5. What breaks for the apps

Nothing existing changes: every export is new. What each app can drop:
- **Warpcore**: its task rows (→ ListRow with `progress`), the review diff and file list (→ DiffBlock, `parseUnifiedDiff`), activity lines (→ LogRow), filter chips (→ FilterChipGroup), the "Runs with" disclosure (→ SectionHeader collapsible), tables in replies (→ Table).
- **Vale**: inbox rows (→ ListRow message), swipe actions, the attachment chip (→ FileChip), contacts letter headers (→ SectionHeader index), search highlights.
- **Lockdown**: item rows and swipes, Quick access rows (→ `size="compact"`), the chip row (`scroll`), letter headers, history lines (→ LogRow).
- **Synapse**: check and harness rows, the harness change diff, overview activity as links, the graph list and scorecard (→ Table with `selected` and `stickyHeader`).
- Note for apps: `ListRow` `onClick` renders a `span role="button"`, not a `<button>`; tests that query `button` by role still work, tests that query the `BUTTON` tag do not.

## 6. Decisions I made that no source states

1. **Row focus ring is inset on the row** (`outline-offset: -2px`), redrawn from the main control (which writes `outline-none`), so a list in a scroller never clips it and the ring covers the whole row.
2. **The row's button is a non-native Base UI button** (`span role="button"`), for baseline alignment of a wrapped title.
3. **Menu placement**: with a mouse the overflow button takes the status's place on hover / focus (the status hides) unless the row has an action; on touch it is always shown, under the status (decisions §10 asks "always on touch").
4. **Swipe thresholds both sides**: the leading action follows the same rules as the trailing ones (reveal, snap, full swipe only when reversible). The 24 px reveal is subtracted from the travel. A `confirm` action's full swipe calls `onReview`.
5. **Swipe actions are data, not children** (`leading` / `trailing` objects), so the row can apply the safety rules and build the menu from one list. `SwipeAction` stays the tile component.
6. **The needs-you tile** is for an approval's tile (it only opens the review). It has no pressed fill: at 80 % over graphite its ink would fall under 75.
7. **SectionHeader `inset` default off**, as data-b's FieldRow / ToggleRow (desktop columns draw the header flush; phones draw 16). Figma's component draws 16.
8. **Counts follow decisions §13**: Figma's "012" renders "12".
9. **FilterChipGroup default `single`** (every drawn chip row is one-of-many); a scrolled row hides its scrollbar.
10. **DiffBlock path in the meta role, as typed**, not Figma's overline capitals: a file path is case-sensitive (rules 1.3, real names). **The `+` is ink, the `−` is critical ink**: Figma drew the `+` in primary with the primary-soft wash; with the neutral wash (decisions §11) a primary `+` would bring back the colour pair the decision removed. The line-number gutter is not washed, so the numbers stay on a pair the core already measures. State badges are the neutral tone (the word carries it). Wrap and Copy hide while a file is folded.
11. **DiffBlock has its own small Copy button**, because chat's `CopyButton` is not in my tree.
12. **LogRow is 40 tall** (the task says so, and Synapse draws 40; Warpcore draws 32). The time's line box is cut to its glyphs so the two line heights cannot make a 41 px row.
13. **ListRow compact** = 56 (Lockdown's number); a collapsed message is one 44 line (sender, preview cut, time). Under plain meta, an added line (detail, reason) sits 4 below, so the row stays on the grid (+24 a line).
14. **Table** cells use the body role (40 rows), numbers code-inline; C16's `selected` and `stickyHeader` are built now (cheap, and the same file).
15. **Highlight on a selected row** adds the 2 px primary edge under the match, since primary-soft on primary-soft vanishes.
16. **Spaces in accessible names**: flex rows drop whitespace between parts, so I put real spaces in (SectionHeader "Mail // folders 12", LogRow link "13:40 Check K-14…", FileChip "pdf Pine Hollow booking.pdf 84 KB").

## 7. Requests to other owners

| Owner | Request |
|---|---|
| **integrator** | (1) The nine `export *` lines (section 3). (2) Rewrite my views' imports to `@unicron/ui`. (3) The docs rows (section 4). (4) Dedupe `formatListCount` with shell-chrome's mark count format if it made one (decisions §13 both). (5) Swap DiffBlock's Copy for chat's `CopyButton` once merged (same behaviour: "Copied" 2 s, polite status, no toast). (6) `useSwipeRowActions` and `SwipeRowMenuItems` are exported only for ListRow; keep or drop them from the root. |
| **styles** | `shots.mjs` phone pictures: the `fullPage` capture drops `pointer: coarse` layout in mobile emulation (my touch-only row buttons vanish in the picture). Suggest: for phone sizes, set the viewport to the page's height and take a normal screenshot (what my `phone-shots.mjs` does). |
| **foundation** | Nothing needed: I paint `bg-diff-added` only. ListRow's 8 px swatch square is a `leading` slot for the app (no own helper; data-b's `swatchFillClasses` fits). |
| **overlays** | Row menus are `DropdownMenu`; your restyle applies with no change here. |
| **primitives** | `InitialTile size="s"` goes in ListRow's `leading` slot; a Checkbox there needs its own `aria-label`. |
| **c-parts (5.1c)** | C13 (`FilterChip kind="trigger" / "button"`) is not built. C16 (Table selected row and header in view) is built; check it against SNA2. |
| **data-b** | ListRow numbers unchanged (20 / 16, 40 column, 24 gaps, subtitle), so Steps still matches. |
| **chat** | The Composer's `chips` slot can take FilterChips today (C13 for the model chip is later). |

## 8. What still differs from Figma, and why

- Section Header count "12" for Figma's "012" (decisions §13); header flush by default (`inset` adds Figma's 16).
- Diff header path in mono as typed, not overline capitals; the `+` in ink, not primary (section 6.10).
- Swipe tiles stretch to the row (Figma's fixed 96 fits no row height, as figma-components.md says).
- Rows gain what Figma does not draw: hover wash, inset focus ring, overflow button on hover / touch.
- Filter Chip, List Row (88 / 92 / 100, 128 with a wrapped title), Message row (100), Swipe tiles, File Chip (276 × 44 for the Vale chip) match the PNGs and the Vale / Warpcore / Lockdown / Synapse frames by measurement.

## 9. Not done, or not verified

- **Not checked:** WebKit / Safari (the Mac apps' WKWebView: `:has()`, `touch-action`, pointer capture), Firefox, a real phone, screen readers, forced colours.
- **Right to left is not handled**: SwipeRow's leading / trailing are the physical left / right, and the 24 px edge is the left edge.
- Two open SwipeRows can coexist (a press outside closes the other one, but nothing groups rows).
- No checked-in browser test for the swipe; the real-pointer runs were a scratch script (`/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/data-a/scripts/swipe-real.mjs`).
- FileChip thumbnail and the Table's focusable-while-scrolling box were checked in jsdom only.
- The DiffBlock header wraps to a second line at phone width (stats and badge under the path); readable, not tuned.
- `pnpm ds:ratchet`, CI, a frozen-lockfile install: not run (no dependency changed).

## 10. Questions for Sean

1. The overflow button on **every** phone row (decisions §10) costs a 32 px control under the status. Keep it, or rely on swipe plus long press there?
2. Should a right swipe always run its one action, or (as built) follow the same rules as a left swipe: open past half, run on a full swipe only when reversible?
3. The needs-you Swipe Action tone: is "an approval's tile, which only opens its review" what it is for?
4. Diff paths: as typed in mono (built) or Figma's overline capitals? And the `+` in ink (built) or primary?
5. Counts: "12" (decisions §13) or Figma's "012"?
6. Activity rows: 40 (Synapse, built) or 32 (Warpcore)?
7. The row's focus ring inset on the whole row (built), or the standard 2 px outside ring?
