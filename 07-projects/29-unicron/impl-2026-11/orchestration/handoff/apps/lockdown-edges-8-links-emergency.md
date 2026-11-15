# Lockdown edges-8: Links, emergency access and sharing one item (briefs S4, S5, I7)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `edges`, worktree `/home/user/wt/lockdown-edges`, branch `wt/lockdown-edges`. Not pushed._

## Summary

- **Commit:** `af026cd` on `wt/lockdown-edges`. Record: `docs/plan/91-redesign-links-emergency.md` (D990 to D999; D196 and D221 reaffirmed; R12 answered for Links and Emergency).
- **Built:**
  - **Links (S4)** as list + detail: SHARE TEXT and ASK FOR SECRET (secondary); one field for a share link or a request link, with its password in a `SecretField`, and OPEN; SHARE LINKS NN and REQUESTS NN as `ListRow`s with DELETE (asks) and OPEN ANSWER. What a link or answer held opens in the detail: OPENED // SHARED WITH YOU, a `SecretField` per secret, Field Rows for text, a `FileChip` for a file, KEEP IN MY VAULT, then "Kept in your vault."
  - **Forms:** Share text, Ask for a secret and Answer a request. A dialog on a desktop; a full screen on a phone with an extended worded yes.
  - **The link shown once** (`LinkLayer`): a mono line cut in the middle. COPY LINK is the one primary, full width, and the copy's own `clears_in_secs` sets the seconds. DONE is secondary on a desktop and a leading text button on a phone.
  - **Emergency (S5)** as list + detail: the grants with `wait 7 days // 02 vaults` and the state's word. The detail has where it stands, WAITING PERIOD, VAULTS, OPENS, actions by state and WHAT HAPPENED as LogRows.
    - ADD EMERGENCY CONTACT is a Form through the gate. Nobody compared: an Empty State with OPEN PEOPLE.
    - END IT, STEP DOWN and ASK FOR ACCESS ask a Question first.
  - **Needs-you row 4:** EMERGENCY ACCESS // OPENS NOV 03, REVIEW. On the grant's own screen the solid action is STOP IT, which acts at once with no gate and no Question.
  - **I7, share one item:** `ItemShare` keeps its export and props and adds `open` and `onOpenChange`. It has two Forms:
    - With someone: `// not compared`, They can as RadioRows, SHARE through the gate, toast "Shared X with Y".
    - As a link: Lasts, Opens at most, password `SecretField`, CREATE LINK through the gate, then the link once.
  - **Stopping a share asks:** `StopSharing` is used now in Vaults → Items shared one by one, with no gate.
  - **Web Links:** the desktop's `LinksTab` over the worker. A pasted share link opens its own `/s/` page.
- **Counts (by reading):** className on a unicron part: desktop 0 (baseline 4), popup 0. Look-alikes: 1, the vault lane's `QrCode` in `wifi-card.tsx`, unchanged; this slice adds none.

## Built, screen by screen

All in `$S/shots/built/lockdown/undrawn/`, phone and desktop, graphite and stone, at scale 2: 14 screens, 56 files. There are no Figma frames for these. I also looked at 768 × 1024 (strict run, 90 of 90). I did not look at 844 × 390.

| Picture | State | What |
|---|---|---|
| `sharing--links` | `desktop-sharing-links` (new) | The Links list; "Nothing open." beside it at 1440 |
| `sharing--share-text` | `desktop-sharing-text-link` | The Share text Form |
| `sharing--link-once` | `desktop-sharing-text-link-once` (new) | The link shown once, COPY LINK, DONE |
| `sharing--request` | `desktop-sharing-request-link` | The Ask for a secret Form |
| `sharing--link-refused` | `desktop-sharing-paused-request` | A split view refuses a request link; the core's words under the fields |
| `sharing--opened` | `desktop-sharing-opened` | An answer opened in the detail (pushed on a phone) |
| `sharing--emergency` | `desktop-sharing-emergency` (new) | The grants; Alex's detail at 1440 |
| `sharing--emergency-add` | `desktop-sharing-emergency-add` | The Add emergency contact Form |
| `sharing--emergency-requested` | `desktop-sharing-emergency-requested` | Row 4 with STOP IT on the grant's own screen (the strip on a phone) |
| `item--share-menu` | `desktop-item-share-menu` | The two rows under SHARE |
| `item--share-person` | `desktop-item-share-person` | Share Harbor Health |
| `item--share-link` | `desktop-item-share-link` | A link to Guest Wi-Fi |
| `item--share-link-once` | `desktop-item-share-link-once` | The item link shown once |
| `web-sharing--links` | `web-links` | Web Links under PEOPLE · LINKS |

## For the integrator

1. **Row 4 on every screen:** add `<EmergencyWatch enabled={shares} onNotice={notice} />` (from `features/sharing/emergency-section`) in App.tsx beside `<PairingDialog/>`. In the same change, delete the `<EmergencyRequests …/>` line in `sharing-view.tsx`: both register the same ids. Until then, row 4 shows on Sharing only (the sidebar's Sharing mark still counts it everywhere).
2. **vault-1:** move "Share…" into the item's ⋯ menu by passing `open` and `onOpenChange` to `ItemShare`; it then draws no button. Mount `StopSharing` under Details → SHARED WITH if wanted.
3. **Files outside my slice's list:**
   - `sharing-view.tsx` (lane-owned, edges-7's): mounts the new tabs.
   - `vault-sharing.tsx`: Stop sharing asks.
   - `features/vault/detail-share-entry.test.tsx`: one menu name changed, "As a share link…" to "As a link…", because the test names my control.
   - `states/steps/edges.ts`: `openRow` takes any list and an optional pane name.
   - New files: `emergency-model.ts`, `share-layer.tsx`.
4. **Gone:** `ShareLinksSection`, `RequestLinksSection` and `EmergencySection` (nothing else imported them). `LinkFields` moved from `item-share.tsx` to `link-once.tsx`.

## Left out, and why

- Row 4 outside Sharing: App.tsx is frozen (see above).
- The ⋯ entry and SHARED WITH on the item: vault-1's detail pane.
- A link row's name: the list calls return none (W8).
- A web offline state for Links: the worker's refusal shows under the field instead.

## Unicron gaps (doc 91 §7)

1. **No full-screen form part, and no leading slot in `AdaptiveDialog`.** Built with Sheet, TopBar and SheetFooter. Screens: every Form here.
2. **`SectionHeader` draws children only when collapsible.** Screen: emergency (WHAT HAPPENED).
3. **No middle-cut text.** Screen: link once.
4. **`ListRow` has one action slot.** Screen: links (REQUESTS rows).
5. **A disabled `SecretField` (edit) has no `disabledReason`.** Screen: links, offline.

## Questions for Sean

1. **D994:** row 4 replaces the old red "Emergency" line. It shows on every screen, with STOP IT only on the grant's own screen. Agree?
2. **D996, new words:** ACCEPT, DECLINE, END IT and OPEN THEIR VAULTS (was Agree, Say no, End this, Open the vaults). STEP DOWN is kept so it stays reachable. Agree?
3. **D992 and D998, new Questions** before deleting a link and before stopping an item share. Agree?
4. **"Ready" on your own contact:** the brief has no row for it, so I kept STOP IT as a secondary button there. Agree?
5. **D999:** on the web, a pasted share link leaves the vault for its `/s/` page. Agree, or hide that half of the field on the web?

## Checks

- **`checks.sh edges-8 desktop web capture`, port 8841: 20 of 20 steps `exit=0` in one run** (web e2e 16 of 16, including the share-link and request-link flow through `steps/sharing.ts`). An earlier run failed on a strict-mode label (fixed in the step) and a later one on CPU-starved timeouts from other lanes; the clean run is the third. `showAnswer` holds Space on the hold-to-show control, since the web's reveal is hold.
- Strict `pnpm shots` at 1440, 390 and 768 for the verify prefixes plus `desktop-sharing-links`: 90 of 90, exit 0.
- `shots:built`: 56 files, exit 0.
- rules.md §12 by eye:
  - One needs-you per screen.
  - One primary per layer: COPY LINK, SHARE, CREATE LINK, ASK THEM, SEND IT, ACCEPT or OPEN THEIR VAULTS in a detail.
  - Removals are text; red appears only in Questions and END IT.
  - No glass and no gradients.

## Not verified

- `pnpm ds:ratchet`: snds/dsa answers 403. I counted by reading with the two tools instead.
- Not runnable here: cargo, wasm and native builds (lane mode); the Tauri shell's clippy and tests; the WebKit engine check; cargo deny and vet. Rust is unchanged.
- Row 4 on non-Sharing screens; a real file in a link; the 844 × 390 views; a screen reader.

## Servers

The e2e server on 8841 and the capture servers stopped with their runs. None of mine is left running.
