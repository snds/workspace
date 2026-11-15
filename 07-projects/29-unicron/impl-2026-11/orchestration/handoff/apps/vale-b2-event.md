# Vale b2-event: the event, the event form, quick add in the title

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice b2 of the calendar-contacts lane. It builds briefs C2, C3 and C4._

## Summary

- **Commit:** `0858470` "The event and its form: Field Rows, a review dialog from the Week, a delete that asks, quick add in the title (ADR-0099)". Branch `wt/vale-calendar-contacts`, worktree `/home/user/wt/vale-calendar-contacts`, on top of `ae75dd7` (b1). **Not pushed.**
- **Checks:** `check-calendar-contacts.sh` exit 0: typecheck, lint (no warnings), build:demo, build, notes-relay, ratchet, lockfile. Log: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/logs/calendar-contacts/check.txt`.
- **Ratchet, read from the source:** className **114 → 105**; style 1, spread 0, plain buttons 9 (unchanged). `.dsa/baseline.json` lowered. Look-alikes by `lookalikes.cjs`: **0** (it flagged `EventDialog`; renamed `EventReview`).
- **Pictures:** `-g calendar-event -g calendar-find -g calendar-quick -g calendar-delete` plus form-layer-event, zone-picker, calendar-calendars: 52 of 52; `--size medium -g calendar-event` 10 of 10; a wider run (all `calendar*`, mail-invitation, contacts-person, picker-keys, places, quick-create, form-layer*) 190 of 190. Folder: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-calendar-contacts/`.
- **For Sean:** 22 pictures at 2× in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/`: drawn `calendar--event`, `calendar--new-event` (phone, desktop); undrawn `calendar--event-call` (phone, desktop), `calendar--event-dialog` (desktop), `calendar--delete-series` (phone, desktop), `calendar--quick-add` (phone, desktop); graphite and stone.
- **ADR:** `docs/decisions/0099-event.md` and its row in `docs/architecture.md`. Cites Q2, Q5, DC10.

## Built, screen by screen

| Screen | What it is | Scene |
|---|---|---|
| **Event, desktop** (Desktop / 07) | Detail column beside Upcoming: page head `EVENT // THU 11.12` + title; Field Rows WHEN, WHERE (MAP), CALENDAR (swatch square, account); linked notes; secondary EDIT, DELETE | `calendar-event` (asserting) |
| **Event, phone** (Mobile / 09) | Pushed: TopBar back · Edit · Delete (float buttons); stacked Field Rows; bottom row start = place button (map search), end = primary Join call when there is a call | `calendar-event` |
| **Event with a call** | JOIN ZOOM (primary) + OPEN IN BROWSER; VIDEO CALL, MEETING ID / PASSCODE with COPY ("Copied" 2 s, no toast), CALL IN with CALL; WHEN, WHERE, TRAVEL `20 min // leave by 11:40`, TIME ZONE `New York time: 15:00 – 16:00 EST`, ALERT, CALENDAR; GUESTS 03 (Initial Tile S, ORGANIZER badge, answer); NOTES; linked notes. Scenario `event-call` (demo's own update of Token audit review) | `calendar-event-call` (asserting every row) |
| **Review dialog** (Q2) | From Week, Month, Day-with-Hours on desktop: 560 dialog; footer EDIT, DELETE left, JOIN right. Replaces b1's peek | `calendar-event-dialog` (asserting) |
| **Read-only** | No EDIT/DELETE; lock caption "Holidays is read-only." | `calendar-event-readonly` (asserting) |
| **Edit one of a series** | EDIT menu (This event / This and following / All events; sheet on phone) → form with info Banner "Changes apply to this event only.", no REPEAT, CALENDAR, INVITE | `calendar-event-edit-series` (asserting) |
| **Delete a series** (DC10) | ConfirmDialog "Delete Standup?" with three RadioRows ("Only Thu 11.12." etc.), first picked, focus on Cancel; sheet on phone | `calendar-delete-series` (asserting) |
| **Delete one** | Asks without scopes; pane closes; toast "Deleted Lunch with Ana" | `calendar-delete-one` (asserting) |
| **New event form** (Desktop / 08, Mobile / 10) | Header `NEW EVENT // PERSONAL` + title as typed; TITLE, All day ToggleRow, STARTS / ENDS (date TextField with calendar button opening f7's DatePicker + time TextField; four on one line on desktop), FIND A TIME, LOCATION with ADD VIDEO CALL, INVITE with real helper, MORE: REPEAT, ALERT (chips + ADD), CALENDAR, TRAVEL, TIME ZONE (f7's ZonePicker) as Field Rows with menus, NOTES (4 lines); CANCEL / SAVE EVENT (phone: checkmark "Save event") | `calendar-event-new`, `form-layer-event` (asserting: Enter in TITLE does not save; empty title says "Give the event a title.") |
| **Find a time** | Single-choice FilterChipGroup "Free times" (`Thu 11.12 10:00`); picking sets both times; none / failure lines | `calendar-find-time` (asserting) |
| **Quick add** (C4, Q5) | TITLE helper "Lunch with Ana // Tomorrow 13:00 // Bricks Cafe" + USE THIS; fills day, times, place, trims title; stops once a time is changed by hand. Quick add field removed from the calendars list; menu-bar window keeps its own | `calendar-quick-add` (asserting) |

States: loading (title bar + three lines), gone ("That event is gone."), nothing open (frame's "Nothing open." / "Pick an event to see it here."), no writable calendar (compact critical Banner + OPEN ACCOUNTS), server refusal (form layer's banner). Toasts "Added {title}", "Updated {title}", "Deleted {title}". Medium: pushed, EDIT/DELETE inline, back in the status line.

## Self-check, rules.md §12 (event and form, both grounds; by eye, density meter not run)

- **Density:** no hot spot; content (rows) reads first. One primary per layer: JOIN (pane/dialog; sidebar NEW EVENT shares the screen as 4.0 allows), SAVE EVENT in the form, DELETE in the question, Join call / create on phone. Groups 32 apart, rows within.
- **Structure:** heights from unicron parts (Field Row 52/64, Text Field 48, compact ListRow 56); reading text on the 4 px grid; spacing 8/16/32.
- **Fidelity:** no glass, shadow, gradient; square corners; swatch only as an 8 px square.
- **Signal:** primary only on JOIN / SAVE EVENT / the selected card; critical only on DELETE in the question; no live color, no yellow.
- **Flaws seen:** an event whose location is only its call link shows WHERE "Google Meet" under VIDEO CALL "Google Meet" (redundant; next slice can hide WHERE then). The header and the TITLE field show the title twice (as drawn). Call-in rows with a place line are taller than the others.

## Inventory (brief 2.3), kept row by row

| Row | Kept as |
|---|---|
| Time grid, month, paging, Today, second zone, travel bands, press to create | Unchanged from b1; press to create opens the new form at the hour (asserted by `calendar-week-hours`) |
| Event details: repeats, guests, call panel, travel, time zone, read-only, birthdays, link, linked notes, series edit and delete | All built here (C2). Birthday still opens the person |
| Full event form and find a time | Built here (C3); every field kept |
| Quick add | Moved into the new event's TITLE (C4); menu-bar window keeps its field |
| Calendars, sets, holidays, moon phases, sync errors | Unchanged (b3); only Quick add left the list |
| Tasks | Unchanged; planned link still opens the event |
| Booking links | Unchanged; booking-tool events show BOOKING with RESCHEDULE / CANCEL BOOKING |
| Menu-bar mini calendar | Unchanged |

## Left out, and why

- **An "Organizer" event where you are a guest that also repeats** shows both notices joined in one banner (brief says one banner; both facts kept).
- **INVITE helper is a caption under the field, not tied by `aria-describedby`:** `RecipientField` has no helper prop (mail-search owns it; see asks).
- **MAP provider:** OpenStreetMap search (no account, any device). Brief says "a map search"; see questions.
- **Week-start, default alert:** no stored prefs (W4).

## Unicron gaps

1. **No date field part** (a Text Field box that is a button). The date field is a read-only `TextField` (tabIndex -1) whose trailing `IconButton` is the picker trigger. Screen: the event form.
2. **`FieldRow` has no `data-*` passthrough to its value/description**; app wraps them in spans for scenes. Screen: TIME ZONE in the form.
3. **`ListRow` compact puts the status before the Badge** (`GOING  ORGANIZER`); brief reads name, badge, then answer. Screen: GUESTS.
4. **`FloatButton` has no `href`/render,** so the phone's place and Join float buttons open links with `window.open` instead of being links. Screen: event on a phone.
5. f6's gaps still apply: the full-height sheet's grabber shows on the phone form.

## Asks for other lanes' files

1. **mail-search, `components/recipient-field.tsx`:** an optional `helper` prop (described by the input), for INVITE's helper.
2. **mail-search, `features/mail/invite-card.tsx`:** `MeetingPanel` now draws the call as Field Rows (props unchanged; optional `join` added). Check it in M5.
3. **b1's ask still open:** apply `vale-b1-settings-second-zone.patch` at the merge.

## Questions for Sean

1. **Q2:** an event from the Week or the Month opens a 560 dialog (built). Right?
2. **Q5:** quick add lives in the new event's title with USE THIS; the separate field is gone from the calendar (menu bar keeps it). Right?
3. **DC10:** deleting an event now asks, with scopes for a series. Right?
4. MAP opens OpenStreetMap's search. Or Apple / Google Maps?
5. On a phone, Edit and Delete are icon float buttons in the top bar, as Mobile / 09 draws. Fine, given decisions §10 asks words only for approve/allow/spend?

## Not verified

- `pnpm ds:ratchet` itself (counted by reading; look-alikes by estimator).
- Real clipboard (the scene stubs `navigator.clipboard`; the blocked-clipboard toast path is f5's, not re-run here).
- Joining in the native app (`core.openMeeting`), app links (`zoommtg:`) from the phone float button.
- Screen readers: names and roles asserted only.
- ⌘+Enter (only Ctrl+Enter driven); the platform time input on iOS / Android.
- WebKit, Tauri, a real phone. Landscape not pictured.
- Of the ~250 pictures I looked at about 20 (every Sean one at 1× in after/, two stone at 2×).
- No Rust or core change. Workspace baton not updated (orchestrator's). No server of mine left running (the harness starts and stops its own).
