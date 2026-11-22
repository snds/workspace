---
title: Vale — Figma screens, the code today, and the build plan (Unicron 2026-11)
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 24-vale]
---

# Vale — Figma screens, the code today, and the build plan

_By Claude Fable 5.2 · Claude Code (cloud), 2026-11-13. Discovery only: no source code changed, nothing committed, Figma read-only. Source decisions: [design-direction-2026-11.md](../design-direction-2026-11.md) ("the decision record", DR below). Sibling files: [rules.md](rules.md), [unicron-repo-map.md](unicron-repo-map.md)._

## Summary

- **The design.** The Vale page (`30:1993`) of Figma file `ibZp32eAXdv9lPID6AMSF7` holds **64 frames**: 32 in graphite (16 phone, 12 desktop, 4 states) and 32 stone copies. A script compared every stone copy with its graphite original node by node: same node count, names, geometry, text and opacity in all 32 pairs. Only the frame's mode differs (`vale / stone`).
- **The app.** Vale is one React web app (`apps/web`) that also runs inside the Tauri desktop shell and behind the gateway. It already has a phone layout (bottom tab bar with labels, a floating create button, stacked list then detail). There is no native mobile project in the repo yet.
- **The gap is mostly shell and look, not features.** Every section in the design exists in code (Mail, Calendar, Contacts, Notes, Settings, search, compose, editors, swipes). The product has far more than the design draws (10 mail lanes, a time-grid calendar, rich notes, 10 settings sections). The plan restyles and restructures; it must not drop features the design does not show.
- **What the design shows that the code has no data for:** unread and folder counts, Drafts / Sent / Spam folders, saved drafts, the "handled since 08:00" line, the parsed booking card, contact favorites and "since 2019", first and last name as two fields, and five settings (undo-send switch, notify-for, week numbers, week start, default alert). Each has a smallest honest version in [Screen-to-code map](#screen-to-code-map).
- **Vale is on the oldest Unicron** (`@unicron/ui` 0.16.0, `@unicron/tokens` 0.10.0; current is 0.24.0 / 0.16.0). The jump to current alone needs no code change that I could find, and is its own slice. The redesign needs a Unicron release that does not exist yet (themes, Carbon icons, about 16 new components).
- **Checks here.** Lint, build, the ratchet, the relay tests and every Rust CI step passed in this container. A plain `pnpm install --frozen-lockfile` does **not** work here: the proxy blocks `codeload.github.com`, which the lockfile uses for `@snds/dsa`. See [Verification commands](#verification-commands).

## Figma inventory

**Page:** `Vale` (`30:1993`). **Variable collection:** `Unicron / Theme`, modes `vale / graphite` and `vale / stone`. Each frame sets the mode; no node inside a frame sets one.

**Rows on the canvas**

| Row | y (graphite) | y (stone) | Frame size | Count per theme |
|---|---|---|---|---|
| Phone row | 400 | 4700 | 390 × 844 | 16 |
| Desktop row | 1500 | 5800 | 1440 × 1024 | 12 |
| State board | 2800 | 7100 | 390 × 844 | 4 |

Three text labels also sit on the page: `51:1822` and `53:2026` ("Vale // states // swipe, scrolled, quick create, loading") and `53:2025` ("Vale // Stone (light) // same screens, vale / stone mode"). Stone frames sit 4300 px below their graphite originals.

**Screenshots.** Saved under `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/vale/`. That folder is session scratch and will not outlive this cloud session; the Figma link for a frame is `https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=<id with - for :>`. Figma returns frames at their natural size (390 or 1440 wide), whatever `maxDimension` asks for. I looked at all 38 saved images.

| Node (graphite) | Frame name | x | Screenshot file | Stone node | Stone screenshot |
|---|---|---|---|---|---|
| `34:45` | Mobile / 01 Mail — Inbox | 100 | `mobile-01-mail-inbox.png` | `53:2027` | `mobile-01-mail-inbox-stone.png` |
| `34:123` | Mobile / 02 Mail — Message | 550 | `mobile-02-mail-message.png` | `53:2047` | not saved |
| `34:174` | Mobile / 03 Mail — Compose | 1000 | `mobile-03-mail-compose.png` | `53:2085` | not saved |
| `34:210` | Mobile / 04 Mail — Search | 1450 | `mobile-04-mail-search.png` | `53:2101` | not saved |
| `34:284` | Mobile / 05 Mail — Folders sheet | 1900 | `mobile-05-mail-folders-sheet.png` | `53:2122` | `mobile-05-mail-folders-sheet-stone.png` |
| `34:437` | Mobile / 06 Mail — Inbox zero | 2350 | `mobile-06-mail-inbox-zero.png` | `53:2156` | not saved |
| `34:490` | Mobile / 07 Mail — Sync error | 2800 | `mobile-07-mail-sync-error.png` | `53:2172` | not saved |
| `34:575` | Mobile / 08 Calendar — Day | 3250 | `mobile-08-calendar-day.png` | `53:2193` | not saved |
| `34:688` | Mobile / 09 Calendar — Event | 3700 | `mobile-09-calendar-event.png` | `53:2240` | not saved |
| `34:732` | Mobile / 10 Calendar — New event | 4150 | `mobile-10-calendar-new-event.png` | `53:2260` | not saved |
| `34:778` | Mobile / 11 Contacts — List | 4600 | `mobile-11-contacts-list.png` | `53:2275` | not saved |
| `34:1040` | Mobile / 12 Contacts — Person | 5050 | `mobile-12-contacts-person.png` | `53:2296` | not saved |
| `34:1100` | Mobile / 13 Contacts — Edit | 5500 | `mobile-13-contacts-edit.png` | `53:2319` | not saved |
| `34:1139` | Mobile / 14 Notes — List | 5950 | `mobile-14-notes-list.png` | `53:2332` | not saved |
| `34:1360` | Mobile / 15 Notes — Note | 6400 | `mobile-15-notes-note.png` | `53:2352` | not saved |
| `34:1400` | Mobile / 16 Settings | 6850 | `mobile-16-settings.png` | `53:2383` | not saved |
| `36:699` | Desktop / 01 Mail — Inbox + message | 100 | `desktop-01-mail-inbox-message.png` | `53:2398` | `desktop-01-mail-inbox-message-stone.png` |
| `36:882` | Desktop / 02 Mail — Compose | 1640 | `desktop-02-mail-compose.png` | `53:2465` | `desktop-02-mail-compose-stone.png` |
| `36:1099` | Desktop / 03 Mail — Search | 3180 | `desktop-03-mail-search.png` | `53:2546` | not saved |
| `36:1268` | Desktop / 04 Mail — Inbox zero | 4720 | `desktop-04-mail-inbox-zero.png` | `53:2599` | not saved |
| `36:1407` | Desktop / 05 Mail — Sync error | 6260 | `desktop-05-mail-sync-error.png` | `53:2636` | not saved |
| `36:1563` | Desktop / 06 Calendar — Week | 7800 | `desktop-06-calendar-week.png` | `53:2677` | `desktop-06-calendar-week-stone.png` |
| `36:1725` | Desktop / 07 Calendar — Event | 9340 | `desktop-07-calendar-event.png` | `53:2741` | not saved |
| `36:1864` | Desktop / 08 Calendar — New event | 10880 | `desktop-08-calendar-new-event.png` | `53:2785` | not saved |
| `36:1995` | Desktop / 09 Contacts — List + person | 12420 | `desktop-09-contacts-list-person.png` | `53:2826` | not saved |
| `36:2328` | Desktop / 10 Contacts — Edit | 13960 | `desktop-10-contacts-edit.png` | `53:2873` | not saved |
| `36:2571` | Desktop / 11 Notes — List + note | 15500 | `desktop-11-notes-list-note.png` | `53:2914` | not saved |
| `36:2839` | Desktop / 12 Settings | 17040 | `desktop-12-settings.png` | `53:2967` | not saved |
| `51:1823` | States / 01 Swipe actions | 100 | `states-01-swipe-actions.png` | `53:3003` | `states-01-swipe-actions-stone.png` |
| `51:1914` | States / 02 Scrolled — dock minimized | 550 | `states-02-scrolled-dock-minimized.png` | `53:3026` | not saved |
| `51:1993` | States / 03 Quick create | 1000 | `states-03-quick-create.png` | `53:3044` | not saved |
| `51:2094` | States / 04 Loading | 1450 | `states-04-loading.png` | `53:3068` | not saved |

Every frame name starts with `Vale / `. Stone frame names add ` / stone`. Six stone screenshots were saved (3 phone, 3 desktop).

**Stone check.** Same structure, mode `vale / stone`. Beyond the script comparison, I looked at the six stone images. What changes is only what the variables carry: a pale blue-grey ground, dark ink, the selected row and active tab in a pale indigo wash (`primary/soft`), and the same indigo fill on the create button. One thing to carry into code: the scrim over a stone screen reads as a mid grey veil (phone sheet) and a heavy grey (desktop dialog). The DR says stone scrim alpha was moved to 0.64 and is still being tuned, so read scrim alpha from the token, never hard-code it.

**Current app, for contrast.** Four screenshots of the app as it is today (demo data, 390 × 844 and 1440 × 900, light and dark) are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/vale-current/`.

## Screens

### Shared parts

These repeat on most frames, so they are described once.

**Phone top row** (y 52, height 48, 16 px side margins)
- Left: `App Lockup [Show name=true]` (120 × 48): a filled indigo square with "V", then "VALE" in mono caps.
- Right: `Float Button [Kind=Neutral, Size=L]` (48 × 48) with `Icon/user--avatar`. It leads to Settings (frame 16 has a back arrow, so Settings is pushed, not a tab).
- Detail and form screens replace the lockup with a back or close Float Button and put actions on the right.

**Phone header block** (list screens)
- Overline in mono caps with `//` (y 116): "INBOX // 012 UNREAD".
- Large title (y 136, 48 px): "Today". On Mail it has a mono date beside it: "THU 11.12".
- Content starts at y 200 and runs full bleed under the bottom row.

**Phone bottom row** (y 760, height 48)
- Left: `Float Button [Neutral, L]` with `Icon/search` (x 16–64).
- Middle: `Tab Bar [Show tab 4=true]` (x 72–318, 246 wide, 4 px padding and gap) holding four `Dock Tab [Show label=false]`: `email`, `calendar`, `user--multiple`, `notebook`. The active tab has a soft fill. No labels.
- Right: `Float Button [Kind=Primary, Size=L]` (x 326–374), the section's create action. Icon `edit` on Mail, `add` on Calendar, Contacts and Notes.
- Fills: `surface/raised` with a `line/rule` stroke; the create button is `primary/fill`.

**Scroll edge** (group `Scroll edge`, y 640–844, 204 tall): a rectangle filled with `surface/ground` behind a linear-gradient mask, so content fades into the ground under the bottom row. No blur.

**Desktop shell** (1440 × 1024, 48 px outer margin)
- **Sidebar** (x 48, width 204):
  - `App Lockup` at the top (y 16).
  - A full-width `Button [Kind=Primary, Size=M, Show icon=true]` (204 × 40, y 80): the section's create action. Label and icon change by section: "COMPOSE" (`edit`), "NEW EVENT", "NEW CONTACT", "NEW NOTE" (`add`). On Settings it stays "COMPOSE".
  - Group "APPS // 04": four `Nav Item [Show icon=true]` (204 × 36): Mail `012`, Calendar `003`, Contacts, Notes.
  - A second group that depends on the section (see each screen): mail folders and accounts, calendars, contact groups, note folders. Settings has none.
  - `Nav Item` "Settings" (`Icon/settings`) pinned to the bottom (y 952).
- **Top line** (y 28): a mono breadcrumb on the left ("MAIL // INBOX") and a mono status on the right ("SYNCED // 09:16"), over a hairline at y 63 (x 276–1392).
- **Content:** list column x 276–708 (432 wide), a vertical hairline at x 720, detail column x 744–1392 (648 wide).
- **Active state.** The section group's item is the active one (soft fill). On Mail the active item is "Inbox" under folders, and "Mail" under Apps is not marked. On Contacts, "Contacts" under Apps is marked and no group is. On Calendar, "Personal" is marked. The frames are not consistent about which level shows the current place; see [Risks and open questions](#risks-and-open-questions).

**Tokens seen bound on Vale frames:** `surface/ground`, `surface/raised`, `surface/scrim`, `line/rule`, `text/body`, `text/secondary`, `text/label`, `primary/fill`, `primary/soft`, `secondary/live` (the summary's left edge), and the `critical/*` set (banner, error field).

### Phone

#### Mobile / 01 Mail — Inbox (`34:45`)
- **Purpose:** the mail list; the app's home.
- **Regions:** top row, header block ("INBOX // 012 UNREAD", "Today", "THU 11.12"), list, scroll edge, bottom row (Mail tab active, create = `edit`).
- **Components:** 5 × `List Row [Layout=Message, Meta style=Label, Show index=true]`, two with `Unread=true`. Row heights are 120 (two-line preview) and 100.
- **Row anatomy:** sender (a small filled square before the name marks unread), mono time on the right ("09:14", "WED", "TUE"), subject, then a muted preview. No avatar, star or attachment icon is drawn.
- **Content:** Mira Chen "Cabin for the 20th, confirmed"; Ledger Bank; Theo Park "Re: Saturday carpool"; Figma; Calendar "Dentist moved to 4:30 PM".
- **Implied:** tap a row → 02. Search button → 04. Create → 03. Long-press create → States 03. Profile → 16. Something opens 05 (not drawn; see open questions).

#### Mobile / 02 Mail — Message (`34:123`)
- **Purpose:** read one message and reply.
- **Regions:** top row with back (`arrow--left`) on the left and two Float Buttons on the right (`archive`, `overflow-menu--horizontal`); a three-column meta block; title; summary; body; reply field. No tab bar.
- **Meta block (drawn raw, no component):** mono labels over values: FROM "Mira Chen", RECEIVED "09:14", ATTACHED "01".
- **Title:** "Cabin for the 20th, confirmed" (32 / 36).
- **Summary (drawn raw):** a 2 px `secondary/live` (teal) left edge, overline "SUMMARY // 03 POINTS" in teal, then three lines.
- **Body:** plain paragraphs. An attachment chip is partly visible under the scroll edge.
- **Bottom:** `Composer` (full width, 48 tall) with placeholder "Reply to Mira" and a primary send button (`send--alt`).
- **Implied:** back → list. Archive acts and returns. Overflow opens a menu (not drawn). Typing in the composer replies in place.

#### Mobile / 03 Mail — Compose (`34:174`)
- **Purpose:** write a new message, full screen.
- **Top row:** close (`close`), centered title "New message" (18 / 28), primary Float Button `send--alt`.
- **Fields:** `Field Row [Size=Stacked, Show action=false]` FROM "Personal"; `Text Field [State=Default]` TO "Theo Park <theo.park@hey.com>"; `Text Field [State=Focus]` SUBJECT "Board games for the cabin"; then free body text with no box.
- **Bottom left:** `Float Button [Neutral]` with `attachment`.
- **Implied:** send returns to the list (with undo in the status strip, per DR §5). Close asks about the draft (not drawn).

#### Mobile / 04 Mail — Search (`34:210`)
- **Purpose:** search mail.
- **Regions:** back button; label "SEARCH MAIL"; `Text Field [State=Focus]` holding "cabin"; chips; a section header; results; bottom row.
- **Components:** `Filter Chip [State=Active]` "ALL 03", `Filter Chip [Default]` "FROM" and "HAS ATTACHMENT"; `Section Header [Show count=true]` "RESULTS // NEWEST FIRST 03"; 3 × `List Row [Message]`.
- **Bottom row:** the search Float Button is drawn **primary** (it is the active place). The Mail tab is still marked and the create button is also primary, so two primary fills sit in the row. The test plan accepts search screens as an exception.
- **Implied:** search button on any list → this screen for that section; tap a result → 02.

#### Mobile / 05 Mail — Folders sheet (`34:284`)
- **Purpose:** switch folder and account.
- **Regions:** frame 01 under a `surface/scrim` rectangle at 50%; a bottom sheet from y 348 (496 tall, about 59% of the screen), `surface/raised`, with a grab handle.
- **Components:** `Sheet Header` (overline "MAIL // PERSONAL", title "Folders", a close Float Button); six `Nav Item [Show icon=true]` rows: Inbox `012` (active), Starred `004`, Drafts `002`, Sent, Archive, Spam `003`; `Section Header` "ACCOUNTS 02"; two Nav Items: Personal `012` (active), Work `031`.
- **Implied:** pick a folder or account → sheet closes and the list changes.

#### Mobile / 06 Mail — Inbox zero (`34:437`)
- **Purpose:** the empty inbox.
- **Components:** `Empty State [Show action=true]` with overline "INBOX ZERO // 11:42", headline "Nothing left today.", body "Five messages handled since 08:00. Snoozed mail comes back at 8:00 AM tomorrow.", and `Button [Kind=Secondary, Size=M]` "OPEN ARCHIVE". The header overline reads "INBOX // 000 UNREAD". No illustration.

#### Mobile / 07 Mail — Sync error (`34:490`)
- **Purpose:** one account stopped syncing; the rest still works.
- **Components:** `Banner [Tone=Critical, Show action=true]` under the title: `warning--alt` icon, "Work account stopped syncing", "Google refused the sign-in at 09:16. Work mail after that time is missing.", and `Button [Secondary, Size=S]` "SIGN IN". The list continues below.
- **Implied:** Sign in opens the provider's sign-in. This is an approval, so it is a button, never a swipe (DR §6).

#### Mobile / 08 Calendar — Day (`34:575`)
- **Purpose:** today and what is next.
- **Header:** "CALENDAR // NOVEMBER 2026", title "Thursday", mono "11.12".
- **Week strip (drawn raw):** M T W T F S S over 09–15; the selected day (T 12) is a `primary/fill` block.
- **Lists:** `Section Header` "TODAY // THURSDAY 03" with three `Calendar Event [Show place=true]` cards: "10:00 – 10:30 Unicron design review / Video call"; `Tone=Primary` "13:00 – 13:20 Call Pine Hollow about late check-in / Next // in 1 h 18 min"; "19:00 – 21:00 Board game night / Home". Then `Section Header` "COMING UP 02" with "WED 11.18 // 16:30 – 17:15 Dentist / Sierra Dental, Roseville".
- **Bottom row:** Calendar tab active; create = `add`.
- **Implied:** tap a day in the strip → that day. Tap an event → 09. Create → 10.

#### Mobile / 09 Calendar — Event (`34:688`)
- **Purpose:** one event's details.
- **Top row:** back; right: `edit`, `trash-can`.
- **Body:** overline "EVENT // WED 11.18", title "Dentist"; four `Field Row [Size=Stacked]`: WHEN "16:30 – 17:15", WHERE "Sierra Dental, Roseville" with action "MAP", ALERT "30 min before", CALENDAR "Personal"; then NOTES with body text.
- **Bottom left:** `Float Button [Neutral]` with `location` (open the place in maps).
- **Implied:** edit → 10 prefilled. Delete asks first (not drawn).

#### Mobile / 10 Calendar — New event (`34:732`)
- **Purpose:** create or edit an event, full screen.
- **Top row:** close, title "New event", primary Float Button `checkmark`.
- **Fields:** `Text Field [Focus]` TITLE "Cabin trip"; `Toggle Row [Show description=true]` "All day / Shows across the top of each day." with `Toggle [State=On]`; `Text Field` STARTS "Fri 11.20", ENDS "Sun 11.22", LOCATION "Pine Hollow Cabins"; `Text Field [Show helper=true]` INVITE "Mira Chen, Theo Park" with helper "Both get an invite from Personal."

#### Mobile / 11 Contacts — List (`34:778`)
- **Header:** "CONTACTS // 148", title "People".
- **Components:** `Section Header` "FAVORITES 02" and "A – P 146"; 5 × `List Row [Layout=Inline, Meta style=Plain, Show index=false]` (92 tall): a name (18 px), a mono email below, and a mono tag on the right: Mira Chen FAVORITE, Theo Park FAVORITE, Ana Ruiz WORK, Ben Okafor WORK, Pine Hollow Cabins BUSINESS.
- **Bottom row:** Contacts tab active; create = `add`.

#### Mobile / 12 Contacts — Person (`34:1040`)
- **Top row:** back; right: `edit`.
- **Head:** `Initial Tile [Size=L]` "MC", name "Mira Chen", mono "Favorite // since 2019".
- **Fields:** `Field Row [Stacked, Show action=true]` EMAIL with "COPY", PHONE "+1 916 555 0187" with "CALL"; `Field Row` BIRTHDAY "Mar 04".
- **Recent mail:** `Section Header` "RECENT MAIL 02" and two `List Row [Message]`.
- **Bottom left:** two Float Buttons: `email` (write to them) and `chat` (message them).

#### Mobile / 13 Contacts — Edit (`34:1100`)
- **Top row:** close, "Edit contact", primary `checkmark`.
- **Fields:** `Text Field` FIRST NAME, LAST NAME, EMAIL, BIRTHDAY; `Text Field [State=Error, Show helper=true]` PHONE "916 555 018" with a red label, a red border and "Phone numbers need 10 digits."
- **This is the design's form-error example.**

#### Mobile / 14 Notes — List (`34:1139`)
- **Header:** "NOTES // 024", title "Notes".
- **Components:** `Section Header` "PINNED 01" and "RECENT 23"; 4 × `List Row [Inline, Plain]`: "Cabin packing list" (tag PINNED, "Edited 08:40 // 6 items"), "Board games to bring", "Questions for the dentist", "Holiday cards 2026" ("Edited NOV 02 // 31 names").
- **Bottom row:** Notes tab active; create = `add`.

#### Mobile / 15 Notes — Note (`34:1360`)
- **Top row:** back; right: overflow.
- **Body (drawn raw, no component):** overline "NOTE // EDITED 08:40", title "Cabin packing list", six checklist rows with a hairline under each. Done rows have a filled indigo square and struck-through muted text.
- **Bottom right:** primary Float Button `add` (add an item). No tab bar.

#### Mobile / 16 Settings (`34:1400`)
- **Top row:** back, centered "Settings".
- **Body:** `Section Header [count]` "ACCOUNTS 02"; `Field Row [Stacked, action]` PERSONAL "Fastmail" → "MANAGE", WORK "Google // sign-in needed" → "SIGN IN"; `Section Header` "MAIL"; `Toggle Row` "Summaries / Short summary above long messages." (on), "Undo send / 10 seconds to take a message back." (on); `Field Row` NOTIFY FOR "People I know" → "CHANGE"; `Section Header` "CALENDAR"; `Toggle Row` "Week numbers / Shows ISO week in the day header." (off).
- The phone frame stops there. The desktop frame has more (below).

### Desktop

#### Desktop / 01 Mail — Inbox + message (`36:699`)
- **Sidebar group:** "MAIL // FOLDERS": Inbox `012` (active), Starred `004`, Drafts `002`, Sent, Archive. Then "ACCOUNTS // 02": Personal `012`, Work `031`. (No Spam here; the phone sheet has it.)
- **Top line:** "MAIL // INBOX" · "SYNCED // 09:16".
- **List column:** header block as on the phone; 5 × `List Row [Message]`, the first `State=Selected` (a `primary/soft` fill and a 2 px primary left edge).
- **Detail column:** the meta block, title, summary, body, an attachment chip (drawn raw: a small primary tag "PDF", "Pine Hollow booking.pdf", "84 KB"), and `Composer` "Reply to Mira" pinned at the bottom (y 928).
- **Implied:** click a row → detail beside it. No toolbar is drawn above the message (no archive, star or snooze buttons on desktop).

#### Desktop / 02 Mail — Compose (`36:882`)
- **Purpose:** new message as a dialog.
- **Regions:** frame 01 under a 60% scrim; a 720 × 432 dialog at (360, 300), `surface/raised`.
- **Dialog:** overline "NEW MESSAGE // PERSONAL", title "Board games for the cabin" (the subject as you type it), `Float Button [Neutral, Size=M]` close; three `Text Field`: TO, SUBJECT, MESSAGE (`State=Focus`, 84 tall, two lines); footer right: `Button [Secondary]` "SAVE DRAFT", `Button [Primary, icon]` "SEND".
- **Conflict with a rule:** [rules.md](rules.md) §8 says a multi-line message field is 6 lines minimum (144 px). This frame draws 2 lines. Build to the rule.

#### Desktop / 03 Mail — Search (`36:1099`)
- **Top line:** "MAIL // SEARCH" · "03 RESULTS". The sidebar still marks Inbox as active (the rules say to clear the active item on a place that is not a nav item).
- **List column:** "SEARCH MAIL", `Text Field [Focus]` "cabin", the three Filter Chips, three results with the second selected.
- **Detail column:** a parsed booking, not a plain message: meta block FROM "Pine Hollow Cabins", RECEIVED "WED 11.11", BOOKING "PH-20817"; title "Booking confirmation PH-20817"; four `Field Row [Size=Default]`: STAY "Fri 11.20 – Sun 11.22 // 2 nights", CABIN, CHECK-IN "After 15:00" with action "ADD TO CALENDAR", TOTAL "$412.00 // paid".

#### Desktop / 04 Mail — Inbox zero (`36:1268`)
- **List column:** `Empty State` as on the phone.
- **Detail column:** `Section Header` "SNOOZED // BACK AT 08:00 02" and two `List Row`.
- **Inconsistency in the frame:** the header says "000 UNREAD" while the sidebar still says Inbox `012`.

#### Desktop / 05 Mail — Sync error (`36:1407`)
- **Top line status:** "WORK // NOT SYNCING SINCE 09:16".
- **Banner:** `Banner [Critical]` spans both columns (x 276–1392) above the content, with "SIGN IN".
- **Sidebar:** the Work account row swaps its icon for `warning--alt` and its count for "!".
- **Detail column:** a red overline "WORK // LAST SYNCED 09:16" and "Personal mail is up to date. Work mail stops at 09:16. Messages you send from Work wait in the outbox until you sign in."

#### Desktop / 06 Calendar — Week (`36:1563`)
- **Sidebar group:** "CALENDARS // 03": Personal (active), Work, US holidays.
- **Top line:** "CALENDAR // WEEK 46" · "NOV 09 – NOV 15".
- **Header:** "CALENDAR // NOVEMBER 2026", title "Week 46"; right: Filter Chips DAY, WEEK (active), MONTH.
- **Body:** seven day columns, each a mono day name over a large date. Today (THU 12) is a `primary/fill` block. Under each day, `Calendar Event` cards stacked in time order (not a time grid): Warpcore planning, Lunch with Ben, Veterans Day ("All day"), Unicron design review, Call Pine Hollow (`Tone=Primary`), Board game night, Pick up board games, Soccer carpool. Sunday reads "Nothing planned".

#### Desktop / 07 Calendar — Event (`36:1725`)
- **Top line:** "CALENDAR // UPCOMING" · "WED 11.18".
- **List column:** "UPCOMING // 14 DAYS", title "Coming up"; four `Calendar Event` cards with date in the mono line; "Dentist" is `Tone=Primary` (selected).
- **Detail column:** "EVENT // WED 11.18", title "Dentist", four `Field Row [Default]` (WHEN, WHERE + "MAP", ALERT, CALENDAR), NOTES, then `Button [Secondary, icon]` "EDIT" and "DELETE".

#### Desktop / 08 Calendar — New event (`36:1864`)
- **Dialog:** 640 wide at x 400 over a 60% scrim. Overline "NEW EVENT // PERSONAL", title "Cabin trip", close. TITLE (focus), the All-day Toggle Row, STARTS and ENDS side by side, LOCATION, INVITE with helper. Footer: "CANCEL" (secondary), "SAVE EVENT" (primary, `checkmark`).

#### Desktop / 09 Contacts — List + person (`36:1995`)
- **Sidebar group:** "GROUPS // 03": Favorites `002`, Work `031`, Family `006`. "Contacts" under Apps is the active item.
- **Top line:** "CONTACTS // ALL" · "148 PEOPLE".
- **List column:** as phone 11, first row selected.
- **Detail column:** as phone 12, with `Field Row [Size=Default]` (label left, value middle, action right).

#### Desktop / 10 Contacts — Edit (`36:2328`)
- **Top line:** "CONTACTS // MIRA CHEN // EDIT" · "UNSAVED CHANGES".
- **Detail column:** editing happens **in the pane**, not in a dialog: "EDIT CONTACT", "Mira Chen", FIRST NAME and LAST NAME side by side, EMAIL, PHONE in error, BIRTHDAY, then "CANCEL" and "SAVE" (primary, `checkmark`).

#### Desktop / 11 Notes — List + note (`36:2571`)
- **Sidebar group:** "FOLDERS // 02": Pinned `001`, All notes `024` (active).
- **Top line:** "NOTES // ALL NOTES" · "EDITED 08:40".
- **List and detail:** as phone 14 and 15. The note title is the large display size. No add-item button is drawn on desktop.

#### Desktop / 12 Settings (`36:2839`)
- **Sidebar:** "Settings" is the active item; the create button still reads "COMPOSE".
- **Top line:** "SETTINGS" · "VALE 2.4".
- **Header:** "SETTINGS // PERSONAL + WORK", title "Settings".
- **Body, two columns, one page, no section list:**
  - Left: ACCOUNTS 02 (PERSONAL Fastmail → MANAGE; WORK Google // sign-in needed → SIGN IN). MAIL (Summaries on, Undo send on, NOTIFY FOR People I know → CHANGE).
  - Right: CALENDAR (Week numbers off; WEEK STARTS Monday → CHANGE; DEFAULT ALERT 30 min before → CHANGE). APPEARANCE (THEME Graphite → CHANGE; Toggle Row "Follow system / Switches to Stone in daylight." on).

### State board

#### States / 01 Swipe actions (`51:1823`)
- **Shows:** a scrolled inbox with two rows mid-swipe.
- **Trailing (swipe left), row 1:** the row is shifted 240 px left and three `Swipe Action` tiles (80 × 101 each) show: FLAG (`flag`, `Tone=Neutral`), SNOOZE (`time`, Neutral), ARCHIVE (`archive`, `Tone=Primary`, outermost).
- **Leading (swipe right), row 3:** the row is shifted 80 px right and one `Swipe Action [Tone=Primary]` READ (`view`) shows.
- Neutral tiles are `surface/raised` with a hairline; primary tiles are `primary/fill`. Each has an icon over a mono caps label.

#### States / 02 Scrolled — dock minimized (`51:1914`)
- **Top row:** `App Lockup [Show name=false]` (mark only), a small centered title "Inbox" (18 / 28), the profile button, and a hairline at y 111. The large title and overline are gone.
- **Bottom row:** search; `Tab Bar [Show tab 4=false]` shrunk to 48 wide showing only the active Mail tab; an `Accessory [Tone=Neutral, Show action=false]` (190 wide) with two lines, "INBOX // 012 UNREAD" over "Cabin for the 20th"; then the create button.
- Rows here use `List Row [Show index=false]` with a one-line preview (100 tall).

#### States / 03 Quick create (`51:1993`)
- **Shows:** the inbox under a 32% scrim; the create button is now `close` (still primary); above it, right-aligned, a 240 × 196 raised menu.
- **Menu:** mono label "CREATE // LONG PRESS" and four `Nav Item [Show icon=true]`: New message (`edit`), New event (`calendar`), New contact (`user--multiple`), New note (`notebook`).

#### States / 04 Loading (`51:2094`)
- **List:** five skeleton rows (76 tall, a hairline under each), each two 12 px bars in `surface/raised` with a 10 px gap. [rules.md](rules.md) §8.7 says the skeleton gap is 20 px after test run 03; the frame still draws 10. Build to the rule.
- **Status strip:** a full-width `Accessory` (x 16–374, y 704) **above** the bottom row: "SYNCING // PERSONAL + WORK" over "Checking 2 accounts". Two stacked bars is the stated limit.

## Navigation model and flows

**Sections.** Four: Mail, Calendar, Contacts, Notes. Settings is a fifth place that is not a tab.

| Part | Phone | Desktop |
|---|---|---|
| Sections | Icon-only tab bar in the bottom row | "APPS // 04" in the sidebar, with counts on Mail and Calendar |
| Second level | Folders sheet (mail folders + accounts). Nothing drawn for calendars, groups or note folders | A sidebar group per section: mail folders + accounts, calendars, groups, note folders |
| Create | Primary Float Button, bottom right. Long-press or swipe up opens quick create (all four kinds) | Full-width primary button at the top of the sidebar, labeled for the section |
| Search | Float Button, bottom left, opens a search screen for the section | A search state of the list column ("MAIL // SEARCH"). No search entry point is drawn in the desktop shell |
| Settings | Profile button, top right, pushes Settings | "Settings" at the bottom of the sidebar |
| Account switch | In the folders sheet. DR §6 also says "swipe the top switcher sideways to change account" | "ACCOUNTS" group in the sidebar (Mail only) |
| Status strip | `Accessory` above the tab bar; joins the bottom row when scrolled | Top-right mono line ("SYNCED // 09:16"); banners for errors |

**Status strip uses for Vale** (DR §5, rules §6): syncing ("Checking 2 accounts"), undo send, a sign-in request, and when scrolled, the place and a one-line context. Swipe up on it opens its sheet. A needs-you strip cannot be swiped away. No Vale frame draws a `Needs You` strip.

**Row swipes** (DR §6, States 01)
- Left reveals FLAG, SNOOZE, **ARCHIVE**. A full swipe runs Archive.
- Right runs READ (one action).
- Safety rules: approvals never run on a swipe (sign-in is a button); a full swipe only runs something reversible (archive has undo today); a leading swipe starts clear of the system back edge.

**Chrome gestures** (DR §6): slide along the tab bar to scrub sections; scrolling shrinks the bar to the active tab; swipe up on search for app-wide search; pull down to refresh.

**Flows**

1. **Read and reply.** Inbox (01) → tap row → Message (02) → type in "Reply to …" → send → back to Inbox with undo in the status strip. Desktop: click row → detail beside the list (D01) → reply in the pinned composer.
2. **Triage.** Inbox → swipe left → Flag, Snooze or Archive; full swipe archives. Swipe right → read. From Message: archive button → back to the list.
3. **Compose.** Create button (or quick create → New message) → Compose (03, full screen; desktop D02, dialog) → Send, or close (and on desktop "Save draft").
4. **Search.** Search button → Search (04) → type → filter chips → tap result → Message. Desktop: results in the list column, the result beside them (D03).
5. **Change folder or account.** Phone: open the Folders sheet (05) → pick → sheet closes. Desktop: click in the sidebar.
6. **Recover a stopped account.** Banner (07, D05) → "Sign in" → the provider's sign-in → banner clears. Also Settings → Accounts → "Sign in".
7. **Inbox zero.** Empty inbox (06, D04) → "Open archive" → the Archive folder.
8. **Calendar.** Calendar tab → Day (08) → tap event → Event (09) → edit → New event form prefilled (10) → save. Create → New event (10; desktop D08, dialog) → save. Desktop adds Week (D06) with Day / Week / Month chips and an upcoming list with detail (D07).
9. **Contacts.** People (11) → tap → Person (12) → Copy, Call, write mail, or open a recent message. Edit → form (13; desktop edits in the pane, D10) → save, with inline errors.
10. **Notes.** Notes (14) → tap → Note (15) → check items, add an item. Create → a new note.
11. **Settings.** Profile button (phone) or sidebar (desktop) → Settings (16, D12) → change a row in place.
12. **Quick create.** Long-press create (States 03) → pick a kind → that section's create form.

## Code today

### Repo and what the redesign touches

Repo `/home/user/Vale` (GitHub `snds/Vale`, formerly `snds/Mailbird`). `main` is at `c6f1d92` (PR #78); the baton's Live handoff still says `e1a70af`, so it is four merges behind (#74–#78: ADR-0076 to 0078, updates). The repo has **no `AGENTS.md` or `CLAUDE.md`**; its rules are in `README.md`, `docs/` and the vault baton.

| Part | Path | Touched by the redesign? |
|---|---|---|
| Web app (all UI) | `apps/web` (React 19, Vite 8, Tailwind v4) | **Yes. All of the work is here.** |
| Desktop shell | `apps/web/src-tauri` (crate `vale-shell`, Tauri 2) | No code. It loads the same web build. `tauri.conf.json` window colors may need the new ground color |
| Gateway | `apps/gateway` (crate `vale-gateway`) | No. It serves the same web build |
| Core | `crates/core` (`pim-core`), `crates/app` (`pim-app`) | Only if the missing data is added (counts, folders, prefs). See slice 11 |
| Relays, test servers | `tools/notes-relay`, `tools/push-relay`, `tools/test-mail-servers` | No |
| Menu-bar mini calendar | `apps/web/src/features/calendar/mini-calendar.tsx` (the app loaded with `?mini`) | Restyle only; not in the design |
| Public booking page | `apps/web/src/features/booking/page.tsx` (`/book/<token>`) | Restyle only; not in the design |

**Mobile.** There is no native mobile project: `apps/web/src-tauri/gen/` does not exist, and the device spike (`docs/mobile-spike.md`) has not been run. There is no PWA manifest or service worker either (`apps/web/public` holds only `favicon.svg`), although the README says "PWA for the web". Today "mobile" means the same web app at a narrow width. The phone design is therefore built as the responsive web layout, and must keep the safe-area and keyboard handling already in `index.css` and `src/lib/keyboard-inset.ts` so a later Tauri mobile build inherits it.

### Framework, routing, state, styling

- **No router.** `src/App.tsx` picks the view from a Zustand store (`src/app/ui-store.ts`, `useUi`): `vertical` (mail, calendar, contacts, notes), `settings` (a section, `"index"`, or null), `composer`, `eventEditor`, `contactEditor`, `paletteOpen`, `mailTab`, `mailSearch`, and more. Two URL shapes are read by hand: `?mini` and `/book/<token>`.
- **Data.** One `CoreClient` (`src/core/client.ts`) over Tauri IPC, over HTTP to a gateway, or over an in-memory demo (`src/core/demo*.ts`) in a plain browser. TanStack Query caches; core events invalidate.
- **Styling.** Tailwind v4 utility classes on Unicron components. `src/index.css` imports `@unicron/ui/styles` then `src/styles/app-extension.css` (162 lines, 96 custom properties: panes, one hue per area, unread, list row, composer, notes, calendar, sketch).
- **Breakpoints.** Tailwind `md` (768 px) is the phone/tablet line (61 uses), `sm` 35 uses, `lg` 1. `useIsTabletUp()` in `src/hooks/use-media-query.ts` is the JS twin.

### Unicron in Vale today

- **Versions:** `@unicron/ui` 0.16.0 and `@unicron/tokens` 0.10.0, as GitHub release tarballs. Two URLs set them: `apps/web/package.json` and the `overrides` entry in `pnpm-workspace.yaml` (ADR-0052).
- **Stylesheet:** `@import "@unicron/ui/styles"` in `src/index.css`.
- **Components:** 96 files import from `@unicron/ui`, 89 distinct names. Most used: `Icon` (74 files), `Button` (69), the `Dialog` family (20), `NativeSelect` (15), `IconButton` (15), `Input` (13), `Switch` (12), `Field` (12), `Item` (11), `DialogActions` (11), `DropdownMenu` (10), `Sheet` (8), `AdaptiveSheetContent` (5), `Empty` (5), `Tabs` (1), `CommandDialog` (1). The full list is in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-unicron-imports.txt`.
- **Icons:** Material Symbols by ligature name, 123 distinct `<Icon name="…">` values. The shell animates the icon's fill and weight axes for the active tab (`--c-nav-icon-*`).
- **Tier-1 tokens used directly:** 34 `--g-*` names (neutral, blue, coral, green, amber ramps, hues, duration, ease). All 34 still exist in tokens 0.16.
- **Theme switching:** `next-themes` in `App.tsx` (`attribute="class"`, `defaultTheme="system"`), so `.dark` on `<html>`. The only switch in the UI is a command-menu item (`features/command-palette.tsx` line 149). Settings has no appearance section. `index.html` hard-codes two `theme-color` values.
- **No app theme axis.** There is no `data-theme`; "primary" is near-black; each area has its own accent hue (`--vertical-mail` blue, `-calendar` coral, `-contacts` green, `-notes` amber; 41 class uses).

### Screens and the file behind each

| Screen today | File |
|---|---|
| Shell: nav rail (desktop, collapsible), tab bar with labels (phone), floating "new" button | `src/app/shell.tsx`, `src/app/verticals.ts` |
| List + detail frame, pane header | `src/components/master-detail.tsx` |
| Row, search field | `src/components/list-row.tsx`, `src/components/virtual-list.tsx` |
| Editor frame (dialog from tablet up, full-screen sheet on phone) | `src/components/editor-frame.tsx` |
| Mail list: account select, search field, 10 lane tabs, category chips, splits, bundle row, skeleton, empty | `src/features/mail/index.tsx`, `lanes.ts`, `splits.tsx` |
| Row swipes | `src/features/mail/swipe-row.tsx`, `vocabulary.ts`, `actions.ts` |
| Conversation: toolbar, messages, HTML body, attachments, invite card, AI summary, sender panel | `src/features/mail/conversation-view.tsx`, `html-body.tsx`, `ai-assist.tsx`, `sender-profile.tsx` |
| Composer (dialog / full-screen sheet), rich editor, recipients, send later, undo | `src/features/mail/composer.tsx`, `rich-editor.tsx`, `recipient-input.tsx`, `send-later.tsx` |
| Calendar: agenda, day, week (time grid), month; calendars sheet; quick add | `src/features/calendar/index.tsx`, `agenda.tsx`, `time-grid.tsx`, `month-grid.tsx` |
| Event detail, event editor | `src/features/calendar/event-detail.tsx`, `event-editor.tsx` |
| Contacts list (A–Z sections, labels, smart groups), detail, editor | `src/features/contacts/index.tsx`, `contact-detail.tsx`, `contact-editor.tsx`, `smart-groups.tsx` |
| Notes list (rows, cards, map), note, editor | `src/features/notes/index.tsx`, `note-detail.tsx`, `note-editor.tsx`, `note-folders.tsx` |
| Settings page: 10 sections in a list + detail (ADR-0075) | `src/features/settings/index.tsx` plus `features/accounts.tsx`, `advanced-mail.tsx`, `writing-settings.tsx`, `ai-settings.tsx`, `grammar.tsx`, `meeting-settings.tsx`, `menu-bar-settings.tsx`, `push-settings.tsx`, `screener-settings.tsx`, `team-members.tsx`, `gateway-updates.tsx`, `updates/about-section.tsx` |
| Command menu (⌘K), shortcuts list (`?`) | `src/features/command-palette.tsx`, `keyboard-shortcuts.tsx` |
| Quick note sheet, team conversations, gateway sign-in | `src/features/notes/quick-note.tsx`, `src/features/team/*`, `src/features/gateway-sign-in.tsx` |

### The shell today

- **Desktop (≥ 768 px):** a left rail (`NavRail`) that toggles between icons only (4.5 rem) and icons with labels (11 rem); the four areas; Settings at the bottom. A floating "Compose"-style button sits at the content's bottom right. `MasterDetail` puts a 22 rem list beside the detail.
- **Phone (< 768 px):** a fixed bottom `TabBar` with icons and labels on a blurred bar; the same floating button above it; `MasterDetail` shows one pane at a time with a Back button. Settings is reached from a button in Mail's header only.
- **Sheets on phone:** bottom sheets through Unicron's `AdaptiveSheetContent` (Sean's 2026-10-15 rule in the baton); the composer and editors are full-screen sheets.

### Local components the new Unicron will replace

| Local today | Where | Replaced by |
|---|---|---|
| `NavItem`, `NavRail`, `TabBar`, `Fab`, `RailTip` | `src/app/shell.tsx` | Nav Item, Tab Bar + Dock Tab, Float Button, App Lockup |
| `ListRow`, `SearchField` | `src/components/list-row.tsx` | List Row (Message / Inline), Text Field |
| `SwipeRow`, `Reveal` | `src/features/mail/swipe-row.tsx` | Swipe Action (keep Vale's action mapping) |
| `PaneHeader`, the empty pane | `src/components/master-detail.tsx` | header block (overline + title), Empty State |
| `EditorHeader` | `src/components/editor-frame.tsx` | Sheet Header (phone), the dialog header (desktop) |
| `SectionHeader` (settings) | `src/features/settings/section-header.tsx` | Section Header |
| `ListSkeleton` | `src/features/mail/index.tsx` | a skeleton row |
| `.event-chip`, `.event-dot`, `.travel-band` | `src/index.css` | Calendar Event (if it lands in Unicron) |
| The sync-problem lines | `src/features/accounts.tsx`, `src/features/calendar/index.tsx` | Banner |
| The About section | `src/features/updates/about-section.tsx` | `UpdateStatusRow` and `AutoCheckSwitch`, which exist since ui 0.22 |

### Tests and checks

- **In the repo:** no web unit tests, no browser tests, no visual tests. The only JS tests are `tools/notes-relay`'s. Rust has unit and integration tests.
- **Not in the repo:** the "browser regression" the ADRs cite (49 suites, `pw/phaseNN.mjs`, `regress.sh`) lives in an earlier session's scratchpad. `git ls-files` has none of it. **A redesign has no committed browser or screenshot safety net.** Slice 0 adds one.
- **Lint:** `oxlint` with three plugins and two rules (`react/rules-of-hooks`, `react/only-export-components`). Nothing lints against hard-coded colors or spacing. There is no prettier config; the baton says never run prettier here.

### The className-overrides ratchet (how it works)

- **Tool:** `@snds/dsa` ("design-system analytics"), a root dev dependency pinned to commit `a9343c1` (version 0.2.0). Config: `dsa.config.json` (system `@unicron/ui`, scans `apps/web/src/**/*.tsx`).
- **Baseline:** `.dsa/baseline.json`, committed. Today: `classNameOverrides` 208, `styleOverrides` 2, `spreadProps` 0, `lookAlikes` 0, `rawElements` 16.
- **Rule:** `pnpm ds:ratchet` fails when any count is above the baseline. A `className` on a Unicron component counts as one override. A plain `<button>` counts as a raw element. A local component that imitates a Unicron one counts as a look-alike.
- **Going down:** when a change lowers a count, the baseline is lowered in the same PR and the ADR says so ("210 → 208"). Other `.dsa/*` output is ignored by git.
- **What it means for the redesign:** new screens must use the new components' props, not classes. The redesign should lower 208 by a lot; a slice that raises it fails CI.

### ADRs (how they work)

- **Where:** `docs/decisions/NNNN-short-name.md`, 78 so far (0001 to 0078). No template file; the shape is consistent: title `# ADR-NNNN · …`, then **Status**, **Date**, **Builds on**, a short context, `## Decisions`, `## Verification`, `## Consequences`.
- **Index:** `docs/architecture.md` has a table with one row per ADR. A new ADR adds its row there.
- **Practice:** every merged PR that changes behavior or structure carries one ADR. Its Verification section lists `tsc -b`, `oxlint`, `vite build`, the ratchet's numbers, and what was checked in the browser.
- **Next free number: 0079.** Parallel agents must be given numbers up front.

### Rules that constrain the work

- **Context profile:** `personal-solo`, public repo. The practice is a branch and a PR that Sean merges ("merged on Sean's word once green"). Pushes go through the old URL (`https://github.com/snds/Mailbird`); `snds/Vale` returns 403.
- **Do not rename stored or synced `mailbird` names** (ADR-0071).
- **Never run `cargo fmt` or prettier** in this repo.
- **Baton design rules now in conflict with the new direction** (Sean's own, 2026-10-15): "Menus are frosted glass: never override a menu to solid" (DR §1 says no glass); "Dialog actions on phones are a row of round 40 px icon buttons" and "a small (40 px) floating close button" (the new forms use square 48 px Float Buttons in the top row). The DR is newer and is Sean's; the baton rules should be marked superseded when this work starts.
- **ADR-0075 is eleven days old** and says settings is a list of sections beside the chosen one. The Figma settings is one flat page. See open questions.
- **In flight:** nothing ("Nothing open"). Open for Sean, unrelated to UI: trademark search, OAuth clients, the menu-bar check, the device spike.
- **Docs to update with UI work:** the ADR, the `docs/architecture.md` index and its "Design system" and layout sections, `README.md`'s Stack table (icons, type), and the baton.

## Screen-to-code map

"Honest version" means the smallest thing that is true with the data the app has. No invented numbers in product UI.

### Shell

| Design | Code today | Change |
|---|---|---|
| Desktop sidebar: lockup, create button, Apps, section group, Settings | `NavRail` in `shell.tsx` (rail of four + Settings; create is a floating button) | **Restructure.** New sidebar with a slot each section fills (folders, calendars, groups, note folders). Today those live inside each view's header as tabs and chips. The rail's collapse toggle (ADR-0073) is not in the design; see open questions |
| Desktop top line (breadcrumb, status) | none | **New.** Breadcrumb from `vertical` + folder; status from `Account.lastSync` / `lastError` |
| Phone top row (lockup, profile) | `PaneHeader` per view | **New** shell part. Profile button calls `openSettings()` |
| Phone bottom row (search, tab bar, create) | `TabBar` + `Fab` | **Restructure.** Labels go; search joins the row; create moves into the row |
| Quick create | The command menu's `onCreate` map in `App.tsx` has all four creates | **New** menu on long-press. Also give it a keyboard and click path (a visible menu button or right-click), so it is never gesture-only (Vale's own ADR-0025 rule) |
| Status strip | Sonner toasts ("Sending… Undo"), a spinning sync icon | **New.** Move undo-send and sync into an `Accessory`. Toasts stay for one-off confirmations |
| Scrolled: small title, mark only, tab bar shrinks, strip joins the row | none | **New.** Needs one scroll-position source per view. `MasterDetail` already marks its list with `data-scroll-root` |
| Scroll-edge fade | none | **New.** A ground-colored layer with a mask above the content, below the chrome |
| Folders sheet | lane `Tabs` and an account `NativeSelect` in Mail's header | **Restructure** into an `AdaptiveSheetContent` with Nav Items |

### Mail

| Frame | Code today | Change and honest version |
|---|---|---|
| M01 / D01 inbox | `MailView`, `MessageRow` | **Restyle + restructure.** List Row (Message). The design drops avatar, star, attachment icon, thread count, account name and the "No reply yet" tag. The data exists, so keep them in the row's meta slot (see open questions); do not drop silently |
| "012 UNREAD", folder counts, Apps counts | **No count API.** `InboxOverview` has only splits and the bundle | **Gap.** Honest version: leave the count out of the overline and the nav items until the core returns counts (slice 11). Do not count loaded rows; the list is paged |
| Folders: Inbox, Starred, Drafts, Sent, Archive, Spam | `Lane` = inbox, unread, starred, snoozed, archive, waiting, screener; tabs add scheduled, team, mine | **Gap both ways.** Drafts, Sent and Spam are not lanes. Honest version: the group lists the lanes that exist (Inbox, Unread, Starred, Snoozed, Waiting, Scheduled, Archive, plus Screener, Team and Assigned when they apply). Add Sent / Drafts / Spam only when the core has them |
| "Today" title | the title is the account name or "All inboxes" | **Restyle.** "Today" only fits the inbox; other folders need their own name as the title (the scrolled state says "Inbox") |
| M02 / D01 message | `ConversationView` (a toolbar of about ten actions, multi-message threads, HTML mail, sender panel) | **Restyle.** Meta block, title, body. The design draws one plain-text message; threads, HTML bodies, and the full action set must stay. Phone: archive + overflow hold the actions. Desktop draws no toolbar; keep one |
| Summary block | Opt-in AI (ADR-0059): a "Summarize" button and `SummaryCard` | **Restyle.** Honest version: show the block only when AI is set up and a summary has been asked for or the "Summaries" switch is on. Never show it without a real summary. The teal `secondary/live` edge is the AI signal |
| "Reply to …" composer | "Reply" opens the full composer | **New.** Smallest honest version: the field opens the full composer with the reply draft. Better: send plain text in place through the same `queueSend`, with an expand button to the full composer |
| M03 / D02 compose | `Composer` (dialog `size="xl"`; full-screen sheet on phone): recipients with chips, Cc/Bcc, rich text, signatures, templates, attachments, send later, AI, undo | **Restyle.** Keep every feature; the design shows only To, Subject, body, attach, send. "Save draft": **gap**, there is no draft store (`queueSend` and `cancelSend` only). Leave the button out until drafts exist |
| M04 / D03 search | a search field in the list header; the core searches by text (`MessageQuery.search`) | **Restructure** into a search state. Chips "From" and "Has attachment": **gap**, the query has no such filters. Honest version: "All" only, with the result count once the last page is loaded, until the core adds filters |
| D03 booking card | none (`invite-card.tsx` handles calendar invites only) | **Gap, no backend.** Leave it out. A found message shows as a normal message. "Add to calendar" exists only for real invites |
| M05 folders sheet | see Shell | — |
| M06 / D04 inbox zero | `Empty` "You're all caught up." | **Restyle** to Empty State. "Five messages handled since 08:00": **gap**, no such count; leave the sentence out. "Snoozed mail comes back at …": real, from the snoozed lane's earliest `snoozedUntil`. "Open archive" → `setMailTab("archive")`. D04's snoozed list beside it: real (the snoozed lane) |
| M07 / D05 sync error | `Account.lastError` and `reauthOAuthAccount` exist, shown only in Settings → Accounts | **New placement.** A Banner in Mail when an account has `lastError`. "Sign in" calls `reauth` for OAuth accounts; for password accounts it opens Settings → Accounts. Times come from `lastSync` |
| States 01 swipes | `SwipeRow`: one action per side, a second on a long swipe; user-mappable (ADR-0025); defaults right = read, left = archive | **Restructure** to reveal three tiles. Vale's mapping setting must survive: the design's flag / snooze / archive / read become the new defaults. "Flag" is `star` in code. "Snooze" needs a time: reuse `snooze-menu.tsx` or default to "Tomorrow". The Screener lane keeps its own two swipes |
| States 04 loading | `ListSkeleton` (avatar circle + two bars) | **Restyle.** Two bars, no circle, 20 px gap |

### Calendar

| Frame | Code today | Change and honest version |
|---|---|---|
| M08 day | Phone opens on `agenda`; `day` is a time grid | **Restructure.** The design's "day" is a week strip plus an agenda for that day and what is coming. Build it from `Agenda` and `next-up.ts` ("in 1 h 18 min" exists for the menu bar) |
| D06 week | `time-grid.tsx` (hours down the side, drag to create, travel bands, second time zone) | **Open question.** The design's week is stacked cards with no hours. Do not replace the time grid without Sean's word; build the card week as the restyle of "agenda by day" and keep the grid reachable |
| D07 upcoming + event | `Agenda` + `EventDetailPane` | **Restyle.** Field Rows; Edit and Delete buttons exist |
| M09 event | `EventDetailPane` in a full-screen sheet | **Restyle.** "Map": check what the pane does with a location today; an `https://maps…` link is the honest version |
| M10 / D08 new event | `EventEditor` (repeat, reminders, guests, travel time, find a time, time zones, calendar picker) | **Restyle.** The design shows six fields. Keep the rest, lower in the form |
| Calendars group (D06) | a "Calendars" sheet with checkboxes and sets (`calendar-sets.tsx`) | **Restructure** into the sidebar group on desktop; the sheet stays for phone. Calendars are multi-select; Nav Item's single "active" state does not express that (gap) |
| Event color | each calendar's server color drives `.event-chip` through `--event` | **Gap in the design.** Calendar Event has only Neutral and Primary. Losing per-calendar color loses real information; raise it |
| Month, mini month, tasks, booking links, find a time | exist | Not drawn. Restyle with the same parts; no structural change |

### Contacts

| Frame | Code today | Change and honest version |
|---|---|---|
| M11 / D09 list | A–Z sections, label chips, smart-group chips, search, restore | **Restyle.** List Row (Inline). "FAVORITES": **gap**, there is no favorite flag. Honest version: no Favorites section; the right-hand tag shows the contact's first label |
| Groups in the sidebar | labels (vCard categories) and smart groups | **Restructure.** The group lists real labels and smart groups, with counts (`useContactLabels` returns counts) |
| M12 / D09 person | `ContactDetail` (photo, org, fields, notes, recent mail and meetings, share, duplicates) | **Restyle.** Initial Tile needs a photo variant (contacts have photos). "since 2019": **gap**, leave out. "Copy" and "Call": small and real (clipboard, `tel:`). The `chat` button: `sms:` on a phone, hidden on desktop |
| M13 / D10 edit | `ContactEditor` in `EditorFrame` (a dialog on desktop); one `fullName` field | **Restyle + open question.** Desktop edits in the pane, not a dialog. First / last name: **gap**, `ContactInput` has `fullName` only. Honest version: one "Name" field. "Phone numbers need 10 digits" is a US rule; validate only what is always true (not empty, digits and `+`) |

### Notes

| Frame | Code today | Change and honest version |
|---|---|---|
| M14 / D11 list | rows or a card grid, a map view, folders, tags, archive, due reminders, colors, locks, shares | **Restyle** the row view to List Row (Inline) with Pinned and Recent sections (the code already splits pinned from the rest). "6 items": derive from the note's checklist if cheap (`checklists.ts`), otherwise show the snippet. Cards, map, colors: not drawn; keep |
| Folders group (D11) | `NoteFolderChips` | **Restructure** into the sidebar group. "Pinned" is a filter, not a folder; that is fine |
| M15 / D11 note | a Tiptap rich editor (Markdown, checklists, images, sketches, links, live sync) | **Restyle** the editor's CSS (`.note-body` in `index.css`): title size, checklist rows with hairlines, square checks. The design's "add item" button maps to "add a checklist item"; it only makes sense in a checklist note. Note colors tint the whole pane today (`detailTint`); the design has none (open question) |

### Settings

| Frame | Code today | Change and honest version |
|---|---|---|
| M16 / D12 | 10 sections, list + detail (ADR-0075) | **Restyle** rows to Section Header, Field Row and Toggle Row. Keep the section list unless Sean says the flat page replaces it; ten sections do not fit one page |
| Accounts rows | `AccountsSection` | Real. "Sign in" = `reauth` |
| Summaries switch | AI settings (provider, keys) | Maps to AI on or off; honest only when a provider is set up |
| Undo send switch | a constant, `UNDO_SECONDS` in `features/mail/format.ts` | **Gap.** No preference. Leave the row out, or show it read-only as a fact |
| Notify for | push settings and the Screener exist; no "people I know" filter | **Gap.** Leave out |
| Week numbers, Week starts, Default alert | none. The week start comes from the device's locale (`firstDayOfWeek()` in `calendar/dates.ts`), not from a setting | **Gap.** Leave out until prefs exist (slice 11). "Week starts" can show the locale's value read-only |
| Appearance: Theme, Follow system | `next-themes`, no UI | **New and real.** "Follow system" = `setTheme("system")`; Theme = Graphite (dark) or Stone (light) |
| "VALE 2.4" | the About section shows the real version | Use the real version string |

## Unicron needs (components, tokens, gaps)

### The jump to current Unicron alone (ui 0.16.0 → 0.24.0, tokens 0.10.0 → 0.16.0)

This is separate from the redesign and can ship first.

- **Mechanics:** change the version in the two tarball URLs (`apps/web/package.json`, the `overrides` entry in `pnpm-workspace.yaml`), `pnpm install`, compare screens, run `pnpm ds:ratchet`, write the ADR (the pattern of ADR-0069 and ADR-0074).
- **Nothing Vale imports was removed.** All 89 names Vale imports exist in ui 0.24. All 34 tier-1 tokens Vale reads exist in tokens 0.16.
- **What changes on screen or needs a look:**
  - **Dialog padding (ui 0.17).** `DialogContent` now pads by `--c-dialog-padding` and footers bleed by it. The changelog says not to put `p-*` on `DialogContent`. Vale does in three places: `components/editor-frame.tsx` line 18, `features/mail/composer.tsx` line 86, `features/calendar/booking-links.tsx` line 78 (all `p-0`). Check those and the seven files that use `DialogFooter`; switch to `className="[--c-dialog-padding:0]"` if a footer is off.
  - **Spinner (ui 0.23).** It now has a label and reaches screen readers. Four uses (`notes/image-viewer.tsx`, `mail/attachment-preview.tsx`, `oauth-sign-in.tsx`, `ai-settings.tsx`); `ai-settings.tsx` already has text beside it, so check for a double announcement.
  - **Motion (ui 0.23 and the later motion sweep).** A system-wide reduced-motion layer; `animate-spin` and `animate-pulse` run on motion roles. Vale's sync icon and skeletons follow.
  - **New status roles** (`success`, `attention`, `running`) in tokens 0.15. Vale defines none of these names, so no clash.
- **What Vale can adopt, optionally:** `UpdateStatusRow` and `AutoCheckSwitch` (0.22) in place of its own About section; `Popover` and `Select` (0.17); `Progress` (0.23); the `indicator` prop (0.23, 0.24) for counts on nav items.
- **What Vale should not adopt on the way:** `AppFrame` and `AppFrameNav` (0.18 to 0.21). `AppFrameNav` is a floating frosted capsule, which the new direction reverses. Wait for the redesigned shell parts.
- **Support window:** Unicron supports the current and previous minor. Vale is eight minors behind, so this jump is overdue on its own.

### What the redesign needs from the new Unicron

**Foundations (all four apps need these; Vale cannot start its look without them):**
- The theme axis with `vale / graphite` and `vale / stone` (indigo 228, teal 165), and the roles seen on Vale's frames: `surface/ground`, `surface/raised`, `surface/scrim`, `line/rule`, `text/body`, `text/secondary`, `text/label`, `primary/fill`, `primary/soft`, `secondary/live`, `critical/*`.
- Geist and Geist Mono, the 23 type roles, the 2 px control radius, `size/control` 48 and `size/touch-min` 44.
- Carbon icons at 20 and 16. Vale's frames use 26: `add`, `archive`, `arrow--left`, `attachment`, `calendar`, `chat`, `checkmark`, `close`, `document`, `edit`, `email`, `flag`, `location`, `notebook`, `overflow-menu--horizontal`, `search`, `send`, `send--alt`, `settings`, `star`, `time`, `trash-can`, `user--avatar`, `user--multiple`, `view`, `warning--alt`. Vale's code uses **123** distinct Material names. About 100 have no drawn Carbon match yet; the icon set and a name map are Vale's biggest dependency on Unicron.

**Components from the DR's list, and where Vale uses them:**

| Component (variants seen) | Vale screens |
|---|---|
| App Lockup (`Show name` true / false) | every list screen, sidebar; mark-only when scrolled |
| Float Button (Neutral / Primary; L 48 on phone, M 44 for dialog close) | phone top and bottom rows, forms, detail screens, dialogs |
| Tab Bar (`Show tab 4`), Dock Tab (`Show label=false`, Active / Default) | phone bottom row; shrunk when scrolled |
| Accessory (Neutral, with or without action) | syncing, scrolled context, undo send |
| Nav Item (`Show icon`, `Show count`, Active / Default) | sidebar groups, folders sheet, quick-create menu |
| Button (Primary / Secondary; M, S; `Show icon`) | sidebar create, dialog footers, banner action, empty state, event Edit / Delete |
| List Row (Message + Label meta; Inline + Plain meta; `Unread`, `Show index`, Default / Selected) | mail, search results, recent mail, snoozed; contacts, notes |
| Swipe Action (Neutral / Primary) | mail rows |
| Section Header (`Show count`) | search, calendar, contacts, notes, settings, folders sheet |
| Filter Chip (Active / Default) | search filters; Day / Week / Month |
| Text Field (Default / Focus / Error; `Show helper`) | compose, search, event and contact forms |
| Field Row (Default / Stacked; `Show action`) | event and contact details, compose From, settings, booking card |
| Toggle, Toggle Row (`Show description`) | new event, settings |
| Sheet Header | folders sheet |
| Banner (Critical, `Show action`) | sync error |
| Empty State (`Show action`) | inbox zero, every empty list |
| Composer | reply field |
| Calendar Event (Neutral / Primary, `Show place`) | day, week, upcoming |
| Initial Tile (L) | contact head |

Not used on Vale's page: Top Tab, Metric, Needs You, Chat Message, Artifact Card, Rail Item.

### Gaps to raise (Vale needs it; the DR's component list does not have it)

Drawn in Vale's frames as raw layers, with no component behind them:

1. **Checklist row / Checkbox** in the new look (Notes 15, D11): a square check, struck-through done text, a hairline.
2. **Week strip / day picker** (Calendar 08) and the **day column header** (D06) with a primary "today" block.
3. **Attachment chip** (D01): type tag, file name, size.
4. **Meta block** (Message, D03): mono label over value, in columns. Field Row does not cover it.
5. **AI summary block**: the `secondary/live` edge, overline and lines. This is the "model output" signal and wants one component for all apps.
6. **Skeleton row** in the new look (States 04).
7. **Page header block**: overline + large title + a side meta ("THU 11.12"), and its collapsed form. It is on every list screen.
8. **Desktop top line**: breadcrumb left, status right.
9. **Dialog shell** (D02, D08): overline, title, a close Float Button, a footer. Sheet Header covers the phone sheet only.
10. **Menu** in the new look (quick create is built from Nav Items in a raised box). Vale has 10 dropdown menus; they need a solid, square menu.
11. **Multi-line Text Field** (6-line minimum by the rules; no variant exists).

Not drawn at all, but the app has them and they need a look in the new system:

12. **Recipient field** with chips and suggestions; **date and time pickers** (the forms show plain text fields); a **rich-text toolbar** (compose, notes).
13. **Toast** (Sonner) and **Tooltip**; the **command menu** (⌘K).
14. **Initial Tile with a photo**; sizes below L for lists.
15. **Time grid and month grid** for the calendar.
16. **Multi-select Nav Item** (a checked state) for showing and hiding calendars.

Tokens:

17. **Per-calendar event colors** from the server, and **note colors**: how arbitrary hues sit on graphite and stone.
18. **An unread marker** role (the small square in List Row): which token carries it.
19. **Selected-day and today** roles for the calendar (today is `primary/fill` in the frames).
20. **Scrim alpha per use** as tokens (50 / 60 / 32, stone 0.64), so apps never set an opacity.

### What Vale keeps in its own layer

`src/styles/app-extension.css` shrinks. The `--vertical-*` hues and their 41 class uses go (one primary now). `--surface-chrome`, `--surface-canvas` and `--surface-selected` re-point at the new roles or go. Shell sizes (`--c-shell-*`), the sketch paper and the scan knobs stay. Calendar and note color knobs wait on gaps 17 and 19.

## Build plan (slices)

Each slice is one PR with one ADR, built and checked on its own. Numbers 0079 onward are free; assign them before work starts. Order is by dependency first, then risk.

| # | Slice | What it does | How it is verified | Depends on |
|---|---|---|---|---|
| 0 | **Safety net** | Make `pnpm install` work in cloud sessions (move `@snds/dsa` off the codeload tarball; Warpcore uses the release tarball `snds-dsa-0.3.1.tgz`). Commit a screenshot script: Chrome through Playwright, demo data, phone 390 × 844 and desktop 1440 × 900, light and dark, one shot per screen in the table above. Commit the "before" set as a build artifact, not in git | The script runs here (proven: four shots in 11 s). CI web job still green | nothing |
| 1 | **Unicron to current** (ui 0.24.0, tokens 0.16.0) | The two URLs, the three `p-0` dialogs, Spinner check. No redesign | Lint, build, ratchet flat at 208. Before / after screenshots differ only where the changelog says | 0 |
| 2 | **Theme and foundations** (riskiest: every screen changes) | Adopt the redesign release of Unicron. `data-theme="vale"`; dark = graphite, light = stone. Rewrite `app-extension.css`; remove `--vertical-*`. Map all 123 icon names to Carbon. Fix `theme-color` and the Tauri window color | Build, ratchet. All screenshots in both themes: no unstyled or missing icon, no text below its contrast floor. A grep shows no `vertical-` class left | 1, and the Unicron redesign release |
| 3 | **Shell** (riskiest structure) | Desktop sidebar with a per-section slot, top line. Phone top row, bottom row (search, tab bar, create), quick create, scroll-edge fade, scrolled state, status strip. Settings entry points | Screenshots of all four sections at both sizes and themes, plus scrolled and quick-create. Keyboard: Tab order, `?`, ⌘K still work. Create works in each section. Team-member mode still shows Mail only | 2 |
| 4 | **Mail list and states** | List Row, three-tile swipes with the mapping kept, folders group and sheet (existing lanes), loading, inbox zero, sync banner | Screenshots M01, M05, M06, M07, States 01 and 04, D01, D04, D05. A touch-emulated swipe test: reveal, full swipe archives, undo restores, vertical scroll is not hijacked | 3 |
| 5 | **Reading and writing mail** | Message view, summary block, reply composer, compose dialog and full-screen form | Screenshots M02, M03, D01, D02. Send with undo from the strip. An HTML message and a five-message thread still render | 3 |
| 6 | **Search** | Search state on both sizes for all four sections; ⌘K stays | Screenshots M04, D03. Search returns demo results; Escape and Back leave it | 3 |
| 7 | **Calendar** | Day with week strip, card week, upcoming + detail, event form; calendars group | Screenshots M08 to M10, D06 to D08. Time grid and month still reachable and working. Create, edit, delete an event | 3 |
| 8 | **Contacts** | List, person, edit (pane on desktop), groups | Screenshots M11 to M13, D09, D10. Save with an error shows inline; a contact with a photo renders | 3 |
| 9 | **Notes** | Row list, sidebar folders, note styling; cards and map restyled | Screenshots M14, M15, D11. A checklist toggles; a shared note still syncs with a local relay (`pnpm --filter notes-relay test` stays green) | 3 |
| 10 | **Settings and appearance** | Restyle all sections; add Appearance (theme, follow system) | Screenshots M16, D12, every section. Switching theme changes the whole app at once and survives reload | 3 |
| 11 | **Core data** (Rust; optional, any time) | Unread and folder counts; Sent, Drafts, Spam lanes; saved drafts; prefs for undo send, week start, week numbers, default alert; search filters | `cargo test -p pim-core`, `-p pim-app -p vale-gateway`; the demo client returns the same shapes. Then the UI rows that were left out can appear | nothing; do not edit the root `Cargo.toml` casually (see the baton) |

**Every slice also runs:** `pnpm lint`, `pnpm build`, `pnpm ds:ratchet` (never above the baseline; lower it when the count drops), and the screenshot script at 390 × 844 and 1440 × 900 in both themes. Compare structure with the Figma frame, not the words: the demo data (Priya Raman, Ferry Line, …) differs from the Figma content (Mira Chen, Pine Hollow), and that is correct. Do not copy Figma's sample content into product code.

**Parallel work.** Slices 0 to 3 are serial; they define what everything else stands on. After slice 3, slices 4 to 10 fit three agents without collisions if each owns a folder:

| Agent | Owns | Slices |
|---|---|---|
| A | `src/features/mail/**`, `src/features/team/**` | 4, 5, 6 (mail search) |
| B | `src/features/calendar/**`, `src/features/contacts/**`, `src/features/booking/**` | 7, 8 |
| C | `src/features/notes/**`, `src/features/settings/**`, the settings files directly under `src/features/` | 9, 10 |

Slice 11 is a fourth, independent track in `crates/`.

**Hot files: one owner at a time, changes go through the shell owner or land in slice 3.**
- `apps/web/src/app/shell.tsx`, `app/ui-store.ts`, `app/verticals.ts`, `App.tsx`
- `apps/web/src/components/master-detail.tsx`, `list-row.tsx`, `editor-frame.tsx`, `virtual-list.tsx`
- `apps/web/src/index.css`, `styles/app-extension.css`
- `apps/web/src/core/types.ts`, `core/client.ts`, `core/demo*.ts` (only slice 11)
- `apps/web/package.json`, `pnpm-workspace.yaml`, `pnpm-lock.yaml`
- `.dsa/baseline.json` (every slice lowers it: rebase and re-run, never hand-merge the number)
- `docs/architecture.md` (the ADR index) and ADR numbers

## Verification commands

Run from `/home/user/Vale`. "Here" is this Linux cloud container (Node 22.23, pnpm 10.28, cargo 1.97), on a clean export of `HEAD` (`c6f1d92`).

**What CI runs** (`.github/workflows/ci.yml`)

| Job | Command | Result here | Time |
|---|---|---|---|
| web | `pnpm install --frozen-lockfile` | **Fails.** `ERR_PNPM_FETCH_403` on `https://codeload.github.com/snds/dsa/tar.gz/a9343c1…` (the proxy blocks that host). `--filter web` fails the same way | 3 s |
| web | `pnpm lint` (`oxlint`) | Pass (after the workaround below) | 1 s |
| web | `pnpm build` (`tsc -b && vite build`) | Pass. One 1.86 MB chunk warning, as usual | 23 s |
| web | `pnpm ds:ratchet` | Pass: 208 / 2 / 0 / 0 / 16, all deltas 0 (run as `node <dsa>/dist/cli.js ratchet`) | 33 s |
| web | `pnpm --filter notes-relay test` | Pass | 6 s |
| core | `cargo test -p pim-core` | Pass: 252 passed, 3 ignored | 224 s cold |
| core | `cargo test -p vale-push-relay` | Pass: 6 passed, 1 ignored | 76 s |
| core | `cargo clippy -p vale-push-relay --all-targets -- -D warnings` | Not run | — |
| core | `cargo test -p pim-app -p vale-gateway` | Pass: 38 passed | 136 s |
| core | `cargo clippy -p pim-app -p vale-gateway --all-targets -- -D warnings` | Not run | — |
| shell | `mkdir -p apps/web/dist && touch apps/web/dist/index.html && cargo check -p vale-shell` | Pass. `libwebkit2gtk-4.1-dev` is installed in this container, so the Tauri shell compiles on Linux here | 141 s |
| images | two `docker build`s and a start test | Not run. Docker is installed but the daemon is not started, and the baton says containers cannot reach the proxy | — |
| mail-integration | Dovecot + `cargo test -p pim-core --test imap_smtp -- --ignored` | Not run (needs `apt-get install dovecot-imapd`); not UI | — |
| jmap-integration | Stalwart + `--test jmap`, `--test dav` | Not run (needs a GitHub release download); not UI | — |
| release-main | signed Mac and Windows builds | Cannot run here (macOS and Windows runners, secrets) | — |

**The install workaround used here (no change to the repo).** The repo itself was left untouched; a failed partial `node_modules` was removed again.

```bash
S=<scratch dir>
mkdir -p $S/Vale && git -C /home/user/Vale archive HEAD | tar -x -C $S/Vale
# in the copy only: drop the root devDependency on @snds/dsa from package.json,
# and its importer block from pnpm-lock.yaml (leave "  .: {}")
cd $S/Vale && pnpm install --frozen-lockfile      # 1.5 s, store already warm
pnpm lint && pnpm build && pnpm --filter notes-relay test
# the ratchet, from a git clone of the tool (github.com over git works; codeload does not)
git clone https://github.com/snds/dsa.git $S/dsa && cd $S/dsa \
  && git checkout a9343c175bd365f683e32cbd92e5bd2f6abf7174 && pnpm install --frozen-lockfile && pnpm build
cd $S/Vale && node $S/dsa/dist/cli.js ratchet
# Rust, with the build output outside the repo (it reached 5.3 GB)
CARGO_TARGET_DIR=$S/target CARGO_INCREMENTAL=0 cargo test -p pim-core
```

The lasting fix belongs in slice 0: point `@snds/dsa` at a release tarball on `github.com/snds/dsa/releases` (as Warpcore does), which this proxy allows. That moves dsa from 0.2.0 to 0.3.1, so the baseline has to be re-read once.

**Screenshots of the running app** (proven here):

```bash
cd apps/web && pnpm exec vite preview --port 4179 --strictPort &
node shot.mjs <out dir>   # Playwright from /opt/node22/lib/node_modules/playwright, chromium.launch({ channel: "chrome" })
# contexts: 390x844 (isMobile, hasTouch) and 1440x900, colorScheme "dark" and "light"
```

The app opens on demo data with no sign-in, so every screen can be reached by script. The script used is `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-verify/shot.mjs` (session scratch).

## Risks and open questions

**Decisions only Sean can make**

1. **Does the flat Settings page replace ADR-0075's section list?** The code has ten sections; the frame shows four groups on one page. Recommendation: keep the list, restyle the rows.
2. **Does the card week replace the time grid?** The frame has no hours, no drag-to-create and no travel bands. Recommendation: keep the grid as "Week", add the card layout as the agenda's look.
3. **What happens to information the mail row no longer draws:** avatar or photo, star, attachment mark, thread count, account name, "No reply yet". Recommendation: keep star, attachment and count as small marks in the meta line; drop the avatar.
4. **What happens to per-area and per-item color:** the four area hues (they go, by the one-primary rule), per-calendar event colors and note colors (real data; no place in the design).
5. **What opens the Folders sheet on a phone,** and how the account "top switcher" swipe (DR §6) relates to it. Nothing in the frames is the trigger. Recommendation: tapping the header block (overline + title) opens it.
6. **Where the desktop message actions live** (archive, star, snooze, reply, forward, and six more). No toolbar is drawn.
7. **Desktop search entry point.** No search control is in the sidebar or top line. ⌘K exists today.
8. **Which sidebar level shows the current place.** Mail marks the folder only; Contacts marks the app only.
9. **The collapsible rail** (ADR-0073) is not in the design: does the sidebar collapse?
10. **Tablet width (768 to 1279 px):** not designed. Recommendation: the desktop layout from 768 px with a narrower sidebar; the phone layout below.
11. **Edit contact in the pane (desktop) or in a dialog** as every other editor does today.
12. **The baton's 2026-10-15 design rules** (frosted menus, round 40 px dialog buttons) are superseded by the DR; confirm and mark them so.

**Risks**

- **Vale waits on Unicron.** Slices 2 to 10 need a Unicron release with themes, Carbon icons and about 16 new components. Only slices 0, 1 and 11 can start today.
- **Icons.** 123 Material names, 26 Carbon icons drawn for Vale. Some have no Carbon match (for example `stylus_note`, `left_panel_open`, `how_to_reg`). A wrong map ships wrong meanings.
- **No committed browser tests.** The 49 suites that guarded earlier phases are gone from reach. Without slice 0, regressions in the features the design does not draw (lanes, screener, splits, shared inbox, locked notes, sketches) will not be seen.
- **Feature loss by omission.** The design covers perhaps a third of Vale's surface. Each slice must list what it kept, not only what it restyled.
- **The ratchet.** New local shell parts that imitate Unicron components count as look-alikes and fail CI. If a part is missing in Unicron (the gaps above), add it to Unicron first (Vale's own rule in the README), or the slice stalls.
- **Type and row heights.** Body text grows from 14 to 16 px and rows are fixed at 88 to 120 px. `VirtualList` in Mail uses `estimate={76}`; it must match the new heights or scrolling jumps.
- **Swipes against the system back gesture** on iOS (leading swipe) and against vertical scroll; the current `SwipeRow` handles scroll but not a three-tile resting state.
- **Scrim on stone** is still being tuned in the design (0.64). Expect one more token change.
- **Gesture-only features.** Long-press create, swipe-up search and tab-bar scrubbing all need a keyboard or click path; Vale's ADR-0025 promises "nothing is gesture-only".
- **The gateway and team-member mode** (`isMember()` shows Mail only) and the demo bar (`DEMO_APP`) sit in the shell and are easy to break in slice 3.
- **Cloud install.** Until slice 0 lands, every cloud session needs the workaround above before it can build.

**Could not be determined**

- What the overflow menus (Message, Note) contain; what closing a compose form asks; what "Manage" and "Change" open. None are drawn.
- Phone search for Calendar, Contacts and Notes (only Mail's is drawn).
- Whether pull-to-refresh, tab-bar scrubbing and swipe-up search are in scope for the first build; the DR lists them, no frame shows them.
- Phone settings below "Week numbers" (the frame ends; the desktop frame has four more rows).
- The stone screenshots for 26 of the 32 frames were not rendered; the structure check covers all 32.
