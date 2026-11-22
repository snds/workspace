# Lockdown edges-5: Codes, Add a code, the clock notice, Sign in a TV (briefs C1, C2)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `edges`, worktree `/home/user/wt/lockdown-edges`, branch `wt/lockdown-edges`. Not pushed._

## Summary

- **Commits:** `85b94ba` (the slice) and `85d4bba` (a race in edges-2's security-keys test, see Checks) on `wt/lockdown-edges`. Record: `docs/plan/88-redesign-codes.md` (D960 to D969).
- **Built:** Codes as a page (unicron `CodeDisplay` `row` on a phone, `tile` from medium up, straight from the package), its ⋯ (Open item · Show large type · Copy), search from ten codes, the empty, failed and loading states, the clock notice as a compact `Banner`, `ClockSetting` as a `ToggleRow`, Add a code as a Form (`SecretField` edit), and Sign in a TV as a Form (CAMERA · PICTURE · PASTE, the camera in a square raised panel) then a Review on `ApprovalSheet` whose `origin` comes from the tab, so a picture or a paste never draws a yes.
- **Checks:** every line `exit=0` across `edges-5` (web, capture) and `edges-5b` (desktop); see Checks.
- **Counts (by reading):** className on a unicron part: desktop 0 (baseline 4), popup 0. Look-alikes: 1, the same `QrCode` in the vault lane's `wifi-card.tsx` that edges-2 reported; none from this slice (`ClockBanner` became a thin wrapper round `Banner`, so it is renamed `ClockSkew`).

## For the integrator (read first)

1. **Open item needs the shell.** `CodesView` has a new optional prop `onOpenItem?: (itemId) => void`; without it the ⋯ leaves the row out. Please pass it from the two frozen hosts: `apps/desktop/src/App.tsx` (`<CodesView … onOpenItem={openItem} />`, the `openItem` callback already there) and `apps/web/src/app/web-app.tsx` (the same, with its own way to open an item).
2. **`use-code-host.ts` repeats `ItemCodeDisplay`'s host** (copy by reference through `copy_code`, the clear by copy number, NEXT CODE, Fix clock), because `features/vault/code-display.tsx` (vault lane) had no `layout` or `menu` in this branch. The vault lane's branch adds both (vault-1). After the merge, `CodeOnPage` in `codes-view.tsx` can draw `<ItemCodeDisplay layout={layout} menu={…} />` and `use-code-host.ts` can go; the codes-view tests hold either way.
3. **`ClockBanner` is now `ClockSkew`** (it wraps `Banner`, which the look-alike count would read as a thin wrapper). Only `codes-view.tsx` and `clock.test.tsx` used it. `ClockSetting` keeps its name, export and props.
4. **The e2e step helper changed** (`apps/web/e2e/steps/codes.ts`): SIGN IN TV is the button's name now; `openTvSignIn` returns whichever layer of the flow shows (both carry `CODES // TV SIGN-IN`); `scannedCode` reads unicron `DigitGroups`. `finish.spec.ts` is untouched.
5. **844 × 390:** unicron draws the page head collapsed in the rail layout, and a collapsed head has no actions. Codes puts ADD CODE and SIGN IN TV in a row under the head there, so they stay reachable. Other pages with head actions (Health's CHECK NOW, the shell's Check again) lose theirs at that size; a unicron question (gap 5 below).

## Built, screen by screen

All at scale 2 in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/` (40 files), graphite and stone.

| Picture | Kind | State | What |
|---|---|---|---|
| `codes--list` | drawn (Mobile / 08, Desktop / 06) | `desktop-codes-filled` | CODES // 07 (phone: `CODES // 07 // REFRESH EVERY 30 S`, the count beside the title); tiles (3 columns at 1440, 2 at 768) and full-bleed 100 px rows; issuer, account, code, 30 cells in secondary-live with `NN S`; Northwind four seconds from its end, its rule and seconds critical with NEXT shown; Steam's five characters; eight digits in fours; the counter tile with COUNTER 212 and NEXT CODE; the core's "same account" warning in its tile. REFRESH EVERY 30 S on the desktop status line. |
| `codes--empty` | undrawn | `desktop-codes-empty` | CODES // 00, "No codes yet.", the line, ADD CODE. |
| `codes--add` | undrawn | `desktop-codes-add` | The Form: CODES // NEW, "Add a code", SET-UP LINK (masked, SHOW), KEEP IT, TITLE, CANCEL, ADD CODE. |
| `codes--counter` | undrawn | `desktop-codes-counter` | Three codes: Steam, eight digits, the counter. |
| `codes--clock` | undrawn | `desktop-codes-clock` | The compact warning Banner with the core's words and CLOCK SETTINGS. |
| `codes--search` | undrawn, desktop only | `desktop-codes-search` | Twelve codes, the 348 search field left of the actions, one match. |
| `codes--search-none` | undrawn, desktop only | `desktop-codes-search-none` | SEARCH // 00, "No code for fastmail." |
| `codes--tv-sign-in` | undrawn | `desktop-codes-scan` | The Form: CODES // TV SIGN-IN, the sentence, CAMERA · PICTURE · PASTE, the camera's square (the capture's stand-in picture), "Hold the code steady in the square." |
| `codes--tv-review` | undrawn | `desktop-codes-scan-review` (new) | ApprovalSheet (a sheet on the phone): `05:00 LEFT`, SERVICE, PAGE, TRUST, TV'S CODE in DigitGroups, SIGN IN WITH (two logins, by hand), the caption, THIS WASN'T ME (gap), DON'T SIGN IN, SIGN IN ON WATCH.MEADOWLARK.EXAMPLE. |
| `codes--tv-refused` | undrawn | `desktop-codes-scan-paste` | The Review for a paste: critical Banner "Refused" with the core's words, SERVICE, PAGE, TV'S CODE, SCAN AGAIN. |
| `web-codes--list` | undrawn | `web-codes` | The web vault's Codes: the same page. |

Search has no phone form (a phone finds codes through the shell's Search, brief C1). Looked at, not sent: every state at 768 × 1024 (two-column tiles, the rail sidebar) and 844 × 390 (rows; ADD CODE and SIGN IN TV under the collapsed head; the Review scrolls inside its dialog), in `$S/shots/after/lockdown-edges-e5/` and `-e5-land/`.

Compared beside `$S/shots/lockdown/mobile-08-codes.png` and `desktop-06-codes.png`: rows 100 px, full-bleed, code right, rule and seconds under; tiles 170 high with the 30 cells; the near-expiry code critical. Tiles are 356 wide, not 348: unicron's tile gap is 24 where the frame draws 36 (both fill 1116). The desktop title is the page head's `sm` size (the foundation's), smaller than the frame's display "Codes". The Steam row's grid miss is the accepted one (rules.md 5.3).

## Left out, and why

- **Open item** shows only once a host passes `onOpenItem` (integrator 1).
- **Steam's code is drawn by the component as one group of five**; no Steam icon (no `media` source in the data).
- **"Copied" and copy failures:** the component says "Copied" and "Cleared"; a refused copy or NEXT CODE is still `toast.error`, the same as `ItemCodeDisplay` (X2 would make errors Banners; changing one host alone would split the two).
- **The phone's ADD CODE stays as an icon** beside SIGN IN TV (the brief has only the create button); the create button opens the editor, not this paste form, so the form keeps a one-press way in (D962).

## Unicron gaps (doc 88 §5)

1. `ApprovalSheet` context rows take strings only: TV'S CODE in `DigitGroups` sits in the note. Screen: `codes--tv-review`.
2. `ApprovalSheet` has no slot for a choice: SIGN IN WITH sits in the note (a `<p>`), with `RadioGroup render={<span />}`. Screen: `codes--tv-review`.
3. `ApprovalSheet` always draws THIS WASN'T ME (doc 84 gap 1); here it cancels the activation. Screen: `codes--tv-review`.
4. `AppFrameInset` has no full-bleed escape; Codes' phone list uses `-mx-4`. Screen: `codes--list` phone.
5. The collapsed page head (rail, 844 × 390) drops its actions. Screen: Codes at 844 × 390 (worked round here).
6. The tile gap knob (`--c-code-tile-gap`) is 24; Desktop / 06 draws 36. Screen: `codes--list` desktop.

## Questions for Sean

1. **D962:** keep ADD CODE as an icon on the phone's title line beside SIGN IN TV, or only the create button (which opens the editor, not the paste form)?
2. **D964:** search from ten codes up on desktop only, as C1 says; a phone uses Search. Agree, or a field on the phone too?
3. **D967:** a picture or a paste the core refuses is a Review with "Refused" and the core's words; one the core would approve (it never does today) is the ApprovalSheet with no yes. Same look for both?
4. **D963:** Show large type for a code: the code on screen, for two minutes, capture-protected. Enough, or should it follow the code as it changes?

## Checks

`$S/ld-edges/checks-lane.sh` (the lane copy of `checks.sh`; `checks.sh` itself would run cargo and wasm builds, which lanes never do) at port 8841, logs in `$S/lockdown-gw/logs/`:

- `edges-5` (desktop web capture, on `85b94ba`, load 17 to 21): **web 8 of 8 `exit=0`, `web-e2e` 16 of 16 passed** (finish.spec: a TV's code read by the tab's camera opens the real page after the password; a paste is refused); **capture 5 of 5 `exit=0`**; desktop 5 of 7: `desktop-test` failed only on three 5 s timeouts (first-run, template-designer, editor-organize; not touched here), `desktop-bare` on one real race in edges-2's `security-keys.test.tsx` (it read the list before the keys arrived).
- Fixed the race (`85d4bba`: wait for the rows; no assertion changed). `edges-5b` (desktop, on `85d4bba`): **7 of 7 `exit=0`** (typecheck, lint, test 451 of 451, build, classname, bare).
- Strict `pnpm shots --out $S/shots/after/lockdown-edges-e5 --sizes 1440x900,390x844,768x1024 --only desktop-codes --only web-codes`: 68 of 68, exit 0. `pnpm shots:built` for the same: 40 files. At 844 × 390 (not part of the strict run) 20 of 24 pass; the four that stop are the two search states, which have no field in the phone and rail layout by design.
- `count-classname.mjs`: desktop 0 (baseline 4), popup 0. `lookalikes.cjs`: 1 (`QrCode` in `features/vault/wifi-card.tsx`, edges-2's note).

## Not verified

- `pnpm ds:ratchet` (snds/dsa answers 403; never cloned). Counted by reading as above.
- Lane mode: no cargo, wasm or native build; Rust unchanged. The Tauri shell's clippy and tests (no WebKitGTK), the WebKit engine check, cargo deny and vet.
- A real camera on a Mac or PC, and WebKit's `getUserMedia` (the e2e uses Chromium's fake camera; the capture a canvas stream). The platform gate after the yes. A screen reader on the tiles.
- rules.md §12 by eye: the live colour only on the running countdowns (the counter code has none; the copy countdown is the component's); one primary per layer (ADD CODE in the Form; SIGN IN ON in the Review; DONE after; the page has none, the sidebar's NEW ITEM is the frame's); no needs-you here; no glass or gradient.

## Servers

The web e2e servers (port 8841) and the capture runs' own ports stopped with their runs. None of mine is left running.
