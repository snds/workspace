# Lockdown vault-7: item states, large type and the Wi-Fi guest card

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `vault`, worktree `/home/user/wt/lockdown-vault`, branch `wt/lockdown-vault`. Not pushed._

## Summary

- **Commit:** `93a2005`. Record: `docs/plan/75-redesign-item-states.md`, **D830 to D835**. The slice text said doc 74 with D820–D829; vault-6 took both. The vault lane still runs one slot late; the integrator settles the numbers.
- **Checks:** `LANE=1 … checks.sh vault-7 desktop web capture`: every web step `exit=0` (web e2e 685 s, the Wi-Fi guest card flow through the new Done), every capture step and engines `exit=0`. Its `desktop-test` and `desktop-bare` failed 3 tests at load 25: two in other lanes' suites (quick-palette, template-designer, each "timed out in 5000ms") and my new keyboard large-type test, which walked three fields in one test. I split it into one test per field (no timeout raised). Re-run `checks.sh vault-7b desktop capture`: all 12 steps `exit=0` (logs `$S/lockdown-gw/logs/vault-7/`, `vault-7b/`).
- **Counts:** className on a unicron part: desktop 0 (baseline 4), popup 0 (`count-classname.mjs`). `lookalikes.cjs` over `apps/desktop/src`: 1, `QrCode` in `features/depth/qr-code.tsx` (edges' file, untouched here, older than this slice; the integrator deletes it at the fold once nothing imports it). No new look-alike.
- **Shots:** `pnpm shots --sizes 1440x900,390x844,768x1024,844x390 --only …` (the slice's ten prefixes), strict: 0 failures after one fix (the conflict's step on a phone on its side), `--skip-axe` for the load. `pnpm shots:built`: 48 pictures kept (12 screens; the revealed state's 4 removed).

## Built, screen by screen

Pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/undrawn/`, phone and desktop, graphite and stone. No drawn frame; checked against briefs I8, I9 and rules.md §12.

| Picture | State | What it shows |
|---|---|---|
| `item--lookalike` | `desktop-item-lookalike` | One critical Banner: "Website looks like another site", the finding's detail, "Don't sign in there unless you're sure it's the real site.", WHAT TO DO. Other findings would be one line `NN more in Health` |
| `item--conflict` | `desktop-item-conflict` | Desktop: the needs-you block at the top of the detail, `CONFLICT // 2 COPIES`, the sentence with the other copy's date, KEEP THIS COPY solid, KEEP OTHER COPY text. Phone: the strip with RESOLVE; nothing in the slot |
| `item--conflict-confirm` | `desktop-item-conflict-confirm` | "Keep this copy?" Question, focus on Cancel; on a phone opened from the strip's sheet |
| `item--trashed` | `desktop-item-trashed` | Info Banner "In Recently deleted. Deleted for good after 30 days." with RESTORE on a desktop, none on a phone (the bottom row restores) |
| `item--purge` | `desktop-item-purge-confirm` | Delete "Old gym account" for good? from the ⋯'s last row, destructive, focus on Cancel |
| `item--fill-only` | `desktop-item-fill-only` | A fill-only share: "Fills in the browser only; never shown or copied.", no share, no large type, no files |
| `item--crown-jewel` | `desktop-item-wallet` | The Use zone in CrownJewelSurface with its mark and word, locked SHOW and COPY, no SHARE |
| `item--tier` | `desktop-item-tier` | RiskTierBadge VERIFIED beside the title |
| `item--large-type`, `item--large-type-code` | `desktop-item-large-type(-code)` | unicron's LargeTypeView: viewer 960, full screen on a phone, DONE, HIDES IN 01:59 |
| `item--wifi-card` | `desktop-item-wifi-card` | Viewer `WI-FI // GUEST CARD`, "Join Rivera-Guest", a Tile with the network and the QR code (dark on light in both themes), caption, `HIDES IN 59 S`, PRINT CARD, DONE focused |
| `item--web-crown-jewel` | `web-item-wallet` | The crown jewel in the web vault |

Looked at 768×1024 and 844×390 too (`$S/shots/after/lockdown-vault/`, not sent). §12 by eye: one primary per layer (DONE, the Question's yes, the block's one solid), one needs-you per screen (tested), no glass or gradient, the live color only on the hiding countdowns.

## What changed

- `features/security/item-security.tsx`: the notice slot's one Banner (look-alike, then the `state` prop's Banner, then the first finding by severity) and the `NN more in Health` line; a finding's fix is in the playbook WHAT TO DO opens. Props: `state` added.
- `features/vault/detail-pane.tsx` (the notice slot): the archived Banner passed to ItemSecurity; the conflict registered with `useNeedsYouSource` (row 5, `shows: { item }`); `WaitingOnYou` in the slot; the old warning Banner and its two buttons gone. The Question's yes is "Keep other copy".
- `features/vault/wifi-card.tsx`: AdaptiveDialog `viewer`/`full`, Tile, unicron `QrCode` (from the core's grid), DigitGroups on the paper; every timer, the gate, the wipe and the print rules kept.
- **Bug fixed** (`item-field.tsx`, vault-1's, and `large-type.tsx`): a crown jewel's large type read again after the gate closed, with no proof, and the gate asked again (five reads for one reveal in a test). `getSecret` now holds the gate's stable `run`.
- Tests: `item-security.test.tsx` (rewritten, 3), `item-states.test.tsx` (new, 11), `crown-jewel.test.tsx` (+1), `vault-depth-detail.test.tsx` (the guest card's renamed controls). `apps/web/e2e/steps/items.ts`: Done, "QR code to join …".
- Harness: `states/vault.tsx` (`built` on 13 states; the revealed state waits for the gate to arm), `steps/vault.ts` (`keepConflictCopy`).

## Left out, and why

- **`item--crown-jewel-revealed` is not sent:** a revealed SecretField inside CrownJewelSurface is unreadable (its wash and ink take the same color). A unicron fix; the state still runs (it pictured the gate still asking before; fixed).
- **The print through `[data-print-page]`:** the card keeps the existing `[data-print-card]` rules. `[data-print-page]` would print the whole dialog, and AdaptiveDialog takes no attribute for its popup.
- **A site that added a passkey** stays on the passkey's row (vault-1), not in the slot.
- **"The other copy: edited …" in mono:** NeedsYou has no meta line; it joins the sentence.
- A trashed item's fields keep COPY (read "no copy on its row" as the list row).

## Unicron gaps

1. NeedsYou / NeedsYouEntry: no mono meta line. Screen: a conflict.
2. No segmented countdown for a hiding layer. Screen: the guest card.
3. LargeTypeView aligns groups at their foot: an uncaptioned group sits lower ("719 / 649 / 45"). Screen: large type of a code.
4. AdaptiveDialog takes no attribute for its popup (no `[data-print-page]` viewer). Screen: the guest card's print.
5. QrCode draws stone ground and ink, not pure white and black.
6. A revealed SecretField in CrownJewelSurface is unreadable. Screen: a crown jewel, revealed.

## Asks for the integrator and other lanes

1. found-6's block sits flush on the item's overline (no gap) at every width: master-detail's spacing.
2. `qrPath` in `depth-model.ts` is now used only by its test; archive both with `features/depth/qr-code.tsx` at the fold.

## Questions for Sean

1. D830: one Banner and a line to Health, the fix behind WHAT TO DO (not on the item).
2. D831: the conflict as the yellow block with KEEP THIS COPY solid.
3. D832: the look-alike's title is the finding's own words, not "Careful: …".
4. D834: the printed password in groups of three, or one run?
5. Should a trashed item's fields still offer COPY?

## Not verified

- Not runnable here: `pnpm ds:ratchet` (counted by reading), WebKit, the Tauri shell's clippy and tests, cargo deny and vet.
- The paper itself (no picture of a print); the Touch ID prompt over the viewer; a screen reader through the needs-you sheet; axe (shots ran `--skip-axe`).
- No server of mine is left running; the e2e server stopped with its run.
