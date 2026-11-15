# Hand-off: controls (Unicron 1.0)

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-13._

**Branch** `wt/controls`, worktree `/home/user/wt/unicron-controls`, 8 commits on top of `63c875c`. Nothing pushed. Working tree clean.

```
e59ddfb Controls take the stylesheet's one focus ring, and the critical fill when invalid
923e3a6 Fit the controls' knobs and recipes to the tokens loader; keep own paints over their floors
75a95ea Add playground views for the controls
f35e087 Segmented Progress takes a real value; add the controls' knobs and contrast recipes
20e22d4 Restyle Badge, Kbd and Skeleton; pin Separator
1a5c9f9 Restyle Switch and Checkbox
16c839e Add FloatButton
edcc5b0 Restyle Button to the 2026-11 direction
```

## 1. State in one screen

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test` in my worktree | **Passes** (exit 0). 471 unit tests. Lint: 3 warnings, the same 3 as `main`. |
| Scratch merge of `wt/tokens` (`752d150`) + `wt/styles` (`856d4c9`) + `wt/controls` (`e59ddfb`) | **No conflicts.** Build, typecheck, lint and token lint pass. The contrast gate passes with my recipes (1149 gated measures in 8 modes). |
| Unit tests on that merge | **470 of 471.** The one failure is `security/crown-jewel.test.tsx`, which the tokens and styles hand-offs already name. It is not mine. |
| Browser checks on that merge (`shell.spec.ts`, `motion.spec.ts`) | **46 of 46.** Each of my 8 views mounts with no page error. |
| Looked at by eye, on that merge, in `vale / stone` and `warpcore / graphite` | Button, Float Button and Switch match the Figma pictures. See section 7 for what is still owed. |
| `pnpm ds:ratchet` | **Not run** (cannot run here). Checked by hand: my views put no `className`, `style` or spread on a system component, and use no raw control. |

The scratch merge was a throwaway clone in the scratchpad. It is deleted. I read the other worktrees and hand-offs. I changed nothing in them.

**Pictures** (temporary, they go with the session): `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/handoff/unicron/controls-shots/` holds 16 pictures from the scratch merge, 8 views in 2 modes. Icons show as letters in them, because the Carbon work is not merged yet.

## 2. What I built

All in `packages/ui/src/components/ui/`. Every component has a test file beside it.

### Button (`button.tsx`, Figma 15:478)

| Prop | Values | Notes |
|---|---|---|
| `variant` | `default`, `secondary`, `outline`, `ghost`, `destructive`, `link`, `ghost-muted`, `ghost-destructive`, `needs-you`, `needs-you-outline`, `needs-you-text` | `default` is Primary. `secondary` is the ink outline, and `outline` is the same button. `ghost` is text only with the same padding. `destructive` is the critical fill. The three `needs-you*` kinds are for the yellow only. |
| `size` | `default` (40), `sm` (32), `lg` (48), `icon` (40 square), `icon-sm` (32), `icon-lg` (48), `xs` → `sm`, `icon-xs` → `icon-sm`, `inline` | Padding 12/16, 8/12, 16/16. `inline` is still the text action inside a sentence. |
| `block` | boolean | New. Stretches to the container. |
| `loading` | boolean | New. Sets `aria-busy`, takes no press, keeps its label and its place in the tab order, shows a spinner where the icon goes. |
| `shape` | `default`, `pill` | Deprecated. `pill` is accepted and draws the 2 px radius. |
| `indicator` | as before | Unchanged. |

- The label is `type-overline` at every boxed size. A child icon draws at 16 px with an 8 px gap.
- An outlined kind draws its 1 px edge **inside** the box (`inset-ring`), not as a border. So every kind is the same width. Measured in a browser: M is 109.5 × 40 and S is 101.5 × 32 with "Review diff". Figma says 109 × 40 and 101 × 32.
- Hover and pressed: solids go to 90% and 80%. Transparent kinds take `state-hover` and `state-pressed`.
- Sizes under 44 px take `hit-area`.
- `buttonVariants` and the new `ButtonProps` type are exported. The root has `data-variant` and `data-size`.

### FloatButton (`float-button.tsx`, new, Figma 20:1690)

| Prop | Values | Notes |
|---|---|---|
| `label` | string, **required** | The accessible name and the tooltip. |
| `icon` | `IconName` | Drawn at 20 px. Or pass `children`. |
| `kind` | `neutral` (default), `primary` | Raised surface with a hairline, or the identity fill. |
| `size` | `m` (44, default), `l` (48) | `size-touch-min`, `size-control`. |
| `current` | `boolean` or `"page"` | Draws inverted ink and sets `aria-current`. `aria-pressed` draws the same. |
| `onLongPress` | `() => void` | Runs after a 500 ms hold. Movement past 10 px calls it off. The click that ends the hold is swallowed. |
| `longPressLabel` | string | What the long press does ("Quick create"). Shown in the tooltip and read as the description. |
| `disabled`, `className`, button props, `ref` | | Pass through to the button, so it can be the `render` of a menu trigger or a sheet's close. |

- No shadow. Every fill is opaque, hover and pressed too, because it floats over content.
- **Keyboard path for the long press:** Shift+Enter, and the context-menu key or a right click. The button says so with `aria-keyshortcuts="Shift+Enter"`.
- Exports: `FloatButton`, `floatButtonVariants`, `floatButtonLongPressKeys`, `FloatButtonProps`, `FloatButtonKind`, `FloatButtonSize`.

### Switch (`switch.tsx`, Figma 32:53 "Toggle")

44 × 24 track, 4 px padding, 2 px radius. A square 16 px knob with no radius. The knob travels 20 px on `--motion-fast`. On is the primary fill with an on-fill knob. Off is the raised surface with a hairline and a label-ink knob. Base UI behavior is kept. `size="sm"` is still accepted and draws the one size. It takes `hit-area`.

### Checkbox (`checkbox.tsx`)

A 16 px square on the 2 px radius. Unchecked is the raised surface with a hairline. Checked is an ink fill with the check in the ground color. A dash stands for `indeterminate`. The marks are an inline SVG, so the checkbox no longer needs the icon set. It takes `hit-area`. It is a `peer`, so a label beside it can strike a done item through.

### Badge (`badge.tsx`)

| Prop | Values |
|---|---|
| `tone` | `neutral` (default), `live`, `needs-you`, `critical`, `warning`, `success` |
| `variant` | Deprecated. `default`, `secondary`, `outline`, `ghost`, `link` draw as `neutral`. `destructive` draws as `critical`. |

Mono caps (`type-overline`), 20 px tall, 2 px radius. `neutral` and `live` are a word in a hairline box. `needs-you` is the one solid tone. `critical` is ink on the soft critical ground with a critical edge. `warning` is ink inside a warning edge. `success` is success ink on the success surface. Exports: `Badge`, `badgeVariants`, `BadgeTone`, `BadgeVariant`.

### Kbd, Separator, Skeleton

- **Kbd:** mono (`type-meta`), as typed, 20 px, hairline box, secondary ink. Inside a tooltip it takes the tooltip's ink.
- **Separator:** unchanged, byte for byte. It already is the hairline. It now has a test.
- **Skeleton:** square. `variant="row"` is two 12 px bars 20 px apart over a hairline, 76 px tall. `--c-skeleton-row-height` is now its least height, not its height.

### Progress (`progress.tsx`)

| Prop | Values | Notes |
|---|---|---|
| `variant` | `bar`, `segmented` | The bar stays. Both are square now. |
| `segments` | number, default 32 | New. Segmented only. |
| `tone` | `default`, `live`, `primary`, `budget`, `critical` | `live`, `primary` and `critical` are new. |
| `value`, `min`, `max` | as before | A segmented bar lights the share of `value` between `min` and `max`, rounded down. |

- Segmented cells are 4 px tall and 2 px apart. A lit cell is the live color by default. An empty cell is `line-rule`.
- `tone="primary"` is for a quantity that is not live (a spend, a score). `tone="critical"` is for a countdown near expiry.
- Only a default bar turns `success` when complete. A full countdown stays its color.
- The empty part of a bar is `line-rule` too, as Figma binds it.
- New export: `progressDefaultSegments`.

### Knobs, recipes, views

- **Knobs:** `packages/tokens/tokens/component/controls.json`. `--c-progress-track`, `--c-progress-live`, `--c-progress-primary`, `--c-progress-critical`, `--c-float-button-long-press-delay` (500ms), `--c-float-button-long-press-slop` (10px). It adds knobs and re-declares none. The build on my branch does not read that folder; the tokens branch does, and the merge shows them in `tokens.css`.
- **Recipes:** `packages/tokens/scripts/recipes/controls.mjs`. 77 recipes in the tokens branch's kinds, and an `exceptions` list of 16 (section 6).
- **Views:** `apps/playground/src/views/` has `button`, `float-button`, `switch`, `checkbox`, `badge`, `progress`, `skeleton`, `kbd` (with Separator). Each is a default export. The text is from the Figma frames.

## 3. `index.ts`

**I added one line to `packages/ui/src/index.ts`:** `export * from "./components/ui/float-button"`. The playground view imports `FloatButton` from `@unicron/ui`, and typecheck runs before build, so the view could not typecheck without it. Nothing else in that file changed.

Everything else new reaches the root through the `export *` lines that are already there: `ButtonProps`, `BadgeTone`, `BadgeVariant`, `progressDefaultSegments`.

## 4. Rows for `docs/03-components.md`

| Module | Exports | Family | Base |
|---|---|---|---|
| `button` | `Button` (`variant`: default, secondary = outline, ghost, destructive, link, ghost-muted, ghost-destructive, needs-you, needs-you-outline, needs-you-text; `size`: default 40, sm 32, lg 48, icon, icon-sm, icon-lg, inline; `block`; `loading`; `indicator`), `buttonVariants`, `ButtonProps` | Action | Base UI Button |
| `float-button` | `FloatButton` (`label`, `icon`, `kind`: neutral, primary; `size`: m 44, l 48; `current`; `onLongPress`, `longPressLabel`), `floatButtonVariants`, `floatButtonLongPressKeys`, `FloatButtonProps`, `FloatButtonKind`, `FloatButtonSize` | Action | Tooltip + Base UI Button |
| `switch` | `Switch` (Figma's Toggle: 44 × 24, square knob) | Form | Base UI Switch |
| `checkbox` | `Checkbox` (16 px square, ink fill, inline SVG marks, `indeterminate`) | Form | Base UI Checkbox |
| `badge` | `Badge` (`tone`: neutral, live, needs-you, critical, warning, success; `variant` deprecated), `badgeVariants`, `BadgeTone`, `BadgeVariant` | Data Display | span (useRender) |
| `kbd` | `Kbd`, `KbdGroup` | Data Display | kbd |
| `skeleton` | `Skeleton` (`variant`: default, row = two bars over a hairline), `skeletonVariants` | Feedback | div |
| `progress` | `Progress` (`variant`: bar, segmented; `segments`, default 32; `tone`: default, live, primary, budget, critical), `ProgressTrack`, `ProgressIndicator`, `ProgressLabel`, `ProgressValue`, `progressBudgetThresholds`, `progressDefaultSegments` | Feedback | Base UI Progress |

For the conventions list:

- A control never writes `outline-none`. The focus ring is the stylesheet's one rule.
- An edge on a control is `rule-box` or `inset-ring`, never a border, so it adds no size.
- A control under 44 px tall takes `hit-area`.
- On the needs-you yellow use the `needs-you*` Button kinds. They carry `on-needs-you` themselves.
- An icon-only action is a `FloatButton` with a `label`.
- A long press always has a keyboard path. On `FloatButton` it is Shift+Enter.

## 5. What breaks for the apps (for the changeset)

- **Button.** `secondary` was a grey fill and is now the ink outline. `destructive` was a tint and is now the solid critical fill. Sizes grew: `default` 32 → 40, `sm` 28 → 32, `lg` 36 → 48, `xs` 24 → 32, `icon` 32 → 40, `icon-xs` 24 → 32. Labels are mono caps. `shape="pill"` does nothing. There is no border any more, so a `border-*` class on a Button does nothing; use `inset-ring-*`.
- **Badge.** `default` is no longer a solid primary. `data-variant` became `data-tone`. `badgeVariants` now takes `{ tone, variant, className }`.
- **Progress.** `variant="segmented"` no longer cuts one cell per step of `max`. It cuts `segments` cells, 32 by default. For a checklist pass `segments={max}`.
- **Skeleton.** `variant="row"` is 76 px tall with two bars. It was one 40 px block.
- **Switch.** One size. It is 44 × 24. It was 32 × 18.
- **Checkbox.** Checked is ink. It was the primary color.

## 6. Decisions I made, and what does not match a source

**Proposals (not in Figma or the contract). Sean should see these.**

1. **FloatButton `current` is inverted ink**, as the active Filter Chip is. It is not a second primary fill. It sets `aria-current`; a toggle passes `aria-pressed` and gets the same look.
2. **The long press key is Shift+Enter**, plus the context-menu key and right click.
3. **A loading Button is not dimmed.** It is busy, not unavailable. It keeps focus (`aria-disabled`, not `disabled`), and its name stays its label.
4. **`size="inline"` is not mapped to S.** It stays a text action in the sentence's own type. A 32 px mono caps box inside a sentence would break two security components.
5. **`ghost-destructive` becomes the critical fill under the pointer.** A wash under critical ink measured Lc 58.6 on graphite, under the label floor.
6. **Washes on the yellow are 5% and 9%** of the yellow's ink. At 10% the label measured Lc 74.8, under the 75 for text on a fill.
7. **The warning Badge has no wash.** A 15% wash took body ink to Lc 85 on stone, under 90.
8. **Progress tones.** A segmented bar is the live color unless told otherwise. `tone="primary"` exists because Warpcore's spend bar and Synapse's checks bar are drawn in the identity color.
9. **Kbd uses the secondary ink**, not label ink. Label ink on a raised surface is Lc 59.5 on graphite.

**Where a source and the build differ.**

- **Checkbox.** Vale's Notes frame draws a done item as a 16 px square filled with the **primary** color and **no check**. The contract says ink with a check. I built the contract. The size (16) is from the frame.
- **An invalid Button, Switch or Checkbox** takes a 2 px inside edge in `critical-fill`, the same edge a field has (contract 5.1). That edge is 2.9:1 on the graphite page. It is in my exceptions, as the field's is in the core list.
- **Progress in `critical-fill` or `primary-fill` on graphite** measures Lc 17 to 27 against the empty part and the page. The floor for a solid is 30. Figma draws both (Lockdown's ticks, the spend and checks bars), so they are exceptions.
- **The default bar's color** is `--c-progress-fill`. The tokens branch set that to the live color. On my branch alone it is still the old value.

**The 16 exceptions** in `recipes/controls.mjs` are of two sorts. Nine are a contract state (a hover or pressed wash, a solid at 80%) over a Figma value. Seven are a pair Figma draws: the invalid edge, body ink on the soft critical ground on stone, and the four progress pairs. None is a paint I chose. The list must match the misses exactly; if a floor or a value changes, `node scripts/contrast.mjs --print-exceptions` prints the new list.

## 7. Not done, or not verified

- **Icons.** The Carbon work is not merged, so every icon in my pictures is letters. The 16 px icon in a Button and the 20 px icon in a FloatButton are checked by size only.
- **Hover, pressed and focus** were looked at once, in a throwaway mock of the theme. They were not looked at on the real merge.
- **Not checked:** Safari, Firefox, a real phone, forced colors, right to left.
- **Not run:** `pnpm ds:ratchet`, CI, the Foundations browser checks.
- **The swipe up on the create button** is not built. It is a shell gesture.
- **Other components that use Button were not restyled.** They typecheck and their tests pass. Some will look wrong until their owners reach them (section 8).
- `apps/playground/src/showcase.tsx` still draws the old segmented example. It now shows 32 cells. It is being retired.

## 8. Requests to other owners

| Owner | Request |
|---|---|
| **integrator** | Keep my one line in `index.ts`. Add the rows in section 4. I changed one assertion in `security/agent-prompt.test.tsx`: it pinned the old outline classes and now pins `inset-ring inset-ring-foreground`. The changeset notes are in section 5. |
| **icons** | **`Icon` must not carry a `size-*` class by default.** Button sizes a child icon to 16 px with `[&_svg:not([class*='size-'])]:size-4`. If the new Icon sets its 20 px with a `size-5` class, that rule skips it and Button icons stay 20 px. Width and height attributes, or `data-size`, are fine. Button renders `<Spinner />` with no props, inside an `aria-hidden` span, and tests look for `data-slot="spinner"`. FloatButton renders `<Icon name={icon} />` and sets every svg inside it to 20 px. My views and tests use only names that exist in both sets: `add`, `search`, `archive`, `close`, `edit`, `filter`, `settings`, `terminal`, `flag`. |
| **tokens** | Nothing needed. The description of `skeleton.row-height` in `component.json` is out of date: it is the row's least height now. |
| **primitives** | `Chip`'s remove button uses `size="icon-xs"`, which is 32 now. The chip is 28 tall. `CommandItemAction` uses `icon-xs` too. `ButtonGroup` removes left borders to join buttons; Button has no border now, so two outlined buttons show a double edge. `InputGroupButton` sets its own sizes by class but still gets `type-overline` and `hit-area` from Button. `Toggle` and `ToggleGroup` were not in my list. |
| **overlays** | Dialog and Sheet close buttons are `Button size="icon-sm"` with `absolute`. The contract wants `FloatButton` L there. `hit-area` sets `position: relative`, but `absolute` wins: `hit-area` sorts first in the built CSS (I compiled it). `DialogAction` still asks for `max-sm:rounded-full`. |
| **shell** | Quick create is `onLongPress` on the create `FloatButton`. Pass `longPressLabel` and `aria-haspopup="menu"`. A hold that slides off the button and lifts elsewhere is handled. |
| **data** | `ToggleRow` should make the whole row the target; the Switch alone is 24 px tall. The Needs You root needs `data-slot="needs-you"` for other controls inside it. List Row progress is `<Progress variant="segmented" value={…} max={…} />` in a box of at most 360 px. |
| **security** | The countdown is `<Progress variant="segmented" segments={30} max={30} value={secondsLeft} tone={nearExpiry ? "critical" : "default"} />`. `RiskTierBadge` uses `badgeVariants`; its call still typechecks. |

## 9. Open questions for Sean

1. Is a loading button at full strength right, or should it dim like a disabled one?
2. Is a 24 px icon button still needed, inside a chip or a command row? There is none now.
3. Should the lit ticks of a countdown near expiry be `critical-text` on graphite? `critical-fill` is hard to see there.
4. Checkbox: ink with a check (built), or the primary fill with no check (Vale's frame)?
5. Is Shift+Enter the right key for a long press?
6. Should a plain bar exist in 1.0 at all? Figma draws only the segmented one.
