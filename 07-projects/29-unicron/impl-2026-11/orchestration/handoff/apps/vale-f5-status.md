# Vale f5-status: status and messages, built once

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice f5 of the Vale rebuild. It builds brief X4 and the channels of cross-app decisions §1._

## Summary

- **Commit:** `2426e85` "Status and messages built once: live strip and status line, section banners, load state, copying (ADR-0086)" on `claude/keen-ritchie-q2hgb2` in `/home/user/Vale`, on top of `03ec9fe`. **Not pushed.**
- **Checks:** `check.sh` exit 0: typecheck, lint (no warnings), build:demo, build, notes-relay 18 of 18, ratchet, lockfile.
- **Ratchet, read from the source:** unchanged. 129 className, 1 style, 0 spread, 15 plain buttons. `.dsa/baseline.json` is not touched. Look-alikes by the estimator: **0**.
- **Pictures:** `pnpm shots` 430 of 430 (the 386 from before with their old names, and 44 new, medium width included). Set: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-f5/`. Against f4's set, no old picture differs by 100 pixels or more.
- **For Sean:** 12 pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/undrawn/` (list below).
- **ADR:** 0086 is taken. The next free number is **0087**.

## What was built

### Live status (`app/live-status.ts`, `app/status.tsx`)

One model, `useLiveStatus()`, picks the one live state. The phone's strip and the desktop's status line both read it.

| State | Source | Phone strip | Status line |
|---|---|---|---|
| Sending, in the undo window | the outbox (`useSending`) | `SENDING // 08 S` · the subject · UNDO · a bar of 10 | `SENDING // 08 S` · the bar · UNDO |
| Updating the server | `setServerUpdating`, set by Settings' gateway update while it waits | `UPDATING SERVER` | the same |
| Offline | `navigator.onLine` (`hooks/use-online.ts`) | neutral `OFFLINE` · "Last synced 09:16" | `OFFLINE // LAST SYNCED 09:16` |
| An account stopped syncing | `lastError` | none (Mail's banner) | critical `WORK // NOT SYNCING SINCE 08:36` |
| First sync | `lastSync` null | `FIRST SYNC // WORK` · "Fetching mail" | `FIRST SYNC // WORK` |
| Checking, asked for | `checkMail()` in flight | `SYNCING // PERSONAL + WORK` · "Checking 2 accounts" | `CHECKING // 2 ACCOUNTS` |

- **Two items at most on the line:** the live one, then the screen's fact. In Mail, "not syncing" and "offline" take the fact's place, since the fact is the sync time.
- **"Check again":** in Mail the idle fact is a button with the tooltip "Check for new mail".
- **`checkMail()`** is the one asked-for check: pull to refresh, a second tap on Mail's tab, "Check again", the page head's button, the sheet's row. Background checks show nothing.
- **Two sends** show the newest: `SENDING // 2 MESSAGES // 10 S`. UNDO takes back the newest.
- **Ctrl+Z or ⌘Z** outside a field, select or editor takes back the newest send.
- **The strip's text area is a button.** It opens Scheduled while sending and the Folders sheet while syncing. UNDO is its own button.
- **Every phone screen** shows the sending strip: alone at the foot on Settings (16 from each side, measured); inside a full-screen form through `FormStrip` (in `EditorFrame` and the composer's sheet); scrolled into the bottom row it shows `10 S` and UNDO only.
- **Screen reader:** one fixed sentence ("Sending Saturday ferry. 10 seconds to undo.") goes to the frame's polite region. The ticking number is hidden.

### After a send (`features/mail/outbox-watcher.tsx`, `features/mail/sending.ts`)

- `OutboxWatcher` moved out of `composer.tsx`. The "Sending… Undo" toast is gone.
- A send that leaves its window: the toast "Sent {subject}". A failed one: "Not sent: {subject}" with EDIT, which stays.

### Toasts

- unicron's `Toaster` already stood in the frame (f2). The scenes now prove its placement: bottom left of the content on a desktop; the strip's slot on a phone; never a third bar; it waits for a sending strip.

### Section banners (`app/section-banner.ts`, `app/section-notice.tsx`)

- `useSectionBanner(section, banner)`: one critical banner per section, or null.
- From medium width up it stands under the status line, across the content. On a phone it stands under the page head (`MasterDetail` places it).
- **Mail's sync error fills it now:** "{Account} account stopped syncing", the server's words, OPEN ACCOUNTS. Position matches Desktop / 05 (banner at y 88 to 152).

### Load state (`components/load-state.tsx`)

- `<LoadState place error hasData onRetry>`: the last good list under "Couldn't load {place}" with TRY AGAIN, or the critical empty state "Can't load {place}." No list uses it yet.

### Copying (`lib/copy.ts`)

- `useCopy` for a COPY control ("Copied" for 2 s, no toast). `copyText` for a menu or a key (toast "Copied {what}"). Blocked clipboard: the label and the value in a toast, selectable, 6 s.
- The note's "Copy as Markdown" uses `copyText`.

### Missed reminders (`features/calendar/missed-reminders.ts`, `missed-list.tsx`)

- The store: the items, `raised`, `openMissed()`, `closeMissed()`. `MissedList` is mounted in `App.tsx`: a question-size dialog, a sheet on a phone; a row opens its event or note.
- `ReminderWatcher` fills the store. Two or more missed reminders are now one toast with SEE.

### Demo scenarios (`core/demo-scenarios/status.ts`)

`sync-error`, `first-sync`, `syncing`, `send-fails`, `slow`, `dav-error`, `relay-error`, `empty-inbox`, `no-account`, `offline`, `missed`.

### Scenes

- `shell.mjs`: `status-syncing`, `status-first-sync`, `status-sending`, `status-sync-error`, `status-offline`, `status-missed`, `status-copy-blocked`.
- `mail.mjs`: `toast-placement`; `mail-archived-toast` keeps its name. `send` is exported for other lanes.
- All assert, at desktop, phone and medium width (missed and copy: desktop and phone).

## Pictures for Sean

In `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/undrawn/`, each as `__phone__` and `__desktop__`, `__graphite` and `__stone`. I looked at each, at 1× or on a sheet.

- `shell--status-syncing`: beside `states-04-loading.png`, the strip's place, size and words match. Unicron's live tone adds a square mark and live ink on the overline; Figma draws neither.
- `shell--status-sending`
- `shell--status-sync-error`: beside `desktop-05-mail-sync-error.png` and `mobile-07-mail-sync-error.png`. The line's item is critical with a glyph, where Figma draws plain ink. On a phone the banner sits under the chips, which are part of the head.

**Self-check, rules.md §12** (strip and line, by eye; the density meter was not run): the strip is 48 high, 8 above the row; text is in unicron's roles; no hot spot; the create button is still the one primary; live ink only on live states; the critical item has its glyph and words; no yellow, glass or gradient. One flaw: the sending strip's bar touches the title's descenders and the UNDO button's edge (gap 1).

## Left out, and why

- **`app/toaster.tsx`:** not made. unicron's `Toaster` already does everything asked; a wrapper would be a look-alike.
- **`.dsa/baseline.json`:** unchanged, because no count moved.
- **Toast words** in other lanes ("Archived" does not name the thing; some end in a full stop): each lane's.
- **The Outbox, the failed-send banner, SIGN IN on the banner:** the mail lane's. The strip opens Scheduled meanwhile.
- **`LoadState` and `useCopy` have no user yet.** The lanes adopt them. `davError` and the relay banner are theirs too.
- **⌘K → "Missed reminders":** a7's. `openMissed()` is ready.
- **Segmented progress on the import** (brief #29): not in this slice.

## Departures from the brief

- **Commit trailer** names Claude Fable 5.2, as the session's attribution rule says.
- **File names:** the model is `app/live-status.ts`, the hook is `app/section-banner.ts`, the component is `app/section-notice.tsx` (`SectionNotice`), and the window is `features/mail/sending.ts`. Lint allows a component file to export components only.
- **Files outside the owned list,** each a few lines:
  - `app/shell.tsx`, `app/phone-chrome.tsx`, `app/status-line.tsx`, `components/master-detail.tsx`, `components/editor-frame.tsx`: the mounts.
  - `features/mail/index.tsx`: `checkMail`, and Mail's sync banner. `features/mail/mail-nav.tsx`: `checkMail`.
  - `features/mail/composer.tsx`: the sending toast removed, beyond the import.
  - `features/gateway-updates.tsx`: says when it waits for the server.
  - `features/calendar/reminder-watcher.tsx`: fills the store; one toast for several.
  - `features/notes/note-detail.tsx`: its copy uses `lib/copy.ts`.
  - `tools/screenshots/shots.mjs`: see next line.
- **The harness's `settle` counts only loading that is on screen,** and names what was loading when it fails. `search-all` failed two runs in three at f4's commit: a skeleton in the Notes view hidden behind Search. It cannot be in a picture. On-screen loading still fails.
- **Mail's refresh calls `checkMail()` on every core,** the demo too (its check answers at once). "Check again" on the line shows on every core; the page head's button stays native-only.
- **The `missed` scenario** uses the two events nearest to now, since the demo has none in the past day.

## Unicron gaps

1. **`Accessory` with `progress`:** the bar sits on the title's descenders and the action's bottom edge. Screen: the sending strip.
2. **`TooltipTrigger render={<StatusItem />}` replaces the item's `data-slot`.** A plain span is the trigger instead. Ask: a `tooltip` prop on `StatusItem`. Screen: Mail's "Check again".
3. **The tooltip popup has no `role="tooltip"`** that Playwright's role query finds. Scenes look for `[data-slot="tooltip-content"]`.
4. **`AppFrame` has no slot for a strip inside a full-screen sheet.** `FormStrip` draws a bare `Accessory` at the form's foot.
5. **`PageHeadSwitcher` cannot be opened from outside.** The strip presses the page head's element to open Folders.
6. **A toast held back by a strip waits unseen** with no cue. Fine for 10 s; noted.

## Questions for Sean

1. **DC6.** The undo window is live status now, not a toast. Right?
2. The line shows the critical item in every section, and in Mail it replaces the sync time. Right?
3. The strip opens Scheduled while sending. Keep that until the Outbox exists?
4. Order when two things are live: sending, server update, offline, stopped account, first sync, checking. Right?
5. A blocked copy of a whole note puts the note's text in a toast. Fine, or cap it?
6. "Offline" shows on a phone as a strip that gives way to toasts. Should it stay put?

## Not verified

- **`pnpm ds:ratchet` itself;** counted by reading, look-alikes by the estimator.
- **Updating the server:** no demo path. Read and type-checked only.
- **A real core's outbox:** `scheduled` and the `sending` state come from the demo's shape. Not run on Tauri or a gateway.
- **The countdown in real time.** The harness's clock is fixed; it was stepped once (10 S to 08 S). The "Sent {subject}" toast was not driven.
- **`send-fails`, `slow`, `dav-error`, `relay-error`, `empty-inbox`, `no-account`:** type-checked; no scene uses them yet.
- **`LoadState`, `useCopy`:** type-checked only.
- **The swipe up on the strip,** pull to refresh by touch, screen readers.
- **Tauri, WebKit, a real phone.** Chromium on demo data only.
- **Of 430 pictures** I looked at about 20; the rest passed their scenes unseen.
- **CI, Rust:** nothing pushed; no Rust file changed.
- **The workspace baton** is not updated; the orchestrator owns it.

## For the lanes

- A banner: `useSectionBanner("calendar", banner)` with a memoized object. A view with its own columns places `<SectionNotice in="column" />` under its head.
- A list that can fail: wrap it in `LoadState`.
- A copy: `useCopy` on a COPY control, `copyText` from a menu or a key.
- A check for mail: `checkMail()` from `app/live-status`.
- A full-screen form of your own: keep `<FormStrip />` at its foot.
- Scenes: `send(app, subject)` from `mail.mjs`. A tooltip is `[data-slot="tooltip-content"]`.
- No server of mine is left running.
