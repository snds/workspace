# Hand-off: shell-frame (Unicron 1.0, round 2, shell stage 2: the frame)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14._

**Branch** `wt/shell`, worktree `/home/user/wt/unicron-shell`, 3 commits on top of the chrome stage
(`f81c588`, which sits on `5a7b148`, the tip of `claude/keen-ritchie-q2hgb2` after the round-1
fixes). Nothing pushed. Working tree clean.

```
2f87592 AppFrame: export the frame's state for apps, keep the parts' shared context and helpers inside
3836db2 Shell frame: views, the four shell demos, Settings, the browser check, contrast recipes
fd3a9dc Shell frame: the 1.0 AppFrame shells, phone chrome, desktop sidebar and top bar, columns, focus, context panel, settings
```

## 1. State

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test` | **Passes** (exit 0). Lint: the same 3 warnings as before (run-trace, agent-prompt); none from the frame. Vitest **50 files / 674 tests** (was 44 / 587). Contrast: 1369 gated measures pass, 261 named exceptions (none new), 6 new recipes. Build note: as for the chrome stage, the views import the chrome parts from subpaths, so a fresh checkout needs `packages/ui/dist` before the playground typechecks (chrome hand-off §5.1). |
| Playground browser suite (`PW_PORT=<free> PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium pnpm --filter playground test:motion`) | **108 / 108**, including the new `tests/shell-frame.spec.ts` (10): each shell demo at 390 × 844 scrolled (minimized; the wordmark hidden; the small title shown; the hairline; the tab bar 48 wide; the strip in the row; **never more than two bars at the bottom**; back at the top), the threshold and the hysteresis, the clearances and the masked edge, and the shell at 390 × 844, 844 × 390, 820 × 1180, 1440 × 900. |
| `pnpm ds:ratchet` | Not run (cannot run here). Checked by script: no view puts `className` or `style` on a system component; no raw `<button>`/`<input>`. |
| Screenshots | 72 in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2/shell-frame/`: every view in `warpcore-graphite` and `vale-stone` at 1440x900, the phone ones also at 390x844; each shell demo in its own theme, graphite and stone, at 1440x900 and 390x844 (plus warpcore-graphite and vale-stone); and `*__390x844__scrolled.png` for the four demos in both grounds. Looked at each beside the Figma frames (section 8). |

## 2. What I built

All in `packages/ui/src/components/ui/`. Knobs in `packages/tokens/tokens/component/shell-frame.json`,
recipes in `packages/tokens/scripts/recipes/shell-frame.mjs`, views in `apps/playground/src/views/`.
Files: `app-frame.tsx` (root, columns, re-exports), `app-frame-context.ts` (layout, state machine,
context), `app-frame-phone.tsx`, `app-frame-desktop.tsx`, `app-frame-focus.tsx`,
`app-frame-deprecated.tsx`, `context-panel.tsx`, `settings-frame.tsx`; `use-viewport.ts` (widths).
Every one has a test file beside it.

**One composition, four shells.** An app writes one tree of frame parts; each part draws itself only
where it belongs, so apps write no shell CSS and no media query:

| Shell (`data-layout`) | When | What draws |
|---|---|---|
| `phone` | compact (under 600) | TopRow, Accessory, BottomRow over full-bleed columns; scroll-minimize; scroll edges |
| `rail` | short (landscape under 480 tall) or squat, under 1024 | the bottom row as a 48 column at the trailing edge (top row's buttons at its top; search, a vertical tab bar, create at its foot); compact strip and `fill` at the content's foot; the page head as its small title |
| `medium` | 600 to 1023 | sidebar as its rail (drawer on expand) or Warpcore's top bar; status line; one content column; the detail pushed, its back in the status line |
| `expanded` | 1024 up | full sidebar or top bar; status line; list + detail side by side; gutters 48 from 1280, 24 below |

### useViewport (changed)

`VIEWPORT_WIDTHS`: compact 0, **medium 600**, **expanded 1024**, wide 1280, ultrawide 2560 (was 640 /
768). Names and the rest of the hook are unchanged (fold, short, keyboard, room, nav placement).

### AppFrame

| Prop | Notes |
|---|---|
| `layout` | Pin the shell (`phone`, `rail`, `medium`, `expanded`); apps leave it out |
| `minimized` | Pin the phone's scrolled state (previews) |
| `contained` | A box in a page: measures its own size, no page lock, no keyboard (`data-slot="app-frame-contained"`) |
| `focus` | The list column steps aside at the expanded width (Synapse Y-03) |

Root keeps `data-slot="app-frame"` (page lock, fixed box, safe areas, keyboard height stay with the
stylesheet), sets `data-layout`, `data-minimized`, `data-keyboard`, `data-room`, `data-nav`, and
`--app-frame-top-clear` / `--app-frame-bottom-clear` (measured chrome). Hooks: `useAppFrame()` (layout,
phone, split, minimized, keyboard, …), `useScrollMinimize(el, { threshold, enabled })`,
`nextMinimized()` (the state machine), `frameLayoutFor()`, `isPhoneLayout()`, `isExpandedWidth()`.

### Phone (`app-frame-phone.tsx`)

| Part | Props | Notes |
|---|---|---|
| `AppFrameTopRow` | `lockup`, `actions`, `title`, `switcher`, `children` | 48 high, 16 from the sides, on its own ground. Scrolled: the wordmark hides, the small centred title shows (default: the shown column's `AppFramePageHead` title; a button when the head is a switcher), a hairline under it. `children` = a pushed screen's `TopBar`, which gets the head's title once scrolled. Hides when a keyboard leaves too little room. Rail: its buttons go to the trailing column |
| `AppFrameBottomRow` | `variant` (`tabs`/`detail`), `start`, `tabs`, `fill`, `end` | 48 high, 8 between, 16 from the sides, 36 from the foot with a home bar (Figma y 760–808). Drives its TabBar's `minimized`/`orientation` through context (works when the app wraps its TabBar). `tabs` row and strip step aside while a keyboard is up; `detail` row stays on the keyboard |
| `AppFrameAccessory` | all `Accessory` props + `scrolledOnly` | The strip slot: above the row, full width (8 above); scrolled: compact inside the row; no row: alone at the foot; rail: compact at the content's foot. One strip at a time. Draws nothing on a desktop |
| `AppFrameScrollEdge` | `edge` (`top`/`bottom`) | Masked `surface-ground` fill (`mask-image` and `-webkit-mask-image`), no blur, `aria-hidden`, no presses; the bottom fade is 80 (knob) ending 16 above the chrome |

`useScrollMinimize`: minimized once past 64 (knob `--c-app-frame-minimize-threshold`); stays
minimized until back at the top (≤ 1 px), so a small scroll up never makes the chrome jump. Runs on
the column that shows. The columns get `scroll-padding` equal to the clearances, so a focused field
scrolls clear of the floating rows.

### Desktop (`app-frame-desktop.tsx`)

| Part | Props | Notes |
|---|---|---|
| `AppFrameSidebar` | `label` ("Places"), `lockup`, `switcher`, `action` (`{label, icon, onClick, onLongPress}` or a node), `footer`, `footerControl`, `collapsed`, `onCollapsedChange`, `drawerOpen`, `onDrawerOpenChange`, `leadingInset` (`{start, top}` px), children (NavSections) | 204 wide, `me-6`, pt 16, pb 36, sections 28 apart, middle scrolls, foot pinned; lockup 16→64, primary 80→120, first section at 144 (Vale D01 exactly). Rail (collapsed, or always at medium): mark only, primary as a FloatButton, NavSections/NavItems as rail items (via `AppFrameRailContext`), a rule between groups, the expand rail item. Medium: expand opens a drawer over the content (menu scrim, Esc and a press outside close it, focus goes in and comes back). ⌘\ / Ctrl+\ toggles |
| `AppFrameSwitcher` | `overline`, `title`, `label`, `menu` (a `DropdownMenuContent`) or `onOpen` | Overline, the name in `type-lead` (as drawn), a chevron FloatButton (menu trigger) |
| `AppFrameStatusLine` | `crumbs` (`{label, href?/onClick?}[]`), `badge`, `back` (or `false`), children (≤ 2 StatusItems) | 64 high with pt 8, `rule-b` (Figma: crumbs at y 28, rule at 63). Crumbs body ink, `//` between, all but the last links, last `aria-current`. At medium, a pushed detail's back (from `AppFrameDetail onBack`) takes the leading slot |
| `StatusItem` | `tone` (neutral/live/warning/critical), `mark` (`"square"` or an icon), `text`, `short`, `countdown` (s), `progress`, `action` (`{label,onClick}`), `onClick`/`href` (+`label`), `announce` | Overline role in the tone's ink; countdown `NN S` / `MM:SS` and the bar are `aria-hidden`; one sr-only polite status (C7 moves it to the frame later); `short` shows when the top bar is out of room |
| `AppFrameTopBar` | `lockup`, `tabs` (TopTabs), `status` (StatusItem), `action` (AppFrameAction), `actions` (FloatButtons) | 64 high, `rule-b`; lockup in the sidebar's 204 column at expanded; tabs on the content's line. Out of room it gives up, one at a time, in Warpcore's order (U-01): short status, wordmark, the primary's word (icon FloatButton, same name), tab numbers, tab words. Measured from the DOM after each render and on resize; flags are data attributes, no re-render |

### Content (`app-frame.tsx`)

| Part | Props | Notes |
|---|---|---|
| `AppFrameMain` | — | Phone: fills under the chrome. Desktop: grid area `main`, 24 under the line and above the foot; in a book fold the columns take the FoldPanes grid |
| `AppFrameList` | `size` (`default` 432 / 320 under 1280, `narrow` 270, `fill`) | Side column, 12 to the rule. Pushed aside (mounted, invisible, `inert`) while a detail is pushed |
| `AppFrameDetail` | `open`, `onBack`, `backLabel`, `size` (`fill`/`narrow` 534) | Beside at expanded (always shown: show "Nothing open." yourself); pushed over the list when `open` below it; rule + 24 at its start |
| `AppFrameColumn` | `reading` | A content column that is always the screen (Overview, the chat) |
| `AppFrameReading` | — | Centred, 720 at most |
| `AppFrameInset` | `fill` | The phone's 16 for non-row content (once: nested insets and page heads add none); `fill` makes it a full-height column so a foot can be pinned |
| `AppFramePageHead` | PageHead props | PageHead with the frames' spacing; registers its title (and switcher) as the phone's small title while its column shows; collapsed on a short screen |
| `AppFrameSidePanel` | `open`, `onOpenChange`, `title`, `minContent` (`room` 960 / `detail` 480) | 312 column with a rule when the content keeps `minContent`; otherwise a right Sheet |
| `AppFramePeek` | `open`, `onOpenChange`, `title`, `overline`, `actions`, `closeLabel` | Over the right 648, no scrim, not modal, `complementary`; focus to its heading; Esc closes (not when a dialog or menu owns it); pushed below expanded |
| `AppFrameCompanion` | `open`, `onOpenChange`, `title`, `detail`, `id`, children | **The old `AppFrameDetail`, renamed**: resizable companion pane (beside / fold / sheet), keyboard on the handle, width remembered by `id`; now starts at 696 and keeps 480; restyled head (subtitle title, FloatButton close, rule) |
| `FoldPanes` | `split` | Unchanged |

### `AppFrameFocus` (`app-frame-focus.tsx`)

`lockup`, `folio` ("Step 01 // 04", none for one step), children. No chrome; one centred column
432 (knob), vertically centred, lockup at its top; phone: screen width, 16 sides. Use it as the
frame's only child.

### `ContextPanel` (`context-panel.tsx`)

`state` (`open`/`rail`/`hidden`, controlled), `onStateChange`, `tabs` (`{value, label, icon, count, live, liveLabel}[]`),
`value`, `onValueChange`, children (the tab's body), `sheet` (phone and medium: the app's Sheet),
`artifact` (takes the panel's place, 696; pushed below expanded), `label` ("Context"),
`collapseLabel`, `expandLabel`. Open: 400 + 12, rule, a `tablist` of Filter-Chip-look tabs
("TASKS 03": 24 high, square, overline, active inverted ink; arrow keys with automatic activation,
Home, End; one tab stop; `aria-controls` to the `tabpanel`), the collapse FloatButton
(`open-panel--filled--right`). Rail: the expand FloatButton (`open-panel--right`) over a `Rail` of
`RailItem`s (glyph and count; live ink when `live`); an item opens its tab. In a book fold: always
open, no collapse.

### `SettingsFrame` (`settings-frame.tsx`)

`sections` (`{value, label, icon, group, description, mark}[]`), `value` (null on a phone = the
list), `onValueChange`, `search` (shown from 10 sections), `overview` (phone: drawn rows first),
`head` (above the list), `label`, children (the section's rows). Expanded: list 204 beside one
column up to 720 headed by the section's title (type-title) and one line; groups under overlines
past seven. Phone and medium: the list pushes each section (AppFrameList / AppFrameDetail inside).

### Deprecated (`app-frame-deprecated.tsx`)

`AppFrameNav`, `AppFrameNavItem`, `AppFrameNavEnd`: plain, not floating, not frosted shims so the
showcase compiles. Remove with the showcase.

## 3. Exports for `packages/ui/src/index.ts`

**Nothing to add.** `export * from "./components/ui/app-frame"` (already there) carries every part
above, `ContextPanel`, `SettingsFrame`, the hooks and the types (`app-frame.tsx` re-exports its
sibling files). The `use-viewport` export list is unchanged. If you prefer one line per module, add
`./components/ui/context-panel` and `./components/ui/settings-frame` and drop the two re-export lines
at the foot of `app-frame.tsx` (that file is mine; say so and I or round 3 will).

## 4. Rows for `docs/03-components.md`

| Module | Exports | Family | Base |
|---|---|---|---|
| `app-frame` | `AppFrame` (`layout`, `minimized`, `contained`, `focus`), `AppFrameMain`, `AppFrameList` (`size`), `AppFrameDetail` (`open`, `onBack`, `size`), `AppFrameColumn` (`reading`), `AppFrameReading`, `AppFrameInset` (`fill`), `AppFramePageHead`, `AppFrameSidePanel`, `AppFramePeek`, `AppFrameCompanion`, `FoldPanes`; `useAppFrame`, `useScrollMinimize`, `nextMinimized`, `frameLayoutFor`, `isPhoneLayout`, `isExpandedWidth`, `MINIMIZE_RESTORE_AT`; types | Shell · Layout | div / main / section |
| `app-frame` (phone) | `AppFrameTopRow`, `AppFrameBottomRow` (`variant`, `start`, `tabs`, `fill`, `end`), `AppFrameAccessory` (`scrolledOnly`), `AppFrameScrollEdge` (`edge`) | Shell · Phone chrome | div, portals into the frame's slots |
| `app-frame` (desktop) | `AppFrameSidebar`, `AppFrameSwitcher`, `AppFrameStatusLine`, `StatusItem`, `AppFrameTopBar`, `formatCountdown`, types `AppFrameAction`, `AppFrameCrumb`, `StatusItemTone` | Shell · Desktop | nav, header, Base UI Button, DropdownMenu |
| `app-frame` (focus) | `AppFrameFocus` (`lockup`, `folio`) | Shell | main |
| `context-panel` | `ContextPanel`, `ContextPanelTab`, `ContextPanelState`, `ContextPanelProps` | Shell · Navigation | aside, tablist of Base UI Buttons, Rail |
| `settings-frame` | `SettingsFrame`, `SettingsSection`, `SettingsFrameProps` | Shell · Pattern | AppFrameList + AppFrameDetail, NavItem, NavSection |
| `use-viewport` (changed) | widths 600 / 1024 | Layout | hook |

Conventions to add: one composition per app, the parts switch by `useAppFrame().layout`; never more
than two bars at a phone's foot; the chrome minimizes past 64 and returns only at the top; columns
draw the rule (12 on a side column, 24 on a content column); a TabBar in the bottom row follows the
row through context; content that is not a full-bleed row goes in `AppFrameInset`.

## 5. What breaks for the apps (migration guide)

| 0.x | 1.0 | Note |
|---|---|---|
| `AppFrameDetail` (companion: `open`, `onOpenChange`, `title`, `detail`, `id`, children) | **`AppFrameCompanion`** (same props) | `AppFrameDetail` is now the list + detail column (`open`, `onBack`, `size`). tsc catches it: `onOpenChange`/`detail` no longer exist |
| `AppFrameSidebar` (the list beside the content, `--c-app-frame-sidebar-width` 18rem) | `AppFrameList` | `AppFrameSidebar` is now the navigation column (204) |
| `AppFrameHeader` | `AppFrameStatusLine` (sidebar apps), `AppFrameTopBar` (Warpcore), `AppFrameTopRow` (phone) | removed |
| `AppFrameNav`, `AppFrameNavItem`, `AppFrameNavEnd` (the capsule) | `AppFrameBottomRow` + `TabBar`/`TabBarItem` (`indicator` → `mark`); NavEnd's extras → `AppFrameTopRow actions` | deprecated shims remain, not floating, not frosted |
| `AppFramePivot`, `AppFramePivotEnd` | `AppFrameSidebar` (its rail) or `AppFrameTopBar` | removed |
| `AppFrameMain bleed` | always full bleed on a phone; columns pad by the measured clearances | prop removed |
| `useViewport().widthClass` `expanded` from 768, `medium` from 640 | `medium` from 600, `expanded` from 1024 | Warpcore's `layout/layout.ts` and anything keyed on `expanded` move 768–1023 to `medium`; `detailPlacement` is `sheet` there |
| `--app-frame-nav-clearance(-end)` | `--app-frame-top-clear`, `--app-frame-bottom-clear` | the old ones are 0 with no capsule |

Unchanged: `AppFrame` (root), `AppFrameMain`, `FoldPanes`, `useViewport`'s shape, the page lock,
safe areas and keyboard handling.

## 6. Decisions no source states (proposals)

1. **Width classes** applied in `useViewport` itself (600 / 1024); wide and ultrawide are expanded.
2. **Short screens take the rail shell only under 1024**: a short desktop window keeps the desktop shell.
3. **Minimize:** past 64 px of scroll (the large title is under the top row by then); restore only back at the top; the hairline appears with the minimized state, on the fast role.
4. **Phone insets in a browser** (no safe areas): top row 16 from the top, bottom row 16 from the foot; with a home bar the formulas give Figma's y 52 and y 808.
5. **Bottom fade:** 80 long, ending 16 above the chrome (measured off Vale Mobile / 01); the top is the row's own solid ground (Figma draws no top fade).
6. **Bottom clearance** = the dock + the fade + 16, so the last row is readable above the fade.
7. **Keyboard:** the tabs row and the strip hide while it is up; a detail row (a composer) stays on it; the top row hides only when room is tight.
8. **One strip at a time** by CSS (the first in the slot shows); the app picks by priority.
9. **Column rule spacing:** 12 on a side column (list, panel), 24 on a content column, as measured on all four apps' desktop frames.
10. **Gutters:** 48 from 1280, 24 below (medium and expanded under 1280).
11. **Status line** pt 8 in a 64 box (Figma's crumbs centre at 36, not 32); the top bar centres at 32 as drawn.
12. **Switcher name in `type-lead`** (Synapse draws 24 px, not the title role).
13. **Sidebar rail = 48** (the rail item); Synapse's brief says 56.
14. **Drawer** is a non-modal panel with the menu scrim (`role="dialog"` for its name, focus goes in, Esc and outside close).
15. **Side panel room:** a `minContent` choice (960 Vale, 480 Synapse) instead of one rule.
16. **Top bar collapse by measurement** (overflow), not by width breakpoints, so it follows the content.
17. **AppFramePageHead** registers the small title; the large head stays the page's only `h1`; the small one is `aria-hidden` (or a named button for a switcher).
18. **A pushed list stays mounted** (invisible, `inert`), so it keeps its scroll place.

## 7. Requests to other owners

1. **Styles / integrator (stylesheet AppFrame block, `index.css` lines 127–224).** The frame no longer
   needs: the grid areas/columns on the root (my body spans it), `--app-frame-nav-*`,
   `:has(> [data-slot="app-frame-nav"])` rules, `[data-slot="app-frame-header|pivot|sidebar|main"]`
   grid-area and padding rules, `[data-slot="app-frame-nav"]` rules. Keep: the `html:has` page lock,
   the root's fixed box, height calc, safe-area padding, `data-keyboard` padding rule, background, the
   FoldPanes block, and the `short:`/`fold-*`/`frame-tight`/`frame-minimal`/`nav-rail` variants. A
   minimal root could be `display:grid; grid-template: minmax(0,1fr) / minmax(0,1fr)`. Also fix the
   comment at line 109 ("Tailwind's sm, md and xl are useViewport's medium, expanded and wide"):
   now only `lg` and `xl` are expanded and wide; medium (600) has no Tailwind twin.
2. **Tokens / integrator.** Delete the dead `app-frame.header-height`, `nav-height`, `nav-item-width`,
   `nav-gap`, `rail-width`, `pivot-width` knobs from `component.json` when the stylesheet block goes.
   `shell-frame.json` re-declares `app-frame.sidebar-width` (12.75rem, the nav column); the build prints a note.
3. **Integrator (showcase).** `showcase.tsx` section "AppFrameNav · FoldPanes" uses the deprecated
   shims; delete it with the showcase, then delete `app-frame-deprecated.tsx` and its re-export.
4. **Integrator (motion contracts).** No new recipe class. Moving parts: the tab bar minimize (chrome's),
   the small title (`motion-pop`), the drawer (`motion-slide` classes; it only shows, it does not
   slide, because it has no starting-style attribute), the hairline (box-shadow on `--motion-fast`).
   All snap under reduced motion via the stylesheet's rule.
5. **Icons / foundation.** I added `side-panel--close` and `side-panel--open` to `names.json` → `ui`
   (sorted) and regenerated `data.gen.ts`; `codemod/material-to-carbon.json` `_curated` regenerated with them.
6. **Shell-chrome (fixes I made in its files, as the composition exposed them):** `tab-bar.tsx`:
   `minimized` and `orientation` default from `AppFrameTabBarContext` (the bottom row's), so a
   TabBar inside an app's component follows the frame; explicit props win. `nav-item.tsx`:
   `NavSection collapsed` and a lone `NavItem` default from `AppFrameRailContext` (the sidebar's rail).
7. **Chat (indicator.test.tsx).** Its "AppFrameNavItem indicator" block tested the removed capsule
   item; I moved those two checks onto `TabBarItem`'s mark in the frame's bottom row (same meaning:
   the count joins the name, capped at the corner). Please re-read.
8. **Overlays.** `AppFrameSidePanel` and `AppFrameCompanion` use `Sheet`/`SheetContent`; the
   Switcher uses `DropdownMenu` (pass `DropdownMenuContent` as `menu`). C6 (the phone toast in the
   strip slot) needs the frame to tell the Toaster which case applies: the frame exposes
   `useAppFrame().bottom` (slots) and `minimized`; I have not wired a Toaster offset.
9. **Data-a / data-b / chat.** The demos' rows, field rows, needs-you blocks, chips, composer and
   messages are stand-ins in `apps/playground/src/views/_shell-parts.tsx`; swap each for `ListRow`,
   `FieldRow`, `ToggleRow`, `NeedsYou`, `FilterChipGroup`, `SectionHeader`, `Composer`,
   `ChatMessage`, `Metric size="hero"` and the search `TextField`, then delete the file.

## 8. Against Figma: what still differs, and why

Looked at each demo beside the app's first desktop frame, phone list frame and `states-02` board
(all four), the stone checks, and Warpcore's chat workspace 01, 04, 05, 06.

| Where | Matches | Differs, and why |
|---|---|---|
| Vale desktop | sidebar positions to the pixel (lockup y 16, Compose 80, Apps 144, items 36 + 4, sections 28, Settings at the foot), crumbs/status/rule at 63, list 276–708, rule 720, detail 744–1392, columns 88–1000 | Settings sits at 988 in Figma (pb 36); mine too. Rows and the composer are stand-ins (heights differ) |
| Phone (all four) | top row 48 at 16 sides, head 16 below, bottom row 8 apart, strip 8 above, scroll edge; scrolled: mark only, small title, hairline, 48 tab, strip in the row, one bar | In the browser there is no status bar or home bar: the rows sit 16 from the top and foot (Figma 52 and 36 with them). Warpcore's and Synapse's scrolled strips change their words; the demos pass the scrolled words |
| Warpcore desktop | top bar 64, rule, lockup, tabs on the content's line, spend, primary, floats; list fills, detail 534 | Figma has one Settings float; the demo adds Search (U-01 asks for it) |
| Lockdown desktop | as Vale; search field, letters, selected row; detail head lg with the meta below | stand-ins |
| Synapse desktop | switcher (overline, lead name, chevron 44), New skill, sections; the activity column beside the overview | The activity column draws a rule at its start (every column does); Synapse's frame has none. No Live/Off on agents (no data, Y-01) |
| Chat workspace | 270 chat list, rule, chat, 400 panel with chip tabs and the collapse button; rail 48 with counts; focus; artifact 696 | The artifact here is a heading only (the diagram is Warpcore's own layer) |
| Short screen | the trailing column as U-03 lists it | Not drawn in Figma; built from Warpcore's brief |

## 9. Not done, or not verified

- **Not verified on WebKit, Firefox, a real phone, a real on-screen keyboard, a real fold, forced
  colours or right-to-left.** The keyboard path is unit-tested with a mocked visual viewport; the
  fold path only through the stylesheet's FoldPanes grid (unchanged) and a jsdom stub.
- **The scroll edge's WebKit mask** is written with both properties; not seen in Safari.
- **Not built (later lane c-shell, contract 5.1c):** C6 toast in the strip slot, C7 the frame's one
  polite region (StatusItem and Accessory still own one each), C8 shrink order (the list does narrow
  to 320 under 1280, but the sidebar does not yet fall to its rail first, and the detail does not
  push below 824), C9 pull to refresh.
- **Not built:** quick create's menu (the create FloatButton's `onLongPress` is the hook), swipe up
  on search, a Toaster offset, Esc-to-close for the side-panel column (it is the app's), a tooltip
  on the icon-only top tabs (they keep their names).
- **`AppFrameSwitcher` with `menu`** is wired to `DropdownMenu` but no demo opens a real menu.
- `pnpm ds:ratchet`, the `design-detect` job, `--frozen-lockfile` install: not run (no dependency change).
- The integrator's AppFrame CSS cleanup (section 7.1) is a request; my parts work with the block as it is and without it.

## 10. Questions for Sean

1. Width classes: 600 and 1024 (built). A phone on its side (844) gets the short-screen rail, not medium. Right?
2. The chrome minimizes past 64 px and only comes back at the top (built), or should it come back on any scroll up, as Safari's bar does?
3. In a browser with no safe areas, the phone rows sit 16 from the top and foot. Keep 16, or match Figma's 52 / 36 even in a browser?
4. Sidebar rail 48 (the rail item, built) or Synapse's 56?
5. Should a side panel (Synapse's activity) draw the column rule like every other column (built), or none as Synapse's frame shows?
6. The status line's text centres at y 36 in the frames (built), 4 px below the 64 box's centre. Keep?
