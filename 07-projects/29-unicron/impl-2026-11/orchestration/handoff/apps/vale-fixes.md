# Vale fixes: the review's 27 findings

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Repo `/home/user/Vale`, branch `claude/keen-ritchie-q2hgb2`. **Not pushed.** $SP = `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad`._

## Summary

- **Commit:** `3bf9587` "After the review: … (ADR-0115)", on top of `5ddf15b`.
- **Checks:** `check.sh` exit 0 (typecheck, lint, build:demo, build, notes-relay, ratchet, lockfile); `pnpm --filter web test` passes. Ratchet by reading: className 5, style 0, spread 0, raw elements **4 → 3** (baseline lowered). Look-alike estimator: 0.
- **Browser tests:** the whole `pnpm shots` set in dark at each scene's own sizes, 713 of 713 passed; a mixed set in dark (the new asserts, light and dark spot checks) passed too. Each new assert was seen to fail without its fix where that could be checked (`contacts-leave-guard` fails with the old store).
- **Pictures for Sean:** `--sean` run, 594 of 594, copied over `$SP/shots/built/vale/` (86 drawn, 512 undrawn). Looked at beside Figma: D05 (Work row in sight), D12 (sidebar groups gone), M16 (top-row Settings), M03/M13 (kind title, hairline), the keys dialog, Month, the conversation's Notes block.

## Each finding

| # | Finding | Outcome |
|---|---|---|
| 1 | Must. Accounts out of sight in Mail's sidebar (D01, D05) | **Fixed.** ACCOUNTS before TEAM, no "All" row, and a broken account scrolls the sidebar's middle by whole groups until its row shows. Scene `mail-sync-error` asserts "Work, sync problem" is inside the middle at 1440 × 900. With no broken account, Work can still sit under the fold at 900 tall: the sidebar has no scroll-edge fade (Unicron gap). |
| 2 | Phone forms in a raised Sheet with a grabber (M03, M10, M13) | **Partly.** The hairline under the top row is drawn, inside the 16 px edges. The raised surface and grabber come from `SheetContent height="full"`, which has no ground or no-grabber option, and Vale may not restyle it: Unicron gap. |
| 3 | Phone top row shows the typed name, not the form's kind | **Fixed.** `FormLayerForm phoneKind` (composer, event, contact): "New message", "New event", "Edit contact". The typed name stays in the desktop title and the layer's name. Other forms keep their title (a signature's account, an invitation's person), since nothing else on screen names it. |
| 4 | Accounts as square checkboxes, no icons, "All" row | **Partly.** "All" gone, `user--avatar` glyphs added, radio semantics kept. The square box is `NavSection checkable="single"`'s own drawing: Unicron gap (draw a chosen radio as the soft current tile). The header rule (`ACCOUNTS 02` with a rule) is also NavSection's. |
| 5 | Birthday is the browser's date field | **Fixed.** BIRTHDAY "Mar 04" on the shared `DatePicker`, optional YEAR beside it; yearless birthdays can now be made. Scene `contacts-edit-birthday`. |
| 6 | Checklist done box is ink + tick, not primary fill | **Not changed: Unicron gap.** `Checkbox` has no variant; the contract (5.1a) chose the ink check, Figma draws primary fill. Already Sean's question (c3 Q5). |
| 7 | Skeleton hairlines inset 12 | **Not changed: Unicron gap.** The hairline is `Skeleton variant="row"`'s own; Vale cannot inset only its bars without a className. Ask: a `--c-skeleton-row-inset` knob (bars at the row's text inset, rule edge to edge). |
| 8 | Phone Settings: large head, no top-row title (M16) | **Fixed.** Top row "Settings" (`h1`); no large page head on a phone. Scene `settings` updated. |
| 9 | Desktop Settings keeps Mail's groups; names cut | **Half fixed.** Groups hidden while Settings is open (D12). Cut names: `SettingsFrame` uses one label for its 204 px list and its section title, and its `NavItem` truncates: Unicron gap (wrap to two lines), or Sean picks shorter names. |
| 10 | Quick create menu 157 wide, 48 rows | **Not changed: Unicron gap.** `DropdownMenuContent` has widths `trigger`, `fit`, `auto` only; 240 needs a width knob. 48 px rows are the menu item's touch size (contract 6.6). |
| 11 | Must. `openContactEditor` skips the leave guard | **Fixed** at the cause: the store's `openContactEditor` goes through `leaveThen`, for every caller. Scene `contacts-leave-guard` presses NEW CONTACT and ⌘K › New contact with typed changes; it fails without the fix. |
| 12 | A failed send shows as toast and Banner | **Fixed.** In Mail the Banner alone; the toast only while another place is open, dismissed when Mail opens. ADR-0095 marked changed. Scene `mail-send-fails` asserts no toast in Mail. |
| 13 | Desktop sign-in off the 4 px grid | **Not changed: Unicron gap.** `AppFrameFocus` centres its column with no knob; the offset depends on the window height. Ask: round the centring to the grid. |
| 14 | Centred dialogs 2 px off the grid | **Not changed: Unicron gap** (Dialog's centring). |
| 15 | Month: events 2 px apart | **Fixed** in Vale's month grid: 4 apart; three events and "+2 MORE" still fit. CalendarEvent's own inner 2 px lines on the phone are Unicron's: gap. |
| 16 | Search: note dates in a third format | **Fixed.** Note rows use the Notes list's `rowTime` (`04:16`, `WED`) in the mono meta. |
| 17 | Settings section names cut at 1440 | Same as 9: **Unicron gap / question.** The page head does not take the list's width; the list is 204 whatever the head. |
| 18 | Medium width barely covered | **Partly.** The four scenes that failed at medium now run there with width-aware asserts (`mail-attachment-preview`, `mail-screener-notice`, `calendar-dav-error`, `places-recently-deleted-restore`). Medium pictures in Sean's set for every undrawn area are still open. |
| 19 | Keys list: CHANGE KEYS AND SWIPES below the fold | **Fixed.** Desktop uses `Dialog` with a sticky footer; phone keeps the sheet. `AdaptiveDialog`'s desktop footer does not stick: Unicron gap. Scene asserts the button is in the window. |
| 20 | Must. Same as 11 | **Fixed** (11). |
| 21 | CI never runs the scenes | **Fixed.** New `browser` job: install, `playwright-core install --with-deps chromium`, `pnpm shots` on the assert-bearing scenes. **Not run in CI from here** (no push). |
| 22 | CHECK AGAIN's name lacks its words | **Fixed.** Named "Synced // 09:16. Check again". Scenes updated. |
| 23 | ADD PHOTO: label role=button around a file input | **Fixed** in the contact form: one Button opening a hidden input out of the tab order. **duplicates.tsx:75 is not the same pattern:** there the `ListRow` has no press, so it renders no button; the `<label>` holds one radio, which is valid. |
| 24 | Stone: muted ink on primary-soft at 4.16:1 | **Not changed: Unicron gap** (ListRow, CalendarEvent colours). |
| 25 | Month: other month's dates at 2.81:1 | **Fixed.** Secondary ink in the Month and the month grid; days that cannot be picked stay faint. |
| 26 | Notes block not on Unicron 1.0 | **Fixed.** `SectionHeader` with count and actions, compact `ListRow`s, "NOTES // 00" in the heading when empty. `share-dialog.tsx`'s hand-built card (`SharedPreview`) had no reader and is removed (27). |
| 27 | Dead `EntryRow`, `SharedNoteCards`, `PRIMARY` | **Fixed.** Removed; raw elements 4 → 3. |

## What stays open

- Unicron gaps, each with its screen: full-screen form sheet (M03, M10, M13); radio NavItem as the current tile, header rule (M05, D01); sidebar scroll-edge fade (D01 at 900 tall); `SettingsFrame` list wrap (D12); skeleton row inset (States / 04); menu width knob (States / 03); Checkbox primary done (M15, D11); `AppFrameFocus` and Dialog centring on the grid (outside-signin, contacts-restore, notes-share); `AdaptiveDialog` sticky footer (keys); stone muted ink on `primary-soft` (D01, D09, D11); `CalendarEvent` inner gaps (calendar-month phone).
- Medium width pictures in Sean's set for every undrawn area with a medium layout (finding 18).
- The `browser` CI job has not run on GitHub.
- Earlier open issues from `vale-merge.md` items 4 to 8 (sender panel's `Action`, booking Toaster, update mark, screen fact action, FormLayerForm's Cancel, `FIXED_KEYS`) are unchanged.

## Questions for Sean (every Vale hand-off, de-duplicated)

Grouped by area. Where two hand-offs asked the same thing it is one line, with both sources.

**New from this pass**
1. Mail's accounts have no "All" row (as drawn); pressing the chosen account again shows all. Right, or keep an "All" row? (ADR-0115)
2. A failed send: Mail's Banner alone while Mail is open, the toast only elsewhere (decisions §1 over brief M7). Right? (a6, ADR-0115)
3. Settings section names cut at 204 px ("Signatures and templates", "AI summaries and replies"): wait for the list to wrap in Unicron, or shorten to "Signatures" and "AI"?
4. Birthday as a day ("Mar 04") plus an optional year, saved without a year when none is given. Right? (replaces b6 Q3)

**Shell, status, words**
5. Dates in rows: clock time as drawn, or relative? Snoozed header: drop the day when it is tomorrow? (decisions Q7, a1)
6. Counts in sentences as plain numbers ("3 new senders") while overlines and chips use two digits? (a2)
7. Theme chips System, Stone, Graphite (f1, decisions Q8). Supersede the 2026-10-15 baton rules (frosted menus, round dialog buttons, floating sheet close)? (f1 DC8)
8. Names in capitals: should a person's name keep its case on chips and tabs? (f1)
9. "Screen out" as `user--minus`, the plain information glyph on the new-sender notice. Or draw Vale's own? (f1)
10. Quick create label `CREATE // RIGHT-CLICK` on desktop, or one label everywhere? (f2)
11. The phone's small title is the place ("Inbox") under a "Today" head. Keep? (f2)
12. Mail's status fact: oldest or newest sync of the accounts shown? (f2)
13. A second tap on Mail's tab returns to the Inbox from any lane. Right? (f2)
14. At medium width Settings opens on its list of sections. Right? (f2)
15. The undo window as live status, not a toast (DC6); the line shows a critical item in every section; the live order sending, server update, offline, stopped account, first sync, checking; "Offline" strip gives way to toasts. Right? (f5)
16. A blocked copy of a whole note puts its text in a toast: cap it? (f5)
17. Offline in the browser shows endless skeletons. Should the status strip say "Offline"? (f0)
18. The demo's team member "Noor Haddad", or an existing demo person? (f0)
19. Needs-you: may a block hold two text actions (MAYBE and DECLINE)? (a4 Q9, decisions Q5)
20. No update toast: the mark on the way into Settings is the one signal (DC12). Should the server's newer image mark it too? (c9)

**Forms and questions**
21. Forms as dialogs on a desktop, not side panels (DC4, also Quick Note at 640). (f6, c6)
22. An untouched reply asks before closing, since it holds a recipient (DC10). (f6)
23. "Discard changes?" with one more line ("What you wrote is lost.")? (f6)
24. The desktop form header shows the name as typed and the field shows it again. Keep both? (f6)
25. Merging duplicates asks first (DC13); deleting a smart group does not (UNDO makes it again). Right? (b6, b5)

**Mail**
26. Swipes: default inner tiles Star and Snooze instead of Nothing (DC2); "Star" where the tile says FLAG. (a1 Q4, Q7)
27. Rows without faces or photos, as drawn, though cards have photos. (a1 Q8, b5 Q1)
28. The Screener pointer at medium width and with a collapsed sidebar. (a2)
29. MARK READ hidden while nothing is unread. (a2)
30. Return makes a line in the reply field; ⌘/Ctrl+Return sends. (a3)
31. One-message conversations show no head line; ATTACHED left out at 0; a reply to your own mail goes to whom you wrote. (a3)
32. Sender panel as a third column only when the detail keeps 960 (at 1440 always a sheet). (a4 DC5)
33. Keep the EVENT row on invitation cancels, replies and counters? DONE then UNDO cannot restore the reminder: keep UNDO? (a4)
34. Formatting bar off by default; FROM shows the address; their-time words in the device's format; phone FROM shows with one account. (a5)
35. "Scheduled" becomes the Outbox with SENDING, NOT SENT, SCHEDULED (DC9); may the core gain a call to clear a failed send (W9)? Times in menus and toasts as rows write them? (a6)
36. Code in the format bar; CC beside the To box; INVITE for the event form's guests. (f8)
37. On a phone, Send later as a clock button until the long press and More sheet exist. (f6)

**Search and keys**
38. The new fixed keys and an everywhere search key (DC14); the search key edited under "Keyboard in Mail". (a7, f4)
39. Search reads every kind as you type so each chip has a count, or only the chosen kind? (a7)
40. A team member's search covers all mail; from Settings Search looks in All; searching inside one group, folder or tag is gone. (a7, f4)
41. Events in results: coming first then past, or newest first? (f4)
42. "Notifications" keeps the old line about mail reaching your phone. New words? (f4)

**Team**
43. Team row time: when the share changed, or the newest message? Your name on comments is the first account's display name. Should Leave ask? (a8)

**Calendar**
44. Cards by default with the Hours switch per device (Q1); colour as a 2 px bar and an 8 px square, never a fill (Q6). (b1)
45. Upcoming groups by day and keeps the date in each card, or as Desktop / 07 draws? (b1)
46. Week start from the locale (Sunday in en-US) while frames start Monday: a setting needs a stored preference (W4). WEEK STARTS' description "From your device's region."? (b1, c7)
47. Quick add: in the new event's title with USE THIS (Q5); a stopgap in the calendars list. (b2, b1)
48. An event from Week or Month opens a 560 dialog (Q2); deleting asks with series scopes (DC10); MAP opens OpenStreetMap; Edit and Delete as icon buttons on a phone. (b2)
49. Sets in the calendars list, Tasks and Booking links as places (DC7). (b3, b4, f3)
50. SHOW CALENDARS goes to the first calendar in the sidebar. Or show all? (b1)
51. A missed reminder's toast stays until closed; "Dismiss" on it until Unicron's toast can close. (b3, f1)
52. Plan with STARTS and ENDS instead of a length; the menu-bar window lists NEXT UP's event in the day list too. (b3)
53. The calendar opens on the range last used; a phone gets the mini month until Go to date; picking a tag or account closes the sheet; "Read-only" as a second line or a lock; the sheet's first group keeps its overline. (f3)
54. Date type 16 px sans or 24 px mono; brown and gray notes as olive and azure; past days pickable with an error; the second zone list leaves your own zone out; the phone Month lists the picked day under the grid. (f7)
55. "Calendar in the menu bar" description; Show what's next shown off with its reason, or hidden. (c7)

**Booking**
56. The lockup on the visitor's page; times as chips across seven days (or first three days); COPY LINK disabled with its reason where nothing can share. (b4)

**Contacts**
57. Index letter headers large, or the drawn overline? (b5)
58. IN TOUCH WITHIN as a field that can stay empty. (b5)
59. Pane on desktop only when opened from Contacts, a dialog elsewhere (Q11). PASTE A SIGNATURE for existing cards too? (b6)

**Settings and first run**
60. The shared `SettingsFrame` replaces the flat page (DC1); provider names as drawn ("Fastmail") where the demo says IMAP; "Find a setting" from ten sections; REMOVE ACCOUNT in the web demo. (c1)
61. First run: BACK above step 2's title; step titles "Add Gmail", "Add IMAP account"; first run for a gateway owner with no account; the folio in capitals. (c4)
62. The door's titles "Sign in." and "Join the team." under GATEWAY or INVITATION; NEW LINK for joined members. (c9)
63. The swipe picture as two rows; OPEN SYNC opens Settings › Notes; RESET KEYS with UNDO; REMOVE on a saved API key asks. (c8)

**Notes**
64. Colour as a square, tile edge and map edge, no tinted pane (Q6, DC3); the square after the title. (c2)
65. UNDO on a deleted smart folder re-creates it; the map legend chips as filters. (c2)
66. The title as its own field over the first line, or a real title field (a core change). TAG and LINK chips always shown. "Add line" on a phone. Pressing a LINKED row unlinks it; UNLINK turns into LINK. (c3, c6)
67. The done checkbox as Unicron's ink check, not Figma's indigo fill. (c3 Q5, review finding 6)
68. Share's shared state with no primary; a locked note keeps its top line and title; Quick Note lists every note under HERE ALREADY; the lock form's hint helper. (c6)
69. Sketch upright on a phone; More room and Full screen split; the adjust step's preview beside the photo; the image toolbar always on touch. (c5)

## Second pass

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Commit `e2e14f5` on `claude/keen-ritchie-q2hgb2`, not pushed._

**Finding (should-fix): ⌘K › New message / New event opened over "Discard changes?" — real, fixed at its cause.**
- Cause: `apps/web/src/App.tsx` create handlers did `setActive(x)` then `openComposer()` / `openEventEditor()` / `newNote()`. Only `setActive` passes through `guardPlaces`; the form-opening call is not a place change, so it ran at once. `newNote()` also made a note in the store before its (guarded) jump.
- Fix: each handler's whole body goes through `leaveThen` (mail, calendar, contacts, notes). Nothing opens and no note is made until DISCARD; KEEP EDITING leaves the pane as it was. No form-opening store action was changed, so opening the composer or event editor inside the same section (quick create, reply, Plan) behaves as before.
- Test: `contacts-leave-guard` (in CI's browser gate) now presses ⌘K › New message, New event and New note with typed changes and asserts: no form before the answer, KEEP EDITING keeps the writing, no form after, still in Contacts. Run against the old handlers it fails (the question is never reachable); with the fix it passes at desktop and phone, both themes.
- ADR-0115 gains one line.

**Checks:** `pnpm lint`, `pnpm --filter web typecheck`, `pnpm --filter web test` (19 pass), `pnpm build` (via shots), `pnpm --filter notes-relay test`, and the CI browser gate scenes (68 of 68). Rust untouched. Ratchet counts and look-alikes unchanged (no className, element or component added).

**Screenshots:** no screen's look changed (behaviour only), so no Sean PNG was replaced. The gate pictures are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gate2/` (e.g. `contacts-leave-guard-desktop-dark.png`, the question over the edit, checked by eye). No server left running (the shots runner serves and stops its own on a free port).
