# Warpcore B1: the chat workspace's frame, rail and focus, with the Tasks and Files tabs

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane B, slice B1, on Unicron 1.0.0-pre.2. Worktree `/home/user/wt/warpcore-chat`, branch `wt/warpcore-chat`, port 5391 (artifact host 5392). For B2 to B6, the integrator, and Sean._

## Summary

- **Built.** The context panel beside a chat (brief U-09; frames CW01 `45:2087`, CW04 `45:3584`, CW05 `45:3928`; Desktop 07 `38:2857` built as the workspace): four chip tabs, always all four, on Unicron's `ContextPanel`; three states beside the chat, **Rail** by default (question 23), **Open** (400, resizable 320 to 560 by drag and arrow keys, remembered), **Hidden** (the focus head); the 1280 rule; the medium side sheet; the book-fold half; the **Tasks** tab and the **Files** tab in full; today's canvases and details kept in the Artifacts and Envs tabs until B4; and each task of a chat as a row in its message stream.
- **Commit:** `c83f1af` on `wt/warpcore-chat` (on `006c543`). **Not pushed.**
- **`pnpm check`:** every step passes; as one command it exited 1 three times, each time only on API hook timeouts ("Hook timed out in 10000ms" in monitor, pause, work, sources, gaming, tasks: files this slice does not touch) at machine load 18 to 27, as F3, F6 and F7 saw. Run step by step on the committed tree: all green, 538 of 538 browser tests (below).
- **No pictures for Sean** (as the brief says): the conversation, composer and chat list around the panel are rebuilt in B2, B3 and B6. Builders' pictures: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/b1/`.

## Built, screen by screen

### The workspace layout (`chat/context-panel/workspace.tsx`, `ChatWorkspace`)

| Width | What shows |
|---|---|
| Expanded (from 1024) | List column (270, F3's), the conversation, then the panel. **Open**: `ResizablePanes` with the conversation pane (480 at least, plus its 24 to the rule), Unicron's `ResizableHandle` "Resize context" as the rule, and the panel pane (default 400, 320 to 560, from the `--c-app-frame-context-panel*` knobs, plus the 12 after the rule); the width is kept by `useResizablePanesLayout` (`warpcore.context`). **Rail**: the 48 px `ContextPanel` rail after a rule, **Hide context** (`side-panel--close`) at its foot. **Hidden**: the conversation alone. In Rail and Hidden the conversation keeps to the 720 reading column, centred (cw-04, cw-05). |
| Under 1280 | An **open** panel takes the list's room (the list hides). **Show chats** brings the list back and turns the panel to the rail. The rail fits with the list. |
| Medium (600 to 1023) | The conversation alone in the reading column; the focus head's `chat` goes to `/chats` and `open-panel--right` (**Show context**) opens a right `Sheet` (size `md`, 448: no 400 size exists) named "Context". Replaces F3's interim companion sheet. |
| Phone, short screens | Today's header (ghost buttons, renamed **Show chats**, **Show context**) and a full-screen bottom `Sheet` "Context" with the same four tab bodies. B4 rebuilds the phone. |
| Book fold | `AppFrameCompanion` in its fold placement: the panel always open in the far half, named "Context", no collapse. |

- State and tab are kept on the device (`warpcore.context`, `warpcore.contextTab`). A device that had `warpcore.panelOpen = 1` from before starts **Open**; anything else starts on the **Rail**.
- The conversation stays mounted while the panel changes state (tested).
- Focus: Collapse → the rail's expand button; Expand, a rail item, Show context → the chosen tab; Hide context → Show context.
- With no chat (`/new`) there is no panel.

### The focus head (`chat/context-panel/head.tsx`, `ChatHead`)

`PageHead size="xs"`: overline `Chat // Work // <project> // <alias of the last reply>` (U-07), title (or "New chat"). Actions, each only while what it brings back is away: `chat` **Show chats** (list hidden, or medium), `open-panel--right` **Show context** (panel hidden beside the chat, or always at medium; keeps the needs-you square when a task of this chat waits). Used wherever the list is a column or a screen; the phone keeps today's bar.

- Departure from CW04: that frame draws no head while the panel is a rail. The head stays in every state, so the chat's name never leaves the screen.

### Tasks tab (`chat/context-panel/tasks-tab.tsx`)

- Info `Banner` "Tasks can't run on this server yet." when `available` is false.
- **The one block:** lane A's `TaskNeedsYouBlock` for this chat's task that has waited longest, with `more` = the other waiting tasks of this chat. It registers as the task's own block (F7's `useOwnNeedsYou`), so the shell's top block stands down for it. `listen` is on: the panel's block is the only question on screen.
- **Waiting on you** (count): the other waiting tasks as `ListRow`s with a trailing `Button secondary sm` **Answer**, **Review** or **Open** (F7's `ACTION_WORD`). Review opens the diff (`openBeside("diff")`), the others the task.
- **This chat** (count, action **New task**, which opens lane A's `NewTaskLayer` on this chat): `TaskRow`s, planned, then running and held, then ended. A plain press opens the task with `openBeside("task")` (until B5: `/tasks/<id>`); a modifier press keeps the link's new tab.
- **Elsewhere** (count): other chats' running tasks (shell's `useRunningTasks`, read only while the tab shows) and waiting ones (`useNeedsYou`), as `TaskRow`s linking to `/tasks/<id>`.
- Empty (no task in this chat): `EmptyState` `Tasks // 00`, "No tasks in this chat.", the brief's body, **New task**. Loading: skeleton rows. A failed first read: `EmptyState tone="critical"` with **Try again**; a failed later read keeps the list under a critical compact Banner with **Try again**.
- `panel.setTaskId(id)` (the shell's needs-you **Answer** in its own chat) now opens the panel on this tab, where that task's block is.

### Files tab (`chat/context-panel/files-tab.tsx`)

- **Read by tasks** (count): grouped under each task's title (overline), a row of `Badge`s for its skills, a compact `ListRow` per file with the path cut in the middle (`TruncatedText cut="middle"`) and `~2k`, then a ghost **N more didn't fit** that opens the paths under it (`Collapsible`).
- **Changed by tasks** (count, `…` while a diff is still to come): grouped the same way, status **Added**, **Modified**, **Deleted**, **Renamed**. From a waiting task's proposal, or from `GET /api/tasks/<id>/diff` for a decided task, fetched when the tab first shows. A row opens that task's diff (`openBeside("diff")`, until B5 `/tasks/<id>/review`).
- A task with no workspace context: its caption ("Nothing in your workspace matched this task.", the locked line, the unreachable line).
- Empty: `Files // 00`, "No files yet.", the brief's body, no action.

### Counts

Tasks: this chat's tasks that have not ended. Artifacts: canvases + notes + tasks with a diff (a proposal or a resolution); pages are never counted. Envs: none. Files: each path read or changed, once; none until every diff is known. A count shows only above 0. Unit-tested in `chat/context-panel/state.test.ts`.

### Artifacts and Envs, until B4 (`chat/context-panel/interim-tabs.tsx`)

Artifacts: today's `Canvases` (lane C's), with New canvas, New note, a doc opening in place, Add to message. Envs: today's details list, with "The last reply left your desktop" and "The newest message has no reply." Nothing the old panel showed is lost.

### Tasks in the message stream (`chat/conversation.tsx`, inline rows only)

Each task of the chat is a `TaskRow` placed after the last message sent before it was made (`tasksAmongMessages`), live while it runs. A plain press opens it beside the chat (until B5, `/tasks/<id>`). The list stays pinned to the end when the rows arrive. Tasks are read once per chat for the panel and the stream (`ChatTasksProvider`, around lane A's `useSessionTasks`).

## Words changed (brief 5.1), with their tests

**Show chats**, **Hide chats** (were "… conversations"); **Show context**, **Collapse context**, **Expand context**, **Hide context**, **Resize context**; the panel and its sheet are named **Context** (was "Conversation panel"); the chat head with no chat says **New chat**. Left for B3 and B6: "New conversation" (the list's button), "Untitled conversation", the list's names "Conversation list" and "Conversations".

## Left out, and why

1. **Counts in the rail.** Unicron's `RailItem` names a count "3" under a visible "03", and axe fails WCAG 2.5.3 (label-content-name-mismatch, serious). The rail shows the glyphs and the live ink; the open chips carry the counts (gap 1).
2. **`…` on the Files chip** while diffs load: `ContextPanelTab.count` takes a number only. The chip shows no count until the number is known; the section header inside shows `…` (gap 2).
3. **"Done 14:26" on the inline row.** `TaskRow` (lane A, props fixed) says "Done". Lane A could add the end time to the ended status.
4. **A diff opened at the file.** `openBeside` and `/tasks/<id>/review` take no file; B5's pane can (`TaskReview` has `file`).
5. **CW04's strip above the composer** is B2's.
6. **`requestDoc`, `pendingCreate` and their effects** in `chat-section.tsx` are gone (nothing called them since F4); the fields stay in `panel-state.tsx` for the integrator, as do the ones `canvases.tsx` and `task-pane.tsx` read. `task-pane.tsx` is no longer mounted.

## Unicron gaps

1. **`RailItem` count names fail WCAG 2.5.3.** Visible `03`, name "Tasks, 3". Fix: say the count as shown, or keep the digits out of the visible text's name check. Screen: the context panel's rail (CW04).
2. **`ContextPanelTab.count` is a number only.** The brief's `…` while counting cannot be passed. Screen: Files tab.
3. **`ContextPanel` has no width control or resize.** It draws a fixed `--c-app-frame-context-panel`; the min and max knobs exist but nothing uses them. Warpcore wraps it in `ResizablePanes` and sets the knob on a plain wrapper to the pane's width. Screen: CW01.
4. **No foot slot on the rail** for **Hide context** (U-09). Warpcore draws it after the rail in a plain grid, with the rule on the wrapper. Screen: CW04.
5. **The tab strip exists only inside `ContextPanel`.** A sheet or a fold half cannot have the chip-looking `tablist`; Warpcore uses a single-choice `FilterChipGroup` (radio semantics) there. Screens: medium sheet, phone sheet, book fold.
6. **`ContextPanel` draws nothing open at a book fold under the phone frame** (`beside = split && !phone`), which Warpcore pins there (F6 gap 3). The fold uses `AppFrameCompanion`'s fold placement instead.
7. **No 400 px side sheet.** `SheetContent size` is 384 or 448. Screen: medium context sheet.
8. **`useResizablePanesLayout` and `ResizablePane` read their limits once** (seen while trying a room-based max); fine now that the conversation's own minimum holds.

## For the integrator and other lanes

- **app-extension.css stand-in** (F2's, lines 28 to 36): `--c-app-frame-beside: 25rem; --c-app-frame-beside-min: 20rem` "goes when that screen is rebuilt". B1 no longer uses either; the context panel reads its own knobs, and the conversation's 480 is a constant in `workspace.tsx` (`CHAT_MIN_REM`) because the stand-in re-maps the knob. Remove the stand-in (owner: lane C) and B5 can read `--c-app-frame-beside-min` for the beside pane.
- **Locators changed in files this lane does not own,** each forced by the renames: `e2e/routes.e2e.ts` (the medium sheet "Context" twice, "Show context" once), `e2e/form-factors.e2e.ts` (the fold panel "Context", "Show context"). **Not changed, for lane C:** `e2e/docs.e2e.ts:120` looks for `complementary "Conversation panel"` with `toHaveCount(0)`; it still passes, but now vacuously. It should look for `[data-slot="context-panel"]` or the name "Context".
- **`e2e/shots/support/scene.ts` (F1, frozen):** its `conversationList` and `openPanel` steps use the old names. Only the chat scenes called them, and they now use their own steps in `scenes/chat.ts`. The two steps can go.
- **Scenes** (`scenes/chat.ts`): `conversation-panel` (screen `panel-tasks`, after-merge, with `RUNNING_HERE`, a running task in the OPAQUE chat, from `world/chat.ts`), `chat--workspace` (after-merge), `chat--rail` (desktop), `chat--focus` (desktop, medium), `chat--panel-tasks-empty`, `chat--panel-files`, `chat--panel-files-empty`. B6 sends `chat--rail`, `chat--focus`, `chat--panel-files`, `chat--panel-files-empty`, `chat--panel-tasks-empty`.

## Questions for Sean

1. **The rail without counts** until Unicron fixes the rail item's name (gap 1). The open tabs keep theirs. Fine meanwhile?
2. **The chat's head in every state**, including the rail, where CW04 draws none.
3. **Elsewhere** lists other chats' running and waiting tasks (as CW01 draws); ended ones from other chats are left out.

## Tests

- **Unit:** `src/chat/context-panel/state.test.ts` (new, 17): stored state and tab, the legacy key, the state machine, the 1280 rule, every count, pages not counted, a diff's files, the Tasks tab's sections and orders, tasks among messages.
- **`e2e/conversation-panel.e2e.ts`** (rewritten): rail by default, open, collapse, hide, show and each remembered; focus after each; a rail item opens its tab; the tablist keys; the conversation kept; each tab's empty state and no count of 0; counts equal rows, pages not counted, each file once; the locked caption; the live rail item; Envs follows the chat; no panel for a new chat; one section marked; the 1280 rule; phone, phone sideways and folded Duo sheets with the four tabs; the medium side sheet, not reopened by a reload, and a rotation to the rail; axe on each open tab, the rail and the focus head in both grounds, and the phone sheet; and F4's moved task and canvas tests, rewritten for the tabs: the block with `data-more`, Waiting on you with Review, This chat's order, Elsewhere, a row's address and Back, the info Banner, inline rows in the stream, New task from the panel, a canvas made and counted, a canvas closing on a chat change, a note's Add to message.
- **`e2e/panes.e2e.ts`:** a drag that survives a reload; 400 to start, the conversation's 480 winning beside the list, 560 without it, 320 at the other end; the keyboard; touch on both sides of the line on a tablet.
- **`e2e/shell-columns.e2e.ts`:** Hide chats and Show chats; the 270 column and Cmd/Ctrl + backslash; the 1280 rule with the rail; a panel left open by the old key; from 1280 the list stays beside the open panel.
- **`e2e/list-data.e2e.ts`** (lane B): "Show chats"; the new chat's head is "New chat".

## Verification

All from `/home/user/wt/warpcore-chat`, `WARPCORE_E2E_PORT=5391` (artifact host 5392), both free before and after; every server was Playwright's own and stopped with its run. Logs in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/wc/b1-*`.

| Check | Result |
|---|---|
| `vitest run src/chat` | 146 of 146 (then 9 files); web unit tests in all: 439 of 439 |
| `pnpm check > wc/b1-check.log; echo exit=$?` | exit=1, API hook timeouts only (above). Two earlier runs also saw `conversation.test.tsx` "earlier messages" timing tests and a shell first-run test time out; each passes alone (32 of 32, twice) |
| Steps one by one (`wc/b1-steps.log*`) | typecheck 0, lint:tokens 0 (clean), web test 0, the timed-out API files with `--no-file-parallelism` 0 (126 of 126), build 0, perf:bundle 0, ds:ratchet 0 (no growth), **a11y 0: 538 of 538** |
| perf:bundle | initial JS **350.3** of 367.5 (the tab bodies load when a tab first shows; task-pane and canvases left the first load), CSS 37.4 of 38.5, largest lazy 438.1, total 2265.5 of 2319.5. No budget raised. An earlier full run once failed `perf.e2e.ts` mid-range phone `readyMs` 4879 at load 23 (F7 saw the same); it passed in the a11y run above. |
| Look-alike script | 0 lines (baseline 0); `SheetForm`, then two other names were flagged on the way and renamed (`ContextBody`) |
| className on a Unicron part | none, by reading: plain wrappers only. `.dsa` counts unchanged |
| The three owned browser files | conversation-panel, panes, shell-columns: pass (also in the full run), with routes, form-factors, list-data and notices |
| `pnpm shots --out shots/after/warpcore/b1 -g 'chat--\|conversation'` | 52 of 52, plus the book fold at 669 × 867 (page capture, `wc/zz-book-b1.e2e.ts`): `chat--book-pose-chat-medium-{light,dark}.png` |
| Looked at | `conversation-panel` desktop graphite beside `cw-01-context-panel-tasks.png`: same columns (list rule at 330, panel rule at 980, tabs from 992, collapse at the end), chip tabs with counts, sections with counts and rules; differences: today's chat list and stream (B2, B6), lane A's block line and Review diff, no tab numbers or task ids (no data). `chat--rail` desktop both grounds beside `cw-04-rail-task-finished.png`: rail at 1332 with expand, the tasks glyph live, conversation centred at 720; differences: no counts (gap 1), Hide context at the foot (brief), the shell's needs-you block above (F7), no strip (B2). `chat--focus` desktop stone beside `cw-05-focus-chat-only.png`: centred 720 column, overline and title, `chat` and `open-panel--right` at the end of the head. Medium: the empty Tasks tab in the side sheet. Phone: the panel sheet. Book fold: chat and panel a half each. |
| rules.md §12 by eye | one primary per screen beside the shell's (the open Tasks tab adds lane A's `Review diff` primary inside the block: after-merge), live ink only on running tasks and the live rail glyph, one yellow shape (the shell's block, or the panel's when the Tasks tab shows), no glass or gradient, spacing on the scale. About 250 objects in view on CW01's equivalent. |

## Not verified

- **Real devices and screen readers.** Touch is Chromium's emulation; the book fold is the page's own capture with an emulated display feature.
- **CI on GitHub.** Nothing pushed.
- **The integrator's run** with lane A's real `TaskNeedsYouBlock` rebuilt (`conversation-panel`, `chat--workspace` are after-merge).
