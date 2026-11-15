# Vale a3-conversation: the conversation, its toolbar and More, HTML, files, the summary and suggested replies

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice a3 of the mail-search lane (brief M4, and M5's AI part; Mobile / 02 and Desktop / 01's detail column)._

$SP = `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad`.

## Summary

- **Commit:** `7c01c3e` "The conversation: meta line and toolbar, rows and rules, the reply field, the summary (ADR-0092)". On `wt/vale-mail-search` in `/home/user/wt/vale-mail-search`, on top of `29a249e` (a2). **Not pushed.**
- **Checks:** `$SP/vale-gw2/bin/check-mail-search.sh` exit 0 (typecheck, lint, build:demo, build, relay-test, ratchet, lockfile). Log: `$SP/vale-gw2/logs/mail-search/check.txt`.
- **Ratchet, read from the source:** className **110 → 97** (baseline lowered, dsaVersion kept). style 1, spread 0, raw buttons 14 unchanged. Look-alike estimator: **0**.
- **ADR:** `docs/decisions/0092-conversation.md` and its `docs/architecture.md` row. Records no DC; cites DC11 (faces in heads), DC5 (a4's sender column) and brief 6.3.

## Built, screen by screen

### The conversation, desktop (Desktop / 01's detail column)

- **Meta line:** `MetaList`. One message: FROM · RECEIVED · ATTACHED (as drawn). A thread: FROM (newest sender not you) · MESSAGES `03` · LATEST · ATTACHED (left out at 0). A conversation of only your own mail shows TO. FROM is a button "About {name}" opening the sender panel (today's `SenderProfile` in an `AdaptiveDialog` review / a sheet on a phone).
- **Toolbar** on the same line, right: `Toolbar` "Conversation", one Tab stop: Archive ("Move to Inbox" in Archive) · Snooze (`ToolbarToggle` pressed, "Unsnooze", while snoozed) · Star ("Unstar" + filled star while starred) · Mark unread · More.
- **Title** `type-title`, then one mono line: the account (2+ accounts) and `REMINDER FRI 09:00 IF NO REPLY`.
- **Notice slot:** the Screener notice (`SectionHeader` NEW SENDER, "Let {name}'s mail into your inbox?", secondary LET IN and SCREEN OUT; SCREEN OUT closes). The existing follow-up-due block is kept there as a `NeedsYou` ("No reply yet", DONE, REMIND AGAIN) so the feature stays reachable; a4 owns its final form and the invitation block.
- **Summary:** `SummaryBlock`, `Summary // 03 points`, the points, footer `Newest N of M messages // {model}` (count part only when partial), caption "It can be wrong. Check what matters.", COPY ("Copied" 2 s) and CLOSE. Loading: the block's skeleton with the agent motion. Error: critical line, TRY AGAIN, OPEN SETTINGS.
- **Messages:** one message = body under the summary, no head (as drawn). A thread = regions "Message from {name}"; read older ones are compact message `ListRow`s with `aria-expanded`; open ones have a head (Initial Tile S with the photo, sender, "to …" caption, mono date and time, `Badge` SENT on yours, UNSUBSCRIBE on the message Reply answers) that closes them again. Rules, no cards. Body `type-body`, max 720.
- **HTML:** same sandbox and CSP; the frame now takes `--type-body-*` and Stone's ink/link from the app root, its `color-scheme` from the app theme, and the inversion follows the app theme (it followed the system's before, and in Graphite the frame was painted white). Blocked images: compact info `Banner` "Remote images are blocked." + LOAD IMAGES.
- **Files:** `FileChip` (type tag or thumbnail, name, size); press = viewer; trailing Save (`IconButton`), busy, then "Saved {file name}".
- **After the messages:** SUGGEST REPLIES (ghost) → `SummaryBlock` `Replies // 03` of compact rows; a pick fills the reply field, sends nothing. Team block slot (existing panels). NOTES (`LinkedNotes`, not for a member).
- **Reply field** pinned at the column foot: `Composer` "Reply to {first name}", `sendKey="mod-enter"`, sent through `queueSend` with `UNDO_SECONDS` (quoted per MailPrefs, the account's signature under the words), leading action Expand → full form with the words. The only Composer on the screen. A failed send: one critical line above it. Typed words are guarded (`useLeaveGuard`; rows, Back and Esc in `index.tsx` go through `leaveThen`).

### The conversation, phone (Mobile / 02)

`TopBar` Back · Archive · More (float buttons, through `usePushedChrome`). More sheet: Star/Unstar, Snooze…/Unsnooze, Mark unread, then the menu. `MetaList` wraps itself. The detail bottom row's fill is the Composer; the sending strip stands above it.

### Medium

The desktop layout in the one pushed column; toolbar and pinned reply field as on a desktop (`mail-conversation`, `mail-reply` at medium).

### More menu (undrawn)

`AdaptiveMenu`: Reply in full · Forward · Remind me if no reply… / Cancel reminder (with your mail in the thread) · Summarize (AI set up) · Share with teammates… (not a member) · About {sender} · Unsubscribe… (when offered) · Quick note about this (not a member) · group {sender}: Always in People/Updates/Newsletters (radio) · New split for {domain} (a2's form filled in) · Screen out sender · Block sender (asks via `useConfirm`: "Block {name}?", "Their mail goes straight to the archive.", BLOCK, focus on Cancel). Snooze and Remind open a menu of times (presets with exact times + "Pick date and time…" in f7's picker).

### Attachment viewer (undrawn)

`AdaptiveDialog size="viewer"` (960), full sheet on a phone: overline `TXT // 60 B`, the name, close; image / PDF / text; one secondary SAVE. Unpreviewable kinds: "No preview for this kind of file." + SAVE (before, they saved at once on press).

### States

Nothing open (MasterDetail, unchanged words); loading (title bar + three lines); gone (`EmptyState` MAIL, "That conversation is gone."); saving a file (busy chip, then the toast).

## Scenes (`tools/screenshots/scenes/mail.mjs`), all asserting

- Kept names: `mail-conversation` (+ medium), `mail-attachments`, `mail-html`, `mail-summary`, `mail-attachment-preview`, `mail-reply` (now: the pinned reply queues a send; strip or status line shows SENDING + UNDO; + medium), `mail-invitation`, `mail-sender`, `mail-snooze-menu`, `mail-snooze-time`, `mail-snoozed`, `mail-unsubscribe`, `mail-share`, `mail-archived-toast`, `toast-placement`.
- New: `mail-conversation-drawn` (desktop) and `mail-conversation-drawn-phone` (the drawn content: one message with files, summarized), `mail-thread-5`, `mail-conversation-loading`, `mail-conversation-gone`, `mail-blocked-images`, `mail-summary-loading`, `mail-summary-error`, `mail-summary-replies`, `mail-reply-expand`, `mail-more-menu`, `mail-more-actions` (every More row works, Block included, desktop and phone), `mail-block-sender` (focus on Cancel), `mail-screener-notice`.
- Helpers in mail.mjs: `reader`, `replyField`, `action`, `more`, `row`, `moreItem`, `snoozeMenu`, `summarize`, `toastsGone`. `conversation()` now moves the pointer away after the press.
- Scenarios in `core/demo-scenarios/mail.ts`: `thread-5`, `ai-on`, `ai-slow`, `ai-fails`, `thread-slow`, `thread-gone`.

## Pictures

- Slice run: 112 of 112 (the brief's `-g` list plus the kept scenes, medium included). Lane run `-g mail -g search -g shell -g status -g toast -g discard -g form-layer -g command`: **372 of 372**. Against `shots/before/vale-foundation`, the non-mail differences sit in the list column (a1/a2's rows), as before. `--sean` export: 20 of 20. Set: `$SP/shots/after/vale-mail-search/`.
- For Sean (`pnpm shots --sean`, 2×), in `$SP/shots/built/vale/`:
  - drawn: `mail--inbox-message__desktop__{graphite,stone}`, `mail--message__phone__{graphite,stone}`
  - undrawn: `mail--thread`, `mail--summary`, `mail--attachment-preview`, `mail--more-menu`, each `__{phone,desktop}__{graphite,stone}`.

## Self-check, rules.md §12 (the message, phone and desktop, both themes; by eye, no density meter)

- **Density:** the message body is the first read; the toolbar is 32 px ghost icons, quiet. No hot spot: the one solid primary is the Composer's send (the sidebar's COMPOSE also stands on a desktop, as Desktop / 01 draws). Star is no longer an inverted square (it was a heavy shape beside the meta line in a first pass).
- **Structure:** stack gaps 24 between blocks, 16 inside a message, rows 44 with rules; text in unicron roles; body 16/24 on the grid; the meta line and title sit at Desktop / 01's y (104, ~160).
- **Fidelity:** no glass, gradient or shadow; the cards and rounded pills are gone.
- **Signal:** the live edge only on the model's blocks; identity colour only on send, the file type tags and the sidebar; critical only in the error lines and Block.
- **Departures from the frames, each for a reason:** the toolbar (6.3), the account line (two accounts), the summary only when asked (ADR-0059), the demo's honest one-point summary for a one-message conversation (the frame draws three), sizes in bytes for the demo's tiny files.

## Brief 2.2 inventory rows kept (Mail)

- Conversations: several messages, HTML mail, blocked images, attachments and preview, every toolbar action (archive, snooze, star, mark unread, remind, cancel reminder, summarize, share, about sender, unsubscribe, sender categories, new split, screen out, block), the sender menu, faces in heads: **kept** (M4).
- The Screener question: **kept**, now the notice (M3).
- Inside a message: invitation card, unsubscribe, signature to contact, shared note links, follow-up due, linked notes, sender panel, AI summary and replies: **kept** (the invitation, signature, shared-note and team parts as they were; a4 and a8 rebuild them).
- Snooze and remind on mail: **kept** (toolbar, More, keys).

## Left out, and why

- **The sender's third column** beside a wide conversation (ADR-0036's container query): a4 builds DC5's column; until then FROM and More › About open the panel as a dialog/sheet at every width. Nothing is unreachable.
- **The invitation block, "Waiting on you", the follow-up block's final words:** a4 (the follow-up is kept as a `NeedsYou` meanwhile).
- **A head line on a one-message conversation** (as drawn): its face and "to …" don't show there. Question 2 below.
- **"New split for {domain}"** shows the domain in full (`studio.example`), not a capitalized name; the split's name in the form is still "Studio".
- **Copy in the summary under headless Chromium:** not asserted (the clipboard may refuse there).
- **Loading images** is never pressed in a scene: the harness forbids off-machine requests.

## Unicron gaps

1. **`AdaptiveMenu` has no submenu**, so Snooze ▸ and Remind me ▸ open a second menu from a hidden anchor; focus does not return to More afterwards. Screen: mail--more-menu (phone and desktop).
2. **`AppFrameInset fill` cannot fill a detail column**: its `min-h-full` resolves against `MasterDetail`'s `min-h-full` wrapper (indefinite), so the reply field could not stand at the foot. The conversation uses a plain `flex-1` column and the phone's 16 px itself. Ask: `fill` as `flex-1` too. Screen: mail--inbox-message.
3. **`MetaItem` has no button value**: FROM is a plain `<button>` (a raw element). Ask: `MetaItem` `onClick`/`action`. Screen: mail--inbox-message.
4. **`ListRow` has no `expanded` prop** for a disclosure row; `mainRender={<span aria-expanded="false" />}` does it. Screen: mail--thread.
5. **`Composer` has no error line** (`disabledReason` is for "off"): the failed-send line is app text above it. Screen: the reply field.
6. **`ToolbarToggle` pressed is inverted ink**, too heavy for Star on the meta line; Star uses a button with the filled glyph. Screen: mail--inbox-message.
7. **`SummaryBlock` actions are ghost buttons with their own inset**, so COPY sits 16 px in from the points. Screen: mail--summary.

## Questions for Sean

1. **Return in the reply field makes a line; ⌘/Ctrl+Return sends.** Right for mail, or Return sends as in a chat?
2. **One-message conversations show no head line** (as drawn), so no face. Fine, or a head on every message?
3. **ATTACHED is left out at 0** for one message too (the frame always has a file). Or show `00`?
4. **A reply in a conversation of only your own mail** goes to whom you wrote (before, Reply addressed yourself). Right?

## For other lanes and the integrator

- `features/mail/unsubscribe.tsx` (a4's, same lane) gained optional `open`, `onOpenChange`, `button`.
- `features/mail/index.tsx` (same lane): row picks, Back and the keys' select go through `leaveThen`.
- `features/mail/use-ai-assist.ts`: `byline` removed (nothing else used it); `useAiAssist` added.
- `conversation-view.tsx` keeps its exports and props (`ConversationView`), used by Mail and Search.

## Not verified

- `pnpm ds:ratchet` itself (counted by reading; look-alikes by the estimator).
- A real core's outbox for the inline reply (demo only); the countdown in real time; ⌘+Return (only the button was pressed in scenes).
- Screen readers; WebKit/Tauri; a real phone keyboard over the bottom-row Composer.
- PDF preview rendering (Chromium headless shows the PDF iframe; not looked at closely).
- The pictures: I looked at about 15 of the slice's at 1× and the Sean set listed above.
