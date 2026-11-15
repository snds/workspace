# Warpcore A2: ended tasks and the review

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane A, slice A2, worktree `/home/user/wt/warpcore-tasks`, branch `wt/warpcore-tasks`, on Unicron 1.0.0-pre.2. Drawn: Mobile 11 (`37:1508`), Mobile 08 (`37:1180`), Desktop 02 (`38:1252`). Brief: U-15's ended states and Review (A3 owns the brief). For lane A (A3 to A5), lanes B and C, the integrator and Sean._

## Summary

- **Built.** `TaskDetail` for Done, Stopped and Failed. `TaskReview` rebuilt: at `/tasks/<id>/review`, and `layout="beside"` for B5's pane.
- **Commit:** `04f3412` on `wt/warpcore-tasks` (on A1's `324bfd3`). **Not pushed.**
- **Pictures for Sean** (2x, graphite and stone), in `SP/shots/built/warpcore/`:
  - `drawn/tasks--review__{phone,desktop}__*.png`
  - `undrawn/tasks--review-blocked__{phone,desktop}__*.png`
  - `undrawn/tasks--review-reject-confirm__{phone,desktop}__*.png`
  - `drawn/tasks--detail-failed__phone__*.png`
  - `undrawn/tasks--detail-{done,stopped}__phone__*.png`
  - A1's phone detail pictures were taken again, because step titles changed (see Steps).
  - The detail's desktop pictures show F4's interim list, so A3 sends them.
- **Agents' 1x pictures:** `SP/shots/after/warpcore/a2/`, at phone, desktop and medium, light and dark.

## Built, screen by screen

### Review (drawn: Mobile 08, Desktop 02)
- **Desktop (1024 px and up):** the review takes the whole content, as D02 draws it. To do this, `tasks-section.tsx` renders `AppFrameColumn aria-label="Task"` in place of list + detail. The split is two columns from 840 px of window: the files at `--c-app-frame-list` and the diff beside them (gap `--c-app-frame-split-gap`). Below 840 px the review is one column.
- **Head (desktop and medium):** `AppFramePageHead sm`.
  - Overline: `Review // 06 files // +34 −3`, counted from the diff.
  - Title: the task's title. D02's title is "6 files", but the task number has no data, so the title names the task.
  - Then the proposal's own summary line. There are no test counts.
- **Files:** a region named "Changes", with `SectionHeader` "Files 06" and **Patch** in the head.
  - Each file is a `ListRow`: the path in `TruncatedText cut="middle"`, the meta `+n −n`, and the state word Added, Modified, Deleted or Renamed.
  - The chosen file has `selected` (primary-soft and the edge). The first file is chosen on arrival.
- **Diff:** `DiffBlock` for the chosen file, with path, counts, state Badge, Wrap and Copy.
  - Its accessible name is "Diff of <path>", so the file list stays the only region named Changes. Foundation `routes.e2e.ts` matches "Changes" without `exact`.
  - In one column, choosing a file scrolls its diff into view.
- **Decision (desktop and medium):** **Reject** (secondary) and one primary, named by `applyAs`: "Push to <baseRef>", "Open pull request", or "Approve".
  - Blocked (`applyBlocked`): Button `disabled` + `disabledReason`. It stays focusable (`aria-disabled`), and the server's words show as a visible line tied by `aria-describedby`.
  - Approving is one press, with `loading`.
  - A failed approve shows one critical line in the server's words.
- **Reject:** `ConfirmDialog` "Reject these changes?" / "The task ends and nothing lands. The patch can still be downloaded.", with **Cancel** and a destructive **Reject**. Focus starts on Cancel. A failed reject shows its error in the dialog.
- **After either:** the task replaces the review (`navigate(…, replace)`). Beside a chat it goes through `openBeside("task", id)`.
- **Phone:** `DetailChrome` with:
  - back "Back to the task" (it decides nothing), title "Review", and a top action `download` named **Patch**.
  - bottom row: extended neutral **Reject** and extended primary with the `applyAs` word (question 5).
  - The blocked reason is a line under the summary (see gap 1).
- **No changes:** `EmptyState` `Review // 00`, "Nothing to review." **Gone:** the detail's gone state.

### Done
- Overline: `Done // changes applied // snds/unicron // main`, or `// changes rejected`.
- Body, in order: the outcome; then **Pull request** or **Commit** as a secondary link that opens in a new tab with `rel="noreferrer noopener"`; then Changes; then Runs with (shut); then Steps.
- Desktop: **Open chat**. Phone: a neutral `chat` named Open chat, plus ⋯ with Patch when there is a diff.

### Stopped
- Overline `Stopped // …`; the outcome; Changes when there is a diff; Steps.
- Desktop: primary **New task from this one** and **Open chat**.
- Phone: neutral `chat` and a primary `renew` named New task from this one.

### Failed (drawn: Mobile 11)
- A critical `Banner` titled "Failed", with the server's outcome as its body. There is no Raise cap.
- Then Changes when there is a diff, and Steps. The buttons are the same as Stopped.
- The drawn "Retry with $4.00 cap" and "Close task" are left out.

### Shared by the ended states
- **Changes:** `SectionHeader` "Changes NN" with **Patch** in its head. File rows are the review's own rows; a row opens its diff under it, read only (`aria-expanded`). Nothing is decided here.
- **Showing Changes:** Changes shows when the trace has a proposal. For stopped and failed runs it also shows when the trace changed files, because the API keeps a diff for those runs too (`runner.ts` 266, 271).
- **Steps:** A1's indexed rows. Two changes:
  - A step that never began on an ended task says **Not run**, as M11 draws it.
  - A row's title is the engine's own step title when the step began. Otherwise it is the plan's words with a capital first letter. This answers A1's question 2, and it is why A1's phone pictures were taken again.
- **New task from this one** opens `NewTaskLayer` with `from={task}`, lazy-loaded in the detail. Until A4, that fills instructions, repo and chat. `openCreate` cannot pass `from`, so the detail mounts its own layer, the way `task-pane.tsx` does.

## Files
- Changed: `tasks/task-review.tsx` (rewritten), `tasks/task-detail.tsx` (ended states, step titles, Not run), `tasks/tasks-section.tsx` (the review takes the whole content when side by side: **a file outside my listed paths, but in lane A**), `tasks/tasks.test.tsx`, `e2e/tasks.e2e.ts`, `e2e/shots/scenes/tasks.ts`, `e2e/shots/world/tasks.ts`.
- `trace.tsx` is unchanged. `runOf` is now used only by its unit test, since the detail no longer draws `RunTrace`; it is left for the integrator.
- No hot file outside lane A was touched.
- Seams: the props of `TaskDetail({taskId, layout})` and `TaskReview({taskId, layout, file?})` are unchanged. `Changes` changed shape: it is now `({task, inset})` and read-only. Only the detail imports it.
- World: `ENDED_STATES` (a done task with a pull request, a stopped task with a diff, and a proposal on a GitLab repo blocked with the server's real NOT_GITHUB words), laid over the world only by the scenes that use it. `TASK.shipped/halted/blocked`.
- Scenes:
  - `task-review` keeps its name, now drawn at three sizes. On a phone the first file is chosen; on a desktop the second, as D02.
  - `task-failed` keeps its name; its Sean screen is now `detail-failed`.
  - New: `tasks--review-blocked`, `tasks--review-reject-confirm`, `tasks--detail-done`, `tasks--detail-stopped`.

## Names changed (tests updated in this slice)
- Accept → Push to <branch> / Open pull request / Approve.
- The file state word Changed → Modified.
- The blocked reason was a tooltip; it is now a visible line.
- Reject now asks first.
- The Diff label (`getByLabel("Diff")`) → the region "Diff of <path>".
- On a desktop, the review is no longer beside the list.
- Kept: Patch, Reject, Stop, Open chat, "Back to the task", and the region "Changes".

## Tests
- **Unit, `vitest run src/tasks`: 61 pass.** New tests cover:
  - Review: summary and state words, the chosen file's diff, `+`/`−` marks on lines, the three applyAs words with one primary, a blocked approve that stays focusable with a visible tied reason and sends nothing, Reject asking with focus on Cancel, and one-press approve.
  - Ended: Done's overline, result link (new tab), read-only Changes, Runs with shut, and Not run; a Commit link; Failed's Banner with no Raise cap, a primary renew and a secondary Open chat; and New task from this one handing the layer `from`.
- **Browser, `e2e/tasks.e2e.ts`: 45 pass.**
  - The long walk now: Approve is blocked with a visible reason and stays focusable; Reject asks with focus on Cancel; Cancel decides nothing; Reject lands on the ended task.
  - New: Done, Failed and Stopped, and the blocked review, each with axe in both grounds at laptop and phone. New task from this one opens the real form, filled, on a desktop and from the phone's bottom row.
  - "Stop does not ask" is A1's test, unchanged and passing.

## Unicron gaps
1. **`FloatButton` has no off look while it stays focusable.** It dims only with native `disabled`, which takes it out of the tab order, and it has no `disabledReason` or `focusableWhenDisabled` prop. So the phone review's blocked primary is `aria-disabled` and tied to its reason, but it **looks enabled**. The bottom row's detail form also has no slot for a line above it, and the status strip already stands there. That is why the reason sits under the summary. Screen: review, phone, blocked.
2. **`TruncatedText cut="middle"` inside a `ListRow` title cuts twice:** it cuts in the middle and then again at the end (`packages/ui/src…ts/ui/badge.t…`). This happens at phone width, and on the desktop detail's 534 px column. Its canvas measure seems to differ from the rendered title role. Screens: review files (phone), Changes in the detail.
3. **`TruncatedText` joins the tab order when cut**, which inside a `ListRow`'s button would be a nested focusable. The app passes `tabIndex={-1}`, which works but is not documented. A `focusable={false}` prop is needed for use inside a control.
4. **`DiffBlock` names itself "Changes to <path>"**, which collides with a section named Changes. The app passes `aria-label`.
5. **`DiffBlock`'s header wraps** Wrap and Copy onto a second line at phone width (390).
6. **Shell or harness:** Playwright's scroll-into-view on a phone bottom-row button scrolls `app-frame-detail` (overflow hidden), which moves the absolute bottom row up. A tap does not do this. The reject-confirm scene uses `dispatchEvent("click")`. Keyboard focus there is not verified.

## Left out, and why
1. "Retry with $4.00 cap", "Raise cap" and "Close task": there is no retry and no cap change after a task is made (U-15).
2. Test counts ("128 of 128 tests pass") and "Approve merges into main…": there is no data. The button word says where the changes go.
3. "Request changes" with a note: the server takes only reject.
4. Activity on ended tasks: U-15 lists Steps only. The marks between steps (Stopped, Changes applied, and so on) open under a step's row.
5. The file list's `// schema` and `// text` tags (D02): there is no data.

## Questions for Sean
1. The desktop review head: the task's title as the title, with `Review // 06 files // +34 −3` above it. D02 has "6 files" as the title. Keep the task's name?
2. Blocked on a phone: the reason sits under the summary, not above the bottom row (gap 1). Fine until Unicron has a slot?
3. Step titles: the engine's own title once a step began, and otherwise the plan's words with a capital first letter. Fine?
4. Stopped and failed show Changes when the run changed files, from the diff the server kept. Should those offer anything beyond Patch? Today they offer nothing, since there is no endpoint to apply a stopped run's diff.

## Not verified
- One full `pnpm check` exit 0. Three runs gave exit=1, each only in `apps/api` unit files, with "Hook timed out in 10000ms" in monitor, pause, work, sources, gaming and tasks. The machine load was about 17, and A1 saw the same; no API file was touched. So the steps were run one by one, all on the final code:

  | Step | Result |
  |---|---|
  | typecheck, lint:tokens | pass |
  | API with `--no-file-parallelism` | 636 passed, 1 skipped |
  | web unit | 449 of 449 |
  | other packages | pass |
  | build | pass |
  | perf:bundle | initial JS **361.6 of 367.5** (was 366.8), CSS 37.2 of 38.5, lazy 438.1 of 451.5, total 2261.6 of 2319.5. No budget raised. |
  | ds:ratchet | OK, lookAlikes 0 |
  | look-alike script | 0 lines |
  | className on a Unicron part | none, by reading |
  | `pnpm a11y`, full run | 548 of 551 |

  The 3 failures in the full a11y run: mid-range phone perf (load), and two medium-width `routes.e2e.ts` tests. Those two were mine: "Changes" also matched DiffBlock's label. After the fix, `routes` + `tasks` + `perf` + `conversation-panel` ran **135 of 135**. A full a11y pass was not run again after that fix.
- Real phones and screen readers. CI. The beside layout in B5's pane, which only exists after the merge.
- `routes.e2e.ts`'s settings-providers test failed once under load and passed alone (not my area).

## rules.md §12 self-check (by eye, both grounds)
- One primary per layer: the review's applyAs button; the reject sheet's Reject; New task from this one on Stopped and Failed. The shell's needs-you strip or block for *another* task also shows (F6/F7, A1's question 4).
- Added lines are never carried by colour alone: each has a neutral wash plus `+` and `−` (decisions §11). The unit test checks the marks.
- Selected file: primary-soft with the edge, never solid. There is no live colour on these screens. There is no glass or gradient. Spacing comes from Unicron parts and the scale; widths come from `--c-app-frame-*` knobs.
- Compared with Figma:
  - D02: the same split, the selected second row, and the diff box with Reject then the primary under it. Differences: a back arrow above the head, the title is the task's name, and the words come from the server.
  - M08: the same order. The bottom buttons show words, and the strip is the shell's.
  - M11: the same order and the drawn bottom row (chat in place of close). The Banner is titled "Failed" with no Raise cap.
