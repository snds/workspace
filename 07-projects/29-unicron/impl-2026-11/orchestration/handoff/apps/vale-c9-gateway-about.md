# Vale c9-gateway-about: the gateway's door, Team members, About with app and server updates

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane notes-settings, slice c9 (briefs X9, T10, T11, T12). No drawn frames._

## Summary

- **Commit:** `77efd6e` "The gateway's door, Team members and About with app and server updates (ADR-0112)" on `wt/vale-notes-settings` in `/home/user/wt/vale-notes-settings`, on top of `dcb1598`. **Not pushed.**
- **Checks:** `check-notes-settings.sh` exit 0 (typecheck, lint, build:demo, build, relay tests, ratchet, lockfile proof).
- **Ratchet (counted by reading):** className **74 → 74**, style 0, spread 0, raw buttons 11. The old files' classes sat on plain elements, and no className on a unicron part is left in this lane's files, so there was nothing to lower; `.dsa/baseline.json` is unchanged. Look-alike estimator: 0.
- **Pictures:** lane groups `-g outside -g settings-team -g settings-about -g update-mark` all pass (phone, desktop, medium; graphite and stone). Full `pnpm shots`: 886 of 898 passed; the 12 failures are the known mail-search scene asks from c7/c8 (`mail-summary`, `mail-screener`, `search-all`, 4 each), none from this slice. Set: `$SP/shots/after/vale-notes-settings/`.
- **For Sean** (2×, `$SP/shots/built/vale/undrawn/`): `outside--{gateway-sign-in,join,invitation-ended}__{phone,desktop}__{graphite,stone}.png`, `settings--{team-members,about,about-server}__{phone,desktop}__{graphite,stone}.png` (24 files).
- **ADR:** 0112 (`docs/decisions/0112-gateway-and-about.md`) with its row in `docs/architecture.md`. DC12 recorded as Proposed (Q13).

## Built, screen by screen

- **The gateway's door (X9)**, `features/gateway-sign-in.tsx`, in `AppFrameFocus` (432, lockup, one primary full width; at the phone's foot above the keyboard), with its own Toaster.
  - Sign in: GATEWAY overline, "Sign in.", one line; EMAIL ("Only if you were invited to the team."); GATEWAY PASSWORD + "The GATEWAY_PASSWORD it was started with.", or PASSWORD once an email is typed; SIGN IN with its loading state.
  - Wrong password = the field's error: "That isn't the gateway password." / "That isn't your password." (the gateway's own sentences are mapped client-side; other words, e.g. too many tries, pass through).
  - Join at `/join#<code>`: CHOOSE A PASSWORD ("At least 12 characters."), JOIN; a short password is the field's error on submit (it was a disabled button with no reason).
  - Ended invitation (spent, expired, or no code): `EmptyState tone="critical"` "This invitation has ended." / "Ask for a new link." Shown after JOIN, since the gateway only says so when the code is tried.
- **Team members (T10)**, `features/team-members.tsx`: section line = the caption; PEOPLE NN as `FieldRow`s (name label; email mono or "Owner (you)"; badge NOT JOINED YET; NEW LINK; REMOVE in the overflow menu → `useConfirm` "Remove {name}?", "They're signed out now. What's assigned to them goes back to nobody.", REMOVE, focus on Cancel). ADD MEMBER (secondary) → form layer NAME · EMAIL · CREATE INVITATION; then INVITATION LINK with COPY LINK ("Copied", no toast) + "Works once, for {days} days. It won't show again." + DONE. NEW LINK opens the same link layer; its failure is a line under the row. Skeleton rows while loading; critical empty state + TRY AGAIN on a failed read.
- **About (T12)**, `features/updates/about-section.tsx` (`AboutBody`, moved out of `settings/section-bodies.tsx`) and `features/gateway-updates.tsx` (`GatewayUpdatesSection`, export name kept):
  - THIS APP (`isDesktopApp()`): `UpdateStatusRow` + `AutoCheckSwitch` with Vale's words (`update-model.ts`): "Vale {version} · {channel}", "Up to date.", "Checking…", "Downloading {version}…", "{version} is ready.", failure in critical; CHECK FOR UPDATES, RESTART TO UPDATE / RELOAD APP, RELEASE NOTES; "When Vale opens and every six hours." Silent save with failure line.
  - SERVER (owner): VERSION with "{version} is out."; UPDATE TO {version} primary (helper + newer), RELOAD SERVER and CHECK FOR UPDATES secondary; the backup line; LAST CHECKED; auto check "At start and every six hours. It only looks."; without the helper UPDATE COMMAND (mono, COPY, RELEASE NOTES) and the helper's install steps. While restarting: "The gateway goes away for a moment. Everyone signs in again.", f5's UPDATING SERVER, then `SIGNED_OUT` → the door.
  - Toasts removed (DC12): "Vale gateway {v} is running", both auto-check toasts, "Command copied". The mark (f2) now also comes from the real updater path and shows on About's list item.
  - `sections.ts`: About shows for `isDesktopApp()` or a gateway's owner; the `gateway` id still lands on About (the section itself left the list in c1).
- **Seams** (no core change): `features/updates/gateway-client.ts` routes the gateway's calls through `gateway()`, equal to `core/client.ts`'s functions except under a demo stand-in; the door reads `doorSession()` after the demo starts. `updateClient()` now returns `Promise<UpdateClient | null>` and accepts a demo stand-in (`standInForUpdater`); `withUpdates` unchanged for callers.
- **Scenarios** (`core/demo-scenarios/settings.ts`): `gateway-owner` (now a team of four incl. the owner, a newer image, helper ready), `gateway-no-helper`, `gateway-signin`, `gateway-join`, `invitation-ended`, `desktop-update-ready`. Demo passwords: owner "demo-gateway-password", member (with email) "demo-member-password".
- **Scenes** (all asserting): `outside.mjs`: `outside-signin`, `outside-signin-wrong`, `outside-signin-done`, `outside-join`, `outside-join-short`, `outside-invitation-ended`. `settings.mjs`: `settings-team-members`, `settings-team-invite`, `settings-team-remove` (focus on Cancel), `settings-team-removed`, `settings-about-app`, `settings-about-restart`, `settings-about-server` (UPDATE TO the one primary), `settings-about-server-command`, `settings-about-server-updating` (line, UPDATING SERVER, then the door), `settings-update-mark` (sidebar, rail, phone button; no toast). Kept `settings-gateway` passes.

## Inventory (2.1 gateway row; 2.6 Team members, Gateway updates, About), kept row by row

- Gateway sign-in (owner and member), first password via invitation, joining: kept.
- Team members: list, add + link, new link, remove (now asks through the shared question): kept.
- Gateway updates: version/channel, check, auto check, Update, Reload, follow-the-restart, helper problem + install steps, the update command and the build page: kept, under About › Server.
- About (desktop): version/channel, check, restart, reload, release page, auto check: kept.
- Gateway sign-out: in Accounts (c1).

## Self-check, rules.md §12 (sign-in screen and About; by eye, no density meter)

- Door: unicron parts only on the 4 px grid; lockup, head, fields 16 apart, groups 32 apart; one primary; no glass, gradient or shadow; critical ink only on the field's error and the ended state's overline.
- About: rows and the frame's head; one primary at most (Server's UPDATE TO); identity fill only on primaries, the switch and the current item.
- **Flaws:** the ended invitation's `EmptyState` keeps its own 16 px inset, so it sits 16 px in from the lockup; on a phone Server's VERSION value cuts in the middle ("… rged change)"); the update caption repeats the long image tag.

## Left out, and why

- **RESTART TO UPDATE as the one primary, CHECK FOR UPDATES secondary, RELOAD APP text:** waits on a Unicron gap (below); `UpdateStatusRow` draws all as text actions. The asserting scene checks RESTART replaces RELOAD and no other primary is in About.
- A newer *server* image does not mark the way into Settings: `app/update-mark.ts` is mail-search's (ask below).
- No debug gateway was run: checked on demo scenarios only.

## Unicron gaps

1. **`UpdateStatusRow` has no emphasis:** every action is a text action; T12 wants RESTART TO UPDATE as the one primary and CHECK FOR UPDATES secondary. Screen: Settings › About (This app).
2. **`EmptyState` in `AppFrameFocus`** keeps its pane inset, 16 px off the lockup's edge. Screen: outside › invitation ended.
3. **No server variant of `UpdateStatusRow`:** Server's VERSION row and its three buttons are composed from `FieldRow` + `Button`. Screen: Settings › About (Server).

## Asks for other lanes

- **mail-search** (`app/update-mark.ts`): also mark Settings for a gateway's owner when the server's check says a newer image is out (`gateway().updates()` from `features/updates/gateway-client.ts`).
- **mail-search** (`app/update-mark.ts`): `useDemoUpdate` (f2's `update-ready`) and `desktop-update-ready` now overlap; either may stay.

## Questions for Sean

1. DC12 (Q13): no toast for any update, the mark the one signal. Approve?
2. The door's titles "Sign in." / "Join the team." with a GATEWAY / INVITATION overline: fine?
3. Should the server's newer image mark the way into Settings like the app's update does?
4. Members' rows show NEW LINK for joined members too (as today, for a forgotten password). Keep?

## Not verified

- A real gateway: sign-in, wrong password, join, remove, Update and Reload through the host helper (no debug gateway run; scenarios only).
- The desktop updater in Tauri; `pnpm ds:ratchet` itself (counted by reading).
- Screen readers, WebKit, a real phone.
- No server of mine is left running; the harness serves on its own port and stops it.
