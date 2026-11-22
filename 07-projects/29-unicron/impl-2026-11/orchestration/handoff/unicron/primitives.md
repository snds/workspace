# Hand-off: primitives (Unicron 1.0, round 2)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-13._

**Branch** `wt/primitives`, worktree `/home/user/wt/unicron-primitives`, 3 commits on top of
`5a7b148` (the tip of `claude/keen-ritchie-q2hgb2` after the round-1 fixes). Nothing pushed.
Working tree clean.

```
1b4b7cc Primitives: playground views for every component, and fixes the pictures showed
5a73001 Primitives: tests beside every component
f92f4db Primitives: fields in the Text Field box, Select and its list, tabs, toggles, rows, tiles, chips, empty states
```

## 1. State in one screen

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test` | **exit 0.** Lint: the same 3 warnings as `main`. Contrast: **1569 gated measures pass** in 8 modes (was 1241); 261 named exceptions, unchanged: **I added no exception**. Vitest 53 files / 589 tests (was 36 / 490). |
| Browser checks (`PW_PORT=<free port> PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium pnpm --filter playground test:motion`) | **95 / 95.** Every new view mounts with no page error. **Trap:** other agents' `vite preview` servers listen on ports in the 4xxx range, and the config has `reuseExistingServer: true`, so a busy `PW_PORT` silently tests someone else's build (my first two runs did: 20 "missing" views). Check the port is free first (`curl localhost:<port>` must fail). |
| `pnpm ds:ratchet` | Not run (cannot run here). By hand: no `className`, `style` or spread on a system component in my views or inside my components; no raw `<button>` / `<input>` in my views. |
| Screenshots | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2/primitives/`: 22 views × `warpcore-graphite`, `vale-stone` × 1440x900 and 390x844 (88 files), plus `_check-sheet.png`. Looked at beside the Figma PNGs (section 6). |

## 2. Components and their props

All in `packages/ui/src/components/ui/` unless said. Every root has `data-slot`. A test file sits beside each.

### New

| Component | Props (beyond the element's own) | Notes |
|---|---|---|
| **`TextField`** (`text-field.tsx`, Figma 32:48) | `label`, `helper`, `error` (replaces the helper, sets `aria-invalid`, `role="alert"`), `invalid`, `leading`, `trailing`, `disabledReason`, `className` (root); `multiline` + `minRows` (default **6**, `textFieldMessageRows`) + `maxRows`; `type="number"` + `value`/`defaultValue`/`onValueChange(number \| null)`/`min`/`max`/`step`/`largeStep`/`format`/`decrementLabel`/`incrementLabel` | Overline label in label ink; box `bg-surface-raised` + `rule-box`, `min-h-control`, 16 in, `type-ui`; focus = 2px `primary-fill` inside border (`focus-within:rule-box-emphasis`), no outer ring; error = the same in `critical-fill`, label and help in `critical-text`; helper `type-caption` secondary. Read-only drops the fill. Multiline grows with its text by JS (CSSOM height, works in WebKit). Number field is Base UI NumberField: arrows, Page Up/Down, Home/End step it; − and + are ghost `icon-sm` Buttons, `tabindex=-1`, named "Decrease/Increase {label}". |
| **`SearchField`** (`text-field.tsx`, 5.1a) | TextField's text props + `value`, `defaultValue`, `onValueChange(string)`, `onClear`, `clearLabel` (default "Clear search") | `type="search"` (role searchbox), `search` icon leading, a ghost clear button once there are words. Escape clears; with nothing in it Escape propagates (decisions §6 "Esc clears, then leaves"). Named "Search" without a label. |
| **`ChipField`** (`chip-field.tsx`, 5.1b #24) | `label`, `helper`, `error`, `invalid`, `disabledReason`, `value`/`defaultValue`/`onValueChange(string[])`, `parse`, `isInvalid(value)`, `allowDuplicates`, `renderChip(value, {remove, invalid, index, locked})`, `removeLabel(value)`, `inputValue`/`onInputValueChange`, `name` (posts `a,b` in a hidden input) | The Text Field box holding outline Chips (wrapping, 4px apart) and an input. Enter, comma or semicolon adds; a paste splits on `, ; \n`; Backspace in the empty input removes the last chip; text left on blur is kept. A value `isInvalid` calls wrong is a `tone="critical"` chip. A polite `role="status"` says "Added …" / "Removed …". |
| **`InitialTile`** (`initial-tile.tsx`, Figma 32:121 + 5.1a) | `initials`, `src`, `name`, `size` `s` 24 / `m` 40 (default) / `l` 64 | Base UI Avatar: the photo, or the initials while it loads or if it fails. `name` makes it `role="img"` with that name; without it, `aria-hidden` (the name beside it says who). M `ui-emphasis`, L `lead` (as drawn); S `overline`. Export `initialTileVariants` too. |
| **`EmptyState`** (`empty.tsx`, Figma 32:64 + 5.1b #28) | `overline`, `title`, `body`, `action` (node) or `actionLabel` + `onAction` (draws the secondary Button M), `tone` `neutral` / `critical`, `size` `default` / `sm` | Left aligned, 32/16 in, 12 between, `type-title`, `type-body` secondary, no illustration. Critical: overline in `critical-text` led by a 16px `warning--alt`. Also new: `EmptyOverline`, `emptyVariants`; `Empty` takes `size`. |
| **`RadioGroup`, `RadioGroupItem`, `RadioRow`** (`radio-group.tsx`, 5.1b #23) | `RadioGroup`: Base UI RadioGroup props. `RadioRow`: `value`, `label`, `description`, `rule` `top` (default) / `bottom` / `none`, `disabled`, Base UI Radio props | Radio: the Checkbox's 16px square, 2px corner, raised, edge in `--c-radio-edge` (label ink, 3:1); chosen: ink edge and an 8px ink square inside (never a check). `hit-area`. RadioRow: a `<label>` row, radio leading at the first line, label `ui`, sentence `caption` secondary, 12/16 in, hover wash; the radio is named by the label and described by the sentence. |
| **`Toolbar`, `ToolbarButton`, `ToolbarToggle`, `ToolbarGroup`, `ToolbarSeparator`** (`toolbar.tsx`, 5.1b #35) | `Toolbar`: `size` `sm` (default, 32 squares) / `default` (40), `orientation`, `aria-label`. `ToolbarButton`: `label`, `icon` (icon-only with tooltip, else the label is the word), `shortcut`. `ToolbarToggle`: + `pressed`/`defaultPressed`/`onPressedChange` | Base UI Toolbar: one Tab stop, arrows move; I added Home/End. Buttons are ghost Buttons (16px icons), toggles are `Toggle` (inverted ink when on). Separator: 20px of the 1px rule across the toolbar's direction. A menu trigger: pass a `ToolbarButton` as the trigger's `render`. |
| **`SplitButton`** (`split-button.tsx`, 5.1b #36) | Button props (`variant`, `size`, `loading`, `disabled`, `disabledReason`, `onClick`…) + `menuLabel` (the chevron's name), `menu` (DropdownMenu items), `menuProps`, `menuDisabled` | The action and a square chevron of the same height, 1px apart, inner corners square: one primary. The chevron opens `DropdownMenu` (overlays' component, as it is in this worktree), aligned to the end. A disabled reason sits under the pair. |

### Restyled (and what they gained)

| Component | Change |
|---|---|
| `Input`, `Textarea`, `InputGroup*` | The Text Field box (`fieldBoxVariants`, new export): `h-control` / `min-h-control`, 16 in, `type-ui`, 2px inside focus and error borders, no ring. Read-only no fill. On a coarse pointer the text is 16px (`fieldTextOnTouch`, new export) so iOS does not zoom. `InputGroupInput`/`Textarea` have no box of their own and no longer pass `className` to `Input`. `InputGroupButton` sizes map onto Button's (`xs`/`sm` → S 32, `icon-xs`/`icon-sm` → 32 square). **`Textarea` dropped `field-sizing-content`**: it now honours `rows` in every engine. |
| `Label` | `variant` `field` (default: overline, label ink) / `choice` (`type-ui`, ink). A label after a checkbox, radio or switch (`peer`), or wrapping one, takes the choice look by itself. Export `labelVariants`. |
| `Field*` | Label → overline; help and errors `type-caption`; invalid turns label and help critical; horizontal Fields read the label as the choice; choice cards (`FieldLabel` around a `Field`): hairline box, chosen = `primary-soft` + `edge-l`. New: `FieldDisabledReason`, `useDisabledReason(disabled, reason, describedBy?)`. |
| `Select*`, `NativeSelect*` | Trigger = the box (48; `size="sm"` 40), hover = 6% wash on the fill, 2px border while its list is open, chevron 20 (16 at sm) secondary ink. List: solid `bg-popover`, `rule-box`, 2px corner, no blur, no shadow, no zoom; items `type-ui` 40 tall, highlight `bg-accent`, chosen shows `checkmark`; group label overline. Under strict CSP the list's align-with-trigger scrollbar is hidden by `no-scrollbar` (Base UI's own `<style>` is blocked there). |
| `Tabs*` | `line` = Top Tab: overline, label ink → ink, 2px `primary-fill` indicator on the bottom edge of a 40px tab (label 16 from the top, 6 above the indicator), faint indicator on hover; `index` prop (faint folio). `default` = square segmented control: hairline box, 2px inside, chosen segment inverted ink. List height 40. Triggers take the system ring and `hit-area`. `TabsContent` lost `outline-none`. |
| `Toggle`, `ToggleGroup*` | Pressed = inverted ink (`bg-foreground text-background`, 90/80% on hover/press), never primary. Sizes 40/32/48, `type-overline`, `hit-area` under 44, system ring. Joined outline groups (`spacing={0}`) draw one hairline box with a rule between items. |
| `ButtonGroup*` | **Double edge fixed:** each part after the first steps back by `--stroke-rule` over the one before (edges are inset), a separator keeps its own 1px. `ButtonGroupText` overline in a hairline box. |
| `Item*` | The generic row: `rule-t`, 12/16 in, no gaps in `ItemGroup`, hover/pressed washes, selected (`data-selected="true"`) = `primary-soft` + `edge-l` (with the wash laid on it under the pointer), ring drawn inside the row. Title `type-ui`, description `type-caption`. Variants `outline` (hairline box) and `muted` (raised). |
| `Avatar*` | Square on the 2px corner, the rule drawn over the photo (`after:rule-box`), fallback `ui-emphasis` (overline at sm), badge a square mark, group 4px apart (no overlap). |
| `Chip`, `ChipAction`, `ChipRemove` (`components/chip.tsx`) | 24 tall, 2px corner, `type-caption` as written; `tone` `neutral` / `critical` (Badge critical's pair). **Remove fixed:** a 24px square (`size-6`, `hit-area`, 16px glyph), not Button `icon-xs` (32) in a 28px chip. Chip no longer clips (so the 44px target is not cut off); long text truncates in a `<span>`. |
| `Spinner` | Same arc; turns once per `--c-spinner-turn-duration` (= `--motion-tick`) on `--motion-ease-move`: **not** the working ring's even linear `--motion-spin`. Still stops under reduced motion (by `data-slot`). |
| `Progress` | `tone` gains `neutral` (ink) and `warning`; `tick` (a value) draws a 2px ink mark, 12px tall, at its share; segments 3 to 64 documented. |
| `Button` | `disabledReason`: with `disabled`, the button stays focusable (`aria-disabled`), shows a caption line under it (`data-slot="button-with-reason"` wrapper) and is described by it. |
| `ScrollArea` | Square 4px thumb in `--c-scroll-area-thumb` (label ink); viewport takes `no-scrollbar` (CSP) and the ring inside; root `min-h-0 min-w-0`. |
| `ResizableHandle` | The 1px rule, ink (`--c-resizable-active`) under the pointer, dragged or focused; grip a square 4 × 24 bar. |
| `CollapsibleContent` | Opens on `motion-collapse`; `animate={false}` opts out. |

**Knobs** (`packages/tokens/tokens/component/primitives.json`, adds 9, re-declares none): `--c-radio-edge`, `--c-radio-mark`, `--c-progress-neutral`, `--c-progress-tick`, `--c-progress-tick-height`, `--c-spinner-turn-duration`, `--c-scroll-area-thumb`, `--c-resizable-grip`, `--c-resizable-active`.
**Recipes** (`packages/tokens/scripts/recipes/primitives.mjs`): 46 rows, all pass in 8 modes; the header names every pair another file already measures (and reports) instead of measuring it twice.

## 3. Exports to add to `packages/ui/src/index.ts`

```ts
export * from "./components/ui/text-field"     // TextField, SearchField, textFieldMessageRows, TextField*Props, SearchFieldProps
export * from "./components/ui/chip-field"     // ChipField, ChipFieldProps, ChipFieldChipHelpers
export * from "./components/ui/initial-tile"   // InitialTile, initialTileVariants, InitialTileProps
export * from "./components/ui/radio-group"    // RadioGroup, RadioGroupItem, RadioRow, RadioRowProps
export * from "./components/ui/toolbar"        // Toolbar, ToolbarButton, ToolbarToggle, ToolbarGroup, ToolbarSeparator, ToolbarSize
export * from "./components/ui/split-button"   // SplitButton, SplitButtonProps
```

Already reachable through existing `export *` lines: `EmptyState`, `EmptyOverline`, `emptyVariants`, `EmptyStateProps` (empty), `fieldBoxVariants`, `fieldTextOnTouch` (input), `labelVariants` (label), `FieldDisabledReason`, `useDisabledReason`, `DisabledReason` (field), `ProgressTone` values. The `Chip` line is named, so add nothing there (`chipVariants` is not exported on purpose: it tripped the fast-refresh lint).

Then **replace the body of `apps/playground/src/views/_primitives.tsx`'s export block** with `export { TextField, SearchField, ChipField, InitialTile, EmptyState, EmptyOverline, RadioGroup, RadioGroupItem, RadioRow, Toolbar, ToolbarButton, ToolbarGroup, ToolbarSeparator, ToolbarToggle, SplitButton } from "@unicron/ui"`. Until then the views import those from `packages/ui/src` by relative path (I may not edit `index.ts`, and CI typechecks before it builds, so the `@unicron/ui/<name>` subpath would not resolve there).

## 4. Rows for `docs/03-components.md`

| Module | Exports | Family | Base |
|---|---|---|---|
| `text-field` | `TextField` (`label`, `helper`, `error`, `invalid`, `leading`, `trailing`, `disabledReason`; `multiline` + `minRows` 6 + `maxRows`; `type="number"` with steppers), `SearchField` (search icon, clear, Esc), `textFieldMessageRows` | Form | input / textarea; Base UI NumberField |
| `chip-field` | `ChipField` (values as chips in the field box; Enter, comma, paste, Backspace; `isInvalid` → critical chip; `renderChip`) | Form | input |
| `radio-group` | `RadioGroup`, `RadioGroupItem` (16px square, ink square when chosen), `RadioRow` (a choice with a sentence) | Form | Base UI RadioGroup, Radio |
| `toolbar` | `Toolbar` (`size` sm / default), `ToolbarButton`, `ToolbarToggle`, `ToolbarGroup`, `ToolbarSeparator` | Action | Base UI Toolbar |
| `split-button` | `SplitButton` (`menuLabel`, `menu`, Button props) | Action | Button + DropdownMenu |
| `initial-tile` | `InitialTile` (`initials`, `src`, `name`, `size` s 24 / m 40 / l 64) | Data Display | Base UI Avatar |
| `empty` | `Empty` (`size`), `EmptyHeader`, `EmptyOverline`, `EmptyTitle`, `EmptyDescription`, `EmptyContent`, `EmptyMedia`, `EmptyState` (`overline`, `title`, `body`, `action`/`actionLabel`, `tone` neutral / critical) | Feedback | div |
| `input`, `textarea`, `input-group` | `Input`, `Textarea`, `InputGroup*`, `fieldBoxVariants`, `fieldTextOnTouch` — the Text Field box | Form | Base UI Input / textarea |
| `field`, `label` | `Field*`, `FieldDisabledReason`, `useDisabledReason`; `Label` (`variant` field / choice), `labelVariants` | Form | div / label |
| `select`, `native-select` | as before; trigger in the field box, list solid with a rule | Form | Base UI Select / select |
| `tabs` | as before; `TabsList variant="line"` = Top Tab, default = square segmented; `TabsTrigger index` | Navigation | Base UI Tabs |
| `toggle`, `toggle-group` | as before; pressed = inverted ink | Action | Base UI Toggle |
| `chip` | `Chip` (`variant`, `tone` neutral / critical), `ChipAction`, `ChipRemove` (24px) | Data Display | span (useRender) |
| `button` | + `disabledReason` | Action | Base UI Button |
| `progress` | + `tone` neutral, warning; `tick` | Feedback | Base UI Progress |

Conventions list: a field draws its focus inside its box (2px `primary-fill`, `critical-fill` when invalid) and takes no outer ring; a control that is disabled for a reason the person can fix shows it (`disabledReason`) and stays in the tab order; pressed or chosen segments are inverted ink, never the identity colour; a radio shows a square inside, a checkbox a check.

## 5. What breaks for the apps (for the changeset)

- **Fields are 48 tall** (Input was 32, Select trigger 32/28, NativeSelect 32/28), 16px in, the value in `ui` (15px; 16px on touch). The focus ring became a 2px inside border; `ring-*` classes an app adds to a field no longer pair with anything. `aria-invalid` draws the critical border.
- **`Label` and `FieldLabel` are mono caps overlines** above a field. Beside a checkbox, radio or switch (as a `peer` sibling, wrapping one, or in a horizontal `Field`) they stay in `type-ui`. A `<Label>` used anywhere else as running text now reads as an overline: use `variant="choice"`.
- **`Textarea` no longer grows with its text in Chromium** (`field-sizing` removed); it is `rows` tall. Use `TextField multiline` for growth. `InputGroupTextarea` the same.
- **Toggle pressed is inverted ink**, not the primary fill. Sizes 40/32/48 (were 32/28/36) and the label is mono caps.
- **Tabs**: the default list is a square segmented control (was a pill on `bg-muted`), 40 tall; the line variant is the Top Tab (overline, primary indicator). `group-data-horizontal/tabs:h-8` is now `h-10`.
- **Item** rows draw a top rule, sit edge to edge (`ItemGroup` lost its gaps), selected = `primary-soft` + edge (was `bg-muted`), text in `ui`/`caption`; `rounded-lg border` are gone from the default variant.
- **Empty** is left aligned with a 32px bold title (was centred, 14px). Use `size="sm"` in a pane.
- **Avatar** is square; `AvatarGroup` no longer overlaps.
- **Chip** is 24 tall (was 28) and square; the remove is 24 (was a 32 Button).
- **Spinner** eases each turn and turns once a second (was linear, 900 ms). Tests that looked for `animate-spin` on it should look for `data-slot="spinner"`.
- **InputGroupButton** sizes are Button's own (32), and it no longer takes `className` sizing.
- **ButtonGroup** overlaps parts by 1px (`-ml`/`-mt`); an app's own margin on a grouped part may fight it.

## 6. Looked at beside Figma: what still differs, and why

- **Text Field** (`text-field.png`): matches in both grounds (label, box, 48, 16 in, focus 2px primary, error 2px critical with critical label and helper). Different on purpose: on a phone the value is 16px, not 15 (iOS zoom); the read-only and disabled states and the slots are not drawn in Figma.
- **Empty State** (`empty-state.png`, contact sheet): matches (overline, 32/36 bold title, secondary body, Secondary M). The action label is mine ("Open snoozed"): Figma's nested button says "Review diff", which does not fit an inbox.
- **Initial Tile** (`initial-tile.png`): M and L match. S (24) and the photo are not drawn; S uses the overline because no sans role fits two letters in 24.
- **Top Tab** (`top-tab.png`): the line Tabs match (index faint, overline, 2px indicator 6px under the label). My tab is 40 tall with the label 16px from the top; Figma's component is 24 with no padding (the hit area "must come from the parent").
- **Filter Chip** (`filter-chip.png`): Toggle pressed and the chosen segment use its inverted ink. Chip and segments keep the 2px corner, the Filter Chip is square-cornered (contract 9.9).
- **List Row** (`list-row.png`): `Item` is the generic row, not the List Row (that is data's `ListRow`): it shares the rule, the selected fill and edge, not the 88/92/100 heights or the subtitle title.
- No Figma frame for Select, Toolbar, SplitButton, ChipField, RadioGroup, Chip, Progress tones, Spinner, ScrollArea, ResizablePanes, Collapsible. They are built from the field box, the Button and the rules; judged by eye against the Vale stone frames (the Composer and the attachment chip).

## 7. Decisions no source states

1. **Read-only field** drops the raised fill and keeps the hairline; the value stays selectable.
2. **Disabled with a reason** (5.1b #37): a field becomes `readOnly` + `aria-disabled` (a disabled input cannot take focus); a Button uses Base UI's `focusableWhenDisabled`. The line is `type-caption` in the secondary ink (it explains, it does not warn), under the control.
3. **Error text replaces the helper** rather than sitting beside it, and is `role="alert"`.
4. **Fields at 16px on touch** (`pointer-coarse`), so iOS never zooms. The line height stays 20.
5. **Radio** is a square with an inner 8px ink square (Checkbox's box, a radio's mark), chosen in ink, never the identity colour. Its edge has its own knob (`--c-radio-edge`), as the Checkbox's.
6. **RadioRow** leads with the radio and has no selected fill (a form value, not a selection). Rule on top by default, as the other rows.
7. **Chip** text is `type-caption` as written (names, addresses, tags are never forced to caps; rules 1.3). 24 tall, as the Filter Chip.
8. **ChipField** keeps text left in the input as a value on blur; says each change in a polite status; posts a comma list under `name`.
9. **Tabs default** is a segmented control with a 2px inset and inverted-ink selection; **line** tabs are 40 tall.
10. **Toggle labels** are mono caps, like Button.
11. **Item selected under the pointer** keeps its soft fill with the wash mixed in (`color-mix`), rather than losing the fill to the plain wash.
12. **Empty `size="sm"`** (title as `subtitle`) for a pane; Figma draws only the full size.
13. **Spinner motion**: one eased turn per second (tick role, ease-move). Generic loading, so never the working ring's even turn. No new motion recipe, so no contract card.
14. **Progress `tick`** is a value in the bar's units (like `value`), drawn as a 2px ink mark 12px tall; `neutral` is ink, `warning` reads the existing `--c-progress-warning`.
15. **SplitButton** halves sit 1px apart on the surface (no divider colour); the chevron is disabled while sending.
16. **Toolbar** default size is 32 (Button S), and I added Home/End (Base UI's toolbar has arrows only).
17. **ScrollArea thumb** is the label ink (the border colour measured 1.3:1).
18. **Avatar groups** sit 4px apart: overlapping squares hid each other's letters.
19. **Select list** opens without the zoom; items are 40 tall.
20. **`dark:antialiased`** on the playground `Page` wrapper in `_primitives.tsx`, only to keep the foundations browser check's `dark:` probe alive (section 8).

## 8. Requests to other owners

| Owner | Request |
|---|---|
| **integrator** | Section 3 (index lines, then `_primitives.tsx`). Section 4 rows. Delete `packages/tokens/scripts/recipes/legacy-fields.mjs` (the classes it describes are gone; my `primitives.mjs` covers the fields, and the core measures the placeholder). That also removes its two exception rows from `contrast.mjs` SUMMARY (`legacy-fields:placeholder`, `legacy-fields:placeholder-hover`) and the docs table (tokens' files; run `--write-docs`). I edited one block in `app-frame.test.tsx` (shell's file), the "text fields on touch" test, which pins my Input/Textarea classes: it now pins `type-ui` and `pointer-coarse:text-(length:--type-body-size)`. I also edited `orientation.test.tsx` (tabs' list height `h-8` → `h-10`). |
| **styles** | `tests/foundations.spec.ts` "a box takes its nearest ground" needs a plain `dark:` rule in the compiled CSS; my restyle removed the last one from the components. Give the check its own probe (a `dark:` class on a Foundations element) and then drop `dark:antialiased` from `views/_primitives.tsx`. Optional: a `.base-ui-disable-scrollbar` rule in the stylesheet, so an app can run Base UI's `CSPProvider disableStyleElements` under a strict CSP (I worked around it in ScrollArea and Select with `no-scrollbar`). |
| **icons** | `tools/shadcn-material/overrides.json` → `toggle.tsx` still writes the primary pressed fill on a regen; the header line in `toggle.tsx` says so. Update the `to` strings to the inverted ink, or drop `toggle` from the reproducible list. |
| **overlays** | `SplitButton` composes your `DropdownMenu` as it is in this worktree; check its menu after your restyle. Your Select-list rules: I restyled `select.tsx` list as my task says (solid, rule, 2px, `bg-accent`, check); keep that or tell me what differs. `CommandItemAction` still uses Button `icon-xs` (32). |
| **data-b** | `useDisabledReason` / `FieldDisabledReason` (field.tsx) for the rows' `disabledReason` (#37), so the line and wiring match. A ToggleRow / FieldRow value slot can hold `TextField`, `NativeSelect` or a `RadioGroup`. |
| **data-a, shell** | `ListRow leading` can take `InitialTile size="s"`, `Checkbox` or `RadioGroupItem`. `PageHead actions` can take a `Toolbar`. |
| **controls / checkbox owner** | Checkbox was not in my list: a `<Label>` beside it now takes the choice look by itself, so the checkbox view is unchanged. |

## 9. Not done, or not verified

- **disabledReason** is on Button, SplitButton, TextField (text, multiline, number, search) and ChipField. **Not** on Select, NativeSelect or RadioRow: a native select cannot stay focusable and refuse a change without breaking the platform control, and Base UI's Radio has no focusable-disabled mode. Wrap those in `Field` with `FieldDisabledReason` + `aria-describedby` and `disabled` for now.
- **NativeSelect `sm` (40) has no 44px touch target**: a `<select>` draws no `::before`.
- **WebKit, Safari, Firefox, real phones, forced colours, right to left: not checked.** The multiline growth is JS on purpose for WebKit, but nobody has seen it there.
- `pnpm ds:ratchet`, the `design-detect` job and `--frozen-lockfile`: not run. No dependency was added.
- Hover, pressed and focus were checked in unit tests and by focus in two specimens (`autoFocus`), not by moving a pointer in the screenshots.
- The open Select list in the screenshots sits over the page as a positioned popup; nothing else in my views is open (SplitButton's menu is overlays' look).
- I did not read or touch other worktrees.

## 10. Questions for Sean

1. **Label as an overline everywhere a field is named** (Figma 32:48), including long labels like "A new backup password (leave empty to keep the one you have)": keep, or move long ones to the helper?
2. **Read-only fields**: no fill and a hairline (built), or the raised box with no focus border?
3. **Radio**: a square with an ink square inside (built), or a round radio as the one round control?
4. **Tabs default**: a segmented control in inverted ink (built), or retire it for the line tabs only?
5. **Spinner**: an eased turn once a second (built), or a stepped turn (8 positions, more "mechanical")?
6. **Chip text**: `caption` as written (built), or mono like a label?
