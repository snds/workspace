# Hand-off: tokens

_By Claude Fable 5.2 · Claude Code (cloud), 2026-11-13. Worktree `/home/user/wt/unicron-tokens`, branch `wt/tokens`. Four commits on top of `63c875c`: `b9200f6` (code), `bf88fa6` (docs), `4fceee0` and `752d150` (two small follow-ups). Nothing pushed. The working tree is clean._

## 1. State in one screen

- `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build` → all pass.
- `pnpm test` → the tokens package passes (build, check, Figma parity, contrast). `packages/ui` has **1 failing test of 371**. The cause is one line in a file the security agent owns (section 5, item 1). The other 370 pass on the new tokens.
- **A second ui test is flaky here, and it is not from my change.** `secret-field.test.tsx` → "clamps the clipboard timer to 10–90 seconds (no never)" failed with "mock not called 1× in time" in 2 of my 5 full runs. The machine's load average was 10 to 13 at the time (other agents building). It passed 3 of 3 run alone. It reads no token, and I changed no file in `packages/ui`. I did not look further into it.
- `pnpm -r pack --dry-run` passes. The motion browser tests pass (26 of 26) against the local Chromium.
- `pnpm ds:ratchet` was not run. It cannot run here.
- The contrast gate passes with **189 measures in 45 recipes listed as named exceptions**: reported, not gated. 99 are Figma values as Figma draws them (25 recipes). 74 are Figma values under one of the contract's states, a hover or pressed wash (17 recipes). 16 are Figma values in a role the contract defines (3 recipes). I changed no Figma value and no contract value. The full list is in section 7. Sean needs to see it.

## 2. What I built

All in `packages/tokens`, plus `docs/02-tokens.md`.

| Task | What | Where |
|---|---|---|
| 1 Theme slots | 28 slots per app (`--g-theme-graphite-*`, `--g-theme-stone-*`), exact Figma hex, with the Figma primitive id in every `$description`. Defaults (warpcore) in `global.json`. Shared `needs-you.*`, `critical.*.{graphite,stone}`, `scrim.{graphite,stone}`. The build emits `:root`, then one `[data-theme="<app>"]` block per app. | `tokens/global.json`, `tokens/themes/{warpcore,vale,lockdown,synapse}.json`, `scripts/build.mjs` |
| 2 Roles | The 21 Figma roles under their Figma names. Every shadcn and sidebar role re-pointed exactly as the alias table says. New `faint-foreground`, `state-hover`, `state-pressed`, `diff-added`, `diff-removed`. Every colour role is `--color-<role>` in `@theme inline`. `success`, `warning`, `info` keep their ramps. | `tokens/semantic.json` |
| 3 Sizes, radius, strokes, fonts | `size.control` 3rem, `size.touch-min` 2.75rem, `--spacing-control`, `--spacing-touch-min`. `radius.base` 0.125rem; every step `--radius-xs … --radius-4xl` is `var(--radius)`. `stroke.rule` 1px, `stroke.emphasis` 2px. `font.sans` and `font.mono` name Geist Variable and Geist Mono Variable. | `global.json`, `semantic.json` |
| 4 Type roles | 23 typography composites, values as figma-tokens.md §6. Output `--type-<role>-family`, `-weight`, `-size`, `-leading`, `-tracking` (size and leading in rem, tracking in em) in `dist/tokens.css`, and a grouped `type` object in `dist/tokens.json`. | `tokens/type.json`, `scripts/build.mjs` |
| 5 Tier-3 knobs | The build merges `tokens/component/*.json` with `component.json`. Added `--c-scrim-sheet` 0.5, `--c-scrim-dialog` 0.6, `--c-scrim-menu` 0.32. **The `--c-icon-*` knobs are left in place**, as told. | `scripts/build.mjs`, `tokens/component.json`, `tokens/component/README.md` |
| 6 Checks | `check.mjs`: the new layout, the slots, each alias pinned to its role, type roles, sizes, scrim, and that the file parses as CSS. `lint.mjs`: theme files, `type.json`, the component directory. | `scripts/check.mjs`, `scripts/lint.mjs` |
| 7 Contrast | Every recipe in 8 modes. New floors. Loads `scripts/recipes/*.mjs`. Named Figma exceptions. Must-differ rows. | `scripts/contrast.mjs`, `scripts/lib/*.mjs`, `scripts/recipes/README.md` |
| 8 Figma parity | A snapshot of the read-out, and a check in `pnpm test` that every built value equals it. | `scripts/figma-parity.mjs`, `scripts/figma-snapshot.mjs`, `tokens/figma/theme-2026-11.json` |
| 9 Docs | `docs/02-tokens.md` rewritten. The README and the extension example teach the new model. | `docs/02-tokens.md`, `packages/tokens/README.md`, `examples/app-extension.css` |

Also new: `scripts/syntax.mjs`. `pnpm typecheck` in tokens now walks `scripts/` and `src/`, so a new recipe file is syntax-checked without being listed.

## 3. How it was verified

- **Figma parity.** 21 roles × 8 modes plus the no-attribute defaults (210 colours), 140 source slots with their Figma ids, 23 type roles, 2 sizes, the radius, 18 spacing steps. All equal.
- **In a real browser (Chromium).** 16 nesting cases resolve to Figma's hex, for an alias (`bg-background`), a label ink, a tier-3 knob and `primary-text`. The cases: no attribute, `.dark`, `.light`, each on `<html>`; `data-theme` with and without `.dark`; a `.dark` box in a light page; a bare `data-theme` box in a dark page; a `.light` themed box in a dark page; a themed box inside another themed box. Type, size and scrim variables resolve too: overline 11/16, 0.44px tracking, weight 500; `--size-control` 48px; stone scrim `rgba(20, 22, 24, 0.64)`. The script is scratch, not checked in: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/tokens-work/cascade.mjs`. It reads `tw-out.css`, which `tw.mjs` beside it makes.
- **Tailwind.** Compiled against the built file, each of these makes a class: `h-control`, `size-control`, `min-h-control`, `min-h-touch-min`, `size-touch-min`, `bg-surface-ground`, `bg-surface-raised`, `bg-surface-scrim`, `text-text-body`, `text-text-label`, `text-text-faint`, `border-line-rule`, `bg-line-grid-dot`, `text-primary-text`, `bg-primary-soft`, `bg-primary-fill/90`, `text-secondary-live`, `bg-needs-you-fill`, `text-needs-you-on-fill`, `bg-critical-soft`, `text-critical-text`, `bg-state-hover`, `bg-state-pressed`, `bg-diff-added`, `bg-diff-removed`, `text-faint-foreground`, `text-primary-display`, and `rounded-xs` to `rounded-4xl` (all `var(--radius)`).
- **Playground.** The old-look ui builds and renders on the new tokens. I looked at it with no theme and with `data-theme` set to vale, lockdown and synapse on `<html>`. Both columns follow.
- **Mutation tests.** A changed hex, a missing slot, a default that differs from warpcore, a role on the legacy ramp, an off-grid line height, a knob in two area files, a knob reading tier 1, a recipe under its floor, an exception that now passes. Each is caught by the script meant to catch it.
- **A bug the browser found, now guarded.** My first build wrote a header comment containing `tokens/**/*.json`. The `*/` inside it ended the comment early. The browser then dropped the first `:root` block, and nothing resolved without a `data-theme`. No script noticed, because they read the file by pattern. It is fixed, and `check.mjs` now strips the comments and fails on any stray comment mark or unknown selector.

Not verified: the four apps against these tokens; `pnpm ds:ratchet`; anything on a real device.

## 4. Decisions I made that the contract does not state

1. **Every colour of tiers 2 and 3 is declared on both grounds, and both ground blocks also match `[data-theme]`.**
   Contract §1.2 says "the cascade resolves any nesting". On its own it does not. A custom property keeps the value it computed where it was declared, so `--background: var(--surface-ground)` on `:root` stays the root's colour inside a `.dark` box or a themed box. The selectors are now `:root, .light, [data-theme]` and `.dark, .dark [data-theme]:not(.light):not(.dark .light *)`. One level of ground nesting works, the same limit as ui's `dark:` variant. This also fixes an old bug: tier-3 colour knobs held light-mode values inside a nested `.dark` box, such as the playground's dark column.
2. **`warning` and `info` re-picked.** Text on a fill went from Lc 60 to 75. The old pairs measured 62 and 72. On stone: new tier-1 steps `amber.550` and `blue.550` under a white label (Lc 76.9 and 76.3). On graphite: `amber.300` and `blue.300` under a near-black label (80.4 and 81.1). Each also holds Lc 60 as an ink on the ground. `warning-foreground` and `info-foreground` now differ by ground. `success*` is unchanged.
3. **`attention-foreground`** is `amber.600` on stone and the yellow on graphite. **`attention-surface`** is `amber.50` on stone and 14% of the yellow in the ground on graphite. Attention text holds Lc 60 on every surface it is measured on (the lowest is 67.7).
4. **`--c-progress-fill` now reads `{secondary-live}`** (it was `{primary}`), as Figma draws a progress bar. The primitives agent may re-declare it.
5. **`--radius-xs` is also `var(--radius)`.** The contract names `sm` to `4xl`. Tailwind's own `xs` is 2px already; this pins it.
6. **A component area file may re-declare a knob of `component.json`.** The build prints a note. Two area files declaring the same knob is an error. Reason: the area agents were told not to edit `component.json`, so a restyle that changes an old knob has nowhere else to go.
7. **Two lint rules added.** Both are tighter, not looser. No role or knob may reference the legacy neutral ramp, except `success*`, `warning*`, `info*`. A knob's colour may not reference tier 1: `{needs-you.fill}` is the raw value, `{needs-you-fill}` is the role, and they are easy to confuse.
8. **A plain alias is not measured twice in the contrast gate.** `check.mjs` pins each shadcn name to its Figma role, and the role is measured.
9. **`text-faint` is reported, not gated.** The direction gives it no target. It measures Lc 17 to 20 on graphite and 30 to 45 on stone.
10. **Contrast output is one line per recipe, with 8 columns.** `--rows[=text]` prints the per-mode rows with the drawn hex, WCAG and APCA. `--print-exceptions` prints every miss as an entry.
11. **Fonts are quoted by the existing rule** (only names with a space). The built value is `"Geist Variable", Geist, ui-sans-serif, …`. It means the same as the contract's string.
12. **The legacy accent-ramp-as-text recipes are kept at Lc 75**, unthemed, measured once per ground.

## 5. What the integrator must do at merge

1. **`packages/ui/src/components/security/crown-jewel.test.tsx`, line 48.** It asserts `--protected: var(--g-neutral-950)`. By contract §1.4 `protected` is `{text-body}`. Change the expectation to `/^ {2}--protected: var\(--text-body\);$/m`. This is the one failing test. I did not edit ui.
2. **Recipe files from the other agents were written blind.** `contrast.mjs` in their worktrees did not load `scripts/recipes/`. Expect failures on the first merged run.
   - The loader accepts `export default [...]`, `export default ({ r, mix }) => [...]`, `export const recipes` or `RECIPES`.
   - A paint is `r(role, alpha)`, `mix(a, b, k)`, `{ role, alpha }`, or a string such as `"primary-fill/90"`.
   - `modes` takes `"light"` or `"dark"`, a ground, an app, or a mode name.
   - Old kinds `text-primary`, `text-on-tint`, `on-solid` still load. `border-control` and the `large` flag are gone.
   - Pick the kind by the ink. `text-label` ink, or any coloured text, is kind `text-label` (Lc 60). A recipe that paints `text-label` under kind `text-secondary` fails at 75.
   - A miss that is a Figma value goes in that file's `export const exceptions = [{ id, modes, reason }]`. `node scripts/contrast.mjs --print-exceptions` prints the entries. Anything else is a real miss.
   - Format: `packages/tokens/scripts/recipes/README.md`.
3. **Knob files.** If one re-declares a `component.json` knob, the build prints a note; delete the old one from `component.json` when you see it. If a knob's colour references tier 1 or the neutral ramp, lint and `check.mjs` fail and name it.
4. **Remove the `--c-icon-*` knobs** from `component.json` after the icon work merges: `icon.fill`, `.wght`, `.grad`, `.opsz`, and `crown-jewel.icon-fill`, `.icon-wght`. `check.mjs` does not require them.
5. **`check.mjs` pins the font strings** to start `"Geist Variable", Geist,` and `"Geist Mono Variable", "Geist Mono",`.
6. **Docs I did not touch, because they are yours:**
   - `DESIGN.md`: the front matter and the role list.
   - `docs/05-consuming.md`: it still says Mailbird, and does not mention `data-theme`.
   - `docs/06-contributing.md` → "Token lint": two new rules, the theme and type file rules, the Figma parity step, the exceptions rule.
   - `docs/01-principles.md` rule 1: the core now names four apps.
7. **Changeset.** Not written, as told. For its note: `primary` changed meaning; `--radius` went from 10px to 2px; the fonts; `input` no longer holds 3:1; `warning` and `info` values; `muted`, `secondary`, `card` and `popover` are now one colour; `sidebar` is the page ground; `--c-progress-fill`.
8. **Version** is still 0.16.0 in `package.json`.

## 6. Requests and notes to other owners

**Styles**
- Read exactly `--type-<role>-family`, `-weight`, `-size`, `-leading`, `-tracking`. The 23 role names are in `docs/02-tokens.md` → Type roles. Case and tabular figures are not variables: set them in the utilities.
- The old stylesheet's `:root` block of `--type-*` variables re-defines seven of my names (`--type-body-size`, `--type-body-leading`, `--type-meta-size`, `--type-meta-leading`, `--type-overline-size`, `-leading`, `-tracking`). It comes later in the cascade, so it wins. Delete it, or the new values never show.
- `:where(.bg-muted, .bg-accent, …) { --muted-foreground: var(--muted-foreground-on-fill) }` now does nothing: the two roles are equal. Keep it or drop it.
- The `--c-icon-*` `@property` rules and the `--c-icon-wght: 300` rule go with the icon font.
- Theme switcher: put `data-theme` and `dark` or `light` on the same element, or `data-theme` on an ancestor. Both work. A browser test of the switcher would be worth having. My 16 cases are in the scratch script named in section 3.
- The scrim knobs are plain numbers, for `opacity`: `opacity: var(--c-scrim-sheet)` on a `bg-surface-scrim` layer.

**Primitives**
- `muted`, `secondary`, `card` and `popover` are all `surface-raised` now. `hover:bg-muted` on a raised surface no longer shows. Use `bg-state-hover` (a wash) or `bg-accent` (opaque).
- Progress: Figma's empty part is `line-rule`. The component still paints `bg-muted`. The fill knob now reads `secondary-live`.
- A field's focus border (`primary-fill`) is under 3:1 on graphite in warpcore, vale and synapse. Its error border (`critical-fill`) is under 3:1 in every graphite mode. Those are Figma's values. Do not change them in the component.
- `text-label` on `surface-raised` (a placeholder) measures Lc 59.3 to 59.6 on graphite. The floor is 60.

**Overlays**
- `--c-sheet-compact-radius` (1.25rem), `--c-sheet-handle` and `--c-sheet-close-size` still hold the old values in `component.json`. Re-declare what you change in `tokens/component/overlays.json`.

**Security**
- The crown-jewel test (section 5, item 1).
- `--c-large-type-digit-ink: {info}` and `--c-large-type-symbol-ink: {warning}` changed colour: `info` and `warning` are darker on stone and lighter on graphite. Both hold Lc 60 as an ink on the ground and on a raised surface. That is gated (`info-on-*`, `warning-on-*`).
- `--c-secret-field-meter-strong: {primary}` is now the app's colour, not ink.

**Chat**
- `--c-status-orb-needs-you`, `--c-indicator-attention` and `--c-agent-prompt-edge-color` read `attention`, which is the yellow on both grounds. On stone the yellow measures Lc 0 against the ground and 11.6 to 11.9 against a raised surface. A small yellow mark or a thin yellow edge does not show there by lightness. Give it a shape or an ink outline, or use `attention-foreground` (amber on stone).
- `running-foreground` on `running-surface` measures Lc 55.6 to 58.6. The floor is 60. The 14% wash is the contract's.

**Shell, data**
- Selected rows: `text-label` and coloured text on `primary-soft` are under Lc 60 in most modes, and `text-body` on `primary-soft` is under 90 on stone (section 7). They are Figma's values, drawn that way in Figma.

## 7. Contrast: what misses, by role, mode, measure and floor

Floors: body Lc 90, secondary 75, labels and coloured text 60, display 45, text on fills 75, a solid 30, focus and error borders 3:1, and the three text levels Lc 10 apart. A field's resting border is reported, not gated. It measures 1.26:1 to 1.43:1.

**The cause is one thing.** Figma solved each text role against the ground, with almost no room. On the graphite ground, `text-label` measures Lc 60.4 to 60.7, `primary-text` 60.1 to 61.9, and `critical-text` 60.4 to 60.5. Any surface nearer the text's lightness (raised, selected, a hover wash) takes it under. For label text on graphite, no wash at all holds Lc 60: a 2% wash already reads 59.9.

Modes: wc = warpcore, va = vale, lo = lockdown, sy = synapse; g = graphite, s = stone.

**Figma value, flagged for Sean**

| Role, on what | Floor | Measured, by mode |
|---|---|---|
| `body-soft`: text-body on primary-soft | Lc 90 | wc/s 85.5 · va/s 86.7 · lo/s 87.1 · sy/s 85.1 |
| `label-raised`: text-label on surface-raised | Lc 60 | wc/g 59.5 · va/g 59.5 · lo/g 59.6 · sy/g 59.3 |
| `label-soft`: text-label on primary-soft | Lc 60 | wc/g 58.7 · wc/s 58.1 · va/g 58.5 · va/s 59.3 · lo/g 58.6 · lo/s 59.9 · sy/g 58.6 · sy/s 57.9 |
| `body-critical-soft`: text-body on critical-soft | Lc 90 | wc/s 87.4 · va/s 87.5 · lo/s 87.4 · sy/s 87.5 |
| `primary-text-raised`: primary-text on surface-raised | Lc 60 | wc/g 59.0 · sy/g 59.5 |
| `primary-text-soft`: primary-text on primary-soft | Lc 60 | wc/g 58.2 · va/g 59.3 · lo/g 59.8 · lo/s 59.7 · sy/g 58.7 |
| `primary-display-raised`: primary-display on surface-raised | Lc 45 | va/g 44.0 · lo/g 44.6 · sy/g 44.3 |
| `primary-fill-ground`: primary-fill on surface-ground | Lc 30 | wc/g 21.1 · va/g 23.9 · lo/g 26.8 · sy/g 21.7 |
| `primary-fill-raised`: primary-fill on surface-raised | Lc 30 | wc/g 20.1 · va/g 22.8 · lo/g 25.6 · sy/g 20.6 |
| `primary-edge-soft`: primary-fill on primary-soft | Lc 30 | wc/g 19.3 · va/g 21.8 · lo/g 24.7 · sy/g 19.9 |
| `live-raised`: secondary-live on surface-raised | Lc 60 | va/g 59.5 · lo/g 59.97 |
| `live-soft`: secondary-live on primary-soft | Lc 60 | wc/g 59.5 · wc/s 56.9 · va/g 58.5 · lo/g 59.0 · sy/g 59.7 · sy/s 56.5 |
| `needs-you-fill-ground`: needs-you-fill on surface-ground | Lc 30 | wc/s 0.0 · va/s 0.0 · lo/s 0.0 · sy/s 0.0 |
| `needs-you-fill-raised`: needs-you-fill on surface-raised | Lc 30 | wc/s 11.6 · va/s 11.6 · lo/s 11.9 · sy/s 11.8 |
| `critical-text-raised`: critical-text on surface-raised | Lc 60 | wc/g 59.4 · va/g 59.4 · lo/g 59.3 · sy/g 59.4 |
| `critical-text-soft`: critical-text on critical-soft | Lc 60 | wc/g 58.2 · va/g 58.2 · lo/g 58.2 · sy/g 58.2 |
| `critical-fill-ground`: critical-fill on surface-ground | Lc 30 | wc/g 21.9 · va/g 21.9 · lo/g 21.9 · sy/g 21.9 |
| `critical-fill-raised`: critical-fill on surface-raised | Lc 30 | wc/g 20.8 · va/g 20.8 · lo/g 20.7 · sy/g 20.9 |
| `field-focus-raised`: primary-fill on surface-raised | 3:1 | wc/g 2.64:1 · va/g 2.97:1 · sy/g 2.59:1 |
| `field-focus-ground`: primary-fill on surface-ground | 3:1 | wc/g 2.89:1 · sy/g 2.83:1 |
| `field-error-raised`: critical-fill on surface-raised | 3:1 | wc/g 2.64:1 · va/g 2.64:1 · lo/g 2.62:1 · sy/g 2.65:1 |
| `field-error-ground`: critical-fill on surface-ground | 3:1 | wc/g 2.89:1 · va/g 2.88:1 · lo/g 2.88:1 · sy/g 2.89:1 |
| `gap:body-ground/secondary-ground`: body-ground over secondary-ground | Lc 10 | wc/s 9.6 · va/s 9.8 · lo/s 9.7 · sy/s 9.6 |
| `gap:body-raised/secondary-raised`: body-raised over secondary-raised | Lc 10 | wc/s 9.6 · va/s 9.8 · lo/s 9.7 · sy/s 9.6 |
| `gap:body-soft/secondary-soft`: body-soft over secondary-soft | Lc 10 | wc/s 9.6 · va/s 9.8 · lo/s 9.7 · sy/s 9.6 |

**Figma value under a contract state (§6), flagged for Sean**

| Role, on what | Floor | Measured, by mode |
|---|---|---|
| `body-ground-hover`: text-body on surface-ground > state-hover | Lc 90 | wc/s 88.4 · va/s 88.5 · lo/s 88.3 · sy/s 88.0 |
| `label-ground-hover`: text-label on surface-ground > state-hover | Lc 60 | wc/g 58.7 · va/g 58.6 · lo/g 58.9 · sy/g 58.5 |
| `body-ground-pressed`: text-body on surface-ground > state-pressed | Lc 90 | wc/s 83.3 · va/s 83.3 · lo/s 83.1 · sy/s 82.9 |
| `secondary-ground-pressed`: text-secondary on surface-ground > state-pressed | Lc 75 | wc/s 73.6 · va/s 73.5 · lo/s 73.4 · sy/s 73.2 |
| `label-ground-pressed`: text-label on surface-ground > state-pressed | Lc 60 | wc/g 57.1 · wc/s 55.9 · va/g 57.0 · va/s 55.9 · lo/g 57.2 · lo/s 55.9 · sy/g 56.9 · sy/s 55.7 |
| `label-raised-hover`: text-label on surface-raised > state-hover | Lc 60 | wc/g 57.3 · va/g 57.3 · lo/g 57.3 · sy/g 57.2 |
| `body-raised-pressed`: text-body on surface-raised > state-pressed | Lc 90 | wc/s 87.3 · va/s 87.4 · lo/s 87.6 · sy/s 87.5 |
| `secondary-raised-pressed`: text-secondary on surface-raised > state-pressed | Lc 75 | wc/g 73.7 · va/g 73.7 · lo/g 73.5 · sy/g 73.9 |
| `label-raised-pressed`: text-label on surface-raised > state-pressed | Lc 60 | wc/g 55.0 · wc/s 59.9 · va/g 55.0 · lo/g 55.0 · sy/g 54.9 |
| `body-soft-hover`: text-body on primary-soft > state-hover | Lc 90 | wc/s 78.6 · va/s 79.9 · lo/s 80.0 · sy/s 78.4 |
| `secondary-soft-hover`: text-secondary on primary-soft > state-hover | Lc 75 | wc/s 68.9 · va/g 74.7 · va/s 70.2 · lo/g 74.5 · lo/s 70.3 · sy/s 68.8 |
| `label-soft-hover`: text-label on primary-soft > state-hover | Lc 60 | wc/g 56.3 · wc/s 51.2 · va/g 55.9 · va/s 52.5 · lo/g 56.0 · lo/s 52.8 · sy/g 56.2 · sy/s 51.2 |
| `body-accent`: text-body on accent | Lc 90 | wc/s 88.4 · va/s 88.5 · lo/s 88.7 · sy/s 88.6 |
| `label-accent`: text-label on accent | Lc 60 | wc/g 56.8 · va/g 56.8 · lo/g 56.9 · sy/g 56.7 |
| `critical-text-accent`: critical-text on accent | Lc 60 | wc/g 56.7 · va/g 56.7 · lo/g 56.6 · sy/g 56.8 |
| `primary-on-fill-pressed-ground`: primary-on-fill on surface-ground > primary-fill/80 | Lc 75 | lo/s 73.1 |
| `primary-on-fill-pressed-raised`: primary-on-fill on surface-raised > primary-fill/80 | Lc 75 | va/s 74.5 · lo/s 72.6 |

**Figma value in a contract role (§1.4), flagged for Sean**

| Role, on what | Floor | Measured, by mode |
|---|---|---|
| `attention-on-soft`: attention on primary-soft | Lc 30 | wc/s 0.0 · va/s 0.0 · lo/s 0.0 · sy/s 0.0 |
| `attention-on-surface`: attention on attention-surface | Lc 30 | wc/s 7.6 · va/s 7.6 · lo/s 7.6 · sy/s 7.6 |
| `running-text-surface`: running-foreground on running-surface | Lc 60 | wc/g 58.3 · wc/s 55.8 · va/g 57.6 · va/s 57.9 · lo/g 58.2 · lo/s 58.3 · sy/g 58.6 · sy/s 55.6 |

Run `pnpm --filter @unicron/tokens contrast` for the same list from the code.

### Must differ (reported, not gated)

ΔEOK is the distance in OKLab. As a reading aid: under 0.05 two colours read as the same at a glance, under 0.15 as close. The two thresholds are my call.

| Mode | Pair | a | b | ΔEOK | ΔL | Δhue | Reads as |
|---|---|---|---|---|---|---|---|
| lockdown / graphite | `primary-fill / success` | #008231 | #4cbd88 | 0.194 | 0.190 | 12° | apart |
| lockdown / stone | `primary-fill / success` | #007625 | #00a166 | 0.136 | 0.132 | 12° | close |
| lockdown / graphite | `primary-text / success-foreground` | #67ca85 | #65ebac | 0.091 | 0.088 | 8° | close |
| lockdown / stone | `primary-text / success-foreground` | #007839 | #035f3d | 0.084 | 0.072 | 9° | close |
| lockdown / graphite | `primary-soft / success-surface` | #152c1c | #0f2d1f | 0.007 | 0.001 | 8° | same |
| lockdown / stone | `primary-soft / success-surface` | #cce8d2 | #e0f7e9 | 0.052 | 0.051 | 7° | close |
| synapse / graphite | `primary-fill / critical-fill` | #b90d75 | #be2323 | 0.121 | 0.000 | 35° | close |
| synapse / stone | `primary-fill / critical-fill` | #ab006a | #b7191c | 0.118 | 0.014 | 35° | close |
| synapse / graphite | `primary-text / critical-text` | #ff8fcc | #ff978a | 0.100 | 0.006 | 41° | close |
| synapse / stone | `primary-text / critical-text` | #a52c6d | #b6322d | 0.103 | 0.019 | 35° | close |
| synapse / graphite | `primary-soft / critical-soft` | #3a1b29 | #3e1f1b | 0.033 | 0.010 | 36° | same |
| synapse / stone | `primary-soft / critical-soft` | #fdd2e3 | #ffd9d3 | 0.033 | 0.010 | 36° | same |
| synapse / graphite | `primary-fill / critical-soft` | #b90d75 | #3e1f1b | 0.295 | 0.239 | 36° | apart |
| synapse / stone | `primary-fill / critical-soft` | #ab006a | #ffd9d3 | 0.461 | 0.429 | 36° | apart |
| synapse / graphite | `primary-soft / critical-fill` | #3a1b29 | #be2323 | 0.290 | 0.249 | 34° | apart |
| synapse / stone | `primary-soft / critical-fill` | #fdd2e3 | #b7191c | 0.432 | 0.405 | 35° | apart |

Lockdown's `primary-soft` and `success-surface` on graphite are almost the same colour. Synapse's `primary-soft` and `critical-soft` are near the same on both grounds: a selected row and a critical banner look alike there.

### Existing recipes I adjusted, and which

The old table measured the old look. I rebuilt the core table on the new roles.

| Old recipes | Now |
|---|---|
| `fg-page`, `fg-card`, `fg-popover`, `fg-sidebar`, `fg-muted`, `fg-secondary`, `protected-page` | `body-ground`, `body-raised`. The aliases are pinned in `check.mjs`. Floor 75 → 90 |
| `fg-accent`, `fg-highlight`, `fg-secondary-hover`, `fg-pressed`, `fg-sidebar-accent` | `body-accent`, `body-*-hover`, `body-*-pressed`, `body-soft` |
| `sfg-*` (support text) | `secondary-*`, still Lc 75 |
| `mfg-*` (muted text), `mfg-input-dark` | `label-*`. Floor 75 → 60, as the direction says for labels |
| `destr-text-*` | `critical-text-ground`, `-raised`, `-accent`. Floor 75 → 60 (coloured text) |
| `destr-label-*`: eight tints, `bg-destructive/10` to `/30` | Dropped. The direction has no destructive tint. `critical-on-fill` (with hover and pressed) and `critical-text-soft` replace them |
| `pfg`, `pfg-hover` (/80), `pfg-active` (/90), `spfg` | `primary-on-fill`, `-hover` (90%), `-pressed` (80%), on the ground and on raised. Floor 60 → 75 |
| `warning-fg`, `info-fg`, `protected-fg` | Kept. Floor 60 → 75 |
| `primary-page`, `primary-card`, `*-on-sidebar`, `*-on-accent` | `primary-fill-ground`, `-raised`; `*-on-ground`, `*-on-soft` |
| status `running-*` | `live-*` (it is an alias now), plus `running-text-surface`, `running-on-surface` |
| status `success-*`, `attention-*` | Kept. Text floor 75 → 60 (coloured text). The "selected row" is `primary-soft` |
| `progress-primary` on `bg-muted` | `live-progress` on `line-rule`. `progress-success`, `-warning`, `-destructive` kept, on `line-rule` |
| `input-card`, `input-page`, `input-popover` (3:1, gated) | `field-rest-raised`, `field-rest-ground`, **reported** (contract §9.4). New, gated: `field-focus-*`, `field-error-*` |
| `ring-*` (`ring-ring/50`), `ring-destructive-*`, `ring-muted` | `ring-ground`, `-raised`, `-soft`, `ring-needs-you`: a solid ring (contract §6.2) |
| `ring-invalid-*` (`ring-destructive/60`) | `field-error-*` |
| states `muted-50`, `outline-rest`, `outline-hover`, `switch-off`, `destr-tint`, `item-highlight`, `card-edge` | `hover-ground`, `hover-raised`, `pressed-vs-hover`, `accent-raised`, `primary-hover` (all reported, as before) |
| accent ramps as text on the legacy neutrals | Kept as they were, Lc 75 |
| emphasis levels on page, card, popover, sidebar | On the ground, raised and `primary-soft` |

Until the component agents' recipe files land, nothing measures the old components' own tints. After they land, each area's file should cover what it paints.

## 8. Open questions for Sean

1. **The exceptions in section 7.** There are three ways out, row by row: change the value in Figma, accept it, or change the floor. The cheapest single change is to give `text-label` and the coloured text roles about 3 Lc of room on graphite. They would then hold on a raised surface and under a hover wash.
2. **States against the floors.** The contract's hover (6%) and pressed (10%) washes take text under its floor in many modes. On the ground and on a raised surface, body and secondary text would hold under a 4% hover. Label text on graphite holds under none. Should a passing state have its own, lower floor?
3. **Focus and error borders on graphite** are under 3:1 for a field (2.59:1 to 2.97:1). WCAG 1.4.11 asks for 3:1.
4. **The yellow on stone.** It has no lightness contrast with the stone surfaces. The block reads by its hue and its dark text. A small needs-you mark does not.
5. **Solid fills on graphite** measure Lc 19 to 27 against the surfaces. This repo has held solids to Lc 30. Keep that floor for the new fills, or drop it?
6. **Body over secondary text on stone** is Lc 9.6 to 9.8 apart. The floor is 10.
7. **The Lockdown and Synapse look-alikes** in the must-differ table.
8. **`text-faint`** has no target. It measures Lc 17 to 20 on graphite. I report it. Should it have a floor? The docs now say it must never be the only way to read something.
9. **`warning` and `info` look different now** (decision 2). `warning` on stone is a dark ochre with white text, not a bright amber with black text. I found no other way to hold both Lc 75 for the label and Lc 30 for the fill.

## 9. Not done, or not sure

- `DESIGN.md` and the other docs: not mine. They are listed in section 5, item 6.
- No changeset and no version bump: the integrator's.
- No checked-in browser test for the cascade. The repo's Playwright set-up belongs to the styles agent, and a test in tokens would need a dependency and a lockfile change.
- `figma-snapshot.mjs` was run once, against `impl-2026-11/figma-tokens.json`. I have not run it against a second read-out.
- Spacing has no built value. Parity only checks that each Figma step is its name in px, and a whole or half multiple of 4.
- `radius/none` and `radius/round` are Tailwind's own classes. Parity only holds the Figma side still.
- The four apps are not tested against these tokens.
- The ΔEOK thresholds and the treatment of `text-faint` are my calls.
