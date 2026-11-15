# Lockdown edges-4: the toolbar popup on unicron 1.0 (brief B1)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `edges`, worktree `/home/user/wt/lockdown-edges`, branch `wt/lockdown-edges`. Not pushed._

## Summary

- **Commit:** `de7b779` on `wt/lockdown-edges`. Record: `docs/plan/87-redesign-popup.md` (D950 to D959).
- **Built:** `extension/src/popup/popup.tsx` on unicron 1.0 parts only: `AppLockup showName={false}`, the host in the overline cut by `TruncatedText cut="middle"`, `SectionHeader`, compact `ListRow`s with one trailing action and a ⋯ menu, a critical `Banner` for the look-alike stop, `SearchField` (focused on open), `CodeDisplay layout="compact"`, `DigitGroups` for the pairing code, `ToggleRow` and `NativeSelect` in Fix this page, `Button` (one primary per state). The extension was already on the vendored pre.2 (found-1), so no package change. Every message to the background script is unchanged.
- **Checks** (`$S/ld-edges/checks-lane.sh edges-4 extension capture`: the lane copy of `checks.sh`, which would otherwise run cargo): `ext-build-wasm--lane-copy 0`, **`ext-build-native--lane-check 1`**, `ext-typecheck 0`, `ext-build 0`, **`ext-test 1`**, `capture-install 0`, `capture-typecheck 0`, `capture-lint 0`, `capture-build 0`, `engines 0`. Both failures have the edges-3 cause: **`$CARGO_TARGET_DIR/debug/examples/browser-endpoint` is still missing** from the shared target. 20 passed, 7 failed at `Desktop.binaries()` in 0 ms, 59 did not run. Logs: `$S/lockdown-gw/logs/edges-4/`.
- **Counts (by reading):** className / style / spread on a unicron part: popup 0 / 0 / 0 (baseline 0), desktop 0 (baseline 4). Look-alikes in `extension/src`: 0 (`tools/lookalikes.cjs`).
- **Reproducible zip:** two clean builds (`rm -rf dist && pnpm build && SOURCE_DATE_EPOCH=1700000000 pnpm run package`), the same sha256: chromium `b6c9037a6cf9e073f42bdf0b05079eb810aec5ca7bf9406126c690ada44a409f`, firefox `244d4801fcd6f43372aea38cf0518f2859f8e57d77916dc02594bd221ff5d4d9`, 30 files each.

## For the integrator (read first)

1. **Rebuild the endpoint, then run the extension suite once** (as edges-3 asked): `pnpm run build:native` in `extension/` of the merge, then `LOCKDOWN_REQUIRE_FIREFOX=1 pnpm test`. Watch `extension.spec.ts` (pairing groups, the row anatomy and the overline check, the code group, locked heading), `a11y.spec.ts` (the popup test now covers the page's logins, Fix this page, search and locked) and `bridges.spec.ts`.
2. **Outside the slice's listed files, inside the edges lane's `extension/**`:** `test/bridges.spec.ts` follows the controls: Fix this page is a button, "Never fill on …" is a switch, the never-fill test presses Back before Fill, Change password opens from the row's ⋯ menu. No assertion was dropped or loosened.
3. **Expect one serious axe line in `extension-popup-code`**: unicron's `CodeDisplay` names its copy control "Copy code" while it shows the digits (`label-content-name-mismatch`). It is the component's (Unicron gap 1); every desktop `CodeDisplay` screen will show it too. `a11y.spec.ts` does not open a shown code in the popup.
4. No hot file touched. `open-app.spec.ts` needed no change (its names are the same).

## Built, screen by screen

All in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/undrawn/`, `extension--popup-<state>__desktop__graphite.png` and `__stone.png`, natural size, scale 2 (28 files, 720 px wide). The popup is undrawn and has one form (the browser's popup window), so no phone, 768 or 844 view applies. Pictures over 600 px tall are cut at 600 where the popup scrolls, as the browser shows it.

| Picture | State | What |
|---|---|---|
| `popup-connecting` | `extension-popup-connecting` | The mark, a hairline, the spinner and "Connecting to Lockdown…" in the centre |
| `popup-no-app`, `popup-no-app-how` | `-no-app`, `-no-app-how` | "Lockdown isn't reachable.", the link's message, OPEN LOCKDOWN (primary), TRY AGAIN (text); then the how-to sentence in the status line |
| `popup-unpaired` | `-unpaired` | "Pair this browser.", the sentence, PAIR WITH LOCKDOWN (primary), OPEN LOCKDOWN (text) |
| `popup-pairing` | `-pairing` | "Check the code.", `482 913` in DigitGroups large, the sentence, "Waiting for your approval in Lockdown…" |
| `popup-locked`, `popup-locked-opened` | `-locked`, `-locked-opened` | "Lockdown is locked.", the sentence, OPEN LOCKDOWN; then "Lockdown is open on this computer. Unlock it there…" |
| `popup-results` | `-results` | Top line `SECURE.BLUEFIN-BANK.EXAMPLE`; FOR THIS PAGE 02 with FIX THIS PAGE; Bluefin Bank (FROM QUICK ACCESS, SAMRIVERA, FILL primary), Bluefin Bank (business) (PROTECTED, FILL secondary); the search, focused; recent items with COPY PASSWORD / SHOW CODE |
| `popup-search` | `-search` | "bluefin": four results, the last with CLOSE MATCH |
| `popup-code` | `-code` | Kestrel's code shown under its row (5 characters, the seconds in live ink), COPY CODE as the row's action |
| `popup-lookalike`, `popup-lookalike-copy` | `-lookalike`, `-lookalike-copy` | The critical stop, no FILL; then COPY ANYWAY and the explaining status line |
| `popup-fix` | `-fix` | Back, "Fix this page", the sentence, the Never fill switch, three field rows each with its select under the words, SAVE FIX |
| `popup-hide-email` | `-hide-email` | HIDE MY EMAIL, Relaymail with NEW ALIAS (secondary), then the search |

Looked at in both schemes: one primary per state at most (none while connecting or pairing; the search field's green edge is its focus, not a primary), reading text at 13 px or more (the probe measured every word: only overlines, badges and button labels are smaller, all mono capitals), the host cut in the middle and never wrapped, nothing past the 360 px frame. rules.md §12: no glass, gradient or glow; the live colour only on the shown code's seconds; no needs-you; colour from roles only; no hard-coded colour, radius or font (the two pixel numbers are the brief's frame, 360 and 600).

## Left out, and why

- **The host in the top line in the five states where the popup cannot act.** The host comes from the `site` message, which asks the app's matcher; the popup reads it only once it can act.
- **The kind's glyph in each result** (the old popup had one). B1's rows are title and mono line; at 336 px the 40 px leading column cost the title its width.
- **`FOR GITHUB.COM 02` with the host in the section title.** It reads "For this page 02": `SectionHeader`'s heading cannot shrink, and a long host pushed FIX THIS PAGE out of the frame. The host is in the top line (D954, question 1).
- **Unicron's `Select` in Fix this page.** `NativeSelect` (also a 1.0 part): a Base UI list cannot leave the popup's window, which the browser sizes to the content.

## Unicron gaps (doc 87 §7)

1. `CodeDisplay`'s copy control is named "Copy code" while it shows the digits (axe serious, WCAG 2.5.3). Screen: `extension-popup-code` (and every desktop CodeDisplay).
2. `CodeDisplay` takes the clipboard's seconds before the copy; a host whose copy answers with them cannot pass them (ask: `onCopy` resolves `{ seconds }`). The popup lets the code's own copy go through the app and reject afterwards, so the component draws no made-up countdown; the status line says the app's seconds. Screen: `extension-popup-code`.
3. `SectionHeader`'s heading never shrinks or cuts. Screen: `extension-popup-results`.
4. `SectionHeader`'s count is the 12 px meta role, under the popup's 13 px floor: the count is written into the overline title. Screen: `extension-popup-results`.
5. `ListRow`'s `action` slot is sized for a small button; a select goes under the words (`detail`). Screen: `extension-popup-fix`.
6. No centred state column (`EmptyState` is left-aligned): a plain centred layout. Screens: the five can't-act states.
7. No mono line at 13 px or more in a row: the mono line is the 11 px overline, so usernames read in capitals. Screens: `-results`, `-search`, `-hide-email`.

## Questions for Sean

1. **D954:** "For this page 02" with the host in the top line, or the brief's "For github.com 02" (needs Unicron gap 3 fixed for long hosts)?
2. **D956:** usernames in the mono line read in capitals (`SAM.RIVERA@NORTHWIND.EXAMPLE`) because only the overline may be under 13 px. Acceptable, or a 13 px mono role for rows?
3. **D955:** FROM QUICK ACCESS and CLOSE MATCH sit on their own line under the title in the narrow popup. Fine, or drop the badge to the status line?
4. **D957:** a shown code's digits are also a copy control (CodeDisplay's own), beside the row's COPY CODE. Two ways to the same copy in one row; keep, or ask Unicron for a display-only compact code?

## Checks

- `edges-4`: as in the summary. `ext-test`'s 20 passing specs: manifest, tokens, package, clickjacking (none of them start the endpoint).
- Strict `pnpm shots --out $S/shots/after/lockdown-edges-e4 --only extension-popup`: 28 of 28, exit 0, no console error, no failed step; axe: `extension-popup-code` light and dark, `label-content-name-mismatch` (gap 1). `pnpm shots:built --only extension-popup --out $S/shots/built/lockdown`: 28 files.
- A probe (not committed, `$S/ld-edges/probe/popup-probe.mjs`): the capture build's popup over the fake background, 33 checks through the specs' claims (pairing groups, one h1, search focus, Fill and Change password with their status lines, Down into results, the 13 px floor on every word, the row geometry, Fix this page with switch, select, save and focus, the code group and Copy code, the stop with no Fill, Open Lockdown while locked, New alias): all pass.

## Not verified

- **The 59 extension specs that start the desktop endpoint** (extension, a11y, bridges, passkeys, menu-pairing, firefox, open-app), including every popup spec this slice changed: the shared target lacks `examples/browser-endpoint`, and lanes do not run cargo. Integrator item 1.
- `pnpm ds:ratchet` (snds/dsa answers 403; never cloned): counted by reading (popup 0, look-alikes 0). Not runnable here either: the Tauri shell's clippy and tests (no WebKitGTK), the WebKit engine check, cargo deny and vet. Lane mode: no cargo, wasm or native build; Rust unchanged.
- The popup in a real Firefox popup window, and a screen reader on it.
- `extension-popup-code` follows the live clock; re-take it before believing a diff.

## Servers

The capture runs and the probe served on their own ephemeral ports and stopped; the extension tests' servers stopped with them. None of mine is left running.
