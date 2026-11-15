# Lockdown screens-7-status-server: Status and Server

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane "screens", worktree `/home/user/wt/lockdown-screens`, branch `wt/lockdown-screens`. Commit `27efc01`. Record in the repo: `docs/plan/82-redesign-status-server.md` (D900–D909). Not pushed._

## Summary

Settings → Status and Settings → Server rebuilt from briefs T4 and T5. There is no drawn frame for either.

- **Status** is now rows: the proofs with VERIFIED or NOT YET badges, account and sync, this device, and Details (shut).
- **Status has one critical Banner:** sign in again, revoked, or the split view in D328's whole sentence. The account form is now "Sign in".
- **Server:** shows where the vault lives, what discovery found, and a review of a server's key before anything is sent. Moving the vault is a form; on a phone, MOVE MY VAULT sits on the bottom row. Then This server, as rows.

## Built, screen by screen

The pictures are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/undrawn/`, phone and desktop, graphite and stone.

| Picture | What |
|---|---|
| `settings-status--proofs__*` | LOCKED, EVEN FROM US: Master password, Secret Key, Vault history, Public log ("Checked Today 16:14") and Log mirrors ("Other servers agree"), each VERIFIED. CHECK NOW is secondary in the header. ACCOUNT AND SYNC: the server host, login, last sync and "Until 2026.11.08 15:20" with SIGN IN; SYNC NOW is a text action. THIS DEVICE: name, persona, "05 // 01 revoked" devices, items. DETAILS is shut. No filled button. |
| `settings-status--sign-in__*` | The shell's Banner "Lockdown isn't syncing" on Status. Its SIGN IN opens the Sign in form: Server, Login name, Master password, Secret Key. SIGN IN waits with "Type your master password first." |
| `settings-status--split__*` | A critical Banner: "This server's public log doesn't match a mirror", D328 and D375's whole sentence, then the mirror's words. The Log mirrors row is gone. |
| `settings-status--local__*` | No server words. SYNC has one row: YOUR VAULT "Your vault is kept on this computer only." with SET UP SYNC. There is no CHECK NOW, public log or session. |
| `settings-server--discovery__*` | YOUR VAULT "Syncs with vault.rivera.example" with LEARN MORE. SERVERS FOUND 03 as Radio Rows; the one that needs https is off. LOOK AGAIN and TYPE ADDRESS. THIS SERVER: RESTORE DRILL with PASSED, LOG MIRRORS 02, then Your own mirrors with SAVE MIRRORS. |
| `settings-server--confirm-key__*` | "Use nas.rivera.example:8443?": overline SERVER KEY, the one sentence, then ADDRESS, FOUND and SERVER KEY in DigitGroups. Focus starts on CANCEL; the yes is USE THIS SERVER. A 560 dialog on desktop, a sheet on a phone. |
| `settings-server--move__*` | "Move your vault to nas.rivera.example:8443": login, master password, the caption, CANCEL and MOVE MY VAULT. On desktop it is a 640 dialog. On a phone the pushed Server screen holds the form, and MOVE MY VAULT is an extended FloatButton on the bottom row, with its reason as a caption. |

I also took, but did not send: `desktop-status-checked` (Details opened with the check's lines), `-check-failed` (a compact critical Banner under the header), `-no-account` (REGISTER and SIGN IN, both secondary), `-register`, `-revoked` ("This device can't sync" and the core's sentence, no sign-in) and `desktop-settings-server-local`. I looked at every state at 768×1024 (the rail shell, one column). I did not take 844×390.

## Left out, and why

1. **Registering without a Secret Key** (T4's third form). `OptOutRegister` in `depth/join-device.tsx` is mounted nowhere today. Adding it would be a new way in; leaving it out keeps the slice small. A later screens slice can add it under REGISTER.
2. **The key review is a ConfirmDialog at review size**, not an ApprovalSheet. This is the same as the join (doc 78 D862); the reason is Unicron gap 1.

## Files

- `features/status/status-view.tsx` + test
- `features/account/account-dialog.tsx` (now an AdaptiveDialog with SecretFields; the props only gain `hasKit`)
- `features/server/{server-settings, server-checks, server-picker}.tsx` + `server-settings.test.tsx` and `server-checks.test.tsx`
- `features/depth/join-device.test.tsx` (TYPE ADDRESS, the control's new name)
- `features/settings/settings-view.tsx` (the `Embedded` wrapper around Status is gone)
- `design/capture/src/states/screens.tsx`: ids kept, `built` on 7 states; new states `desktop-status-sign-in` and `desktop-settings-server-confirm`; the split state now answers unlock too, so its mirrors show
- `docs/plan/82-redesign-status-server.md`

I edited no frozen file and no file owned by another lane. `server-client.ts` is untouched.

## For the integrator and the foundation

- `App.tsx`'s sign-in Banner offers SIGN IN to a revoked device too. On Status I draw the revoked Banner instead, but Items still offers SIGN IN. Fix: skip `signIn` when `sign_in.reason == "revoked"`.
- `fixture/commands.ts`: the candidate `vault.rivera.example` is `in_use` even for a local account, so the local Server capture shows it checked.
- The shell's `AccountDialog` mount has no `hasKit`, so the Secret Key field always shows there. It is optional, the same as before. Pass `status.recovery !== "none"` at the fold if wanted.

## Unicron gaps

1. `ApprovalSheet` has no server kind, requires `onReport`, and has a 60 s timeout. Screens: Server's key review, and the join's.
2. `FloatButton` has no `disabledReason`. Screen: MOVE MY VAULT on a phone.
3. `SecretField mode="edit"` is controlled only, so the passwords and Secret Key sit in React state while a form is open. Screens: Sign in, Register, the move.
4. `SectionHeader action` is meant for a text button; T4 puts a secondary CHECK NOW there, and it is taller than the rule. Screen: Status.
5. `Banner` has no list slot for a split's mirrors. Screens: Status, Server.

## Questions for Sean

1. D902: Status now has no filled button at all (CHECK NOW secondary, SYNC NOW text), as T4 says. R19 read as "one filled button" — is zero right?
2. D903: a passing CHECK NOW says nothing; its lines go under Details. OK?
3. D904: I kept today's "Log in again" as SIGN IN on the SESSION row, so it stays reachable. Keep it or drop it?
4. D908: a local vault is now asked "Use <host>?" before the move form (before: "Move your vault to <host>?" with CONTINUE). OK?
5. The VERIFIED badge uses the success tone, and NOT YET is neutral. Is green right, or neutral for both?
6. Q2 (standing): Status and Server live inside Settings.

## Checks

- `LANE=1 LOCKDOWN_REPO=/home/user/wt/lockdown-screens LOCKDOWN_E2E_PORT=8831 checks.sh screens-7 desktop web capture`: **all 20 steps exit=0**. That covers desktop (lockfile, typecheck, lint, test, build, classname, desktop-bare); web (install, build-wasm, typecheck, lint, test, build, cargo, e2e on 8831, including live.spec's server lines); and capture (install, typecheck, lint, build, engines). Logs: `$S/lockdown-gw/logs/screens-7/`. `ss` is missing on this machine, so I could not check the port first; the e2e's own server on 8831 passed.
- Strict `pnpm shots --sizes 1440x900,390x844,768x1024 --only desktop-status --only desktop-settings-server`: 78 of 78, exit 0, in `$S/shots/after/lockdown-screens-s7/`.
- `pnpm shots:built` for the same states: 28 files (7 screens × phone/desktop × graphite/stone), exit 0.
- `count-classname.mjs`: desktop 0 (baseline 4), popup 0. `lookalikes.cjs` over desktop src: 0 (baseline 0).

## Not verified

- `pnpm ds:ratchet` did not run (snds/dsa answers 403). I counted by hand instead: `count-classname.mjs` gives desktop 0 (baseline 4) and popup 0; `lookalikes.cjs` over desktop src gives 0 (baseline 0).
- Also not runnable here: the Tauri shell's clippy and tests (no WebKitGTK), the WebKit engine check, cargo deny and vet. No Rust changed.
- Not proven: a real server's discovery, key check and move; the bottom row with a real on-screen keyboard; a screen reader on the review's first focus; axe.
- rules.md §12 by eye:
  - One primary per layer: NEW ITEM in chrome; the content has none. USE THIS SERVER, MOVE MY VAULT, SIGN IN, REGISTER and DONE each sit in their own layer.
  - Each state is said once: the Badge word beside a factual value.
  - No glass and no gradient. The live tone is only on COPYING YOUR VAULT. No needs-you was added.
  - Counts are written 02, 03, 05 // 01.
- Servers: none of mine are left running. Shots used an ephemeral port and closed it; the e2e on 8831 stops itself. `$S/shots/after/lockdown-screens-s7/` is mine; delete it after the merge.
