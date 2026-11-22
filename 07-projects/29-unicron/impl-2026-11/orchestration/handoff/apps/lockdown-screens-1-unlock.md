# Lockdown screens-1-unlock: Locked and unlock, web sign-in and unlock, link pages and key pages

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Lane "screens", worktree `/home/user/wt/lockdown-screens`, branch `wt/lockdown-screens`. Commit `7e03f7f`. Not pushed. Record in the repo: `docs/plan/76-redesign-unlock.md` (D840–D849)._

## Summary

- **Checks:** `LANE=1 … checks.sh screens-1 desktop web capture`: every step `exit=0` except `desktop-bare`, which had one test time out at 5 s at load 23 (`server-settings.test.tsx`, not touched here; it passed in `desktop-test` in the same run). Re-run at load 6, `checks.sh screens-1b desktop`: all 7 steps `exit=0` (desktop 415+ tests, desktop-bare green). Web unit 95 pass; **web e2e exit=0** (sign-in, the device-link join, lock, unlock, sign-out, the share and request links), port 8831, its server stopped itself. Capture typecheck, lint, build, engines `exit=0`.
- **Counts:** `count-classname.mjs`: desktop 0 (baseline 4), popup 0. `lookalikes.cjs` over desktop and web src: 0.
- **Pictures:** strict `pnpm shots --sizes 1440x900,390x844,768x1024,844x390 --only …` (the slice's eight prefixes): 208 of 208, exit 0, in `$S/shots/after/lockdown-screens/`. `pnpm shots:built`: 76 files in `$S/shots/built/lockdown/` (4 drawn, 72 undrawn).

## Built, screen by screen

All in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/`, phone and desktop, graphite and stone.

| Picture | What |
|---|---|
| `drawn/locked--locked__*` | Mobile / 13, Desktop / 10. Checked beside `mobile-13-locked.png` and `desktop-10-locked.png`: the 432 column, left aligned, lockup at its top, overline, display title, sentence, MASTER PASSWORD field, UNLOCK (desktop) / primary float button bottom right (phone). Differs only where data or capability is missing: the overline is `LOCKED // SAM@RIVERA.EXAMPLE` (name, Q15; no idle on this state), the sentence has no vault names, the primary is UNLOCK not "Unlock with Touch ID" (no quick-unlock command exists), the phone button is `unlocked` not the fingerprint. The title breaks "Lockdown / is locked." where Figma breaks "Lockdown is / locked." (font metrics at 48/48). A text button FORGOT YOUR PASSWORD? USE YOUR RECOVERY KIT is added (F1). |
| `undrawn/locked--idle` | `LOCKED // IDLE 10:00 // …`: the fixture's idle timer, read from `lockState()`. |
| `undrawn/locked--wrong-password` | The core's words under the field, the field in the critical edge. |
| `undrawn/locked--starting` | Lockup and one skeleton bar. |
| `undrawn/locked--cant-start` | `EmptyState tone="critical"`, THIS PC overline, "Lockdown can't start.", the core's sentence, TRY AGAIN. |
| `undrawn/locked--not-enrolled` | Title and today's paragraph, no action. |
| `undrawn/sign-in--password`, `--no-account`, `--refused`, `--rate-limited`, `--security-key`, `--email-wait` | W1: `WEB VAULT // VAULT.RIVERA.EXAMPLE`, "Sign in.", line tabs; the compact critical Banner; the two steps with their own titles and Cancel. |
| `undrawn/web-unlock--locked`, `--wrong-password` | W1 as F1, with SIGN OUT OF THIS TAB. |
| `undrawn/link-page--share`, `--share-opened`, `--request` | W2: mono facts lines, OPEN LINK; the info Banner, a Field Row and a SecretField; the request form with SEND. |
| `undrawn/key-page--second-factor`, `--add` | W2. |

Looked at 768×1024 and 844×390 for all of them (not sent): medium is the same column; on a phone held sideways the column scrolls and the field sits under the fold (the frame's scroll edge fades it), the float button stays in the trailing column.

## Left out, and why

- **`web-starting`, `web-cant-start` and `web-sign-in-device` are not sent.** Starting and can't-start are drawn by `web-app.tsx` (foundation, frozen): today's words now sit in the new frame, but not the brief's form. `WebStarting` and `WebCantStart` are built and ready in `sign-in-screen.tsx`. WITH A DEVICE is today's `JoinWithDevice` (screens-3 restyles it).
- **`desktop-locked-wash-narrow` carries no `built`:** it lives in `states/shell.tsx` (foundation). It shows the new lock screen.
- **Not drawn: Touch ID / Windows Hello as the primary**, and the OS prompt opening by itself. There is no command that opens the vault with quick unlock; the button shows only where `quickUnlock().available`, disabled with the core's `why` (never in the fixture).
- **The session-ended sentence and the third-try sentence** are built (`sessionEnded` on `WebUnlockScreen`, `triesLocked` on `UnlockScreen`, both optional props) but not passed: `App.tsx` and `web-app.tsx` are frozen.
- **Signing out with unsynced changes asks:** `NotSyncedQuestion` (ConfirmDialog) is built and tested; `web-app.tsx`'s `signOut` still raises today's toast with "Sign out anyway".
- First run, join, migration and forgot keep today's welcome layout (screens-2, screens-3). `MasterPasswordFields` only had its Caps Lock hook's type widened.

## For the integrator (frozen files this slice needed)

1. **Edited outside the owned paths, please confirm:** `apps/desktop/src/app/locked.test.tsx` (foundation). Its assertion `[data-slot^="app-frame"]` is null forbade the focus frame the contract requires for the lock screen. It now asserts the focus frame is present and that no `app-frame-*` part other than the focus frame's own, `app-frame-body` and `app-frame-announcer` is drawn. Sidebar, navigation, needs-you and wash checks are unchanged.
2. `App.tsx`: pass `triesLocked` to `UnlockScreen` when the gate locked the vault (`app/gate.tsx` throws `{ code: "locked", message: LOCKED_WORDS }`).
3. `web-app.tsx`: replace the `webError` block with `<WebCantStart server={server} reason={webError} onTryAgain={() => location.reload()} />`, the `!web` block with `<WebStarting />`, the signed-in-but-loading `<Frame><Spinner/></Frame>` may stay; pass `sessionEnded` to `WebUnlockScreen` after the live channel's `session_ended` (and drop that toast); open `NotSyncedQuestion` from `signOut`'s catch instead of the toast. Then add `built` to `web-starting` and `web-cant-start` (screens lane can do it after).
4. `states/shell.tsx`: `desktop-locked-wash-narrow` may take `built: { area: "locked", screen: "narrow", kind: "undrawn" }` if wanted.

## Unicron gaps

1. `EmptyState` carries its own inset inside `AppFrameFocus` (sits ~8 px in from the lockup). Screens: Locked can't start, link and key pages gone.
2. A ghost text button can't hang its word on the column edge; the app uses a plain wrapper with `-ms-4`. Screens: Locked, web unlock, email step.
3. `EmptyState`'s title is a `div`; a full-screen state passes an `h1` as its title. Ask: `titleAs`.
4. `SecretField` edit exposes no key events; Caps Lock is read from a box around it.
5. The phone's float button keeps its tooltip after a press (seen in `desktop-unlock-error` at 390: "Unlock" tooltip beside the button after the click). A touch press should not leave a tooltip.
6. Base `AppFrameFocus` docs: where the "one primary" sits on a phone (we use `AppFrameBottomRow variant="detail"`).

## Questions for Sean

1. D840 / Q15: the lock screen as drawn, name in the overline (here the login, `SAM@RIVERA.EXAMPLE`, when the account is on a server).
2. D842: UNLOCK stays the primary until fingerprint unlock is built; is the disabled Touch ID button with its reason (only where the build offers it) right, or leave it out entirely until it works?
3. D843: on a phone the unlock button is the float button with the `unlocked` glyph (Figma draws the fingerprint).
4. The sentence says "this Mac" / "this PC" (not the device's own name). OK?
5. The web core's wrong-password words ("The password didn't match") differ from cross-app §4 ("That isn't the master password."). Change the core's words?
6. D848: opened link secrets reveal with a press (toggle, 30 s), since a link page has no reveal setting.

## Not verified

- `pnpm ds:ratchet` (counted by reading), WebKit, the Tauri shell, the Rust workspace (no Rust changed; lane mode ran no cargo build), the extension (untouched).
- A real phone keyboard over the float button; a real screen reader.
- axe (shots ran with axe; I did not read `axe.json` line by line).
- rules.md §12 by eye only: one primary per screen (UNLOCK / SIGN IN / OPEN LINK / SEND / USE MY SECURITY KEY / ADD KEY, or the float button on a phone), reading text on the 4 px roles, spacing from the scale (gap 16/24/32), no glass, no gradient, no live colour, no needs-you.
- Servers: none of mine left running. `$S/shots/after/lockdown-screens/` is this lane's; delete it when the lane is merged.
