---
title: Synapse — designs and build briefs for the areas Figma does not draw (2026-11)
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 26-synapse]
---

# Synapse — the areas Figma does not draw

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-13. Design only: no source code changed, nothing committed in `snds/synapse`, the Figma file was not touched. Every design here is a proposal for Sean to review beside the built screens._
_Read with: [app-synapse.md](app-synapse.md) (what Figma draws, the code today and the build plan), [apps-contract.md](apps-contract.md), [unicron-contract.md](unicron-contract.md) sections 5 and 6, [rules.md](rules.md), and the [decision record](../design-direction-2026-11.md) ("DR"). The sibling briefs are [app-warpcore-undrawn.md](app-warpcore-undrawn.md) and [app-vale-undrawn.md](app-vale-undrawn.md); where they already ask Unicron for the same part, this file points at their row._

## Summary

- **What this is.** Sean asked on 2026-11-13 that the parts of each app outside the Figma redesign be redesigned too. This file designs every such part of Synapse as a written brief. Build agents implement the briefs in code.
- **How much.** 96 areas found in the code (section 2). They are grouped into 35 briefs, Y-01 to Y-35 (section 4).
- **The navigation in three lines.**
  1. Desktop sidebar, three groups: **Workspace** (Overview, Skills, Knowledge, Harnesses, Checks, Personas, as drawn), **Work** (Projects, History, new), **Agents** (as drawn). Settings at the foot. Phone keeps the four drawn tabs; Overview is the hub that pushes Checks, Projects and History, and the profile button opens a sheet for Personas, Agents and Settings.
  2. Places with no nav item: Search (its own destination), the workspace flows (Import a folder, New workspace) and first run. No nav item shows active there.
  3. Everything else is a view of a section (chips in the page head: Knowledge has List, Folders, Graph; Checks has Checks, Fixes, Tools; Harnesses has Harnesses, Runs, Checkers, Gates), a pushed screen, a sheet or a dialog. Desktop: list + detail, dialogs, peeks. Phone: pushed screens and sheets.
- **Only real data.** Each brief names the fields the code has. Where a better design wants data the engine does not have, the brief shows what is true today, and the wish is in section 6.3.
- **Nothing is dropped.** Every control the app has today stays reachable. Section 2 maps each one to its brief. Two things are proposed for removal because they do nothing today (the Plugins placeholder section, the disabled Lock menu item); both are questions for Sean, and both stay until he answers.

## 1. Unicron needs

_Read first by the next Unicron build round. Each row is something these designs need that sections 5.1 and 5.1a of the [Unicron contract](unicron-contract.md) do not list. "Core" means more than Synapse would use it. "App" means Synapse builds it in its own layer from Unicron parts. Where Warpcore (N-xx) or Vale (Uxx) already asked for the same part, the row says so, so one build can serve all three._

### 1.1 Shell

| # | What | Screens that need it | Core or app |
|---|---|---|---|
| SY-01 | **Status line items with a tone.** `AppFrameStatusLine` takes up to two items on the right. An item has: a 8 px square mark, text, `tone` neutral / live / needs-you / critical, an optional countdown text, an optional segmented `progress`, and one text `action`. An item can also be a button as a whole. Extends Vale U6 with the `needs-you` tone, the countdown and the second item. | Every desktop screen: an agent's call waits ([Y-26](#y-26-ask-first-an-agents-call-waits)), a run is going ([Y-08](#y-08-fix-with-an-agent)), "Checked 15:37" re-checks when pressed ([Y-01](#y-01-desktop-shell)) | Core (shell) |
| SY-02 | **Sidebar: rail marks, collapse control, drawer, window-button inset.** Extends 5.1a "Sidebar frame, switcher, collapse". (a) `RailItem` takes a square `mark` with a count and a tone (neutral, needs-you); the count joins the accessible name. (b) `AppFrameSidebar` has a foot slot for a collapse / expand control and a top `actions` slot beside the lockup (the search button). (c) At medium width the open sidebar lays over the content as a drawer and never pushes it. (d) `leadingInset`: on macOS, with the app's own title bar, the lockup starts after the window buttons; in the rail the mark sits under them. | [Y-01](#y-01-desktop-shell); answers `f-sidebar-collapse` and open question 7 of the app spec | Core (shell) |
| SY-03 | **List + detail frame: `peek` and `focus`.** (a) `peek`: a non-modal sheet on the right, at the detail column's width, with no scrim and no layout shift. It shows a detail from another section and carries an "Open in …" link. (b) `focus`: the list column hides, the detail becomes a reading column (720 px) plus a side panel slot (312 px). Both keep the selection in the address. Needs `SheetContent` to allow `modal={false}` with no scrim on desktop. | [Y-03](#y-03-panes-peeks-focus-and-cut-text) and every section; answers `f-panel-overlay`, `f-open-in-place`, `f-library-panel` | Core (shell) |
| SY-04 | **`PageHead` sizes and slots.** `size` lg (display-compact, the drawn page head), md (title 32/36, the drawn detail head), sm (subtitle; Warpcore N-08). An `actions` slot on the title line for Filter Chips and up to two buttons (Vale U3a). A `status` slot for one `Badge` after the title. | Every detail head; the view chips on Knowledge, Checks and Harnesses | Core |
| SY-05 | **Focus frame.** Same as Vale U5 (`AppFrameFocus`): no sidebar, no tab bar, lockup top left, one column up to 480 px, a step folio, one primary action. | First run and blocked states ([Y-35](#y-35-first-run-and-blocked-states)) | Core |
| SY-06 | **Phone detail bottom row, with a labelled button.** Vale U4 (`AppFrameBottomRow` for pushed screens: neutral Float Buttons at the start, one primary at the end). Plus `FloatButton extended`: the icon and a visible mono caps label, 48 px tall, hugging its text. Used when one tap approves or spends. | Review on a phone, Allow once, Start a run ([Y-09](#y-09-fixes-and-the-one-review-pattern), [Y-26](#y-26-ask-first-an-agents-call-waits)); answers risk 11 of the app spec | Core (shell) |

### 1.2 Rows, lists and forms

| # | What | Screens that need it | Core or app |
|---|---|---|---|
| SY-07 | **`ListRow` slots.** (a) `leading`: a 20 px icon, a `Checkbox`, a radio, or an 8 px swatch square (Vale U7). (b) `action`: one small secondary Button at the trailing end that does not trigger the row; hidden under 600 px, where the action lives in the swipe and the overflow menu. (c) `detail`: one more line under the meta (Warpcore N-15). (d) `status` may hold a `Badge` with a tone. (e) `disabled`. | Checks groups, Fixes, Tools, Projects, History, Import findings; answers `f-health-row` and `f-severity-icon` | Core |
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
| SY-15 | **`DiffBlock` for more than one file.** Per file: a header with the path, `+n −n`, a state `Badge` (NEW, CHANGED, REMOVED) and a fold. "Show n more lines" past 80 lines. A copy action. A `wrap` option. | Every review ([Y-09](#y-09-fixes-and-the-one-review-pattern)); answers `f-copy-output` | Core |
| SY-16 | **`CodeBlock` with copy.** Mono text on `surface-raised` with a hairline, its own scroll, focusable, an optional overline label, a copy action that shows "Copied" for 2 s. Same part as Warpcore N-09's code block. | Run output, an agent's call arguments, the resume prompt, commands to copy, installer previews | Core |
| SY-17 | **`AgentPrompt` in the needs-you look, with a countdown.** Same as Warpcore N-03. Synapse's use: Deny is the safe answer and the solid button; Allow once is `needs-you-text`. | [Y-26](#y-26-ask-first-an-agents-call-waits) | Core |
| SY-18 | **Adaptive overlays and the confirm preset.** Same as Vale U1 and U2, Warpcore N-16: one part that is a dialog or menu from 600 px and a sheet below. | Every confirmation, menu and picker | Core |
| SY-19 | **Popover with a header.** `PopoverHeader`: an overline title and a close button. The popover keeps a minimum and maximum width and closes on a click outside. | The note panel's flyouts, Graph filters and legend ([Y-12](#y-12-knowledge-folders-and-the-note-panel), [Y-15](#y-15-graph)) | Core |
| SY-20 | **Cut text shows in full.** Extend `TruncatedText` (5.1a): `lines` (a clamp of 2 or 3), a card with a minimum and maximum width so text wraps, opened at the pointer's spot and staying put, and opened from the element on keyboard focus. Text aligns to the start of the line. | Everywhere text is cut; answers `f-hovercard` | Core |
| SY-21 | **Shared with the siblings, no change asked.** Toast action that can take focus (Warpcore N-14) and toasts clear of the chrome (Vale U21). `Banner size="compact"` (Vale U10). `EmptyState tone="critical"` (Vale U19). Match highlight (Warpcore N-10). Segmented `Progress` tones (Warpcore N-13). Dialog sizes 480 / 640 / 960 (Vale U29). | Throughout | Core |
| SY-22 | **`Metric` as a link.** `href` or `onPress`: the whole metric is one target with a focus ring. | Overview metrics open their section ([Y-06](#y-06-overview-the-parts-not-drawn)) | Core |

### 1.4 Tokens, knobs and icons

| # | What | Screens that need it | Core or app |
|---|---|---|---|
| SY-23 | **Categorical swatches.** Same as Vale U23 (`swatch/01` to `swatch/12`, for marks only). Synapse maps its five persona colours, the graph's node types and the graph's edge kinds onto them. | Personas, Projects groups, Graph | Core tokens; the mapping is app |
| SY-24 | **Width knobs.** Tier-3 knobs for the widths no source gives: sidebar 204, rail 56, list column 432, detail column 648, reading column 720, side panel 312, settings section list 240, dialogs 480 / 640 / 960. | Shell | Core (shell) |
| SY-25 | **Icons.** Confirm these Carbon names are in the curated set, or map them: `roadmap`, `recently-viewed`, `folder`, `folder--open`, `tree-view`, `chart--network`, `list`, `maximize`, `minimize`, `side-panel--close`, `side-panel--open`, `copy`, `link`, `launch`, `play`, `stop`, `renew`, `filter`, `legend`, `pin`, `undo`, `time`, `locked`, `download`, `document--import`, `trash-can`, `terminal`, `cloud`, `tools`, `rule`, `task--approved`, `misuse--outline`, `warning--alt`, `warning--diamond`, `information--square`, `information`, `checkmark--filled`, `in-progress`, `circle-dash`, `connect`, `unlink`, `user--avatar`, `laptop`, `notification`, `earth`, `color-palette`, `keyboard`. | Throughout | Core |

### 1.5 Built in Synapse's own layer

| Piece | Built from | Briefs |
|---|---|---|
| Graph stage (three.js) and its legend marks | Colours read from the theme's CSS variables and the swatches (SY-23); `FloatButton`, `Popover` (SY-19), `Table` (SY-09) for the list | [Y-15](#y-15-graph) |
| Editor skin (CodeMirror live preview) | The type roles: body text in `type-body`, headings in `type-title` and `type-subtitle`, frontmatter in `type-code-inline` on `surface-raised`, links in `primary-text` | [Y-13](#y-13-editing-a-file) |
| Merge chooser (mine, the disk's, both) | Two `DiffBlock`s and a `RadioGroup` (SY-14) per place | [Y-13](#y-13-editing-a-file) |
| Severity marks (five shapes) | Carbon icons through `Icon`; the word in a tooltip and for screen readers | [Y-07](#y-07-checks-groups-severity-and-states) |
| Scope menu ("where this applies") | `DropdownMenu` in the `meta` slot of SY-10 | [Y-29](#y-29-settings-frame) |
| Tray icon and menu, system notifications | Native (Rust). Words and order only; no Unicron part | [Y-34](#y-34-tray-and-notifications) |

No new color token is asked for. Severity uses `critical/*`, the existing warning ramp and neutral text; live status uses `secondary/live`; everything that waits on the person uses needs-you.

