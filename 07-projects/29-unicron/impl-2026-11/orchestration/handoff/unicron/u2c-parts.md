# Hand-off: u2c-parts (Unicron 1.0, round 2 late additions, lane c-parts: C10 to C20)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Worktree `/home/user/wt/unicron-overlays`,
branch `wt/overlays`, 2 commits on top of `e03fa03` (the merged round 2). Nothing pushed. Working tree
clean. No changeset. I touched only the files the task lists (plus their tests, views and the
overlays knob file); `index.ts` needed no line (every module was already `export *`)._

```
b35f772 Playground: the late round-2 parts in their views; a fill-only row centres its overflow button
74e409d Late round-2 parts (5.1c C10-C20): dialog fits the window, ConfirmDialog body, overflow menus, compact NeedsYou
```

## 1. State

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test` | **exit 0.** Lint: the same 2 old warnings (`run-trace.tsx:97`, `agent-prompt.tsx:343`, both `set-state-in-effect`, both pre-existing). Token lint: 285 tier-2/3 tokens (2 new knobs). Contrast unchanged: 2844 gated measures pass in 8 modes, 330 named exceptions, 424 report-only (I added no recipe and no exception; section 6). Vitest **100 files / 1261 tests** (was 1165; +96, all additions; no test deleted, skipped or weakened; no existing assertion changed). |
| Browser suite (`PW_PORT=34809 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium npx playwright test`, apps/playground) | **182 / 182.** Port 34809 was free (checked with a connect) before the run; the config started its own `vite preview` there from this checkout and stopped it. |
| Screenshots | **70** in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2/u2c-parts/`: 52 with `shots.mjs` (13 views × `warpcore-graphite`, `vale-stone` × 1440x900 and 390x844) and 18 state pictures (`states__*`, real pointer and keyboard, my script `scratchpad/cparts-states.mjs`). Every preview server I started was stopped; I killed one orphan of mine (pid 26562, cwd this checkout) and nothing else. |
| `pnpm ds:ratchet` | Not runnable here. By reading: my view edits put no `className` or spread on a system component and use no raw `button` / `input` (layout on plain `div`/`label`). The Table views keep data-a's existing `containerClassName` prop (see request 8.6). |

## 2. What I built (props)

All in `packages/ui/src/components/ui/` unless named. Tests beside each.

### C10 Dialog fits the window (`dialog.tsx`)
- `DialogContent`: every size is still capped at the space less `--c-dialog-margin` (24) a side; now, **below a size's own width it draws `full`**: when the space it opens in, less 48, is narrower than `--c-dialog-<size>-min-width`, `data-size="full"` (whole space less the margin, both ways) and `data-size-asked="<size>"` keeps the name. The space is the portal's `container` when it is an element of its own (an extension frame, the playground's stage), else the window. Re-measured on window resize and on the container's ResizeObserver. Without the knobs (no stylesheet) it keeps its size.
- `DialogContent` now forwards `ref` (merged with its own).
- New `notice` slot (see C19).
- Tests: the cap at 1440 / 1008 / 1007 / 800 / 688 / 687 / 600 / 528 / 527 for viewer, form and question; resize both ways; container width; no knobs; ref.

### C11 ConfirmDialog body (`confirm-dialog.tsx`)
- New `disabledReason`: with `confirmDisabled`, a visible line at the foot of the body, end-aligned (right over the yes), tied to the yes by `aria-describedby`; the yes stays in the tab order (`aria-disabled`) and a press does nothing. It goes when the yes is armed.
- New parts `ConfirmDialogConsequences` (a `ul`) and `ConfirmDialogConsequence` (`icon`, children: a decorative 20px glyph in secondary ink and one sentence in the body role, 12 apart).
- `children` documented for RadioRows, consequences, a Checkbox, an arming Text Field. Size stays `question` (480). **Focus still starts on Cancel**; the yes repeats the verb.
- New `notice` (C19).
- Tests: RadioRows (series delete), consequences list, Checkbox, the arming field (aria-disabled, described, Tab reaches it, a near miss stays off, `reset` arms, then it confirms), reason placement, notice.

### C12 Banner compact (`banner.tsx`)
The compact paragraph (and the default body) gain `wrap-break-word`: the text wraps between words, a long unbroken token (an error code, an address) breaks inside itself instead of running out of the box; still no clamp, ellipsis or hidden overflow. Tests pin it.

### C13 FilterChip kinds (`filter-chip.tsx`)
- `kind`: `toggle` (default, unchanged), `trigger` (trailing 16px `chevron--down`, `aria-haspopup="dialog"` unless the layer's trigger sets its own, the pressed wash while `aria-expanded`), `button` (a plain action). Neither of the last two has an on look, `aria-pressed` or a radio role, and a `FilterChipGroup` does not count them (put them beside a group or in its `action`).
- `FilterChip` now merges a forwarded `ref` with its own, so it works as `render` of `PopoverTrigger` / `DropdownMenuTrigger`.
- Exports `FilterChipKind`.

### C14 ArtifactCard writing (`artifact-card.tsx`, chat's file)
`state`: `ready` (default) | `writing`. Writing: a working `StatusOrb` (xs) before the meta and the meta in `text-secondary-live`; the orb is `aria-hidden` when the meta says it ("HTML // writing"), else its name ("Working") is the meta. The card still opens. `data-state` on the root. Exports `ArtifactCardState`.

### C15 AgentPrompt (`security/agent-prompt.tsx`, chat's file)
- **Keys by meaning** (`agentPromptKeys(options, kind, safeId)`, exported): an option's own `key` wins, digits included (`"3"` = Always wherever it sits); yes/no kinds give N to the safe option and Y to the first other; **only an option left with no key answers to its place (1 to 9), and never to a digit another option claims.** The Kbd hint shows that key.
- `layout`: `adaptive` (default: in place on a wider screen, an Answer button and a bottom sheet on a phone, as before) | `inline` (in place at every width, no Answer button, no sheet). Inline on a phone the safe answer takes focus on arrival (a reply's field does not, so no keyboard springs up). `data-layout` on the root says which (`sheet` or `inline`). Exports `AgentPromptPlacement`.
- Every existing AgentPrompt test passes unchanged.

### C16 Table (`table.tsx`, data-a's file; selection and sticky header were built early by data-a)
- `Table selectable`: the table is a `grid`; body rows say `aria-selected` (true / false); one Tab stop (the chosen row, else the last focused, else the first); ↑ ↓ Home End move between rows without choosing; Enter or Space press the row (its `onClick` chooses); a control inside a cell keeps its own keys. Rows take `cursor-pointer`, the hover / pressed washes over the fill, and an inset 2px focus ring (`outline-offset: -2px` on the `tr`).
- `stickyHeader` unchanged (heads sticky on the ground, `z-10`, `rule-b`).
- `TableRow` forwards `ref`. Tests: grid and states, Tab stop, press, keyboard, controls in cells, washes and ring, sticky heads, a plain table stays a table.

### C17 TruncatedText at the pointer (`truncated-text.tsx`)
- Opened by the pointer: the full text sits at the spot where the pointer was when it opened (the last pointer position before the hover delay ended), its start at the pointer, on `side` (top by default) 4px clear, and **stays put** while the pointer moves over the text. Opened by keyboard focus: from the element, start-aligned. A touch never anchors at a finger.
- Wraps between `--c-truncated-text-min-width` (12rem) and `--c-truncated-text-max-width` (22rem), never wider than the positioner's `--available-width`; `text-start`; the Tooltip's look (inverted ink, caption, 2px corner). Built on Base UI's Tooltip parts directly (`tooltip.tsx` is not in my files; request 8.1). The positioner carries `data-anchor="pointer" | "element"`.
- Still a tab stop and read whole only when cut.

### C18 Overflow menus
- `adaptive.tsx`: **`OverflowMenu`** (`label` = the button's name and the menu's title, `children` = AdaptiveMenu rows, `disabled`, `trigger` to draw another button, plus `AdaptiveMenu`'s `presentation`, `side`, `align`, `width`, `height`, `container`, `open`/`onOpenChange`): a ghost icon Button S with `overflow-menu--horizontal`, `data-overflow-menu`, always shown; a menu on a desktop, a sheet on a phone. Helpers `overflowMenuLabel(subject)` ("More actions for Password") and `textOfNode(node)`.
- `field-row.tsx`: **`FieldRowOverflow`** (OverflowMenu drawn as a `FieldRowAction` S, flush with the row's end, no added height) and `FieldRow` props **`menu`** and **`menuLabel`** (default "More actions for {label}"). The ⋯ comes after `action`. In a row disabled with a reason the text actions are off but the ⋯ stays usable.
- `security/secret-field.tsx`: read and fill-only fields take **`menu`** / **`menuLabel`**; the ⋯ comes after Show / Copy (and the `children` slot). **`SecretFieldMenuItem`** `action="copy" | "reveal"` (optional words) runs the field's own handlers: copy = the field's timed copy (gate, bytes zeroed, countdown "Clears in 30 s", conditional clear, "Cleared"); reveal = the field's tap reveal (gate, lifetime, one revealed field per document, hide). A field that reveals only while held has **no** Show row (Hold to show stays on the row; a menu row cannot be held). Copy and Show rows draw nothing on a locked field, one showing an error, or a fill-only field. Used outside a field's menu it throws.
- `security/code-display.tsx`: `field`, `row` and `tile` take **`menu`** / **`menuLabel`** (default "More actions for {label or issuer}"); the ⋯ sits after the seconds / counter / Show, above a row's or tile's stretched copy target (`relative z-10`); `compact` draws none. **`CodeDisplayMenuItem`** `action="copy" | "reveal"`: copy = the code's own copy (crown-jewel use proof, the next code in the last seconds, countdown, `clipboardHolds` / `onClipboardClear`); reveal = Show for one period, drawn only while concealed. The root's click now ignores presses from its portalled menu and on the ⋯, so a menu row never reveals a concealed code by bubbling.
- **No existing security test changed** (all 4 security test files only gained tests). New tests pin: copy row → host copy, zeroed bytes, countdown, clear; gate refuses → nothing copied; hold → no Show row; tap Show / Hide / lifetime; gated Show runs the gate before the fetch; one revealed field holds; app rows never reach the secret; locked and fill-only rows; CodeDisplay copy, next code, crown-jewel proof, concealed reveal and no bubbling.

### C19 NeedsYou compact (`needs-you.tsx`)
- `size`: `default` (the block, unchanged) | `compact`: one 48px line (`h-control`, 16 in, 8 at the end), the title (overline, one line, cut with an ellipsis, read whole, `// +n` as before) and one solid action (pass `Button variant="needs-you" size="sm"`). No body, text actions or children. Region named by its title; its own polite announcer.
- **One yellow shape:** while any compact line shows, every full block in the same scope gets `data-covered`, `aria-hidden` and `visibility: hidden` (it keeps its space, so nothing moves when the layer closes). The scope is a small store reached through React context; its default is the whole document, so **no app code** is needed. `NeedsYouProvider` makes a separate scope (a gallery, a test). `useNeedsYouCompactShowing()` exported.
- **`notice`** slot on `DialogContent`, `SheetContent` (all sides), `AdaptiveDialog` and `ConfirmDialog`: a line across the very top of the layer that does not scroll; the close button (and `SheetHeaderActions`) move down 48 under it.

### C20 Prose response strong (`prose.tsx`, chat's file)
No code change was needed: `strong`, `b`, `h4`–`h6` take only `var(--type-body-strong-weight)` and inherit the response role's 17/28. New tests compile the rule with Tailwind and check it sets no size or leading, and that `type.json` still holds 23 roles with no "response strong". The Figma parity test is untouched.

### Knobs (`packages/tokens/tokens/component/overlays.json`)
`truncated-text.min-width` 12rem, `truncated-text.max-width` 22rem (Synapse's own hovercard values). The tooltip knob's description no longer claims TruncatedText.

## 3. Exports for `packages/ui/src/index.ts`

**None to add.** Every module is already exported with `export *`, so these reach the root:
`OverflowMenu`, `OverflowMenuProps`, `overflowMenuLabel`, `textOfNode` (adaptive) · `FieldRowOverflow` (field-row) ·
`ConfirmDialogConsequences`, `ConfirmDialogConsequence` (confirm-dialog) · `FilterChipKind` (filter-chip) ·
`ArtifactCardState` (artifact-card) · `agentPromptKeys`, `AgentPromptPlacement` (agent-prompt) ·
`NeedsYouProvider`, `useNeedsYouCompactShowing`, `NeedsYouSize` (needs-you) ·
`SecretFieldMenuItem`, `SecretFieldMenuItemProps` (secret-field) · `CodeDisplayMenuItem`, `CodeDisplayMenuItemProps` (code-display).
`tsc` confirms no name collides. `textOfNode` is a small helper; drop it from the root if you prefer (it is exported only because adaptive's `export *` carries it).

## 4. Rows for `docs/03-components.md`

| Module | Exports (new in 5.1c) | Family | Base |
|---|---|---|---|
| `dialog` | `DialogContent` draws `full` below its size's width + 48 (`data-size-asked`); `notice`; `ref` | Overlay | Base UI Dialog |
| `sheet` | `SheetContent` `notice` | Overlay | Base UI Dialog |
| `adaptive` | `OverflowMenu` (`label`, rows, `trigger`), `overflowMenuLabel`, `textOfNode`; `AdaptiveDialog` `notice` | Overlay | AdaptiveMenu + Button |
| `confirm-dialog` | `disabledReason`, `notice`; `ConfirmDialogConsequences`, `ConfirmDialogConsequence` (`icon`) | Overlay | AdaptiveDialog |
| `truncated-text` | the full text pinned at the pointer's spot, from the element on focus; min/max width knobs | Data Display | Base UI Tooltip |
| `banner` | compact text never cut (long tokens break) | Feedback | div |
| `filter-chip` | `FilterChip` `kind` toggle / trigger / button | Form | Base UI Button |
| `artifact-card` | `state` ready / writing | Chat | button / a |
| `security/agent-prompt` | keys by meaning (`agentPromptKeys`), `layout` adaptive / inline | Agent | section |
| `table` | `Table` `selectable` (grid, one Tab stop, arrows, Enter / Space) | Data Display | table |
| `field-row` | `menu`, `menuLabel`; `FieldRowOverflow` | Data Display | div + OverflowMenu |
| `security/secret-field` | `menu`, `menuLabel`; `SecretFieldMenuItem` (`copy` / `reveal` through the field's own paths) | Security | Field Row look |
| `security/code-display` | `menu`, `menuLabel` (field, row, tile); `CodeDisplayMenuItem` | Security | segmented Progress |
| `needs-you` | `size` default / compact; `NeedsYouProvider`, `useNeedsYouCompactShowing` | Feedback | section |
| `prose` | (unchanged) response bold / h4 at the reply's size, strong weight | Content | div |

Conventions to add: "A row's actions that are not a gesture sit behind its trailing ⋯ (`OverflowMenu`, always shown); a security row's copy and show rows are `SecretFieldMenuItem` / `CodeDisplayMenuItem`, never the app's own copy." "Something that waits on the person and arrives under an open layer is the compact NeedsYou in that layer's `notice`; the page's block hides by itself."

## 5. What breaks for the apps (changeset notes)

- **Dialog**: in a window narrower than a size's width + 48 the dialog is now **full** (whole window less 24 a side, full height), not a squeezed copy of its size. A `viewer` at medium width (Synapse SNA5) is the case it was made for; a `form` (640) goes full under 688.
- **AgentPrompt keys**: digits no longer answer by place for options that have a key by meaning. With the defaults (Deny/N, Allow once/Y; Stop/N, Continue/Y) **1 and 2 now do nothing**; a choice's numbered rows still answer 1 to 9. A host that relied on "1 = first option" must give options keys.
- **NeedsYou**: a compact line anywhere in the document hides every full block in the same scope while it shows. A host that draws a compact line outside a layer (a gallery, a settings preview) wraps it in `NeedsYouProvider`.
- **TruncatedText**: its full text is no longer a `TooltipContent` (`data-slot="tooltip-content"` is gone from it; `truncated-text-full` stays); it is at least 12rem wide and at most 22rem (was the tooltip's 20rem max, no min); opened by the pointer it sits at the pointer, not at the start of the element.
- **ConfirmDialog** with `confirmDisabled` and `disabledReason`: the yes is `aria-disabled` and focusable instead of `disabled`.
- **CodeDisplay**: the root's click ignores presses that come from outside its DOM (a portalled layer) or from `[data-overflow-menu]`.
- Additive only: FilterChip `kind`, ArtifactCard `state`, Table `selectable`, the `menu` props, `notice` slots, Banner wrapping.

## 6. Decisions no source states

1. **C10 "below a size's own width"** = the space less 2 × `--c-dialog-margin` is narrower than the size's **min** width knob (the drawn width; raising the max does not change it). `full` takes the height too, as the `full` size always has. The space is the portal container when it is an element other than `body`, else the window (a dialog inside a shadow root measures the window).
2. **C11 reason line**: at the foot of the body, end-aligned, so it sits over the yes on a desktop and over the right half on a phone; Button's own under-the-button reason would have broken the footer's alignment. Consequence glyphs in secondary ink, sentences in body ink, 12 apart, a `ul`.
3. **C12**: `overflow-wrap: break-word` (breaks inside a token only when it would overflow), not `anywhere`; the layout (glyph centred, action beside) is unchanged.
4. **C13**: `aria-haspopup="dialog"` by default (the model picker is a popover); a menu trigger passes `"menu"` (Base UI's trigger does). Open = the pressed wash, not the on look. Kinds are not counted by groups. No leading-icon prop (Warpcore's Work chip draws `work`; not in C13).
5. **C14**: xs orb (12) on the 16 meta line, as ChatMessage does; the card stays pressable while writing.
6. **C15**: place-digits only for options with no key and never a claimed digit (so "one key never means two things", Warpcore U-13). Prop values `adaptive` | `inline` (the row names only `inline`).
7. **C16**: selection does not follow focus (a row opens a detail or a peek; arrows should not open one per press); Enter or Space press the row. The focus ring is an outline on the `tr`, inset.
8. **C17**: anchored at the pointer's last spot before the hover delay ends; top side by default (the pointer's arrow points down-right, so the card above never sits under it); the Tooltip's look kept (inverted ink) rather than Synapse's raised card; 12rem / 22rem from Synapse's `HOVERCARD_SURFACE`.
9. **C18**: one name pattern, "More actions for {label}", for the button and the menu's title. The ⋯ of a disabled-with-reason row stays usable (its rows may be History). A held-reveal field has no Show row. CodeDisplay's copy row is allowed while concealed because the code's own copy control is. `compact` CodeDisplay draws no ⋯ (it is a line inside a popup or a sheet that has its own row menu).
10. **C19**: hide = `visibility: hidden` + `aria-hidden` (keeps the space); scope = a module-level store reached through context (default: the document); compact action S (32) in the 48 line, 8 from the end; the line sits above the grabber in a bottom sheet and above the header in a dialog, flush with the top.

## 7. Contrast

No new recipe and no new exception. The new paints are pairs the core already measures: the writing card's meta = `live-raised` / `live-soft` (Figma-value exceptions in some modes, already reported), the compact line = the block's yellow and ink, table washes = the core hover / pressed rows, the reason line and consequences = secondary on raised, the trigger chip = the chip's off look and pressed wash (data-a).

## 8. Requests to other owners

| Owner | Request |
|---|---|
| **overlays / tooltip owner** | 8.1: let `TooltipContent` take `anchor` (and a min-width) so TruncatedText can use it instead of repeating the tooltip's look classes on Base UI's parts. |
| **foundation / icons** | Add `key` and `link--off` to the curated set (Vale T5 names them); the views use `password` and `unlink`. |
| **primitives** | `RadioRow` inside a dialog indents 16 from the body text (its own `px-4`); an `inset={false}` would line RadioRows up with the question's words. |
| **chat** | Update `docs/specs/security/agent-prompt.md` for keys by meaning and `layout`; the timed countdown announcements (Warpcore 5 and 1 min, Synapse 60/30/10 s) are still not built. |
| **data-a** | A `maxHeight` / `height` prop (or knob) on `Table` would let views bound a sticky table without `containerClassName`. |
| **security** | Hosts should move "Show large type" from `children` into `menu` (Lockdown D242). The u2 open issue stands: security still draws its own Field Row / review frame. |
| **integrator / docs** | Rows in section 4, conventions, changeset notes in section 5; no `index.ts` line needed. |
| **apps** | Lockdown: `SecretFieldMenuItem` / `CodeDisplayMenuItem` for copy and show rows, never the app's copy; compact NeedsYou in the open layer's `notice`. Warpcore: `layout="inline"` on the task screen; FilterChip `kind="trigger"` for the model chip. Synapse: `Table selectable stickyHeader` for the graph list. |

## 9. Not done, or not verified

- **Not checked:** WebKit / Safari (the Mac apps' WKWebView: `outline` on a `tr`, `visibility` on the covered block), Firefox, real phones, screen readers (roles, names and ARIA state are unit-tested; the pointer placement, menus, sheet and sticky header were checked in Chromium with real input).
- A full-height bottom sheet with a `notice` (its top pads for the status bar; the line reaches 8 into that padding): not checked on a notched phone.
- The NeedsYou scope is per copy of `@unicron/ui`; two copies (or a separate document, such as an extension popup) are separate scopes.
- `pnpm ds:ratchet`, CI, a frozen-lockfile install: not run (no dependency changed).
- Not built: FilterChip leading icon (Warpcore's Work chip), AgentPrompt timed announcements (both outside C13 / C15).

## 10. What still differs from Figma, and why

- **FilterChip trigger** (Warpcore cw-01, cw-07): Figma draws the first environment chip inverted (the on look), also while its picker is open; C13 says neither trigger nor button has an on look, so it stays off and takes the pressed wash while open.
- **NeedsYou compact**, the ⋯ menus, the arming field, the writing card, the selectable table, the pinned hover text: not drawn in Figma (new asks); they follow the parts they are made of (Needs You 15:517, Field Row 15:512, Artifact Card 44:85, Filter Chip 15:503).
- RadioRows in a dialog sit 16 in from the body text (primitives' row padding; request above).

## 11. Questions for Sean

1. Below a size's width a dialog goes **full**, height included (as built from SNA5): or full width only?
2. AgentPrompt: should 1, 2, 3 still answer by place when the options have letter keys? Built: no.
3. FilterChip trigger while its picker is open: the pressed wash (built, C13) or Figma's inverted chip?
4. Synapse's graph list: should ↑ ↓ choose the row as they move (selection follows focus)? Built: Enter / Space choose.
5. Compact NeedsYou action: S (32) in the 48 line (built) or M (40)?
6. A held-reveal SecretField has no Show row in its ⋯ (the hold stays on the row): right?
7. The pinned full text: the tooltip's inverted look (built) or Synapse's raised hovercard look?
8. Name "response strong" as a 24th type role, or keep it a weight inside Prose (built)?

## 12. Pictures

`/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2/u2c-parts/`
- Views (`shots.mjs`): `dialog`, `confirm-dialog`, `banner`, `filter-chip`, `artifact-card`, `agent-prompt`, `table`, `truncated-text`, `field-row`, `secret-field`, `code-display`, `needs-you`, `prose` × `warpcore-graphite`, `vale-stone` × `1440x900`, `390x844`.
- States: `truncated-text-pointer` and `-pointer-moved` (same spot), `table-keyboard` and `table-scrolled-keyboard` (header in view, ring on the row), `field-row-menu`, `field-row-menu-sheet` (phone), `secret-field-menu` (Show large type, Guest card, Show, Copy), `code-display-menu`, `filter-chip-trigger-open`; both modes.
