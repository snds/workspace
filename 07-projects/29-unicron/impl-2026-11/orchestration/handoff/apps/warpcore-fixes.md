# Warpcore review fixes

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Repo `/home/user/warpcore`, branch `claude/keen-ritchie-q2hgb2`. **Not pushed.** Port: `WARPCORE_E2E_PORT=5791` (artifact host 5792). Both were free when checked. Every server was Playwright's own and stopped with its run._

## Each finding, in one line

### Must-fix

1. **D08 new chat centred (conversation.tsx).** Fixed. The centred mode and its settle animation are gone at every width. The empty state starts at the top of the column and the composer stays at the foot. The 3 tests in `shell-columns.e2e` that named the centred composer were rewritten for the drawn layout.
2. **CW M1 context strip at the top (phone).** Fixed, as far as Unicron allows. The strip is now an `AppFrameAccessory` in the bottom row, beside the tab bar shrunk to Chat. While it shows, the frame is pinned to its scrolled form (`AppFrame minimized`, `shell/primary.tsx`). Side effect: the top row hides its wordmark (the mark stays), as it does when scrolled. Unicron gap below. Test updated.
3. **M07 / CW M2 phone needs-you block.** Fixed. On a phone, a proposal's own screen has no block (its bottom row's Review diff is the one primary), so there is no duplicate Stop task. In the context sheet, waiting tasks are ordinary rows under "Waiting on you". The desktop and medium block is unchanged. Tests updated (`tasks.e2e` detail states, scene).
4. **Email at the foot of the chat list.** Fixed. The line and the `viewer` prop are removed. Settings now says "Not signed in" when nobody is (in the phone line and the desktop overline). Unit and e2e tests now look for it in Settings.
5. **Two primaries on one screen (U-12, U-15, U-25).** Fixed. A screen with its own solid action (a plan's Start, a review's Approve, New task from this one, About's update, any needs-you block) says so with `useClaimPrimary`. While it does, the top bar's create is a neutral `FloatButton` with the same name. New e2e test: one primary on a review, a failed task and a plan.
6. **BlockNote 25.5 px leading.** Fixed in `app-extension.css`. `.bn-block-outer` and `.bn-default-styles` now take `--type-response-leading`. Measured in the browser: 17 px / 28 px. Headings keep their own leading.
7. **Phone review: Tab scrolls the rows away.** Fixed at the cause, which was larger than reported. `DetailChrome` drew its rows inside the pushed screen's scrolling column, so a plain scroll moved them too (wheel probe: the bottom row went 724 → 424). The rows now portal to a host beside `AppFrameMain` (`DetailChromeHost`), placed first so the tab order is unchanged. New e2e test: Tab to Reject, then scroll; both rows stay put.
8. **Selected running row at 3.99:1 (stone).** Fixed with a stand-in in `app-extension.css`, next to the label-ink one. In a selected row's status, the live ink moves a quarter of the way toward body ink. New axe test: a selected running row, light and dark.

### Should-fix

9. **Top-tab index numbers.** Not changed. This is a Unicron gap (see below). It is a known difference on every desktop frame.
10. **Rail counts (CW04).** Not changed. Unicron gap.
11. **Tab counts change between tabs.** Fixed for Files: the diffs are read as soon as the panel or sheet shows, on any tab. Not real for the rest. Tasks and Artifacts already show their counts from the start, and they hide at 00. In the env-sheet scene "TASKS" has no count because that chat has no open tasks. Envs never has a count (there is no list to count), on every screen.
12. **Review: no split rule, no consequence line.** Fixed. `rule-l` and the split gap are now on the diff column. A line under Reject / Approve reads "Approving opens a pull request into main. Nothing lands from a swipe or a notification." The same line is in the phone summary (`approveConsequence`).
13. **Quick create 156 px wide.** Fixed. The menu's own knob is set to 240 (`--c-menu-min-width: calc(var(--spacing) * 60)`, on `[data-quick-create]`). Unicron has no named 240 menu width (gap).
14. **CW M2 / M4 sheets full height.** Partly fixed. On a phone the sheets now open at content height over a scrim (full height only on short screens). With today's lists the content reaches Unicron's sheet cap, so they still stand near the top. Drawn detents (55% / 70%, drag to full) are a Unicron gap.
15. **Phone chat head small; chips cut.** The title is fixed (`PageHead size="md"`, as Tasks and Docs). The chip row is not changed. Work is already outside the scroll group. The missing edge fade is a Unicron `FilterChipGroup scroll` gap.
16. **Overflow replaces the status word; chat-list stubs.** Not changed. This is Unicron's `ListRow` behaviour (gap). The 270 px stub is the F4 question below.
17. **Search rows indented 32.** Fixed. The phone results are now full-bleed (`SectionHeader inset`, no wrapper padding). The context sheet rows keep 32, because the 16 there comes from Unicron's sheet body (gap).
18. **Desktop back arrow over the detail head.** Fixed. Removed from the task detail beside the list. On the desktop review (which takes the whole content), the way back is a `FloatButton` "Back to the task" in the head's actions slot. Medium width still hides it, because the frame's back does that job.
19. **Phone Tasks head.** Fixed. On a phone the overline leaves the planned count to its chip, so it fits one line. Check again is a `FloatButton` (renew icon, same name) in the head's actions, beside the title. The chips now sit under the title. Unit test and scene updated.
20. **Column edges (D06 x 64, list 432 vs 402).** Not changed. The 16 px inset comes from `EmptyState`'s own inset, and the 432 comes from `--c-app-frame-list` (27rem). The drawn 402 is not on the 4 px grid. Both are listed as Unicron gaps and questions.
21. **M14 Spend rule and cap.** Real, not fixed. I tried `Metric size="hero"` on the phone. "$3.40" ran off the 390 px screen (Unicron's hero does not shrink, as its own comment warns), so I reverted it. A phone hero size is a Unicron gap.
22. **Two primaries (U-12/15/25).** Same as 5.
23. **BlockNote grid.** Same as 6.
24. **Phone Settings overview.** Mostly fixed. Providers are `ListRow`s (name as written, status Connected, opens the provider). The header now reads "All settings". Not done: a fact on each section row (Unicron's `SettingsSection` has no status slot) and Signed in at the very end (the frame has no slot after its list). Both are gaps.
25. **Middle truncation.** Partly fixed. The plan's Context value wraps (`FieldRowValue truncate="wrap"`), so "02 files // 3k tokens" is whole. The review's path showing both a middle cut and an end clip is Unicron `TruncatedText` inside `ListRow` (gap).
26. **Diff beside a chat plus the top block for the same task.** Fixed. `screenTaskOf` now counts `?beside=diff:` / `task:` as the task's own screen. The scene waits for the file rows and checks that no block shows for that task. Unit test added.
27. **Phone Search has no top row.** Not real as a defect. Mobile 13 draws a back button in the top row, and drawn frames are the target. Decisions §6 says otherwise, so it goes to Sean as a question.
28. **Needs-you strip next to a primary.** Fixed. On a phone, while the screen claims a primary, the strip drops its solid button (a tap still opens it). On desktop, item 5 makes create neutral whenever a needs-you block shows.
29. **Two heads for the same detail.** Same fix as 18.
30. **Swipe Review in yellow beside the yellow strip.** Fixed. Swipe actions are neutral and keep the needs-you word. Unit test updated.
31. **Label in name (Models, Add back).** Fixed. The Models mark is named `02 connected`, so the button reads "Models, 02 connected". The button is "Add back Mistral". Tests and scene updated.
32. **Perf budget left loose.** Fixed. `perf-budget.mjs tighten` set initial JS to 355.5 (was 369.5). Total JS has 3.7 KB left (2315.8 / 2319.5). The bff230c raise without Sean's approval is listed below.
33. **API `reason` required.** Fixed. `reason` is optional in the contract. When a server doesn't send it, the web uses the status's own `byHand`, so the two can be deployed in either order. New contract test. The field is still a backend change for Sean to note.
34. **Dead code.** Fixed. Removed `task-pane.tsx` and its 4 tests, plus `PlanCard`, `Steps`, `repoName`, `OpenCanvas` and `Canvases` (`canvases.tsx` keeps only `DOC_WORDS`). Also removed `docId`, `setDocId`, `showDoc`, `requestDoc`, `pendingDoc` and `clearPendingDoc` from the panel state. The live paths keep their tests: plan review, agent prompt, detail stop, paused badge. The one thing only the pane tested (the "moved for a game" mark) now has a `TaskRow` test.

## What stays open

- **Unicron gaps** (with the screen that needs each):
  - `AppFrameAccessory` placement in the row without scrolling (CW M1).
  - `TopTab` index outside the accessible name (every desktop frame).
  - `RailItem` count in its name (CW04).
  - Sheet detents (CW M2, M4).
  - `FilterChipGroup` scroll edge fade (M02 chips).
  - `ListRow` status kept beside the overflow button, and a selected live ink (D01 / D03, CW01).
  - `EmptyState` without its own inset in a list column (D06).
  - A 402 list width, or confirming 432 (D09, D02).
  - `TruncatedText` middle cut sized to its slot (review files).
  - `SettingsSection` status, and a slot after the list (M15).
  - A sheet body without its 16 px inset for full-bleed rows (CW M2).
  - A named 240 menu width (States 03).
  - A phone `Metric` hero size.
- **Stand-ins to remove** once Unicron fixes them: the selected-row live ink, the quick-create width knob, and the frame pin for the context strip.
- **Not verified by hand:** medium width and the 844 × 390 landscape (seen only through scene runs). On the desktop review, the close button wraps under a long title.
- Other dead code noticed (not in the finding): `ContextChip` (only its test uses it), and `FoldedRun` / `stepsDone` in `task-status.tsx`.

## Checks and pictures

- Commit **`167a774`** on top of `df47036`. Not pushed.
- **`pnpm check`: exit 0** on the committed tree (`SP/fixes/check4.log`). Unit tests: web 543, api 636 (+1 skipped), contracts 56, monitor 86, sandbox 82. Browser tests: 698 of 698. `ds:ratchet` OK. Look-alikes (`lookalikes.cjs`): 0. Perf: initial JS 344.8 of 355.5, CSS 38 of 38.5, lazy 438.1 of 451.5, total JS 2315.8 of 2319.5.
- Three earlier full runs each had one-off failures under machine load (load average about 10, from other agents). Each passed alone and when repeated:
  - `perf.e2e` LCP 4516 against a 4340 budget.
  - `phone-chrome` second press ("element not stable").
  - `shell.test` update-check spy.
  - The real failures (Settings heading locators, the routes back test) were fixed in the tests that named those controls.
- Sean's 2x pictures: all 524 scenes (`--sean --after-merge`) were taken again and copied into `SP/shots/built/warpcore/{drawn,undrawn}/`. The Spend scenes were taken once more after the phone hero was reverted. I looked at the changed screens at 1x and at a sample at 2x.

## Questions for Sean (from every Warpcore hand-off, de-duplicated)

**Shell and words**
1. Tab numbers and the Tasks count wait on Unicron. Until then, is the needs-you square ("Tasks, 2 need you") acceptable? (F3)
2. Near the spend cap: the warning mark in quiet ink, or words (`Spend // near cap // …`)? (F3)
3. Going to Settings or Spend closes the open chat (it reloads on return). Should the chat stay alive under every page? (F3; this also decides "Chat's root is the open chat")
4. On a phone, Search keeps Mobile 13's back button. Decisions §6 says lockup and Settings. Which one? (F6, fixes 27)
5. Inside a doc, Cmd/Ctrl+K makes a link, not the command menu. Keep? The keys list says "Cmd", not ⌘. (F5)
6. Search: Docs is shown as two sections (Canvases, Notes), at most 30 rows a section, no number on a chip whose search failed, and Esc goes back. Keep? (F5)
7. A new primary rule: the top bar's create turns neutral while the screen holds its own solid action or a needs-you block. Is that the rule you want? (fixes 5)
8. A finished strip for a failed or stopped task says `Failed 14:26`. On Docs and Settings the desktop needs-you block spans the full content width. (F7)
9. `scripts/shots.mjs` defaults Sean's folder to a scratchpad path that means nothing on your Macs. Drop it when the redesign ends? (F1)

**Chat**
10. On a phone, the context strip in the row pins the frame to its scrolled form, so the wordmark hides while a chat has context. Acceptable until Unicron can place a strip in the row unscrolled? (fixes 2)
11. Strip counts: `03 tasks` counts ended tasks too, while the Tasks chip counts only open ones. The empty Artifacts tab offers New canvas only. A chat with no project shows Project "None". (B4)
12. The beside pane's title at 24 px (CW06) rather than 32. Maximize hides the conversation. Bringing the list back closes the pane. (B5)
13. On a phone a canvas or note opens at `/docs/<id>?chat=`. The docs address: keep `?chat=` or allow a one-doc read (`GET /api/docs/<id>`)? (B5, C1–C5)
14. A missing chat keeps its address. Route words: "Your desktop", "Cloud", "Cloud, as a fallback", "Not recorded". (B2)
15. The model chip on desktop sits in the environment row. Two Connect buttons for an owner with no model. No scrim behind the picker. The picker's overline is `Chat // alias`. (B3)
16. The rail has no counts until Unicron fixes its names. The chat's head shows in every state, the rail included. Elsewhere leaves out ended tasks. (B1)
17. On a phone the chat list is the pushed `/chats` screen. On touch the ⋯ menu lists the swipes' actions first. Archiving the open chat goes to a new chat. A smaller empty title in the 270 px column? (B6)
18. The 270 px chat list: one-line titles beside a status word ("Promote…"). Two lines, or the status under the title? (F4)
19. A doc opens in Docs, not in its chat's panel. New chat forms make personal chats only. (F4)

**Tasks**
20. A held step reads "Needs you". Should it read "Held"? Capitalise plan steps in rows and in fields? (A1, A2, A4)
21. The proposal block's title has no `+212 −48` (the diff would be read on every look). (A1)
22. The desktop review's title is the task's name, not "6 files". On a phone, the blocked reason sits under the summary. Stopped and failed runs offer only Patch for their changes. (A2)
23. Needs-you order: longest-waiting first? Should a queued row say "Queued"? `/tasks` on desktop shows the first task without its address. Should every count at the cap take `+`? (A3)
24. On a phone, New task is the full screen `/tasks/new`. There is no Discard. The form sends only values that differ from the defaults. "What was asked" is hidden when it repeats the plan. (A4)
25. Spend's day is the UTC day. Alias bars are in ink, not primary. "Triage BND-001, opened". Outside clicks on Caps ask "Discard changes?" (A5)

**Docs and Settings**
26. H3–H6 as the overline (or `##`)? Diagram arrows in the identity colour. Underline and Strike live in a "More formatting" menu. (C2)
27. The empty Docs page has no page head. Phone docs: Edit, then Done; a new doc opens in Edit. Comments are beside the text by default. Comment and Reply are secondary. An empty comment shows "Write something first." (C1, C3)
28. Theme chips: System, Stone, Graphite. A source's risk as a word. On a phone, Add source and Add endpoint are full-height sheets. A phone section's TopBar shows back only. (C4, C5)
29. The Connected badge in the success tone. "Change name and models" is offered before a provider is connected. (C5)

**Process and budget**
30. Commit bff230c raised initial JS 367.5 → 369.5 KB without your approval line. It is now tightened to 355.5. Total JS has 3.7 KB left, so the next feature will need a raise or a cut. (fixes 32; F6 asked the earlier raise)
31. Backend change in this pass: `UpdateInstall.command.reason` (`no-helper` | `by-hand`), now optional. (fixes 33)
32. Cross-app open questions still stand: needs-you on every screen; the safe answer solid; the yellow when scrolled into the row; two text actions in a block; an approving phone button showing its word; relative or clock time in rows.

## Second pass

_Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. The verifier's eight findings on `167a774`/`0bb103b`, fixed at their causes._

| # | Finding | Result |
|---|---|---|
| F1 | Desktop new chat sat centred | **Fixed.** `chat/context-panel/workspace.tsx`: a new chat (no session) beside the pinned chat list drops `mx-auto` and starts at the column's left edge, 24 px after the list, as Desktop 08 draws it (section x 354, overline x 366, composer x 354–1074 at 1440). An open chat with its panel at the rail **stays centred**: cw-04 draws it centred between the list and the rail (474–1194), so lining the new chat up with the open chat's head would break cw-04. Focus (no list, cw-05) stays centred. Medium width unchanged. |
| F2 | Phone context strip | No change. The hidden wordmark is listed below with the Unicron gap. |
| F3 | Mobile 07 / CW M2 | No change needed. |
| F4 | Chat list foot | The stale comment about the signed-in line is removed. |
| F5 | Needs-you block's claim had no effect | **Fixed at the cause.** `PagePrimaryProvider` sat *inside* `ShellNoticesProvider`, which renders the top block through a portal from above it, so the block's `useClaimPrimary` hit the default context and did nothing. The provider now wraps the notices (`shell/shell.tsx`). Claims carry a source (`page` or `needs-you`, `shell/primary.tsx`). **Rule:** a page's own primary outranks the shell block: while a page holds one (Start, New task from this one, Open pull request, an update), the block's action is `needs-you-outline`, so the screen keeps one solid action. The phone strip reads page claims only. Measured at 1440: task-running, shell-needs-you, tasks--detail-done, tasks--list-loading and search--results have only the block's solid REVIEW; task-plan, tasks--list-planned, task-failed and tasks--detail-stopped have only the page's primary, with the block's REVIEW in outline. New e2e `tasks.e2e.ts` "one solid action with another task waiting" covers a running task, Search, a plan and a failed task, and counts `data-variant="needs-you"` as solid. |
| F6 | Editor list items 39 px apart | **Fixed.** The extra came from BlockNote's own `.bn-block-content { padding: 3px 0 }` and a heading's `padding-top: 18px`. `app-extension.css` sets block padding to 0, so only the 8 px and 24 px gaps space blocks. Grid share (the recheck's own measure): desktop docs-list-reader 13/13, docs-toolbar 13/13, docs-slash-menu 14/14, docs--comments-column 13/13, docs--comment-thread 18/18; phone docs-reader-edit 10/10, docs-toolbar 10/10, docs-slash-menu 11/11, docs--comments-dock 10/10, docs--comment-thread 14/14. **docs-diagram** is 16/21 desktop and 16/18 phone: every miss is an SVG `<text>` label inside the Mermaid drawing, placed by Mermaid's layout and scaled with the SVG (8 px tall on the phone). That is a drawing, not reading text; every reading line on those screens is on the grid. The first block no longer has BlockNote's 18 px above it. |
| F7, F8 | | No change needed. |

**Noticed, not changed:** in a chat with a needs-you block, the composer's Send is also solid (indigo, as every Figma chat frame draws it). The verifier did not count it; it is the composer's own action. Question for Sean: does "one primary per screen" exempt the composer's Send?

**Unicron gaps (unchanged, one addition):**
- `AppFrameAccessory` placement in the bottom row without scrolling (CW M1). Until then the frame is pinned to its scrolled form, which also **hides the WARPCORE wordmark** on every phone chat with context; CW M1 draws it.

**Checks:** see the check line below. Look-alikes (`lookalikes.cjs`): 0 (baseline 0). No `className` added on a Unicron part; no hard-coded values.

**Test updated with its control:** `e2e/routes.e2e.ts` "as the bar runs out of room" measured the top bar's create word on /tasks while a task waited. Now the block's claim takes effect, so the create there is the neutral float button. The test's world gains `quiet` (the task runs and does not wait), and its tasks route now reads `?state` as the server does. What it checks is unchanged.

**Commit `c9e6eba`** on `0bb103b`. Not pushed.
- **`pnpm check` as one command: exit 1, twice. Both times only API hooks timed out** (`monitor/*.test.ts`, `tasks/gaming.test.ts`, "Hook timed out in 10000ms") with a load average of 14–15 from other agents. No API file changed. Then each step was run on its own: `pnpm -r --workspace-concurrency=1 test` exit 0 (web 543, api 636 + 1 skipped, contracts 56, monitor 86, sandbox 82). typecheck, lint:tokens, build, perf:bundle ("no budget looser") and ds:ratchet (look-alikes 0) all passed. Browser tests: 698 of 699. The one failure, `routes.e2e.ts` "runs out of room", is the test fixed above, and its file now passes 69 of 69. The full browser run was not repeated after that fix.
- Ports: WARPCORE_E2E_PORT=5391 (5392 for artifacts). Playwright started and stopped those servers itself.
- Sean's 2x pictures: all 524 scenes (`--sean --after-merge`) taken again in `SP/shots/built/warpcore/{drawn,undrawn}/`. I looked at chat--new, docs--list-reader and tasks--plan at 2x.
