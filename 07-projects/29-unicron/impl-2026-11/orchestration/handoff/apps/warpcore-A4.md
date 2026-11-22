# Warpcore A4: New task and the plan review

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane A, slice A4, worktree `/home/user/wt/warpcore-tasks`, branch `wt/warpcore-tasks`, on Unicron 1.0.0-pre.2. Drawn: Mobile 09 (`37:1377`, stone `53:7200`), Desktop 05 (`38:2387`, stone `53:7559`). Briefs: U-11, U-12. Also U-15's planned state (A4 owns that part). For lane A (A5), lanes B and C, the integrator and Sean. This replaces the stale "BLOCKED" note of 2026-11-14 that stood at this path._

## Summary

- **Built.** `NewTaskLayer` as the drawn form with the real fields (U-11): a form-size dialog on desktop and medium, a full screen at `/tasks/new` on a phone. `TaskPlan` (`tasks/task-plan.tsx`, new): TaskDetail's planned state (U-12), which replaces A1's interim plan card on the task's screen. `docs/help/tasks.md` (new).
- **Commit:** `d548eeb` on `wt/warpcore-tasks` (on A3's `916fe06`). **Not pushed.**
- **Pictures for Sean** (2x, graphite and stone, phone 390 × 844 and desktop 1440 × 900) in `SP/shots/built/warpcore/`:
  - `drawn/tasks--new-task__{phone,desktop}__{graphite,stone}.png`
  - `undrawn/tasks--new-task-{chat-picker,refused,from-this-one}__{phone,desktop}__*.png`
  - `undrawn/tasks--plan{,-start-off,-cancel-confirm}__{phone,desktop}__*.png`
  - Catch-up for A3: `undrawn/tasks--list-planned__desktop__*.png` (its right column is now the plan, not the interim card).
- **Agents' 1x pictures:** `SP/shots/after/warpcore/a4/` (phone, desktop, medium; light and dark), 42 pictures. Pattern: `-g 'tasks--new-task|tasks--plan|task-new|task-plan'` (the old scene names `task-new` and `task-plan` are kept, so before and after pair up; their Sean screens are `new-task` and `plan`).

## Built, screen by screen

### New task, desktop and medium (drawn: Desktop 05)
- `AdaptiveDialog size="form"` (640) over whatever is on screen. Overline `New task`, then `// snds/vale` once Repo is a good address. The title mirrors Task's first line ("New task" while it is empty). The layer keeps the accessible name **New task** (the mirrored words are `aria-hidden`, "New task" is `sr-only` in the title), so every test and screen reader finds the same dialog while the visible title follows the text.
- Fields, in order, 24 apart:
  1. **Task**: multiline, 3 rows growing to 8, 100,000 characters, placeholder "What should it do?". Focus starts here.
  2. **Chat**: F4's `ChatPicker`, helper "The plan, questions and changes stay with this chat." Starts on the open chat when opened from one (the create button inside a chat, B1's panel), on the earlier task's chat from New task from this one, otherwise on **New chat**.
  3. **Repo** (two thirds) and **Branch** (one third) on one row. Repo: URL keyboard, no spell check, no auto-capitals; prefilled from the chosen chat's latest task, else `warpcore.taskRepo`; checked when focus leaves it (https, outside this server, no login: the server's own `TaskRepo` schema), error "Use an https address outside this server, with no login in it." Branch: `main`, checked against the schema too ("That isn't a branch name.").
  4. **Alias**: single-choice `FilterChipGroup` while there are four aliases or fewer (three in this world: General, Coding, Strongest), else a `FieldRow` with **Change** opening an `AdaptiveMenu` of radio items. Starts on coding. Helper "Tasks never use a provider that may train on prompts." No field when the aliases can't be read (the server then picks coding).
  5. **Budget cap**: `TextField`, leading `$`, trailing `/ 10`, decimal keyboard. Starts at `GET /api/spend/caps`'s per-task cap, `2.00` when that read fails. $0 to $10 in whole cents, else "From $0 to $10, in whole cents." Helper "Stops at the cap."
  6. **Review**: a fixed `FieldRow`, value `Always`, description "You check the plan before it starts, and review the changes before anything lands." No toggle.
  7. **Plan**: only from New task from this one: `FieldRow` `04 steps // from <title>` with **Clear**.
- Footer: **Cancel** (secondary) and **Plan** (primary, `list--checked`). While Plan is off it stays focusable and its line reads "Needs a task and a repo." or the first field's error (Unicron's `disabledReason`).
- Cmd/Ctrl+Enter presses Plan. Errors are tied to their fields and said as they appear (TextField's own `role="alert"`).
- Compared with D05 (graphite and stone): same dialog, header, field look, chip row, the cap field and the footer with one primary. Differences, all from the brief: Workspace and Risk left out; Repo and Branch added; the toggle is the fixed Review row; the button reads Plan with its list icon, not "Start task". The dialog is taller than the drawn 596 (Repo/Branch and the helpers), so on a 900 px window it sits 24 from the top.

### New task, phone (drawn: Mobile 09)
- A full screen at `/tasks/new`: F6's `DetailChrome` with a `close` FloatButton ("Close"), the centred "New task", and a primary `checkmark` FloatButton named **Plan**. No bottom row. The fields stacked in the same order; Repo and Branch are two rows; Field Rows `stacked`; the chat picker is a sheet.
- How it gets there: `NewTaskLayer` on a compact screen hands over to `/tasks/new` (it seeds the draft with its chat or earlier task, closes itself, and navigates). So every way in (create on Tasks, quick create, B1's panel, New task from this one on a phone, a link) lands on the same screen. `tasks-section.tsx` draws it as a pushed detail over the list; from 600 px `/tasks/new` still opens the dialog over the list and the address becomes `/tasks` (unchanged).
- Close keeps the draft and goes back. After Plan the screen's address is replaced by the task's, so Back from the task is the list, not the form.
- Off: the checkmark is `aria-disabled` and tied to a visible line at the foot of the form ("Needs a task and a repo."); pressing it shows the field errors. Compared with M09: same top row, same field order and look; Workspace, Risk and the toggle as on desktop.

### Flow (both)
- New chat: the chat is made first (`POST /api/sessions`, named after the task's first line, 60 characters, `personal`), and the Chat field switches to it, so a retry never makes a second chat. Then `POST /api/sessions/<id>/tasks` (planned), the form empties, closes, and the task opens on its plan (`openBeside("task", id)` on desktop: `/tasks/<id>` until B5's pane; `/tasks/<id>` with replace on a phone).
- Sent: `instructions`, `repo`, `policy: auto`, `urgent: false`; `plan` from an earlier task (unless cleared); `alias` when it isn't the server's default (coding); `spendCapUsd` when it differs from the per-task cap the form started on (see question 2). 
- Sending: fields locked, Plan `loading` (desktop) or `aria-busy` (phone). A refusal: `Banner tone="critical" size="compact"` above the footer in the server's words; everything typed stays, the made chat stays chosen.
- The draft lives in a small store in `new-task.tsx`, shared by the dialog and the phone screen: closing any way but Cancel keeps it until a task is planned or the page reloads; Cancel discards it.

### New task from this one (U-11)
Stopped and Failed tasks hand the whole task to the form: instructions, chat, repo and branch, alias, cap and plan (`04 steps // from <title>`, **Clear**). The plan is sent as it was.

### Plan review (U-12): TaskDetail's planned state (`tasks/task-plan.tsx`)
- Head (A1's): `Planned // snds/vale // main`, the title. Then What was asked (A1's rule: the instructions less the title and the plan's own lines; left out when nothing remains).
- `SectionHeader` **Plan** with the count, then an `ol` named **Plan** of `TextField`s that grow with their text (48 px at least), 8 apart: the two-digit index in the leading slot, a ghost `close` named **Remove step N** in the trailing slot. 500 characters a step. Remove at one step: off, focusable, tied to "A plan needs one step." **Add step** (ghost, `add`): off at 30 with "30 steps at most."
- **Runs with** (A1's), open here: Alias, Cap, Context (Show opens the workspace context).
- Buttons under the content (desktop and medium, and beside a chat): **Start** (primary, `play`), **Cancel task** (secondary, `close`), **Open chat** (secondary). Start's line when off, under the buttons and tied to Start: "Every step is empty." or "Tasks can't run on this server yet." (the list read's `available`).
- Start saves changed steps with `PATCH /api/tasks/<id>` (empty ones dropped), then `POST …/start`; the screen turns into the running detail. While it works: steps locked, Start `loading`. A failure: one critical line above the buttons in the server's words; the steps stay.
- Cancel task: A3's `CancelTaskAsk` ("Cancel this task?", focus on **Cancel**), then the toast "Cancelled <title>"; the screen turns into the stopped task.
- Keys: Enter moves to the next step (from the last, to Add step); Shift+Enter is a new line; Cmd/Ctrl+Enter presses Start. After a remove, focus moves to the step that took its place (the next, or the one before when it was the last); after Add step, to the new step.
- Phone: its own `DetailChrome`: Back ("Back to Tasks"), ⋯ "Task actions" with **Open chat**, an extended neutral **Cancel task** (`stop--filled`) and an extended primary **Start** (`play`). Never yellow: no needs-you shape (question 11 of the brief).
- Compared with A1's interim card: every control kept (steps, Remove, add, context, cap, Cancel, Start); the card is now the detail screen; "Step" is **Add step** and "Cancel" is **Cancel task** (brief 5.1), and Cancel task now asks first. `PlanCard` itself is untouched: `task-pane.tsx` (the old panel) still uses it until the integrator deletes it.

## Files
- Changed: `tasks/new-task.tsx` (rewritten), `tasks/task-detail.tsx` (planned state; no other state touched), `tasks/tasks-section.tsx` (**outside my listed paths, in lane A**: `/tasks/new` on a phone draws the full screen instead of turning into the dialog), `tasks/tasks.test.tsx`, `e2e/tasks.e2e.ts`, `e2e/shots/scenes/tasks.ts`, `e2e/shots/world/tasks.ts`. New: `tasks/task-plan.tsx`, `docs/help/tasks.md`.
- **Foundation-owned, one locator** (my change forces it): `e2e/phone-chrome.e2e.ts` "a tap on create makes the section's thing": `page.getByRole("dialog", { name: "New task" })` → `page.getByRole("form", { name: "New task" })`, because on a phone New task is now a screen, not a sheet. The integrator resolves it.
- **Seams.** `NewTaskLayer({ open, onOpenChange, sessionId?, from? })` keeps its props; `from` now also reads `id`, `title`, `plan`, `alias` and `spendCapUsd` when given (old callers pass three fields and still work). New exports: `NewTaskScreen` (the phone screen, lazy in tasks-section), `seedDraft`, `resetNewTaskDraft` (tests), `capValue`, `firstLine`. `TaskDetail({ taskId, layout, auto? })` unchanged. Names kept: **New task** (dialog and form), **Task**, **Chat …**, **Repo**, **Branch**, **Plan**, **Start**, **Step 1**, **Remove step 1**, **Cancel task**, **Open chat**, list **Plan**.
- Lane B's `conversation-panel.e2e.ts` "New task starts on this chat" still passes unchanged: it expects the request without `alias` and `spendCapUsd`, which is what the form sends when both are the server's own (coding, the per-task cap).
- World: `TasksWorld` gains `tasksUnavailable?` (the list read's `available` false) and `refuseNewTask?` (a `POST /sessions/:id/tasks` handler that answers 400 with those words; with no flag it answers nothing, so an unexpected Plan fails the picture). `REFUSED` holds the server's real sentence from `apps/api/src/tasks/routes.ts`.
- Scenes: `task-new` (screen `new-task`, now three sizes, a chat picked, repo filled from it, the Figma task typed), `task-plan` (screen `plan`, three sizes); new `tasks--new-task-chat-picker`, `tasks--new-task-refused`, `tasks--new-task-from-this-one` (scrolled to the Plan row and the footer), `tasks--plan-start-off`, `tasks--plan-cancel-confirm`.

## Tests
- **Unit (`vitest run src/tasks`): 90 pass** (A3 left 71). New: fields in order with Plan off and its reason; title mirror and overline; the repo checked on blur (http, localhost, a login); a cap out of range refused before sending; a refusal after New chat leaves exactly one chat (`createSession` once) and keeps the made chat; alias and cap sent only when they differ; New task from this one fills every field and sends the plan; Clear drops it; the draft kept when closed and discarded by Cancel; the plan: fields with number and Remove, Runs with open, one primary; edit, add, remove with focus to the step that took its place; Enter to the next step; Remove off at one and Add step off at 30 with their lines; Start PATCHes (empty steps dropped) then starts, and starts without a PATCH when nothing changed; Start held for every step empty and for a server that can't run tasks; a failed start in the server's words; Cancel task asks with focus on Cancel; the planned detail has no needs-you shape. The file now mocks `useConversation` (for the chat picker) and loads the real `new-task` with `vi.importActual`; TaskDetail's tests still see the mocked layer.
- **Browser (`e2e/tasks.e2e.ts`): 80 pass** (A3 left 68). Changed: the workspace-context test now finds the context in Runs with's Context row and its **Show** (the chip is gone from the plan); the phone New task from this one lands on `/tasks/new` with the plan row. New (12): a refusal after New chat leaves exactly one chat (`session`, `refused`, `create`); the repo checked on Tab, the cap refused before sending with Plan focusable and off; the draft kept on Escape and discarded by Cancel; New task from this one sends the plan; plan edit/add/remove with focus, then Cmd/Ctrl+Enter sends PATCH then start; Cancel task asks, focus on Cancel, then the toast; phone: the full screen (Close, title, primary checkmark with its reason, the picker as a sheet, Close keeps the draft, Plan makes chat then task, Back is the list), axe on it; the plan's phone bottom row (extended neutral Cancel task, extended primary Start, one primary on screen), axe; axe on the plan and the dialog in both grounds on a laptop.

## Unicron gaps
1. **`FilterChipGroup` puts `aria-describedby` on its wrapper**, not on the `radiogroup`, so the Alias helper isn't read with the chips. Screen: New task, Alias.
2. **`Button disabledReason` in a dialog footer** widens the button's slot to the line's width and the footer aligns its buttons at the top, so Cancel and Plan stand at different heights while Plan is off. A footer-level reason line (or the reason under the whole footer) would fix it. Screen: New task, footer. On the plan screen the app draws the line itself under the buttons, tied with `aria-describedby`.
3. **A form-size dialog's footer scrolls with its body.** With a long task and the Plan row, Plan sits below the fold of a 900 px window until the body is scrolled. A sticky footer option (as `SheetFooter sticky`) would keep the one primary in view. Screen: New task from this one, desktop.
4. **`FloatButton` has no off look while focusable, and no `loading`** (A1 gap 1, A2 gap 1): the phone's Plan checkmark and Start look enabled while `aria-disabled`, and show no spinner while sending. Their reason lines are visible on the screen.
5. **`DetailChrome` (F6) can't pass `titleAs`** to TopBar, so the phone New task's "New task" is a `p`, not the screen's `h1`. The form is named New task. Shell ask, not Unicron.
6. Still open: A1's, A2's and A3's.

## Asks of other owners
1. **F7 / integrator: the needs-you strip on a full-screen form.** `ShellStrip` hides only in the Chat section. On `/tasks/new` (phone) the yellow strip for another task floats at the foot of the form, where M09 draws nothing, and covers the Review row until scrolled. Proposed: hide it while `/tasks/new` (and C3's New doc screen, if it becomes one) is on screen, as in a chat. It shows in `tasks--new-task*__phone` pictures for now.
2. **Integrator:** `PlanCard` in `task-block.tsx` is now used only by `task-pane.tsx`; delete both together.

## Left out, and why
1. **Workspace and Risk** (drawn): no data; a task takes its project from its chat. **Ask before merge** toggle: always on, so a fixed row.
2. **Urgent**: the API takes it, the brief leaves it out (question 21); the form sends `false` as before.
3. **A Cancel on the phone screen**: the brief's phone form has close and the checkmark only; close keeps the draft (4.0), so there is no one-press discard on a phone (question 3).
4. **The drawn "Start task" word**: a task can't start before its plan is checked; the button is Plan.
5. **Context row on the plan when the server has no Synapse link**: absent, as A1's Runs with does.

## Questions for Sean
1. **Phone New task is a full screen at `/tasks/new`**, so opening it from a chat moves to the Tasks section (Back returns to the chat). Fine, or a full-height sheet over the chat?
2. **What the form sends.** The alias is sent only when it isn't coding, and the cap only when it differs from the per-task cap the form showed, so the server applies its own defaults otherwise (they are the same values). When the caps read fails the form shows $2.00 and, left alone, the server applies its own per-task cap. Fine, or always send both?
3. **No discard on a phone.** Close keeps the draft (brief 4.0); there is no Cancel. Add a "Discard" to the ⋯ of the top row?
4. **What was asked on the plan** is left out when the instructions are only the title and the plan's lines (A1's rule), which is the usual case. Show the instructions in full there instead?
5. The plan's steps are shown as the planner wrote them (often lower case); A2 capitalises them only in the read-only Steps rows. Capitalise in the fields too?

## Not verified
- Real phones, touch and screen readers.
- The phone screen inside B1's panel flow and B5's pane after the merge (only the old panel and the create button open the form today).
- CI. Nothing pushed.

## Verification

From `/home/user/wt/warpcore-tasks`, `WARPCORE_E2E_PORT=5291` (artifact host 5292; both free when checked, every server stopped with its run). Machine load 26 to 31 (other lanes).

| Check | Result |
|---|---|
| `pnpm check > SP/wc/a4-check.log` and `a4-check2.log` | **exit=1, twice**, both only in unit steps of files this slice does not touch, at load 11 to 31: API "Hook timed out in 10000ms" (monitor, pause, work, sources, gaming, tasks; docs search once) and web timing tests (shell.test.tsx twice; conversation and shell-columns once). A1, A2 and A3 saw the same. So each step was run alone, on the committed code: |
| `pnpm typecheck`, `pnpm lint:tokens` | pass |
| Web unit tests, all | **478 of 478** (`src/tasks`: 90 of 90) |
| API unit tests, `--no-file-parallelism` | 636 passed, 1 skipped |
| Other packages + release manifest test | pass |
| `pnpm build`, `pnpm perf:bundle` | pass: initial JS **363.6 of 367.5**, CSS 37.2 of 38.5, largest lazy 438.1 of 451.5, total 2269.2 of 2319.5. No budget raised. |
| `pnpm ds:ratchet` | OK: classNameOverrides 2, lookAlikes 0, no growth |
| Look-alike script | 0 lines |
| className on a Unicron part | none, by reading |
| `pnpm a11y` (every browser test), one full run with the port set | **584 of 584** |
| `e2e/tasks.e2e.ts` + `phone-chrome` | 93 of 93 before the last fixes; the 16 A4 tests again after them, 16 of 16; `conversation-panel` + `routes` + `shell-keys` + `phone-chrome` 114 of 114 |
| `pnpm shots --out SP/shots/after/warpcore/a4 -g 'tasks--new-task\|tasks--plan\|task-new\|task-plan'` | 42 of 42 (phone, desktop, medium; light and dark) |
| `SHOTS_SEAN_OUT=SP/shots/built/warpcore pnpm shots --sean -g 'tasks--new-task\|tasks--plan'` | 28 pictures; plus `--sizes desktop -g tasks--list-planned`, 2 |

### Pictures looked at
- `tasks--new-task` beside `desktop-05-tasks-new-task.png`, `stone-desktop-05-tasks-new-task.png` and `mobile-09-tasks-new-task.png`: same dialog shell, overline, mirrored title, field look, chips, cap, footer; the scrim reads as drawn in both grounds. Phone: same top row (close, centred "New task", primary checkmark), fields stacked in order. Differences are the brief's (fields) and the shell's strip (ask 1).
- Chat picker (popover on desktop, sheet on phone), refused (compact critical Banner above the footer), from this one (desktop scrolled to the Plan row and the footer; phone as it opens, since the phone's top row steps aside on scroll), plan, start off (the line under the buttons, which keep their places), cancel confirm (focus on Cancel), in both grounds.

## rules.md §12 self-check (by eye, both grounds)
- One primary per layer: the dialog's Plan (the top bar's New task sits under the scrim); the phone screen's checkmark; the plan's Start (desktop), the extended Start (phone; the e2e checks one visible primary); the Cancel task sheet's destructive yes.
- No yellow from these screens: the planned task has no needs-you shape (the unit test checks it). The shell's top block or strip for another task shows as F7 draws it (ask 1).
- No live colour. Selected alias chip is the inverted chip. Text on the 4 px grid from Unicron's roles; spacing from the scale (fields 24 apart, steps 8, buttons 12); widths from the dialog's `form` size and the frame. No glass, no gradient, no literals, no className on a Unicron part (by reading); look-alike script 0 lines; DSA ratchet OK (overrides 2, look-alikes 0).
