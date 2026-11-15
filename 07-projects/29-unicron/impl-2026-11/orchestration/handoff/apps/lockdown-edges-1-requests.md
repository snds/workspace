# Lockdown edges-1: requests wait behind the needs-you; reviews on unicron's ApprovalSheet

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `edges`, worktree `/home/user/wt/lockdown-edges`, branch `wt/lockdown-edges`. Not pushed._

## Summary

- **Commit:** `b6fcd13` on `wt/lockdown-edges`. Record: `docs/plan/84-redesign-requests.md` (D920 to D924; D925 to D929 free).
- **Built:** brief A1 (requests) and X3 rows 1 to 3. A passkey request (row 1), a pairing request (row 2) and a device request (row 3, when the core sends one) wait as the needs-you and never open by themselves. REVIEW opens unicron's `ApprovalSheet` (a sheet on a phone, a review 560 dialog wider). Closing decides nothing (Q3; changes D156 and D208). DECLINE on the block answers at once.
- **Checks:** run with `$S/ld-edges/checks-lane.sh` (lane mode, see "Not verified"), logs in `$S/lockdown-gw/logs/edges-1*`.
  - `edges-1` (desktop web capture extension): web 8 of 8 `exit=0` (**web e2e passed**, port 8841), capture 5 of 5, desktop 6 of 7 (desktop-bare caught my own ran-out test racing the sheet's tick, and `edges-1b` a flash of the compact line as a device review closed; both fixed: the sentence now follows the sheet's own timeout, and row 3 uses the same `useReview` hold as rows 1 and 2). Extension: wasm copy, typecheck and build `exit=0`; **`ext-build-native--lane-check` and `ext-test` exit=1**: the shared target has no `examples/browser-endpoint` (only `cargo build -p lockdown-desktop --example browser-endpoint` makes it), so every spec that starts the desktop endpoint stops at "browser-endpoint is missing" (7 failed, 59 not run, 14 passed). No extension file changed in this slice.
  - After the fixes, on the committed tree: `edges-1f` desktop 7 of 7 `exit=0` (424 of 424 tests, twice), `edges-1g` capture 5 of 5 `exit=0`. Two runs between them (`edges-1c` to `-1e`, load 19 to 35) timed out at 5 s in files this slice does not touch (first-run, join-device, template-designer, editor-organize, keys, gate); re-run at load 12 they passed.
- **Counts (by reading):** className on a unicron part: desktop 0 (baseline 4), popup 0. Look-alikes 0 in desktop and extension (`lookalikes.cjs`; I put the sheet first in both components so `PairingDialog` and `PasskeyApprovalDialog` no longer score 0.70 against Dialog).
- **Shots:** strict `pnpm shots --only desktop-approval` at 1440×900, 390×844, 768×1024 and 844×390: 64 of 64, 0 failures; again after the last fix at the first three sizes: 48 of 48. `pnpm shots:built --only desktop-approval`: 28 files (the ran-out four re-taken after the fix).

## Built, screen by screen

All in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/`, `__phone__` and `__desktop__`, graphite and stone, scale 2.

| Picture | State | What, and beside Figma |
|---|---|---|
| `drawn/sign-in-request--review` | `desktop-approval-passkey` | Beside `desktop-09-sign-in-request-review.png` and `mobile-11-sign-in-request-review.png` (+ `-stone`). Same frame: overline SIGN-IN REQUEST // 02:00 LEFT, the title, close, Field Rows, one sentence, the no (secondary, close icon) and the yes (primary, fingerprint) named APPROVE WITH TOUCH ID because the fixture's approve route is the platform check. Differences, each from data or from the sheet: the title is the request's own words ("Sign in to pixelforge.example as sam_r", not "Steam on a Windows PC"); one BROWSER row instead of ACCOUNT, DEVICE, NEAR, TIME (W5); "02:00 LEFT" instead of "00:40 ago" (the capture's reduced motion rounds the countdown to 5 s; no "ago"); no lock-on-deny sentence; DECLINE not DENY (D208's word); **the sheet adds a 30-segment rule, a TRUST row and THIS WASN'T ME** (unicron gap 1), so on the desktop the yes wraps to two lines. |
| `undrawn/sign-in-request--pairing` | `desktop-approval-browser-pairing` | PAIRING REQUEST // 02:00 LEFT, "Pair Chrome on Sam's MacBook Pro?", BROWSER and KIND rows, "Approve only if the Lockdown extension in your browser shows this code.", 482 913 in DigitGroups (large), the sentence about what a paired browser can do, CODES DIFFER and THEY MATCH. |
| `undrawn/sign-in-request--device` | `desktop-approval-sheet-seam` | The seam for row 3 (no core source; mounted standalone): DEVICE REQUEST // 01:00 LEFT, "Sam's new phone asks to join", WHERE and WHEN, three digit cells, DENY, APPROVE (disabled until the digits match), THIS WASN'T ME. |
| `undrawn/sign-in-request--ran-out` | `desktop-approval-passkey-ran-out` | Ran out with the review open: SIGN-IN REQUEST // EXPIRED, the rule empty, "This request ran out.", CLOSE alone. Taken on the real clock with a 10 s request. |
| `undrawn/sign-in-request--gate` | `desktop-approval-passkey-gate` | The password route: the yes is plain APPROVE; pressing it opens the gate over the review ("To approve this sign-in.", CANCEL, CONFIRM). The gate's own words (CROWN JEWEL, "Account password") are found-6's gap 1. |
| `undrawn/needs-you--sign-in-strip` | `desktop-approval-passkey-strip` | Phone: the yellow strip over the bottom row, SIGN-IN REQUEST // 01:57 LEFT over the request's words, REVIEW. Matches `mobile-01-items-list.png`'s strip in place and size. Desktop: the block at the top of the detail column over "Nothing open." |
| `undrawn/needs-you--sign-in-block` | `desktop-approval-passkey-block` | Desktop / 01's block over an open login (Pixelforge): 648 × 160 at x 744, as `desktop-01-items-login-sign-in.png`; REVIEW solid and DECLINE as text. Differences: the frame's "Review sign-in" / "Deny" are X3's REVIEW / DECLINE; the line is the request's words; the block sits above the item's title (found-6's placement, its question 5). Phone: the login with the strip. |

Looked at, not sent: every state at 768×1024 (the rail shell; the block under the Items head) and 844×390 (the review as a dialog over the short screen; the strip compact in the trailing layout, whose text opens the review), in `$S/shots/after/lockdown-edges/`. Also `desktop-approval-under-editor`: the compact line on the New login editor's top edge.

## What changed

- `apps/desktop/src/features/approvals/`: `requests.ts` (new: `usePolledRequests`, `useReview`, `useApproveWords`, `isCancelled`, `requestLine`, the words), `request-source.tsx` (new), `approval-sheet.tsx` (`DeviceApproval` gets `dismiss="keep"` and an optional `title`; new `DeviceRequests` for row 3), `test-host.tsx` (new, tests only), `approval-sheet.test.tsx`.
- `features/passkeys/passkey-approval-dialog.tsx` and `features/browsers/pairing-dialog.tsx`: rewritten on those; exports and props unchanged. Their tests rewritten (12 and 5 tests).
- `design/capture/src/states/edges.tsx` (3 states kept with `built`, 5 new), `states/steps/edges.ts` (`waits`, `pressReview`, `review`, `rest`).
- `docs/plan/84-redesign-requests.md`.
- **Outside the owned paths (a test that named these controls):** `apps/desktop/src/components/labelled-actions.test.tsx` (foundation). Its R1 cases for pairing ("The codes differ, then Pair") and the passkey request ("Decline, then Approve") rendered dialogs that opened by themselves through `LabelledActions`. They now open from REVIEW and moved into the file's unicron group, checking "Codes differ" / "They match" and "Decline" / "Approve" with the same `expectComputedWords` the approval sheet's case uses. No assertion was dropped. Please confirm.
- `PairingDialog` no longer uses `spaced()` from `browser-client.ts` (frozen; the export stays). `LabelledActions` is now used by neither dialog (the integrator's fold may delete it, plan note 9).

## Left out, and why

- **ACCOUNT, DEVICE, NEAR, TIME, "ago", "locks this login":** no request carries them (W5; app spec question 6).
- **Row 3's source:** the core has no `approvals()`. `DeviceRequests` is wired and tested, mounted nowhere; App.tsx is frozen and would mount it when the core gains the call.
- **The block on the item a request names:** requests name no item, so the block shows on every screen (app spec).
- **Focus on the title, tab order no then yes, the time said at 30 s inside the review, the error as a compact Banner:** unicron owns these inside `ApprovalSheet` (gaps 2 to 4). The needs-you still says the time on arrival and at 30 s (doc 68).

## Unicron gaps (doc 84 §4)

1. `ApprovalSheet` always draws THIS WASN'T ME and a TRUST row. A1 gives passkey and pairing reviews only the no and the yes. Ask `report={false}` and `tier={null}`. Until then the report action declines, and its one-second notice ("the host will sign that session out") is not true for these two. Screens: `sign-in-request--review`, `--pairing`.
2. Focus starts on the no (or the first digit), not the title; DOM order is yes, no, report, not no then yes. Ask `initialFocus="title"` and the no first. Screens: every review.
3. The sheet speaks "10 seconds left"; A1 wants the time at arrival and at 30 s. Ask an `announceAt` knob.
4. A failed answer is an "Error: …" caption, not a compact critical `Banner`. Screen: the answer failed.
5. Ran out keeps the facts above "This request ran out." A1 replaces the body. Small.
6. The yes wraps at 560 with three actions in the footer. Goes with gap 1.
7. The disabled no while working has no `disabledReason` line under it (#37). "Waiting for the answer" is the sheet's sentence instead.

Also seen, foundation's (doc 68): the compact line over a tall layer (the editor) clamps to the window's top edge and covers the editor's header (`desktop-approval-under-editor`).

## Questions for Sean

1. **Q3 / D920, D921:** requests wait behind REVIEW and closing a review decides nothing (changes D156 and D208). Today a dialog pops up and closing it declines.
2. **D922:** the review shows only what the request knows: no account, device, place or time, no lock-on-deny.
3. **D923:** the pairing words THEY MATCH / CODES DIFFER / "Paired {name}" replace D156's "Pair" / "The codes differ".
4. Should DECLINE on the yellow block decline at once (picked, X3 rule 3), or open the review?
5. The frames draw "Review sign-in" and "Deny" on the block; X3 says REVIEW and DECLINE (picked). Which?

## Not verified

- `pnpm ds:ratchet` (snds/dsa answers 403; never cloned). Counted by reading with `count-classname.mjs` and `lookalikes.cjs`.
- **Lane mode:** `$S/lockdown-gw/checks.sh` has no `LANE` handling any more (it was rebuilt in found-3), so it would run `cargo build`, the wasm builds and the native build in this worktree, which plan note 1 forbids (the disk had 2.5 GB free). I ran `$S/ld-edges/checks-lane.sh`: the same steps in the same order, except that `web-build-wasm` and `ext-build-wasm` copy the main checkout's outputs, and `web-cargo` and `ext-build-native` only check that the shared target holds the binaries. Rust is byte-identical to the main checkout (`11209fc`). **The extension's specs that drive the desktop endpoint (`passkeys.spec`, `menu-pairing.spec` and five more) did not run** for want of that binary, which only a cargo build makes. They drive the Rust endpoint over native messaging, not the app's React review, so this slice cannot change their outcome; the integrator should run `checks.sh … extension` in the main checkout (not lane mode) once.
- The Tauri shell's clippy and tests (no WebKitGTK), WebKit, cargo deny and vet.
- A real screen reader and real keyboard focus in the review (jsdom tests check that Escape and the close button decide nothing).
- The gate over the review with the platform check (Touch ID) itself; the capture fakes the routes.
- rules.md §12 by eye: one primary in each review layer (the yes; in the gate state the gate's CONFIRM is the top layer's one primary), one needs-you per picture, no solid primary within 96 px of the block in the content (NEW ITEM is the sidebar's), no glass or gradient; reading text on the grid not measured.

## Servers

The web e2e used port 8841 and stopped its own server. The capture runs served on port 0 (their own) and stopped. None of mine is left running.
