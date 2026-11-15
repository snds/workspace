# Synapse review fixes

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Repo `/home/user/synapse`, branch `claude/keen-ritchie-q2hgb2`, on top of `40c7ece`. Not pushed._

**Commits:** `5e37e32` (the fixes), `b5bffa2` (open items pushed on a phone). Trailers: Claude Opus 5.5.

**Gate at `b5bffa2`:** `tsc` + `npm run build` 0 · `npm test` 0 (all pass) · `npm run a11y` 0: 179 screen states and 4 interruptions × 2 sizes × 2 themes, 0 serious or critical, 0 `NOT CHECKED`, 0 touch targets under 44 px on built screens · `name-ledger.py` OK · `check-schemas.py` 0 · `template-check.py` 0 · look-alikes 0 · reviewer's className AST scan 0 · `ds:ratchet` and cargo not run (not allowed / no Rust changed). Logs: `scratchpad/logs/synapse-fixes/`.

**Pictures for Sean:** `scratchpad/shots/built/synapse/` (`shots --sean`, scale 2): 160 + 16 retaken. New: `drawn/overview--health`, `drawn/skills--list`, `drawn/skills--detail`, `drawn/harnesses--list`, `drawn/search--results`, `undrawn/skills--hubs`, `undrawn/search--one-kind`, `undrawn/search--no-match`, `undrawn/settings--frame`, `undrawn/settings--appearance`, `undrawn/not-found--page`, each at phone and desktop × stone and graphite. The rest were retaken (sidebar count changed). I looked at Overview, Skills, Search, Settings and Not found at both sizes. Servers: only ones I started, all stopped (pre-existing previews on 4338, 4346, 4871 are not mine and were left).

## Each finding, one line

| # | Finding (short) | What happened |
|---|---|---|
| 1 | 12/16 phone and 9/12 desktop drawn frames not built | **Partly fixed.** Rebuilt as drawn on the shared parts: **Overview** (hero = failing checks, the 4 Metrics as links, the block under them, Waiting on you, Failing checks, Next steps, Activity today, Last session, Projects), **Skills** (chips, flat list, skill beside it with Hub/Triggers/Checks Field Rows and the load chain; the rest of its contract is one press away on its page, "Open the page"), **Harnesses list** (Proposed by agents, Active, views row), **Search** (finding 13). **Settings** is on Unicron's `SettingsFrame` but the five drawn Settings rows are not built (no honest data for 3 of them). **Knowledge** has "Needs a fix" and the list beside the note, but keeps the file tree and editor (no "Recent": gap 7). **Still not built:** Personas, Agents, the harness detail as drawn (Field Rows, rule toggles: gap 9), the note read view, New skill (gap 6). `pending` kept on Personas, Agents. `sean` entries added for Overview, Skills, Harnesses, Settings, Search, Not found. The lane wave was not rerun: one agent here. |
| 2 | Phone layouts broken (Skills, Knowledge, Settings, Harnesses) | **Fixed.** All four (and Projects) are on list + detail frames: under 824 px the detail is pushed. No letter-per-line wrapping at 390. Skills, Harnesses list and Settings are `sean` entries, so the phone touch-target gate covers them. |
| 3 | Phone toast covers the page head | **Not an app bug: Unicron rule C6.** The frame puts the toast under the top row because a needs-you strip shows (C6: "a needs-you strip never gives way"). The sample always has one. The 390 px box is Sonner's own `ol`; the toast itself is 358 px at x 16 and fits. Raised as a Unicron gap (below). No toast shot added. |
| 4 | Sidebar Checks 09 vs page 06 | **Fixed.** The item now counts failing checks that are yours, from the same sections and chip count as the page (`shared/hooks.ts`, `nav-counts.ts`; test updated). Rail mark still counts critical/high issues; its words say so. |
| 5 | Checks rows reserve 128 px | **Not fixable in the app: Unicron ListRow.** The 32 px menu slot is reserved by `ListRow` itself. Raised as a Unicron gap. |
| 6 | Overview: two solid Review buttons | **Fixed** by the Overview rebuild: the only solid action is the block's; other waiting things are rows with secondary buttons. |
| 7 | Undrawn areas mostly not redesigned | **Partly fixed:** Overview's undrawn parts (Y-06), Search (Y-05), Settings frame (Y-29), Not found (Y-35), Projects layout (Y-17 layout only). **Open:** History, Graph, Imports/Merge/Create, Personas, Agents, Projects' content, first run. |
| 8 | History and Agents unreachable on a phone | **Fixed.** Settings' "You" group starts with Personas and Agents (every width). Overview's Activity has "All" → History. New walk entry "Phone: Settings reaches Personas and Agents" fails the gate if either row goes. |
| 9 | Settings two columns at 390 and 800 | **Fixed.** On `SettingsFrame`: 204 list + content ≤ 720 when expanded; at medium and on a phone the list, each section pushed. Section heads come from the frame (SettingsPage no longer draws a second title). |
| 10 | "Find a setting" field 19 px tall | **Fixed.** Unicron `SearchField` in the frame's find slot. |
| 11 | Projects side by side at every width | **Fixed** (layout). On `ListDetail` with `PlaceHead`; detail pushed below 824. Content not rebuilt. Local `StatusItem` renamed. |
| 12 | Not found shows Overview head, tab active | **Fixed.** Own head ("Not found"), `EmptyState` with "Open Overview"; phone screen kind is pushed with no tab (test updated). |
| 13 | Search partial | **Fixed** except the load-set last row. Single-choice chips with counts, checks (issues that are yours, severity mark, opens the issue in its check) and harnesses, "Opened lately" before typing, brief's label, flush left, empty state words. **Open:** "What does “q” load?" (Y-11's load set is not built; a row that opens nothing honest was left out). |
| 14 | Esc twice; menu has no last row | **Fixed.** Second Esc leaves to where Search was opened from (verified: `#/search` → `#/`). Command menu always ends with "Search everything for “q”". |
| 15 | Overview duplicates and primaries | **Fixed** (see 6). Proposals the block names aren't repeated in Next steps. |
| 16 | §12 self-check fails on non-rebuilt pages | **Partly.** Overview, Skills, Settings frame, Search, Harnesses list are now rows/Field Rows on the 4 px grid. Not re-measured with the reviewer's tool (not in the repo). Personas, History, Imports, Projects' content still old. |
| 17 | Old words | **Fixed:** "and" for "&" in 6 section names, "Agent tools and costs", device group "This Mac" (PC/computer elsewhere), Health → Checks (Overview rebuilt; menu details), "Check again" for "Refresh the index", light/dark only as hidden search words, "On a branch, for review" / "Straight to the main branch", Create's "Continue". |
| 18 | Medium width side by side | **Fixed** for Projects, Settings, Skills, Knowledge, Harnesses (frames push). Personas still old. |
| 19 | Ask first stacking; "+4" read as calls | **Unicron gaps, not app code:** `AgentPrompt` lays out its options; `NeedsYou` writes "{n} more waiting" itself. Both need a prop in Unicron. |
| 20 | Phone toast (undrawn lens) | Same as 3. |
| 21 | Graph not a Knowledge view | **Open.** Not rebuilt. The legend toggle no longer styles a Unicron part (finding 26). |
| 22 | Rail has a "workspace" item | **Not real.** The probe's list included the status line's breadcrumb link "workspace" (`[data-slot=app-frame-crumbs]`, x 120 y 28). Visible rail items: Search … Settings, Expand sidebar. Unicron's sidebar never puts the switcher in the rail. |
| 23 | Local StatusItem look-alike | **Fixed** (see 32). |
| 24 | app-extension.css overrides core inks | **Kept, now marked TEMPORARY** with its exit condition (plan 17 Q22). Removing it fails the a11y gate on every screen; the gate is not weakened. Raised as a Unicron gap. |
| 25 | Drawn screens not built; "Health" words left | **Partly fixed**, as finding 1. HomeView is gone (its parts moved to Overview); "Open Health" and the menu's "Health" details now say Checks. |
| 26 | Stale staged ledger entry | **Fixed.** Confirmed stale (file deleted in `9770930`; ledger warned), saved to `scratchpad/backup/synapse-staged-ledger.diff`, dropped. Ledger OK. |
| 27 | 4 className overrides the ratchet can't see | **Fixed.** Badge `tone`, Input in a layout `div`, Button with no class, FloatButton for the legend. Reviewer's AST scan: 0. Baseline `classNameOverrides` lowered to 0. DSA blind spot (JSX in prop values) still to report to the dsa repo. |
| 28 | a11y leaks its preview server | **Fixed.** Served from the script's own process with Vite's `preview()`; closed in `finally` and on SIGINT/SIGTERM. `A11Y_PORT` picks the first port. |
| 29 | Loosened height test; `size="lg"` | **Fixed** the `lg` Button and removed its exemption (the list only shrinks). The D231 loosening still waits on Sean (question below). |
| 30 | Preferences dialog shows raw values | **Fixed.** `lib/prefs-words.ts` (tested): Stone/Graphite/System, language display names, "Only for {persona}", "Only on this device". Appearance uses the same map. |
| 31 | Phone: unknown address marks Overview | **Fixed** (see 12). Hubs (Projects, History) under Overview: question kept below. |
| 32 | StatusItem, Field, ItemLine look-alikes | **Fixed.** `ProjectStatusEntry`, `CreateFormField`, `MergeItemLine`. Look-alike count 0; baseline lowered 3 → 0. |

## What stays open

- Built as drawn still to do: Personas, Agents, harness detail with rules, note read view, Settings' drawn rows, New skill (gap 6), Workspace empty on phone checked only in code.
- Undrawn still old: History, Graph (Y-15), Imports, Merge, Create, Projects' detail, first run (Y-35), Knowledge tabs (Y-12).
- Not re-measured: the §12 grid/spacing measure (reviewer's tool not in the repo).
- `ds:ratchet` not run here (not allowed). By reading and the AST scan: 0 classNames on Unicron parts, 0 look-alikes.
- WebKit not checked (needs the Mac).

## Unicron gaps

1. `ListRow` reserves the overflow button's 32 px even when hidden (Checks rows, finding 5): lay it over the trailing edge on hover and focus.
2. `NeedsYou` `more`: let the app word the hidden "{n} more waiting" by kind (Ask first, finding 19).
3. `AgentPrompt` at compact width: the safe answer full width with the others as text under it (Y-26).
4. Toaster C6: with a needs-you strip the toast covers the page head on every first load (findings 3, 20).
5. Small-text inks (Q22): inks that hold Lc 75 under 16 px, so the app's TEMPORARY block can go.
6. DSA: count `className` on JSX passed in prop values.

## Questions for Sean (all Synapse hand-offs, de-duplicated)

1. Small text (plan 17 Q22): Lc 75 floor with stronger inks (built), or the direction's Lc 60.
2. Control heights (D231, Q23): the loosened test stays until you answer.
3. Rows D216 to D231: each is a proposal.
4. The needs-you block on every screen (cross-app Q1): ~160 px on every place while something waits.
5. Theme chip words System, Stone, Graphite (cross-app Q8).
6. The yellow kept when the phone strip scrolls into the bottom row (cross-app Q4).
7. Checks on a phone: pushed with no tab bar (Mobile / 03, built) or with the tab bar (States / 02)?
8. Projects and History as hubs under the Overview tab on a phone.
9. Overview's hero: the count of failing checks (built) until the engine has a 0–100 score.
10. Toasts at the top on a phone while a needs-you strip shows (Unicron C6).
11. Persona colours mapped to swatches by nearest hue (blue → 08, rose → 01).
12. The theme name in `index.html` carries the app's name (D37).
13. Graph's filter "on" state as a count; Graph's way in from Knowledge.
14. Counts read out as written ("Harnesses, 03").
15. "Check again" as words beside the fact, not the fact as a button.
16. The strip still shows on the place that lists the thing.
17. Row buttons as text (D231) where the brief says secondary.
18. Ask first: arguments under the prompt; "Timed out" vs `OUT OF TIME`.
19. Critical mark beside the selected edge in stone (Lc 11).
20. Checks rows grouped by remedy (Y-07); Scorecards under Imports.
21. Swipe tile words "Agent", "Draft", "Review".
22. Loading head with no count; a failed re-read still says `CHECKED // time`.
23. Harness changes only under Harnesses › Review; keep "Decided"; toast words; REJECT on a phone.
24. History's kinds and whether runs merge into History (brief question 11).
25. Device group named from the system ("This Mac", "This PC", "This computer").

## Second pass

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. On top of `b5bffa2`. Not pushed._

**Commit:** `2651524`. **Gate at it:** `npm run build` 0 · `npm test` 0 (304 pass) · `npm run a11y` 0: 189 screen states and 4 interruptions × 2 sizes × 2 themes, 0 serious or critical, 0 touch targets under 44 on built screens, 0 squeezed texts or controls past the edge (new check), 0 NOT CHECKED (2,046 s on a shared machine) · `name-ledger.py` OK (ledger refreshed) · `check-schemas.py` 0 · `template-check.py` 0 · `lookalikes.cjs` 0 lines · `ds:ratchet` and cargo not run (not allowed here / no Rust changed). Logs: `scratchpad/logs/synapse2/`.

**Pictures for Sean:** `shots --sean` retook all 210 into `scratchpad/shots/built/synapse/` (scale 2). New: `drawn/personas--list|detail`, `drawn/agents--list|detail`, `undrawn/agents--hosted`, `drawn/harnesses--detail`, `drawn/knowledge--list` (phone), `undrawn/history--list|override`, `undrawn/settings--profile|region-and-language|agent-tools-and-costs|upkeep`. I looked at each new one in graphite and some in stone. Servers: only mine, all stopped.

### Each finding

| # | Finding | What happened |
|---|---|---|
| 1 | Settings sections two-column at 390 | **Fixed at the cause.** Settings' shared `Row` (`components/settings/Controls.tsx`) now measures its own width (a container query) and stacks under 512 px: label and help above, the control under them. Same fix for the backup line (`PrefsBackup.tsx`) and Upkeep's request and drift rows (`SetupSection.tsx`, buttons under the words on a phone). The verifier's probe `f-set.cjs` on every section at 390, dark and light: 0 narrow, 0 clipped (was Profile 3/1, Region 1/2, Upkeep 2, Costs 1). **Gate added:** the a11y phone walk now fails on squeezed text (over 8 characters, under 80 px wide, over 3 lines) or a control past the right edge on any `sean` screen. New `sean` entries: Settings › Profile, Region and language, Agent tools and costs, Upkeep. |
| 2 | `Metrics` / `Skeletons` look-alikes | **Fixed.** Renamed `WorkspaceNumbers` and `LoadingRows`. `lookalikes.cjs` prints 0 lines; baseline 0 holds. |
| 3 | Drawn screens not built | **Partly fixed.** Built: **Personas** (list with letters, `NN accounts // how agents publish`, ACTIVE; detail with Commits as, Agents publish, Accounts + Show, Colour; Work as {label} here / Stop focusing, Edit; New persona in the head), **Agents** (Found here, Not found here, Hosted sections; app detail: What it reads, How it's found, entries, Connection; hosted detail as a checklist; "Tools in every app" row; the keep switch and Disconnect all moved to Settings › Agent tools and costs, nothing dropped), **harness detail** (Field Rows Defined in / Reviewed / Supplied / Decided by you, Criteria rows with MUST/SHOULD and who decides), **Knowledge list** (views row List / Folders; List = Needs a fix then Recent, from the graph's `modified`, as Y-12 says; Folders keeps the tree and its filter). `pending` dropped on Personas and Agents. New `sean` entries: personas list + detail, agents list + detail + hosted, harnesses detail, knowledge list (phone). **Not real:** the Harnesses views row is Y-16's design (Tabs line variant under the head); the old PaneBar tabs ("Overview / Recent runs / Checks / Agent gates") on the Runs, Checkers and Gates views are gone, replaced by the same views row (test list `KNOWN_LINE_TABS` shrank). **Still open:** the note read view (Knowledge detail is still the editor), the drawn rule toggles (no data: `harness_decide` can't switch a rule, gap 9), Settings' drawn rows, New skill dialog. |
| 4 | Undrawn areas | **Partly fixed.** **History** rebuilt (Y-22): list + detail, day headings, time in the index slot, SIGNED / NOT VERIFIED, override detail as Field Rows and "What went in" rows. Runs and check runs are **not** merged into it yet. **Projects:** the squeezed meta column beside "Open the baton" on a phone is fixed (it wraps above the buttons); the project content is still old. **Still old:** Graph (Y-15), Imports / Merge / Create (Y-23 to Y-25), Projects' content (Y-17), first run (Y-35). |
| 5 | §12 measure on old pages | **Partly.** Measured with the reviewer's `measure.js`, dark: Personas 100/100 (desktop and phone), Agents 100/100 list, app detail 100/96.6 desktop and 100/81.8 phone, harness detail 100/100, Knowledge 100/100, History list 100/100, override detail grid 45.5% on desktop (FieldRow's wrapped mono values, a Unicron type-role line height; same on Skills' wrapped triggers), Region on phone 100/84.6. Projects phone spacing 28.6% (old content), Imports, Tools phone: not rebuilt. |
| 6 | app-extension.css core-role overrides | **Open by design**, unchanged. Waits on Sean (plan 17 Q22). |
| 7 | Search | **Fixed** except the load-set row. "harness" now finds the three harnesses and the proposed change (which opens in Harnesses › Review); "check" finds checks; "quotes" finds the proposal. Test added (`results.test.ts`). The "What does “q” load?" row still waits on Y-11. |
| 8 | Phone Overview overline | **Fixed.** `Personal // Overview` (the frame drew "workspace health", but the hero is the failing-checks count, not a health score). `strip.test.ts` updated in the same change. |

### Also changed

- `ListDetail`: a pushed detail region takes focus (`tabIndex=0`) so read-only details can be scrolled by keyboard (axe `scrollable-region-focusable` failed on the harness and override details on a phone).
- Name ledger refreshed (`AgentAppsView.tsx` lost a mention).

Note: the tools switch moved into Settings › Agent tools and costs keeps its old bordered panel (`EntriesPanel`); it is reachable and works, not yet redrawn as Toggle Row + rows.

### Unicron gaps (new)

7. `AppFrameDetail`: when pushed it is the scroller; make it focusable itself when nothing inside is (the app passes `tabIndex` today).
8. `FieldRow` value with `truncate="wrap"` in the mono role: its wrapped lines are off the 4 px grid (History override, Skills triggers).

### Still open for the next pass

Knowledge note read view and flyouts (Y-12, Y-13); New skill (gap 6); Settings' drawn rows; Graph (Y-15); Projects content (Y-17 to Y-21); Imports, Merge, Create (Y-23 to Y-25); first run (Y-35); History merging runs and check runs; Search load-set row (Y-11); the TEMPORARY ink block (Q22).

## Third pass

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. On top of `2651524`. Not pushed._

**Commits:** `5b0ac5c` (Knowledge's note, New skill, Settings' Workspace rows), `ec8e39d` (History merged; Projects, Graph, Imports / Merge / Create and first run rebuilt) and `e7a7535` (two faults found by eye in the pictures: Import into this workspace's title ran past the edge on a phone and rows showed under its footer; a tool run's output scrolled sideways). Trailers: Claude Opus 5.5.

**Gate.** `5b0ac5c` was checked on its own in a separate worktree holding exactly its files: `npm run build` 0 · `npm test` 0 · `npm run a11y` 0 (196 screen states and 4 interruptions × 2 sizes × 2 themes, 0 serious or critical, 0 NOT CHECKED, 0 touch targets under 44 on built screens, 0 squeezed texts). `ec8e39d` and again the tip `e7a7535`, each: `npm run build` 0 · `npm test` 0 (309 pass) · `npm run a11y` 0 (212 screen states and 4 interruptions, 0 serious or critical, 0 NOT CHECKED, 0 squeezed) · `name-ledger.py` OK · `check-schemas.py` 0 · `template-check.py` 0 · `sy-allowlist.py` 0 (94 methods called, all allowed) · `lookalikes.cjs` 0 lines · reviewer's className AST scan 0. `ds:ratchet` and cargo not run (not allowed here / no Rust changed). Logs: `scratchpad/logs/synapse3/`.

**Pictures for Sean:** `scratchpad/shots/built/synapse/third/` (`shots --sean`, scale 2, phone and desktop × stone and graphite, `drawn/` and `undrawn/` as before); Projects, which has no `sean` entry, under `third/projects/` at scale 2. 125 `sean` pictures plus 8 for Projects. I looked at every phone picture in graphite (contact sheets) and the new desktop ones in both themes for clipping, overlap and contrast; the two faults found are fixed in `e7a7535` and their pictures retaken. Projects' phone spacing re-measured with the reviewer's `measure.js`: 100% (was 28.6%).

### What is fixed

| Item | What happened |
|---|---|
| Knowledge note read view (D06, M09; Y-12, Y-13) | **Built.** `places/knowledge/NoteDetail.tsx`: the drawn head (overline `KNOWLEDGE // folder // type`, the title large, `READ-ONLY` badge), a row of text buttons opening flyouts (`AdaptivePopover`: Outline, Properties, Facts, Checks; a button with nothing behind it is left out), the text in the response role on the reading measure (the editor's new `flush` look; editing turns on and off without losing the text), then "Links here" and "Links out" as rows. The save state is the status line's fact (`SAVED // 14:02`, `UNSAVED`, `CHANGED ON DISK`…), a meta line on a phone; error, deleted and changed-on-disk are Banners above the text. Phone: read-only until Edit (becomes Done); "Outline and details" opens one sheet with the four. Focus keeps the outline in a 312 side panel. The List view opens the first note that needs a fix beside the list. Folders is a `SearchField` and a `NavSection` tree. |
| New skill (D05, M07) | **Built, sample only.** `places/skills/NewSkill.tsx`: form dialog (full-height sheet on a phone), Name, Tier chips, Hub, Triggers with the drawn helper; the title follows the name; the writer's refusal ("“palette” already loads uid-color-for-ui") goes under its field; closing with typed text asks "Discard changes?". The service still has no call that writes a new SKILL.md (`save` refuses a missing file, `sy-write/editor.rs`), so `canCreateSkill` is true only where the sample answers `skill_create` (`sampleOnly`); in the app every way in stays hidden, as before. The sidebar's "New skill" primary now shows on sample data. |
| Settings' drawn rows (D12, M16; Y-29, Y-30) | **Built in their honest form.** Settings opens on **Workspace** (the section formerly "Workspaces", same id): Upkeep status + runs with Details (the Upkeep section), Sources (Folder with Copy → "Copied" 2 s, Git, Persona with Change, Files, Imports with Open), On this device (rows with Open and an overflow: persona, Copy path, Forget with a confirm), Add, Import into this workspace. On a phone the Sources rows stand above the section list (`SettingsFrame overview`). The drawn "Run checks", "Agents may propose fixes" and "Failing checks → push" have no setting behind them (Y-30, section 6.3) and stay out. |
| History merge (Y-22) | **Done.** One list of overrides, agent-fix runs, tool runs and check runs (`shared/activity.ts`, which already existed), by day, chips All / Overrides / Runs / Checks with counts; each record has a detail (tool run: result and output, "Open in Checks"; fix run: drafted, cost, "Open the proposal"; check run: five severity rows, "Open Checks"). `run=` keeps a run open; the status line says `Newest // 08:04`. A record is pushed on a phone. |
| Projects on a phone, 28.6% | **Fixed:** the reviewer's `measure.js` reads 100% spacing on the phone (and 100% on desktop) for `/projects`. The hand-built list (2 px gaps) is now `SearchField` + `ListRow`s (detail line, `STALE` badge). |
| Projects content (Y-17) | **Rebuilt at the top level:** the detail is a `DetailColumn` (`PROJECT // persona // BATON CHANGED date`), path, Resume (primary) and Open baton under the head, status-page link as an info Banner, Last time (lead role, Field Rows for heading and next action), Now as Field Rows each with its own link, and every section a folding `SectionHeader`. A project is pushed on a phone with Resume in the bottom row. |
| Graph (Y-15) | **Rebuilt around the stage:** a view of Knowledge (views row List / Folders / Graph on both addresses, `ViewsRow` gained a controlled mode), toolbar on `SearchField` and a "Filters 02" text button, the counts as the status line's fact, EmptyState for empty, failed and filtered-away, the list a Unicron `Table` (rows on a phone, where the list opens first; `view=graph` asks for the picture), the key hint without translucency or shadow. |
| Imports / Merge / Create (Y-23 to Y-25) | **Rebuilt at the top level.** Imports is list + detail (rows with state, Scorecards under them), the detail a `DetailColumn` with Unicron `Steps` (a `StepsFolio` on a phone) and five folding sections, snapshot and pre-pass as Field Rows, the review on filter chips and rows, failure as a Banner; step 0 "Import a folder" asks for the path and where it goes (new workspace, or into this one → `/merge?path=`). Merge is one 720 column with folding groups of rows, a `Select` per choice, a sticky footer "Bring in {n} files", and it plans a folder the address names. New workspace has the steps as `Steps` beside the step and Back / Continue under it. |
| First run (Y-35) | **Built.** `/welcome` is "Connect your agents." in the focus frame: the apps found, "Keep them connected" (off), "Connect {n} apps" opening one viewer review of every change (`surface_plan` per app, then `surface_install`, and `agent_tools_keep` when the switch is on), "Not now". It opens once per device (`onboarding.agents`, device scope) after a good read when apps are found and none has the app's entries (`places/welcome/first-run.ts`, tested). The sample has entries placed, so it never opens by itself there. |

Tests changed with the controls they name: history route (`run`), graph route (`view=graph`), welcome route (first run is a page now), first-run rule (new), phone screens (History records and a project are pushed), the phone's second-tap walk (now from History). None loosened.

### Still open, and why

- **The ink block** (`app-extension.css` TEMPORARY core-role overrides): untouched. It waits for Sean's answer to Q22 (plan 17).
- **New skill in the app**: needs a service call that writes a SKILL.md through the writer and the trigger-clash check (gap 6). No backend work in this pass.
- **Inside the old flows**: Projects' Work, asks, sessions, timeline, connections and Resume dialog (Y-18 to Y-21), the import's scan, finding sheet, fix-back and write steps, Create's step forms, the graph's legend, filters menu and node sheet, the merge dialog of the editor (Y-13's radios and DiffBlocks) keep their older inner markup. Their frames, heads and sections are rebuilt; their contents are not yet.
- **Folders' counts:** a count mark on a `NavItem` inside a `NavSection tree` fails axe's label-content-name-mismatch (visible `01`, name ".cursor, 01 file"), so folders show no count and a file with issues has a square mark. Unicron gap 9 below.
- **Graph:** no "3D" chip yet on a phone (the toolbar's Graph / List toggle does it); the Table's rows sit off the 4 px grid (61.9% grid in `measure.js`, the Table's own row heights).
- **Phone form for New skill and step 0:** a full-height sheet with Cancel and the primary at its foot, not the drawn close / title / check-mark top row (the chrome has no form top row a layer can ask for).
- **Search load-set row (Y-11)** and **Knowledge's fact-change flow (Y-14)**: not in this pass's list; unchanged.
- WebKit not checked (needs the Mac).

### Unicron gaps (new)

9. `NavItem` in a `NavSection tree` with a count: the name joins the count's words ("01" shows, "1" or "01 file" is said), which axe's label-content-name-mismatch fails. Say the count as shown, or keep it out of the name.
10. `Table` rows are off the 4 px text grid (Graph's list).
11. A form layer on a phone (New skill, Import a folder): `AdaptiveDialog` has no "close / title / check mark" top row as Mobile / 07 draws.
