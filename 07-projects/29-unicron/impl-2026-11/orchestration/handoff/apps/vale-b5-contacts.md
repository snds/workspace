# Vale b5-contacts: the contacts list, smart groups, and the person

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice b5 of the calendar-contacts lane. It builds briefs P1 and P2 (Mobile / 11, Mobile / 12, Desktop / 09)._

## Summary

- **Commit:** `efe1173` on `wt/vale-calendar-contacts` (worktree `/home/user/wt/vale-calendar-contacts`), on top of `9a9cde9` (b4). **Not pushed.**
- **Checks:** `check-calendar-contacts.sh` exit 0: typecheck, lint (no warnings), build:demo, build, notes-relay, ratchet, lockfile. Log: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/logs/calendar-contacts/check.txt`.
- **Ratchet, counted by reading:** className **90 → 86**; style 1, spread 0, raw buttons 9 unchanged. `.dsa/baseline.json` lowered. Look-alikes by `lookalikes.cjs`: 0.
- **Pictures:** `-g contacts` 68 of 68, `--size medium -g contacts` 32 of 32, plus `-g mail-sender -g search -g status-sync` 32 of 32 (they use `Activity` and `PersonRow`). All are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-calendar-contacts-b5/`.
- **For Sean:** 30 pictures at 2× in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/`:
  - drawn: `contacts--list` (phone, desktop), `contacts--person` (phone, desktop) and `contacts--list-person` (desktop only: a phone has no list beside the person);
  - undrawn: `contacts--group`, `contacts--smart-group-form`, `contacts--qr`, `contacts--share-menu`, and `contacts--groups-sheet` taken again.
- **ADR:** `docs/decisions/0102-contacts.md` and its row in `docs/architecture.md`. It cites DC11 (recorded by a1) and Q8.

## Files

| File | Change |
|---|---|
| `features/contacts/index.tsx` | Rebuilt the list: head, letter sections, `PersonRow list`, chips inside a smart group, states, the davError banner, the "Pick a contact to see it here." line. It no longer imports `components/list-row.tsx` and has no `md:` switches |
| `features/contacts/person-row.tsx` | Gains the optional props `list`, `book` and `render`. Search's compact row is unchanged |
| `features/contacts/contact-detail.tsx` | Rebuilt the person. `ContactDetailPane({ id, onDeleted })` keeps its props. `Activity` keeps its props and now renders OccurrenceCards and MessageRows. `Action` is unchanged, for the sender panel |
| `features/contacts/share.tsx` | Now `useShareContact`: the three menu rows and the QR dialog (`QrCode`) |
| `features/contacts/smart-groups.tsx` | Rebuilt the form on unicron's fields; DELETE with UNDO |
| `features/contacts/person.tsx` | `PersonAvatar` is now an `InitialTile`, with the same props |
| `features/contacts/contact-format.ts` | New: `contactInitials`, `birthdayLabel`, `fieldLabel` and `scanCard`. They live here so the component files export only components |
| `core/demo-scenarios/contacts.ts` | Four scenarios: `contacts-full`, `contacts-readonly`, `contacts-group` and `contacts-loading` |
| `tools/screenshots/scenes/contacts.mjs` | Fixed the scenes and added the new ones |

## Built, screen by screen

| Screen | What it is | Scenes |
|---|---|---|
| **List** (Mobile / 11, Desktop / 09) | Head `CONTACTS // 08` with the title "People". One `SectionHeader variant="index"` per letter, with its count; it is inset on a phone. Each row has the name; a mono line with the email, else the phone, else the company, then `// Personal`; and the first label at the right. There is no Favorites section and no photo | `contacts` (asserting), `contacts-loading` |
| **A label or a group** | `{NAME} // NN` and the name. A smart group adds single-choice chips: ALL 04, CLAY CLUB 02 and so on | `contacts-group` (asserting), `contacts-groups-sheet` |
| **Smart group form** | Form layer. It has the brief's line, then NAME, labels as a `ChipField` (its helper lists the labels in use), COMPANY, EMAIL DOMAIN with "Subdomains count too.", two `ToggleRow`s and IN TOUCH WITHIN in days. The primary is CREATE GROUP or SAVE. DELETE gives the toast "Deleted {name}" · "Nobody in it was changed" with UNDO, which makes the group again from its rule | `contacts-smart-group` (asserting), `contacts-smart-group-undo` (asserting, desktop and phone) |
| **Person** (Mobile / 12, Desktop / 09) | The head is a 64 tile (with the photo), the name and `Studio // Design systems lead`, and labels as Badges. Field Rows: each email with its label and COPY; each phone with CALL; BIRTHDAY, NOTE, SAVED IN and ALSO IN with OPEN. Then WRITE · EDIT · SHARE · DELETE. Then UPCOMING and MET RECENTLY as event cards, RECENT MAIL as message rows, and the linked notes. On a phone, the top bar has Edit and More, and the bottom row has write mail and Message | `contacts-person` (asserts COPY), `contacts-list-person`, `contacts-photo` (asserts every row) |
| **Duplicates banner** | Compact info banner "2 cards look like this person." REVIEW opens Duplicates | `contacts-duplicates` (asserting) |
| **Share menu, QR** | SHARE opens a menu. The QR code is in a question-size dialog, or a sheet on a phone, on its light square | `contacts-share`, `contacts-qr` (both asserting) |
| **Read-only** | No EDIT or DELETE. Shows a locked caption | `contacts-readonly` (asserting) |
| **Sync error** | "Work contacts didn't sync" with OPEN ACCOUNTS | `contacts-dav-error` (asserting) |
| **Nothing open, gone** | CONTACTS · "Nothing open." · "Pick a contact to see it here."; "That contact is gone." | — |

## Self-check, rules.md §12 (list and person, both grounds; by eye, the density meter was not run)

- **Density:** no hot spots. The heaviest elements are the page title and the index letters, which are headings and so exempt. Rows are 92, Field Rows 52 (64 stacked). Section gaps are 32, inside groups 8 to 16, so the grouping ratio is at least 1:2.
- **Structure:** heights come from the parts. Spacing is 8, 16 and 32. Text uses roles only: title or lead, meta, caption, body.
- **Fidelity:** no glass, gradient or sparkle. The QR is on a light square in both grounds. The demo's portrait is a drawn figure, not a real photo.
- **Signal:** one primary per layer. The sidebar has NEW CONTACT; the phone has the create button and no primary on the person; a form has its own primary. The selected row is primary-soft with the edge. The live color is not used. Each event card's swatch is a 2 px bar.
- **Against the frames:** letter sections replace FAVORITES, and company // title replaces "since 2019" (planned). The button row and the sections below RECENT MAIL are the brief's additions. Section headers use the index variant: a large letter, not the drawn overline.

## Inventory, brief 2.4, row by row

| Row | Kept as |
|---|---|
| Labels, smart groups and their editor, A to Z, source badges | Kept. Labels and groups are in the nav (X1); A to Z as index sections; sources as `// book`; the editor rebuilt (P1). The combined filter (label inside group) is now the chips |
| The person in full, share, delete | Kept. Every field and list is still there; share has the same three ways; delete has UNDO |
| The full contact form, fill from a signature | Unchanged (b6, P3). EDIT and New contact still open it |
| Possible duplicates | Reachable from CLEAN UP and from the person's REVIEW. The list's card is gone |
| Recently deleted, restore | Reachable from CLEAN UP. The list's card is gone |

## Left out, and why

- **Favorites, "since 2019", first and last name:** no data (W5).
- **JOIN on a meeting row in the person:** `CalendarEvent` has no action slot. The card opens the event, which has JOIN.
- **NOTES only when it has rows:** `LinkedNotes` belongs to notes-settings and always shows, with "No notes yet."
- **Message on a desktop:** hidden, as the app spec says. CALL is on each phone row.
- **The member scenario:** a member sees Mail only, so it doesn't apply here.

## Unicron gaps

1. **`QrCode` needs a value, but Vale's core returns a finished SVG.** I encode the core's own vCard export, cut to the fields the core's QR carries (`scanCard`). Ask Unicron for a way to pass an SVG module grid, or ask the core for the short card. Screen: the QR dialog.
2. **`CalendarEvent` has no trailing action** (JOIN). Screen: the person's UPCOMING.
3. **`FieldRowAction` has no "copied" state.** Each app swaps the word itself and adds its own status line for screen readers. Screen: the email rows.
4. **The `SectionHeader variant="index"` letter is large** compared with Figma's overline section header. Fine for the brief; noted for Sean's review.

## Asks for other lanes' files

1. **mail-search, `features/mail/sender-profile.tsx`:** it is the only user of `Action` (four className overrides). Moving it to Field Row actions or plain Buttons frees four, and then `Action` can go. `Activity` now renders unicron rows, and it looks right in the `mail-sender` scene.
2. **mail-search, `app/verticals.ts`:** Contacts' `pick` still says "Pick a person to see them here." The list now passes "Pick a contact to see it here." itself; please align the wording.
3. **notes-settings, `features/notes/linked-notes.tsx`:** in P2, NOTES shows only when it has rows, with QUICK NOTE and NEW NOTE as text actions on a `SectionHeader`. It still uses Item and an h3.
4. The b1, b3 and b4 asks still stand.

## Questions for Sean

1. **Q8:** no photo in list rows, as drawn, even though cards have photos?
2. Should the index letter headers be large, or the drawn overline header?
3. Deleting a smart group without asking (UNDO makes it again) — fine?
4. IN TOUCH WITHIN is now a field you can leave empty, instead of a switch plus a number. Fine?

## Not verified

- `pnpm ds:ratchet` itself: counted by reading, and look-alikes by the estimator.
- Share… (the system share sheet) never shows in headless Chromium. Save as vCard file was not pressed in a scene.
- Scanning the QR code with a real phone.
- Screen readers: names and roles are asserted, but nothing was listened to.
- WebKit, Tauri and real phones.
- I looked at about 25 of the 132 pictures, plus 6 of Sean's.
- I changed no Rust or core code and did not update the workspace baton. The harness starts and stops its own server, so none of mine is left running.
