# Vale a4-message-carries: needs-you blocks, invitations, unsubscribe, signature, shared links, the sender panel

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice a4 of the mail-search lane (brief M5; no drawn frames)._

$SP = `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad`.

## Summary

- **Commit:** `154a9a9` on `wt/vale-mail-search` in `/home/user/wt/vale-mail-search`, on top of `7c01c3e` (a3). **Not pushed.**
- **Checks:** `$SP/vale-gw2/bin/check-mail-search.sh` exit 0 (typecheck, lint with no warnings, build:demo, build, relay-test, ratchet, lockfile). Log: `$SP/vale-gw2/logs/mail-search/check.txt`.
- **Ratchet, read from the source:** className **97 → 89** (baseline lowered, dsaVersion kept). style 1, spread 0, raw buttons 14 unchanged. Look-alike estimator: 0.
- **ADR:** `docs/decisions/0093-message-carries.md` plus its `docs/architecture.md` row. It records **DC5 as Proposed** and cites **Q9**.
- **Pictures:** the lane run (`-g mail -g search -g shell -g status -g toast`) took **404 of 404**. The slice's list, with medium for `mail-sender`, passed too. Set: `$SP/shots/after/vale-mail-search/`. The `--sean` export took 24 of 24.

## Built, screen by screen

### The notice slot (`conversation-view.tsx`)
- **The order:** the Screener notice first, then a reminder that came due, then the newest unanswered invitation. An invitation counts as unanswered when it is a request, not outdated, and has no status or `needs-action`.
- **At most one `NeedsYou` block.**
  - **NO REPLY YET:** the body "You asked to be reminded {when}.", a solid DONE (archives, then a toast with UNDO) and a text REMIND AGAIN.
  - **INVITATION // SAT 11.14:** the body "{title}, 14:00 – 15:00, {place}", a solid ACCEPT, and two text actions, MAYBE and DECLINE. Pre.2's `secondaryActions` holds two text actions, so Q9's first answer is built.
- **A second waiting thing** becomes a compact `ListRow` under SectionHeader WAITING ON YOU, and the block's title ends `// +1`.
  - The reminder's row has DONE, with REMIND AGAIN in its menu.
  - The invitation's row has RESPOND, a menu of the three answers.
  - Under the Screener notice, everything that waits is a row.

### The invitation (`invite-card.tsx`, `invite-planning.tsx`, new `invite-words.ts`)
Each method gets a SectionHeader and Field Rows, stacked on a phone, with no card.
- **request:** WHEN (with PROPOSE NEW TIME; once sent, "You proposed …" and PROPOSE ANOTHER), WHERE, ORGANIZER `{name} // 3 invited, 1 going`, YOUR CALENDAR (the free line, or the clash with a CLASH Badge in tone warning and "and N more"), CALENDAR with CHANGE, then the call rows (`MeetingPanel`).
- **answered:** adds YOUR ANSWER ("Going // in your calendar") with CHANGE.
- **outdated:** one caption.
- **cancel:** the line, EVENT struck through, WHEN, and REMOVE FROM CALENDAR.
- **reply:** the line, EVENT, WHEN, the guest's note as a quote, and UPDATE YOUR EVENT.
- **counter:** NOW struck through, PROPOSED, the note, YOUR CALENDAR, then ACCEPT NEW TIME and KEEP ORIGINAL. Once answered, a caption takes their place; "This event isn't in your calendar any more." shows when the event is gone.
- **declinecounter:** one line.
- **Toasts** use M5's words. A failed action shows one critical line beside the control that ran it.
- **Propose a new time** (f6's form layer):
  - NEW DATE uses f7's DatePicker behind CHANGE.
  - STARTS and ENDS are time fields.
  - YOUR CALENDAR is worked out for the new time.
  - NOTE TO {ORGANIZER} is optional.
  - An end before the start shows the error "The new time ends before it starts."
  - PROPOSE sends it, with the toast "Asked {name} about Sat 11.14 10:00".
  - The leave guard asks before closing once anything has changed.

### Unsubscribe, signature, shared links
- **Unsubscribe** (`unsubscribe.tsx`) asks with `useConfirm`: "Unsubscribe from {sender}?", a body for each method, UNSUBSCRIBE, and focus on Cancel. Each method has its own toast, and each toast has ARCHIVE. The props are unchanged.
- **The signature offer** is a compact info Banner: "{Name}'s signature has a phone number.", REVIEW (opens the contact form filled in), and dismiss ("Not now").
- **A share link** shows as a Field Row SHARED WITH YOU: the title, "From {name}", and OPEN IN NOTES or OPEN IN TEAM. A team member sees only conversation links.

### The sender panel (`sender-profile.tsx`, new `sender-panel.ts`)
- **Where it stands:** in `AppFrameSidePanel`, through MasterDetail's new optional `side` slot. It is a column when the detail column keeps 960 beside it, and a sheet otherwise (DC5).
  - Desktop 1440 × 900: a sheet. The detail content is 648 wide, which the scene asserts.
  - A 2200-wide window: a column, also asserted.
  - Phone and medium: a sheet.
- **Contents, top to bottom:**
  - Initial Tile L with the photo, the name, the title and company, and the address in mono.
  - Their time: `22:46 there // 3 h behind // Night there // as of …`.
  - WRITE, CALL and MESSAGE (when there is a phone number), and OPEN CARD; or "Not in your contacts." and ADD.
  - MAIL with the count and "Since {month}", then up to five recent conversations as `MessageRow`s.
  - MEETINGS as `OccurrenceCard`s.
  - Linked notes (not for a team member).

## Scenes (all asserting) and scenarios
- **Kept:** `mail-invitation`, `mail-sender` (now desktop, phone and medium), `mail-unsubscribe`.
- **New:**
  - `mail-needs-you`, `mail-needs-you-done` (DONE archives; UNDO brings it back to the Inbox), `mail-needs-you-two` (one block, `// +1`, WAITING ON YOU, RESPOND).
  - `mail-invite-request`, `mail-invite-answered` (all three answer toasts), `mail-invite-counter`, `mail-invite-counter-answered`, `mail-invite-cancel`, `mail-invite-reply`, `mail-invite-kept`, `mail-invite-outdated`.
  - `mail-propose-time`, `mail-propose-time-sent`, `mail-unsubscribe-mail`, `mail-signature-suggestion`, `mail-shared-link`, `mail-sender-column`.
- **New scenarios in `core/demo-scenarios/mail.ts`:**
  - `follow-up-due`
  - `invite-waiting` (use with `follow-up-due`)
  - `invite-states` (use with `/?counter`)

## For Sean (2×, `$SP/shots/built/vale/undrawn/`)
`mail--needs-you`, `mail--invitation-request`, `mail--invitation-counter`, `mail--propose-time`, `mail--unsubscribe`, `mail--sender-panel`, each `__{phone,desktop}__{graphite,stone}`.

## Self-check, rules.md §12 (the invitation and the sender panel, by eye)
- **Density:** the yellow block is the only heavy shape apart from the title. The rows are hairlines with 52 px Field Rows. The panel uses secondary buttons only. **Flaw:** `MeetingPanel`'s JOIN is a solid primary below the invitation, about 380 px from ACCEPT, so the screen has two solids. It goes away at the merge (see "For other lanes").
- **Structure:** text uses unicron roles only, gaps are 8/16/24/32 on the scale, and there are no cards.
- **Fidelity:** no glass, gradient or shadow. The grey invitation card, the pink cancel card, the bordered offers and the centred profile card are all gone.
- **Signal:** identity colour shows only on the sidebar's COMPOSE, the reply send and the form's PROPOSE. Warning shows only on CLASH. Critical shows only in error lines.

## Brief 2.2 inventory rows kept (Mail)
- **"Inside a message":**
  - **Invitations:** answer, calendar choice, propose, counters, cancellations, replies, the call panel. Kept.
  - **Unsubscribe** (all three methods), **signature to contact**, **shared links**, **follow-up due**, **the sender panel** (all its actions, plus recent mail, meetings, local time and linked notes). Kept.
  - **Linked notes, AI summary and replies:** kept as a3 left them.
- **Changed:**
  - The shared-note preview card is no longer drawn; OPEN IN NOTES opens the note.
  - Unsubscribe's toast no longer carries the description "Mail already sent … can take a few days to stop".

## Left out, and why
- **Restoring the reminder after DONE → UNDO.** The core (store.rs and the demo) dismisses a due reminder when its conversation is archived. UNDO un-archives the conversation, but the reminder cannot come back without a core call. That call is a wish for Sean.
- **Add to calendar for an information-only event:** W10, no core call.
- **Medium for Sean:** the harness never exports medium. The medium scene is in `after/`.
- **The FROM value is still a plain `<button>`:** `Button variant="link"` would paint it in identity ink.

## Unicron gaps
1. **`AppFrameSidePanel` as a sheet repeats its name.** The sheet's title ("About Priya Raman") stands above the panel's own name line. The panel needs the name line when it is a column. Ask: a way to know, or hide, the head in sheet form. Screen: mail--sender-panel.
2. **`FieldRow` has no `size` that stacks only on a phone.** Every row reads `useAppFrame().phone` (`useRowSize`). Screen: the invitation.
3. **No struck-through value style in `FieldRowValue`.** I used a plain `<s>`. Screen: mail--invitation-counter (NOW).
4. **No quote part.** A guest's note is a `blockquote` with `rule-l` and `type-body`. Screen: the counter and the reply.
5. **`ListRow` has no error slot.** A failed RESPOND on the waiting row shows in `disabledReason`, which describes the control as "unavailable". Screen: mail--needs-you with two waiting.
6. **(From a3, still open) `MetaItem` has no button value,** so FROM stays a raw button.

## Questions for Sean
1. **Q9:** may the yellow block hold two text actions (MAYBE and DECLINE)? Built as yes; the fallback is one OTHER ANSWERS menu.
2. **DC5 (Q13 set):** should the sender panel be a third column only when the detail column keeps 960 beside it? At 1440 that makes it always a sheet.
3. **EVENT rows:** I added an EVENT row to cancel, reply and counter, because their subjects do not always name the event. Keep them?
4. **DONE then UNDO** cannot restore the reminder (see "Left out"). Keep UNDO, or drop it for a conversation of your own mail only?

## For other lanes and the integrator
- **calendar-contacts (b2):** `MeetingPanel` gains Field Rows and an optional `join` prop at the merge. Please check the invitation in M5 and keep JOIN from being a second solid primary beside ACCEPT; the `join` prop may already do this.
- **Changes in my own lane's hot files:**
  - `components/master-detail.tsx`: an optional `side` prop.
  - `features/mail/index.tsx`: passes `<SenderPanelSlot />`.
- **New files in features/mail:** `invite-words.ts` and `sender-panel.ts`. The lint rule only-export-components needed shared functions and stores out of the `.tsx` files.
- **Read-only imports:** `notes/share-link`, `notes/use-add-shared`, `notes/linked-notes`, `calendar/occurrence-card`, `calendar/meeting-panel` and `calendar/dates`. `SharedNoteCards` is no longer imported from mail.

## Not verified
- `pnpm ds:ratchet` itself: counted by reading, and look-alikes by the estimator.
- **Real core calls:**
  - The real core's iMIP calls: only the demo ran. The cancel and reply apply paths are wrapped in a scenario.
  - Opening a share link: needs a relay, so it was not pressed.
  - CALL and MESSAGE links.
- **Platforms:** screen readers, WebKit/Tauri, and a real phone.
- **Picker and menu paths:**
  - The DatePicker inside the propose form was never picked in a scene.
  - CALENDAR's CHANGE menu was never opened.
- **Pictures:** I looked at about 12 at 1× and two of the Sean set at 2×.
