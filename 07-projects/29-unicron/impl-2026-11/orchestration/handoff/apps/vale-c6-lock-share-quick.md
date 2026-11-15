# Vale c6: locked notes, sharing a note, Quick Note (briefs N5, N6, N7)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane notes-settings, worktree `/home/user/wt/vale-notes-settings`, branch `wt/vale-notes-settings`. Not pushed._

## Summary

- **Commit:** `720e772` "Locked notes, sharing a note and Quick Note on unicron (ADR-0109)", on top of `e77ebe6`.
- **Checks:** `check-notes-settings.sh` exit 0: typecheck, lint (no warnings), build:demo, build, notes-relay tests, ratchet, lockfile.
- **Ratchet, counted by reading:** className **87 → 80**, style 0, spread 0, plain buttons 11. `.dsa/baseline.json` lowered in the commit. Look-alike estimator: **0**.
- **Scenes:** the slice's groups pass 50 of 50 at phone and desktop, plus 24 of 24 at medium. The wider run (`-g notes -g shell -g search -g status -g command`) passes 322 of 322.
- **Real relay test:** passed. The steps are below.
- **Pictures for Sean** are 24 files at 2× in `$SP/shots/built/vale/undrawn/`, and I looked at them. Each screen comes at phone and desktop, in graphite and stone:
  - `notes--lock-form`
  - `notes--locked`
  - `notes--share` (not shared yet)
  - `notes--share-link` (shared)
  - `notes--open-shared`
  - `notes--quick-note`

## Built, screen by screen

### Lock notes (first lock)

- **Layer:** the form layer (`FormLayer`). It is 640 wide on a desktop and fills the screen on a phone.
- **Header:** overline LOCKED NOTES, title "Lock notes".
- **Line:** "One passphrase opens every locked note, on all your devices."
- **Warning:** a compact warning `Banner`: "Forget it and locked notes can't be opened. Nobody can reset it."
- **Fields** (`TextField`s):
  - PASSPHRASE, with the helper "At least 6 characters."
  - AGAIN, with the error "Doesn't match yet." while the two differ.
  - HINT (OPTIONAL), with the helper "Shown on request, to anyone who opens a locked note."
- **Primary:** SET PASSPHRASE. It stays disabled until the two passphrases match.
- **Leaving:** closing with typed text asks "Discard changes?".
- **Errors:** a failed save shows the core's words in the form's banner.
- **Unlock notes:** when a lock is already set but notes are locked, the same layer asks for the passphrase instead. It has UNLOCK, plus UNLOCK WITH YOUR IDENTITY at the footer's start.

### A locked note

- **Where:** it stays in the note's own space, under its top line, which ends `// LOCKED`. The toolbar stays: Pin, Remind, Color and More.
- **Title:** at the note's own size (48 on a desktop, 32 on a phone), 4 px under the overline. Then "This note is locked."
- **PASSPHRASE field:**
  - SHOW HINT is a text button inside the field, shown only when a hint exists.
  - Pressing it shows "Hint: …" as the field's helper.
  - A wrong passphrase shows the field error "That isn't the passphrase."
- **Buttons:** a primary UNLOCK, and a secondary UNLOCK WITH YOUR IDENTITY when the device holds the identity.
- **Width:** the column is 432, the focus width.

### Lock now and Remove lock

- **Lock now:**
  - Desktop: a toolbar button, shown while locked notes are open. It is no longer in the desktop More menu.
  - Phone: still in the More sheet.
- **Remove lock:** it asks through `useConfirm`: "Remove the lock?", then "The note's text is no longer sealed.", with REMOVE. Focus starts on Cancel.
- **Toast:** "Removed the lock from {title}". It used to say "note" for a locked note; `nameNow` now falls back to the summary's title.

### Share "{title}"

The layer is an `AdaptiveDialog` at form size: 640 on a desktop, a sheet on a phone. It has three states:

1. **No relay:** "Sharing works through your notes relay, the same one that syncs your devices." A secondary OPEN SYNC closes the form and calls `openSyncSetup()`.
2. **Not shared:**
   - two `RadioRow`s in the group "People with the link": CAN EDIT and CAN VIEW, each with its sentence;
   - CANCEL, and the primary CREATE LINK.
3. **Shared:**
   - `FieldRow` LINK, cut in the middle, with COPY LINK. It shows "Copied" for 2 s and raises no toast.
   - `FieldRow` PEOPLE WITH THE LINK, with CHANGE, which opens a menu (a sheet on a phone). The change saves silently and goes back if it fails.
   - a secondary EMAIL IT, which opens the composer.
   - a text STOP SHARING, which asks "Stop sharing?" with "The link stops working.", then toasts "Stopped sharing {title}".

**Captions** in the last two states:
- Always: "Images in the note stay with you."
- When there is no key: "Your relay can read shared notes, as it can read the rest."

### Open a shared note

- **Layer:** the form layer, overline SHARED NOTES.
- **LINK field:** its error is "That isn't a shared-note link."
- **What the link opens:** shown as `FieldRow`s: NOTE (or CONVERSATION), FROM and YOU CAN.
- **Primary:** ADD TO MY NOTES, or OPEN IN TEAM for a conversation's link.
- **Toast:** "Added {title} to your notes".

### A guest's note

- **Overline:** it ends `// SHARED // YOU CAN EDIT` or `// YOU CAN READ`. The `notes-guest` scene asserts this, along with a menu that holds Keep as my own note and no Share or Lock.
- **When the owner stops sharing:** the toast "{Owner} stopped sharing {title}", with "It's your own note now" (in `sync-runner.tsx`).

### Quick Note

- **Layer:** an `AdaptiveDialog` at form size (640), a sheet on a phone.
- **Header:**
  - the overline `QUICK NOTE // {what is open}`, with a text button UNLINK beside it. Once unlinked it reads LINK, and focus goes back to the words.
  - the title "Quick note", and close.
- **Text:** free text with no box, in the body role. The placeholder is "The first line is the title."
- **HERE ALREADY:** every note linked to what is open, as `NoteRow`s.
- **Saving:** one primary, DONE. Esc, close and a press outside save too. ⌘/Ctrl+Enter saves and closes.
- **Toast:** "Saved to Notes", with OPEN.
- **Team members:** ⌥N now does nothing for a team member.

### Scenarios and scenes

- **Scenarios:** `notes-locked`, `notes-relay` and `notes-guest`, all in `core/demo-scenarios/notes.ts`.
- **Scenes with kept names:** `notes-lock`, `notes-share` and `notes-quick-note`.
- **New picture scenes:** `notes-unlock`, `notes-share-shared`, `notes-open-shared` and `notes-guest`.
- **New asserting scenes:**
  - `notes-lock-form`: passphrases that differ, setting the passphrase, the toast and overline, and Lock now.
  - `notes-unlock-hint`: the hint shown only on request, the wrong-passphrase words, and unlocking.
  - `notes-lock-remove`: the question with focus on Cancel, Cancel keeping the lock, REMOVE, and the toast.
  - `notes-share-link`: creating a view link, Copied with no toast, CHANGE, and STOP SHARING asking with focus on Cancel, then its toast.
  - `notes-share-no-relay`: OPEN SYNC.
  - `notes-open-shared-wrong`: the error, and OPEN IN TEAM for a conversation's link.
  - `notes-quick-note-close`: UNLINK, and Esc saving without a link.
- **Quick Note from a conversation** is asserted in `notes-quick-note`: it saves, links, shows the toast with OPEN, then lists the note under HERE ALREADY.

## Real notes relay test (two browser contexts)

1. Find a free port. This machine has no `ss`, so I used `/dev/tcp` and `/proc/net/tcp`. I used 47613.
2. Start the relay on a new data folder with `NOTES_RELAY_TOKEN=<random> NOTES_RELAY_PORT=47613 NOTES_RELAY_DATA=$SP/c6dbg/relay-data node server.mjs`, run in `tools/notes-relay`.
3. Build the worktree's `apps/web/dist` and serve it on port 0. The driver is `$SP/c6dbg/e2e.mjs`.
4. **Owner context:** `localStorage["vale.demo.relay"] = {url: "ws://127.0.0.1:47613", token}`. Open Cabin packing list, then Share…, then CREATE LINK, and read the LINK row.
5. **Guest context** (a fresh profile, no relay): Notes, then Open a shared note…, then paste the link. The guest sees NOTE Cabin packing list, FROM Personal and YOU CAN Edit. ADD TO MY NOTES shows the toast "Added Cabin packing list to your notes", and the overline reads `… // Shared // You can edit`.
6. The guest types a new line, "Headlamps from the guest". Within 3 s it shows in the owner's note.
7. The owner opens Sharing… and presses STOP SHARING, then answers the question. The owner sees "Stopped sharing Cabin packing list". The guest sees "Personal stopped sharing Cabin packing list" with "It's your own note now". The relay log shows "this isn't shared any more".
8. **Result:** E2E PASS. I stopped the relay I started, and the debug servers ran on port 0 and closed themselves. Nothing of mine is left running.

## Brief section 2.5 inventory, kept row by row

- **Locked notes (`lock.tsx`):** all kept:
  - setting the passphrase, with a hint;
  - unlocking with the passphrase, or with the identity;
  - the hint on request;
  - Lock note, Lock now, and the core's 10-minute idle lock;
  - Remove lock, which now asks;
  - the "Locked" marks in rows (c2) and the locked image placeholders (c5).
- **Sharing and opening a shared note (`share-dialog.tsx`, `sync-runner.tsx`):** all kept:
  - CAN EDIT and CAN VIEW, and changing the mode afterwards;
  - create, copy and email the link; stop sharing;
  - the way to set up sync;
  - the privacy captions;
  - opening a link, its preview, adding it, and opening a conversation's link in Team;
  - Keep as my own note, and the owner-stopped toast.
  - `SharedPreview`, used by mail's shared-note card, is unchanged.
- **Quick Note (`quick-note.tsx`):** all kept:
  - ⌥N, quick create, ⌘K, and the Quick note button in a conversation, event or person;
  - linking to what is open, and unlinking;
  - notes already here, now every one instead of the first three;
  - saving on close, dropping an empty note, ⌘Enter, and the toast with OPEN.
- **Gone, on purpose:**
  - The "⌥N anywhere" hint in the old header. The keys list (X7) carries it.
  - The toast wording "Saved to Notes, linked to X". The brief's toast is "Saved to Notes".
  - The toast after changing a link's mode. Settings save silently (decisions §5).

## rules.md §12 self-check: the share form, both themes (by eye; the density meter was not run)

- **Density:** no hot spot.
  - Not shared: the two radio rows are the content and read first. CREATE LINK is the single primary, which is exempt.
  - Shared: the LINK value is the heaviest mono line. There is no primary.
  - Groups are 16 apart inside, and 24 or 32 between the rows, the captions and the footer.
- **Structure:**
  - Every text uses a role: overline, lead title, ui label, caption, mono value, button.
  - Rows are the components' own heights (52, and 64 stacked on a phone).
  - Spacing is on the 4 px scale.
- **Aesthetic:** square controls and hairline rules. No glass, gradient, shadow or pill.
- **Signal:**
  - There is one primary at most per layer, so the identity color shows only on CREATE LINK.
  - STOP SHARING is a text button. Its question uses the critical yes.
  - No color carries meaning alone.

The other screens (lock form, locked note, open a shared note, Quick Note) pass the same checks. Each has one primary at most. The warning banner carries its icon and its words.

## Left out, and why

- **⌘K "Open a shared note…".** The command menu is mail-search's file (see requests below). It is still reachable from Notes' folders at every width.
- **A separate LOCKED overline in the locked note's panel.** The note's top line already ends `// LOCKED`, so a second overline would repeat it.
- **A primary in the shared state of Share.** Nothing is left to confirm there, so EMAIL IT stays secondary.
- **The idle lock's timing** stays in the core and is unchanged.

## Unicron gaps

1. **No action slot beside a dialog's overline** (screen: Quick Note, UNLINK). Vale puts a flex span holding a `Button` inside `DialogOverline` / `SheetOverline`, which is a `<p>`.
2. **No start slot in `AdaptiveDialog`'s footer** (screen: Share, shared state, STOP SHARING). It sits in a plain `mr-auto` span. On a phone the sheet footer shares the width, which works.
3. **`FieldRowValue` has no pending state** while a value is worked out (screen: Share, LINK). It shows "…" for a moment.
4. **A `ListRow` under a `SectionHeader` in a dialog** keeps its own 16 px side padding, so the row's text sits in from the header's rule (screen: Quick Note, HERE ALREADY).
5. **The form layer's phone primary is icon-only** (f6). ADD TO MY NOTES shows as a "+" and SET PASSPHRASE as a lock glyph. An extended `FloatButton` with the word would read better. This is the same question as decisions §10.

## Requests to other owners

- **mail-search (`features/command-palette.tsx`):** please add a row "Open a shared note…" that calls `openSharedNote()` from `features/notes/open-shared-note.ts`, hidden for a team member. Brief N6 asks for it in ⌘K. Please also confirm that the palette's "Quick note" row is hidden for a team member (brief N7).

## Questions for Sean

1. Is it right that the shared state of Share has no primary, with EMAIL IT secondary and STOP SHARING as text?
2. Should a locked note show the note's own top line (`… // LOCKED`) and the title at full size, as built, or a separate centred LOCKED panel?
3. UNLINK turns into LINK, so a note can be linked again. Keep that?
4. Should Quick Note list every note under HERE ALREADY, or cap them as before (three)?
5. The lock form adds a privacy helper under HINT: "Shown on request, to anyone who opens a locked note." Keep it?
6. DC4 (recorded by f6) applies here too: Quick Note is now a 640 dialog on a desktop, not a side sheet.

## Not verified

- **Unlock with your identity** on a real device. Only the demo has run it.
- **The 10-minute idle lock.**
- **iOS keyboard insets** on the phone forms.
- **Screen readers.** The names and roles are asserted by scenes, but I did not listen to them.
- **`pnpm ds:ratchet` itself.** I counted by reading, and look-alikes come only from the estimator.
- **The mail scenes.** I did not re-run them. This slice touches no mail file, and the conversation's Quick note button is unchanged.
- **The `notes-relay` scenario** uses `ws://localhost:1`. The status line therefore reads CONNECTING in the share pictures, and the link shows `http://localhost:1/share#…`.
