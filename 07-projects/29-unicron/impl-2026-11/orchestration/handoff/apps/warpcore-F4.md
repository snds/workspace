# Warpcore F4: seams, the final rows, shared formats and the chat picker

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice F4 of the Warpcore rebuild, on Unicron 1.0.0-pre.2. For lanes A, B and C, the orchestrator, and Sean._

## Summary

- **Built.** Every task address and every doc address now does what the chat's panel does. Three rows are final, on Unicron's `ListRow`. New task and New doc are forms over any screen, and both ask for a chat with one shared picker. `shell/format.ts` holds the app's number, time and meta-line rules.
- **Commit:** `540e77b` on `claude/keen-ritchie-q2hgb2` in `/home/user/warpcore`, on top of `ae09ea8`. **Not pushed.**
- **`pnpm check`:** exit 0, on the tree that was committed. Unit tests: web 310 (was 270), api 636 (1 skipped), contracts 55, monitor 86, sandbox 82. **431 of 431** browser tests (was 415). Log: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/wc/f4-check.log`.
- **No pictures for Sean.** Nothing here is a finished screen: the rows are final, and they sit inside today's lists. 92 pictures for the builders are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/f4/`.
- **Two things the lanes should know first.**
  1. A selected `ListRow` fails contrast on stone. One rule in `app-extension.css` holds it up until Unicron fixes it (gap 1).
  2. Unicron's top bar fits itself only when it draws again. The spend is now read in `Frame` for that reason (gap 2). Do not move it back into `SpendStatus`.

## The seams

Props are fixed. Accessible names are today's unless the table says otherwise. Each lane rebuilds the inside.

### Tasks (lane A)

| Seam | File | Holds today | Names inside |
|---|---|---|---|
| `TaskDetail({ taskId, layout: "page" \| "beside" })` | `tasks/task-detail.tsx` | Head (back, orb, title, gaming mark, **Stop** or **Stopping**). For a planned task: the plan card (steps to edit, **Step**, the context chip, repo and cap, **Cancel**, **Start**). Otherwise: context chip, elapsed time, repo; steps bar; spend bar. Then `TaskNeedsYouBlock`, the outcome, the **Pull request** or **Commit** link, today's Changes, and the trace (region "Steps"). | Back is "Back to Tasks" on a page, "Back to the conversation's things" beside. List "Plan" with "Step 1"…; region "Changes"; region "Steps". |
| `TaskNeedsYouBlock({ task, more })` | `tasks/task-block.tsx` | Today's question (`TaskQuestion`, `[data-prompt]`), the monitor hold (**Triage**, **Go on**), or a proposal line "N files changed" with **Review diff**. Nothing when the task waits on nothing. | **Review diff** calls `openBeside("diff", id)`, which goes to `/tasks/<id>/review` until B5 registers its pane. `more` is taken and not drawn (`data-more` on the block): today's parts have no title to put `// +1` after. |
| `TaskReview({ taskId, layout, file? })` | `tasks/task-review.tsx` | Head (back "Back to the task", orb, title), the proposal's summary line, then today's Changes: **Patch**, the file list, a file's diff ("Diff"), what approving does (**Push to main** or **Pull request**), **Reject**, **Accept**. A blocked Accept is still a tooltip on a disabled button. | Once Accept or Reject ends the task, the address becomes `/tasks/<id>`, in place. `file` is the path whose diff starts open. `Changes` is exported from the same file; `TaskDetail` still shows it too. |
| `NewTaskLayer({ open, onOpenChange, sessionId?, from? })` | `tasks/new-task.tsx` | `AdaptiveDialog` (`form`) named "New task". Fields, in order: **Chat** (the picker), **Task**, **Repo**, **Branch**. Footer **Cancel**, **Plan**. | The form inside is still `form` "New task". The task field's name changed from "What should it do?" to **Task** (U-11); the old words are its placeholder. A refusal is a compact critical `Banner`. |
| `PlanCard`, `Steps`, `wordsFor`, `repoName`, `TaskBlockHostProvider` | `tasks/task-block.tsx` | Moved out of `task-pane.tsx`, unchanged. | `TaskBlockHostProvider` gives a block `onChange(task)` and `listen`. See below. |

- **`TaskBlockHostProvider`.** The block's props are fixed, so two things come by context: `onChange`, which hears the task as an action left it, and `listen`, which is false for every question on screen but the first. Without `listen`, one press of Y would answer two tasks. `TaskDetail` and the panel's `TaskCard` both set it.
- **`NewTaskLayer` behaviour.**
  - With `sessionId` it starts on that chat. Without, on "New chat": Plan first makes a chat named after the task's first line (60 characters), then the task. The made chat stays chosen, so a second try makes no second chat.
  - `from` fills the instructions and the repo. It does not send the plan (lane A, U-11 field 8).
  - Repo starts from the chosen chat's newest task, else `warpcore.taskRepo`, as before. Once the person types in Repo or Branch, nothing overwrites it.
  - After Plan it calls `openBeside("task", id)`: `/tasks/<id>` until B5.
  - Cancel empties it. Closed any other way, it keeps what was typed, because the layer stays mounted. Cmd or Ctrl + Enter presses Plan.
  - A new chat is made as `personal`. See question 2.
- **`/tasks/<id>/review`** is now its own screen, not the detail scrolled down. Its way back is the task; the task's is the list. At medium width the top bar's Back does the same.
- **`/tasks/new`** opens the form over the list, and the address becomes `/tasks`.
- **The panel** (`tasks/task-pane.tsx`, lane B's to rebuild) still lists the chat's tasks and opens one in place with `TaskDetail layout="beside"`. Its **New task** button now opens `NewTaskLayer` on that chat (loaded on first press), so a task planned from the panel opens at `/tasks/<id>`. Its **Review** button is now **Review diff** and goes to the review screen.

### Docs (lane C)

| Seam | File | Holds today | Names inside |
|---|---|---|---|
| `DocReader({ docId, layout })` | `docs/doc-reader.tsx` | Today's open canvas, outside the panel: back, the title field, **Add to message** on a note, **Delete**, the live editor, comments on a canvas. On a page it keeps to the reading column (720). | Back is "Back to Docs" on a page, "Back to the chat" beside. "Title of this canvas" or "Title of this note". |
| `OpenCanvas({ doc, backLabel, onBack, onRenamed, onDeleted, onAddToMessage })` | `canvas/canvases.tsx` | Exported. It takes the viewer from `useViewer()`, not from the panel, and no longer reads the chat's draft. Whoever holds it says where Back goes and where a note's text goes. | The panel's `Canvases` passes today's behaviour. |
| `NewDocLayer({ open, onOpenChange })` | `docs/new-doc.tsx` | `AdaptiveDialog` (`form`) named "New doc". **Chat** (the picker), **Kind** (two chips, a radio group: **Canvas**, **Note**, with one helper line that follows the choice), **Title**. Footer **Cancel**, **Create canvas** or **Create note**. | It starts on the open chat, else the newest. With no chat, on "New chat", made first and named after the title. Then `POST /api/sessions/<id>/docs`, then `/docs/<id>?chat=<id>`. An empty title is "Untitled canvas" or "Untitled note". |

- **How `DocReader` finds a doc.** There is no `GET /api/docs/<id>`.
  1. With `?chat=` in the address (or beside a chat): `GET /api/sessions/<chat>/docs`.
  2. Not there, or no chat named: `GET /api/docs?kind=canvas` and `?kind=note`, together.
  3. Gone ("That doc isn't here any more.", **All docs**) only after both were asked and neither holds it. If a read failed and the doc was not found, it says "This doc couldn't be loaded." with **Try again**.
- **`/docs/<id>` now opens in Docs.** It no longer hands over to the chat's panel. Reload stays on the doc. Delete goes to `/docs`, in place.
- **Add to message, outside a chat.** In Docs no chat is on screen. The note's text goes into that chat's saved draft (`chat/drafts.ts`), and the line reads "Added to your message in its chat. It isn't sent yet." with an **Open chat** link. Beside its own chat it goes into the live box, as before.
- **`useViewer()`** (`shell/status.tsx`) now reads the shell's one answer through `ViewerProvider`. Outside the shell it still asks `/api/me` itself.
- **Not used any more, and left in place** because the files are lane B's: `requestDoc`, `pendingDoc`, `requestCreate`, `pendingCreate` in `chat/panel-state.tsx`, and the two effects in `chat/chat-section.tsx` that served them. Nothing calls them. B can delete them.

### Spend (lane C)

| Seam | File | Holds today |
|---|---|---|
| `CapsLayer({ open, onOpenChange })` | `spend/caps-layer.tsx` | `AdaptiveDialog` (`form`) named "Caps", with today's caps form: "Daily cap", "Per task", the limits line, **Save caps**. It reads the caps each time it opens. A save calls `refreshSpend`. |
| `CapsForm({ onSaved })` | same file | The form itself. `SpendSettings` shows it inline, so the Spend page is unchanged. |

**`CapsLayer` is not mounted anywhere yet.** Mounting it would have moved the form off the Spend page and changed `e2e/spend.e2e.ts`, which is lane C's. It has unit tests. C mounts it when it builds U-20.

### The create button

`shell/create.tsx`: `CreateProvider` (mounted in `Shell`) holds both layers, loaded on first use. `useOpenCreate()` is unchanged for callers: `openCreate("chat" | "doc" | "task")`. A chat still goes to `/new`. Opened from a chat's address, New task starts on that chat.

**A phone has no create button yet** (it comes with the phone chrome). So on a phone the Tasks and Docs lists carry a small **New task** or **New doc** button beside their heading. Both empty states have that one action at every width, and the heading button stands down then, so there is never two. The lane that builds the phone chrome removes the heading buttons.

## The rows

All three are `ListRow`, `metaStyle="plain"`, a link (`href`), wrapped or marked `role="listitem"`. Put them in a `role="list"`. The link's name is the title alone; the meta, status and snippet describe it.

| Row | File | Shows | Data attributes |
|---|---|---|---|
| `TaskRow({ task, selected, href })` | `tasks/task-row.tsx` | Title. Meta `<chat title> // Coding // 3h`. Status: the state's word (Planned, Paused, Needs you, Done, Stopped, Failed, Stopping). Queued, thinking and working read `+ Running 04:12` in the live tone, with a cell per plan step. The gaming mark after the title. No index. | `data-task`, `data-state`, `data-open` |
| `DocRow({ doc, selected, href, snippet? })` | `docs/doc-row.tsx` | Title. Meta `<chat title> // edited 3h`. No status. `snippet` is a node: pass `<Highlight text query />`. A doc with no `sessionTitle` field (inside its own chat) leaves the chat out. | `data-doc`, `data-kind` |
| `ChatRow({ session, selected, href, snippet? })` | `chat/chat-row.tsx` | Title, one line. Meta `3h // Lockdown // Work`. One status word: Needs you, then Running (live tone), then Failed. An unread square after the title, with "Unread" for screen readers. Today's menu: Rename, Project, Pin or Unpin, Archive or Unarchive, Delete. | `data-session`, `data-status` |

- **`ChatRow` reads its own state**: unread and the live reply from `useConversation()`, needs-you from `useNeedsYou()`.
- **Its menu needs a host.** `ChatRowHostProvider` gives it `onAction(session, action)` and `onChosen(session)`. `ConversationList` provides both. Outside a host (Search) the row has no menu and still opens its chat. F5 can wrap Search's chats in a host if it wants the menu there.
- **The menu button's name is "Conversation actions <title>"** (`ListRow` adds the title). So `getByRole("button", { name: /<title>/ })` now finds the menu button. Tests must ask for the `link`. Eight tests were changed for this.
- `chat/list-row.tsx` is deleted. `ago` moved to `shell/format.ts`; `Highlighted` is replaced by Unicron's `Highlight`.
- **Where they are mounted:** the chat list (and its search results), the Tasks list, the Docs list. The panel's own lists still use today's `Item` rows; lane B rebuilds them.
- **Docs list:** rows no longer say "Canvas" or "Note", so the list is in two sections, "Canvases" and "Notes", each with its count (`SectionHeader`). The search field and the kind filter are still there.

## `shell/format.ts`

| Function | Gives |
|---|---|
| `count(n)` | `07`, `41`, `146`, `1,204` (Unicron's `formatListCount`) |
| `markCount(n)` | The same, capped at `99+` |
| `cappedCount(n, cap)` | `200+` when `n` reaches the cap, else `count(n)` |
| `ago(iso, now?)` | `now`, `4m`, `3h`, `2d`, then `Nov 9` |
| `runClock(ms)` | Time run: `04:12`, `1:04:12` |
| `countdown(ms)` | Time left: `29:05`, then `45 S` under a minute |
| `meta(...facts)` | Joined with ` // `; null, undefined, false and empty are left out |
| `riskWord(risk)` | `Low risk`, `Medium risk`, `Higher risk` for `sourceRisk(…)`'s 1, 2, 3 |

`runClock` is not in the brief's list. The Task row's `Running 04:12` needs it, and a countdown is a different thing.

## `shell/chat-picker.tsx`

`ChatPicker({ value, onChange, helper?, disabled?, also? })`. `value` is a chat's id, or null for "New chat".

- A `Field` labelled **Chat**, with a button named "Chat <chosen title>" that opens `AdaptivePopover` titled "Chat" (a sheet on a phone).
- Inside, a `Command` list: a field "Find a chat", then "New chat" first, then every chat from `useConversation().sessions`, newest first, each with its relative time. Typing narrows the chats by title; "New chat" stays. No match: "No chat has that name."
- `also` is a chat made a moment ago, which the app's list may not hold yet.
- Used by both layers now. A4 and C3 use it later.

## What was left out, and why

1. **`CapsLayer` is not mounted** (above).
2. **`TaskNeedsYouBlock` does not draw `more`**, and is not Unicron's `NeedsYou` yet. It is today's three parts. Lane A.
3. **`from` does not carry the plan.** Lane A adds field 8 of U-11.
4. **New task has no alias, cap or validation on blur.** It is today's form plus the picker. Lane A.
5. **The Tasks list beside an open task learns of a change at its next look** (2.5 s while something runs, 15 s otherwise), not at once. The detail and the list each ask the server. Lane A can share one store.
6. **A task shows its changes twice while it waits on a proposal**: the **Review diff** line, and Changes below with Accept and Reject. The brief asks for both to work at `/tasks/<id>`. Lane A keeps one.
7. **The row fixtures in `world/tasks.ts` and `world/docs.ts` needed no change.** They already had a running task with steps, both kinds of doc, and both list reads.
8. **Wording left for lane B**, as in F3: "Conversation actions", "Untitled conversation", the nav's name "Conversations".
9. **The workspace baton** is the orchestrator's.

## Unicron gaps

1. **A selected `ListRow` fails contrast on Warpcore's stone.** Its meta and status keep `text-muted-foreground` (`#67696E`) on `primary-soft` (`#D5DDFF`): 4.1 to 1, under 4.5. Axe caught it on every screen with an open chat or task. Screens: the chat list, Tasks, Docs once it has a selected row.
   - Held up by one rule in `apps/web/src/app-extension.css`: inside `[data-slot="list-row"][data-selected]`, `--muted-foreground` points at `--text-secondary`. It is the only place that file re-points a role, and it says so. Remove it when `ListRow` darkens them itself.
2. **`AppFrameTopBar` does not refit when its content changes size.** `useCollapseFlags` runs when the bar draws and when the bar's own width changes. A status that gets its words later, from a child that draws by itself, leaves the bar overflowing: at 744 px the Settings button was off screen. Worked around in `shell/shell.tsx`: `Frame` reads the spend and passes it down, so the bar draws again. Fix: observe the bar's content too.
3. **No field-like trigger for a popover list.** The chat picker's trigger is `Button variant="outline" block`, which sets a chat's title in mono capitals and centres nothing by itself. A `Select`-looking trigger for `AdaptivePopover` + `Command` (a combobox field) is the missing part. Screens: New task, New doc.
4. **`ListRow`'s overflow button sits over the end of the title when the row has no status.** With a mouse it is absolutely placed over the trailing words; with none, a one-line title runs under it. `ChatRow` makes room on hover and focus with a wrapper and a margin. Screen: the chat list.
5. **`ListRow` has no one-line title.** `title` wraps by design. U-06 wants one line, so `ChatRow` clamps it with a plain span.
6. **`resolveNavMark` is not exported**, so the unread square is built by hand as a `NavMarkResolved` for `NavMark`.
7. **`CommandInput` does not take the name it is given.** The picker passes `aria-label="Find a chat"`, and the unit test could not find the field by that name; it finds it by its placeholder. Axe finds no fault with the open picker.
8. Still open from F3: gaps 1 to 7 there.

## Questions for Sean

1. **A doc now opens in Docs, not in its chat's panel.** From Docs, Add to message puts the note in that chat's draft and offers **Open chat**. Is that the right behaviour, or should it open the chat at once?
2. **A chat made by "New chat" in either form is a personal one.** There is nowhere in the forms to say Work. Should the forms ask, or should a Work chat always be started from Chat?
3. **The task field is now named Task** (was "What should it do?"), as U-11 writes it.
4. **A task planned from a chat's panel now opens at `/tasks/<id>`**, leaving the chat. Back returns. B5's pane will keep it beside the chat. Fine until then?
5. **On a phone, New task and New doc are small buttons beside the list's heading** until the phone chrome has its create button.
6. **The chat list's titles are one line in a 270 px column**, at the row's drawn size. A title with a status word beside it loses most of its words ("Promote…" beside "Needs you"). The drawn frame has short titles. Two lines, or the status under the title here?

## Tests

**Browser tests: 431, up from 415. None dropped.**

| File | Was | Now | What changed |
|---|---|---|---|
| `e2e/tasks.e2e.ts` | 11 | 12 | Every flow is at `/tasks` or `/tasks/<id>`: plans first (through the New task form and the picker), asks inside the task, reviews at `/tasks/<id>/review`, an honest stop, the Tasks list opens a task, the context chip, axe. New: `/tasks/new` and a task's address from a link. No test opens the panel. |
| `e2e/canvas.e2e.ts` | 16 | 16 | Every flow is at `/docs/<id>?chat=`. Two panel tests moved out. Two new: a gone doc is said only after the chat and both lists were asked; a link without its chat still finds the doc. Add to message checks the draft and **Open chat**. |
| `e2e/conversation-panel.e2e.ts` | 14 | 20 | Received: it lists this chat's tasks; a task opened from it and back; New task from the panel; a canvas made from the chat; a canvas closing when the chat changes; a note's Add to message in the panel. It has its own sync server for these. |
| `e2e/docs.e2e.ts` | 20 | 29 | A doc opens in Docs and Back is the list; a doc's own address; the sections with counts; New doc (two tests); one way to start a doc on screen at each of three sizes, empty and not; axe on the New doc form and the open picker, both grounds, laptop and phone. |
| `e2e/routes.e2e.ts` | 69 | 69 | `/docs/<id>` lands on itself under Docs; `/tasks/new` lands on `/tasks` with the form; review is its own screen with its own way back; the create button opens the forms and adds no history step. |
| `e2e/list-data.e2e.ts`, `shell-columns.e2e.ts`, `conversation.e2e.ts`, `reload-safe.e2e.ts` | | same counts | A chat's row is a `link`. The title is read from `[data-slot="list-row-main"]`. "Shows the attention dot" became "says it needs you": the row's status word, not a dot. |

- `rg -n 'Show conversation panel' apps/web/e2e/tasks.e2e.ts apps/web/e2e/canvas.e2e.ts` finds nothing.
- **One test has a longer time limit:** the long task walk in `tasks.e2e.ts` is 90 s, because it waits twice on a 15 s look at the server (gap in "left out", 5).
- **Unit tests, new:** `shell/format.test.ts` (10), `tasks/task-row.test.tsx` (8), `docs/doc-row.test.tsx` (5), `chat/chat-row.test.tsx` (8), `shell/chat-picker.test.tsx` (5), `spend/caps-layer.test.tsx` (4).
- **Unit tests, changed:** `shell/shell.test.tsx`: "starts a chat for a doc or a task too, when there's no chat" became "opens the New task and New doc forms over the section", since that is what the button now does. `tasks/tasks.test.tsx`: `TaskDetail` takes `layout`.

## Scenes (`pnpm shots`)

- `task-new` opens `/tasks/new` and picks a chat. `task-plan` opens the planned task at its address. `canvas` opens from the Docs list at `/docs/<id>?chat=`. `library-empty` waits for the **New doc** action.
- New: `doc-new` (the New doc form) and `chat-picker` (the picker open), both `undrawn`.

## Verification

All from `/home/user/warpcore`, with `WARPCORE_E2E_PORT=5891` (the artifact host on 5892). Both were free before, and are free now.

| Check | Result |
|---|---|
| Commit | `540e77b`, on top of `ae09ea8`. **Not pushed.** |
| `pnpm check > …/wc/f4-check.log 2>&1; echo exit=$?` | **exit=0**, on the committed tree. Web 310, api 636 (1 skipped), contracts 55, monitor 86, sandbox 82. **431 of 431** browser tests. An earlier run failed in the API's `monitor.test.ts` ("Hook timed out in 10000ms") while the machine's load was 12 to 15; that file is untouched, and the next two full runs passed with the load under 8. |
| `pnpm perf:bundle` (inside it) | Initial JS 347.4 of 354.5 KB (was 341). CSS 37.2 of 38.5. All JS 2218.3 of 2250.5. No budget raised. The task form is loaded on first use from the panel too; with it in the first load the initial JS was 354.6, over budget. |
| `pnpm ds:ratchet` (inside it; it runs here) | No growth: 2 className overrides, 0 look-alikes, 0 of everything else. |
| Look-alike script | 0 lines (baseline 0). |
| `pnpm shots --out …/shots/after/warpcore/f4 -g 'task\|library\|canvas\|conversation\|doc-new\|chat-picker'` | 92 of 92, from the committed tree. |
| Pictures looked at | 13 of 92: Tasks list (graphite), a running task beside the list (stone), the plan (graphite), the review on a phone (graphite), New task (stone), the chat list beside `desktop-07-chat-conversation.png` (stone), Docs list (stone), a canvas at `/docs/<id>` (graphite), the picker as a phone sheet (graphite). The chat row matches the drawn row's parts: title, meta line, status at the right, soft selected fill with the edge. |
| Servers | Stopped. Nothing of anyone else's was touched. |

## One thing done differently from the task text

The commit's last lines name **Claude Fable 5.2**, the model that did the work, as F1 to F3 did. The task text asked for "Claude Opus 5.5". The session line is the one asked for.

## Not verified

- **CI on GitHub.** Nothing was pushed.
- **Real devices and a screen reader.** The picker as a sheet and the forms were checked only in a browser at 390 × 844.
- **`DocReader layout="beside"` and `TaskReview layout="beside"`.** Nothing mounts them yet. Only `page` is tested.
- **`NewTaskLayer`'s `from`.** Nothing passes it yet, and no test covers it.
- **"New chat" in New task**, end to end: making the chat first, and not making a second after a refusal. The code does it; no test does. U-11 lists that test for lane A.
- **The 79 pictures not opened.**
