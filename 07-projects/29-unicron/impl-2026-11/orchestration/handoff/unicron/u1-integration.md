# Hand-off: U1 integration (Unicron 1.0, round 1)

_By Claude Opus 5.5 · Claude Code (cloud), 2026-11-13. Integrator. Checkout `/home/user/unicron`,
branch `claude/keen-ritchie-q2hgb2`, 11 first-parent commits on top of `63c875c` (4 merges + 7
integration commits). Nothing pushed. No changeset. Working tree clean._

## 1. State in one screen

| Check (final tree, `7b778e2`) | Result |
|---|---|
| `pnpm tokens:build` | exit 0 (global 134, semantic 99, component 128, 23 type roles, 4 app themes) |
| `pnpm typecheck` | exit 0 (tokens syntax 11 scripts, ui + tests, playground) |
| `pnpm lint` | exit 0, 3 warnings: the same 3 as `main` (`run-trace.tsx:96`, `agent-prompt.tsx:222`, `:245`) |
| `pnpm lint:tokens` | exit 0 (227 tier-2/3 tokens, 4 theme files × 28 slots, 23 type roles, 102 files no colour literals, 65 no motion literals) |
| `pnpm build` | exit 0 |
| `pnpm test` | exit 0. Tokens: round-trip, Figma parity (210 colours, 140 slots, 23 type roles, sizes, radius, 18 spacing steps), contrast (1149 gated measures pass in 8 modes; 249 named exceptions reported; 264 report-only). UI: icon data current (297), icon map current (323 names, 8 unmapped), codemod 31/31, vitest 35 files / 486 tests |
| `pnpm -r pack --dry-run` | exit 0. `@unicron/ui` tarball holds `codemod/{cli,icons,lex}.mjs`, `MAPPING.md`, `material-to-carbon.json`, `NOTICE`; no `codemod/test`, no `sync.mjs` |
| Browser checks: `cd apps/playground && PW_PORT=4394 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium pnpm test:motion` | exit 0, **71 / 71** (motion 26, shell 21, foundations 24), including "no glass" |
| `pnpm ds:ratchet` | not runnable here. Read instead (section 5): no category grows; every remaining hit is in the old `showcase.tsx` |
| Pixel check (my script, Chromium) | **164 / 164** role swatches equal the Figma hex table in all 8 modes |
| Font check (CDP `getPlatformFontsForNode`) | all 23 type roles drawn by the **Geist / Geist Mono web fonts**, no system fallback; sizes, weights, leading, tracking, caps and tabular figures match figma-tokens.md §6 |
| Icon check | 599 icons on `?view=icons`: all `viewBox="0 0 32 32"` SVG paths, no text, none missing, no Material font face |

## 2. Merge notes

Order: `wt/tokens` (752d150) → `wt/styles` (856d4c9) → `wt/icons` (bb35488) → `wt/controls`
(e59ddfb), each `--no-ff`. All four worktrees were clean; nothing to commit there.

| Merge | Conflicts | Resolution |
|---|---|---|
| tokens | none | |
| styles | none | |
| icons | `apps/playground/src/App.tsx`, `packages/ui/src/styles/index.css` | Took styles' version of both. Icons' edit to App.tsx was a Material→Carbon name swap in the old shell, which styles replaced; styles' new shell, switcher and views use no `Icon`. In index.css both removed the Material import; styles' adds Geist. |
| controls | `packages/ui/src/components/ui/checkbox.tsx` | Took controls' (it draws its own inline SVG marks; icons had only swapped the glyph name). |

- `packages/ui/package.json` merged with no conflict and holds both sides: the two Geist packages
  (Inter gone), `@carbon/icons` devDependency (material-symbols gone), `bin`, `files`, the icon
  scripts. `pnpm-lock.yaml` also auto-merged; regenerating with
  `upnpm.sh /home/user/unicron install` changed **nothing** in it (it already matched). The
  wrapper restored the `@snds/dsa` line and its lock blocks.
- `pnpm-workspace.yaml` gains `ignoredBuiltDependencies: ["@carbon/icons"]` (icons hand-off: its
  postinstall is IBM telemetry).

## 3. What I fixed (integration commits)

| Commit | What |
|---|---|
| `497dfe4` | Workspace: ignore `@carbon/icons`' postinstall. |
| `dba1793` | Removed `--c-icon-fill/-wght/-grad/-opsz` and `--c-crown-jewel-icon-fill/-icon-wght` from `component.json`; removed the dead writes in `crown-jewel.tsx`, `risk-tier-badge.tsx`, `app-frame.tsx` (current nav item). The badge's `motion-reduce:[&>svg>text]` hook went with them. `risk-tier-badge.test` pinned that hook: now it pins "no icon-font hooks" and adds a test that the loading pulse stops under reduced motion. `check-draw.tsx` and a status-orb test comment no longer mention a font. `build.mjs` comment example changed from `{icon.fill}` to `{scrim.sheet}`. |
| `8c37c02` | **No glass** (Sean's decision record: "No glass"; contract §1.5). DropdownMenu and Select lists drop `bg-popover/70` and the `before:backdrop-blur-2xl` frost layer → solid `bg-popover`. Dialog and Sheet backdrops: `bg-black/10 supports-backdrop-filter:backdrop-blur-xs` → `scrim-dialog` / `scrim-sheet`. Legacy AppFrame nav capsule: blur and saturate removed, solid. `select.test` "is a menu's frosted glass" → "is a solid menu surface, never frosted glass". This made the foundations "no glass" browser check pass. |
| `5999768` | `index.ts` exports `CoreIconName`, `IconSize`, `UnicronIconRegistry`, `registerIcons`, `isIconName`, `iconNames` (icons hand-off). `run-trace.tsx` read `--type-support-leading`, which 1.0 no longer emits → `--type-caption-leading` (found by my "every var() is defined" scan). `crown-jewel.test` pins `--protected: var(--text-body)` (the one failing test every hand-off named). |
| `cc7b944` | **CrownJewel re-map** (found in the screenshots): the surface inverted the page by re-mapping only the shadcn names, so the restyled Skeleton (which paints `surface-raised`) drew graphite bars on the light crown-jewel surface. The surface now also re-maps `surface-ground/-raised`, `line-rule`, `text-body/-secondary/-label`, `primary-fill/-on-fill` onto its existing knobs; the test pins them; the spec table says so. Risk-tier spec updated to Carbon (no fill, no weight axis, `rule--cancelled`). Verified by a re-shot: the bars are now the light wash. |
| `9dc95aa` | Docs (integrator-owned): DESIGN.md rewritten for 1.0; README, `packages/ui/README`, principles (four products; rule 1 names the app-theme exception), consuming (Geist, `data-theme`, an Icons part: codemod, `registerIcons`, the registry), 03-components (rows for button, float-button, switch, checkbox, badge, skeleton, progress, spinner, icon; conventions: one focus ring, rules, states, needs-you kinds, long press; menus solid), 04-patterns logs the reversed 2026-10-15 glass decision, 06-contributing (1.0 token lint rules, Figma parity, exceptions, views, browser checks, shots). `docs/02-tokens.md`: one row (`--c-icon-*`) removed because the knobs are gone. Playground `package.json` gains `"shots"`. |
| `7b778e2` | `component.json`: the skeleton row knob's description says "least height" (controls hand-off). |

Checks I ran that found nothing to fix:

- **Every Tailwind class compiles.** Tailwind's own scanner + design system (`candidatesToCss`) over
  `packages/ui/src` and `apps/playground/src`: every utility-shaped candidate in a class string
  compiles against the merged theme; the 86 that do not are plain words, icon names and the plain
  `.motion-*` classes in `motion.css`.
- **Every `var(--…)` is defined.** All variables read in ui, its stylesheets and the playground are
  defined by `tokens.css` or the stylesheet, set at run time (Base UI, style props), or have a
  fallback (`--edge-color`, `--motion-shake-distance`). The only miss was run-trace (fixed).
- **Type utilities resolve.** 23 roles × 5 variables = 115 `--type-*` in `tokens.css`; every
  `var(--type-…)` the stylesheet reads exists; the browser shows Figma's values.
- **Knob notes.** The tokens build printed no "re-declares a component.json knob" note.

## 4. Screenshots

All in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u1/`
(42 files, taken from the final build, `<view>__<theme>-<ground>__<w>x<h>.png`, whole page).

| Pictures | What I saw |
|---|---|
| `foundations__*__1440x900.png` (8 modes) | Swatches equal Figma (sampled: 164/164). Titles Geist Bold, labels Geist Mono with the slashed zero. Rules: every row 44 px, with or without a rule. Scrims dim the text under them crisply (no blur). Focus specimens, `hit-area` 32 → 44. |
| `foundations__*__390x844.png` (8 modes) | One column, nothing cut off or overflowing; same readings. |
| `showcase__*__1440x900.png` (8 modes) | Each app's identity colour on Primary buttons, switches, selection; Carbon icons everywhere (no ligature letters left). The old primitives (inputs, tabs, select, item, avatar, dialogs, security set) still look partly old, as expected for round 2. Menus solid. Synapse's Primary and Destructive buttons read nearly alike (magenta vs red; tokens hand-off "must differ" table). |
| `button__{warpcore-graphite,vale-stone}` | Matches `shots/unicron/button.png`: primary fill, ink outline, text, critical fill, mono caps labels, 16 px Carbon icons 8 px from the label, needs-you kinds on the yellow. |
| `float-button__…` | Matches `float-button.png`: neutral raised + hairline / primary fill, M 44 and L 48, square; `current` is inverted ink. |
| `switch__…` | Matches `toggle.png`: 44 × 24, square knob, primary on / raised off. |
| `checkbox__…`, `badge__…`, `progress__…`, `skeleton__…`, `kbd__…` | Render as the controls hand-off describes (no Figma PNG for these). Segmented bars 4 px / 2 px gap in live, primary, critical and budget tones; badges square mono caps; skeleton rows over hairlines. |
| `icons__…` | Figma's 57 then the rest, Carbon at 20 and 16. |

My crops and contact sheets (scratch): `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/u1/view/`.
Check scripts: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/u1/{verify.mjs,twcheck.mjs,vars.py,dsa-read.mjs}`;
logs in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/u1/final/`.

## 5. ds:ratchet, by reading

`dsa-read.mjs` parses every `apps/**/*.tsx` (tests excluded) with TypeScript and counts props on
JSX elements imported from `@unicron/ui`, raw controls, and local components named like a system
export.

| Count | `main` (63c875c) | merged | baseline.json |
|---|---|---|---|
| className on a system component | 14 | **12** | 13 |
| style overrides | 0 | 0 | 0 |
| spread props | 0 | 0 | 0 |
| raw `<button>`/`<input>`/`<select>`/`<textarea>` | 5 | 5 | 0 |
| look-alikes | 0 | 0 | 0 |

Every remaining hit is in `apps/playground/src/showcase.tsx` and existed on `main`. No new view
file, App shell or theme switcher adds any. The new components put no `className` on another
system component. **My counter is not dsa:** it reads 14 / 5 on main where the baseline says
13 / 0, so dsa counts differently (probably raw elements passed as `render` props). The direction
is reliable (nothing grew); the absolute numbers are not.

## 6. Open issues

1. **`diff-added` is `{primary-soft}`.** Contract §1.4 now says a neutral wash,
   `color-mix(in oklab, {text-body} 8%, {surface-ground})` (cross-app decisions §11: Synapse's
   `primary-soft` and `critical-soft` read as one colour). The tokens branch built the earlier
   value. Round 2's foundation agent owns `diff-added`; I left it.
2. **Crown jewel on graphite:** "This item could not be decrypted." is `critical-text` (#FF978A)
   on the inverted light surface, which is low contrast. It is not new: the old dark `destructive`
   was red.200 on neutral.25. The re-map does not cover `critical-*`; the security round should.
3. **Contrast exceptions**: 249 named exceptions are reported for Sean (the tokens hand-off §7 and
   controls §6 list them). They pass the gate only because they are named Figma values.
4. **Synapse primary vs critical** and **Lockdown primary-soft vs success-surface** look alike
   (tokens hand-off, must-differ table). Visible in the showcase.
5. **The needs-you yellow as a small mark on stone** (indicator, status orb) has no lightness
   contrast; visible in the showcase's item indicator.
6. **Old components still look old**: inputs, select, tabs, item, avatar, dialog and sheet
   chrome, the AppFrame capsule (now solid but still rounded-full and shadowed), security set.
   Round 2. The stylesheet still holds the AppFrame, status-orb and indicator CSS blocks.
7. **`packages/ui/package.json` `files` lists `LICENSE`, but there is no `packages/ui/LICENSE`**
   (true on `main` too). The tarball has `NOTICE` and no LICENSE.
8. **Versions** are still `@unicron/ui` 0.24.0 / `@unicron/tokens` 0.16.0; no changeset, as told.
   The changeset notes are in the four hand-offs (tokens §5.7, icons §6.6, controls §5).
9. Not added (optional in the icons hand-off): an `exports` entry for
   `codemod/material-to-carbon.json` for Lockdown's stored template icons.
10. `docs/specs/security/risk-tier-badge.md` still says "Material Symbols" in the **Compose
    (Android)** row: it describes a native Android build, so I left it for Sean.
11. Not run or not checked: `pnpm install --frozen-lockfile` (CI), `pnpm ds:ratchet`, the
    `design-detect` job, WebKit / Safari / Firefox, real devices, forced colors. The
    `secret-field` clipboard-timer test the tokens agent saw flake passed in all 3 of my full `pnpm test` runs.

## 7. What a reviewer should distrust

- **I edited files other owners own**, as integration fixes: overlays' `dialog`, `sheet`,
  `dropdown-menu`, `select` (+ test); security's `crown-jewel` (+ test), `risk-tier-badge`
  (+ test); shell's `app-frame`; chat's `run-trace`, `status-orb.test`; tokens' `component.json`,
  `build.mjs` comment, `docs/02-tokens.md` (one row). Round-2 owners should re-read these diffs.
- **The crown-jewel re-map is my design call**: which knob each 1.0 role takes (`surface-raised`
  → the 12 % muted wash). It looks right in the showcase; no contrast recipe measures it.
- **The pixel check samples swatches the Foundations view paints from the same tokens.** It proves
  the cascade reaches the pixels with Figma's hex in each mode. It does not prove a component uses
  the right role.
- **The font check is Chromium only.** WKWebView (the Mac apps) was not checked.
- **DESIGN.md is my rewrite** from the contract and hand-offs, not Sean's words. I also wrote
  "Vale (formerly Mailbird)" in four docs. The repo map implies Vale is the mail app's new name
  ("the Vale name is missing" from docs that say Mailbird); Sean has not confirmed it here.
- **The ds-ratchet numbers are my approximation** (section 5).
- The lockfile was not regenerated in any way that changed it. CI's frozen install was not run
  here.
