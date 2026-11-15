# Vale a2-inbox-filters: the chips row, splits, the newsletter bundle and the Screener lane

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice a2 of the mail-search lane (briefs M2 and M3)._

$SP = `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad`.

## Summary

- **Commit:** `29a249e` "Inbox filters: the chips row, splits, the newsletter bundle and the Screener lane (ADR-0091)". It is on `wt/vale-mail-search` in `/home/user/wt/vale-mail-search`, on top of `b0a59cb` (a1). **Not pushed.**
- **Checks:** `check-mail-search.sh` gave exit 0. That covers typecheck, lint, build:demo, build, relay-test, the ratchet and the lockfile. The log is `$SP/vale-gw2/logs/mail-search/check.txt`. After the check I changed one link in the ADR, and nothing else.
- **Ratchet, read from the source:**
  - className overrides went from **114 to 110**, and the baseline is lowered.
  - style 1, spread 0 and raw buttons 14 did not change.
  - The look-alike estimator found **0**.
- **Pictures:**
  - `-g mail -g search -g shell -g status -g discard -g form-layer -g toast` gave **312 of 312**.
  - `--size medium -g mail-chips` gave 2 of 2.
  - The set is in `$SP/shots/after/vale-mail-search/`.
  - Against `shots/before/vale-foundation`, the only differences are inside the list column (a1's rows, and now the chips) and in the split form.
- **For Sean:** 16 pictures at 2× in `$SP/shots/built/vale/undrawn/`:
  - `mail--inbox-filters`
  - `mail--split-form`
  - `mail--bundle`
  - `mail--screener`

  Each comes at phone and desktop, in graphite and stone.
- **ADR:** `docs/decisions/0091-inbox-filters.md`, with its row in `docs/architecture.md`. It records no DC.

## Built, screen by screen

- **The chips row (M2):** `InboxChips` in `splits.tsx`.
  - It is a `FilterChipGroup type="single" scroll` named "Show".
  - The chips are All, People, Updates, Newsletters, then one chip per split. A split's chip shows its unread count when that is above 0.
  - Two `IconButton`s sit in the action slot: Edit split, shown only while a split is chosen, and New split.
  - It shows on the Inbox only, at every width, and is hidden when there is no account.
- **Summary rows (M1 order).** Both are compact message `ListRow`s, and at most two show.
  - **The Screener pointer.** It shows only while the sidebar does not list the folders (the same test as the page head's switcher), with All chosen and senders waiting. It reads "Screener · 3 new senders waiting", and a tap opens the lane.
  - **The newsletter bundle.** It shows "Newsletters", the thread count, the unread square, the senders and the latest time. A tap picks Newsletters.
    - Its `SwipeRow` trailing tiles are MARK READ (only while something is unread) and ARCHIVE ALL. ARCHIVE ALL is the outer tile and runs on a full swipe, with an UNDO.
    - Both actions are also in the overflow menu. UNDO now refreshes the lists.
- **The desktop count.** The sidebar's Screener item reads "Screener, 3 new senders waiting" (`mail-nav.tsx`).
- **The split form.** It sits in f6's form layer.
  - Overline "New split" or "Edit split", and the name as typed for the title. The line "Mail must match everything you fill in."
  - NAME is a `TextField`.
  - FROM is a `ChipField` with the helper "An address, or a domain with @ in front.". A bad value becomes a critical chip, the field says "Fix or remove the address in red.", and the save is blocked.
  - SUBJECT HAS is a `TextField`.
  - ACCOUNT is a `FieldRow` with CHANGE, which opens an `AdaptiveMenu` radio list. It shows only with two or more accounts.
  - Two `ToggleRow`s.
  - Footer: DELETE as a text button, Cancel, then CREATE SPLIT or SAVE.
  - A save toasts "Created/Saved {name}" and picks the split.
  - DELETE toasts "Deleted {name}". Its UNDO saves the split as it was last saved and picks it again.
- **The Screener lane (M3).**
  - The overline is `SCREENER // 03 WAITING`, a real count. The old paragraph under the title is removed.
  - The toasts are "{Name} can reach your inbox" and "Screened out {name}", the second with the line "Mail already archived stays in Archive". Both have UNDO.
  - The lane is listed while screening is on, while senders wait, or while it is open. When screening is off and nothing waits, it is not listed.
  - Empty, it uses the words from 5.2.
- **States.**
  - With no splits, the four chips and New split show.
  - Updates' empty line is now "No receipts or alerts.".
  - An empty split shows `{NAME} // 00` and "Nothing in this split.".
- **Scenarios** (in `demo-scenarios/mail.ts`):
  - `splits` adds Studio and Travel. Neither keeps its mail out of All.
  - `screener-waiting` adds two more first-time senders. It needs the `?screener` address.
- **Scenes, all asserting:**
  - **Kept names:** `mail-newsletters`, `mail-split-new`, `mail-screener` and `form-layer-split`, with new words.
  - **New:**
    - `mail-chips`: also covers that a split chip filters.
    - `mail-split-edit`: a save and the delete's UNDO.
    - `mail-bundle-menu`: both actions from the overflow on a phone, the tiles, and UNDO.
    - `mail-screener-pointer`
    - `mail-screener-empty`
  - **LET IN** runs on a full swipe in `mail-screener`. Its UNDO and SCREEN OUT's UNDO both work.
  - **SCREEN OUT opens and stops:** checked by a1's `mail-screener-swipe`. Here its tile runs it.

### Self-check, rules.md §12: the Inbox with chips, phone and desktop

This was judged by eye. The density meter was not run.

- **Density:** no hot spots. The two summary rows are compact and quiet. Compose is the one primary.
- **Structure:** the chips are 8 apart. The rows line up with the message rows at x 12/288. All type comes from unicron's roles.
- **Fidelity:** no glass, gradient or shadow.
- **Signal:** the identity color sits only on compose, the chosen nav item and the ALL chip's inverted ink (the chip's own look). No critical color shows outside a bad FROM chip.

### Brief section 2 inventory, Mail (rows 145 and 146)

All of these are kept:

- categories;
- splits and their editor;
- split counts;
- the bundle and both its actions, at every width;
- the Screener lane, its swipes and its decisions, with Undo.

## Left out, and why

- **Category and Inbox counts:** W1.
- **The Screener's NEW SENDER notice and "New split for {domain}":** these belong to a3, which owns the notice slot and the conversation menu. The menu item already opens this form, filled in.
- **The words in the "Make a split" menu item** were not changed (they are a3's).

## Unicron gaps

1. **`FilterChipGroup` has one `action` slot.** Edit split and New split share a plain wrapper div. Screen: mail--inbox-filters.
2. **A `ListRow` menu is a dropdown on a phone, not a sheet.** This is the same gap as a1's. Screen: mail--bundle.
3. **A compact message `ListRow` with no time, used as a pointer, has no trailing chevron or "opens" cue.** Screen: the Screener pointer.

## Questions for Sean

1. Should sentences use plain numbers ("3 new senders waiting", "Archived 2 newsletters") while the overlines and chips use two digits?
2. Should the Screener pointer also show at medium width and with a collapsed sidebar? It does now, wherever the sidebar hides the folder list.
3. Should MARK READ hide while nothing is unread? It does now, so no control does nothing.

## Not verified

- **`pnpm ds:ratchet`:** it did not run. The counts were read from the source.
- **Phone input:** touch was CDP touch in Chromium, not a real phone.
- **The pictures:** I looked at about 10 of the 16 for Sean, and at most of the slice's scenes at 1×.
- **The Account row's menu** (more than one account) was not driven. Only its presence was asserted.
- **Servers:** the harness stops its own, and no server I started is left running.
