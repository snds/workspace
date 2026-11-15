# Warpcore B6: the Chats list, and lane B's pictures for Sean

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane B, slice B6 (the lane's last), on Unicron 1.0.0-pre.2. Worktree `/home/user/wt/warpcore-chat`, branch `wt/warpcore-chat`, port 5391 (artifact host 5392). For the integrator and Sean._

## Summary

- **Built.** U-06 in full: the 270 px Chats column of chat workspace 01 and Desktop 07 (B1 owns those frames), the pushed `/chats` screen on a phone and at medium width, View options, Rename, Project, Delete, swipes, every state. `docs/help/chat-workspace.md` is new.
- **Commit:** `667d0a2` on `wt/warpcore-chat`, on top of B5's `3ab53ae`. **Not pushed.**
- **Pictures for Sean:** 150 at 2x (`SHOTS_SEAN_OUT=/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore pnpm shots --sean -g chat--`), in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore/drawn/` and `undrawn/`: every lane-B scene that is final and not after-merge, phone and desktop, graphite and stone. The four `__short__` files that run made were removed from Sean's folder (the integrator sends the one short picture).
  - U-06, undrawn: `chat--chats-column` (desktop), `chat--chats-phone`, `chat--chats-swipe` (phone), `chat--chats-view-options`, `chat--chats-rename`, `chat--chats-project`, `chat--chats-delete`, `chat--chats-empty` (phone and desktop).
  - Drawn desktop: `chat--conversation`, `chat--new`, `chat--new-typing`, `chat--model-picker`, `chat--panel-envs`, `chat--rail`, `chat--focus`, `chat--beside-page`, `chat--artifact`. Drawn phone retaken: `chat--conversation`, `chat--new`, `chat--new-typing`, `chat--model-picker`, `chat--context-strip`, `chat--context-files`, `chat--envs-sheet`, `chat--artifact`, `chat--artifact-full-screen`.
  - Undrawn B1–B5 states, phone and desktop: panel tasks/files/artifacts empty and filled, pages, reply writing and failed, not found, earlier, markdown, new work/trigger, model picker new, composer waiting, no model (owner and viewer), HTML cards, beside gone/maximized/writing, Chat sheet.
  - Not sent: `chat--panel-artifacts` (desktop CW02) and `chat--context-artifacts` (phone M2): their Diffs section is a task waiting on review, so the shell's block or strip shows; now after-merge. B4 sent the phone one earlier; that older file is still in `drawn/` and is superseded.

## Built, screen by screen

### Desktop column (`chat/conversation-list.tsx`, placement `column`)
- **Head:** `Chats // 09` (an `h2` overline; `100+` at the server's cap of 100) with `FloatButton` M **View options** (`filter`, a square `mark` and ", filtered" in its name while a filter is on) and **Hide chats** (`chat`, as drawn).
- **Filter line** while a filter is on: `type-meta` `Archived // Work // Lockdown`, then text **Clear**. When nothing matches, the empty state's Clear is the only one.
- **Sections:** `SectionHeader` with its count; Pinned first, then by date, project or none, from `arrange()`. Each section is a `group` with its label; the list is a `nav` named **Chats**.
- **Rows:** F4's `ChatRow`, unchanged in look.
- **Foot at the cap:** "Showing the newest 100. Search finds older ones."
- **A failed action:** one critical line under the head, in the server's words (`wordsFor`, offline words too).
- **Gone:** the New conversation button (the top bar's New chat does it) and the list's own search (Search, F5).
- **Kept for now:** who's signed in, at the column's foot (`type-meta`). U-06 moves it to Settings, but lane C's Settings shows it only on its own page in this worktree, and the foundation's `shell.test.tsx` ("says who's signed in") looks for it on the chat screen. The integrator removes it once Settings carries it and that test moves.

### Phone and medium `/chats` (placement `screen`)
- The phone's list is now the pushed `/chats` screen (was a left sheet). `panel-state.tsx` gives compact width the `pushed` mode; a short screen and a book-pose fold keep the sheet. A new `ListPanel.phoneHead` keeps the phone's chat head (Chat menu) on a phone now that its mode is no longer `sheet`.
- **Phone:** F6's `DetailChrome`: back, View options (L) at the top; **Search** (to `/search?in=chats`, its Chats chip chosen) and the primary **New chat** in the bottom row. `AppFramePageHead` "Chats" with the count beside it, and **Check again** (text button, `loading` while it works) in its actions. Pull to refresh runs the same (`useSectionRefresh`, `AppFrameColumn onRefresh`).
- **Medium:** the reading column, the top bar's Back, Search and New chat; View options in the head.

### View options (`list-view-menu.tsx`)
`AdaptiveMenu` (a menu on desktop, a full-height sheet on a phone): **Sort by** Recent, Name; **Group by** Date, Project, None; **Show** Everything, Personal, Work (Work once a work chat exists); **Project** All projects, then each (once one exists); **Archived only**. Stored in `warpcore.listView` as before. Picking a row closes it (Unicron's menu).

### Layers (`list-dialogs.tsx`)
- **Rename** (`AdaptiveDialog question`): "Rename chat", `TextField` Name (200, filled in and selected). Save is off while empty, focusable, with "A name is needed." tied by `aria-describedby`.
- **Project** (`question`): helper "Type a new one, or leave it empty for none.", `TextField` Project (100), then the four most recent other projects as a single-choice `FilterChipGroup` "Your projects"; a chip fills the field.
- Both: Cancel discards; Escape, a press outside or Back with changed text asks **Discard changes?** (`ConfirmDialog`: Discard, Keep editing). A failed save keeps the layer, with a compact critical Banner in the server's words.
- **Delete** (`ConfirmDialog`, destructive, focus on Cancel): "Delete this chat?", "OPAQUE login, all its messages, and its 1 canvas and 1 note will be gone for good. Archive keeps it out of the way instead." Counts from `GET /api/sessions/<id>/docs`. A failed delete stays open with its `error` line.
- Signatures kept for Search's `chat-actions.tsx` and the Envs tab. The delete function is now `DeleteQuestion`, exported as `DeleteDialog` too (a thin wrapper named `…Dialog` counted as a look-alike).

### Swipes (touch screens; `chat-row.tsx` host `swipe`)
- `ChatRowHost` gains an optional `swipe(session)`; with it `ChatRow` wraps its `ListRow` in Unicron's `SwipeRow`. The list passes it only on a coarse pointer.
- **Left:** **More** (neutral, `overflow-menu--horizontal`) then **Archive** (primary, `reversible`: a full swipe archives, Undo restores); **Unarchive** in the archived view. **Right:** **Pin** or **Unpin** (neutral, reversible), starting 24 px clear of the edge (Unicron's rule). **Delete is never on a swipe.**
- **More** opens the row's whole menu as a sheet (`AdaptiveMenu presentation="sheet"`, overline Chat, the chat's title).
- `SwipeRow` lists each swipe action in the row's menu itself, so on touch the row's own menu holds only Rename, Project and Delete (no duplicates). The ⋯ menu on touch reads: Pin, More, Archive, Rename, Project, Delete. See Unicron gap 1.

### States
| State | Shows |
|---|---|
| No chats | `EmptyState` "No chats yet." / "Your chats will be listed here." No action. The head says `Chats // 00` (not repeated in the empty state). |
| Filters match nothing | "Nothing here with these options.", **Clear** |
| Archived view loading | three `Skeleton` rows, `status` "Loading chats" |
| Archived read failed, nothing to show | `EmptyState tone="critical"` overline Archived, **Try again** |
| Check again failed, list kept | compact critical `Banner` "Chats couldn't be checked." with **Try again** |
| A failed action | the critical line under the head |
| The open chat archived | moves to a new chat; Undo reopens it (unchanged behaviour, tested) |
| Loading or failed app | the shell's focus frame (F7), unchanged |

### Other lane-B changes
- `conversation-state.tsx`: `refreshSessions()` (throws on failure) for Check again.
- `title.ts`: `UNTITLED_CHAT = "Untitled chat"` for lane B's screens (rows, heads, sheets, sort). `UNTITLED` keeps "Untitled conversation" because tests in other lanes' and the foundation's files name it (see "For the integrator").
- `list-view.ts`: `CHATS_CAP`, `filterWords`, `cleared`, `recentProjects`.

## Left out, and why
1. **The drawn "Claude Code" / `SEA-51` on rows:** no alias or task id on a session (brief).
2. **The row menu button's name stays "Conversation actions".** Renaming it to "Chat actions" changes two or more locators in foundation-owned tests (search 2, routes 1, notices 1); left to the integrator (below).
3. **The complementary's name stays "Conversation list"** (foundation `shell.test.tsx` names it four times). Integrator's call.
4. **Medium Check again:** the brief puts it on the phone only.

## Unicron gaps
1. **`SwipeRow` puts every swipe action in the row's menu, More included.** There's no way to keep a gesture-only tile out of the menu, so the touch menu reads "Pin, More, Archive, …", and More opens a sheet with the same actions. Ask: `inMenu: false` on a `SwipeRowAction`. Screen: the phone Chats screen.
2. **`AdaptiveMenu` needs a trigger to open as a sheet from code.** More passes a hidden `<button>`; focus is put back on the row by hand on close. Ask: a triggerless controlled form (or `finalFocus`). Screen: the More sheet.
3. **The sheet form of `AdaptiveMenu` has no accessible name.** Its `dialog` is unnamed although it shows "View options" as a heading (B4 gap 2, the same Base UI naming). Screen: View options on a phone.
4. **Phone screenshots have no touch pointer.** The frozen harness opens phone contexts without `hasTouch`; the list scenes switch touch on through CDP so rows look as they do on a phone (overflow shown, swipes). A `touch` flag on `Scene` would be cleaner (F1).
5. Still open: F4 gaps 4 and 5 (`ListRow` one-line title, overflow over the title), B4 gap 2.

## Questions for Sean
1. **On a phone, the list is the pushed `/chats` screen** (brief), no longer a sheet. A short landscape phone and a book-pose fold keep the sheet. Fine?
2. **On touch, the ⋯ menu lists the swipes' actions first** (Pin, More, Archive), then Rename, Project, Delete, because Unicron's SwipeRow adds them (gap 1). Fine until Unicron can hide More?
3. **Archiving the open chat from the phone's `/chats` screen** moves to a new chat (the brief's rule), leaving the list. Stay on the list instead?
4. **The empty state in a 270 px column** uses Unicron's large empty title. Smaller there?
5. **The docs address question** stands (allow a one-doc read, or keep `?chat=`).

## For the integrator and other lanes
- **Foundation-owned tests, one locator each, forced by the nav's new name "Chats"** (the brief names it): `e2e/routes.e2e.ts:116`, `e2e/notices.e2e.ts:324`, `e2e/search.e2e.ts:282` (`navigation "Conversations"` → `"Chats"`).
- **Lane C's `e2e/docs.e2e.ts:72`** still asks for `navigation "Conversations"` with `toHaveCount(0)`; it passes trivially now. It should ask for "Chats".
- **At merge:** set `UNTITLED` in `chat/title.ts` to "Untitled chat" (or drop it for `UNTITLED_CHAT`) and update `tasks/task-row.test.tsx:93`, `shell/command-menu.test.tsx:65`, `shell/chat-picker.test.tsx:45`. Rename the menu button to "Chat actions" and the complementary to "Chat list" if wanted, with search.e2e 127/137, routes 338, notices 326, keyboard, list-data and `shell.test.tsx` 363–375.
- **`e2e/shots/support/scene.ts` (F1):** `conversationList` and `openPanel` still use the old names; nothing calls them. They can go.
- **For lane A:** on a phone, a task's question opens its own sheet, at a time of its own, over the context sheet. It made `conversation-panel.e2e.ts` "the Chat sheet reaches every context tab" flaky (also on B5's commit: 1 of 3 there, 2 of 5 here). That test now waits on a proposal (same yellow strip), and passes 5 of 5. The question-over-sheet behaviour itself is lane A's.
- **Shots:** every lane-B scene that isn't after-merge now runs with a world where nothing waits on the person (`QUIET`, or `QUIET_RUNNING` for the rail and focus), so the shell's needs-you block (after-merge) isn't in Sean's pictures. `chat--strip` and `chat--strip-activity` are now marked after-merge (shell strips over the chat).

### Lane B scenes marked after-merge
`conversation-panel` (panel-tasks), `chat--workspace`, `chat--beside-task`, `chat--beside-diff`, `chat--beside-canvas`, `chat--strip` (strip-finished), `chat--strip-activity`, `chat--context-sheet`.

## Tests
- **Unit:** `list-view.test.ts` +3 (filter words, Clear, recent projects); `chat-row.test.tsx` +1 (a touch row swipes; its menu lists the swipes' actions once; Delete never a swipe), "Untitled chat". Web unit 459 of 459.
- **`list-data.e2e.ts`** (36 tests): every list action as before, with the new names; plus the head's count and the `100+` cap with its foot; the filter line, the marked View options and Clear; no chats; a failed archive's line; Rename's Discard changes?; a failed delete stays open; Save off with its reason; the Project chips; Delete focuses Cancel. **Phone:** the pushed `/chats` screen (Back, View options, Check again, Search on `?in=chats`, New chat); View options as a sheet; actions from the screen; **a full left swipe archives and Undo restores; Delete is never on a swipe (tiles are More and Archive, a full swipe sends no DELETE); More opens the row menu as a sheet; a right swipe pins and unpins** (swipes are real touch events through CDP). Axe on the phone screen and its sheet, the empty list and a filter with no matches.
- **`shell-columns.e2e.ts`:** the column's head (count, View options, Hide chats, no New and no search of its own) and the top bar's New chat; Hide chats and Show chats; the iPhone list as `/chats`; the short phone keeps the sheet; New chat replaces New conversation.
- **`keyboard.e2e.ts`:** new: Shift+F10 on a chat opens its menu; archiving from it puts focus on Undo; Enter on Undo brings it back. The existing focus-on-Undo test is unchanged.
- **Lane B tests changed for names:** `conversation.e2e.ts`, `reload-safe.e2e.ts` (New chat), `artifacts.e2e.ts`, `conversation-panel.e2e.ts` (nav "Chats"; the phone's All chats reaches `/chats`; the flaky test above).

## Verification
All from `/home/user/wt/warpcore-chat`, `WARPCORE_E2E_PORT=5391`. Logs in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/wc/b6-*`. Machine load 7 to 20. Every server was Playwright's own and stopped with its run; nothing listens on 5391 or 5392 now.

| Check | Result |
|---|---|
| `vitest run src/chat` | 165 of 165; all web unit tests 459 of 459 |
| `list-data`, `shell-columns`, `keyboard`, `search` (+ `perf`) after the last change | 89 of 90; the one is `perf.e2e.ts` (below) (`b6-final-e2e.log`) |
| Wider set: + conversation, conversation-panel, routes, notices, reload-safe, form-factors, phone-chrome, artifacts, docs | 426 of 428 (`b6-e2e6.log`); the two: the flaky phone test (fixed above, then 5 of 5) and a beside-diff strict-mode flake that passed 3 of 3 on rerun |
| `pnpm check > wc/b6-check3.log; echo exit=$?` | **exit=1**, only the API hook timeouts B1–B5 saw ("Hook timed out in 10000ms" in monitor, pause, work, sources, gaming, tasks) and two 5 s web unit timeouts under the parallel load, which pass alone |
| Steps one by one (`b6-steps.log`, `b6-steps2.log`) | typecheck, token lint, web unit, API (`--no-file-parallelism`), contracts, build, perf:bundle, ds:ratchet: all exit 0. a11y: 590 of 591; the one is `perf.e2e.ts` mid-range phone (lcp 4.6 s of 4.34 at load ~15) |
| `perf.e2e.ts` mid-range phone alone | after lazy-loading the list: 2 of 3 pass (one at 4352 of 4340). On B5's commit at the same time: 1 of 2. Before the lazy load this slice was ~150 ms slower and failed 3 of 3, which is why the list now loads beside the first draw |
| perf:bundle | initial JS 344.4 of 367.5 (B5 344.1), CSS 37.2 of 38.5, largest lazy 438.1, total 2297.7 of 2319.5. No budget raised |
| Look-alike script | 0 (baseline 0); `DeleteDialog` was renamed `DeleteQuestion` after the script named it |
| className on a Unicron part | none, by reading; ds:ratchet passed, counts unchanged |
| Builders' pictures | 256 of 256 at phone, desktop and medium in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/b6/` (`-g 'chat--\|conversation\|alias-picker\| artifact$'`) |
| Sean's pictures | 150 of 150 |

**rules.md §12 by eye** (column, `/chats`, layers, swipe): one primary per screen or layer (Send or New chat; Save; Delete; the swipe's Archive tile is the drawn primary tile); the selected row `primary-soft` with the edge; live ink only on Running rows and replies; no yellow in Sean's pictures; two bars at the bottom at most (the phone's detail bottom row only); no glass, blur or gradient; gaps on the scale (16 head to list, 24 between sections, 8 between head buttons). Desktop column beside `cw-01-context-panel-tasks.png`: same 270 column and rule, overline head at the conversation head's height, the drawn `chat` button, rows with rules and the selected fill. Differences: View options added; section headers; no `SEA-51` or alias (no data); the viewer line at the foot (kept, above).

## Not verified
- CI (nothing pushed); real phones and screen readers; a real finger on the toast's Undo right after a swipe (in Chromium's emulation a tap sent after CDP touches doesn't reach the toast, so the test clicks; a tap after a menu archive works).
- The list with lane A's and lane C's real seams (after-merge).
