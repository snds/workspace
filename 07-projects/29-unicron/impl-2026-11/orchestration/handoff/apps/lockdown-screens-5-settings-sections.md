# Lockdown screens-5-settings-sections: Browsers, Quick access, Appearance, Codes, Email aliases, Security checks

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane "screens", worktree `/home/user/wt/lockdown-screens`, branch `wt/lockdown-screens`. Commit `d3f1903`. Record in the repo: `docs/plan/80-redesign-settings-sections.md` (D880–D889). Not pushed._

## Summary

Six Settings sections inside doc 79's `SettingsFrame`, rebuilt from unicron Field Rows, Toggle Rows, Section Headers, one critical Banner, two forms and two Questions. No drawn frame (briefs T6, T9). Switches save silently; a refused save is one critical line under the row; only actions toast.

## Built, screen by screen

Pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/undrawn/`, phone and desktop, graphite and stone.

| Picture | What |
|---|---|
| `settings--browsers__*` | EXTENSION "Can reach this app" with how the host is checked; BROWSERS ON THIS COMPUTER 03 (two CONNECTED badges, CONNECT on Edge); PAIRED 02 with "Paired 2026.04.12" and REMOVE. |
| `settings--browsers-refused__*` | A critical Banner "Lockdown refused the browser host" with the core's two sentences; EXTENSION "Can't reach this app". |
| `settings--browsers-remove__*` | The Question: "Remove Firefox on Sam's MacBook Pro?" / "It can't fill or save logins until it pairs again, with a new code." REMOVE destructive. Before this slice, Remove unpaired at once. |
| `settings--quick-access__*` | The switch "Open quick access from anywhere ⌥ Space" (the key a Kbd), "⌘K inside Lockdown opens it too.", DETAILS opened: OUT OF SWAP "48 pages of keys", "Crash dumps are off." |
| `settings--quick-access-refused__*` | The core's problem as the switch's description, in critical text. |
| `settings--appearance__*` | THEME SYSTEM · STONE · GRAPHITE, DENSITY COMFORTABLE · COMPACT, "Compact fits more on the screen." Stacked rows on a phone (the chips wrapped beside a 140 px label before). |
| `settings--codes__*` | edges-5's `ClockSetting` as it is (its own "One-time codes" heading under the frame's "Codes": gap 1). |
| `settings--email-aliases__*` | The caption, SERVICES 01 (Relaymail, "14 aliases made", its domain, REMOVE), ADD SERVICE, the watch switch on. |
| `settings--email-aliases-add__*` | The form (a sheet on a phone): Service (NativeSelect), API key (SecretField edit, the service's hint), Your domain (optional), Your own server (optional), CANCEL, SET IT UP. |
| `settings--email-aliases-no-account__*` | The watch switch disabled with "This needs an account." under it (#37). |
| `settings--security-checks__*` | The caption, the breach check with its five-characters sentence, BREACH LIST "The public Pwned Passwords list" with CHANGE, the change-password check. |
| `settings--security-checks-list__*` | CHANGE's form: "Breach list address" with today's hint, CANCEL, SAVE LIST. |

Looked at 768×1024 for every state (the phone form, a section pushed). 844×390 not taken.

## Left out, and why

1. Codes' own heading and horizontal Field: `features/bridges/clock.tsx` is edges-5's; rendered as it is, as the slice says.
2. A last-used time on paired browsers, and a service's last failure on alias rows: the core has neither (no fake data).
3. The watch switch's description when there is no account: the row dims it below AA contrast (unicron gap 4); the reason line stands alone.

## Files

Owned and changed: `apps/desktop/src/features/browsers/browsers-section.tsx` + test; `features/quick/quick-settings.tsx` + new test; `features/bridges/alias-settings.tsx` + test; `features/security/security-settings.tsx` + new test; `features/settings/{density-setting.tsx, theme-setting.tsx (row size only), settings-index.ts, settings-view.test.tsx}`; `design/capture/src/states/screens.tsx`; `docs/plan/80-redesign-settings-sections.md`. `settings-view.tsx` needed no change (Appearance and Codes already render the right parts). No frozen or other-lane file edited.

## For the integrator and other lanes

- **edges-5:** `ClockSetting` should drop its h2 "One-time codes" and draw a `ToggleRow` (the frame's section head names it).
- **vault-8:** `SecuritySettings` keeps its export and props (`onSaved`); `security-view.test.tsx` still finds the breach switch by name. Its heading "How these checks work" is gone (the frame names the section).
- `QuickSettings` keeps its `onNotice` prop, unused now (no switch toasts).

## Unicron gaps

1. `SecretField mode="edit"` is controlled only, so a typed API key sits in React state while the form is open (before: an uncontrolled input read by ref). Screen: Email aliases → Add a service.
2. `ToggleRow` description has no critical tone; the shortcut's problem is a span in the critical text role. Screen: Quick access, shortcut refused.
3. `FieldRow` with a badge and no value leaves the value column empty. Screen: Browsers on this computer.
4. `ToggleRow` with `disabledReason` dims its description to half strength: axe color-contrast. Screen: Email aliases without an account.

## Questions for Sean

1. D881: REMOVE on a paired browser now asks first. Right, or too much for something you can re-pair?
2. D882: the passkey offer only on This Mac, not repeated in Browsers. OK?
3. D888: switches never toast here; connect, remove and set up do ("Google Chrome connected"). OK?
4. D889: the API key goes through `SecretField` (secrets only through SecretField) at the cost of React state while the form is open. Or keep a plain masked input read by ref until unicron has an uncontrolled mode?
5. Q21 (standing): the Theme words System / Stone / Graphite.

## Checks

- `LANE=1 LOCKDOWN_REPO=/home/user/wt/lockdown-screens LOCKDOWN_E2E_PORT=8831 checks.sh screens-5 desktop web capture` (load 17 to 24 from the other lanes): exit=0 for desktop lockfile, typecheck, lint, **desktop-test (452 of 452)**, build, classname; web install, build-wasm, typecheck, lint, build, cargo, **web-e2e (port 8831; Theme and the CSP in web-vault.spec)**; capture install, typecheck, lint, build, engines.
- **Not all green:** `desktop-bare` exit=1 (448 of 452: 5 s timeouts in server-settings, editor-organize, template-designer, and one quick-palette text check) and `web-test` exit=1 (100 of 101: a 5 s timeout in sign-in-screen). None of those files is touched by this slice, and the same tests passed in desktop-test of the same run. Re-run once alone at load 20: quick-palette, server-settings and sign-in-screen pass; editor-organize and template-designer (edges lane) still time out at 5 s, as in screens-3/4's runs. No timeout raised, no test skipped. **Re-run `checks.sh <label> desktop web` when the machine is quiet before trusting the branch.**
- Note: this checks.sh (rebuilt in found-3) does not read `LANE`; its web-build-wasm and web-cargo steps ran (127 s, 795 s) into the shared `CARGO_TARGET_DIR`. Disk went from 14 GB to 8.7 GB free while other lanes were also working. No Rust changed.
- `count-classname.mjs`: desktop 0 (baseline 4), popup 0. `lookalikes.cjs` over desktop src: 0 (baseline 0).
- Strict `pnpm shots --sizes 1440x900,390x844,768x1024` for the six prefixes: 72 of 72, exit 0, in `$S/shots/after/lockdown-screens-s5/`. axe on these states: the shell's own (nav label mismatch, the section list's `ul`, the phone h1 outside a landmark, all present in screens-4's run) and one of mine, color-contrast on the no-account watch row, fixed by leaving the dimmed description out (gap 4); not re-run with axe after the fix, but the shots:built pictures are after it.
- `pnpm shots:built`: 48 files (12 screens × phone/desktop × graphite/stone), exit 0.
- Servers: none of mine left running (shots served on an ephemeral port and closed; the e2e on 8831 stops itself).

## Not verified

- `pnpm ds:ratchet` (snds/dsa answers 403): counted by reading and with `count-classname.mjs` and `lookalikes.cjs`. The Tauri shell's clippy and tests (no WebKitGTK), the WebKit engine check, cargo deny and vet.
- A real browser connecting through a written manifest, a real Wayland refusal, a real alias service, a screen reader on a Kbd inside a switch's name.
- rules.md §12 by eye: one primary per layer (NEW ITEM in chrome; none in the sections; SET IT UP / SAVE LIST / REMOVE in their layers), rows on the 4 px grid (52/64 rows, 32 between groups), no glass or gradient, the identity color only on switches and the current nav item, no live color, no needs-you added.
