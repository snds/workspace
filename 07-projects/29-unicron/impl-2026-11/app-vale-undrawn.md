---
title: Vale — the undrawn areas, designed as build briefs (Unicron 2026-11)
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 24-vale]
---

# Vale — the undrawn areas, designed as build briefs

_By Claude Fable 5.2 · Claude Code (cloud), 2026-11-13. A design spec only: no source code changed, Figma untouched. Sean asked on 2026-11-13 that the areas outside his Figma redesign be redesigned too. He was away when this was written, so **every brief here is a proposal** for him to review beside the built screens. The questions it leaves for him are in [section 6](#6-decisions-changed-and-questions-for-sean)._

**Read with:** [app-vale.md](app-vale.md) (what Figma draws and what the code has today), [rules.md](rules.md), [apps-contract.md](apps-contract.md), [unicron-contract.md](unicron-contract.md) sections 5 and 6. Where this file and a Figma frame disagree on a drawn screen, the frame wins. This file covers what the frames leave out.

**Three things to know first.**

1. **Nothing is dropped.** Every feature in `apps/web/src` today is in the [inventory](#2-inventory) with a brief. Some move or merge. None goes away.
2. **Only real data.** Each brief names the fields it shows (from `apps/web/src/core/types.ts`). Where a better design wants data the core does not have, the brief builds the honest version and the wish is in section 6.
3. **Same pattern for the same job.** Section 3 sets the shared patterns once (where things open, what a form looks like, where status goes). Briefs point back to them and only state what is their own.

**Words used below.** *Compact* is under 600 px (the phone chrome). *Medium* is 600 to 1023 px. *Expanded* is 1024 px and up. *Lane* is the code's word for a mail folder view (Inbox, Starred, …). *Pushed screen* means a full screen with a back button that replaces the tab bar's content on a phone.

---

## 1. Unicron needs

_Read first by the next Unicron build round. Each row is something these designs need that sections 5.1 and 5.1a of the [Unicron contract](unicron-contract.md) do not list. "Core" means more than Vale will use it. "App-level" means Vale builds it in its own layer from core parts._

### 1.1 Components and variants

| # | Need | What it is | Briefs that need it | Level |
|---|---|---|---|---|
| U1 | **Adaptive overlays** | One family that picks the layer by width. `AdaptiveDialog`: a dialog from 600 px, a sheet below. `AdaptiveMenu`: a dropdown menu from 600 px, a sheet of Nav Items below. `AdaptivePopover`: a popover from 600 px, a sheet below. Same children in both. Today's `AdaptiveSheetContent` (sheet on a phone, side panel above) stays for the sender panel only. | Every overflow menu, picker and confirmation: M4, M6, M8, C2, C3, P2, N2, T1 and more | Core |
| U2 | **Confirm preset** | `ConfirmDialog` on U1: overline, title, one line of body, one action (destructive or primary) and Cancel. The action is the layer's one primary. | X6 and every "asks first" in sections 4 and 5 | Core |
| U3 | **`PageHead` actions and switcher** | (a) A trailing `actions` slot on the title line for Filter Chips and up to two icon buttons (drawn on Desktop / 06 as the Day / Week / Month chips). (b) `switcher`: the overline and title become one button with a 16 px `chevron--down` after the overline. It opens the section sheet. On a phone a sideways swipe on it steps through a list of values. The collapsed small title keeps the button. | X1, M1, C1, P1, N1 | Core |
| U4 | **Detail bottom row (phone)** | `AppFrameBottomRow` for pushed screens, as drawn on Mobile / 02, 09, 12 and 15: `start` (up to two neutral Float Buttons), `fill` (a `Composer`, or empty), `end` (one primary Float Button). No tab bar. | M4, C2, P2, N2 | Core |
| U5 | **Focus frame** | `AppFrameFocus`: no sidebar and no tab bar. App Lockup top left, one column up to 480 px wide, an optional step folio (`STEP 02 // 03`), one primary action. Used outside the signed-in shell. | X8, X9, C7, C8 | Core |
| U6 | **Status with tone, action and countdown** | `AppFrameStatusLine` status slot: `tone` neutral / live / critical, an optional text `action`, an optional segmented `progress`, and it can be a button. `Accessory`: an optional `progress` (a segmented rule on its bottom edge). | X4 (sync, offline, sending and undo) | Core |
| U7 | **`ListRow` slots** | Message layout: `count` after the sender (thread count), `marks` (16 px icons on the subject line, right-aligned under the time), `tag` (one `Badge` before the subject), `account` (a mono label in the meta line). Inline layout: a `leading` slot (Initial Tile S, a color square, a `Checkbox` or a radio). `previewLines` 1 or 2. | M1, M2, M7, P1, N1, X2 | Core |
| U8 | **`Toolbar`** | A row of icon buttons with `role="toolbar"`, one Tab stop, arrow keys inside, a tooltip with the name and its key (`Kbd`) on each, and overflow into an `AdaptiveMenu` when the row is too narrow. | M4 (message actions), N2 (note actions and formatting), M6 (formatting), N3 | Core |
| U9 | **`NeedsYou` with two text actions** | `secondaryActions` takes up to two text-only actions (kind `needs-you-text`). The solid action stays single. | M5 (invitation: Accept, with Maybe and Decline) | Core |
| U10 | **`Banner` compact** | `size="compact"`: one line (icon, text, one text action), 40 px tall, for a notice inside a form or a pane. Tones as today. `info` is the neutral notice. | M6 (send time, their time, error), C3 (series scope), M4 (remote images) | Core |
| U11 | **`FileChip` actions and states** | `onPress` (preview), a trailing action (`save` or `remove`), `busy`, an optional image `thumbnail`, and a `critical` state (over the size limit). | M4, M6, M9 | Core |
| U12 | **`SummaryBlock` states and children** | `state` loading / ready / error, any children in the body (so a suggested reply can be a button row), a footer meta line (`CLAUDE // HAIKU`), and `actions` (Copy, Close). Loading uses the agent "working" motion, since this is model output. | M5 | Core |
| U13 | **`CalendarEvent` for grids** | `swatch` (the calendar's color on the 2 px left edge, from U23), `size="compact"` (one line: time and title, for time-grid blocks and month cells), `selected` (primary-soft and the edge), `mark` (one 16 px icon: `video`, `repeat` or `locked`), and it stretches to a given height. | C1, C2 | Core |
| U14 | **`FieldRow` description, control and wrap** | A `description` line (caption) under the value. The value slot holds a control (Select, Text Field, chips) and wraps. `action` accepts any trigger, so "CHANGE" can open a menu. The label slot accepts a `Kbd` (the shortcuts list). | T1 to T12, C3, P2 | Core |
| U15 | **`NavItem` extras** | `tone="critical"` (the drawn Work account state: warning icon and `!`), a `swatch` in place of the icon (calendar color), a trailing `action` shown on hover and focus (edit a smart folder or group), and a `description` caption under the label (why a provider is unavailable). | X1, C5, P1, N1 | Core |
| U16 | **A field box that holds chips** | The Text Field box as a wrapper: chips and an input inside one box, growing by rows, with the same label, helper, focus and error states. `Chip` gains a critical state (an address that is not valid). | Recipient field (M6, C3), labels (P3), tags (N2), alerts (C3) | Core |
| U17 | **`Tile`** | A pressable raised tile: `surface-raised`, a hairline, an optional 4 px top edge in a swatch color, `selected`. Lockdown's card stack is the same shape. | N1 (note cards) | Core |
| U18 | **A person's message** | `ChatMessage role="peer"`: name and time meta, body, no live color, for words another person wrote. | M9 (team comments and notes) | Core, or app-level if only Vale wants it |
| U19 | **`EmptyState` tone** | `tone="critical"`: the overline takes `critical-text`. For a list that could not load. | X4, C7 | Core |
| U20 | **Filter Chip row that scrolls** | `FilterChipGroup scroll`: one line, scrolls sideways, fades into the ground at the cut edge (the masked fill, no blur), and takes a trailing icon action (`add`). Chips take a `count`. | M2 (categories and splits), P1 | Core |
| U21 | **Toasts clear of the chrome** | `Toaster` reads its offset from the frame: above the status strip and bottom row on a phone, bottom left of the content on desktop. A toast never covers the create button. | X4 | Core |
| U22 | **Tab bar with one section** | When an app shows fewer than two sections (Vale's team-member mode shows Mail only), the bottom row drops the tab bar and keeps search and create. | X10 | Core |
| U26 | **Radio in the new look** | `RadioGroup` restyled (a square mark, like the checkbox), and a `RadioRow`: label and one line of description, built like Toggle Row. | X6 (which events to delete), P4, T8, C7 | Core |
| U27 | **Split button** | A `ButtonGroup` of a primary button and a primary icon button reads as one control (a 1 px ground-colored divider) and counts as one primary. | M6 (Send and Send later) | Core |
| U28 | **`Composer` second action** | A leading icon action beside the attach slot ("expand" to the full form). | M4 | Core |
| U29 | **Dialog sizes** | Named widths: 480 (a question), 640 (a form), 720 (compose), 960 (a viewer or canvas), and full screen. | 3.2 and every dialog | Core |

### 1.2 Tokens and utilities

| # | Need | What it is | Briefs | Level |
|---|---|---|---|---|
| U23 | **Categorical swatches** | `swatch/01` to `swatch/12`: twelve hues solved once per ground for non-text marks (3:1 against `surface-ground` and `surface-raised`). Used only as a 2 px edge, an 8 px square or a 4 px tile edge. Never as text and never as a fill behind text. The yellow of the set is an ochre, well clear of the needs-you yellow. Vale maps a calendar's server color and a note's color name to the nearest swatch. | C1, C5, N1, N2, N3 | Core tokens; the mapping is app-level |
| U24 | **Edge utilities** | `edge-b` (2 px `primary-fill` bottom edge: "today" when it is not the selected day) and `edge-t` (4 px top edge that takes `--rule-color`). `edge-l` exists. | C1, C3, N1 | Core |
| U25 | **No new "today" or "selected day" role** | Decision, so nobody mints one: the selected day is `primary-fill` with `primary-on-fill` text, as drawn. Today, when it is not selected, is default text with `edge-b`. | C1, C3 | Core (a rule, no token) |

### 1.3 Built in Vale's own layer (confirming the contract's list, with their parts)

| Piece | Built from | Briefs |
|---|---|---|
| Recipient field | U16, `Chip`, `ChipRemove`, `AdaptivePopover`, Initial Tile S | M6, C3 |
| Month grid (one part for the date picker, the mini month and the Month view) | plain grid cells, `type-number-count` for dates, U24, U25 | C1, C3 |
| Date picker and date-and-time picker | the month grid, `AdaptivePopover`, Text Field | C3, M7, M8, N2 |
| Week strip | plain cells, U25 | C1 |
| Time grid | plain grid, `CalendarEvent size="compact"` (U13) | C1 |
| Rich-text toolbar | `Toolbar` (U8), `Toggle` | M6, N2 |
| Key capture ("Press a key…") | `Button`, `Kbd` | T6 |
| Sketch canvas and tools, scan cropper, map of notes | `Toolbar`, `Toggle`, swatches (U23), SVG in app code | N3, N4, N1 |
| HTML mail frame | the existing sandboxed `iframe`; ground and ink passed in from the theme | M4 |

---

## 2. Inventory

_Every area the Vale Figma page does not draw, found by walking `apps/web/src`. Paths are under `apps/web/src/`. The last column is the brief in section 4. Drawn screens are in [app-vale.md](app-vale.md) and are not repeated; their undrawn states are._

### 2.1 Across the app

| Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|
| Second level of each section on a phone (only Mail's folders sheet is drawn) and at medium width | lane tabs and chips in each view's header | Folders, calendars, groups, note folders | [X1](#x1-the-second-level-of-each-section) |
| Search beyond Mail on a phone; search on desktop; no results; searching | search fields in `features/mail/index.tsx`, `contacts/index.tsx`, `notes/index.tsx`; `notes/link-picker.tsx` searches all kinds | Find mail, people, notes, events | [X2](#x2-search) |
| Command menu (⌘K) | `features/command-palette.tsx` | Create, go to a lane or section, open settings, switch theme, check for updates, search mail | [X3](#x3-command-menu) |
| Sync, sending, undo send, offline, sync errors outside Mail | Sonner toasts in `mail/composer.tsx` (`OutboxWatcher`), a spinning icon in Mail, error lines in `accounts.tsx`, `calendar/index.tsx`, `notes/index.tsx` | Says what the app is doing and what went wrong | [X4](#x4-status-sync-sending-and-offline) |
| Reminders as they come due, missed reminders | `calendar/reminder-watcher.tsx` | Event alerts, "time to leave", notes that come back | [X5](#x5-reminders-and-alerts) |
| Confirmations and undo | `window.confirm` in `accounts.tsx`; toasts with Undo in `mail/actions.ts` and others | Asks before a loss that cannot be undone | [X6](#x6-confirmations-and-undo) |
| Keyboard shortcuts list (`?`) | `features/keyboard-shortcuts.tsx`, `lib/keys.ts` | Read-only list of keys | [X7](#x7-keyboard-shortcuts-list) |
| First run (no account yet) and adding an account | the empty state in `mail/index.tsx`; `accounts.tsx`, `oauth-sign-in.tsx` | Gets a person from nothing to their mail | [X8](#x8-first-run-and-adding-an-account) |
| Gateway sign-in, first password, joining a team (web only) | `features/gateway-sign-in.tsx` | Signs in to a self-hosted gateway | [X9](#x9-gateway-sign-in-and-joining-a-team) |
| Team-member mode, the demo bar, quick create beyond four items | `app/shell.tsx` (`isMember()`), `app/demo-bar.tsx`, `App.tsx` | A limited shell; a notice in the demo | [X10](#x10-limited-shells-and-quick-create) |
| Medium width (600 to 1023 px) | `shell.tsx` (the rail from 768 px) | The tablet posture | [X1](#x1-the-second-level-of-each-section), section 3 |
| Limits and blocked states: read-only calendars and address books, a clipboard the browser blocks, what a team member cannot open | `calendar/event-detail.tsx`, `contacts/contact-detail.tsx`, toasts in several files, `isMember()` | Says why something cannot be changed | [C2](#c2-the-event), [P2](#p2-the-person), [X10](#x10-limited-shells-and-quick-create) |

### 2.2 Mail

| Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|
| Lanes other than Inbox: Unread, Starred, Snoozed, Waiting, Archive | `mail/index.tsx`, `lanes.ts` | The same list, filtered; each has its own row meta and empty line | [M1](#m1-mail-lists-beyond-the-inbox) |
| Row details the frames leave out: thread count, star, attachment, account, "No reply yet", snooze and reminder times, your own sent mail | `MessageRow` in `mail/index.tsx` | Tells rows apart at a glance | [M1](#m1-mail-lists-beyond-the-inbox) |
| Long lists, paging, loading more, a row leaving its lane while open | `components/virtual-list.tsx`, `useMessagePages` | Keeps a big mailbox usable | [M1](#m1-mail-lists-beyond-the-inbox) |
| Categories (People, Updates, Newsletters), splits and the split editor, the newsletter bundle | `lanes.ts`, `mail/splits.tsx` | Sorts the inbox without moving mail on the server | [M2](#m2-inbox-filters-splits-and-the-newsletter-bundle) |
| The Screener: its lane, the first-time-sender question, its swipes | `mail/index.tsx`, `conversation-view.tsx`, `sender-actions.ts` | New senders wait for a yes | [M3](#m3-the-screener) |
| Conversations: several messages, collapsed and open, HTML mail, blocked images, attachments and their preview, every action | `mail/conversation-view.tsx`, `html-body.tsx`, `attachment-preview.tsx`, `snooze-menu.tsx` | Read and act on a thread | [M4](#m4-the-conversation) |
| Inside a message: invitations and "propose a new time", unsubscribe, signature to contact, shared-note card, follow-up due, linked notes, the sender panel, AI summary and suggested replies | `invite-card.tsx`, `invite-planning.tsx`, `unsubscribe.tsx`, `signature-suggestion.tsx`, `notes/shared-note-card.tsx`, `sender-profile.tsx`, `ai-assist.tsx`, `notes/linked-notes.tsx` | Acts on what a message carries | [M5](#m5-what-a-message-carries) |
| The full composer: From, To and Cc with suggestions, rich text, signatures, templates, attachments, read receipt, "remind me if no reply", their local time, errors, the size limit, reply and forward | `mail/composer.tsx`, `recipient-input.tsx`, `rich-editor.tsx`, `use-rich-editor.ts`, `signature.ts` | Write and send | [M6](#m6-writing-a-message) |
| Send later, the Scheduled lane, undo send, a send that failed | `mail/send-later.tsx`, `scheduled-list.tsx`, `composer.tsx` (`OutboxWatcher`) | Controls when mail leaves | [M7](#m7-send-later-the-outbox-undo-and-failed-sends) |
| Snooze and "remind me if no reply" pickers | `mail/snooze-menu.tsx`, `send-later.tsx` (`FollowUpAtMenu`) | Brings mail back later | [M8](#m8-snooze-and-reminders-on-mail) |
| Shared conversations (the Team lane), sharing a conversation, the shared inbox (Assigned to me, assign, team notes) | `features/team/*` | Work mail with other people | [M9](#m9-working-mail-with-other-people) |

### 2.3 Calendar

| Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|
| The time grid (day and week with hours), the month, paging, Today, a second time zone, travel bands, drag to create | `calendar/time-grid.tsx`, `month-grid.tsx`, `agenda.tsx`, `index.tsx`, `second-zone.tsx` | See time at four ranges | [C1](#c1-calendar-views) |
| Event details the frames leave out: repeats, guests and their answers, video call panel, travel, time zone, read-only calendars, birthdays, link, linked notes, edit and delete for a series | `calendar/event-detail.tsx`, `meeting-panel.tsx`, `join-button.tsx` | Everything about one event | [C2](#c2-the-event) |
| The full event form: date and time pickers, find a time, video call, repeat, alerts, calendar, travel, time zone, guests, notes, errors | `calendar/event-editor.tsx`, `find-a-time.tsx` | Create and change events | [C3](#c3-creating-and-editing-an-event) |
| Quick add ("Lunch with Ana tomorrow 1pm") | `QuickAdd` in `calendar/index.tsx`, `quick-add.ts` | Adds an event from a sentence | [C4](#c4-quick-add) |
| Calendars shown and hidden, sets, holidays and moon phases, calendar sync errors | `CalendarList` in `calendar/index.tsx`, `calendar-sets.tsx`, `interesting.tsx` | Chooses what the calendar shows | [C5](#c5-calendars-sets-and-holidays) |
| Tasks from notes, and planning one | `calendar/tasks.tsx` | Puts a to-do on the calendar | [C6](#c6-tasks) |
| Booking links (owner), the public booking page, the visitor's change page | `calendar/booking-links.tsx`, `features/booking/page.tsx` | Lets other people book time | [C7](#c7-booking-links-and-the-public-pages) |
| Menu-bar mini calendar | `calendar/mini-calendar.tsx` (`?mini`) | Next events in a small window | [C8](#c8-the-menu-bar-calendar) |

### 2.4 Contacts

| Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|
| Labels, smart groups and their editor, A to Z sections, empty and no-match states | `contacts/index.tsx`, `smart-groups.tsx` | Narrow the list | [P1](#p1-contact-lists-and-groups) |
| The person in full: several emails and phones, company and title, labels, note, where the card is saved, copies, upcoming and past meetings, share, delete | `contacts/contact-detail.tsx`, `share.tsx` | Everything about one person | [P2](#p2-the-person) |
| The full contact form: photo, labels, several emails and phones, address book, fill from a pasted signature | `contacts/contact-editor.tsx` | Create and change a card | [P3](#p3-editing-a-contact) |
| Possible duplicates | `contacts/duplicates.tsx` | Merge cards for one person | [P4](#p4-duplicates) |
| Recently deleted; restore every contact to an earlier time | `contacts/recently-deleted.tsx`, `restore.tsx` | Undo losses | [P5](#p5-recently-deleted-and-restore) |

### 2.5 Notes

| Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|
| Cards, the map of notes, smart folders and their editor, tags, archive, due reminders, locked and shared marks, search, sync state | `notes/index.tsx`, `note-folders.tsx`, `note-graph.tsx` | Find and arrange notes | [N1](#n1-note-lists-cards-and-the-map) |
| The note in full: rich text, headings, lists, images, `[[links]]`, links to events, people and conversations, tags, reminder, color, pin, archive, delete, backlinks, who is here | `notes/note-detail.tsx`, `note-editor.tsx`, `mail/rich-editor.tsx`, `link-picker.tsx`, `remind-menu.tsx`, `note-color-menu.tsx`, `wiki-suggest.tsx`, `people-here.tsx` | Write and connect a note | [N2](#n2-the-note) |
| Sketches | `notes/sketch-sheet.tsx`, `lib/sketch.ts` | Draw in a note | [N3](#n3-sketches) |
| Scans, text found in images, the image viewer | `notes/scan-sheet.tsx`, `note-image.tsx`, `image-viewer.tsx` | Capture paper and read images | [N4](#n4-scans-images-and-the-viewer) |
| Locked notes: set a passphrase, unlock, lock | `notes/lock.tsx` | Seals a note | [N5](#n5-locked-notes) |
| Share a note, open a shared note, when the owner stops sharing | `notes/share-dialog.tsx`, `sync-runner.tsx` | Write with other people | [N6](#n6-sharing-a-note) |
| Quick Note | `notes/quick-note.tsx` | A note about what is open, from anywhere | [N7](#n7-quick-note) |
| The "Update links" question after a rename | `notes/note-detail.tsx`, `rename-links.ts` | Keeps links pointing at a renamed note | [N2](#n2-the-note) |
| Sync between devices, end-to-end encryption, import, export, two notes preferences | `notes/relay-dialog.tsx`, `import-dialog.tsx`, the More menu in `notes/index.tsx` | Set-up and housekeeping | [T5](#t5-notes) |

### 2.6 Settings

| Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|
| The page itself on desktop and on a phone | `features/settings/index.tsx` | Section list and content (ADR-0075) | [T0](#t0-the-settings-page) |
| Accounts: list, add, sign in again, connect calendars and contacts, remove; the team member's view | `features/accounts.tsx`, `oauth-sign-in.tsx` | Manage accounts | [T1](#t1-accounts) |
| Mail: remote images, mark as read, quoting, read receipts, check interval, the Screener | `advanced-mail.tsx`, `screener-settings.tsx` | Mail defaults | [T2](#t2-mail) |
| Signatures and templates | `writing-settings.tsx` | Text you reuse | [T3](#t3-signatures-and-templates) |
| Calendar: how calls open, the menu bar | `meeting-settings.tsx`, `menu-bar-settings.tsx` | Calendar defaults | [T4](#t4-calendar) |
| Notes (new section; today a menu in Notes) | see 2.5 last row | Notes set-up | [T5](#t5-notes) |
| Shortcuts and gestures | `features/grammar.tsx` | Swipes and keys | [T6](#t6-shortcuts-and-gestures) |
| AI summaries and replies | `ai-settings.tsx` | Opt-in model set-up | [T7](#t7-ai-summaries-and-replies) |
| New mail on your phone | `push-settings.tsx` | Push set-up | [T8](#t8-new-mail-on-your-phone) |
| Appearance (new section; today one command-menu item) | `command-palette.tsx` line 149, `next-themes` in `App.tsx` | Graphite, Stone, follow the system | [T9](#t9-appearance) |
| Team members | `team-members.tsx` | Invite and remove people on a gateway | [T10](#t10-team-members) |
| Gateway: updates, sign out | `gateway-updates.tsx`, `settings/index.tsx` | Look after the server | [T11](#t11-gateway) |
| About and updates (desktop app) | `updates/about-section.tsx` | Version and updates | [T12](#t12-about) |

**Count.** 52 briefs: 10 across the app, 9 mail, 8 calendar, 5 contacts, 7 notes, 13 settings (T0 to T12).

---

## 3. The whole navigation

**The model in one sentence.** Four sections, each with a second level; Search and Settings are two more places; everything else opens over one of those as a pushed screen, a sheet or a dialog.

### 3.1 The places

| Level | Places | Phone (compact) | Medium | Desktop (expanded) |
|---|---|---|---|---|
| Sections | Mail, Calendar, Contacts, Notes | The icon tab bar | The sidebar as a rail of icons | "APPS // 04" in the sidebar |
| Second level | Mail: lanes and accounts. Calendar: calendars, sets, Tasks, Booking links. Contacts: All, labels, smart groups, clean-up tools. Notes: All notes, Pinned, smart folders, Archive, tags | **The section sheet.** Tap the page head (U3). The drawn Folders sheet is Mail's | The same list as a popover under the page head | The section group in the sidebar |
| Search | One place for all four kinds | The search button in the bottom row (drawn) | A rail item | A "Search" Nav Item above "APPS // 04" |
| Settings | 12 sections | The profile button, top right, pushes a list of sections; each section pushes | Rail item at the bottom; section list, then the section pushed | "Settings" at the bottom of the sidebar; section list beside the content |
| Create | Message, event, contact, note, quick note | The create button; long-press or swipe up for quick create | Icon-only primary button at the top of the rail; its menu is quick create | The primary button at the top of the sidebar; its right-click menu and ⌘K are quick create |
| Outside the shell | Welcome and first account, gateway sign-in, join a team, the public booking pages, the menu-bar calendar | Full screens in the focus frame (U5) | same | same |

### 3.2 What opens where

One rule per kind of thing, so the same job looks the same in every section.

| Kind of thing | Phone | Medium | Desktop |
|---|---|---|---|
| **An item** (conversation, event, person, note, a settings section) | Pushed screen. `TopBar`: back, small centred title, up to two actions. Bottom row per U4 | Pushed in the one content column; the breadcrumb's first part goes back | The detail column beside the list. Exception: an event opened from the Week or Month view opens in a dialog (C2) |
| **A form** (compose, event, contact, split, smart group or folder, booking link, template, account) | Full screen. Top row: close, title (subtitle role), one primary Float Button (`checkmark`, or `send--alt` for mail) | Dialog | Dialog, 640 px (720 for compose). Header: overline, the item's name as you type it, close. Footer: Cancel (secondary), then the one primary. Exception as drawn: a contact is edited in the detail column |
| **A menu** (overflow, snooze, send later, sort, "CHANGE" on a settings row) | A sheet of Nav Items with a Sheet Header (U1). Exception as drawn: quick create is a menu above the create button | Dropdown menu | Dropdown menu |
| **A picker** (date, date and time, calendar, account, color) | Sheet | Popover | Popover |
| **A question before a loss** | Sheet with the one primary action | Dialog | Dialog, 480 px |
| **A side panel** (the sender panel) | Sheet | Side panel | A third column when the detail column is at least 960 px wide; otherwise a side panel |
| **A viewer or canvas** (image, attachment preview, sketch, scan) | Full screen | Dialog, 960 px | Dialog, 960 px; "More room" makes it full screen |

**Stacking.** At most one sheet or dialog over a screen, plus one menu or picker over that. A form never opens a second form: it pushes inside the same layer (the date picker inside the event dialog is a popover; on a phone it is a sheet over the full-screen form).

### 3.3 The sidebar on desktop

Top to bottom, 204 px wide, as drawn, with two additions (Search, and an "all" item in each group):

1. App Lockup.
2. The create button for the current section. On Search and Settings it keeps the last section's label, as drawn.
3. `NavItem` **Search** (`search` icon; the count slot shows the key `/`).
4. **APPS // 04**: Mail, Calendar, Contacts, Notes. Counts show only where the core has a real number (none today; see section 6, wish W1).
5. The section's groups (X1).
6. `NavItem` **Settings**, pinned to the bottom. To its right, an icon button that collapses the sidebar to the rail (ADR-0073's choice, kept).

**Which item shows as current** (app spec question 8). Exactly one. It is the place you are in: the group item when there is one (Inbox, All contacts, All notes, Tasks), otherwise the section's item under APPS (Calendar's views are not sidebar items, so "Calendar" shows current). On Search, the Search item. On Settings, the Settings item. A second, independent choice (the mail account, shown calendars) is a filter, not a place. The Accounts group is a radio group and shows its choice with the same selected look, as the drawn Folders sheet does; only the place carries `aria-current`. Calendars show a check.

**The rail** (medium width, or collapsed by choice). The mark, an icon-only create button, Search, the four sections, Settings, and the expand button. The section's groups are not in the rail. The page head becomes the switcher (U3) and opens them as a popover, the same way the phone opens them as a sheet.

### 3.4 The phone chrome on undrawn screens

- **List screens** (every lane, every calendar view, every group and folder): the drawn top row, page head, bottom row with tabs. The page head is the switcher.
- **Pushed screens** drop the tab bar and use the detail bottom row (U4). The status strip stays above it.
- **Search** keeps the bottom row with the search button current (as drawn). No tab shows active while Search is open. This departs from Mobile / 04, which leaves the Mail tab marked; rules.md 5.6 says to clear it.
- **Settings** has no bottom row (as drawn).
- **Scrolled.** Every list screen follows the drawn scrolled state: small centred title (still the switcher), mark only, tab bar shrunk to the active tab, strip in the bottom row.

### 3.5 Reaching every place

Counted in taps from any list screen on a phone. Desktop is one less wherever the sidebar shows the target.

| To get to | Path | Taps |
|---|---|---|
| Another lane, calendar set, contact group or note folder | page head → row in the sheet | 2 |
| Outbox (scheduled mail), Team, Assigned to me, Screener | Mail → page head → row | 2 to 3 |
| A calendar range (Day, Week, Month) | the chips under the page head | 1 |
| Tasks, Booking links | Calendar → page head → row | 2 to 3 |
| Duplicates, Recently deleted, Restore | Contacts → page head → row | 2 to 3 |
| Cards or the map of notes | Notes → page head → "View" | 2 to 3 |
| Any settings section | profile → section | 2 |
| Add an account | profile → Accounts → Add an account | 3 |
| Search everything | swipe up on search, or search → "ALL" | 1 to 2 |
| Quick note about what is open | long-press create → Quick note | 2 |
| Keys and swipes | profile → Shortcuts and gestures | 2 |

### 3.6 The app spec's "where does it go" questions, answered as proposals

| App spec question | Proposal |
|---|---|
| 5. What opens the Folders sheet on a phone, and the account switcher swipe | The page head opens it. Swiping the page head sideways steps the account: All, then each account. The overline names the account (`INBOX // PERSONAL`) |
| 6. Where the desktop message actions live | A `Toolbar` on the meta line of the detail column, right-aligned (M4) |
| 7. Desktop search entry point | The "Search" Nav Item, the `/` key, and ⌘K's "Search everything for …" (X2) |
| 8. Which sidebar level shows the current place | The deepest real place; one item only (3.3) |
| 9. Does the sidebar collapse | Yes, by choice, to the rail. It is the rail by default at medium width (3.3) |
| 10. Tablet width | Medium is the desktop shell with the rail and one content column (3.1, 3.2) |
| 1. Flat Settings page or ADR-0075's list | Keep the section list (T0). 12 sections do not fit one page |
| 2. Card week or time grid | Both. The range chips are as drawn; an "Hours" toggle turns Day and Week into the time grid (C1) |
| 11. Edit contact in the pane or a dialog | In the pane on desktop, as drawn (P3) |


---

## 4. Briefs

### 4.0 What every brief assumes

So that briefs stay short, these hold everywhere unless a brief says otherwise. Names such as Theo, Mira and Dentist are the frames' sample content. They show a format here and never go into product code.

- **Layers** follow [3.2](#32-what-opens-where). "Medium" is not repeated in a brief when it is exactly 3.2.
- **Lists** are `ListRow`s under a `PageHead`, with `SectionHeader`s between groups. Selected is `primary-soft` with the 2 px edge. Row heights are the component's own (the frames draw 92 for inline rows, and 100 or 120 for message rows with a one-line or two-line preview).
- **Details** are a `PageHead` (overline, title) or a `MetaList`, then `FieldRow`s (default size on desktop, stacked on a phone), then sections under `SectionHeader`s. No cards. Rules and space.
- **One primary** per screen or layer. On a list screen it is the create button. In a form it is Save or Send. Everything else is secondary, ghost or text.
- **Loading.** A list shows skeleton rows (two bars, 20 px gap, as States / 04). A detail shows a title bar and three lines. Generic loading never uses the agent motion.
- **Empty.** `EmptyState`: overline, title, one line, one action at most. No illustration.
- **Errors.** A field error is the Text Field error state with one helper line, as Mobile / 13. A failed save keeps the form open with a `Banner tone="critical" size="compact"` above the footer holding the server's own message. A list that cannot load is an `EmptyState tone="critical"` with "TRY AGAIN".
- **Keys.** Tab order is reading order. Esc closes the top layer. ⌘ or Ctrl + Enter runs a form's primary action. Every icon-only control has a name and a tooltip.
- **Gestures.** Every gesture has a plain path named in the brief. Full swipes run only actions the code can undo. Only mail rows swipe. Leading swipes start 24 px clear of the screen edge (`SwipeRow` does this). Signing in is always a button.
- **Needs-you.** Vale has no needs-you strip. Its needs-you is a block inside a conversation (M3, M5), one per screen, with one solid action.
- **Screen reader.** Every list is a labelled list. The current row has `aria-current`. A sheet or dialog is named by its title and returns focus to what opened it. Toasts and status are polite live regions; errors are alerts.
- **Themes.** Graphite and Stone differ only through tokens. Three places are more than tokens and say so: HTML mail (M4), the paper under a sketch or scan (N3, N4), and the QR code's square (P2).
- **Icons** are named by job. The Carbon glyph is the one the icon map gives for today's Material name, unless Figma shows one for that place.
- **Spacing.** 16 inside a group and 32 between groups; 12 and 24 in dense panes. The 4 px grid throughout.

### 4.1 Across the app

#### X1. The second level of each section

**Job.** Move between the places inside a section, and set what the section shows.

**Entry.** Desktop: always visible in the sidebar. Phone and medium: the page head (U3).

**Content, in reading order.** Every row is a `NavItem`. A count shows only where named.

| Section | Group (overline) | Rows | Notes |
|---|---|---|---|
| Mail | `MAIL // FOLDERS` | Inbox · Screener · Unread · Starred · Snoozed · Waiting · Scheduled · Archive | Screener shows only while `ScreenerStatus.enabled` or its lane is open; its count is `waiting`. No Drafts, Sent or Spam: the core has no such lanes |
| | `TEAM` | Assigned to me · Team | "Assigned to me" only with a shared inbox (`useSharedInbox`). "Team" hidden for a team member |
| | `ACCOUNTS // NN` | All · one per `Account.displayName` | Only with two or more accounts. A filter: its selected row is independent of the lane. `tone="critical"` when `lastError` is set, as drawn |
| Calendar | one group per account, overline = `Account.displayName`, `ON THIS DEVICE`, or `HOLIDAYS AND MORE` | one per `Collection.name` | `checked` = not `hidden`. `swatch` = the calendar's color. A `locked` mark when not `writable`. The first group's header carries an `add` action: "Add calendars" (C5) |
| | `SETS // NN` | one per saved set · "Save as set…" | Picking a set applies it. Trailing action: delete |
| | `PLAN` | Tasks · Booking links | Places inside Calendar (C6, C7) |
| Contacts | `GROUPS // NN` | All contacts · one per label · one per smart group · "New smart group…" | Counts: all = the list length; label = `ContactLabel.count`. Smart groups carry a trailing edit action |
| | `CLEAN UP` | Duplicates · Recently deleted · Restore contacts | Duplicates shows its count of sets when above 0 |
| Notes | `FOLDERS // NN` | All notes · Pinned · one per smart folder · "New smart folder…" · Archive | Smart folder count = `NoteFolder.count`; trailing edit action |
| | `TAGS // NN` | one per tag | One at a time; picking the current tag clears it |

**Phone.** A sheet at content height (up to 75% of the screen, then it scrolls). `SheetHeader`: overline `MAIL // PERSONAL` (section, then the account or filter in force), title "Folders" (Mail, Notes), "Calendars" or "Groups", close. The same groups under `SectionHeader`s. Picking a place closes the sheet. Toggling a calendar does not. Extra rows on a phone only, last, under `SectionHeader` "MORE":

- Mail (native only): `FieldRow` `LAST CHECKED` · the time from `Account.lastSync` · action "CHECK NOW".
- Calendar: `ToggleRow` "Hours" (C1).
- Notes: a `FilterChipGroup` "VIEW": LIST, CARDS, MAP (N1); `NavItem` "Open a shared note…" (N6).

**Medium.** The same content as a popover under the page head, 320 px wide.

**States.** A lane or group that no longer exists (a deleted label) falls back to the section's first place. Calendars loading: three skeleton rows in the group.

**Keys and screen reader.** The sidebar is `nav` named "Vale". Each group is a labelled list. `aria-current="page"` on the one current place. Calendar rows are `menuitemcheckbox`. The page head button announces "Inbox, Personal. Change folder or account."

**Keeps and changes.** Keeps every lane, label, smart group, folder, tag, set and tool. Changes: they leave each view's header (tabs, chips, a "Calendars" button, a More menu) for one place per width. The account `NativeSelect` becomes the Accounts group.

#### X2. Search

**Job.** Find one thing by typing, whatever kind it is.

**Entry.** Phone: the search button (scope = the section you are in); swipe up on it (scope = All). Desktop: the Search nav item or `/` (scope = the section); ⌘K, then "Search everything for …". The inline search fields in the Mail, Contacts and Notes list headers go away; this place replaces them.

**Flow.** 1 Open: the field has focus, the keyboard is up, the scope chips show. 2 Type: results update as you type (deferred, as today). 3 Pick a result: it opens. 4 Back returns to the results with the query kept.

**Layout, both widths.** List column (desktop) or the screen (phone), in order:

1. `SearchField`, label `SEARCH MAIL` / `CALENDAR` / `CONTACTS` / `NOTES` / `EVERYTHING`. It is the focal point (rules 8.6).
2. `FilterChipGroup type="single"`: ALL · MAIL · CALENDAR · CONTACTS · NOTES. A team member sees no chips (mail only).
3. `SectionHeader` `RESULTS // NEWEST FIRST` with a count. The count shows only when every page is loaded.
4. Results, by scope:

| Scope | Query (all exist today) | Row |
|---|---|---|
| Mail | `listMessages` with `search` on the Inbox, Snoozed and Archive lanes, merged by `sortAt`, one row per `threadId` | `ListRow layout="message"` as in M1 |
| Calendar | `listOccurrences` from 30 days back to 90 days ahead, title or location contains the words (as the link picker does) | `CalendarEvent` with the date in the mono line. The header reads `EVENTS // 30 DAYS BACK, 90 AHEAD` |
| Contacts | `listContacts(q)` | `ListRow layout="inline"`: name, first email |
| Notes | the notes query with `search` (includes text found in images) | `ListRow layout="inline"`: title, snippet |
| All | all four, three rows each, each under its own `SectionHeader` with the action "SHOW ALL"; then `GO TO`: places and settings whose name matches (the command menu's list) | as above; `NavItem` for a place |

Desktop: the opened result fills the detail column, exactly as it would in its section. The breadcrumb reads `SEARCH // MAIL`; the status reads `03 RESULTS`. Phone: the result is a pushed screen.

**States.** Nothing typed: the field and chips only. Searching: skeleton rows. No match: `EmptyState` (copy in 5). Offline on a gateway: X4.

**Keys.** `/` opens. ↑ and ↓ move through results, Enter opens. Esc clears the field; Esc again leaves Search for the place you came from.

**Screen reader.** The result count is announced politely when it settles. Chips are a radio group named "Search in".

**Keeps and changes.** Keeps text search for mail, people and notes. Adds events and the All scope, both from calls the app already makes. The drawn chips "FROM" and "HAS ATTACHMENT" are left out: `MessageQuery` has no such filter (wish W3). The Mail tab is not marked while Search is open.

#### X3. Command menu

**Job.** Do or reach anything by name from the keyboard.

**Entry.** ⌘K or Ctrl+K anywhere except while writing a message (as today).

**Layout.** `AdaptiveDialog`, 640 px, top third of the window. `Command`: input "Type a command or search…", then groups under mono overlines:

| Group | Items |
|---|---|
| `CREATE` | New message (shows its key) · New event · New contact · Quick note [about …] (⌥N) · New note |
| `MAIL` | every lane in X1 |
| `GO TO` | Calendar · Contacts · Notes · Tasks · Booking links · Duplicates · Recently deleted · Search |
| `SETTINGS` | all 12 sections by name · Keyboard shortcuts (`?`) |
| `VIEW` | Use Stone / Use Graphite · Follow the system · Show hours / Hide hours · Collapse sidebar / Show sidebar |
| `VALE` (desktop app only) | Check for updates · Reload app |
| `SEARCH` (while typing) | Search everything for "…" |

Footer line, `type-meta`: `⌘K` opens this anywhere. `?` lists every key.

**States.** One highlighted row. No empty state: "Search everything for …" is always there while typing.

**Keeps and changes.** Keeps every command. Adds the settings sections and places that had no command. "Use light mode / Use dark mode" become the theme's names. "Search mail for" becomes "Search everything for" and opens X2 with scope All.

#### X4. Status: sync, sending and offline

**Job.** Say what Vale is doing right now, and what went wrong, without stopping the person.

**The three channels.** Live or ongoing: the status strip (phone) and the status line (desktop). Finished: a toast. Broken and fixable: one `Banner tone="critical"` in the section it affects.

| Event (source) | Phone status strip (`Accessory`) | Desktop status line | Ends |
|---|---|---|---|
| Checking for mail, asked for by the person (`syncNow` pending) | tone live · `SYNCING // PERSONAL + WORK` · "Checking 2 accounts" (as States / 04) | tone live · `CHECKING // 2 ACCOUNTS` | when it returns; no toast |
| First sync of a new account (`lastSync` is null) | tone live · `FIRST SYNC // WORK` · "Fetching mail" | tone live · `FIRST SYNC // WORK` | first `lastSync` |
| Sending, inside the undo window (`queueSend`, `UNDO_SECONDS` = 10) | tone live · `SENDING // 08 S` · the subject · action "UNDO" · segmented `progress` | tone live · `SENDING // 08 S` · action "UNDO" · `progress` | 10 s, then toast "Sent" |
| Offline (`navigator.onLine` is false) | tone neutral · `OFFLINE` · "Last synced 09:16" | neutral · `OFFLINE // LAST SYNCED 09:16` | back online |
| Nothing live | no strip; when scrolled, the drawn place-and-context strip | the screen's own fact, as drawn (`SYNCED // 09:16`, `NOV 09 – NOV 15`, `148 PEOPLE`, `EDITED 08:40`) | — |

- In Mail the idle status line is a button: it runs "Check for new mail" (native only). Its tooltip says so.
- Background checks are silent. Only the time changes.
- Swipe up on the strip, or tap it, opens the Scheduled lane while sending, and the Folders sheet while syncing.

**Banners (one per screen; the first that applies).**

| Where | When | Title · body · action |
|---|---|---|
| Mail | an account has `lastError` | as drawn (Mobile / 07, Desktop / 05). Action "SIGN IN" for an OAuth account on the desktop app; otherwise "OPEN ACCOUNTS" |
| Mail | an outbox item is `failed` | "Not sent: {subject}" · `OutboxItem.error` · "EDIT" (M7) |
| Calendar, Contacts | an account has `davError` | "{Account} calendars didn't sync" (or "contacts") · `davError` · "OPEN ACCOUNTS" |
| Notes | the relay state is `error` | "Notes didn't sync" · the relay's error · "OPEN SYNC" (T5) |
| Any list on a gateway that cannot be reached | the query fails | not a banner: `EmptyState tone="critical"` in the list, "TRY AGAIN" |

**Toasts** stay for finished actions, with "UNDO" where the code can undo (X6). They sit clear of the chrome (U21). At most three stacked.

**Offline, honestly.** The desktop app keeps a local store, so lists stay readable and changes queue (the core pushes them later). The web app on a gateway has nothing local: lists fall to the critical empty state. The demo needs no network and never shows "Offline".

**Screen reader.** The strip and the status line are `role="status"`. Undo is a real button and is announced with the seconds left once, not every second.

**Keeps and changes.** Keeps every message the app gives today. Moves "Sending… Undo" from a toast to the strip and line (see question Q4). Moves sync errors out of Settings alone into the section they affect. Adds "Offline" from the browser's own signal.

#### X5. Reminders and alerts

**Job.** Tell the person something is about to start, or a note has come back.

**Entry.** `ReminderWatcher` (core event `reminder`), and once on start for what came due while Vale was closed.

| Kind (`DueReminder`) | Toast title | Line | Action |
|---|---|---|---|
| Event alert | the event title | "In 30 min · 16:30 · Sierra Dental, Roseville" (`start`, `location`) | OPEN |
| Time to leave (`leave`) | "Time to leave: {title}" | "Starts in 30 min · 16:30 · {location}" | OPEN |
| Note reminder (`noteId`) | the note title | "From your notes" | OPEN |
| Missed, one | "Missed: {title}" | "Started 12 min ago · 16:30" | OPEN; stays until closed |
| Missed, two or more | "{N} reminders came due while Vale was closed" | — | SEE: opens a sheet or dialog titled "Missed", listing each as a `CalendarEvent` or note row |

A due toast shows for 15 s. OPEN jumps to the event or note (`jumpTo`). The desktop shell's own system notification is unchanged.

**Keeps and changes.** Keeps every reminder. Changes: several missed reminders become one toast and a list, not a pile of toasts.

#### X6. Confirmations and undo

**Rule.** If the code can undo it, do it and offer "UNDO" in a toast. Ask first only when it cannot be undone.

| Action | Today | Design |
|---|---|---|
| Archive, snooze, bundle archive, screen out, delete a template, delete a scheduled message, archive a note, delete a contact (30-day trash), restore contacts, mark a task done | toast with Undo | the same |
| Remove an account | `window.confirm` | `ConfirmDialog`: "Remove {address}?" · "Mail on the server is not affected." · REMOVE (destructive) |
| Delete an event; delete a series or part of one | deletes at once, no undo | `ConfirmDialog` · DELETE. For a series the three scopes are radio rows in the same layer (C2) |
| Delete a note | deletes at once, no undo | `ConfirmDialog` · DELETE |
| Close a message you have written in (no draft store) | closes and loses it | `ConfirmDialog`: "Discard this message?" · DISCARD (destructive) · KEEP WRITING. Not asked when nothing was typed |
| Close an edited event, contact or other form | closes and loses it | the same question, worded for the form |
| Remove a lock from a note; clear a sketch; stop sharing; remove a team member; cancel a booking | immediate (cancel a booking asks) | `ConfirmDialog` each: none can be undone |
| Block a sender | immediate, moves mail | `ConfirmDialog` · BLOCK. Screen out keeps its Undo toast |

Desktop: dialog, 480 px. Phone: sheet. The destructive button is the layer's one primary and takes focus last, so Enter never deletes by accident: focus starts on Cancel.

#### X7. Keyboard shortcuts list

**Job.** Look up a key.

**Entry.** `?` anywhere outside a field; ⌘K → Keyboard shortcuts.

**Layout.** `AdaptiveDialog`, 640 px. Header: overline `KEYS`, title "Keyboard shortcuts". Body: `SectionHeader`s EVERYWHERE, MAIL, CALENDAR; under each, `FieldRow`s with the key in the label place as `Kbd` and what it does as the value ("E" · "Archive"). Two columns from 600 px. Keys come from `useKeyBindings` (the person's own). Footer: one secondary button "CHANGE KEYS AND SWIPES" → T6. No primary.

**Keeps and changes.** Same content as today, in the new parts.

#### X8. First run and adding an account

**Job.** Get from an empty app to mail arriving, in as few steps as the provider allows.

**Entry.** First run: no account, not a team member, not the demo, and the person has not chosen "Look around first" (kept per device). Later: Settings → Accounts → "Add an account" runs the same two steps inside Settings (T1), not in the focus frame.

**Flow and screens** (focus frame U5; folio `STEP 01 // 02`):

1. **Choose.** `PageHead`: overline `WELCOME`, title "Add your first account." One line: where mail and passwords are kept (the real sentence for this build: device and keychain, or gateway). Then six `NavItem` rows: Gmail · Outlook / Microsoft 365 · iCloud · Fastmail · Other (IMAP) · Other (JMAP). A provider this build cannot sign in to is disabled with its reason as a caption under it. Below, a text button "LOOK AROUND FIRST" (enters the app; calendars and notes on this device work without an account). No primary on this step: each row is the action. This departs from the shared "one primary per step", because a Continue button after picking a row would add a tap for nothing.
2. **Sign in.** Title "Add {provider}".
   - *Password providers:* `TextField`s EMAIL ADDRESS · NAME ON SENT MAIL · the provider's secret (`APP-SPECIFIC PASSWORD`, `API TOKEN` or `PASSWORD`) with the provider's helper line and link. "Other" adds server fields under `SectionHeader`s INCOMING (IMAP) and OUTGOING (SMTP): SERVER · PORT · SECURITY; JMAP adds SESSION URL · USERNAME. Calendars and contacts: an optional second password or two server addresses, under `SectionHeader` "CALENDARS AND CONTACTS", only where the preset asks. Primary: "ADD ACCOUNT". While it checks: the button's loading state, label kept. The helper under it: "Checked before saving."
   - *Gmail and Outlook:* three lines of what Vale will be able to do (the real scopes), one caption on where data stays, and a `Banner tone="info" size="compact"` when the provider will show a warning page. Primary: "CONTINUE IN BROWSER". Then the same screen shows a spinner, "Finish signing in in your browser", and a text button "CANCEL". A build with no sign-in set up shows CLIENT ID and CLIENT SECRET fields with the two real instruction lines.
3. **Done.** No third screen. The app opens on the Inbox with the status strip `FIRST SYNC // {ACCOUNT}` (X4) and a toast "{address} added".

**Phone.** The same screens; the primary is a full-width button at the bottom, above the keyboard.

**States.** Wrong password or server: the form stays, with the server's message in a compact critical banner. Browser sign-in closed or refused: back to step 2 with the message.

**Keeps and changes.** Keeps every provider, field and note from `accounts.tsx` and `oauth-sign-in.tsx`. Changes: first run is a screen of its own, not an empty state in Mail. The Mail empty state "Add your first account" stays for a person who looked around first.

#### X9. Gateway sign-in and joining a team

**Job.** Get through the gateway's door (web only).

**Screens** (focus frame U5).

| Screen | When | Fields | Primary |
|---|---|---|---|
| Sign in | the gateway asks | `EMAIL` (helper: "Only if you were invited to the team.") · `GATEWAY PASSWORD`, or `PASSWORD` once an email is typed (helper for the owner: "The GATEWAY_PASSWORD it was started with.") | SIGN IN |
| Join | `/join#<code>` | `CHOOSE A PASSWORD` (helper: "At least 12 characters.") | JOIN |

**States.** Wrong password: the field's error state, "That password didn't work." A used or expired invitation: `EmptyState tone="critical"`, "This invitation has ended.", "Ask for a new link." Busy: the button's loading state.

**Keeps and changes.** Same fields and rules. New frame.

#### X10. Limited shells and quick create

- **Team member** (`isMember()`): Mail only. Desktop: the APPS group is hidden; the sidebar shows the Mail groups. Phone: no tab bar (U22); search and create stay. Search has no scope chips. Settings shows Accounts (the member card in T1) and Shortcuts and gestures.
- **Demo** (`DEMO_APP`): a `Banner tone="info" size="compact"` above the page head on every list screen: "You're exploring the demo. Nothing here is real." · action "RESET". Not dismissible. Not on pushed screens.
- **Quick create** (States / 03) gains a fifth row: "Quick note" (N7). It names what is open when something is ("Quick note about Dentist"). Plain paths: desktop, right-click the create button or ⌘K; phone, each kind is its section's create button, and "Quick note" is also in every item's overflow sheet.


### 4.2 Mail

#### M1. Mail lists beyond the Inbox

**Job.** Read any lane the way the Inbox reads, and tell rows apart without opening them.

**Entry.** X1. The command menu. A jump from another section (a contact's recent mail, a note's link).

**Page head.** Overline `{LANE} // {ACCOUNT}`, where account is the chosen `Account.displayName` or `ALL ACCOUNTS` (left out with one account). No unread count: the core has none (wish W1). Title: the lane's name ("Unread", "Starred", "Snoozed", "Waiting", "Archive", "Screener", "Assigned to me", "Team", "Outbox"). The Inbox keeps the drawn "Today" and its date. The page head is the switcher (U3).

**The row** is the drawn `ListRow layout="message"`, plus what the frames leave out. All of it is real today.

| Part | Shows | From |
|---|---|---|
| Sender | the sender's name; "To {name}" for your own sent mail | `from`, `sentTo` when `mailbox` is "Sent" |
| Count | the number of messages, after the sender, mono (`03`), only above 1 | `threadCount` |
| Time | as drawn. Snoozed lane: a `time` icon and when it returns. Waiting lane: a `notification` icon and when the reminder fires | `sortAt`; `snoozedUntil`; `followUpAt` |
| Unread | the drawn square | `seen` is false |
| Subject, preview | subject, or "(no subject)"; preview up to two lines | `subject`, `preview` |
| Marks | `star--filled` when starred, then `attachment`; 16 px, right-aligned on the subject line | `flagged`, `hasAttachments` |
| Tag | `Badge` "NO REPLY YET" before the subject, in the Inbox only, when a reminder has come due | `followUpAt` ≤ now |
| Account | the account name as a mono label after the time line, only with two or more accounts and "All" chosen | `accountId` |

No avatar in the row, as drawn. Faces stay in the conversation and on the person.

**Desktop.** List column and detail column, as Desktop / 01. A row shows an overflow button on hover and focus; right-click opens the same menu: Archive · Snooze ▸ · Star · Mark read or unread · Remind me in 3 days · Always in Newsletters.

**Phone.** As Mobile / 01. Swipes as States / 01, driven by the person's mapping (ADR-0025). The four stored slots map to the four drawn tiles:

| Tile | Stored slot | Shows by default |
|---|---|---|
| Leading (swipe right) | `right` | READ |
| Trailing, outer; a full swipe runs it | `left` | ARCHIVE |
| Trailing, middle | `leftLong` | SNOOZE (until tomorrow) |
| Trailing, inner | `rightLong` | FLAG (star) |

A slot set to "Nothing" shows no tile. A full swipe runs only archive, read, star or snooze (each has a toggle or an Undo). "Remind" and "Always in Newsletters" open the row and stop. The two new defaults need a change of the stored defaults (question Q7). The plain path for every tile is the row menu on desktop, the overflow in the conversation, and the keys in X7.

**States.**

| State | What shows |
|---|---|
| Loading | five skeleton rows |
| Empty lane | `EmptyState`, copy per lane in section 5. Only the Inbox has an action ("OPEN ARCHIVE", as drawn) |
| Loading more | three skeleton rows at the end of the list; no "end of list" marker |
| A row leaves the lane while it is open (read mail in Unread) | the conversation stays open; the row goes |
| Long sender or subject | one line, cut with an ellipsis; full text in a tooltip (`TruncatedText`) |
| No account | `EmptyState`: "Add your first account." · action "ADD ACCOUNT" → X8 |

**Gestures.** Pull down on the list checks for new mail (the desktop app). Its plain path is "CHECK NOW" in the Folders sheet and the status line button (X4).

**Keys.** The person's keys for next, previous, star, unread, snooze, remind, compose and search (X7). Enter opens the focused row.

**Keeps and changes.** Keeps every lane and every row fact. Changes: lanes leave the tab strip for X1; the avatar and the per-area accent colors go; `VirtualList`'s row estimate must match the new heights (100 and 120).

#### M2. Inbox filters, splits and the newsletter bundle

**Job.** Narrow the Inbox to one kind of mail in one tap.

**Layout.** Under the Inbox page head, on both widths, one `FilterChipGroup type="single" scroll` (U20): ALL · PEOPLE · UPDATES · NEWSLETTERS · one chip per split (`Split.name`, with `SplitCount.unread` as its count when above 0). Trailing action `add`: "New split". When a split's chip is active, a second trailing action: "Edit split". The row shows only on the Inbox lane.

**The newsletter bundle** (`InboxOverview.bundle`, shown when the chip is ALL): the first row of the list, `ListRow layout="inline"`: title "Newsletters", second line the sender names (`senders`), `threads` as the count, the unread square when `unread` is above 0, `latest` as the time. Tap: the NEWSLETTERS chip. Row menu and trailing swipe: MARK READ, ARCHIVE ALL (outer; a full swipe runs it, since "Archived 12 newsletters · UNDO" exists).

**The split form** (form layer, 3.2). Title: the split's name as typed, or "New split". One line under the header: "Mail must match everything you fill in."

| Field | Part | From `SplitInput` |
|---|---|---|
| NAME | Text Field | `name` |
| FROM | chips field (U16); helper "An address, or a domain with @ in front." | `senders` |
| SUBJECT HAS | Text Field | `subject` |
| ACCOUNT | Field Row · "Any account" or a name · CHANGE | `accountId` |
| Only with attachments | Toggle Row | `hasAttachments` |
| Keep out of All | Toggle Row, description "Its mail shows only in this tab." | `exclusive` |

Footer: "DELETE" as a text button on the left when editing; Cancel; primary "ADD SPLIT" or "SAVE". Delete gives a toast, no question: no mail is touched.

**States.** No splits: the four fixed chips and the `add` action. A category with no mail: `EmptyState` with that category's line.

**Keeps and changes.** Keeps categories, splits, counts, the bundle and its two bulk actions. Changes: chips become Filter Chips; "Make a split for this sender" stays in the conversation menu (M4) and opens this form filled in.

#### M3. The Screener

**Job.** Decide once whether a new sender gets into the inbox.

**Entry.** The Screener lane (X1). A pointer row at the top of the Inbox while `ScreenerStatus.waiting` is above 0: `ListRow layout="inline"`, title "Screener", second line "3 new senders waiting". It is a plain row, not a needs-you: the Screener is meant to be calm.

**The lane.** Page head: overline `SCREENER // 03 WAITING` (a real count), title "Screener". Rows as M1. Swipes here are fixed, as today: leading LET IN, trailing SCREEN OUT (a full swipe runs it; it has Undo). Letting someone in can be taken back in T2, so it is a triage action, not an approval.

**The conversation, opened from the lane.** Above the first message, the screen's one `NeedsYou`: title "{Name} is new." · body "Let their mail into your inbox?" · action "LET IN" · text action "SCREEN OUT". Letting in keeps the conversation open. Screening out closes it and toasts "Screened out {name} · UNDO".

**States.** Screener off and empty: the lane is not listed. On and empty: `EmptyState` (section 5).

**Keeps and changes.** Same behavior. The question becomes the standard needs-you block. Turning the Screener on, and the list of senders already decided, are in T2.

#### M4. The conversation

**Job.** Read a thread and act on it. The message is the focal point.

**Entry.** A row in any lane or in Search; a jump from a person, an event or a note.

**Desktop, the detail column, top to bottom.**

1. **Meta line.** Left: `MetaList`, as drawn for one message (FROM · RECEIVED · ATTACHED). For a thread: FROM (the newest sender who is not you) · MESSAGES (`05`) · LATEST · ATTACHED (files across the thread, left out at 0). The FROM value is a button that opens the sender panel (M5). Right, on the same line: `Toolbar` (U8) with Archive · Snooze · Star · Mark unread · More.
2. **Title.** The subject, `type-title`. Under it, one mono line when there is something to say: the account label (with two or more accounts) and `REMINDER FRI 09:00 IF NO REPLY`.
3. **One notice slot** (M3, M5).
4. **Summary**, when one was asked for (M5).
5. **Messages, oldest first.** No cards.
   - *Collapsed:* one 48 px row with a hairline under it: sender, one line of preview, an `attachment` mark, mono time. It is a button.
   - *Open:* a head line (sender · "to {names}" in caption · the full date and time in mono · a `Badge` "SENT" on your own), then the body in `type-body`, at most 720 px wide, then its attachments as `FileChip`s (U11): the type tag, name, size; press to preview; a trailing Save.
   - The newest message and anything unread start open, as today.
   - *HTML mail* renders in the existing sandboxed frame. Its ground and ink come from the theme. In Graphite the existing inversion follows the app's theme, not the system's. Blocked images: `Banner tone="info" size="compact"` above that body, "Remote images are blocked." · "LOAD IMAGES".
6. **After the messages:** the team block (M9), then `SectionHeader` NOTES with the notes linked to this conversation and the actions "QUICK NOTE" and "NEW NOTE".
7. **Pinned at the bottom:** `Composer`, "Reply to {first name}", as drawn. Sending replies to the same message the Reply button would, quoted and signed by the same rules (`replyDraft`, `MailPrefs`), through `queueSend`, so undo works. Its leading slot holds an "expand" button that opens M6 with the text carried over.

**The More menu** (`AdaptiveMenu`): Reply in full · Forward · Remind me if no reply… (only when the thread has mail you sent; "Cancel reminder" once set) · Summarize (only when AI is set up) · Share with teammates… (not for a team member) · About {sender} · Unsubscribe… (only when the message offers it) · Quick note about this · then under the sender's name: Always in People / Updates / Newsletters (one is checked) · Make a split for {@domain or "this sender"} · Screen out sender · Block sender.

**Phone.** As Mobile / 02. `TopBar`: back · Archive · More. The More sheet holds Star, Snooze ▸, Mark unread, then the menu above. The `MetaList` wraps to two columns when a value is long. The bottom row is the Composer (U4).

**Attachment preview** (viewer layer, 3.2). Header: overline `PDF // 84 KB`, the file name as title, close. Body: the image, PDF or text. Footer: one secondary button "SAVE". Cannot preview: the line "No preview for this kind of file." and SAVE.

**States.**

| State | What shows |
|---|---|
| Nothing open (desktop) | `EmptyState`: overline `MAIL`, "Nothing open.", "Pick a conversation to read it here." No action |
| Loading | a title bar and three lines |
| The conversation is gone | `EmptyState`: "That conversation is gone." |
| Saving a file | the chip's `busy` state; then a toast "Saved to {path}" |

**Keys.** The mail keys in X7 act on the open conversation. Enter or Space opens and closes a collapsed message. Esc closes the conversation.

**Screen reader.** Each message is a region named "Message from {name}". A collapsed row has `aria-expanded`. The toolbar is one Tab stop.

**Keeps and changes.** Keeps threads, HTML mail, image blocking, attachments, every toolbar action and the sender menu. Changes: ten toolbar buttons become four plus More; Reply and Forward buttons give way to the Composer and the menu; message cards become rows and rules.

#### M5. What a message carries

**The notice slot.** A conversation shows at most one `NeedsYou`, the first that applies: the Screener question (M3), then a follow-up that came due, then an unanswered invitation. Anything further down the list renders as a `Banner tone="info"` with the same actions as secondary buttons.

| Thing | When | Design |
|---|---|---|
| **Follow-up due** | a reminder you set has passed with no reply | `NeedsYou`: "No reply yet." · "You asked to be reminded Fri 09:00." · action "DONE" (archives, with Undo) · text action "REMIND AGAIN" (M8) |
| **Invitation, not answered** | `invite` is a request without your answer | Inside the message it came in. `NeedsYou` (U9): the event title · the date and time, then the place · action "ACCEPT" · text actions "MAYBE" and "DECLINE". Under it, Field Rows: WHEN (action "PROPOSE NEW TIME") · WHERE · ORGANIZER · YOUR CALENDAR ("Nothing else then", or the title of the event it clashes with) |
| **Invitation, answered** | you replied | Field Row `YOUR ANSWER` · "Going", "Maybe" or "Not going" · action "CHANGE" (a menu of the three) |
| **Canceled** | the organizer canceled | `SectionHeader` CANCELED EVENT · the title and time · one line "Removed from your calendar." |
| **A reply to your invitation** | a guest answered | `SectionHeader` REPLY · "{Name} accepted" (or declined, or maybe) · "Your event is up to date." |
| **New time proposed** | a guest sent a counter | `SectionHeader` NEW TIME PROPOSED · Field Rows NOW and PROPOSED · your-calendar line · buttons "ACCEPT NEW TIME" and "KEEP ORIGINAL" (both secondary) |
| **Not on your calendar yet** | an event sent for information | Field Rows and one secondary button "ADD TO CALENDAR" |
| **Stale** | your calendar has a newer version | one caption line: "Your calendar has a newer version of this event." |
| **Unsubscribe** | the message carries `unsubscribe` | a text button "UNSUBSCRIBE" at the right of that message's head line, and in More. `ConfirmDialog`: "Unsubscribe from {sender}?" · "Vale asks the sender once. Nothing opens." · UNSUBSCRIBE. Then a toast "Unsubscribed" with the action "ARCHIVE" |
| **Contact details in a signature** | `SignatureSuggestion` finds some | under that message: `Banner tone="info" size="compact"`, "{Name}'s signature has a phone number." · action "REVIEW" (opens P3 filled in) · dismiss |
| **A shared note or conversation link** | the body holds a Vale share link | a Field Row block: label `SHARED WITH YOU` · the title · action "OPEN IN NOTES" or "OPEN IN TEAM" |

**Propose a new time** (form layer). Title "Propose a new time". Fields: NEW DATE · STARTS · ENDS · NOTE TO {ORGANIZER} (optional). One line under the times: "Nothing else on your calendar then", or a critical helper when the end is before the start. Primary "PROPOSE". Toast: "Asked {name} about Wed 16:30."

**The sender panel** (`SenderProfile`; side-panel layer, 3.2). In order: Initial Tile L (the contact's photo when there is one) · the name · mono line with the address · a line with their local time when known ("09:14 there // 3 h behind", plus "Night there" outside working hours) · for a contact, Field Rows EMAIL (COPY) and PHONE (CALL), and a secondary button "OPEN CARD"; for anyone else, the line "Not in your contacts." and a secondary button "ADD" (opens P3 filled in) · `SectionHeader` MAIL with `received` as the count and the mono line `SINCE {first seen}` · recent conversations as `ListRow`s (press opens it in the reader) · `SectionHeader` MEETINGS with upcoming and past meetings as `CalendarEvent`s.

**AI, only when a model is set up** (`useAiReady`; ADR-0059: nothing is sent until asked).
- *Summarize* (More menu): a `SummaryBlock` (U12) under the title. Overline `SUMMARY // 03 POINTS`, the points as lines, a footer meta line with the model's name and, when the thread was cut, `FIRST 12 OF 30 MESSAGES` (`used`, `total`). Actions: COPY, close. Loading: the block with three skeleton lines and the agent motion. Error: one line in `critical-text` and "TRY AGAIN".
- *Suggested replies:* a ghost button "SUGGEST REPLIES" above the Composer. Result: a `SummaryBlock`, overline `REPLIES // 03`, each reply a button row. Picking one puts its text in the Composer. Nothing is sent.

**Keeps and changes.** Keeps every card and action in `invite-card.tsx`, `invite-planning.tsx`, `unsubscribe.tsx`, `signature-suggestion.tsx`, `sender-profile.tsx` and `ai-assist.tsx`. Changes: one notice slot with a fixed order; a suggested reply fills the reply field where it used to open the full composer.

#### M6. Writing a message

**Job.** Say who, what and when, then send. Everything else stays out of the way until wanted.

**Entry.** The create button; quick create; ⌘K; the Composer's expand button; Forward and "Reply in full"; "EDIT" on a scheduled or failed message; "EMAIL IT" in a share dialog; a person's write button.

**Desktop: the dialog (720 px, as Desktop / 02).**

- **Header.** Overline `NEW MESSAGE // PERSONAL` (or `REPLY //`, `FORWARD //`), the subject as you type it as the title ("New message" while empty), close.
- **Fields, in order.**

| Field | Part | Notes |
|---|---|---|
| FROM | Field Row · `displayName` · the address in mono · CHANGE (a menu of accounts) | Only with two or more accounts. Changing it swaps the signature (as today) |
| TO | recipient field | A text action "CC" at the right of the label line adds the CC field |
| CC | recipient field | Shown once asked for, or when the draft has one |
| SUBJECT | Text Field | |
| MESSAGE | multi-line field, 6 lines at least (144 px), grows; rich text | The signature sits in the body, as today |

- **The recipient field** (app-level, on U16). Each address is a `Chip` with the person's name (the address in a tooltip) and a remove button. Typing shows up to six suggestions in a popover under the field: Initial Tile S, name, mono address. Enter, Tab or a comma takes the highlighted one. Backspace in an empty input removes the last chip. A pasted list splits on commas and semicolons. Text that is not an address becomes a chip in the critical state, and Send is off until it is fixed or removed.
- **Notices**, each a `Banner size="compact"` between the fields and the message, at most one at a time, first that applies: an error from the server (critical) · "Sends Tue 09:00." with "SEND NOW INSTEAD" (info) · "It's 23:10 for Theo. Night there." with "SEND 09:00 FOR THEO" (info; `useLocalTimes`).
- **Attachments.** `FileChip`s in a wrapping row under the message, each with a remove button. Over 25 MB in total: one critical helper line under the row ("31 MB attached. Most servers take 25 MB.") and Send is off. Dragging files over the dialog draws a 2 px primary inside border and the line "Drop to attach".
- **Footer.** Left, a `Toolbar`: Attach · Formatting (a toggle; shows the format bar on the message field's bottom edge) · Templates (menu: each template · "Save as template…" · "Signatures and templates…") · Remind me if no reply (M8; once set, a `Chip` "REMIND IN 3 DAYS" with remove) · More (menu: "Ask for a read receipt", checked or not). Right: the split button, the dialog's one primary: "SEND" and a `chevron--down` half that opens Send later (M7). With a send time set it reads "SCHEDULE". In the demo a caption beside it: "Demo. Nothing leaves."
- **The format bar** (app-level, U8): Bold · Italic · Link · Bulleted list · Numbered list · Quote · Code. Link opens a small popover: LINK ADDRESS, "APPLY", "REMOVE".
- **"Save draft"** in the frame is left out. There is no draft store (wish W2). Closing a message you have typed in asks first (X6).

**Phone: the full screen (as Mobile / 03).** Top row: close · "New message" or the subject · the primary send Float Button. A long press on Send opens Send later; its plain path is the More sheet. Fields as drawn: FROM as a stacked Field Row (with CHANGE when there are two or more accounts), TO, CC, SUBJECT, then the body with no box. Bottom row, `start` (U4): Attach, as drawn, then More, which opens a sheet: Send later… · Templates… · Remind me if no reply… · Ask for a read receipt · Formatting. With Formatting on, the format bar sits above the keyboard (the existing `--keyboard-inset`) and scrolls sideways.

**Save as template** (small dialog or sheet): NAME · primary "SAVE TEMPLATE". Toast: "Saved "{name}"".

**States.** No account: Send is off and a compact info banner says "Add an account to send." · "OPEN ACCOUNTS". Sending: the button's loading state, then the layer closes and X4 takes over. A failed send returns here through "EDIT" (M7).

**Keys.** ⌘ or Ctrl + Enter sends. Esc closes (and asks, if typed in). ⌘K is off while writing, as today. Reply starts in the body; new mail and Forward start in TO.

**Screen reader.** The recipient field is a combobox; each chip is announced with its name and address, and "remove" is a button. Notices are `role="status"`; errors are `role="alert"`.

**Keeps and changes.** Keeps From, To, Cc, subject, rich text, signatures per account, templates, attachments by button and by drop, the 25 MB check, read receipts, follow-up reminders, send later, their-time help, ⌘Enter. Changes: addresses become chips (today a line of text with suggestions); "Cancel" becomes close with a question; the footer sentence about undo goes, because the strip says it at the moment it matters. Not added: Bcc and Reply all, which `Draft` does not have (wish W2).

#### M7. Send later, the Outbox, undo and failed sends

**Send later** (`AdaptiveMenu` from the split button). Mono label `SEND LATER`. Rows from `sendLaterOptions`: "This evening", "Tomorrow morning", "Tomorrow afternoon", "Monday morning", each with its time in mono at the right. A second group `THEIR TIME` when a recipient lives in another zone: "09:00 for Theo" with your own time at the right. Last: "Pick date and time…", the shared picker (M8) with the title "Send later", the line "The desktop app must be running then; a gateway always sends on time.", and the primary "SCHEDULE".

**After Send.** Now: X4's sending strip, then the toast "Sent". Later: the toast "Scheduled for Tue 09:00 · UNDO" (Undo reopens the message with its time).

**The Outbox lane** (today "Scheduled"; question Q5). Page head: overline `OUTBOX // 02`, title "Outbox". Two sections:

| Section | Rows (`ListRow layout="message"`) | From |
|---|---|---|
| `NOT SENT` (only when there are any) | "To {names}" · `Badge tone="critical"` "NOT SENT" · subject · the error as the preview | `listOutbox()` items with `state` "failed" |
| `SCHEDULED` | "To {names}" · a `send--alt` icon and the send time · subject · preview | `useScheduled()` |

Opening a row shows the message read-only in the detail column (pushed on a phone): `MetaList` TO · FROM · SENDS (or FAILED), the subject as title, the body, then secondary buttons. Scheduled: "SEND NOW" · "CHANGE TIME" (the Send later menu) · "EDIT" · "DELETE". Not sent: "EDIT" · "DELETE". Edit opens M6 with everything in place. Delete toasts "Deleted · UNDO". Swipes: trailing DELETE (outer; it has Undo) and EDIT.

**A send fails** (`outbox:changed`, state "failed"): a toast "Not sent: {subject}" with "EDIT", which stays until closed; the Mail banner in X4; the row above; and the Outbox item in the sidebar takes `tone="critical"`.

**States.** Empty: `EmptyState` (section 5).

**Keeps and changes.** Keeps every action on a scheduled message. Changes: the row's four inline buttons move to the opened message and the row menu; failed sends get a place to live; the lane is renamed.

#### M8. Snooze and reminders on mail

**Snooze** (`AdaptiveMenu` from the toolbar, the More sheet or the row menu). Mono label `SNOOZE UNTIL`. Rows from `snoozeOptions`: "Later today", "Tomorrow", "This weekend", "Next week", each with its time in mono. Last: "Pick date and time…". Result: the row leaves; toast "Snoozed until tomorrow · UNDO". In the Snoozed lane the toolbar button is pressed and reads "Unsnooze".

**Remind me if no reply** (on a thread with mail you sent, and in the composer). Mono label `REMIND ME IF NO REPLY`. Rows: "In 1 day", "In 3 days", "In 1 week", "Pick date and time…", and "No reminder" once one is set. In the composer the rows count from when the message goes out. Result: toast "This comes back Fri 09:00 if nobody replies."; the conversation shows the mono reminder line (M4); the thread is listed in Waiting.

**The date-and-time picker** (app-level; popover or sheet per 3.2; the same part in M7, C3 and N2). In order: a month grid (C1's part: weekday initials, six weeks, the selected day as a `primary-fill` block, today with `edge-b`), month paging by two icon buttons and by ← → PgUp PgDn, a TIME Text Field (the platform's time input in the Text Field box), and one primary button named for the job ("SNOOZE", "SET REMINDER", "SCHEDULE"). A time in the past: the field's error state, "Pick a time at least a minute from now."

**Keeps and changes.** Same options and results. One picker everywhere there were three small dialogs.

#### M9. Working mail with other people

Two features that exist today. Both need a gateway or a notes relay.

**A. Shared conversations (the Team lane).** A conversation shared by link; teammates comment and write the reply together.

- *Share* (More → "Share with teammates…"; small dialog or sheet, title "Share with teammates").

| State | Shows |
|---|---|
| No notes relay | one line "Sharing uses your notes relay." · secondary "OPEN SYNC" (T5) |
| Not shared | one line "People with the link read it, comment, and help write the reply." · primary "CREATE LINK" |
| Shared | Field Row `LINK` · the link, cut in the middle · "COPY LINK" · secondary "EMAIL IT" (opens M6) · text button "STOP SHARING" (asks first, X6) |

- *The lane.* Page head: overline `TEAM // 04`, title "Team", head action "OPEN A LINK…" (small form: LINK · primary "OPEN"). Rows, `ListRow layout="inline"`: the conversation's title, second line "You shared" or "From {name}", a `Badge` "STOPPED" when the owner stopped (`revoked`), time from `updated`.
- *A shared conversation, open.* `MetaList`: SHARED BY · STATE (`LIVE` in the live color, `CONNECTING`, or `STOPPED`) · HERE (an Initial Tile S per person present). The title. A `Toolbar`: Sharing… (owner) · Leave, or Remove once stopped. Then `Tabs` (line): MESSAGES · COMMENTS `03` · REPLY · FILES.
  - MESSAGES: as M4, read-only.
  - COMMENTS: U18 rows (name, time, text; your own can be deleted) and a `Composer` "Comment for the team…". Caption: "Comments stay with the team."
  - REPLY: the shared rich-text field "Write the reply together…". For the owner, one primary "USE AS REPLY" (opens M6 with that text).
  - FILES: `FileChip`s. The owner picks which attachments to share (10 MB each at most; over that, the chip's critical state). Teammates get "DOWNLOAD".
- On the owner's own copy in the Inbox (M4), the same COMMENTS, REPLY and FILES tabs sit under `SectionHeader` TEAM, after the messages.

**B. The shared inbox** (a gateway with team members, ADR-0063).

- The lane "Assigned to me" lists what is yours (M1).
- In a conversation, under `SectionHeader` TEAM: Field Row `ASSIGNED TO` · a name or "Nobody" · action "ASSIGN" (a menu of members, "Me", "Nobody"); then the team's notes as U18 rows and a `Composer` "Note for the team…". Caption: "Notes stay with the team." A `MetaList` item HERE shows who else has it open.

**States.** No shared conversations: `EmptyState` with the action "OPEN A LINK…". The conversation was removed from the owner's mail: one line "That conversation isn't in your mail any more." and "REMOVE". Stopped for a guest: a compact info banner "The owner stopped sharing." and everything read-only.

**Keeps and changes.** Keeps every action in `features/team`. Changes: the one long panel becomes tabs; the live state uses the live color, which is its job.


### 4.3 Calendar

#### C1. Calendar views

**Job.** See what is on, at the range that fits the question: now, this week, this month, what is coming.

**The model.** Four ranges, as chips: UPCOMING · DAY · WEEK · MONTH (the code's `agenda`, `day`, `week`, `month`). One switch, **Hours**, turns Day and Week from the drawn cards into a time grid. Cards are the default, since that is what Sean drew. The choice is kept per device.

**Page head and controls.**

| Part | Desktop | Phone |
|---|---|---|
| Overline | `CALENDAR // NOVEMBER 2026` (the month in view) | the same; the head is the switcher (X1) |
| Title · meta | Day: the weekday · `11.12`. Week: "Week 46". Month: "November" · `2026`. Upcoming: "Coming up" (overline `UPCOMING // 30 DAYS`) | the same |
| Range chips | in the head's `actions` slot, as Desktop / 06, with UPCOMING added first | a row under the title: DAY · WEEK · MONTH. Upcoming is the lower half of Day, as Mobile / 08 |
| Paging | left of the chips: a secondary S button "TODAY" (hidden while today is in view), previous, next, and "Go to date" (a `calendar` icon button that opens the month grid in a popover, with a square mark on days that have events) | at the right of the chips row: "TODAY" (when off today), previous, next |
| Hours | an icon toggle after the chips (`time`, tooltip "Hours"), on Day and Week only | a Toggle Row in the Calendars sheet (X1) |
| Status line | the range in mono, as drawn (`NOV 09 – NOV 15`) | — |

**The views.**

| View | Cards (Hours off) | Hours on |
|---|---|---|
| **Upcoming** (desktop and medium) | As Desktop / 07: a list of `CalendarEvent`s from today for 30 days, the date in each mono line, grouped by day; the chosen event in the detail column. A text button "MORE" at the end adds 30 days | — |
| **Day** | Phone: as Mobile / 08 (week strip, the day's events, then COMING UP). Desktop: the same content in the list column, the chosen event in the detail column | One day column on the time grid. Phone keeps the week strip above it |
| **Week** | Desktop: as Desktop / 06, seven day columns of stacked cards, all-day first, "Nothing planned" under an empty day. Phone: the seven days as sections down the screen (`SectionHeader` `THU 12 // TODAY`, then cards) | Seven day columns on the time grid, at every width (as today) |
| **Month** | Desktop: a grid of six weeks. Each cell: the date in mono, top left (today's date on a `primary-fill` block); up to three `CalendarEvent size="compact"` lines (swatch edge, time, title); then a text button "+2 MORE" that opens that day. Days outside the month in `text-faint`. Phone: the same grid with the date and up to three 4 px swatch squares per cell; pressing a day selects it (the `primary-fill` block) and lists its events under the grid | — |

**The time grid** (app-level).

- A day header row built like the drawn week header: mono weekday over the date; today is the `primary-fill` block.
- An `ALL DAY` row of compact events.
- An hour gutter in `type-meta` (`09:00`), one hairline per hour, 48 px per hour.
- Events are `CalendarEvent size="compact"` stretched to their length (24 px at least). Events that overlap share the column side by side (the existing `layout.ts`).
- Now: a 2 px `primary-fill` rule across today's column, with a small square at the gutter.
- Travel time before an event (`travel`): a 1 px dashed `line-rule` box above it, captioned "20 min travel" when it is tall enough.
- A second time zone (T4) adds a second gutter in `text-label`; the header names both zones.
- It opens scrolled to the working day, as today.
- Pressing an empty hour starts a new event at that hour (medium and desktop, as today). The create button is the plain path everywhere.

**Medium width.** Week cards keep seven columns down to 720 px of content. Below that the days stack as on a phone. The time grid keeps seven columns at every width.

**Opening an event.** C2.

**The week strip and the selected day.** Selected is the `primary-fill` block. Today, when it is not selected, has `edge-b` (U24, U25). Swiping the strip moves a week; the previous and next buttons do the same.

**Event color.** Each event carries its calendar's color as the 2 px left edge (`swatch`, U13, U23). The drawn `Tone=Primary` card stays for one thing only: the next event on Day and Upcoming ("Next // in 1 h 18 min", from `next-up.ts`). A selected event is `primary-soft` with the primary edge, like any selected row.

**States.** Loading: three skeleton cards per visible day, or an empty grid with its hour lines. Nothing on a day: "Nothing planned". Every calendar hidden: `EmptyState` (section 5) with "SHOW CALENDARS", which opens X1. A calendar that did not sync: X4.

**Keys.** The person's keys for today, the four ranges, previous and next (X7). In a grid, arrow keys move between events and Enter opens one.

**Screen reader.** The month is a grid named for its month; each cell is named with its full date and "3 events". Each event is named "Dentist, 16:30 to 17:15, 20 min travel before".

**Keeps and changes.** Keeps all four views, the time grid with travel bands, the second zone, press-to-create, the mini month (now "Go to date" and the phone's Month), and the keys. Changes: cards become the default for Day and Week; the phone month shows marks and a day list where it showed tiny titles.

#### C2. The event

**Job.** Know when, where and with whom, and get into the call.

**Where it opens.** From Upcoming and Day: the detail column (pushed on a phone and at medium width). From Week and Month on desktop: a dialog, 640 px, so the grid stays whole (question Q3). Same content in both.

**Content, in reading order.**

1. `PageHead`: overline `EVENT // WED 11.18`, the title ("(no title)" when empty).
2. A call, when the event has one (`meetingUrl`, `MeetingInfo`): a primary button "JOIN" (it opens the service's app when the setting says so), then Field Rows VIDEO CALL (the service's name) · MEETING ID (COPY) · PASSCODE (COPY) · CALL IN (the number; CALL). For an event booked through a booking tool: Field Row BOOKING · "Booked with {tool}" · the text actions "RESCHEDULE" and "CANCEL BOOKING" (the event's own manage links).
3. Field Rows, each only when there is a value:

| Label | Value | Action |
|---|---|---|
| WHEN | "16:30 – 17:15", "All day", or a date range | — |
| REPEATS | "Every week" | — |
| WHERE | the place | MAP (opens a map search for the place in the browser) |
| TRAVEL | "20 min // leave by 16:10" | — |
| TIME ZONE | "Lisbon time: 09:00–10:00 WET", only when it is not yours | — |
| ALERT | the alerts, joined ("30 min before, 1 day before") | — |
| CALENDAR | a swatch square, the calendar's name, then the account in `text-label` ("not synced" for a device calendar) | — |
| LINK | the event's link | OPEN |

4. `SectionHeader` GUESTS with a count: one row per guest: Initial Tile S, the name, a `Badge` "ORGANIZER" where it applies, and the answer in mono at the right (GOING, MAYBE, NOT GOING, NO REPLY).
5. NOTES: the label, then the text as body.
6. `SectionHeader` NOTES (linked notes) with "QUICK NOTE" and "NEW NOTE", as in M4.
7. Secondary buttons "EDIT" and "DELETE", as Desktop / 07. In the dialog they are the footer, left of JOIN.

**A repeating event.** EDIT opens a menu: "This event" · "This and following" · "All events". DELETE opens the question from X6 with the same three choices as radio rows and the destructive button "DELETE".

**A read-only calendar.** No EDIT or DELETE. One caption with a `locked` icon: ""{Calendar}" is read-only."

**A birthday** opens the person (P2), as today.

**Phone.** As Mobile / 09: `TopBar` back · Edit · Delete. Bottom row (U4): `start` the drawn place button; `end` a primary Float Button "Join" when there is a call.

**States.** Loading: a title bar and three lines. Gone: `EmptyState` "That event is gone." After delete: the pane closes; toast "Event deleted".

**Keeps and changes.** Keeps every row of `event-detail.tsx` and `meeting-panel.tsx`. Changes: icon rows become Field Rows; delete asks first (it cannot be undone today).

#### C3. Creating and editing an event

**Job.** Say what and when in the first three fields. The rest is there, lower down.

**Entry.** The create button; quick create; ⌘K; pressing an hour in the grid; EDIT on an event; the menu-bar calendar; "Plan" on a task (C6).

**The form** (form layer; desktop as Desktop / 08, phone as Mobile / 10). Header overline `NEW EVENT // PERSONAL` or `EDIT EVENT // PERSONAL` (the calendar's name); the title as you type it.

| Order | Field | Part | Notes |
|---|---|---|---|
| 1 | TITLE | Text Field, has focus | Also quick add: C4 |
| 2 | All day | Toggle Row, as drawn | Hides the two time fields |
| 3 | STARTS · ENDS | each a date field and a time field; the pair side by side on desktop | The date field shows "Fri 11.20" and opens the month grid (M8's part without the time). The time field is the platform's time input in the Text Field box. Moving the start keeps the length. A text action "FIND A TIME" sits at the right of the STARTS label line |
| 4 | LOCATION | Text Field | Trailing text action "ADD VIDEO CALL" (adds a Jitsi room, as today). When a call link is found in the location or notes, a helper: "{Service} call. Join shows on the event." |
| 5 | INVITE | recipient field (M6) | Helper, one of the three real cases: "Your calendar server sends the invitations." · "Invitations go out from {account} when you save." · "Invitations need a calendar on a mail account." |
| 6 | `SectionHeader` MORE | | |
| 7 | REPEAT | Field Row · "Does not repeat" · CHANGE | Menu: Does not repeat · Every day · Every week · Every month · Every year. "Custom (kept as is)" when the event has a rule Vale does not edit |
| 8 | ALERT | Field Row · a `Chip` per alert, each with remove · ADD | Menu of presets from `REMINDER_PRESETS` ("At the start", "15 minutes before", …) |
| 9 | CALENDAR | Field Row · swatch and name · CHANGE | Menu grouped by account; writable calendars only |
| 10 | TRAVEL | Field Row · "None" · CHANGE | 5 to 120 minutes. Once set, a description: "Blocked before it starts. You get a "time to leave" alert at 16:10." |
| 11 | TIME ZONE | Field Row · "Yours // Sacramento (PST)" · CHANGE | Once it differs, a description: "That is Wed 11.18, 16:30 – 17:15 your time." |
| 12 | NOTES | multi-line field, 4 lines | |

Footer, as drawn: "CANCEL", primary "SAVE EVENT". On a phone the primary is the top-right Float Button.

**Find a time.** Pressing it lists free slots under the STARTS row as a `FilterChipGroup type="single"` ("Wed 10:00", "Wed 14:30", …), from your own calendars over two weeks. Picking one sets both times. None: the caption "No free time like that in the next two weeks." Not offered for an all-day event or when you are a guest.

**Notices** (one compact info banner at the top of the form, when it applies).

| When | Text |
|---|---|
| Editing one event of a series | "Changes apply to this event only." (REPEAT, CALENDAR and INVITE are hidden or locked) |
| Editing this and following | "Changes apply to this and following events." |
| Editing the whole series | "Changes apply to every event in this series." |
| Someone else organizes it | "{Name} organizes this event. Your changes stay on your calendar." (INVITE is hidden) |

**States.** Saving: the primary's loading state. No title: the TITLE error state, "Give the event a title." No writable calendar: a compact critical banner, "No calendar you can write to." · "OPEN ACCOUNTS". The server refuses: its message in a compact critical banner. After save: toast "Event added" or "Event updated". Closing an edited form asks (X6).

**Keys.** ⌘ or Ctrl + Enter saves. In the month grid: arrows move a day, PgUp and PgDn a month, Enter picks.

**Screen reader.** Date fields are buttons named "Start date, Friday November 20". The month grid is a grid with the selected day marked.

**Keeps and changes.** Keeps every field of `event-editor.tsx`. Changes: fields are ordered by how often they matter; native date inputs give way to the month grid (the time input stays the platform's); selects become Field Rows with menus.

#### C4. Quick add

**Job.** Add an event by writing one sentence.

**Design.** It lives in the TITLE field of the event form, so there is one way to make an event. While `parseQuickAdd` finds a date or time in what is typed ("Lunch with Ana tomorrow 1pm at Bricks Cafe"), a helper under the field shows what it read: "Lunch with Ana // Tomorrow 13:00 // Bricks Cafe". The form's fields fill in to match as you type. Enter in TITLE then saves at once, as quick add does today. With no time found, the helper says "Add a time, like "fri 3pm"." and Enter moves to the next field.

**Keeps and changes.** Keeps the parser and the one-step add. The separate quick-add field in the Calendar header goes (question Q8).

#### C5. Calendars, sets and holidays

**Job.** Choose which calendars show.

**Showing and hiding.** X1: a checked `NavItem` per calendar with its color.

**Sets** (saved visibility, ADR-0021). In X1's `SETS` group. "Save as set…" opens a small form: SET NAME · primary "SAVE SET". Picking a set applies it; toast "Showing {set}".

**Add calendars** (the `add` action on the calendars header; dialog or sheet, title "Add calendars"). One caption: "Worked out on this device. Nothing is fetched."

- `SectionHeader` HOLIDAYS: a Toggle Row per country, your own country first. Under a country that is on and has regions: Field Row REGION · "Nationwide only" or the region · CHANGE.
- `SectionHeader` SKY: Toggle Row "Moon phases".

No primary. A secondary "DONE" closes it.

**States.** A calendar that failed to sync: its account's overline takes `critical-text`, and Calendar shows the banner from X4.

**Keeps and changes.** Keeps show and hide, sets, holidays by country and region, moon phases, read-only marks. Changes: the "Calendars" sheet and the desktop aside become X1. The second time zone moves to T4.

#### C6. Tasks

**Job.** Put a to-do from a note onto the calendar.

**Entry.** Calendar → PLAN → Tasks (X1); ⌘K.

**List** (list column; the screen on a phone). Page head: overline `TASKS // 07` (open items, a real count), title "Tasks". Rows, `ListRow layout="inline"` with a leading `Checkbox` (U7): the task's words; second line the note's title in mono, and `PLANNED WED 16:30` once planned; a trailing text action "PLAN" or "PLAN AGAIN". Checking a row ticks the item in its note; toast "Done: {words} · UNDO". A long list shows its first rows and a text button "SHOW ALL" (as today).

**Plan** (detail column; pushed on a phone). Overline `PLAN // {NOTE TITLE}`, the task's words as title. One line: "Block time for it. The task stays in its note." Fields: DAY (date field) · STARTS · ENDS · CALENDAR (Field Row). A text action "FIND A FREE TIME" lists free slots as chips (C3); none: "Nothing free soon between 8 AM and 8 PM." Primary "PLAN". Toast: "Planned "{words}"". A secondary "OPEN NOTE".

**States.** No tasks: `EmptyState` (section 5).

**Keeps and changes.** Keeps the list, check-off with Undo, planning with free times. Changes: Tasks becomes a place of its own (it was a panel in the calendars aside).

#### C7. Booking links and the public pages

**A. The owner's side.** Calendar → PLAN → Booking links.

- *List.* Page head: overline `BOOKING LINKS // 02`, title "Booking links", head action "NEW LINK". Rows, `ListRow layout="inline"`: the link's title; mono second line `30 MIN // WEEKDAYS // 09:00 – 17:00` (`minutes`, `weekdaysOnly`, `dayStart`, `dayEnd`).
- *Detail.* Title; Field Rows LINK (cut in the middle; COPY LINK) · LENGTH · HOURS · DAYS AHEAD · CALENDAR · NOTE; secondary buttons "PREVIEW", "EDIT", "DELETE" (asks first: "Its page stops working now.").
- *Form.* TITLE · LENGTH · FROM and TO (times) · Toggle Row "Weekdays only" · DAYS AHEAD · CALENDAR (helper: "A calendar on a mail account also emails the booker.") · NOTE. Primary "ADD LINK" or "SAVE".
- *On the desktop app,* which has no public address: `EmptyState`, "Booking pages need the gateway.", "Set them up where your gateway runs."

**B. The visitor's page** (`/book/<token>`; focus frame U5; no account; Vale's theme, following the visitor's system setting).

1. `PageHead`: overline `BOOK // 30 MIN`, the link's title; the owner's note as one line.
2. `SectionHeader` FREE TIMES, caption "Times are in your time zone (PST)." Under it, a mono day label per day and that day's slots as one `FilterChipGroup type="single"` across all days.
3. `SectionHeader` YOUR DETAILS: NAME · EMAIL · NOTE (optional).
4. Primary "BOOK", full width on a phone.

Booked: overline `BOOKED`, title "You're booked.", the time as one line, and a Field Row CHANGE OR CANCEL · the private link · COPY LINK.

**C. The visitor's change page** (`/book/<token>/b/<code>`). `PageHead`: overline `BOOKING`, the link's title. Field Rows WHEN ("In your time zone (PST)") · BOOKED BY. Secondary "PICK A NEW TIME" (shows NEW TIMES as chips and a primary "MOVE") and a text button "CANCEL BOOKING" (asks first).

**States, both pages.**

| State | Shows |
|---|---|
| Loading | skeleton chips; "Loading free times…" for a screen reader |
| The link is off or wrong | `EmptyState tone="critical"`: "This link isn't active." · "Ask whoever sent it for a new one." |
| No free times | `EmptyState`: "No free times right now." · "Check back later, or reply to whoever sent the link." |
| Cancelled | "This booking is cancelled." and the time it was |
| Already started | "This booking has started, so it can't be changed here." |
| Moved five times | "It has moved as often as it can. Write to {owner}." |

**Keeps and changes.** Keeps every rule of ADR-0026 and ADR-0031. New look and frame only.

#### C8. The menu-bar calendar

**Job.** See what is next without opening Vale (`?mini`, a small borderless window from the desktop shell).

**Layout** (320 px wide; no shell; ground `surface-ground`; one hairline frame).

1. Top line: today's date in `type-subtitle` ("November 12"); an icon button "Open Vale".
2. `SectionHeader` NEXT UP: one `CalendarEvent tone="primary"` with the mono line `NOW` or `IN 25 MIN`; a "JOIN" button when it has a call (the window's one primary).
3. The month grid, compact, with marks on busy days; pressing a day picks it.
4. `SectionHeader` with the picked day ("TODAY", "TOMORROW", or the date): its events as compact `CalendarEvent`s, each with a small "JOIN" where it has a call that has not ended.
5. A text button "NEW EVENT" (opens the form in the main window).

**States.** "Nothing else in the next 12 hours." under NEXT UP. "Nothing planned." under an empty day.

**Keeps and changes.** Same content and behavior. New parts.


### 4.4 Contacts

#### P1. Contact lists and groups

**Job.** Find a person, or look at one group of people.

**Page head.** Overline `CONTACTS // 148` (the list's real length), or `{GROUP} // 031` inside a group. Title "People" as drawn, or the group's name.

**List.** As Mobile / 11 and Desktop / 09, with the honest version of what they draw:

- Sections are letters: one `SectionHeader` per letter with its count. There is no Favorites section (no such flag; wish W5).
- Row, `ListRow layout="inline"`: the name; a mono second line with the first email (or the first phone, or the company); at the right the person's first label in mono caps, where they have one.
- Inside a smart group, a `FilterChipGroup` under the head narrows by label: ALL and each label present. This keeps today's "label within a group" filter.

**The smart group form** (form layer). One line: "People join and leave as their cards change. They must match everything you fill in."

| Field | Part | From `SmartGroupInput` |
|---|---|---|
| NAME | Text Field | `name` |
| HAS ANY OF THESE LABELS | chips field (U16) | `labels` |
| COMPANY | Text Field | `company` |
| EMAIL DOMAIN | Text Field; helper "Subdomains count too." | `domain` |
| Has a phone number | Toggle Row | `hasPhone` |
| Has a birthday | Toggle Row | `hasBirthday` |
| IN TOUCH WITHIN | Text Field, a number of days | `inTouchDays` |

Footer: "DELETE" (text, when editing; toast "Deleted "{name}". Nobody in it was changed."), Cancel, primary "ADD GROUP" or "SAVE".

**States.** No contacts: `EmptyState` (section 5). An empty group: "No one fits {group} right now." A person who has duplicates: P4.

**Keeps and changes.** Keeps A to Z sections, labels with counts, smart groups, the combined filter. Changes: label and group chips move to X1; the list's own search field becomes X2; the Restore button moves to CLEAN UP.

#### P2. The person

**Job.** Reach someone, and see what you have going with them.

**Content, in reading order** (Desktop / 09 and Mobile / 12, completed).

1. **Head.** Initial Tile L, with the photo when the card has one (`photo`). The name. A mono line with the company and job title (`org`, `title`), in place of the drawn "Favorite // since 2019", which has no data. Labels as `Badge`s.
2. **Field Rows.** One per email: the label is the field's own label in caps (`WORK`, `HOME`) or `EMAIL`; action COPY. One per phone: its label or `PHONE`; action CALL. Then BIRTHDAY · NOTE · SAVED IN (the address book: an account's name or "On this device") · ALSO IN (another book that holds a copy; action OPEN).
3. **Buttons** (secondary, the Desktop / 07 pattern): "WRITE" · "EDIT" · "SHARE" (a menu: Share… on a device that can · Save as vCard file · Show QR code) · "DELETE".
4. **Sections,** each only when it has rows: `SectionHeader` UPCOMING (meetings as `CalendarEvent`s) · RECENT MAIL (as drawn) · MET RECENTLY (past meetings) · NOTES (linked notes, "QUICK NOTE", "NEW NOTE").

**Phone.** `TopBar`: back · Edit · More (a sheet: Share… · Save as vCard file · Show QR code · Quick note · Delete). Bottom row, as drawn: write mail, and message (`sms:`) when the card has a phone.

**QR code** (small dialog or sheet). The code on a paper-colored square (the existing `--c-sketch-paper`, light in both themes so a camera can read it), and one line: "Scan with a phone's camera to add this contact."

**States.** A read-only address book: no EDIT or DELETE; a caption with a `locked` icon, "This address book is read-only." Possible duplicates: a compact info banner under the head, "2 cards look like this person." · "REVIEW" (P4). Delete: toast "Deleted {name} · UNDO". Gone: "That contact is gone."

**Keeps and changes.** Keeps every field and list in `contact-detail.tsx` and `share.tsx`. Changes: icon buttons become Field Row actions and one button row.

#### P3. Editing a contact

**Job.** Fix or add a card without leaving the list.

**Where.** Desktop: in the detail column, as Desktop / 10 (breadcrumb `CONTACTS // MIRA CHEN // EDIT`, status `UNSAVED CHANGES` once something changed). A new contact uses the same column (`CONTACTS // NEW`). Phone: full screen, as Mobile / 13.

**Fields, in order.**

| Field | Part | Notes |
|---|---|---|
| Photo | Initial Tile L and the text actions "ADD PHOTO" or "CHANGE PHOTO" | |
| NAME | Text Field | One field: `fullName`. The drawn FIRST NAME and LAST NAME need core fields (wish W5) |
| COMPANY · JOB TITLE | Text Fields, side by side on desktop | |
| EMAILS | one row per address: a Text Field, a small label menu, a remove button; then the text action "ADD EMAIL" | |
| PHONE NUMBERS | the same; "ADD PHONE" | Error state as drawn, with a rule that is always true: "Use digits, spaces and +." |
| BIRTHDAY | date field | |
| LABELS | chips field with suggestions from existing labels | |
| NOTE | multi-line field, 4 lines | |
| SAVED IN | Field Row · the address book · CHANGE | New contacts only |

A text action at the top right of the form: "PASTE A SIGNATURE". It opens a popover with a multi-line field and "FILL IN". Toast: "Filled in name, phone." or "Couldn't find a name, phone or email in that text."

Footer as drawn: "CANCEL", primary "SAVE".

**Keeps and changes.** Keeps every field of `contact-editor.tsx`, including fill-from-signature. Changes: desktop edits in the pane, not a dialog (as drawn).

#### P4. Duplicates

**Job.** Turn several cards for one person into one.

**Entry.** Contacts → CLEAN UP → Duplicates; "REVIEW" on a person.

**Layout.** One column, up to 720 px wide, no detail column. Page head: overline `DUPLICATES // 03 SETS`, title "Duplicates". For each set: a `SectionHeader` with the person's name and the number of cards; a radio group "Keep which card?" of `ListRow layout="inline"` rows with a leading radio (the name; a mono line "2 emails, 1 phone" or "No details"; the address book at the right); a caption with what the kept card will hold ("Keeps 3 emails, 2 phones."); a secondary button "MERGE". Toast: "Merged into {name}." The other cards go to Recently deleted.

**States.** None left: `EmptyState`, "No duplicates left."

#### P5. Recently deleted and Restore

**Recently deleted** (Contacts → CLEAN UP). Page head: overline `RECENTLY DELETED // 30 DAYS`, title "Recently deleted". Rows: the name, a mono line with the day it was deleted, a text action "RESTORE". Toast: "Restored {name}." Empty: `EmptyState` (section 5).

**Restore contacts** (form layer; title "Restore contacts"). One line: "Puts every contact back the way it was then."

1. `RESTORE TO`: `FilterChipGroup type="single"`: 10 MINUTES AGO · AN HOUR AGO · YESTERDAY · A WEEK AGO · 30 DAYS AGO.
2. `SectionHeader` WHAT CHANGES: Field Rows PUTS BACK (cards edited since) · BRINGS BACK (cards deleted since) · REMOVES (cards added since), each with its real count from the core's preview (`ContactsRestore`). When some cards are in a read-only book, one caption says how many stay as they are (`readOnly`). While it checks: three skeleton rows. Nothing changed: the caption "No contacts changed since then." and the primary is off.
3. Primary "RESTORE". Toast: "Restored 12 contacts to yesterday · UNDO".

**Keeps and changes.** Same behavior. The header icon button becomes a place under CLEAN UP.

### 4.5 Notes

#### N1. Note lists, cards and the map

**Job.** Find a note by where it is, what it is about, or what it links to.

**Page head.** Overline `NOTES // 024` (the real count), or `{FOLDER} // 006`. Title "Notes", the folder's name, or "Archive". Desktop: the head's `actions` slot holds LIST · CARDS · MAP. Phone: the same choice is in the Folders sheet (X1). The status line shows the relay state (`SYNCED`, `SYNC OFF`, `CONNECTING`) and opens T5.

**List** (as Mobile / 14 and Desktop / 11, completed). Sections: DUE (a reminder has passed) · PINNED · RECENT, each with its count. Row, `ListRow layout="inline"`: the title; a mono second line, `Edited 08:40`, then at most one of `// 6 items` (a checklist), `// 3 linked`, or a `time` icon and the reminder's time; at the right one tag, the first that applies: DUE · PINNED · LOCKED · SHARED · the note's first tag. A locked note shows its title only.

**Cards** (`NotesPrefs.grid`). The list takes the full width until a note opens (as today). `Tile`s (U17) in columns: 2 on a phone, 3 at medium, 4 on desktop. Each: a 4 px top edge in the note's color (U23) when it has one; the cover image when it has one; the title; up to six lines of the snippet in caption; a mono foot line `Edited WED`; the same single tag. Opening a note brings back list and detail, with Back.

**Map** (`NotesPrefs.graph`). Full width. Notes are small squares with their titles; links are hairlines; linked events, people and conversations are outlined squares with their icon. The selected note is `primary-fill`. A note's color is its square's edge. Bottom right, a `Toolbar`: Zoom in · Zoom out · Fit · a toggle "Unlinked notes". One Tab stop; arrow keys walk along links; Enter opens.

**The smart folder form** (form layer). One line: "Notes join and leave as you write. They must match everything you fill in."

| Field | Part | From `NoteFolderInput` |
|---|---|---|
| NAME | Text Field | `name` |
| HAS ANY OF THESE TAGS | chips field | `tags` |
| HAS THE WORDS | Text Field | `words` |
| LINKED TO | Field Row · "It doesn't matter", "Anything", "An event", "A person", "A conversation" · CHANGE | `linked` |
| COLOR | a row of swatch squares with "Any" and "It doesn't matter" | `color` |
| Has a reminder | Toggle Row | `hasReminder` |
| Has to-dos left | Toggle Row | `hasOpenTasks` |

Footer: "DELETE" (text; toast "Deleted "{name}". Its notes are still in Notes."), Cancel, primary "ADD FOLDER" or "SAVE".

**States.** No notes: `EmptyState` with "IMPORT" (T5). An empty folder, an empty archive, a tag with no notes: one line each (section 5). The map with nothing linked: "Nothing to show. Turn on unlinked notes."

**Keeps and changes.** Keeps list, cards, map, smart folders, tags, archive, due notes, the lock and share marks. Changes: the More menu's set-up items move to T5; note colors become an edge, not a tinted pane (question Q9).

#### N2. The note

**Job.** Write. Everything else is one step away and out of the text's way.

**Desktop, the detail column.**

1. **Top line.** Left: the overline, as drawn, `NOTE // EDITED 08:40`, with `// SHARED` or `// LOCKED` when true. Right: who is here (an Initial Tile S each, on a shared note), then a `Toolbar`: Pin · Remind · Color · More. More: Archive or Unarchive · Share… · Keep as my own note (a guest) · Copy as Markdown · Show on the map · Lock note, Lock now or Remove lock · Delete.
2. **Title.** Editable, the drawn large size. Placeholder "Title".
3. **A row of chips,** only when there is something: the reminder (`time` icon, its time, a "DONE" action) · each link to an event, person or conversation (press opens it; remove) · each tag (remove). Then the text actions "TAG" and "LINK". Under it, when other notes link here: the mono label `LINKED FROM` and those notes as chips.
4. **The text.** Headings, bold, italic, links, bulleted and numbered lists, quotes, code, images, sketches, and checklists drawn as in Mobile / 15 (a square check, a hairline under each row, done text struck through in `text-label`). `[[Title]]` links are `primary-text`, underlined; a link to a note that does not exist is `text-label`. Typing `[[` opens a popover of matching notes.
5. **The format bar,** docked at the bottom of the column (U8): Heading · Bold · Italic · Link · Bulleted list · Numbered list · Checklist · Quote · Code · then Link to a note · Add image · Scan a document · Sketch.

**Phone.** As Mobile / 15. `TopBar`: back · More (a sheet with Pin, Remind, Color, then the More list). The drawn add button continues the note: it adds a line of the kind the note ends with (a checklist item under a checklist, a paragraph otherwise) and puts the cursor there. While the keyboard is up, the format bar sits above it.

**Small layers.**

| Layer | Content |
|---|---|
| Remind | Menu, mono label `REMIND ME`: the preset times · "Pick a date and time…" (M8) · "Remove reminder" |
| Color | Popover: ten swatch squares (the note colors) and "No color". A radio group |
| Link this note | Dialog or sheet: a `SearchField` "Search events, people and mail", then sections EVENTS · PEOPLE · CONVERSATIONS. A row already linked carries the tag LINKED. No match: "Nothing matches "…"" |
| After a rename, when other notes link to the old title | Toast, 15 s: "3 notes link to "Old title"." · "UPDATE LINKS" |

**States.** A new note left empty is thrown away on close (as today). Read-only (shared for reading): a compact info banner "Shared with you for reading."; no format bar. Locked: N5. Gone: "That note is gone." Archive: toast "Archived · UNDO". Delete asks first (X6).

**Keys.** The editor's own keys (bold, italic, lists). Esc leaves the text; Esc again closes the note.

**Screen reader.** The title and the text are two named fields. Checklist items are checkboxes. The toolbar and the format bar are one Tab stop each.

**Keeps and changes.** Keeps every feature of `note-detail.tsx` and `note-editor.tsx`. Changes: the note's color no longer tints the pane; the format bar is always present on desktop.

#### N3. Sketches

**Job.** Draw in a note.

**Layout** (viewer layer). Header: overline `SKETCH`, title "Sketch" or "Edit sketch", close. The canvas on paper (`--c-sketch-paper`). A `Toolbar` (above the canvas on desktop, below it on a phone): Pen · Marker · Eraser (one is pressed) · a row of color squares · Thickness (the existing control, restyled) · Undo · Redo · Clear (asks first) · More room (full screen). One primary: "ADD TO NOTE", or "SAVE SKETCH" when editing.

**States.** Empty: one caption on the canvas, "Draw with a mouse, a finger or a pen." A sketch this device cannot edit: the image only, with the caption "This sketch can't be edited here."

#### N4. Scans, images and the viewer

**Scan a document** (viewer layer; title "Scan a document"). Two steps.

1. *Capture.* One line: "The text in it becomes searchable. It is read on this device." Primary "TAKE A PHOTO"; secondary "CHOOSE A FILE".
2. *Adjust.* The photo with four corner handles to square the page. `LOOK`: a `FilterChipGroup`: DOCUMENT · GRAYSCALE · COLOR. Under it, a strip of the pages so far, each with a remove button. Buttons: "RETAKE" · "NEXT PAGE" (both secondary) · primary "ADD TO NOTE" or "ADD 3 PAGES TO NOTE".

Each handle is a focusable control named for its corner and position ("Top left: 12% across, 8% down"); arrow keys move it.

**An image in a note.** On hover or focus, a small `Toolbar` on the image: View · Edit sketch (a sketch) · Text in image (a popover with the text Vale read: "COPY", "ADD TO NOTE") · Describe (a field: "Describe this image for people who can't see it"). A locked note's image: "Unlock notes to see this image." A web image that is blocked: a labelled placeholder.

**The viewer** (full screen on every width). Top: overline `IMAGE 02 // 05`, the description as title ("No description yet" when empty), the actions Fit or Actual size · Save · Close. Previous and next: two neutral Float Buttons at the sides on desktop; a swipe on a phone; ← and → everywhere.

#### N5. Locked notes

| Step | Layer | Content |
|---|---|---|
| Lock a note for the first time | dialog or sheet, title "Lock notes" | One line: "One passphrase opens every locked note, on all your devices." A compact warning banner: "Forget it and locked notes can't be opened. Nobody can reset it." Fields PASSPHRASE · AGAIN · HINT (optional). Primary "SET PASSPHRASE" |
| Open a locked note | in the note's own space | overline `LOCKED`, "This note is locked.", PASSPHRASE (helper: the hint), primary "UNLOCK"; a secondary "UNLOCK WITH YOUR IDENTITY" where the device offers it. Wrong: the field's error state, "That passphrase didn't open it." |
| Lock again | the note's toolbar | "Lock now": every locked note closes. Vale also locks after 10 minutes idle (as today) |
| Remove the lock | More → Remove lock | asks first (X6); toast "Lock removed." |

A shared note cannot be locked, and a locked note cannot be shared: the menu shows only the one that applies.

#### N6. Sharing a note

**Share** (More → Share…; small dialog or sheet, title "Share "{title}"").

| State | Shows |
|---|---|
| No notes relay | "Sharing uses your notes relay." · secondary "OPEN SYNC" (T5) |
| Not shared | `FilterChipGroup`: CAN EDIT · CAN VIEW, and one line for the choice ("Anyone with the link can change this note."). Primary "CREATE LINK" |
| Shared | Field Row `LINK` · the link · "COPY LINK"; Field Row `PEOPLE WITH THE LINK` · "Can edit" · CHANGE; secondary "EMAIL IT"; text button "STOP SHARING" (asks first) |

**Open a shared note** (Notes sheet or sidebar; ⌘K). Small form: LINK. Not a share link: the error state, "That isn't a shared-note link." Primary "ADD TO MY NOTES" (or "OPEN IN TEAM" when the link is a conversation). Toast: "Added to your notes."

**A guest's note.** The overline ends `// SHARED // YOU CAN EDIT` or `// YOU CAN READ`. When the owner stops: toast "{Owner} stopped sharing "{title}". It's your own note now."

#### N7. Quick Note

**Job.** Jot something about what is open, without leaving it.

**Entry.** ⌥N; quick create; ⌘K; "QUICK NOTE" in a conversation, event or person.

**Layout** (`AdaptiveDialog`, 480 px). Header: overline `QUICK NOTE // {WHAT IS OPEN}` (the linked thing's name; a text action "UNLINK" beside it), title "Quick note", close. Body: free text with no box, placeholder "The first line is the title." Under it, when notes already link here: `SectionHeader` HERE ALREADY with those notes as rows. One primary: "DONE" (saves and closes; closing any other way saves too, as today). Toast: "Saved to Notes." · "OPEN".

### 4.6 Settings

#### T0. The Settings page

**Job.** Change one thing and get back.

**Desktop** (ADR-0075 stands). `PageHead`: overline `SETTINGS // PERSONAL + WORK` (the accounts' names, as drawn), title "Settings". Under it, two parts: a `nav` named "Settings sections", 204 px wide, of `NavItem`s (icon and name; the current one selected); beside it the chosen section in one column up to 648 px wide. Breadcrumb `SETTINGS // MAIL`. Status: the real version (`VALE 2.4`) where the build knows it.

**Phone.** The profile button pushes "Settings": a list of the same `NavItem`s. Each pushes its section: `TopBar` back and the section's name; rows in the stacked size. This departs from Mobile / 16, which draws one flat page (question Q1).

**Sections, in order, and who sees them** (the conditions are today's).

| # | Section | Shown when |
|---|---|---|
| T1 | Accounts | always |
| T2 | Mail | an account exists; not a team member |
| T3 | Signatures and templates | the same |
| T4 | Calendar | not a team member |
| T5 | Notes (new) | not a team member |
| T6 | Shortcuts and gestures | always |
| T7 | AI summaries and replies | an account exists; not a team member |
| T8 | New mail on your phone | an account exists; not on a gateway; not a team member |
| T9 | Appearance (new) | always |
| T10 | Team members | a gateway's owner |
| T11 | Gateway | a gateway's owner |
| T12 | About | the desktop app |

**Row grammar.** A choice is a `FieldRow`: label, the current value, and "CHANGE" opening a menu (a sheet on a phone). An on or off is a `ToggleRow` with one line of description. A thing with its own page is a `FieldRow` with "MANAGE" or "EDIT". A fact that cannot be changed is a `FieldRow` with no action. Changes save at once; there is no Save button except in a sub-form. Long explanations go to help docs: each row gets one line at most.

**States.** Loading a section: three skeleton rows. A save that fails: toast with the server's message; the row returns to its old value.

#### T1. Accounts

1. One caption: "Mail stays on this device. Passwords are in your system keychain." (or the gateway's sentence).
2. `SectionHeader` ACCOUNTS with a count. One `FieldRow` per account, as drawn: label = `displayName`; value = the provider, then the state after `//` ("Fastmail", "Google // sign-in needed", "Fastmail // first sync"); description = `Synced Thu 09:16`, or the error in `critical-text`; action "MANAGE", or "SIGN IN" when an OAuth account lost its sign-in (it becomes "WAITING FOR THE BROWSER…" while it runs).
3. `SectionHeader` ADD AN ACCOUNT: the six providers as `NavItem`s. Each opens X8's step 2 in this column (pushed on a phone).

**Manage an account** (pushed in the column). Field Rows ADDRESS · PROVIDER · MAIL (the sync time or the error) · CALENDARS AND CONTACTS ("Connected", or the error, or "Not connected" with "CONNECT"). Connect opens a small form: the app password, or CALENDAR SERVER and CONTACTS SERVER; primary "CONNECT". At the end, a text button "REMOVE ACCOUNT" in `critical-text` (asks first, X6).

**A team member** sees one block here: "You're signed in as {name} on a shared inbox. Its accounts belong to the owner." and a secondary "SIGN OUT".

#### T2. Mail

| Group (`SectionHeader`) | Row | Part · values |
|---|---|---|
| READING | REMOTE IMAGES | Field Row · "Ask", "From contacts" or "Always" · CHANGE. Each menu item carries its one-line meaning |
| | MARK AS READ | Field Row · "On open", "After 3 s" or "Manually" · CHANGE |
| REPLYING | Quote the message | Toggle Row · "Under an "On … wrote:" line." |
| | Write below the quote | Toggle Row · "The way mailing lists prefer." |
| | Ask for read receipts | Toggle Row · "On everything you send. You can change it per message." |
| SENDING | UNDO SEND | Field Row · "10 seconds" · no action. A fact: the core has no setting for it (wish W4) |
| CHECKING | CHECK EVERY | Field Row · "15 minutes" · CHANGE · "For accounts without push." |
| SCREENER | Screener | Toggle Row · "New senders wait for your yes." |
| | SENDERS YOU DECIDED, with a count | rows: the sender; a tag LET IN, SCREENED OUT or BLOCKED; a text action "LET IN" or "UNBLOCK" |

Not shown: the drawn "Notify for" (no such filter; wish W4). The drawn "Summaries" switch is in T7.

#### T3. Signatures and templates

- `SectionHeader` SIGNATURES: one `FieldRow` per account: label = the account; value = the signature's first line, or "No signature"; action "EDIT". Edit opens a small form: the rich-text field and its format bar; primary "SAVE".
- `SectionHeader` TEMPLATES with a count and the header action "NEW". Rows: the name; the subject in mono; text actions "EDIT" and "DELETE" (toast "Deleted "{name}" · UNDO"). The template form: NAME · SUBJECT (helper "Fills an empty subject.") · the text; primary "SAVE TEMPLATE".
- No account: one caption, "Add an account first."

#### T4. Calendar

| Group | Row | Part |
|---|---|---|
| CALLS | Calls open in their apps | Toggle Row · "Zoom and Teams. Off: every call opens in the browser." |
| MENU BAR (not on a gateway) | Calendar in the menu bar | Toggle Row |
| | Show what's next | Toggle Row · "Beside the icon, like "Design review in 25 min"." |
| TIME | SECOND TIME ZONE | Field Row · "None" or a city · CHANGE. Moved here from the calendar's side list |
| | WEEK STARTS | Field Row · "Monday" · no action. A fact from the device's region |

Not shown: the drawn "Week numbers" and "Default alert" (no settings behind them; wish W4).

#### T5. Notes

| Group | Row | Part |
|---|---|---|
| SYNC | SYNC BETWEEN DEVICES | Field Row · "Off", "Connecting…", "Up to date", or the error in `critical-text` · "SET UP" or "CHANGE" |
| | END-TO-END ENCRYPTION | Field Row · "Off" or "On" · "TURN ON" (asks: "Only your devices will be able to read your notes."). Once on: a `SecretField` row KEY (hold to show, Copy) |
| READING | Find text in images | Toggle Row · "Read on this device." |
| | Move checked items down | Toggle Row |
| MOVING | IMPORT | Field Row · "Apple Notes, Google Keep, Markdown" · "IMPORT" |
| | EXPORT | Field Row · "All notes as Markdown" · "EXPORT" (toast "Notes saved to {path}") |

**Set up sync** (small form). RELAY ADDRESS (helper "Any Hocuspocus server works.") · ACCESS TOKEN (helper "Kept in your system keychain.") · ENCRYPTION KEY, only when the relay is encrypted (`SecretField`; helper "Paste it from a device that already syncs."). Primary "TURN ON SYNC" or "SAVE". A text button "TURN OFF SYNC".

**Import** (dialog or sheet, title "Import notes"). Three `NavItem` rows, each with one line of how: Apple Notes · Google Keep · Obsidian, Bear or any Markdown. Then "CHOOSE A FOLDER…" (primary) and "CHOOSE FILES…" (secondary). While it runs: a `Progress` bar and "Importing…". Done: "Imported 24 notes." and a secondary "DONE". One caption: "Notes are copied in. Nothing changes where they came from."

#### T6. Shortcuts and gestures

1. `SectionHeader` SWIPES IN THE MAIL LIST. First, a preview: one sample row drawn with its four tiles as now set (not interactive; hidden from screen readers). Then four `FieldRow`s, each with a menu of the swipe actions (`SWIPE_CHOICES`): LEADING · TRAILING, OUTER (description "A full swipe runs it.") · TRAILING, MIDDLE · TRAILING, INNER. Toast: "Swipes saved."
2. `SectionHeader` KEYS IN MAIL, then KEYS IN CALENDAR: one row per command: what it does, and a button showing its key as `Kbd`. Pressing the button captures the next key ("Press a key…"; Esc cancels). A key already in use swaps with the other command, and a toast says so. "ADD KEY" where none is set; a text action "REMOVE".
3. `SectionHeader` THESE DON'T CHANGE: Esc · `?` · ⌘K, as facts.
4. A secondary button "RESET KEYS", off until something differs. One caption: "Keys follow you to every device on your account."

#### T7. AI summaries and replies

One caption first: "Off unless you turn it on. A conversation goes to the model only when you ask."

- `FieldRow` MODEL RUNS · the choice · CHANGE. The menu's items carry their one-line meaning: Off ("Vale never sends your mail to a model.") · On this computer, or On your own server on a gateway ("Ollama, LM Studio or similar. Mail stays on your machines.") · Claude, with your API key ("What you ask about goes to Anthropic.") · Another service, with your API key ("What you ask about goes there.").
- Then, by choice: SERVER ADDRESS or SERVICE ADDRESS (Text Field with its real helper) · API KEY (`SecretField`; "Key saved in your keychain." with a text action "REMOVE") · MODEL (a Select of what the server lists; a Text Field when it lists none).
- A status row under them: "Checking the connection…", "Connected.", or the error in `critical-text`.

The drawn "Summaries" switch is not built: summaries are made only on request today (wish W6).

#### T8. New mail on your phone

- A radio group of two rows: "On the phone's schedule" ("No server. Usually every 15 minutes to a few hours.") · "Instant, through your relay" ("A small server you run. It holds your app passwords.").
- With the relay chosen: RELAY ADDRESS · RELAY TOKEN (helper "Saved. Leave empty to keep it.") · UNIFIEDPUSH ADDRESS where the phone uses it. Primary "CONNECT TO RELAY" (then "SAVE").
- `SectionHeader` ACCOUNTS ON THE RELAY: a row per account with a tag: INSTANT · WAITING · NEEDS ATTENTION.
- A secondary button "SEND A TEST". Toast: "Test sent. It should arrive in a few seconds."

#### T9. Appearance

As Desktop / 12. `FieldRow` THEME · "Graphite" or "Stone" · CHANGE. `ToggleRow` "Follow system" · "Uses your device's light or dark setting." While it is on, THEME shows what is in use and choosing a theme turns it off. The change applies to the whole app at once and is kept (the existing `next-themes` store).

#### T10. Team members

One caption: "People you add read and reply from this gateway's accounts. Everything else stays yours." Rows: the name; the email in mono; a text action "REMOVE" (asks first). A secondary button "ADD SOMEONE" opens a small form: NAME · EMAIL · primary "CREATE INVITATION". Then a `FieldRow` INVITATION LINK · the link · "COPY LINK", with the caption "Works for 7 days."

#### T11. Gateway

Unicron's update rows, restyled as Field Row and Toggle Row.

- `FieldRow` VERSION · the running version · and, when a newer image is out, the description "{version} is out."
- Actions: "UPDATE TO {version}" (the one primary, only when a newer version exists and the host helper is set up) · "RELOAD" (secondary; restarts the gateway on the build it runs) · "CHECK NOW" (secondary).
- `FieldRow` LAST CHECKED · the time.
- `AutoCheckSwitch`: "Check for updates" · "At start and every six hours. It only looks."
- With no host helper: `FieldRow` UPDATE COMMAND · the command in mono · "COPY COMMAND".
- While it updates: X4's live status, `UPDATING GATEWAY`, and one line here: "The gateway goes away and comes back. Everyone signs in again." Then: "The gateway restarted." · "SIGN IN".
- Last, a secondary button "SIGN OUT OF THIS GATEWAY" (today it sits under the section list).

#### T12. About

- `UpdateStatusRow`: VERSION · "Vale 2.4" and the channel · the state as its description: "Up to date.", "Checking…", "Downloading 2.5…", "2.5 is ready.", or the failure in `critical-text`.
- Actions: "CHECK FOR UPDATES" (secondary) · "RESTART TO UPDATE" (the one primary, only when an update is ready) · "RELOAD APP" (text) · "RELEASE NOTES" (a link, when the update has one).
- `AutoCheckSwitch`: "Check for updates automatically" · "When Vale opens and every six hours."
- An update that becomes ready also raises one toast: "Vale 2.5 is ready." · "RESTART".


---

## 5. Copy

_Words for each brief, in the fewest that work. A string given inside a brief in section 4 is final and is not repeated here. Mono caps strings are overlines, labels and button words (the components set the case; write them in sentence case in code where the component does the capitals). Counts and times shown here are examples of the format; the real ones come from the data._

### 5.1 Words used everywhere

| Job | Word |
|---|---|
| Confirm a form | SAVE (or the form's own: SEND, SAVE EVENT, ADD SPLIT, ADD GROUP, ADD FOLDER, ADD LINK, PLAN, BOOK) |
| Leave a form | CANCEL |
| Close a layer that saves by itself | DONE |
| Take back | UNDO |
| Remove for good | DELETE (things you made) · REMOVE (an account, a member, a lock) · DISCARD (unsaved writing) |
| Change a value | CHANGE |
| Open a sub-page | MANAGE · EDIT |
| Follow a link | OPEN |
| Copy | COPY · COPY LINK |
| Retry | TRY AGAIN |
| Star | "Star" everywhere, with the star icon. The drawn swipe tile says FLAG; see question Q10 |

Dates in mono follow the frames: `THU 11.12`, `WED`, `09:14`, `NOV 09 – NOV 15`. Sentences use the device's own date and time format.

### 5.2 Empty states

Overline · title · body · action. "—" means none.

| Where | Overline | Title | Body | Action |
|---|---|---|---|---|
| Inbox | as drawn | as drawn | "Snoozed mail comes back at 8:00 AM tomorrow." only when something is snoozed. The drawn "Five messages handled" line is left out (no count) | OPEN ARCHIVE |
| Unread | `UNREAD` | Nothing unread. | — | — |
| Starred | `STARRED` | Nothing starred. | Star mail to keep it close. | — |
| Snoozed | `SNOOZED` | Nothing snoozed. | Snoozed mail waits here until it's time. | — |
| Waiting | `WAITING` | Not waiting on anyone. | Set a reminder when you send. | — |
| Outbox | `OUTBOX` | Nothing waiting to go. | Use the arrow beside Send to send later. | — |
| Archive | `ARCHIVE` | Nothing archived. | — | — |
| Screener | `SCREENER` | No new senders. | First-time senders wait here. | — |
| Assigned to me | `ASSIGNED TO ME` | Nothing is yours. | Conversations you take show up here. | — |
| Team | `TEAM` | Nothing shared. | Share a conversation from its menu. | OPEN A LINK… |
| People · Updates · Newsletters | the category | No mail from people. · No receipts or alerts. · No newsletters. | — | — |
| Mail, no account | `MAIL` | Add your first account. | Gmail, Outlook, iCloud, Fastmail or any IMAP account. | ADD ACCOUNT |
| Mail detail, nothing open | `MAIL` | Nothing open. | Pick a conversation to read it here. | — |
| Search, no match | `SEARCH // MAIL` | Nothing matches. | No mail has "cabin". | SEARCH EVERYTHING (not in the All scope) |
| Calendar, all hidden | `CALENDAR` | Every calendar is hidden. | — | SHOW CALENDARS |
| A day with nothing | — | Nothing planned | — | — |
| Event detail, nothing open | `CALENDAR` | Nothing open. | Pick an event to see it here. | — |
| Tasks | `TASKS` | No tasks. | Checklist items in your notes show up here. | — |
| Booking links | `BOOKING LINKS` | No booking links. | Make one and send it to someone. | NEW LINK |
| Contacts | `CONTACTS` | No contacts yet. | Add one, or connect an account that has some. | — |
| A group | the group | No one fits {group} right now. | People join as their cards change. | — |
| Person, nothing open | `CONTACTS` | Nothing open. | Pick a person to see them here. | — |
| Duplicates | `DUPLICATES` | No duplicates left. | — | — |
| Recently deleted | `RECENTLY DELETED` | Nothing deleted. | Deleted contacts stay here for 30 days. | — |
| Notes | `NOTES` | No notes yet. | Start one, or bring them in from another app. | IMPORT |
| A smart folder | the folder | No notes in {folder} yet. | They join when they match. | — |
| Notes archive | `ARCHIVE` | No archived notes. | — | — |
| A tag with no notes | `NOTES` | No notes match. | — | — |
| Note detail, nothing open | `NOTES` | Nothing open. | Pick a note, or start one. | — |
| Templates | — | (a caption) No templates yet. Save one from a message. | — | — |
| A list on a gateway that cannot be reached | `VALE` (critical) | Can't reach your gateway. | Check that it is running, then try again. | TRY AGAIN |

### 5.3 Titles, labels and buttons by brief

| Brief | Titles and labels | Buttons |
|---|---|---|
| X1 | Sheet titles: "Folders", "Calendars", "Groups", "Folders". Group overlines as in the table. Rows: "All", "All contacts", "All notes", "New smart group…", "New smart folder…", "Save as set…", "Open a shared note…" | CHECK NOW |
| X2 | Field labels: `SEARCH MAIL`, `SEARCH CALENDAR`, `SEARCH CONTACTS`, `SEARCH NOTES`, `SEARCH EVERYTHING`. Chips: ALL · MAIL · CALENDAR · CONTACTS · NOTES. Headers: `RESULTS // NEWEST FIRST`, `EVENTS // 30 DAYS BACK, 90 AHEAD`, `GO TO` | SHOW ALL |
| X3 | Input: "Type a command or search…". Groups: CREATE · MAIL · GO TO · SETTINGS · VIEW · VALE · SEARCH | — |
| X4 | Strip and line strings as in the table. Toasts: "Sent" · "Scheduled for Tue 09:00" · "Archived" · "Moved to Inbox" · "Snoozed until tomorrow" | UNDO · SIGN IN · OPEN ACCOUNTS · OPEN SYNC · EDIT |
| X5 | "Missed" (the list's title) | OPEN · SEE |
| X6 | "Remove {address}?" · "Delete this event?" · "Delete this note?" · "Discard this message?" · "Discard your changes?" · "Remove the lock?" · "Clear the sketch?" · "Stop sharing?" (body: "The link stops working.") · "Remove {name}?" · "Cancel this booking?" · "Block {name}?" (body: "Their mail goes straight to the archive.") | REMOVE · DELETE · DISCARD · KEEP WRITING · KEEP EDITING · CLEAR · STOP SHARING · CANCEL BOOKING · BLOCK |
| X7 | "Keyboard shortcuts" · EVERYWHERE · MAIL · CALENDAR | CHANGE KEYS AND SWIPES |
| X8 | `WELCOME` · "Add your first account." · "Add {provider}" · `STEP 01 // 02` · field labels as in the brief · "Finish signing in in your browser" | LOOK AROUND FIRST · ADD ACCOUNT · CONTINUE IN BROWSER · CANCEL |
| X9 | "Sign in" · "Join the team" | SIGN IN · JOIN |
| X10 | "You're exploring the demo. Nothing here is real." · "Quick note" · "Quick note about {name}" | RESET |
| M1 | Lane titles as in the brief. Tag: NO REPLY YET. Tiles: READ · UNREAD · ARCHIVE · INBOX · SNOOZE · STAR · UNSTAR · REMIND · NEWSLETTERS | — |
| M2 | Chips: ALL · PEOPLE · UPDATES · NEWSLETTERS. "Newsletters" (the bundle row). "New split" · "Edit split" | MARK READ · ARCHIVE ALL · ADD SPLIT · SAVE · DELETE |
| M3 | "Screener" · "3 new senders waiting" · "{Name} is new." · "Let their mail into your inbox?" | LET IN · SCREEN OUT |
| M4 | `MetaList`: FROM · RECEIVED · ATTACHED · MESSAGES · LATEST. Tooltips: Archive · Snooze · Star · Mark unread · More. "Reply to {name}" · "Remote images are blocked." · `NOTES` | LOAD IMAGES · SAVE · QUICK NOTE · NEW NOTE |
| M5 | As in the table. `SUMMARY // 03 POINTS` · `REPLIES // 03` | DONE · REMIND AGAIN · ACCEPT · MAYBE · DECLINE · PROPOSE NEW TIME · PROPOSE · ACCEPT NEW TIME · KEEP ORIGINAL · ADD TO CALENDAR · UNSUBSCRIBE · ARCHIVE · REVIEW · OPEN IN NOTES · OPEN IN TEAM · OPEN CARD · ADD · COPY · SUGGEST REPLIES · TRY AGAIN |
| M6 | `NEW MESSAGE // {ACCOUNT}` · `REPLY // {ACCOUNT}` · `FORWARD // {ACCOUNT}` · "New message" · FROM · TO · CC · SUBJECT · MESSAGE · "Drop to attach" · "Save as template" | SEND · SCHEDULE · SEND NOW INSTEAD · SAVE TEMPLATE |
| M7 | `SEND LATER` · `THEIR TIME` · "Pick date and time…" · "Outbox" · `NOT SENT` · `SCHEDULED` | SCHEDULE · SEND NOW · CHANGE TIME · EDIT · DELETE |
| M8 | `SNOOZE UNTIL` · `REMIND ME IF NO REPLY` · "No reminder" · TIME | SNOOZE · SET REMINDER |
| M9 | "Share with teammates" · "Team" · Tabs: MESSAGES · COMMENTS · REPLY · FILES · "Comment for the team…" · "Write the reply together…" · "Note for the team…" · `ASSIGNED TO` | CREATE LINK · COPY LINK · EMAIL IT · STOP SHARING · OPEN A LINK… · OPEN · USE AS REPLY · LEAVE · REMOVE · SHARE · DOWNLOAD · ASSIGN |
| C1 | Chips: UPCOMING · DAY · WEEK · MONTH. "Coming up" · "Week 46" · `ALL DAY` · "Go to date" · "Hours" · "+2 MORE" | TODAY · MORE |
| C2 | Field labels as in the table. Answers: GOING · MAYBE · NOT GOING · NO REPLY · ORGANIZER | JOIN · MAP · COPY · CALL · OPEN · EDIT · DELETE · RESCHEDULE · CANCEL BOOKING |
| C3 | `NEW EVENT // {CALENDAR}` · `EDIT EVENT // {CALENDAR}` · field labels as in the table · `MORE` | SAVE EVENT · CANCEL · FIND A TIME · ADD VIDEO CALL · ADD · CHANGE |
| C4 | "Add a time, like "fri 3pm"." | — |
| C5 | "Add calendars" · HOLIDAYS · SKY · "Moon phases" · REGION · "Nationwide only" · SET NAME | SAVE SET · DONE |
| C6 | "Tasks" · `PLAN // {NOTE}` · DAY · STARTS · ENDS · CALENDAR | PLAN · PLAN AGAIN · FIND A FREE TIME · OPEN NOTE · SHOW ALL |
| C7 | "Booking links" · LINK · LENGTH · HOURS · DAYS AHEAD · CALENDAR · NOTE · "Weekdays only" · `BOOK // 30 MIN` · FREE TIMES · YOUR DETAILS · NAME · EMAIL · `BOOKED` · "You're booked." · `BOOKING` · WHEN · BOOKED BY · NEW TIMES | NEW LINK · PREVIEW · EDIT · DELETE · ADD LINK · BOOK · COPY LINK · PICK A NEW TIME · MOVE · CANCEL BOOKING |
| C8 | NEXT UP · `NOW` · `IN 25 MIN` · TODAY · TOMORROW | JOIN · NEW EVENT |
| P1 | "People" · "New smart group" · "Edit smart group" | ADD GROUP · SAVE · DELETE |
| P2 | EMAIL · PHONE · BIRTHDAY · NOTE · SAVED IN · ALSO IN · UPCOMING · RECENT MAIL · MET RECENTLY · NOTES | COPY · CALL · OPEN · WRITE · EDIT · SHARE · DELETE · REVIEW |
| P3 | `EDIT CONTACT` · `NEW CONTACT` · NAME · COMPANY · JOB TITLE · EMAILS · PHONE NUMBERS · BIRTHDAY · LABELS · NOTE · SAVED IN | ADD PHOTO · CHANGE PHOTO · ADD EMAIL · ADD PHONE · PASTE A SIGNATURE · FILL IN · SAVE · CANCEL |
| P4 | "Duplicates" · "Keep which card?" | MERGE |
| P5 | "Recently deleted" · "Restore contacts" · `RESTORE TO` · WHAT CHANGES · PUTS BACK · BRINGS BACK · REMOVES | RESTORE |
| N1 | "Notes" · "Archive" · DUE · PINNED · RECENT · Chips: LIST · CARDS · MAP · Tags: DUE · PINNED · LOCKED · SHARED · "Unlinked notes" · "New smart folder" | ADD FOLDER · SAVE · DELETE |
| N2 | `NOTE // EDITED 08:40` · "Title" · `LINKED FROM` · `REMIND ME` · "Link this note" · "No color" · "Shared with you for reading." | TAG · LINK · DONE · UPDATE LINKS |
| N3 | "Sketch" · "Edit sketch" · Pen · Marker · Eraser · Thickness · Undo · Redo · Clear · More room | ADD TO NOTE · SAVE SKETCH |
| N4 | "Scan a document" · `LOOK` · DOCUMENT · GRAYSCALE · COLOR · `IMAGE 02 // 05` · "No description yet" | TAKE A PHOTO · CHOOSE A FILE · RETAKE · NEXT PAGE · ADD TO NOTE · ADD 3 PAGES TO NOTE · COPY |
| N5 | "Lock notes" · PASSPHRASE · AGAIN · HINT · `LOCKED` · "This note is locked." | SET PASSPHRASE · UNLOCK · UNLOCK WITH YOUR IDENTITY |
| N6 | "Share "{title}"" · CAN EDIT · CAN VIEW · LINK · PEOPLE WITH THE LINK · "Open a shared note" | CREATE LINK · COPY LINK · EMAIL IT · STOP SHARING · ADD TO MY NOTES · OPEN IN TEAM |
| N7 | `QUICK NOTE // {NAME}` · "Quick note" · "The first line is the title." · HERE ALREADY | DONE · UNLINK · OPEN |
| T0 | "Settings" · section names as in the table | — |
| T1 | ACCOUNTS · ADD AN ACCOUNT · ADDRESS · PROVIDER · MAIL · CALENDARS AND CONTACTS | MANAGE · SIGN IN · CONNECT · REMOVE ACCOUNT · SIGN OUT |
| T2 to T12 | Group and row names as in each brief | CHANGE · EDIT · NEW · SET UP · TURN ON · IMPORT · EXPORT · TURN ON SYNC · TURN OFF SYNC · CHOOSE A FOLDER… · CHOOSE FILES… · RESET KEYS · ADD KEY · SEND A TEST · CONNECT TO RELAY · ADD SOMEONE · CREATE INVITATION · UPDATE TO {version} · RELOAD · CHECK NOW · COPY COMMAND · SIGN OUT OF THIS GATEWAY · CHECK FOR UPDATES · RESTART TO UPDATE · RELOAD APP · RELEASE NOTES |

---

## 6. Decisions changed and questions for Sean

### 6.1 Recorded decisions this design changes

Each is a proposal until Sean says yes. Every other ADR stands as written.

| # | Decision on record | What changes | Why |
|---|---|---|---|
| DC1 | ADR-0075: Settings has ten sections in a list | The list stays. It grows to 12: **Notes** (the Notes "More" menu's set-up items) and **Appearance**. "Sign out of this gateway" moves from under the list into Gateway | One home for set-up; the theme had no place but a command |
| DC2 | ADR-0025: four swipe slots (short and long, each side), Apple Mail defaults | The four slots become the four drawn tiles (M1). The long-swipe idea goes: a full swipe runs the outer tile. Defaults become read / archive, snooze, star | Sean drew three tiles and one; the stored shape already has four |
| DC3 | ADR-0038: a note's color tints its whole pane (`detailTint`) | The color is a 4 px edge on the card and a mark in lists; the pane is not tinted | One identity color per app; content is the focal point |
| DC4 | ADR-0037 and the baton's sheet rule: Quick Note and the editors use the adaptive sheet (side panel on desktop) | They follow 3.2: a dialog on desktop, a sheet or full screen on a phone | The direction's rule: desktop uses dialogs |
| DC5 | ADR-0036: the sender panel shows as a column by container width | The same idea with one number: a third column when the detail column is at least 960 px | The new detail column is 648 px at 1440, so the old threshold never fires |
| DC6 | ADR-0007 and ADR-0017: "Sending… Undo" and other live states are toasts | Live states move to the status strip and status line (X4). Toasts stay for finished actions | The direction's status model |
| DC7 | ADR-0021 and ADR-0028: calendar sets, Tasks and booking links sit in the calendar's side list | Sets join the calendars group; Tasks and Booking links become places under PLAN | The side list is now the sidebar group; a task list is a place, not a panel |
| DC8 | Baton rules of 2026-10-15: frosted menus; dialog actions as round 40 px icon buttons; bottom sheets with a floating close button | Superseded by the 2026-11-12 direction: solid square menus, form actions in the top row or a footer, the Sheet Header's close | The app spec already flags this (its question 12) |
| DC9 | The lane named "Scheduled" | Renamed "Outbox" and also holds sends that failed (M7) | A failed send has no home today except a toast |
| DC10 | Events, notes and unsaved writing are deleted or dropped at once | They ask first (X6) | None of the three can be undone today |

### 6.2 Questions for Sean

Each has what it is, why it matters, and what is needed from you.

**Q1. Settings on a phone: a list of sections, or your flat page?**
Mobile / 16 draws one page with a few rows from each group. The app has 12 sections. This spec keeps the section list (ADR-0075) and pushes each section as its own screen. Your frame's row style is used inside each section. **Needed:** yes to the section list, or tell me which rows you want on a short first page above it. I recommend the list.

**Q2. Calendar: cards by default, with an "Hours" switch for the time grid?**
You drew Day and Week as stacked cards with no hours. The app's main calendar today is a time grid with press-to-create, travel bands and a second time zone. This spec keeps both: your cards are the default, and one switch turns Day and Week into the grid. **Needed:** yes, or say which should be the default. The other choice is the grid as "Week" and the cards only in Upcoming.

**Q3. An event opened from Week or Month on desktop: a dialog?**
The week needs the full width, so there is no room for a detail column. This spec opens the event in a 640 px dialog, in the same place the new-event dialog opens. Today it opens in a side panel that squeezes the grid. **Needed:** dialog or side panel. I recommend the dialog.

**Q4. Undo send on desktop: in the status line, top right?**
The shared rule for all four apps puts live status in the status line. Undo send lasts 10 seconds, and the top-right corner is far from the Send button. This spec follows the rule and gives it the live color, a countdown and an Undo button. **Needed:** accept that, or keep a toast with Undo near the bottom for this one case. If it tests badly, the toast is a one-line change.

**Q5. Rename "Scheduled" to "Outbox"?**
A message that fails to send shows only as a toast today. This spec gives failed sends a section in the same lane as scheduled mail and calls the lane "Outbox". **Needed:** yes or no. If no, failed sends stay in the banner and toast only.

**Q6. Search: a sidebar item, scope chips, and no search field in each list?**
The frames show no way into search on desktop, and they draw "From" and "Has attachment" chips that the core cannot filter by. This spec adds a "Search" item to the sidebar, uses the chips for scope (All, Mail, Calendar, Contacts, Notes), and removes the small search fields from the Mail, Contacts and Notes lists. **Needed:** yes, or say if you want the in-list fields kept as well.

**Q7. May the stored swipe defaults change?**
To show your four tiles out of the box, the defaults for two slots must change from "Nothing" to snooze and star. That is a constant in the core, not a feature. **Needed:** yes to changing the constant. The other way is for the web app to write the new defaults once per person, which silently edits a setting.

**Q8. Quick add inside the event form?**
Today the calendar has a separate one-line field ("Lunch with Ana tomorrow 1pm"). This spec moves that into the Title field of the new-event form: it reads the sentence, fills the form, and Enter saves. One way to create an event, one fewer field on the calendar. **Needed:** yes, or keep the separate field at the top of Upcoming.

**Q9. Note colors and calendar colors as an edge only?**
Calendars and notes carry real colors. This spec shows them as a 2 px or 4 px edge and a small square, never as a fill, and stops tinting an open note's whole pane. That needs twelve swatch tokens in Unicron (U23). **Needed:** yes, or tell me where you want color to carry more weight.

**Q10. "Star" or "Flag"?**
The frames call the folder "Starred" and the swipe tile "FLAG". The code says "Star" throughout. This spec uses "Star" and the star icon in both places. **Needed:** confirm, or pick "Flag" for both.

**Q11. Mail rows without a face?**
Your rows draw no avatar. This spec follows that and keeps the other facts as small marks: thread count, star, attachment, account, "No reply yet". Photos stay in the open conversation and on the person. **Needed:** confirm.

**Q12. First run as its own two screens?**
Today a new person lands in an empty Mail with one "Add account" button. This spec gives first run a welcome screen (pick a provider, or "Look around first") and a sign-in screen, then drops them in the Inbox while the first sync runs. **Needed:** yes or no.

**Q13. Three small departures from frames.** (a) An "All" row at the top of the Accounts and Contacts groups, so "everything" is a visible choice. (b) No tab marked while Search is open on a phone (Mobile / 04 leaves Mail marked). (c) The phone's quick-create menu gains "Quick note". **Needed:** say if any of these should follow the frame as drawn.

**Q14. The smaller changes to recorded decisions, as a set.**
Section 6.1 lists ten changes. Q1, Q4, Q5, Q7 and Q9 cover five of them. The other five are smaller: Quick Note and the editors as dialogs on desktop (DC4), the sender panel's width rule (DC5), Tasks and Booking links as places (DC7), your 2026-10-15 baton rules marked superseded (DC8), and asking before a delete that cannot be undone (DC10). **Needed:** approve them as a set, or name the ones to leave as they are. I recommend all five.

### 6.3 Where this design departs from the four apps' shared defaults

| Default | Departure | Why |
|---|---|---|
| One primary action per first-run step | The provider step has none; its rows are the actions (X8) | One tap fewer |
| A menu is a sheet on a phone | Quick create stays a menu above the create button | It is drawn that way (States / 03) |
| Desktop shows an item in the detail column | An event opened from Week or Month opens in a dialog (C2, Q3); a contact is edited in the detail column, not a dialog (P3) | The week needs the full width; the contact form is drawn in the pane |
| Live status goes in the status line on desktop | Followed, with a doubt about undo send (Q4) | A 10-second window, far from the Send button |

### 6.4 Wishes: data the designs want and the core does not have

Nothing below is built or faked. Each brief shows the honest version. These would let the drawn version appear.

| # | Wish | Unlocks |
|---|---|---|
| W1 | Unread and total counts per lane, account and section | `INBOX // 012 UNREAD`, the sidebar counts, the "handled since" line |
| W2 | Saved drafts; Bcc; Reply all | The drawn "SAVE DRAFT" and Drafts folder; no "Discard?" question; two things every mail app has |
| W3 | Search over all mail in one call, with "from" and "has attachment" filters; an event search; recent searches | The drawn search chips; one query in place of three |
| W4 | Preferences: undo-send length, week start, week numbers, default alert, "notify for" | The five drawn settings rows that have nothing behind them |
| W5 | A favorite flag on contacts; first and last name as two fields | The drawn Favorites section and the two name fields |
| W6 | Summaries made without asking, as a setting | The drawn "Summaries" switch |
| W7 | Sent, Drafts and Spam as lanes | The drawn folders |
| W8 | Your own answer on each calendar occurrence; the assignee on each mail row | Showing "maybe" and "declined" events differently in the grid; who has what in a shared inbox list |

---

## 7. Build order

_These join the slices in [app-vale.md](app-vale.md#build-plan-slices). Slice numbers are that file's. A letter marks a slice this spec adds. Every slice still runs the checks that file lists (lint, build, the ratchet, screenshots at 390 × 844 and 1440 × 900 in both themes)._

**Before any of them:** the Unicron needs in section 1. U1 to U8, U14 and U29 block almost everything. A slice that needs a part Unicron does not have yet waits for it, or builds only its briefs that do not need it; it does not make a local look-alike.

| Slice | Briefs | Needs | Verified when |
|---|---|---|---|
| 3 Shell | X1, X4, X6, X10; the navigation in section 3; the medium width | U1 to U6, U15, U21, U22 | Every place in 3.5 is reached in the taps listed, at all three widths. One nav item is current on every screen, none on Search except Search. A forced sync, a send and `navigator.onLine = false` each show the strip and the line from X4's table. Team-member mode shows Mail only with no tab bar. Each question in X6 opens with focus on Cancel |
| 4 Mail lists | M1, M2, M3 | U7, U20 | A screenshot of every lane, empty and filled. A row shows count, star, attachment, account and "No reply yet" from demo data. Each of the four swipe tiles follows the setting; a full swipe archives and Undo restores. A split chip filters and its form saves. The Screener lane lets a sender in and screens one out with Undo |
| 5 Reading and writing | M4, M5, M6, M7, M8 | U8 to U12, U16 | A five-message thread, an HTML message with blocked images, an invitation (accept, propose a time), an unsubscribe and a follow-up that is due each render and act. Only one needs-you shows when two apply. The composer sends with chips, Cc, an attachment, a template and a send time; closing a typed message asks. A scheduled message can be sent now, moved, edited and deleted. A forced failure shows the banner, the toast and the Outbox row |
| 5a Team | M9 | U18 | With a local relay: share a conversation, open the link as a guest, comment, write a reply together, use it as the reply, stop sharing. On a debug gateway: assign a conversation and leave a team note. `pnpm --filter notes-relay test` stays green |
| 6 Search | X2, X3, X7 | U1 | Each scope returns demo results; All groups them and "SHOW ALL" switches scope; a result opens and Back keeps the query. `/`, Esc, arrows and Enter work. ⌘K lists every settings section and "Search everything for". `?` lists the person's own keys |
| 7 Calendar | C1 to C5, X5 | U13, U23, U24 | Screenshots of Upcoming, Day, Week and Month with Hours off and on, phone and desktop. An event with a call, guests, travel and another time zone shows every row. Create with quick add in the title; edit one event of a series; delete asks. Hide a calendar; save and apply a set; add a holiday calendar. A due reminder toasts; two missed ones make one toast and a list |
| 7a Calendar places | C6, C7, C8 | U5 | Check off and plan a task. Make a booking link, preview it, book through the public page, move and cancel through the change page. `?mini` renders at 320 px in both themes |
| 8 Contacts | P1 to P5 | U16 | A person with a photo, two emails, two phones, labels, meetings and mail. Edit in the pane with an error; fill from a pasted signature. Make a smart group. Merge a duplicate set; restore it from Recently deleted. Restore contacts shows real counts and Undo works |
| 9 Notes | N1, N2 | U8, U17, U23 | List, cards and map in both themes. A note with every block type; pin, remind, color, tag, link, archive, delete (asks). A rename offers "UPDATE LINKS". A smart folder saves |
| 9a Notes extras | N3 to N7 | U1 | Draw, save and edit a sketch. Scan two pages from files. View images, copy the text read from one. Lock, unlock, lock now, remove the lock. Share by link and open it as a guest. Quick Note from a conversation saves and links |
| 10 Settings | T0 to T12 | U14 | A screenshot of every section at both sizes and themes. Each row changes its real setting and survives a reload. The theme switches the whole app. A key is remapped and a taken key swaps. The swipe preview follows the four settings |
| 12 Outside the shell | X8, X9 | U5 | With no account: the welcome screen, a password provider and the browser sign-in wait state; "Look around first" enters the app. On a gateway: sign in, a wrong password, join with an invitation, an ended invitation |

**Order and owners.** Slice 3 first, as the app spec says. Then the three agents of that file's table keep their folders: mail takes 4, 5, 5a and 6; calendar and contacts take 7, 7a and 8; notes and settings take 9, 9a, 10 and 12. X2 touches all four sections' lists (it removes their search fields), so the mail owner lands it after 8 and 9 have restyled those lists, or agrees the removal with each owner first.

**Each slice's hand-off also lists** what it kept from the inventory (section 2), row by row, so a feature lost by omission is seen at review and not in use.
