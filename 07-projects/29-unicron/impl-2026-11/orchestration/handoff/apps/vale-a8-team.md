# Vale a8-team: Working mail with other people

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Slice a8 of the mail-search lane (brief M9; no drawn frames)._

$SP = `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad`.

## Summary

- **Commit:** on `wt/vale-mail-search` (`/home/user/wt/vale-mail-search`), `df38349`, on top of `aa765b4` (a7). "Working mail with other people: the Team lane, a shared conversation, the shared inbox (ADR-0097)". **Not pushed.**
- **Checks:** `$SP/vale-gw2/bin/check-mail-search.sh` exit 0: typecheck, lint, build:demo, build, relay-test (`pnpm --filter notes-relay test`), the ratchet and the lockfile proof. Log: `$SP/vale-gw2/logs/mail-search/check.txt`.
- **Ratchet (by reading):** className **82 → 82**, style 1, spread 0, raw buttons 14. Baseline unchanged. The team files had no className on a unicron part to remove; this adds none. Look-alike estimator: **0**.
- **ADR:** `docs/decisions/0097-team.md` and its row in `docs/architecture.md`. No DC recorded or changed by this slice.
- **Pictures:**
  - `-g mail-team -g mail-share -g team`: 48 of 48 in `$SP/shots/after/vale-mail-search/`.
  - Regression run `-g mail -g search -g team`: 452 of 452, exit 0 (`$SP/vale-gw2/logs/mail-search/shots-wide.txt`).
  - `--sean`: 16 of 16 in `$SP/shots/built/vale/undrawn/`: `mail--team-lane`, `mail--team-shared`, `mail--share-form`, `mail--team-owner-copy`, each phone and desktop, graphite and stone.
- **Local relay run:** passed end to end (below). Pictures: `$SP/vale-gw2/a8-e2e/`. Script: `$SP/vale-gw2/a8-relay-e2e.mjs`. Log: `$SP/vale-gw2/logs/mail-search/a8-e2e.txt`.

## Built, screen by screen

Files: `features/team/` (`comment.tsx` new, `here.ts` new, `here-tiles.tsx` new, `link-form.ts` new; `team-view.tsx`, `team-panel.tsx`, `team-files.tsx`, `share-thread-dialog.tsx`, `inbox-team.tsx`, `owner-team-panel.tsx`, `team-sync.ts`, `use-team-doc.ts` rewritten or changed); the team slot and HERE in `features/mail/conversation-view.tsx`; the Team head and overline in `features/mail/index.tsx`; `useSharedInbox` in `core/queries.ts`; scenarios in `core/demo-scenarios/mail.ts`; scenes in `tools/screenshots/scenes/mail.mjs`.

**Share with teammates** (`share-thread-dialog.tsx`): f6's form layer (form 640; whole screen on a phone). Overline = the subject, title "Share with teammates".
- No relay: the brief's line and a secondary OPEN SYNC (`openSyncSetup()`).
- Not shared: the brief's line, the two captions, primary CREATE LINK. A refusal stays in the form as its critical banner.
- Shared: Field Row LINK cut in the middle, COPY LINK ("Copied" 2 s, no toast, `useCopy`); secondary EMAIL IT (the composer, as before); text STOP SHARING → `useConfirm` "Stop sharing?" / "The link stops working." / STOP SHARING, focus on Cancel; toast "Stopped sharing {subject}".
- Captions: "Teammates get the text, not attachments or images." always; "Your relay can read it, as it can read your notes." when unsealed.

**The Team lane** (`team-view.tsx` `TeamList`): `TEAM // NN` (no account), title Team, head action OPEN A LINK… (text button). Inline `ListRow`s: title, "You shared" / "From {name}", Badge STOPPED, the time from `updated`. Selected primary-soft with the edge. Empty: `TEAM // 00`, "Nothing shared.", "Share a conversation from its menu.", OPEN A LINK…. Loading skeleton rows; failed read `LoadState`. No longer imports `components/list-row.tsx`.

**OPEN A LINK…**: a form (overline Team, title "Open a shared conversation"), Text Field LINK, primary OPEN (off until it is a conversation link); a note link says where it opens.

**A shared conversation** (`TeamThreadView`):
- MetaList SHARED BY · STATE (Badge: LIVE in the live tone, CONNECTING, STOPPED) · HERE (Initial Tile S per person, named; only when someone is there).
- Title; desktop Toolbar: Sharing… (owner, shared), Leave (guest), Remove (stopped). Phone: pushed screen, TopBar Back · More (the same actions); no Composer in the bottom row.
- Line tabs MESSAGES · COMMENTS NN · REPLY · FILES; the tab list scrolls sideways on a phone; each tab's field and button after its content.
  - MESSAGES: the shared copy, every message open, read-only, rules not cards.
  - COMMENTS: `CommentRow`s (app-level #58 in `comment.tsx`: Initial Tile S, name, time, text, DELETE on your own); multi-line "Comment for the team…" + secondary ADD COMMENT (⌘/Ctrl+Return too); caption "Comments stay with the team."
  - REPLY: f8's `RichEditor` + `FormatBar`, "Write the reply together…"; the owner's secondary USE AS REPLY opens the composer as a reply on the real conversation; a guest reads who sends it.
  - FILES: `FileChip`s; the owner's SHARE / STOP SHARING with "Shared" or "Only you" after the size; over 10 MB the critical state "Over 10 MB, too big to share" and no action; a guest's DOWNLOAD.
- States: stopped for a guest: compact info Banner "The owner stopped sharing." (body: "What you had stays here as your copy. Only you can see it."), read-only. Removed from the owner's mail: compact info Banner "That conversation isn't in your mail any more." with REMOVE (asks first while the link works).

**The owner's copy in the Inbox and the shared inbox** (conversation-view's team slot): one `SectionHeader` TEAM // NOT SENT after the messages; the shared inbox's side (Field Row ASSIGNED TO, name or Nobody, who assigned it, ASSIGN = `AdaptiveMenu` radios of other members, Me, Nobody; notes as `CommentRow`s, owner deletes any, member their own; "Note for the team…" + ADD NOTE; the caption); then COMMENTS, REPLY, FILES tabs while shared. The pinned reply Composer stays the only one. HERE joins the conversation's MetaList.

**Fix on the way:** `useTeamDoc` asks again once team sync starts (`useTeamSyncStarts` in `team-sync.ts`). Before, a shared conversation opened before the sync started kept its skeleton for good (seen as a flaky picture).

## Brief section 2 inventory row, kept

- **"Shared conversations, the shared inbox — `features/team/*`":** kept. Every action is still there: share (create link, copy, email it, stop), open a link, leave, remove, comment and delete your own, write the reply together, use as reply, share and stop sharing each file, download, assign (members, Me, Nobody), team notes with the owner's delete-any, who is here, the stopped copy and its toast (`TeamSyncRunner`, unchanged).

## Self-check (rules.md §12), the shared conversation, phone and desktop, both themes

- **One primary per screen/layer:** a shared conversation has none in its content (USE AS REPLY and ADD COMMENT are secondary); the desktop sidebar's Compose is the screen's one. The owner's Inbox copy keeps the reply's Send as before. The share form: CREATE LINK only in the not-shared state; the others have none on a desktop.
- **Colour:** identity only on the selected row and tab underline and focus; the live tone only on LIVE. STOPPED is a neutral badge; critical only on the 10 MB chip.
- **Layout:** 4 px grid; 24 between groups in the detail column (as the conversation), 16 in a tab; comment rows 16 above and below a hairline. No cards, no glass, no gradient. No hot spots seen in the 16 pictures I looked at.
- **Type:** title role for the subject, overline for labels and tabs, body for message and comment text, meta for times, caption for the privacy lines.

## Left out, and why

- **LIVE and HERE in the scene pictures:** the demo has no relay to reach, so scenes show CONNECTING and no HERE. Both were seen on the local relay run (`$SP/vale-gw2/a8-e2e/3-guest-reply.png`).
- **The shared inbox's members list in the demo:** `teamMembers()` asks the gateway only, so ASSIGN shows Me and Nobody there. A real gateway lists the members.
- **The phone share form's action is a primary float button** in every state (f6's `FormLayerForm` always draws the top-row action as primary), where M9 says OPEN SYNC and EMAIL IT are secondary. On a desktop they are secondary.
- **A confirmation for Leave:** not asked, as before (a guest can open the link again while it works).

## Unicron gaps

1. **`Comment` (#58)** is app-level here (`CommentRow`); replace when unicron ships it (Warpcore w3-04). Screen: shared conversation, COMMENTS.
2. **`TabsList` has no sideways scroll** at phone width: a plain wrapper scrolls it. Screen: shared conversation on a phone.
3. **`FileChip`'s `action` slot** expects an icon button; SHARE / STOP SHARING are text buttons there and make the chip wider. A toggle state on the chip ("shared") would fit better. Screen: FILES (owner).

## Questions for Sean

- Should the row time in Team be when the share last changed (`updated`, as the brief says) or the newest message's time? Every comment and keystroke in the reply moves it.
- Is "Personal" (the first account's display name) right as your name on comments, as ADR-0060 has it? A person who never set a name shows as their account's label.
- Should Leave ask first?

## For other lanes and the integrator

- `features/team/use-open-team-link.ts` unchanged (notes-settings imports it).
- `core/queries.ts` `useSharedInbox()` is now true for a team member as well. Only Mail reads it.
- New scenarios: `team-shared`, `team-removed` (after team-shared), `shared-inbox` (after `member`). `team-shared` sets a demo notes relay through `setNotesRelay` (stored in the context's localStorage).
- `features/mail/index.tsx` shows Team's head action and `TEAM // NN`.

## Local notes relay run (steps and results)

`node $SP/vale-gw2/a8-relay-e2e.mjs /home/user/wt/vale-mail-search 47811 47812 $SP/vale-gw2/a8-e2e` (ports checked free first). It starts `tools/notes-relay/server.mjs` with a fresh data folder under $SP, serves this checkout's `apps/web/dist` on 127.0.0.1:47812, and drives two Chromium contexts. Both servers were stopped by the script; no `node server.mjs` is left running.
1. Owner (relay set): Token audit → More → Share with teammates… → CREATE LINK. ok.
2. Guest (second context, no relay): Team → OPEN A LINK… → paste → OPEN. ok: STATE LIVE, three messages.
3. Guest: COMMENTS → "I can review the sheet on Thursday." → ADD COMMENT. Owner's copy shows COMMENTS 01 and the text. ok.
4. Owner's MetaList HERE shows the guest. ok.
5. Guest types in REPLY; the text reaches the owner's REPLY. ok.
6. Owner: USE AS REPLY → the composer holds the team's reply. ok.
7. Owner: Shared with teammates… → STOP SHARING → STOP SHARING. Guest: "The owner stopped sharing.", no comment field. ok (the relay logged "this isn't shared any more").

## Not verified

- **The shared inbox on a debug gateway:** not built (no Rust build here). Shown through the demo scenarios `member` + `shared-inbox` only. The owner deleting another person's note was not exercised on a gateway; the demo's `removeThreadComment` enforces the same rule.
- Sealed (end-to-end encrypted) links on the relay run: the relay ran without a key.
- Medium width (768): not shot for this slice.
- Screen readers; WebKit/Tauri; real touch.
- About 16 of the 48 pictures looked at; the rest passed their asserting scenes unseen.
