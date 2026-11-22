# Vale b3-calendar-extras: calendars and sets, reminders and Missed, Tasks, the menu-bar calendar

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice b3 of the calendar-contacts lane. It builds briefs C5, X5, C6 and C8._

## Summary

- **Commit:** `99a86f6` on `wt/vale-calendar-contacts` (worktree `/home/user/wt/vale-calendar-contacts`), on top of `0858470` (b2). **Not pushed.**
- **Checks:** `check-calendar-contacts.sh` exit 0: typecheck, lint (no warnings), build:demo, build, notes-relay, ratchet, lockfile. Log: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/logs/calendar-contacts/check.txt`.
- **Ratchet, read from the source:** className **105 → 98**. Style 1, spread 0 and plain buttons 9 did not change. `.dsa/baseline.json` is lowered. Look-alikes by `lookalikes.cjs`: **0**. It flagged `SaveSetDialog`, which I renamed to `SaveSetLayer`.
- **Pictures:** `-g calendar -g places -g mini -g status-missed -g form-layer -g picker-keys -g zone-picker` took 206 of 206. They are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-calendar-contacts/`. I re-ran `calendar-missed` and `status-missed` after the last change: 8 of 8.
- **For Sean:** 26 pictures at 2× in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/undrawn/`, graphite and stone:
  - `calendar--add-calendars`, `calendar--sets`, `calendar--reminder`, `calendar--missed`, `calendar--tasks` and `calendar--plan`, each for phone and desktop;
  - `calendar--menu-bar`, desktop only: the window at 320 × 760.
- **ADR:** `docs/decisions/0100-calendar-extras.md` and its row in `docs/architecture.md`. It cites DC7.

## Built, screen by screen

| Screen | What it is | Scene |
|---|---|---|
| **Calendars list** (C5) | Calendars hide and show as before. Picking a set toasts "Showing {set}". The ✕ on a set toasts "Deleted {set}" with UNDO, which saves the same set again (`use-sets.ts` `saveSetAgain`) and leaves what shows unchanged | `calendar-calendars` (kept), `calendar-set-delete-undo` (asserting) |
| **Save as set** | On the form layer: `NEW SET`, the name as typed, one line, SET NAME, then SAVE SET. The layer's Esc, "Discard changes?" and Ctrl+Enter all work. Toast "Saved {set}". The set then shows in SETS, picked | `calendar-set-save` (phone, desktop, medium; runs f6's `formLayer` checks) |
| **Add calendars** | On a desktop, a 640 dialog whose DONE stays pinned at the foot. On a phone, a full-height sheet. The caption "Worked out on this device. Nothing is fetched." HOLIDAYS: one `ToggleRow` per country, your own first ("Your country"). REGION shows as a Field Row with CHANGE, which opens a radio menu. A country renamed for its region keeps the country as its description. SKY: Moon phases. There is no primary. Each change saves silently; a failure shows a critical line under its row | `calendar-add-calendars` (asserting) |
| **Reminder toast** (X5) | The title, then "In 30 min · 09:30 · Studio, room 2", then OPEN. It stays 15 s. Time to leave: "Time to leave: {title}" / "Starts in …". A note's reminder: its title / "From your notes". One missed: "Missed: {title}" with OPEN, staying until closed. Two or more: one toast with SEE | `calendar-reminder-toast` (scenario `reminder-due`; asserts it is still up after 7 s) |
| **Missed** | Question-size dialog on a desktop, sheet on a phone. `REMINDERS // 02`. Each event is an `OccurrenceCard` with its swatch and "Started 12 min ago · 09:30", "Starts at 12:00" or "Starts in 14 min · 09:30". A note's reminder is a compact `ListRow`. It is kept for the session; `openMissed()` reopens it | `calendar-missed` (scenario `missed`); `status-missed` (shell) still passes |
| **Tasks** (C6) | Head `TASKS // 03`, "Tasks". Each row is a `ListRow` inline with a leading `Checkbox`, the words, a mono note title, then `// PLANNED THU 11.12 16:30` as a link, then PLAN or PLAN AGAIN. Checking a row gives "Done: {words}" with UNDO. SHOW ALL appears past 5 rows. States: empty `TASKS // 00`, loading, and a critical empty state. The empty detail column says "Plan a task to block time for it here." | `places-tasks` (kept; asserting check and undo, the overline, one current place, Back) |
| **Plan** | On a desktop it fills the detail column: `PLAN // CABIN PACKING LIST`, the words as title, one line, then DAY (b2's date field with f7's picker), STARTS, ENDS, FIND A FREE TIME chips (between 8 AM and 8 PM; when none: "Nothing free soon between 8 AM and 8 PM."), and CALENDAR as a Field Row with CHANGE. Buttons: PLAN (primary), OPEN NOTE, CANCEL. The row being planned is selected and says `aria-current`. On a phone and at medium width it opens on the form layer, with OPEN NOTE in the footer's start. Toast "Planned {words}" with SHOW. The leave guard asks before leaving it | `calendar-plan-task` (kept; phone, desktop, medium), `calendar-plan-form` (desktop; asserting chips, the ask from another row, PLAN, PLAN AGAIN, and that the planned link opens the event) |
| **Menu-bar window** (C8) | 320 wide on `surface-ground`, inside a hairline frame. The date in subtitle, then "Open Vale". NEXT UP: one card in the next look ("In 14 min"), with JOIN as the primary when there is a call. Then the compact month with busy squares, then the picked day as a section with count and compact cards, each with an outline JOIN. Quick add: "Add an event, like "lunch fri 1pm"". Enter adds the event and picks its day | `mini-calendar` (kept), `mini-calendar-window` (320 viewport), `mini-calendar-quick-add` (asserting) |

New demo scenarios, in `core/demo-scenarios/calendar.ts`: `reminder-due` and `reminder-leave`. Each wraps `on` and hands the watcher one reminder for the next event today that has a place.

## Self-check, rules.md §12

I checked Tasks, Plan and the menu-bar window by eye in both grounds. The density meter was not run.

- **Density:** no hot spots.
  - Tasks: 88 px rows, text actions on the right, and content reads first.
  - Plan: groups 24 to 32 apart and fields 16 apart, a ratio of 1:2.
  - Menu bar: sections 24 apart, cards 8 apart.
- **Structure:** heights come from unicron parts: ListRow 88, Text Field 48, Field Row 52, the compact card. Spacing is 4, 8, 16, 24 and 32.
- **Fidelity:** no glass, shadow or gradient. A swatch appears only as an 8 px square or a 2 px bar.
- **Signal:** one primary per layer:
  - Tasks on a desktop: the sidebar's NEW EVENT, plus PLAN in the pane, as 4.0 allows;
  - phone: the create button, then the layer's checkmark;
  - menu bar: JOIN on the next event only.
  - Selected rows use primary-soft with the edge. There is no live colour.
- **Flaws seen:**
  - The medium plan dialog opens with the DAY box focused, because the first tabbable is its calendar button.
  - Tasks' order comes from the core and differed between runs. That is not this slice's doing.

## Inventory (brief 2.3), kept row by row

| Row | Kept as |
|---|---|
| Calendars shown and hidden, sets, holidays, moon phases, sync errors | Built here. Sets gain undo and toasts. Holidays and regions are on the new layer. Sync errors stay as b1 made them (critical rows plus the banner) |
| Tasks from notes and planning one | Built here: check off with undo, plan with free times, the planned link, SHOW |
| Menu-bar mini calendar with its quick add | Built here. Same content and the same one-step quick add |
| Reminders (2.1, X5) | Event alerts, time to leave, note reminders and missed ones are all kept. The system notification is unchanged |
| Time grid, event, form, quick add, booking links | Unchanged from b1, b2 and b4 |

## Left out, and why

- **The account's overline in `critical-text`** when its calendars fail: `NavSection` has no tone (gap 1, as in b1). The rows carry it instead.
- **A close button on a reminder that stays:** unicron's toast has none. A missed toast closes through OPEN or SEE, or a swipe. See gap 2.
- **⌘K → "Missed reminders":** this is a7's. The function `openMissed()` is ready.
- **Plan's LENGTH select:** removed. STARTS and ENDS carry the length, as the event form does.

## Unicron gaps

1. **`NavSection` has no `tone`.** Screen: the calendars list when an account fails to sync (C5).
2. **The toast has no close control.** A toast with `duration: Infinity` (missed reminders) can't be closed by keyboard or mouse except through its action. On a phone, where one toast shows at a time, it blocks the queue until pressed. Ask: a close button for persistent toasts. Screen: missed reminders (X5).
3. **`AdaptiveDialog` has no sticky footer.** On a long list, DONE scrolls out of view on a desktop. Add calendars uses `Dialog` parts with `DialogFooter sticky` on a desktop and `AdaptiveDialog` on a phone. Screen: Add calendars.
4. **`ListRow` without a main control can't say it is selected.** `selected` paints the row, but `aria-current` sits only on the main control. Tasks rows have no main control (checkbox, link and PLAN are separate controls), so the app passes `aria-current` on the row root. Screen: Tasks with a plan open.
5. **`FieldRow`'s default middle cut splits a short name into two text nodes** ("Bavar|ia"), which breaks plain text matching. I used `FieldRowValue truncate="end"` for names. Screen: REGION.

## Asks for other lanes' files

1. **mail-search (a7), `features/command-palette.tsx`:** "Missed reminders" calls `openMissed()` from `features/calendar/missed-reminders.ts`. It does nothing when nothing was missed, so show the item only when `useMissedReminders.getState().items.length`.
2. The b1 asks still stand: `vale-b1-settings-second-zone.patch` and the "Agenda" wording in `lib/keys.ts`.

## Questions for Sean

1. **DC7 / Q13:** sets live in the calendars list, and Tasks and Booking links are places. Do you accept?
2. Should a missed reminder's toast stay until it is closed, as the brief says? On a phone, with one toast at a time, it holds the queue until it is pressed (gap 2).
3. Plan uses STARTS and ENDS instead of a length. Is that fine?
4. The menu-bar window shows NEXT UP's event in the day list too, as a compact card. Should it be left out of the list?

## Not verified

- `pnpm ds:ratchet` itself: I counted by reading, and look-alikes by the estimator.
- The 15 s duration is only partly checked: the scene shows the toast still up at 7 s, not that it leaves at 15 s.
- UNDO on a set against a real core: tried on the demo only.
- The desktop shell's system notification and the real menu-bar window in Tauri.
- Screen readers: names and roles are asserted, but nothing was listened to.
- WebKit and real phones: none.
- Pictures checked: about 25 of the 206, plus 6 of Sean's.
- I changed no Rust or core code and did not update the workspace baton. The harness starts and stops its own server, so none of mine is left running.
