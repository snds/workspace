# Vale f3-places: places, and the second level of each section

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice f3 of the Vale rebuild._

## Summary

- **Commit:** `173808f` "Places: each section's second level in the sidebar and behind the page head (ADR-0084)" on `claude/keen-ritchie-q2hgb2` in `/home/user/Vale`, on top of `dcb8341`. **Not pushed.**
- **Checks:** `check.sh` exit 0: typecheck, lint (no warnings), build:demo, build, notes-relay 18 of 18, ratchet, lockfile.
- **Ratchet, read from the source:** className overrides **131 → 130**; style 1, spread 0, plain buttons 15. `.dsa/baseline.json` is lowered. Look-alikes by both estimators: **0**.
- **Pictures:** `pnpm shots` 376 of 376 (the 328 from before with their old names, and 48 new). `--size medium -g switcher -g folders-sheet -g groups-sheet` 8 of 8. Set: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-f3/`.
- **For Sean:** 18 new pictures, and f2's 14 retaken, in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/` (list below).
- **ADR:** 0084 is taken. The next free number is **0085**.

## What was built

### Places (`app/places.ts`, `app/ui-store.ts`)

- One place per section, plus Search and Settings:
  - Mail: `mailTab`, `mailAccount` (new), `mailCategory`, `mailSplit`.
  - Calendar: `calendarPlace` = `"calendar" | "tasks" | "booking"`. The range is in `features/calendar/view-prefs.ts`.
  - Contacts: `contactsPlace` = all, a label, a smart group, duplicates, deleted.
  - Notes: `notesPlace` = `{ folder: all | pinned | folder | archive, tag }`. List, cards or map stays `NotesPrefs`.
  - Search: `search` (`SearchPlace`: scope, query, from). Nothing sets it yet; f4 does.
  - Settings: `settings`, as before.
- `jumpTo`, `openNote`, `showTeam`, `showMailTab`, the composer and editor flags and Settings' hide-not-unmount behave as before. Two additions to `jumpTo`: an event jump returns Calendar to the calendar; a contact jump leaves Duplicates or Recently deleted for All.
- **A place that is gone falls back to the first.** The store keeps what was asked for; `use-mail-place.ts`, `use-contacts-place.ts`, `use-notes-place.ts` work out what stands. The nav and the view read the same hook.
- **History** (`watchPlaces`, `usePushedScreen`, `stepBack`): a change of place pushes an entry; so does an item opened where list and detail do not stand side by side. `history.state` only; the address never changes. Back restores the place. A pushed screen closed by its own Back takes its entry away; a dead entry is skipped.
- **`view-prefs.ts`:** range and Hours per device (`vale.calendar.view`). `calendarViewPrefs()` reads it outside React (for the command menu). Hours has no reader yet (b1).
- **`sidebarCollapsed` moved into the store** (same storage key), because the page head must know it stands beside a rail.

### The four nav lists (each in its lane's folder)

| File | Groups |
|---|---|
| `features/mail/mail-nav.tsx` | MAIL // FOLDERS (Inbox, Screener with its waiting count, Unread, Starred, Snoozed, Waiting, Scheduled, Archive); TEAM (Assigned to me, Team); ACCOUNTS // NN as a radio group named "Accounts // 02" (All, each account, critical on `lastError`), then "Add an account…" → `startAddAccount()` |
| `features/calendar/calendar-nav.tsx` | One group per account, ON THIS DEVICE, HOLIDAYS AND MORE: checkbox rows with a swatch; "Read-only" under one that is; Add calendars on the first group's header → `openAddCalendars()`. SETS: a radio per set with Delete, then "Save as set…". PLAN: Tasks, Booking links |
| `features/contacts/contacts-nav.tsx` | GROUPS // NN (All contacts with its count, labels with counts, smart groups with an edit action, "New smart group…"); CLEAN UP (Duplicates with its sets, Recently deleted, Restore contacts → `openRestoreContacts()`) |
| `features/notes/notes-nav.tsx` | FOLDERS // NN (All notes, Pinned, smart folders with count and edit, "New smart folder…", Archive, "Open a shared note…" → `openSharedNote()`); TAGS // NN as checkboxes, one at a time |

### Where they show (`app/section-groups.tsx`, `app/section-switcher.tsx`)

- **Desktop, sidebar full:** the sidebar's section slot. One `aria-current` in the whole sidebar.
- **Phone:** the page head, and the small title it collapses to, is one button. It opens a bottom sheet with a Sheet Header (`MAIL // ALL ACCOUNTS`, "Folders" / "Calendars" / "Groups"). Picking a place, an account, a tag or a view closes it. Toggling a calendar does not. A row that opens a form closes it first.
- **Medium, and beside the rail by choice:** the same button opens a popover under the head, 320 wide.
- **MORE (phone sheet only):** Mail's LAST CHECKED with CHECK AGAIN where the core is native; Notes' VIEW chips LIST · CARDS · MAP.
- **Mail's page head steps the account** by a sideways swipe or the arrow keys: All, then each.

### Out of the views

- Mail: the lane Tabs and the account select. Category and split chips stay.
- Contacts: label chips, smart-group chips, the Restore icon button. Duplicates and Recently deleted are places with the list's room and their own page head.
- Notes: folder chips, tag chips, "Archived notes", "Open a shared note…". The More menu keeps Import, Export, Sync and the two switches.
- Calendar: the side list and the phone's Calendars sheet. Tasks and Booking links show today's panels in the list column (the screen under 768 px). The mini month and desktop Quick add sit at the top of the list column. The `davError` lines are at the top of the calendar view. `SecondZonePicker` is in Settings › Calendar.
- The inline search fields stay (f4).

### Intents

`features/notes/open-sync-setup.ts`, `features/notes/open-shared-note.ts`, `features/contacts/open-restore.ts`, `features/calendar/open-add-calendars.ts`. Each shows its section, then opens what the area's view mounts. The smart group form, the smart folder form and "Save as set…" open the same way.

### Scenes

- Helpers in `helpers.mjs`: `groups`, `pick`, `switcher`, `switcherLayer`, `leaveLayer`, `oneCurrent`, `headTitle`, `goBack`. `lane` and `calendars` keep their names.
- New: `mail-folders-sheet`, `contacts-groups-sheet`, `notes-folders-sheet`, `switcher-medium`, `places-tasks`, `places-booking-links`, `places-duplicates`, `places-recently-deleted`. `calendar-calendars` now has phone, desktop and medium.
- Asserted, all passing: one `aria-current` per nav list; the Account radio group filters the list; Back from a place and from a pushed screen; toggling a calendar keeps the list open; the small title is the switcher; the arrow keys step the account; the popover is 320 wide under the head; the rail lists no groups; Quick add and the mini month still there; Settings › Calendar has the second time zone; Restore contacts, Open a shared note…, Add calendars and sync set-up open; a tag clears on a second pick; the sheet's VIEW chips are the phone's alone.

## Pictures for Sean

In `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/`, each in graphite and stone. I looked at each at 1× or on a sheet.

- `drawn/mail--folders-sheet__phone__…`, `__desktop__…`
- `undrawn/calendar--calendars-sheet__phone__…`, `__desktop__…`
- `undrawn/contacts--groups-sheet__phone__…`, `__desktop__…`
- `undrawn/notes--folders-sheet__phone__…`, `__desktop__…`
- `undrawn/shell--switcher-medium__medium__…`
- Retaken, because the sidebar and the small title changed: f2's `shell--scrolled`, `shell--quick-create`, `shell--member`, `shell--demo`, `shell--landscape`.

**Against Mobile / 05:** Sheet Header, close button, Nav Items and the ACCOUNTS group match. Differences, each for a reason:
- The sheet starts at y 188, not 348: the core has eight lanes and a Team row, where the frame has six folders.
- The rows are the core's lanes; no Drafts, Sent or Spam. No counts: the core has none per lane.
- Accounts are radio rows with a box, not Nav Items with an icon and a count (NA1).
- The overline reads `MAIL // ALL ACCOUNTS` when no account is picked.

**Self-check, rules.md §12** (sheet and sidebar groups, by eye; the density meter was not run): rows on the 4 px grid from unicron's parts; 28 between groups; no solid primary in the lists; identity color only on the current row's soft tile; no glass, shadow or gradient. One thing fails: at 900 px tall the sidebar's last groups are below the fold with no cue that it scrolls.

## Left out, and why

- **No mini month on a phone.** The brief says "phone: under the head". A phone had none before, and it would take a third of the agenda's screen. Quick add stays under the head there.
- **Calendars loading** shows three skeleton rows only when there is no group yet. An account's overline does not turn critical on `davError` (no such prop).
- **UNDO on a deleted set**, the Hours row, Outbox's name, restyled chips, ⌘K reading the range: their own lanes (b3, b1, a6, a2, f4).
- **The command menu** still lists lanes through `showMailTab`; it does not call the intents yet.
- **The old "N possible duplicates" and "Recently deleted" rows** stay in the contacts list; they now go to the places.

## Departures from the brief

- **Commit trailer** names Claude Fable 5.2, as the session's attribution rule says.
- **Composed from Sheet and Popover parts, not `AdaptivePopover`** (gap 1).
- **In the layer, the first group has no overline**, as the frame draws it. In the sidebar it has.
- **In the layer, PLAN starts with "Calendar"**, or there is no row to return by from Tasks.
- **Tags and sets close or check like filters:** tags are checkboxes (one at a time), sets a radio group.
- **A team member gets no "Add an account…".**
- **Files outside the owned list:**
  - New hooks and stores split out so lint stays clean: `features/mail/use-mail-place.ts`, `contacts/use-contacts-place.ts`, `contacts/open-smart-group.ts`, `notes/use-notes-place.ts`, `notes/open-note-folder.ts`, `calendar/use-sets.ts`, `calendar/swatches.ts`.
  - `components/master-detail.tsx` (pushed-screen history; `detailIsPlace` for Settings).
  - `app/sidebar.tsx`, `app/shell.tsx`, `app/section-groups.tsx`, `app/phone-chrome.tsx` (one line: the small title gets the head's switcher).
  - `features/calendar/interesting.tsx` (the picker opens by its intent).
  - `features/contacts/duplicates.tsx`, `recently-deleted.tsx` (their own heading went; the place's head names them).
  - `tools/screenshots/shots.mjs` and `README.md`: `sean.sizes`, so `switcher-medium` can be exported.
  - `tools/screenshots/scenes/helpers.mjs`.
- **Two scene edits to old scenes:** `mail-archived-toast` scopes "Archive" to the open conversation (the sidebar has an Archive folder now); `shell-navigation` tabs up to 40 times through the longer sidebar, and checks the head is the switcher beside the rail.

## Unicron gaps

1. **`AdaptivePopover` needs a trigger element; a `PageHead switcher` cannot be one.** No `anchor` on `PopoverContent` either. `SectionSwitcher` uses an unseen anchor span. Screen: every section at medium width.
2. **The switcher's name is always `{title}, {label}`.** Mail's head says "Today", so it reads "Today, All accounts. Change folder or account." Only the small title reads as the brief asks ("Inbox, …").
3. **`AppFrameTopRow` drops the head's switcher when `title` is passed.** The app must pass `switcher` again.
4. **`NavItem` has no glyph mark** (a lock for a read-only calendar). "Read-only" is a second line instead.
5. **`NavSection` has no tone** (an account whose calendars failed).
6. **A plain item inside a `checkable="single"` section** is a button inside a radiogroup. "Add an account…" and "Save as set…" stand after the section in a wrapper.
7. **`NavSection` cannot hide its heading** (the first group in a sheet). `FirstGroup` draws bare rows there.
8. **The sidebar's scrolling middle shows no cue** that more is below.
9. **`PopoverContent` has no height cap.** The list scrolls inside `--available-height` in a wrapper.
10. **A sheet's first row loses the top of its focus ring** to the scroll edge; a 4 px pad stands in.

## Questions for Sean

1. **DC7.** Sets in the calendars list, Tasks and Booking links as places: right, or should Tasks stay in view beside the week?
2. Should a phone get the mini month under the head until Go to date exists?
3. The calendar now opens on the range last used on the device. Right?
4. Picking a tag or an account closes the sheet; only calendars keep it open. Right?
5. "Read-only" as a second line on a calendar row, or a lock?
6. In the sheet, should the first group keep its overline (`MAIL // FOLDERS`) under "Folders"?
7. Should the sidebar keep the section's groups while Settings is open? It does now.

## Not verified

- **`pnpm ds:ratchet` itself;** counted by reading, look-alikes by the estimators.
- **The touch swipe on Mail's head.** Only its arrow keys were driven.
- **Mail's LAST CHECKED row.** The demo is not a native core, so it never shows there. Read and type-checked only.
- **The `davError` lines, a critical account row, a Screener count, Assigned to me, sets with rows:** no demo data. Read in code.
- **History under React's development double run.** Built for it; only the production build was driven.
- **History in Tauri and WebKit, and a real phone's back gesture.** Chromium only.
- **Forward after Back** beyond the two scenes that use it.
- **Medium and landscape** beyond the scenes named above.
- **Of 376 pictures** I looked at about 40 one by one or on sheets (`…/scratchpad/vale-f3/`); the rest passed their scenes unseen.
- **CI, Rust:** nothing pushed; no Rust file changed.
- **The workspace baton** is not updated; the orchestrator owns it.

## For the lanes

- A place: read your `use-<area>-place` hook; set it with the store's setter. Do not keep a lane, folder or group in local state.
- A row in your nav list: call `useNavPicked()` after picking a place, and before opening a form.
- Something another lane must open: a small store in your folder, mounted by your view, opened through `showSection()` first.
- An item pushed over a list is in the history already if you use `MasterDetail`. A view with its own panes calls `usePushedScreen`.
- "Archive" is now two buttons on Mail's desktop. Scope a scene to `region "Mail: what is open"`.
- No server of mine is left running.
