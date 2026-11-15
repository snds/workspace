# Vale a7-search: Search everywhere, the command menu and the keys list

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Slice a7 of the mail-search lane (briefs X2, X3, X7; drawn Mobile / 04 and Desktop / 03)._

$SP = `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad`.

## Summary

- **Commit:** on `wt/vale-mail-search` (`/home/user/wt/vale-mail-search`), `aa765b4`, on top of `b9bd49b` (a6). "Search everywhere, the command menu and the keys list (ADR-0096)". **Not pushed.**
- **Checks:** `$SP/vale-gw2/bin/check-mail-search.sh` exit 0. It ran typecheck, lint (no warnings), build:demo, build, relay-test, the ratchet and the lockfile check. Log: `$SP/vale-gw2/logs/mail-search/check.txt`.
- **Ratchet (by reading):** className **82 → 82**, style 1, spread 0, raw buttons 14. The baseline is unchanged. The files this slice owns had no className on a unicron part to remove, and it adds none. Look-alike estimator: **0**.
- **ADR:** `docs/decisions/0096-search-and-commands.md` and its row in `docs/architecture.md`. It records **DC14 as Proposed** (Q13 is the orchestrator's).
- **Pictures:**
  - `-g search -g command -g keyboard`: 60 of 60. `--size medium -g search`: 20 of 20. Both in `$SP/shots/after/vale-mail-search/`.
  - Re-run for the shared changes (the moved mark-read, the longer `FIXED_KEYS`): `-g mail -g shell -g settings-shortcuts -g status -g toast` took 466 of 466.
  - `--sean`: 24 of 24 in `$SP/shots/built/vale/`:
    - drawn: `search--mail`
    - undrawn: `search--all`, `search--none`, `search--calendar`, `shell--command-menu`, `shell--keys`
    - each at phone and desktop, in graphite and stone.

## Built, screen by screen

**Search (X2).** Files: `features/search/index.tsx`, `found-detail.tsx`, `opened.ts`, `use-results.ts`.
- **A result opens in Search.**
  - On a desktop it fills the detail column. On a phone and at medium width it is a pushed screen.
  - Back returns to the results with the words kept.
  - Each kind uses its owner's view, unchanged: `ConversationView` (with the sender panel beside it), `EventDetailPane`, `ContactDetailPane`, `NoteDetailPane`.
  - The open row is selected. A new search, or another chip, closes it.
- **Chip counts.** A chip shows its count once its query has every row. Every kind is read as soon as there are words. ALL adds up the four kinds.
- **Mail looks through every page of every lane:** Inbox, Snoozed, Archive, Waiting, Starred, and the Screener while it is on.
  - The lanes are joined newest first, one row per conversation.
  - While a lane has more pages, the list stops at that lane's oldest row so far.
  - Reaching the end fetches the next page of every lane. A SHOW MORE button does the same by hand.
- **Keys:** ↓ from the field goes to the first result. ↑ and ↓ move between results. ↑ from the first result returns to the field. Enter opens.
- **Esc:** closes what is open, then clears the words, then leaves Search.
- **States:**
  - Searching: skeleton rows.
  - No match: `SEARCH // 00` with SEARCH EVERYTHING.
  - Failed read: f5's `LoadState`.
  - The count is announced politely once it settles.
- **A team member** always searches all mail, with no chips. The f4 version searched only the lane they came from, with no way to widen it.
- "Nothing open" now says "Pick a result to see it here."
- **Mark-read:** Mail's mark-read effect moved to `features/mail/use-mark-read.ts`, so a conversation opened from Search is marked read too.

**Command menu (X3)** (`command-palette.tsx`): unicron's `CommandDialog` (form size, top third).
- **Groups:**
  - CREATE, ending with Open a shared note… (`openSharedNote`).
  - MAIL: every lane.
  - GO TO: the sections; Tasks, Booking links, Duplicates, Recently deleted; Restore contacts (`openRestoreContacts`); Search with its key; Missed reminders, only once that list was raised (`openMissed`).
  - SETTINGS: ⌘,, every section, Add an account… (`startAddAccount`), and Keyboard shortcuts.
  - VIEW: three theme rows; Show hours / Hide hours; Collapse sidebar / Show sidebar (⌘\, expanded width only).
  - VALE (`isDesktopApp`): Check for updates, Restart to update (while one is ready), Reload app.
- **Last row while typing:** "Search everything for “…”".
- **Footer:** "`?` lists every key."
- **A team member** sees MAIL, Search, their own sections and the keys list. Their last row is "Search mail for “…”".

**Keys list (X7)** (`keyboard-shortcuts.tsx`, `lib/keys.ts`): an `AdaptiveDialog` (form size; a full sheet on a phone) with overline KEYS.
- `SectionHeader`s EVERYWHERE, MAIL, CALENDAR. Each key is a `FieldRow` with a `Kbd` in the label.
- The label column is set to 96 through unicron's knob, on a plain wrapper element.
- **Two columns from the medium width up**, chosen with `useViewport` (no media query).
- **EVERYWHERE** lists the search key, then `FIXED_KEYS`: ⌘K, ⌘,, ⌘\, ⌥N, ?, ⌘Z, Menu/⇧F10, Esc.
- One secondary button: CHANGE KEYS AND SWIPES.
- **A team member** sees no CALENDAR and no ⌥N, through a new optional `notes` flag.
- Focus starts at the top of the list, without scrolling the header away.

## Brief section 2 inventory rows, kept

- **"Search beyond Mail…; no results":** kept. Search finds mail, people, notes and events, and has the no-match state.
- **"Command menu (⌘K)":** kept. Every old command is still there except "Search mail for …" (see Left out).
- **"Keyboard shortcuts list (?)":** kept, with the new fixed keys added.
- **"Lanes other than Inbox; search inside a lane":** kept. The lane chip does this.

## Self-check (rules.md §12), Search on phone and desktop, both themes

- **One primary per screen:** the create button.
  - Desktop, with a conversation open: the reply's send is a second primary, as Desktop / 01 has it in Mail.
  - On a phone the search button is inverted ink, not a primary.
- **Colour:** the identity colour appears only on the field's focus edge, `Highlight`, and the selected row's primary-soft and edge.
- **Layout:** spacing on the 4 px scale. The field, chips, header and rows sit where Desktop / 03 puts them.
- No glass, no gradient, no hot spots seen.

## Left out, and why

- **FROM and HAS ATTACHMENT chips:** no such filter exists (W3).
- **Desktop / 03's parsed booking card:** no backend for it. A found message shows as a message.
- **Swipe up on the phone's search button (scope All):** `FloatButton` has no swipe. The ALL chip is the plain path. See Unicron gaps.
- **"Search mail for …" in ⌘K** (kept by f4 beside the last row): removed, so there is one last row as X3 says. The MAIL chip is one press away.
- **Command menu as `AdaptiveDialog`:** I used unicron's `CommandDialog`, which is unicron's command menu at the form size in the top third. ⌘K needs a keyboard, so there is no sheet case.
- **className was not lowered:** nothing in a7's owned files was left to lower.

## Unicron gaps

1. **`FloatButton` has no swipe gesture** (X2: a swipe up on the search button opens All). Screen: phone Search.
2. **`Dialog` scrolls its header away with its body.** In a long list the title leaves view. I worked around it by moving focus with `preventScroll`. Screen: keys list (desktop).
3. **`CommandList` is capped at `max-h-72`.** With six groups it shows about one group at a time in a 900-tall window. Screen: command menu.
4. **`Highlight` on a selected row** puts primary-soft on primary-soft, so the match shows only by its underline. Screen: Search, a selected result.
5. Still open from f4: a compact inline row's title starts 4 px right of a message row's. This is visible in All.

## Questions for Sean

- **DC14 (in Q13):** are the new fixed keys and an everywhere search key right?
- Should Search keep reading every kind as you type, so each chip has a count (up to eleven reads on a gateway)? Or count only the chosen kind?
- Should a team member's search always cover all mail? I changed this from "the lane they came from".
- Can the event pane in Search's detail column stay as calendar-contacts left it? It is centred and has an old look until b2 lands.

## For other lanes and the integrator

- `FIXED_KEYS` gained entries and an optional `notes` flag. notes-settings' `grammar.tsx` reads the same fields, so Settings › Shortcuts and gestures shows the new fixed keys. Their `settings-shortcuts` scene passed here.
- Search imports `EventDetailPane`, `ContactDetailPane`, `NoteDetailPane` and `useCalendars` read-only. Please keep their props.
- Scenes in `search.mjs` look for "Restore contacts" and "Open a shared note" dialogs, and "Missed" under the `missed` scenario.

## Not verified

- `pnpm ds:ratchet` itself (the counts are by reading the code).
- Mail with more than 200 matches in a lane: the demo has none, so I did not see paging or the cutoff run.
- A failed read in Search (`LoadState`).
- The VALE group on a real desktop app.
- Screen readers; WebKit/Tauri; real touch.
- About 15 of the 104 pictures were looked at; the rest passed their asserting scenes unseen.
- No server is left running (`pnpm shots` stops its own).
