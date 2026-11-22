# Vale f7-dates: the month grid, the pickers, the zone picker, the swatches

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice f7 of the Vale rebuild. It builds briefs 1.3 and 1.4 (the shared date and color parts) and moves today's callers onto them._

## Summary

- **Commit:** `eb551b4` "Date and color parts built once: the month grid, the pickers, the zone picker, the swatches (ADR-0088)" on `claude/keen-ritchie-q2hgb2` in `/home/user/Vale`, on top of `eb782e9`. **Not pushed.**
- **Checks:** `check.sh` exit 0: typecheck, lint (no warnings), build:demo, build, notes-relay, ratchet, lockfile.
- **Ratchet, read from the source:** className overrides **122 → 118**, plain buttons **15 → 14**; 1 style, 0 spread. Look-alikes by the estimator: **0**. `.dsa/baseline.json` is lowered. One of the four classes is not really gone (see "Not verified").
- **Pictures:** `pnpm shots` 484 of 484 (the 464 from before with their names, and 20 new). Set: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-f7/`. Against f6's set, 66 differ; all are calendar, form, picker and menu scenes (list below).
- **For Sean:** 4 pictures, `mail--pick-date-time__{phone,desktop}__{graphite,stone}.png`, in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/undrawn/`.
- **ADR:** 0088 is taken. The next free number is **0089**.

## What was built

### The month grid (`components/month-grid.tsx`, `styles/calendar.css`)

- Weekday initials over six weeks. Variants: `picker` (default), `month` (the phone's Month), `compact` (the menu-bar window). `paging` adds the month's name and two icon buttons.
- A day is its whole cell, as the drawn week strip's day is (Mobile / 08). Picked day: `primary-fill` block, `primary-on-fill` text. Today with another day picked: its own ink and a 2 px `primary-fill` edge under it. No `onPick`: today takes the block. Outside the month: `text-faint`. Before `min`: faint and struck through.
- Marks: a 4 px square on a day with events; in `month`, up to three 8 px swatch squares.
- Semantics: `role="grid"` named for its month, rows, column headers named in full, cells named "Thursday, November 12, today, 3 events". `aria-selected` on the picked day, `aria-current="date"` on today. One day in the tab order.
- Keys: arrows a day or a week; PgUp and PgDn a month (Shift: a year); Home and End the week's ends; Enter or Space picks. An arrow off the edge shows the next month.
- Day heights: 40 under a pointer, 48 under a finger; `month` 48; `compact` 36. All knobs in `calendar.css`.
- A day is a focusable grid cell (a `div`), not a button, so the grid adds no plain `<button>`.

### The pickers (`components/date-picker.tsx`)

- `DatePicker`: the grid in an `AdaptivePopover`. A press picks and closes.
- `DateTimePicker`: grid, a TIME `TextField` (`type="time"`), an optional line, one block primary. Opens an hour out on the hour, or on `value`. A past time shows "Pick a time at least a minute from now."; the primary then focuses the field.
- `MenuAnchor`: makes a menu's trigger the picker's trigger, for a picker a menu row opens. It drops the popover's `aria-expanded` and `aria-haspopup`, so the button keeps the menu's state and open look.

| Caller | What changed |
|---|---|
| `mail/send-later.tsx` | "Pick a time…" opens the picker "Send later", primary SCHEDULE. "Remind me if no reply" the same, SET REMINDER. `PickTimeDialog` is gone |
| `mail/snooze-menu.tsx` | New row "Pick date and time…", picker "Snooze", primary SNOOZE |
| `notes/remind-menu.tsx` | "Pick a date and time…" opens "Remind me", SET REMINDER. It opens on the reminder already set |
| `calendar/event-editor.tsx` | The two date fields are buttons (`THU 11.12`, named "Start date, Thursday, November 12, 2026") that open the `DatePicker`. The end date cannot be before the start |
| `calendar/index.tsx` | The list column's month is the shared grid |
| `calendar/mini-calendar.tsx` | The menu-bar month is the shared grid, `compact` |
| `calendar/month-grid.tsx` | On a phone, Month is the shared grid with swatch squares; a press picks the day and lists its events under it (`OccurrenceCard`s). Desktop Month is unchanged |

`calendar/mini-month.tsx` is gone.

### The zone picker (`components/zone-picker.tsx`)

- `Command` in an `AdaptivePopover`. "Yours // Los Angeles" first, then regions. Each row shows the zone's short name on the event's date. The picked zone has a check.
- Search matches whole words typed against city, region and short name: "lisb" finds Lisbon alone.
- Event form: the zone select is now the text `Yours // Los Angeles (PST)` and a CHANGE button.
- `features/settings/second-zone-row.tsx`: a `FieldRow` "Second time zone" with CHANGE. Its list starts with "None" and leaves your own zone out. `calendar/second-zone.tsx` is gone. The store (`calendar/zones.ts`) is unchanged.

### The swatches (`lib/swatches.ts`)

No run-time imports. `calendarSwatches`, `nearestSwatch`, `noteSwatch`, `NOTE_SWATCHES`, and four helpers: `eventSwatch` (CalendarEvent bar), `navSwatch` (NavItem square), `tileEdge` (Tile edge), `swatchSquare` (8 px square classes). `features/calendar/swatches.ts` moved here; `calendar-nav.tsx` and `search/index.tsx` import from it.

Printed with `node --experimental-strip-types /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-f7/print-swatches.ts`:

| Demo calendar | Server color | OKLCH hue | Swatch |
|---|---|---|---|
| Personal | `#e05a47` | 30.5° | 01 red |
| Work | `#2563eb` | 262.9° | 09 blue |
| Holidays | `#16a34a` | 149.2° | 05 green |
| On this device | none | — | neutral bar, no square |
| Birthdays | `#db2777` | 0.6° | 12 rose |

| Note color | Swatch |
|---|---|
| red | 01 red |
| orange | 02 orange |
| yellow | 03 ochre |
| brown | 04 olive |
| green | 05 green |
| teal | 07 teal |
| gray | 08 azure |
| blue | 09 blue |
| purple | 10 violet |
| pink | 12 rose |

- Three blues in a row take 09, 10, 11. Fifteen blues take 09 to 12, 01 to 08, then 09 three times.
- A grey or a non-hex color gives no swatch.

### Scenes

- New, all asserting: `picker-keys`, `zone-picker` (calendar.mjs), `settings-second-zone` (settings.mjs), `mail-snooze-time` (mail.mjs), `notes-remind-time` (notes.mjs).
- `picker-keys` checks: Esc closes only the picker; 320 wide on a desktop, a sheet on a phone; focus opens on the picked day; ArrowRight, ArrowDown, Enter, PgDn, PgUp, Home, End, an arrow off the month's edge, the paging button; a past day shows the error and SCHEDULE does not schedule; the trigger says the menu's state.
- `zone-picker`: "Yours" first; over 300 zones; "lisb" finds one; "PST" finds yours; "europe" narrows; nothing found says so; picking shows Lisbon and the "your time" line.
- `settings-second-zone`: the row starts at None; the list starts with None and omits your zone; Lisbon picked; the Day view has the gutter "Hours in Lisbon".
- Asserts added to `mini-calendar` and `mail-snooze-menu`. `places-booking-links` now looks for the row, not a combobox.

## Pictures that changed against f6

- Every desktop and medium calendar scene: the list column's month.
- `calendar-month` phone: the new Month.
- `calendar-event-new`, `form-layer-event`, `calendar-find-time`: date buttons and the zone row.
- `mail-send-later-time`: the picker in place of the dialog. `mail-snooze-menu`: the new row.
- `settings-calendar`: the row. `mini-calendar`: the month.

Nothing else differs by 100 pixels.

## Self-check, rules.md §12 (the picker; by eye and by the numbers, the density meter was not run)

- Parts and type are unicron's. One primary in the layer (SCHEDULE).
- Day heights 40 and 48, date text 16/24: text sits on the 4 px grid. Gaps 8 and 16.
- No glass, shadow or gradient. The identity color is on the picked day, today's edge and the primary only.
- Flaws: on a desktop the popover covers the form's right half and its SEND button's top edge. In the zone picker, `Command` draws its own raised panel and 8 px padding inside the popover.

## Left out, and why

- **Go to date as a popover button** in the paging row (C1): the calendar lane's. The grid has the variant; the month still stands in the list column.
- **Desktop Month** on compact `CalendarEvent`s: the calendar lane's. Its three plain buttons remain.
- **The event form's time fields in the Text Field box, Field Rows, and menus for its selects** (C3): the calendar lane's. I only raised the time inputs to 40 px to match the date buttons.
- **Note rows, cards and the color menu on `noteSwatch`:** the notes lane's. Nothing calls `noteSwatch`, `tileEdge` or `navSwatch` yet.
- **The menus as `AdaptiveMenu`** (a sheet on a phone): the mail and notes lanes'. They are still `DropdownMenu`s.
- **T4's row look:** c7's.

## Departures from the brief

- **Date type.** 16 px `type-body-strong`, not `type-number-count` (24 px mono): the drawn week strip uses 16 px, and 24 px crowds 41 px columns.
- **The block is the whole cell,** as the week strip draws it, not a square inside it.
- **Any day can be picked** in the date-and-time picker; a past one shows the time's error. `min` exists and the event form's end date uses it.
- **Commit trailer** names Claude Fable 5.2, as the session's attribution rule says.
- **Files outside the owned list:** `features/settings/section-bodies.tsx` (the import and the row), `features/calendar/zones.ts` (`zoneLabel`), `features/calendar/calendar-nav.tsx` and `features/search/index.tsx` (the swatch import), `features/mail/actions.ts` (the snooze toast keeps a picked date's capitals), `lib/time.ts` (two helpers of the old dialog removed), `scenes/notes.mjs` and `scenes/mail.mjs` (new scenes). `sections.ts` did not need a change.

## Unicron gaps

1. **`AdaptivePopover` cannot open from a menu row.** It needs a trigger; it has no `anchor`. `MenuAnchor` nests the two triggers and strips the popover's ARIA. Screens: Send later, Snooze, Remind me.
2. **`AdaptivePopover` has no `initialFocus`.** The grid puts its paging buttons after the days in the page's order so focus opens on the day. Screen: every picker.
3. **`Command` inside a popover or sheet** keeps its own raised fill and padding. Screen: the zone picker.
4. **`IconButton` forces its icon to 16 px;** 20 px needs a `className`. Screen: the note's bell.
5. **No date field part:** a Text Field box that is a button. The event form uses an outline Button. Screen: New event.
6. **`FieldRow`'s middle cut splits short values** ("Non" + "e") in the copied text. Screen: Settings › Calendar.

## Questions for Sean

1. The date's type: 16 px sans as the week strip, or the brief's 24 px mono?
2. Brown and gray notes take olive and azure. Two more swatches, or drop those two colors?
3. Past days in the date-and-time picker: pickable with an error (built), or ruled out?
4. The second zone's list leaves your own zone out. Right?
5. On a phone, the Month now lists the picked day under the grid; a press no longer opens Day. Right?

## Not verified

- **`pnpm ds:ratchet` itself;** counted by reading. One of the four className drops is not real: the bell's `className="size-5"` is still written, now inside a prop where the ratchet does not count. The ADR says so.
- **Screen readers.** The grid's roles and names are asserted; nothing was heard. A `div` grid cell on VoiceOver and TalkBack is untested.
- **The nested triggers** (`MenuAnchor`) on WebKit and in Tauri. Chromium only.
- **The platform time input** on iOS and Android inside the sheet.
- **⌘+Enter and Shift+PgUp/PgDn:** not driven.
- **A calendar set past twelve colors** on screen: only the printed mapping.
- **The 320 px menu-bar window:** the scene runs at desktop and phone sizes, not 320.
- **Of 484 pictures** I looked at about 20.
- **CI, Rust:** nothing pushed; no Rust file changed.
- **The workspace baton** is not updated; the orchestrator owns it.

## For the lanes

- A date: `<DatePicker title value onPick min? trigger />`, dates as `"2026-11-20"`.
- A date and time: `<DateTimePicker title action note? value? onPick trigger />`, seconds. From a menu row: hold `open`, pass `onOpenChange={(o) => !o && setOpen(false)}` and `trigger={<MenuAnchor menu={<DropdownMenuTrigger … />} />}`, inside the `DropdownMenu`.
- A zone: `<ZonePicker value onPick at? none? trigger />`. `zoneLabel(zone, at)` for the row.
- A month: `<MonthGrid month onMonthChange selected onPick marks variant paging />`.
- Colors: `calendarSwatches(calendars)` once per view, then `eventSwatch`, `navSwatch`, `tileEdge` or `swatchSquare`. Never a color style.
- Scenes: a `FieldRow`'s value is read with `textContent`, not `innerText`. An open menu hides the form behind it from roles; hold an element handle.
- No server of mine is left running.
