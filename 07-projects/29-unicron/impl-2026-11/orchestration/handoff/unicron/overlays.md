# Hand-off: overlays (Unicron 1.0, round 2)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-13. Worktree `/home/user/wt/unicron-overlays`,
branch `wt/overlays`, 3 commits on top of `5a7b148` (the round-1 fixes tip). Nothing pushed.
Working tree clean. No changeset._

```
f5366df Playground: picture the adaptive menu first, where the window is
52a6574 Overlays: focus never starts on a close button; sizes by percent; contrast recipes; playground views
4adaaa2 Overlays: solid and square dialogs, sheets, menus, popovers, tooltips, palette and toasts; adaptive layers, ConfirmDialog, TruncatedText
```

## 1. State

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test` | **exit 0.** Lint: the same 3 warnings as before. Vitest 41 files / 589 tests (was 36 / 490). Contrast: 1289 gated measures pass in 8 modes, 261 named exceptions (unchanged: I added none). |
| Browser suite (`PW_PORT=4793 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium pnpm test:motion` in apps/playground) | **85 / 85** (75 + one "mounts" test per new view), "no glass" included. |
| `pnpm ds:ratchet` | Not run (cannot run here). By hand: my views put no `className` or `style` on a system component and use no raw `<button>` / `<input>` (plain `div`/`span`/`label` carry the layout). |
| Screenshots | 40 in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2/overlays/`: 10 views × `warpcore / graphite`, `vale / stone` × 1440x900, 390x844. Compared by eye with `shots/unicron/sheet-header.png`, `float-button.png`, the contact sheet, and the drawn layers on the app pages (`shots/lockdown/desktop-05`, `-09`, `mobile-11`, `shots/vale/desktop-02`, `mobile-05`, `states-03`). |

## 2. What I built (all in `packages/ui/src/components/ui/`, each with a test file)

Every overlay is solid and square: `bg-surface-raised`, a 1px rule (`rule-box` / `rule-t` …), the
2px corner (`rounded`), no blur, no shadow, no zoom; the dims are `scrim-dialog`, `scrim-sheet`,
`scrim-menu`. Every layer takes `container` (its portal's parent: a shadow root, an extension
frame, or the playground's Stage).

### Dialog (`dialog.tsx`)
| Part / prop | What |
|---|---|
| `DialogContent` `size` | `question` 480, `review` 560, `form` 640 (**default**), `compose` 720, `viewer` 960, `full` (window less the margin both ways). Each is a min/max knob pair (`--c-dialog-<size>-min-width`/`-max-width`), both the drawn width by default; capped at the screen less `--c-dialog-margin` (24) a side at every width (SNA5). Old names map: `xs`,`sm`→question, `md`→review, `lg`→form, `xl`→compose, `2xl`→viewer (`dialogSizeName()`). `data-size` carries the resolved name. |
| `showCloseButton`, `closeLabel` | Close = neutral `FloatButton` **M** (44), `close` glyph, at top 20 / right 16; last in the tab order. |
| `beforeContent`, `container`, `initialFocus` | As before; default focus = first control in the content, else the popup, never the close (touch: Base UI's popup focus). |
| `DialogHeader` | Column: `DialogOverline` (overline, label ink) over `DialogTitle` (`type-lead`), gap 4; keeps 48px clear of the close. |
| `DialogOverline` (new), `DialogBody` (new, gap 16), `DialogDescription` (`type-body`, secondary ink) | |
| `DialogFooter` / `DialogActions` | Actions at the right, 16 apart, no fill, no rule (as drawn). `sticky`: opaque, edge to edge, a hairline above, buttons where an unpinned footer's are. |
| `DialogAction` | `kind` confirm (primary) / cancel (secondary) / destructive (ghost-destructive, leads the row); **words at every width**; `icon` = 16px glyph before them. |
| Layout | Popup `overflow-hidden`; content scrolls in `data-slot="dialog-scroll"` (padding 24, 16 above the header, gap 24); the rule is a span drawn over the content so nothing scrolls over it. Fades only. |

### Sheet (`sheet.tsx`)
| Part / prop | What |
|---|---|
| `SheetContent` | `side`, `size` (side widths, unchanged), **`height`**: `content` (default; hugs, up to `--c-sheet-compact-height` = screen less 48) or `full` (top to bottom, clear of the status bar); `fullscreen` kept as a deprecated alias. Raised surface (see §6), rule on the page-facing edge, square. Bottom sheets draw the **grabber** (36 × 4, `--c-sheet-handle` = `line-grid-dot`, 8 from the top, `aria-hidden`). Close = neutral `FloatButton` **L** (48) at top 20 (16 on side sheets) / right 16. |
| `AdaptiveSheetContent` | Same two forms as before (bottom sheet below `sm`, right panel from `sm`), its grabber drags to dismiss (120px or 30%), `height`, close moved from the floating bottom-right to the header's top right (Figma). `className` still styles the scroll area. |
| `SheetHeader` | Figma 25: 48 tall column (overline over a lead title), 16 in, 76 clear of the close (`pr-19`), more with `SheetHeaderActions`. |
| `SheetOverline`, `SheetBody` (new; px 16, scrolls), `SheetFooter` (right on side sheets; buttons share the width on a bottom sheet), `SheetHeaderActions` (beside the 48 close) | |

### Popover (`popover.tsx`)
`PopoverContent` (+ `scrim` = menu scrim, `container`; p 16, gap 16, width knob 20rem; focus starts on the first control, never the header's close). **`PopoverHeader`** (`overline`, `title`, `showCloseButton` default true, `closeLabel`, or children): row of overline + `type-subtitle` title (16 + 28 = 44) beside a `FloatButton` M. `PopoverTitle` subtitle role, `PopoverDescription` caption, secondary ink.

### DropdownMenu (`dropdown-menu.tsx`)
Panel: raised, rule, p 8, rows 4 apart (Vale/Lockdown States 03). `DropdownMenuContent` gains `scrim` (menu scrim, quick create) and `container`. Rows (`Item`, `CheckboxItem`, `RadioItem`, `SubTrigger`): `type-ui`, 36 tall (44 on a coarse pointer), 10 in, 20px glyph 10 from the words, highlight `bg-accent`, destructive in `critical-text`, checks 16px at the end. `DropdownMenuLabel`: overline, label ink, flush with the panel padding (as drawn). `DropdownMenuShortcut` renders a `Kbd`. `DropdownMenuSeparator`: hairline edge to edge.

### Tooltip (`tooltip.tsx`)
`bg-text-body text-surface-ground`, `type-caption`, 2px corner, px 8 / py 4, no arrow, fades in place, wraps at `--c-tooltip-max-width` (20rem). `TooltipContent` takes `container`.

### Command (`command.tsx`)
`CommandInput` is the Text Field box (raised, `rule-box`, 48 tall, search glyph, `focus-within:rule-box-emphasis`, no outer ring). Group headings: overline, label ink. Rows as menu rows on `data-selected:bg-accent`; `CommandShortcut` renders a `Kbd`; a row with a `CommandItemAction` stays 36. `CommandDialog`: default size **form**, takes `container`, focuses its own field (was the first `[cmdk-input]` on the page).

### Toaster (`sonner.tsx`)
`Toaster`: bottom-left; offset `var(--frame-toast-left, var(--c-toaster-offset))` / `var(--frame-toast-bottom, …)` (phone: `--c-toaster-offset-compact`); width `--c-toaster-width` (360); `visibleToasts` 3, `expand`; gap read once from `--c-toaster-gap` (8). `toastOptions.unstyled`: the look is ours (raised, rule, 2px; title `type-ui-emphasis`; description caption, secondary ink; glyph in body ink, critical only for an error). New **`toast(title, { description, action: { label, onClick }, takeFocus, returnFocus, tone, duration, … })`** plus `.success/.info/.warning/.error/.dismiss`: one action (a ghost Button that runs and dismisses), 4 s plain / 6 s with an action (`toastDurations`), `takeFocus` moves focus to the action and hands it back (to `returnFocus` or what had it) when the toast leaves. Exports `toastDurations`, `toasterVisibleToasts`, `ToastAction`, `ToastOptions`.

### New files
| File | Exports | What |
|---|---|---|
| `truncated-text.tsx` | `TruncatedText` (`children: string`, `lines`, `cut` end / middle, `side`, `render`), `middleCut()`, `TRUNCATION_MARK`, types | One line with an ellipsis (or a clamp at `lines`, or a middle cut measured on a canvas in the element's own font). Only when cut: tab stop + Tooltip on hover and focus, aligned to the start of the line. Middle cut draws the cut `aria-hidden` and reads the whole text (`sr-only`). Re-measures on resize and after fonts load. |
| `adaptive.tsx` | `AdaptiveDialog`, `AdaptiveMenu` + `AdaptiveMenuItem` / `Group` / `Separator` / `RadioGroup` / `RadioItem` / `CheckboxItem`, `AdaptivePopover`, `useAdaptiveSheet()`, `useLayerOpen()`, types | Desktop form or a bottom sheet with the Sheet Header, by `useViewport().widthClass === "compact"`; `presentation` `auto` / `desktop` / `sheet`. Dialog: `overline`, `title`, `description`, `footer`, `size`, `height`, `trigger`. Menu on a phone: rows as buttons (radio/checkbox roles with `aria-checked`, picked = `primary-soft`), arrow keys / Home / End move between them, picking closes. Popover: `PopoverHeader` / `SheetHeader`. |
| `confirm-dialog.tsx` | `ConfirmDialog` | `overline`, `title` (the question), `description` (one line), `confirmLabel` (the verb), `cancelLabel`, `tone` default/destructive, `confirmIcon`, `onConfirm` (a promise keeps it open and busy; a rejection keeps it open), `onCancel`, `confirmDisabled`, `error` (one critical line), `children` (more for the body), `presentation`, `size` (question). **Focus starts on Cancel.** Built on `AdaptiveDialog`. |

### Knobs, recipes, views
- `packages/tokens/tokens/component/overlays.json`: `dialog.padding` 1.5rem (re-declared, was 1rem), `dialog.padding-top` 1rem, `dialog.margin` 1.5rem, `dialog.{question,review,form,compose,viewer}.{min,max}-width`; `sheet.handle` `{line-grid-dot}` (re-declared), `sheet.compact-height` `calc(100% - 3rem)` (re-declared, was 75dvh); `popover.width` 20rem (re-declared, was 18rem); `tooltip.max-width`; `toaster.{width,offset,offset-compact,gap}`. The build prints the four re-declare notes.
- `packages/tokens/scripts/recipes/overlays.mjs`: 14 recipes, no exceptions. The pairs the core already measures (label and critical ink on raised, body on `accent`, critical on `accent`, body on `primary-soft`, the field's focus border) are named in its header, not measured twice.
- Views: `dialog`, `sheet`, `popover`, `dropdown-menu`, `tooltip`, `command`, `toaster`, `truncated-text`, `adaptive`, `confirm-dialog`, and `_stage.tsx` (shared): a Stage is a box with `transform` so open layers portalled into it (`container`) sit in it, scrim and all.

## 3. Exports to add to `packages/ui/src/index.ts`

```ts
export * from "./components/ui/adaptive"
export * from "./components/ui/confirm-dialog"
export * from "./components/ui/truncated-text"
```

**Until then the root reaches them through re-exports I added at the end of `dialog.tsx`** (the
adaptive layers, `useAdaptiveSheet`, `ConfirmDialog`) **and `tooltip.tsx`** (`TruncatedText`,
`middleCut`, `TRUNCATION_MARK`). Reason: the playground typechecks against the root before
`pnpm build` (CI order), so views could not import new modules otherwise, and I may not edit
`index.ts`. Duplicate star exports of the same binding are legal (checked with `tsc`). After you
add the three lines, delete those two re-export blocks or keep them; both work. Everything else
new (DialogBody, DialogOverline, dialogSizeName, SheetBody, SheetOverline, toast, …) reaches the
root through the existing `export *` lines.

## 4. Rows for `docs/03-components.md`

| Module | Exports | Family | Base |
|---|---|---|---|
| `dialog` | `Dialog`, `DialogTrigger`, `DialogContent` (`size`: question 480, review 560, form 640 default, compose 720, viewer 960, full; `showCloseButton`, `closeLabel`, `container`, `beforeContent`), `DialogHeader`, `DialogOverline`, `DialogTitle`, `DialogDescription`, `DialogBody`, `DialogFooter` (`sticky`), `DialogActions`, `DialogAction` (`kind`, `icon`), `DialogClose`, `DialogOverlay`, `DialogPortal`, `dialogSizeName`, `DialogSize` | Overlay | Base UI Dialog |
| `sheet` | `Sheet`, `SheetTrigger`, `SheetContent` (`side`, `size`, `height` content/full, `container`), `AdaptiveSheetContent` (`wide`, `height`), `SheetHeader`, `SheetOverline`, `SheetTitle`, `SheetDescription`, `SheetBody`, `SheetFooter` (`sticky`), `SheetHeaderActions`, `SheetClose`, `SheetHeight` | Overlay | Base UI Dialog |
| `adaptive` | `AdaptiveDialog`, `AdaptiveMenu`, `AdaptiveMenuItem`, `AdaptiveMenuGroup`, `AdaptiveMenuSeparator`, `AdaptiveMenuRadioGroup`, `AdaptiveMenuRadioItem`, `AdaptiveMenuCheckboxItem`, `AdaptivePopover`, `useAdaptiveSheet`, `useLayerOpen` (`presentation` auto/desktop/sheet) | Overlay | Dialog, DropdownMenu, Popover, Sheet + `useViewport` |
| `confirm-dialog` | `ConfirmDialog` (focus on Cancel; the yes repeats the verb; `tone`, `onConfirm` promise, `error`, children) | Overlay | AdaptiveDialog |
| `popover` | `Popover`, `PopoverTrigger`, `PopoverContent` (`scrim`, `container`), `PopoverHeader` (`overline`, `title`, close), `PopoverTitle`, `PopoverDescription`, `PopoverClose` | Overlay | Base UI Popover |
| `dropdown-menu` | as before + `DropdownMenuContent` `scrim`, `container`; `DropdownMenuShortcut` draws a `Kbd` | Navigation | Base UI Menu |
| `tooltip` | `Tooltip`, `TooltipTrigger`, `TooltipContent` (`container`), `TooltipProvider` | Overlay | Base UI Tooltip |
| `truncated-text` | `TruncatedText` (`lines`, `cut` end/middle, `side`, `render`), `middleCut`, `TRUNCATION_MARK` | Data Display | Tooltip |
| `command` | as before; `CommandDialog` `size` default form, `container` | Overlay | cmdk + Dialog |
| `sonner` | `Toaster`, `toast` (`action`, `takeFocus`, `returnFocus`, `tone`), `toastDurations`, `toasterVisibleToasts` | Feedback | sonner |

For the conventions list: every overlay is `surface-raised` + 1px rule + 2px corner, no blur, no
shadow; scrims only through `scrim-*`. A layer's close is a FloatButton (M in a dialog and a
popover, L in a sheet), read last, never focused first. Phone layers come from `Adaptive*`, not
from media queries in apps. One action per toast, through `toast()`.

## 5. What breaks for the apps (changeset notes)

- **Dialog**: default size `sm` (384–448) → **form** (640); old names map to wider sizes (`sm` → 480). Padding 16 → 24 (16 above the header); footer has no muted fill and no top border. `DialogAction` keeps its words at every width (the phone icon buttons are gone; Lockdown's `LabelledActions` and `dialog-actions.css` can go, its review R1); `destructive` no longer tints on phones. Title is `type-lead` (was 16 medium). The close is a 44 FloatButton, not a 32 ghost button; it has a tooltip.
- **Sheet**: raised surface, square, rule instead of shadow; bottom sheets always draw a grabber; `SheetContent` gap 16 → 8, `SheetHeader` padding changed (no `p-4`; use `SheetBody` for the 16 sides); `SheetFooter` lost `sm:flex-row` (it is a row everywhere). `AdaptiveSheetContent` on a phone hugs its content (was a fixed 75dvh) and its close moved from the floating bottom-right to the top right. `[&>[data-slot=sheet-header]]` selectors on the popup no longer apply (children sit in a `contents` wrapper).
- **Popover**: width 18rem → 20rem, padding 10 → 16; `PopoverHeader` now draws a close button by default (`showCloseButton={false}` to drop it).
- **DropdownMenu**: rows 28 → 36 (44 on touch), `type-ui` (15) instead of 14, 20px glyphs (were 16), panel padding 4 → 8; labels are overlines; the frosted glass of 2026-10-15 is gone (already solid since U1).
- **Tooltip**: no arrow; caption role.
- **Command**: the input is a 48px field box; rows 36; `CommandDialog` default width 640.
- **Toaster**: bottom-left (was sonner's bottom-right), three at most, expanded column; toasts are unstyled sonner + our classes. Apps should import `toast` from `@unicron/ui` to get the times and the one-action rule; `toast` from `sonner` still works but takes 4 s for everything and allows a second button.
- **Knob values**: `--c-dialog-padding` 1rem → 1.5rem; `--c-popover-width` 18rem → 20rem; `--c-sheet-compact-height` 75dvh → `calc(100% - 3rem)`; `--c-sheet-handle` is `line-grid-dot`.

## 6. Where I followed Figma over the contract or the task text (conflicts)

1. **Dialog close is FloatButton M (44), not L.** The task says "size l". Every drawn desktop dialog (Lockdown D05, D09; Vale D02, D08) uses `Float Button Neutral M`; Sheet Header uses L. Contract §0: Figma wins a drawn value.
2. **Sheets are `surface-raised`, not `surface-ground`.** Contract 5.1 and the task say ground. Figma's sheets are raised: I sampled the PNGs (Lockdown mobile 11 `#1F2320` = lockdown/graphite raised; Vale mobile 05 `#F4F9FC` = vale/stone raised), and app-lockdown.md lists "Phone sheet: surface/raised". The top edge is a 1px `line-rule` (sampled at y 388).
3. **Dialog header metrics** are measured from the PNGs, not written anywhere: overline 16 from the top, 4 between overline and title, close 20 from the top and 16 from the right, 24 sides and bottom, 24 between header, body and footer, 16 between buttons.

## 7. Decisions no source states

1. Dialog size ranges: min = max = the named width by default (a real range would let any sentence push a `question` to its max, since `w-max` reads the unwrapped sentence). An app widens a size by raising its `-max-width`.
2. `full` = the window less 24 on every side, not edge to edge.
3. Heights and caps use `%` of the fixed box's containing block, not `100dvh` (dvh runs past a home-screen app's real height, which `useViewport` already works around).
4. Focus: a layer starts on its first control, else itself; never the close (focusing it showed its tooltip). Touch keeps Base UI's popup focus (no keyboard springs up).
5. The grabber shows on every bottom sheet (Figma draws it in the Sheet Header) but only `AdaptiveSheetContent` drags ("drag to dismiss only where it already exists"). A plain bottom `SheetContent` shows a grabber that does not drag.
6. Popover title is `type-subtitle` (a dialog's is lead): 16 + 28 = 44, the FloatButton M beside it.
7. Menu row text is body ink (Figma's quick create draws Nav Items, whose default label is secondary ink); labels flush with the panel padding, as drawn.
8. Toasts: an expanded column of three, not sonner's pile; glyphs 20px; the action is a ghost Button S; `toast.error` is the only tone with colour.
9. TruncatedText: the full text opens at the start of the line, not "at the pointer's spot" (SNA3); no touch path (tooltips do not open on touch).
10. AdaptiveMenu on a phone uses buttons with `radio`/`checkbox` roles in a group, not `role="menu"` (a sheet of rows, Lockdown 3.5), with arrow keys between rows.
11. `CommandDialog` default is `form` (Warpcore 4.0 names the command menu a form-size layer).

## 8. Requests to other owners

| Owner | Request |
|---|---|
| **integrator** | Add the three `index.ts` lines (§3). Delete from `component.json`, now unused: `dialog.xs/sm/md/lg/xl/2xl.*` (twelve knobs), `sheet.close-size`, `sheet.compact-radius`; and the four knobs my file re-declares (`dialog.padding`, `sheet.handle`, `sheet.compact-height`, `popover.width`) once you take mine. `docs/03-components.md` "Dialog widths" rule (the `xs` rule) is obsolete. |
| **docs** | `docs/04-patterns.md` / DESIGN.md: the frosted-menu decision of 2026-10-15 is reversed by the 2026-11 direction (menus, selects and popovers are solid, no glass anywhere). Add the conventions in §4. |
| **shell-frame** | Set `--frame-toast-left` and `--frame-toast-bottom` on the frame root (or `:root`) per width class: desktop = the content column's left edge and its bottom gutter; phone = 16 and the bottom row plus its gap (the status-strip slot, Vale NA6 / Lockdown LA4 / Warpcore NA7 / Synapse SNA8). The Toaster reads them; nothing else is needed. If `useViewport` moves `compact` to under 600 (contract 5.2), `AdaptiveSheetContent` still switches at Tailwind's `sm` (640): tell me or align the two. |
| **primitives** | `Select`'s list (5.1a lists it under overlays, but `select.tsx` is not in my files) should take the menu look: p 8, rows 36 `type-ui`, `bg-accent` highlight, overline labels. Dialog and sheet forms will look right only with the new `TextField` (they show the legacy Input today, labels in sans, 32 tall). |
| **data-a / data-b** | A Field Row and Nav Item inside sheets and dialogs are drawn by the apps' Figma (Lockdown 11, Vale 05); my views mock them with plain markup. `AdaptiveMenuItem` has no `count` or `current` (Vale's folder sheet shows `012` and a selected Inbox): if NavItem is the right part there, an `AdaptiveMenu` could take NavItems as children on a phone. |
| **tokens** | None needed. If the contrast SUMMARY ever groups by area, my file has no exceptions. |

## 9. Not done, or not verified

- **Not checked:** WebKit/Safari (the Mac apps' WKWebView), Firefox, a real phone, forced colors, RTL, screen readers (roles and names are unit-tested only).
- The Toaster's frame variables are not set by any frame yet; the toaster view sets them by hand.
- TruncatedText's middle cut needs a canvas; without one (SSR, jsdom) it falls back to an end cut and still reports being cut.
- Toast "focus hand-back" relies on React unmount timing after sonner's exit; unit-tested in jsdom, looked at in Chromium only through the view.
- Lockdown's web build strips sonner's injected `<style>` (`sonnerWithoutInlineStyle()`); I kept sonner's version and import as they were, and the toasts' look no longer needs sonner's styled CSS (`unstyled`), but placement and motion still come from sonner's stylesheet, so that build must load `sonner/dist/styles.css` as a file. Not verified against Lockdown.
- Multiple open modal layers in one playground page (the Stages) work for pictures; the playground is not a model for app code there.
- Synapse's peek (non-modal sheet over the right 648) is shell-frame's; `Sheet modal={false}` + `backdrop={false}` still works for it.
- `pnpm ds:ratchet`, `--frozen-lockfile`: not run. No dependency changes.

## 10. What still differs from Figma, and why

- Fields in dialogs and sheets are the legacy Input (sans label, 32 tall), not Figma's Text Field (mono caps label, 48): the primitives area builds TextField this round.
- The review dialog's Field Rows, the Vale folder sheet's Nav Items and counts, and the quick-create menu's 240 width are app content or other areas' parts; my views mock or omit them.
- The quick-create scrim covers the bottom row except the create button in Figma; that layering is the shell's (the create FloatButton above the scrim).

## 11. Questions for Sean

1. Dialog close: M (as every drawn dialog) or L (as the task text said)?
2. Sheets: raised (as drawn) or ground (as the contract says)?
3. Should a plain bottom sheet's grabber drag too, or hide when it cannot?
4. Dialog sizes: exact by default (built), or ranges around the named widths?
5. Toasts: an expanded column of three (built) or sonner's stacked pile?
