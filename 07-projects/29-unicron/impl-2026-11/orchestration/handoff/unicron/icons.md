# Hand-off: icons (Carbon)

_By Claude Fable 5.2 · Claude Code (cloud), 2026-11-13. Worktree `/home/user/wt/unicron-icons`, branch `wt/icons`, 6 commits on top of `63c875c`, nothing pushed._

**Short version.** Icons are IBM Carbon now, drawn as inline SVG. The Material Symbols font, its dependency and the `fill` / `weight` / `grade` / `opticalSize` props are gone. There is a map from 323 Material names to Carbon, a codemod that applies it, and a dry run of that codemod on a copy of each of the four apps. All six checks pass in my worktree. Three things need the integrator before the apps can use it: two lines in `index.ts`, the changeset, and a decision on five mapping choices listed under "For Sean".

Pictures and codemod reports (temporary, they go with the session): `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/handoff/unicron/icons-shots/`

## 1. What I built

| Piece | Where | What it is |
|---|---|---|
| Curated set | `packages/ui/src/icons/names.json` | 297 names in four groups: `figma` 57 (Figma's order), `ui` 5, `apps` 192 (every other map target), `extras` 43. |
| Build script | `packages/ui/scripts/build-icons.mjs` | Reads `names.json` and `@carbon/icons` 11.92.0 (`svg/32`), writes `src/icons/data.gen.ts`. Same input gives the same file. `--check` fails when the file is stale. It stops on a name Carbon lacks, a duplicate, or an element or attribute `Icon` does not draw. |
| Generated data | `packages/ui/src/icons/data.gen.ts` | `CoreIconName` (the union), `iconData` (name → inner SVG markup), `CARBON_ICONS_VERSION`. 96 KB, 31 KB gzipped. Checked in. |
| Registry | `packages/ui/src/icons/registry.ts` | `registerIcons()`, `isIconName()`, `iconNames()`, the `UnicronIconRegistry` interface, `IconName`. Turns markup into elements; nothing is injected. |
| Component | `packages/ui/src/components/icon.tsx` | `<Icon name size label tone />`. `<svg viewBox="0 0 32 32" fill="currentColor" data-slot="icon">`. `size`: `"md"` 20 px (default), `"sm"` 16 px, or a number. `aria-hidden` unless `label` is given, then `role="img"`. |
| IconButton | `packages/ui/src/components/icon-button.tsx` | The `fill` prop is removed. Nothing else changed. |
| Spinner | `packages/ui/src/components/ui/spinner.tsx` | An inline SVG arc on the icons' 32 grid with their 2 px line. `data-slot="spinner"`, `role="status"`, `label` kept. Its props are now svg props plus `label` (`SpinnerProps`), not `IconProps`. |
| Map | `packages/ui/codemod/material-to-carbon.json`, `MAPPING.md` | 323 Material names: 315 map to 246 Carbon icons, 8 map to `null` with a note. `MAPPING.md` is the table (material, carbon, where used, note). |
| Codemod | `packages/ui/codemod/cli.mjs`, `icons.mjs`, `lex.mjs` | `unicron-codemod icons <dir> [--dry] [--ext tsx,ts,jsx,js]`, plus `--map`, `--tag`, `--type`, `--force`, `--verbose`, `--json`. Node built-ins only. It is the `bin` of `@unicron/ui` and ships in the tarball. |
| Codemod tests | `packages/ui/codemod/test/` | 31 tests with `node --test`, 6 fixtures. Not shipped. |
| Map upkeep | `packages/ui/codemod/sync.mjs` | Checks the map against `names.json`, writes the map's derived keys and `MAPPING.md`. Not shipped. |
| shadcn transform | `tools/shadcn-material/` | `icon-map.json` maps Lucide to Carbon. The loader maps to `<Spinner />`. No font manifest any more. |
| Playground view | `apps/playground/src/views/icons.tsx` | Every curated icon at 20 and 16 with its name, and the sizes. The styles agent's registry picks it up as `?view=icons` at merge. In my worktree nothing registers it. |
| Other | `NOTICE`, `packages/ui/NOTICE`, `packages/ui/components.json`, `packages/ui/package.json` | Carbon attribution; `iconLibrary: "carbon"`; `bin`, `files`, scripts, `@carbon/icons` as a devDependency, `material-symbols` removed. |

`packages/ui` test script is now: `pnpm icons:check && node --test "codemod/**/*.test.mjs" && vitest run`. After a change to `names.json` or the map: `pnpm --filter @unicron/ui icons:build`.

### The sweep (this repo)

I ran the codemod on `packages/ui/src` (78 sites, 22 files) and `apps/playground/src` (43 sites, 4 files), then fixed by hand what it reported:

- `fill`, `weight` removed at 8 call sites.
- Where the old design drew a **filled** glyph, I used Carbon's filled icon so the look holds: StatusOrb (`time--filled`, `pause--outline--filled`, `checkmark--filled`, `stop--filled`, `warning--filled`), `CrownJewelMark` and the secret-field gate (`locked--filled`), the playground's pinned toggle and heart.
- `AgentPrompt`'s timer shows `time` in both states. Carbon has no struck timer; the words "Timed out" carry it.
- Sonner's loading mark is `<Spinner />`.
- Tests that read the ligature text now read `data-icon-name`.

## 2. Checks

In `/home/user/wt/unicron-icons`, at commit `bb35488`:

| Command | Result |
|---|---|
| `pnpm tokens:build` | pass |
| `pnpm typecheck` | pass (tokens, ui incl. tests, playground) |
| `pnpm lint` | pass, 3 warnings, the same 3 as on `main` |
| `pnpm lint:tokens` | pass (95 files) |
| `pnpm build` | pass. The playground no longer ships the 5.4 MB icon font. |
| `pnpm test` | pass: icon data current, map current, 31 codemod tests, vitest 29 files / 385 tests, tokens round-trip and contrast |
| Motion browser checks | 26 of 26 pass (own port, `executablePath` set) |
| `pnpm pack` of `@unicron/ui` (real, to scratch) | `codemod/` (5 files), `NOTICE`, `LICENSE` present; the bin runs from the unpacked tarball |

By eye: Figma's 57 icons beside the built 57, in order, match one for one (`figma-57-above-built-57-below.png`). I looked at all 315 Material-to-Carbon pairs side by side (`map-material-vs-carbon-1..3.png`). The playground view and the showcase sections with icons are in the same folder.

## 3. The codemod on the four apps (dry run, on copies)

Copies are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/codemod-trial/<app>`. The app repos were only read. Full reports: `icons-shots/codemod-dry-<app>.txt`.

| App (folders copied) | Files read | Sites rewritten | Same word, left as written | No Carbon match | Left alone, listed | Could not read |
|---|---|---|---|---|---|---|
| Vale (`apps/web/src`) | 179 | 377 in 77 files | 91 | 10 | 0 | 0 |
| Lockdown (`apps/desktop/src`, `apps/web/src`, `extension/src`, `design/capture/src`) | 331 | 172 in 62 files | 63 | 0 | 11 | 0 |
| Synapse (`app/src`) | 213 | 381 in 40 files | 75 | 3 | 0 | 0 |
| Warpcore (`apps/web/src`) | 76 | 93 in 26 files | 40 | 0 | 13 | 0 |

- **No Carbon match.** Vale: `progress_activity` ×3, `person_off` ×3, `forward`, `unsubscribe`, `waving_hand`, `format_color_reset`. Synapse: `progress_activity` ×2, `foundation`. Each is printed with file, line and what to do. `progress_activity` becomes `<Spinner />`.
- **Left alone, listed.** Warpcore: `tasks/trace.tsx` passes icon names to a plain function `mark(seq, "play_arrow", …)`, 9 calls, and `tasks/tasks.test.tsx` has 4 in a test table. Lockdown: two test files (`icon-codepoints.test.tsx`, `pq-status-line.test.tsx`). One of Warpcore's, `mark(seq, "error", …)`, is flagged "the type checker will NOT catch this one": `error` is a Carbon name too, with a different drawing.
- **Check against the type tree.** I parsed the four apps with TypeScript's own parser and compared every site. The codemod touched 1,305 sites; none was outside an icon position. Vale and Synapse had no icon site it missed. Warpcore's 9 misses are the `mark()` calls above, all listed. Lockdown's are test strings, listed.
- A second run on a migrated copy stops with exit 2 and writes nothing, as designed.

Not in the dry run, because the codemod reads only JS and TS: **Lockdown's Rust templates carry 33 Material names** (`crates/vault/src/template.rs`, `user_template.rs`, `crates/devtools`), and stored user templates keep one too. All 33 are in the map. Lockdown must rename them in Rust or translate at the edge of the UI (`isIconName()` plus the map JSON).

## 4. Decisions I made (not in the contract)

1. **Size is a `width`/`height` attribute in px, not a class or a knob.** A class would stop every control's own `svg` size rule (`[&_svg:not([class*='size-'])]:size-4`); the controls agent asked for exactly this. The cost: icons do not grow with the root font size, where the old `1.25em` did. If Sean wants knobs, add `--c-icon-size-md/sm` and a `:where([data-slot="icon"])` rule in the base layer; the attributes stay as the fallback.
2. **Markup is parsed, never injected.** No `innerHTML`. Only `path`, `circle`, `rect`, `g` and plain drawing attributes survive. So `registerIcons()` cannot carry script or style, and Lockdown's strict CSP has nothing to object to.
3. **A registered name wins over a curated one.** An app's own glyph stays put if the curated set later gains that name.
4. **`data-icon-name` on every icon**, and `data-icon-missing` plus an empty box of the right size for a name nothing is registered under. Tests can ask which icon drew.
5. **`extras` in `names.json` (43 icons)**: names the app specs ask for (`minimize`, `pull-request`…), alternates named in the map's notes (`snooze`, `timer`, `box`, `purchase`), and common control glyphs (carets, drag handles, filled status marks, thumbs). Other agents cannot edit `names.json`, so this is to save them a round trip. Cut it if 96 KB is too much.
6. **The codemod refuses a second pass.** Some words are icon names in both sets with different drawings (`error`, `warning`, `pin`, `rule`, `send`, `snooze`, `stop`, `timer`). A second run would rename `error` → `warning` → `warning--alt`.
7. **The codemod follows a tuple type declared once in another file** (`ShellScreen` in Lockdown). A type name declared twice anywhere is not followed.
8. **Filled variants** where the old design was a filled glyph (section 1).

## 5. For Sean: mapping choices worth a look

All are in `MAPPING.md` with their reason. The ones most likely to be argued with:

| Material | Carbon | Why |
|---|---|---|
| `error` (circle with !) | `warning` | Carbon names that drawing `warning`. Carbon's own `error` is a slashed circle, which reads as "blocked". So `block` → `error`. |
| `snooze`, `timer`, `schedule` | `time` | Figma draws Snooze and one-time codes with `time`. Carbon also has `snooze` and `timer`. Side effect: Lockdown's Codes and Expiring views both get a clock. |
| `passkey` → `locked`, `credit_card` → `wallet`, `sticky_note_2` → `document`, `inventory_2` → `folder`, `shelves` → `user--avatar` | as Figma's Lockdown frames draw them | Side effect: passkey and lock share a glyph; card and crypto wallet share one; note and document share one. |
| `front_hand`, `pan_tool` | `stop-sign` | Carbon draws no hand. |
| `wand_stars` | `bot` | No sparkle icons. `magic-wand` has sparkles, so it is not in the set. |
| `unarchive`, `restore_from_trash` | `reset` | Carbon has no "take out of the box". `reset` means "put back as it was". |
| `shield`, `security`, `verified_user` | `security` | Carbon has no plain shield. Lockdown's Security and Status rows then share a glyph. |

Eight names map to nothing: `forward`, `person_off`, `unsubscribe`, `waving_hand`, `format_color_reset` (Vale), `foundation` (Synapse), `timer_off` (Unicron only), `progress_activity` (use `<Spinner />`). `forward` is the one that matters: a mail app needs it and Carbon has `reply` but no forward. Vale registers a mirrored `reply`, or Sean picks another way.

## 6. What the integrator must do at merge

1. **`packages/ui/src/index.ts`.** Replace the Icon line and add one:
   ```ts
   export { Icon, type CoreIconName, type IconName, type IconProps, type IconSize, type IconTone, type UnicronIconRegistry } from "./components/icon"
   export { iconNames, isIconName, registerIcons } from "./icons/registry"
   ```
   Until then `registerIcons` is not reachable from the package, and `declare module "@unicron/ui" { interface UnicronIconRegistry {…} }` does nothing. I tested both forms with these lines in place and reverted them (`"@unicron/ui/icon"` works as the module name today).
2. **`packages/ui/package.json` and the lockfile.** Mine: `@carbon/icons` in devDependencies, `material-symbols` removed, `bin`, `files` (`codemod`, `!codemod/test`, `!codemod/sync.mjs`, `NOTICE`), three scripts, description and one keyword. Styles adds Geist and drops Inter. Merge the two by hand, then `upnpm.sh <dir> install`. My lockfile diff is only those two packages plus `@ibm/telemetry-js`.
3. **`pnpm-workspace.yaml`:** add `ignoredBuiltDependencies: ["@carbon/icons"]`. Its postinstall is IBM telemetry. pnpm already skips it (only `@snds/dsa` may run scripts) but warns on every install. It is a devDependency, so no app ever installs it.
4. **`packages/ui/src/styles/index.css`:** I deleted the one line `@import "material-symbols/rounded.css";` so my build passes. Styles deleted the same line. Take theirs for the file.
5. **Conflicts in swept files.** My edits there are name swaps. Where another agent rewrote the same lines, take theirs and fix names from `MAPPING.md`: `checkbox.tsx` (controls draws its own check now), `spinner.tsx` if primitives also rewrote it (keep `data-slot="spinner"`; controls' Button renders `<Spinner />` bare). For a branch that still has Material names, the clean way is to run the codemod on that branch **before** merging it with mine: `node /home/user/wt/unicron-icons/packages/ui/codemod/cli.mjs icons <that worktree>/packages/ui/src`. Never run it on a tree that already has Carbon names.
6. **Changeset** (major, both packages). Lines a consumer can act on: "Icons are IBM Carbon. Run `npx unicron-codemod icons <src>` once, then fix what `tsc` reports. `Icon` lost `fill`, `weight`, `grade`, `opticalSize`; `IconButton` lost `fill`. Remove the `material-symbols` dependency and any `--c-icon-*` use. `Spinner` takes svg props, not Icon props."
7. **Docs** (yours): `docs/03-components.md` row: `icon` | `Icon`, `IconName`, `CoreIconName`, `IconProps`, `IconSize`, `IconTone`, `UnicronIconRegistry`, `registerIcons`, `isIconName`, `iconNames` | Content | inline SVG, IBM Carbon, curated set. `spinner` gains `SpinnerProps`. Still saying Material Symbols: `README.md` lines 14, 23, 94; `DESIGN.md` 36, 129; `docs/01-principles.md` 25, 57; `docs/03-components.md` 4, 53; `docs/05-consuming.md` 57; `packages/ui/README.md` 4; `docs/specs/security/risk-tier-badge.md` 97. `docs/05-consuming.md` needs a short "Icons" part: the codemod, `registerIcons`, the registry interface, `MAPPING.md`.
8. **Optional export.** If Lockdown wants the map at run time for its stored template icons, add `"./codemod/material-to-carbon.json": "./codemod/material-to-carbon.json"` to `exports`.
9. **`pnpm ds:ratchet`** in CI. I removed two `className` overrides on `Icon` in the showcase and added none, so the count should fall, not rise. Not run here.

## 7. Requests to other owners

| Owner | Request |
|---|---|
| **tokens** | Remove the `--c-icon-*` knobs from `component.json` (`icon.fill`, `.wght`, `.grad`, `.opsz`, `crown-jewel.icon-fill`, `.icon-wght`). Nothing reads them now. |
| **shell** | `app-frame.tsx:136` still sets `[--c-icon-fill:1]` on the current nav item. It does nothing now. |
| **security** | `risk-tier-badge.tsx:141–143` (`[--c-icon-wght:…]`, `[&>svg>text]:transition-none!`) and `crown-jewel.tsx:446–447` (`--c-icon-fill`, `--c-icon-wght`) do nothing now. Tier icons are `security`, `rule`, `warning--alt`, `rule--cancelled`, `hourglass`; they are no longer filled. `ApprovalSheet` kinds draw `devices`, `bot`, `screen`, `user--multiple`, `extensions`. |
| **chat** | StatusOrb glyph names changed (section 1). `AgentPrompt`'s permission mark is `stop-sign`; choose another if the restyle wants one. |
| **overlays** | `DialogAction` icons are `checkmark`, `close`, `trash-can`. Sonner's are `checkmark--outline`, `information`, `warning--alt`, `misuse--outline`, and `<Spinner />`. |
| **primitives / controls** | `check-draw.tsx` line 1 still explains itself by "Material Symbols is a font". I did not touch it. |
| **everyone** | A name not in the set is a type error. Ask the icons owner (or the integrator) to add it to `names.json`; it must be a Carbon svg name with 32 px art. Then `pnpm --filter @unicron/ui icons:build`. |

## 8. For the app rebuilds

- Run `npx unicron-codemod icons <src> --dry` first and read it. Then run it once, then `tsc`.
- **Lockdown:** the icon patch (`patches/@unicron__ui@0.22.0.patch`, `setIconCodepoints`), the `iconCodepoints` Vite plugin and `scripts/icon-codepoints.ts` can all go. They existed because WebKit does not join ligatures in SVG text; there is no text now. Rename the Rust template icons (section 3). Tests that read an icon's `textContent` should read `data-icon-name`.
- **Vale:** its `--c-nav-icon-fill-*` and `-wght-*` knobs do nothing now.
- **All:** `<Spinner tone=…>` or other Icon-only props on a Spinner are type errors now.

## 9. Not done, not verified

- **WebKit.** Not tested; there is no WebKit here. Inline SVG paths are plain, and this removes the ligature problem Lockdown patched around, but nobody has looked at it in WKWebView.
- **`pnpm install --frozen-lockfile` and `pnpm ds:ratchet`** cannot run in this session. CI runs them.
- **The shadcn transform** was run only against a four-file stand-in registry I wrote, not a real `shadcn-ui/ui` checkout. The README's list of byte-for-byte reproducible files was not re-checked.
- **Theme screenshots.** The contract asks for `vale / stone` and `warpcore / graphite`. My worktree has no theme axis (tokens and styles are not merged into it), so my pictures are the old light and dark. Icons take the text color, so nothing here depends on the theme, but it has not been seen in the new modes.
- **16 px inside the new Button, Top Tab and chips** is the owners' CSS. I checked only that today's Button still forces 16 and that a bare icon is 20.
- **The apps were not compiled** after the codemod. They have no `node_modules` here. The check was against a parse of their source, not a type check.
- **No changeset, no docs edits, no `index.ts` edit**: all the integrator's.
- **The map covers the names in use on 2026-11-13.** A Material name an app adds later is not in it; the codemod lists such a name as unknown.

- **Not mine:** `/home/user/Vale` shows uncommitted changes (`package.json`, `pnpm-lock.yaml`, `tools/screenshots/`, written 20:28 to 20:31). I only read that repo. Another agent wrote them.

## 10. Open questions

1. `forward` for Vale: register a mirrored `reply` in Vale, or add a Unicron-drawn glyph to the core set? The contract says core is Carbon only.
2. Should `timer` and `snooze` keep their own Carbon icons instead of Figma's `time`? It would undo the Lockdown double clock.
3. Should icons scale with the root font size (decision 1)?
4. Keep or cut the 43 `extras`?
