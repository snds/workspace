# Hand-off: data-b (Unicron 1.0, round 2)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-13._

**Branch** `wt/data-b`, worktree `/home/user/wt/unicron-data-b`, 3 commits on top of `5a7b148`
(the tip of `claude/keen-ritchie-q2hgb2` after the round-1 fixes). Nothing pushed. Working tree clean.

```
5f4681b CalendarEvent compact: 24 tall on the grid
c90a6b0 Rows keep their value on a narrow screen: the trailing part wraps as one piece
db63e61 Data rows and blocks: FieldRow, ToggleRow, Metric, NeedsYou, Banner, CalendarEvent, MetaList, Steps, Tile
```

## 1. State in one screen

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build` | **Pass.** Lint: the same 3 warnings as before (run-trace, agent-prompt ×2). Token lint: 229 tokens, 3 component files. |
| `pnpm test` | **Fails on one check that is not mine to fix.** `contrast.mjs` now requires a row in its own `SUMMARY` table (and the generated table in `docs/02-tokens.md`) for every named exception. My 13 new exceptions have no row there, and I may not edit `contrast.mjs` or `docs/02-tokens.md`. Every other part passes: tokens build, round-trip, Figma parity, the contrast measures themselves (no miss outside the named exceptions). |
| `pnpm test` with the integrator patch applied | **Pass**: contrast 1284 gated measures clear their floor, 338 named exceptions reported; ui: icons current, codemod 34/34, vitest **45 files / 566 tests**. The patch: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/handoff/unicron/data-b-contrast-summary.patch` (adds the 13 ids to the "text on a hover or pressed wash" row and regenerates the docs table). I applied it, ran the full test, and reverted it. |
| `pnpm --filter @unicron/ui test` alone | Pass, 566 tests (76 new in 9 files; 490 before). |
| Browser checks (`PW_PORT=4471 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium pnpm test:motion`) | **84 / 84** (75 before + the 9 new views mount with no page error). |
| Measured in Chromium (my script) | FieldRow 52 / 64 / 64, label column 140, the Copy word's right edge on the row's edge (672 = 672); ToggleRow 64 / 48, a click on its bottom padding turns it; Metric 104; NeedsYou 160; CalendarEvent 80, compact 24, bar 2 wide and 8 in from top and bottom; Banner compact one line 36; Tile card art 164 (desktop) as Lockdown draws it; MetaItem columns at 24 / 121 / 209 (Vale's 744 / 841 / 929 offsets); Step 68 / 88 (List Row's 88); focus ring 2px solid, 2px off; inside NeedsYou the ring is `#1C1C1C`; on a coarse pointer Copy's target is 52 × 44 and a compact event's 160 × 44; no sideways scroll at 390. |
| `pnpm ds:ratchet` | Not run (cannot run here). By reading: my views put no `className` or `style` on a system component and use no raw `button`/`input`; my components put no `className` on another system component (layout and ink go on my own wrappers). |

**Screenshots** (temporary): `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2/data-b/`
- 36 view pictures: 9 views × `warpcore-graphite`, `vale-stone` × 1440x900, 390x844 (`<view>__<mode>__<size>.png`).
- 20 state pictures (`states__*`): keyboard focus and hover on FieldRowAction, ToggleRow, CalendarEvent, Step, Metric as a link, the NeedsYou action, the Banner close, a Tile; both modes.

## 2. What I built (all in `packages/ui/src/components/ui/`, each with a test beside it)

### FieldRow (`field-row.tsx`, Figma 15:512)

| Prop | Values | Notes |
|---|---|---|
| `size` | `default` (52), `display` (64), `stacked` (64) | Figma's Size. Stacked puts the label above the value, for phones. |
| `label` | node | Overline, label ink, in the 140px column (`--c-field-row-label-width`). A `Kbd` inside keeps its case. |
| `children` | node | The value. A string or number is set in `code/inline` (`code/display` in display) and cut in the middle when too long. Anything else is placed as it is (chips, a select). |
| `badge` | node | After the value, on its baseline. |
| `description` | node | One caption line under the value; describes the row. |
| `meta` | node | Quiet slot before the action, label ink (Synapse's "where it applies"). |
| `action` | node | One or two `FieldRowAction`s, a menu trigger rendering one, or another small control (an overflow button). |
| `rule` | `top` (default), `bottom`, `both`, `none` | Inset shadow; never adds height. |
| `inset` | boolean | Adds the 16px sides of a full-bleed phone row. Default false (no side padding, as drawn). |
| `disabledReason` | node | A visible line under the value; actions become disabled but stay focusable, described by it. |

- **FieldRowAction**: a ghost `Button` size `sm` (hit area, washes, focus ring), drawn flush with the row's right edge and without adding height; in `display` it takes the live ink (contract §9.9). `href` (+ `target`, `rel`) makes it a real link in the same look. It works as `render` of a `DropdownMenuTrigger` ("Change"). It is described by the row's label, so "Copy" in a list of rows says which.
- **FieldRowValue**: `truncate` `middle` (default; CSS only: the head shrinks with an ellipsis, the end stays, the full text stays in the DOM), `end`, `wrap` (between words only); `keepEnd`.
- **useFieldRow()**: `{ size, labelId, reasonId, disabled }` for a control in the value slot (`aria-labelledby={labelId}`).
- a11y: the row is `role="group"` named by its label, described by description and reason.
- On a narrow row, meta and actions move under the value together, at the right (the value keeps at least 6rem for the decision); a wide row is exactly as drawn.

### ToggleRow (`toggle-row.tsx`, Figma 32:54)

Props: every `Switch` prop (`checked`, `defaultChecked`, `onCheckedChange`, `disabled`, `name`, `id`, `readOnly`, …) plus `label`, `description`, `badge`, `meta`, `rule` (default `top`), `inset`, `disabledReason`, `className` (the row). One switch for assistive tech: the label (`type-ui`) names it, the description (`type-caption`) describes it. The whole row is the target through the label stretched over the row (`after:absolute after:inset-0`); the switch and the meta slot sit above it. Keyboard focus goes to the switch only. Hover and pressed washes on the row. `disabledReason`: the switch stays focusable, says `aria-disabled`, is read-only, is described by the line. 64 tall with a description, 48 without.

### Metric (`metric.tsx`, Figma 15:513, hero from Lockdown Health / Warpcore Spend)

Props: `label`, `value`, `delta`, `tone` (`neutral` default, `up`, `down`, `live`), `size` (`default`, `hero`), `unit` (hero), `valueTone` (`default`, `primary` = `primary-display`, hero), `badge`, `children` (under the number, e.g. a bar), `href` or `render` (a link; contract 5.1b #38). Default: 2px `text-body` rule as an inset shadow (104 tall as drawn), overline label, `number/metric` value, overline delta. Hero: no rule, `number/hero`, unit in `code/display` label ink, delta in the meta role beside the number, children 16 under. As a link: one link named "Skills 145 +3 this week", with the washes.

### NeedsYou (`needs-you.tsx`, Figma 15:517)

Props: `title`, `more` (adds ` // +n`; read "n more waiting"), `body` (`body/strong`), `action` (a `Button variant="needs-you"`), `secondaryAction` or `secondaryActions` (a tuple of at most two `needs-you-text` Buttons), `announce` (default true), `children`. Root `<section data-slot="needs-you">`, named by its title, described by its body; 24 in, 16 between, no corner, no dismiss. A visually hidden `role="status"` region (polite) gets the words once the block is on screen and when they change; it never moves focus.

### Banner (`banner.tsx`, Figma 32:89)

Props: `tone` (`critical` default as Figma, `info`, `warning`, `success`), `size` (`default`, `compact`), `icon` (default per tone, `null` for none), `title`, `body` (or `children`), `action` (a `Button variant="secondary" size="sm"`), `onDismiss`, `dismissLabel` ("Dismiss"). Critical: `critical-soft`, 1px `critical-fill` edge, glyph `warning--alt` in `critical-text`. Info: raised, hairline, glyph `information` in body ink. Warning: raised, `warning` edge, glyph `warning` (a circled !) in `warning`. Success: raised, `success` edge, glyph `checkmark--outline` in `success-foreground`. Critical is `role="alert"`, the rest `role="status"`. Compact: 8 / 12 padding, 16px glyph, one caption paragraph (the title starts it in body ink), wraps and is never cut.

### CalendarEvent (`calendar-event.tsx`, Figma 32:116)

Props: `tone` (`primary`, `neutral` default), `time`, `title`, `place`, `swatch` (`"01"`…`"12"`, the bar only), `compact` (one line, title first, then time, 24 tall, 44px touch target), `selected` (primary-soft and primary bar as drawn, `aria-current`), `mark` (end of the first line), `href` (a link; otherwise a button), `render`, button props. No left padding, the 2px bar inside the 8px padding, no radius, washes laid over the fill.

### MetaList, MetaItem (`meta-list.tsx`)

`<dl>` of `MetaItem label=…>value</MetaItem>`; columns hug their content, 32 apart, wrap with 16 between lines; label overline over value in the meta role and body ink, 4 apart.

### Steps, Step, StepsFolio (`steps.tsx`, contract 5.1b #32)

- `Steps`: an `<ol>` that numbers its steps (`01`, `02`…) with a CSS counter.
- `Step`: `title`, `status` (`done`, `current`, `upcoming` default, `failed`; current sets `aria-current="step"`), `statusLabel` (own words, or `null`), `live` (state word in the live ink), `index`, `leading` (a Checkbox instead of the number), `detail` (overline line), `badge`, `action` (a text action; not with `href`/`onClick`), `href` or `onClick` (the whole row is the control), `disabled` (a step not reached yet), `render`, `children` (the step's content). Rows follow the inline List Row: 20 / 16 padding, 40px number column, 24 gaps, title in `subtitle`, a top rule. On a narrow row the state word and the action move under the body together.
- `StepsFolio`: `current`, `total`, `title`, `label` ("Step"): draws `STEP 02 // 07  Apps`, reads "Step 2 of 7: Apps".

### Tile (`tile.tsx`, contract 5.1b #33)

Props: `edge` (`primary` default, `none`), `swatch` (the edge in a swatch), `size` (`default` 24 in, `compact` 20 in), `selected` (the 2px primary box, `aria-current`), `href`, `onClick`, `render`. A raised panel with a hairline; the 4px top edge is a bar laid over the panel, so it adds no height. Pressable tiles take opaque hover and pressed fills. Also exports `swatchFillClasses` and the `SwatchId` type (CalendarEvent uses them).

### Knobs and recipes

- `packages/tokens/tokens/component/data-b.json`: one knob, `--c-field-row-label-width: 8.75rem` (140, typed in on the Field Row frame). Every other size is on the 4px scale or a stroke role.
- `packages/tokens/scripts/recipes/data-b.mjs`: measures only the pairs no other table measures yet (coloured ink under the washes, body ink on `critical-soft` under a button's wash, text on `primary-soft` under the pressed wash, the 2px ink rule, the success glyph). A comment maps every other paint of these parts to the core or controls recipe that already gates or reports it. 13 named exceptions, all "contract state (§6.1) over a Figma value with no room for it".

### Views (`apps/playground/src/views/`)

`field-row`, `toggle-row`, `metric`, `needs-you`, `banner`, `calendar-event`, `meta-list`, `steps`, `tile`. Text from the Figma frames and the app screens (Steam, kestrel.04, Sierra Dental, SEA-51, Fastmail…). The Theme chips row and Warpcore's spend hero follow `useViewport()` as apps would (stacked and the default size on a phone).

## 3. Exports to add to `packages/ui/src/index.ts`

```ts
export * from "./components/ui/banner"
export * from "./components/ui/calendar-event"
export * from "./components/ui/field-row"
export * from "./components/ui/meta-list"
export * from "./components/ui/metric"
export * from "./components/ui/needs-you"
export * from "./components/ui/steps"
export * from "./components/ui/tile"
export * from "./components/ui/toggle-row"
```

That exposes: `Banner`, `bannerVariants`, `bannerIcons`, `BannerProps`, `BannerTone`, `BannerSize` · `CalendarEvent`, `calendarEventVariants`, `CalendarEventProps`, `CalendarEventTone` · `FieldRow`, `FieldRowAction`, `FieldRowValue`, `fieldRowVariants`, `useFieldRow`, `FieldRowProps`, `FieldRowActionProps`, `FieldRowValueProps`, `FieldRowSize`, `FieldRowRule` · `MetaList`, `MetaItem`, `MetaItemProps` · `Metric`, `MetricProps`, `MetricTone`, `MetricSize` · `NeedsYou`, `NeedsYouProps` · `Steps`, `Step`, `StepsFolio`, `stepStatusWords`, `StepProps`, `StepStatus`, `StepsFolioProps` · `Tile`, `tileVariants`, `swatchFillClasses`, `SwatchId`, `TileProps`, `TileEdge`, `TileSize` · `ToggleRow`, `ToggleRowProps`. Check `SwatchId` / `swatchFillClasses` against data-a's and shell-chrome's swatch helpers (section 6).

**Then rewrite my nine views' imports** from `../../../../packages/ui/src/components/ui/<name>` to `"@unicron/ui"` (one `sed`): until `index.ts` exports them, the views import the source directly, which typechecks before `pnpm build` and works in Vite. The DSA scan only counts components imported from `@unicron/ui`, so the views are counted once the imports change; they carry no `className` on a system component either way.

## 4. Rows for `docs/03-components.md`

| Module | Exports | Family | Base |
|---|---|---|---|
| `field-row` | `FieldRow` (`size`: default 52, display 64, stacked 64; `label`, value as children, `badge`, `description`, `meta`, `action`, `rule`: top / bottom / both / none, `inset`, `disabledReason`), `FieldRowAction` (ghost Button S, flush right; `href` for a link), `FieldRowValue` (`truncate`: middle / end / wrap, `keepEnd`), `useFieldRow`, `fieldRowVariants` | Data Display | div (role group) + Base UI Button |
| `toggle-row` | `ToggleRow` (Switch props + `label`, `description`, `badge`, `meta`, `rule`, `inset`, `disabledReason`; the whole row is the target) | Form | Base UI Switch |
| `metric` | `Metric` (`label`, `value`, `delta`, `tone`: neutral / up / down / live, `size`: default / hero, `unit`, `valueTone`, `badge`, `href` / `render`) | Data Display | div or a (useRender) |
| `needs-you` | `NeedsYou` (`title`, `more`, `body`, `action`, `secondaryAction`, `secondaryActions` ≤ 2, `announce`) | Feedback | section + status region |
| `banner` | `Banner` (`tone`: critical / info / warning / success, `size`: default / compact, `icon`, `title`, `body`, `action`, `onDismiss`), `bannerVariants`, `bannerIcons` | Feedback | div (alert / status) |
| `calendar-event` | `CalendarEvent` (`tone`: primary / neutral, `time`, `title`, `place`, `swatch`, `compact`, `selected`, `mark`, `href`), `calendarEventVariants` | Data Display | button or a (useRender) |
| `meta-list` | `MetaList`, `MetaItem` (`label`) | Data Display | dl |
| `steps` | `Steps`, `Step` (`title`, `status`, `statusLabel`, `live`, `index`, `leading`, `detail`, `badge`, `action`, `href` / `onClick`, `disabled`), `StepsFolio` (`current`, `total`, `title`), `stepStatusWords` | Navigation | ol |
| `tile` | `Tile` (`edge`: primary / none, `swatch`, `size`: default / compact, `selected`, `href` / `onClick`), `tileVariants`, `swatchFillClasses`, `SwatchId` | Layout | div, button or a (useRender) |

For the conventions list:
- A row draws its hairline on top (`rule="top"`), so a list of mixed rows (List Row, Field Row, Toggle Row) has one line between each.
- A row's text action is `FieldRowAction`, never bare text; it takes no extra height.
- A value never wraps mid-word: identifiers are cut in the middle, sentences wrap between words (`FieldRowValue truncate="wrap"`).
- Disabled with a reason (`disabledReason`): a visible line, `aria-describedby`, the control stays in the tab order (contract 6.3 as amended by 5.1b #37).
- A swatch is only a bar, an edge or a square (`swatchFillClasses`), never text or a fill behind text.
- On a phone, a row with a control in its value slot uses `size="stacked"`; a hero number wider than the screen uses the default Metric.

## 5. What changes for the apps

Nothing existing changes: every export here is new. What the apps can drop for it:
- **Lockdown**: its own field rows, toggle rows, card art (→ `Tile`), health hero (→ `Metric size="hero"`), sign-in request block (→ `NeedsYou`), and the compact notices (→ `Banner size="compact"`). `SecretField` (security) is meant to sit in a `FieldRow` value slot.
- **Vale**: its calendar event part and `--c-event-*` knobs (→ `CalendarEvent`), settings rows, sync error notice (→ `Banner`), message head (→ `MetaList`), note cards (→ `Tile`).
- **Warpcore**: spend metrics and hero, task steps (→ `Steps`), the needs-you block, the budget-cap banner.
- **Synapse**: overview metrics as links, the needs-you block, import and new-workspace steps (→ `Steps`, `StepsFolio`), scope menu in the `meta` slot.

## 6. Decisions I made that no source states

1. **Side padding is opt-in on both rows (`inset`), default none.** Figma's Field Row has none; Figma's Toggle Row draws 16 at phone width. Every desktop screen (Lockdown 12, Vale 12) draws both flush, every phone screen draws both 16 in with a full-bleed rule. One default for both keeps mixed lists aligned.
2. **FieldRow is a labelled `group`**; its action is described by the row's label.
3. **The value is cut in the middle by default**, CSS only, keeping `min(12, a third)` characters at the end; full text stays in the DOM.
4. **Narrow rows wrap their trailing part** (meta and actions; a step's state word and action) under the body at the right, decided against 6rem of value (8rem for a step). A wide row is unchanged.
5. **FieldRowAction is a wrapper around Button** (no `className` on Button): margins pull it flush right and keep the row height; the display row's live ink is a descendant rule on the wrapper. `href` renders an `<a>` with `buttonVariants`, because Base UI's Button gives a rendered `<a>` `role="button"`.
6. **ToggleRow's target is a stretched label** (pure CSS), so there is one switch and one tab stop. Disabled with a reason = read-only + `aria-disabled`, because Base UI's disabled switch leaves the tab order.
7. **NeedsYou is a `section` (region) with a separate polite status region** written after mount; `announce` defaults to true.
8. **NeedsYou `secondaryActions` is a tuple of at most two** (a type, not a runtime cut); `secondaryAction` stays for the single case.
9. **Banner**: default tone `critical` (Figma's default); glyphs per tone so tone never rests on colour (`information`, `warning`, `checkmark--outline`; critical keeps `warning--alt`); compact is one caption paragraph; a close button is allowed on any tone (the contract says "optional dismiss"; decisions §1 names info as dismissable). The success glyph is `success-foreground`: `success` itself measured Lc 53.6 to 56.3 on raised, under 60.
10. **Metric `up` / `down` say direction, not judgement**: a caret (named "Up"/"Down") and body ink, never green or red, because spend going down is good and checks going down are not.
11. **Metric hero**: `valueTone` because Lockdown and Synapse draw the hero in `primary-display` and Warpcore in body ink; the delta sits beside the number in the meta role ("of $10.00 today"); children sit 16 under it.
12. **CalendarEvent is always a control** (button, or a link with `href`); compact = title then time on one 24px line with a 44px touch target; `selected` looks like the drawn Primary tone (as Vale asks) and sets `aria-current`.
13. **Steps borrow the inline List Row's anatomy** (the only drawn step list is Warpcore's task steps, which are list rows); state words Done / Now / Later / Failed; the current step's word in body ink; the list numbers itself with a CSS counter.
14. **Tile**: padding 24 / 20 from Lockdown's card art; the 4px edge is a bar over the panel (it covers the top hairline, as the Lockdown frame shows); selected = `rule-box-emphasis` (the stylesheet names "a selected tile" for it).
15. **Swatches**: classes `bg-(--swatch-01)` … `bg-(--swatch-12)`, i.e. the role `swatch-NN` as contract 5.1b #55 names it. No fallback, so a missing role shows up in the "every var() is defined" scan instead of hiding.
16. **Whitespace between parts** (not drawn: it sits between flex items) so names read "16:30 – 17:15 Dentist Sierra Dental, Roseville", not run together.
17. **Recipes measure only new pairs**; the others are named in a comment with the recipe that covers them.

## 7. Requests to other owners

| Owner | Request |
|---|---|
| **integrator** | (1) Add the nine `export *` lines (section 3). (2) Apply `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/handoff/unicron/data-b-contrast-summary.patch` (13 ids into the "text on a hover or pressed wash" SUMMARY row, then `node scripts/contrast.mjs --write-docs`); other areas' exceptions will need the same, so it is simplest to add all ids, then write the docs once. A better fix: let a recipe file export its own summary rows. (3) Rewrite my views' imports to `@unicron/ui`. (4) The docs rows in section 4. (5) Unify the swatch helper with data-a (ListRow's 8px square) and shell-chrome (NavItem `swatch`) if they made their own. |
| **foundation** | Name the swatch roles `swatch-01` … `swatch-12` (CSS `--swatch-01`), as my classes read them. Until they land, swatch bars and edges draw nothing (the playground says so). |
| **tokens / contrast owner** | Consider an area hook for SUMMARY rows (above). |
| **primitives** | Button could take `href` (render an `<a>` that keeps the link role); `FieldRowAction` works around it today. |
| **security** | `SecretField` in the Field Row look: put it in `FieldRow`'s value slot and use `FieldRowAction` for Reveal / Copy; `useFieldRow()` gives the label and reason ids. `UpdateStatusRow` / `AutoCheckSwitch` can compose `FieldRow` / `ToggleRow` once both are merged. |
| **data-a** | ListRow and Steps should look like one family: I copied the inline anatomy (20 / 16, 40 column, 24 gaps, subtitle). If you change those numbers, tell the integrator so Steps follows. |
| **shell-chrome** | A NeedsYou strip on a phone is the Accessory, not this block. The block's `data-slot="needs-you"` re-points the ring; an Accessory in the needs-you tone should carry `on-needs-you`. |

## 8. What still differs from Figma, and why

- **Toggle Row**: rule on top by default (contract §9.9), not the bottom as drawn; `rule="bottom"` draws Figma's. Side padding is `inset` (decision 1).
- **Banner Info** draws `information`, not Figma's `warning--alt` (Figma had no information icon; noted as unfinished there).
- **Field Row action** is a ghost button: identical at rest, but it has a hover and pressed wash, a focus ring, and a 44px touch target that Figma's bare text lacks.
- **Banner heights** follow the text (84 with a two-line body and a short action; Figma's 104 is the three-line body beside "Review diff").
- **Swatch bars and edges** are invisible until the foundation roles merge.
- **Figma values under their floors** are unchanged and reported (section 1); the new ones are listed in `data-b.mjs`.

## 9. Not done, or not verified

- **`pnpm test` does not pass in my worktree** until the integrator's SUMMARY patch is applied (section 1). Everything else is green.
- **Not built (new asks outside 5.1b):** Lockdown LA8 `NeedsYou size="compact"`. Lockdown LA5's trailing overflow button works by composition (any small control in `action`), with no dedicated prop.
- **Not checked:** WebKit / Safari (the Mac apps' WKWebView), Firefox, real phones, forced colours, right to left, screen readers. The live-region timing was checked in jsdom and Chromium only.
- **Not run:** `pnpm ds:ratchet`, CI, a frozen-lockfile install (no dependency changed).
- A `Step` with `leading` Checkbox: its name is the caller's (`aria-label` or `aria-labelledby`); nothing ties it to the title automatically.
- The views at 390 show the desktop specimens degrading; only the phone specimens show intended phone use.

## 10. Questions for Sean

1. Toggle Row: rule on top to match the other rows (the contract's pick), and side padding only on phone rows?
2. Field Row display: keep the live ink on its action (Figma's Q2)?
3. Metric up / down: direction only (built), or should a tone also say good or bad?
4. NeedsYou on every desktop screen (decisions §1): should it announce on each screen change, or only when it first appears in a session?
5. May a critical Banner be dismissed, or only info?
6. A selected CalendarEvent looks exactly like the primary ("next") one, as Vale asks. Is that distinguishable enough?
7. Thirteen new contrast exceptions are washes over coloured or soft inks (live, critical, primary-display, primary-soft pressed, a button on critical-soft). Same answer as the core's state question (tokens hand-off §8 Q2)?
