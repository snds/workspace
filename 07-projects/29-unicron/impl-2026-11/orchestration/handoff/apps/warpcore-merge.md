# Warpcore merge: lanes A, B and C on one branch

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Integrator. Repo `/home/user/warpcore`, branch `claude/keen-ritchie-q2hgb2`. **Not pushed.** Port used: `WARPCORE_E2E_PORT=5591` (artifact host 5592); both were free when checked, every server was Playwright's own and stopped with its run, and nothing listens on them now. One hand-started artifact host (5692, for a debug curl) was started and stopped by me._

## Commits

| Commit | What |
|---|---|
| `0db75dd` | Merge lane A (`wt/warpcore-tasks`, A1–A5). No conflicts. |
| `bc0153c` | Merge lane B (`wt/warpcore-chat`, B1–B6). No conflicts. |
| `6bc1c20` | Merge lane C (`wt/warpcore-docs`, C1–C5). One conflict, `e2e/conversation.e2e.ts`: kept lane B's no-model test (Connect a model, Send off with its reason) with lane C's heading "Models" (`exact`). |
| `df47036` | Integrator fixes (below). |

Every "integrator resolves" locator edit that the lanes made in foundation-owned tests (`routes`, `phone-chrome`, `notices`, `search`, `install`, `shell` scene) merged cleanly as the lanes wrote them.

## Integrator fixes (`df47036`)

1. **Double heads beside a chat (B5's ask).** `TaskDetail`, `TaskReview` and `DocReader` in `layout="beside"` no longer draw their own overline, title or back arrow; the pane's `PageHead` is the one head. Nothing lost: the pane's task overline now reads `Task // Done // changes applied // snds/lockdown // main`; the review's way to its task is a ghost "← Task" (named "Back to the task"); the reader keeps Comments and its ⋯ menu as a right-aligned row. The pane's own **Patch** went, because the review has Patch on its Files header (two Patch buttons was B6's "beside-diff strict-mode flake"). Head words moved to `src/tasks/task-words.ts` (re-exported from `task-detail.tsx`) so the pane doesn't pull the detail chunk.
2. **Phone strip:** hidden on a full-screen New task (`/tasks/new`, A4's ask); the spend strips are dropped on `/spend` (A5's ask), so the next strip in order shows instead.
3. **`app-extension.css`:** the 25/20 rem stand-in for `--c-app-frame-beside(-min)` is gone; `workspace.tsx` reads Unicron's knobs (B5's ask).
4. **"Untitled chat"** everywhere: `UNTITLED = UNTITLED_CHAT`, four unit tests updated (B6's ask).
5. **Tests:** `conversation-panel.e2e` "a note … adds its text": Add to message is now in the note's menu (C3) with the toast "Added to your message, not sent" (real cross-lane break; the first full run's only failure). `docs.e2e` asks for nav "Chats" (B6). `tasks.test.tsx`: six head tests render `layout="page"` (the beside head moved to the pane) and one new test says the beside detail has no head or Back. Two phone axe tests (context sheets; model picker) now wait for the Chat sheet to finish leaving: axe read its half-faded text as low contrast (B6 saw this flake).
6. **Shots:** `chat--beside-canvas` types the canvas words in (it showed an empty canvas); `conversation` also takes the `short` size for the landscape picture.
7. **`.dsa/baseline.json`:** `classNameOverrides` 2 → 1 (what the tree has; tightening only).

## Check results

| Run | Result |
|---|---|
| `pnpm check` on the three merges (`merge-check1.log`) | exit 1: 693 of 694 browser tests; the one is fix 5's Add to message. Unit: web 544, api 636 (+1 skipped), all packages green; build, perf, ratchet OK. |
| `pnpm check` on the fixes (`merge-check2.log`) | exit 1: only the known API "Hook timed out in 10000ms" (monitor, pause, work, gaming, tasks) at load ~14 from other agents' runs. API alone `--no-file-parallelism`: 636 pass. |
| Steps after it (`merge-steps.log`) | 13 artifact failures: **my mistake, not the code**: I built without `WARPCORE_E2E_PORT`, so the build pointed artifacts at 5192. Rebuilt with the env: artifacts 18/18. |
| `pnpm check` (`merge-check3.log`) | exit 1: everything green except one browser test, the phone model-picker axe flake (fix 5); after the fix 32/32 with `--repeat-each 4`; context-sheet axe 24/24 with `--repeat-each 3`. |
| Final numbers | web unit 545/545; api 636/637 (1 skipped); browser 693/694 + the fixed one; perf: initial JS 344.8/369.5, CSS 38/38.5, lazy 438.1/451.5, **total JS 2316.5/2319.5 (3 KB left)**; ds:ratchet OK (className 1, look-alikes 0); `lookalikes.cjs`: 0 lines; typecheck and token lint clean. |

**No single `pnpm check` exit 0** on the final commit: its last full run failed only on the one test fixed afterwards (verified alone, repeated). The amended commit carries that fix. CI is the backstop.

## Walk and pictures

- 1x: all 730 scenes (phone, desktop, medium 820×1180, short) in `SP/shots/after/warpcore/merge/`, all taken; 206 more at **768×1024** in `SP/shots/after/warpcore/merge-768/` (medium patched to 768×1024 for that run only, then restored). Looked at as contact sheets, plus the after-merge scenes one by one beside CW01. Nothing overlapped, no screen on the old look, every scene's flow completed (each scene fails if the app asks for something unanswered).
- Sean's: `SHOTS_SEAN_OUT=… pnpm shots --sean --after-merge`: 524 taken, 2x. `SP/shots/built/warpcore/` now has drawn 114, undrawn 404, including the after-merge ones (`chat--workspace`, `panel-tasks`, `context-sheet`, `beside-task/diff/canvas`, `strip-*`, `panel-artifacts`, `context-artifacts`).
- Landscape (844×390): `drawn/chat--conversation__landscape__{graphite,stone}.png`.
- Moved out of Sean's folder to `SP/shots/built-superseded/warpcore/`: the other six `__short__` files and eight stale `drawn/chat--phone-composer*` from an older run (no scene makes them now).

## What a reviewer should distrust

1. **The beside-pane head decision** is mine: B5 asked for it, but A1/A2/C1 built heads for "beside". If Sean wants the seam's head instead, revert fix 1 and drop the pane's title.
2. **The canvas actions row beside a chat** sits on its own line under the pane head (see `chat--beside-canvas`). Better would be the reader's actions in the pane's head; that needs a seam prop.
3. **Total JS budget has 3 KB left.** The next slice will hit it.
4. **API hook timeouts and axe-during-animation** show up under machine load; I fixed two axe waits, not the API timeouts.
5. The 768×1024 walk was by pictures and scene flows, not by hand-clicking every control.

## Open issues (not done)

- Dead code left because tests cover it: `tasks/task-pane.tsx` + `PlanCard` (tested in `tasks.test.tsx`), `canvas/canvases.tsx` `Canvases`/`OpenCanvas`, `panel-state.tsx` `docId`/`requestDoc`/`pendingDoc`. Delete together with their tests in a slice of their own.
- Who's signed in still sits at the foot of the Chats column (B6): Settings doesn't show it yet and `shell.test.tsx` looks for it there.
- Names kept: menu "Conversation actions", complementary "Conversation list" (B6's optional renames).
- B3's model-picker popover width (420 vs the app-wide 384 `--c-popover-width`) not changed.
- Unicron gaps from all lanes stand (A5 Metric/Skeleton/StatusItem, B5 ArtifactCard selected contrast, PageHead focus, C2 toolbar triggers, C3 SheetGrabber, C4 ListRow on phone…); see each lane's hand-off.
- The workspace baton `07-projects/32-warpcore/SESSION-STATE.md` is not updated by me.
- Questions for Sean in A1–A5, B1–B6, C1–C5 stand unanswered.
