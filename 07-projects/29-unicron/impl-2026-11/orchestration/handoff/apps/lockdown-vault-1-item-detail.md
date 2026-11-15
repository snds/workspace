# Lockdown vault-1: the item detail (the frame, every kind, websites, passkeys and codes)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Lane `vault`, worktree `/home/user/wt/lockdown-vault`, branch `wt/lockdown-vault`. Not pushed._

## Summary

- **Commits** on `wt/lockdown-vault`: `2f2f79a` (the slice) and `ae8dcf6` (a phone's long title falls back to the title role; the ⋯ steps work on a phone's sheet). The record in the repo is `docs/plan/69-redesign-item-detail.md` (D770 to D777; D778, D779 free).
- **Numbering departs from the slice text.** Doc 68 and D760 to D769 were taken by found-6 (`68-redesign-needs-you.md` claims the whole block, using D760 to D764). This slice is **doc 69 with D770 to D779**. Every later vault slice moves one doc and one block on (vault-2 would be doc 70, D780 to D789, and so on); vault-8 then reaches doc 76 and D840 to D849, which collide with screens-1. **The orchestrator or integrator should settle the vault lane's numbers.**
- **Built:** brief I1 (the frame, the ⋯ menu, the phone's top bar and bottom row, the states), I2 (one rule for every kind) and I3 (websites, passkeys, codes, linked fields).
- **Counts (by reading):** className on a unicron part: desktop 0 (baseline 4), popup 0. Look-alikes 0 (`lookalikes.cjs`).

## Built, screen by screen

Pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/`, `__phone__` (390 × 844) and `__desktop__` (1440 × 900), graphite and stone, at scale 2.

**Drawn** (`drawn/item--<screen>`):

| Picture | State | Beside Figma |
|---|---|---|
| `item--login` | `desktop-item-login-methods` (Harrier Games: password, passkey, five-character code, a hidden recovery note) | Mobile / 02 and Desktop / 01's detail half. Same order: overline `LOGIN // PASSKEY + CODE`, display title, mono line, USERNAME / PASSWORD / PASSKEY Field Rows (64 stacked, 52 beside), the code row with the label, the five characters, `NN S` and 30 ticks, then the website with OPEN. Differences, each from data or the brief: no "added" date (W3, the line says "edited"); the site's match rule is a caption ("Anywhere on this site", as it is not the default); a WEBSITES header (I2's sections rule); the hidden note is a SecretField under YOUR FIELDS (the fixture's note is hidden, the frame's "Protected" is a plain note); desktop actions (star, SHARE, EDIT, ⋯) on the overline's line (I1); FILES and DETAILS below. Desktop / 01's needs-you block is edges-1's and the list pane vault-2's. |
| `item--passkey` | `desktop-item-login-passkey` (Larkspur Docs, a login with a passkey and nothing else) | Mobile / 03, Desktop / 02. Overline `LOGIN // PASSKEY // NO PASSWORD` (the frame's item is a login with no password). No "Synced to 3 devices // Show" (W9: Syncs is in DETAILS as "With your vault"); Created and Last used are in DETAILS too, the row says `Lockdown // 2026.09.14` as Mobile / 02 draws a passkey. **No bottom row** (nothing to copy; the fingerprint button is left out, Q17). |
| `item--card` | `desktop-item-card` (Bluefin Visa) | Mobile / 04, Desktop / 03. The title in `type-title`; the card art on a `Tile` with the 4 px primary top edge, `VISA // PERSONAL`, the number as four masked groups (no last four: W1), `Expires 11/26`, `CVC •••`; then Card number / Name on card / Expires / Security code / PIN rows and "More details" (Brand). No "Autofill: Checkout pages only" row (the code has no such rule; the card's ask-before-the-code sentence is shown instead). Eye and copy at the bottom on a phone. |
| `item--secure-note` | `desktop-item-note-network` (Cabin network) | Mobile / 05, Desktop / 04. Overline `SECURE NOTE // EDITED SEP 26`; Network with COPY, Password with HOLD TO SHOW and COPY; the NOTE block in `Prose`. The phone has the eye and copy (the note's quick copy is its password, so the eye is there; Mobile / 05 draws only copy). |

**Undrawn** (`undrawn/item--<screen>`): `login-full`, `loading`, `error`, `stress`, `more-menu`, `shared-view`, `revealed`, `trash-toast`, `many-sites`, `passkey-only`, `passkey-delete`, `passkey-upgraded`, `code-steam`, `code-counter`, `code-issuer-warning`, `bank-account`, `wifi`, `router`, `note-markdown`, `identity`, `passport`, `contact`, `recovery-codes`, `ssh-key`, `pgp-key`, `api-key`, `server`, `database`, `software-license`, `membership`, `custom`, `passkey-on-its-own`, `web-login`.

Looked at 768 × 1024 and 844 × 390 too (`$S/shots/after/lockdown-vault/`, not sent): at medium the desktop actions stay on the overline's line beside the rail; on a phone on its side the bottom row stands in the trailing column (eye over copy).

## What changed

- `features/vault/detail-pane.tsx`: the whole frame; the ⋯ menu (`useItemMenu`); the Use zone (`drawUse`); a code on an item (`CodeOnItem`); the phone's chrome through `useDetailTopBar` and `useDetailBottomRow`.
- `features/vault/detail-model.ts`: `overlineOf`, `bottomRowOf`, `cardFaceOf`, `hostOf`, `siteWords`, `dateWords`, `filled`, `DEFAULT_MATCH_RULE`; `sectionsOf` renames a template's "Details" section to "More details".
- `features/vault/item-field.tsx`: Field Rows by control; `SecretField` gains `size`, `remote` and the ⋯ with Show large type (a `LargeTypeView` it holds, capture-protected, closed on lock); plain COPY says "Copied" in its row.
- `features/vault/linked-field.tsx`, `code-display.tsx` (`layout`, `label`, `rule`, `menu` added; `density` kept), `features/passkeys/passkeys-block.tsx` (rows and a details dialog), `features/organization/markdown-view.tsx` (inside `Prose`, no classes of its own).
- **Outside the slice's listed paths, in the vault lane:** `vault-view.tsx` and `search-view.tsx` lost their "Moved to the trash." toast (the pane now says it with UNDO) and `vault-view.tsx`'s empty detail says "Pick an item to see it here." (one line each). `crown-jewel.test.tsx` (vault-7's) now passes `largeTypeAction`, because the control it names moved into the ⋯ for ordinary fields.
- Tests: `detail-pane.test.tsx` (22), `item-field.test.tsx` (12), `passkeys-block.test.tsx` (8), `vault-depth-detail.test.tsx`, `detail-share-entry.test.tsx`. None weaker; doc 69 §4.
- Harness: `states/vault.tsx` (37 states gained `built`; the trash state now waits for the UNDO toast; the purge, passkey-delete and away states go through the ⋯ or the passkey's details), `states/steps/vault.ts` (`itemAction` Trash, Delete for good and Signing in on a TV? through the ⋯; Share through Details on a phone; `openDetails()`, `passkeyDetails()`). `apps/web/e2e/steps/items.ts`: `openItem` also opens Details, so the crown-jewel opt-in test finds Exports and backups.

## Left out, and why

- **Share… in the ⋯ menu.** `ItemShare` (edges-8) draws its own trigger and takes no open state. SHARE stays on the overline's line on a desktop and in Details on a phone. **Request to edges-8:** add `open` and `onOpenChange` (or a `trigger`) to `ItemShare`, props only added; then the ⋯'s "Share…" opens it and the button goes.
- **The fingerprint button** (Mobile / 03): Q17. **"Synced to 3 devices"**: W9. **"added 2024.03.11"**: W3. **Autofill "Checkout pages only"**: no such rule in the code. **Last four on the card art**: W1.
- **EXPIRES IN n DAYS** badges on dates: the reminder lead is not read in the detail (H1 lists keep expiry).
- **The notice slot is today's content** (trash and archive Banners, the conflict as a warning Banner with its two buttons, `ItemSecurity`): vault-7 builds I8. **Details holds today's panels** plus VAULT, FOLDER, TAGS and VERSION rows: vault-6 builds I4.
- **The title is an `h2` on a phone too**: the frame's list + detail already draws a hidden `h1` for the pushed detail.
- **The desktop-item-wallet (vault-7) and -insurance (vault-6) states** got no `built`, as the slice text says.

## Unicron gaps

1. `FieldRow`'s middle cut puts a value in two text nodes, so DOM text search cannot find it whole (tests use `toHaveTextContent`). Screen: every Field Row.
2. No part for a paragraph under a label (the frames' "Protected" note). Built as a label line and a `type-body` paragraph. Screen: a login's notes, a multiline field.
3. `CodeDisplay` has no slot for a failed copy's sentence (4.0 wants a line beside the control). Screen: a code on an item.
4. `Tile` has no width knob; the art is held at 420 by a plain wrapper. Screen: a card.

## Questions for Sean

1. D770 / R8: the detail as one frame with Details shut by default.
2. D772 / Q14: Move to Recently deleted with UNDO and no question.
3. D773: Show large type in the field's ⋯ (D242's place changes).
4. D774 / Q17: the phone's bottom row by the quick copy; no fingerprint button. A secure note whose quick copy is a password gets the eye too, where Mobile / 05 draws only copy. Keep the eye there?
5. D775: passkeys as rows; the facts (provider ID, algorithm, syncs, dates) in DETAILS.
6. New: SHARE sits on the overline's line until edges-8 lets the ⋯ open it. Fine for the interim?

## Not verified

- `pnpm ds:ratchet` (counted by reading), WebKit, the Tauri shell's clippy and tests, cargo deny and vet: not runnable here.
- The phone's bottom row and top bar in a unit test (the plan `bottomRowOf` and the remote buttons are tested; the shell's hand-up is foundation's). The pictures show them.
- The title's fallback to `type-title` on a phone (measured in the browser; jsdom has no layout). `desktop-item-stress` shows it.
- A real screen reader through the ⋯ menu and the passkey dialog.

## Checks

- `LANE=1 … checks.sh vault-1 desktop web capture` (`$S/lockdown-gw/logs/vault-1/summary.txt`): 20 steps; every web and capture step `exit=0` (web e2e on port 8821, all pass, the crown-jewel opt-in through the new `openItem`; engine check in Chromium and Firefox). `desktop-test` and `desktop-bare` failed there on 2 tests each, all "Test timed out in 5000ms" at load 25 in files this slice does not touch (first-run, editor-organize, template-designer; the known load timeouts of found-1 and found-5).
- Re-run when the load fell (`vault-1b desktop`): all 7 desktop steps `exit=0` (426 of 426 tests, desktop-bare too).
- After that, `ae8dcf6` changed the title's markup and the harness steps: `pnpm typecheck` and `lint` (desktop, capture) clean, the vault tests 88 of 88. The full desktop suite was not re-run on `ae8dcf6`.
- `count-classname.mjs`: desktop 0 (baseline 4), popup 0. Look-alikes 0.
- `pnpm shots --sizes 1440x900,390x844,768x1024,844x390 --only desktop-item --only web-item` (`--skip-axe`, for the machine's load): 504 pictures; the first pass stopped 12 (the ⋯ steps on a phone, where the menu is a sheet); fixed in `ae8dcf6` and those 6 states retaken: 48 of 48. So 0 failures. axe was not run.
- `pnpm shots:built --only desktop-item --only web-item`: 152 files (16 drawn, the rest undrawn), and the four drawn plus the stress state retaken after `ae8dcf6`.
- No server of mine is left running; the e2e server stopped with its run.
