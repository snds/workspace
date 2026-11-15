# Hand-off: styles (Unicron 1.0)

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-13._

**Branch** `wt/styles`, worktree `/home/user/wt/unicron-styles`, 6 commits on top of `63c875c`. Nothing pushed. Working tree clean.

```
856d4c9 Playground: a views file that starts with "_" is shared parts, not a view
27fa203 Browser checks: PW_PORT moves the preview server off 4173
2d29cf8 shots: exact modes and single-element pictures
f0ec28b Screenshots script, browser checks for the shell and the foundations
adc1636 Playground shell: views from files, and a switcher for the two theme axes
4610a0f Stylesheet for 1.0: Geist, 23 type roles, rules, scrims, one focus ring
```

## 1. State in one screen

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test` in my worktree | **Passes** (exit 0). Lint: 3 warnings, the same 3 as `main`. 371 unit tests. |
| Motion browser checks, my worktree, `PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium` | **26 of 26 pass** |
| Shell browser checks (new), my worktree | **12 of 12 pass** |
| Foundations browser checks (new), my worktree | **3 of 24 pass. 21 fail, as expected:** the tokens they read are not in this worktree. |
| All browser checks on a scratch merge of `wt/styles` + `wt/tokens` (at `752d150`) | **61 of 62 pass.** The merge had no conflicts. The one failure is the no-glass check; it names three `backdrop-blur` classes that other owners' components still use (section 5). |
| Full gate on that same scratch merge | Fails on **one** unit test, not mine: `packages/ui/src/components/security/crown-jewel.test.tsx` pins `--protected: var(--g-neutral-950)`, which tokens 1.0 changed. Security owner or integrator updates it. |
| `pnpm ds:ratchet` | **Not run** (cannot run here). I checked my new files by hand: no `className` or `style` on a system component, no spread props, no raw `<button>` / `<input>` / `<select>`. |
| Browsers | Chromium 1243 only. **Not checked:** Safari, Firefox, a real phone, forced-colors mode. |

The scratch merge was a throwaway clone in the scratchpad. It is deleted. No worktree other than mine was touched.

**Screenshots** (the playground has no Figma frame for foundations, so I checked numbers, not pictures):

- `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/handoff/unicron/styles-shots/merged-with-tokens/` — 24 pictures from the scratch merge: Foundations in all 8 modes at 1440x900 and 390x844, plus Showcase and Motion in `vale-stone` and `warpcore-graphite`. `bar/` holds 4 pictures with the playground bar showing.
- `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/handoff/unicron/styles-shots/worktree-only/` — 4 pictures from my worktree alone. **Colors, type and rules are missing in these**, because the tokens are not there. That is expected.

Icons look broken everywhere (a Material name drawn as text, for example "ke" in the view picker). I removed the icon font import as asked. The icons work fixes it.

## 2. What I built

### Fonts
- `packages/ui/package.json`: added `@fontsource-variable/geist` and `@fontsource-variable/geist-mono` (both `^5.3.0`), removed `@fontsource-variable/inter`. `pnpm-lock.yaml` updated through the wrapper; the diff is only those three packages.
- `packages/ui/src/styles/index.css` imports both Geist packages. The Inter import and the `material-symbols/rounded.css` import are gone.
- **I left `material-symbols` in `dependencies`.** `components/icon.tsx` still imports its types in this worktree. The icons owner or the integrator removes it.

### Stylesheet (`packages/ui/src/styles/index.css`)

| Part | What it is |
|---|---|
| **Type** | One `@utility type-<role>` for each of the 23 roles. Each reads `--type-<role>-family`, `-weight`, `-size`, `-leading`, `-tracking`. `type-overline` sets capitals. The 9 mono and number roles set tabular figures. Old names kept as aliases: `type-page-title` → title, `type-section-title` → subtitle, `type-group-title` → label, `type-support` → caption. `type-measure` stays. The old `--type-*-size` / `-leading` values are removed. |
| **Base** | `body` takes `--surface-ground`, `--text-body` and the body type role. `color-scheme` follows the ground (`:root, .light` light; `.dark` dark). `* { outline-color: var(--ring) }` (was 50%). |
| **Focus** | `:focus-visible { outline: var(--stroke-emphasis) solid var(--ring); outline-offset: var(--stroke-emphasis) }` in the base layer. Inside `[data-slot="needs-you"]`, `--ring` is re-pointed at `--needs-you-on-fill`, so every ring drawn from `--ring` changes, however the control draws it. |
| **Rules** | `rule-t`, `rule-r`, `rule-b`, `rule-l`, `rule-box` (1 px, `--line-rule`), `rule-box-emphasis` (2 px, `--rule-color` or `--primary-fill`), `edge-l` (2 px, `--primary-fill`). All are inset shadows, on `--stroke-rule` / `--stroke-emphasis`. They compose in one `box-shadow`. Measured: every row is the same height with and without a rule. |
| **Scrims** | `scrim-sheet`, `scrim-dialog`, `scrim-menu` paint `--surface-scrim` at `--c-scrim-sheet` / `-dialog` / `-menu`. Measured on the scratch merge: graphite 50 / 60 / 32 %, stone 32 / 38 / 20 %. |
| **Touch** | `hit-area`: on a coarse pointer, a `::before` widens a small control to `--size-touch-min`. Measured: a 32 px control takes a touch across 44 px. |
| **No glass** | The stylesheet had no blur or frosted rule, so there was nothing to remove there. All of it lives in component files (section 5). |
| **Removed** | The `@property --c-icon-fill` / `--c-icon-wght` registrations, the "muted text gets icon weight 300" rule, and `--c-icon-opsz` on the status orb. |
| **Marks** | The status orb's dot and halo, and the indicator, lost `border-radius: 9999px`. They are squares now, per the contract. The indicator's 1 px inset ring reads `--stroke-rule`. |

`motion.css` is unchanged.

### Playground
- `apps/playground/src/App.tsx` — the shell. A bar with the view picker (`NativeSelect`) and the theme switcher (two `ToggleGroup`s), and the view below.
- `src/address.ts` — the address is the state: `?view=<name>&theme=<app>&ground=<graphite|stone>`, and `?chrome=0` to hide the bar.
- `src/registry.ts` — every file in `src/views/*.tsx` is a view (`import.meta.glob`, loaded on demand).
- `src/use-playground-theme.ts`, `src/theme-switcher.tsx` — apply and draw the two axes. The app axis sets `<html data-theme>`. The ground goes through next-themes (already in `main.tsx`, which I did not edit) to the `dark` or `light` class.
- `src/views/foundations.tsx` — 69 color swatches, 23 type specimens plus the 4 kept names, 18 spacing steps, radius (and all 7 Tailwind steps), strokes, sizes, 11 rule rows, 3 scrims, focus and touch specimens. **Every reading is measured from the page**, so it is true in each of the 8 modes; a token that did not arrive reads "not set". Text is from the Figma file ("Cabin for the 20th, confirmed", "Inbox // 012 unread").
- `src/views/showcase.tsx`, `src/views/motion.tsx` — two-line wrappers. `showcase.tsx` and `motion.tsx` themselves are untouched.

### Screenshots: `apps/playground/scripts/shots.mjs`
Usage is at the top of the file, and `--help` prints it.

```
pnpm build
PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium node apps/playground/scripts/shots.mjs <out-dir> \
  --views list-row,button --modes vale-stone,warpcore-graphite
```

- Writes `<view>__<theme>-<ground>__<w>x<h>.png`. Defaults: every view, all 8 modes, 1440x900 and 390x844, whole page, bar hidden.
- Builds nothing. Serves `dist` with `vite preview` on a free port, so two agents can run it at once.
- Waits for the view to mount, the theme on `<html>`, `document.fonts.ready`, images, then two frames.
- A failed picture is reported and the rest still run. Exit code 1 if any failed.
- Other options: `--themes`, `--grounds`, `--sizes`, `--viewport`, `--element <selector>`, `--chrome`, `--scale`, `--wait <selector>`, `--css <file>`, `--jobs`, `--base-url`, `--timeout`, `--no-touch`.
- Sizes under 600 px wide run as a touch phone (so `pointer: coarse` rules apply).

### Browser checks
- `apps/playground/playwright.config.ts` honors `PW_EXECUTABLE_PATH`. Without it the config is what it was, so CI does not change. `PW_PORT` (new, optional) moves the preview server off 4173.
- `tests/shell.spec.ts` (12 tests): the address, the switcher, the picker, **every view file mounts with no page error**, `?chrome=0`, a phone-width bar.
- `tests/foundations.spec.ts` (24 tests): the 8 Figma modes reach the pixels, every color role resolves, the 23 roles match the Figma text styles, rules add no height, scrims are never opaque, focus ring and touch target sizes, nothing blurs the backdrop. **Its expected numbers are Figma's, typed into the test.**

## 3. Decisions I made (not in the contract)

1. **`type-overline` and `type-meta` keep a default ink** (`--muted-foreground`, which is label ink). `type-support` keeps `--support-foreground`. The other roles set no color. Reason: these three names exist today with that ink, and other agents see that behavior in their worktrees. A color class on the same element wins. **Trap:** `type-overline` on a child does not inherit a color set on its parent; put the color class on the same element.
2. **`text-wrap`:** display, display-compact and title balance; lead, body, response and caption use `pretty`. This carries on what page-title, body and support did.
3. **The focus ring is a base-layer rule for every element.** A component that writes `outline-none` opts out. **Every existing control writes `outline-none` today, so none of them gets the new ring until its owner restyles it.**
4. **Rules include Tailwind's own shadow layers** in their list, so `rule-b` with a `ring-*` on the same element still draws both. In the built CSS the rule utilities sort after `ring-*` and `shadow-*`.
5. **`--rule-color` is a plain, inheriting property**, as the contract implies. It can be set on a parent.
6. **Extras:** `--edge-color` (optional color for `edge-l`, for a live-colored edge), and `on-needs-you` (the same ring re-point for a yellow fill that is not the Needs You block).
7. **An inset shadow sits under an element's children.** A child with a fill that reaches the edge covers the line. This is noted in the stylesheet.
8. **The scrim alpha is in the color** (`color-mix`), not in `opacity`, so `opacity` stays free for the fade.
9. **`hit-area` uses `::before`.** Tabs, Switch and Checkbox already use `::after`.
10. **I squared the status orb and the indicator in the stylesheet**, because that CSS is in my file and the contract says marks are squares. The orb's "working" state is now a square ring that turns. **I did not judge how that looks.** The chat owner should.
11. **Playground:** with no `?view=` it opens Foundations. The showcase draws once, in the current theme; the light and dark columns side by side are gone. A views file that starts with `_` is not a view.
12. **A view file may export its component any way:** default, `View`, the file name in PascalCase (with or without `View`), or the first exported component. I tested each shape, plus a view that throws and a file with no component.

## 4. What the integrator must do at merge

1. **Merge tokens before styles.** Then build and run `PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium pnpm --filter playground test:motion`. All 62 should pass once the blur classes are gone.
2. **`packages/ui/package.json` and the lockfile:** keep the two Geist packages, drop Inter, add `@carbon/icons`, drop `material-symbols`. Regenerate the lockfile with the wrapper.
3. **`crown-jewel.test.tsx`** fails with tokens merged (section 1).
4. **The no-glass check** will fail until `backdrop-blur` is gone from the components. Today it names `.backdrop-blur-2xl`, `.before:backdrop-blur-2xl::before`, `.supports-backdrop-filter:backdrop-blur-xs`. If a blur is ever wanted on purpose, change the test, do not delete it.
5. **Views:** each agent's `views/*.tsx` is picked up with no edit. `shell.spec.ts` then checks each one mounts. When `showcase.tsx` is retired, delete `views/showcase.tsx` with it; nothing else refers to it.
6. **The stylesheet still holds CSS for three components** that other owners are restyling: the AppFrame grid (`[data-slot="app-frame"]…`, reads `--c-app-frame-*`), the status orb (`--c-status-orb-*`) and the indicator (`--c-indicator-*`). If shell or chat changed structure or knob names, that CSS needs the matching edit. I changed nothing in the AppFrame block.
7. **`.dsa/baseline.json`:** my files should add nothing, but I could not run the ratchet.
8. **Docs to update** (I own none of them):
   - `docs/05-consuming.md` lines 53 and 57, and `packages/ui/README.md` line 13: "Inter" and "icon font" → Geist and Geist Mono.
   - `DESIGN.md` lines 21 and 90–103: the Inter line and the 8-role type table → the 23 roles.
   - `docs/03-components.md` conventions: one focus ring from the stylesheet; `rule-*`, `edge-l`, `scrim-*`, `hit-area`, `on-needs-you`; type utilities instead of `text-sm`.
   - `docs/06-contributing.md`: the playground is views in `apps/playground/src/views`, and `scripts/shots.mjs`.
9. **Optional:** add `"shots": "node scripts/shots.mjs"` to `apps/playground/package.json` (not my file). The CI job and script are still called `motion` / `test:motion` but now run three spec files.

No exports to add to `index.ts`. No tier-3 knobs or contrast recipes from me. No changeset.

## 5. Requests to other owners

| Owner | Request |
|---|---|
| **tokens** | None. I cross-checked the 206 variables the stylesheet reads against `wt/tokens` at `752d150`. All are defined, except nine that are optional or set at runtime, and each of those has a fallback (`--rule-color`, `--edge-color`, `--motion-shake-distance`, `--transform-origin`, the two panel heights, the three `--viewport-*`). `--type-measure: 72ch` is still defined in the stylesheet. |
| **icons** | Remove `material-symbols` from `packages/ui/package.json`. The stylesheet no longer reads or registers `--c-icon-*`. |
| **primitives** | To get the system focus ring, drop `outline-none` and the `focus-visible:ring-*` classes from Button, Toggle, Checkbox, Switch, Tabs and the rest. Text Field keeps `outline-none` and its inside border. Small controls can take `hit-area`. |
| **overlays** | Put `scrim-sheet` / `scrim-dialog` / `scrim-menu` on backdrops. Remove `backdrop-blur-*` from `dropdown-menu.tsx`, `select.tsx`, `dialog.tsx`, `sheet.tsx`. `select.test.tsx` pins the blur class, so it changes too. |
| **shell** | Remove the blur from `app-frame.tsx`. A needs-you `Accessory` should carry `on-needs-you` so focus rings inside it show. Tell the integrator what the AppFrame CSS block in the stylesheet should become. |
| **data** | The Needs You root needs `data-slot="needs-you"` (the focus ring depends on it). Rows: `rule-b` plus `data-selected:edge-l` compose. |
| **chat** | Look at the square status orb and indicator (decision 10). A 2 px live edge is `edge-l [--edge-color:var(--secondary-live)]`. |
| **security** | `crown-jewel.test.tsx` (section 1). |

## 6. Open questions for Sean

1. Should `type-overline` and `type-meta` keep a default label ink, or should no role set a color (as in Figma)?
2. The playground no longer shows light and dark side by side. Is one theme at a time, switched from the bar, enough?
3. The status orb as a square: keep, or is the orb the one round mark?

## 7. Not done, or not verified

- **Not verified after the real merge.** My evidence is a scratch merge with tokens only. Icons, primitives, overlays, shell, data and chat were not in it.
- **Not run:** `pnpm ds:ratchet`, CI, `pnpm install --frozen-lockfile`.
- **Not checked:** Safari, Firefox, real devices, forced colors, right-to-left.
- **No existing component uses the new utilities yet.** I left every component `.tsx` alone, as told. So the new focus ring, rules and scrims are proven on the Foundations view only.
- **No comparison with Figma pictures.** Foundations has no Figma frame. The type, color, size and scrim numbers are checked against the Figma read-out by the browser tests instead.
- Nothing in my task list is left unbuilt.
