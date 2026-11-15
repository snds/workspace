# Hand-off: U1 review fixes (Unicron 1.0, round 1)

_By Claude Opus 5.5 · Claude Code (cloud), 2026-11-13. Checkout `/home/user/unicron`, branch
`claude/keen-ritchie-q2hgb2`, 6 commits on top of `7b778e2` (c6f9748, 21001e6, 73bbaba, e56a3b3,
0bc29c3, 5a7b148). Nothing pushed. Working tree clean. No changeset._

## State

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test && pnpm -r pack --dry-run` | exit 0. Lint: the same 3 warnings as `main`. Contrast: 1241 gated measures pass in 8 modes, 261 named exceptions in 65 recipes. Vitest 36 files / 490 tests; codemod 34/34 |
| Browser suite (`PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium pnpm --filter playground test:motion`) | **75 / 75** (71 before + nesting ×2, 4px grid, loops under reduced motion) |
| Screenshots | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u1-fixed/`: foundations in all 8 modes, the 9 controls views + icons + showcase in warpcore / graphite and vale / stone, 1440 and 390 (56 files). Looked at: type rows, rules, checkbox, fields |

## Findings, one line each (all 17 were real)

1. **diff-added (must-fix):** fixed. `semantic.json` is the contract's neutral wash; `check.mjs` and `docs/02-tokens.md` follow; new recipes measure body text on both diff washes (stone misses named: added = contract role, removed = Figma critical-soft).
2. **Nesting:** fixed. The build computes the dark selector three dark boxes deep (dark, light, dark, light, dark); the ui `dark:` variant has the same reach at its old specificity (`:where()` nesting); docs say which depth fails and the fix (own ground class). Real-browser check added to the **playground browser suite**, not `pnpm test` (that job has no browser).
3. **Bare `rounded` 4px:** fixed. `--radius` sits in a plain `@theme` block (inline would read itself), so `rounded` reads the role (2px). Held by check.mjs, figma-parity.mjs, the browser check; docs updated.
4. **Legacy fields ungated:** fixed at the cause, not by exception. New `recipes/legacy-fields.mjs` gates what Input/Textarea/Select/NativeSelect/InputGroup/Toggle paint. Stone invalid ring 60% → 80% (2.67 → 3.81:1); graphite invalid border `/50` (2.92:1, a miss the reviewer did not list) → solid; box takes Figma's field fill `bg-surface-raised`, Select hover = the 6% wash laid on it. Remaining misses are Figma's own field (label on raised, graphite), named as the core's are.
5. **float-glyph-press:** fixed as suggested; graphite passes (92.3–92.6), exception narrowed to stone (85.5–85.8).
6. **Checkbox edge 1.3:1:** fixed. Edge is the label ink via knob `--c-checkbox-edge` (4.8–8.5:1), still the rule-box layer so the invalid edge draws over it; new gated kind `control-edge` (3:1); docs name the checkbox.
7. **App extension example:** fixed; it copies the core's two ground selectors, docs reworded, and check.mjs holds the example to them.
8. **Docs exceptions undercount:** fixed. The table is written from the run (`contrast.mjs --write-docs`); every run fails if it differs or an exception has no row.
9. **sheet.compact-radius 1.25rem:** fixed (`{radius}`); token lint now requires a `-radius` knob to be `{radius}`.
10. **Foundations off the 4px grid:** fixed (`md:items-start`; 172 → 2 off-grid boxes, the 1px/2px stroke bars themselves); a 1440-wide grid check added.
11. **Rules erased by a state's ring/shadow:** fixed with one unlayered composition rule; comment and DESIGN.md say how; three new rule rows held by the browser check.
12. **Progress pulses under reduced motion:** fixed at the cause for every variant-prefixed loop (class-attribute selectors in both reduced blocks); browser check added; spinner unit test updated to the new selectors.
13. **done_all:** → `checkmark--double`; false note replaced.
14. **front_hand:** → `user--feedback`; `pan_tool` keeps `stop-sign`. ui's AgentPrompt "Allow?" and the showcase's attention row (both from front_hand) moved too.
15. **lock_person:** → `user--access-locked`; `lock_reset` unchanged.
16. **Names as data:** fixed. `sync.mjs` writes `src/icons/material.gen.ts` (checked by `icons:check`); `@unicron/ui` exports `iconFromMaterial()`; consuming §4a and MAPPING.md have the step.
17. **Removed props:** fixed. Codemod rewrites `fill` to the `--filled` name where curated (bare, `{true}`, `{expr}`, `{false}`) and lists every other fill/weight/grade/opticalSize by line with what to do; `IconProps` omits `fill` (tsc: "Property 'fill' does not exist"); `currentColor` is written after the spread.

## Open, for Sean or later rounds

- **Lockdown's Rust templates and stored user templates** still carry Material names: add the migration (server constants at the source; `iconFromMaterial()` once on read) to Lockdown's rebuild plan. Not done here (another repo).
- **Edits outside a round-1 owner's files** (re-read in round 2): primitives' `input`, `textarea`, `select`, `native-select`, `input-group`, `toggle`, `checkbox`; controls' `float-button`; security's `agent-prompt`; overlays' `sheet` knob value; tokens' `contrast.mjs`, `check.mjs`, `build.mjs`.
- **The legacy fields' new fill** (`bg-surface-raised`, both grounds) is a visible change ahead of the TextField restyle; delete `legacy-fields.mjs` when round 2 replaces those classes.
- **Exceptions grew 249 → 261 measures**: new rows are body text on the diff washes (stone, +8) and the legacy field placeholder at rest and under hover (graphite, +8, Figma's own field miss); float-glyph-press narrowed (−4); all are listed in the generated docs table for Sean.
- **Nesting limit** stays real past three dark boxes for an unclassed `data-theme` box (documented).
- The unlayered rule composition replaces a raw `box-shadow` on any element with a `rule-`/`edge-` class (documented; none in the repo today).
- Not run: `pnpm ds:ratchet`, `--frozen-lockfile` install (no dependency changes), WebKit/Firefox.
