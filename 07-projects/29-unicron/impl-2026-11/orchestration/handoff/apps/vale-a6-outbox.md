# Vale a6-outbox: send later, the Outbox, failed sends, snooze and reminders

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Slice a6 of the mail-search lane (briefs M7, M8; nothing drawn)._

$SP = `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad`.

## Summary

- **Commit:** `b9bd49b` on `wt/vale-mail-search` (`/home/user/wt/vale-mail-search`), on top of `d9d6304` (a5). **Not pushed.**
- **Checks:** `$SP/vale-gw2/bin/check-mail-search.sh` exit 0. It ran typecheck, lint (no warnings), build:demo, build, relay-test, the ratchet and the lockfile check. The log is `$SP/vale-gw2/logs/mail-search/check.txt`.
- **Ratchet (counted by reading the code):** className went from **88 to 82**. I lowered the baseline and kept dsaVersion. style is 1, spread 0 and raw buttons 14, all unchanged. The look-alike estimator finds **0**.
- **ADR:** `docs/decisions/0095-outbox.md` and its row in `docs/architecture.md`. It records **DC9 as Proposed** and cites Q3, W9, DC4 and DC10.
- **Screenshots:**
  - The full lane run (`-g mail -g search -g shell -g status -g toast -g discard -g form-layer -g command -g picker-keys`) took 498 pictures. The six phone Outbox pictures failed in that run; I fixed them and they passed on a rerun. `picker-keys` (calendar lane) also failed; see below.
  - After the last change, my scenes plus the neighbouring ones took 96 of 96. `--size medium -g mail-outbox` took 4 of 4.
  - The set is in `$SP/shots/after/vale-mail-search/`.
  - `--sean` took 24 of 24, in `$SP/shots/built/vale/undrawn/`:
    - `mail--send-later`
    - `mail--outbox`
    - `mail--not-sent`
    - `mail--snooze`
    - `mail--remind`
    - (`mail--lane-snoozed` was taken again too)
  - I looked at the Outbox (phone, desktop, medium and the opened row), not-sent, send-later, remind and snooze.

## Built, screen by screen

- **Send later** (`send-later.tsx`):
  - In the split button: `SendLaterItems`.
  - On a phone and for Change time: `SendLaterMenu`, an AdaptiveMenu.
  - The menu reads, in order: the label SEND LATER; the presets, each with its time in mono, written the way rows write times (`Fri 08:00`); THEIR TIME (shown when a recipient lives in another time zone); and "Pick date and time…". That last one opens the shared picker titled "Send later", with the line from the brief and the button SCHEDULE.
  - The toast after scheduling: "Scheduled {subject} for {time}" with UNDO.
  - I removed the dead `FollowUpAfterMenu` and `FollowUpAtMenu`.
- **Outbox** (`scheduled-list.tsx`, `outbox.ts`, `lanes.ts`, `mail-nav.tsx`, `index.tsx`):
  - The lane's label is now "Outbox". Its internal id stays `scheduled`.
  - Overline `OUTBOX // 03`. The empty state follows section 5.2 of the brief.
  - Three sections. Each shows only when it has rows:
    - **SENDING:** the seconds left as `08 S`, and UNDO.
    - **NOT SENT:** a critical badge and the error. EDIT is in the row's menu. No swipe.
    - **SCHEDULED:** the send--alt icon and the send time. The menu has Send now and Change time…. The swipe has EDIT (inner) and DELETE (outer; a full swipe runs it).
  - Opening a row shows the message read-only: MetaList (TO, FROM, SENDS or FAILED), the subject, the body, and secondary buttons.
  - **EDIT on a scheduled message** takes it out of the Outbox and reopens it with its time (`ComposerDraft.outbox`).
    - Closed unchanged: no question; it goes back, with the toast "Back in Outbox for {time}".
    - Closed with changes: it asks "Discard changes?". DISCARD also puts it back.
  - **Delete** shows "Deleted {subject}" with UNDO, which queues it again at its old time.
  - **Change time** shows "Moved {subject} to {time}".
  - **Send now** sends; the toast is "Sent {subject}".
  - The phone strip's open label now says "Open Outbox".
- **A failed send** (`outbox.ts`, `outbox-watcher.tsx`, `index.tsx`):
  - It shows four things, once each: the toast with EDIT, which stays until closed; the Mail banner (one message, or "{NN} messages not sent" with OPEN OUTBOX); the row; and the Outbox nav item in the critical tone.
  - The device stores which ids it has shown (`localStorage vale.outbox.shown`, read and written in try/catch).
  - Opening the Outbox or pressing EDIT counts as shown. The toast is now driven by the outbox list, so a send that failed while the app was closed is announced too.
- **Snooze and remind** (`snooze-menu.tsx` `LaterMenu`, used by `conversation-view.tsx`):
  - The label is SNOOZE UNTIL or REMIND ME IF NO REPLY. Desktop shows it as the menu's first line; a phone shows it as the sheet title.
  - Times are in mono, then "Pick date and time…".
  - The reminder toast now reads "Comes back {when} if nobody replies". This also applies to the row's "Remind me in 3 days" (`vocabulary.ts`).
- **Scenario** `outbox` in `core/demo-scenarios/mail.ts`.
- **Scenes:**
  - Kept: `mail-send-later`, `mail-send-later-time`, `mail-snooze-menu`, `mail-scheduled` (the empty Outbox).
  - New: `mail-outbox`, `mail-outbox-row`, `mail-scheduled-actions`, `mail-send-undo`, `mail-send-fails`, `mail-send-fails-seen` (includes a reload), `mail-send-fails-edit`, `mail-remind-no-reply`.
  - All of these assert.
  - I also updated words in `shell.mjs` and `mail.mjs`.

## Brief section 2.2 rows, kept
- **"Send later, the Scheduled lane, undo send, failed sends":** all kept. Every action on a scheduled message is still there; they moved to the row menu, the swipe and the opened message.
- **"Snooze and remind me if no reply (two lists)":** kept. The composer still offers delays, and the conversation offers times.

## Self-check (rules.md section 12) on the Outbox, phone and desktop, both themes
- **One primary per screen:** only Compose, or the phone's create button. Every Outbox action is secondary or ghost.
- **Colour:** critical appears only on the NOT SENT badge, the banner and the nav tone. Live colour appears only on the sending strip.
- **Spacing and type:** spacing is on the scale; section headers are inset on a phone (AppFrameInset). Times are mono and counts have two digits.
- No glass, no gradient, no hot spots.

## Left out, and why
- **Clearing a failed send:** not possible (W9). Q3 asks for a core call that would allow it.
- **The brief's unit test with a client stub:** done as asserting scenes instead, since the repo has no web unit tests.

## Unicron gaps
1. **A Toaster toast that "stays until closed" covers the page head on a phone.** When the strip holds UNDO, toasts move under the top row. Neither the Toaster nor the toast has a close control on touch beyond swiping. The scene reaches the Outbox through the strip instead. Screen: mail--not-sent together with a send in its undo window, on a phone.
2. **`AdaptiveMenuItem` and `DropdownMenuItem` have no trailing detail slot.** The mono time is a plain span inside the item.
3. **`SplitButton`'s menu takes only `DropdownMenu` items, not AdaptiveMenu ones.** So send later has to be written twice.

## Questions for Sean
- **Q3 / DC9:** should "Scheduled" become "Outbox" with these three sections? And may the core gain one call to clear a failed send (W9)?
- **The failed-send toast and the banner say the same words.** On a phone both show at once. Should the banner alone be enough?
- **Times are written the way rows write them** ("Fri 08:00") in menus and toasts, rather than the device's long format. Is that right?

## For other lanes and the integrator
- **calendar-contacts: `scenes/calendar.mjs` `picker-keys` fails at the merge.**
  - Desktop: it presses "Pick a time…", which brief M7 now names "Pick date and time…".
  - Phone: it presses a "Send later" button that the phone composer no longer has. a5 already reported this.
- **New optional field:** `ComposerDraft.outbox` in `app/ui-store.ts` (this lane owns that file).
- **New file:** `features/mail/outbox.ts`.

## Not verified
- `pnpm ds:ratchet` itself (the counts are by reading the code).
- A real core's failed sends and send-now timing; only the demo was used.
- Screen readers. WebKit/Tauri.
- Real touch swipes; the swipes were synthetic CDP touch events.
- Medium width was checked only for the Outbox.
- No server is left running (`pnpm shots` stops its own).
