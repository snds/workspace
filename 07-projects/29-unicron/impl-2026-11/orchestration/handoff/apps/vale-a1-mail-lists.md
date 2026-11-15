# Vale a1-mail-lists: mail lists, rows, triage swipes, the drawn list states

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice a1 of the mail-search lane (brief M1)._

$SP = `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad`.

## Summary

- **Commit:** `b0a59cb` "Mail lists: message rows, swipes on unicron's SwipeRow, the drawn list states (ADR-0090)". It is on `wt/vale-mail-search` in `/home/user/wt/vale-mail-search`, on top of `cf54a80`. **Not pushed.**
- **Checks:** `$SP/vale-gw2/bin/check-mail-search.sh` gave exit 0. That covers typecheck, lint with no warnings, build:demo, build, notes-relay, the ratchet and the lockfile. Logs are in `$SP/vale-gw2/logs/mail-search/`.
- **Ratchet, read from the source:**
  - className overrides went from **117 to 114**. `.dsa/baseline.json` is lowered and dsaVersion is kept.
  - style 1, spread 0 and plain buttons 14 did not change.
  - The estimator found **0** look-alikes.
- **Pictures:**
  - The full run (`pnpm shots`) took 529 of 536 pictures. Seven failed:
    - `status-sync-error` (6) failed because the button's words changed. I fixed the scene.
    - `shell-quick-create-desktop` at medium light (1) failed once ("New note did not open"). It passed on the rerun, and this slice does not touch it.
  - All seven pass on the rerun. After the last changes, `-g mail -g search -g status` gave 224 of 224.
  - `--size medium -g mail-inbox -g mail-sync-error` gave 6 of 6.
  - The set is in `$SP/shots/after/vale-mail-search/`.
- **Against `shots/before/vale-foundation`:**
  - 182 pictures differ and 40 are new.
  - Every difference sits inside the list column: x 276–707 on a desktop, the list on a phone. That is where the rows changed. Screens that show the Inbox behind them (command menu, keys list, quick note, member, missed reminders) differ there too.
  - `search-all` differs only in a result's time format.
- **For Sean:** 52 pictures at 2× in `$SP/shots/built/vale/`:
  - drawn: `mail--inbox`, `mail--inbox-zero`, `mail--sync-error`, `mail--swipe-actions`, `mail--swipe-actions-leading`, `mail--loading`.
  - undrawn: `mail--lane-unread`, `-starred`, `-snoozed`, `-waiting`, `-archive`, `mail--row-menu`, `mail--no-account`.
  - Each comes at phone and desktop, in graphite and stone.
- **ADR:** `docs/decisions/0090-mail-lists.md`, with its row in `docs/architecture.md`. It records **DC2** and **DC11** as proposals and cites Q4, Q7 and Q8.

## Built, screen by screen

### Rows, in every lane (Mobile / 01, Desktop / 01 list column)

- `features/mail/message-row.tsx` is f4's adapter. I added an optional `menu`. It sits on `ListRow layout="message"` and shows:
  - the sender, or "To {name}" for your own mail;
  - the thread's count when it is above 1 (`03`);
  - star and attachment marks (16 px);
  - a NO REPLY YET Badge, on the Inbox only;
  - the account when there are two or more accounts and All is chosen;
  - the unread square;
  - the subject, cut with `TruncatedText`;
  - a preview of two lines.
- There is no face (Q8).
- Times follow the frames (`row-time.ts`):
  - `09:14` for today;
  - `WED` for the past week;
  - `11.04` before that;
  - `FRI 08:00` for a time still to come.
  - Snoozed rows add the `time` icon and Waiting rows add `notification`.
  - Search uses the same row, so its times changed too.
- `VirtualList` now takes a per-row estimate: 120 for a two-line preview, 100 otherwise.
- `components/list-row.tsx` is no longer imported by Mail.

### Row actions

The row menu works from the overflow button (on hover and focus, always on touch), from right-click, and from Shift+F10 or the Menu key. It lists:

1. The swipe slots' actions first (SwipeRow adds them).
2. Then each of these, once:
   - Archive, or Move to Inbox in the Archive lane;
   - Snooze until ▸, which holds the presets and "Pick date and time…" (f7's picker). Focus comes back to the row afterwards.
   - Star or Unstar;
   - Mark read or Mark unread;
   - Remind me in 3 days;
   - Always in Newsletters.

### Swipes (States / 01)

- These run on unicron's `SwipeRow`. `swipe-row.tsx` (`RowSwipe`, `Reveal`) is deleted.
- Slots map to tiles like this:

  | Tile | Slot |
  |---|---|
  | Leading | `right` |
  | Trailing, inner | `rightLong` |
  | Trailing, middle | `leftLong` |
  | Trailing, outer (primary, the full swipe) | `left` |

- A slot set to Nothing shows no tile. A slot that repeats another slot's action shows none either; the outer slot wins.
- Only read, archive, star and snooze are `reversible`, so only they run on a full swipe.
- The Screener keeps its pair:
  - LET IN leads, and a full swipe runs it.
  - SCREEN OUT trails, and a full swipe never runs it.
- The core's defaults stay READ and ARCHIVE (Q4).
- The `swipes-drawn` scenario sets STAR and SNOOZE through `setSwipeActions`.

### Page head

- The overline is `{LANE} // {ACCOUNT}`, with no count. The title is the lane's name, except the Inbox, which shows "Today" and `THU 11.12`.
- The chips row is hidden when there is no account.

### Sync error (Mobile / 07, Desktop / 05)

- The banner reads "{Account} account stopped syncing", then the server's words, then "{Account} mail stops at 08:36."
- Its action is **Sign in** for an OAuth account, through `reauthOAuthAccount`. A failed sign-in shows its words in the banner. Any other account gets **Open accounts**.
- On a desktop:
  - the banner spans both columns;
  - the sidebar row turns critical (from f3);
  - the detail line names the stopped account.

### Inbox zero (Mobile / 06, Desktop / 04)

- The empty Inbox shows `INBOX ZERO // 09:16` and "Nothing left today."
- "Snoozed mail comes back at 8:00 AM tomorrow." shows only when something is snoozed.
- OPEN ARCHIVE is the action.
- On a desktop the detail column lists `SNOOZED // BACK AT FRI 08:00 02` and the snoozed rows. This uses `MasterDetail`'s new optional `idle`.

### Other states

- **Loading:** five skeleton rows, plus the syncing strip or status line (States / 04).
- **Loading more:** three more skeleton rows.
- **A failed read:** `LoadState`.
- **An empty lane:** the words from brief 5.2.
- **No account:** "Add your first account.", with ADD ACCOUNT calling `startFirstRun()`.

### Toasts

Toasts now name the conversation: "Archived Re: Token audit", "Snoozed … until tomorrow".

### Scenes (`scenes/mail.mjs`), all asserting

| Scene | What it checks |
|---|---|
| `mail-inbox` | |
| `mail-row-facts` | count, star, attachment, account, NO REPLY YET, Remind me in 3 days |
| `mail-snoozed` | |
| `mail-sync-error` | |
| `mail-sync-error-sign-in` | |
| `mail-inbox-zero` | |
| `mail-loading` | |
| `mail-no-account` | |
| `mail-swipe-left`, `mail-swipe-right` | the drawn tiles |
| `mail-swipe-checks` | with real touch input: the default tiles; a vertical drag scrolls and opens nothing; a full swipe archives and UNDO brings it back |
| `mail-screener-swipe` | SCREEN OUT never runs on a full swipe |
| `mail-row-menu` | every action, from the button and from Shift+F10 |

- `lane()` now moves the pointer away after picking, so no hover shows in a picture.
- `status-sync-error` in `shell.mjs` now looks for "Open accounts".

### Self-check, rules.md §12 (inbox, phone and desktop)

This was judged by eye; the density meter was not run.

- **Density:** no hot spot. The create button is the one primary, and an open menu or swipe adds only its own layer.
- **Structure:**
  - Rows are 100 and 120 tall, and skeleton rows are 76.
  - Text sits on the 4 px grid, from unicron's parts.
  - The page head and rows line up with the frames: rows start at x 12, the head at 16.
- **Fidelity:** no glass, gradient or shadow.
- **Signal:** the identity color appears only on create, the outer and leading tiles, and the current nav item. Critical is used only on the banner.
- **Differences from the frames, each for a reason:**
  - There is no unread count (W1).
  - The overflow button always shows on touch (decisions §10).
  - The banner text is longer because it carries the server's words.
  - Skeleton hairlines are inset 12 px; Figma draws them full-bleed (gap 3).
  - On a desktop the empty state sits 16 px right of the head (gap 4).

### Inventory rows kept (brief 2.2, Mail)

Every lane and search inside a lane (Search) is kept. So is every row fact. Long lists, paging, and a row that leaves its lane while open (its conversation stays open) are kept. The Screener lane and its swipes are kept. Snooze and remind are kept, and now also live in the row menu. Categories, splits and the bundle are kept as they were (a2).

## Left out, and why

- **The chips, the Screener pointer and the bundle row** are left as they were, still in the old look: that is a2's work.
- **Unread and folder counts** (W1), and **the Sent, Drafts and Spam lanes** (W7), are not in the core.
- **A full-text tooltip on a cut sender:** the sender sits inside the row's main button. ListRow cuts it with an ellipsis, and the full name is in the accessible name.
- **Remind me in 3 days** shows only where the conversation could hold your own message: Sent, a reminder already set, or more than one message. The demo's sent messages mostly lack a Message-ID, so the demo refuses those with its own error toast.
- **Scene and scenario names that differ from the brief:**
  - `mail-inbox-zero` uses a new `inbox-zero` scenario, not `empty-inbox`. `empty-inbox` deletes every message, so Desktop / 04's snoozed list could never show.
  - `mail-sync-error-sign-in` (with the `sync-error-sign-in` scenario) shows SIGN IN.
  - `mail-swipe-right` is exported as `swipe-actions-leading`.
- **"Snooze until ▸"** is the submenu's label, not "Snooze ▸". A SNOOZE swipe slot's item already says "Snooze".

## Unicron gaps

1. **A SwipeRow action has one label for both the tile and the menu.** In the Archive lane the menu reads "Inbox" where the brief says "Move to Inbox". Needed: a separate `menuLabel`. Screen: mail lanes.
2. **ListRow's menu is a dropdown at every width.** Brief 3.2 wants a sheet on a phone (AdaptiveMenu). Screen: `mail--row-menu` on a phone.
3. **`Skeleton variant="row"` has no inset.** Figma draws the bars inset 16 with the rule full-bleed, but an app can only pad the wrapper. Screen: States / 04.
4. **`EmptyState` adds its own 16 px side padding** inside a column whose head is flush. Desktop / 04 and the no-account state sit 16 px right of the head.
5. **A picker cannot anchor on a ListRow menu item.** "Pick date and time…" uses a hidden span at the row's corner as its trigger, then gives focus back to the row by hand.
6. **The ListRow sender has no full-text tooltip** when it is cut (see Left out).

## Questions for Sean

1. **Q4 / DC2.** Should the core's default for the two inner tiles change from Nothing to Star and Snooze? Is the slot move right? With it, "Swipe right, all the way" becomes the inner trailing tile.
2. **Q7.** "Star" in the tile and the menu (the drawn tile says FLAG).
3. **Q8 / DC11.** Rows without faces.
4. **The header for snoozed mail on Desktop / 04** reads `BACK AT FRI 08:00`, where the frame says `BACK AT 08:00`. Should the day be dropped when it is tomorrow?
5. **Row times are clock times as drawn** (Q10 is still open).

## For other lanes and the integrator

- **notes-settings (c8, `features/grammar.tsx`):**
  - The swipe slot labels "Swipe right, all the way" and "Swipe left, all the way" now name the trailing inner and middle tiles, so they need new words.
  - Its help line about thirds no longer matches unicron's thresholds.
  - A verb in `vocabulary.ts` is now `{ icon, label, reversible, onAction }`. `SWIPE_CHOICES` is unchanged, and `PRIMARY` is kept but deprecated.
- **`components/master-detail.tsx`** gained an optional `idle`.
- **`components/virtual-list.tsx`**'s `estimate` now also accepts a function.
- **`app/section-banner.ts`**'s comment still says "Open Accounts". It is a comment only.

## Not verified

- **`pnpm ds:ratchet`** itself did not run. The counts were read from the source, and look-alikes come from the estimator.
- **SIGN IN on a real OAuth account:** only the demo's refusal was driven.
- **Touch** used Chromium's CDP touch input, not a real phone. Haptics, WebKit and Tauri were not tested.
- **Pull to refresh by touch** was not driven. CHECK AGAIN was used instead.
- **"Loading more"** is never reached in the demo: no lane has 200 rows.
- **A failed read (`LoadState`)** was only type-checked.
- **Landscape** was not pictured for these scenes.
- **The pictures:** of the 52 for Sean, I looked at about 20. Of the full set, I looked at about 15. The rest passed their scenes unseen.
- **No server of mine is left running.** The harness stops its own.
