# Warpcore A1: a task's detail while it runs or waits on you (question, hold, proposal)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane A, slice A1, worktree `/home/user/wt/warpcore-tasks`, branch `wt/warpcore-tasks`, on Unicron 1.0.0-pre.2. Drawn: Mobile 07 (`37:944`), Mobile 10 (`37:1425`); briefs U-13, U-14 and U-15's detail parts. For lane A (A2 to A5), lanes B and C, the integrator and Sean._

## Summary

- **Built.** `TaskDetail` (page and beside) for the live and waiting states, by U-15's "Detail by state": the head, What was asked, Runs with, Steps (rows open their trace), Activity, Spend, the live run row, the game badge, stopping, gone. `TaskNeedsYouBlock` is now one Unicron block for a question (`AgentPrompt`), a hold and a proposal (`NeedsYou`). Phone: F6's `DetailChrome`. Desktop and medium: buttons under the content, the block at the foot of the column, always in view.
- **Commit:** `324bfd3` on `wt/warpcore-tasks` (on `006c543`). **Not pushed.**
- **Pictures for Sean** (phone, 2x, graphite and stone): `SP/shots/built/warpcore/drawn/tasks--detail-{needs-you,running}__phone__*.png` and `SP/shots/built/warpcore/undrawn/tasks--detail-{question,hold,paused-game,stopping,gone}__phone__*.png`. Desktop and medium (1x) are in `SP/shots/after/warpcore/a1/` only; the list beside them is still F4's interim one, so A3 sends the desktop ones.

## Built, screen by screen

### Every live and waiting state
- **Head:** `AppFramePageHead size="sm"` (a `PageHead` beside a chat): overline `<State> // <repo> // <branch>` (`Needs you // snds/lockdown // main`; `Stopping` while a stop is under way), then the title. No `SEA-51`, agent or risk.
- **Runs with** (`tasks/runs-with.tsx`): `SectionHeader collapsible level 3`, shut to `Coding // $2.00 cap // 02 files`; open: Alias, Cap, Context (Field Rows). Context's **Show** opens `AdaptivePopover` "Workspace context" (a sheet on a phone): skill Badges, files with token counts, "N more didn't fit". No Context row without Synapse; locked/none/unreachable say why in the row's description. A running task adds Asked (its instructions).
- **Phone:** `DetailChrome`: Back ("Back to Tasks"), a `⋯` FloatButton opening `AdaptiveMenu` "Task actions" with **Open chat** and **Patch** (when the task has a diff; fetched on press). No Pause anywhere.
- **Desktop / medium:** buttons under the content (secondary); the needs-you block below the scroller, at the foot of the column. Medium's back is the frame's own (tasks-section, unchanged).

### Running, queued, thinking (drawn: Mobile 10, Desktop 03's right column)
Live `ListRow`: `Running 04:12` (ticks on the device between looks), meta `$0.42 OF $2.00 // STEP 3 OF 4`, status `Live`, a cell per plan step. Runs with (shut). Activity: `LogRow`s from the trace (`14:23 Added harness/…`), the newest six, **Show all** past that. Desktop: **Stop**, **Open chat**. Phone: extended neutral **Stop**, no primary. Compared with `mobile-10-tasks-running.png`: same order and parts; the run bar has a cell per step (4), not 32; no Pause; the overline names repo and branch, not `SEA-48 // Workspace // Codex`.

### Needs you, a proposal (drawn: Mobile 07, Desktop 01's right column)
What was asked (the instructions without the title and the plan's own lines; three lines, Show all; left out when nothing remains), Runs with, Steps (indexed rows with the plan's real numbers: Done, `Running` in live ink, Needs you, Failed, Stopped, Next on the first not begun; a row opens its trace under it: summary, files, last command line, the marks after it as `LogRow`s), Spend (`$1.18 of $2.00`, segmented `Progress tone="budget"`: warns past 70%, critical past 90%). The block: `NeedsYou` "Awaiting your review // 06 files // +1", body the proposal's summary, solid **Review diff** (to `/tasks/<id>/review`), text **Stop task**. Desktop: **Open chat** above the block. Phone: extended **Stop**, primary arrow named **Review diff**. Approving never happens here; the drawn "Your review" / "Merge" rows and `128 / 128 pass` are left out (not plan steps, no data).

### Needs you, a question (U-13)
`AgentPrompt` in the needs-you look, `layout="inline"`, `role="group"` named "Question from the task". Overline `Question // denies in 28:14` (`45 S` under a minute) counted from `expiresInMs`; `// +1` when more wait. Permission: solid **Deny** (`safe`, key N), text **Allow once** (Y), **Always for <projectTag>** (3, a standing grant: its key works only with focus inside the question; "this project" past 24 characters or with no tag). Open question: "Your answer" (two rows), solid **Reply**, text **Deny**. Opening the task's screen moves focus to Deny unless someone is typing; a question that arrives later takes focus only when nothing has it (Unicron's own rule). Time left is said on arrival, at 5 minutes and at 1 (a polite status line). At zero the block goes quiet, marked denied, until the server's next look removes it; Activity says "No answer in time: denied". Phone: the block is the first thing under the title, options in place. Desktop: **Stop** and **Open chat** above it.

### Needs you, a monitor hold (U-14)
`NeedsYou` "Monitor // BND-001 // MON-0007", body the hold's title and "Triage opens Claude Desktop, with the prompt filled in.", solid **Triage**, text **Go on** only when `resumable` (loading while it works).

### Paused for a game, moved for a game (U-14)
In the run row, after its title: a neutral `Badge` with `game--console`, "Paused for a game" or "Moved to <alias>", named by the full sentence. Not in the live colour. Stop still works.

### Stopping (U-14)
Stop is one press, asks nothing, and keeps its word with `loading` (`aria-busy`, still focusable) until the server says the run ended; the overline and the run row say Stopping. A second press sends nothing.

### Gone
`EmptyState` overline "Tasks", "That task isn't here any more." Phone keeps Back.

### Planned and ended (not this slice)
Planned still shows today's plan card (A4). Done, stopped and failed show today's outcome, result link, Changes (with Accept/Reject only at the review) and RunTrace (A2), under the new head.

## Files

Changed: `tasks/task-detail.tsx` (rewritten), `task-block.tsx` (`TaskNeedsYouBlock` rebuilt; `PlanCard` untouched), `task-question.tsx`, `monitor-hold.tsx`, `gaming-mark.tsx` (`GamingBadge`), `trace.tsx` (step numbers, `activityOf`), `task-status.tsx` (`SpendBar` segmented, `spendWords`), `context-chip.tsx` (helpers exported; the chip stays for the plan card). **New:** `tasks/runs-with.tsx`: the Runs with row lives in its own file because inside `context-chip.tsx` it rode into the first load through the chat panel's plan card (initial JS 371.4 of 367.5); split out, initial JS is **366.8 of 367.5**. Tests: `tasks.test.tsx`, `context-chip.test.tsx`, `monitor-hold.test.tsx`, `e2e/tasks.e2e.ts`; scenes `e2e/shots/scenes/tasks.ts`; world `e2e/shots/world/tasks.ts`. No hot file outside lane A touched; `task-pane.tsx` untouched.

## Seams (props unchanged)
- `TaskDetail({ taskId, layout })` and `TaskNeedsYouBlock({ task, more })` keep their props. The block now draws `more` (`// +1`) and still registers `useOwnNeedsYou`. It takes `TaskBlockHostProvider` as before (`listen`, `onChange`).
- Names that changed: on a phone "Back to Tasks" is DetailChrome's Back; on a desktop the detail keeps a small ghost "Back to Tasks" above the head (not drawn on D01; foundation-owned `routes.e2e.ts` relies on it, and it closes the task beside the list); at medium tasks-section still hides it for the frame's Back. "Back to the conversation's things" stays beside. Stop no longer turns into "Stopping". The orb (`img` "Working 1/2") is no longer in the detail. Accept/Reject are no longer in the detail while a proposal waits: they are at `/tasks/<id>/review`. `MonitorHold` takes `more`.
- `world/tasks.ts` exports `DETAIL_STATES` (a held, a game-paused and a stopping task, laid over the world only by the scenes that use them, so other areas' counts don't move) and `TASK.held/game/stopping/gone` (`GET /tasks/<gone>` answers 404).

## Tests
- Unit (`vitest run src/tasks`): 53 pass. New: head overline, running row and Activity, Stop one press and busy until ended, game badge neutral, proposal block (solid/quiet), Steps statuses and trace under a row, Spend warning level, question with Deny `data-safe`, hold, gone, `askedBeyond`, `stepStatuses`, `activityOf` timeout, `timeLeftWords`, Runs with (4), MonitorHold (5). The two Changes tests moved from TaskDetail to `TaskReview`, where Accept/Reject now live (the second then checks the ended task's Commit link in TaskDetail).
- Browser (`e2e/tasks.e2e.ts`): 27 tests. Changed: the long walk (run row instead of the orb), the stop test (one press, no dialog, label kept and busy, second press sends nothing). New: Deny focused on arrival and Y / N / 3 answering once / deny / always while Deny sits first; a key typed in a field answers nothing; axe + "at most one needs-you shape" for held, game-paused and review states in both grounds at laptop and phone; gone.

## Unicron gaps
1. **`FloatButton` has no `loading`.** The phone's extended Stop shows `aria-busy`/`aria-disabled` but no spinner while stopping. Screen: task detail, phone.
2. **`SectionHeader collapsible`'s hover wash drops the muted title under 4.5:1 on stone** (axe, with the pointer resting on "Runs with" after a click). The test moves the pointer away first. Screen: task detail, Runs with.
3. **`AgentPrompt`'s timer sits after the overline**, so `Question // denies in 28:14` needs the app to draw the time itself (with a `role="timer"` span) and pass no `expiresAt`; Unicron's own quiet-on-timeout and timer are then unused. Fix: a timer position or a `timerLabel` ("denies in").
4. **`AgentPrompt` names itself by its overline** (`aria-labelledby`); the brief's group name "Question from the task" needs `aria-labelledby={undefined}` from the host. A `label` prop would be cleaner.
5. **`AgentPrompt` announces only "Waiting for you"**; the 5-minute and 1-minute announcements are an app-level status line (C7's frame-owned announce region would be the home).
6. **`ListRow` `marks` vs `badge`:** a status badge in the trailing slot cuts the meta on a phone (`$0.18 OF $2.00 // STEP 2 …`); the game badge sits in `marks` after the title instead.
7. Still open: F3 to F7's.

## Left out, and why
1. **Patch on desktop while a proposal waits**: reachable on the review screen and the phone's overflow; no detail-level Changes part for a waiting proposal (U-15's proposal body has none; A2 builds Changes for the ended states).
2. **The list row's `// game` and `// monitor` meta** (U-14's list column): TaskRow is F4's final row and A3's list; not this slice.
3. **Steps for a running task**: U-15 draws Activity there, not Steps. Marks before the first step (a pre-step failure) show only in Activity.
4. **Pull to refresh / Check again** on the detail: no list here; A3 wires the list.
5. **Moved for a game** has no scene (its row and badge are covered by unit tests); the stand-in world has no migrated task.

## Questions for Sean
1. A held step reads "Needs you" in Steps while the monitor holds the task. Fine, or "Held"?
2. Plan steps are shown as the person wrote them (often lower case: "add the OPAQUE registration…"). Capitalise the first letter in the row?
3. The proposal block's title is `Awaiting your review // 06 files` (no `+212 −48`: that needs the diff read on every look). Read the diff for the counts?
4. The shell's running and needs-you strips still show on a task's own phone page for *other* tasks (F6/F7's rule). On a review screen with a primary below, that is three shapes at the foot area. Keep?

## Not verified
- Real phones and screen readers (the time-left announcements are checked as text only).
- Desktop pictures beside F4's interim list (A3 sends them).
- The beside layout inside B1's panel and B5's pane (only the old panel mounts it today).
- CI. Nothing pushed.

## Verification

From `/home/user/wt/warpcore-tasks`, `WARPCORE_E2E_PORT=5291` (artifact host 5292; both checked free, every server stopped with its run). Machine load 15 to 34 throughout (other lanes).

| Check | Result |
|---|---|
| `pnpm check > SP/wc/a1-check.log` | **exit=1, twice**, both only in unit-test steps of files this slice does not touch: API hook timeouts ("Hook timed out in 10000ms": monitor, pause, work, sources, gaming, tasks; once docs search) and web timing tests (conversation, command-menu, shell) at load 30+. F6 and F7 saw the same. So the steps were run one by one: |
| `pnpm typecheck`, `pnpm lint:tokens` | Pass (again after the last change) |
| Web unit tests, all | 440 of 441 in one run; the one (`conversation.test.tsx`, reading back) passes alone, 32 of 32. `src/tasks`: 53 of 53. |
| API unit tests, `--no-file-parallelism` | 636 passed, 1 skipped |
| Other packages + release manifest test | All pass |
| `pnpm build`, `pnpm perf:bundle` | Pass: initial JS **366.8 of 367.5** (0.7 KB left), CSS 37.3 of 38.5, largest lazy 438.1 of 451.5, total 2258.5 of 2319.5. No budget raised. |
| `pnpm ds:ratchet` | OK, no growth: lookAlikes 0, overrides unchanged |
| Look-alike script | 0 lines (baseline 0) |
| className on a Unicron part | None, by reading: plain wrappers only |
| `pnpm a11y` (all browser tests) | 519 of 533 in the full run. The 14: 11 artifact tests (that build baked the default artifact origin: a build without the port), mid-range phone perf (load), and two of mine, both fixed and re-run: `routes.e2e.ts:290` (the desktop Back, kept) and the long walk in `tasks.e2e.ts` (now waits for the question to settle). Re-run after the fixes, with a build on the right port: `tasks` + `artifacts` + `perf` 41 of 42 (perf at load 28), then `perf.e2e.ts` alone **pass**; `routes` and the long walk 9 of 9 with `--repeat-each 3`. Not re-run as one full pass after the last change. |
| `pnpm shots --out SP/shots/after/warpcore/a1 -g 'tasks--detail\|task-running\|task-question'` | 42 of 42 (phone, desktop, medium; light and dark) |
| `SHOTS_SEAN_OUT=SP/shots/built/warpcore pnpm shots --sean --sizes phone -g tasks--detail` | 14 pictures |

Scene names: the old `task-running` and `task-question` keep their names (Sean's screens are now `detail-running`, `detail-question`); the new ones are named `tasks--detail-*`. So the agents' pattern is `-g 'tasks--detail|task-running|task-question'`.

### Pictures looked at
- `tasks--detail-needs-you` (phone, desktop) beside `mobile-07-tasks-detail.png` and `desktop-01-tasks-needs-you.png`: same order (head, summary, Steps with indexed rows and right-hand statuses, the yellow block at the column's foot on desktop with one solid and one text action; phone: Back and ⋯ on top, neutral Stop left, primary arrow right). Differences, all from the brief: no task number or risk, the block on a phone sits under the title, Runs with and Spend added, no "Your review"/"Merge" rows, Stop for Pause.
- `task-running` (phone) beside `mobile-10-tasks-running.png`: same parts and order; four cells for four steps, not 32; Stop with its word, no primary.
- Question, hold, game pause, stopping, gone: phone in both grounds, desktop in graphite.
- rules §12 by eye: one primary per layer (phone Review diff arrow only on a proposal; the block's solid is its own); one yellow shape from this screen (the shell's strip for *another* task also shows on a phone, F7's rule, question 4); live colour only on a running row and a running step; no glass, no gradient. Long paths in Activity wrap at the line's end without a break point and touch the right edge on a phone (LogRow has no break-anywhere).
