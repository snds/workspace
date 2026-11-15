# Hand-off: foundation (Unicron 1.0, round 2)

_By Claude Opus 5.5 · Claude Code (cloud), 2026-11-14. Worktree `/home/user/wt/unicron-foundation`,
branch `wt/foundation`, 5 commits on top of `5a7b148` (the tip of `claude/keen-ritchie-q2hgb2` after
the round-1 fixes). Nothing pushed. Working tree clean. No changeset._

```
1c75c32 Docs: swatches and the plain-CSS sheet in 02-tokens
f26400b Playground: Swatches, Edges and Plain CSS views
857ef5e Icons: the eleven Carbon names the round-2 briefs ask for, and two better Material matches
52c96a9 Styles: edge-t and edge-b, the 2px primary edge along the top and the bottom
2bf3ac6 Tokens: twelve swatches for both grounds, and a plain-CSS sheet for extension frames
```

## 1. State

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test` | **exit 0.** Lint: the same 3 warnings as before (`run-trace.tsx:96`, `agent-prompt.tsx:222`, `:245`). Tokens: round-trip, the new foundation checks, Figma parity, contrast **1817 gated measures pass** (was 1241; +576 are mine, all pass), **261 named exceptions, unchanged**. UI: icons current (311 curated), map current, codemod 34/34, vitest **37 files / 495 tests** (+1 file, +5 tests) |
| Playground browser suite (`PW_PORT=4431 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium npx playwright test`) | **78 / 78** (the shell spec mounts my 3 new views with no page error) |
| `pnpm --filter @unicron/tokens pack --dry-run` | tarball holds `dist/plain.css` beside `dist/tokens.css` |
| plain.css in a real browser under a real CSP **header** (scratch script, section 7) | 9480 values compared in 15 modes + 5 `system` roots × 2 colour schemes: **0 differences, 0 CSP violations** |
| Views in a real browser (scratch script) | plain-css: 256 of 256 colours equal tokens.css in all 9 frames; edges: every row the bare row's height, no border, each edge's inset shadow present, composed with rules and with a hover ring; swatches: 12 chips painted |
| `pnpm ds:ratchet` | not run (cannot run here). My views put no `className` on a system component and use no raw `button`/`input` (they use plain `div`/`span`/`figure`/`pre`/`iframe` only) |

## 2. What I built (5.1b rows 54 to 57, and diff-added)

### 55 · Swatches: `swatch-01` … `swatch-12` (tokens)

| Role | Hue | Stone | Graphite |
|---|---|---|---|
| `swatch-01` | red 25° | `#BF534F` | `#FF9F97` |
| `swatch-02` | orange 55° | `#B55E07` | `#FCA466` |
| `swatch-03` | ochre 85° | `#967000` | `#E0B24B` |
| `swatch-04` | olive 115° | `#737C00` | `#B4C158` |
| `swatch-05` | green 145° | `#318639` | `#7DCB80` |
| `swatch-06` | jade 175° | `#00856E` | `#3ACEAE` |
| `swatch-07` | teal 205° | `#00828D` | `#0BCBDB` |
| `swatch-08` | azure 235° | `#007DAF` | `#54C3FD` |
| `swatch-09` | blue 265° | `#4E73CA` | `#98B9FF` |
| `swatch-10` | violet 295° | `#8166C4` | `#C1ADFF` |
| `swatch-11` | plum 325° | `#A45AA8` | `#E8A0EB` |
| `swatch-12` | rose 355° | `#B8537F` | `#FF9AC2` |

- **Solved, not picked.** Hues 30° apart in OKLCH from `hue.red` (25). Per hue and ground: the
  lightness that holds APCA Lc 62 (floor 60 + 2) on the lowest-contrast of the 8 surfaces of that
  ground (`surface-ground`, `surface-raised` × 4 apps), chroma 0.14 stone / 0.13 graphite or the
  sRGB edge where lower (ochre, olive, jade, teal, azure on stone; red, blue, violet on graphite).
  Measured: Lc 62.0 to 63.7 on the ground and 62.0 to 67.7 on raised, every mode.
- **Files.** `global.json` → `swatch.<hue>.{stone,graphite}` (`--g-swatch-red-stone`), each with
  its OKLCH and Lc in `$description`; `semantic.json` → `swatch-NN` (stone in light, graphite in
  dark). Tailwind: `bg-swatch-01`, `text-swatch-01`, `[--edge-color:var(--swatch-01)]`, and
  `bg-(--swatch-01)` (data-b's form) all work.
- **Recipes** (`scripts/recipes/foundation.mjs`, 72 recipes × 8 modes): each swatch as text
  (`text-label`, Lc 60) on ground and raised; as a mark (`solid`, Lc 30) on `primary-soft`, ground
  under hover, ground under pressed, raised under pressed. All pass; no exception.
- **check.mjs** (gated): 12 roles on both grounds reading their tier-1 hex, in the Tailwind map;
  each hue within 2° of 25 + 30n; neighbours ΔEOK ≥ 0.05; every swatch ΔEOK ≥ 0.1 from the
  needs-you yellow (the ochre on graphite is 0.134, the nearest).

### 54 · `@unicron/tokens/plain.css` (tokens)

- `build.mjs` writes `dist/plain.css`; `package.json` exports `./plain.css` and `./dist/plain.css`.
- Every tier in every mode on the same selectors as `tokens.css`; no `@theme`, no nested style rule,
  no `@import`, `url()`, `@font-face` or `data:`. The font roles (`--font-sans`, `-mono`,
  `-heading`), which tokens.css hands to Tailwind only, are `:root` variables here. Tailwind's
  `--color-*` names are not in it: a frame writes `var(--surface-raised)`.
- **One addition:** `<html class="system">` follows `prefers-color-scheme` (one
  `@media (prefers-color-scheme: dark)` block re-declaring the graphite roles and knobs on
  `:root.system:not(.light)` and on an unclassed `[data-theme]` box inside it). Lockdown B2: "Light
  or dark follows the browser"; the brief's first draft of L-30 asked for exactly this switch.
- **check.mjs** (gated): a small parser walks the file (closed comments, flat rules of custom
  properties only, balanced parentheses, exactly that one `@media`), bans the fetch/Tailwind
  constructs, checks it declares exactly tokens.css's properties plus the 3 font roles, and
  resolves **2400** role and knob values against tokens.css in the 8 modes, the 2 defaults, and on
  a `system` root. Mutation-tested: nesting, `@import`, a dropped graphite line, a changed hex, a
  wrong system value each fail it.

### 56 · `edge-t`, `edge-b` (ui stylesheet)

- `edge-t`: `inset 0 var(--stroke-emphasis) 0 0 var(--edge-color, var(--primary-fill))`;
  `edge-b`: the same at `-stroke-emphasis`. Each in its own registered layer (`--rule-edge-t`,
  `--rule-edge-b`, `inherits: false`), added to every composed rule list and to the unlayered
  composition rule, so `edge-t edge-b`, `edge-l edge-b`, `rule-b edge-t`, a hover ring beside an
  edge all draw; none adds height (browser-checked: every row 44 px).
- Test: `packages/ui/src/test/edges.test.tsx` (reads the stylesheet; css is off in vitest).
  (Put in `src/test/` because `copy-styles.mjs` would ship a test placed in `src/styles/`.)

### 57 · Icons (names.json, generated data, the codemod map)

- Added to `extras` (sorted, one line each): `badge`, `category`, `chart--network`, `currency`,
  `data-backup`, `information--square`, `recently-viewed`, `side-panel--close`,
  `side-panel--open`, `task--approved`, `warning--diamond`. 300 → 311 curated. Regenerated
  `data.gen.ts`, `material.gen.ts`, `MAPPING.md`, the map's `_curated`.
- Sources: Synapse SY-25 and Warpcore N-18 lists in the revised briefs; **Lockdown's revised brief
  has no list** in its #57 row ("the icons named in the briefs"), so I took the L-31 list from the
  brief's first draft (workspace git `bec1fc15`/`248312e2`) plus every Carbon name the revised
  brief writes in backticks (all already curated). Every other name in the three lists was curated.
  **Warpcore's `work` is not a Carbon name**: it is the Material name, already mapped to `portfolio`.
- Map changes (better matches now curated): `history`, `history_edu` → `recently-viewed` (Carbon's
  `history` is a dotted circle; `recently-viewed` is Material's clock with a turning-back arrow, and
  Synapse names it for History); `left_panel_close` / `left_panel_open` → `side-panel--close` /
  `side-panel--open` (a left panel plus an arrow, as Material draws it; Synapse names them). The
  right-hand pair keeps Figma's `open-panel--right` glyphs. Nothing else had a clearly better match
  (`backup` keeps `cloud--upload`, the same drawing; `badge` keeps `user--identification`, the ID
  card; `category` keeps `categories`; `hub` keeps `chart--relationship`; `report` keeps
  `warning--hex`).

### diff-added

Already the contract's neutral wash on this branch (`c6f9748`, round-1 fixes): semantic.json,
check.mjs pin, `body-diff-added` recipe, docs. It is **not** in the Figma parity snapshot (not a
Figma role), so the snapshot was not touched. Nothing to change.

### Views (`apps/playground/src/views/`)

- `swatches.tsx` (`?view=swatches`): the twelve with measured hex and hue; as 8px squares on
  ground, raised, primary-soft (with edge-l), pressed wash; per swatch: square + name, 2px bar,
  edge-t tile, words, measured ink. Names are Vale's frames' (Personal, Work, US holidays, the
  week-46 events).
- `edges.tsx` (`?view=edges`): 13 rows (bare, each edge, combinations, with rules, `--edge-color`
  live and swatch, a hover ring) printing measured height and line count; uses: a November 2026
  month grid (today THU 12 with `edge-b` while WED 18 is the picked primary block, Vale 1.3), a
  selected row (rule-b + edge-l), a Dentist tile edged in swatch-07.
- `plain-css.tsx` (`?view=plain-css`): 9 iframes (8 modes + lockdown `system`) whose only policy
  is `default-src 'none'; style-src 'self'` and whose only sheet is plain.css; reads every declared
  colour inside the frame and compares with the page's tokens.css; chips painted from the frame.
- `_foundation.tsx` / `_foundation-read.ts`: shared parts (not views).

## 3. Exports to add to `packages/ui/src/index.ts`

**None.** No new ui component. (`@unicron/tokens` gains the `./plain.css` export; that file is mine
and is done.)

## 4. Rows for docs (integrator-owned)

- `docs/03-components.md`, conventions list: "**Edges:** `edge-l`, `edge-t`, `edge-b` draw the 2px
  `primary-fill` edge (or `--edge-color`) inside the box; each has its own layer and composes with
  the `rule-*` utilities and with a state's ring." No module rows (no new module).
- `DESIGN.md` role list: add `swatch-01` … `swatch-12` ("a person's colour: a bar, edge or square;
  never a status, never a fill behind text").
- `docs/05-consuming.md`: a line for a page with no Tailwind: link `@unicron/tokens/plain.css`, use
  the roles by name, `class="system"` follows the browser.
- `docs/02-tokens.md` is done (sections Swatches and Plain CSS; tiers table, outputs, Tailwind map,
  recipes list).

## 5. What breaks for the apps

Nothing that compiles today stops compiling. Things that change behaviour:

- **Codemod output changes** for `history`, `history_edu` (→ `recently-viewed`) and
  `left_panel_close/open` (→ `side-panel--*`): Vale, Lockdown, Synapse, Warpcore use them 1 to 2 times
  each (`_usage`). An app already migrated with the old map keeps `history` / `open-panel--*left`.
- **Three more "same word" names**: `badge`, `category`, `history` are now curated Carbon names whose
  right Material match is another icon. A Material string the codemod cannot reach (Lockdown's Rust
  templates and stored user templates) now type-checks and draws Carbon's own glyph. Translate with
  `iconFromMaterial(stored)` **before** `isIconName(stored)`, as MAPPING.md already says.
- Every element with a `rule-*` or `edge-*` class now has two more (transparent) layers in its
  box-shadow list. Nothing reads that list as a string except the browser tests, which use
  `toContain` and pass.

## 6. Decisions no source states

1. **Start hue 25°** (= `hue.red`, the system's existing red angle), so the set is a named family
   (red, orange, ochre … rose) and its yellow is an ochre at 85°, 22° off the needs-you yellow.
2. **Target Lc 62**, 2 above the text floor, so a small drift in a theme surface does not drop a
   swatch under 60. Chroma caps 0.14 / 0.13 keep the twelve close in weight.
3. **Tier 1 named by hue** (`swatch.red.stone`), tier 2 numbered (`swatch-01`): numbered keys sort
   10, 11, 12 first in JS objects; the hue names also say what each is.
4. **Swatches are the same in every app** (like `critical`), solved against all four apps' surfaces.
5. **Swatch recipes** cover marks on primary-soft and under hover/pressed washes, so data-a,
   data-b and shell-chrome need not repeat them.
6. **check.mjs thresholds** ΔEOK 0.05 (neighbours) and 0.1 (from the yellow) are my calls; 0.05 is
   the contrast script's own "same at a glance" reading aid.
7. **plain.css carries tier 3 knobs too** ("every role in every mode" read as everything tokens.css
   declares), and **`system` is opt-in** (a class on the root), so a root with no class means stone
   in both sheets, as the contract says.
8. **edge-t/edge-b get their own layers** (not a shared `--rule-edge`), so all three edges compose.
9. **Lockdown's icon list** taken from the brief's first draft (section 2, 57).
10. The two map changes in section 2, 57; the right-hand panel pair kept on Figma's glyphs.

## 7. Requests to other owners

| Owner | Request |
|---|---|
| **integrator** | Union `packages/ui/src/icons/names.json` (my 11 lines are in `extras`; chat added `stop--filled--alt` to `ui`), then `pnpm --filter @unicron/ui icons:build` and commit the regenerated `data.gen.ts`, `material.gen.ts`, `MAPPING.md`, map `_curated`/`_same_word`. Docs rows in section 4. Changeset lines: tokens minor-in-the-major: "`swatch-01` … `swatch-12` roles (`bg-swatch-01` …); `@unicron/tokens/plain.css` for a page with no Tailwind"; ui: "`edge-t`, `edge-b`; 11 more Carbon icons; the codemod maps `history` → `recently-viewed`, `left_panel_*` → `side-panel--*`". My contrast file adds **no** exception, so `SUMMARY` in contrast.mjs needs nothing from me |
| **icons owner** (or integrator) | `codemod/sync.mjs` `SAME_WORD_NOTE`: add `badge: "an award ribbon"`, `category: "a tree of boxes"`, `history: "a dotted circle round clock hands"`. MAPPING.md says "a variant of the same idea" for those three until then. I did not edit `sync.mjs` (not mine) |
| **data-b** | Your `bg-(--swatch-NN)` classes now resolve. `bg-swatch-NN` also exists if you prefer the utility. `edge-t` is the 2px edge; your Tile's 4px top bar stays your own part |
| **data-a, shell-chrome** | A swatch square (ListRow marks, NavItem `swatch`): `bg-swatch-NN size-2`. Its contrast on primary-soft and under the washes is already gated in `foundation.mjs`. Today in a month grid while another day is picked: `edge-b` |
| **tokens / contrast owner** | Consider a must-differ row for `swatch-01` vs `critical-text` (graphite ΔEOK 0.020: the same colour) |
| **Lockdown rebuild** | Extension frames: `<html data-theme="lockdown" class="system">` + `plain.css` from the extension's own origin; Geist as files from that origin |

## 8. Not done, not verified (plainly)

- **No Figma PNG exists for any of this** (swatches, edges, plain.css are not on the components
  page; the calendar bar in Figma is `primary-fill` / `line-rule`, no swatch). I compared the views
  with the rules and briefs, not with a drawing. Nothing differs from a Figma drawing because there
  is none.
- **WebKit / Safari / Firefox not run.** plain.css uses `:not()` with complex selectors (as
  tokens.css already does) and one `@media`; standard in Safari 9+. Not seen in WKWebView or a real
  extension frame.
- **The CSP-header browser check and the views check are scratch scripts, not in the repo**
  (`apps/playground/tests/**` was styles' in round 1; I added no spec there). Scripts:
  `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/foundation/browser/plain-csp.mjs`,
  `.../browser/views-check.mjs`, `.../browser/icons-check.mjs`; the swatch solver
  `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/foundation/swatch-solve.mjs`
  (`node swatch-solve.mjs start=25 target=62`). The solver is not checked in either; the values'
  method is in `global.json` descriptions and docs, and the gates hold the result.
- The playground's plain-css asset is Vite-minified; the raw `dist/plain.css` is what the scratch
  CSP-header check and check.mjs test.
- `pnpm ds:ratchet`, `--frozen-lockfile` install: not run (no dependency change).
- The swatch mapping (server colour → nearest swatch) is app-level; not built or tested here.

**Screenshots**: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2/foundation/`
— `swatches`, `edges`, `plain-css`, `icons` in `warpcore-graphite` and `vale-stone`, at 1440x900 and
390x844 (16 files), plus `icons-extras__default__crop.png` (the extras group with the 11 new icons).
Looked at: all four desktop pictures in both modes and the phone edges / plain-css pictures; no
overflow at 390 except the code sample, which scrolls inside its own box.

## 9. Questions for Sean

1. **The red swatch is critical-text on graphite** (`#FF9F97` vs `#FF978A`, ΔEOK 0.020): both were
   solved to the same contrast at the same hue. Keep it (a calendar's red is never an error), or
   start the set 15° over (reds at 10° and 40°, the ochre moves to 100°, nearer the yellow)?
2. Swatches at Lc 62 read **pastel on graphite** and mid-dark on stone. Stronger (lower Lc as
   marks only) or as is?
3. plain.css: should a root with no ground class **follow the browser by default** instead of the
   opt-in `system` class? (The contract's model says no class = stone; I kept that.)
4. Codemod: `left_panel_*` now draw arrows (`side-panel--*`) while `right_panel_*` keep Figma's
   `open-panel` glyphs. One family for both sides?
