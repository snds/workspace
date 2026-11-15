# Vale f4-search: Search as a place, row adapters, the settings sections list

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice f4 of the Vale rebuild. It is the base of brief X2; a7 finishes Search._

## Summary

- **Commit:** `03ec9fe` "Search as a place; row adapters; one list of settings sections (ADR-0085)" on `claude/keen-ritchie-q2hgb2` in `/home/user/Vale`, on top of `173808f`. **Not pushed.**
- **Checks:** `check.sh` exit 0: typecheck, lint (no warnings), build:demo, build, notes-relay 18 of 18, ratchet, lockfile.
- **Ratchet, read from the source:** className overrides **130 → 129**; style 1, spread 0, plain buttons 15. `.dsa/baseline.json` is lowered. Look-alikes by the estimator: **0**.
- **Pictures:** `pnpm shots` 386 of 386 (the 376 from before with their old names, and 10 new). `--size medium -g search` 8 of 8. Set: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-f4/`.
- **No pictures for Sean** (none were due: a7 finishes Search). `shots/built/vale` was not written to.
- **ADR:** 0085 is taken. The next free number is **0086**.

## What was built

### Search (`apps/web/src/features/search/`)

- **The screen** (`index.tsx`): in the list column, in place of the open section. A `SearchField` labelled by the chosen chip (SEARCH INBOX, SEARCH MAIL, SEARCH CALENDAR, SEARCH CONTACTS, SEARCH NOTES, SEARCH EVERYTHING). Under it a single-choice `FilterChipGroup` named "Search in": the lane chip only when Search opened from a mail lane, then ALL, MAIL, CALENDAR, CONTACTS, NOTES. A team member gets no chips and searches mail.
- **Results** (`use-results.ts`), all from reads that exist, under the sections' own cache keys:
  - A lane: `listMessages` with `search`, a page at a time, with a "Show more" button.
  - Mail: the same read on Inbox, Snoozed, Archive, Waiting, Starred, and the Screener while it is on; joined newest first, one row per conversation; each lane's first page only.
  - Calendar: `listOccurrences` from 30 days back to 90 ahead, filtered by title or location. Coming events first, then past ones.
  - Contacts: `listContacts(q)`.
  - Notes: the notes read with `search`, then the archived ones, marked "Archived".
  - All: the four kinds, three rows each, each under a header with "Show all".
- **A result opens where it lives** (`jumpTo`). The browser's Back returns to Search with the words kept.
- **Ways in:** the phone's search button (the bottom row kept, the button current, no tab marked); the sidebar's and the rail's Search item; the search key from every section and from Settings (`search-key.ts`); ⌘K's "Search", "Search mail for …" and, last, "Search everything for …".
- **Esc clears, then leaves** for where you came from. The phone's top row is a Back button alone.
- **States:** nothing typed shows the field and chips only. Reading shows skeleton rows. No match: `SEARCH // 00`, "Nothing matches.", a line by scope, "Search everything" (not in All). A failed read with nothing to show: the critical empty state with "Try again".
- **Desktop chrome:** breadcrumb `SEARCH // INBOX`; status `01 RESULT` once every row is in. The detail column says "Nothing open. Pick a result to open it where it lives."
- **Removed:** the inline search fields in Mail, Contacts and Notes; `ListSearch`; the store's `mailSearch`. `showMailTab(tab, words)` opens Search inside that lane.

### Store and history

- `ui-store.ts`: `openSearch(scope?, query?)`, `setSearchQuery`, `setSearchScope`, `closeSearch`. `SearchPlace` gained `lane`; `SearchScope` is `"lane" | "mail" | "calendar" | "contacts" | "notes" | "all"`.
- `places.ts`: typing and changing the chip replace the history entry Search stands on; they add none. `stepBack` also sees `search`.
- `App.tsx`: the section is hidden with `Activity` behind Search, as behind Settings. It remounts only when a result is opened (views read a jump on mount).

### Keys (`lib/keys.ts`)

- `mail.search` keeps its id, is named "Search", and is marked `everywhere`. The `?` list shows it under Everywhere.
- `rebind` swaps it with a command of any area that has the key.

### Row adapters

- `features/mail/message-row.tsx` `MessageRow` → `ListRow layout="message"`.
- `features/calendar/occurrence-card.tsx` `OccurrenceCard` → `CalendarEvent`.
- `features/contacts/person-row.tsx` `PersonRow` and `features/notes/note-row.tsx` `NoteRow` → `ListRow` inline, compact.
- Each takes the core's summary type, `onOpen`, `selected`, and `query` for `Highlight`. Only Search uses them so far.

### Settings sections (`features/settings/sections.ts`)

- One list: id, name, group, icon, keywords, `when`, body. `useSettingsSections()` is read by the settings page (and so the phone's list) and by ⌘K's SETTINGS rows.
- The `SettingsSection` type lives there; `ui-store.ts` and `places.ts` import it.
- Ids: accounts, team, mail, writing, ai, notifications (was `phone`, now titled "Notifications"), calendar, notes (hidden, an empty body), appearance, shortcuts, gateway, about. The order is T0's.
- Bodies are unchanged, in `section-bodies.tsx`. The page keeps its old layout.

### Scenes

- `mail-search`, `mail-search-none`: same names, through Search, now asserting.
- New `search-mail` (desktop, phone, medium) and `search-all`.
- Asserted, all passing: the search key opens Search from Mail, Calendar, Contacts and Notes with the right chip; Esc clears, then leaves, back to Starred; a result opens in Mail and Back returns with the words; Search is the only `aria-current="page"` outside the breadcrumb, and no tab is selected on a phone; ⌘K has a row for every section the settings page lists; "Search everything" carries the words; contacts finds Priya Raman; notes finds "design" and opens it; All shows three rows a kind at most.
- `shell-navigation`: Search now opens Search, not the command menu. `settings-phone` presses "Notifications".

## Self-check, rules.md §12 (phone and desktop Search, by eye)

- Field, chips, header and rows sit on the 4 px grid; 12 from field to chips, 16 to the header. Positions match Desktop / 03 (label y 104, field 116 to 164, chips y 188).
- One primary per screen: the create button. On a phone the search button is inverted ink, not a second primary fill.
- No glass, shadow or gradient. Identity color only on the field's focus edge, `Highlight` and the create button.
- Differences from the frames: no FROM or HAS ATTACHMENT chips (no such filter); times read "8:28 AM" and "Yesterday", not `09:14` and `WED` (today's `shortTime`; the mail lane decides).

## Left out, and why

- **For a7:** a result open in Search's detail column; chip counts; ↑, ↓ and Enter through results; the swipe up on the phone's search button; every page of every lane in Mail's scope; recording DC14.
- **`SettingsFrame`, groups and "Find a setting":** the settings lane. The registry has the groups.
- **The lists do not use the adapters yet.** Mail's local `MessageRow` in `features/mail/index.tsx` stays until its lane swaps it.

## Departures from the brief

- **Commit trailer** names Claude Fable 5.2, as the session's attribution rule says.
- **Files outside the owned list:** `App.tsx`, `app/places.ts`, `app/shell.tsx`, `app/sidebar.tsx`, `app/phone-chrome.tsx` (Search needs them); the four `*-nav.tsx` (one line each: no row is current behind Search); `components/list-row.tsx` (`ListSearch` removed); `features/keyboard-shortcuts.tsx`, `features/mail/use-shortcuts.ts`, `features/calendar/swatches.ts` (`eventSwatch`); `settings/section-bodies.tsx` (new); scenes in `shell.mjs` and `settings.mjs`.
- **No scene in `contacts.mjs` or `notes.mjs` typed into the old fields,** so neither changed.
- **⌘K keeps "Search mail for …"** beside the new last row.
- **The ratchet fell by one, not three:** Mail's field sat inside a prop, which the count skips.

## Unicron gaps

1. **`CalendarEvent swatch` takes "01" to "12"; `NavItem swatch` takes 1 to 12.** `eventSwatch` converts. Screen: Search, Calendar.
2. **`ListRow` inline has no slot for a trailing tag** (a contact's address book); `status` holds it. Screen: Contacts.
3. **A compact inline row's title starts 4 px right of a message row's.** Mixed lists in Search's All do not line up.
4. **`TabBar` with no value, scrolled:** the minimized bar has no active tab to shrink to. Not seen scrolled.

## Questions for Sean

1. Searching inside one contact group, note folder or tag is gone; Search looks through all of them. Fine, or should those places get a chip like Mail's lane?
2. Events: coming first, then past. Or newest first like mail?
3. From Settings, Search looks in All. Right?
4. The search key is listed under Everywhere but edited under "Keyboard in Mail". Move it when the shortcuts section is rebuilt?
5. "Notifications" keeps the old line about mail reaching your phone. New words?

## Not verified

- **`pnpm ds:ratchet` itself;** counted by reading, look-alikes by the estimator.
- **A team member's Search,** the failed-read state, "Show more" (no demo lane has 200 matches), the Screener in Mail's scope, a rebound search key and its swap: read and type-checked only.
- **A section hidden behind Search stops drawing.** One full run failed `search-all` on a phone ("still loading"): a skeleton caught in the hidden Notes view. The scene now settles first; four re-runs and the final full run passed. The same holds behind Settings.
- **Search scrolled on a phone,** landscape, a fold: not pictured.
- **Tauri, WebKit, a real phone's keyboard and back gesture, screen readers.** Chromium on demo data only.
- **Of 386 pictures** I looked at about 12; the rest passed their scenes unseen.
- **CI, Rust:** nothing pushed; no Rust file changed.
- **The workspace baton** is not updated; the orchestrator owns it.

## For the lanes

- Open Search with `openSearch(scope?, query?)` from `features/search/open.ts`; leave with `leaveSearch()`.
- Adopt your row adapter and extend it with optional props only.
- A settings section: edit `sections.ts` and `section-bodies.tsx`. To show Notes, change its `when` and its body there.
- No server of mine is left running (the harness stops its own).
