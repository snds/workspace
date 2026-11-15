# Lockdown screens-3-join: I already use Lockdown, existing installs, a forgotten password

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane "screens", worktree `/home/user/wt/lockdown-screens`, branch `wt/lockdown-screens`. Commits `7d4ac09` (screens-2's work, see below) and `1c2ec53`. Not pushed. Record in the repo: `docs/plan/78-redesign-join.md` (D860–D869)._

## Read first: screens-2 was left uncommitted

I found screens-2's whole slice (first run, doc 77, D850–D859) uncommitted in this worktree, last touched at 00:07; its `checks.sh screens-2` had stopped during `desktop-bare` (desktop typecheck, lint, test and build had passed), and it had no hand-off and no `shots:built` pictures. Screens-3 builds on it (`WelcomeColumn`'s folio, the SecretField master password fields). I committed it **unchanged, as its own commit** (`7d4ac09`, "as screens-2 left it in the lane") before starting, so nothing was lost and my slice is a separate diff. My checks below cover both. Still missing for screens-2: its hand-off and its `shots:built` pictures (`first-run--*`); I did not take them.

## Summary

- **Checks.** I ran `LANE=1 … checks.sh screens-3 desktop web capture` with port 8831; the e2e server stopped itself. Web typecheck, lint, test and build all passed, and **web e2e passed (`device-link.spec`'s join included)**. Capture typecheck, lint and build passed, and so did engines.
- **Desktop tests are not green in every run, because of machine load.** At load 14 to 34, other lanes' vitest and Chrome runs filled the four cores, and a few tests passed the 5 s limit each run:
  - `screens-3`: `desktop-test` failed one test (`editor-organize`, edges') and `desktop-bare` failed one (screens-2's `first-run` walk).
  - `screens-3b`, at load 28 to 34: both steps failed 4 to 10 such tests, all at about 5 s and all of them timeouts.
  - `screens-3c`: **`desktop-test` passed, 421 of 421**. `desktop-bare` failed 2 tests: screens-2's first-run walk (5109 ms) and the template designer (5103 ms, edges').
  Every one of these tests passed in at least one run. My 38 join, unlock and server tests passed alone at lower load. No timeout was raised and no test was skipped. **Re-run `checks.sh <label> desktop` when the machine is quiet** before trusting the branch. Screens-2's first-run walk takes about 4 to 5 s even alone, so it is close to the limit; that is screens-2's to shorten (split the walk).
- **Counts.** `count-classname.mjs` desktop 0 (baseline 4), popup 0. `lookalikes.cjs` over desktop and web src: 0.
- **Pictures.** Strict `pnpm shots --sizes 1440x900,390x844,768x1024,844x390` over the three prefixes: 120 of 120, exit 0, in `$S/shots/after/lockdown-screens/`. `pnpm shots:built`: 60 files (15 screens × phone/desktop × graphite/stone) in `$S/shots/built/lockdown/undrawn/`. I retook the two refusal pictures after adding a scroll step, so their Banners are in view.

## Built, screen by screen

All in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/undrawn/`, phone and desktop, graphite and stone.

| Picture | What |
|---|---|
| `join--ways` | F3: "Add this computer to your Lockdown", LEARN MORE, three RadioRows, the server list (RadioRows, LOOK AGAIN, TYPE AN ADDRESS), Login, Master password, Secret Key, SIGN IN, BACK (text). |
| `join--confirm-server` | The key question before anything is sent: ConfirmDialog, focus on CANCEL, Field Rows ADDRESS, FOUND, SERVER KEY in DigitGroups, CONNECT. |
| `join--device-code` | The device way, `Step 01 // 03`: the server discovery chose, the code with its hint, JOIN. |
| `join--no-server` | Discovery found none: the device way's own Server field ("Not needed when you paste the QR code's text."), no list. |
| `join--compare` | `Step 02 // 03`: the core's words, the six digits, CANCEL; the ways, list and BACK hidden. |
| `join--finish` | `Step 03 // 03`: approved; Login name, Master password, FINISH. |
| `join--device-denied` | The other device said no: compact critical Banner in the core's words with TRY AGAIN (empties and focuses the code field). |
| `join--sign-in-refused` | A refused sign-in after CONNECT: compact critical Banner over SIGN IN. |
| `join--security-key`, `join--email` | "Use your security key." / "Check your email.", the sentence, a live line, OPEN PAGE AGAIN and CANCEL. |
| `existing-install--master-password` | F4 M1, no folio: name, master password with strength, again, LOCK MY VAULT. |
| `existing-install--kit` | M2: Secret Key and Recovery code as SecretFields, CONTINUE with its reason, BACK, I DON'T HAVE IT (question: "New recovery kit?", NEW KIT). |
| `existing-install--server-password` | M3: the server's password, CONTINUE with its reason. |
| `forgot-password--kit` | K1: the kit's two lines, CHECK KIT with its reason, BACK. |
| `forgot-password--new-password` | K2: new master password, again, the sentence, SAVE NEW PASSWORD, BACK. |

Looked at 768×1024 and 844×390 (not sent): at 768 the column is the same 432 px, centred; at 844×390 the column scrolls under the lockup. The long join screen (the ways, the list and the fields) runs past one screen at every size, so a refusal Banner is brought into view when it appears.

## Left out, and why

1. **The six digits are not in `DigitGroups`.** `DigitGroups` draws its groups as spans with the gap in CSS and adds a spelled screen-reader span, so the element's text is `418902Digits to compare: 4 1 8, 9 0 2`. The foundation's frozen `apps/web/e2e/device-link.spec.ts` checks the joining side with `toHaveText(/^\d{3} \d{3}$/)` and then compares it with the approving side's text (edges' `add-device.tsx`, which shows plain `418 902`). Either change breaks the web e2e, and neither file is mine. The digits stay plain labelled text in `type-code-display` with tabular figures. **For the integrator:** switch both sides together (`join-device.tsx` here, `add-device.tsx` / the ApprovalSheet compare in edges) to `<DigitGroups value={sas} size="lg" label="Digits to compare" />`, and in `device-link.spec.ts` compare digits, e.g. read `[data-slot="digit-groups-group"]` texts joined by a space on both sides (a helper in `steps/unlock.ts`). Or ask Unicron for a real space between groups (gap 1).
2. **The key review is a ConfirmDialog, not an ApprovalSheet** (brief T5 says `ApprovalSheet matching="none"`): ApprovalSheet has no server kind, requires "This wasn't me" and times out after 60 s (gap 2).
3. **SCAN QR CODE** shows only where the host passes `scan` (the web vault with a camera); the desktop passes none, as before.
4. **F4 has no folio**, as its brief says ("No folio"), although the slice line says "with folios"; F3's device way has one (three steps); its sign-in and kit ways are one step each and show none (cross-app §4).
5. Settings → Server's own confirm dialog (screens-7) still uses today's Dialog; it now shows `ServerFacts` in the new Field Rows.

## Files outside the slice's listed paths (all in the screens lane)

- `features/server/server-picker.tsx` (screens-7's): restyled to RadioRows and text buttons, props unchanged, because the join screen draws it and the old bordered boxes and green links read as a half-built screen. Screens-7 continues from it.
- `features/server/server-settings.test.tsx` (screens-7's): a not-ready server is `aria-disabled` (Unicron's radio is a span); the key is read from its DigitGroups groups. Same meaning.
- `features/unlock/unlock-screen.test.tsx` (screens-1's): "Check kit", "Lock my vault" (renamed controls).
- `features/unlock/welcome.tsx`, `first-run.tsx` (screens-2's): `useFormFill()` moved into welcome.tsx so join, migration and forgot share it. No behaviour change.

No frozen file and no other lane's file was edited.

## Unicron gaps

1. `DigitGroups` text has no character between groups (and a copy picks up the spelled span). Screens: join (the six digits), Devices → Add a device, any test or copy of a code. Ask: a real space text node between groups, `aria-hidden` with the groups.
2. `ApprovalSheet` has no kind for trusting a server; `onReport` ("This wasn't me") is required and a 60 s timeout applies. Screens: join's key review, Settings → Server. Ask: a `server` kind or optional `onReport` and timeout.
3. `RadioRow disabled` is `aria-disabled` only; `toBeDisabled()` and form libraries read it as enabled. Ask: document it.
4. A ghost text button can't hang its word on the column edge (doc 76 gap 2): BACK, CANCEL, I DON'T HAVE IT, LOOK AGAIN use a `-ms-4` wrapper.
5. `AppFrameFocus` (pre.2 has it) holds long forms fine, but the join's ways + list + fields run past one desktop screen; a refusal can land below the fold, so the app scrolls the Banner into view itself. Ask: a focus-frame "scroll this alert into view" behaviour, or confirm it is the app's.

## Questions for Sean

1. D862: before joining, the server's key as a question with focus on Cancel (not the ApprovalSheet review the T5 brief names). OK?
2. D868: the Secret Key and recovery code are masked while typed (SecretField with Show) on forgot and the migration, where they were plain text. Masked kit entry is safer on a shared screen, slower to check by eye. Keep masked?
3. D861: each way's button names what it does (SIGN IN, RECOVER, JOIN, FINISH) where all said CONTINUE.
4. D864: while the six digits show, the ways, the server list and BACK hide; CANCEL is the only way out. OK?
5. The migration's M1 says LOCK MY VAULT even when the next step is M2 (the kit), as the brief draws it; M2's yes is CONTINUE. Should M2 say LOCK MY VAULT instead, since that is when it locks?

## Not verified

- `pnpm ds:ratchet` (snds/dsa answers 403): counted by reading with `count-classname.mjs` (desktop 0, baseline 4; popup 0) and `lookalikes.cjs` (desktop and web src: 0).
- The Tauri shell's clippy and tests (no WebKitGTK), the WebKit engine check, cargo deny and vet; no Rust changed and lane mode ran no cargo.
- A real camera scan, a real security key or emailed link, a real screen reader, a phone keyboard over the fields.
- rules.md §12 by eye (no APCA density meter run): one primary per screen (SIGN IN / RECOVER / JOIN / FINISH / CONNECT in its layer / LOCK MY VAULT / CONTINUE / CHECK KIT / SAVE NEW PASSWORD; none on the waits and the digits), reading text on the type roles (title, body, caption, overline, code-display), gaps from the scale (3, 6, 8 = 12, 24, 32 px), no glass, no gradient, the live color unused, no needs-you.
- Servers: none of mine left running. `$S/shots/after/lockdown-screens-s3/` is mine; delete it with the lane's other `after` folders when the lane is merged.
