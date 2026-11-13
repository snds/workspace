---
title: Synapse — designs and build briefs for the areas Figma does not draw (2026-11)
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 26-synapse]
---

# Synapse — the areas Figma does not draw

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-13. Design only: no source code changed, nothing committed in `snds/synapse`, the Figma file was not touched. Every design here is a proposal for Sean to review beside the built screens._
_Read with: [app-synapse.md](app-synapse.md) (what Figma draws, the code today and the build plan), [apps-contract.md](apps-contract.md), [unicron-contract.md](unicron-contract.md) sections 5 and 6, [rules.md](rules.md), and the [decision record](../design-direction-2026-11.md) ("DR"). The sibling briefs are [app-warpcore-undrawn.md](app-warpcore-undrawn.md) and [app-vale-undrawn.md](app-vale-undrawn.md). Where they already ask Unicron for the same part, this file points at their row._

## Summary

- **What this is.** Sean asked on 2026-11-13 that the parts of each app outside the Figma redesign be redesigned too. This file designs every such part of Synapse as a written brief. Build agents implement the briefs in code.
- **How much.** 130 areas found in the code (section 2). They are grouped into 35 briefs, Y-01 to Y-35 (section 4).
- **The navigation in three lines.**
  1. Desktop sidebar, three groups: **Workspace** (Overview, Skills, Knowledge, Harnesses, Checks, Personas, as drawn), **Work** (Projects, History, new), **Agents** (as drawn). Settings at the foot. Phone keeps the four drawn tabs. Overview is the hub that pushes Checks, Projects and History, and the profile button opens a sheet for Personas, Agents and Settings.
  2. Places with no nav item: Search (its own destination), the workspace flows (Import a folder, New workspace) and first run. No nav item shows active there.
  3. Everything else is a view of a section (chips in the page head: Knowledge has List, Folders, Graph. Checks has Checks, Fixes, Tools. Harnesses has Harnesses, Runs, Checkers, Gates), a pushed screen, a sheet or a dialog. Desktop: list + detail, dialogs, peeks. Phone: pushed screens and sheets.
- **Only real data.** Each brief names the fields the code has. Where a better design wants data the engine does not have, the brief shows what is true today, and the wish is in section 6.3.
- **Nothing is dropped.** Every control the app has today stays reachable. Section 2 maps each one to its brief. Two things that do nothing today are proposed for removal: the Plugins placeholder section and the disabled Lock line in the tray. Both stay in the build until Sean answers (section 6, questions 6 and 7).

## 1. Unicron needs

_Read first by the next Unicron build round. Each row is something these designs need that sections 5.1 and 5.1a of the [Unicron contract](unicron-contract.md) do not list. "Core" means more than Synapse would use it. "App" means Synapse builds it in its own layer from Unicron parts. Where Warpcore (N-xx) or Vale (Uxx) already asked for the same part, the row says so, so one build can serve all three._

### 1.1 Shell

| # | What | Screens that need it | Core or app |
|---|---|---|---|
| SY-01 | **Status line items with a tone.** `AppFrameStatusLine` takes up to two items on the right. An item has: an 8 px square mark, text, `tone` neutral / live / needs-you / critical, an optional countdown text, an optional segmented `progress`, and one text `action`. An item can also be a button as a whole. On the left: the breadcrumb's crumbs can be links, one `Badge` can follow it, and a leading slot holds a back button at medium width. Extends Vale U6 with the `needs-you` tone, the countdown, the second item and the left-side slots. | Every desktop screen: an agent's call waits ([Y-26](#y-26-ask-first-an-agents-call-waits)), a run is going ([Y-08](#y-08-fix-with-an-agent)), "Checked 15:37" re-checks when pressed ([Y-01](#y-01-desktop-shell)) | Core (shell) |
| SY-02 | **Sidebar: rail marks, collapse control, drawer, window-button inset.** Extends 5.1a "Sidebar frame, switcher, collapse". (a) `RailItem` takes a square `mark` with a count and a tone (neutral, needs-you). The count joins the accessible name. (b) `AppFrameSidebar` has a foot slot for a collapse / expand control and a top `actions` slot beside the lockup (the search button). (c) At medium width the open sidebar lays over the content as a drawer and never pushes it. (d) `leadingInset`: on macOS, with the app's own title bar, the lockup starts after the window buttons. In the rail the mark sits under them. | [Y-01](#y-01-desktop-shell). Answers `f-sidebar-collapse` and open question 7 of the app spec | Core (shell) |
| SY-03 | **List + detail frame: `peek` and `focus`.** (a) `peek`: a non-modal sheet on the right, at the detail column's width, with no scrim and no layout shift. It shows a detail from another section and carries an "Open in …" link. (b) `focus`: the list column hides, the detail becomes a reading column (720 px) plus a side panel slot (312 px). Both keep the selection in the address. Needs `SheetContent` to allow `modal={false}` with no scrim on desktop. | [Y-03](#y-03-panes-peeks-focus-and-cut-text) and every section. Answers `f-panel-overlay`, `f-open-in-place`, `f-library-panel` | Core (shell) |
| SY-04 | **`PageHead` sizes and slots.** `size` lg (display-compact, the drawn page head), md (title 32/36, the drawn detail head), sm (subtitle. Warpcore N-08). An `actions` slot on the title line for Filter Chips and up to two buttons (Vale U3a). A `status` slot for one `Badge` after the title. The `switcher` of Vale U3b: on a phone the overline is a button that opens the workspace sheet. | Every detail head. The view chips on Knowledge, Checks and Harnesses | Core |
| SY-05 | **Focus frame.** Same as Vale U5 (`AppFrameFocus`): no sidebar, no tab bar, lockup top left, one column up to 480 px, a step folio, one primary action. | First run and blocked states ([Y-35](#y-35-first-run-and-blocked-states)) | Core |
| SY-06 | **Phone detail bottom row, with a labelled button.** Vale U4 (`AppFrameBottomRow` for pushed screens: neutral Float Buttons at the start, one primary at the end). Plus `FloatButton extended`: the icon and a visible mono caps label, 48 px tall, hugging its text. Used when one tap approves or spends. Also `TopBar`: the title slot can hold a `SearchField`, and a meta line can sit under the title (a file's save state). | Review on a phone, Allow once, Start a run ([Y-09](#y-09-fixes-and-the-one-review-pattern), [Y-26](#y-26-ask-first-an-agents-call-waits)). Answers risk 11 of the app spec | Core (shell) |

### 1.2 Rows, lists and forms

| # | What | Screens that need it | Core or app |
|---|---|---|---|
| SY-07 | **`ListRow` slots.** (a) `leading`: a 20 px icon, a `Checkbox`, a radio, or an 8 px swatch square (Vale U7). (b) `action`: one small secondary Button at the trailing end that does not trigger the row. Hidden under 600 px, where the action lives in the swipe and the overflow menu. (c) `detail`: one more line under the meta (Warpcore N-15). (d) `status` may hold a `Badge` with a tone. (e) `disabled`. | Checks groups, Fixes, Tools, Projects, History, Import findings. Answers `f-health-row` and `f-severity-icon` | Core |
| SY-08 | **Tree and steps on `NavItem`.** `level` (16 px indent per level), `expanded` with a chevron and `onToggle`, tree roles and arrow keys when the `NavSection` is a tree. `disabled`. `tone="critical"` (Vale U15). `description` (Vale U15). The count slot may hold a state word (`DONE`, `FAILED`), as the drawn agent items hold `Live` and `Off`. | Knowledge folders, Skills by domain, the step lists in Import and New workspace, Settings sections | Core |
| SY-09 | **`Table` in the new look.** Header cells in the overline role, hairline rows, 48 px rows, an optional sort on a header, a selected row (primary-soft and the 2 px edge), a sticky header, and its own horizontal scroll. | Graph list, access activity, scorecard gates, built-in checks ([Y-15](#y-15-graph), [Y-16](#y-16-harnesses-runs-checkers-and-gates), [Y-23](#y-23-import-a-folder-as-a-new-workspace), [Y-32](#y-32-settings-connections)) | Core |
| SY-10 | **`FieldRow` and `ToggleRow`: description, control, meta.** A `description` line under the label (Vale U14). The value slot may hold a control (Select, Text Field, time fields, chips) and wraps. A `meta` slot under the description for one small text button: Synapse's scope menu ("EVERYWHERE", "ONLY ON THIS DEVICE"). | All Settings sections ([Y-29](#y-29-settings-frame) to [Y-33](#y-33-settings-this-device)) | Core |
| SY-11 | **Disabled with a reason.** `disabledReason` on `Button`, `FloatButton`, `Switch`, `NavItem`, `FieldRow` action and `ToggleRow`: the control looks disabled, stays in the tab order, and says why in a tooltip and through `aria-describedby`. Today this is the app's own `Later` wrapper. | Everything that waits on a later stage or on signing: persona writes, workspace writes, Lock ([Y-29](#y-29-settings-frame)) | Core |
| SY-12 | **`SectionHeader` that folds.** `collapsible` with an `expanded` state (a 16 px chevron before the title, `aria-expanded`), and a `description` line. | Project detail, Upkeep log, Harness criteria, Graph legend | Core |
| SY-13 | **Steps.** A vertical step list: folio index (`01`), label, state done / current / later / failed, optional meta. On a phone it becomes one line: `STEP 02 // 05` and the step's name. Can be the `NavItem` of SY-08 with a documented pattern, or a small `Steps` part. | Import, New workspace, first run | Core |
| SY-14 | **Radio.** Same as Vale U26: `RadioGroup` in the new look (a square mark) and `RadioRow` (label and one line of description). | Import destination, preferences source, merge choices, "whose workspace" | Core |

### 1.3 Review, output and overlays

| # | What | Screens that need it | Core or app |
|---|---|---|---|
| SY-15 | **`DiffBlock` for more than one file.** Per file: a header with the path, `+n −n`, a state `Badge` (NEW, CHANGED, REMOVED) and a fold. "Show n more lines" past 80 lines. A copy action. A `wrap` option. | Every review ([Y-09](#y-09-fixes-and-the-one-review-pattern)). Answers `f-copy-output` | Core |
| SY-16 | **`CodeBlock` with copy.** Mono text on `surface-raised` with a hairline, its own scroll, focusable, an optional overline label, a copy action that shows "Copied" for 2 s. Same part as Warpcore N-09's code block. | Run output, an agent's call arguments, the resume prompt, commands to copy, installer previews | Core |
| SY-17 | **`AgentPrompt` in the needs-you look, with a countdown.** Same as Warpcore N-03. Synapse's use: Deny is the safe answer and the solid button. Allow once is `needs-you-text`. | [Y-26](#y-26-ask-first-an-agents-call-waits) | Core |
| SY-18 | **Adaptive overlays and the confirm preset.** Same as Vale U1 and U2, Warpcore N-16: one part that is a dialog or menu from 600 px and a sheet below. | Every confirmation, menu and picker | Core |
| SY-19 | **Popover with a header.** `PopoverHeader`: an overline title and a close button. The popover keeps a minimum and maximum width and closes on a click outside. | The note panel's flyouts, Graph filters and legend ([Y-12](#y-12-knowledge-folders-and-the-note-panel), [Y-15](#y-15-graph)) | Core |
| SY-20 | **Cut text shows in full.** Extend `TruncatedText` (5.1a): `lines` (a clamp of 2 or 3), a card with a minimum and maximum width so text wraps, opened at the pointer's spot and staying put, and opened from the element on keyboard focus. Text aligns to the start of the line. | Everywhere text is cut. Answers `f-hovercard` | Core |
| SY-21 | **Shared with the siblings, no change asked.** Toast action that can take focus (Warpcore N-14) and toasts clear of the chrome (Vale U21). `Banner size="compact"` (Vale U10). `EmptyState tone="critical"` (Vale U19). Match highlight (Warpcore N-10). Segmented `Progress` tones (Warpcore N-13). Dialog sizes 480 / 640 / 960 (Vale U29). A Filter Chip row that scrolls sideways (Vale U20). | Throughout | Core |
| SY-22 | **`Metric` and `LogRow` as links.** `href` or `onPress`: the whole part is one target with a focus ring and the hover wash. | Overview: metrics open their section; activity and project rows open their item ([Y-06](#y-06-overview-the-parts-not-drawn)) | Core |

### 1.4 Tokens, knobs and icons

| # | What | Screens that need it | Core or app |
|---|---|---|---|
| SY-23 | **Categorical swatches.** Same as Vale U23 (`swatch/01` to `swatch/12`, for marks only). Synapse maps its five persona colours, the graph's node types and the graph's edge kinds onto them. | Personas, Projects groups, Graph | Core tokens. The mapping is app |
| SY-24 | **Width knobs.** Tier-3 knobs for the widths no source gives: sidebar 204, rail 56, list column 432, detail column 648, reading column 720, side panel 312, settings section list 240, dialogs 480 / 640 / 960. | Shell | Core (shell) |
| SY-25 | **Icons.** Confirm these Carbon names are in the curated set, or map them: `roadmap`, `recently-viewed`, `folder`, `folder--open`, `tree-view`, `chart--network`, `list`, `maximize`, `minimize`, `side-panel--close`, `side-panel--open`, `copy`, `link`, `launch`, `play`, `stop`, `renew`, `filter`, `legend`, `pin`, `undo`, `time`, `locked`, `download`, `document--import`, `trash-can`, `terminal`, `cloud`, `tools`, `rule`, `task--approved`, `misuse--outline`, `warning--alt`, `warning--diamond`, `information--square`, `information`, `checkmark--filled`, `in-progress`, `circle-dash`, `connect`, `unlink`, `help`, `bot`, `flow`, `document`, `user--avatar`, `laptop`, `notification`, `earth`, `color-palette`, `keyboard`. | Throughout | Core |

### 1.5 Built in Synapse's own layer

| Piece | Built from | Briefs |
|---|---|---|
| Graph stage (three.js) and its legend marks | Colours read from the theme's CSS variables and the swatches (SY-23). `FloatButton`, `Popover` (SY-19), `Table` (SY-09) for the list | [Y-15](#y-15-graph) |
| Editor skin (CodeMirror live preview) | The type roles: body text in `type-body`, headings in `type-title` and `type-subtitle`, frontmatter in `type-code-inline` on `surface-raised`, links in `primary-text` | [Y-13](#y-13-editing-a-file) |
| Merge chooser (mine, the disk's, both) | Two `DiffBlock`s and a `RadioGroup` (SY-14) per place | [Y-13](#y-13-editing-a-file) |
| Severity marks (five shapes) | Carbon icons through `Icon`. The word in a tooltip and for screen readers | [Y-07](#y-07-checks-groups-severity-and-states) |
| Scope menu ("where this applies") | `DropdownMenu` in the `meta` slot of SY-10 | [Y-29](#y-29-settings-frame) |
| Tray icon and menu, system notifications | Native (Rust). Words and order only. No Unicron part | [Y-34](#y-34-tray-and-notifications) |

No new color token is asked for. Severity uses `critical/*`, the existing warning ramp and neutral text. Live status uses `secondary/live`. Everything that waits on the person uses needs-you.

## 2. Inventory

Every area the Figma page does not draw, found by walking the code in `/home/user/synapse/app/src` (and the tray in `crates/sy-service`). "Today" is the file that holds it now. Paths are under `app/src/` unless they start with `crates/`. The last group lists the states of drawn screens that Figma leaves out.

**Three facts from the code that shape every brief.**

1. **The app has one workspace today.** In the Tauri app, `useWorkspaces` returns only the open workspace. Opening another workspace, saving a persona, adding an account and the upkeep schedule are not service methods yet (`workspace_open`, `persona_save`, `account_add`, `upkeep_set` are not on the window's allowlist). The code shows those controls disabled with a reason ("comes with Stage 4"). In a browser on sample data they all work in memory. The briefs design the full flow and keep that rule: a control the service cannot serve is shown disabled with its reason (SY-11), never hidden behind a click that fails.
2. **Import, create and merge are real.** `import_*`, `merge_*` and `create_*` are service methods.
3. **Selection lives in the address** (D107). Every list + detail below keeps the selected item in the hash address, as today, so a reload or a link lands on the same view.

### Shell

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 1 | Top bar | `components/TopBar.tsx` | Brand, workspace picker, Search button (⌘K), Refresh the index | [Y-01](#y-01-desktop-shell) |
| 2 | Sidebar collapsed to icons, with count badges | `components/Rail.tsx`, `Shell.tsx` (`layout.rail_collapsed`, ⌘\\) | Collapses the rail to 48 px. The Health count sits on the icon | [Y-01](#y-01-desktop-shell) |
| 3 | Workspace menu | `Rail.tsx` (`WorkspaceSwitcher`) | Lists workspaces, switches, Import into, Import as new, Create, Manage | [Y-01](#y-01-desktop-shell), [Y-02](#y-02-phone-chrome) |
| 4 | Profile row and menu | `Rail.tsx` (`ProfileRow`) | Name, device, persona in focus, Settings (⌘,), Lock (disabled) | [Y-01](#y-01-desktop-shell), [Y-02](#y-02-phone-chrome), [Y-27](#y-27-personas-edit-add-focus) |
| 5 | "A new build is ready" mark | `Rail.tsx` (`UpdateBadge`) | Links to Settings → About | [Y-01](#y-01-desktop-shell), [Y-33](#y-33-settings-this-device) |
| 6 | "Waiting for you" entry | `components/Approvals.tsx` (`ApprovalsRailEntry`) | Shows while an agent's call waits. Opens the list | [Y-01](#y-01-desktop-shell), [Y-26](#y-26-ask-first-an-agents-call-waits) |
| 7 | The window's own title bar on macOS | `components/TitleBar.tsx` | Drag region, room for the window buttons, a drag strip over dialogs | [Y-01](#y-01-desktop-shell) |
| 8 | Page header with Back | `components/Page.tsx` (`PageHeader`, `useBack`) | A 48 px header with a title and "Back to …" | [Y-01](#y-01-desktop-shell), [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| 9 | Toolbar rows | `Page.tsx` (`PaneBar`) | 48 px rows for tabs, filters and find fields | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| 10 | Detail sheet | `components/DetailSheet.tsx` | Slides over the page with the selected item. Back, Copy link, source link | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| 11 | Open in place | `components/InPlace.tsx` | Opens another page's sheet where you are | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| 12 | Copy link, ⌘⇧C, arriving on an item | `DetailSheet.tsx` (`CopyLink`), `lib/links.ts`, `lib/arrive.ts` | App link and web link for any item. Scroll, select and ring on arrival | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| 13 | Full text for cut-off text | `components/Hovercard.tsx` | A card at the pointer for any text that ends in an ellipsis | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| 14 | A word with its meaning | `components/Term.tsx` | Dotted underline. The plain meaning on hover and focus | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| 15 | Sample mark | `Page.tsx` (`SampleTag`) | Says the data on screen is sample data (browser only) | [Y-04](#y-04-shell-notices-and-states) |
| 16 | Toasts and Undo | `Shell.tsx` (`Toaster`), `sonner` calls across the app | Confirms a finished action. Undo where the service can undo | [Y-04](#y-04-shell-notices-and-states) |
| 17 | Preferences source prompt | `components/settings/PrefsBackup.tsx` (`PrefsSourcePrompt`) | Asks once which preferences to use when a workspace brings its own | [Y-04](#y-04-shell-notices-and-states) |
| 18 | Command palette | `components/CommandPalette.tsx`, `lib/palette.ts` | ⌘K: continue a project, what needs you, opened lately, commands, one ranking over everything | [Y-05](#y-05-search-and-the-command-menu) |
| 19 | Keyboard shortcuts | `Shell.tsx`, `lib/keys.ts` | ⌘K, ⌘\\, ⌘,, ⌘⇧C | [Y-01](#y-01-desktop-shell), [Y-05](#y-05-search-and-the-command-menu) |
| 20 | Narrow window | `app-extension.css` (one rule under 1100 px), Tauri minimum 960 px | The detail sheet goes full width | [Y-01](#y-01-desktop-shell) |
| 21 | Unknown address, place not built | `components/PlaceView.tsx` | "There's no place at this address" | [Y-35](#y-35-first-run-and-blocked-states) |
| 22 | Deep links | `router.tsx`, `sy-app://` scheme | Opens any place or item from outside the app | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |

### Overview (Home today)

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 23 | Your next steps | `components/HomeView.tsx` (`nextSteps`, `NextSteps`) | One ranked list: fixes to review, steps the batons give you, what is blocked, decisions | [Y-06](#y-06-overview-the-parts-not-drawn) |
| 24 | Last session | `HomeView.tsx` (`LastSession`) | What happened, then the next action as steps, each tagged with who it is for | [Y-06](#y-06-overview-the-parts-not-drawn) |
| 25 | Projects on Home | `HomeView.tsx` | The projects with their next action | [Y-06](#y-06-overview-the-parts-not-drawn) |
| 26 | Health in words | `HomeView.tsx` (`HealthCard`) | Issues by what fixes them, each with its action. The coverage line | [Y-06](#y-06-overview-the-parts-not-drawn), [Y-07](#y-07-checks-groups-severity-and-states) |
| 27 | Recent runs | `HomeView.tsx` (`RecentRuns`) | Agent fixes and tool runs, newest first | [Y-06](#y-06-overview-the-parts-not-drawn), [Y-22](#y-22-history) |
| 28 | The decisions sheet | `InPlace.tsx` (`DecisionsSheet`) | The issues that need your decision, opened in place | [Y-07](#y-07-checks-groups-severity-and-states) |

### Checks (Health today)

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 29 | Issues grouped by what fixes them | `components/HealthView.tsx` (`IssueGroups`), `lib/remedy.ts` | Six groups: drafted and waiting, fixes the app makes, fixes an agent can draft, your decisions, the migration, upkeep | [Y-07](#y-07-checks-groups-severity-and-states) |
| 30 | Issues that share a check, folded into one row | `HealthView.tsx` (`CheckGroupItem`), `components/HealthRow.tsx` | One row for 52 files, with the check's own action at its end | [Y-07](#y-07-checks-groups-severity-and-states) |
| 31 | Severity filter and marks | `HealthView.tsx`, `components/Status.tsx` | Five levels, shown as an icon with the word in a tooltip | [Y-07](#y-07-checks-groups-severity-and-states) |
| 32 | Upkeep log and the migration group | `HealthView.tsx` (D193, D88) | Issues that are Synapse's to resolve, folded. Rules that wait on the migration | [Y-07](#y-07-checks-groups-severity-and-states) |
| 33 | Trend | `HealthView.tsx` (`Trend`), `history` | Critical and high counts over the last runs | [Y-07](#y-07-checks-groups-severity-and-states), [Y-22](#y-22-history) |
| 34 | Issue detail and its actions | `components/Inspector.tsx` (`IssueDetails`, `IssueActions`, `CopyPrompt`) | What is wrong, every file, how to fix it, the check. Review, draft, hand to an agent, copy as a prompt, open the file | [Y-07](#y-07-checks-groups-severity-and-states) |
| 35 | Draft the automatic fixes | `components/Remedies.tsx` (`DraftAutomatic`) | Drafts mechanical fixes as one change to review | [Y-07](#y-07-checks-groups-severity-and-states), [Y-09](#y-09-fixes-and-the-one-review-pattern) |
| 36 | Fix with an agent: the cost check | `Remedies.tsx` (`AgentFix`, `ConfirmAgentFix`, `LikelyCost`, `LeftOut`) | One review before a run: what it covers, what changes, the likely cost and limits | [Y-08](#y-08-fix-with-an-agent) |
| 37 | The run: progress, Stop, result, Details | `Remedies.tsx` (`AgentFixStatus`, `FixMark`, `useFixProgress`) | "12 of 55", Stop after these files, one result line, Commit again | [Y-08](#y-08-fix-with-an-agent) |
| 38 | Closing the window during a run | `components/QuitGuard.tsx` | Keep fixing and close, stop after these files, or stay | [Y-08](#y-08-fix-with-an-agent) |
| 39 | Fixes tab | `HealthView.tsx` (`Fixes`), `Inspector.tsx` (`ProposalDetails`), `components/Diff.tsx` | Every proposal: waiting, applied, undone, rejected, replaced. The diff. Accept, Reject, Undo | [Y-09](#y-09-fixes-and-the-one-review-pattern) |
| 40 | Tools tab | `HealthView.tsx` (`Tools`, `RunDetails`), `lib/tools.ts` | Doctor, the harness, the nightly rebuild: last run, Run, output, issues raised | [Y-10](#y-10-check-tools) |
| 41 | Create and import tab | `HealthView.tsx` (`Scores`) | Scorecards of every written workspace | [Y-23](#y-23-import-a-folder-as-a-new-workspace) |

### Skills

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 42 | Skills by domain | `components/SkillsView.tsx` (`Domain`, `SkillGroup`) | Foundations first, hubs that open to their spokes, cross-cutting skills | [Y-11](#y-11-skills-domains-contract-document-load-set) |
| 43 | The rest of a skill's contract | `SkillsView.tsx` (`SkillSections`) | What it is for, needs first, governed by, related, defers to, surfaces, used by, checks, the document | [Y-11](#y-11-skills-domains-contract-document-load-set) |
| 44 | A skill's page | `components/SkillPage.tsx` | The document beside its contract | [Y-11](#y-11-skills-domains-contract-document-load-set) |
| 45 | "What will a request load?" | `CommandPalette.tsx`, `simulate` | The ordered load set for a typed request | [Y-11](#y-11-skills-domains-contract-document-load-set), [Y-05](#y-05-search-and-the-command-menu) |
| 46 | Editing a skill | none as a form. The file's frontmatter form in the Library | Changes triggers, hub and the rest through the file | [Y-11](#y-11-skills-domains-contract-document-load-set) |

### Knowledge (Library and Graph today)

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 47 | File tree | `components/LibraryView.tsx` (`FileTree`, `FolderItems`, `FileRow`) | Folders in the workspace's layout, a filter, an issues mark | [Y-12](#y-12-knowledge-folders-and-the-note-panel) |
| 48 | File panel | `LibraryView.tsx` (`LibraryInspector`, `Outline`, `Properties`, `FactsInText`, `Links`, `Checks`) | Outline, frontmatter as a form, fact slots, links in and out, checks | [Y-12](#y-12-knowledge-folders-and-the-note-panel) |
| 49 | Editor | `components/Editor.tsx`, `LibraryView.tsx` (`FileEditor`) | Live preview, wikilink completion, ⌘-click, autosave and ⌘S, save state | [Y-13](#y-13-editing-a-file) |
| 50 | Read-only, deleted and unreadable files | `LibraryView.tsx` | A lock mark, "can't be edited here", deleted on disk | [Y-13](#y-13-editing-a-file) |
| 51 | Merge when a file changed elsewhere | `LibraryView.tsx` (`MergeDialog`) | Keep mine, keep the disk's, keep both, place by place | [Y-13](#y-13-editing-a-file) |
| 52 | A link to a line in a file | `LibraryView.tsx` (`item`) | Opens the file at a heading or anchor and marks the line | [Y-13](#y-13-editing-a-file) |
| 53 | Where a fact is used, and changing it everywhere | `LibraryView.tsx` (`WhereUsed`), `components/ImpactReview.tsx` | Lists every slot and mention. One reviewed change with undo | [Y-14](#y-14-change-a-fact-everywhere) |
| 54 | Graph in 3D and flat | `components/GraphView.tsx`, `Graph3D.tsx` | Every typed file. Flatten, height by tier or last change, keyboard | [Y-15](#y-15-graph) |
| 55 | Graph as a list | `GraphView.tsx` (`NodeList`) | The same nodes and links in a table | [Y-15](#y-15-graph) |
| 56 | Find, filters, legend, node details | `GraphView.tsx` (`FindResults`, `Legend`, `NodeDetails`) | Type-ahead that lights nodes. Filters. A legend that hides kinds. A node's facts and edges | [Y-15](#y-15-graph) |

### Harnesses

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 57 | A harness's criteria and supply | `components/HarnessesView.tsx` (`HarnessSheet`) | Each criterion and how it is decided. Guidance supplied. Where it is defined. "not reviewed" | [Y-16](#y-16-harnesses-runs-checkers-and-gates) |
| 58 | Recent runs and a run | `HarnessesView.tsx` (`RunSheet`) | Verdicts. Your decision on a criterion. Why a run is blocked. Proposals filed | [Y-16](#y-16-harnesses-runs-checkers-and-gates) |
| 59 | Checks tab | `HarnessesView.tsx` (`ToolRow`, `UnreadableSection`) | Tools that wait for your trust, trusted tools, built-in checks, tools that could not be read | [Y-16](#y-16-harnesses-runs-checkers-and-gates) |
| 60 | Calibration | `HarnessesView.tsx` (`CalibrationSection`) | How close a tool's reviews come to your own notes, by round | [Y-16](#y-16-harnesses-runs-checkers-and-gates) |
| 61 | Agent gates | `HarnessesView.tsx` | How each agent app reaches the gate, and whether it can block | [Y-16](#y-16-harnesses-runs-checkers-and-gates) |
| 62 | Pointers at the top | `HarnessesView.tsx` | "n decisions wait in their projects". Built-in checks that fail their own test | [Y-16](#y-16-harnesses-runs-checkers-and-gates) |

### Work (Projects and History today)

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 63 | Projects list | `components/ProjectsView.tsx` (`ProjectList`) | Find, groups by persona, a stale mark, the Workspace entry | [Y-17](#y-17-projects-list-and-project) |
| 64 | Project head | `ProjectsView.tsx` (`ProjectDetail`) | Persona, "Baton changed", path, Copy link, Open the baton, Resume | [Y-17](#y-17-projects-list-and-project) |
| 65 | Last time, and Now | `ProjectsView.tsx` (`LastTime`), `Inspector.tsx` (`BatonFields`) | Where it left off. Each baton field, each with its own link | [Y-17](#y-17-projects-list-and-project) |
| 66 | A link to a status-page item | `ProjectsView.tsx` (`StatusItem`) | Says the item is on the status page and opens it there | [Y-17](#y-17-projects-list-and-project) |
| 67 | The Workspace entry | `ProjectsView.tsx` (`WorkspaceDetail`, `HarnessChanges`) | What waits for you outside any project | [Y-17](#y-17-projects-list-and-project) |
| 68 | Work list | `ProjectsView.tsx` (`ChecklistSection`, `WorkSection`, `WorkItems`, `WorkRow`, `Problems`) | The checklist in working order. GitHub issues read on request | [Y-18](#y-18-project-work-and-asks) |
| 69 | Asks | `ProjectsView.tsx` (`AsksSection`, `AskRow`, `AnswerForm`, `DropForm`, `DecisionNote`, `BeforeNote`), `components/DocSheet.tsx` | Questions waiting on a person. Answer or drop as a proposal. The doc an ask points at | [Y-18](#y-18-project-work-and-asks) |
| 70 | Asks' copies on GitHub | `ProjectsView.tsx` (`AskCopies`, `FoundAnswer`) | Post copies, check them, record an answer found there | [Y-18](#y-18-project-work-and-asks) |
| 71 | Add an item, update the baton's views | `ProjectsView.tsx` (`AddWorkForm`, `ViewUpdate`, `AsksViewUpdate`, `ProposalReview`) | Each is a proposal: the diff first, then Apply | [Y-18](#y-18-project-work-and-asks) |
| 72 | Runs held for your decision | `ProjectsView.tsx` (`RunAskRow`, `InPlaceRun`) | A harness run as an ask in its project | [Y-18](#y-18-project-work-and-asks), [Y-16](#y-16-harnesses-runs-checkers-and-gates) |
| 73 | Sessions | `ProjectsView.tsx` (`Sessions`) | Registered sessions: state, what each holds, paused writes, score, Put first | [Y-19](#y-19-sessions-and-active-work) |
| 74 | Active work | `ProjectsView.tsx` (`ActiveWork`) | The tracker that leads, worktrees and branches, what would collide | [Y-19](#y-19-sessions-and-active-work) |
| 75 | Timeline | `ProjectsView.tsx` (`Timeline`, `MomentRow`) | The project's past by month, by memory tier | [Y-20](#y-20-timeline-connections-and-shared-context) |
| 76 | Connections and tickets | `ProjectsView.tsx` (`Connections`, `Tickets`) | Repos, trackers and checkouts. Open tickets to add to a resume | [Y-20](#y-20-timeline-connections-and-shared-context) |
| 77 | In the shared context | `ProjectsView.tsx` (`Notes`) | What the workspace's shared files say about the project | [Y-20](#y-20-timeline-connections-and-shared-context) |
| 78 | Resume | `ProjectsView.tsx` (`ResumeDialog`), `lib/resume.ts` | The prompt to edit, where it goes, launch or copy | [Y-21](#y-21-resume) |
| 79 | History | `components/HistoryView.tsx` | Gate overrides: why, who, how confirmed, commit, signature, what went in | [Y-22](#y-22-history) |

### Workspaces (Import, Merge and Create today)

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 80 | Imports picker and New import | `components/ImportView.tsx` (`NewImport`) | Pick an import. Start one from a folder path | [Y-23](#y-23-import-a-folder-as-a-new-workspace) |
| 81 | Snapshot, inventory and pre-pass | `ImportView.tsx` (`ImportSteps`, `Prepass`) | What was read, the format, what is accounted for, rule checks, routing | [Y-23](#y-23-import-a-folder-as-a-new-workspace) |
| 82 | Deep scan | `ImportView.tsx` (`Scan`, `ConfirmScan`) | The cost said first. Passes and their state | [Y-23](#y-23-import-a-folder-as-a-new-workspace) |
| 83 | Review of findings | `ImportView.tsx` (`Review`, `FindingSheet`) | Accept, edit or reject each finding. Filters. By domain | [Y-23](#y-23-import-a-folder-as-a-new-workspace) |
| 84 | Fixes for the original | `ImportView.tsx` (`FixBack`) | A branch for your review, never pushed. Nothing for an employer's | [Y-23](#y-23-import-a-folder-as-a-new-workspace) |
| 85 | Write and score | `ImportView.tsx` (`Write`, `GateRow`) | The destination folder. The scorecard's gates | [Y-23](#y-23-import-a-folder-as-a-new-workspace) |
| 86 | Import into this workspace | `components/MergeView.tsx` | Pick a folder. The plan in six groups. A choice per clash. Bring in. Undo | [Y-24](#y-24-import-into-this-workspace) |
| 87 | Create a workspace | `components/CreateView.tsx` | Six steps, then the plan, the gate's verdict and the write | [Y-25](#y-25-new-workspace) |

### People and agents

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 88 | Add, edit and remove a persona | `components/settings/YouSections.tsx` (`PersonaDialog`, `PersonasSection`) | Name, kind, commit name and email, how agents publish, colour | [Y-27](#y-27-personas-edit-add-focus) |
| 89 | Persona in focus | `Rail.tsx`, `YouSections.tsx` (`persona.focus`) | Which persona this device works as by default | [Y-27](#y-27-personas-edit-add-focus), [Y-02](#y-02-phone-chrome) |
| 90 | An agent app's detail | `components/AgentAppsView.tsx` (`AppDetails`, `AppEntries`) | What it reads, how it is found, entries placed | [Y-28](#y-28-agents-detail-connect-hosted) |
| 91 | Connect and disconnect | `AgentAppsView.tsx` (`Connect`) | Every change shown first. Disconnect puts each file back | [Y-28](#y-28-agents-detail-connect-hosted) |
| 92 | Entries placed in agent apps | `AgentAppsView.tsx` (`EntriesPanel`) | The keep-in-every-app switch. Configs. Disconnect all | [Y-28](#y-28-agents-detail-connect-hosted), [Y-32](#y-32-settings-connections) |
| 93 | Hosted surfaces | `AgentAppsView.tsx` (`HostedPanel`, `HostedRow`) | A checklist with reminder dates for connectors and cloud environments | [Y-28](#y-28-agents-detail-connect-hosted) |
| 94 | "Ask first" | `components/Approvals.tsx`, `lib/approvals.ts`, `src-tauri/src/approvals.rs` | A toast, a list, a 2-minute countdown, Allow once, Deny | [Y-26](#y-26-ask-first-an-agents-call-waits) |

### Settings (16 sections today)

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 95 | The frame | `components/SettingsView.tsx`, `settings/Controls.tsx`, `settings/Later.tsx`, `lib/settings.ts` | Section list with Find a setting. Page, group and row. The scope menu. Disclosures. Disabled with a reason | [Y-29](#y-29-settings-frame) |
| 96 | Profile, with Sync and backup | `settings/YouSections.tsx`, `settings/PrefsBackup.tsx` | Name, email, persona in focus. The preferences backup | [Y-31](#y-31-settings-you) |
| 97 | Personas | `settings/YouSections.tsx` | Moves to the drawn Personas place | [Y-27](#y-27-personas-edit-add-focus) |
| 98 | Region & language | `settings/RegionSection.tsx`, `lib/region.ts` | "I'm in", language, formats, time zone, other regions, a live preview | [Y-31](#y-31-settings-you) |
| 99 | Appearance | `settings/YouSections.tsx` | Theme and motion | [Y-31](#y-31-settings-you) |
| 100 | Notifications | `settings/YouSections.tsx` | Four switches and quiet hours | [Y-31](#y-31-settings-you) |
| 101 | Workspaces | `settings/WorkspaceSections.tsx` | Open, persona, add, forget | [Y-30](#y-30-settings-workspace-and-rules) |
| 102 | Rules & instructions | `settings/WorkspaceSections.tsx`, `settings/RuleEditor.tsx` | The files agents read, each one click from the editor | [Y-30](#y-30-settings-workspace-and-rules) |
| 103 | Upkeep, and how it works | `settings/WorkspaceSections.tsx`, `components/SetupSection.tsx` | Status, Check now, schedule. Agents' requests, previews, standing permissions, drift, runs | [Y-30](#y-30-settings-workspace-and-rules) |
| 104 | Accounts & repos | `settings/ConnectionSections.tsx`, `components/AccessDetails.tsx` | Accounts by provider, persona, sign in and out. The diagnostics behind them | [Y-32](#y-32-settings-connections) |
| 105 | Identities & access | `settings/AccessSection.tsx`, `lib/identities.ts`, `src-tauri/src/identities.rs` | Identities with connect and remove. Rules, walls, devices and a tester. The activity log. Ask first status | [Y-32](#y-32-settings-connections) |
| 106 | Integrations and externals | `settings/IntegrationsSection.tsx` | MCP servers and CLIs per persona. Externals with reviewed changes | [Y-32](#y-32-settings-connections) |
| 107 | Agent apps | `components/AgentAppsView.tsx` | Moves to the drawn Agents place | [Y-28](#y-28-agents-detail-connect-hosted) |
| 108 | Agent costs | `settings/CostsSection.tsx`, `lib/cost.ts` | The per-file and per-run limits. How the likely cost is worked out | [Y-32](#y-32-settings-connections) |
| 109 | Plugins | `SettingsView.tsx` (`LATER`) | A placeholder: "comes with Stage 5" | [Y-29](#y-29-settings-frame) |
| 110 | Device & security | `settings/ConnectionSections.tsx` (`DeviceSection`) | Device name, this app, start at login, lock | [Y-33](#y-33-settings-this-device) |
| 111 | About | `settings/AboutSection.tsx`, `lib/updates.ts` | Version, updates, the automatic check | [Y-33](#y-33-settings-this-device) |

### System

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 112 | Tray icon, menu and tooltip | `crates/sy-service/src/main.rs`, `icon.rs`, `status.rs` | Five icon states. Workspace, checks, needs you, next action, Run checks now, Open, Lock, Quit | [Y-34](#y-34-tray-and-notifications) |
| 113 | System notifications | `crates/sy-service/src/notices.rs` | Five kinds, each with one link. Quiet hours. Details only when asked for | [Y-34](#y-34-tray-and-notifications) |
| 114 | First run | none (planned in `docs/plan/03-app-experience.md`, journey 7) | — | [Y-35](#y-35-first-run-and-blocked-states) |
| 115 | The service is not running. The workspace cannot be read | `src-tauri/src/lib.rs` (error text), "Couldn't read the workspace" in views | A line of error text | [Y-35](#y-35-first-run-and-blocked-states) |

### States of drawn screens that Figma leaves out

| # | Drawn screen | What is not drawn | Brief |
|---|---|---|---|
| 116 | Overview | Loading per section, a failed read, no projects, no runs, a call waiting while proposals wait | [Y-06](#y-06-overview-the-parts-not-drawn), [Y-04](#y-04-shell-notices-and-states) |
| 117 | Checks | Nothing failing, 500 files under one check, a failed read, a run in progress on the rows | [Y-07](#y-07-checks-groups-severity-and-states), [Y-08](#y-08-fix-with-an-agent) |
| 118 | Harness change — Review | Many files, a long diff, the file changed since the draft, after approve, reject, a blocked run | [Y-09](#y-09-fixes-and-the-one-review-pattern) |
| 119 | Skills | No skills, a filter with no match, a skill that is gone, the edit form | [Y-11](#y-11-skills-domains-contract-document-load-set) |
| 120 | Knowledge | No file picked, a file that is gone, a long note, a read-only note | [Y-12](#y-12-knowledge-folders-and-the-note-panel), [Y-13](#y-13-editing-a-file) |
| 121 | Harnesses | None, a failed read, checks that fail their own test | [Y-16](#y-16-harnesses-runs-checkers-and-gates) |
| 122 | Personas | The phone detail, no personas, writes that wait on Stage 4 | [Y-27](#y-27-personas-edit-add-focus) |
| 123 | Agents | None found, apps not found here, the detail's real content | [Y-28](#y-28-agents-detail-connect-hosted) |
| 124 | Search | The phone screen, before typing, no results, what opens it on desktop | [Y-05](#y-05-search-and-the-command-menu) |
| 125 | Workspace switch | The desktop menu, one workspace only, a switch that fails | [Y-01](#y-01-desktop-shell), [Y-02](#y-02-phone-chrome) |
| 126 | Swipe actions | Swipes on lists other than Checks | [Y-02](#y-02-phone-chrome) |
| 127 | Quick create | Which rows are real | [Y-02](#y-02-phone-chrome) |
| 128 | Status strip | What it shows when, and its sheet | [Y-02](#y-02-phone-chrome) |
| 129 | Profile button | Where it goes | [Y-02](#y-02-phone-chrome) |
| 130 | Settings | The other sections, the section list, the phone list | [Y-29](#y-29-settings-frame) |

## 3. The whole navigation

One model for phone, medium and desktop. It holds every drawn place and every undrawn one. Widths are the three classes of [apps-contract.md](apps-contract.md) section 3.

### 3.1 The idea

The person comes to Synapse with five questions. Each has one home.

| Question | Home |
|---|---|
| Is the workspace healthy, and what needs me? | **Overview**, then **Checks** |
| What is in it? | **Skills**, **Knowledge** (list, folders, graph), **Harnesses**, **Personas** |
| What is going on with my work? | **Projects** (batons, work, asks, sessions), **History** (what happened and who allowed it) |
| Who is connected? | **Agents** |
| How do I bring more in, or change how it works? | The **workspace menu** (Import a folder, New workspace) and **Settings** |

### 3.2 Every place and how it shows

| Place | Desktop (expanded) | Medium | Phone | Address |
|---|---|---|---|---|
| Overview | Sidebar, group Workspace | Rail | Tab 1 | `/` |
| Skills | Sidebar, with count | Rail | Tab 2 | `/skills?skill=`. The document in focus: `/skill?path=` |
| Knowledge | Sidebar, with count. Views: List, Folders, Graph | Rail | Tab 3. The same view chips | `/library?file=&item=` (`view=folders` is new). Graph: `/graph?node=&view=&flat=&height=` |
| Harnesses | Sidebar, with count. Views: Harnesses, Runs, Checkers, Gates | Rail | Tab 4. The same view chips | `/harnesses?harness=&run=&tab=` |
| Checks | Sidebar, with count. Views: Checks, Fixes, Tools | Rail | Pushed from Overview (as drawn) | `/health?issue=&severity=&tab=&fix=&run=` (the address keeps its name so old links work) |
| Personas | Sidebar, with count | Rail | The profile sheet, then pushed | `/personas?persona=` (new. `/settings?section=personas` lands here) |
| Projects | Sidebar, group **Work**, with count | Rail | Pushed from Overview's Projects section | `/projects?project=&item=&resume=` |
| History | Sidebar, group **Work** | Rail | Pushed from Overview's Activity section | `/history?override=` (`kind=` is new) |
| Agents | Sidebar group, one item per agent app found | Rail: one item for the group | The profile sheet, then pushed | `/agents?app=` (new. `/apps` and `/settings?section=apps` land here) |
| Settings | Sidebar foot | Rail foot | The profile sheet, then pushed | `/settings?section=&tab=` |
| Search | The search button beside the lockup. `/`. ⌘K's last row | The same button in the rail | The search button, bottom left | `/search?q=&kind=` (new) |
| Imports, New workspace | The workspace menu | The same | Quick create. The workspace sheet | `/import?id=&finding=&filter=`, `/merge`, `/create` |
| Review of one proposal | Harnesses › Review (drawn) for a harness change. Checks › Fixes for a fix | The same | Pushed | `/health?tab=fixes&fix=` |
| First run | A full screen outside the shell | The same | The same | `/welcome` (new) |

**Active state.** A place under a section keeps that section's item active (Graph keeps Knowledge active. Fixes keeps Checks active). Search, Imports, New workspace and first run are not under any section, so no item shows active there. The search button shows `current` on Search.

**The sidebar, top to bottom (expanded).**

1. App Lockup, with the search button at the row's end.
2. Workspace switcher (as drawn). The chevron opens the workspace menu.
3. "New skill" (as drawn). It shows only when creating a skill is real (app spec, gap 6).
4. Group **Workspace**: Overview, Skills, Knowledge, Harnesses, Checks, Personas.
5. Group **Work**: Projects, History.
6. Group **Agents**: one item per agent app found on this device.
7. Foot: Settings, and the collapse control.

### 3.3 What kind of layer each thing is

| Thing | Desktop and medium | Phone |
|---|---|---|
| A view of a section (Folders, Graph, Fixes, Tools, Runs, Checkers, Gates) | Filter Chips (single choice) on the page head's title line | The same chips under the title. They scroll sideways |
| An item of the section you are in | The detail column (expanded). A pushed screen (medium) | A pushed screen |
| An item of another section (a check opened from Overview, a run opened from a project) | A **peek**: a sheet over the right side, with "Open in …" | A pushed screen |
| Reading or editing at length (a note, a skill's document) | **Focus**: the list hides. Reading column and a side panel | A pushed screen. The panel's parts are sheets |
| A short form (add a work item, a persona, an account, a trigger) | Dialog, 480 or 640 px | A pushed full screen with `close` and a primary `checkmark` |
| A long flow (Import, New workspace) | A page with a step list beside the step | Pushed screens, one step each |
| A review before something is written (a fix, a merge, an installer, a fact change) | The review layout in the detail column, a peek or a 960 px dialog ([Y-09](#y-09-fixes-and-the-one-review-pattern)) | A pushed screen with labelled Reject and Approve |
| A confirmation | Dialog, 480 px | Sheet |
| A menu (workspace, overflow, scope, filters) | Dropdown menu or popover | Sheet of Nav Items |
| An agent's call that waits | Dialog from the status line | Sheet from the status strip |
| A settings section | The content beside the section list | A pushed screen from the list of sections |
| Live status. Something that waits on you | The status line | The status strip and its sheet |

### 3.4 The open "where does it go" questions, answered as proposals

The numbers are the open questions in [app-synapse.md](app-synapse.md), "Risks and open questions".

| Question | Proposal |
|---|---|
| 1. The places not drawn | All stay. **Projects** and **History** get a second sidebar group, Work. **Graph** becomes a view of Knowledge, beside List and Folders (the graph has always been "one view among many", D84). **The Library's tree** is the Folders view. **its editor** is the note itself (live preview reads as the drawn note). **Health's tabs**: Fixes and Tools become views of Checks. Scorecards move to Imports. **Import, Merge and Create** hang off the workspace menu. "Import a folder" asks first where the folder goes. **The Approvals sheet** becomes a dialog from the status line. |
| 2. A phone target | Unchanged from the app spec: the phone layouts are built and tested in a browser at 390 × 844. This file designs them. Whether the Tauri window's minimum drops below 960 px, so medium shows in the app, is question 8 in section 6. |
| 3. Severity | The row's leading slot holds the severity mark: one of five shapes, with the word in a tooltip and for screen readers. This is `f-severity-icon` as Sean asked for it. The drawn short ID takes that slot when the engine has IDs ([Y-07](#y-07-checks-groups-severity-and-states)). |
| 4. Search, or the palette | Both, with one job each. **Search** is the destination for finding things, with chips by kind. **⌘K** stays a command menu for commands and quick jumps. Its last row hands the words to Search. On desktop the search button sits beside the lockup. `/` opens Search ([Y-05](#y-05-search-and-the-command-menu)). |
| 5. Settings' scope | The drawn screen is the first section, "Workspace". Settings is a section list beside the content, with 12 sections ([Y-29](#y-29-settings-frame)). |
| 6. Standing pane, or panels that overlay | Both, by one rule. A pane that is part of the page stands (list + detail). A panel that opens on demand lays over the content and never pushes it (peek, drawer, flyouts). This keeps `f-panel-overlay` for every panel and takes the drawn list + detail as the page ([Y-03](#y-03-panes-peeks-focus-and-cut-text)). |
| 7. macOS window buttons | In the open sidebar the lockup starts after the window buttons, on the same row. In the rail the mark sits under them ([Y-01](#y-01-desktop-shell)). |
| 11. Icon-only approvals on a phone | Approve, Allow once and Start a run use a Float Button that shows its word (SY-06). |
| 12. A full swipe that spends money | A full swipe on "Agent" opens the cost check and stops there. Nothing runs from a swipe ([Y-02](#y-02-phone-chrome), [Y-08](#y-08-fix-with-an-agent)). |
| The phone profile button | It opens the "You" sheet: persona in focus, then Personas, Agents and Settings ([Y-02](#y-02-phone-chrome)). |
| The phone workspace switcher | Tap the workspace name in the page head's overline on a tab root. Swiping it sideways steps through workspaces, as the decision record says ([Y-02](#y-02-phone-chrome)). |
| The status strip's sheet | Two sections: what needs you, and what is running ([Y-02](#y-02-phone-chrome)). |
| The desktop workspace dropdown | The drawn sheet's rows as a menu, plus "New workspace" and "Manage workspaces" ([Y-01](#y-01-desktop-shell)). |
| Overflow menus on details | Copy link, Open in …, and the item's own secondary actions. Never the only path to a primary action. |

### 3.5 Steps to reach each place

Counted from the Overview. A step is one press.

| Place | Desktop | Phone |
|---|---|---|
| Any sidebar section | 1 | Skills, Knowledge, Harnesses: 1 (tab). Checks, Projects, History: 2 (Overview section, "All") |
| A view of a section (Graph, Fixes, Runs …) | 2 | 2 to 3 |
| Personas, Agents, Settings | 1 | 2 (profile, then the row) |
| A settings section | 2 | 3 |
| Search | 1 (button, `/` or ⌘K) | 1 |
| Import a folder, New workspace | 2 (switcher, row) | 2 (long-press create, row) |
| A fix to review | 1 (the needs-you action) | 1 (the strip's action) |
| An agent's call to answer | 1 (the status line's action) | 1 (the strip's action) |
| A project's work or asks | 2 | 3 |
| Resume a project | 3 (Projects, project, Resume). ⌘K then ⌘↵: 2 | 4 |
| A skill's document, a note's outline | 3 | 3 |

## 4. Briefs

One brief per area or flow. Each is written so two builders would build the same screen. Component names are the code exports of [unicron-contract.md](unicron-contract.md) section 5.1. "SY-nn" is a row of section 1.

### 4.0 Conventions for every brief

These hold in every brief below, so the briefs do not repeat them.

- **Widths.** Compact is under 600 px (the phone chrome). Medium is 600 to 1023 px. Expanded is 1024 px and up. All come from `useViewport`. App code writes no shell media queries.
- **The desktop page.** At 1440 px: sidebar x 48 to 252, content x 276 to 1392. The status line is the content's first row: breadcrumb left, status right, a hairline under it at y 63. Then the page head (`PageHead` lg: overline, title in display-compact, count). Content is flush left and never wider than 1116 px.
- **List + detail.** List column 432 px, a vertical hairline, detail column 648 px. In a narrower window the detail gives up width first, down to 480 px. Then the list, down to 320 px. The detail starts with `PageHead` md (overline, title in the title role), then `FieldRow`s, then `SectionHeader`s with their rows, then the action row: primary first, then secondary, as drawn. With nothing selected the detail column shows the first row's item, as today, unless the brief says otherwise.
- **Medium.** The sidebar is its rail. List and detail are pushed screens: the list first, the detail after a press, with a back button (`arrow--left`) at the start of the status line. Peeks become pushed screens. Dialogs stay dialogs. Unless a brief says more, this is all "medium" means.
- **Phone detail screens.** `TopBar` with back, a small centred title and up to two actions. `FieldRow`s use `size="stacked"`. The bottom row holds at most two Float Buttons and no tab bar (SY-06). A button that approves, allows or spends shows its word.
- **Phone forms.** A pushed full screen: `close` left, centred title, primary `checkmark` right, as drawn on New skill. The check mark's accessible name is the action's word.
- **Layers.** Desktop and medium: `Dialog` 480 px for a question or up to two fields, 640 px for a form, 960 px for a review with a diff. Menus are `DropdownMenu` or `Popover`. Phone: a `Sheet` at content height, or full height when it holds a list.
- **Confirmation.** A dialog on desktop, a sheet on a phone (SY-18). Cancel is `secondary`. The one action repeats the verb that opened it. It is `destructive` only when something is removed.
- **One primary action per screen or layer.** In list + detail the detail owns it. With a layer open, only its primary counts.
- **Review before a write.** Anything that writes files shows the change first and writes on **Approve** ([Y-09](#y-09-fixes-and-the-one-review-pattern)). Approvals never run from a swipe, a link or a notification (D107: "links only show").
- **Lists.** Loading is `Skeleton` rows with a 20 px gap, never the agent motion. Empty is `EmptyState`: overline, title, one line of body, at most one action. A failed read is a `Banner tone="critical"` above the list with the service's own words and **Try again**. The last good list stays under it.
- **A failed action.** One line in `critical-text` beside the control, in the service's own words. Nothing is written when an action fails. The line says so ("Nothing was written: …"), as the code does today.
- **Where status goes.** Live or ongoing: the status line (desktop) or the status strip (phone). Finished: a toast, with **Undo** when the service can undo. Waiting on the person: needs-you, one per screen ([Y-04](#y-04-shell-notices-and-states)).
- **The live color** (`secondary-live`) marks only an agent or a run at work: a running fix, a scan pass, an active session. Never a count, a selection or a link.
- **Meta lines** are mono caps with ` // ` between facts. A missing fact is left out with its separator. Paths are mono, never forced to caps, and cut in the middle when too long.
- **Placeholders.** A word in curly braces, such as {n}, {workspace} or {label}, stands for the real value. It is never shown as written.
- **Real identifiers.** A check shows its own name (`identity.unique`). A proposal, a run, an import and an ask show their own ids. No invented short codes.
- **Counts and times.** Counts go through `counted()` in `lib/format.ts` so words agree in number (`f-grammar`). Times use `ago()` and `changedOn()` from the same file. Digits, never number words.
- **Disabled with a reason.** A control the service cannot act on yet is shown disabled and says why on hover and focus (SY-11). Never a control that fails after the press.
- **Names.** The app's name comes from `brand/brand.json` (D37). New places the name appears go through `scripts/name-ledger.py`.
- **Focus.** Opening a layer moves focus to its first field, or to its safest button when it has no field (Cancel, Deny). Closing returns focus to what opened it. Opening a detail moves focus to its title, not its first button.
- **Motion.** Slides and swipes snap under reduced motion. The 3D graph is flat and still under reduced motion.
- **Themes.** Nothing in these briefs differs between graphite and stone unless the brief says so. The graph and the editor read their colors from the theme's variables, so they follow it too.
- **Each new route and screen state** joins `SCREENS` in `app/scripts/a11y.mjs` and the screenshot run. A screen whose data the service lacks calls `sampleOnly()`.

---

### Y-01 Desktop shell

**Job.** Get to any place in one press, always know which workspace and place you are in, and see at a glance what is running and what waits on you.

**Entry.** Always present at medium and expanded widths. Replaces `TopBar.tsx`, `Rail.tsx` and `Page.tsx`'s header.

**Desktop layout.**

| Region | Parts, top to bottom | Content |
|---|---|---|
| Sidebar, 204 px (`AppFrameSidebar`) | 1. `AppLockup` and, at the row's end, `FloatButton` neutral M `search` | Mark and wordmark from `brand.json`. The search button's name is "Search". It shows `current` on Search. |
| | 2. `Switcher` slot (as drawn) | Overline `WORKSPACE // 01 OF 03` from the workspaces list (with one workspace: `WORKSPACE`). Title: the open workspace's `name`. The chevron Float Button opens the workspace menu. |
| | 3. `Button` primary M, full width, "New skill" | Only when creating a skill is real (app spec, gap 6). Otherwise the row is absent and the sidebar has no primary. |
| | 4. `NavSection` "Workspace" | `NavItem`s as drawn. Counts are real: Skills = `skills.length`. Knowledge = `coverage.files`. Harnesses = `harnesses.length`. Checks = issues that are yours (not upkeep, D193). Personas = the label of the persona this device is focused on, as text in the count slot (the way the drawn agent items show `Live`), else the count of personas (section 6, question 15). Overview has no count. |
| | 5. `NavSection` "Work" | Projects (`roadmap`, count = number of batons from `projects`). History (`recently-viewed`, no count). |
| | 6. `NavSection` "Agents // 02 found" | One `NavItem` (`bot`) per agent app with `detected` true. The count slot reads `Found`. The header counts them. No Live or Off until the agent bridge exists (app spec, gap 10). With none found the group shows one item, "Agents", that opens the place. |
| | 7. Foot | `NavItem` Settings (`settings`). Its count slot reads `Update` when `updateBadge(status)` is true. Pressing the item then lands on Settings › About. At the row's end, an icon `Button` ghost `side-panel--close`: "Collapse the sidebar", with `Kbd` ⌘\\ in its tooltip. |
| Status line (`AppFrameStatusLine`) | Left: breadcrumb. Right: up to two status items (SY-01). | Breadcrumb: mono caps, ` // ` between crumbs, every crumb but the last is a link (this is the way back, `f-page-header`). In a browser on sample data a `Badge` "SAMPLE" follows the breadcrumb. Right, by priority: (1) needs-you: an agent's call waits ([Y-26](#y-26-ask-first-an-agents-call-waits)). (2) live: a run or a read in progress ([Y-08](#y-08-fix-with-an-agent), [Y-04](#y-04-shell-notices-and-states)). (3) the page's own fact (for example `CHECKED // 15:37`). On Overview and Checks that fact is a button, "Check again": it re-reads the workspace (`overview` refetch) and a toast says what the read did. |
| Content | The routed place | — |

**Collapsed rail (56 px).** ⌘\\ or the collapse control. Top to bottom: the mark. `RailItem` `search`. `RailItem` `folder` for the workspace menu (tooltip: the workspace's name). An icon-only primary `Button` `add` when "New skill" exists. One `RailItem` per sidebar item, in the same order, with a hairline between groups. Agents is one `RailItem` (`bot`) for the whole group. Foot: Settings, then `side-panel--open`. Each item's tooltip gives its label and its count. A `RailItem` shows a square mark with a count only when something there waits on you (SY-02): Checks = critical and high issues that are yours (today's badge rule). Harnesses = proposals waiting plus checkers waiting for trust. Projects = decisions waiting in projects (from `harnesses`, the same count the Harnesses page shows today). Settings = no count, a mark when an update is ready. Totals do not show in the rail. A count over 99 reads `99+`. The state is the preference `layout.rail_collapsed`, as today.

**Workspace menu** (`DropdownMenu` from the switcher, sized to its content, `f-u-menu-width`). Overline `WORKSPACES // 03`. One `NavItem` per workspace: `folder` icon, `name`, count slot = `files` when known. The open one is `current`. Then a hairline and three rows: "Import a folder" (`document--import`, [Y-23](#y-23-import-a-folder-as-a-new-workspace)), "New workspace" (`add`, [Y-25](#y-25-new-workspace)), "Manage workspaces" (`settings`, Settings › Workspace). Pressing a workspace switches (`workspace_open`) and closes the menu. The status line shows `OPENING // {name}` while it works. A failure is a critical toast with the service's words. Where switching is not served yet, the other workspaces are disabled with the reason.

**macOS.** With the app's own title bar (`useTitleBar()`), the sidebar's first row and the status line row are the drag region. The lockup starts after the window buttons (x 88 instead of 48), on the same row. In the rail the mark sits under the buttons (y 44). Dialogs and sheets keep the drag strip (`TitleBarDragStrip`). Windows and the browser use the drawn positions.

**Medium.** The rail by default. Expanding the sidebar lays it over the content as a drawer with the menu scrim. It never pushes the content. Esc or a press outside closes it. The Tauri window cannot be narrower than 960 px today, so medium shows only in a browser (section 6, question 8).

**Phone.** [Y-02](#y-02-phone-chrome).

**States.** While the workspace is first read: the sidebar shows its items without counts. A failed read: counts absent. The content shows the failure ([Y-04](#y-04-shell-notices-and-states)). An empty workspace: no counts and no "01 OF 03" drawing slip (app spec).

**Keys and screen reader.** `nav` with the label "Places". Each `NavSection` is a labelled group. The current item has `aria-current="page"`. Shortcuts kept: ⌘K command menu, ⌘\\ collapse, ⌘, Settings, ⌘⇧C copy a link to what is on screen. New: `/` opens Search when focus is not in a field. A rail mark's count is part of the item's name ("Checks, 3 critical or high").

**Keeps and changes.** Keeps: every place, the collapse preference and its key, the update mark, the calls entry (now the status line item), Refresh (now "Check again"), all shortcuts. Changes: the top bar goes away. The brand, the switcher and search move into the sidebar. The profile row goes away (its parts move: persona in focus to the Personas item, the Personas place and the command menu. Settings to the foot item. The disabled Lock item is not rebuilt, since Settings › Device & security already says why locking waits, see section 6, question 6). Count marks are squares (section 6, question 5). The page header's Back button becomes breadcrumb links.

**Data.** `overview` (workspace, issues, coverage, upkeep), `skills`, `harnesses`, `projects`, `agent_apps`, personas and workspaces through `settings/store.ts`, `updateStatusQuery`, `approvalsQuery`.

---

### Y-02 Phone chrome

**Job.** The same reach as the sidebar, in thumb range, with one place for what is live and what waits.

**Entry.** Compact width. The drawn chrome (top row, bottom row, status strip, scrolled state) is built by the drawn slice. This brief fills what the frames leave open.

**Tabs.** The four drawn tabs: Overview, Skills, Knowledge, Harnesses. Overview is the hub: its sections push Checks, Projects and History, and those screens keep the Overview tab active (as the drawn Checks does).

**The page head's overline is the workspace switcher** on tab roots (`PageHead` switcher, Vale U3b): the workspace's name with a 16 px `chevron--down`. A tap opens the drawn switch sheet. A sideways swipe on it steps to the next workspace. The sheet gains two rows under "Import a folder": "New workspace" and "Manage workspaces".

**The profile button** (top right, `user--avatar`. Name "You") opens the **You sheet**.

| Order | Part | Content |
|---|---|---|
| 1 | `SheetHeader` | Overline `YOU // {profile.device}`. Title: the profile name (`profile.name` preference, else the system's) |
| 2 | `SectionHeader` "Persona in focus" | `RadioRow` per persona (label. Description: its `kind`), then "No persona". Sets `persona.focus` on this device at once. A toast names the choice. |
| 3 | `NavItem`s | Personas (count), Agents (count found), Settings (count slot `Update` when a build is ready). Each closes the sheet and pushes its screen. |

**The status strip** shows one `Accessory`, by this priority.

| Priority | Tone | Meta line | Title | Action |
|---|---|---|---|---|
| 1 | needs-you | `AGENT ASKS // 1:42` (the countdown) | `{tool} on {service}` | "Answer" ([Y-26](#y-26-ask-first-an-agents-call-waits)) |
| 2 | needs-you | `AWAITING YOUR REVIEW // 02` | The first proposal's title | "Review" ([Y-09](#y-09-fixes-and-the-one-review-pattern)) |
| 3 | live | `FIXING // 12 OF 55`, `SCANNING // PASS 2 OF 5` or `CHECKING // {workspace}` | What is running, in a few words | none. The strip opens its sheet |
| 4 | live (scrolled only, as drawn) | `CHECKS // 06 FAILING` | `2 changes to review` | none |

A needs-you strip cannot be swiped away. A tap or a swipe up on the strip opens the **Now sheet**: `SheetHeader` overline `NOW`, title "What needs you". `SectionHeader` "Needs you" with one `ListRow` per waiting thing (calls first, then proposals, then runs held for a decision, then setup requests), each opening its place. `SectionHeader` "Running" with one row per run, its segmented `Progress`, and "Stop" where the service can stop it (`agent_fix_stop`). With nothing in either: `EmptyState` "Nothing needs you."

**The create button.** A tap runs the section's own create: on Skills, New skill (when real). On the other tabs it opens quick create. Long-press or swipe up always opens quick create. Quick create lists only what works: "New skill" (when real), "New persona" (disabled with its reason until personas can be saved), "Import a folder" ([Y-23](#y-23-import-a-folder-as-a-new-workspace)), "New workspace" ([Y-25](#y-25-new-workspace)). "New check" is left out: there is no such call (app spec, gap 12).

**Search.** The bottom-left button pushes Search ([Y-05](#y-05-search-and-the-command-menu)).

**Row swipes on the lists Figma does not draw.** Right is the leading action. Left reveals the trailing actions. The outermost is in bold. Every action is also in the row's overflow menu and has a keyboard path.

| List | Right | Left | Full left swipe |
|---|---|---|---|
| Checks (drawn) | Open | **Agent** (Ignore joins when the engine can record and undo it) | Opens the cost check ([Y-08](#y-08-fix-with-an-agent)) and stops. It never starts a run. |
| Fixes, proposals, runs, waiting calls | Open | none | — (approvals never on a swipe) |
| Projects | Open | Copy link, **Resume** | Opens Resume ([Y-21](#y-21-resume)) and stops |
| Skills, Knowledge, Harnesses, History, Imports | Open | Copy link | — |
| Import findings | Open | Reject, **Accept** | Accepts. It is reversible ("Undecide") and writes nothing until the Write step. |
| Asks, sessions, settings rows | none | none | — |

Leading swipes start 24 px clear of the screen edge.

**Back.** A pushed screen's back button returns to where it was pushed from, with the list's scroll place and filters kept.

**States.** No personas: the You sheet's section says "No personas yet." and keeps the three rows. One workspace: the switch sheet lists it and the three action rows.

**Keys and screen reader.** The You sheet's radios are one group named "Persona in focus". The strip is a `status` region. A needs-you strip is announced once when it arrives. Icon-only Float Buttons have names: "You", "Search", "Create".

**Keeps and changes.** Everything the profile menu and the workspace menu do today stays, moved into the two sheets. New: the Now sheet.

**Data.** As [Y-01](#y-01-desktop-shell). `approvalsQuery`. `proposals`. `agent_fix_jobs`. `imports`.

---

### Y-03 Panes, peeks, focus and cut text

**Job.** One set of rules for how a thing opens, so the same press does the same thing everywhere. Answers `f-panel-overlay`, `f-open-in-place`, `f-issue-back`, `f-no-panel-link`, `f-page-header`, `f-hovercard` and `f-copy-output`.

**The rules.**

1. **A pane that is part of the page stands.** List + detail is the page's own layout. Picking a row changes the detail. Nothing slides and nothing is pushed aside.
2. **A panel that opens on demand lays over the content.** It never pushes or resizes what is under it. This covers the peek, the medium drawer, the note panel's flyouts, the graph's find results and every menu.
3. **An item of the section you are in** opens in the detail column.
4. **An item of another section opens as a peek** (SY-03): a sheet over the right 648 px of the content, no scrim, non-modal, so the page under it stays usable and picking another row changes the peek. Its head has: a back button when it was opened from another peek or a list inside one. The kind as an overline. The title. "Open in Checks" (or its own section) as a text button with `launch`. An overflow menu. `close`. Esc closes it. Closing clears it from the address.
5. **Focus** (SY-03) is for reading and editing at length. A `maximize` button in the detail head hides the list column. `minimize` brings it back. The address keeps it (`focus=1`). Used by notes ([Y-12](#y-12-knowledge-folders-and-the-note-panel)) and skill documents ([Y-11](#y-11-skills-domains-contract-document-load-set)).
6. **A thing never opens a page only to show a sheet there.** If the press would do that, it opens the peek where you are.

**Where peeks are used.**

| From | Opens as a peek |
|---|---|
| Overview | A failing check. A proposal. A run |
| Projects | A run held for your decision. A harness change. The doc an ask points at (today's `DocSheet`), opened at its heading |
| Knowledge | A check on this file. A fix waiting for it |
| Skills | A check on this skill. The file of a "used by" row |
| Graph | A node's details. Find's results |
| Harnesses | A proposal filed in a run. A file a checker's hash covers |
| Settings | A rule file in the editor |

**Copy link (D107).** Every detail and peek has "Copy link" in its overflow menu. ⌘⇧C copies the link to the item on screen, or to the place when no item is open. A list has no link of its own (`f-no-panel-link`). The link carries the app form and the web form, as today. Toast: "Link copied".

**Arriving on a link.** The item is scrolled to, selected and ringed for a moment (no ring under reduced motion). An item that is gone shows a `Banner` in the detail: "That item isn't here any more." with "Back to the list".

**Cut text (`f-hovercard`).** Any text that is cut shows in full on hover and on keyboard focus (SY-20): the card opens at the pointer's spot, stays there, wraps between a minimum and a maximum width, and aligns to the start of the line. Titles in list rows clamp at two lines. Meta lines at one. Paths cut in the middle. The app keeps one catch-all for cut text (today's `CutTextHovercard`), so no screen has to opt in.

**Words with a meaning.** `Term` stays: a dotted underline, the plain meaning in a `Tooltip` on hover and focus.

**Output you might copy (`f-copy-output`).** Every block of output or code is a `CodeBlock` (SY-16) or a `DiffBlock` (SY-15) with a copy action. Copying shows "Copied" for 2 s and says it to screen readers.

**Phone and medium.** A peek and a focus view are pushed screens. Flyouts are sheets.

**Keys and screen reader.** A peek is a `complementary` region named by its kind and title. Focus moves to its title on open and back to the row on close. `maximize` and `minimize` are one toggle button with `aria-pressed`.

**Keeps and changes.** Keeps: Copy link, ⌘⇧C, arrival, the source link, cut-text cards, `Term`. Changes: the detail sheet becomes the standing detail column inside a section and the peek across sections. `PaneBar` rows become the page head's actions slot and the chip row.

---

### Y-04 Shell notices and states

**Job.** One place for each kind of message, so the person learns where to look.

| What happens | Where it shows | Parts and words |
|---|---|---|
| A place is loading | In the place | The real page head, then `Skeleton` rows. Never the agent motion. |
| The workspace is being read | Status line (desktop). Status strip (phone) | Live item `CHECKING // {workspace}`. When done it becomes the page's fact, `CHECKED // 15:37`. |
| A read failed | In the place, above the last good content | `Banner` critical: "Couldn't read the workspace." with the service's words and "Try again" |
| A run is going (agent fix, import scan, tool run) | Status line or strip | Live item with a segmented `Progress` and, where it can stop, "Stop" ([Y-08](#y-08-fix-with-an-agent)) |
| A finished action | Toast | One line. "Undo" when the service can undo (`undo`): approving a fix, bringing in a merge, changing a fact, applying a work or ask proposal. Toasts sit clear of the chrome (Vale U21). |
| Something waits on you | Needs-you: the status line item (desktop), the strip (phone), and the `NeedsYou` block on Overview | At most one on a screen. Priority: a call that is counting down, then proposals, then decisions. When a call waits, it is the one needs-you on the screen: Overview's block shows that call and proposals drop to the Next steps list, and the block on Settings › Workspace gives way to a plain `Banner` info with the same words and action. |
| An update is ready | The Settings item's count slot reads `Update` | No banner and no toast |
| Sample data (browser only) | `Badge` "SAMPLE" after the breadcrumb. On a phone, ` // SAMPLE` ends the page head's overline | Tooltip: "Sample data: the engine doesn't provide this yet" |
| A workspace brings preferences this app lacks | Dialog 480 (sheet on a phone), once per workspace | Overline `PREFERENCES // {workspace}`. Title "Which preferences do you want here?". Three `RadioRow`s: "Keep this app's" (default), "Combine" (add what this app lacks, keep its own values), "Use the workspace's". Cancel. Primary "Use these". Toast: "Using {choice} for {workspace}". Nothing changes until the person picks. |
| The window closes during a run | Dialog ([Y-08](#y-08-fix-with-an-agent)) | — |
| The network is down | Beside the control that needs it | Synapse works on local files, so there is no app-wide offline state. Reading GitHub tickets, checking asks' copies, signing in and checking for updates each show their own failed-action line. |

**Keys and screen reader.** The status line's items are a `status` region. A needs-you item is announced once on arrival. Toasts are announced politely. An Undo toast can take focus (Warpcore N-14).

**Keeps and changes.** Keeps every message the app shows today. Changes: the Sample tag moves from each page to the status line. The preferences prompt's three buttons become three choices and one primary.

---

### Y-05 Search and the command menu

**Job.** Search finds a thing by its words. The command menu runs a command or jumps somewhere fast. Answers open question 4 of the app spec.

**Entry.** Search: the search button (sidebar, rail, phone bottom row), `/`, and the command menu's last row. Command menu: ⌘K (Ctrl+K).

**Search on desktop** (the drawn frame, with real data).

| Order | Part | Content |
|---|---|---|
| 1 | Status line | Breadcrumb `Search`. Right: `05 RESULTS` |
| 2 | `SearchField`, focused on arrival | Label "Search skills, knowledge, checks, harnesses, projects". The query lives in the address (`q`). |
| 3 | `FilterChipGroup` single | `ALL n` and one chip per kind that has a result: Knowledge, Skills, Checks, Harnesses, Projects, Settings |
| 4 | Results, grouped under `SectionHeader`s with counts, in the order of each group's best match (today's ranking in `lib/palette.ts`) | Rows as the table below. The matched words are highlighted (Warpcore N-10). |
| 5 | Last row, always, when there is a query | `NavItem` `flow`: "What does “{query}” load?" It opens the load set ([Y-11](#y-11-skills-domains-contract-document-load-set)). |

| Kind | Source (already loaded) | Row title | Meta line | Opens |
|---|---|---|---|---|
| Knowledge | `files` | The path | `node_type`, when typed | The note |
| Skills | `skills` | `name` | `tier // hub` | The skill |
| Checks | `overview.issues` (yours) | `summary`, with the severity mark leading | The check's name `//` the first file | The check |
| Harnesses | `harnesses` | `title` | `id // source` | The harness |
| Projects | `projects` | `title` | The lead of `next_action` | The project |
| Settings | `SETTINGS_SECTIONS` (label and keywords) | The section's label | Its group | The section |

Before typing, the page shows two sections in place of results: "Continue" (the three projects opened last, each with a trailing "Resume" action) and "Opened lately" (the list `remember()` keeps).

**Search on a phone.** A pushed screen: `TopBar` with back and the `SearchField` in the title's place, focused, keyboard up. The chip row scrolls sideways. Results as above. No bottom row.

**The command menu** (`Command` in a 640 px `Dialog`. Desktop and medium only).

| When | Groups, in order |
|---|---|
| Before typing | "Continue" (recent projects. ⌘↵ opens Resume). "Needs you" (fixes waiting, critical or high checks, blocked projects). "Opened lately". "Commands" |
| While typing | Commands, Places, Projects, Skills, Files, Settings: one ranking, groups ordered by their best match, as today. Then the last row: "Search everything for “{query}”", which opens Search with the query. |

Commands: Run checks now. Refresh the index. What will a request load?. Graphite, Stone, Match the system. Focus on {persona} (one per persona). Copy a link to this. Import a folder. New workspace. Collapse the sidebar. Check for updates, Restart to update (when a build is ready), Reload app. In a browser only: the sample data at its extremes.

On a phone there is no command menu. Each command has a plain path: pull down to refresh on Overview and Checks. Appearance in Settings. Persona focus in the You sheet. Copy link in each overflow menu. Import and new workspace in quick create. Updates in Settings › About.

**States.** No results: `EmptyState` (section 5). Sources still loading: the groups that are ready show. A `Skeleton` row stands for the rest.

**Keys and screen reader.** `/` opens Search. In Search: arrow keys move through the results, Enter opens, Esc clears the field, a second Esc goes back to where you were. The result count is a `status`. In the command menu: arrows, Enter, ⌘↵ for a row's second action, Esc.

**Keeps and changes.** Keeps: the palette's ranking, its commands, Resume on ⌘↵, the simulator. Changes: content search gets its own page with chips and adds checks and harnesses, which the palette never searched. The palette's "what would this load" offer becomes the page's last row.

**Data.** `skills`, `files`, `overview`, `harnesses`, `projects`. `simulate` for the last row. No new call.

---

### Y-06 Overview: the parts not drawn

**Job.** Besides the drawn health hero: say what to do next, where the last session left off, and what the projects are waiting on. Today's Home does this. The drawn Overview does not show it yet.

**Entry.** The Overview nav item or tab. The drawn parts (hero, metrics, needs-you block, failing checks, activity) are built by the drawn slice with the honest values in the app spec.

**Desktop layout.** The drawn two columns stay: main column 774 px, right column 318 px. This brief adds four parts.

| Where | Part | Content, in reading order |
|---|---|---|
| Main, as drawn | `NeedsYou` block | One block, by the priority in [Y-04](#y-04-shell-notices-and-states). (1) A call waits: the call's prompt ([Y-26](#y-26-ask-first-an-agents-call-waits)). (2) Proposals wait: overline `AWAITING YOUR REVIEW // 03`. Body: the first two titles. Solid "Review {id}". Text "See all" (opens Fixes, or Harnesses › Review when all are harness changes). (3) Issues need your decision: overline `NEEDS YOUR DECISION // 04`. Solid "Decide" (opens the first in Checks). With none of the three, no block. |
| Main, under the block | `SectionHeader` "Next steps" with count. Action "ALL" when more than five | The ranked list `nextSteps()` gives today, minus the one the block shows. `ListRow` inline: title = the step's lead sentence. Meta = where it is from (the project's title, or `CHECKS`) `//` who it is for (`YOU`, `AGENT`, or the name the baton gives). Status = `REVIEW`, `BLOCKED` or `DECIDE`. Trailing `action` = the step's own button ("Review", "Open"). A row opens the project, or the peek of the fix or check. |
| Main, as drawn | "Failing checks" | The header gets the action "ALL", which opens Checks. A row opens the check as a peek. |
| Right, as drawn | "Activity // today" | `LogRow`s from today's rows of History ([Y-22](#y-22-history)). Header action "ALL" opens History. |
| Right, under Activity | `SectionHeader` "Last session" | Meta `{project title} // {ago} // {agent}`. "What happened" as `type-body`, three lines, then "Show the rest". Up to three next steps, each with a `Badge` (`YOU` or `AGENT`). Text link "Open the project". From the newest baton's `last_action` and `next_action`. With neither: "This baton has no last or next action." |
| Right, under Last session | `SectionHeader` "Projects" with count. Action "ALL" | The five batons changed last. `LogRow`: `ago` in the time slot, the title as text. A row opens the project. |

**Metrics.** Each `Metric` is a link to its section (SY-22). The sub-line under a value shows only a real fact: Knowledge: `{typed} TYPED // {unknown} UNKNOWN` from `coverage`. Harnesses: `{n} PROPOSED` from `harnesses.proposals`. Personas: `{n} ACCOUNTS`. Skills: none.

**What moves off the page.** Home's per-fix actions ("Draft 12", "Fix 80", "See them") move to the section headers in Checks ([Y-07](#y-07-checks-groups-severity-and-states)). They stay one press away through "Failing checks → ALL" and through Next steps.

**Phone layout.** The drawn screen, then, in order: "Failing checks" (three rows, "ALL"), "Next steps" (three rows, "ALL" pushes the whole list), "Projects" (three rows, "ALL" pushes Projects), "Activity" (four rows, "ALL" pushes History), "Last session" (three lines, "Open the project"). The strip follows [Y-02](#y-02-phone-chrome).

**States.** Empty workspace: as drawn. No batons: the Projects and Last session parts are absent. No runs today: Activity shows "Nothing yet today." in the faint text role. Loading: each part shows its header and `Skeleton` rows. Failed read: [Y-04](#y-04-shell-notices-and-states).

**Gestures.** Pull down re-reads the workspace. Row swipes: Open only.

**Keys and screen reader.** Each part is a labelled region. The block's solid action is first in the tab order after the hero.

**Keeps and changes.** Keeps: next steps and their ranking, last session, the projects list, recent runs, the coverage numbers. Changes: Home's name and order. The health card's actions move to Checks. The session card is the right column.

**Data.** `overview`, `projects`, `proposals`, `harnesses`, `agent_fix_jobs`, `tool_jobs`, `history`, `approvalsQuery`.

---

### Y-07 Checks: groups, severity and states

**Job.** Turn hundreds of findings into a few things to do, each with the action that fixes it. Answers `f-health-row`, `f-severity-icon`, `f-give-decision`, `f-upkeep-not-user` and open question 3 of the app spec.

**Entry.** The Checks nav item. Overview's "Failing checks → ALL". A check opened from Search, a note or the tray. The drawn list + detail is the base.

**Flow.** 1. Open Checks. 2. Read the groups, top to bottom. 3. Press a group's action to fix the whole group, or open one row. 4. In the detail, take the action the check offers.

**Desktop layout.**

| Order | Part | Content |
|---|---|---|
| 1 | Status line | `Checks // Failing`. Right: `CHECKED // 15:37` (a button: "Check again") |
| 2 | `PageHead` lg | Overline `CHECKS // 06 FAILING // 09 AT THE LAST RUN` (the second number from the two newest rows of `history`. Left out when there is one run). Title "Checks" with the count of failing checks that are yours. Actions slot: view chips `CHECKS`, `FIXES 03` ([Y-09](#y-09-fixes-and-the-one-review-pattern)), `TOOLS 03` ([Y-10](#y-10-check-tools)). |
| 3 | `FilterChipGroup` single, as drawn | `FAILING n` (yours, the default). `UPKEEP n` (D193: what Synapse looks after). `MIGRATION n` (only while `overview.migrated` is false). "Passing" and "Ignored" join when the engine reports them (app spec, gaps 2 and 4). At the row's end, an icon `Button` ghost `filter`: a menu of the five severities with counts. One choice at a time, pressing it again clears it. The button shows a mark while a filter is on. |
| 4 | The list, in groups | `SectionHeader` per group, with count and an action, in this order. |

| Group (`lib/remedy.ts`) | Header | Header action | What the action does |
|---|---|---|---|
| `waiting` | "Ready to review" | "REVIEW" | Opens Fixes on the first waiting fix |
| `automatic` | "Synapse can fix" | "DRAFT 12" | `draft_fixes`: one change to review. Toast "Drafted 12 fixes" with "Review". |
| `agent` | "An agent can fix" | "FIX 80" | Opens the cost check ([Y-08](#y-08-fix-with-an-agent)). While a run goes, the action is replaced by the run's progress. |
| `decision` | "Needs your decision" | none | — |

**A row** is one check with all its files (`CheckGroup`), not one file.

| `ListRow` slot | Content |
|---|---|
| `leading` | The severity mark of the worst issue in the group: critical `misuse--outline`, high `warning--alt`, medium `warning--diamond`, low `information--square`, info `information`. Critical takes `critical-text`. The rest take the default text color. The word is in the tooltip and read aloud. |
| title | The issue's `summary` |
| meta | The check's name (`identity.unique`) `//` the first file's path |
| status | `52 FILES` when the check covers more than one file. During a run: `Badge` live "FIXING", then "FIXED" or `Badge` warning "NEEDS A LOOK". |
| `action` (desktop) | One small button for this check alone: "Review" (waiting), "Draft 52" (automatic or agent. One kind of fix is drafted for review, `f-draft-scope`). None for a decision. Pressing it never opens the row. |

**The detail** (the drawn layout, with real fields).

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` md | Overline `{check} // {category} // {severity word}`. Title = `summary` |
| 2 | `FieldRow`s | `FILE`: the path, action "OPEN" (the note as a peek). With more than one: `FILES`: the count, and under the rows a list of paths, 20 at a time with "Show 20 more". `FIX KIND`: the kind in words. `WHY NO AGENT`: the reason from `overview.not_for_agents`, when there is one. |
| 3 | Overline "Suggested fix", then `type-body` | The issue's `fix`, in one plain sentence (`f-plain-change`) |
| 4 | Action row | By group. `waiting`: primary "Review the fix". `automatic`: primary "Draft the fix". `agent`: primary "Fix with Claude Code" (`bot`), which opens the cost check. Secondary "Copy as a prompt" (`issue_prompt`. Toast "Copied. Paste it into your agent; the fix it hands back comes here for review."). `decision`: the same two, plus the text button "Open the file", for deciding by hand. This is how a decision is given in the app (`f-give-decision`). "Ignore" is left out until the engine can record and undo it. |

**Upkeep chip.** A read-only list: `LogRow`-style rows with the check's name and how Synapse resolves it (`overview.upkeep`). One caption above: "Synapse looks after these. Nothing for you to do." No actions.

**Migration chip.** Read-only rows, one per rule. A `Banner` info above: "The model migration fixes these everywhere at once."

**Phone layout.** The drawn list and detail. Group headers and their actions as above. The row's `action` lives in the swipe and the overflow menu. Detail bottom row: neutral `overflow-menu--horizontal` (Copy as a prompt, Open the file, Copy link) and the primary Float Button with its word ("FIX", "DRAFT" or "REVIEW").

**States.** Nothing failing: `EmptyState` (section 5) with "Check again". One check with 500 files: one row. The detail pages its files. A severity filter with no match: "Nothing at this level." and "Clear the filter". Failed read: [Y-04](#y-04-shell-notices-and-states). A run in progress: [Y-08](#y-08-fix-with-an-agent).

**Gestures.** As drawn and [Y-02](#y-02-phone-chrome).

**Keys and screen reader.** The list is one list with group headings. A row's name is "{severity}, {summary}, {n} files". The row's `action` is a separate button after it in the tab order. ↑ and ↓ move between rows. Enter opens.

**Keeps and changes.** Keeps: the six groups, grouping by check, the bulk and single actions, the severity filter, upkeep kept apart from the person's issues, copy as a prompt. Changes: tabs become view chips. Severity moves to the leading mark. Tinted group bands become plain section headers. The trend line becomes two numbers in the overline, with every run listed in History.

**Data.** `overview` (issues, automatic, not_for_agents, upkeep, migrated), `proposals`, `agent_fix_estimate`, `agent_fix_jobs`, `history`.

---

### Y-08 Fix with an agent

**Job.** Before an agent spends anything: say what it will fix, what changes and what it will likely cost. Then show the run without asking for attention. Answers `f-bulk-fix`, `f-draft-scope`, `f-plain-change`, `f-cost-settings`, `f-cost-interstitial`, `f-send-to-agent` and risk 12 of the app spec.

**Entry.** "FIX 80" on a group, "Draft 52" on a row, "Fix with Claude Code" in a detail, the "Agent" swipe. All four open the same cost check. Nothing starts before its primary button.

**Flow.**

1. **Cost check.** `Dialog` 640 px (a full-height sheet on a phone).
2. **Start.** The dialog closes. The run lives in the background service.
3. **Running.** The status line or strip shows it. The rows being fixed show a live mark.
4. **Done.** A toast, with "Review" when there is something to review.

**The cost check.**

| Order | Part | One check or one file ("Draft") | A whole group ("Fix") |
|---|---|---|---|
| 1 | Dialog header | Overline `CLAUDE CODE // 52 FILES`. Title "Draft 52 fixes" | Overline `CLAUDE CODE // 80 ISSUES`. Title "Fix 80 issues" |
| 2 | Body | `SectionHeader` "What needs fixing": the file names, the first six, then "and 46 more" (opens the rest). `SectionHeader` "What changes": one plain sentence from the estimate's `change`. | One sentence: "The fixes are made, checked, committed and merged. You don't review each change." No file list. |
| 3 | "Not included" (only when files are left out) | One line per reason, with its count | The same |
| 4 | `FieldRow`s | `LIKELY TOKENS` (compact: `1.2m`). `LIKELY COST` (a range: `$3.10 to $9.40`). `LIMITS` (`$0.50 a file // $20 a run`, action "CHANGE": Settings › Agents) | The same |
| 5 | `Banner` compact, warning (only when the estimate may reach a limit) | "This run may reach its limit. Files past the limit aren't started." | The same |
| 6 | Footer | Cancel. Primary "Draft 52" | Cancel. Primary "Fix 80" |

While the estimate loads, the cost rows are `Skeleton`s and the primary is disabled. If the estimate fails: a critical line with the service's words. The primary stays disabled.

**Running.** Status line item, live tone: `FIXING // 12 OF 55`, a segmented `Progress`, and the action "STOP". On a phone: the live strip. "Stop" is in the Now sheet. In Checks, the group's header shows the same numbers in place of its action, and each row shows its mark ([Y-07](#y-07-checks-groups-severity-and-states)). "STOP" finishes the files in hand and starts no more (`agent_fix_stop`). The item then reads `STOPPING // 2 FILES LEFT`.

**Done.**

| Outcome | What shows |
|---|---|
| Drafted for review | Toast "Drafted 52 fixes" with "Review" (opens Fixes) |
| Fixed and committed | Toast "Fixed 80 and committed" with "Details" |
| Some files could not be fixed | Toast "Fixed 71. 9 need a look." with "Details" |
| Made but not committed | Status line item, critical tone: `NOT COMMITTED`, action "COMMIT AGAIN" (`commit`). It stays until it works. |

**Details** is a 640 px dialog: overline `RUN // {started}`. Title "What the run did". A `CodeBlock` with the run's own words, or each file it could not fix and why. Close.

**Closing the window during a run.** `Dialog` 480 px: title "Claude Code is still fixing". Body "The run continues in the background. Files already fixed are kept either way." Text button "Cancel". Secondary "Stop after these files". Primary "Keep fixing and close".

**Phone.** The cost check is a full-height sheet. Its primary is a full-width `Button` with the word and the count. The "Agent" swipe opens it and stops there.

**States.** No agent can run here: the entry buttons are disabled with the reason. Limits not set: the `LIMITS` row reads "Not set" and the primary is disabled until they are (action "SET").

**Keys and screen reader.** The dialog opens with focus on Cancel. The progress item is a `status` that announces at a quarter, a half and three quarters, not on every file.

**Keeps and changes.** Keeps the whole flow and its words. Changes: progress moves from the page to the status line. The estimate's numbers become three Field Rows.

**Data.** `agent_fix_estimate`, `agent_fix`, `agent_fix_jobs`, `agent_fix_stop`, `commit`. The cost-limits preference (`agents.cost_limits`, named `COST_LIMITS_KEY` in `lib/cost.ts`, set in [Y-32](#y-32-settings-connections)).

---

### Y-09 Fixes and the one review pattern

**Job.** Every change an agent or the app proposes looks the same and is decided the same way: read what it does, read the change, approve or reject. This is D84's rule, in the drawn Review layout.

**Entry.** The view chip `FIXES` on Checks. The needs-you action. A "Ready to review" row. A toast's "Review". The drawn Harness change review is the same pattern under Harnesses.

**The review layout** (the drawn desktop frame `43:1066`, generalised).

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` md | Overline: the proposal's id `//` who drafted it `//` `n FILES`. Title: what it does, as a sentence. |
| 2 | `FieldRow`s | The facts a person weighs: what it does, what to weigh, why. Rows with nothing to say are left out. |
| 3 | The change | A `DiffBlock` per file (SY-15): path, `+n −n`, a state badge. The first file is open. The rest are folded. With more than five files, a file list comes first and each row opens its diff. |
| 4 | Action row | One primary that names the thing ("Approve {id}"), one secondary ("Reject"). Nothing is written before the primary. |
| 5 | After | A toast with "Undo" where the service can undo. The detail then shows the new state and, for an applied change, a secondary "Undo". |

**Every use of the pattern.**

| What is reviewed | Where | Primary / secondary | Service calls | Brief |
|---|---|---|---|---|
| A harness change | Harnesses › Review (drawn) | Approve {id} / Reject | `proposal`, `apply`, `dismiss` | drawn |
| A drafted fix | Checks › Fixes | Approve / Reject | `proposal`, `apply`, `dismiss`, `undo` | this brief |
| A fact changed everywhere | Dialog 960 | Change in n files / Cancel | `impact`, `apply`, `undo` | [Y-14](#y-14-change-a-fact-everywhere) |
| A folder brought into this workspace | The merge plan page | Bring in n files / Cancel | `merge_plan`, `merge_apply`, `undo` | [Y-24](#y-24-import-into-this-workspace) |
| A work item, an answer, a dropped ask, a view update | Dialog 640 from the project | Approve / Cancel | `work_add`, `ask_answer`, `ask_drop`, `work_view`, `asks_view`, `apply`, `undo` | [Y-18](#y-18-project-work-and-asks) |
| An installer's changes | Dialog 960 from Settings | Apply / Cancel | `setup_plan`, `setup_apply` | [Y-30](#y-30-settings-workspace-and-rules) |
| A change to an external | Dialog 640 from Settings | Apply / Cancel | `externals_plan`, `externals_apply` | [Y-32](#y-32-settings-connections) |
| Connecting an agent app | Dialog 960 from the agent | Connect / Cancel | `surface_plan`, `surface_install` | [Y-28](#y-28-agents-detail-connect-hosted) |
| A checker's version to trust | The checker's detail | Trust this version / — | `harness_trust_tool` | [Y-16](#y-16-harnesses-runs-checkers-and-gates) |
| An import finding | The finding's peek | Accept / Reject (a decision, not a write) | `import_review` | [Y-23](#y-23-import-a-folder-as-a-new-workspace) |

**The Fixes view.**

| Order | Part | Content |
|---|---|---|
| 1 | Status line | `Checks // Fixes`. Right: `03 WAITING` |
| 2 | `PageHead` lg | Overline `FIXES // 03 WAITING`. Title "Fixes". The view chips |
| 3 | `FilterChipGroup` single | `WAITING n`, `APPLIED n`, `CLOSED n` (rejected, undone and replaced) |
| 4 | List | `ListRow`: title = the proposal's title. Meta = who drafted it `//` `n FILES` `//` `ago`. Status = `REVIEW`, `APPLIED`, `UNDONE`, `REJECTED` or `REPLACED` |
| 5 | Detail | The review layout. `FieldRow`s: `WHAT IT DOES`, `WHAT TO WEIGH`, `STATE`, `DRAFTED`. For an applied fix the action row is one secondary "Undo". For a replaced one, a `Banner` info names the proposal that replaced it. |

**Words.** The app says **Approve** and **Reject** for every proposal that writes files. Today it says Accept and Reject in one place and Apply and Dismiss in another. The drawn frame says Approve (section 6, decision 3). An agent's call keeps **Allow once** and **Deny**: it is a permission for one action, not a change to read.

**Phone layout.** A pushed screen as drawn (`42:232`): head, stacked `FieldRow`s, then the file list. A file row pushes its diff. Bottom row: neutral Float Button "REJECT" (`close`) at the start and primary Float Button "APPROVE" (`checkmark`) at the end, both with their words (SY-06). The drawn frame shows icons only. The words make a one-tap approval deliberate (app spec, risk 11).

**States.**

| State | What shows |
|---|---|
| Nothing waiting | `EmptyState` (section 5) |
| The file changed since the draft | The approve fails and nothing is written. `Banner` critical: "The file changed since this was drafted. Nothing was written." with the service's words. The proposal stays. |
| A long diff | 80 lines, then "Show n more lines" |
| The run that filed it is blocked | `Banner` compact, warning, with the gate's note. Approve stays available |
| "Request changes" (drawn on the harness review) | Left out until an agent can receive it (app spec, gap 8) |

**Gestures.** None that decide. Right swipe opens.

**Keys and screen reader.** The detail opens with focus on its title. The diff is one focusable, scrollable region per file. `+` and `−` marks are always present, so color is never the only sign. Added lines sit on `diff-added`, removed on `diff-removed` (section 6, question 11).

**Keeps and changes.** Keeps: every proposal state, undo, the diff first. Changes: one layout and one pair of words for all of them. Health's Fixes tab becomes a view of Checks.

**Data.** `proposals`, `proposal`, `apply`, `dismiss`, `undo`.

---

### Y-10 Check tools

**Job.** Run one of the workspace's own maintenance tools and read what it said. Today this is Health's Tools tab.

**Entry.** The view chip `TOOLS` on Checks. The command "Run checks now". A tool run's row in History.

**Desktop layout.** List + detail.

| Part | Content |
|---|---|
| Status line | `Checks // Tools`. Right: `03 TOOLS` |
| List | One `ListRow` per offered run (`tools`): title = its `label` (Doctor, Harness, Nightly rebuild). Meta = what it does (`does`), one line. Status = its last run: `PASSED`, `FAILED`, `Badge` live "RUNNING", or `NOT RUN`. Trailing `action` "Run" |
| Detail head | Overline `TOOL // {tool} // {run}`. Title = the label |
| `FieldRow`s | `DOES`. `WRITES`: "Nothing", "This workspace" or "Outside the workspace" (`safety`). `NETWORK`: "Uses it" or "No". `TIME LIMIT`: seconds. `LAST RUN`: started, outcome, how long |
| Sections | "Issues it raised" with count: rows that open the check as a peek. "Output": a `CodeBlock` of `stdout`. "Errors": a `CodeBlock` of `stderr`, only when there is any. |
| Action row | Primary "Run". A run that writes asks first: confirmation "Run {label}? It can change files in this workspace." Cancel / "Run". |

**Running.** The status line shows a live item `RUNNING // {label}`. The row's status is live. The detail's "Output" fills when the run ends.

**Phone.** List, then a pushed detail. Bottom row: primary Float Button "RUN".

**States.** No tools: `EmptyState` (section 5), no action. Tools could not be read: [Y-04](#y-04-shell-notices-and-states). A run timed out: `LAST RUN` reads "Stopped at its time limit".

**Keys and screen reader.** The output blocks are focusable regions with a copy action.

**Keeps and changes.** Keeps everything. Changes: a view of Checks in place of a tab of Health. A failed run's issues still join Checks.

**Data.** `tools`, `tool_run`, `tool_jobs`.

---

### Y-11 Skills: domains, contract, document, load set

**Job.** Besides the drawn list and detail: keep the structure skills have (domain, foundation, hub, spoke), show the whole contract, let the document be read, and answer "what will this request load?"

**Entry.** The Skills nav item or tab. The load set also opens from Search's last row and the command menu.

**The list.** The drawn chips become: `ALL`, `FOUNDATIONS`, `HUBS`, `SPOKES`, `CROSS-CUTTING`, `FAILING`, each with its real count. The row scrolls sideways when it does not fit. Under `ALL` the list is grouped by `domain`: one folding `SectionHeader` per domain with its count (SY-12). Inside a domain the order carries the structure: foundations first, then each hub followed at once by its spokes, then cross-cutting skills. A row is the drawn `ListRow`: title = `name`. Meta = `tier // hub`, then `n TRIGGERS`. Status = the failing check's word when the skill has an issue. Use counts and "this week" are left out (app spec, gap 5).

**The detail.** The drawn head and rows, with every real field.

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` md | Overline `SKILL // {tier} // {domain}`. Title = `name`. Actions: `maximize` (the document, in focus), overflow (Edit, Open the file, Copy link) |
| 2 | `type-body`, three lines | What it is for: the lead of `description` |
| 3 | `FieldRow`s | `HUB`. `TRIGGERS`: the words, or "None" with the action "ADD". `NEEDS FIRST`. `GOVERNED BY`. `RELATED`. `DEFERS TO`. `SURFACES`. `CHECK`: the failing check's name, action "OPEN" (peek). A row with no value is left out, except Triggers. Each skill name in a value is a link to that skill. |
| 4 | `SectionHeader` "Loads with “{first trigger}”" with count (the drawn "Load chain") | `ListRow`s with a mono index: 01, 02 … from `simulate`'s `load`. Status = the tier, and `THIS SKILL` on its own row |
| 5 | `SectionHeader` "Used by" with count | Rows from `backlinks`: the path. Meta = the kind of link. "Nothing links here." |
| 6 | Text button "Read the document" | Opens focus |

**Focus: the document** (today's skill page). The list hides. Reading column, 720 px: the skill's document in live preview, read-only. Side panel, 312 px: the contract (parts 3 to 5 above). A wikilink in the document opens the skill it names, or the file. "Edit" opens the file in Knowledge ([Y-13](#y-13-editing-a-file)).

**Edit, and "ADD" triggers.** There is no skill form in the engine. A skill is changed through its file. So both open the file's **Properties** ([Y-12](#y-12-knowledge-folders-and-the-note-panel)) in a 640 px dialog titled "Edit {name}": the frontmatter as a form built from the skill's schema. Each field saves on Enter or when focus leaves it, through the writer. A link at the foot: "Edit as text" opens the file. When the type has no schema the dialog says so and offers only that link.

**The load set** ("What will a request load?", journey 5). A peek on desktop, a pushed screen on a phone.

| Order | Part | Content |
|---|---|---|
| 1 | Head | Overline `LOAD SET`. Title "What a request loads" |
| 2 | `TextField` | Label "A request". Filled with the words that opened it. The answer updates as you type (`simulate`) |
| 3 | `SectionHeader` "Loads" with count | Indexed `ListRow`s in load order, foundations first. Status = the tier. Matched skills marked `MATCHED` |
| 4 | `SectionHeader` "Suggests" with count | Related skills, shown and never loaded |
| 5 | `SectionHeader` "Checks after" with count | The lenses that run after the work |

The plan's token cost is left out: `simulate` does not return one (section 6.3).

**Phone.** The drawn list and detail. The detail's `edit` button opens the Edit form as a pushed screen. "Read the document" pushes it. The contract is a sheet from an `information` Float Button.

**States.** No skills: `EmptyState`. A chip with no match: "No skills here." A skill that is gone: `EmptyState` "No skill by this name." with "Back to Skills". Routing still loading: `Skeleton` rows in part 4. A taken trigger in New skill: the Text Field's error state with the engine's words after the attempt. The app cannot pre-check it, since the skills list carries only a trigger count.

**Keys and screen reader.** Domain headers are buttons with `aria-expanded`. The load chain is an ordered list.

**Keeps and changes.** Keeps: the domain order, every contract field, the page with the document, the simulator, `f-domains-field` (no request field on the list). Changes: the tree becomes one grouped list. The sheet becomes the detail. The page becomes focus.

**Data.** `skills`, `file`, `backlinks`, `simulate`, `frontmatter`, `save`, `overview` (issues by file).

---

### Y-12 Knowledge: folders and the note panel

**Job.** Find a file by where it lives, not only by what changed lately. With a file open: see its outline, its properties, its facts, its links and its checks without losing room for the text. Answers `f-library-panel`.

**Entry.** The Knowledge nav item or tab. The view chips. Any link to a file.

**The views.** `FilterChipGroup` single in the page head's actions slot: `LIST` (the drawn "Needs a fix" and "Recent"), `FOLDERS`, `GRAPH` ([Y-15](#y-15-graph)). The choice is kept in the address (`view`) and remembered.

A note for the drawn List view: `files` has no modified time, but `graph` gives one for every typed file (`GraphNode.modified`). "Recent" can be built from it today, for typed files, with no new call.

**Folders view: the list column.**

| Order | Part | Content |
|---|---|---|
| 1 | `SearchField` | Label "Filter files". While it has text the tree becomes a flat list of matches, each with its full path. |
| 2 | `NavSection` as a tree (SY-08) | Folders in the workspace's own layout: `folder` or `folder--open`, the name, the count of files inside. Files: `document`, the title or file name. The count slot shows the number of issues on the file when there are any, and `UNKNOWN` when the index could not type it (`class` unknown). The folders that hold the open file start open. |

**The note (detail column), in both views.**

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` md | Overline `KNOWLEDGE // {folder} // {node_type}`. Title = the file's title, else its name. Status `Badge` "READ-ONLY" when it cannot be written. Actions: `maximize` (focus), overflow (Copy link, Show in the graph, Copy the path) |
| 2 | A row of text buttons (`Button` ghost, small) | `OUTLINE 06`, `PROPERTIES`, `FACTS 02`, `CHECKS 01`. Each opens a flyout beside it: a `Popover` with a header (overline title, close) that also closes on a press outside (SY-19). A button with nothing behind it is left out. |
| 3 | The text | The editor in live preview ([Y-13](#y-13-editing-a-file)). It reads as the drawn note. |
| 4 | `SectionHeader` "Links" with count, as drawn | "Links here": one row per backlink (`backlinks`): the source's path. Meta = how it links (`link`, `embed`, or the frontmatter field). "Links out": the wikilinks in this file. A row opens the note or the skill. "Nothing links here." / "No links in this file." |

**The flyouts.**

| Flyout | Content |
|---|---|
| Outline | The headings as an indented list. A press scrolls to the heading. "No headings." |
| Properties | The frontmatter as a form built from the file type's schema: one stacked `FieldRow` per field, with its control. A field saves on Enter or when focus leaves. Clearing an optional field removes it. An unset field reads "Not set". At the foot: "Edit as text" (scrolls the editor to the frontmatter). No schema: "This file's type has no schema, so its frontmatter is edited as text." Read-only: "This file can't be edited here." |
| Facts | One row per fact slot in the text: its value. "Where it's used": its home, the slots that copy it, the views that show it, plain mentions, and "some out of date" when so. The action "Change it everywhere" ([Y-14](#y-14-change-a-fact-everywhere)) |
| Checks | The issues that name this file, each opening the check as a peek. Fixes waiting for it, each opening its review. "The checks found nothing in this file." |

**Focus** (`maximize`). The list hides. Reading column, 720 px: the note. Side panel, 312 px: the **outline, always shown**, with the heading in view marked by the 2 px edge. Under it three `NavItem`s, Properties, Facts and Checks, each opening its flyout to the panel's left. Then "Links" as in part 4. This is the panel Sean described: the outline always there, the rest one press away, the text with the most room. In the browse layout the outline is one press away, because 648 px cannot hold both (section 6, question 9).

**Phone.** The drawn list and note. The note is pushed and read-only until "Edit". Bottom row: neutral `list` (Outline, a sheet), neutral `information` (Properties, Facts and Checks as sections of one sheet), primary `edit`. The Links section ends the note.

**States.** No file picked (Folders view, nothing in the address): `EmptyState` in the detail (section 5). The file is gone: `Banner` "This file isn't here any more." with "Back to the list". A long note: the head collapses to a small sticky row with the title and the four buttons. No files at all: the drawn empty workspace.

**Gestures.** Row swipes per [Y-02](#y-02-phone-chrome).

**Keys and screen reader.** The tree is a `tree`: ↑ ↓ move, → opens a folder, ← closes it or goes to its parent, Enter opens a file. Each flyout is a dialog named by its title. Esc closes it and returns focus to its button.

**Keeps and changes.** Keeps: the tree and its filter, the issues mark, every part of the file panel, Copy link. Changes: the tree is one of three views. The panel's tabs become flyouts. The standing panel exists only in focus.

**Data.** `files`, `file`, `backlinks`, `frontmatter`, `impact`, `overview` (issues by file), `proposals`, `graph` (for Recent).

---

### Y-13 Editing a file

**Job.** Change a file in place and never lose a change made somewhere else at the same time.

**Entry.** Any note in Knowledge. A rule file from Settings ([Y-30](#y-30-settings-workspace-and-rules)). "Edit" on a skill ([Y-11](#y-11-skills-domains-contract-document-load-set)). A link to a line (`item=`).

**The editor.** CodeMirror in live preview, in Unicron's type roles (section 1.5): text in `type-body` on the reading measure, headings in `type-title` and `type-subtitle`, the frontmatter block in mono on `surface-raised`, links in `primary-text`. Markup shows only on the line being edited. `[[` offers the names files can be linked by, in a `Popover` list. ⌘-click (Ctrl-click) opens a link. Its tooltip says so. A fact slot reads as its value, with a hairline under it. Its markers show on the edited line.

**Saving.** The file saves by itself when typing pauses, and on ⌘S. The state shows as the page's fact in the status line.

| State | Status line (desktop) | Phone, under the top bar's title |
|---|---|---|
| Unchanged | `SAVED // 14:02` | `SAVED 14:02` |
| Saving | `SAVING` | `SAVING` |
| Could not save | Critical item `NOT SAVED`, action "TRY AGAIN" | The same words in `critical-text`. "Try again" in the overflow |
| Changed on disk while you edit | Item `CHANGED ON DISK`, action "REVIEW THE MERGE" | A `Banner` compact above the text |
| Deleted on disk | Critical item `DELETED ON DISK` | The same |

**Read-only.** The head carries the `Badge` "READ-ONLY" and the text does not take a cursor. A file the app cannot show at all: `EmptyState` "This file can't be edited here."

**Changed elsewhere.** A `Banner` compact, warning, above the text: "This file changed on disk while you were editing. Your next save merges the two; nothing is overwritten." Action: "Review the merge". Changes that do not overlap are combined without asking.

**The merge** (`Dialog` 960 px. A pushed screen on a phone).

| Order | Part | Content |
|---|---|---|
| 1 | Header | Overline `MERGE // {path}`. Title "The file changed on disk while you edited it" |
| 2 | One line | "{n} changes were combined. {n} places need your choice." |
| 3 | One block per place both sides changed | Overline `PLACE 01 OF 03`. Two `DiffBlock`s side by side (stacked on a phone), labelled `MINE` and `ON DISK`. A `RadioGroup` (SY-14): "Keep mine", "Keep the disk's", "Keep both". |
| 4 | Footer, sticky (`f-u-sticky-footer`) | Text button "Discard mine, use the disk's" (asks first: "Discard your changes to {file}?"). Cancel. Primary "Save the merge" |

**Deleted elsewhere.** A `Banner` critical: "This file was deleted somewhere else. Your text is kept here until you leave." Action: "Copy the text".

**A link to a line.** The cursor goes to the heading or anchor and the line is marked as the arrival. If it is gone: toast "“{item}” isn't in this file any more."

**Phone.** The note opens read-only. "Edit" turns the top row into `close`, the title with the save state under it, and a primary `checkmark` ("Done"). The keyboard pushes the text up. No bottom row while editing.

**Keys and screen reader.** The text is in the tab order and named by the file's title. The save state is a polite `status`. ⌘S saves at once. Esc leaves the text for the page.

**Keeps and changes.** Keeps every rule of today's editor (exact text, the file's own line endings, compare and swap, merge, autosave, leaving saves). Changes: the look. The save state's place. The merge's choices become radios with one primary.

**Data.** `file`, `save`.

---

### Y-14 Change a fact everywhere

**Job.** Change one fact in its home and see everything that follows before it is written (journey 6).

**Entry.** "Change it everywhere" in a note's Facts flyout or on a Properties field.

**Flow.** 1. Type the new value. 2. Preview what it reaches. 3. Approve. 4. Undo from the toast if it was wrong.

**Layout** (`Dialog` 960 px. A pushed screen on a phone). One of the review uses in [Y-09](#y-09-fixes-and-the-one-review-pattern).

| Order | Part | Content |
|---|---|---|
| 1 | Header | Overline `FACT // {fact id} // HOME {path}`. Title "Change {fact} everywhere" |
| 2 | `TextField` | Label "New value". Helper "Now: {current value}" |
| 3 | `SectionHeader` "Updates with it" with count | Rows: each file that changes. Caption: "Its home, every slot that copies it, and every view that shows it." |
| 4 | `SectionHeader` "Mentions to check by hand" with count | Rows: plain text that matches. Caption: "These aren't changed: the same words may mean something else." A row opens the file as a peek. |
| 5 | `SectionHeader` "History, left alone" with count, folded | Caption: "Session logs, archives and decisions keep what was true then." |
| 6 | The change | One `DiffBlock` per file, folded past the first |
| 7 | Footer | Cancel. Secondary "Preview" until the value has been previewed. Then primary "Change in {n} files" |

**After.** Toast "Changed {fact} in 12 files" with "Undo".

**States.** Finding where it is used: `Skeleton` rows in parts 3 to 5. The primary is disabled. The value is unchanged: the primary is disabled. Nothing copies it: part 3 lists only its home. A failure: "Nothing was written: {the service's words}".

**Keys and screen reader.** Focus starts in the field. Enter runs Preview, never the change.

**Keeps and changes.** Keeps the three groups, the preview step, undo. Changes: the layout joins the review pattern.

**Data.** `impact`, `proposal`, `apply`, `dismiss`, `undo`.

---

### Y-15 Graph

**Job.** See how the files connect: what clusters, what hangs loose, what a file touches. With a list that says the same for anyone who cannot or would rather not use a picture. Answers the nine graph notes (`f-graph-legend`, `-legend-toggle`, `-legend-collapse`, `-view-toggle`, `-icon-buttons`, `-find`, `f-graph-toggle-group`, `f-graph-legend-fab`, `f-graph-spheres`).

**Entry.** The view chip `GRAPH` on Knowledge. "Show in the graph" on a note or a skill. A link (`/graph?node=`). The command menu.

**Desktop layout.** The Knowledge nav item stays active. The content is one full-width column. There is no list column.

| Order | Region | Content |
|---|---|---|
| 1 | Status line | `Knowledge // Graph`. Right: `1,204 FILES // 3,410 LINKS // 12 UNRESOLVED` (`nodes.length`, `edges.length`, `unresolved`) |
| 2 | `PageHead` lg | As Knowledge: overline, title, the view chips with `GRAPH` on |
| 3 | Toolbar, one 48 px row | From the left: `ToggleGroup` of two icon buttons, "Graph" (`chart--network`) and "List" (`list`): one is always on. Icon toggle "Flatten" (key F). `Select` "Height": "By tier" or "By last change". `SearchField` "Find a file". At the end: icon `Button` `filter` with a count mark when filters are on. Each icon button's tooltip gives its name and key. |
| 4 | The stage | Fills the rest of the window: the 3D scene on `surface-ground`, no frame. Bottom right: the keys as `Kbd` hints (← → turn, + − zoom, F flatten, Home reset, Esc let go) and, beside them, a `FloatButton` neutral M `legend`: "Legend". It toggles and shows `current` while the legend is open. The legend starts closed. |

**What the picture means.** A node's color is its type, from the swatches (SY-23). Its size is how many links it has. A solid line is a typed relation. A dashed line is a link in the text. Each kind of line has its own swatch. The selected node and its links take `primary-fill`. The rest dim. The live color is not used: nothing here is an agent at work. In 3D, with the camera off its axis, each area of a domain gathers into a sphere inside a faint shell. Hovering the shell names its hub or group. Flatten shows the 2D map as today.

**Legend** (`Popover` with a header: overline `LEGEND`, the text button "Show all", close).

| Group | Rows |
|---|---|
| "Color: type" | One toggle row per type: a swatch square and the name. A hidden type is struck through. |
| "Size: links" | Three dots: none, a few, many |
| "Lines: links between files" | One toggle row per kind: a short solid or dashed line and the name |
| "Groups: one area of a domain" | One `ToggleRow` "Show the spheres". Off, the grouping stays and only the shells go. |

The legend shapes the picture only, not the list.

**Filters** (`Popover` with a header: `FILTERS`, close). "Show these types": a `Checkbox` per type (none ticked shows all). "Region": a `Select`, "Every region" first. "Changed": any time, the last day, 7, 30 or 90 days. `ToggleRow` "With issues". Text button "Clear filters".

**Find.** Typing lists matches as you type, in a peek on the right with no scrim, so the graph stays in view. Head: overline `FIND // 07`. Rows: the file's label. Meta = its path. A row under the pointer or the focus lights its node and its links and dims the rest. Enter picks it. ↑ from the first row returns to the field. In the List view the same field filters the table.

**A node's details** (peek).

| Order | Part | Content |
|---|---|---|
| 1 | Head | Overline `{node_type} // {region}`. Title = the node's label. "Open in Knowledge" (or "Open in Skills") |
| 2 | `FieldRow`s | `TYPE`, `REGION`, `HUB`, `ISSUES` (count. Opens the checks), `CHANGED` |
| 3 | One `SectionHeader` per kind of edge, with count | Each edge in words: "Links to …", "Is the hub of …". A row moves the selection along that edge. "None." |

**List view.** A `Table` (SY-09): File, Type, Region, Links out, Links in, Issues. A header sorts. A row selects the node and opens its details. It works by keyboard alone.

**Phone.** The Knowledge tab, the view chips, `GRAPH`. The List opens first, as `ListRow`s: title = the label. Meta = `type // region`. Status = `n LINKS`. A "3D" chip beside "List" shows the stage full-bleed under the chrome: drag to turn, pinch to zoom, tap a node for its details in a sheet. Legend and Filters are sheets.

**States.**

| State | What shows |
|---|---|
| Reading | The toolbar, then a `Spinner` with "Reading the graph" centred on the stage. Not the agent motion. |
| No typed files | `EmptyState` "Nothing to draw yet." |
| No WebGL | `EmptyState` "This computer can't draw the graph." Body: "The list has the same files and links." Action "Show the list". |
| Reduced motion | The flat map, with no camera animation |
| Filters hide everything | "No file matches these filters." with "Clear filters" |

**Keys and screen reader.** The stage is one focusable application region named "Graph of 1,204 files". The keys above work when it has focus. The List is the screen-reader path and is one press away at all times.

**Keeps and changes.** Keeps: 3D and flat, both heights, the keys, the list, find, filters, the legend's toggles, node details, the address. Changes: Graph is a view of Knowledge, not a place of its own. The toolbar's two view buttons become one toggle group. The legend starts closed behind a floating button. Node colors come from Unicron's swatches.

**Data.** `graph` (nodes, edges, unresolved). No new call.

---

### Y-16 Harnesses: runs, checkers and gates

**Job.** Besides the drawn list and detail: see how each run was judged and give the decisions that are yours. Decide which checking tools to trust. See how each agent app reaches the gate.

**Entry.** The Harnesses nav item or tab. View chips in the page head: `HARNESSES n` (drawn), `RUNS n`, `CHECKERS n`, `GATES`. They are today's four tabs.

**Harnesses view: what the drawn frame leaves out.**

| Part | Content |
|---|---|
| Above the list, when decisions wait | `Banner` compact, info: "3 decisions wait for you in their projects." Action "Open Projects" (or the project's name when there is one). |
| Above the list, when built-in checks fail their own test | `Banner` critical: "2 built-in checks fail their own test, so their verdicts can't be trusted. Update the app." Action "Open About". |
| A row | Title = `title`. A `Badge` `V3` after it. Meta = `id // source`, then `NOT REVIEWED` in `critical-text` when so. Status = `87% SUPPLIED`. Supply is information: never a warning color. |
| Detail head | Overline `HARNESS // {domain} // V{version}`. Title |
| `FieldRow`s | `DEFINED IN`: the source path, action "OPEN". `REVIEWED`: "Yes" or "Not reviewed". `SUPPLIED`: `87%`, and under it the guidance still missing, by name. `DECIDED BY YOU`: how many criteria wait on a person, or "All checked automatically" |
| `SectionHeader` "Criteria" with count (the drawn "Rules") | One row per criterion: index slot = `MUST`, `MUST NOT` or `SHOULD`. Title = the statement. Meta = how it is decided: "Measured by {check}", "Judged", "You decide", "You decide until its check is built", or "Not counted". Each of those words is a `Term`. A drawn toggle appears on a row only where `harness_decide` can switch it (app spec, gap 9). |

**Runs view.** List + detail.

| Part | Content |
|---|---|
| Row | Title = the task ("No task given" in the faint role). Meta = `harness // when // n ATTEMPTS // mode`. Status = `PASSED`, `FAILED`, or `DECIDE` when it waits on you |
| Detail head | Overline `RUN // {harness} // {when} // ATTEMPT {n}`. Title = the task |
| `SectionHeader` "Your decision" with count (only when criteria wait on you) | One row per criterion: its statement, and a `ToggleGroup` of two, "Pass" and "Fail". A press records it (`harness_decide`). A toast says so. It can be changed while the run is open. No primary button: each press is its own small decision. |
| `Banner` compact, warning (only when blocked) | The gate's reason and note. When the harness changed since the run: "The harness changed since this run. The gate refuses it until the change is reviewed." Action "Review the change". |
| `SectionHeader` "Criteria" with count | Rows: index = the level. Title = the criterion. Status = `PASS`, `FAIL`, `UNKNOWN` or `NOT RUN`. Meta = the note, and "not counted" when so |
| `SectionHeader` "Proposals filed in this run" with count | Rows that open the review. Caption: "A proposal never changes this run's verdict." |

**Checkers view.** The programs that check agents' work.

| Section | Rows |
|---|---|
| "Waiting for your trust" with count | Title = the tool. Meta = the criteria it implements. A line with why no merge can vouch for this version |
| "Trusted" with count | The same. Status = `BY ITS MERGE` or `BY YOU` |
| "Built into the app" with count | A `Table`: Check, Rule, Reads, Planted cases, and `OK` or its problems |
| "Couldn't be read" with count | The path and why. Caption: "These aren't run or trusted until their manifest can be read. If one uses something this version doesn't know yet, update the app." |
| "Calibration" | Per tool, one row per round: the date. `RAISED n // PARTLY n // MISSED n`. Its weakest area. Leaks. Caption: how often a round is due. Only counts show. The notes stay sealed. |

A checker's detail is a review use ([Y-09](#y-09-fixes-and-the-one-review-pattern)): overline `CHECKER // {tool} // {hash, 7 characters}`. `FieldRow`s `IMPLEMENTS`, `TRUSTED` ("By its merge", "By you", "Not yet"), `WHY`. `SectionHeader` "What you'd be trusting": every file the hash covers, each opening as a peek. Primary "Trust this version" (asks first: "Trust {tool} at this version? It runs as a check on agents' work. A new version asks again."). For one trusted by you: secondary "Stop trusting". It needs no confirmation, since it only tightens the gate. Text button "Check its intent again" (`harness_intent`).

**Gates view.** One caption: "A gate stops an agent from calling its work done until the harness passes." One row per agent app (`surfaces`): title = its label. Meta = how it reaches the gate: "Stop hook", "MCP", "Rules only" or "None". Status = `CAN BLOCK` or `CAN'T BLOCK`. The detail is the one-sentence meaning (`gateSentence`) and the `note`.

**Phone.** The drawn list and detail. The chips scroll. Every detail is pushed. A run's "Pass" and "Fail" are full-width toggles in the row.

**States.** No harnesses: `EmptyState`. No runs: "No runs yet." with one line on what starts a run. Reading: skeleton rows in the list's shape. Failed read: [Y-04](#y-04-shell-notices-and-states).

**Keys and screen reader.** Each "Pass / Fail" pair is a group named by its criterion, with `aria-pressed`. Result words are text, never color alone.

**Keeps and changes.** Keeps: all four tabs' content, decisions on a run, trust and its withdrawal, calibration, the pointer to projects. Changes: tabs become view chips. Sheets become the detail column. "Checks" (the tab) is renamed "Checkers" so it is not confused with the Checks place.

**Data.** `harnesses` (harnesses, runs, surfaces, checks, tools, calibration, unreadable, proposals), `harness_decide`, `harness_trust_tool`, `harness_intent`, `projects`.

---

### Y-17 Projects: list and project

**Job.** Pick up a project where it was left: what happened last, what is next, what waits on you. Then hand it to an agent with Resume.

**Entry.** The Projects nav item (group Work). Overview's Projects section. The command menu's "Continue". A link (`/projects?project=&item=`). On a phone: Overview → Projects → "ALL".

**Desktop layout.** List + detail. The newest project is selected until another is picked, as today.

**The list column.**

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` lg | Overline `PROJECTS // 07`. Title "Projects" with the count of batons |
| 2 | `SearchField` | Label "Find a project". Matches the title and the path. |
| 3 | First row, set apart by a hairline | `ListRow` "Workspace": meta = "{n} waiting for you, not tied to one project", or "What waits outside any one project shows here." Status = the count |
| 4 | One `SectionHeader` per persona, with count. Only when there is more than one persona | The persona's label, with its swatch square before it. Groups follow their newest project. |
| 5 | Rows | Title = `title`. `detail` line = the lead of `next_action`, else `current_focus`, two lines. Status = `ago(modified)`. A baton untouched for more than 14 days (`STALE_DAYS`) shows a `Badge` warning `STALE` before the time, and reads "Stale" aloud. |

**The project (detail column).**

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` md | Overline `PROJECT // {persona} // BATON CHANGED {date}`. Title = `title` (wraps, never cut). Under it the baton's path in mono, cut in the middle |
| 2 | Action row | Primary "Resume" (`play`. [Y-21](#y-21-resume)). Secondary "Open the baton" (the file in Knowledge). Overflow: Copy link, Open the status page (when the project has one) |
| 3 | `Banner` info (only when a link named an item that lives on the status page) | "This link points to {item} on the project's status page." Action "Open it there". With no published page: "… The project has no published status page." and no action. |
| 4 | "Last time" | Overline `LAST TIME`. The entry's lead in `type-lead`, three lines. Meta `{ago} // {who}`. Its detail in `type-body`, three lines. "Show the rest". Then two `FieldRow`s: `WHERE IT WAS HEADING`, `NEXT ACTION`. With no history: "No history entry yet." |
| 5 | `SectionHeader` "Now", folding, open | One `FieldRow` per baton field, in the workspace's order (D57): label = the field's name in words. Value = its text. A field that says nothing ("None", "n/a") is left out. Each row's action is a `link` icon: "Copy a link to {field}". Each row is a place a link can land. |
| 6 | `SectionHeader` "Work" with count | [Y-18](#y-18-project-work-and-asks) |
| 7 | `SectionHeader` "Active work" with count | [Y-19](#y-19-sessions-and-active-work) |
| 8 | `SectionHeader` "Timeline" with count | The five newest moments. Action "ALL" ([Y-20](#y-20-timeline-connections-and-shared-context)) |
| 9 | `SectionHeader` "Connections" with count | [Y-20](#y-20-timeline-connections-and-shared-context) |
| 10 | `SectionHeader` "In the shared context" with count, folded | [Y-20](#y-20-timeline-connections-and-shared-context) |

Every section header folds (SY-12). Its count says what is inside while it is shut.

**The Workspace entry's detail.** Title "Workspace". One line: "What waits for you that belongs to no one project." Then up to three sections: "Runs with no project" (rows with the action "Decide", opening the run as a peek. Caption: "The gate couldn't tell which project these runs were for."), "Checkers waiting for your trust" (rows opening the checker, [Y-16](#y-16-harnesses-runs-checkers-and-gates)), "Harness changes" (rows opening the review). With none: "Nothing is waiting for you here."

**Phone.** The list is pushed from Overview. The project is pushed from the list: `TopBar` with back and overflow. "Last time", "Now" and "Work" in full. Then four `NavItem`s, each pushing its own screen with its count: Active work, Timeline, Connections, In the shared context. Bottom row: primary Float Button "RESUME".

**States.** No batons: `EmptyState` (section 5). Reading: the head and `Skeleton` rows. A project named in a link that is gone: `Banner` "That project isn't here any more." Past still loading: "Last time" shows a `Skeleton`. Resume is disabled until it is read.

**Gestures.** [Y-02](#y-02-phone-chrome): right opens. Left shows Copy link and Resume. A full left swipe opens Resume and stops.

**Keys and screen reader.** The list is a `nav` named "Projects". The selected row has `aria-current`. Section headers are buttons with `aria-expanded`.

**Keeps and changes.** Keeps: the Workspace entry, persona groups, the stale mark, every field's own link, the order of the sections, Resume. Changes: the card with folding parts becomes plain folding sections. "Asks" and "Work" are always one section ([Y-18](#y-18-project-work-and-asks)).

**Data.** `projects`, `project_timeline`, `project_connections`, `project_work`, `harnesses`, `overview`.

---

### Y-18 Project work and asks

**Job.** See the project's work in the order it should happen, with every question that holds it up sitting right above the item it blocks. Answer a question, add an item, and have each change shown before it is written.

**Entry.** The "Work" section of a project ([Y-17](#y-17-projects-list-and-project)). A link to an ask or an item. Overview's Next steps.

**Flow for an ask.** 1. Press the ask. 2. Read it, its options and the doc it points at. 3. Pick or type the answer. 4. "Propose": the change shows as a diff. 5. "Approve": it is written. 6. Undo from the toast.

**The section.**

| Order | Part | Content |
|---|---|---|
| 1 | One meta line | `FROM {checklist path}` (a link to the file). When the tracker is GitHub: "The open issues in {repo} are this project's work list." with the secondary "Read them from GitHub" (`project_worklist`. "Asking GitHub…" while it reads). |
| 2 | `Banner` compact, info (only when the baton's view is out of date) | "The baton's next-items view is out of date." Action "Update" (a proposal, reviewed like any other). The same for the asks view. |
| 3 | Sub-headers, one per goal | The goal's title. Its done test as the caption |
| 4 | Rows in working order (`order`) | Items, asks and held runs, as below |
| 5 | Text button "Add an item" | Opens the form below |
| 6 | "Waiting on someone outside" with count, folded | Asks of kind `wait` |
| 7 | `Banner` compact, warning (only when the file has problems) | One line per problem, with its line number |

| Row kind | `leading` | Index | Title | Meta | Status and action |
|---|---|---|---|---|---|
| Work item | Its state: `circle-dash` open, `in-progress` doing, `time` waiting, `checkmark--filled` done. A dropped item is struck through. | Its id (`i-lib`, `#12`) | `title` | `NEEDS i-a, i-b` `//` `WAITS ON {who}` `//` the pull request | `NEXT` on items that are open with nothing left to wait on. `3 WAIT ON IT` when others depend on it |
| Ask | `help` | Its id | The question | `DECIDE`, `ANSWER` or `DO` `//` `{who}` `//` `SINCE {date}` `//` `HOLDS UP {items}`. When a running session would reach what it blocks: a `detail` line with `warning--alt`, "Answer before {session}: {why}". | Opens the ask |
| Held run | `task--approved` | — | The run's task | `{harness} // {n} CRITERIA // {age}` | Action "Decide": the run as a peek ([Y-16](#y-16-harnesses-runs-checkers-and-gates)) |

**The ask** (a peek on desktop. A pushed screen on a phone).

| Order | Part | Content |
|---|---|---|
| 1 | Head | Overline `ASK // {id} // {kind} // SINCE {date}`. Title = the question |
| 2 | `FieldRow`s | `FROM` (the session or agent that asked). `FOR` (`who`). `HOLDS UP` (the items). `ABOUT`: each reference as a link. A file reference opens the doc as a peek at its heading, with the line marked. A missing anchor opens at the top and says so. A web address opens the browser. |
| 3 | `SectionHeader` "Your answer" | When the ask has options: one `RadioRow` per option, the recommended one tagged `RECOMMENDED`. Then a `TextField` multiline, "In your words". Caption: "Your answer is quoted word for word." |
| 4 | Caption (for a decision) | "Approving also adds row {next id} to {decision log}; both files change, or neither." When the log lives in the project's repository: "{id} is held for this decision. Its log is in the project's repository." with "Copy the row". |
| 5 | Action row | Primary "Propose the answer". Text button "Drop it" (asks "Why drop it?", one line, kept in the file. Then "Propose") |
| 6 | The proposal | The review layout ([Y-09](#y-09-fixes-and-the-one-review-pattern)) in a 640 px dialog: the diff of the asks file, and of the decision log when it changes. Primary "Approve". Cancel. Toast "Answer recorded" with "Undo". |

**Add an item** (`Dialog` 480. A pushed form on a phone). Fields: "What needs doing" (one line). "Needs" (item ids, separated by commas). "Goal" (a `Select`. First choice "The current goal"). Primary "Propose". Then the same review dialog.

**Copies on GitHub.** One `FieldRow` at the section's end: `COPIES`, value = `github:owner/name` or "Off".

| State | Actions |
|---|---|
| Off | Caption: how to turn copies on, with the header line to add in a `CodeBlock` |
| On | "Make copies" (asks first: "Post {n} questions to {repo} on GitHub?" Cancel / "Post {n}"). "Check for answers" (`asks_sync`) |
| Answers found | One row per answer: who wrote it, its words quoted, the action "Record it" (a proposal, reviewed as above). Caption: "Only an answer by the ask's own person is taken from a copy." |
| None found | "No new answers on the copies." |

**States.** No checklist: "No items yet. Add the first one below; it starts the checklist beside the baton." No asks file: "No asks yet. An ask filed with `sy asks add` shows here." Nothing waiting: "Nothing is waiting on your answer." Reading: `Skeleton` rows. GitHub cannot be reached: the failed-action line beside the button.

**Gestures.** None on asks: an answer needs words.

**Keys and screen reader.** The list is one ordered list. An ask's name starts with "Ask", a held run's with "Run to decide". The answer's radios are one group named by the question.

**Keeps and changes.** Keeps: working order, asks above what they block, the "answer before" note, answer and drop as proposals, the decision row, copies and their checks, add an item, view updates, problems. Changes: an ask opens as a peek in place of expanding in the list. The inline diff becomes the one review dialog.

**Data.** `project_work`, `project_worklist`, `work_add`, `work_view`, `ask_answer`, `ask_drop`, `asks_view`, `asks_copy`, `asks_sync`, `ask_ref`, `proposal`, `apply`, `undo`.

---

### Y-19 Sessions and active work

**Job.** Know which agents are working on this project right now, on which branch, and whether any two of them are about to write the same thing.

**Entry.** The "Active work" section of a project ([Y-17](#y-17-projects-list-and-project)).

**The section.**

| Order | Part | Content |
|---|---|---|
| 1 | `FieldRow` `WORK LIST` | The tracker that leads (`tracker.label`), action "OPEN" when it has an address. Under it, in the caption role, why this one leads (`tracker.why`). When its setup is unfinished: a `Banner` compact, warning, with `tracker.unfinished`. |
| 2 | "Sessions" with count | One row per registered session, newest first |
| 3 | One block per repository (`reports`) | Sub-header `{repo} // BASE {base}`, then the places and what would collide |
| 4 | "Lately" with count, folded | `LogRow`s from `events`: the time and what happened (a begin, a claim, a pause, a release) |

**A session row.**

| Slot | Content |
|---|---|
| `leading` | A `StatusOrb`: working (the live color) when `state` is active. Idle for quiet. Offline for lost. Stopped for ended |
| Title | `{agent} // {surface}` (for example "Claude Code // cloud") |
| Meta | `{branch} // ITEM {item} // {pull request} // STARTED {ago}` |
| Status | `FIRST` when you put it first. Else the state word |

Pressing a session opens it as a peek: `FieldRow`s `MODEL`, `WORKTREE`, `LAST HEARD` (heartbeat), `LAST PROMPT FROM YOU` (attended). "Holds" (each claim: its kind and values). "Writes paused on" (each path, who holds it, and why in one sentence). "Score, in the order it decides" (each factor in words, as an ordered list). One secondary action: "Put first" (`session_pin`), or "Take it off first" when it is pinned. Caption: "Putting a session first is your word; it outranks the score."

**Places and collisions.**

| Part | Content |
|---|---|
| A place row | Title = the branch, or the folder's name. Meta = `WORKTREE {path}` or `REMOTE` `//` `+3 −1` against the base `//` `{n} CHANGED` `//` `{n} NOT COMMITTED` `//` its last commit's `ago` |
| A collision | A `Banner` compact: critical for `collision`, warning for `warning`, with `warning--alt`. Text = `what`. Under it: the places, the files, and "Suggested: {fix}". |
| None | One line with `checkmark`: "Nothing would collide." |

**States.** No checkout on this device: "No checkout of this project's repositories was found on this device, so there's no work to compare." No sessions: "No sessions yet." with the caption "Sessions register through `sy sessions hooks` or `sy sessions begin`." Reading: "Looking at the project's checkouts" with `Skeleton` rows. A failure: the service's words in a critical line.

**Phone.** A pushed screen from the project. Sessions push their own screen.

**Keys and screen reader.** A collision is announced with its level word first ("Collision: …"). The live orb has a text twin in the status slot, so state never rests on color or motion.

**Keeps and changes.** Keeps: every fact the two parts show today and "Put first". Changes: sessions lead the section. A session's detail moves into a peek.

**Data.** `project_work` (tracker, reports, sessions, events), `session_pin`.

---

### Y-20 Timeline, connections and shared context

**Job.** Look back through a project's whole past, and reach the things it points at outside the workspace.

**Entry.** The three sections of a project ([Y-17](#y-17-projects-list-and-project)). A link to a history entry.

**Timeline.**

| Order | Part | Content |
|---|---|---|
| 1 | `FilterChipGroup` multiple, "Memory tiers to show" | `RECENT n`, `LONG-TERM n`, `RECORD n`. Recent and Long-term start on. Record (the baton's commits) starts off. |
| 2 | Month sub-headers | `NOV 2026`, newest first |
| 3 | Rows | Index = the day (`11.06`). Title = the moment's title. Meta = `SESSION`, `HISTORY` or `BATON COMMIT` `//` who wrote it `//` the file it came from. A press unfolds the body under the row (Markdown, in `type-body`), with two text links: "Open in Knowledge" (the source file, at this entry) and, for a commit, its short hash. |

In the project's detail the section shows the five newest and "ALL". "ALL" shows the rest in place, 20 at a time. With nothing in the chosen tiers: "Nothing in these tiers yet."

**Connections.**

| Part | Content |
|---|---|
| Rows | `leading` = an icon by kind (a repository host, a ticket, or `folder` for a checkout). Title = `label` (owner/repo, a ticket key, or a folder). Meta = the kind, and the folder's path for a checkout. Action "OPEN" (the browser), absent for a checkout with no remote |
| For a repository | A second action, "Read tickets" (`project_tickets`. "Asking GitHub…"). The tickets list under the row: `leading` = a `Checkbox`. Index = `#12`. Title. Meta = `ISSUE` or `PULL` `//` updated `//` labels. Ticked tickets go into the resume prompt. "Nothing open." |
| Caption | "The app opens these, but never works on them. Tickets you tick go into the resume prompt." |
| Empty | "No repositories, trackers or tickets found in the baton or README." |

**In the shared context.** One block per note: meta = `{source file} // {section}`. The passage in `type-body`. A press opens the file at that section. Empty: "The shared context files don't mention this project."

**Phone.** Each is a pushed screen from the project.

**Keys and screen reader.** A moment row is a button with `aria-expanded`. The tier chips are a group of toggle buttons.

**Keeps and changes.** Keeps: the three memory tiers, month groups, commits folded by default, tickets as resume context. Changes: nothing in what is shown. Rows take the List Row look.

**Data.** `project_timeline` (moments, notes), `project_connections`, `project_tickets`.

---

### Y-21 Resume

**Job.** Hand the project to an agent with a prompt that already knows where it left off. The person reads and edits the prompt first.

**Entry.** "Resume" on a project. ⌘↵ on a project in the command menu. "Resume" on a Continue row in Search. The Projects swipe. All of them open this layer. None of them launches.

**Layout** (`Dialog` 640 px. A pushed form on a phone).

| Order | Part | Content |
|---|---|---|
| 1 | Header | Overline `RESUME // {project title}`. Title "Resume with an agent" |
| 2 | `TextField` | Label "Anything to add". Placeholder "Such as “start with the failing test”" |
| 3 | `TextField` multiline, mono, 10 rows | Label "The prompt". Built from the baton, the last moments and the ticked tickets (`lib/resume.ts`). It can be edited. A copy action at its corner. |
| 4 | Chips (only when tickets are ticked) | One removable `Chip` per ticket: `#12 {title}` |
| 5 | `RadioGroup` "Where it goes" | "A cloud session" (Claude Code in the cloud). "Here" (Claude Code on this device). With "Here": a `Select` "In the folder", listing the project's checkouts and the workspace. |
| 6 | Footer | Text button "Copy the prompt" (toast "Prompt copied"). Cancel. Primary "Resume" (`play`) |

**After.** `resume_launch` runs. Toast: "Started in a cloud session" or "Started in {folder}". A failure keeps the dialog open with the service's words.

**States.** The project's past is still being read: the prompt is a `Skeleton` and the primary is disabled. No checkout on this device: "Here" is disabled with that reason.

**Keys and screen reader.** Focus starts in "Anything to add". ⌘↵ presses the primary. Esc closes and keeps nothing.

**Keeps and changes.** Keeps everything. Changes: two buttons for "where" become one radio group, so the dialog has one primary.

**Data.** `project_timeline`, `project_connections`, `resume_launch`.

---

### Y-22 History

**Job.** One record of what happened in this workspace and who allowed it: runs, check results over time, and each time you let an agent past a gate.

**Entry.** The History nav item (group Work). Overview's "Activity → ALL". A link (`/history?override=`).

**Desktop layout.** List + detail.

| Order | Part | Content |
|---|---|---|
| 1 | Status line | `History`. Right: the newest row's time |
| 2 | `PageHead` lg | Overline `HISTORY`. Title "History" |
| 3 | `FilterChipGroup` single | `ALL`, `OVERRIDES n`, `RUNS n`, `CHECKS n` |
| 4 | List, newest first, with a day sub-header per day | Rows by kind, below |

| Kind (source) | Index | Title | Meta | Status |
|---|---|---|---|---|
| Override (`overrides`) | The time | The lead of your reason | `{gate in words} // {n} FILES // {device} // {surface}` | `SIGNED` with `checkmark--filled`, or `NOT VERIFIED` in `critical-text` with `warning--alt` |
| Agent fix run (`agent_fix_jobs`) | The time | "Agent fixes: {n} files" | Its one-line result | `DONE`, `STOPPED`, or `Badge` live "RUNNING" |
| Tool run (`tool_jobs`) | The time | The tool's label | How long it took | `PASSED`, `FAILED`, or live "RUNNING" |
| Check run (`history`) | The time | "Checks ran" | `0 CRITICAL // 2 HIGH // 4 MEDIUM // 0 LOW // 1 INFO` | — |

**An override's detail.**

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` md | Overline `OVERRIDE // {id} // {at}`. Title = "Let past {the gate, in words}" (`H25`: the employer-substance scan. `GATE`: the pre-push hold) |
| 2 | `FieldRow`s | `WHY, IN YOUR WORDS`: the reason (caption when masked: "An employer reference is masked, so the record itself passes the scan."). `HOW YOU CONFIRMED IT`: "Typed a code", "The host's Allow prompt" (with the permission mode), or "In a terminal". `WHERE`: `device // surface // session`, and whether it was asked for in chat or in a terminal. `COMMIT`: the short hash and subject, action "OPEN" (the web), or "Not committed yet". `SIGNATURE`: "Signed" or "Not verified" |
| 3 | `SectionHeader` "What went in" with count | Rows: the path. Meta = the rule. Status = `+{count}` over what was allowed |

A tool run's detail is [Y-10](#y-10-check-tools)'s. An agent fix run opens its proposal ([Y-09](#y-09-fixes-and-the-one-review-pattern)) or its Details ([Y-08](#y-08-fix-with-an-agent)). A check run's detail is five `FieldRow`s, one per severity, and "Open Checks".

**Overview's "Activity // today"** is this list filtered to today, as `LogRow`s.

**Phone.** Pushed from Overview. The chips scroll. Each detail is pushed.

**States.** Nothing yet: `EmptyState` (section 5). The Overrides chip with nothing: "No overrides yet." and the caption "Each time you let an agent past a workspace check shows here, with your reason." Reading: `Skeleton` rows.

**Keys and screen reader.** The list is one list with day headings. `NOT VERIFIED` is read before the row's title.

**Keeps and changes.** Keeps: the overrides list and every fact of an override. Changes: History also lists runs (today on Home) and check runs (today a small line on Health), so one place holds the record. The three lists are merged in the app from calls that exist. No new call (section 6, question 4).

**Data.** `overrides`, `agent_fix_jobs`, `tool_jobs`, `history`.

---

### Y-23 Import a folder as a new workspace

**Job.** Point Synapse at a folder and get a checked, fixed, scored workspace beside it, without the original ever being written (journey 3).

**Entry.** "Import a folder": the workspace menu, quick create, the empty workspace's button (as drawn), the command menu. The Imports place also opens from a scorecard link and from `/import?id=`.

**Flow.**

1. **Import a folder** asks two things: which folder, and where it goes.
2. "As a new workspace" opens the Imports place on the new import. "Into {workspace}" opens [Y-24](#y-24-import-into-this-workspace).
3. Five steps, top to bottom: snapshot, pre-pass, deep scan, review, write and score. An import can be left and come back to. Its state is kept by the service.

**Step 0: Import a folder** (`Dialog` 640 px. A pushed form on a phone).

| Order | Part | Content |
|---|---|---|
| 1 | Header | Overline `IMPORT`. Title "Import a folder" |
| 2 | `TextField` | Label "The folder's full path". Placeholder `/Users/you/Documents/Research vault`. Helper "An Obsidian vault, an AGENTS.md repo, Cursor rules, a skills folder, or a workspace like this one." |
| 3 | `RadioGroup` "Where it goes" | "As a new workspace": "Synapse reads a copy, fixes what you approve and scores the result. The original is never written." "Into {workspace}": "Its files join this workspace as one change you can undo." |
| 4 | Footer | Cancel. Primary "Continue" |

A path that cannot be read: the field's error state with the service's words.

**The Imports place** (`/import`). No nav item is active. Breadcrumb `Workspaces // Imports // {name}`. List + detail.

| Part | Content |
|---|---|
| `PageHead` lg | Overline `IMPORTS // 03`. Title "Imports". Actions: secondary "Import a folder" |
| List | One `ListRow` per import: title = `name`. Meta = the source path `//` `ago(created)`. Status = `READING`, `READY`, `Badge` live "SCANNING", `SCANNED`, `WRITTEN`, or `FAILED` in `critical-text` |
| Detail head | Overline `IMPORT // {source}`. Title = `name` |
| Step list (SY-13) | Five rows: 01 Snapshot and inventory, 02 Pre-pass, 03 Deep scan, 04 Review, 05 Write and score. Each shows `DONE`, `NOW`, `LATER` or `FAILED`. A press scrolls to the step. |
| The steps | Five folding sections (SY-12). The current one is open. The primary action belongs to the current step. |

| Step | Content |
|---|---|
| 01 Snapshot and inventory | `FieldRow`s: `SNAPSHOT`: `{n} FILES // {n} MARKDOWN // {n} LINKS // {commit}` (caption when so: "Uncommitted changes were left out."). `FORMAT`: the dialect, and what told Synapse so. `ACCOUNTED FOR`: `{accounted} OF {files}`, then `{typed} TYPED // {excluded} EXCLUDED // {unknown} UNKNOWN`. Before it is read: "Not read yet." |
| 02 Pre-pass | `FieldRow`s: `TO READ DEEPLY` (files). `SKILLS` (count). `ROUTING`: how skills are reached (routed, described, applied, invoked, bundled, named), and any that cannot be reached, by name. `RULE CHECKS`: one row per check with its severity mark and count |
| 03 Deep scan | Before: one line, "Read-only agents follow every path and link and record what they find." `FieldRow`s `PASSES`, `FILES`, `LIKELY TOKENS`. Primary "Scan". Text button "Skip the scan" (a plain copy can be written without one). "Scan" opens the cost check: a 640 px dialog with the same three numbers, two fields, "Stop each pass at ($)" and "Stop starting passes at ($)" (placeholder "No cap"), Cancel and primary "Start the scan". During: one row per pass: its label, `{n} FILES`, and `WAITING`, live "READING", `COMPLETE`, `INCOMPLETE` (with its reason), `FAILED` or `NOT RUN`. Its cost when done. The status line shows `SCANNING // PASS 2 OF 5`. After: `FieldRow`s `FINDINGS` (and how many were taken back), `COVERED` (`{n} OF {n}`), `COST` (dollars and tokens), `PROBLEMS`. |
| 04 Review | The findings, below |
| 05 Write and score | `TextField` "Where it goes" (placeholder: the source's name with `-imported`. Helper "A full path to a new or empty folder, outside the original."). Primary "Write the workspace". After: the scorecard, below, and the secondary "Open it" (disabled with its reason until another workspace can be opened). |

**Review of findings (step 04).**

| Order | Part | Content |
|---|---|---|
| 1 | `FilterChipGroup` single | `ALL n`, `WAITING n`, `ACCEPTED n`, `EDITED n`, `REJECTED n` |
| 2 | Sub-headers | "Domain: {name}" per domain, then "Across the workspace" |
| 3 | Rows | `leading` = the severity mark. Title = `summary`. Meta = `{category} // {first file}`. Status = your decision, or nothing while it waits. Phone swipes per [Y-02](#y-02-phone-chrome). |
| 4 | A finding (peek. Pushed on a phone) | Overline `FINDING // {category} // {severity} // CONFIDENCE {level}`. Title = `summary`. "The fix it proposes": `proposed_fix`, and `KIND OF FIX`. "Evidence": each quote in a `CodeBlock` with `path:line` as its label, or "No quote: a rule check found it." "Where": the files. "Found by": `SOURCE` (a rule check or an agent) and the pass. Action row: primary "Accept". Secondary "Edit" (a `TextField` "The fix as you'd have it", then "Save"). Text button "Reject". Once decided: `YOUR DECISION` as a `FieldRow` and one secondary, "Undecide". |
| 5 | "Fixes for the original", after the review | One line: "Fixes go back only through the original's own process." A `RadioGroup` "Whose workspace is the original?": "Mine: make a branch for my review", "An employer's: send nothing". Secondary "Make the branch". After: `FieldRow`s `BRANCH`, `BASE`, `COMMIT`, `FILES`, `LEFT OUT`, and "Never pushed." |

**The scorecard.** One line: "9 of 12 gates pass", and beside it the count of failed gates at this source's write before, when there was one. Then a `Table` (SY-09): Gate (its number and name), Value, Target, and `PASS`, `FAIL` (`critical-text`) or `NOT MEASURED`. A row unfolds its examples and note. Every written workspace's scorecard is listed the same way (`import_scores`). Today this is Health's "Create and import" tab.

**Phone.** The list is pushed. The import is pushed with the one-line step folio (`STEP 03 // 05`, "Deep scan") and the same sections. A finding is pushed.

**States.** No imports: `EmptyState` (section 5) with "Import a folder". Reading the list failed: [Y-04](#y-04-shell-notices-and-states). A failed import: `Banner` critical with `error` at the top of the detail. A scan that did not start: "The scan didn't start: {the service's words}". Nothing written: "Nothing written: {the service's words}".

**Keys and screen reader.** The step list is an ordered list. The current step has `aria-current="step"`. The cost check opens with focus on Cancel.

**Keeps and changes.** Keeps: all five steps, the cost said before the scan, accept / edit / reject / undecide, fix-back and its two answers, the scorecard. Changes: the imports picker (a select) becomes the list column. "New import" and "Import into this workspace" share one first step. Scorecards live here in place of Health.

**Data.** `imports`, `import_prepare`, `import_scan`, `import_findings`, `import_review`, `import_fixback`, `import_write`, `import_scores`.

---

### Y-24 Import into this workspace

**Job.** Bring another folder's files into the open workspace as one change that can be undone, after choosing what happens to each clash.

**Entry.** "Import a folder" with "Into {workspace}" chosen ([Y-23](#y-23-import-a-folder-as-a-new-workspace)). `/merge`.

**Flow.** 1. The service takes a read-only snapshot and plans where each file goes (`merge_plan`). 2. Read the plan by group. 3. Change any choice. 4. "Bring in": one proposal, applied whole. 5. Undo from the toast.

**Desktop layout.** One column, 720 px. No nav item is active. Breadcrumb `Workspaces // Import into {workspace}`.

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` lg | Overline `IMPORT INTO {workspace} // {source dialect}`. Title = the source folder's name |
| 2 | One line | "Nothing is written until you bring it in. Nothing in the other folder is written at all." |
| 3 | Six folding sections with counts, in this order | Below |
| 4 | Footer, sticky | Cancel. Primary "Bring in {n} files" |

| Section | Open at first | Rows |
|---|---|---|
| "Looks like something you have" | Yes | Caption: "Brought in beside yours by default. You, or an agent, can judge whether they're the same." |
| "Different from yours" | Yes | Clashes |
| "New here" | Yes | Additions |
| "Held back by your deny list" | No | Read-only |
| "Already here, the same" | No | Read-only |
| "Staying with the source" | No | Read-only |

A row: title = where it comes from, `→`, where it goes. Meta = its type `//` the plan's reason. At its end, for rows with a choice, a `Select` named "What happens to {file}" with that item's choices: "Bring it in", "Keep yours", "Keep yours, add their list values", "Replace yours with theirs", "Keep both", "Leave it out".

**After.** Toast "Brought in {n} files" with "Undo". The page then shows the result and a link to Knowledge.

**Phone.** A pushed screen. Rows stack. The choice opens as a sheet of radios. The footer's primary is a full-width `Button`.

**States.** Planning: `Skeleton` sections under the head, with "Planning where each file goes". The plan failed: "Couldn't plan it: {the service's words}" and "Try again". Nothing to bring in: `EmptyState` "Nothing new to bring in." Apply failed: "Nothing written: {the service's words}".

**Keys and screen reader.** Section headers are buttons with their counts. Each `Select` is named by its file.

**Keeps and changes.** Keeps: the six groups, the per-item choices and their words, one proposal, undo. Changes: the folder is picked in the shared first step.

**Data.** `merge_plan`, `merge_apply`, `undo`.

---

### Y-25 New workspace

**Job.** Make a workspace that fits the person: six short steps, then every file shown before anything is written (journey 4).

**Entry.** "New workspace": the workspace menu, quick create, the command menu, first run ([Y-35](#y-35-first-run-and-blocked-states)). `/create`.

**Desktop layout.** List + detail, inside the shell. No nav item is active. Breadcrumb `Workspaces // New workspace`. The list column is the step list (SY-13). The detail column is the current step. Footer of the detail: secondary "Back", primary "Next". On the last step, primary "Create the workspace".

| Step | Title | Fields (labels as today) |
|---|---|---|
| 01 You | "A workspace for you" | One line: "Six short steps, then you see every file before anything is written. It goes into a new folder you pick." Fields: "Your name". "A short handle" |
| 02 Apps | "The AI apps you use" | "Apps": a chip per agent app, several can be on. Apps found on this device start on. "The one you use most": a `Select`. "Your devices": a field. |
| 03 Personas | "Work and personal" | "Whose workspace is it?": "Mine (personal, maybe some work)" or "For work only". "Work and personal": "Walled apart" or "Shared". "Your work, in a line". "What the work involves". "Personal interests". |
| 04 Skills | "What you work on" | One line: "Each domain becomes a skill written at your level." One folding block per skill: "Name". "Your level in it" ("Learning it for fun", "Know the basics", "Fluent", "Expert"). "Kind" ("A domain", "One job within a domain"). "Its domain". "What it does, and when to use it". "Phrases that should load it". "Seniority". A text button "Remove". Under the blocks: secondary "Add a domain" and "Add a job". |
| 05 Projects | "Projects" | "Your projects": one per line |
| 06 Preferences | "How you like to work" | "How replies should sound". "Who they're written for". "Never do these" |
| 07 Review | "Your workspace" | The plan (`create_plan`): `SectionHeader` "Files" with count, each row a path that unfolds its content in a `CodeBlock`. `SectionHeader` "The gate" with each gate's `PASS` or `FAIL`. `TextField` "Where it goes" (placeholder `/Users/you/Projects/{handle}-workspace`). `ToggleRow` "Make it a git repository with a first commit" (description: "Every change can be seen and undone." On by default) |

**After.** `create_write` runs. The detail shows the new workspace's scorecard ([Y-23](#y-23-import-a-folder-as-a-new-workspace)) and the secondary "Open it" (disabled with its reason until another workspace can be opened. The path is shown with a copy action).

**Phone.** One pushed screen per step: the step folio in the top bar (`STEP 02 // 07`), the fields stacked, and the primary Float Button "NEXT" at the bottom right. Back is the top-left button.

**States.** A step with a missing required field: the field's error state on "Next". Focus goes to it. Leaving with fields filled: confirmation "Leave without creating? What you typed isn't kept." Cancel / "Leave". The plan failed, or the gate fails: the Review step says which gate and why. "Create the workspace" stays disabled while a gate that must pass fails. Nothing written: "Nothing written: {the service's words}".

**Keys and screen reader.** The step list is an ordered list with `aria-current="step"`. Later steps are disabled until reached. Enter in a one-line field goes to the next field, not the next step.

**Keeps and changes.** Keeps every step, field and choice. Changes: the row of step names becomes the step list. One primary per step.

**Data.** `create_plan`, `create_write`, `agent_apps` (to preselect apps), `import_scores`.

---

### Y-26 Ask first: an agent's call waits

**Job.** An agent wants to run a tool that may change something, for an identity whose rules say "ask first". The person has 2 minutes to say yes or no, without losing their place. No answer is a no.

**Entry.** It arrives by itself. Desktop: a needs-you item in the status line and a toast that takes no focus. Phone: the needs-you strip. With the window behind others: a system notification ([Y-34](#y-34-tray-and-notifications)). Each opens the same layer.

**Flow.** 1. The item shows what waits and the time left. 2. "Answer" opens the layer. 3. Read the call. 4. "Deny" or "Allow once". 5. A toast confirms. The layer closes when nothing is left.

**The arrival.**

| Where | Parts |
|---|---|
| Status line (desktop) | Needs-you item: `1 CALL WAITS // 1:42`, action "ANSWER". With more than one, the time is the soonest. |
| Toast (desktop) | "{tool} on {service} waits for your answer." Action "Answer". It leaves when the call is answered or runs out. |
| Status strip (phone) | `Accessory` needs-you: meta `AGENT ASKS // 1:42`. Title `{tool} on {service}`. Action "Answer". It cannot be swiped away. |
| Overview | The `NeedsYou` block shows this call in place of proposals ([Y-06](#y-06-overview-the-parts-not-drawn)) |

**The layer** (`Dialog` 640 px. A sheet on a phone).

| Order | Part | Content |
|---|---|---|
| 1 | Header | Overline `ASK FIRST // 02 WAITING`. Title "Waiting for your answer" |
| 2 | One line | "Each answer covers one call. No answer in 2 minutes is a no." |
| 3 | The first call: `AgentPrompt` in the needs-you look (SY-17) | Overline `{service name} // 1:42` (a timer. It is read aloud at 60, 30 and 10 seconds). Title: the tool, in mono, then "on {service name}". Line: "As {identity}, the identity your rules chose." A `CodeBlock` labelled `WHAT THE AGENT WROTE // NOT CHECKED` with the call's arguments (at most 400 characters), or "No arguments." Solid button "Deny" (the safe answer. It has focus). Text button "Allow once". |
| 4 | The other calls | Plain `ListRow`s under "Next": the tool and service, the identity, the time left. When the first is answered, the next becomes the prompt. One yellow block at a time. |

**After.** Toast "Denied: {tool} on {service}" or "Allowed once: {tool} on {service}". If the call was already gone: "That call is no longer waiting."

**States.**

| State | What shows |
|---|---|
| Out of time | The block's overline reads `OUT OF TIME`, both buttons are disabled, and the call leaves the list at the next update |
| Nothing waiting (the layer opened from a stale notification) | `EmptyState` "Nothing is waiting." |
| The app cannot answer (`reach` is off, not registered or blocked) | No status item. Settings › Identities & access says why and how to fix it ([Y-32](#y-32-settings-connections)). |
| The answer failed | "Couldn't answer: {the service's words}" beside the buttons. The call stays |

**Gestures.** None. Approvals never run from a swipe. On a phone "Allow once" and "Deny" are full buttons with their words.

**Keys and screen reader.** The layer opens with focus on "Deny". Enter presses the focused button only. Esc closes the layer and answers nothing. The agent's words are marked as a quotation and are never rendered as anything but text.

**Keeps and changes.** Keeps: the 2 minutes, Deny first and as the default, the unchecked arguments shown as written, one answer per call, the toast, the notification. Changes: the sheet becomes a dialog. The sidebar entry becomes the status line item. The first call takes the needs-you look.

**Data.** `approvalsQuery` and the shell's `approvals_list` and `approvals_answer` commands (`lib/approvals.ts`).

---

### Y-27 Personas: edit, add, focus

**Job.** Besides the drawn list and detail: add a persona, change one, remove one, and say which persona this device works as.

**Entry.** The Personas nav item (the You sheet on a phone). "New persona" in quick create. "Manage" on Settings › Profile.

**The drawn detail, with real fields.**

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` md | Overline `PERSONA // {kind}` (Personal, Employer, Client, Other). Title = `label`. Status `Badge` "ACTIVE" on the persona this device is focused on (the drawn list's `ACTIVE`) |
| 2 | `Banner` (only for a real finding) | A finding from `access` that names this persona's identity: its title and detail, and its fix. The drawn "no device" banner shows only if the service reports it. |
| 3 | `FieldRow`s | `COMMITS AS`: `name // email`, or "No name set". `AGENTS PUBLISH`: "On a branch, for review" or "Straight to the main branch". `ACCOUNTS`: the count, action "SHOW" (the accounts list under the rows: provider, login, state. Each opens Settings › Accounts & repos). `COLOUR`: a swatch square and its name |
| 4 | Action row | Primary "Focus this device here" (sets `persona.focus`. Toast "This device now works as {label}"). On the active persona: secondary "Stop focusing". Secondary "Edit". Overflow: Remove, Copy link. |

"Link a device" (drawn) is left out: devices cannot link yet (app spec).

**Add and Edit** (`Dialog` 640 px. A pushed form on a phone). Title "Add a persona" or "Edit {label}".

| Field | Control |
|---|---|
| "Name of the persona" | `TextField`. Placeholder "Acme, Freelance…" |
| "Kind" | `FilterChipGroup` single: Personal, Employer, Client, Other. Choosing Personal sets publishing to "Straight to the main branch". Any other sets "On a branch, for review". |
| "Commits as" | `TextField` |
| "Commit email" | `TextField`, email |
| "How agents publish" | Two `RadioRow`s: "On a branch, for review": "Agents open a pull request. Nothing reaches the main branch by itself." "Straight to the main branch": "Best for your own repos only." |
| "Colour" | Five swatch radios (blue, green, amber, violet, rose, mapped to SY-23). Helper: "Marks this persona's projects and accounts." |

Footer: in Edit, the text button "Remove persona" (asks first: "Remove {label}? Its accounts become unassigned." Cancel / "Remove", destructive). Cancel. Primary "Save" or "Add persona". Toast: "{label} saved" or "{label} removed; its accounts are unassigned".

In the app today persona writes wait on Stage 4: Add, Save and Remove are disabled with that reason (SY-11). Focus works now.

**The list.** The drawn rows. Real meta: `{n} ACCOUNTS // {how agents publish}`. The page head's actions slot holds the secondary "Add persona".

**Phone.** The drawn list. A row pushes the detail (not drawn): stacked `FieldRow`s. Top-right `edit`. Bottom row: primary Float Button "FOCUS".

**States.** No personas: `EmptyState` (section 5). The workspace declares no identities: the same, with the body "This workspace declares no identities yet."

**Keys and screen reader.** The colour radios are named by their colour. "ACTIVE" is part of the row's name.

**Keeps and changes.** Keeps: every field of the persona form, remove, the accounts link, focus. Changes: Personas leaves Settings for its own place (drawn). The focus choice leaves the profile menu for the detail, the You sheet and the command menu. Persona cards become list + detail.

**Data.** Personas and accounts through `settings/store.ts` (from `access`), the `persona.focus` preference, `persona_save` and `persona_remove` when the service has them.

---

### Y-28 Agents: detail, connect, hosted

**Job.** See which agent apps are on this device, what each reads from the workspace, and connect or disconnect one with every change shown first. The drawn frames show live connections. The honest version is in the app spec (gap 10) and this brief fills in the rest.

**Entry.** An agent's item in the sidebar group. The Agents row in the You sheet. `/agents?app=`.

**Desktop layout.** List + detail.

| Part | Content |
|---|---|
| `PageHead` lg | Overline `AGENTS // 02 FOUND`. Title "Agents". Overflow: "Check local model ports" (looks for local endpoints. They are not probed without this press) |
| List | `SectionHeader` "Found here" with count. `SectionHeader` "Not found here" with count. `SectionHeader` "Hosted" with count. A row: title = the app's `label`. Meta = `{n} ENTRIES PLACED // {n} PLACES READ`. Status = `CONNECTED`, `FOUND` or `NOT FOUND`. A hosted row: title = `title`. Meta = `CHECKED {date} // DUE {date}`. Status = `OK`, `DUE` or `PROBLEM` (`critical-text`). |
| Detail head | Overline `AGENT APP // {found or not} // {version}`. Title = `label` |
| `SectionHeader` "What it reads" with count | One row per location: the path in mono. Meta = `USER` or `MANAGED` `//` what it accepts `//` its size or entry count. Status = `MISSING` when it does not exist. `Badge` warning `OVER ITS LIMIT` when so |
| `SectionHeader` "How it's found" with count | One row per detection rule: the kind and value. Status = `FOUND`, `NOT FOUND` or `NOT TRIED`. The version. For an extension, the editors it is in |
| `SectionHeader` "Synapse's entries here" with count | Each entry Synapse placed in this app's config: its name, what it does in a few words, and `AS PLACED`, `CHANGED` or `MISSING` |
| Action row | Not connected: primary "Connect". Connected: secondary "Disconnect". |

**Connect** is a review use ([Y-09](#y-09-fixes-and-the-one-review-pattern)): `Dialog` 960 px. Overline `CONNECT // {app}`. Title "Point {app} at this workspace". One line: "Your own lines are never edited. Disconnect puts each file back." One `DiffBlock` per file the plan writes (`surface_plan`). Primary "Connect" (`surface_install`). Cancel. When there is nothing to write: "It's all in place, or this app has nowhere it can be written." and only Close. **Disconnect** asks first: "Disconnect {app}? Each file goes back as it was." Cancel / "Disconnect".

**A hosted surface's detail.** Connectors and cloud environments sign in on the vendor's servers, out of Synapse's reach, so this is a checklist. Overline `HOSTED // {state}`. Title = `title`. "What to look at": `look`. `SectionHeader` "Repos it attaches" with count: a row per repo: the repo. Meta = `persona // identity // account`. A line with what it needs. Status = `REACHED`, `NOT REACHED` or `NOT CHECKED`. Problems as a `Banner` compact, warning. Caption: "Mixed personas are allowed: each repo keeps its own identity and walls." Primary "I checked it" (`hosted_check`). Caption under it: "This only records that you looked. It changes nothing at the vendor." `FieldRow`s `LAST CHECKED`, `DUE`.

**One link row at the list's end:** `FieldRow` `TOOLS IN EVERY APP`: "On" or "Off", action "CHANGE" (Settings › Agents, [Y-32](#y-32-settings-connections)).

**Phone.** The drawn list. Every detail is pushed. Bottom row: the primary Float Button with its word.

**States.** None found: `EmptyState` (section 5). Reading: `Skeleton` rows. The plan failed: "Couldn't plan it: {the service's words}". Nothing written: "Nothing written: {the service's words}".

**Keys and screen reader.** Result words are text. The diff regions are focusable.

**Keeps and changes.** Keeps: detection, locations, placed entries, connect and disconnect with a plan first, the hosted checklist, the model-ports check. Changes: Agent apps leaves Settings for the drawn Agents place. The keep-in-every-app switch and "Disconnect all" stay in Settings › Agents.

**Data.** `agent_apps`, `agent_entries`, `surface_records`, `surface_plan`, `surface_install`, `surface_uninstall`, `hosted_surfaces`, `hosted_check`.

---

### Y-29 Settings frame

**Job.** Everything about the workspace, you, its connections and this device that a person can change by hand, findable in one list. The drawn Settings screen shows five settings. The app has sixteen sections. This brief is the frame that holds them all. [Y-30](#y-30-settings-workspace-and-rules) to [Y-33](#y-33-settings-this-device) are the sections. Answers open question 5 of the app spec.

**Entry.** The Settings item at the sidebar's foot. ⌘,. The You sheet on a phone. "CHANGE" links across the app. `/settings?section=`.

**The sections.** Twelve, in four groups. The first is the drawn screen.

| Group | Section | What it holds | From today's sections | Brief |
|---|---|---|---|---|
| Workspace | **Workspace** (opens first) | Checks and upkeep, sources, the workspaces on this device | Workspaces, Upkeep | [Y-30](#y-30-settings-workspace-and-rules) |
| | Rules & instructions | The files agents read | Rules & instructions | [Y-30](#y-30-settings-workspace-and-rules) |
| You | Profile | Name, email, persona in focus, sync and backup | Profile | [Y-31](#y-31-settings-you) |
| | Region & language | Language, formats, time zone, other regions | Region & language | [Y-31](#y-31-settings-you) |
| | Appearance | Theme and motion | Appearance | [Y-31](#y-31-settings-you) |
| | Notifications | Which events tap you. Quiet hours | Notifications | [Y-31](#y-31-settings-you) |
| Connections | Accounts & repos | Git accounts by provider | Accounts & repos | [Y-32](#y-32-settings-connections) |
| | Identities & access | Identities, rules, activity | Identities & access | [Y-32](#y-32-settings-connections) |
| | Integrations | MCP servers, CLIs, externals | Integrations | [Y-32](#y-32-settings-connections) |
| | Agents | Synapse's tools in agent apps. Cost limits | Agent costs, and the switch from Agent apps | [Y-32](#y-32-settings-connections) |
| This device | Device & security | Start at login, lock | Device & security | [Y-33](#y-33-settings-this-device) |
| | About | Version and updates | About | [Y-33](#y-33-settings-this-device) |

Two of today's sections become the drawn places: Personas ([Y-27](#y-27-personas-edit-add-focus)) and Agent apps ([Y-28](#y-28-agents-detail-connect-hosted)). The Plugins placeholder stays for now as a thirteenth row, last in Connections, showing one `EmptyState` (section 5.4). The recommendation is to leave it out until plugins exist (section 6, question 7). Old addresses still land: `personas` and `apps` on their places. `workspaces` and `upkeep` on Workspace. `costs` on Agents.

**Desktop layout.**

| Region | Parts | Content |
|---|---|---|
| Status line | — | `Settings // {section}`. Right: `{app name} {version}` (as drawn, from the update status) |
| Section list, 240 px | `SearchField` "Find a setting", then four `NavSection`s of `NavItem`s with icons | The field filters the list by a section's label, its keywords and its group, as today. No match: "Nothing matches “{words}”." |
| Content, one column up to 720 px | `PageHead` md: overline `SETTINGS // {workspace name}` on Workspace sections, `SETTINGS // {group}` on the rest. Title = the section's name. Then one line on what the section is for, in `type-body`. Then `SectionHeader`s with `FieldRow`s and `ToggleRow`s, as drawn. | — |

The drawn frame lays two columns of settings side by side. With a section list, the content is one column. The drawn rows keep their look ([Y-30](#y-30-settings-workspace-and-rules)).

**A row.**

| Part | Content |
|---|---|
| `FieldRow` | Label in mono caps. The value or a control in the value slot (a `Select`, a `TextField`, time fields, chips). One text action at the end (`CHANGE`, `COPY`, `OPEN`). A `description` line when the label alone is not enough (SY-10) |
| `ToggleRow` | Label, one line of description, the `Switch` |
| Where it applies (D149) | In the row's `meta` slot, a small text button: `EVERYWHERE`, `ONLY FOR {persona}`, `ONLY ON THIS DEVICE` or `ONLY IN THE DESKTOP APP`, with `+1` after it when another place sets the value differently. It opens the scope menu. A setting that can live in only one place shows the words without a button. |

**The scope menu** (`DropdownMenu`. A sheet on a phone). Overline "Where this applies". One radio row per place this setting may live. Then, when other places set it differently, overline "Set differently elsewhere": one row per place with its value, its place and the text action "RESET". Then, when the value here is this place's own: "Use the everywhere value here". A change is saved at once.

**Detail most people never need** sits under a folding `SectionHeader`, shut by default (SY-12): "How upkeep works", "Check a repo, and what this device holds", "For agents and files", "How the likely cost is worked out", "Quiet hours".

**Saving.** A switch or a select saves at once. A text field saves on Enter or when focus leaves it. Toast "Saved". A failure: "Couldn't save that: {the service's words}", and the control goes back to its old value.

**Phone.** A pushed screen "Settings": the `SearchField`, then the four groups as `NavItem`s. A section is pushed from it: `TopBar` with back and the section's name. Rows with `FieldRow` `size="stacked"`.

**Medium.** The section list is its own screen. A section is pushed from it, as list and detail are.

**States.** A control the service cannot serve yet: disabled with its reason (SY-11). Reading: `Skeleton` rows under the real head.

**Keys and screen reader.** The section list is a `nav` named "Settings sections". The current one has `aria-current="page"`. Each control is named by its row's label. The scope button's name is "Where {setting} applies: {place}".

**Keeps and changes.** Keeps: grouping by what a person looks for (D150), one page pattern, the scope on every value (D149), Find a setting, disclosures, old addresses. Changes: sixteen sections become twelve and the placeholder, with two promoted to places and two pairs merged. Cards with borders become rows on rules.

---

### Y-30 Settings: Workspace and Rules

**Workspace** (the drawn screen). One line: "This workspace on this device: how it is checked and where it lives."

| `SectionHeader` | Row | Control and words | Data |
|---|---|---|---|
| "Checks" | `FieldRow` `RUN CHECKS` | "Every hour", "Once a day" or "Once a week". Action "CHANGE" (a `Select` in place) | `upkeep.schedule` |
| | `ToggleRow` "Keep this device set up" | "Checks in the background, with no window open." | `upkeep.automatic` |
| | `ToggleRow` "Fix what's safe without asking" | "Only fixes that are backed up and can be undone. Anything touching identities, credentials, hooks or agent permissions waits for you." | `upkeep.fix_safe` |
| | `FieldRow` `UPKEEP` | "All set up", or "1 change waits for you". Then `LAST CHECKED {ago} // FOUND n // FIXED n`. Actions "CHECK NOW" and "DETAILS" | `upkeep.last`, `setup` |
| "Sources" | `FieldRow` `FOLDER` | The workspace's path, in mono. Action "COPY" | `workspace.path` |
| | `FieldRow` `GIT` | The remote, when there is one | `workspace.remote` |
| | `FieldRow` `PERSONA` | A `Select`: "Any persona" or one persona | `workspace.persona` |
| | `FieldRow` `FILES` | The count | `workspace.files` |
| "On this device" with count | One `ListRow` per other workspace | Title = its name. Meta = its path. Action "Open". Overflow: Import into this workspace, Copy its path, Forget (asks first: "Forget {name}? Its files are untouched."). Header action "ADD": Import a folder, or New workspace. | workspaces |

When agents' setup requests wait, a `NeedsYou` block sits above "Checks": overline `WAITING FOR YOU // 02 SETUP CHANGES`. Body "An agent asked for these. Nothing changes until you approve exactly what will change." Solid "Review" (opens Upkeep details).

Two honest notes. The drawn "Agents may propose fixes" switch has no setting behind it and is left out (section 6.3). In the app today the upkeep schedule and the workspace list are not served, so those rows are disabled with their reason. Upkeep details is real.

**Upkeep details** (a pushed page: `Settings // Workspace // Upkeep`). How upkeep works, and every step it can take (D147).

| `SectionHeader` | Rows |
|---|---|
| "Asked by agents" with count | One row per request: title = why it was asked. Meta = `{from} // SETS UP` or `REMOVES` `{installer}` `// {ago}`. Actions "Preview" and "Dismiss". "No requests." |
| "Pinned rules" | `FieldRow` `PINNED AT`: the short commit, and whether it is on the main branch. Action "PREVIEW THE PIN" |
| "Drift" | The doctor's lines: a mark by level (drift, failed, missing, repaired, note) and its text. Where a line names an installer, the action "Preview". Header action "CHECK NOW". Caption: "Read-only: it compares what's installed here with the workspace's copies." |
| "Run an installer" | A `Select` "Installer". A `TextField` "Argument" (placeholder "Optional, such as codex"). Secondary "Preview". Caption: "A preview writes nothing." |
| "Running on their own" with count | Installers allowed to run when an agent asks: the name, when it was allowed, and `PAUSED: THE SCRIPTS CHANGED` when so. Action "Turn off". "None. Turn one on from an installer's preview." |
| "Recent runs" with count | The time. The label. `BY YOU` or `ON ITS OWN`. `OK` or `FAILED`. A row unfolds its output in a `CodeBlock`. |

**An installer's preview** is a review use ([Y-09](#y-09-fixes-and-the-one-review-pattern)): `Dialog` 960 px. Overline `INSTALLER // {name}`. Title = its label. "Changes": the plan in a `DiffBlock`. For an installer that shapes identities, credentials, hooks or agent permissions, a `Banner` compact, warning: "This one always waits for your click." For the others, a `ToggleRow` "Let it run when an agent asks". Cancel. Primary "Apply". The approval covers exactly the change shown. Toast "{label} applied. Each change was backed up first." When there is nothing to change: "Nothing to change." and only Close. When the workspace's installers cannot take approvals from the app: a `Banner` info says so and "Apply" is absent.

**Rules & instructions.** One line: "What every agent reads before it works here. Press one to edit it; it saves as you type."

| Order | Part | Content |
|---|---|---|
| 1 | `SearchField` | "Filter". No match: "No rule files match." |
| 2 | One `SectionHeader` per reader | The workspace's rules. What each agent app adds. How you like to work |
| 3 | `ListRow`s | Title = the file's name. Meta = its path. Action "EDIT" |
| 4 | Folding header "Where rules come from" | "Every agent reads the workspace's AGENTS.md first. An app's own file adds to it and never overrides a wall." A link to Knowledge. |

"EDIT" opens the file as a peek with the editor ([Y-13](#y-13-editing-a-file)) and "Open in Knowledge". Caption in the peek: "Saves as you type. If it changes elsewhere, you get both versions to merge."

**Phone.** Stacked rows. Upkeep details, a preview and the rule editor are pushed screens.

**States.** No installers in the workspace: Upkeep details shows "This workspace has no installers." Reading: `Skeleton` rows. A run that failed: its row reads `FAILED` and unfolds its output.

**Keeps and changes.** Keeps: every row, every step of setup approvals (D147), the rule files and their editor. Changes: Workspaces and Upkeep share one section. The installer preview joins the review pattern. The rule editor opens as a peek.

**Data.** `setup`, `setup_plan`, `setup_apply`, `setup_permit`, `setup_dismiss`, `tool_run`, `files`, `file`, `save`. Upkeep and workspaces through `settings/store.ts`.

---

### Y-31 Settings: You

Four sections. Every row carries its scope ([Y-29](#y-29-settings-frame)).

**Profile.** One line: "You, as every copy of the app knows you."

| `SectionHeader` | Row | Control and words | Key and scope |
|---|---|---|---|
| (head block) | `InitialTile` L with your initials. Your name. "On {device}, signed in to the computer as {user}" | — | `profile` |
| "About you" | `FieldRow` `NAME` | `TextField`. Description: "How the app greets you. Each persona keeps its own name for commits." | `profile.name`, everywhere |
| | `FieldRow` `EMAIL` | `TextField`, email. Description: "Where the app may reach you. Not shared with agents." | `profile.email`, everywhere |
| "Persona in focus" | `FieldRow` `ON THIS DEVICE` | `Select`: "No persona (ask each time)", then each persona. Description: "A repo's owner always decides its persona. Focus only picks the default." | `persona.focus`, device or app |
| | `FieldRow` `YOUR PERSONAS` | The count. Action "MANAGE" (Personas) | — |
| "Sync and backup" | `FieldRow` `SYNC BETWEEN YOUR DEVICES` | "Not linked yet", disabled with its reason | — |
| | `ToggleRow` "Keep a backup in {workspace}" | "Import this workspace on a new account and your preferences come with it." | `prefs_backup_status` |
| | `FieldRow` `BACKUP` | "Backed up {ago}" or "No backup yet." Actions "BACK UP NOW" and "RESTORE WHAT'S MISSING". Under it, the choice made for this workspace ([Y-04](#y-04-shell-notices-and-states)) | `prefs_backup_now`, `prefs_choose` |

**Region & language.** One line: "Your language, your formats and where you are can each be different."

| `SectionHeader` | Row | Control |
|---|---|---|
| "Preview", first, on `surface-raised` | Seven `FieldRow`s: `DATE`, `SHORT`, `TIME`, `NUMBER`, `MONEY`, `WEEK`, `UNITS`, then `ALSO` (the other regions' time and money) | They change as the choices below change |
| (one row) | `FieldRow` `I'M IN` | A `Select` of regions and the action "USE". Description: "Fills in formats, currency, units and time zone. Your language stays." Toast "Set up for {region}. Change any part below." |
| "Language" | `FieldRow` `LANGUAGE` | `Select`. Description: "The app's own words are English for now." |
| "Formats" | `FORMATS FROM`, `CLOCK` ("12-hour (2:30 PM)", "24-hour (14:30)"), `WEEK STARTS ON`, `MEASUREMENTS`, `CURRENCY` | `Select` each |
| "Where you are" | `FieldRow` `TIME ZONE` | `Select`. Description: "It can differ from your formats." |
| "Other regions" | One row per region: its name. Meta = its time zone. A `close` button "Remove {region}". Then a `Select` "Add a region" and "ADD". | — |
| Folding header "For agents and files" | "Files never change: dates stay YYYY-MM-DD, numbers plain." | — |

**Appearance.** One line: "How the app looks."

| Row | Control | Key |
|---|---|---|
| `FieldRow` `THEME` | `FilterChipGroup` single: "Match the system", "Stone" (light), "Graphite" (dark). The tooltip on each says light or dark. | `appearance.theme`, any scope |
| `ToggleRow` "Reduce motion" | "Fewer animations, for comfort or focus." | `appearance.motion`, any scope |

**Notifications.** One line: "When the app taps you on the shoulder."

| Row | Words | Key |
|---|---|---|
| `ToggleRow` "An agent asks for your approval" | "Setup changes, fixes it drafted, anything that waits on you." | `notify.approvals`, on |
| `ToggleRow` "Upkeep finds something it can't fix" | "Only what needs you." | `notify.upkeep`, on |
| `ToggleRow` "A harness run fails" | "A checked run that doesn't pass its gate." | `notify.harness`, on |
| `ToggleRow` "This workspace falls behind" | "Changes on another device that this one hasn't pulled." | `notify.sync`, off |
| Folding header "Quiet hours" | `ToggleRow` "Quiet hours". When on, `FieldRow`s `FROM` and `TO` with time fields. Off: "Notices can arrive at any hour." | `notify.quiet` |

The drawn "Failing checks: push when a check starts failing" has no event behind it and is left out (section 6.3). There is no push: a notice is a system notification on this computer ([Y-34](#y-34-tray-and-notifications)).

**Phone.** Each section is a pushed screen with stacked rows. The Region preview is the screen's first block and stays in view while its rows scroll under the top bar.

**States.** As [Y-29](#y-29-settings-frame). A backup that fails: "Couldn't use those preferences: {the service's words}".

**Keeps and changes.** Keeps: every setting, its key and the places it may live. Changes: the Region preview leads its section. The theme's choices are named Stone and Graphite.

**Data.** `prefs`, `set_pref`, `profile`, `settings`, `set_region`, `prefs_backup_status`, `prefs_backup_now`, `prefs_choose`.

---

### Y-32 Settings: Connections

Four sections.

**Accounts & repos.** One line: "The accounts agents use to reach your repos. Each works for one persona."

| Order | Part | Content |
|---|---|---|
| 1 | Action in the page head | Primary "Add account" |
| 2 | `Banner` compact, warning (only when so) | "{n} accounts belong to no persona, so no agent will use them." |
| 3 | One `SectionHeader` per provider, with count | GitHub, GitLab, Bitbucket, Azure DevOps, Self-hosted Git |
| 4 | An account row | Title = the login. Meta = `{host} // {owners it reaches}`. Status = `CONNECTED`, `SIGNED OUT ON THIS DEVICE`, or `SIGN-IN EXPIRED` in `critical-text`. Controls: a `Select` "Persona for {login}" ("No persona" first). "Sign in" when it is signed out or expired. Overflow: where the token is kept (words only), Sign out on this device, Remove account (asks first). |
| 5 | `SectionHeader` "Connect another provider" | One row per provider with no account: its name. Meta = what it reaches. Action "ADD" |
| 6 | Folding header "Check a repo, and what this device holds" | Today's diagnostics, read-only: "Needs attention" (each finding with its fix as a `CodeBlock` to copy and run in your own terminal). "This device". "Identities". "Which identity each owner gets". "Rules and walls". "Held on this device" (account names only, never a token). And "Ask for a connection": fields "Repo" and "Handed to", secondary "Ask", and the answer as `FieldRow`s (`REPO`, `OWNER CLASS`, `RULE`, `COMMITS AS`, `CREDENTIAL ROUTE`, `WHY`). Caption: "It names the connection and hands out no token." |

**Add account** (`Dialog` 640 px. A pushed form on a phone). Provider chips. "Server address" (for a self-hosted or company server). "Username". "Works for" (a `Select` of personas. Helper: "An account works for one persona, so an agent on one side never reaches the other's repos."). "Organizations and users it reaches" (placeholder `acme-corp, acme-labs`. Helper: "Leave empty to fill in after you sign in."). Cancel. Primary "Sign in in the browser" (`launch`). Toast "{login} on {host} connected". No token is ever shown.

**Identities & access.** One line: "Which account may act for each repo is decided by your rules, never by the agent asking." View chips in the page head: `IDENTITIES`, `RULES`, `ACTIVITY` (kept in the address as `tab`).

| View | Content |
|---|---|
| Identities | Caption: "This device is {class} in the policy." A `FieldRow` `ASK FIRST`: "Ready", or why the app cannot answer waiting calls and how to fix it. Action "CHECK AGAIN". "REVIEW" when calls wait ([Y-26](#y-26-ask-first-an-agents-call-waits)). Then one row per identity: title = its id. Meta = `{class} // {account}`. A line with its state: "Signs in", the error in words, or "Not checked yet". A line with what is on this device: the token (kept, held, locked or none) and the SSH key. Actions: "Connect" or "Reconnect". "Remove" (asks first: "Remove {id} from this device? Your rules stay." Cancel / "Remove"). An identity the app cannot connect shows the button disabled with its reason ("Not on this device", "Waits for signed builds"). When the access process is off: a `Banner` compact, warning, "Connecting needs the access process.", with the fix in one sentence. |
| The sign-in, under the identity's row | With a code: "Go to {address} and type this code." A `FieldRow` `size="display"`: `CODE`, the code in `type-code-display`, action "COPY". A text button "Open the page". A line with a `Spinner`: "Waiting for {provider}". In the browser: "Finish signing in in your browser." and "Open the sign-in page". Done: "Signed in as {account}. The access process keeps it." and the toast "{id} is connected". Failed: the reason in `critical-text` and "Try again". |
| Rules | "Problems" with count, as a `Banner` critical with one line each. "Rules": a `Table`, most specific first (a repo, then an owner, then a host). "Walls": rows with `locked`. Caption "Always on. No rule and no override can cross them." "Devices": which classes of identity each device may hold. This device is marked. "Try a request": chips "A repo", "A service", "Outside a repo". The fields for that kind. "From the folder" (optional). Secondary "Decide". The answer: one line, "Released: {identity}" or "Refused: {why}", then each step of the decision as an ordered list. Caption: "Nothing is handed out and nothing is logged." With no policy: `EmptyState` "No policy yet." Rules are edited as text: text button "Open the policy". |
| Activity | Chips `ALL`, `REFUSED`, `GRANTED`. A `Select` "Every identity". A `Table`: time, outcome, identity, what it was for. A `Badge` "OVERRIDE" where one applied. Refusals first. Empty: "No decisions yet." and "Each time git, gh or an agent asks for a credential, the decision is recorded here." No match: "Nothing matches." |

**Integrations.** One line: "Every MCP server and CLI your agents reach your accounts through. No token is ever shown."

| Part | Content |
|---|---|
| One `SectionHeader` per persona, with count | A row per connection: title = its name. A `Badge` `MCP` or `CLI`. Meta = `{service} // {identity} // {account}`. Status = `WORKING`, `NEEDS A FIX` (`critical-text`) or `NOT CHECKED YET`. A press unfolds: the problem in words, `TOOL POLICY`, `PLACED IN` (which agent apps), `ENDPOINT`. Caption when so: "Employer connections show only on a device that allows them." |
| `SectionHeader` "Externals" with count | Caption: "Other people's MCP servers, CLIs and skill packs this workspace uses, pinned exactly." A row per external: its id. Its kind. `OK`, `MISSING` or `DRIFT`. Overflow: Update (with a field "to", placeholder "latest"), Roll back, Install here, Remove (with a field "Why it's removed"). Header action "ADD": chips "npm" or "git URL", its address, "Its id here", "What it's for". Each of these ends in "Review". |
| The review of an external's change | A review use ([Y-09](#y-09-fixes-and-the-one-review-pattern)), `Dialog` 640 px: the plan's steps as rows. `PIN`. Warnings. Caption "Apply makes exactly these changes, with this pin. If anything changed since, it's refused and you review again." Cancel. Primary "Apply". Toast "{id}: done." or "Not applied: {the service's words}". |
| States | No manager: "This workspace has no externals manager, so there's nothing to manage here." Not trusted: a `Banner` compact, warning: "The externals manager runs only once you trust it at its current version, since it installs other people's code." with the command in a `CodeBlock`. Planning: "Asking the manager for its plan". |

**Agents.** One line: "What Synapse keeps in your agent apps, and what an agent run may spend."

| `SectionHeader` | Row | Control and words |
|---|---|---|
| "Tools in every agent app" | `ToggleRow` "Keep Synapse's tools in every agent app" | "They go into each app found here, and back in when an app is new or an entry goes missing. Each file is backed up first." (`agent_tools_keep`) |
| | "Configs with placed entries" with count | A row per config file: its path. Its entries. `AS PLACED` or `CHANGED`. When placing needs your own terminal, the command in a `CodeBlock`. "None placed yet." |
| | Text button "Disconnect all", destructive | Asks first: "Take every entry out, and turn keeping off?" Cancel / "Disconnect all" (`agent_tools_remove`) |
| "Cost limits" | `FieldRow` `EACH FILE` | A dollar field. Description: "A file that reaches its limit stops." |
| | `FieldRow` `EACH RUN` | A dollar field. Description: "Once the run reaches its limit, the files left aren't started." A value of zero or less: the field's error, "A limit is an amount over $0." |
| Folding header "How the likely cost is worked out" | Text | "The same for every agent. Tokens are counted from the files a run reads and writes. Dollars are a range for each million tokens." with the two rates and one worked example (`lib/cost.ts`) |

**Phone.** Each section is a pushed screen. Tables become `ListRow`s: the first column is the title. The rest join the meta line.

**Keys and screen reader.** The sign-in code is one string, read character by character, with a copy button beside it. Status words are text. Each view chip set is a single-choice group.

**Keeps and changes.** Keeps: every account, identity, rule, wall, the tester, the log, every connection and every external's action. No token is ever shown. Changes: tabs become view chips. The sign-in uses the display Field Row for its code. Agent costs joins the keep-tools switch in one section, Agents.

**Data.** `access`, `access_resolve`, `access_identities`, `access_rules`, `access_explain`, `access_activity`, the shell's identity commands (`lib/identities.ts`), `integrations`, `externals_plan`, `externals_apply`, `agent_entries`, `agent_tools_keep`, `agent_tools_remove`, the cost preferences.

---

### Y-33 Settings: This device

**Device & security.** One line: "What only this computer can decide. Everything else follows your profile."

| `SectionHeader` | Row | Words |
|---|---|---|
| "This device" | `FieldRow` `NAME` | `profile.device`. Description: "As the system names it." No action. |
| | `FieldRow` `THIS APP` | "Desktop app". Description: "Settings set only for the desktop app apply here, not in the menu bar or the command line." |
| | `ToggleRow` "Start when you sign in" | "Keeps the workspace checked with no window open. It runs as you, never as an administrator." (`autostart`) |
| "Security" | When the app can lock: `FieldRow` `LOCK`: "Unlocks with {method}. Locks after {n} minutes idle." | `settings.lock` |
| | When it cannot yet: `ToggleRow` "Lock with Touch ID or Windows Hello", disabled with its reason | "Arrives once the app is signed. Until then nothing is locked, and saved fixes aren't encrypted." |

**About.** Unicron's update rows, as Field Row and Toggle Row (contract 5.1a).

| Row | Content |
|---|---|
| `UpdateStatusRow` | The version. Where updates come from. One status line. "Check for updates". "Restart to update" when a build is ready, else "Reload app". An error from a press shows under the buttons. Note under "Restart to update": "Restarting closes the app and its background service, then opens both again." |
| `AutoCheckSwitch` (only when updates are on) | The automatic check, in the component's own words |
| The release page link | Opens in the browser |

The sidebar's `Update` mark ([Y-01](#y-01-desktop-shell)) lands here.

**Phone.** Stacked rows.

**Keeps and changes.** Keeps every row. Changes: the look only.

**Data.** `settings`, `profile`, `autostart`, `lib/updates.ts` (`release`).

---

### Y-34 Tray and notifications

**Job.** With no window open: say whether the workspace is fine, what waits on you and what is next. This is the service's native menu and the system's notifications. No Unicron part is used. The brief sets words, order and where each line opens.

**Entry.** The tray or menu-bar icon. A notification.

**The icon.** Five states, each with its own shape so it never rests on color: a tick (no issues), a bar (medium or low issues), an exclamation mark (critical or high), a square (locked), an outline (the workspace cannot be read). The colors stay as today: they follow the system's convention for a status icon, not the app's theme (section 6, question 12).

**The menu, top to bottom.**

| # | Line | Opens |
|---|---|---|
| 1 | `{workspace name}` (today "Workspace: {name}") | Not pressable |
| 2 | The checks in words: "2 high, 4 medium", "No issues", or "Checking…" | Checks |
| 3 | "Needs you: 3", or "Nothing needs you" | The waiting fixes, or Upkeep when only agents' requests wait (as today) |
| 4 | "Next: {the newest baton's next action}", or "Next: none recorded" | That project |
| 5 | The remote-context line, only while it is on | Not pressable |
| — | Separator | |
| 6 | "Run checks now" | Runs them. The icon follows |
| 7 | "Open" | The window |
| — | Separator | |
| 8 | "Quit" | Quits the service |

Today's disabled "Lock" line stays after "Open" until Sean answers. The recommendation is to leave it out until locking works (section 6, question 6). The tooltip stays: the workspace, the checks in words, then what waits on you.

**Notifications.** One kind of thing per notice, never the workspace's own text unless Settings asks for details and the service is unlocked (as today).

| Event | Title | Opens |
|---|---|---|
| A fix is ready | "A fix is waiting for review" | Its review ([Y-09](#y-09-fixes-and-the-one-review-pattern)) |
| A file was set aside for you to choose | "A file was set aside" | The file's merge ([Y-13](#y-13-editing-a-file)) |
| An account or setup problem | "Something needs your attention" | Settings › Identities & access, or Upkeep details |
| Tools were placed in agent apps | "Agent apps updated" | Agents |
| A harness run failed | "A harness run failed" | The run ([Y-16](#y-16-harnesses-runs-checkers-and-gates)) |
| An agent's call waits (window behind others) | "An agent asks first" | The Ask first layer ([Y-26](#y-26-ask-first-an-agents-call-waits)) |

A notice only opens a place. It never approves, allows or runs anything (D107).

**Keeps and changes.** Keeps: the states, every line and every notice. Changes: the first line drops its label. Each line's link is checked against the new places (the addresses stay the same, so today's links keep working).

**Data.** `crates/sy-service` (`status.rs`, `notices.rs`, `main.rs`). The only code change is words in Rust. No new method.

---

### Y-35 First run and blocked states

**Job.** The first time, and whenever the app cannot show a workspace: say what is true and offer the one thing that fixes it.

**Entry.** Automatic. There is no first-run flow in the code today. The plan describes one (`docs/plan/03-app-experience.md`, journey 7).

**What the service allows today.** The app opens on the service's workspace. It cannot open a different one yet. So the first run has one real step now, and two more once a workspace can be opened from the app.

**First run** (the focus frame, SY-05: no sidebar, the lockup top left, one column up to 480 px, a step folio, one primary per step).

| Step | Shows when | Head | Body | Primary / other |
|---|---|---|---|---|
| Connect your agents | Once per device, after the first good read of a workspace, when agent apps are found and none has Synapse's entries. Remembered with a device-scoped preference (`onboarding.agents`). | Overline `STEP 01 // 01`. Title "Connect your agents." | One line: "Synapse found these on this computer. Connecting lets each one read this workspace's rules and skills." Then one `ListRow` per app found: its label. Meta = what will be placed. Then a `ToggleRow` "Keep them connected", on: "New apps and missing entries are put back." | Primary "Connect {n} apps" (the review of [Y-28](#y-28-agents-detail-connect-hosted), for all of them, in a 960 px dialog). Text button "Not now" |
| Pick a workspace (when `workspace_open` exists) | No workspace on this device | Overline `STEP 01 // 03`. Title "Point Synapse at a folder." | The drawn empty state's line: "It reads the harness, finds the skills, and builds your checks." A `TextField` "The folder's full path". | Primary "Open it". Text buttons "Import a folder" ([Y-23](#y-23-import-a-folder-as-a-new-workspace)) and "New workspace" ([Y-25](#y-25-new-workspace)) |
| Preferences (when the workspace brings its own) | As [Y-04](#y-04-shell-notices-and-states) | Overline `STEP 03 // 03`. Title "Which preferences do you want here?" | The three choices of [Y-04](#y-04-shell-notices-and-states) | Primary "Use these" |

After the last step the app opens on Overview. "Not now" also goes there. The step does not come back by itself, and Agents holds the same action.

**Blocked states.** Each is one `EmptyState` in the focus frame, or in the content when the shell can still draw.

| State | Where | Overline, title, body, action |
|---|---|---|
| The service is not running and could not be started | Focus frame | `SERVICE // NOT RUNNING` (critical tone) · "Synapse's service isn't running." · The service's own words, such as "Its program isn't beside the app." · "Try again" |
| The workspace cannot be read | Content, with the sidebar | `{workspace} // NOT READ` (critical tone) · "Couldn't read the workspace." · The service's words · "Try again" |
| Nothing in the workspace yet | Content | As drawn (Workspace — Empty) |
| No place at this address | Content. No nav item active | `NOT FOUND` · "There's no place at this address." · "Pick a place in the sidebar." · "Open Overview" |
| An item a link named is gone | The detail column | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| The graph cannot be drawn | The stage | [Y-15](#y-15-graph) |

**Phone.** The same screens. The primary is a full-width `Button` at the foot.

**Keys and screen reader.** Each blocked state's title is the page's heading and takes focus. "Try again" is the only button.

**Keeps and changes.** Keeps: every error's own words. Changes: errors that were a line of text become a state with one action. First run is new and uses only calls that exist.

**Data.** `agent_apps`, `agent_entries`, `surface_plan`, `surface_install`, `agent_tools_keep`, `prefs`, `set_pref`, `overview`.


## 5. Copy

The fewest words that work. Sentence case for titles, buttons and body. Mono caps (set by the type role, not typed in caps) for overlines, labels, status words and meta lines. Every place the app's name appears reads it from `brand/brand.json`. "Synapse" below stands for that value. Every string with a count goes through `counted()`.

### 5.1 Words that change across the app

| Today | Now | Why |
|---|---|---|
| Home | Overview | As drawn |
| Health. Issues | Checks. Failing checks | As drawn |
| Library | Knowledge | As drawn |
| Domains & skills | Skills | As drawn |
| Agent apps | Agents | As drawn |
| Accept / Reject. Apply / Dismiss (a proposal) | **Approve / Reject** | One pair of words for every change that is written. The drawn review says Approve |
| Drafted, waiting for your review | Ready to review | Shorter |
| Fixes the app makes | Synapse can fix | Says who |
| Fixes Claude can draft | An agent can fix | Not tied to one agent |
| Refresh the index | Check again | Says what it does for the person |
| Harnesses → Checks (tab) | Checkers | Not confused with the Checks place |
| Harnesses → Agent gates | Gates | Shorter |
| Health → Create and import (tab) | Scorecards, inside Imports | Lives with what it scores |
| Import as a new workspace. Import into this workspace | Import a folder (then a choice) | One entry, as drawn |
| Create a new workspace | New workspace | Shorter |
| Waiting for you (an agent's call) | Ask first | The name Settings already uses |
| Branch and review. Commit directly | On a branch, for review. Straight to the main branch | Plain words |
| Light. Dark | Stone. Graphite | The themes' names. The tooltip says light or dark |
| Still on (a hosted check) | I checked it | Says what the press records |
| Approve. Revoke (a checker) | Trust this version. Stop trusting | Not confused with approving a change |
| Decide (button on a held run) | Decide | Kept |

### 5.2 Names to keep exactly

Never re-cased, shortened or translated: a check's name (`identity.unique`), ids of proposals, runs, imports, asks and work items, file paths, tool and installer names, harness ids and titles, persona labels, agent app labels (Claude Code, Codex, Cursor), provider names (GitHub, GitLab, Bitbucket, Azure DevOps), the workspace's name, baton field names as the workspace writes them, an agent's own words (always shown as a quotation).

### 5.3 Page heads

| Place | Overline | Title |
|---|---|---|
| Fixes | `FIXES // 03 WAITING` | Fixes |
| Tools | `TOOLS // 03` | Tools |
| Graph | `KNOWLEDGE // 1,204` | Knowledge (the chip says Graph) |
| Runs | `RUNS // 12` | Runs |
| Checkers | `CHECKERS // 05` | Checkers |
| Gates | `GATES // 03 AGENTS` | Gates |
| Projects | `PROJECTS // 07` | Projects |
| History | `HISTORY` | History |
| Imports | `IMPORTS // 03` | Imports |
| Import into this workspace | `IMPORT INTO {workspace} // {format}` | The source folder's name |
| New workspace | `NEW WORKSPACE // STEP 02 OF 07` | The step's title |
| Search | (none. The field leads) | — |
| Settings sections | `SETTINGS // {workspace}` or `SETTINGS // {group}` | The section's name |

### 5.4 Empty states

Each is the `EmptyState` component: overline, title, one line of body, at most one action. No illustration.

| Brief | Overline | Title | Body | Action |
|---|---|---|---|---|
| [Y-02](#y-02-phone-chrome) Now sheet | `NOW` | Nothing needs you. | Nothing is running either. | — |
| [Y-05](#y-05-search-and-the-command-menu) Search | `SEARCH // 0 RESULTS` | Nothing matches. | Try fewer words, or another kind. | — |
| [Y-07](#y-07-checks-groups-severity-and-states) Checks | `CHECKS // ALL CLEAR` | Nothing is failing. | {n} files checked at {time}. | Check again |
| [Y-09](#y-09-fixes-and-the-one-review-pattern) Fixes | `FIXES // NONE WAITING` | No fixes to review. | When a check has a fix, it shows here as a change to approve or reject. | — |
| [Y-10](#y-10-check-tools) Tools | `TOOLS // NONE` | No workspace tools. | Doctor, the harness and the nightly rebuild show here once the workspace has a tool.json for each. | — |
| [Y-11](#y-11-skills-domains-contract-document-load-set) Skills | `SKILLS // NONE` | No skills yet. | A skill shows here once the workspace has a SKILL.md for it. | — |
| [Y-11](#y-11-skills-domains-contract-document-load-set) A skill that is gone | `SKILLS // NOT FOUND` | No skill by this name. | It may have been renamed or removed. | Back to Skills |
| [Y-12](#y-12-knowledge-folders-and-the-note-panel) No file picked | `KNOWLEDGE` | Pick a file. | Saving never overwrites a change made elsewhere. | — |
| [Y-15](#y-15-graph) Graph, no files | `GRAPH // NO TYPED FILES` | Nothing to draw yet. | The graph draws the files the index can type. | — |
| [Y-15](#y-15-graph) Graph, no WebGL | `GRAPH // CAN'T DRAW` | This computer can't draw the graph. | The list has the same files and links. | Show the list |
| [Y-16](#y-16-harnesses-runs-checkers-and-gates) Harnesses | `HARNESSES // NONE` | No harnesses yet. | A harness says what good work looks like here, so the gate can check it. | — |
| [Y-16](#y-16-harnesses-runs-checkers-and-gates) Runs | `RUNS // NONE` | No runs yet. | A run starts when an agent checks its work against a harness. | — |
| [Y-17](#y-17-projects-list-and-project) Projects | `PROJECTS // NONE` | No projects yet. | A project shows here once its folder has a SESSION-STATE.md. | — |
| [Y-22](#y-22-history) History | `HISTORY // EMPTY` | Nothing has happened yet. | Runs, check results and overrides show here as they happen. | — |
| [Y-23](#y-23-import-a-folder-as-a-new-workspace) Imports | `IMPORTS // NONE` | Nothing imported yet. | Point Synapse at a folder. It reads a copy and never writes the original. | Import a folder |
| [Y-24](#y-24-import-into-this-workspace) Nothing to bring in | `IMPORT // NOTHING NEW` | Nothing new to bring in. | Everything in that folder is already here, or held back. | — |
| [Y-26](#y-26-ask-first-an-agents-call-waits) Ask first | `ASK FIRST // NONE WAITING` | Nothing is waiting. | When an agent asks first, its call shows here. | — |
| [Y-27](#y-27-personas-edit-add-focus) Personas | `PERSONAS // NONE` | No personas yet. | A persona is one side of your work, with its own name, accounts and rules. | Add persona |
| [Y-28](#y-28-agents-detail-connect-hosted) Agents | `AGENTS // NONE FOUND` | No agent apps found here. | Install one on this computer, then check again. | Check again |
| [Y-32](#y-32-settings-connections) Integrations | `INTEGRATIONS // NONE` | No connections yet. | MCP servers and CLIs show here once your policy names them. | — |
| [Y-32](#y-32-settings-connections) No policy | `ACCESS // NO POLICY` | No policy yet. | Rules decide which account acts for each repo. | Open the policy |
| [Y-29](#y-29-settings-frame) Plugins | `PLUGINS // LATER` | Plugins aren't here yet. | Installed plugins, what each may do and their updates will show here. | — |
| [Y-35](#y-35-first-run-and-blocked-states) Service down | `SERVICE // NOT RUNNING` | Synapse's service isn't running. | (the service's own words) | Try again |
| [Y-35](#y-35-first-run-and-blocked-states) No such place | `NOT FOUND` | There's no place at this address. | Pick a place in the sidebar. | Open Overview |

### 5.5 Buttons, toasts and lines, by brief

| Brief | Buttons | Toasts and lines |
|---|---|---|
| [Y-01](#y-01-desktop-shell) | New skill · Check again · Import a folder · New workspace · Manage workspaces · Collapse the sidebar · Expand the sidebar | "Checked {n} files. {n} changed." · "Couldn't read the workspace: {words}" |
| [Y-02](#y-02-phone-chrome) | Answer · Review · Stop | "This device now works as {persona}." |
| [Y-03](#y-03-panes-peeks-focus-and-cut-text) | Open in {section} · Copy link · Back to the list | "Link copied" · "Couldn't copy; select the text instead." · "That item isn't here any more." |
| [Y-04](#y-04-shell-notices-and-states) | Try again · Undo · Use these | "Using {choice} for {workspace}" |
| [Y-05](#y-05-search-and-the-command-menu) | Resume · Search everything for “{words}” · What does “{words}” load? | — |
| [Y-06](#y-06-overview-the-parts-not-drawn) | Review {id} · See all · Decide · ALL · Open the project · Show the rest | "Nothing yet today." |
| [Y-07](#y-07-checks-groups-severity-and-states) | REVIEW · DRAFT {n} · FIX {n} · Review the fix · Draft the fix · Fix with Claude Code · Copy as a prompt · Open the file · Clear the filter | "Drafted {n} fixes" · "Copied. Paste it into your agent; the fix it hands back comes here for review." · "Synapse looks after these. Nothing for you to do." |
| [Y-08](#y-08-fix-with-an-agent) | Draft {n} · Fix {n} · STOP · COMMIT AGAIN · Details · Keep fixing and close · Stop after these files | "The fixes are made, checked, committed and merged. You don't review each change." · "Drafted {n} fixes" · "Fixed {n} and committed" · "Fixed {n}. {n} need a look." |
| [Y-09](#y-09-fixes-and-the-one-review-pattern) | Approve {id} · Approve · Reject · Undo | "Approved" · "Rejected" · "Undone" · "The file changed since this was drafted. Nothing was written." |
| [Y-10](#y-10-check-tools) | Run | "Run {label}? It can change files in this workspace." · "{label} didn't start: {words}" |
| [Y-11](#y-11-skills-domains-contract-document-load-set) | ADD · Edit · Read the document · Open the file · Edit as text | "Saved" · "Nothing links here." |
| [Y-12](#y-12-knowledge-folders-and-the-note-panel) | OUTLINE · PROPERTIES · FACTS · CHECKS · Change it everywhere · Show in the graph · Copy the path | "No headings." · "Not set" · "The checks found nothing in this file." |
| [Y-13](#y-13-editing-a-file) | REVIEW THE MERGE · TRY AGAIN · Save the merge · Keep mine · Keep the disk's · Keep both · Discard mine, use the disk's · Copy the text · Done | "This file changed on disk while you were editing. Your next save merges the two; nothing is overwritten." |
| [Y-14](#y-14-change-a-fact-everywhere) | Preview · Change in {n} files | "Changed {fact} in {n} files" |
| [Y-15](#y-15-graph) | Graph · List · Flatten · Legend · Show all · Clear filters · Open in Knowledge · Show the list | "Reading the graph" · "No file matches these filters." |
| [Y-16](#y-16-harnesses-runs-checkers-and-gates) | Pass · Fail · Review the change · Trust this version · Stop trusting · Check its intent again · Open Projects · Open About | "Recorded: {criterion} passes." · "A proposal never changes this run's verdict." |
| [Y-17](#y-17-projects-list-and-project) | Resume · Open the baton · Open it there · Decide | "No history entry yet." · "Nothing is waiting for you here." |
| [Y-18](#y-18-project-work-and-asks) | Propose the answer · Drop it · Propose · Approve · Add an item · Read them from GitHub · Update · Make copies · Post {n} · Check for answers · Record it · Copy the row | "Answer recorded" · "Item added" · "Nothing is waiting on your answer." · "No new answers on the copies." |
| [Y-19](#y-19-sessions-and-active-work) | Put first · Take it off first | "Nothing would collide." |
| [Y-20](#y-20-timeline-connections-and-shared-context) | ALL · Open in Knowledge · OPEN · Read tickets | "Nothing in these tiers yet." · "Nothing open." |
| [Y-21](#y-21-resume) | Resume · Copy the prompt | "Started in a cloud session" · "Started in {folder}" · "Prompt copied" |
| [Y-22](#y-22-history) | OPEN · Open Checks | "No overrides yet." |
| [Y-23](#y-23-import-a-folder-as-a-new-workspace) | Continue · Scan · Skip the scan · Start the scan · Accept · Edit · Save · Reject · Undecide · Make the branch · Write the workspace · Open it | "Not read yet." · "The scan didn't start: {words}" · "Nothing written: {words}" · "Never pushed." |
| [Y-24](#y-24-import-into-this-workspace) | Bring in {n} files | "Brought in {n} files" · "Couldn't plan it: {words}" |
| [Y-25](#y-25-new-workspace) | Next · Back · Add a domain · Add a job · Remove · Create the workspace · Leave | "Leave without creating? What you typed isn't kept." |
| [Y-26](#y-26-ask-first-an-agents-call-waits) | Deny · Allow once · Answer | "Denied: {tool} on {service}" · "Allowed once: {tool} on {service}" · "That call is no longer waiting." · "Each answer covers one call. No answer in 2 minutes is a no." |
| [Y-27](#y-27-personas-edit-add-focus) | Focus this device here · Stop focusing · Edit · Add persona · Save · Remove persona · Remove | "{label} saved" · "{label} removed; its accounts are unassigned" |
| [Y-28](#y-28-agents-detail-connect-hosted) | Connect · Disconnect · I checked it · Check local model ports · CHANGE | "Your own lines are never edited. Disconnect puts each file back." · "This only records that you looked." |
| [Y-29](#y-29-settings-frame) | CHANGE · COPY · OPEN · RESET · Use the everywhere value here | "Saved" · "Couldn't save that: {words}" · "Nothing matches “{words}”." |
| [Y-30](#y-30-settings-workspace-and-rules) | CHECK NOW · DETAILS · Open · Forget · ADD · Preview · Dismiss · Apply · Turn off · EDIT | "{label} applied. Each change was backed up first." · "{name} is open" · "{name} forgotten. Its files are untouched." |
| [Y-31](#y-31-settings-you) | USE · ADD · MANAGE · BACK UP NOW · RESTORE WHAT'S MISSING | "Set up for {region}. Change any part below." |
| [Y-32](#y-32-settings-connections) | Add account · Sign in in the browser · Sign in · Sign out on this device · Remove account · Connect · Reconnect · Remove · Open the page · CHECK AGAIN · Decide · Ask · Review · Apply · Disconnect all | "{login} on {host} connected" · "{id} is connected" · "{id} is removed from this device" · "Nothing is handed out and nothing is logged." |
| [Y-33](#y-33-settings-this-device) | Check for updates · Restart to update · Reload app | (the update rows' own words) |
| [Y-35](#y-35-first-run-and-blocked-states) | Connect {n} apps · Not now · Open it · Try again · Open Overview | — |

### 5.6 Status words

One word or two, mono caps, never color alone.

| Where | Words |
|---|---|
| Severity (tooltip and screen reader) | Critical · High · Medium · Low · Info |
| A check row | `{n} FILES` · FIXING · FIXED · NEEDS A LOOK |
| A proposal | REVIEW · APPLIED · UNDONE · REJECTED · REPLACED |
| A run (tool, fix) | RUNNING · PASSED · FAILED · DONE · STOPPED · NOT RUN |
| A harness run | PASSED · FAILED · DECIDE. A criterion: PASS · FAIL · UNKNOWN · NOT RUN |
| A checker | BY ITS MERGE · BY YOU |
| A gate | CAN BLOCK · CAN'T BLOCK |
| A work item | NEXT · `{n} WAIT ON IT`. An ask: DECIDE · ANSWER · DO |
| A session | FIRST · ACTIVE · QUIET · LOST · ENDED |
| A project | STALE |
| An override | SIGNED · NOT VERIFIED |
| An import | READING · READY · SCANNING · SCANNED · WRITTEN · FAILED. A pass: WAITING · READING · COMPLETE · INCOMPLETE · FAILED · NOT RUN. A step: DONE · NOW · LATER · FAILED |
| A gate on a scorecard | PASS · FAIL · NOT MEASURED |
| A persona | ACTIVE |
| An agent app | CONNECTED · FOUND · NOT FOUND. An entry: AS PLACED · CHANGED · MISSING |
| A hosted surface | OK · DUE · PROBLEM |
| An account | CONNECTED · SIGNED OUT ON THIS DEVICE · SIGN-IN EXPIRED |
| A connection | WORKING · NEEDS A FIX · NOT CHECKED YET |
| A file | READ-ONLY · UNKNOWN |
| Saving | SAVED · SAVING · NOT SAVED · CHANGED ON DISK · DELETED ON DISK |

## 6. Decisions changed and questions for Sean

### 6.1 Recorded decisions and what happens to them

Each change needs a new row in `docs/plan/decisions.md` (the next free ID is D216), written as "Proposed 2026-11-13, for Sean's review". The repo's rule: a decision changes only through a new row that names the one it replaces.

| # | Decision today | What this file proposes | Why |
|---|---|---|---|
| 1 | **D84**, layout: places, a list, the main view, an inspector | Sidebar, then list + detail (as drawn). The inspector's job is done by the detail column, the peek and the focus panel ([Y-03](#y-03-panes-peeks-focus-and-cut-text)). | The drawn design is a new layout |
| 2 | **F1** (Sean's review): what you select opens in a sheet, not a standing column. **`f-panel-overlay`** (2026-11-07): panels lay over the content. | A pane that is part of the page stands. A panel that opens on demand lays over the content and never pushes it. | Keeps Sean's rule for every panel and takes the drawn list + detail. Question 1 below. |
| 3 | **D84**, words: a proposal has Accept and Reject. (The code also says Apply and Dismiss.) | Approve and Reject, everywhere a change is written | One pair of words. The drawn review says Approve |
| 4 | **D84**: "Home is the session card as a page" | Overview leads with the health hero (drawn). The session card's parts sit under it and beside it ([Y-06](#y-06-overview-the-parts-not-drawn)). | The drawn Overview |
| 5 | **D84**: "The graph is one view among many, always with a list" | Kept, and made literal: Graph is a view of Knowledge | — |
| 6 | **D150**: Settings has 16 sections, by what a person looks for | Kept as the rule. 12 sections. Personas and Agents become places (drawn). Workspaces and Upkeep merge into Workspace. Agent costs joins Agents. Plugins waits. | The drawn places. Fewer, fuller sections |
| 7 | **F4**: Agent apps is a section of Settings | Agents is a place (drawn). Its two global controls stay in Settings › Agents. | The drawn sidebar |
| 8 | **F7**: one command palette searches everything | The command menu keeps its ranking and commands. Search becomes a page for browsing results by kind ([Y-05](#y-05-search-and-the-command-menu)). | The drawn Search page |
| 9 | **`f-sidebar-collapse`**: counts become circles on the icon | Square marks on the icon | The direction's rule: marks are squares. Question 5. |
| 10 | **D192**: a run's progress shows on the page, in few words | The same words, in the status line and on the rows | The shared rule: live status goes in the status line |
| 11 | **D199**: Ask first is a sheet, with a toast and a sidebar entry | A dialog from the status line (a sheet on a phone). The toast stays | The shared rule: something that waits on you is needs-you |
| 12 | **E1** (plan 13): one door to Settings, the profile menu | One door: the sidebar's foot item (drawn), ⌘,, and the You sheet on a phone. The profile menu goes. | The drawn sidebar has no profile row |

Unchanged and relied on: D37 (the name), D57 (baton fields), D79 (frontmatter edits), D88 (migration group), D107 (links to every item. Links only show), D147 (setup approvals), D149 (scopes), D151 (upkeep), D152 (region), D153 (accounts), D193 (upkeep is not the person's), D194 (issue as a prompt), D197 (keep tools in every app), D200 (hosted surfaces), `f-open-in-place`, `f-issue-back`, `f-no-panel-link`, `f-grammar`, `f-upkeep-not-user`.

### 6.2 Questions

Each question says what it is, why it matters, and what is needed from Sean, with a recommendation. The briefs are written to the recommendation, so work can go on while these wait.

1. **Standing panes and overlaying panels.** On 2026-11-07 you asked that every side panel slide over the content and never push it. On 2026-11-12 the drawn screens show a list with a standing detail beside it. This file treats those as two things: the list + detail is the page. Anything that opens on demand (a peek, a drawer, a flyout) lays over the content. It matters because every section is built on this rule. **Needed:** yes, or "details should overlay too". Recommended: yes.
2. **Where Projects, History and Graph live.** The drawn sidebar has no place for them. This file adds a second group, Work, with Projects and History, and makes Graph a view of Knowledge beside List and Folders. It matters because Projects is where your batons and asks are, and the graph loses its own sidebar line. **Needed:** approve, or name another home (for example, Graph as its own sidebar item). Recommended: as written.
3. **Projects on a phone.** The drawn tab bar has four tabs. This file reaches Projects from Overview in two presses. The alternative is a fifth tab for Projects. Unicron's tab bar allows five. It matters if you expect to open batons from a phone often. **Needed:** four tabs or five. Recommended: four, as drawn, until there is a real phone build.
4. **What History holds.** Today it lists only your gate overrides. This file also lists agent fix runs, tool runs and check runs there, so one place holds the record and Overview's "Activity" has somewhere to go. The lists are merged in the app from calls that exist. It matters because the page changes meaning from "overrides" to "everything that happened". **Needed:** approve the merge, or keep History to overrides. Also: keep the name History, or call it Activity to match the drawn Overview section. Recommended: merge. Keep "History".
5. **Count marks on the collapsed sidebar.** Your 2026-11-07 note asks for circles. The 2026-11-12 direction makes every mark a square. **Needed:** squares or circles. Recommended: squares, to match the rest of the app.
6. **The Lock lines that do nothing.** The profile menu and the tray each show "Lock", disabled, because locking waits for a signed app. The profile menu is gone in the drawn sidebar, so its line is not rebuilt. The tray's line stays for now. Settings › Device & security keeps the explanation. This file recommends taking the tray's line out too until locking works. It matters because the rule for this pass is "never a control that does nothing". **Needed:** leave out, or keep them disabled. Recommended: leave out.
7. **The Plugins section.** It is a page that says "comes with Stage 5". This file keeps it for now as one empty state and recommends leaving it out of Settings until plugins exist. **Needed:** leave out, or keep the placeholder. Recommended: leave out.
8. **The window's smallest width.** The Tauri window cannot go under 960 px, so the medium layout (600 to 1023 px) shows only between 960 and 1023, and the phone layout never shows in the app. **Needed:** keep 960, or lower it once the narrow layouts pass their checks. Recommended: lower it to 600 after slice 6.
9. **The note's outline.** You asked for the outline to always show beside a file. The drawn note sits in a 648 px column next to the list, with no room for it. This file shows the outline always in focus (the list hidden) and one press away in the drawn layout. **Needed:** accept that, or have the list hide by itself whenever a note opens. Recommended: as written.
10. **Search and the command menu.** This file keeps both: Search to find things, ⌘K to run commands and jump. The alternative is one of the two. It matters for how the keyboard-first path feels. **Needed:** both, or one. Recommended: both.
11. **Added lines in a diff.** The Unicron contract tints added lines with the primary's soft tint and removed lines with critical's. In Synapse those are magenta and red, and the two dark tints are hard to tell apart. The `+` and `−` marks carry the meaning either way. **Needed:** keep the contract's tint, or give added lines a neutral wash in Synapse. Recommended: a neutral wash (`surface-raised`) for added lines in Synapse, the primary tint elsewhere.
12. **The tray icon's colors.** They are green, amber, red and grey, fixed in the service, not from the theme. **Needed:** keep them, or re-pick from Synapse's theme. Recommended: keep. It is a system status icon and each state also has its own shape.
13. **Settings' first screen.** The drawn Settings is one page with two columns and five settings. With a section list (the shared default for the four apps), it becomes the first section, "Workspace", in one column. Its drawn Notifications group moves to the Notifications section, so no setting lives in two places. **Needed:** approve, or keep the drawn page as a landing page above the sections. Recommended: approve.
14. **Peeks.** From Overview, pressing a failing check opens it over the Overview (with "Open in Checks"), not on the Checks page. This follows your "open the thing in place" note. **Needed:** peek, or go to the page. Recommended: peek.
15. **Which persona you are working as.** Today the sidebar's foot always shows the persona in focus. The drawn sidebar has no such line. This file shows the persona's name in the Personas item's count slot when one is in focus. **Needed:** approve, or give it another place (the status line, or nowhere). Recommended: approve. It tells you which side you are on.
16. **First run.** Only one step can be real today: connecting the agent apps found on this computer. Picking or making the first workspace waits until the service can open a workspace from the app. **Needed:** ship the one step now, or hold first run until all three exist. Recommended: ship the one step.

### 6.3 Wishes: data a better design wants and the engine does not have

None of these is built in this pass (no new backend features). Each is shown in its honest form in the brief named.

| # | Wish | What it would make possible | Honest form today |
|---|---|---|---|
| 1 | Open a workspace from the app (`workspace_open`). Save personas, accounts and upkeep | Switching, first run's first step, every write in Personas and Accounts | Disabled with a reason ([Y-01](#y-01-desktop-shell), [Y-27](#y-27-personas-edit-add-focus), [Y-30](#y-30-settings-workspace-and-rules), [Y-32](#y-32-settings-connections)) |
| 2 | A modified time and a source on each file | "Recent" for every file. "edited 14:02" | `graph` gives a time for typed files ([Y-12](#y-12-knowledge-folders-and-the-note-panel)) |
| 3 | Trigger words in the skills list. Use counts | Checking a taken trigger before saving. "14 uses" | The engine's answer after the attempt ([Y-11](#y-11-skills-domains-contract-document-load-set)) |
| 4 | A token cost from `simulate` | The load set's cost (journey 5) | Left out ([Y-11](#y-11-skills-domains-contract-document-load-set)) |
| 5 | Totals of checks, a health score, short check IDs, ignore with undo | The drawn Passing and Ignored chips, the hero score, K-14 | App spec gaps 1 to 4 ([Y-07](#y-07-checks-groups-severity-and-states)) |
| 6 | One count of asks waiting on you across all projects | A count on the Projects item and in the Work group's header | Decisions waiting, from `harnesses` ([Y-01](#y-01-desktop-shell)) |
| 7 | A setting for "agents may propose fixes" | The drawn switch | Left out ([Y-30](#y-30-settings-workspace-and-rules)) |
| 8 | An event when a check starts failing. A "since" time per issue | The drawn notification and "SINCE 13:40" | Left out ([Y-31](#y-31-settings-you)) |
| 9 | Live agent state. "request changes" on a proposal | The drawn Agents and Review | App spec gaps 8 and 10 ([Y-28](#y-28-agents-detail-connect-hosted), [Y-09](#y-09-fixes-and-the-one-review-pattern)) |
| 10 | A native folder picker | Choosing a folder without typing its path | A path field ([Y-23](#y-23-import-a-folder-as-a-new-workspace), [Y-25](#y-25-new-workspace)) |
| 11 | One activity feed from the service | History without merging four lists in the app | Merged in the app ([Y-22](#y-22-history)) |
| 12 | The branch of the workspace's git checkout | The drawn "snds/workspace // main" | The remote only ([Y-30](#y-30-settings-workspace-and-rules)) |
| 13 | Device linking | "Link a device". Sync between devices | Left out, with its reason ([Y-27](#y-27-personas-edit-add-focus), [Y-31](#y-31-settings-you)) |
| 14 | A signed app | Lock | Disabled with its reason ([Y-33](#y-33-settings-this-device)) |

### 6.4 The feedback items and where each is answered

| Item | Answer | Brief |
|---|---|---|
| `f-panel-overlay` | Panels lay over. Panes stand | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| `f-open-in-place` | The peek | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| `f-issue-back`, `f-page-header` | Breadcrumb links. Back in a peek. Back on pushed screens | [Y-01](#y-01-desktop-shell), [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| `f-no-panel-link` | Lists have no link. Items do | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| `f-sidebar-collapse` | The rail, with marks on what waits on you | [Y-01](#y-01-desktop-shell) |
| `f-top-bar` | The sidebar holds the brand, the switcher and search. The lockup clears the window buttons | [Y-01](#y-01-desktop-shell) |
| `f-hovercard` | Cut text shows in full at the pointer, wrapped | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| `f-copy-output` | Every output block copies | [Y-03](#y-03-panes-peeks-focus-and-cut-text), [Y-08](#y-08-fix-with-an-agent) |
| `f-health-row` | One row part with an optional button inside it | [Y-07](#y-07-checks-groups-severity-and-states) |
| `f-severity-icon` | The leading mark. The word in the tooltip | [Y-07](#y-07-checks-groups-severity-and-states) |
| `f-give-decision`, `f-send-to-agent` | The decision's actions in the detail. Copy as a prompt | [Y-07](#y-07-checks-groups-severity-and-states) |
| `f-upkeep-not-user` | Upkeep is its own chip, read-only | [Y-07](#y-07-checks-groups-severity-and-states) |
| `f-bulk-fix`, `f-draft-scope`, `f-plain-change`, `f-cost-settings`, `f-cost-interstitial` | The cost check | [Y-08](#y-08-fix-with-an-agent) |
| `f-library-panel` | Flyouts. The outline always shown in focus | [Y-12](#y-12-knowledge-folders-and-the-note-panel) |
| `f-domains-field` | No request field on Skills. The load set opens from Search | [Y-11](#y-11-skills-domains-contract-document-load-set) |
| The nine graph notes | Toggle group, icon buttons, find, legend behind a floating button, spheres | [Y-15](#y-15-graph) |
| `f-menu-label` | The workspace menu's overline | [Y-01](#y-01-desktop-shell) |
| `f-grammar` | `counted()` for every count | 4.0 |
| `f-u-menu-width`, `f-u-dialog-width`, `f-u-outside-dismiss`, `f-u-sticky-footer` | Kept in every menu, dialog and footer here | 4.0 |

## 7. Build order

The undrawn areas, fitted into the slices of [app-synapse.md](app-synapse.md) ("Build plan"). No brief adds a service method, so the window's allowlist and its count do not change. The new addresses (`/search`, `/personas`, `/agents`, `/welcome`) are client-side routes.

**Every slice is verified the same way first:** the repo's checks pass (`npm run build && npm test && npm run a11y && npm run ds:ratchet`, then `cargo fmt --all --check && cargo test -p sy-app`). Each screen state the slice adds is in `SCREENS` in `app/scripts/a11y.mjs`. Screenshots exist at 390 × 844 and 1440 × 900 in graphite and stone, saved under `shots/built/synapse/undrawn/`. Each built screen passes the self-check of [rules.md](rules.md) section 12. The last column says what else shows the slice works.

| Slice (app spec) | Briefs that join it | Needs from Unicron | Also verify |
|---|---|---|---|
| 0 Decisions and the plan | Section 6.1's twelve rows, as proposed decisions. `docs/plan/17-{name}.md` gains the navigation of section 3 | — | The rows exist with anchors. The name ledger passes |
| 4 Desktop shell | [Y-01](#y-01-desktop-shell), [Y-04](#y-04-shell-notices-and-states) | SY-01, SY-02, SY-24, SY-25 | Keyboard walk of the sidebar and the rail. The status line's priority (a unit test: call > run > page fact). Screenshots at 1440, 1024 and 960. The macOS inset checked in the built app |
| 5 List + detail, proven on Checks | [Y-03](#y-03-panes-peeks-focus-and-cut-text), [Y-07](#y-07-checks-groups-severity-and-states), [Y-08](#y-08-fix-with-an-agent), [Y-09](#y-09-fixes-and-the-one-review-pattern), [Y-10](#y-10-check-tools) | SY-03, SY-04, SY-07, SY-11, SY-12, SY-15, SY-16, SY-18, SY-20 | A peek never moves the content under it (compare two screenshots). The cost check opens from all four entries and nothing starts before its primary. Unit tests for grouping by remedy and by check. A link to an issue still lands on it |
| 6 Phone chrome | [Y-02](#y-02-phone-chrome) | SY-06 | The You sheet and the Now sheet at 390 × 844. The strip's priority (unit test). Touch targets at least 44 px |
| 7 Overview | [Y-06](#y-06-overview-the-parts-not-drawn) | SY-22 | `nextSteps()` keeps its tests. The block shows one thing at a time (a call, then proposals, then decisions) |
| 8 Skills | [Y-11](#y-11-skills-domains-contract-document-load-set) | SY-08, SY-12 | The grouped list keeps today's order (unit test on the order function). The edit dialog saves one frontmatter key through the writer. The load set matches `simulate` |
| 9 Knowledge | [Y-12](#y-12-knowledge-folders-and-the-note-panel), [Y-13](#y-13-editing-a-file), [Y-14](#y-14-change-a-fact-everywhere) | SY-08, SY-14, SY-19. The editor skin (app) | The editor round trip in `spikes/editor-roundtrip` still passes. The merge keeps both sides in a test with a planted conflict. Tree keys (↑ ↓ → ←) |
| 10 Harnesses and Review | [Y-16](#y-16-harnesses-runs-checkers-and-gates) | SY-09 | A decision is recorded once per press. Trusting asks first, withdrawing does not |
| 11 Personas, Agents, Settings, Search | [Y-05](#y-05-search-and-the-command-menu), [Y-27](#y-27-personas-edit-add-focus), [Y-28](#y-28-agents-detail-connect-hosted), [Y-29](#y-29-settings-frame), [Y-30](#y-30-settings-workspace-and-rules), [Y-31](#y-31-settings-you), [Y-32](#y-32-settings-connections), [Y-33](#y-33-settings-this-device) | SY-10, SY-11, SY-13, SY-14 | Every old settings address lands (`personas`, `apps`, `workspaces`, `upkeep`, `costs`, and the older `general`, `security`, `setup`, `agents`). `controls.test.ts` and `prefs.test.ts` keep passing. Search's chips match the result counts |
| 12 Gestures and states | The swipe table of [Y-02](#y-02-phone-chrome). [Y-26](#y-26-ask-first-an-agents-call-waits) | SY-17 | No swipe approves, allows or starts a run (a pointer-event script tries each full swipe). Deny has focus when the layer opens. The countdown is read at 60, 30 and 10 seconds |
| 13a Projects (new) | [Y-17](#y-17-projects-list-and-project), [Y-18](#y-18-project-work-and-asks), [Y-19](#y-19-sessions-and-active-work), [Y-20](#y-20-timeline-connections-and-shared-context), [Y-21](#y-21-resume) | SY-07, SY-12, SY-14, SY-16, SY-23 | Each baton field's link lands on its row. An answer, a drop and an added item each show a diff before anything is written. `resume.test.ts` keeps passing. Resume never launches without its dialog |
| 13b History (new) | [Y-22](#y-22-history) | — | A unit test for the merge of the four lists by time. An override's link (`?override=`) lands on it |
| 13c Graph (new) | [Y-15](#y-15-graph) | SY-09, SY-19, SY-23 | `graph.test.ts` keeps passing. The list works by keyboard alone. The stage is flat and still under reduced motion. The no-WebGL state shows when WebGL is off |
| 13d Workspace flows (new) | [Y-23](#y-23-import-a-folder-as-a-new-workspace), [Y-24](#y-24-import-into-this-workspace), [Y-25](#y-25-new-workspace) | SY-09, SY-13, SY-14 | `imports.test.ts`, `merge.test.ts` and `create.test.ts` keep passing. A scan never starts without the cost check. "Import a folder" reaches both flows. A written import's scorecard shows where Health's tab showed it |
| 13e First run and blocked states (new) | [Y-35](#y-35-first-run-and-blocked-states) | SY-05 | The step shows once per device and never again after "Not now". Each blocked state has one action and takes focus |
| 13f Tray words (new, small) | [Y-34](#y-34-tray-and-notifications) | — | `cargo test -p sy-service` (the status and notices tests name the words) |

**Order and parallel work.** Slices 0, 4 and 5 are serial, as in the app spec, because they change the same few files. After slice 5: slices 7 to 11 and 13a to 13d can run on two or three agents at once, for example A = 7, 10, 13b. B = 8, 9, 13c. C = 11, 13a, 13d. Slices 6 and 12 need one owner for the shell. 13e and 13f are last.

**Hot files** (one owner at a time): `Shell.tsx`, `router.tsx`, `lib/settings.ts`, `mock/data.ts`, `scripts/a11y.mjs`, `.dsa/baseline.json`, and the files the app spec already lists. `ProjectsView.tsx` (1,571 lines) is split by section before slice 13a so two briefs never edit one file.

**What waits on Unicron.** Slices 4 and 5 cannot finish without SY-01 to SY-04. The rest of section 1 can arrive slice by slice. Until a part exists, the brief's screen is not built with a local look-alike. The gap is written in the slice's hand-off, as [apps-contract.md](apps-contract.md) section 2 says.
