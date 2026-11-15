# Vale b1-calendar-views: Upcoming, the Day's week strip, the card Week, the Month, and Hours

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice b1 of the calendar-contacts lane. It builds brief C1._

## Summary

- **Commit:** `ae75dd7` "Calendar views: Upcoming, the Day's week strip, the card Week, the Month, and Hours on the time grid (ADR-0098)". Branch `wt/vale-calendar-contacts`, worktree `/home/user/wt/vale-calendar-contacts`, on top of `cf54a80` (f8). **Not pushed.**
- **Checks:** `check-calendar-contacts.sh` exit 0: typecheck, lint (no warnings), build:demo, build, notes-relay, ratchet, lockfile. Log: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/logs/calendar-contacts/check.txt`.
- **Ratchet, read from the source:** className **117 → 114**, plain buttons **14 → 9**, style 1, spread 0. `.dsa/baseline.json` lowered. Look-alikes by `lookalikes.cjs`: **0**.
- **Pictures:** `pnpm shots -g calendar` 94 of 94, at `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-calendar-contacts/`. A full run (`…/shots/after/vale-calendar-contacts-all/`) took 520 of 524. The 4 it did not take are `settings-second-zone`, which needs a two-line change in a file this lane does not own (see "Asks").
- **For Sean:** 30 new pictures, plus `calendar--calendars-sheet` retaken, in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/` (list below).
- **ADR:** 0098, with its row in `docs/architecture.md`.

## Built, screen by screen

| Screen | What it is | Scene |
|---|---|---|
| **Day, phone** (drawn, Mobile / 08) | Head `CALENDAR // NOVEMBER 2026`, "Thursday" with `11.12`. Chips DAY · WEEK · MONTH with TODAY, previous, next at their right. The week strip. `TODAY // THURSDAY 03` with cards. The next event is the primary card with `Next // in 14 min`. Then COMING UP: 30 days with dates, and MORE | `calendar-day` |
| **Day, desktop** | The same in the 432 list column, with the chips row and the paging row (TODAY, previous, next, Go to date, Hours) under the head. "Nothing open." in the detail column. It selects, so the next event is neutral with its NEXT line | `calendar-day` |
| **Week, desktop** (drawn, Desktop / 06) | Chips at the right of the head, UPCOMING first. Seven day columns: mono weekday over the date in the index role. Today's head is the primary block. Cards are all-day first. "Nothing planned" under a free day | `calendar-week` |
| **Week, phone and narrow medium** | The seven days as sections: `THU 12 // TODAY 03`, then cards. Under 720 px of content, measured | `calendar-week`, `calendar-week-phone`, `--size medium` |
| **Upcoming** (desktop, medium) | `UPCOMING // 30 DAYS`, "Coming up". Grouped by day under section headers, the date in each card's mono line. No paging; MORE adds 30 days | `calendar-agenda` |
| **Month, desktop** | Six weeks of cells: the date in mono at the top left (today's block), up to three compact events, "+2 more" opening that day. Outside days are faint. A grid named "November 2026" | `calendar-month` |
| **Month, phone** | f7's grid with swatch squares; the picked day's cards under it | `calendar-month` |
| **Week, Hours on** (desktop) | The time grid restyled: day heads, ALL DAY row, gutter `09:00`, hairline an hour, 48 px an hour. Compact events stretched (24 px least), title then start. Overlaps side by side. Now rule with a square. Dashed travel box, "30 min travel". Pressing an empty hour opens New event on that hour | `calendar-week-hours` |
| **Day, Hours on** | Desktop: one column across the width; today's head keeps a week column's size. Phone: the grid under the week strip, no day header, ten hours in its own scroller | `calendar-day-hours` |
| **Go to date** | The month grid in a popover, a square on days with events, the day in view picked | `calendar-go-to-date` |
| **Every calendar hidden** | `CALENDAR`, "Every calendar is hidden.", SHOW CALENDARS. It opens the sheet or popover; on a desktop it focuses the first calendar in the sidebar | `calendar-all-hidden` (scenario `all-hidden`) |
| **A calendar did not sync** | f5's banner "Work calendars didn't sync", the server's words, OPEN ACCOUNTS. The account's calendar rows go critical ("didn't sync") | `calendar-dav-error` (scenario `dav-error`) |
| **Loading** | Three skeleton cards under the day's header; strip and head stand | `calendar-loading` (scenario `calendar-loading`) |
| **An event open** | Upcoming: the detail column, the card selected. Week, Month, Day hours: `AppFramePeek` over the right. Medium and phone: pushed | `calendar-event` |

Also:
- **Calendars list** (`calendar-nav.tsx`): a phone's sheet ends with MORE: the Hours `ToggleRow` and Quick add. The sidebar and the medium popover end with Quick add.
- **Quick add** is unicron's `TextField` (`quick-add-field.tsx`). The helper line says what it read. The menu-bar window uses the same field.
- **Keys:** the person's keys for today, the four ranges, previous and next. The window handler now skips a key the views already used, so the arrows in the week strip and the grids don't also page the calendar. In the Week, the Month and the time grid, the arrows move between events.

**Asserted** (all pass):
- TODAY hides while today shows. Previous and next step a day, a week, a month (Day, Week, Month).
- Hours survives a reload.
- The selected and the next event never look alike (Upcoming with an event open, Day, Week, Month, both hours views).
- Pressing an empty hour opens New event at 15:00 on the Monday pressed.
- ArrowRight goes from Tuesday to Thursday's nearest event, and ArrowDown goes within a day.
- The phone's Week keeps its sections with Hours on.
- SHOW CALENDARS reaches the list.
- The event is named "Ferry to the cabin, 08:15 to 09:00, 30 min travel before".
- The Month's cells are named with their count.

## Pictures for Sean

All in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/`, graphite and stone. I looked at each.

- `drawn/calendar--day__{phone,desktop}__…`, `drawn/calendar--week__{desktop,phone}__…`
- `undrawn/calendar--upcoming__desktop__…`, `calendar--month__{phone,desktop}__…`, `calendar--week-hours__desktop__…`, `calendar--day-hours__{phone,desktop}__…`, `calendar--go-to-date__desktop__…`, `calendar--all-hidden__{phone,desktop}__…`, `calendar--sync-error__{phone,desktop}__…`
- Retaken: `undrawn/calendar--calendars-sheet__…` (MORE, Hours and Quick add are new in it).

**Against the frames:**
- **Mobile / 08:** strip, picked block, TODAY section, the next event's primary card and COMING UP all match. Differences:
  - The chips row under the title is the brief's addition.
  - The week starts on Sunday: the locale's first day; there is no week-start setting (W4).
  - Mono lines read `Sat 11.14`, not `WED 11.18`. Only the overline role sets capitals (gap 2).
- **Desktop / 06:** seven columns, today's block, chips at the right of the head. Differences:
  - UPCOMING is the first chip.
  - A paging row stands under the head.
  - Calendars are one group per account (f3's choice).
  - Sunday comes first (locale).

## Self-check, rules.md §12 (Day and Week, both grounds; by eye, the density meter was not run)

- **Density:** no hot spot. The one heavy block is today's (a week column's size, 148 × 68). The create button is the one primary on a phone; on a desktop the sidebar's NEW EVENT is the one primary. Grouping is 8 between cards, 16 header to cards, 24 between sections (1:3).
- **Structure:** heights come from unicron's parts and token knobs: strip 56, cards 80/56, header 16, hour 48. Reading text is on the 4 px grid.
- **Fidelity:** no glass, shadow or gradient. The travel box is dashed rule, not a hatch.
- **Signal:** primary only on the picked day or today's block, the next or selected card, the now rule and NEW EVENT. No live color. No yellow. A swatch is only a 2 px bar or an 8 px square.
- **Flaw, not mine to fix:** the Hours toggle's pressed look is a solid ink block (unicron's `Toggle`). It is heavy beside the other icon buttons.

## Inventory (brief 2.3, Calendar), kept row by row

| Row | Kept as |
|---|---|
| Time grid, month, paging, Today, second time zone, travel bands, press to create | Built here (C1) |
| Event details | Unchanged (C2, b2). Reachable from every view: detail column, peek or pushed |
| The full event form and find a time | Unchanged (C3). Press to create opens it on the hour |
| Quick add | Kept. Moved from the top of the calendar to the end of the calendars list; same parser, Enter adds |
| Calendars shown and hidden, sets, holidays, moon phases, sync errors | Kept (f3's list). Sync errors are now the banner and critical rows |
| Tasks | Kept as a place: list column with detail beside it, or a pushed screen |
| Booking links | Kept as a place |
| Menu-bar mini calendar | Kept; only its Quick add field changed look |

## Left out, and why

- **The review dialog for an event opened from Week or Month** (C2, Q2) is b2's. `AppFramePeek` stands in for it.
- **Upcoming on a phone:** none, as the brief says. A saved Upcoming opens the Day there.
- **Go to date on a phone:** none, as the brief says; the Month does that job.
- **The account's overline in critical text:** `NavSection` has no tone (gap 1). Its calendar rows carry `tone="critical"` instead.
- **Quick add's move into the event form** (C4, Q5) is b2's or b3's. Until then it stays in the list.
- **Swipe on the week strip:** not in the brief. Previous and next do it.

## Unicron gaps

1. **`NavSection` has no `tone`.** Screen: Calendar's calendars list, when an account's calendars did not sync (brief C5 asks for its overline in `critical-text`).
2. **The meta role does not set capitals.** `CalendarEvent`'s time line reads `Sat 11.14 // 16:30`. Figma draws `WED 11.18 // 16:30`, and rules.md 1.4 says meta is mono caps, but contract §2 gives only the overline a case. Screen: Upcoming and COMING UP.
3. **The compact `CalendarEvent` keeps its time `shrink-0`.** In a narrow column the title gives way first; with overlaps it can drop to one letter. I pass the start time alone so the title keeps room. Ask: let the time give way, or a `time` slot that hides under a width. Screen: the time grid, the Month.
4. **`Toggle` pressed is a solid ink block.** It is heavy for an icon toggle in a paging row. Screen: Hours.
5. **`Skeleton` has no size props.** I size it with a plain grid box. Screen: loading cards.
6. **`type-overline` and `type-meta` set their own color as utilities.** An app part on a filled block must override them outside a layer. Screen: the week strip's picked day, today's head.

## Asks for other lanes' files

1. **`tools/screenshots/scenes/settings.mjs`** (notes-settings). Its scene `settings-second-zone` presses the old `group "View"` button "Day" and expects hours. With cards the default it fails. The patch is `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/handoff/apps/vale-b1-settings-second-zone.patch`. It imports `calendarView` and `calendarHours` from `calendar.mjs`, uses them, and drops the unused `area` import. I applied it in this worktree and ran the scene (4 of 4 pass) and lint, then reverted it. Please apply it at the merge.
2. **`lib/keys.ts`** (mail-search). `calendar.agenda` still says "Agenda" in the `?` list and the shortcuts editor; the chip says "Upcoming". Please rename the words, and keep the id.
3. **`features/mail/invite-card.tsx`** (mail-search) still reads `--c-calendar-today-text`. I kept the knob.

## Questions for Sean

1. **Q1:** cards by default, with the Hours switch kept per device. Right?
2. **Q6:** a calendar's color as a 2 px bar and an 8 px square, never a fill. Right?
3. Upcoming groups by day **and** keeps the date in each card's line, as the brief says. Desktop / 07 draws the dates without group headers. Pick one?
4. The week starts on the locale's day (Sunday in en-US); the frames start on Monday. Should there be a week-start setting? It would need a stored preference (W4).
5. Quick add in the calendars list until the form reads a sentence (Q5): fine as the stopgap?
6. On the desktop, SHOW CALENDARS goes to the first calendar in the sidebar, where the list already shows. Fine, or should it show every calendar at once?

## Not verified

- **`pnpm ds:ratchet` itself:** counted by reading; look-alikes by the estimator.
- **Screen readers:** names and roles are asserted; nothing was heard. Untested on VoiceOver and TalkBack: radio-cell week strip, the div grid cells.
- **Touch:** a real finger on a phone's grid; compact events rely on unicron's `hit-area` for 44 px.
- **The second time zone in the restyled grid:** seen only through the patched `settings-second-zone` run, not pictured for Sean.
- **The now rule moving over time:** the harness clock is fixed.
- **WebKit, Tauri, a real phone:** Chromium on demo data only.
- **Medium beyond** Week, Upcoming, Go to date and the calendars list.
- **The full run:** of 524 pictures I looked at about 40 (every calendar one, at 1× or on sheets).
- **CI, Rust:** nothing pushed; no Rust file changed.
- **The workspace baton** is not updated; the orchestrator owns it.
- **No server of mine is left running:** the harness starts and stops its own on a free port.
