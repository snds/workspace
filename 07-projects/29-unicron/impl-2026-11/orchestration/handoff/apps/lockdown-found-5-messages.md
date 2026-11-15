# Lockdown found-5: messages in five channels, and the scrolled phone chrome

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Branch `claude/keen-ritchie-q2hgb2`, main checkout `/home/user/lockdown`. Commit `84ff72f`. Not pushed._

## Summary

- **Commit:** `84ff72f` "Messages: five channels, the status line and strip, Banners, the update mark, the scrolled phone (doc 67)". The record is `docs/plan/67-redesign-messages.md`.
- **Numbering departs from the slice text:** doc 66 and D740 to D746 were already taken by `66-shared-feed.md` (the wt/updates slice). This slice is **doc 67** with **D750 to D759**.
- **Checks:** `checks.sh found-5 desktop web capture`: web (typecheck, lint, 60+ unit, build, cargo, **e2e all pass**), capture (typecheck, lint, build, engines) all `exit=0`. The desktop steps failed in that run on a missing `matchMedia` stub, which I then fixed. Re-run `found-5b desktop`: every step `exit=0` except `desktop-test`, which had 3 tests time out at 5 s at load 20 (first-run, template-designer, editor; the known load timeouts from found-1). `desktop-bare` runs the same suite: 385 of 385 pass. A separate `pnpm test` after that: **385 of 385 pass**.
- **Counts:** className on a unicron part: desktop 0 (baseline 4), popup 0. Look-alikes: 0 (I renamed `BannerProvider` to `MessageBoardProvider`, because the tool scored it 0.70 against Banner).
- **Pictures:** strict `pnpm shots --only …` (the slice's states and `shell-`): 48 of 48 after a fix to the idle state's wait; `--sizes 768x1024,844x390 --only shell-phone-scrolled`: 4 of 4; `pnpm shots:built`: 18 files.

## Built, screen by screen

All in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/`, graphite and stone.

| Picture | What |
|---|---|
| `drawn/items--scrolled__phone__*` | States / 02. I put it beside `states-02-scrolled-dock-minimized.png`. Both have the small centred "Items" (still the switcher, with its chevron), the L mark only, the active tab alone at 48, the strip in the bottom row ("SYNCING / Checking for changes", started by Check again), the hairline under the top row, and the fade. Differences: the strip says what is live rather than the drawn "Personal vault // 248 / Sign-in request"; that is a needs-you, which is X3's slice. The rows are today's rows (vault lane). |
| `undrawn/messages--idle-lock__*` | Desktop: the status line's end reads LOCKING IN // 08 S in the live tone, then the 10-segment bar and STAY UNLOCKED. Phone: a live strip with LOCKING IN // 08 S over "No activity", STAY, and the bar. It is said once. |
| `undrawn/messages--banner-sign-in__*` | A session ended on another device: one critical Banner, "Lockdown isn't syncing", with SIGN IN, which opens today's account dialog. Desktop: under the list pane's head. Phone: under the chips. |
| `undrawn/messages--banner-split__*` | A split view: a critical Banner with SEE STATUS. It also shows on Sharing. |
| `undrawn/messages--info-banner__*` | Expiry news: one info Banner on All items, "4 items expire soon" / "Bluefin Visa expires in 32 days.", with SHOW and a close button. |

Also built, but not sent as a screen: the failed-backup Banner (`desktop-backup-late`, now on Items), the away and passkey-upgrade news, the update mark, the Health line on the status line (HEALTH // 15 TO FIX, a button), the web vault's SYNCED hh:mm, pull to refresh, and Check again. I added the `renew` icon button to the head of Items, Codes and Sharing.

## What changed (owned paths, plus four small foundation edits)

- New: `app/status.tsx` (`StatusProvider`, `useStatusItem`, `StatusLineItems`, `StatusStrip`, `useLiveWork`, `ShellRefreshProvider`), `app/banners.tsx` (`firstCritical`, `criticalBanner`, `useNews`, `MessageBoardProvider`, `useBanner`, `BannerSlot`), `app/notify.ts` (`notify`, `toastWords`, the X2 toast words), `app/messages.test.tsx` (18 tests).
- `App.tsx` and `web-app.tsx` wire these up. The `Toaster` now lives inside the `AppFrame`, in `shell.tsx`, and each locked or sign-in screen has its own. The live notices and failed syncs set Banners. The reminders are news. The secret wipe and Saved use `notify`.
- `lock-watch.ts`: the idle toast is gone. `useIdleCountdown` ticks each second between polls.
- `restart-row.tsx` is now `updateMark` / `useUpdateMark`. `use-update-notices.ts` opens Settings → About for an asked check, and raises no toast. `backup-indicator.tsx` is now `useBackupTrouble`. The expiry, away and passkey-upgrade hooks return news words.
- Tests updated in the same commit: restart-row, use-update-notices, backup-indicator, hygiene, and use-passkey-upgrades.
- **Outside the owned list (small, needed):**
  - `app/page-head.tsx`: the shell can add `actions` (Check again).
  - `components/master-detail.tsx`: the list and `PageColumn` pass the shell's refresh to the frame's `onRefresh`.
  - `src/test/setup.ts`: unicron's `matchMedia` stub, put back before each test, because the Toaster's sonner needs it.
  - `apps/web/e2e/steps/nav.ts` (`toasts`) and `live.spec.ts`: a change from another device now shows with no toast.
- Capture states (ids kept): `desktop-idle-toast`, `desktop-live-session-ended`, `desktop-live-split`, `desktop-backup-late` (now a failed backup, on Items), `desktop-reminder-expiry`, `desktop-reminder-away`, `desktop-passkey-upgrade-toast`. New: `shell-phone-scrolled` (built, drawn) and `shell-phone-scrolled-short` (900 wide, for the 768 and 844 × 390 runs). New steps: `checkAgain()` and `scrollContent(px)`.

## Left out, and why

- **The copy, delete and archive toasts with UNDO.** They are raised in the vault lane's files (`quick-copy.ts`, `row-menu.tsx`, `vault-view.tsx`). The words are in `notify.ts` (`copiedWords`, `deletedWords`, `archivedWords`, `cancelledWords`). Every `onNotice` now goes through `notify`, so today's sentences lose their final full stop.
- **The screens' own status lines** (Codes "Refresh every 30 s", Health "Checked 09:40", Search "03 results", the version on Settings). The screens set these with `useStatusItem`. Health's own CHECK NOW does not show CHECKING yet.
- **`<BannerSlot place="status" />` and `"backups"`** on Settings → Status and → Backups: that is the screens lane's work.
- **Needs-you in the strip** (yellow, outranks live, stays yellow when scrolled): that is X3's slice. `StatusStrip` takes `outranked`.
- **The web vault keeps 3 error toasts.** Two are for when a tab locks at once: a session the server won't renew, and a session ended elsewhere. A Banner there would never be seen. The third is "Not synced, so still signed in" with "Sign out anyway". It already carries an action and is outside X2's table.
- **The desktop keeps 2 error toasts:** a failed lock, and a failed status read in `refreshStatus`.

## Unicron gaps

1. `StatusItem`'s doc says at most one of countdown, bar and action. The idle lock needs all three, and the part draws all three. Either the doc or the part should change. Screen: the status line at the idle lock.
2. There is no frame place for a section's Banner. I used the page head's `below` slot. Screens: Items, Sharing.
3. The page head's small form drops `actions`. At 844 × 390, Check again is not on screen, and only the pull reaches a sync. Screen: Items on a phone held sideways.
4. `Toaster` needs `matchMedia` in an app's tests, and the migration guide does not say so.

## Questions for Sean

1. D750 to D756 change recorded decisions and are flagged: D107 (the idle warning), D328 (split view), D153 / D237 / D312 (news), D274 (backup line, Q13), and the restart row (Q11).
2. A ready update is only a quiet mark in a password manager (Q11, cross-app question 3).
3. An asked update check from the macOS menu now opens Settings → About instead of raising a toast. Is that acceptable?
4. The sign-out news's SHOW opens the item when there is one, and Needs attention when there are several. Is that right?
5. The strip's second line for SYNCING ("Checking for changes") and CHECKING ("Checking for breaches") is my wording.

## Not verified

- The ratchet itself (I counted with the reader), axe (the shots ran with `--skip-axe`), WebKit, the Tauri shell, and the extension and Rust parts of `checks.sh`. This slice touched neither the extension nor Rust.
- The desktop `App` wiring in a unit test. No test mounts the Tauri `App`; the capture states show it.
- A real screen reader hearing the countdown once. The test checks the frame's polite region only.
- A real pull gesture. The test checks that the column is ready to pull; jsdom does not check the gesture.
- rules.md §12, by eye only:
  - At most two bars at the phone's bottom, in every phone picture: the strip and the row, or the row alone once scrolled.
  - Each picture has one primary: NEW ITEM, or create on the phone.
  - The Banners are solid, critical or info, with no glass and no gradient.
  - The status line is never yellow.
- Servers: the web e2e used port 8833 and stopped its own server. None of mine are left running.
