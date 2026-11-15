---
title: Unicron repo map — the code today, and where the 2026-11 direction lands
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 24-vale, 26-synapse, 28-lockdown, 32-warpcore]
---

# Unicron repo map

_By Claude Fable 5.2 · Claude Code (cloud) · vm, 2026-11-13. Discovery only: no source changed, nothing committed._
_Read against `snds/unicron` `main` at `63c875c` (`@unicron/ui` 0.24.0, `@unicron/tokens` 0.16.0). Decisions: [design-direction-2026-11.md](../design-direction-2026-11.md)._

Exact Figma values are in `figma-tokens.*` and `figma-components.md` (another agent). This file covers the code as it is, and what each decision touches in it. Anything marked **proposal** is mine, not Sean's.

## 0. State of the tree

**What CI runs** (`.github/workflows/ci.yml`), and what happened here:

| Job | Command | Result here | Time |
|---|---|---|---|
| verify | `pnpm install --frozen-lockfile` | **Fails here.** `@snds/dsa` is a git dependency fetched from `codeload.github.com/snds/dsa`; this session's network policy answers 403. | 2 s |
| verify | `pnpm tokens:build` | pass (global 88, semantic 69, component 125 tokens) | 0.5 s |
| verify | `pnpm typecheck` | pass | 12 s |
| verify | `pnpm lint` (oxlint) | pass, 3 warnings (`run-trace.tsx:96`, `agent-prompt.tsx:222`, `:245`) | 0.4 s |
| verify | `pnpm lint:tokens` | pass (194 tier-2/3 tokens, 93 files) | 0.3 s |
| verify | `pnpm build` | pass (tokens, then ui `tsc` + style copy, then playground `vite build`) | 8.6 s |
| verify | `pnpm test` | pass: token round-trip, contrast (223 gated recipes, 0 waived, 36 reported), vitest 29 files / 371 tests | 15 s |
| verify | `pnpm ds:ratchet` | **Not run.** The `dsa` binary could not be installed (same 403). | n/a |
| verify | `pnpm -r pack --dry-run` | pass | 0.4 s |
| motion | `pnpm build`, `playwright install --with-deps chromium`, `pnpm --filter playground test:motion` | pass, 26 tests, with a workaround (below) | 16 s |
| design-detect | `npx impeccable@4.8.0 detect --json packages/ui/src apps/playground/src` | not run; report only, never fails CI | n/a |

How the results were obtained: the real checkout could not install, so every command ran in a scratch copy with only the `@snds/dsa` line removed from the root `package.json` (the lockfile then lost only the dsa entries; every other version stayed as locked). The source files are the same. The real checkout at `/home/user/unicron` has no `node_modules` and is untouched.

**Browser tests do run here**, with one change. The project pins `@playwright/test` 1.65.0, which wants Chromium build 1254; the machine has build 1243. Pointing Playwright at the installed browser works: a local config that spreads `playwright.config.ts` and adds `use.launchOptions.executablePath = "/opt/pw-browsers/chromium"`, run as `pnpm exec playwright test -c <that file>` from `apps/playground` after `pnpm build`. Without it all 26 fail with "Executable doesn't exist".

**What this means for the build work:** any agent in a session like this one cannot run `pnpm install`, cannot run `pnpm ds:ratchet`, and cannot cleanly change `pnpm-lock.yaml` (adding Geist or Carbon needs an install). Either the session gets read access to `snds/dsa`, or lockfile changes and the ratchet are left to CI. I asked for the repo to be added; the request was denied by the permission system, so Sean has to decide.

## 1. Token architecture today

### Tiers and files

| Tier | Source | CSS prefix | Holds | Light/dark |
|---|---|---|---|---|
| 1 global | `packages/tokens/tokens/global.json` | `--g-` | raw values | none |
| 2 semantic | `packages/tokens/tokens/semantic.json` | `--` (none) | roles: the shadcn contract, sidebar, status, motion | light = `$value`; dark = `$extensions["unicron.modes"].dark` |
| 3 component | `packages/tokens/tokens/component.json` | `--c-` | knobs the primitives read | one dark override only (`--c-icon-grad`) |

Naming: prefix + JSON path joined with `-` (`neutral.900` → `--g-neutral-900`, `status-orb.needs-you` → `--c-status-orb-needs-you`). References are DTCG (`{neutral.0}`) and become `var(--…)`, so the cascade stays live. A path may not repeat across tiers (the builder throws).

### Tier 1 (`--g-*`)

- **Neutral ramp, hue 260:** `0, 25, 50, 100, 150, 200, 250, 300, 400, 450, 500, 550, 600, 650, 700, 800, 850, 900, 950`. The odd steps (150, 250, 450, 550, 650) were added to clear a contrast recipe.
- **Accent hues:** `blue` (255), `coral` (25), `green` (160), `amber` (75), `red` (27). Steps: 500/400 are fills, 600/300 are text (red: 700/200), 50/900 are washes. Plus `amber.450`.
- **`white-alpha`** 10, 15, 35. **`hue.*`** bare angles (red 25, orange 55, yellow 95, green 150, teal 190, blue 245, purple 300, pink 350, brown 65, gray 260).
- **`radius.base`** 0.625rem (10 px).
- **Motion:** `duration.{press,fast,base,state,move,tick,spin,pulse}`, `ease.{standard,out,in,in-out,back,pulse}`, `spring.{settle,firm,pop}` each with a `-duration`, `stagger.{step,max}`, `press.{depth,depth-small}`.
- **Fonts:** `font.sans` = Inter Variable + system; `font.mono` = the platform mono stack.
- **Not there at all:** spacing, sizes, type sizes, shadows, z-index. Spacing is Tailwind's default 4 px unit.

### Tier 2: every colour role

| Role | Light | Dark | Used for |
|---|---|---|---|
| `background` / `foreground` | neutral.0 / .950 | .950 / .25 | page, body text |
| `card`, `popover` (+ `-foreground`) | .0 / .950 | .900 / .25 | raised surfaces |
| `primary` / `primary-foreground` | **neutral.900** / .25 | **neutral.100** / .900 | default Button, pressed Toggle, Progress fill, link ink. Near-black or near-white, never a brand colour |
| `secondary` / `-foreground` | neutral.100 / .900 | .800 / .25 | the secondary Button and Badge **fill** |
| `muted` | neutral.100 | .800 | hover fills, tab list, tracks |
| `accent` / `-foreground` | neutral.100 / .900 | .800 / .25 | highlighted or selected rows |
| `support-foreground` | neutral.650 | .150 | text level 4: descriptions |
| `muted-foreground` | neutral.550 | .250 | text level 3: labels, meta |
| `muted-foreground-on-fill` | neutral.600 | .250 | the same ink inside a fill |
| `destructive` | red.700 | red.200 | error **text**, and tints through alpha (`/10`, `/20`). No solid fill |
| `warning` / `-foreground` | amber.450 / neutral.950 | amber.400 / .950 | "something is wrong" fill + label |
| `info` / `-foreground` | blue.500 / neutral.0 | same | info fill + label, unread badge |
| `success`, `-foreground`, `-surface` | green.500 / .600 / .50 | .400 / .300 / .900 | done |
| `attention`, `-foreground`, `-surface` | amber.500 / .600 / .50 | .400 / .300 / .900 | **waiting on the person** (today's "needs you") |
| `running`, `-foreground`, `-surface` | blue.500 / .600 / .50 | .400 / .300 / .900 | **working now** (agents, live activity) |
| `protected` / `-foreground` | neutral.950 / .25 | .25 / .950 | CrownJewel surface |
| `border` | neutral.200 | white-alpha.10 | separators (1 px) |
| `input` | neutral.450 | white-alpha.35 | control borders, 3:1 |
| `ring` | neutral.900 | .100 | focus, drawn at 50% |
| `sidebar` (+7 `sidebar-*`) | neutral.50, rest alias core roles | .900 | sidebar contract |

Non-colour tier 2: `radius` (→ `radius.base`), 23 `motion-*` roles, `font-sans`, `font-mono`, `font-heading` (→ `font-sans`).

### How light and dark switch

`build.mjs` writes tier 2 to `:root, .light { … }` and the dark values to `.dark { … }`. Apps toggle `dark` on `<html>`. `.light` exists so a light box can sit in a dark page. `@unicron/ui` registers `@custom-variant dark (&:is(.dark *):not(.dark .light *))`. One level of nesting works. The mode key is hard-coded: the builder reads only `unicron.modes.dark`.

### Per-app theming: there is none in the core

- No theme axis, no `data-theme`, no brand hue. Every app gets the same hue-260 neutrals and the same near-black `primary`.
- The only mechanism is the **app extension layer**: a CSS file the app owns, imported after `@unicron/ui/styles`. `packages/tokens/examples/app-extension.css` is the template (it is Mailbird's). It (1) declares app roles on `:root` that alias `--g-*` or `--*`, (2) swaps them in `.dark`, (3) may re-point a core role (`--sidebar: var(--surface-chrome)`), (4) adds app-only `--c-*` knobs, (5) exposes its roles to Tailwind in its own `@theme inline` block.
- `scripts/check.mjs` fails the build if `--vertical-*`, `--unread`, `--surface-chrome`, `--surface-canvas`, `--surface-selected` or `--tint-*` appear in the core. (`--surface-scrim` is not on that list.)
- The apps reach into tier 1 from their layers: Vale uses `--g-neutral-{0,50,100,800,900,950}`, all four accent hues and ten `--g-hue-*`; Lockdown uses the neutrals plus amber, blue and green; Synapse uses seven `--g-hue-*`; Warpcore uses none. Lockdown already defines its own `--attention`.

### Fonts, type, spacing, radius, sizes

- **Fonts:** Inter Variable, loaded by `packages/ui/src/styles/index.css` (`@import "@fontsource-variable/inter"`). Mono is system fonts. Geist is not installed.
- **Type scale: 8 roles, and they are not tokens.** They live in `packages/ui/src/styles/index.css` as `--type-*-size` / `--type-*-leading` on `:root` plus `@utility type-*`: `type-page-title` 20/28, `type-section-title` 16/24, `type-group-title` 14/20, `type-body` 14/22, `type-body-strong` 14/20, `type-support` 13/20, `type-meta` 12/16, `type-overline` 11/16 caps +0.06em (sans, weight 500), and `type-measure` 72ch. The primitives themselves mostly use raw Tailwind sizes (`text-sm` 62 times, `text-xs` 24, `type-*` 17).
- **Spacing:** no tokens. Tailwind's 4 px unit.
- **Radius:** one token. `--radius` = 10 px; `semantic.json → $extensions["unicron.theme"].radius` holds multipliers (sm 0.6, md 0.8, lg 1, xl 1.4, 2xl 1.8, 3xl 2.2, 4xl 2.6) that the builder turns into `--radius-sm … --radius-4xl`. In the primitives: `rounded-lg` 26 uses, `rounded-full` 24, `rounded-md` 10, `rounded-xl` 6, plus a few arbitrary ones (`rounded-[min(var(--radius-md),10px)]`, `rounded-[4px]`, `rounded-[2px]`) and `--c-sheet-compact-radius: 1.25rem`.
- **Sizes:** no size roles. Heights are Tailwind classes in each component (Button `h-8` default, `h-6`, `h-7`, `h-9`; Input `h-8`; `AppFrameNavItem` `size-11`). Tier 3 holds a few: `--c-app-frame-header-height` 3rem, `--c-app-frame-nav-height` 3.25rem, `--c-app-frame-nav-item-width` 4.5rem, `--c-app-frame-rail-width` 3.25rem, `--c-sheet-close-size` 2.5rem, dialog and menu widths.

### Build outputs

`node scripts/build.mjs` (hand-rolled, about 200 lines) writes:

- `dist/tokens.css`: the tier blocks, then one `@theme inline { … }` block. That block holds `--color-<role>: var(--<role>)` for every tier-2 colour, the three fonts, the radius scale, Tailwind's default transition mapped to `--motion-fast` / `--motion-ease`, and the `--ease-*` utilities. Nothing else reaches Tailwind unless `build.mjs` is extended.
- `dist/tokens.json`: flat, keyed by CSS name (`tier`, `path`, `type`, `value`, `dark`, `spring`, `description`). There is no JS or TS module of tokens.
- `@unicron/tokens/spring` (`src/spring.mjs`): the spring solver, for JS.
- Package `exports`: `.` (the JSON), `./tokens.css`, `./dist/tokens.css`, `./dist/tokens.json`, `./examples/*`, `./tokens/*`, `./spring`, `./package.json`.

### What the checks enforce

**`pnpm lint:tokens`** (`packages/tokens/scripts/lint.mjs`):
1. Every tier-2 token of any type is a **bare `{reference}`**. So a new semantic size or radius needs a tier-1 value to point at.
2. Every tier-2 and tier-3 colour is a reference, or a `color-mix()` whose colours are all references. No hex, `rgb()`, `hsl()`, `oklch()`, named colours or raw `var()`.
3. A reference never points at a higher tier.
4. A tier-3 knob whose name ends in `-duration` is a reference to a motion role.
5. No colour literal in any `.ts`, `.tsx` or `.css` under `packages/ui/src`.
6. No motion literal there either (tests excepted): no `duration-200`, `ease-in/out/in-out`, `cubic-bezier()`, `linear()`, raw times in a `transition` or `animation`, `--g-duration-*` and friends, or `transition-all`.

**`pnpm test` in tokens** runs `build.mjs`, then `check.mjs`, then `contrast.mjs`.

- `check.mjs` asserts the shadcn core names exist in light, dark and the theme map; the status and motion roles exist; the 400 ms ceiling; spring overshoot bands; no app role in the core. It finds blocks by regex on the exact header text (`Tier 2 … light\n:root, .light {`), so a change to how the builder lays out blocks breaks it.
- `contrast.mjs` is **APCA first, WCAG 2 reported beside it.** It uses the `apca-w3` package (0.1.9, the 0.0.98G-4g maths). It resolves each role from `dist/tokens.css` in light and dark, composites alpha layers the way a browser does, and measures about 80 recipe definitions (223 gated rows). A recipe is a pair as a component paints it (`bg-destructive/10` under `text-destructive`, `ring-ring/50` on each surface). Floors by element kind:

| Kind | Floor |
|---|---|
| reading text (`text-primary`, `text-secondary`) | Lc 75 (Lc 60 when marked `large`, 16 px or more) |
| label on a fill or tint (`on-solid`, `text-on-tint`) | Lc 60; Lc 75 shown as a star, not gated |
| solid against the page | Lc 30 |
| control border, focus ring | 3:1 (WCAG 1.4.11) |
| surface, state, separator | reported as ΔL, not gated |

  It also gates the three text levels at least Lc 10 apart on every shared surface, and the accent text steps on `neutral.{0,50,100}` and `{950,900,800}`. `WAIVED` is empty; a waiver that starts passing fails the run. It knows two modes only.

## 2. Components today

### How they are built

- **Tailwind v4** (`@tailwindcss/vite` in apps), classes written in the `.tsx`. `packages/ui/src/styles/index.css` is the one stylesheet: it imports Tailwind, `tw-animate-css`, Inter, `material-symbols/rounded.css`, the tokens CSS and `motion.css`, and adds `@source "../components"` so an app's Tailwind sees the primitives' classes.
- **`cva`** for variants, exported beside the component (`buttonVariants`). **`cn`** = `clsx` + `tailwind-merge`.
- **`data-slot="<name>"`** on every root, `data-slot="<name>-<part>"` on parts. Styles, `dsa` and tests key on these.
- **State through data attributes and custom variants** defined in the stylesheet: `data-open`, `data-closed`, `data-checked`, `data-unchecked`, `data-selected` (true only), `data-disabled`, `data-active`, `data-horizontal`, `data-vertical`; layout variants `short:`, `fold-book:`, `fold-tabletop:`, `standalone:`, `frame-tight:`, `frame-minimal:`, `nav-rail:`.
- **Behaviour from Base UI** (`@base-ui/react`), plus `cmdk`, `sonner`, `react-resizable-panels`.
- Compiled with `tsc` only, no bundler; `scripts/copy-styles.mjs` copies `src/styles` to `dist/styles`. The package ships `dist/` only.
- Fills re-point `--muted-foreground` to `--muted-foreground-on-fill` for their content (a `:where()` rule in the base layer). Muted text sets `--c-icon-wght: 300`.

### The list (39 modules)

**Generated by `tools/shadcn-material`, then owned** (two header lines say so; most carry hand edits):

| Group | Module (`packages/ui/src/components/ui/`) | Purpose |
|---|---|---|
| Action | `button.tsx` | 8 variants, 9 sizes, `shape="pill"`, `indicator` |
| | `toggle.tsx`, `toggle-group.tsx` | a pressed-state button, and a set of them |
| | `button-group.tsx` | joined buttons |
| Form | `input.tsx`, `textarea.tsx`, `label.tsx` | text entry |
| | `checkbox.tsx`, `switch.tsx` | on/off |
| | `native-select.tsx`, `select.tsx` | OS picker; styled list |
| | `input-group.tsx` | a field with add-ons |
| | `field.tsx` | label, description, error; `orientation` vertical, horizontal, responsive |
| Navigation | `tabs.tsx` | `variant` default or line |
| | `dropdown-menu.tsx` | menus (frosted) |
| Overlay | `popover.tsx`, `tooltip.tsx` | anchored surfaces |
| | `dialog.tsx` | plus `DialogActions`, `size`, `beforeContent` |
| | `sheet.tsx` | plus `AdaptiveSheetContent`, `SheetHeaderActions`, `fullscreen` |
| | `command.tsx` | palette on cmdk, `CommandItemAction` |
| Layout | `separator.tsx`, `scroll-area.tsx`, `collapsible.tsx`, `resizable-panes.tsx` | structure |
| Data display | `avatar.tsx`, `badge.tsx`, `kbd.tsx` | small marks |
| | `item.tsx` | the list row: media, title, description, actions; `ItemMain` |
| Feedback | `spinner.tsx`, `skeleton.tsx`, `empty.tsx`, `sonner.tsx`, `progress.tsx` | loading, empty, toast, progress |

Byte-for-byte reproducible from the transform today: `kbd`, `separator`, `toggle`, `toggle-group`, `tooltip`, per `tools/shadcn-material/README.md`. That README also lists `button`, but `button.tsx` now carries hand edits (extra variants, `indicator`), so treat that entry as stale. Not re-verified here: it needs a `shadcn-ui/ui` checkout.

**Hand-owned, never generated:**

| Group | Module | Purpose |
|---|---|---|
| Content | `components/icon.tsx` | Material Symbols `<Icon>` |
| Action | `components/icon-button.tsx` | icon-only control; label is name and tooltip |
| Data display | `components/chip.tsx` | `Chip`, `ChipAction`, `ChipRemove` |
| Layout | `ui/app-frame.tsx` | `AppFrame`, `Header`, `Main`, `Nav`, `NavItem`, `NavEnd`, `Pivot`, `PivotEnd`, `Sidebar`, `Detail`, `FoldPanes` |
| | `components/use-viewport.ts` | width class, short, nav placement, keyboard, fold |
| **Agent** | `ui/status-orb.tsx` | ten run states by shape, motion and colour |
| | `ui/indicator.tsx` | attention or unread, dot or count |
| | `ui/run-trace.tsx` | an agent run: steps, marks, detail popover |
| | `security/agent-prompt.tsx` | an agent's question, answered by click or key |
| **Update kit** | `ui/update-status.tsx` | `UpdateStatusRow`, `AutoCheckSwitch` for Settings → About |
| **Security** | `security/{code-display,large-type-view,crown-jewel,approval-sheet,risk-tier-badge,secret-field}.tsx`, `copy-countdown.ts` | Lockdown's safe-by-construction set; specs in `docs/specs/security/` |
| **Motion** | `components/check-draw.tsx` | a check that draws itself |
| | `styles/motion.css` | recipes: `motion-press`, `-press-sm`, `motion-pop`, `motion-slide` (+ `-from-*`), `motion-collapse`, `motion-stagger`, `motion-draw`, `data-shake` |
| | `lib/motion/*` | `useShake`, `rubberBand`, `withViewTransition`, `useReducedMotion`, `motionContracts` |

Listed in `docs/03-components.md` as not yet present: `card`, `combobox`, `radio-group`, `alert`, `alert-dialog`, `accordion`, `table`, `slider`.

### The `exports` map (`packages/ui/package.json`)

| Subpath | Resolves to |
|---|---|
| `.` | `dist/index.js` (everything; `src/index.ts` has one line per module) |
| `./styles`, `./styles/*` | `dist/styles/index.css`, `dist/styles/*` |
| `./icon` | `dist/components/icon.js` |
| `./motion` | `dist/lib/motion/index.js` |
| `./security/*` | `dist/components/security/*.js` |
| `./*` | `dist/components/ui/*.js` |

So a new file in `components/ui/` gets a subpath for free. A file in `components/` (like `chip`, `icon-button`) is reachable only from the root. A new folder needs a new entry. The four apps import from the root 292 times and use `./security/*`, `./update-status` and `./icon` a few times.

### Icons today

- **Material Symbols Rounded**, the variable font, from the `material-symbols` npm package (the playground build ships a 5.4 MB woff2).
- `<Icon name="chevron_right" />`. `name` is typed as the package's `MaterialSymbol` union. It renders an `<svg viewBox="0 0 24 24">` with the ligature inside a `<text>`, at `1.25em`, so shadcn's `svg` sizing selectors keep working.
- Axes come from `--c-icon-fill`, `-wght`, `-grad`, `-opsz` (tier 3; props override them). Fill and weight are registered with `@property` so an icon animates from outline to filled; `AppFrameNavItem` sets `--c-icon-fill: 1` on the current place.
- Other places that know about Material: `tools/shadcn-material/icon-map.json` (16 Lucide → Material names), `components/ui/.material-symbols.json`, `components.json` (`iconLibrary`), `IconButton icon=`, `AppFrameNavItem icon=`, `CommandItemAction icon=`, Spinner (`progress_activity`), StatusOrb glyphs, DialogAction glyphs.
- Use counts: 39 distinct names in `packages/ui/src`; Vale 169 names / 457 uses, Lockdown 103 / 243, Synapse 97 / 311, Warpcore 58 / 139.

## 3. Gap analysis

"Breaking" below means a consumer has to change code or sees a change it did not ask for. Adding something is never breaking.

### Foundations

| Direction | Today | Gap | Kind |
|---|---|---|---|
| **Geist / Geist Mono** | Inter Variable; system mono | Add the two font packages; change `font.sans` and `font.mono` in `global.json`; swap the `@import` in `styles/index.css`. Tier-1 values change, which `docs/02-tokens.md` says never happens. | Change. Visual break for all four apps; no code change needed. Touches `pnpm-lock.yaml`. |
| **2 px control radius** | `radius.base` 10 px, a derived scale | One token re-rounds every `rounded-sm … 4xl`. It does not touch the 24 `rounded-full` uses (avatar, badge, switch, chip, pill button, nav item, orb, indicator), the arbitrary radii, or `--c-sheet-compact-radius`. Each needs a decision from Figma. | Change. Visual break. Apps' own `rounded-*` classes follow the scale too (Vale 139 uses, Synapse 109). |
| **Hairlines** | `--border` is already a 1 px quiet line; `--input` is the 3:1 control edge | Values re-solved per theme. "Strokes never add height" is a rule to apply per component. | Change of values. |
| **Mono caps labels, `//`** | `type-overline`: 11/16 caps, sans, weight 500 | Switch it to mono. The `//` separator is content, or a small helper. | Change (visual). |
| **No glass, no gradients** | Menus are frosted by Sean's 2026-10-15 decision: `bg-popover/70` + `backdrop-blur` in `dropdown-menu.tsx`, `select.tsx`, `app-frame.tsx` (the floating nav). Dialog and sheet backdrops are `bg-black/10` with a slight blur. | Make them solid. Add a `surface-scrim` role with the three alphas (50% sheets, 60% dialogs, 32% menus; stone 0.64 per run 03). This reverses a logged decision in `docs/04-patterns.md`. | Change. Visual break. |
| **Per-app themes, 8 modes** | No theme axis. Two modes. One ramp. | See "Theme model" below. | New mechanism, and a change to `primary`. |
| **Tinted neutrals** (graphite, stone) | One neutral ramp at hue 260 | New ramps per app, or one ramp with the hue as a variable. Apps alias `--g-neutral-*` directly, so the names must stay. | Change. Visual break. |
| **APCA-solved text roles** (body 90, secondary 75, labels and coloured text 60, large display 45, text on fills 75) | Same maths. Floors: reading 75, on-fill 60. Three levels held 10 apart. | Raise the body floor to 90 (today's `foreground` reads about Lc 99 to 106, so it passes). Add a large-display kind at 45. Raise on-fill to 75: `warning-fg` (Lc 62) and `info-fg` (72) fail that today. Run every recipe for 8 modes, not 2. | Change to `contrast.mjs`; values change. |
| **`needs-you` `#EDE54A`** | `attention` (amber.500 / .400), `-foreground`, `-surface`. Its fill "carries no text". `--c-status-orb-needs-you`, `--c-indicator-attention*`, `--c-agent-prompt-edge-color` point at it. | A yellow fill that holds text and one solid action, so it needs an on-fill ink and a text-only button on it. Either re-value `attention` and add `attention-on`, or add `needs-you*` and alias `attention` to it. Lockdown overrides `--attention` in its own layer. | Change or addition. Keep `attention*` as aliases to avoid a break. |
| **`critical/{fill, on-fill, text, soft}`** | `destructive` only: one readable red, tints by alpha | `text` ≈ today's `destructive`; `soft` ≈ `bg-destructive/10`; `fill` and `on-fill` are new. `check.mjs` requires `--destructive` to exist. | Addition. Keep `destructive` as an alias of `critical-text`. |
| **23 type roles** | 8 roles, in the ui stylesheet, not in the tokens package | 15 more, and body moves from 14/22 to 16/24. Display, lead, response, code, the four number roles, wordmark, folio and glyph have no counterpart. Decide where the sizes live: tier 1 + tier 2 in tokens (the lint allows it), or stay as CSS in ui. | Addition, plus a change if old names are re-valued. Synapse uses `type-*` 191 times: keep the 8 names. |
| **Carbon icons, 20 and 16** | Material Symbols font, `1.25em`, named by ligature | A new icon source (SVG paths, scaled from Carbon's 32 px art), a 20 px default with a 1.25 px line, 16 px in compact controls. The fill, weight, grade and optical-size axes and the outline-to-filled animation have no Carbon equivalent. Figma has 51 icons; the apps use 252 distinct Material names. | **The largest break.** See risks. |
| **`size/control` 48, `size/touch-min` 44** | No size roles. Nav bar 52 px, nav item 44 px, header 48 px. | Add `size.control` 3rem and `size.touch-min` 2.75rem to `global.json`, alias them in `semantic.json`, and extend `build.mjs` if they should be Tailwind theme keys. Re-point `--c-app-frame-nav-height`. | Addition. The nav-height change is visual. |

### Theme model (proposal)

Figma's 8 modes are two axes: app (4) × ground (graphite = dark, stone = light). Code already has the second axis as `.dark` / `.light`. The missing piece is the app axis.

- **Where the values live.** Unicron's CI has to gate contrast for all four apps, so the solved values must be in this repo, not only in each app. Proposal: `packages/tokens/tokens/themes/<app>.json`, built to `dist/themes/<app>.css` and exported as `@unicron/tokens/themes/*`. Each file sets the tier-1 inputs that differ (primary hue ramp, secondary hue ramp, tinted neutral ramp) under `[data-theme="<app>"]`. Tier 2 stays one file that aliases them.
- **This bends a written rule.** `docs/01-principles.md` rule 1 says the core stays generic, and `docs/06-contributing.md` declines "anything carrying an app's domain nouns". Named app themes in the core need Sean's yes. The alternative keeps the rule: the core ships roles that read two hue inputs, and each app sets them in its extension layer. Then the 8-mode contrast gate has to run in four repos.
- **`primary` changes meaning.** Today it is near-black. In the direction it is the app's identity colour. Every default Button, pressed Toggle, Progress bar, link and `SecretField` "strong" meter changes colour. The `pfg`, `pfg-hover` (`/80`), `pfg-active` (`/90`), `primary-page`, `primary-card`, `progress-primary` and `ring` recipes must be re-solved per app and ground.
- **`secondary` collides.** In shadcn's contract `--secondary` is a neutral fill (`bg-secondary` on Button and Badge). The direction's "secondary" is the live-activity hue. Do not reuse the name. Today's `running*` roles already mean "working now"; pointing them at the app's secondary hue fits without a rename. Confirm against `figma-tokens`.
- **`primary/soft`** (selected rows: soft fill + 2 px primary edge) is new. Today a selected row is `bg-accent`.
- **The builder needs work:** one more axis in `build.mjs`; `check.mjs`'s block regexes; `contrast.mjs`'s `declarations()` and its two-mode loop; the playground needs an app switcher beside the light and dark columns.
- **Open:** what an app gets with no `data-theme` (a fifth, neutral theme, or today's values); Lockdown's secondary hue is unconfirmed; Lockdown green can read as `success` and Synapse magenta sits near `critical` red, so add those pairs to the gate as "must differ" checks.

### The 27 components named in §8

| Figma component | Exists today | Closest | Missing | Kind |
|---|---|---|---|---|
| **List Row** (Inline / Message; Meta Label / Plain) | `ui/item.tsx` | `Item` + `ItemMain` + `ItemMedia/Content/Title/Description/Actions`, `indicator` | Message layout, mono meta, fixed 88/92/100 px heights on the 4 px grid, selected = `primary/soft` + 2 px edge, rule that adds no height | Change to `Item` (new variants are additive; the selected look is a visual break) |
| **Button** | `ui/button.tsx` | itself | Figma's kinds incl. `On needs-you text`; 2 px radius; `Show icon` slot; 16 px icons | Change. Keep variant names; add kinds |
| **Nav Item** | none as a component | `Item` as a button with `data-selected`; `--sidebar-*` roles; `AppFrameSidebar` is only the container | A sidebar row with icon slot, label, count, current state | New |
| **Top Tab** | `ui/tabs.tsx` | `TabsList variant="line"` | Icon slot, Industrial look; Warpcore's desktop nav | Change (variant) |
| **Filter Chip** | recipe only | pill `Button` with `aria-pressed` (documented in `03-components.md`); `Chip` | A named component; square corners replace the pill | New thin component, or a Button kind |
| **Field Row** (`Size=Stacked`) | `ui/field.tsx` | `Field orientation="horizontal" / "vertical" / "responsive"` | The label–value row look; Stacked maps to `vertical` | Change, or a new composition |
| **Metric** | none | none (`type-meta` has tabular numbers) | Number + label + trend, on `number/metric` | New |
| **Needs You** | none | `AgentPrompt` (attention edge), `StatusOrb state="needs-you"`, `IndicatorMark kind="attention"` | The yellow strip with one solid action and one text action; cannot be swiped away | New, with new tokens |
| **Dock Tab** | `AppFrameNavItem` | itself (icon-only, 44 px, round, fills its icon when current) | Square shape, `size/control`, Carbon icon, no fill animation | Change |
| **Tab Bar** | `AppFrameNav` | itself (a floating frosted capsule, 52 px, rail on short screens) | Solid, 48 px, shrinks to the active tab on scroll, scrub gesture, sits between search and create | Change + new behaviour |
| **Float Button** (M 44 / L 48) | none | `IconButton`; a "Fab" was parked on 2026-10-15 in the promotion log | Floating primary control, quick-create on long-press | New |
| **Accessory** (status strip) | none | `UpdateStatusRow`, `RunTrace`'s one-line state, a toast | Live status above the tab bar; moves into the bottom row on scroll; opens a sheet | New |
| **Swipe Action** | none | `rubberBand()`, `@unicron/tokens/spring` | Row swipe with reveal, full-swipe, and the safety rules in §6 | New, with behaviour and tests |
| **App Lockup** | none | none | Letter mark + wordmark, `brand/wordmark` role | New |
| **Text Field** | `ui/input.tsx`, `ui/input-group.tsx`, `ui/field.tsx` | `Field` + `FieldLabel` + `Input` | Figma's single component look; height and radius | Change |
| **Toggle** | `ui/switch.tsx` | `Switch` | Name trap: Figma's Toggle is a switch; code's `Toggle` is a pressed button. Square look | Change to `Switch` |
| **Toggle Row** | pattern only | `Field orientation="horizontal"` + `Switch`; `AutoCheckSwitch` is one | A named row | New thin composition |
| **Section Header** | none | `type-overline`, `ItemHeader`, `FieldLegend`, `DropdownMenuLabel` | Mono caps label, hairline, optional action | New |
| **Empty State** | `ui/empty.tsx` | `Empty*` | Restyle | Change |
| **Banner** | none (`alert` is on the not-yet list) | toast; `*-surface` washes | Inline message in `critical/soft` and friends | New |
| **Composer** | none in core | `InputGroupTextarea`; `AgentPromptReply` (private); Warpcore's `--c-composer-*`, Vale's composer tokens | Field, send, environment chips above, status strip above | New |
| **Chat Message** | none | `RunTrace`, `AgentPrompt` | User and agent message, `response` 17/28 role | New |
| **Calendar Event** | none in core | Vale's `--c-event-*`, `--c-calendar-*` | Whole component. The name is a domain noun, which core says it declines | New; decide core or Vale |
| **Initial Tile** | `ui/avatar.tsx` | `AvatarFallback` (round, sizes 24/32/40) | Square tile, letter, theme fill | Change (shape variant) or new |
| **Sheet Header** | `ui/sheet.tsx` | `SheetHeader`, `SheetHeaderActions`, `SheetTitle`, the handle | Restyle to Figma | Change |
| **Artifact Card** | none; there is no `Card` at all | `--card` role, `Item variant="outline"` | Card with type, title, meta, open-beside action | New |
| **Rail Item** | none | `AppFramePivot` items, `AppFrameNavItem` under `nav-rail:` (a dot, no count) | Icon + count for the collapsed context panel | New |

Around them, from §5 to §7, and also missing: the scroll-edge fade (a masked fill, no blur), the collapsing large title, quick-create, and the context panel (its container can be `AppFrameDetail` or `ResizablePanes`, which exist).

## 4. Mechanics an implementer must follow

**Changesets.** Every PR that touches `packages/tokens` or `packages/ui` adds a `.changeset/<name>.md` (`pnpm changeset`): the packages, the bump, and one line a consumer can act on. Docs-only and CI-only PRs need none. `playground` is ignored. `updateInternalDependencies: "patch"` means a tokens release bumps ui at least a patch. A breaking change is a `major` changeset and "ships with a codemod or it does not ship" (link it in the PR). Three changesets are already pending on main (`motion-tokens`, `motion-literal-sweep`, `motion-primitives`): the next release is at least ui 0.25.0 and tokens 0.17.0, and a `major` would make it 1.0.0.

**Token rules.** As in §1 "What the checks enforce". In practice: raw values go in `global.json`; a role is a bare reference in `semantic.json` with a `dark` mode if it is a colour; a knob a primitive reads goes in `component.json`; never a `--g-*` in a component; never a colour or motion literal in `packages/ui/src`. A component fresh from `pnpm regen` arrives with shadcn's raw durations and fails the lint until they are re-pointed. After any token change run `pnpm tokens:build && pnpm test && pnpm lint:tokens`.

**Contrast recipes.** A new component adds its painted pairs to `RECIPES` in `packages/tokens/scripts/contrast.mjs` when it lands. A new core role that must always exist goes in `check.mjs` too.

**Provenance header.** Generated files start with two fixed lines ("Generated from shadcn/ui (MIT) by the shadcn-material transform…" and "Edit freely — this is owned source…"). Then one line per promotion: `// Promoted from: <app repo> · PR <owner/repo#n> · DSA <record id or none>`. Hand-written files start `// Owned component (not generated): …` and then the same `Promoted from:` line. Do not invent provenance; work with no app PR says so (`Seeded in snds/unicron (…; no app PR, no DSA record)`). `grep -r "Promoted from:" packages/ui/src` must find every component.

**`pnpm regen` and hand edits.** `pnpm regen <shadcn checkout> <out dir> <names…>` runs `tools/shadcn-material/transform.mjs`. It overwrites its output file, so never point it at an edited primitive: generate to a scratch folder and carry changes over by hand. An edit that must survive a regen goes in `tools/shadcn-material/overrides.json` (exact `from` → `to` strings plus a `why`, which becomes a third header line); the transform stops if a `from` string is gone upstream. It also stops on an unmapped Lucide icon (`icon-map.json`). For this work it matters in two ways: the restyle will take most remaining files off the "reproducible" list, and the icon map is Material-specific.

**Unit tests.** Vitest + jsdom + Testing Library, `globals: true`, files `src/**/*.test.tsx` beside the component, setup in `src/test/setup.ts` (stubs for `ResizeObserver` and `matchMedia`). `css: false`, so tests cannot see styles: they assert roles, names, ARIA state and **class strings** (for example `toggle.test.tsx` pins `aria-pressed:bg-primary` so a restyle cannot quietly drop it). Restyling a component can therefore fail its test on purpose; update the pinned classes with the contrast recipe. `pnpm typecheck` type-checks tests through `tsconfig.test.json`.

**Browser contract checks.** `apps/playground/tests/motion.spec.ts` (Playwright, Desktop Chrome, against `vite preview` on port 4173, so `pnpm build` first). It imports `motionContracts` from `packages/ui/src/lib/motion/contracts.ts` and, for each one, drives the specimen card in the playground's Motion view (`?view=motion`, cards marked `data-specimen`). It checks the recipe animates only the listed properties, no longer than its role, never past 400 ms, not at all under reduced motion, and that a reversal continues from where it was. A new motion recipe needs a contract entry and a card, or the first test ("every contract has a card") fails. There are no visual-regression or per-component browser tests yet; the direction's swipe and scroll behaviours would be the first.

**Playground.** `apps/playground/src/App.tsx` renders `<Showcase />` twice, in a `.light` column and a `.dark` column, plus the Motion view. A new component gets a `<Section title="Name · Name (Family)">` in `apps/playground/src/showcase.tsx` (1,022 lines, one function). Larger demos live in their own file (`security.tsx`, `security-approvals.tsx`, `motion.tsx`) and are imported. There is no router: a separate page is a `?view=` check in `App.tsx`. The playground is also what `dsa` scans, so a `className` on a system component there counts against the ratchet.

**DSA ratchet.** `pnpm ds:ratchet` compares a scan of `apps/**/src/**/*.tsx` and `packages/**/src/**/*.tsx` with `.dsa/baseline.json` (13 `className` overrides on system components, 0 style overrides, 0 spread props, 0 look-alikes, 0 raw HTML controls) and fails if any count grows. Lower it with `pnpm ds:ratchet --update`. Pass flags with no `--` separator. For this work: do not style a system component through `className` in the playground or inside another component; add a variant. A new local component whose name matches a system one counts as a look-alike. A plain `<button>` counts as a raw control.

**Docs that move with a change.**

| Change | Update |
|---|---|
| any token | `docs/02-tokens.md`; `DESIGN.md` (front matter and the role list at the end) |
| a new or changed component | `docs/03-components.md` (the module table and the conventions list); `packages/ui/src/index.ts` |
| a promotion or a reversed decision | `docs/04-patterns.md` promotion log |
| anything a consumer does differently | `docs/05-consuming.md` |
| process, lint or release rules | `docs/06-contributing.md` |
| a security component | its spec in `docs/specs/security/` |
| stack or layout | `README.md`, the package READMEs, `packages/ui/components.json` (`iconLibrary`) |
| the look | `DESIGN.md` describes Soft Swiss / Apple-with-shadcn; it will be largely rewritten |

`docs/01-principles.md` and `README.md` still say "Mailbird, Synapse and Lockdown"; Warpcore and the Vale name are missing.

**Tarballs.** `pnpm pack:packages` = `pnpm -r --filter "@unicron/*" pack --pack-destination artifacts`. Run `pnpm build` first. It writes `artifacts/unicron-tokens-<v>.tgz` (29 KB) and `artifacts/unicron-ui-<v>.tgz` (196 KB, 249 files) in under a second; `artifacts/` is ignored by git. pnpm rewrites `workspace:*` to the exact tokens version inside the ui tarball, which is why every app carries an override pinning `@unicron/tokens` to the matching tarball URL. The release workflow does the same and attaches each file to its GitHub Release (`@unicron/ui@0.24.0` → `unicron-ui-0.24.0.tgz`). To smoke-test an app before a release, point its two dependencies and its override at the local files.

**Release flow.** Push to `main` with changesets pending → the workflow opens or updates a "Version Packages" PR → merging it tags, creates the GitHub Releases and attaches the tarballs. npm publish happens only if `NPM_TOKEN` or trusted publishing is set. The repo is `personal-solo`: direct commits to `main` are allowed.

## 5. Risks, order, and a parallel split

### Where the apps are

| App | `@unicron/ui` | `@unicron/tokens` | Notes |
|---|---|---|---|
| Vale (`apps/web`) | 0.16.0 | 0.10.0 | 8 minors behind; the largest extension layer (56 app knobs); most icon uses |
| Lockdown (`apps/desktop`, `apps/web`) | 0.22.0 | 0.14.0 | defines its own `--attention`, `--danger`, `--secure` |
| Synapse (`app`) | 0.22.0 | 0.14.0 | 191 `type-*` uses; own status washes from `--g-hue-*` |
| Warpcore (`apps/web`) | 0.24.0 | 0.16.0 | current; smallest layer |

All four pin exact tarball URLs, so nothing changes for an app until it edits those URLs. The stated support window is the current and previous minor; Vale is already outside it, so its bump also crosses eight minors of unrelated changes (dialog size ranges at 0.15/0.16, the `support-foreground` level, the motion sweep).

### What breaks

1. **Icons.** Replacing Material Symbols with Carbon breaks every `<Icon name>`, `IconButton icon`, `AppFrameNavItem icon` and `CommandItemAction icon`: about 1,150 uses and 252 distinct names across the apps. Carbon names differ, some glyphs have no match, and Figma has 51. The `fill`, `weight`, `grade` and `opticalSize` props and the `--c-icon-*` knobs stop meaning anything (Vale has `--c-nav-icon-fill-*` and `-wght-*` knobs). Proposal: add the Carbon set beside the Material one first (a new component, or a second name space on `Icon`), ship a name map and a codemod, and remove the font in a later major. Dropping the font also takes about 5 MB off each app.
2. **`primary` becomes a colour.** No API change, but every default button and pressed toggle in every app changes colour the day the app bumps, and any app code that used `text-primary` or `bg-primary` to mean "strongest ink" is now wrong.
3. **Tier-1 values that apps alias.** `--g-neutral-*`, `--g-blue-*` and the rest are read by Vale's and Lockdown's layers. Re-tinting or renaming the ramp changes their app-only surfaces. Keep the names; expect each app's layer to be re-checked.
4. **Role names.** If `attention*` or `destructive` are renamed and not aliased, Tailwind classes such as `text-attention-foreground` and `bg-destructive/10` stop producing CSS, silently. Keep the old names as aliases for at least one major.
5. **Type.** Moving body from 14 to 16 px and changing the font re-flows every screen. Re-valuing the 8 existing `type-*` names changes Synapse most. Fixed-height rows that assumed 14 px text will clip.
6. **Radius and glass.** One token and a few classes, but every screenshot test in the apps moves, and the frosted-menu decision is reversed.
7. **Size.** Tab bar 52 → 48 px changes `--app-frame-nav-clearance`, which apps' scroll areas pad by.
8. **Semver.** All of this is one `major` by the repo's own rule, which takes both packages to 1.0.0 and requires a codemod link. Decide that on purpose.
9. **Tooling here.** `snds/dsa` is unreachable from this kind of session (see §0), and Playwright's pinned browser is not the installed one.
10. **Unconfirmed inputs.** Lockdown's secondary hue; whether named app themes may live in the core; whether `Calendar Event` belongs in the core at all.

### Suggested order

1. **Decide the names** (half a page, before any code): the theme mechanism; `primary` and the fate of shadcn's `secondary`; `needs-you` vs `attention`; `critical` vs `destructive`; where type roles live; the icon API and its migration path. Write it as a contract file that every agent reads.
2. **Tokens:** the theme axis in `build.mjs`; the ramps and roles; sizes; radius; fonts; scrim. Then `check.mjs` and `contrast.mjs` for 8 modes and the new floors. This must be green before component work is trusted.
3. **Base styles in ui:** font imports, the 23 type utilities (old names kept), solid menus and scrims, the `rounded-full` decisions.
4. **Icons:** the Carbon set, the `Icon` change, the name map and codemod.
5. **Restyle existing primitives**, updating pinned-class tests and contrast recipes together.
6. **New components**, each with a test, a playground section, tier-3 knobs, recipes and a docs row.
7. **Playground:** an app switcher; docs and `DESIGN.md` rewritten.
8. **One release**, tarballs smoke-tested against Warpcore first (it is current), then Synapse and Lockdown, then Vale.

### Split for parallel worktrees (4 agents + 1 integrator)

Steps 1 and 2 are a short serial start: the names have to exist before anyone builds on them. After that:

| Agent | Owns (only this agent edits these) | Does |
|---|---|---|
| **A · Tokens and themes** | `packages/tokens/**` (the three JSON sources, `tokens/themes/`, `scripts/*.mjs`, `examples/`, `package.json`), `docs/02-tokens.md`, `DESIGN.md` | Theme axis, roles, sizes, radius, fonts as values, the 8-mode contrast gate. Takes requests from B, C and D for tier-3 knobs and recipes, and adds them itself. |
| **B · Type, fonts, icons** | `packages/ui/src/styles/**`, `packages/ui/src/components/icon.tsx` and `icon-button.tsx`, a new icons folder, `packages/ui/package.json`, **`pnpm-lock.yaml`**, `tools/shadcn-material/**`, `packages/ui/components.json` | Geist, the 23 type utilities, scrims and solid menus in CSS, the Carbon set, the codemod. The only agent that adds dependencies. |
| **C · Existing primitives** | the existing files in `packages/ui/src/components/ui/*.tsx` and `components/chip.tsx`, with their tests | Button, Item (List Row), Tabs (Top Tab), Switch (Toggle), Input and Field (Text Field, Field Row), Empty, Sheet header, Avatar (Initial Tile), AppFrame nav (Dock Tab, Tab Bar), menus and dialogs losing the glass. |
| **D · New components** | new files only, in `packages/ui/src/components/ui/` (so `./*` exports them with no manifest change), each with its test and its own playground file under `apps/playground/src/views/` | Nav Item, Filter Chip, Metric, Needs You, Float Button, Accessory, Swipe Action, App Lockup, Toggle Row, Section Header, Banner, Composer, Chat Message, Artifact Card, Rail Item, Calendar Event. Can be two agents (mobile chrome; chat workspace) since every file is new. |
| **Integrator** | `packages/ui/src/index.ts`, `apps/playground/src/App.tsx` and `showcase.tsx`, `docs/03-components.md`, `docs/04` to `06`, `README.md`, `.dsa/baseline.json`, the release | Wires exports, playground sections and doc rows from what C and D hand over; runs the full CI list; owns the changeset for the major and the merge order (A, B, C, D). |

**Hot files, one owner each:** `global.json`, `semantic.json`, `component.json`, `contrast.mjs`, `check.mjs`, `build.mjs` (A); `styles/index.css`, `icon.tsx`, both `package.json` dependency lists, `pnpm-lock.yaml` (B); `button.tsx`, `item.tsx`, `app-frame.tsx` (C); `index.ts`, `showcase.tsx`, `docs/03-components.md`, `.dsa/baseline.json` (integrator).

**Safe for everyone:** a uniquely named `.changeset/*.md` per agent; new test files; new playground view files.

**Two couplings to plan for.** C and D both need tier-3 knobs and contrast recipes, which A owns: have them send A a list, not a patch. And C's nav work (Dock Tab, Tab Bar) and D's Float Button and Accessory share the bottom row: agree the slot names in the contract file first.
