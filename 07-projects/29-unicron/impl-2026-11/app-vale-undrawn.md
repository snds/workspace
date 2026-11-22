---
title: Vale — the undrawn areas, designed as build briefs (Unicron 2026-11)
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 24-vale]
---

# Vale — the undrawn areas, designed as build briefs

_By Claude Fable 5.2 · Claude Code (cloud), 2026-11-13. Revised the same day by Claude Opus 5.5 · Claude Code (cloud) after two critics ([system](critique/vale-system.json), [product](critique/vale-product.json)) and the [cross-app decisions](cross-app-decisions.md). Every finding and what it changed is in [section 8](#8-critique-and-what-changed). A design spec only: no source code changed, Figma untouched. Sean asked on 2026-11-13 that the areas outside his Figma redesign be redesigned too. He was away, so **every brief here is a proposal** for him to review beside the built screens. What he still has to answer is in [section 6](#6-for-sean)._

**Read with, in this order:** [cross-app-decisions.md](cross-app-decisions.md) (binding; where it and this file differ, it wins), [unicron-contract.md](unicron-contract.md) sections 5 and 6, [app-vale.md](app-vale.md) (what Figma draws and what the code has today), [rules.md](rules.md), [apps-contract.md](apps-contract.md).

**Precedence.** A Figma frame wins for what it draws, with two exceptions: the additions this file makes to drawn frames, each listed in [6.3](#63-additions-to-drawn-frames), and the changes cross-app-decisions.md makes. Everything else here covers what the frames leave out.

**Four things to know first.**

1. **Nothing is dropped.** Every feature in `apps/web/src` today is in the [inventory](#2-inventory) with a brief. Some move or merge. None goes away.
2. **Only real data.** Each brief names the fields it shows (from `apps/web/src/core/types.ts`). Where a design wants data the core does not have, the brief builds the honest version and the wish is in [6.5](#65-wishes-data-the-designs-want-and-the-core-does-not-have).
3. **Same pattern for the same job,** inside Vale (section 3 and 4.0) and across the four apps (cross-app-decisions.md).
4. **References.** Unicron parts are cited as "5.1b #n", the row in the contract's round-2 list. An id from another app's brief carries that app's name ("Warpcore U-04").

**Words used below.** *Compact* is under 600 px (the phone chrome). *Medium* is 600 to 1023 px. *Expanded* is 1024 px and up. *Lane* is the code's word for a mail folder view. *Pushed screen* is a full screen with a back button. Button words and mono labels are written here in capitals; in code they are sentence case and the component sets the case.

---

## 1. Unicron needs

_Read first by the next Unicron round. Each row is a part these briefs use beyond what contract sections 5.1 and 5.1a give as is. "Was" is the id the first draft used; 5.1b's Source column cites it._

### 1.1 From the round-2 list (contract 5.1b)

| 5.1b | Part | What Vale uses | Briefs | Was |
|---|---|---|---|---|
| #1 | `AppFrameFocus` | the 432 px column, the App Lockup at the top of the column, folio `STEP 01 // 02`, one primary | X8, X9, C7 | U5 |
| #2 | `AppFrameBottomRow` detail variant | `start` up to two neutral Float Buttons, `fill` a `Composer` or empty, `end` one primary Float Button; no tab bar | M4, M6, C2, P2, N2, N4 | U4 |
| #4 | `StatusItem` | tones neutral, live, critical (never needs-you); a countdown; segmented progress; a text action (UNDO); the item as a button (CHECK AGAIN); two at most; the back slot at medium width | X4, 3.2 | U6 |
| #5 | `Accessory` | `progress` (the undo-send countdown) | X4 | U6 |
| #6 | `PageHead` | `size`; `actions` (range chips, one text button, up to two icon buttons; at compact width the slot wraps to a line under the title); `switcher` (the whole head is the button, and so is the collapsed small title; a sideways swipe on it starts 24 px clear of the left edge); `meta` | X1, M1, M9, C1, C7, P1, N1 | U3 |
| #7 | `mark` on `NavItem`, `RailItem`, `TabBarItem` | counts per decisions §13; the update mark on Settings; the Screener count | X1, T0, T12 | — |
| #8 | `NavItem` | a trailing `action` (edit a smart group or folder, delete a set); `description`; tone critical (an account with an error; the Outbox with a new failed send); `swatch` (a calendar); `disabled` with its reason | X1, X8, C5, M7 | U15 |
| #9 | `AppFrameSidebar` | the footer control slot (collapse); a pinned footer (Settings) over a scrolling middle; `leadingInset` for the macOS window buttons | 3.3 | — |
| #10 | List + detail | the side panel (the sender panel) | M5 | — |
| #11 | Short-screen chrome | inherited as Unicron builds it | 3.4, 7 | — |
| #12 | `TabBar` | hidden with one section (a team member); `onReselect` | X10, 3.4 | U22 |
| #13 | `SettingsFrame` | the whole Settings page | T0 to T12 | — |
| #14 | Width knobs | sidebar 204, list 432, reading 720, settings list 204, side panel | 3.3, M4, T0 | — |
| #15 | Dialog sizes | question 480, review 560, form 640, compose 720, viewer 960, full | 3.2 | U29 |
| #16 | `AdaptiveDialog`, `AdaptiveMenu`, `AdaptivePopover` | every form, menu and picker | 3.2 | U1 |
| #17 | `ConfirmDialog` | every question in X6 (and NA4) | X6 | U2 |
| #18 | `PopoverHeader` | the pickers, the link popover, "Paste a signature" | M6, M8, C3, P3, N2 | — |
| #19 | `Toaster` | bottom left of the content on desktop; one action; cap three; default times (and NA6) | X4 | U21 |
| #20 | `TruncatedText` | `lines`; the middle cut for links and addresses | 4.0 | — |
| #21 | `ListRow` | `leading` (Checkbox, radio, Initial Tile S, 8 px color square); `marks`; a status Badge; `detail`; one trailing `action`; `size="compact"` (collapsed messages, summary rows); `disabled`; the overflow button; message `count`, `tag`, `account`, `previewLines` | M1 to M4, M7, C6, P1, P4, N1, T2, T3, T10 | U7 |
| #22 | `FieldRow`, `ToggleRow` | `description`; chips in the value slot; `action` opening a menu; two text actions (BOOKING, API KEY); a Badge after the value; `Kbd` in the label | T0 to T12, M5, C2, C3, P2, X7 | U14 |
| #23 | `RadioGroup`, `RadioRow` | a choice whose options each need a sentence | T2, T7, T8, N6, P4, X6 | U26 |
| #24 | `ChipField`, `Chip` critical | recipients, labels, tags, a split's senders | M2, M6, C3, P1, P3, N1 | U16 |
| #25 | `FilterChipGroup` `scroll`, chip `count`, trailing action | the Inbox chips; search scopes with counts. No edge fade: the row ends at the column edge | M2, X2 | U20 |
| #26 | `SectionHeader variant="index"` | A to Z letters | P1 | — |
| #27 | `Banner size="compact"` | notices inside forms and panes (and NA7) | M4 to M6, C3, X8, X10, N2 | U10 |
| #28 | `EmptyState tone="critical"` | a list with nothing to show after a failed read | X4, X9, C7 | U19 |
| #29 | Segmented `Progress` | 10 segments for undo send; the import | X4, T5 | — |
| #30 | `FileChip` | press, a trailing Save or Remove, busy, critical, thumbnail | M4, M6, M9 | U11 |
| #33 | `Tile` | note cards | N1 | U17 |
| #35 | `Toolbar` | message actions, format bars, note actions, sketch tools, the map's zoom | M4, M6, N1 to N4 | U8 |
| #36 | `SplitButton` | SEND and its Send later half | M6 | U27 |
| #37 | Disabled with a visible reason | a provider this build cannot use; Send while an address is wrong or files are too big | X8, M6 | — |
| #39 | `CalendarEvent` | `swatch` on the bar; compact (title first, then time); `selected` = `primary-soft` fill and the bar in `primary-fill`, as the drawn Primary tone; `mark` | C1, C2, C8, X2 | U13 |
| #40 | `NeedsYou` | `secondaryActions` and the `// +1` suffix | M5 | U9 |
| #45 | `Highlight` | matched words in results | X2 | — |
| #46 | `Composer` | a second leading action (expand); `disabled` with a line | M4 | U28 |
| #48 | `SummaryBlock` | states, children, a footer, actions | M5 | U12 |
| #49 | `SecretField` edit mode | the notes encryption key, the relay key | T5 | — |
| #53 | `QrCode` | a contact's QR code | P2 | — |
| #55, #56 | Swatches; `edge-t`, `edge-b` | 1.3 | C1, C5, N1 to N3 | U23, U24 |
| #58 | `Comment` | app-level in Vale until Warpcore tracker item w3-04 | M9 | U18 |

Used as 5.1 and 5.1a give them: `SearchField`, `MetaList`, `Kbd`, `InitialTile` with `src` and `size="s"`, `Checkbox`, `Badge` tones, `Tabs` (line), `Switch`, `Skeleton`, `SheetHeader`, `Dialog`, `Command`, `Tooltip`, `TopBar`, `UpdateStatusRow`, `AutoCheckSwitch`, and `NavItem checked` as amended by NA1.

### 1.2 New asks (not in 5.1b)

| # | Ask | Briefs | Why |
|---|---|---|---|
| NA1 | `NavItem checked` gets real roles inside a `nav`: a checkable row is `role="checkbox"` (calendars); a one-of-many row is `role="radio"` in a labelled group (accounts). `menuitemcheckbox` only inside a menu. Amends 5.1a | X1 | `menuitemcheckbox` is invalid outside a menu |
| NA2 | The mark slot of 5.1b #7 also takes a `Kbd`: the "Search" Nav Item shows the person's search key there | 3.3, X2 | decisions §6 puts that item in all four apps; #7 allows a count or a square only |
| NA3 | `FloatButton` takes the same `mark` as #7: the update mark on the phone's top-right button | T0, T12 | decisions §3 names that button; #7 does not list it |
| NA4 | `ConfirmDialog` takes children in its body: `RadioRow`s, or a short list of consequence lines (an icon and one sentence each) | X6, C2, T5 | a series delete needs its scope; turning on encryption needs its three consequences |
| NA5 | `Accessory`: its text area is one button (a tap or a swipe up opens the strip's place); `action` is a sibling button, never inside it | X4 | a button inside a button is invalid, and a miss on UNDO would open a lane |
| NA6 | `Toaster` on a phone: a toast takes the status-strip slot just above the bottom row, so the bottom never holds three bars. A live strip with an action (undo send) is never covered: the toast waits for it to end. A live strip without an action gives way for the toast's time, then comes back | X4 | rules.md 5.4: two bars at the bottom at most |
| NA7 | `Banner size="compact"`: the text wraps when it must and is never cut | 4.0, X8 | a server's message can be long |

### 1.3 Tokens and color rules

- **Swatches (#55)** appear only as the 2 px bar of a `CalendarEvent`, an 8 px square, or a 4 px tile edge. Never as text, never as a fill behind text. The yellow of the set is an ochre, well clear of the needs-you yellow.
- **Mapping (app-level).** A calendar's server color maps to the swatch nearest in OKLCH hue. When two shown calendars land on one swatch, the later one in sidebar order takes the next free swatch. Past twelve calendars the swatches repeat in order. A calendar with no color gets the neutral bar (`line-rule`) and no square. The ten note colors map one to one.
- **Today and the picked day (no new token).** The `primary-fill` block with `primary-on-fill` text marks the picked day. Where no day can be picked (desktop Week and Month, the time grid's day header, the menu-bar month), it marks today. Today, when another day is picked, is default text with `edge-b` (#56).
- **Four things are more than tokens** and say so: HTML mail (M4), the paper under a sketch or scan (N3, N4), a sketch's stored ink colors (N3), and the QR code's light square (P2).

### 1.4 Built in Vale's own layer

| Piece | Built from | Briefs |
|---|---|---|
| Recipient field | #24, `Chip`, `AdaptivePopover`, Initial Tile S | M6, C3 |
| Month grid (one part for the pickers, Go to date, the phone Month and the menu-bar month) | plain grid cells, `type-number-count`, 1.3 | C1, C3, C8 |
| Date picker, date-and-time picker | the month grid, `AdaptivePopover`, #18, `TextField` | M7, M8, C3, C6, N2 |
| Week strip, time grid | plain cells; `CalendarEvent` compact | C1 |
| Rich-text format bar | #35, `Toggle` | M6, N2, T3 |
| Key capture ("Press a key…") | `Button`, `Kbd` | T6 |
| Swatch picker | `RadioGroup` of 8 px swatch squares | N1, N2 |
| Sketch canvas and tools, scan cropper, note map | #35, `Toggle`, SVG | N1, N3, N4 |
| HTML mail frame | the existing sandboxed `iframe`, ground and ink from the theme | M4 |
| `Comment` | 5.1b #58's anatomy, from core tokens | M9 |

---

## 2. Inventory

_Every area the Vale Figma page does not draw, found by walking `apps/web/src`. Paths are under `apps/web/src/`. Drawn screens are in [app-vale.md](app-vale.md); their undrawn states are here._

### 2.1 Across the app

| Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|
| Second level of each section on a phone (only Mail's folders sheet is drawn) and at medium width | lane tabs and chips in each view's header | Folders, calendars, groups, note folders | [X1](#x1-the-second-level-of-each-section) |
| Search beyond Mail on a phone; search on desktop; no results | search fields in `features/mail/index.tsx`, `contacts/index.tsx`, `notes/index.tsx`; `notes/link-picker.tsx` | Find mail, people, notes, events | [X2](#x2-search) |
| Command menu (⌘K) | `features/command-palette.tsx` | Create, go to, settings, theme, updates, search | [X3](#x3-command-menu) |
| Sync, sending, undo send, offline, sync errors outside Mail | Sonner toasts (`OutboxWatcher`), a spinning icon, error lines in `accounts.tsx`, `calendar/index.tsx`, `notes/index.tsx` | Says what the app is doing and what went wrong | [X4](#x4-status-and-messages) |
| Reminders as they come due, missed reminders | `calendar/reminder-watcher.tsx` | Event alerts, "time to leave", notes that come back | [X5](#x5-reminders-and-alerts) |
| Confirmations and undo | `window.confirm` in `accounts.tsx` and `team-members.tsx`; Undo toasts in `mail/actions.ts` and others | Asks before a loss that cannot be undone | [X6](#x6-confirmations-and-undo) |
| Keyboard shortcuts list (`?`) | `features/keyboard-shortcuts.tsx`, `lib/keys.ts` | Read-only list of keys | [X7](#x7-keyboard-shortcuts-list) |
| First run and adding an account | the empty state in `mail/index.tsx`; `accounts.tsx`, `oauth-sign-in.tsx` | From nothing to mail | [X8](#x8-first-run-and-adding-an-account) |
| Gateway sign-in, first password, joining a team (web only) | `features/gateway-sign-in.tsx` | Signs in to a self-hosted gateway | [X9](#x9-gateway-sign-in-and-joining-a-team) |
| Team-member mode, the demo bar, quick create beyond four items | `app/shell.tsx` (`isMember()`), `app/demo-bar.tsx`, `App.tsx` | A limited shell; a notice in the demo | [X10](#x10-limited-shells-and-quick-create) |
| Medium width (600 to 1023 px) | `shell.tsx` (the rail from 768 px) | The tablet posture | section 3 |
| Limits: read-only calendars and address books, a blocked clipboard, what a team member cannot open | `calendar/event-detail.tsx`, `contacts/contact-detail.tsx`, toasts, `isMember()` | Says why something cannot be done | [4.0](#40-what-every-brief-assumes), [C2](#c2-the-event), [P2](#p2-the-person), [X10](#x10-limited-shells-and-quick-create) |

### 2.2 Mail

| Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|
| Lanes other than Inbox; search inside a lane | `mail/index.tsx`, `lanes.ts` | The same list, filtered | [M1](#m1-mail-lists-beyond-the-inbox), [X2](#x2-search) |
| Row details the frames leave out: thread count, star, attachment, account, "No reply yet", snooze and reminder times, your own sent mail | `MessageRow` in `mail/index.tsx` | Tells rows apart at a glance | [M1](#m1-mail-lists-beyond-the-inbox) |
| Long lists, paging, a row leaving its lane while open | `components/virtual-list.tsx`, `useMessagePages` | Keeps a big mailbox usable | [M1](#m1-mail-lists-beyond-the-inbox) |
| Categories, splits and their editor, the newsletter bundle and its two actions | `lanes.ts`, `mail/splits.tsx` | Sorts the inbox without moving mail | [M2](#m2-inbox-filters-splits-and-the-newsletter-bundle) |
| The Screener: lane, question, swipes | `mail/index.tsx`, `conversation-view.tsx`, `sender-actions.ts` | New senders wait for a yes | [M3](#m3-the-screener) |
| Conversations: several messages, HTML mail, blocked images, attachments and preview, every toolbar action | `mail/conversation-view.tsx`, `html-body.tsx`, `attachment-preview.tsx`, `snooze-menu.tsx` | Read and act on a thread | [M4](#m4-the-conversation) |
| Inside a message: invitations (answer, calendar choice, propose, counters, cancellations, replies, the call panel), unsubscribe, signature to contact, shared links, follow-up due, linked notes, the sender panel, AI summary and replies | `invite-card.tsx`, `invite-planning.tsx`, `unsubscribe.tsx`, `signature-suggestion.tsx`, `sender-profile.tsx`, `ai-assist.tsx`, `notes/linked-notes.tsx` | Acts on what a message carries | [M5](#m5-what-a-message-carries) |
| The full composer | `mail/composer.tsx`, `recipient-input.tsx`, `rich-editor.tsx`, `signature.ts` | Write and send | [M6](#m6-writing-a-message) |
| Send later, the Scheduled lane, undo send, failed sends | `mail/send-later.tsx`, `scheduled-list.tsx`, `composer.tsx` | Controls when mail leaves | [M7](#m7-send-later-the-outbox-undo-and-failed-sends) |
| Snooze and "remind me if no reply" (two lists) | `mail/snooze-menu.tsx`, `send-later.tsx` | Brings mail back later | [M8](#m8-snooze-and-reminders-on-mail) |
| Shared conversations, the shared inbox | `features/team/*` | Work mail with other people | [M9](#m9-working-mail-with-other-people) |

### 2.3 Calendar

| Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|
| Time grid, month, paging, Today, second time zone, travel bands, press to create | `calendar/time-grid.tsx`, `month-grid.tsx`, `agenda.tsx`, `index.tsx`, `second-zone.tsx` | See time at four ranges | [C1](#c1-calendar-views) |
| Event details: repeats, guests, call panel, travel, time zone, read-only, birthdays, link, linked notes, series edit and delete | `calendar/event-detail.tsx`, `meeting-panel.tsx`, `join-button.tsx` | Everything about one event | [C2](#c2-the-event) |
| The full event form and find a time | `calendar/event-editor.tsx`, `find-a-time.tsx` | Create and change events | [C3](#c3-creating-and-editing-an-event) |
| Quick add | `QuickAdd` in `calendar/index.tsx`, `quick-add.ts` | An event from a sentence | [C4](#c4-quick-add) |
| Calendars shown and hidden, sets, holidays, moon phases, sync errors | `CalendarList`, `calendar-sets.tsx`, `interesting.tsx` | Chooses what shows | [C5](#c5-calendars-sets-and-holidays) |
| Tasks from notes and planning one | `calendar/tasks.tsx` | A to-do on the calendar | [C6](#c6-tasks) |
| Booking links, the public page, the change page | `calendar/booking-links.tsx`, `features/booking/page.tsx` | Other people book time | [C7](#c7-booking-links-and-the-public-pages) |
| Menu-bar mini calendar with its quick add | `calendar/mini-calendar.tsx` (`?mini`) | What is next, without Vale open | [C8](#c8-the-menu-bar-calendar) |

### 2.4 Contacts

| Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|
| Labels, smart groups and their editor, A to Z, source badges | `contacts/index.tsx`, `smart-groups.tsx` | Narrow the list | [P1](#p1-contact-lists-and-groups) |
| The person in full, share, delete | `contacts/contact-detail.tsx`, `share.tsx` | Everything about one person | [P2](#p2-the-person) |
| The full contact form, fill from a signature | `contacts/contact-editor.tsx` | Create and change a card | [P3](#p3-editing-a-contact) |
| Possible duplicates | `contacts/duplicates.tsx` | Merge cards | [P4](#p4-duplicates) |
| Recently deleted; restore to an earlier time | `contacts/recently-deleted.tsx`, `restore.tsx` | Undo losses | [P5](#p5-recently-deleted-and-restore) |

### 2.5 Notes

| Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|
| Cards, the map, smart folders, tags, archive, due notes, lock and share marks, sync state | `notes/index.tsx`, `note-folders.tsx`, `note-graph.tsx` | Find and arrange notes | [N1](#n1-note-lists-cards-and-the-map) |
| The note in full, links, reminders, color, the rename question | `notes/note-detail.tsx`, `note-editor.tsx`, `link-picker.tsx`, `remind-menu.tsx`, `note-color-menu.tsx`, `wiki-suggest.tsx`, `people-here.tsx`, `rename-links.ts` | Write and connect a note | [N2](#n2-the-note) |
| Sketches | `notes/sketch-sheet.tsx`, `lib/sketch.ts` | Draw in a note | [N3](#n3-sketches) |
| Scans, text in images, the image viewer | `notes/scan-sheet.tsx`, `note-image.tsx`, `image-viewer.tsx` | Capture paper, read images | [N4](#n4-scans-images-and-the-viewer) |
| Locked notes | `notes/lock.tsx` | Seals a note | [N5](#n5-locked-notes) |
| Sharing a note; opening a shared note | `notes/share-dialog.tsx`, `sync-runner.tsx` | Write with other people | [N6](#n6-sharing-a-note) |
| Quick Note | `notes/quick-note.tsx` | A note about what is open | [N7](#n7-quick-note) |
| Sync, encryption, import, export, two preferences | `notes/relay-dialog.tsx`, `import-dialog.tsx`, the More menu in `notes/index.tsx` | Set-up | [T5](#t5-notes) |

### 2.6 Settings

| Area or flow | Where it lives today | Brief |
|---|---|---|
| The page (ADR-0075) | `features/settings/index.tsx` | [T0](#t0-the-settings-page) |
| Accounts; the team member's card; sign out of a gateway | `features/accounts.tsx`, `oauth-sign-in.tsx`, `settings/index.tsx` | [T1](#t1-accounts) |
| Mail: images, mark as read, quoting, receipts, checking, the Screener and decided senders | `advanced-mail.tsx`, `screener-settings.tsx` | [T2](#t2-mail) |
| Signatures and templates | `writing-settings.tsx` | [T3](#t3-signatures-and-templates) |
| Calendar: calls, menu bar, second zone | `meeting-settings.tsx`, `menu-bar-settings.tsx` | [T4](#t4-calendar) |
| Notes (new section) | 2.5, last row | [T5](#t5-notes) |
| Shortcuts and gestures | `features/grammar.tsx` | [T6](#t6-shortcuts-and-gestures) |
| AI summaries and replies | `ai-settings.tsx` | [T7](#t7-ai-summaries-and-replies) |
| Notifications (today "New mail on your phone") | `push-settings.tsx` | [T8](#t8-notifications) |
| Appearance (new section; today one command) | `command-palette.tsx`, `next-themes` in `App.tsx` | [T9](#t9-appearance) |
| Team members | `team-members.tsx` | [T10](#t10-team-members) |
| Gateway updates | `gateway-updates.tsx` | [T12](#t12-about) (Server) |
| About and updates (desktop app) | `updates/about-section.tsx` | [T12](#t12-about) |

**Count.** 51 briefs: 10 across the app, 9 mail, 8 calendar, 5 contacts, 7 notes, 12 settings (T0 to T10 and T12; T11 now lives in T1 and T12).

---

## 3. The whole navigation

**The model in one sentence.** Four sections, each with a second level; Search and Settings are two more places; everything else opens over one of those as a pushed screen, a sheet or a dialog.

### 3.1 The places

| Level | Places | Phone (compact) | Medium | Desktop (expanded) |
|---|---|---|---|---|
| Sections | Mail, Calendar, Contacts, Notes | the icon tab bar | the sidebar as a rail | "APPS // 04" in the sidebar |
| Second level | Mail: lanes and accounts. Calendar: calendars, sets, Tasks, Booking links. Contacts: groups and clean-up tools. Notes: folders, tags, "Open a shared note…" | **the section sheet**: tap the page head (#6). The drawn Folders sheet is Mail's | the same list as a popover under the page head | the section group in the sidebar |
| Search | one place for all four kinds | the search button (drawn) | a rail item | a "Search" Nav Item above "APPS // 04" |
| Settings | 11 sections in four groups (T0) | the top-right button pushes Settings (T0's phone screen) | a rail item at the bottom | "Settings" pinned at the bottom of the sidebar |
| Create | message, event, contact, note, quick note | the create button; long press or swipe up opens quick create | the rail's icon-only create button: a click makes the section's item, a long press or right-click opens quick create | the primary button at the top of the sidebar; right-click or ⌘K for quick create |
| Outside the shell | first run, gateway sign-in, joining a team, the public booking pages | full screens in the focus frame (#1) | same | same |

Vale has no place that belongs to the whole app besides Settings, so nothing is listed first on Settings (decisions §8).

### 3.2 What opens where

One rule per kind of thing, so the same job looks the same in every section.

| Kind of thing | Phone | Medium | Desktop |
|---|---|---|---|
| **An item** (conversation, event, person, note) | pushed screen. `TopBar`: back, up to two icon actions, then More. No title at rest, as drawn; the small centred title appears once the page head scrolls away. Bottom row per #2 | pushed in the one content column. The way back is a back button in the status line's leading slot; the crumbs stay links (decisions §14) | the detail column beside the list. Exception: an event opened from Week or Month opens in a review dialog, 560 px (C2, Q2) |
| **A form** (compose, event, contact, split, smart group or folder, set, booking link, template, account) | full screen. Top row: close, the title (subtitle role, shown at rest as drawn), one primary Float Button (`checkmark`; `send--alt` for mail) | dialog | dialog: form 640, compose 720. Header: overline, the item's name as typed, close. Footer: Cancel (secondary), then the one primary. Exceptions as drawn: a contact and a task's Plan are edited in the detail column |
| **A menu** (overflow, snooze, send later, CHANGE on a row) | a sheet of Nav Items with a Sheet Header (#16). Exception as drawn: quick create is a menu above the create button | dropdown menu | dropdown menu |
| **A picker** (date, time, calendar, account, color, time zone) | sheet | popover with a `PopoverHeader` (#18) | popover |
| **A question before a loss** | sheet | dialog | dialog, question 480 |
| **A side panel** (the sender panel) | sheet | sheet | a third column when the detail column is at least 960 px wide; otherwise a sheet from the side |
| **A viewer or canvas** (attachment, sketch, scan) | full screen | dialog, viewer 960 | dialog, viewer 960; "More room" makes it full screen. The image viewer is full screen at every width |

**Picking one of a few** (decisions §5), in forms, settings and questions alike: up to four short choices are single-choice chips in the row; choices that each need a sentence are `RadioRow`s; five or more are a CHANGE action opening a menu (a sheet on a phone). Filter Chips that narrow a list or switch a view stay chips.

**Row actions** (decisions §10): every row with actions has an overflow button, shown on hover and focus with a pointer and always on touch. Right-click, the Menu key and Shift+F10 open the same menu.

**Stacking.** At most one sheet or dialog over a screen, plus one menu or picker over that. A form never opens a second form; a picker inside a form is a popover (a sheet over the full-screen form on a phone). A row in a section sheet that opens a form closes the sheet first; closing the form returns to the list.

### 3.3 The sidebar on desktop

Top to bottom, 204 px wide, as drawn, with two additions (Search, and an "All" row in two groups):

1. App Lockup, clear of the macOS window buttons (`leadingInset`).
2. The create button for the current section. On Search and Settings it keeps the last section's label, as drawn.
3. `NavItem` **Search** (`search` icon). Its mark slot shows the person's search key as a `Kbd` (NA2; default `/`).
4. **APPS // 04**: Mail, Calendar, Contacts, Notes. Counts only where the core has a real number (none today; W1).
5. The section's groups (X1). This middle part scrolls; items 1 to 4 and 6 stay put.
6. `NavItem` **Settings**, pinned to the bottom, with the update mark when one is ready (T12). The footer control slot beside it holds the collapse button (ADR-0073's choice, kept).

**Which item is current.** One per nav list. In the sidebar it is the place you are in: the group item when there is one (Inbox, All contacts, All notes, Tasks); otherwise the section's item under APPS (Calendar's views are not sidebar items, so "Calendar" is current). On Search, the Search item. On Settings, the Settings item; the Settings section list has its own current item (T0). Only these carry `aria-current`. The account choice and shown calendars are filters with their own roles (NA1), not places. Long names cut with `TruncatedText`.

**The rail** (medium width, or collapsed by choice): the mark, the icon-only create button, Search, the four sections, Settings, and the expand button. The groups are not in the rail; the page head is the switcher and opens them as a popover.

### 3.4 The phone chrome on undrawn screens

- **List screens** (every lane, calendar view, group, folder): the drawn top row, page head and bottom row with tabs. The whole page head is the switcher; so is the collapsed small title (decisions §7).
- **Pushed screens** drop the tab bar and use the detail bottom row (#2). The status strip stays above it.
- **Search** keeps the bottom row with the search button `current`. No tab shows active (decisions §6; Mobile / 04 leaves Mail marked).
- **Settings** has no bottom row, as drawn. A full-screen form has none either.
- **A strip on a screen with no bottom row** floats alone at the bottom, 16 px from each side. It is one bar.
- **Scrolled.** Every list screen follows the drawn scrolled state: small centred title, mark only, the tab bar shrunk to the active tab, the strip in the bottom row.
- **A second tap on the active tab** goes back to the tab's root, scrolls to the top and fetches again (#12, `onReselect`).
- **Short screens and folds** (844 × 390 and fold poses): the shell's short-screen chrome (#11), as Unicron builds it. Vale adds no rule of its own.

### 3.5 Reaching every place

Counted in taps from any list screen on a phone. Desktop is one less wherever the sidebar shows the target.

| To get to | Path | Taps |
|---|---|---|
| Another lane, calendar set, contact group or note folder | page head → row | 2 |
| Outbox, Team, Assigned to me, Screener | Mail → page head → row | 2 to 3 |
| A calendar range | the chips under the page head | 1 |
| Tasks, Booking links | Calendar → page head → row | 2 to 3 |
| Duplicates, Recently deleted, Restore | Contacts → page head → row | 2 to 3 |
| Cards or the map of notes; open a shared note | Notes → page head → row | 2 to 3 |
| Any settings section | top-right button → section | 2 |
| Add an account | page head → "Add an account…" (two or more accounts); or top-right → Accounts → provider | 2 to 3 |
| Search everything | swipe up on search, or search → ALL | 1 to 2 |
| Quick note about what is open | long-press create → Quick note | 2 |
| Keys and swipes | top-right → Shortcuts and gestures | 2 |

### 3.6 The app spec's "where does it go" questions, answered

| App spec question | Answer |
|---|---|
| 5. What opens the Folders sheet; the account swipe | The page head opens it. A sideways swipe on the head, starting 24 px clear of the left edge, steps the account: All, then each account. The overline names it (`INBOX // PERSONAL`) |
| 6. Where the desktop message actions live | a `Toolbar` on the meta line, right-aligned (M4) |
| 7. Desktop search entry point | the "Search" Nav Item, the search key, and ⌘K's last row (X2, X3) — decisions §6 |
| 8. Which sidebar level shows the current place | the deepest real place; one item per nav list (3.3) |
| 9. Does the sidebar collapse | yes, by choice, to the rail; it is the rail at medium width |
| 10. Tablet width | the desktop shell with the rail and one content column |
| 1. Flat Settings page or ADR-0075's list | `SettingsFrame` (decisions §5): drawn rows first on a phone, then every section (T0) |
| 2. Card week or time grid | both: cards by default, an "Hours" switch (C1, Q1) |
| 11. Edit a contact in the pane or a dialog | in the pane, as drawn (P3) |

---

## 4. Briefs

### 4.0 What every brief assumes

These hold everywhere unless a brief says otherwise. Names such as Theo, Mira and Dentist are the frames' sample content; they show a format and never go into product code.

- **Layers** follow [3.2](#32-what-opens-where).
- **Lists** are `ListRow`s under a `PageHead`, with `SectionHeader`s between groups. Selected is `primary-soft` with the 2 px edge. Row heights are the component's own (88, 92, 100, 120).
- **Details** are a `PageHead` or a `MetaList`, then `FieldRow`s (default size on desktop, stacked on a phone), then sections under `SectionHeader`s. No cards: rules and space.
- **One primary per screen or layer.** On a phone list screen it is the create button. In a form it is Save or Send. On desktop the sidebar's create button and one primary in the content column may share a screen, as Desktop / 01 and Desktop / 10 draw.
- **Long text.** A page-head title wraps to two lines, then is cut. Nav items, row titles and Field Row values are cut with `TruncatedText`; links and addresses are cut in the middle.
- **Loading.** A list shows skeleton rows (two bars, 20 px gap). A detail shows a title bar and three lines. Generic loading never uses the agent motion.
- **Empty.** `EmptyState`: overline, title, one line, one action at most. A list's overline is `{NAME} // 00`. A detail column with nothing chosen shows the section as overline, "Nothing open." and "Pick a … to see it here." Vale never picks the first row by itself.
- **Errors** (decisions §9). A field error is the Text Field error state with one helper line. A form whose save fails stays open with a compact critical Banner above the footer holding the server's words (NA7). A failed action outside a form (a toggle, a menu item) puts one critical line beside the control in the server's words, and the control returns to its old value. A failed read keeps the last good list with a critical Banner and "TRY AGAIN" above it; with nothing to show, `EmptyState tone="critical"` with "TRY AGAIN".
- **Toasts** (decisions §1, §12) are for finished actions. One action at most. 6 s with an action, 4 s without. Three at most. Bottom left of the content on desktop; the strip slot on a phone (NA6). No full stop; they name the thing ("Archived Cabin for the 20th").
- **Copying.** A COPY button shows "Copied" in place of its word for 2 s and raises no toast. A copy from a menu or a key raises a toast "Copied {what}". When the browser blocks the clipboard, a toast shows the label and the value, selectable, for 6 s.
- **Disabled** controls show their reason as a visible line tied with `aria-describedby`, and stay in the tab order (#37).
- **Working buttons** keep their label and show the loading state.
- **Keys.** Tab order is reading order. Esc closes the top layer. ⌘ or Ctrl + Enter runs a form's primary. Every icon-only control has a name and a tooltip. The fixed keys are in X7.
- **Gestures.** Every gesture has a plain path named in the brief. Full swipes run only actions the code can fully undo. Only mail rows and Outbox rows swipe. Leading swipes start 24 px clear of the edge. Signing in is always a button.
- **Needs-you.** Vale's needs-you is a `NeedsYou` block in the notice slot of the conversation it belongs to (M4, M5): one per screen, one solid action. Its title is a label (`NO REPLY YET`, `INVITATION // WED 11.18`), never a person's name or an event title, since the title role is mono capitals. No app-wide block and no strip (6.4, Q9).
- **Text that is kept in full.** "One line at most" applies to how-to text. Lines about safety, privacy or what cannot be undone stay in full, because Vale has no help pages to send them to.
- **Team member.** Notes belong to the gateway's owner, so a team member sees nothing about notes: no Quick note, no NOTES section, no Notes in quick create.
- **Screen reader.** Every list is labelled. The current row has `aria-current`. A sheet or dialog is named by its title and returns focus to what opened it. Toasts and status are polite live regions; errors are alerts.
- **Themes.** Graphite and Stone differ only through tokens, except the four places in 1.3.
- **Numbers and dates** (decisions §13). Counts: two digits (`07`), three from 100, a comma from 1,000; a mark on an icon caps at `99+`. Countdowns: `NN S` under a minute, `MM:SS` above. Dates in rows stay clock time as the frames draw (`09:14`, `WED`, `THU 11.12`) until Sean answers Q10. Sentences use the device's format.
- **Words** (decisions §12). "New {thing}" starts a create flow. "Add {thing}" attaches something that exists. "Create {thing}" is a form's yes when no better verb fits. No "Make", no articles in button words.
- **Icons** are named by job: the Carbon glyph the icon map gives, unless Figma shows one for that place.
- **Spacing.** 16 inside a group and 32 between groups; 12 and 24 in dense panes. The 4 px grid throughout.

### 4.1 Across the app

#### X1. The second level of each section

**Job.** Move between the places inside a section, and set what it shows.

**Entry.** Desktop: the sidebar. Phone and medium: the page head.

**Content, in reading order.** Every row is a `NavItem`. A mark shows only where named.

| Section | Group (overline) | Rows | Notes |
|---|---|---|---|
| Mail | `MAIL // FOLDERS` | Inbox · Screener · Unread · Starred · Snoozed · Waiting · Outbox · Archive | Screener shows while `ScreenerStatus.enabled` or its lane is open; its mark is `waiting`. Outbox is the working name (Q3); tone critical while a failed send is new (M7). No Drafts, Sent or Spam: the core has none (W7) |
| | `TEAM` | Assigned to me · Team | "Assigned to me" only with a shared inbox. "Team" hidden for a team member |
| | `ACCOUNTS // 02` | All · one per `Account.displayName` · Add an account… | From two accounts. A radio group named "Account" (NA1): a filter, not a place. `tone="critical"` when `lastError` is set, as drawn. "Add an account…" opens T1's provider list (decisions §7) |
| Calendar | one group per account (overline = the account's name), then `ON THIS DEVICE`, then `HOLIDAYS AND MORE` | one per `Collection.name` | Checkbox rows (NA1): checked = not `hidden`. `swatch` from 1.3. A `locked` mark when not `writable`. The first group's header action `add`: "Add calendars" (C5) |
| | `SETS // 02` | one per saved set · Save as set… | Picking a set applies it; toast "Showing {set}". Trailing action: delete (toast with UNDO) |
| | `PLAN` | Tasks · Booking links | Places (C6, C7) |
| Contacts | `GROUPS // 05` | All contacts · one per label · one per smart group · New smart group… | Marks: All = the list length; a label = `ContactLabel.count`. Smart groups carry a trailing edit action |
| | `CLEAN UP` | Duplicates · Recently deleted · Restore contacts | Duplicates' mark = its sets, above 0 |
| Notes | `FOLDERS // 04` | All notes · Pinned · one per smart folder · New smart folder… · Archive · Open a shared note… | Smart folder mark = `NoteFolder.count`; trailing edit action. "Open a shared note…" opens N6's small form, at every width |
| | `TAGS // 06` | one per tag | One tag at a time. A tag narrows the open folder; the overline then reads `{FOLDER} // {TAG}`. Picking the current tag clears it |

**Phone.** A sheet at content height (up to 75% of the screen, then it scrolls). `SheetHeader`: overline `MAIL // PERSONAL` (the section, then the account or filter in force), title "Folders" (Mail, Notes), "Calendars" or "Groups", close. Picking a place closes the sheet; toggling a calendar does not. A row that opens a form closes the sheet first (3.2). Last, under `SectionHeader` "MORE", phone only:

- Mail, where `syncNow` exists (the desktop app): `FieldRow` LAST CHECKED · the time from `Account.lastSync` · action "CHECK AGAIN" (the plain path for pull to refresh).
- Calendar: `ToggleRow` "Hours" (C1).
- Notes: `FilterChipGroup` VIEW: LIST · CARDS · MAP (N1).

**Medium.** The same content as an `AdaptivePopover` under the page head, 320 px wide.

**States.** A place that no longer exists (a deleted label) falls back to the section's first place. Calendars loading: three skeleton rows in the group.

**Keys and screen reader.** The sidebar is a `nav` named "Vale". Each group is a labelled list. `aria-current="page"` on the one current place. The page head button reads "Inbox, Personal. Change folder or account."

**Keeps and changes.** Keeps every lane, label, smart group, folder, tag, set and tool. They leave each view's header (tabs, chips, a "Calendars" button, a More menu) for one place per width. The account `NativeSelect` becomes the Accounts group. One calendar group per account departs from the drawn single `CALENDARS // 03` group, to match the code (6.3).

#### X2. Search

**Job.** Find one thing by typing, whatever kind it is.

**Entry.** Phone: the search button (scope as below); a swipe up on it (scope All). Desktop: the "Search" Nav Item, or the person's search key (`mail.search`, default `/`), which now works from every section; ⌘K's last row "Search everything for …". The inline search fields in the Mail, Contacts and Notes lists go.

**Flow.** 1 Open: the field has focus and the scope chips show. 2 Type: results update as you type (deferred, as today). 3 Pick a result: it opens. 4 Back returns to the results with the query kept.

**Layout, both widths.** The list column (desktop) or the screen (phone), in order:

1. `SearchField`, label `SEARCH MAIL` / `SEARCH STARRED` / `SEARCH CALENDAR` / `SEARCH CONTACTS` / `SEARCH NOTES` / `SEARCH EVERYTHING`, following the chip. It is the focal point. On a phone it sits under the top row (back button left, as drawn), with the bottom row kept.
2. `FilterChipGroup type="single" scroll`: [the lane] · ALL · MAIL · CALENDAR · CONTACTS · NOTES. The lane chip ("STARRED", "INBOX") shows only when Search opened from a mail lane, and starts selected: it keeps today's search inside one lane. From Calendar, Contacts or Notes, that kind's chip starts selected; from anywhere else, ALL. Each chip shows its count once its query has returned every row; none while more pages remain. A team member sees no chips.
3. `SectionHeader` `RESULTS // NEWEST FIRST`, with the count when it is known.
4. Results, by scope. Matched words are marked with `Highlight` (#45) in titles, subjects, previews and snippets.

| Scope | Query (all exist today) | Row |
|---|---|---|
| A lane | `listMessages` with `search` on that lane | as M1 |
| Mail | `listMessages` with `search` on Inbox, Snoozed, Archive, Waiting, Starred, and Screener while it is on; merged by `sortAt`, one row per `threadId`. X1's account choice applies. Each lane's first page is the core's default (200 rows); reaching the end fetches the next page of every lane that has one | as M1 |
| Calendar | `listOccurrences` 30 days back to 90 ahead; title or location contains the words | `CalendarEvent` with the date in the mono line, under `EVENTS // 30 DAYS BACK, 90 AHEAD` |
| Contacts | `listContacts(q)` | inline: name, first email |
| Notes | the notes query with `search` (includes text found in images) | inline: title, snippet |
| All | the four kinds, three rows each, each under its own `SectionHeader` with "SHOW ALL" (selects that chip) | as above |

Desktop: the result fills the detail column as it would in its section. Breadcrumb `SEARCH // MAIL`; status `03 RESULTS`. Phone: the result is a pushed screen.

**States.** Nothing typed: the field and chips only (Vale stores no recent searches). Searching: skeleton rows. No match: 5.2. A gateway that cannot be reached: the 4.0 rule.

**Keys.** ↑ and ↓ move through results; Enter opens. Esc clears the field; Esc again leaves Search for where you came from.

**Screen reader.** The count is announced politely once it settles. The chips are a radio group named "Search in".

**Keeps and changes.** Keeps search inside a lane, and search for mail, people and notes. Adds events, all mail and All. The drawn chips FROM and HAS ATTACHMENT are left out: `MessageQuery` has no such filter (W3). Places and settings are not in the results; ⌘K has them.

#### X3. Command menu

**Job.** Do or reach anything by name from the keyboard (decisions §6).

**Entry.** ⌘K or Ctrl+K anywhere except while writing a message (as today).

**Layout.** `AdaptiveDialog`, form 640, in the top third of the window. `Command`: input "Type a command or search…", then groups under mono overlines. A key shows at the right of its row.

| Group | Items |
|---|---|
| `CREATE` | New message · New event · New contact · New note · Quick note [about …] (⌥N) · Open a shared note… |
| `MAIL` | every lane in X1 |
| `GO TO` | Mail · Calendar · Contacts · Notes · Tasks · Booking links · Duplicates · Recently deleted · Restore contacts · Search (the search key) · Missed reminders (only once X5's list was raised this session) |
| `SETTINGS` | Settings (⌘,) · each section by name · Add an account… · Keyboard shortcuts (?) |
| `VIEW` | Theme: System · Theme: Stone · Theme: Graphite · Show hours or Hide hours · Collapse sidebar or Show sidebar (⌘\) |
| `VALE` (desktop app only) | Check for updates · Restart to update (when one is ready) · Reload app |
| last row, while typing | Search everything for "…" (opens X2 with scope All) |

A team member sees MAIL, Search and their three settings sections. Notes items are not shown to them.

Footer line, `type-meta`: "`?` lists every key."

**States.** One highlighted row. No empty state: the last row is always there while typing.

**Keeps and changes.** Keeps every command. Adds the settings sections, places and keys that had no command. "Use light mode" and "Use dark mode" become the theme's names.

#### X4. Status and messages

**Job.** Say what Vale is doing and what went wrong, without stopping the person.

**The five channels in Vale** (decisions §1).

| Kind | Where it shows in Vale |
|---|---|
| Live | the phone strip (`Accessory`); the desktop status line (`StatusItem`) |
| Finished | a toast (4.0) |
| Waits on you | a `NeedsYou` in the conversation it belongs to (M5); no app-wide block or strip (6.4) |
| Broken, and the person can fix it | one critical `Banner` at the top of the section it affects |
| News that can wait | none today. Due reminders are toasts: the one stated exception (X5) |

**Live and steady states.**

| Event (source) | Phone strip (`Accessory`) | Desktop status line | Ends |
|---|---|---|---|
| Checking for mail, asked for (`syncNow` pending) | live · `SYNCING // PERSONAL + WORK` · "Checking 2 accounts" (as States / 04) | live · `CHECKING // 2 ACCOUNTS` | when it returns; no toast |
| First sync of an account (`lastSync` null) | live · `FIRST SYNC // WORK` · "Fetching mail" | live · `FIRST SYNC // WORK` | the first `lastSync` |
| Sending, in the undo window (`queueSend`, `UNDO_SECONDS` = 10) | live · `SENDING // 08 S` · the subject · UNDO · segmented `progress`, 10 segments | live · `SENDING // 08 S` · UNDO · `progress` | 10 s, then the toast "Sent {subject}" |
| Offline (`navigator.onLine` false) | neutral · `OFFLINE` · "Last synced 09:16" | neutral · `OFFLINE // LAST SYNCED 09:16` | back online |
| An account stopped syncing | the Banner below | critical · `WORK // NOT SYNCING SINCE 09:16` (as Desktop / 05) | the account syncs |
| Updating the server (T12) | live · `UPDATING SERVER` | live · `UPDATING SERVER` | the server is back |
| Nothing live | no strip; scrolled: the drawn place strip, meta `{LANE} // {ACCOUNT}`, title the newest conversation's subject | the screen's own fact, as drawn (`SYNCED // 09:16`, `NOV 09 – NOV 15`, `148 PEOPLE`, `EDITED 08:40`) | — |

- **Two sends in one window.** The strip and the line show the newest: `SENDING // 2 MESSAGES // 08 S`. UNDO takes back the newest. Every send in its window is also a row in the Outbox's SENDING section with its own UNDO (M7).
- **Scrolled.** In the bottom row the strip shows `08 S` and UNDO only.
- **Every phone screen** shows the sending strip during its window, including Settings and full-screen forms (3.4).
- **⌘Z or Ctrl+Z**, while a window is open and focus is not in a text field, takes back the newest send.
- **The strip's text area is a button** (NA5). A tap or a swipe up opens the Outbox while sending and the Folders sheet while syncing. UNDO is its own button beside it.
- **In Mail the idle status line is a button**: "Check again" (where `syncNow` exists). Tooltip "Check for new mail". Background checks are silent; only the time changes.
- The status line shows two items at most: the live one first, then the screen's own fact.

**Banners (one per section; the first that applies).**

| Where | When | Title · body · action |
|---|---|---|
| Mail | an account has `lastError` | as drawn (Mobile / 07, Desktop / 05). "SIGN IN" for an OAuth account; otherwise "OPEN ACCOUNTS" |
| Mail | a new failed send (M7) | "Not sent: {subject}" · `OutboxItem.error` · "EDIT"; with two or more, "{N} messages not sent" · "OPEN OUTBOX" |
| Calendar, Contacts | an account has `davError` | "{Account} calendars didn't sync" (or "contacts") · `davError` · "OPEN ACCOUNTS" |
| Notes | the relay state is `error` | "Notes didn't sync" · the relay's error · "OPEN SYNC" (T5) |
| Any list | a read failed and a last good list exists | "Couldn't load {place}" · the error · "TRY AGAIN"; with nothing to show, the critical empty state (5.2) |

**Offline, honestly.** The desktop app keeps a local store, so lists stay readable and changes queue. The web app on a gateway has nothing local: a failed read follows 4.0. The demo needs no network and never shows "Offline".

**Screen reader.** The strip and the status line are `role="status"`. UNDO is a real button; the seconds left are announced once, not every second.

**Keeps and changes.** Keeps every message the app gives today. "Sending… Undo" moves from a toast to the strip and line (decisions §1). Sync errors move out of Settings into the section they affect. Adds "Offline" from the browser's own signal. An update that is ready no longer raises a toast (T12).

#### X5. Reminders and alerts

**Job.** Tell the person something is about to start, or a note has come back.

**Entry.** `ReminderWatcher` (core event `reminder`), and once on start for what came due while Vale was closed.

These are the stated exception to the toast rules (decisions §1): they are timed, so they show for 15 s, and missed ones stay until closed.

| Kind (`DueReminder`) | Toast title | Line | Action |
|---|---|---|---|
| Event alert | the event title | "In 30 min · 16:30 · Sierra Dental, Roseville" | OPEN |
| Time to leave (`leave`) | "Time to leave: {title}" | "Starts in 30 min · 16:30 · {location}" | OPEN |
| Note reminder (`noteId`) | the note title | "From your notes" | OPEN |
| Missed, one | "Missed: {title}" | "Started 12 min ago · 16:30" | OPEN; stays until closed |
| Missed, two or more | "{N} reminders came due while Vale was closed" | — | SEE; stays until SEE or close |

OPEN jumps to the event or note (`jumpTo`). SEE opens a sheet or question-size dialog titled "Missed", listing each as a `CalendarEvent` or note row. The list is kept for the session; ⌘K → "Missed reminders" opens it again. The desktop shell's system notification is unchanged.

**Keeps and changes.** Keeps every reminder. Several missed reminders become one toast and a list, not a pile of toasts.

#### X6. Confirmations and undo

**Rule** (decisions §10). If the code can undo it, do it and offer UNDO in a toast. Ask first only when it cannot be undone. A question is a `ConfirmDialog`: question 480 on desktop, a sheet on a phone. The yes repeats the verb. Focus starts on Cancel, so Enter never runs the yes by accident.

| Action | Today | Design |
|---|---|---|
| Archive, snooze, bundle archive, screen out, let in, delete a template, delete a scheduled message, archive a note, delete a note, delete a contact (30-day holding place), restore contacts, mark a task done | toast with Undo | the same; the toast names the thing |
| Delete a split, a smart group, a smart folder or a calendar set | toast, no undo | toast with UNDO, which saves the kept input again (the create calls exist) |
| Clear a sketch | at once | no question: the sketch's own Undo takes it back (N3) |
| Remove an account | `window.confirm` | "Remove {address}?" · "Mail on the server is not affected." · REMOVE |
| Remove a team member | asks | "Remove {name}?" · "They're signed out now. What's assigned to them goes back to nobody." · REMOVE |
| Delete an event | at once, no undo | "Delete {title}?" · DELETE. A repeating event adds three `RadioRow`s (NA4): "This event" ("Only Wed 11.18."), "This and following" ("Wed 11.18 and every one after it."), "All events" ("The whole series.") |
| Merge duplicates | at once | "Merge {N} cards into {name}?" · "The other cards go to Recently deleted. Merged details can't be split again." · MERGE |
| Remove a note's lock | at once | "Remove the lock?" · "The note's text is no longer sealed." · REMOVE |
| Stop sharing a note or a conversation | at once | "Stop sharing?" · "The link stops working." · STOP SHARING |
| Block a sender | at once | "Block {name}?" · "Their mail goes straight to the archive." · BLOCK |
| Cancel a booking (visitor's page) | asks | "Cancel this booking?" · CANCEL BOOKING |
| Turn on end-to-end encryption | a step with three lines | T5 (NA4) |
| Close a form with changes | the form is lost | "Discard changes?" · DISCARD · KEEP EDITING (KEEP EDITING is the Cancel and takes focus) |

**When "Discard changes?" is asked.**

- **A message:** whenever it holds any recipient, subject, text or file. This covers a message reopened by Undo send.
- **A message reopened from the Outbox** (EDIT on a scheduled one): closing it unchanged puts it back at its time, with the toast "Back in Outbox for Tue 09:00". Closed with changes, it asks; DISCARD puts the original back at its time.
- **Any other form:** when a value differs from when it opened.
- **An in-pane form** (a contact, a task's Plan): any move away asks too: another row, a sidebar item, a jump (a link, a toast's OPEN), a key that moves rows, a section switch.

#### X7. Keyboard shortcuts list

**Job.** Look up a key.

**Entry.** `?` anywhere outside a field; ⌘K → Keyboard shortcuts.

**Layout.** `AdaptiveDialog`, form 640. Header: overline `KEYS`, title "Keyboard shortcuts". Body: `SectionHeader`s EVERYWHERE, MAIL, CALENDAR; under each, `FieldRow`s with the key as a `Kbd` in the label and what it does as the value ("E" · "Archive"). Two columns from 600 px. MAIL and CALENDAR come from `useKeyBindings` (the person's own). EVERYWHERE lists: the search key (the person's) · ⌘K Commands and search · ⌘, Settings · ⌘\ Collapse or show the sidebar · ⌥N Quick note · `?` This list · ⌘Z Take back a send (while its window is open) · Menu key or Shift+F10 A row's menu · Esc Close the top layer. Footer: one secondary button "CHANGE KEYS AND SWIPES" → T6. No primary.

**Keeps and changes.** Same content as today, plus the new fixed keys, in the new parts.

#### X8. First run and adding an account

**Job.** Get from an empty app to mail arriving, in as few steps as the provider allows.

**Entry.** First run: no account, not a team member, not the demo, and the person has not chosen "Not now" (kept per device). Later: Settings → Accounts runs step 2 inside the Settings column (T1), not in the focus frame.

**Flow and screens** (focus frame #1: 432 px, the App Lockup at the top of the column, folio `STEP 01 // 02`):

1. **Choose.** `PageHead`: overline `WELCOME`, title "Add your first account." One line on where mail and passwords are kept (T1's sentence for this build). Then six `NavItem` rows: Gmail · Outlook / Microsoft 365 · iCloud · Fastmail · Other (IMAP) · Other (JMAP). A provider this build cannot sign in to is `disabled` with its reason as a visible line (#37). Below: "Calendars and notes on this device work without an account." and a text button "NOT NOW", which enters the app. No primary on this step: each row is the action (decisions §4 allows this exception).
2. **Sign in.** Folio `STEP 02 // 02`, title "Add {provider}".
   - *Password providers:* `TextField`s EMAIL ADDRESS · NAME ON SENT MAIL · the provider's secret (`APP-SPECIFIC PASSWORD`, `API TOKEN` or `PASSWORD`) with its helper line and link. "Other" adds server fields under `SectionHeader`s INCOMING (IMAP) and OUTGOING (SMTP): SERVER · PORT · SECURITY; JMAP adds SESSION URL · USERNAME. Calendars and contacts: an optional second password or two server addresses, under "CALENDARS AND CONTACTS", only where the preset asks. Primary "ADD ACCOUNT"; helper under it "Checked before saving."
   - *Gmail and Outlook:* the first line "You'll sign in on {company}'s page in your browser. This app never sees your {company} password." Then three lines of what Vale will be able to do (the real scopes), and an optional EMAIL field with the provider's helper (it fills in their page). A compact info Banner when the provider will show a warning page. Primary "CONTINUE IN BROWSER". While waiting it shows its loading state, label kept, with the line "Finish signing in in your browser" and a text button "CANCEL". Under the primary, a text button "USE YOUR OWN CLIENT" (built-in client) or "CHANGE CLIENT" (own client). It opens the client form: CLIENT ID and CLIENT SECRET with the real instruction lines, primary "SAVE CLIENT", and a text button "REMOVE CLIENT" for a saved one. A build with no sign-in set up opens on that form.
3. **Done.** No third screen. The Inbox opens with the strip `FIRST SYNC // {ACCOUNT}` and the toast "Added {address}".

**Phone.** The same screens; the primary is a full-width button at the bottom, above the keyboard.

**States.** Wrong password or server: the form stays, with the server's message in a compact critical Banner (NA7). Browser sign-in closed or refused: back to step 2 with the message.

**Keeps and changes.** Keeps every provider, field and note in `accounts.tsx` and `oauth-sign-in.tsx`, including the own-client form and its remove. First run becomes its own screens (decisions §4). The Mail empty state "Add your first account." stays for a person who chose "Not now".

#### X9. Gateway sign-in and joining a team

**Job.** Get through the gateway's door (web only).

**Screens** (focus frame #1).

| Screen | When | Fields | Primary |
|---|---|---|---|
| Sign in | the gateway asks | `EMAIL` (helper "Only if you were invited to the team.") · `GATEWAY PASSWORD`, or `PASSWORD` once an email is typed (the owner's helper "The GATEWAY_PASSWORD it was started with.") | SIGN IN |
| Join | `/join#<code>` | `CHOOSE A PASSWORD` (helper "At least 12 characters.") | JOIN |

**States.** Wrong password: the field's error, "That isn't the gateway password." or "That isn't your password." (decisions §4). A used or expired invitation: `EmptyState tone="critical"`, "This invitation has ended.", "Ask for a new link." Busy: the button's loading state.

**Keeps and changes.** Same fields and rules. New frame.

#### X10. Limited shells and quick create

- **Team member** (`isMember()`): Mail only. Desktop: the APPS group is hidden; the sidebar shows the Mail groups. Phone: no tab bar (#12); search and create stay. Search has no scope chips. Settings shows Accounts (the member card), Shortcuts and gestures, and Appearance. Nothing about notes (4.0).
- **Demo** (`DEMO_APP`): a compact info Banner on every screen, pushed screens too: on desktop pinned above the status line; on a phone under the top row. "You're exploring the demo. Nothing here is real." · action "RESET THE DEMO" (clears what the demo saved and starts it over, as today). Not dismissible. See 6.4 on the word.
- **Quick create** (States / 03) gains a fifth row, "Quick note" (N7), named for what is open ("Quick note about Dentist"). Not for a team member. Plain paths: desktop, a right-click on the create button or ⌘K; phone, each kind is its section's create button, and "Quick note" is in every item's More sheet.

### 4.2 Mail

#### M1. Mail lists beyond the Inbox

**Job.** Read any lane the way the Inbox reads, and tell rows apart without opening them.

**Entry.** X1. The command menu. A jump from a person or a note.

**Page head.** Overline `{LANE} // {ACCOUNT}`: the chosen account's name, `ALL ACCOUNTS`, or nothing with one account. No unread count: the core has none (W1). Title: the lane's name ("Unread", "Starred", "Snoozed", "Waiting", "Archive", "Screener", "Assigned to me", "Team", "Outbox"). The Inbox keeps the drawn "Today" and its date.

**The row** is the drawn `ListRow layout="message"`, plus what the frames leave out. All of it is real today.

| Part | Shows | From |
|---|---|---|
| Sender | the sender's name; "To {name}" for your own sent mail | `from`; `sentTo` when `mailbox` is "Sent" |
| Count | messages in the thread, after the sender, mono (`03`), only above 1 | `threadCount` |
| Time | as drawn. Snoozed lane: a `time` icon and when it returns. Waiting lane: a `notification` icon and when the reminder fires | `sortAt`; `snoozedUntil`; `followUpAt` |
| Unread | the drawn square | `seen` false |
| Subject, preview | the subject, or "(no subject)"; preview up to two lines | `subject`, `preview` |
| Marks | `star--filled`, then `attachment`; 16 px, right-aligned on the subject line | `flagged`, `hasAttachments` |
| Tag | `Badge` "NO REPLY YET" before the subject, Inbox only, once a reminder has come due | `followUpAt` ≤ now |
| Account | the account name as a mono label after the time, only with two or more accounts and All chosen | `accountId` |

No face in the row, as drawn (Q8).

**Row actions** (3.2): the overflow button (hover and focus; always on touch), right-click, the Menu key or Shift+F10: Archive ("Move to Inbox" in the Archive lane) · Snooze ▸ · Star · Mark read or unread · Remind me in 3 days · Always in Newsletters.

**Desktop.** List column and detail column, as Desktop / 01.

**Phone.** As Mobile / 01. Swipes as States / 01, driven by the person's mapping (ADR-0025). The four stored slots fill the four drawn tiles:

| Tile | Stored slot | Shows by default |
|---|---|---|
| Leading (swipe right) | `right` | READ |
| Trailing, outer; a full swipe runs it | `left` | ARCHIVE |
| Trailing, middle | `leftLong` | SNOOZE (until tomorrow) |
| Trailing, inner | `rightLong` | STAR |

A tile names what it will do: READ or UNREAD, ARCHIVE or INBOX, STAR or UNSTAR, SNOOZE, REMIND, NEWSLETTERS. A slot set to "Nothing" shows no tile. A full swipe runs only archive, read, star or snooze (each has a toggle or an Undo); "Remind" and "Always in Newsletters" open the row and stop. The defaults and the slot move are Q4. On the Inbox, above the first conversation, at most: the critical Banner (X4), the chips row (M2), then two compact rows (`ListRow size="compact"`): the Screener pointer (M3) and the newsletter bundle (M2).

**States.**

| State | What shows |
|---|---|
| Loading | five skeleton rows |
| Empty lane | `EmptyState`, copy per lane in 5.2. Only the Inbox has an action ("OPEN ARCHIVE", as drawn) |
| Loading more | three skeleton rows at the end; no "end of list" marker |
| A row leaves the lane while open | the conversation stays open; the row goes |
| Long sender or subject | cut with `TruncatedText` |
| No account | `EmptyState`: "Add your first account." · "ADD ACCOUNT" → X8 step 1 |

**Gestures.** Pull down on the list checks for new mail (where `syncNow` exists). Plain paths: "CHECK AGAIN" in the Folders sheet and the status line button (X4).

**Keys.** The person's keys for next, previous, archive, star, unread, snooze, remind, compose and search (X7). Enter opens the focused row.

**Keeps and changes.** Keeps every lane and row fact. Lanes leave the tab strip for X1. The avatar and per-area accent colors go. `VirtualList`'s row estimate must match the new heights (100 and 120).

#### M2. Inbox filters, splits and the newsletter bundle

**Job.** Narrow the Inbox to one kind of mail in one tap.

**Layout.** Under the Inbox page head, on both widths, one `FilterChipGroup type="single" scroll` (#25): ALL · PEOPLE · UPDATES · NEWSLETTERS · one chip per split (`Split.name`, with `SplitCount.unread` as its count when above 0). Trailing action `add`: "New split". When a split's chip is active, a second trailing action: "Edit split". Only on the Inbox lane.

**The newsletter bundle** (`InboxOverview.bundle`, while ALL is chosen): the first row of the list, `ListRow size="compact"`: title "Newsletters", the sender names (`senders`) in the detail line, `threads` as the count, the unread square when `unread` is above 0, `latest` as the time. A tap chooses NEWSLETTERS. Its overflow button (at every width), the row menu and the trailing swipe hold MARK READ and ARCHIVE ALL (outer; a full swipe runs it, since "Archived 12 newsletters" has UNDO).

**The split form** (form layer). Title: the split's name as typed, or "New split". One line: "Mail must match everything you fill in."

| Field | Part | From `SplitInput` |
|---|---|---|
| NAME | Text Field | `name` |
| FROM | `ChipField`; helper "An address, or a domain with @ in front." | `senders` |
| SUBJECT HAS | Text Field | `subject` |
| ACCOUNT | Field Row · "Any account" or a name · CHANGE | `accountId` |
| Only with attachments | Toggle Row | `hasAttachments` |
| Keep out of All | Toggle Row, "Its mail shows only in this tab." | `exclusive` |

Footer: "DELETE" as a text button on the left when editing; Cancel; primary "CREATE SPLIT" or "SAVE". Delete toasts "Deleted {name}" with UNDO (X6).

**States.** No splits: the four fixed chips and the `add` action. A category with no mail: 5.2.

**Keeps and changes.** Keeps categories, splits, counts, the bundle and both its actions at every width. "Make a split for this sender" in the conversation menu becomes "New split for {domain}" and opens this form filled in.

#### M3. The Screener

**Job.** Decide once whether a new sender gets into the inbox.

**Entry.** The Screener lane (X1). On a phone, a pointer row at the top of the Inbox while `ScreenerStatus.waiting` is above 0: `ListRow size="compact"`, title "Screener", detail "3 new senders waiting". On desktop the sidebar's Screener item carries the count instead.

**The lane.** Page head: overline `SCREENER // 03 WAITING` (a real count), title "Screener". Rows as M1. Fixed swipes, as today: leading LET IN, which a full swipe runs, because its Undo is complete; trailing SCREEN OUT, which opens and stops, because screening out also archives the sender's mail and Undo leaves that mail archived.

**The conversation, opened from the lane.** The notice slot (M4) holds a neutral notice, not a needs-you (Q9): `SectionHeader` NEW SENDER, the line "Let {name}'s mail into your inbox?", and two secondary buttons, LET IN and SCREEN OUT. LET IN keeps the conversation open. SCREEN OUT closes it.

**Results.** Both, by swipe or button, toast with UNDO: "{Name} can reach your inbox" and "Screened out {name}" ("Mail already archived stays in Archive" in the second's line). The way back later: "Screen out sender" in the conversation's More menu, or LET IN AGAIN in T2.

**States.** Screener off and empty: the lane is not listed. On and empty: 5.2.

**Keeps and changes.** Same behavior. The question becomes a calm notice in the standard slot.

#### M4. The conversation

**Job.** Read a thread and act on it. The message is the focal point.

**Entry.** A row in any lane or in Search; a jump from a person, an event or a note.

**Desktop, the detail column, top to bottom.**

1. **Meta line.** Left: `MetaList`, as drawn for one message (FROM · RECEIVED · ATTACHED). For a thread: FROM (the newest sender who is not you) · MESSAGES (`05`) · LATEST · ATTACHED (files across the thread, left out at 0). The FROM value is a button that opens the sender panel (M5). Right, on the same line: `Toolbar` (#35): Archive ("Move to Inbox" in the Archive) · Snooze (pressed and named "Unsnooze" in the Snoozed lane) · Star · Mark unread · More.
2. **Title.** The subject, `type-title`. Under it, one mono line when there is something to say: the account label (with two or more accounts) and `REMINDER FRI 09:00 IF NO REPLY`.
3. **The notice slot.** One place, under the title. It holds the first that applies: the Screener notice (M3), the follow-up-due block, the invitation block (M5). A second waiting thing is a row under `SectionHeader` "WAITING ON YOU" right below the block, and the block's title ends `// +1` (decisions §2).
4. **Summary**, when asked for (M5).
5. **Messages, oldest first.** No cards.
   - *Collapsed:* a `ListRow size="compact"` with a hairline under it: sender, one line of preview, an `attachment` mark, mono time. It is a button.
   - *Open:* a head line (Initial Tile S with the sender's photo when the contact has one · the sender · "to {names}" in caption · the full date and time in mono · a `Badge` "SENT" on your own · UNSUBSCRIBE when the message offers it), then the body in `type-body`, at most 720 px wide, then its attachments as `FileChip`s (#30): type tag, name, size; press to preview; a trailing Save.
   - The newest message and anything unread start open, as today.
   - *HTML mail* renders in the existing sandboxed frame, ground and ink from the theme. In Graphite the existing inversion follows the app's theme, not the system's. Blocked images: a compact info Banner above that body, "Remote images are blocked." · "LOAD IMAGES".
   - What a message carries (invitation details, signature, shared link) sits in that message (M5).
6. **After the messages:** a ghost button "SUGGEST REPLIES" (with AI set up); then the team block (M9); then `SectionHeader` NOTES with linked notes and "QUICK NOTE" and "NEW NOTE" (not for a team member).
7. **Pinned at the bottom:** `Composer`, "Reply to {first name}", as drawn. It replies to the message the Reply item would, quoted and signed by the same rules (`replyDraft`, `MailPrefs`), through `queueSend`, so undo works. Its second leading action, "expand", opens M6 with the text carried over. This is the screen's only Composer.

**The More menu** (`AdaptiveMenu`): Reply in full · Forward · Remind me if no reply… (only when the thread has mail you sent; "Cancel reminder" once set) · Summarize (with AI set up) · Share with teammates… (not for a team member) · About {sender} · Unsubscribe… (when offered) · Quick note about this (not for a team member) · then under the sender's name: Always in People / Updates / Newsletters (one checked) · New split for {domain or "this sender"} · Screen out sender · Block sender.

**Phone.** As Mobile / 02. `TopBar`: back · Archive · More. The More sheet holds Star, Snooze ▸, Mark unread, then the menu above. The `MetaList` wraps to two columns when a value is long. The bottom row is the Composer (#2).

**Attachment preview** (viewer 960). Header: overline `PDF // 84 KB`, the file name as title, close. Body: the image, PDF or text. Footer: one secondary button "SAVE". Cannot preview: "No preview for this kind of file." and SAVE.

**States.**

| State | What shows |
|---|---|
| Nothing open (desktop) | `MAIL` · "Nothing open." · "Pick a conversation to see it here." |
| Loading | a title bar and three lines |
| Gone | `EmptyState`: "That conversation is gone." |
| Saving a file | the chip's `busy` state; then the toast "Saved {file name}" |

**Keys.** The mail keys act on the open conversation. Enter or Space opens and closes a collapsed message. Esc closes the conversation.

**Screen reader.** Each message is a region named "Message from {name}". A collapsed row has `aria-expanded`. The toolbar is one Tab stop.

**Keeps and changes.** Keeps threads, HTML mail, image blocking, attachments, every toolbar action, the sender menu, and the face in each message head. Ten toolbar buttons become four plus More. The Reply and Forward buttons give way to the Composer and the menu. Message cards become rows and rules.

#### M5. What a message carries

**The needs-you block** (notice slot, M4). Title is a label; the body holds the names.

| Thing | When | Block |
|---|---|---|
| **Follow-up due** | a reminder you set has passed with no reply | title `NO REPLY YET` · body "You asked to be reminded Fri 09:00." · solid "DONE" (archives, with UNDO) · text "REMIND AGAIN" (M8) |
| **Invitation, not answered** | `invite.method` is "request", not `outdated`, no `myStatus` | title `INVITATION // WED 11.18` · body "{title}, 16:30 – 17:15, {location}" · solid "ACCEPT" · text "MAYBE" and "DECLINE" (#40). If Sean says one text action (Q9): "OTHER ANSWERS", a menu of Maybe and Decline |

A second waiting thing is a `ListRow` under "WAITING ON YOU": the follow-up as "No reply yet", trailing action DONE, with REMIND AGAIN in its overflow menu; an invitation as its title, trailing action RESPOND (a menu of the three answers).

**The invitation inside its message** (from `invite-card.tsx` and `invite-planning.tsx`; one row per method and state).

| Method and state | Design |
|---|---|
| "request" | Field Rows: WHEN · "Wed 11.18 // 16:30 – 17:15" · PROPOSE NEW TIME (not for a repeating event); once proposed, the value "You proposed Thu 11.19 // 10:00 – 10:45" and PROPOSE ANOTHER · WHERE · ORGANIZER · "{name} // 4 invited, 2 going" · YOUR CALENDAR · "Nothing else on your calendar then", or "{title} 16:00–16:45" with a `Badge tone="warning"` CLASH (and "and 1 more") · CALENDAR · the calendar it will go into · CHANGE (only while it is not in your calendar and more than one is writable). Then the call rows from C2 when `invite.meeting` is set |
| "request", answered | no block. Field Row YOUR ANSWER · "Going", "Maybe" or "Not going", then "in your calendar" when `eventId` · CHANGE (a menu of the three) |
| "request", `outdated` | no block; one caption "Your calendar has a newer version of this event." |
| "cancel" | `SectionHeader` CANCELED EVENT · "{organizer} canceled this event." · WHEN · secondary "REMOVE FROM CALENDAR" when `eventId`. Toast "Removed {title} from your calendar" |
| "reply" | `SectionHeader` REPLY · "{name} accepted your invitation" (or "said maybe to", "declined") · the guest's note as a quote · secondary "UPDATE YOUR EVENT" when `eventId`. Toast "Updated {title}" |
| "counter" (you organize) | `SectionHeader` NEW TIME PROPOSED · "{name} proposed a new time" · Field Rows NOW (the old time, struck through) and PROPOSED · the guest's note as a quote · the YOUR CALENDAR row · then one of: secondary "ACCEPT NEW TIME" and "KEEP ORIGINAL"; the caption "You moved the event to this time" or "You kept the original time" once answered; "This event isn't in your calendar any more." without `eventId` |
| "declinecounter" | one line "{organizer} kept the original time." |

Answer toasts: "Accepted {title}" (with " · added to {calendar}" when it was added), "Replied maybe to {title}", "Declined {title}", "Moved {title} and told everyone", "Kept the time and told {name}".

**Propose a new time** (form layer). Title "Propose a new time". NEW DATE · STARTS · ENDS · NOTE TO {ORGANIZER} (optional). The YOUR CALENDAR line for the new time. A critical helper when the end is before the start: "The new time ends before it starts." Primary "PROPOSE". Toast "Asked {name} about Wed 16:30".

**Other things a message carries.**

| Thing | When | Design |
|---|---|---|
| **Unsubscribe** | `unsubscribe` is set | UNSUBSCRIBE in the message head and in More. `ConfirmDialog` "Unsubscribe from {sender}?" with the body by method: one-click "Vale asks the sender to remove you, in one request. Nothing opens and no message is sent."; mail "Vale sends an unsubscribe message to {address} from this account."; web "The sender's unsubscribe page opens in your browser." Yes: UNSUBSCRIBE. Toast by method: "Unsubscribed", "Unsubscribe request sent", "Opened the sender's unsubscribe page", each with ARCHIVE |
| **Contact details in a signature** | `SignatureSuggestion` finds some | under that message: compact info Banner "{Name}'s signature has a phone number." · "REVIEW" (P3 filled in) · dismiss |
| **A shared note or conversation link** | the body holds a Vale share link | Field Row `SHARED WITH YOU` · the title · "OPEN IN NOTES" or "OPEN IN TEAM" |

**The sender panel** (`SenderProfile`; side panel, 3.2). In order: Initial Tile L (the contact's photo) · the name · a mono line with the address · their local time when known ("09:14 there // 3 h behind", "Night there" outside working hours, and "as of Oct 2026" when the time is old) · secondary buttons WRITE · CALL and MESSAGE (with a phone number) · OPEN CARD, or, for someone not in your contacts, the line "Not in your contacts." and ADD (P3 filled in) · `SectionHeader` MAIL with `received` as the count and the mono line `SINCE {first seen}`, then recent conversations as rows · `SectionHeader` MEETINGS with upcoming and past meetings as `CalendarEvent`s.

**AI, only when a model is set up** (`useAiReady`; ADR-0059: nothing is sent until asked).

- *Summarize:* a `SummaryBlock` (#48) under the title. Overline `SUMMARY // 03 POINTS`, the points as lines, a footer `NEWEST 12 OF 30 MESSAGES // {MODEL}` (the count part only when `used` < `total`), and the caption "It can be wrong. Check what matters." Actions COPY and close. Loading: three skeleton lines with the agent motion. Error: one line in `critical-text` with "TRY AGAIN" and "OPEN SETTINGS".
- *Suggested replies:* "SUGGEST REPLIES" under the last message (M4). Result: a `SummaryBlock`, overline `REPLIES // 03`, each reply a button row. Picking one puts its text in the Composer. Nothing is sent.

**Keeps and changes.** Keeps every state and action of the invitation card, including the calendar choice, the call panel, proposals and counters, and every result button. Keeps unsubscribe's three methods, the signature suggestion, the sender panel's actions and the AI card's honesty line. Changes: one notice slot with a fixed order; a suggested reply fills the reply field where it used to open the full composer. Not built: an "Add to calendar" for an event sent for information only; the core has no call for it (W10).

#### M6. Writing a message

**Job.** Say who, what and when, then send. Everything else stays out of the way until wanted.

**Entry.** The create button; quick create; ⌘K; the Composer's expand; Forward and "Reply in full"; EDIT on a scheduled or failed message; "EMAIL IT" in a share dialog; WRITE on a person.

**Desktop: the dialog (compose 720, as Desktop / 02).**

- **Header.** Overline `NEW MESSAGE // PERSONAL` (or `REPLY //`, `FORWARD //`), the subject as typed as the title ("New message" while empty), close.
- **Fields, in order.**

| Field | Part | Notes |
|---|---|---|
| FROM | Field Row · `displayName` · the address in mono · CHANGE (a menu of accounts) | Only with two or more accounts. Changing it swaps the signature |
| TO | recipient field | A text button "CC" in its trailing slot adds the CC field |
| CC | recipient field | Shown once asked for, or when the draft has one |
| SUBJECT | Text Field | |
| MESSAGE | multi-line, 6 lines at least (144 px), grows; rich text | The signature sits in the body, as today |

- **The recipient field** (app-level, on #24). Each address is a `Chip` with the person's name (address in a tooltip) and a remove button. Typing shows up to six suggestions in a popover: Initial Tile S, name, mono address. Enter, Tab or a comma takes the highlighted one. Backspace in an empty input removes the last chip. A pasted list splits on commas and semicolons. Text that is not an address becomes a critical chip, and Send is disabled with the reason "Fix or remove the address in red."
- **Notices,** each a compact Banner between the fields and the message, one at a time, the first that applies: an error from the server (critical) · "Sends Tue 09:00." with "SEND NOW INSTEAD" (info) · "It's 23:10 for Theo. Night there." with "SEND 09:00 FOR THEO" (info; `useLocalTimes`).
- **Attachments.** `FileChip`s in a wrapping row under the message, each with a remove button. Over 25 MB in total: the critical line "31 MB attached. Most servers take 25 MB." and Send disabled with that line as its reason. Dragging files over the dialog draws a 2 px primary inside border and the line "Drop to attach".
- **Footer.** Left, a `Toolbar`: Attach · Formatting (a toggle; shows the format bar on the message field's bottom edge) · Templates (menu: each template · "Save as template…" · "Signatures and templates…") · Remind me if no reply (menu: "In 1 day", "In 3 days", "In 1 week", and "No reminder" once set; the value is a delay after the message goes out; once set, a `Chip` "REMIND IN 3 DAYS" with remove) · More (menu: "Ask for a read receipt", checked or not). Right: the `SplitButton` (#36), the dialog's one primary: "SEND" and a `chevron--down` half that opens Send later (M7). With a send time it reads "SCHEDULE". In the demo, a caption beside it: "Demo. Nothing leaves."
- **The format bar** (app-level, #35): Bold · Italic · Link · Bulleted list · Numbered list · Quote · Code. Link opens a popover: LINK ADDRESS, "APPLY", "REMOVE".
- **"Save draft"** in the frame is left out. There is no draft store (W2). Closing asks per X6.

**Phone: the full screen (as Mobile / 03).** Top row: close · "New message" or the subject · the send Float Button. A long press on Send opens Send later; its plain path is the More sheet. Fields as drawn: FROM as a stacked Field Row (CHANGE with two or more accounts), TO (with the CC text button), CC, SUBJECT, then the body with no box. Bottom row `start` (#2): Attach, as drawn, then More: Send later… · Templates… · Remind me if no reply… · Ask for a read receipt · Formatting. With Formatting on and the keyboard up, the format bar takes the bottom row's place above the keyboard (`--keyboard-inset`) and scrolls sideways. No strip shows over a form, except the sending strip (X4).

**Save as template** (form layer): NAME · primary "SAVE TEMPLATE". Toast "Saved {name}".

**States.** No account: Send disabled with the compact info Banner "Add an account to send." · "OPEN ACCOUNTS". Sending: the button's loading state, then the layer closes and X4 takes over. A failed send returns here through EDIT (M7).

**Keys.** ⌘ or Ctrl + Enter sends. Esc closes (and asks per X6). ⌘K is off while writing. Reply starts in the body; new mail and Forward start in TO.

**Screen reader.** The recipient field is a combobox; each chip is announced with name and address; remove is a button. Notices are `role="status"`; errors are `role="alert"`.

**Keeps and changes.** Keeps From, To, Cc, subject, rich text, signatures per account, templates, attachments by button and drop, the 25 MB check, read receipts, the follow-up delays, send later, their-time help, ⌘Enter. Addresses become chips. "Cancel" becomes close with a question. The footer sentence about undo goes; the strip says it when it matters. Not added: Bcc (the core has none; W2) and Reply all (6.5).

#### M7. Send later, the Outbox, undo and failed sends

**Send later** (`AdaptiveMenu` from the split button). Mono label `SEND LATER`. Rows from `sendLaterOptions`: "This evening", "Tomorrow morning", "Tomorrow afternoon", "Monday morning", each with its time in mono. A second group `THEIR TIME` when a recipient lives in another zone: "09:00 for Theo" with your own time at the right. Last: "Pick date and time…", the shared picker (M8) titled "Send later", with the line "If the desktop app is closed then, it sends when it next opens. A gateway sends on time." and the primary "SCHEDULE".

**After Send.** Now: X4's sending strip, then the toast "Sent {subject}". Later: the toast "Scheduled {subject} for Tue 09:00" with UNDO (it reopens the message with its time).

**The Outbox lane** (today "Scheduled"; the name is Q3). Page head: overline `OUTBOX // 03`, title "Outbox". Three sections, each only when it has rows:

| Section | Rows (`ListRow layout="message"`) | From | Actions |
|---|---|---|---|
| `SENDING` | "To {names}" · `08 S` · subject · preview | `listOutbox()`: `state` "queued", not `scheduled` | trailing UNDO (takes it back; opens M6 with it) |
| `NOT SENT` | "To {names}" · `Badge tone="critical"` NOT SENT · subject · the error as the preview | `listOutbox()`: `state` "failed" | EDIT only |
| `SCHEDULED` | "To {names}" · a `send--alt` icon and the send time · subject · preview | `useScheduled()` | SEND NOW · CHANGE TIME · EDIT · DELETE |

Opening a row shows the message read-only in the detail column (pushed on a phone): `MetaList` TO · FROM · SENDS (or FAILED), the subject as title, the body, then that section's actions as secondary buttons. EDIT on a scheduled message takes it out and opens M6 with everything in place (closing follows X6). EDIT on a failed one opens M6 with a copy of its draft; sending it makes a new item, and the failed row stays listed, because the core keeps failed items and has no call to clear one (W9). DELETE takes a scheduled message out; the toast "Deleted {subject}" has UNDO, which queues it again with its time. Swipes on SCHEDULED rows: trailing EDIT (inner) and DELETE (outer; a full swipe runs it). NOT SENT rows have no full swipe.

**A send fails** (`outbox:changed`, state "failed"): a toast "Not sent: {subject}" with EDIT, which stays until closed; the Mail banner (X4); the row; and the Outbox item takes `tone="critical"`. The banner, toast and critical tone show once per failed item: Vale keeps the ids it has shown on the device, and opening the Outbox or pressing EDIT counts as shown.

**States.** Empty: 5.2.

**Keeps and changes.** Keeps every action on a scheduled message. Its four inline row buttons move to the opened message and the row menu. Failed sends and sends in their undo window get a place. The lane is renamed (Q3).

#### M8. Snooze and reminders on mail

**Snooze** (`AdaptiveMenu` from the toolbar, the More sheet or the row menu). Mono label `SNOOZE UNTIL`. Rows from `snoozeOptions`: "Later today" (when it applies), "Tomorrow", "This weekend" (when it applies), "Next week", each with its time in mono. Last: "Pick date and time…". The row leaves; toast "Snoozed {subject} until tomorrow" with UNDO.

**Remind me if no reply, on a thread** (More, on a thread with mail you sent). Mono label `REMIND ME IF NO REPLY`. The same times as Snooze, then "Pick date and time…". Once set, More shows "Cancel reminder" instead. Result: toast "Comes back Fri 09:00 if nobody replies"; the mono reminder line (M4); the thread is in Waiting. In the composer the list is delays (M6), not times.

**The date-and-time picker** (app-level; popover or sheet per 3.2; the same part in M7, C3, C6 and N2). `PopoverHeader` with the job's title. In order: the month grid (weekday initials, six weeks, the picked day as the `primary-fill` block, today with `edge-b`), month paging by two icon buttons and by ← → PgUp PgDn, a TIME Text Field (the platform's time input in the Text Field box), and one primary named for the job ("SNOOZE", "SET REMINDER", "SCHEDULE"). A time in the past: the field's error, "Pick a time at least a minute from now."

**Keeps and changes.** Same options and results, in two lists as today. One picker where there were three small dialogs.

#### M9. Working mail with other people

Two features that exist today. Both need a gateway or a notes relay.

**A. Shared conversations (the Team lane).** A conversation shared by link; teammates comment and write the reply together.

- *Share* (More → "Share with teammates…"; form layer, title "Share with teammates").

| State | Shows |
|---|---|
| No notes relay | "Sharing goes through your notes relay, the same one that syncs your notes." · secondary "OPEN SYNC" (T5) |
| Not shared | "People with the link read it, comment, and help write the reply. Only you send it." · primary "CREATE LINK" |
| Shared | Field Row `LINK` · the link, cut in the middle · "COPY LINK" · secondary "EMAIL IT" (opens M6) · text button "STOP SHARING" (asks, X6) |

In both shared and not-shared states, one caption: "Teammates get the text, not attachments or images." and, when the share has no key, "Your relay can read it, as it can read your notes."

- *The lane.* Page head: overline `TEAM // 04`, title "Team", head action "OPEN A LINK…" (a form: LINK · primary "OPEN"). Rows, `ListRow layout="inline"`: the conversation's title, detail "You shared" or "From {name}", a `Badge` "STOPPED" when `revoked`, time from `updated`.
- *A shared conversation, open.* `MetaList`: SHARED BY · STATE (`LIVE` in the live color, `CONNECTING`, or `STOPPED`) · HERE (an Initial Tile S per person present). The title. A `Toolbar`: Sharing… (owner) · Leave, or Remove once stopped. Then `Tabs` (line): MESSAGES · COMMENTS `03` · REPLY · FILES.
  - MESSAGES: as M4, read-only, no Composer.
  - COMMENTS: `Comment` rows (#58: name, time, text; your own can be deleted), then a multi-line Text Field "Comment for the team…" with a secondary "ADD COMMENT". Caption: "Comments stay with the team."
  - REPLY: the shared rich-text field "Write the reply together…". For the owner, a secondary "USE AS REPLY" (opens M6 with that text).
  - FILES: `FileChip`s. The owner picks which attachments to share (10 MB each at most; over that, the chip's critical state). Teammates get "DOWNLOAD".
- On the owner's own copy in the Inbox (M4), the same COMMENTS, REPLY and FILES tabs sit under `SectionHeader` `TEAM // NOT SENT`, after the messages. The pinned Composer stays the only Composer.

**B. The shared inbox** (a gateway with team members, ADR-0063).

- The lane "Assigned to me" lists what is yours (M1).
- In a conversation, under `SectionHeader` `TEAM // NOT SENT`: Field Row ASSIGNED TO · a name or "Nobody" · "ASSIGN" (a menu of members, "Me", "Nobody"); then the team's notes as `Comment` rows (the owner can delete anyone's; others their own); then a multi-line Text Field "Note for the team…" with a secondary "ADD NOTE". Caption: "Notes stay with the team. They never go to anyone on the conversation." A `MetaList` item HERE shows who else has it open.

**Phone.** A shared conversation is a pushed screen: `TopBar` back · More (Sharing…, Leave or Remove). The `MetaList` wraps to two columns; the tabs scroll sideways; each tab's field and button come after its content. The bottom row has no `fill` there; on the owner's Inbox copy it keeps the reply Composer.

**States.** No shared conversations: 5.2. The conversation was removed from the owner's mail: "That conversation isn't in your mail any more." and "REMOVE". Stopped for a guest: compact info Banner "The owner stopped sharing." and everything read-only.

**Keeps and changes.** Keeps every action in `features/team`, the privacy lines and the owner's right to delete any team note. The one long panel becomes tabs; the live state uses the live color. Team fields are plain text fields with a secondary button, so a note can never be sent as mail by mistake.

### 4.3 Calendar

#### C1. Calendar views

**Job.** See what is on, at the range that fits the question.

**The model.** Four ranges, as chips: UPCOMING · DAY · WEEK · MONTH (the code's `agenda`, `day`, `week`, `month`). One switch, **Hours**, turns Day and Week from the drawn cards into a time grid. Cards are the default (Q1). On a phone, Hours applies to Day only. The choice is kept per device.

**Page head and controls.**

| Part | Desktop | Phone |
|---|---|---|
| Overline | `CALENDAR // NOVEMBER 2026` (the month in view) | the same; the head is the switcher (X1) |
| Title · meta | Day: the weekday · `11.12`. Week: "Week 46". Month: "November" · `2026`. Upcoming: "Coming up", overline `UPCOMING // 30 DAYS` | the same |
| Range chips | Week and Month (full width): in the head's `actions` slot, as Desktop / 06, with UPCOMING added first. Upcoming and Day (the 432 px list column): the first row under the head | a row under the title: DAY · WEEK · MONTH (Upcoming is the lower half of Day, as Mobile / 08) |
| Paging | a row under the head (in the list column, a second row under the chips): "TODAY" (secondary S; hidden while today is in view), previous, next, "Go to date" (a `calendar` icon button; the month grid in a popover, with a square mark on days that have events), then Hours (an icon toggle, `time`, tooltip "Hours"; Day and Week only). Upcoming has no paging; MORE at its end adds 30 days | at the right of the chips row: TODAY (when off today), previous, next. Hours is in the Calendars sheet (X1) |
| Steps | previous and next move a day in Day, a week in Week, a month in Month | the same |
| Status line | the range in mono, as drawn (`NOV 09 – NOV 15`) | — |

**The views.**

| View | Cards (Hours off) | Hours on |
|---|---|---|
| **Upcoming** (desktop and medium) | as Desktop / 07: `CalendarEvent`s from today for 30 days, the date in each mono line, grouped by day; the chosen event in the detail column | — |
| **Day** | Phone: as Mobile / 08: the week strip, the day's events, then COMING UP (the next 30 days after the picked day, with MORE). Desktop: the same in the list column, the chosen event in the detail column | Desktop: one day column on the time grid across the full width; events open in the review dialog (C2). Phone: the time grid under the week strip, with no day header of its own |
| **Week** | Desktop: as Desktop / 06, seven day columns of stacked cards, all-day first, "Nothing planned" under an empty day. Phone: the seven days as sections down the screen (`SectionHeader` `THU 12 // TODAY`, then cards) | Desktop and medium: seven day columns on the time grid |
| **Month** | Desktop: six weeks. Each cell: the date in mono, top left (today on the `primary-fill` block); up to three compact `CalendarEvent`s (swatch bar, title, time); then a text button "+2 MORE" that opens that day. Days outside the month in `text-faint`. Phone: the same grid with the date and up to three 8 px swatch squares per cell; pressing a day picks it (the block; today then has `edge-b`) and lists its events under the grid | — |

**The time grid** (app-level).

- A day header row like the drawn week header: mono weekday over the date; today on the `primary-fill` block (1.3).
- An `ALL DAY` row of compact events.
- An hour gutter in `type-meta` (`09:00`), one hairline per hour, 48 px per hour.
- Events are compact `CalendarEvent`s stretched to their length (24 px at least), title first, then time, so a 15-minute standup still reads. Each has a 44 px hit area on touch. Overlapping events share the column side by side (the existing `layout.ts`).
- Now: a 2 px `primary-fill` rule across today's column, with a small square at the gutter.
- Travel time before an event (`travel`): a 1 px dashed `line-rule` box above it, captioned "20 min travel" when it is tall enough.
- A second time zone (T4) adds a second gutter in `text-label`; the header names both zones.
- It opens scrolled to the working day, as today.
- Pressing an empty hour starts a new event at that hour (medium and desktop, as today). The create button is the plain path.

**Medium width.** Week cards keep seven columns down to 720 px of content; below that the days stack as on a phone. The time grid keeps seven columns. Every event opens as a pushed screen.

**Event color and emphasis.** A neutral card's bar is its calendar's swatch (1.3). The `primary-soft` fill with the `primary-fill` bar means "selected" in a view with a detail column (Upcoming and Day on desktop), as Desktop / 07 draws. In views with no selection (the phone's Day, desktop Week and Month), it marks the next event, as Mobile / 08 and Desktop / 06 draw. In a view with a selection, the next event is a neutral card with the mono line `NEXT // IN 1 H 18 MIN` (from `next-up.ts`).

**States.** Loading: three skeleton cards per visible day, or an empty grid with its hour lines. Nothing on a day: "Nothing planned". Every calendar hidden: 5.2, with "SHOW CALENDARS" (opens X1). A calendar that did not sync: X4.

**Keys.** The person's keys for today, the four ranges, previous and next. In a grid, arrow keys move between events; Enter opens one.

**Screen reader.** The month is a grid named for its month; each cell is named with its full date and "3 events". Each event is named "Dentist, 16:30 to 17:15, 20 min travel before".

**Keeps and changes.** Keeps all four views, the time grid with travel bands, the second zone, press-to-create, the mini month (now "Go to date" and the phone Month), and the keys. Cards become the default for Day and Week. The phone Month shows squares and a day list where it showed tiny titles. A phone's Week shows day sections even with Hours on; seven hour columns at 390 px are too narrow to read.

#### C2. The event

**Job.** Know when, where and with whom, and get into the call.

**Where it opens.** From Upcoming and Day on desktop: the detail column. From Week, Month and Day-with-Hours on desktop: a review dialog, 560 px (Q2). On a phone and at medium width: a pushed screen. Same content everywhere.

**Content, in reading order.**

1. `PageHead`: overline `EVENT // WED 11.18`, the title ("(no title)" when empty).
2. A call, when the event has one (`meetingUrl`, `MeetingInfo`): a primary "JOIN" (it opens the service's app when T4 says so) and, when it does, a text button "OPEN IN BROWSER". Then Field Rows VIDEO CALL (the service) · MEETING ID (COPY) · PASSCODE (COPY) · CALL IN (the number; CALL). For an event booked through a booking tool: Field Row BOOKING · "Booked with {tool}" · two text actions, "RESCHEDULE" and "CANCEL BOOKING" (the event's own manage links).
3. Field Rows, each only when it has a value:

| Label | Value | Action |
|---|---|---|
| WHEN | "16:30 – 17:15", "All day", or a date range | — |
| REPEATS | "Every week" | — |
| WHERE | the place | MAP (a map search for the place in the browser) |
| TRAVEL | "20 min // leave by 16:10" | — |
| TIME ZONE | "Lisbon time: 09:00–10:00 WET", only when not yours | — |
| ALERT | the alerts, joined ("30 min before, 1 day before") | — |
| CALENDAR | an 8 px swatch square, the calendar's name, then the account in `text-label` ("not synced" for a device calendar) | — |
| LINK | the event's link, cut in the middle | OPEN |

4. `SectionHeader` GUESTS with a count: one row per guest: Initial Tile S, the name, a `Badge` "ORGANIZER" where it applies, and the answer in mono at the right (GOING, MAYBE, NOT GOING, NO REPLY).
5. NOTES: the label, then the text.
6. `SectionHeader` NOTES (linked notes) with "QUICK NOTE" and "NEW NOTE", as M4.
7. Secondary buttons "EDIT" and "DELETE", as Desktop / 07. In the dialog they sit in the footer, left of JOIN.

**A repeating event.** EDIT opens a menu: "This event" · "This and following" · "All events". DELETE asks as X6, with the three scopes.

**A read-only calendar.** No EDIT or DELETE. One caption with a `locked` icon: "{Calendar} is read-only."

**A birthday** opens the person (P2), as today.

**Phone.** As Mobile / 09: `TopBar` back · Edit · Delete. Bottom row (#2): `start` the drawn place button (`location`); `end` a primary Float Button `video`, named "Join call", when there is a call.

**States.** Loading: a title bar and three lines. Nothing open (desktop): `CALENDAR` · "Nothing open." · "Pick an event to see it here." Gone: "That event is gone." After delete: the pane or dialog closes; toast "Deleted {title}".

**Keeps and changes.** Keeps every row of `event-detail.tsx` and `meeting-panel.tsx`, including "Open in browser". Icon rows become Field Rows; delete asks first (it cannot be undone today).

#### C3. Creating and editing an event

**Job.** Say what and when in the first fields. The rest is there, lower down.

**Entry.** The create button; quick create; ⌘K; pressing an hour in the grid; EDIT on an event; "PLAN" on a task (C6).

**The form** (form layer; desktop as Desktop / 08, phone as Mobile / 10). Header overline `NEW EVENT // {CALENDAR}` or `EDIT EVENT // {CALENDAR}`; the title as typed.

| Order | Field | Part | Notes |
|---|---|---|---|
| 1 | TITLE | Text Field, has focus | Quick add: C4 |
| 2 | All day | Toggle Row, as drawn | Hides the time fields |
| 3 | STARTS | a date field and a time field, side by side | The date field shows "Fri 11.20" and opens the month grid (M8's picker without the time). The time field is the platform's time input in the Text Field box |
| 4 | ENDS | the same | Desktop: STARTS and ENDS side by side, four fields on one line. Phone: STARTS on one line, ENDS under it. Moving the start keeps the length |
| 5 | — | a text button "FIND A TIME" under the ENDS line | Not for an all-day event or when you are a guest |
| 6 | LOCATION | Text Field | Trailing slot: the text button "ADD VIDEO CALL" (a Jitsi room, as today). When a call link is found in the location or notes, the helper "{Service} call. Join shows on the event." |
| 7 | GUESTS (INVITE until Vale 36) | recipient field (M6) | Helper, one of three real cases: "Your calendar server sends the invitations." · "Invitations go out from {account} when you save." · "Invitations need a calendar on a mail account." |
| 8 | `SectionHeader` MORE | | |
| 9 | REPEAT | Field Row · "Does not repeat" · CHANGE | A menu: Does not repeat · Every day · Every week · Every month · Every year. "Custom (kept as is)" for a rule Vale does not edit |
| 10 | ALERT | Field Row · a `Chip` per alert, each with remove · ADD | A menu of `REMINDER_PRESETS` |
| 11 | CALENDAR | Field Row · swatch square and name · CHANGE | A menu grouped by account; writable calendars only |
| 12 | TRAVEL | Field Row · "None" · CHANGE | A menu from 5 to 120 minutes. Once set, the description "Blocked before it starts. You get a "time to leave" alert at 16:10." |
| 13 | TIME ZONE | Field Row · "Yours // Sacramento (PST)" · CHANGE | A searchable list (`Command` in an `AdaptivePopover`) with "Yours" first. Once it differs, the description "That is Wed 11.18, 16:30 – 17:15 your time." |
| 14 | NOTES | multi-line, 4 lines | |

Footer, as drawn: "CANCEL", primary "SAVE EVENT". On a phone the primary is the top-right Float Button.

**Find a time.** It lists free slots under the button as a `FilterChipGroup type="single"` ("Wed 10:00", "Wed 14:30", …), from your own calendars over two weeks. Picking one sets both times. None: "No free time like that in the next two weeks." Free slots stay chips although they can be more than four: they are found results, not a fixed list of options.

**Notices** (one compact info Banner at the top of the form, when it applies).

| When | Text |
|---|---|
| One event of a series | "Changes apply to this event only." (REPEAT, CALENDAR and GUESTS are hidden) |
| This and following | "Changes apply to this and following events." |
| The whole series | "Changes apply to every event in this series." |
| Someone else organizes it | "{Name} organizes this event. Your changes stay on your calendar." (GUESTS is hidden) |

**States.** Saving: the primary's loading state. No title: the TITLE error, "Give the event a title." No writable calendar: compact critical Banner "No calendar you can write to." · "OPEN ACCOUNTS". The server refuses: its words in a compact critical Banner. After save: toast "Added {title}" or "Updated {title}". Closing with changes asks (X6).

**Keys.** ⌘ or Ctrl + Enter saves. In the month grid: arrows move a day, PgUp and PgDn a month, Enter picks.

**Screen reader.** Date fields are buttons named "Start date, Friday November 20". The month grid is a grid with the picked day marked.

**Keeps and changes.** Keeps every field of `event-editor.tsx`. Fields are ordered by how often they matter; native date inputs give way to the month grid (the time input stays the platform's); selects become Field Rows with menus; the zone list becomes searchable.

#### C4. Quick add

**Job.** Add an event by writing one sentence.

**In the event form** (new events only). While `parseQuickAdd` finds a date or time in the TITLE field ("Lunch with Ana tomorrow 1pm at Bricks Cafe"), the helper shows what it read, "Lunch with Ana // Tomorrow 13:00 // Bricks Cafe", with a text action "USE THIS". USE THIS fills STARTS, ENDS and LOCATION and trims the title to "Lunch with Ana". Parsing stops once the person has changed STARTS or ENDS by hand. Enter in TITLE does not save; ⌘ or Ctrl + Enter does.

**In the menu-bar window** (C8) the one-line field stays as today: type a sentence, Enter adds the event.

**Keeps and changes.** Keeps the parser and the one-step add (in the menu-bar window). The separate field at the top of the Calendar goes (Q5).

#### C5. Calendars, sets and holidays

**Job.** Choose which calendars show.

**Showing and hiding.** X1: a checkbox `NavItem` per calendar with its swatch.

**Sets** (ADR-0021). In X1's `SETS` group. "Save as set…" opens a form: SET NAME · primary "SAVE SET". Picking a set applies it; toast "Showing {set}". Delete: toast "Deleted {set}" with UNDO.

**Add calendars** (the `add` action on the calendars header; form layer, title "Add calendars"). One caption: "Worked out on this device. Nothing is fetched."

- `SectionHeader` HOLIDAYS: a Toggle Row per country, your own country first. Under a country that is on and has regions: Field Row REGION · "Nationwide only" or the region · CHANGE.
- `SectionHeader` SKY: Toggle Row "Moon phases".

No primary. A secondary "DONE" closes it; each change saves at once.

**States.** A calendar that failed to sync: its account's overline takes `critical-text`, and Calendar shows the X4 banner.

**Keeps and changes.** Keeps show and hide, sets, holidays by country and region, moon phases, read-only marks. The "Calendars" sheet and the desktop aside become X1. The second time zone moves to T4.

#### C6. Tasks

**Job.** Put a to-do from a note onto the calendar.

**Entry.** Calendar → PLAN → Tasks (X1); ⌘K.

**List** (list column; the screen on a phone). Page head: overline `TASKS // 07` (open items), title "Tasks". Rows, `ListRow layout="inline"` with a leading `Checkbox`: the task's words; detail line the note's title in mono, and once planned `PLANNED WED 16:30` as a link that opens the event; trailing action "PLAN" or "PLAN AGAIN". Checking a row ticks the item in its note; toast "Done: {words}" with UNDO. A long list shows its first rows and "SHOW ALL" (as today).

**Plan** (a form; in the detail column on desktop, the form layer on a phone). Overline `PLAN // {NOTE TITLE}`, the task's words as title. One line: "Block time for it. The task stays in its note." Fields: DAY (date field) · STARTS · ENDS · CALENDAR (Field Row). A text button "FIND A FREE TIME" lists free slots as chips (C3); none: "Nothing free soon between 8 AM and 8 PM." Primary "PLAN". Toast "Planned {words}" with "SHOW". A secondary "OPEN NOTE". Leaving with changes asks (X6).

**States.** No tasks: 5.2.

**Keeps and changes.** Keeps the list, check-off with Undo, planning with free times, the planned link and "Show". Tasks becomes a place of its own.

#### C7. Booking links and the public pages

**A. The owner's side.** Calendar → PLAN → Booking links.

- *List.* Page head: overline `BOOKING LINKS // 02`, title "Booking links", head action "NEW LINK". Rows: the link's title; mono detail `30 MIN // WEEKDAYS // 09:00 – 17:00` (`minutes`, `weekdaysOnly`, `dayStart`, `dayEnd`).
- *Detail* (detail column; pushed on a phone with `TopBar` back · Edit · More: Preview, Delete). Title; Field Rows LINK (cut in the middle; COPY LINK) · LENGTH · HOURS · DAYS AHEAD · CALENDAR · NOTE; secondary buttons "PREVIEW", "EDIT", "DELETE" (asks: "Delete this link?" · "Its page stops working now.").
- *Form.* TITLE · LENGTH · FROM and TO (times) · Toggle Row "Weekdays only" · DAYS AHEAD · CALENDAR (helper "A calendar on a mail account also emails the booker.") · NOTE. Primary "CREATE LINK" or "SAVE".
- *Preview* (viewer 960): a compact info Banner "Preview: what visitors see. Booking here adds a real event." above the public page, whose button reads "BOOK (PREVIEW)".
- *On the desktop app,* which has no public address: `EmptyState`, "Booking pages need the gateway.", "Set them up where your gateway runs."

**B. The visitor's page** (`/book/<token>`; focus frame #1; no account; Vale's theme, following the visitor's system setting).

1. `PageHead`: overline `BOOK // 30 MIN`, the link's title; then the line "With {host}" and the owner's note.
2. `SectionHeader` FREE TIMES, caption "Times are in your time zone (PST)." A mono day label per day, and the slots as one `FilterChipGroup type="single"` across all days.
3. `SectionHeader` YOUR DETAILS: NAME · EMAIL · NOTE (optional).
4. Primary "BOOK", full width on a phone.

Booked: overline `BOOKED`, title "You're booked.", the line "{title} with {host}", the time, then "A calendar invitation is on its way to your email." when `invited`, else "It's in {host}'s calendar. They'll be in touch if anything changes." Then Field Row CHANGE OR CANCEL · the private link · COPY LINK, with the caption "Keep it. It's only for you."

**C. The visitor's change page** (`/book/<token>/b/<code>`). `PageHead`: overline `BOOKING`, the link's title, "With {host}". Field Rows WHEN ("In your time zone (PST)") · BOOKED BY. Secondary "PICK A NEW TIME" (shows NEW TIMES as chips and a primary "MOVE") and a text button "CANCEL BOOKING" (asks, X6).

**States, both pages.**

| State | Shows |
|---|---|
| Loading | skeleton chips; "Loading free times…" for a screen reader |
| The link is off or wrong | `EmptyState tone="critical"`: "This link isn't active." · "Ask whoever sent it for a new one." |
| No free times | `EmptyState`: "No free times right now." · "Check back later, or reply to whoever sent the link." |
| The time was just taken | compact critical Banner "That time was just taken. Pick another." and the times reload |
| Canceled | "This booking is canceled." and the time it was |
| Already started | "This booking has started, so it can't be changed here." |
| Moved five times | "It has moved as often as it can. Write to {host}." |

**Keeps and changes.** Keeps every rule of ADR-0026 and ADR-0031, the host's name, the invitation line, the private-link warning, the "just taken" reload and the preview warning. New look and frame.

#### C8. The menu-bar calendar

**Job.** See what is next and add an event without opening Vale (`?mini`, a small borderless window from the desktop shell).

**Layout** (320 px wide; no shell; ground `surface-ground`; one hairline frame).

1. Top line: today's date in `type-subtitle` ("November 12"); an icon button "Open Vale".
2. `SectionHeader` NEXT UP: one `CalendarEvent` in the next-event look (C1) with the mono line `NOW` or `IN 25 MIN`; "JOIN" when it has a call (the window's one primary).
3. The month grid, compact, with a 4 px `text-label` square on busy days; pressing a day picks it.
4. `SectionHeader` for the picked day ("TODAY", "TOMORROW", or the date): its events as compact `CalendarEvent`s, each with a secondary "JOIN" where its call has not ended.
5. The quick-add field (C4): placeholder "Add an event, like "lunch fri 1pm"". Enter adds it, and it appears in the day's list.

**States.** "Nothing else in the next 12 hours." under NEXT UP. "Nothing planned" under an empty day.

**Keeps and changes.** Same content and behavior, including quick add (ADR-0054). New parts.

### 4.4 Contacts

#### P1. Contact lists and groups

**Job.** Find a person, or look at one group.

**Page head.** Overline `CONTACTS // 148` (the list's real length), or `{GROUP} // 31` inside a group. Title "People" as drawn, or the group's name.

**List.** As Mobile / 11 and Desktop / 09, in the honest version:

- Sections are letters: `SectionHeader variant="index"` per letter with its count. No Favorites section (no such flag; W5).
- Row, `ListRow layout="inline"`: the name; a mono detail line with the first email (or the first phone, or the company), then `// {BOOK}` when more than one address book shows; at the right the first label in mono caps. No photo, as drawn (Q8).
- Inside a smart group, a `FilterChipGroup` under the head narrows by label: ALL and each label present.

**The smart group form** (form layer; title the name as typed, "New smart group" while empty). One line: "People join and leave as their cards change. They must match everything you fill in."

| Field | Part | From `SmartGroupInput` |
|---|---|---|
| NAME | Text Field | `name` |
| HAS ANY OF THESE LABELS | `ChipField` | `labels` |
| COMPANY | Text Field | `company` |
| EMAIL DOMAIN | Text Field; helper "Subdomains count too." | `domain` |
| Has a phone number | Toggle Row | `hasPhone` |
| Has a birthday | Toggle Row | `hasBirthday` |
| IN TOUCH WITHIN | Text Field, a number of days | `inTouchDays` |

Footer: "DELETE" (text, when editing; toast "Deleted {name}" with UNDO, line "Nobody in it was changed"), Cancel, primary "CREATE GROUP" or "SAVE".

**States.** No contacts, an empty group: 5.2. A person with duplicates: P4.

**Keeps and changes.** Keeps A to Z, labels with counts, smart groups, the combined filter, and the source of each card. Label and group chips move to X1; the list's search field becomes X2; the Restore button moves to CLEAN UP.

#### P2. The person

**Job.** Reach someone, and see what you have going with them.

**Content, in reading order** (Desktop / 09 and Mobile / 12, completed).

1. **Head.** Initial Tile L with the photo when the card has one. The name. A mono line with company and job title (`org`, `title`), in place of the drawn "Favorite // since 2019", which has no data. Labels as `Badge`s.
2. **Field Rows.** One per email: the field's own label in caps (`WORK`, `HOME`) or `EMAIL`; action COPY. One per phone: its label or `PHONE`; action CALL. Then BIRTHDAY · NOTE · SAVED IN (an account's name or "On this device") · ALSO IN (another book that holds a copy; OPEN).
3. **Buttons** (secondary, the Desktop / 07 pattern): "WRITE" · "EDIT" · "SHARE" (a menu: Share… where the device can · Save as vCard file · Show QR code) · "DELETE".
4. **Sections,** each only with rows: UPCOMING (meetings) · RECENT MAIL (as drawn) · MET RECENTLY · NOTES (linked notes, "QUICK NOTE", "NEW NOTE").

**Phone.** `TopBar`: back · Edit · More (Share… · Save as vCard file · Show QR code · Quick note · Delete). Bottom row, as drawn: write mail, and message (`sms:`) when the card has a phone.

**QR code** (question-size dialog or sheet): `QrCode` (#53) on its light square in both themes, and one line: "Scan with a phone's camera to add this contact."

**States.** A read-only address book: no EDIT or DELETE; a caption with a `locked` icon, "This address book is read-only." Possible duplicates: compact info Banner under the head, "2 cards look like this person." · "REVIEW" (P4). Delete: toast "Deleted {name}" with UNDO. Nothing open: `CONTACTS` · "Nothing open." · "Pick a contact to see it here." Gone: "That contact is gone."

**Keeps and changes.** Keeps every field and list in `contact-detail.tsx` and `share.tsx`. Icon buttons become Field Row actions and one button row.

#### P3. Editing a contact

**Job.** Fix or add a card without leaving the list.

**Where.** Desktop: in the detail column, as Desktop / 10 (breadcrumb `CONTACTS // MIRA CHEN // EDIT`, status `UNSAVED CHANGES` once something changed). A new contact uses the same column (`CONTACTS // NEW`). Phone: full screen, as Mobile / 13. Leaving with changes asks (X6).

| Field | Part | Notes |
|---|---|---|
| Photo | Initial Tile L and the text actions "ADD PHOTO" or "CHANGE PHOTO", and "REMOVE PHOTO" when there is one | |
| NAME | Text Field | One field, `fullName`. The drawn FIRST NAME and LAST NAME need core fields (W5) |
| COMPANY · JOB TITLE | Text Fields, side by side on desktop | |
| EMAILS | a row per address: a Text Field, a label menu, a remove button; then "ADD EMAIL" | |
| PHONE NUMBERS | the same; "ADD PHONE" | Error as drawn, with a rule that is always true: "Use digits, spaces and +." |
| BIRTHDAY | date field | |
| LABELS | `ChipField` with suggestions from existing labels | |
| NOTE | multi-line, 4 lines | |
| SAVED IN | Field Row · the address book · CHANGE | New contacts only |

A text button at the top right of the form: "PASTE A SIGNATURE". It opens a popover with a multi-line field and "FILL IN". Toast "Filled in name, phone" or "Couldn't find a name, phone or email in that text".

Footer as drawn: "CANCEL", primary "SAVE".

**Keeps and changes.** Keeps every field of `contact-editor.tsx`, including remove photo and fill-from-signature. Desktop edits in the pane, as drawn.

#### P4. Duplicates

**Job.** Turn several cards for one person into one.

**Entry.** Contacts → CLEAN UP → Duplicates; "REVIEW" on a person.

**Layout.** One column, up to 720 px, no detail column. Page head: overline `DUPLICATES // 03 SETS`, title "Duplicates". For each set: a `SectionHeader` with the person's name and the number of cards; a radio group "Keep which?" of `ListRow`s with a leading radio (the name; a mono detail line with the card's actual addresses and numbers, cut with an ellipsis; the address book at the right); a caption with what the kept card will hold ("Keeps 3 emails, 2 phones."); a secondary "MERGE", which asks (X6). Toast "Merged into {name}". The other cards go to Recently deleted.

**States.** None left: 5.2.

#### P5. Recently deleted and Restore

**Recently deleted** (Contacts → CLEAN UP). Page head: overline `RECENTLY DELETED // 30 DAYS`, title "Recently deleted". Rows: the name, a mono detail with the day it was deleted, trailing action "RESTORE". Toast "Restored {name}".

**Restore contacts** (form layer; title "Restore contacts"). One line: "Puts every contact back the way it was then."

1. Field Row RESTORE TO · "Yesterday" · CHANGE: 10 minutes ago · An hour ago · Yesterday · A week ago · 30 days ago.
2. `SectionHeader` WHAT CHANGES: Field Rows PUTS BACK (cards edited since) · BRINGS BACK (cards deleted since) · REMOVES (cards added since; description "They go to Recently deleted."). Each value is names from the core's preview (`ContactsRestore`), "Ana, Sam and 3 more". When some cards are in a read-only book, one caption says how many stay as they are (`readOnly`). While it checks: three skeleton rows. Nothing changed: "No contacts changed since then." and the primary is disabled with that line as its reason.
3. Primary "RESTORE". Toast "Restored 12 contacts to yesterday" with UNDO.

**Keeps and changes.** Same behavior, with names in the preview as today. The header icon button becomes a place under CLEAN UP.

### 4.5 Notes

#### N1. Note lists, cards and the map

**Job.** Find a note by where it is, what it is about, or what it links to.

**Page head.** Overline `NOTES // 24`, or `{FOLDER} // 06`, or `{FOLDER} // {TAG} // 03`. Title "Notes", the folder's name, or "Archive". Desktop: the head's `actions` slot holds LIST · CARDS · MAP. Phone: the same choice is in the Folders sheet (X1). The status line shows the relay state (`SYNCED`, `SYNC OFF`, `CONNECTING`) and opens T5.

**List** (as Mobile / 14 and Desktop / 11, completed). Sections DUE (a reminder has passed) · PINNED · RECENT, each with its count. Row, `ListRow layout="inline"`: a leading 8 px swatch square when the note has a color; the title; a mono detail line `Edited 08:40`, then at most one of `// 6 items` (checklist items, from `noteTasks(true)` grouped by note; not for a locked or archived note), `// 3 linked` (`links`), or a `time` icon and the reminder's time; at the right one tag, the first that applies: DUE · PINNED · LOCKED · SHARED · the note's first tag. A locked note shows its title only. Rows carry no snippet, as drawn; snippets show on cards and in search.

**Cards** (`NotesPrefs.grid`). The list takes the full width until a note opens (as today). `Tile`s (#33) in columns: 2 on a phone, 3 at medium, 4 on desktop. Each: a 4 px top edge in the note's swatch when it has a color; the cover image when it has one; the title; up to six lines of the snippet in caption; a mono foot `Edited WED`; the same single tag. Opening a note brings back list and detail, with Back.

**Map** (`NotesPrefs.graph`). Full width. Notes are small squares with their titles; links are hairlines; linked events, people and conversations are outlined squares with their icon. The selected note has a 2 px `primary-fill` outline on `primary-soft`, never a solid fill. A note's color is its square's edge. Bottom right, a `Toolbar`: Zoom in · Zoom out · Fit · a toggle "Unlinked notes". One Tab stop; arrow keys walk along links; Enter opens.

**The smart folder form** (form layer; title the name as typed, "New smart folder" while empty). One line: "Notes join and leave as you write. They must match everything you fill in."

| Field | Part | From `NoteFolderInput` |
|---|---|---|
| NAME | Text Field | `name` |
| HAS ANY OF THESE TAGS | `ChipField` | `tags` |
| HAS THE WORDS | Text Field | `words` |
| LINKED TO | Field Row · "It doesn't matter", "Anything", "An event", "A person", "A conversation" · CHANGE | `linked` |
| COLOR | the swatch picker (1.4): "It doesn't matter", "Any color", then the ten colors | `color` |
| Has a reminder | Toggle Row | `hasReminder` |
| Has to-dos left | Toggle Row | `hasOpenTasks` |

Footer: "DELETE" (text; toast "Deleted {name}" with UNDO, line "Its notes are still in Notes"), Cancel, primary "CREATE FOLDER" or "SAVE".

**States.** No notes, an empty folder, an empty archive, a tag with no notes: 5.2. The map with nothing linked: "Nothing to show. Turn on unlinked notes."

**Keeps and changes.** Keeps list, cards, map, smart folders, tags (combined with a folder), archive, due notes, the color mark, the lock and share marks. The More menu's set-up items move to T5; note colors become an edge and a square, not a tinted pane (Q6).

#### N2. The note

**Job.** Write. Everything else is one step away and out of the text's way.

**Desktop, the detail column.**

1. **Top line.** Left: the overline, as drawn, `NOTE // EDITED 08:40`, with `// SHARED` or `// LOCKED` when true. Right: who is here (an Initial Tile S each, on a shared note), then a `Toolbar`: Pin · Remind · Color · More. More: Archive or Unarchive · Share… · Keep as my own note (a guest) · Copy as Markdown · Show on the map · Lock note, Lock now or Remove lock · Delete.
2. **Title.** Editable, the drawn large size. Placeholder "Title".
3. **A row of chips,** only when there is something: the reminder (`time` icon, its time, "DONE") · each link to an event, person or conversation (press opens it; remove) · each tag (remove). Then the text buttons "TAG" and "LINK". Under it, when other notes link here: the mono label `LINKED FROM` and those notes as chips.
4. **The text.** Headings, bold, italic, links, lists, quotes, code, images, sketches, and checklists drawn as in Mobile / 15 (a square check, a hairline under each row, done text struck through in `text-label`). `[[Title]]` links are `primary-text`, underlined; a link to a note that does not exist is `text-label`. Typing `[[` opens a popover of matching notes.
5. **The format bar,** docked at the bottom of the column (#35): Heading · Bold · Italic · Link · Bulleted list · Numbered list · Checklist · Quote · Code · then Link to a note · Add image · Scan a document · Sketch.

**Phone.** As Mobile / 15. `TopBar`: back · More (a sheet with Pin, Remind, Color, then the More list). The drawn add button continues the note: it adds a line of the kind the note ends with and puts the cursor there. While the keyboard is up, the format bar takes the bottom row's place above it.

**Small layers.**

| Layer | Content |
|---|---|
| Remind | menu, mono label `REMIND ME`: the preset times · "Pick a date and time…" (M8) · "Remove reminder" |
| Color | popover: the swatch picker with the ten colors and "No color" |
| Link this note | form layer: a `SearchField` "Search events, people and mail", then EVENTS · PEOPLE · CONVERSATIONS. A row already linked carries the tag LINKED. No match: "Nothing matches "…"" |
| After a rename, when other notes link to the old title | a compact info Banner at the top of the note, "3 notes link to "Old title"." · "UPDATE LINKS" · dismiss. It stays until acted on or dismissed |

**States.** A new note left empty is thrown away on close (as today). Read-only (shared for reading): compact info Banner "Shared with you for reading."; no format bar. Locked: N5. Nothing open: `NOTES` · "Nothing open." · "Pick a note to see it here." Gone: "That note is gone." Archive: toast "Archived {title}" with UNDO. Delete: toast "Deleted {title}" with UNDO (X6).

**Keys.** The editor's own keys. Esc leaves the text; Esc again closes the note.

**Screen reader.** The title and the text are two named fields. Checklist items are checkboxes. The toolbar and the format bar are one Tab stop each.

**Keeps and changes.** Keeps every feature of `note-detail.tsx` and `note-editor.tsx`, and the format bar that is always there on desktop. The note's color no longer tints the pane (DC3). The rename question becomes a banner that does not time out.

#### N3. Sketches

**Job.** Draw in a note.

**Layout** (viewer 960). Header: overline `SKETCH`, title "Sketch" or "Edit sketch", close. The canvas on paper (`--c-sketch-paper`). A `Toolbar` (above the canvas on desktop, below it on a phone): Pen · Marker · Eraser (one pressed) · the ink squares · Thickness (the existing control, restyled) · Undo · Redo · Clear · More room (full screen). The ink squares are the stored values in `lib/sketch.ts` (`PEN_COLORS`, `MARKER_COLORS`), drawn on the paper color; they are content, not tokens (1.3). Clear asks nothing: Undo brings the strokes back. One primary: "ADD TO NOTE", or "SAVE SKETCH" when editing.

**States.** Empty: one caption on the canvas, "Draw with a mouse, a finger or a pen." A sketch this device cannot edit: the image only, with "This sketch can't be edited here."

#### N4. Scans, images and the viewer

**Scan a document** (viewer 960; title "Scan a document"). Two steps.

1. *Capture.* "The text in it becomes searchable. It is read on this device." Primary "TAKE A PHOTO"; secondary "CHOOSE A FILE".
2. *Adjust.* The photo with four corner handles to square the page. `LOOK`: a `FilterChipGroup`: DOCUMENT · GRAYSCALE · COLOR. Under it, the pages so far, each with a remove button. Buttons: "RETAKE" · "NEXT PAGE" (secondary) · primary "ADD TO NOTE" or "ADD 3 PAGES TO NOTE".

Each handle is a focusable control named for its corner and position ("Top left: 12% across, 8% down"); arrow keys move it.

**An image in a note.** On hover or focus, a small `Toolbar` on the image: View · Edit sketch (a sketch) · Text in image (a popover with the text Vale read: "COPY", "ADD TO NOTE") · Describe (a field: "Describe this image for people who can't see it"). A locked note's image: "Unlock notes to see this image." A blocked web image: a labelled placeholder.

**The viewer** (full screen at every width). Top: overline `IMAGE 02 // 05`, the description as title ("No description yet" when empty), then Fit or Actual size · Save · Close. Previous and next: two neutral Float Buttons at the sides on desktop; on a phone the detail bottom row's `start` holds them (#2), and a swipe does the same. ← and → everywhere.

#### N5. Locked notes

| Step | Layer | Content |
|---|---|---|
| Lock a note for the first time | form layer, title "Lock notes" | "One passphrase opens every locked note, on all your devices." A compact warning Banner: "Forget it and locked notes can't be opened. Nobody can reset it." Fields PASSPHRASE · AGAIN · HINT (optional). Primary "SET PASSPHRASE" |
| Open a locked note | in the note's own space | overline `LOCKED`, "This note is locked.", PASSPHRASE, a text button "SHOW HINT" beside it when a hint exists (the hint then shows as the field's helper), primary "UNLOCK"; a secondary "UNLOCK WITH YOUR IDENTITY" where the device offers it. Wrong: the field's error, "That isn't the passphrase." |
| Lock again | the note's toolbar | "Lock now": every locked note closes. Vale also locks after 10 minutes idle (as today) |
| Remove the lock | More → Remove lock | asks (X6); toast "Removed the lock from {title}" |

A shared note cannot be locked, and a locked note cannot be shared: the menu shows only the one that applies.

#### N6. Sharing a note

**Share** (More → Share…; form layer, title "Share "{title}"").

| State | Shows |
|---|---|
| No notes relay | "Sharing works through your notes relay, the same one that syncs your devices." · secondary "OPEN SYNC" (T5) |
| Not shared | two `RadioRow`s: CAN EDIT ("Anyone with the link can change this note.") · CAN VIEW ("Anyone with the link can read it."). Primary "CREATE LINK" |
| Shared | Field Row `LINK` · the link · "COPY LINK"; Field Row `PEOPLE WITH THE LINK` · "Can edit" · CHANGE; secondary "EMAIL IT"; text button "STOP SHARING" (asks, X6) |

In both shared and not-shared states, one caption: "Images in the note stay with you." and, when the share has no key, "Your relay can read shared notes, as it can read the rest."

**Open a shared note** (X1's Notes group at every width; ⌘K). A form: LINK. Not a share link: the error, "That isn't a shared-note link." Primary "ADD TO MY NOTES" (or "OPEN IN TEAM" when the link is a conversation). Toast "Added {title} to your notes".

**A guest's note.** The overline ends `// SHARED // YOU CAN EDIT` or `// YOU CAN READ`. When the owner stops: toast "{Owner} stopped sharing {title}" with the line "It's your own note now".

#### N7. Quick Note

**Job.** Jot something about what is open, without leaving it. Not for a team member.

**Entry.** ⌥N; quick create; ⌘K; "QUICK NOTE" in a conversation, event or person.

**Layout** (`AdaptiveDialog`, form 640). Header: overline `QUICK NOTE // {WHAT IS OPEN}` with a text button "UNLINK" beside it, title "Quick note", close. Body: free text with no box, placeholder "The first line is the title." Under it, when notes already link here: `SectionHeader` HERE ALREADY with those notes as rows. One primary: "DONE" (saves and closes; closing any other way saves too, as today). Toast "Saved to Notes" with OPEN.

### 4.6 Settings

#### T0. The Settings page

**Job.** Change one thing and get back.

**The frame** (`SettingsFrame`, #13; decisions §5).

- **Desktop and medium.** Page head: overline `SETTINGS // PERSONAL + WORK` (the accounts' names, as drawn), title "Settings". Under it a section list, 204 px, with "Find a setting" (a `SearchField`) at its top, since there are more than ten sections; the sections in four overline groups; the chosen one `current`. Beside it the section in one column up to 720 px, headed by its title and one line. Breadcrumb `SETTINGS // MAIL`; status `VALE 2.4` where the build knows its version. The sidebar's Settings item is current (`aria-current="page"`); the section list's chosen item carries `aria-current="true"`.
- **Phone.** The top-right button pushes "Settings": "Find a setting", then the drawn rows that have a real setting behind them (the ACCOUNTS group of Mobile / 16, as drawn), then `ALL SETTINGS // 11` and the section list. Each section pushes: `TopBar` back and the section's name; rows in the stacked size.
- **The update mark** (T12) sits on the way in: the Settings Nav Item, the rail item, and the phone's top-right button (NA3).

**Sections, in order, and who sees them** (the conditions are today's).

| Group | Section | Shown when |
|---|---|---|
| `ACCOUNTS` | T1 Accounts | always |
| | T10 Team members | a gateway's owner |
| `MAIL` | T2 Mail | an account exists; not a team member |
| | T3 Signatures and templates | the same |
| | T7 AI summaries and replies | the same |
| | T8 Notifications | an account exists; not on a gateway; not a team member |
| `CALENDAR AND NOTES` | T4 Calendar | not a team member |
| | T5 Notes | not a team member |
| `VALE` | T9 Appearance | always |
| | T6 Shortcuts and gestures | always |
| | T12 About | the desktop app, or a gateway's owner |

A group with no section shown is left out. A team member sees Accounts, Appearance, and Shortcuts and gestures; with three sections there is no "Find a setting".

**Row grammar.** A choice follows 3.2's rule (chips, `RadioRow`s, or CHANGE with a menu). An on or off is a `ToggleRow`. A thing with its own page is a `FieldRow` with "MANAGE" or "EDIT". A fact that cannot be changed is a `FieldRow` with no action. Changes save at once and silently; only sub-forms have a Save. A save that fails returns the control to its old value with one critical line under the row in the server's words. How-to text is one line at most; safety and privacy lines stay in full (4.0).

**States.** Loading a section: three skeleton rows.

#### T1. Accounts

1. One caption, by build: "Mail stays on this device. Passwords are kept in your system keychain." or, on a gateway, "Mail is kept on your gateway. Passwords are sealed there with its key." In the web demo: "You're using the web preview with sample mail. Connecting real accounts needs the desktop app for now."
2. `SectionHeader` ACCOUNTS with a count. One `FieldRow` per account, as drawn: label = `displayName`; value = the provider's name, then the state after `//` ("Fastmail", "Gmail // sign-in needed", "iCloud // first sync"); description = the address, then `Synced Thu 09:16`, or the error in `critical-text`; action "MANAGE", or "SIGN IN" when an OAuth account lost its sign-in (its loading state while the browser is open). The provider's name: `google` Gmail, `microsoft` Outlook, `i_cloud` iCloud, `jmap` "Fastmail" when its session URL is on fastmail.com and "JMAP" otherwise, `generic` IMAP.
3. `SectionHeader` ADD AN ACCOUNT: the six providers as `NavItem`s. Each opens X8's step 2 in this column (pushed on a phone).
4. On a gateway, for its owner, last: `SectionHeader` GATEWAY, `FieldRow` SIGNED IN · "This gateway" · "SIGN OUT".

**Manage an account** (pushed in the column). Field Rows ADDRESS · PROVIDER · MAIL (the sync time or the error) · CALENDARS AND CONTACTS ("Connected", the error, or "Not connected" with "CONNECT"). Connect opens a form: the app password, or CALENDAR SERVER and CONTACTS SERVER; primary "CONNECT". At the end, a text button "REMOVE ACCOUNT" in `critical-text` (asks, X6).

**A team member** sees one block: "You're signed in as {name} on a shared inbox. Its accounts belong to the owner." and a secondary "SIGN OUT".

#### T2. Mail

| Group (`SectionHeader`) | Row | Part · values |
|---|---|---|
| READING | REMOTE IMAGES | three `RadioRow`s: Ask ("Blocked until you load them, message by message. Images can tell a sender you opened their mail, and when.") · From contacts ("Loaded for people in your contacts; asked for everyone else.") · Always ("Every message loads its images. Senders can see when you open their mail.") |
| | MARK AS READ | Field Row with chips ON OPEN · AFTER 3 S · MANUALLY; the description is the chosen one's line ("A glance doesn't count." for After 3 s) |
| REPLYING | Quote the message | Toggle Row · "Under an "On … wrote:" line." |
| | Write below the quote | Toggle Row · "The way mailing lists prefer." |
| | Ask for read receipts | Toggle Row · "On everything you send. You can change it per message." |
| SENDING | UNDO SEND | Field Row · "10 seconds" · no action. A fact: the core has no setting (W4) |
| CHECKING | CHECK FOR NEW MAIL | Field Row · "Every 15 minutes" · CHANGE (2, 5, 15, 30 minutes, every hour) · "For accounts without push. With push, new mail arrives within seconds either way." |
| SCREENER | Screener | Toggle Row · "New senders wait for your yes." |
| | SENDERS YOU DECIDED, with a count | rows: the sender; one or two tags SCREENED OUT, BLOCKED, ALWAYS IN {CATEGORY}; trailing action LET IN AGAIN, UNBLOCK or RESET CATEGORY; a sender with two decisions has the second in the row's overflow menu |

Not shown: the drawn "Notify for" (no such filter; W4). The drawn "Summaries" switch: T7.

#### T3. Signatures and templates

- `SectionHeader` SIGNATURES: one `FieldRow` per account: label = the account; value = the signature's first line, or "No signature"; action "EDIT". Edit opens a form: the rich-text field and its format bar; primary "SAVE".
- `SectionHeader` TEMPLATES with a count and the header action "NEW TEMPLATE". Rows: the name; the subject in mono. A press opens the template form; the overflow menu holds DELETE (toast "Deleted {name}" with UNDO). The form: NAME · SUBJECT (helper "Fills an empty subject.") · the text; primary "SAVE TEMPLATE".
- No account: one caption, "Add an account first."

#### T4. Calendar

| Group | Row | Part |
|---|---|---|
| CALLS | Calls open in their apps | Toggle Row · "Zoom and Teams. Off: every call opens in the browser." |
| MENU BAR (not on a gateway) | Calendar in the menu bar | Toggle Row |
| | Show what's next | Toggle Row · "Beside the icon, like "Design review in 25 min"." |
| TIME | SECOND TIME ZONE | Field Row · "None" or a city · CHANGE (the searchable list from C3) |
| | WEEK STARTS | Field Row · "Monday" · no action; a fact from the device's region |

Not shown: the drawn "Week numbers" and "Default alert" (no settings behind them; W4).

#### T5. Notes

| Group | Row | Part |
|---|---|---|
| SYNC | SYNC BETWEEN DEVICES | Field Row · "Off", "Connecting…", "Up to date", or the error in `critical-text` · "SET UP" or "CHANGE" |
| | END-TO-END ENCRYPTION | Field Row · "Off" or "On" · "TURN ON". Once on: a `SecretField` row KEY (#49; hold to show, Copy) |
| READING | Find text in images | Toggle Row · "Read on this device." |
| | Move checked items down | Toggle Row |
| MOVING | IMPORT | Field Row · "Apple Notes, Google Keep, Markdown" · "IMPORT" |
| | EXPORT | Field Row · "All notes as Markdown" · "EXPORT" (toast "Saved notes to {path}") |

**Turn on end-to-end encryption** (`ConfirmDialog` with a list, NA4). Title "Turn on end-to-end encryption?" Body: "Only your devices will be able to read your notes. The relay keeps them, but can't open them." Then three lines: `key` "You'll get a key. Each of your other devices needs it to keep syncing, so copy it there." · `link--off` "Notes and conversations you've shared stop working. Share them again for a link that's encrypted too." · `trash-can` "The relay deletes the readable copies it has. It can't go back to readable sync." Yes: "TURN ON" (loading while it unshares and re-uploads). Cancel takes focus.

**Set up sync** (form). RELAY ADDRESS (helper "Any Hocuspocus server works.") · ACCESS TOKEN (helper "Kept in your system keychain.", or on a gateway "Sealed on your gateway.") · ENCRYPTION KEY, only when the relay is encrypted (`SecretField`; helper "Paste it from a device that already syncs."). Primary "TURN ON SYNC" or "SAVE". A text button "TURN OFF SYNC".

**Import** (form layer, title "Import notes"). Three `NavItem` rows, each with one line of how: Apple Notes · Google Keep · Obsidian, Bear or any Markdown. Then "CHOOSE A FOLDER…" (primary) and "CHOOSE FILES…" (secondary). While it runs: a segmented `Progress` and "Importing…". Done: "Imported 24 notes." and a secondary "DONE". One caption: "Notes are copied in. Nothing changes where they came from."

#### T6. Shortcuts and gestures

1. `SectionHeader` SWIPES IN THE MAIL LIST. A preview: one row drawn with skeleton bars, no words, and its four tiles as now set (not interactive; hidden from screen readers). Then four `FieldRow`s, each with CHANGE and a menu of `SWIPE_CHOICES`: LEADING · TRAILING, OUTER (description "A full swipe runs it.") · TRAILING, MIDDLE · TRAILING, INNER. Saves silently (T0).
2. `SectionHeader` KEYS IN MAIL, then KEYS IN CALENDAR: one row per command: what it does, and a button showing its key as a `Kbd`. Pressing it captures the next key ("Press a key…"; Esc cancels). A key already in use swaps with the other command; a toast says which ("Swapped with Star"). "ADD KEY" where none is set; the overflow menu holds "REMOVE".
3. `SectionHeader` THESE DON'T CHANGE: Esc · `?` · ⌘K · ⌥N · ⌘, · ⌘\ · ⌘Z, as facts with what each does (X7).
4. A secondary button "RESET KEYS", disabled with the reason "Nothing differs from the defaults." until something does. One caption: "Keys follow you to every device on your account."

#### T7. AI summaries and replies

One caption first: "Off unless you turn it on. A conversation goes to the model only when you ask for its summary or replies."

- MODEL RUNS: four `RadioRow`s: Off ("Vale never sends your mail to a model.") · On this computer, or On your own server on a gateway ("Ollama, LM Studio or similar. Mail stays on your machines.") · Claude, with your API key ("What you ask about goes to Anthropic.") · Another service, with your API key ("What you ask about goes there.").
- Then, by choice: SERVER ADDRESS or SERVICE ADDRESS (Text Field with its real helper) · MODEL (a menu of what the server lists; a Text Field when it lists none).
- API KEY, with a key provider: a write-only password Text Field with "SAVE"; Vale never reads a key back. Once saved: Field Row API KEY · "Saved in your system keychain" (or "in the gateway's sealed store") · two text actions "REPLACE" and "REMOVE".
- A status row: "Checking the connection…", "Connected.", or the error in `critical-text`.

The drawn "Summaries" switch is not built: summaries are made only on request (W6).

#### T8. Notifications

- Two `RadioRow`s: "On the phone's schedule" ("No server. Usually every 15 minutes to a few hours.") · "Instant, through your relay" ("A small server you run. It holds your app passwords.").
- With the relay: RELAY ADDRESS · RELAY TOKEN (helper "Saved. Leave empty to keep it.") · UNIFIEDPUSH ADDRESS where the phone uses it. Primary "CONNECT TO RELAY" (then "SAVE").
- `SectionHeader` ACCOUNTS ON THE RELAY: a row per account with a tag: INSTANT · WAITING · NEEDS ATTENTION.
- A secondary button "SEND A TEST". Toast "Test sent" with the line "It should arrive in a few seconds".

#### T9. Appearance

One `FieldRow` THEME with single-choice chips SYSTEM · STONE · GRAPHITE (decisions §5). Tooltips: Stone "Light", Graphite "Dark", System "Follows your device's light or dark setting." The change applies to the whole app at once and is kept on the device (the existing `next-themes` store). The drawn "Follow system" Toggle Row goes (Q11).

#### T10. Team members

One caption: "People you add read and reply from this gateway's accounts. Everything else stays yours." Rows: the name; the email in mono, or "Owner (you)"; a tag NOT JOINED YET while pending; trailing action "NEW LINK" (members only); the overflow menu holds "REMOVE" (asks, X6). A secondary button "ADD MEMBER" opens a form: NAME · EMAIL · primary "CREATE INVITATION". Then a `FieldRow` INVITATION LINK · the link · "COPY LINK", with the caption "Works once, for {days} days. It won't show again." (`invite.days`).

#### T11. Gateway (moved)

Its update rows are T12's SERVER group; its sign-out is the last group of T1.

#### T12. About

Two groups (decisions §3). An update that is ready raises no toast; the mark on the way into Settings says it (T0).

- **`THIS APP`** (the desktop app). `UpdateStatusRow`: VERSION · "Vale 2.4" and the channel · the state as its description: "Up to date.", "Checking…", "Downloading 2.5…", "2.5 is ready.", or the failure in `critical-text`. Actions: "CHECK FOR UPDATES" (secondary) · "RESTART TO UPDATE" (the one primary, only when an update is ready) · "RELOAD APP" (text) · "RELEASE NOTES" (a link, when the update has one). `AutoCheckSwitch`: "Check for updates automatically" · "When Vale opens and every six hours."
- **`SERVER`** (a gateway's owner). `FieldRow` VERSION · the running version, with the description "{version} is out." when a newer image exists. Actions: "UPDATE TO {version}" (the one primary, only when newer and the host helper is set up) · "RELOAD SERVER" (secondary; restarts the gateway on the build it runs) · "CHECK FOR UPDATES" (secondary). `FieldRow` LAST CHECKED · the time. `AutoCheckSwitch`: "Check for updates automatically" · "At start and every six hours. It only looks." With no host helper: `FieldRow` UPDATE COMMAND · the command in mono · "COPY". While it updates or reloads: X4's `UPDATING SERVER`, and here the line "The gateway goes away for a moment. Everyone signs in again." Then the sign-in screen (X9).

---

## 5. Copy

_Words for each brief, in the fewest that work. A string given in section 4 is final and is not repeated here. Counts and times shown are formats; the real ones come from the data._

### 5.1 Words used everywhere

| Job | Word |
|---|---|
| Start a create flow | "New {thing}" (NEW LINK, NEW TEMPLATE, New split) |
| Attach or add something that exists | "Add {thing}" (ADD ACCOUNT, ADD TO NOTE, ADD MEMBER) |
| A form's yes | the form's own verb (SEND, SAVE EVENT, PLAN, BOOK), else "Create {thing}" (CREATE SPLIT, CREATE GROUP, CREATE FOLDER, CREATE LINK), else SAVE |
| Leave a form | CANCEL |
| Close a layer that saves by itself | DONE |
| Skip a step | NOT NOW |
| Next step | CONTINUE |
| Take back | UNDO |
| Remove for good | DELETE (things you made) · REMOVE (an account, a member, a lock) |
| Drop unsaved changes | "Discard changes?" · DISCARD · KEEP EDITING |
| Change a value | CHANGE |
| Open a sub-page | MANAGE · EDIT |
| Follow a link | OPEN |
| Copy | COPY · COPY LINK; then "Copied" for 2 s |
| Retry | TRY AGAIN |
| The 30-day holding place | Recently deleted |
| The demo | RESET THE DEMO (6.4) |
| Star | "Star" with the star icon everywhere; the drawn tile says FLAG (Q7) |

### 5.2 Empty states

Overline · title · body · action. "—" means none.

| Where | Overline | Title | Body | Action |
|---|---|---|---|---|
| Inbox | as drawn (`INBOX ZERO // 11:42`) | as drawn | "Snoozed mail comes back at 8:00 AM tomorrow." only when something is snoozed; the drawn "Five messages handled" line is left out (W1) | OPEN ARCHIVE |
| Unread | `UNREAD // 00` | Nothing unread. | — | — |
| Starred | `STARRED // 00` | Nothing starred. | Star mail to keep it close. | — |
| Snoozed | `SNOOZED // 00` | Nothing snoozed. | Snoozed mail waits here until it's time. | — |
| Waiting | `WAITING // 00` | Not waiting on anyone. | Set a reminder when you send. | — |
| Outbox | `OUTBOX // 00` | Nothing waiting to go. | Use the arrow beside Send to send later. | — |
| Archive | `ARCHIVE // 00` | Nothing archived. | — | — |
| Screener | `SCREENER // 00` | No new senders. | First-time senders wait here. | — |
| Assigned to me | `ASSIGNED TO ME // 00` | Nothing is yours. | Conversations you take show up here. | — |
| Team | `TEAM // 00` | Nothing shared. | Share a conversation from its menu. | OPEN A LINK… |
| People · Updates · Newsletters | `{CATEGORY} // 00` | No mail from people. · No receipts or alerts. · No newsletters. | — | — |
| Mail, no account | `MAIL` | Add your first account. | Gmail, Outlook, iCloud, Fastmail or any IMAP account. | ADD ACCOUNT |
| Search, no match | `SEARCH // 00` | Nothing matches. | No mail has "cabin". (by scope) | SEARCH EVERYTHING (not in All) |
| Calendar, all hidden | `CALENDAR` | Every calendar is hidden. | — | SHOW CALENDARS |
| A day with nothing | — | Nothing planned | — | — |
| Tasks | `TASKS // 00` | No tasks. | Checklist items in your notes show up here. | — |
| Booking links | `BOOKING LINKS // 00` | No booking links. | Create one and send it to someone. | NEW LINK |
| Contacts | `CONTACTS // 00` | No contacts yet. | Add one, or connect an account that has some. | — |
| A group | `{GROUP} // 00` | No one fits {group} right now. | People join as their cards change. | — |
| Duplicates | `DUPLICATES // 00` | No duplicates left. | — | — |
| Recently deleted | `RECENTLY DELETED // 00` | Nothing deleted. | Deleted contacts stay here for 30 days. | — |
| Notes | `NOTES // 00` | No notes yet. | Start one, or bring them in from another app. | IMPORT |
| A smart folder | `{FOLDER} // 00` | No notes in {folder} yet. | They join when they match. | — |
| Notes archive | `ARCHIVE // 00` | No archived notes. | — | — |
| A tag | `{TAG} // 00` | No notes match. | — | — |
| Templates | — | (a caption) No templates yet. Save one from a message. | — | — |
| A list with nothing to show after a failed read | `{PLACE}` (critical) | Can't load {place}. | The server's words, or "Check that your gateway is running." | TRY AGAIN |

"Nothing open" detail states are in M4, C2, P2 and N2.

---

## 6. For Sean

### 6.1 Questions

Each says what it is, why it matters, and what is needed. The pick stands until Sean answers.

**Q1. Calendar: cards by default, with an "Hours" switch?** You drew Day and Week as stacked cards. The app's calendar today is a time grid with press-to-create, travel bands and a second zone. This keeps both: your cards by default, one switch for the grid (on a phone, Day only). **Needed:** yes, or which is the default.

**Q2. An event opened from Week or Month on desktop: a dialog?** The week needs the full width, so there is no detail column. This opens a 560 px review dialog; today a side panel squeezes the grid. **Needed:** dialog or side panel. I recommend the dialog.

**Q3. "Scheduled" becomes "Outbox", and failed sends get a home?** The lane gains SENDING (in the undo window) and NOT SENT (failed) beside SCHEDULED. The core keeps failed items forever and has no call to clear one, so they stay listed. **Needed:** yes or no to the name (if no, the lane stays "Scheduled" with the same sections), and whether the core may gain one call to clear a failed send (W9).

**Q4. Swipes: may the stored defaults and slots change?** Your four tiles need two defaults to change from "Nothing" to snooze and star (a constant in the core). The four stored slots also fill your four tiles, so a "swipe right, all the way" choice someone made becomes the inner left tile. **Needed:** yes to both, or keep the old slots and show only the tiles that are set.

**Q5. Quick add inside the event form?** The separate one-line field leaves the Calendar; the new-event Title reads a sentence and offers "Use this". The menu-bar window keeps its own field, so one-step adding stays there. **Needed:** yes, or keep the field at the top of Upcoming.

**Q6. Colors as an edge and a square only?** Calendars and notes show their color as a 2 px bar, an 8 px square or a 4 px tile edge, from twelve Unicron swatches. A calendar's server color maps to the nearest swatch, and two that clash take different ones, so a color can differ a little from your other calendar apps. The open note's pane is no longer tinted. **Needed:** yes, or where color should weigh more.

**Q7. "Star" or "Flag"?** The frames call the folder "Starred" and the tile "FLAG"; your decision record says flag; the code says star throughout. This uses "Star". **Needed:** confirm, or "Flag" for both.

**Q8. Faces (ADR-0027).** Mail rows and contact rows lose the photo, as drawn. Each open message keeps a small photo tile in its head. Contact rows name the address book when more than one shows. **Needed:** confirm.

**Q9. Needs-you in Vale.** (a) Which earn the yellow: picked are a follow-up that came due and an unanswered invitation; the new-sender question is a calm neutral notice. (b) May the block hold two text actions (MAYBE and DECLINE)? This is cross-app question 5. If no, one text action "OTHER ANSWERS" opens a menu. (c) The blocks show only inside their conversation, not at the top of every screen (6.4). **Needed:** yes, or your picks.

**Q10. Dates in rows: clock time or relative?** Cross-app question 7. Vale keeps clock time and weekdays, as its frames draw. **Needed:** one answer for all four apps.

**Q11. Theme chips: System, Stone, Graphite?** Cross-app question 8. The drawn "Follow system" switch goes; light and dark appear only in tooltips. **Needed:** confirm the words.

**Q12. Additions to drawn frames, and two departures from the cross-app decisions.** 6.3 lists every control this file adds to a drawn frame; 6.4 lists where Vale departs from the shared decisions. **Needed:** accept, or strike rows.

**Q13. The smaller changes to recorded decisions, as a set.** DC4, DC5, DC7, DC8, DC10, DC12, DC13 and DC14 in 6.2. **Needed:** approve as a set, or name the ones to leave. I recommend all.

### 6.2 Recorded decisions this design changes

Each is a proposal until Sean says yes. Every other ADR stands as written.

| # | Decision on record | What changes | Why |
|---|---|---|---|
| DC1 | ADR-0075: Settings, a section list | The `SettingsFrame` (decisions §5): 11 sections in four groups; adds Notes and Appearance; the gateway's rows move to About and Accounts; "New mail on your phone" is "Notifications"; a failed save shows a line, not a toast | One frame in all four apps |
| DC2 | ADR-0025: four swipe slots, short and long each way | The slots fill the four drawn tiles; a full swipe runs the outer tile; new defaults (Q4) | Sean drew three tiles and one |
| DC3 | ADR-0038: a note's color tints its pane | A 4 px edge on the card and a square in lists (Q6) | One identity color per app; content first |
| DC4 | ADR-0037 and the baton's sheet rule: Quick Note and editors use the adaptive sheet | They follow 3.2: dialogs on desktop | The direction's rule |
| DC5 | ADR-0036: the sender panel as a column by container width | One number: a third column when the detail column is 960 px or wider | The new detail column is 648 px at 1440 |
| DC6 | ADR-0007, ADR-0017: live states are toasts | Live states go to the strip and status line | decisions §1 |
| DC7 | ADR-0021, ADR-0028: sets, Tasks, booking links in the calendar's side list | Sets join the calendars group; Tasks and Booking links become places | A task list is a place, not a panel |
| DC8 | Baton rules of 2026-10-15: frosted menus, round icon buttons for dialog actions, a floating sheet close | Superseded by the 2026-11-12 direction | The app spec flags it (its question 12) |
| DC9 | The lane "Scheduled" | "Outbox", with SENDING, NOT SENT and SCHEDULED (Q3) | A failed send has no home today |
| DC10 | Events and unsaved writing are deleted or dropped at once | They ask first (X6) | Neither can be undone today |
| DC11 | ADR-0027: faces and sources | Rows lose photos, as drawn; message heads keep them; contact rows name the book when more than one shows (Q8) | As drawn |
| DC12 | ADR-0076, ADR-0077: updates | No toast when an update is ready; a mark on Settings; server updates in About › SERVER | decisions §3 |
| DC13 | Merging duplicates runs at once | It asks first | decisions §10: merged details cannot be split again |
| DC14 | ADR-0032: single-key commands, a mail-only search key | Fixed keys ⌘, ⌘\ and ⌘Z join the list; the search key works in every section | decisions §6 |

### 6.3 Additions to drawn frames

| Frame | Added or changed here | Why |
|---|---|---|
| Mobile / 01 Inbox | the chips row (M2); two compact summary rows (Screener, newsletters); an overflow button on each row | features that exist; decisions §10 |
| Mobile / 02 Message | Star, Snooze and Mark unread in More; the Composer's expand button; the notice slot; SUGGEST REPLIES under the last message; a photo tile per message head | features that exist |
| Mobile / 03 Compose | the CC text button; More in the bottom row; a long press on Send | features that exist |
| Mobile / 04 Search | scope chips with counts in place of FROM and HAS ATTACHMENT (W3); no tab marked | no data for the drawn chips; decisions §6 |
| Mobile / 05 Folders sheet | the core's lanes (no Drafts, Sent, Spam; W7); "All" and "Add an account…"; the MORE group | real lanes; decisions §7, §8 |
| Mobile / 06 Inbox zero | the header overline without an unread count; the "handled" line left out (W1) | no data |
| Mobile / 08 Day | the DAY · WEEK · MONTH chips and paging under the title | the frame has no way to Week or Month |
| Mobile / 09 Event | a Join Float Button when there is a call | the call is a feature |
| Mobile / 11 Contacts | letter sections, no Favorites (W5); the book's name when more than one shows | no data; ADR-0027 |
| Mobile / 12 Person | More in the top bar; company and title in place of "Favorite // since 2019" | features that exist; no data |
| Mobile / 13 Edit | one NAME field (W5) | no data |
| Mobile / 14 Notes | `NOTES // 24` (two digits) | decisions §13 |
| Mobile / 16 Settings | rows with no setting behind them left out (W4, W6); "Find a setting" and the full section list under the drawn rows | no data; decisions §5 |
| Desktop / 01 Inbox | the "Search" Nav Item; the message Toolbar on the meta line; row overflow buttons | decisions §6, §10; actions that exist |
| Desktop / 02 Compose | SAVE DRAFT left out (W2); CC; the footer Toolbar; the split SEND; a 6-line field (rules 8.5) | no data; features that exist |
| Desktop / 06 Week | UPCOMING added to the chips; the paging row; one calendar group per account in place of `CALENDARS // 03` | features that exist; the code groups by account |
| Desktop / 07 Event | `UPCOMING // 30 DAYS` in place of 14 | the code's real range |
| Desktop / 09 Contacts | groups from labels and smart groups, no Favorites (W5); the CLEAN UP group | real data |
| Desktop / 10 Edit | one NAME field (W5) | no data |
| Desktop / 11 Notes | smart folders, Archive and "Open a shared note…" in FOLDERS; a TAGS group | features that exist |
| Desktop / 12 Settings | the `SettingsFrame` in place of one page; Theme chips in place of THEME CHANGE and "Follow system"; rows with no setting left out | decisions §5; no data |
| States / 01 Swipe | tiles follow the person's setting; FLAG reads STAR | Q4, Q7 |
| States / 02 Scrolled | the strip's meta without an unread count | no data (W1) |
| States / 03 Quick create | a fifth row, "Quick note" | a feature that exists |

### 6.4 Departures from the cross-app decisions

| Decision | Vale | Why |
|---|---|---|
| §12: "Leave the demo" | "Reset the demo" | Vale's demo build has nowhere to leave to; its action clears the demo's data and starts over (`app/demo-bar.tsx`). The cross-app critic named this fallback (its finding 25) |
| §1: needs-you as one block at the top of the content column on every screen | Vale's blocks show only inside the conversation they belong to | Each belongs to one message, and a mailbox can hold many; on every screen they would be a stream of yellow (Q9) |
| §1: toast times | Due reminders show 15 s; missed ones stay until closed | The one stated exception: they are timed |

### 6.5 Wishes: data the designs want and the core does not have

Nothing below is built or faked. Each brief shows the honest version.

| # | Wish | Unlocks |
|---|---|---|
| W1 | Unread and total counts per lane, account and section | `INBOX // 12 UNREAD`, sidebar counts, the "handled since" line |
| W2 | Saved drafts; Bcc | the drawn SAVE DRAFT and Drafts folder; no "Discard changes?" on mail |
| W3 | Search over all mail in one call, with "from" and "has attachment" filters; an event search; recent searches | the drawn search chips; one query in place of six |
| W4 | Preferences: undo-send length, week numbers, default alert, "notify for" | the drawn settings rows with nothing behind them |
| W5 | A favorite flag on contacts; first and last name as two fields | the drawn Favorites and the two name fields |
| W6 | Summaries made without asking, as a setting | the drawn "Summaries" switch |
| W7 | Sent, Drafts and Spam as lanes | the drawn folders |
| W8 | Your own answer on each calendar occurrence; the assignee on each mail row | "maybe" and "declined" events drawn differently; who has what in a shared inbox list |
| W9 | A call to clear a failed send | a failed row that can be dismissed (Q3) |
| W10 | A call to add an event sent for information only | "Add to calendar" on such a message |

Not core, and not built in this pass: Reply all (a draft already holds several To and Cc addresses; it is a new app feature), and a help page Vale could link long explanations to.

---

## 7. Build order

_These join the slices in [app-vale.md](app-vale.md#build-plan-slices). Slice numbers are that file's; a letter marks a slice this spec adds. Every slice runs that file's checks (lint, build, the ratchet, screenshots at 390 × 844 and 1440 × 900 in both themes)._

**Before any of them:** the Unicron parts in section 1. #1, #2, #4 to #6, #13, #15 to #17, #19, #21, #22 and NA1 to NA7 block almost everything. A slice that needs a part Unicron does not have yet waits, or builds only its briefs that do not need it; it never makes a local look-alike.

| Slice | Briefs | Needs | Verified when |
|---|---|---|---|
| 3 Shell | X1, X4, X6, X10; section 3; medium width | #2, #4 to #9, #12, #14 to #17, #19, NA1, NA2, NA5, NA6 | Every place in 3.5 is reached in the taps listed, at all three widths. One item per nav list is current on every screen; none on Search but Search. A forced sync, a send and `navigator.onLine = false` each show their X4 row; two sends in one window show the newest and both Outbox rows. A toast on a phone never makes a third bar. Team-member mode shows Mail only, no tab bar. Each question in X6 opens with focus on Cancel. One screenshot at 844 × 390 |
| 4 Mail lists | M1, M2, M3 | #21, #25 | A screenshot of every lane, empty and filled. A row shows count, star, attachment, account and "No reply yet" from demo data. Each swipe tile follows the setting; a full swipe archives and UNDO restores; SCREEN OUT does not run on a full swipe. A split chip filters; its form saves and its delete undoes. The bundle's actions work from its overflow button on a phone |
| 5 Reading and writing | M4 to M8 | #18, #22, #24, #27, #30, #35, #36, #40, #46, #48 | A five-message thread, HTML with blocked images, every invitation method and state in M5, all three unsubscribe methods, and a due follow-up each render and act. Only one needs-you shows when two apply, with `// +1` and the WAITING ON YOU row. The composer sends with chips, Cc, an attachment, a template and a send time; closing asks per X6, including a message reopened by Undo. A scheduled message can be sent now, moved, edited (closing unchanged puts it back) and deleted with UNDO. A failed send, from a unit test with a client stub whose send fails (the demo cannot fail a send), shows the banner, the toast and the NOT SENT row once |
| 5a Team | M9 | #58 (app-level), #30 | With a local relay: share a conversation, open it as a guest, comment, write a reply together, use it as the reply, stop sharing. On a debug gateway: assign and leave a team note; the owner deletes another's note. One Composer per screen. `pnpm --filter notes-relay test` stays green |
| 6 Search | X2, X3, X7 | #16, #45, NA2 | Each scope returns demo results; the lane chip finds Screener and Starred mail; ALL groups and SHOW ALL switches; a result opens and Back keeps the query. The search key works in every section; Esc clears then leaves. ⌘K lists every section and ends with "Search everything for". `?` lists the person's keys and the fixed ones |
| 7 Calendar | C1 to C5, X5 | #39, #55, #56 | Screenshots of Upcoming, Day, Week and Month with Hours off and on, phone and desktop. The selected and next events never look alike in one view. An event with a call, guests, travel and another zone shows every row. Edit one event of a series; delete asks with the three scopes. Hide a calendar; save, apply and delete (with UNDO) a set. A due reminder toasts; two missed ones make one toast and a list that ⌘K reopens |
| 7a Calendar places | C6, C7, C8 | #1 | Check off and plan a task; the planned link opens the event. Create a booking link, preview it (the preview banner shows), book, then move and cancel through the change page; "just taken" reloads. `?mini` renders at 320 px in both themes, and its quick add adds an event |
| 8 Contacts | P1 to P5 | #23, #24, #26, #53 | A person with a photo, two emails, two phones, labels, meetings and mail. Edit in the pane with an error; leaving with changes asks; fill from a pasted signature; remove the photo. A smart group saves and deletes with UNDO. Merge asks; restore from Recently deleted. Restore contacts shows names and UNDO works |
| 9 Notes | N1, N2 | #33, #35, #55 | List, cards and map in both themes; the map's selection is not solid. A note with every block type; pin, remind, color, tag, link, archive, delete with UNDO. A rename shows the UPDATE LINKS banner. A smart folder saves |
| 9a Notes extras | N3 to N7 | #16, #49 | Draw, clear and undo, save and edit a sketch. Scan two pages from files. View images with previous and next by button on a phone. Lock, unlock with the hint shown only on request, lock now, remove the lock. Share by link with the privacy caption, and open it as a guest. Quick Note from a conversation saves and links |
| 10 Settings | T0 to T12 | #13, #22, #23, NA3, NA4, NA7 | A screenshot of every section at both sizes and themes, and the phone's first Settings screen. Each row changes its real setting and survives a reload; a forced failure shows the line under the row. The theme chips switch the whole app. A key is remapped and a taken key swaps. Encryption shows its three lines before turning on. The update mark shows on the way into Settings |
| 12 Outside the shell | X8, X9 | #1, #37 | With no account: the welcome screen, a disabled provider with its reason, a password provider, the browser wait state, the own-client form; "Not now" enters the app. On a gateway: sign in, a wrong password, join, an ended invitation |

**Order and owners.** Slice 3 first, as the app spec says. Then the three agents of that file's table keep their folders: mail takes 4, 5, 5a and 6; calendar and contacts take 7, 7a and 8; notes and settings take 9, 9a, 10 and 12. X2 removes the search fields from all four sections' lists, so the mail owner lands it after 8 and 9 have restyled those lists, or agrees the removal with each owner first.

**Each slice's hand-off also lists** what it kept from the inventory (section 2), row by row, so a feature lost by omission is seen at review, not in use.

---

## 8. Critique and what changed

_Each finding was checked against the code, the rule or the frame it cites. "Real" means it held. Ids: S = the system critic, P = the product critic, C = the cross-app critic (its finding number). To tighten the file, the old 5.3 (a table repeating section 4's strings) was removed; strings that lived only there moved into their briefs._

### 8.1 Cross-app decisions applied (binding)

- **§1 Five channels.** X4 rewritten around them; due reminders are the stated exception (X5); toasts 6 s or 4 s, three at most, no full stop, named; phone toasts in the strip slot (NA6); "Copied" for 2 s on COPY controls (4.0). Vale's blocks stay in their conversation (6.4).
- **§2 Needs-you details.** A second waiting thing is a row under WAITING ON YOU; the block's title takes `// +1`; two text actions with a fallback (M5, Q9).
- **§3 Updates and About.** The update toast is gone; a mark on the way into Settings (NA3 for the phone button); About has THIS APP and SERVER; the Gateway section is folded away; the kit's words ("Check for updates automatically", "Reload server").
- **§4 Sign-in and first run.** Focus frame 432 with the lockup at the top of the column; "LOOK AROUND FIRST" became "NOT NOW"; wrong-password lines read "That isn't the …" (X8, X9, N5).
- **§5 Settings.** `SettingsFrame`: content up to 720 (was 648), four groups, a section head, the phone's drawn rows first, "Find a setting", T8 renamed "Notifications", silent saves with a failure line. The choice rule moved T2's images and T7's model to RadioRows, MARK AS READ to chips, N6 to RadioRows, P5 to CHANGE. Theme is three chips; the "Follow system" switch is gone.
- **§6 Search and keys.** Phone search layout; the Search Nav Item with the key (NA2); nothing before typing; Esc clears then leaves; `SEARCH // 00`; `Highlight`; counts on chips; ⌘K's last row; `?`, ⌘, and ⌘\.
- **§7 Switchers.** The whole page head and the collapsed title are the button; "Add an account…" ends the ACCOUNTS group.
- **§8 Undrawn places on a phone.** Section places stay in the page-head sheet; Vale has no app-wide places besides Settings; the second tap on a tab (#12); "CHECK AGAIN" is the plain path for pull to refresh.
- **§9 Errors and empty.** A failed read keeps the last good list; a failed action is a line by the control; "Nothing open." copy fixed in four details; `// 00` overlines; working buttons keep their labels (T1 lost "WAITING FOR THE BROWSER…").
- **§10 Confirmations.** Focus on Cancel (already); "Discard changes?" with DISCARD and KEEP EDITING replaced "Discard this message?" and KEEP WRITING; merge asks (P4); row overflow always on touch, with the Menu key and Shift+F10. No Vale phone button approves, allows or spends, so `FloatButton extended` is not needed.
- **§11 Diffs.** Not used in Vale.
- **§12 Words.** CREATE SPLIT, CREATE GROUP, CREATE FOLDER, CREATE LINK, NEW TEMPLATE, ADD MEMBER; "New split for {domain}" replaced "Make a split"; "Create one" in the booking empty state; RESET THE DEMO (6.4).
- **§13 Numbers.** Two-digit counts (`NOTES // 24`, `{GROUP} // 31`); `08 S` kept; dates stay clock time (Q10).
- **§14 Widths.** Dialog sizes by name (the event dialog is review 560; quick note and the command menu are form 640); the medium back button in the status line; disabled reasons visible; short-screen chrome inherited, with an 844 × 390 screenshot.
- **§15 References.** Section 1 cites 5.1b numbers and keeps the old U ids for its Source column.

### 8.2 System critic

- **S1** Real (`note-detail.tsx` 127–135 has Undo). Note delete is a toast with UNDO in X6 and N2; DC10 and Q13 cover events and unsaved writing only.
- **S2** Real. "Open a shared note…" is in X1's Notes group at every width and in X3; N6 points at both.
- **S3** Real (`screener-settings.tsx`, `sender_store.rs`). T2 keeps ALWAYS IN {CATEGORY} and RESET CATEGORY; M3's way back is the Undo toast and the menu, not T2.
- **S4** Real (lane search; Screener mail outside the merged lanes). X2 adds a lane chip that keeps today's search, and the MAIL scope covers Screener, Waiting and Starred.
- **S5** Real. One name everywhere ("Outbox", Q3), and a SENDING section so the strip's tap lands on its message.
- **S6** Real. One Composer per screen; team notes and comments are Text Fields with secondary buttons under `TEAM // NOT SENT`; USE AS REPLY is secondary.
- **S7** Real. Week and Month keep only the chips in the head, as drawn; paging and Hours sit in a row under it; the list column puts chips and paging on two rows.
- **S8** Real. The soft fill means "selected" where a view has a selection and "next" where it has none, as the frames draw both; the next event in a selection view is neutral with its mono line. Written into #39's use.
- **S9** Real. One notice slot under the title; the title is a label, names go in the body; the fallback is decisions §2's row, not a Banner with three buttons.
- **S10** Real. Each part is mapped to 5.1b or re-expressed (CC and ADD VIDEO CALL in trailing slots, FIND A TIME as a button, row actions in the overflow); the rest are NA1 to NA7; the swatch picker is app-level (1.4).
- **S11** Real. The phone viewer has previous and next in the detail bottom row.
- **S12** Real. Toasts use the strip slot (NA6); the format bar replaces the bottom row while typing; SUGGEST REPLIES moved under the last message; the scrolled sending strip is `08 S` and UNDO.
- **S13** Real. Phone paragraphs added to M7, M9, C2, C6 and C7; C3's phone layout stated. Phone Week stays as day sections with Hours on, rather than a three-day grid; compact events put the title first and have a 44 px hit area.
- **S14** Real, then settled by decisions §5: the rule is in 3.2. T8 stays RadioRows because each choice needs a sentence; N6 and P5 changed; free slots stay chips as a named exception.
- **S15** Real. 1.3 rewrites the block rule (picked day, else today); the one-day grid drops its header on a phone; the map's selection is an outline on soft; squares are 8 px.
- **S16** Real, but decisions §5 keeps a section list beside the content, so the inner list stays. T0 says which item carries `aria-current`, and 3.3 says one current item per nav list.
- **S17** Real. Q9 asks which things earn the yellow; the Screener question became a neutral notice; the 96 px problem is gone because the slot sits under the title.
- **S18** Real (`colors.ts`, `lib/sketch.ts`). Collision and no-color rules in 1.3, told to Sean in Q6; inks are the fourth "more than tokens" place.
- **S19** Real. The pointer row is phone only; both summary rows are compact; the T6 preview has no words; GO TO left Search.
- **S20** Real. The switcher swipe starts 24 px in; the strip's text area and UNDO are siblings (NA5); the chip-row fade is dropped.
- **S21** Real. NA1 gives checkbox and radio roles; it amends 5.1a.
- **S22** Real. Each answered: Day steps a day; at medium every event is pushed; a rail click creates and a long press opens quick create; no TopBar title at rest on details; a strip floats alone where there is no bottom row; compact Banner text wraps (NA7); the swipe-side move is in Q4.
- **S23** Real. N2's "change" corrected; calendar groups per account listed in 6.3; the critical status tone is used for Desktop / 05's drawn status.
- **S24** A record of checks, not a defect. No change; the slice checks name the hot spots it expects.

### 8.3 Product critic

- **P1** Real (`relay-dialog.tsx` 181–236). T5 keeps the three consequences in a `ConfirmDialog` with a list (NA4).
- **P2** Real (`lock.tsx` 188–193). The hint shows only after "SHOW HINT".
- **P3** Real. Both share dialogs keep their privacy captions; the relay sentence hides when the share has a key.
- **P4** Real (`unsubscribe.tsx`). Three bodies and three toasts by method.
- **P5** Real (`ai-settings.tsx`). API KEY is write-only; once saved it is a fact row with REPLACE and REMOVE; the keychain words vary by build.
- **P6** Real (`invite-card.tsx`, `invite-planning.tsx`). M5's table rebuilt per method and state: REMOVE FROM CALENDAR, UPDATE YOUR EVENT, the CALENDAR choice, the call rows, proposals and every counter state; ADD TO CALENDAR moved to W10.
- **P7** Real (`store.rs` 1092–1156). NOT SENT rows offer EDIT only, stay listed, and raise the banner once per item; W9 and Q3 ask for a clear call.
- **P8** Real (`sender_store.rs` 100–111). SCREEN OUT never runs on a full swipe; LET IN does; the T2 claim is gone.
- **P9** Real. T2's decided senders show ALWAYS IN, LET IN AGAIN, UNBLOCK and RESET CATEGORY; the LET IN tag is gone.
- **P10** Real (`mini-calendar.tsx` line 116). The menu-bar window keeps its quick-add field.
- **P11** Real (`team-members.tsx`). NOT JOINED YET, NEW LINK, and the caption from `invite.days` with "works once" and "won't show again".
- **P12** Real (`oauth-sign-in.tsx`). X8 keeps the password sentence, the optional email, and the own-client form with its remove.
- **P13** Real (`booking/page.tsx`). The host's name, the invitation line, "Keep it. It's only for you.", the "just taken" state and the preview warning are back.
- **P14** Real. Same fix as S2.
- **P15** Real. The precedence line is rewritten, and 6.3 lists every addition to a drawn frame for Q12.
- **P16** Real. The bundle row has an overflow button at every width (decisions §10).
- **P17** Real (`store.rs` 396–430). The MAIL scope covers six lanes with paging and the account filter stated; the lane chip keeps today's search.
- **P18** Real (`scheduled-list.tsx` 77, `composer.tsx`). A message asks whenever it holds content; an Outbox message closed unchanged goes back at its time.
- **P19** Real. Note delete keeps Undo; clearing a sketch asks nothing; removing a member keeps its sentence.
- **P20** Real (ADR-0027). DC11 and Q8 added; message heads keep the photo; contact rows name the book when more than one shows.
- **P21** Real (`ai-assist.tsx`). Footer says NEWEST; the honesty caption is back; the error offers OPEN SETTINGS.
- **P22** Real. Same fix as S5.
- **P23** Real. Same fix as S9.
- **P24** Real. Two sends show the newest and both rows; the strip shows on every phone screen; ⌘Z takes back the newest send.
- **P25** Real (`lib/keys.ts` line 26). The Nav Item shows the person's own key; the shell honors it in every section (DC14).
- **P26** Real (`send-later.tsx`). Two lists kept (times on a thread, delays in the composer); the send-later line is the true one.
- **P27** Real. Quick add: new events only, stops once times are touched, USE THIS trims the title, Enter does not save.
- **P28** Real. The zone picker is a searchable list; the sidebar's middle scrolls; 4.0 has a long-text rule.
- **P29** Real. X6 lists every move away from an in-pane form that asks.
- **P30** Real. Day with Hours is full width with the dialog; COMING UP is 30 days from the picked day with MORE; the head's slot is defined by #6's use.
- **P31** Real (`restore.tsx`, `ContactsRestore`). Restore shows names; Duplicates shows the addresses and numbers.
- **P32** Real (`splits.tsx`, `smart-groups.tsx`, `note-folders.tsx`, `calendar-sets.tsx`). All four deletes get UNDO by saving the kept input again.
- **P33** Real (`conversation-view.tsx` 405–410). Nothing about notes for a team member; X10 and T0 agree on three sections.
- **P34** Real. 4.0 says what a blocked clipboard does.
- **P35** Real (`Provider`, `accounts.tsx`). T1 maps providers to names, keeps the address in the description, and varies the keychain words.
- **P36** Real (`tasks.tsx`, `contact-editor.tsx`, `sender-profile.tsx`, `meeting-panel.tsx`, `inbox-team.tsx`, `conversation-view.tsx`). All six are back in their briefs.
- **P37** Real (`NoteSummary`). `// 6 items` names its source; rows drop the snippet on purpose; the color square is in the row; tags combine with folders.
- **P38** Real. Medium has a back button (decisions §14); a sheet row that opens a form closes the sheet first.
- **P39** Real. In Q9, as cross-app question 5, with the OTHER ANSWERS fallback.
- **P40** Real (`reminder-watcher.tsx`). The missed toast stays until SEE or close; the list is kept for the session and in ⌘K.
- **P41** Real. 4.0 says how desktop counts primaries, citing the two frames that draw it; no question needed.
- **P42** Real (no help surface in Vale). Safety and privacy lines stay in full (4.0, T0); a help page is listed as not core.
- **P43** Real (`FIXED_KEYS` has ⌥N). T6 and X7 list it; Reply all is listed as not core.
- **P44** Real (`demo.ts` cannot fail a send). The check uses a unit test with a failing client stub.
- **P45** A record of limits, not a defect. No change.

### 8.4 Cross-app critic, findings that name Vale

- **C1** Real. Section 1 now maps every part to 5.1b; conflicts take the merged picks (focus 432, the whole head as switcher, sizes by name, toasts bottom left); NA1 to NA7 are what remains.
- **C4** Applied as decisions §1 (8.1).
- **C5** Applied as decisions §3 (8.1).
- **C6** Applied as decisions §4 (8.1); Vale's Banner with SIGN IN already matched.
- **C7** Applied as decisions §5 (8.1).
- **C8** Applied as decisions §5 (8.1): theme chips, N6 RadioRows.
- **C9** Applied as decisions §6 (8.1), including counts on Vale's chips.
- **C10** Applied as decisions §6 (8.1): ⌘, and ⌘\ added.
- **C11** Applied as decisions §7 (8.1). 5.1a still names Vale for the Switcher slot; that is the contract's file, not this one.
- **C12** Applied as decisions §8 (8.1).
- **C13** Applied as decisions §4 (8.1); Vale's first step without a primary stays as the allowed exception.
- **C14** Applied as decisions §9 (8.1).
- **C15** Applied as decisions §9 (8.1).
- **C16** Applied as decisions §10 (8.1).
- **C18** Applied as decisions §12 (8.1).
- **C19** Applied as decisions §13 (8.1).
- **C20** Already true in Vale (visible reasons); now cites #37.
- **C21** Applied as decisions §10 (8.1): "always on touch" stated.
- **C23** Applied as decisions §2 (8.1).
- **C24** Applied as decisions §14 (8.1).
- **C25** Applied in part: the banner shows on every screen, compact; the word is "Reset the demo" because Vale's action resets (6.4).
- **C26** Applied as decisions §14 (8.1): inherited chrome and an 844 × 390 screenshot.
- **C27** Applied as decisions §15 (8.1).
