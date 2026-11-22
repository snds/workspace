# Warpcore A3: the Tasks list, list and detail on desktop, and row swipes

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane A, slice A3, worktree `/home/user/wt/warpcore-tasks`, branch `wt/warpcore-tasks`, on Unicron 1.0.0-pre.2. Drawn: Mobile 06 (`37:666`), Mobile 12 (`37:1714`), Desktop 01 (`38:756`), 03 (`38:1585`), 04 (`38:1928`), 06 (`38:2706`), States 01 (`51:5677`). Brief: U-15 (this slice owns it; A1, A2 and A4 build its detail parts). The `A4.md` and `A5.md` beside this file are stale "BLOCKED" notes from before the worktree existed._

## Summary

- **Commit:** `916fe06` on `wt/warpcore-tasks` (on A2's `04f3412`). **Not pushed.**
- **Built:** the root of the Tasks section: page head, chips, ordered rows with menus, phone swipes, every list state, the desktop split with the first row selected, Desktop 06's "Running now", Cancel task's question and toast (`tasks/task-cancel.tsx`, for A4 to reuse), pull to refresh and Check again, reselect, the Monitor entry.
- **Pictures for Sean** (2x, graphite and stone) in `SP/shots/built/warpcore/`:
  - `drawn/tasks--list__{phone,desktop}`, `drawn/tasks--list-nothing-waiting__{phone,desktop}`, `drawn/tasks--swipe__phone`, `drawn/tasks--swipe-stop__phone`
  - `undrawn/tasks--list-{waiting,empty,loading,failed,unreadable,capped}__{phone,desktop}`, `undrawn/tasks--list-planned__phone` (desktop waits for A4: its right column is today's plan card)
  - Catch-up, desktop, now that the list column is final: `tasks--detail-{running,failed,needs-you}` (drawn) and `tasks--detail-{question,hold,paused-game,stopping,gone,done,stopped}` (undrawn).
- **Agents' 1x pictures:** `SP/shots/after/warpcore/a3/` (phone, desktop, medium; light and dark). 58 pictures.

## Built, screen by screen

### The list (Mobile 06, Desktop 01)
- `AppFramePageHead` (`lg` on desktop and medium, `md` on a phone): overline `Tasks // 02 running // 02 waiting on you // 01 planned` (planned only when any), title "Tasks", count `/07` (`/200+` at the cap).
- Head actions: `Monitor // 03` (a ghost button, shown while the monitor holds anything, even after its banner is put away; opens today's monitor sheet until A5), and **Check again** on a phone.
- `FilterChipGroup scroll`, named "Show": All, Planned, Running, Waiting, Done, each with its count. Running covers queued, thinking, working and paused. The four add up to All.
- Order: what needs the person first, **the one waiting longest at the top** (the same order as the shell's needs-you block, so the first row is the task the block would show), then newest `updatedAt`.
- Rows: F4's `TaskRow`, with an overflow menu: **Open**, **Open chat**, and **Stop** (one press) or **Cancel task** (asks). Shown on hover and focus, always on touch; Menu key, Shift+F10 and right-click open it (Unicron's ListRow).
- Desktop: the list (fill, 774) and the detail (narrow, 534), split by the frame's rule. The first row is selected on arrival (`aria-current`), its detail beside the list; the address stays `/tasks`. That detail takes no focus, its question hears no Y/N/3 (so a stray key on `/tasks` answers nothing) and it has no Back button. A row the person opens works as before (`/tasks/<id>`).
- Medium: the list alone; a row pushes the detail (unchanged).
- Compared with D01 and M06: same order and parts. Differences, all from the brief: no index, no `SEA-nn`/risk in the meta; Planned chip added; on a phone **Check again** wraps under the title (head `actions`); a three-fact overline is cut at the phone's edge.

### Nothing waiting (Mobile 12, Desktop 06)
`EmptyState` `Waiting // 00`, "Nothing waits on you.", the body ending with the real count ("Two are running now.", left out at 0). Desktop and medium: **Show running** (sets the Running chip). Phone: no action, as drawn. Desktop's right column: `SectionHeader` "Running now 02" and the running rows (`TaskRow`, links).

### Other states (U-15 table, 4.0 conventions)
- No tasks at all: `Tasks // 00`, "No tasks yet.", body, **New task** (secondary). No detail column.
- Planned, Running or Done empty: "Nothing is planned." / "Nothing is running." / "Nothing has finished.", overline `<Chip> // 00`. Desktop right column: "Nothing open."
- Loading: the real head (`Tasks // Loading`, no chips) and five `Skeleton variant="row"` 20 px apart.
- A failed read with a last list: compact critical `Banner` "Tasks couldn't be loaded." with **Try again**, the list under it. With nothing: `EmptyState tone="critical"` with **Try again**.
- Capped: every count takes `+`, and the list ends with "Showing the newest 200."
- A failed Stop from a row: one critical line under the head, in the server's words.

### Swipes (States 01, phone only)
`SwipeRow` around each row with actions:
- Left: **Stop** (neutral, `stop--filled`) on queued, running, paused or waiting tasks; **Cancel task** (neutral, `close`) on a planned one, which opens the question. Neither runs on a full swipe (not `reversible`): the row opens and stops. No Pause.
- Right: one action, only when the task waits: **Review** (needs-you, to `/tasks/<id>/review`), **Answer** (a question), **Open** (a hold), **Plan** (neutral, planned). Each is `confirm: true`, so every way in only opens the screen. Starts 24 px clear of the edge (SwipeRow).
- Ended tasks: no swipe. Every swipe action is also in the row's menu (SwipeRow puts them first, then Open and Open chat).
- Two pictures, because opening one row closes the other: `tasks--swipe` (row 1, Review) and `tasks--swipe-stop` (the running row, Stop).

### Cancel task (`tasks/task-cancel.tsx`, `CancelTaskAsk`)
`ConfirmDialog` "Cancel this task?", "It ends before it runs. This can't be undone.", **Cancel** (focused) and destructive **Cancel task**; the yes calls the planned task's stop (the only call the server has, as PlanCard's Cancel does), then the toast "Cancelled <title>". A failure stays in the dialog. Props: `{ task | null, onOpenChange, onCancelled? }`. Named `CancelTaskAsk`: `CancelTaskDialog` counted as a look-alike of Dialog.

## Files
- Owned: `tasks/tasks-section.tsx`, `tasks/tasks-place.tsx` (rewritten), `tasks/task-cancel.tsx` (new), `tasks/tasks-state.tsx` (`useAllTasks`, `TASKS_CAP`), `tasks/task-row.tsx` (an optional `menu` prop, passed to ListRow; old props unchanged; Search still mounts it without one), `tasks/tasks.test.tsx`, `e2e/tasks.e2e.ts`, `e2e/shots/scenes/tasks.ts`, `e2e/shots/world/tasks.ts` (`CAPPED`).
- **Outside my listed paths, in lane A:** `tasks/task-detail.tsx`: an optional `auto` prop (no focus, no answer keys, no Back); `monitor/monitor-banner.tsx`: `useMonitorEntry()`.
- **Foundation-owned, one locator:** `e2e/routes.e2e.ts` ("Back and Forward…"): at `/tasks` on a desktop the region "Task" now holds the first row's detail, so `expect(openTask(page)).toHaveCount(0)` became `expect(openTask(page).getByRole("button", { name: /^Back/ })).toHaveCount(0)`. The integrator resolves it.
- Scenes: `tasks` (screen `list`), `tasks-needs-you` (screen renamed `list-waiting`), `tasks-empty` (screen renamed `list-empty`) keep their names; new `tasks--list-{nothing-waiting,planned,loading,failed,unreadable,capped}`, `tasks--swipe`, `tasks--swipe-stop`. Agents' pattern: `-g 'tasks--list|tasks--swipe|(light|dark) tasks$|tasks-needs-you|tasks-empty'`.

## Tests
- Unit (`vitest run src/tasks`): 71 pass. New: chip counts add up to All; order; overline and `/12`; `200+` on count, chips and foot; Waiting-empty sentence and Show running; empty states; failed with Banner and unreadable; loading; leading actions per state; Cancel task asks with focus on Cancel and then stops.
- Browser (`e2e/tasks.e2e.ts`): 68 pass (23 new; A2 left 45): chips add up and needs-you first; first row current beside the list with no Back, no focus taken, and N/Y answering nothing; desktop menu by Shift+F10 and right-click with Stop one press and Cancel task asking, then the toast; 200+ and the foot; Waiting-empty with Running now and Show running; a failed read keeps the list and Try again clears it; phone: full left swipe on running and on planned runs nothing (the tile does), a leading swipe only opens the review, an edge swipe does nothing; every swipe action in the row menu by keyboard (Shift+F10, ContextMenu); Check again reads again; axe for the list, nothing waiting and no tasks in both grounds at laptop and phone.

## Unicron gaps
1. **`EmptyState` pads itself 16 px** inside a desktop column whose edge is already the line: D06 draws "Waiting // 00" at x 48, ours is at 64. Phone is right. Screen: Tasks empty states (and Docs').
2. **`SwipeRow` closes any open row on a press elsewhere**, so States 01's two open rows at once can't be shown (fine as behaviour; the drawn frame is two pictures here).
3. **`SectionHeader` count has no `//`**: D06 draws `Running now // 03`, the part draws `RUNNING NOW 03`.
4. **`PageHead` actions on a phone** wrap under the title (Check again sits between the title and the chips). A trailing slot on the title's line for one small text action would match the drawn head better.
5. Still open: A1's and A2's.

## Left out, and why
- Pause (swipe and menu): no backend. Task numbers, `SEA-nn`, risk, agents in the meta: no data.
- The queued row says `+ Running` (F4's TaskRow treats queued as active; M06 draws "Queued"). Not changed here: TaskRow is final from F4 and the brief's Running chip groups them. Question 2.
- Desktop picture of `tasks--list-planned`: its right column is the interim plan card; A4/A5 send it.

## Questions for Sean
1. Within what needs you, the longest-waiting task first (the shell block's order), so the selected first row is the one the block names. Or newest first?
2. Should a queued row say "Queued" (as M06) rather than `+ Running`?
3. On a desktop `/tasks` shows the first task beside the list without changing the address, and that task takes no focus and answers no keys. Fine, or put its address in the bar?
4. At the cap every count takes `+` (`02+ waiting on you`), per the brief. Keep the plus on the small counts too?

## Not verified
- One `pnpm check` exit 0. Run once: exit 1, only in unit steps at load 35–38 (API "Hook timed out in 10000ms" in monitor, pause, work, sources, gaming, tasks; web timing tests in conversation, shell, command-menu; my 200-row unit test took 15 s, now given 30 s). Then each step alone, on the committed code:

  | Step | Result |
  |---|---|
  | typecheck, lint:tokens | pass |
  | web unit, all | 458 of 459; the one (`conversation.test.tsx`, "keeps what was read back") passes alone, 32 of 32 |
  | API with `--no-file-parallelism` | 636 passed, 1 skipped |
  | other packages, release manifest | pass |
  | build, perf:bundle | pass: initial JS 363.8 of 367.5, CSS 37.2 of 38.5, lazy 438.1 of 451.5, total 2265.6 of 2319.5. No budget raised. |
  | ds:ratchet | OK, lookAlikes 0, overrides unchanged; look-alike script 0 lines |
  | className on a Unicron part | none, by reading |
  | `pnpm a11y` | 562 of 574; the 12: 11 artifact tests (my build had been made without `WARPCORE_E2E_PORT`, so it baked the default artifact origin) and mid-range phone perf. Rebuilt with the port: artifacts + perf + routes 83 of 84, then perf alone **pass** (readyMs 4382 of 4650; it had read 4753 and 4981 at load 20–38). |
- Real phones, real touch (swipes are synthetic pointer events), screen readers. CI. Nothing pushed. All servers I started (5291, 5292) are stopped.

## rules.md §12 self-check (by eye, both grounds)
- One primary per screen: none in the list (the shell's New task is the top bar's); the detail beside it keeps its own (A1/A2). One yellow shape: the shell's needs-you block or strip, or the selected task's own block, never both (the selected task's block registers as its own). A swiped-open Review tile is the drawn yellow.
- Live colour only on running rows. Selected row primary-soft with the edge. Spacing from Unicron parts (head `below` chips; 20 px skeleton gap; 16 between Banner and line). No glass, no gradient, no literals.
