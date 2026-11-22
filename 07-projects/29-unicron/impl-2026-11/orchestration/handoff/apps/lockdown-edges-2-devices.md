# Lockdown edges-2: Devices, Add a device, Signed in, Security keys (brief T2)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `edges`, worktree `/home/user/wt/lockdown-edges`, branch `wt/lockdown-edges`. Not pushed._

## Summary

- **Commit:** `28a81c6` on `wt/lockdown-edges`. Record: `docs/plan/85-redesign-devices.md` (D930 to D939).
- **Built:** Settings → Devices as four sections of unicron Field Rows (DEVICES, SIGNED IN, SECURITY KEYS, a collapsed DETAILS with the ids), Add a device as an offer dialog (unicron `QrCode`, the code with COPY, a time-left rule) then the compare review on `ApprovalSheet`, and a `ConfirmDialog` before every revoke, end and key removal. `DevicesView` keeps its export and props.
- **Checks:** see "Checks" below (`$S/lockdown-gw/logs/edges-2*`).
- **Counts (by reading):** className on a unicron part: desktop 0 (baseline 4), popup 0. **Look-alikes: 1, see the first item under "For the integrator".**

## For the integrator (read first)

1. **Look-alike from another lane's file.** Add a device now uses unicron's `QrCode` (#53, as the slice asks). Once that name is used in the app, `features/vault/wifi-card.tsx` (vault lane, brief I9) and its own local `function QrCode` read as a look-alike (`lookalikes.cjs`: `1.00 QrCode = QrCode features/vault/wifi-card.tsx`). So this branch alone estimates 1 against baseline 0. I did not edit the vault lane's file. Fix: the guest card draws through unicron's `QrCode` (`modules` from its grid; I9 lists #53), or its local function is renamed. The merged tree must read 0 before the ratchet runs.
2. **`features/depth/qr-code.tsx` is deleted here** (plan note 9 had it for the fold), because it was a same-name look-alike too once unicron's `QrCode` is used. Its test in `depth.test.tsx` now draws unicron's `QrCode` from the same rows with the same assertions.
3. **The digits stay plain labelled text** on this side, as screens-3 kept them on the joining side: `DigitGroups` has no character between groups, so the frozen `device-link.spec.ts` cannot compare the two sides. Switch both sides together (this `add-device.tsx` to `matching={{ mode: "compare", code: sas }}`, screens' `join-device.tsx` to `DigitGroups label="Digits to compare"`) and change screens' `digitsToCompare` to read the groups joined by a space.
4. **The joining screen's sentence** (screens' `join-device.tsx`) says “choose “Add a device””; the button now says ADD DEVICE (no article on buttons). Screens owns that line.
5. **Outside my paths:** `components/labelled-actions.test.tsx` (foundation). Its R1 revoke case rendered Devices' old dialog through `LabelledActions`; revoke is now unicron's `ConfirmDialog`, so the case moved into the unicron group (`expectComputedWords` on Cancel and Revoke). `LabelledActions` keeps its own R1 case (a direct render, same assertions), because 30 other dialogs still use it until the fold. No assertion dropped. Please confirm.

## Built, screen by screen

All in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/undrawn/`, `__phone__` and `__desktop__`, graphite and stone, scale 2 (32 files). No drawn frame (Desktop / 08 draws a three-row Devices group in Settings; the layout follows its Field Row form).

| Picture | State | What |
|---|---|---|
| `settings-devices--list` | `desktop-devices` | DEVICES 05: this device first with Now and THIS DEVICE; the others with their last use from the session list (`Today 15:08`) or "Added 2026.04.02"; platforms cased; REVOKE on live ones; the revoked ThinkPad last with REVOKED 2025.10.04. ADD DEVICE. SIGNED IN 05 with END and END ALL OTHERS. SECURITY KEYS with ADD KEY and REMOVE. DETAILS collapsed. Phone rows stack (label over value). |
| `settings-devices--only-this` | `desktop-devices-only-this` | One row, then "Only this device. A second device is what gets you back in when this one is lost.", ADD DEVICE. SIGNED IN hides itself when the server lists no session. |
| `settings-devices--revoke` | `desktop-devices-revoke` | ConfirmDialog over linux-a7f3: LINUX-A7F3 // LINUX, "Revoke linux-a7f3?", the line ending "A revocation never comes back.", CANCEL focused, REVOKE critical. A sheet on the phone. |
| `settings-devices--add` | `desktop-devices-add` | Review dialog (a sheet on the phone): DEVICE LINK // 10:05 LEFT, "Add a device", the "I already use Lockdown" sentence, unicron's QR (dark on the stone ground in both themes), H7K2M-Q9XPD with COPY, the segmented time rule, "Waiting for the new device", CANCEL. |
| `settings-devices--add-compare` | `desktop-devices-add-compare` | ApprovalSheet: NEW DEVICE // 08:40 LEFT, "Add Sam's new phone?", the sheet's rule, TRUST row (gap), "Approve only if Sam's new phone shows these six digits.", 418 902, THIS WASN'T ME (gap), THEY DON'T MATCH, THEY MATCH. |
| `settings-devices--end-session` | `desktop-devices-end-session` | ConfirmDialog: SIGNED IN, "End every other session?", CANCEL, END ALL OTHERS. |
| `settings-devices--from-health` | `desktop-devices-from-pq` | Opened from Health's quantum-safe line: Studio desktop selected (primary-soft, the 2 px edge), scrolled to and focused. |
| `web-devices--list` | `web-devices` | The web vault's Settings → Devices: the same sections. |

Looked at, not sent: every state at 768×1024 (the rail shell; the offer and compare as dialogs) and 844×390 (rows default size; the compare dialog fits with its footer), in `$S/shots/after/lockdown-edges/`. The QR reads dark on light in graphite and stone (unicron draws the stone ground and its ink in both, not pure black on white).

## Left out, and why

- **No gate before revoke and key removal (X5, D196, D221):** the app adds none, but the core still runs its own `Approve` gate (`App::device_revoke` and `App::security_key_remove` call `approve`, D101), and Rust does not change. The new test proves the app asks first and opens no gate of its own when the core does not ask. Dropping the core's gate is a core slice (question 1).
- **NEW mark on a device from a new-sign-in finding:** no finding names its device (W4). The finding already links to Devices (vault lane).
- **Digits in `DigitGroups`:** see "For the integrator" 3.
- **Device and session ids on rows:** moved to DETAILS (R14).

## Unicron gaps (doc 85 §4)

1. `DigitGroups` has no character between groups (shared with doc 78). Screens: `--add`, `--add-compare`.
2. `ApprovalSheet` always draws TRUST and THIS WASN'T ME (doc 84 gap 1). Screen: `--add-compare`. THIS WASN'T ME declines the link here.
3. `FieldRow` has no `selected` state; the wrapper uses ListRow's `bg-primary-soft edge-l` classes. Screen: `--from-health`.
4. `FieldRow` takes no `role`; each row sits in a `div role="listitem"`. Screens: every section.

## Questions for Sean

1. **D931:** X5 says revoking a device and removing a security key ask a Question with no gate. The core still demands its gate (D101). Keep the core's gate (as built), or plan a core change to drop it?
2. **D933:** closing Add a device (either layer) declines the link, unlike A1's requests where closing decides nothing. This device opened the link and nothing waits for it in the needs-you. Agree?
3. **D935:** "Only this device" is one line under the list, not an empty-state block with an icon. Enough?
4. **D930:** a device with no live session shows "Added {date}"; one with a session shows its last use with no word before it ("Today 09:02"), while a session row says "last used Today 09:02". Same words in both?
5. **D939 (Q2):** Devices stays a Settings section, reached also from Health and a new-sign-in finding.

## Checks

- `edges-2` (desktop web capture, `$S/ld-edges/checks-lane.sh`, port 8841): desktop-test and desktop-bare failed on my add-device test (the time rule read 10:01 when the clock was read before the offer; fixed: the time left never exceeds the offer's), plus three 5 s timeouts in first-run and vault-depth-editor at load 22 (not my files; passed in desktop-bare). web-e2e failed on my `steps/devices.ts` (`getByLabel("Device code")` also matched "Copy the device code"; fixed with `exact`). Then `device-link`, `live` and `pq-status` specs re-run alone: 3 of 3 passed.
- `edges-2b` on the committed tree (desktop web capture): **web 8 of 8 `exit=0` (web e2e 16 of 16, `device-link`, `live` and `pq-status` included), capture 5 of 5 `exit=0`**, desktop 5 of 7: `desktop-test` and `desktop-bare` failed only on 5 s timeouts at load 17 to 42 (2 and 8 tests, in editor-organize, template-designer, first-run, backups, row-menu, quick-palette, server-settings; none touched here).
- Desktop re-run twice more (`edges-2c` at load 22: rotating timeouts again; `edges-2e` at load 17 to 25): **`desktop-bare` 440 of 440 `exit=0`**, typecheck, lint, build and classname `exit=0`; `desktop-test` 438 of 440, the 2 failures 5 s timeouts in `first-run.test.tsx` (screens) and `template-designer.test.tsx` (an earlier edges slice, not touched), each of which passed in another run of the same tree. The machine's load never fell below 16 in the hour I waited (other lanes' checks). **Not every line reads exit=0 in a single run; I did not raise or skip a timeout.** The integrator should run `checks.sh … desktop` once on a quieter machine.
- Every test this slice owns (devices-view 9, sessions-section 6, add-device 4, security-keys 3, depth 3, labelled-actions) passed in every run but the first (the add-device clock bug, fixed).
- Strict `pnpm shots --only desktop-devices --only web-devices` at 1440×900, 390×844, 768×1024 and 844×390: 64 of 64, 0 failures. `pnpm shots:built` for the same: 32 files.

## Not verified

- `pnpm ds:ratchet` (snds/dsa answers 403; never cloned). Counted by reading with `count-classname.mjs` and `lookalikes.cjs` (look-alike note above).
- Lane mode: no cargo, wasm or native build; `checks-lane.sh` copies the main checkout's wasm and checks the shared target's binaries. Rust unchanged.
- The Tauri shell's clippy and tests (no WebKitGTK), WebKit, cargo deny and vet. The extension (not touched).
- The platform gate (Touch ID) after a Question; a real camera scan of the QR; a screen reader.
- rules.md §12 by eye: one primary per layer (THEY MATCH; the Question's yes; no solid on the screen itself, ADD DEVICE is secondary), no needs-you on these screens, accent only on the selected row's soft fill and edge, no glass or gradient; grid alignment of reading text not measured.

## Servers

The web e2e servers (port 8841) stopped by themselves; capture runs served on their own ports and stopped. None of mine is left running.
