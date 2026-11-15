# Lockdown edges-3: the extension's in-page frames (briefs B2, B3)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `edges`, worktree `/home/user/wt/lockdown-edges`, branch `wt/lockdown-edges`. Not pushed._

## Summary

- **Commit:** `654bd09` on `wt/lockdown-edges`. Record: `docs/plan/86-redesign-extension-frames.md` (D940 to D949).
- **Built:** the fill menu, the save / update prompt and the passkey sheet in the new look. `static/tokens.css` is generated from `@unicron/tokens/plain.css` (pre.2 ships #54), filtered to the roles `ui.css` names, stone at the root and graphite under `prefers-color-scheme: dark`, plus `@font-face` for Geist and Geist Mono (Latin and Latin Extended) pointing at `fonts/`. `build.mjs` copies the four font files and both OFL licences into each build. `ui.css` is rewritten on the sheet's roles only. `frame.ts` keeps its logic line for line.
- **Checks:** `edges-3` (extension capture): every step `exit=0` **except** `ext-build-native--lane-check` and `ext-test`, both for one reason: **`$CARGO_TARGET_DIR/debug/examples/browser-endpoint` is missing from the shared target** (its examples folder was rewritten at 05:42 today and holds only `older-device`). Lanes never run cargo, so the 59 specs that start the desktop endpoint did not run. Every spec that does not need it passed (20 of 20). See "Not verified".
- **Counts (by reading):** className on a unicron part: popup 0 (baseline 0), desktop 0 (baseline 4). Look-alikes in `extension/src`: 0. The frames use no unicron component.

## For the integrator (read first)

1. **Rebuild the endpoint, then run the extension suite once.** In the main checkout: `pnpm run build:native` in `extension/`, then `LOCKDOWN_REQUIRE_FIREFOX=1 pnpm test` in this branch's merge. The specs to watch: `a11y.spec.ts` (axe on the frames in both schemes, and the new Geist check), `extension.spec.ts` (R17 arming now expects covered at 0.5; R3 stop; the suggestion's "Follows 1800flowers.com's rules"), `passkeys.spec.ts` (the menu's passkey row by "passkey sean@example.com"), `menu-pairing`, `firefox`.
2. **`design/capture/src/harness/test-page.tsx` (foundation) draws the frame's iframe with a 10 px corner.** The extension's host is 2 px now (`extension/src/content/host.ts`). Until the test page says 2, `states/extension-frame.ts` sets its own iframe's corner (`hostCorner()`). Change `borderRadius: 10` to `2` in the test page and delete `hostCorner()`.
3. **Outside the slice's listed paths, inside the edges lane's `extension/**`:** `src/content/host.ts` (the iframe's corner, 10 → 2 px, nothing else) and `test/extension.spec.ts` (two expectations follow the control: covered opacity 0.6 → 0.5, "password rules" → "rules"); `test/passkeys.spec.ts` (one locator follows the row's new words). No assertion was dropped or loosened.
4. **Fonts in the harness:** `states/extension-frame.ts` imports the four woff2 files from `design/capture/node_modules/.pnpm/@fontsource-variable+geist(-mono)@5.3.0/...`. A bump of those packages in capture's lockfile breaks capture's build loudly (by design); update the four paths with it.

## Built, screen by screen

All in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/undrawn/`, `extension--<state>__desktop__graphite.png` and `__stone.png`, natural size, scale 2 (46 files). The frames are undrawn and have no phone or desktop form: a frame is the size the content script gives it on any page (so no 768 or 844 view applies).

| Picture | State | What |
|---|---|---|
| `extension--menu-logins` | `extension-menu-logins` | 32 px header (L mark, LOCKDOWN, `mail.nor…wind.example`, close), two 48 px rows: title, SAME SITE after the second, mono username line; 232 px |
| `extension--menu-protected` | `-protected` | The crown jewel's line reads PROTECTED |
| `extension--menu-passkeys` | `-passkeys` | Pixelforge PASSKEY (`sam_r`), the login row, then USE ANOTHER DEVICE OR SECURITY KEY under the list |
| `extension--menu-code` | `-code` | `One-time code // …` |
| `extension--menu-card`, `-card-confirm` | `-card`, `-card-confirm` | Card rows with their subtitles; the second press: the core's sentence, FILL CARD (primary), CANCEL |
| `extension--menu-identity` | `-identity` | One identity row |
| `extension--menu-suggest` | `-suggest` | Use a strong password, "Follows boards.pinecone.example's rules" |
| `extension--menu-lookalike` | `-lookalike` | The stop on critical-soft, bold "Stop:", at 232 and uncut |
| `extension--menu-locked`, `-no-app` | `-locked`, `-no-app` | One caption sentence, 64 px |
| `extension--menu-unpaired`, `-pairing` | `-unpaired`, `-pairing` | PAIR THIS BROWSER; then the sentence and the code in code-display |
| `extension--menu-covered` | `-covered` | The row at 50% under the page's overlay |
| `extension--menu-arming`, `extension--prompt-arming` | `-arming` | Full colours, the 2 px rule under each label (whole: the capture runs under reduced motion) |
| `extension--prompt-save`, `-prompt-update` | `extension-prompt-*` | The question in ui-emphasis, the username in mono, SAVE / UPDATE and NOT NOW; 320 × 150 |
| `extension--sheet-get` | `extension-sheet-get` | "Sign in to pixelforge.example with a passkey", two rows with PASSKEY, the another-device text button; 360 × 260 |
| `extension--sheet-confirm` | `-sheet-confirm` | The core's sentence, SIGN IN, BACK; 150 |
| `extension--sheet-create` | `-sheet-create` | "Save a passkey for Pinecone Boards in Lockdown?", the mono line, SAVE PASSKEY, CANCEL, the text button |
| `extension--sheet-held` | `-sheet-held` | Stop: already holds…, OK |
| `extension--sheet-locked` | `-sheet-locked` | The sentence, TRY AGAIN, then the text button on its own line, inside 150 |

Looked at in both schemes: opaque, the hairline edge, two menu heights only, every stop whole, no axe violation in the 46 strict captures (`$S/shots/after/lockdown-edges-e3/axe.json` is empty for all). rules.md §12: one primary per layer (the frame's one solid: Save / Update / Fill card / Sign in / Save passkey / Pair / Try again; none on lists), no live color, no needs-you, no glass or gradient, no hard-coded color, radius or font (every value from `tokens.css`; pixel sizes are the frame's layout, gap 2), the focus ring 2 px ink.

## Left out, and why

- **The arming rule mid-fill in a picture.** The capture always runs with reduced motion (harness rule), where B2 draws the rule whole. The animated fill is covered by `extension.spec.ts`'s R17 test (motion no-preference: `ld-arm` runs), which did not run here (endpoint).
- **DigitGroups for the pairing code.** The frame has no React and no unicron component; the code stays one string in `type-code-display` (as B2 says).
- **The popup (B1).** Another slice.

## Unicron gaps (doc 86 §6, §7)

1. `plain.css` has no form that follows the browser at `:root` without a class (graphite is under `.dark` and `:root.system`): the script writes the graphite roles under the media query itself. Screens: every frame in graphite.
2. `plain.css` has no spacing scale: the frame's 32 / 48 / 12 / 8 px are written in `ui.css`. Screens: every frame.
3. `plain.css` has no line heights for the type roles: `ui.css` sets them. Screens: every frame.

## Questions for Sean

1. **D949:** the host is cut in the middle keeping its last 12 characters (`mail.nor…wind.example`). Enough, or keep the whole registrable domain (`northwind.example`) always?
2. **D947 / D946:** button labels are mono caps (unicron's Button label) in a 13 px-floor frame; the text button "USE ANOTHER DEVICE OR SECURITY KEY" is long in caps and wraps to its own line in the locked sheet. Fine, or a shorter label ("Another device")?
3. **D944:** every stop now reads "Stop: …", including "Stop: Lockdown already holds a passkey for this account…", which is more a fact than a danger. Keep one form for all stops, or "Stop:" only for refusals and covers?
4. **D945:** covered is 50% (B2) where it was 60%. The covered state's words stay hidden behind the page's cover anyway; agree?

## Checks

- `edges-3` (`$S/ld-edges/checks-lane.sh … extension capture`, port 8841 unused by these steps): `ext-build-wasm--lane-copy 0`, **`ext-build-native--lane-check 1` (browser-endpoint missing)**, `ext-typecheck 0`, `ext-build 0`, **`ext-test 1`: 20 passed, 7 failed in 0 ms at `Desktop.binaries()` ("browser-endpoint is missing"), 59 did not run (serial suites behind them)**, `capture-install 0`, `capture-typecheck 0`, `capture-lint 0`, `capture-build 0`, `engines 0`. Logs: `$S/lockdown-gw/logs/edges-3/`.
- Passed: tokens (2), manifest (4), package (2: two packings identical, the zip is the tested build), clickjacking (6 old + 6 new: the menu's two heights).
- Reproducible: `rm -rf dist && pnpm build && SOURCE_DATE_EPOCH=1700000000 pnpm run package` twice: identical, chromium `99af908b…64eb`, firefox `4e528e0e…c538` (30 files each).
- A probe (not committed): the built extension in Chromium, `frame.html` embedded in a web page: both Geist faces load from the extension without a web-accessible listing, in light and dark; the backgrounds are stone raised `rgb(245,250,246)` and graphite raised `rgb(31,35,32)`.
- Strict `pnpm shots --only extension-menu --only extension-prompt --only extension-sheet`: 46 of 46, no console error, no axe violation. `pnpm shots:built` for the same: 46 files.

## Not verified

- **The 59 extension specs that start the desktop endpoint** (extension, a11y, passkeys, menu-pairing, firefox, bridges, open-app): the shared target lacks `examples/browser-endpoint`, and lanes do not run cargo. Integrator item 1.
- Firefox loading the fonts in a real moz-extension frame (firefox.spec needs the endpoint).
- `pnpm ds:ratchet` (snds/dsa answers 403; never cloned): counted by reading (popup 0, look-alikes 0).
- Lane mode: no cargo, wasm or native build; Rust unchanged. The Tauri shell's clippy and tests (no WebKitGTK), WebKit, cargo deny and vet.
- A screen reader on the new header (the mark is `aria-hidden`; the heading stays "Lockdown").

## Servers

The capture runs served on their own ports and stopped; the extension tests' servers stopped with them. None of mine is left running.
