---
title: Synapse — designs and build briefs for the areas Figma does not draw (2026-11)
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 26-synapse]
---

# Synapse — the areas Figma does not draw

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-13. Revised the same day by Claude Opus 5.5 · Claude Code (cloud) against the cross-app decisions, contract 5.1b and two critics plus the cross-app critic (section 8). Design only: no source code changed, nothing committed in `snds/synapse`, the Figma file was not touched. Every design here is a proposal for Sean to review beside the built screens._
_Read with, in this order: [cross-app-decisions.md](cross-app-decisions.md) (binding: where this file and it differ, it wins), [unicron-contract.md](unicron-contract.md) sections 5, 5.1b and 6 (the parts, by their 5.1b numbers, written `#n` below), [app-synapse.md](app-synapse.md) (what Figma draws, the code today and the build plan), [apps-contract.md](apps-contract.md), [rules.md](rules.md) and the [decision record](../design-direction-2026-11.md) ("DR"). The sibling briefs are [app-warpcore-undrawn.md](app-warpcore-undrawn.md), [app-vale-undrawn.md](app-vale-undrawn.md) and [app-lockdown-undrawn.md](app-lockdown-undrawn.md); a reference to one of them carries its app's name ("Warpcore NA6")._

## Summary

- **What this is.** Sean asked on 2026-11-13 that the parts of each app outside the Figma redesign be redesigned too. This file designs every such part of Synapse as a written brief. Build agents implement the briefs in code.
- **How much.** 130 areas found in the code (section 2), grouped into 35 briefs, Y-01 to Y-35 (section 4).
- **The navigation in three lines.**
  1. Desktop sidebar: a Search item, then three groups: **Workspace** (Overview, Skills, Knowledge, Harnesses, Checks, Personas, as drawn), **Work** (Projects, History, new) and **Agents** (as drawn). Settings at the foot. The phone keeps the four drawn tabs. Overview is the hub that pushes Checks, Projects and History. The phone's top-right button pushes Settings, whose first group, "You", holds the persona in focus, Personas and Agents.
  2. Places with no nav item: Imports, Import into this workspace, New workspace and first run. No nav item shows active there.
  3. Everything else is a view of a section (a row of tabs under the page head: Knowledge has List, Folders, Graph; Checks has Checks, Fixes, Tools; Harnesses has Harnesses, Runs, Checkers, Gates), a pushed screen, a sheet or a dialog. Desktop: list + detail, dialogs, peeks. Phone: pushed screens and sheets.
- **One answer across the four apps.** Messages, needs-you, search, switching, Settings, errors, words and numbers follow [cross-app-decisions.md](cross-app-decisions.md). Section 8 lists each change.
- **Only real data.** Each brief names the fields the code has. Where a better design wants data the engine does not have, the brief shows what is true today, and the wish is in section 6.3.
- **Nothing is dropped.** Every control the app has today stays reachable. Section 2 maps each one to its brief. Two things that do nothing today are proposed for removal: the Plugins placeholder section and the disabled Lock line in the tray. Both stay in the build until Sean answers (section 6.2).

## 1. Unicron needs

_Read first by the next Unicron round. Each row is a part these briefs use beyond what contract 5.1 and 5.1a give as is. "Was" is the id the first draft used; 5.1b's Source column cites it._

### 1.1 From the round-2 list (contract 5.1b)

| 5.1b | Part | What Synapse uses | Briefs | Was |
|---|---|---|---|---|
| #1 | `AppFrameFocus` | The 432 px column, the App Lockup at the top of the column, one primary. No folio while first run has one step. | Y-35 | SY-05 |
| #2 | `AppFrameBottomRow` detail variant | Two Float Buttons at most: a neutral one at the start, the primary at the end. No tab bar. | 4.0, Y-07, Y-09, Y-12, Y-17, Y-27 | SY-06 |
| #3 | `FloatButton extended` | A visible word on a phone for APPROVE, REJECT, FIX, DRAFT, REVIEW, RESUME, RUN, CONNECT | Y-07, Y-09, Y-10, Y-17, Y-28 | SY-06 |
| #4 | `StatusItem` in `AppFrameStatusLine` | Tones neutral and live only. A text action ("Check again", "Stop"), segmented progress, the whole item as a button. Crumbs as links, one Badge (SAMPLE), the back slot at medium width. | Y-01, Y-04, Y-08 | SY-01 |
| #5 | `Accessory` | `progress` for a run on the phone | Y-02, Y-08 | — |
| #6 | `PageHead` | `size` lg, md, sm. `actions` (Check again on Checks, Add and Import buttons). A status Badge (READ-ONLY, ACTIVE). `switcher`: the whole head is the workspace button on phone tab roots. `meta`. | Y-01, Y-02, Y-07, Y-11, Y-12, Y-27 | SY-04 |
| #7 | One `mark` API | Rail counts (needs-you tone for what waits on the person), the square update mark on the Settings item and rail item, issue counts in the folder tree | Y-01, Y-12 | SY-02 (a) |
| #8 | `NavItem` | `level` and `expanded` (folder tree, step lists), `description` (a disabled menu row's reason), `disabled`, `swatch` (the persona colour menu) | Y-01, Y-12, Y-27 | SY-08 |
| #9 | `AppFrameSidebar` | The footer control slot (collapse), the drawer at medium width, `leadingInset` for the macOS window buttons | Y-01 | SY-02 |
| #10 | List + detail | `peek` (non-modal, no scrim, "Open in …"), `focus` with the side panel | Y-03, Y-11, Y-12 | SY-03 |
| #11 | Short-screen chrome | Inherited as the shell builds it. Synapse adds nothing. | 4.0 | — |
| #12 | `TabBar` `onReselect` | A second tap on the active tab | Y-02 | — |
| #13 | `SettingsFrame` | The whole of Settings | Y-29 to Y-33 | — |
| #14 | Width knobs | Sidebar 204, rail 56, list 432, detail 648, reading 720, side panel 312, settings list 204 | 4.0 | SY-24 |
| #15 | Dialog sizes | `question` 480, `review` 560, `form` 640, `viewer` 960, `full`. Synapse uses no other size. | 4.0 | SY-21 |
| #16 | `AdaptiveDialog`, `AdaptiveMenu`, `AdaptivePopover` | Every layer | 4.0 | SY-18 |
| #17 | `ConfirmDialog` | Every confirmation: focus on Cancel, the yes repeats the verb | 4.0 | SY-18 |
| #18 | `PopoverHeader` | The note's flyouts, the graph's legend and filters | Y-12, Y-15 | SY-19 |
| #19 | `Toaster` | Bottom left of the content, three at most, Undo can take focus | Y-04 | SY-21 |
| #20 | `TruncatedText` | `lines` (row titles clamp at two), the middle cut for paths | Y-03 | SY-20 |
| #21 | `ListRow` | `leading` (severity mark, state icon, Checkbox, StatusOrb), a status Badge, a `detail` line, a trailing `action`, `disabled`, the overflow button | Y-06 to Y-28 | SY-07 |
| #22 | `FieldRow`, `ToggleRow` | `description`, a control in the value slot, `action` as any trigger, the `meta` slot (the scope menu), a Badge after the value, Kbd in the label (the keys list) | Y-05, Y-29 to Y-33 | SY-10 |
| #23 | `RadioGroup`, `RadioRow` | Preferences source, merge choices, Resume's destination, persona in focus, fix-back owner, persona publishing | Y-04, Y-13, Y-21, Y-23, Y-27, Y-29 | SY-14 |
| #25 | `FilterChipGroup` | `scroll`, chip `count`, a trailing action (the severity filter) | Y-05, Y-07, Y-11, Y-22 | SY-21 |
| #26 | `SectionHeader` `collapsible` | One summary line while shut: project sections, domains, import steps, disclosures | Y-11, Y-17, Y-23, Y-24, Y-29 | SY-12 |
| #27 | `Banner size="compact"` | Warnings inside a detail or a dialog | Y-08, Y-09, Y-13, Y-18 | SY-21 |
| #28 | `EmptyState tone="critical"` | A failed read with nothing to show, the blocked states | 4.0, Y-35 | SY-21 |
| #29 | Segmented `Progress` | Live tone for runs and scan passes | Y-08, Y-23 | SY-21 |
| #31 | `Table` | The graph list, built-in checks, the scorecard, rules, access activity | Y-15, Y-16, Y-23, Y-32 | SY-09 |
| #32 | `Steps` | Import and New workspace; one folio line on a phone | Y-23, Y-25 | SY-13 |
| #37 | Disabled with a visible reason | Every control that waits on a service method or a signed app | 4.0 | SY-11 |
| #38 | `Metric`, `LogRow` as links | Overview | Y-06 | SY-22 |
| #40 | `NeedsYou` | The `// +n` suffix; one solid and one text action | Y-04, Y-06 | — |
| #42 | `CodeBlock` | Run output, call arguments, commands to copy, installer output | Y-08, Y-10, Y-18, Y-26, Y-32 | SY-16 |
| #43 | `DiffBlock` | Many files: ADDED, MODIFIED, DELETED, RENAMED, `+n −n`, fold, show more, copy, wrap, the neutral wash for added lines | Y-09, Y-13, Y-14, Y-28, Y-30 | SY-15 |
| #44 | `AgentPrompt` | Deny marked `safe`: solid and focused. Allow once as text. The countdown. | Y-26 | SY-17 |
| #45 | `Highlight` | Matched words in Search | Y-05 | SY-21 |
| #55 | `swatch-01` to `swatch-12` | Persona colours, the graph's node types and edge kinds. The mapping is app-level. | Y-15, Y-17, Y-27 | SY-23 |
| #57 | Curated icons | `roadmap`, `recently-viewed`, `folder`, `folder--open`, `chart--network`, `list`, `maximize`, `minimize`, `side-panel--close`, `side-panel--open`, `copy`, `link`, `launch`, `play`, `stop`, `filter`, `legend`, `undo`, `time`, `locked`, `document--import`, `trash-can`, `terminal`, `tools`, `rule`, `task--approved`, `misuse--outline`, `warning--alt`, `warning--diamond`, `information--square`, `information`, `checkmark--filled`, `in-progress`, `circle-dash`, `help`, `bot`, `flow`, `document`, `user--avatar`, `search`, `settings` | throughout | SY-25 |

Used as 5.1 and 5.1a give them: `SearchField`, `TextField`, `Select`, `Checkbox`, `Switch`, `Badge` tones, `Chip`, `Kbd`, `Skeleton`, `Spinner`, `Tabs` (line variant), `ToggleGroup`, `SheetHeader`, `Popover`, `DropdownMenu`, `Command`, `Tooltip`, `TopBar`, `InitialTile`, `StatusOrb`, `UpdateStatusRow`, `AutoCheckSwitch`.

**Dropped from the first draft:** the actions slot beside the lockup (Search is a Nav Item); a search field in the TopBar title and a meta line under it (a phone's save state is a meta line at the top of the content); a state word in a Nav Item's count slot; a sort on Table headers (the graph list does not sort today); a Button with a count mark (a severity filter shows as a removable Chip; the graph's filter button carries its count in its label); swatch radios (the persona colour is a menu of Nav Items with `swatch`); a sticky collapsed head for long notes on desktop.

### 1.2 New asks (not in 5.1b)

| # | Ask | Briefs | Why |
|---|---|---|---|
| SNA1 | `FloatButton` takes #7's `mark`: the square update mark on the phone's top-right button. Same ask as Warpcore NA1 and Vale NA3. | Y-02 | Decisions §3 puts the mark on this button; #7 does not list it |
| SNA2 | `Table`: a selected row (`primary-soft` and the 2 px edge, `aria-selected`) and a header row that stays in view inside the table's own scroll | Y-15 | Today's graph list has both; #31 has neither |
| SNA3 | `TruncatedText`: the full text opens at the pointer's spot and stays put, wraps between a minimum and a maximum width, and aligns to the start of the line; from the element on keyboard focus | Y-03 | Sean's `f-hovercard`; #20 adds only `lines` and the middle cut |
| SNA4 | List + detail shrink order as frame behavior: when the content is narrower than list minimum + gap + detail minimum (320 + 24 + 480 = 824 px), the sidebar shows as its rail first; narrower still, the detail is pushed as at medium | 4.0 | #10 and #14 give widths, not an order; apps write no shell media queries |
| SNA5 | Dialog sizes cap at the viewport minus 48 px; below a size's width the dialog uses `full` | 4.0 | #15 names the sizes only. A `viewer` dialog at medium width would overflow. |
| SNA6 | `NavSection` as a tree: `role="tree"`, ↑ ↓ move, → opens, ← closes or goes to the parent, Enter opens | Y-12 | #8 gives the look (`level`, `expanded`), not the keys |
| SNA7 | `Accessory`: the text area is one button and `action` a sibling button. Same ask as Warpcore NA6 and Vale NA5. | Y-02 | A button inside a button is invalid |
| SNA8 | `Toaster` on a phone takes the status-strip slot above the bottom row. Same ask as Warpcore NA7 and Vale NA6. | Y-04 | Two bars at the bottom at most (rules 5.4) |
| SNA9 | `StatusItem` and `Accessory`: the countdown and progress text are `aria-hidden`; an `announce` string goes to one visually hidden polite region | Y-04, Y-08, Y-26 | A live region reads every tick and every file |

### 1.3 Built in Synapse's own layer

| Piece | Built from | Briefs |
|---|---|---|
| Graph stage (three.js) and its legend marks | Colours read from the theme's CSS variables and the swatches (#55). `FloatButton`, `Popover` with `PopoverHeader` (#18), `Table` (#31) for the list | [Y-15](#y-15-graph) |
| Editor skin (CodeMirror live preview) | Body text in `type-response` (as the drawn note), headings in `type-title` and `type-subtitle`, frontmatter in `type-code-inline` on `surface-raised`, links in `primary-text` | [Y-13](#y-13-editing-a-file) |
| Merge chooser (mine, the disk's, both) | Two `DiffBlock`s (#43) and a `RadioGroup` (#23) per place | [Y-13](#y-13-editing-a-file) |
| Severity marks (five shapes) | Carbon icons through `Icon`. The word in a tooltip and for screen readers | [Y-07](#y-07-checks-groups-severity-and-states) |
| Scope menu ("where this applies") | `DropdownMenu` in the `meta` slot of #22 | [Y-29](#y-29-settings-frame) |
| Tray icon and menu, system notifications | Native (Rust). Words and order only. No Unicron part | [Y-34](#y-34-tray-and-notifications) |

No new color token is asked for. Severity uses `critical/*`, the existing warning ramp and neutral text. The live color marks only an agent or a run at work. Everything that waits on the person uses needs-you: the block, the phone strip and nav counts.

## 2. Inventory

Every area the Figma page does not draw, found by walking the code in `/home/user/synapse/app/src` (and the tray in `crates/sy-service`). "Today" is the file that holds it now. Paths are under `app/src/` unless they start with `crates/`. The last group lists the states of drawn screens that Figma leaves out.

**Three facts from the code that shape every brief.**

1. **The app has one workspace today.** In the Tauri app, `useWorkspaces` returns only the open workspace. Opening another workspace, saving a persona, adding an account and the upkeep schedule are not service methods yet (`workspace_open`, `persona_save`, `account_add`, `upkeep_set` are not on the window's allowlist). The code shows those controls disabled with a reason ("comes with Stage 4"). In a browser on sample data they all work in memory. The briefs design the full flow and keep that rule: a control the service cannot serve is shown disabled with its reason as a visible line (#37), never hidden behind a click that fails.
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
| How do I bring more in, or change how it works? | The **workspace menu** (Imports, Add a workspace…) and **Settings** |

### 3.2 Every place and how it shows

| Place | Desktop (expanded) | Medium | Phone | Address |
|---|---|---|---|---|
| Search | Sidebar: the "Search" item above the groups, `/` in its count slot. The `/` key. ⌘K's last row | The first rail item | The search button, bottom left | `/search?q=&kind=` (new) |
| Overview | Sidebar, group Workspace | Rail | Tab 1 | `/` |
| Skills | Sidebar, with count | Rail | Tab 2 | `/skills?skill=`. The document in focus: `/skill?path=` |
| Knowledge | Sidebar, with count. Views: List, Folders, Graph | Rail | Tab 3. The same views | `/library?file=&item=&view=` (`view=folders` is new). Graph: `/graph?node=&view=&flat=&height=` |
| Harnesses | Sidebar, with count. Views: Harnesses, Runs, Checkers, Gates | Rail | Tab 4. The same views | `/harnesses?harness=&run=&tab=` |
| Checks | Sidebar, with count. Views: Checks, Fixes, Tools | Rail | Pushed from Overview (as drawn) | `/health?issue=&severity=&tab=&fix=&run=` (the address keeps its name so old links work) |
| Personas | Sidebar, with count | Rail | Settings › You, then pushed | `/personas?persona=` (new. `/settings?section=personas` lands here) |
| Projects | Sidebar, group **Work**, with count | Rail | Pushed from Overview's Projects section | `/projects?project=&item=&resume=` |
| History | Sidebar, group **Work** | Rail | Pushed from Overview's Activity section | `/history?override=&kind=` (`kind` is new) |
| Agents | Sidebar group, one item per agent app found | Rail: one item for the group | Settings › You, then pushed | `/agents?app=` (new. `/apps`, `/settings?section=apps` and `?section=agents` land here) |
| Settings | Sidebar foot | Rail foot | The top-right button | `/settings?section=&tab=` |
| Imports | The workspace menu's "Imports" row | The page head's workspace popover, same row | The workspace sheet, same row | `/import?id=&finding=&filter=` |
| Import a folder, New workspace | The workspace menu's last row, "Add a workspace…" | The same, in the popover | The same, in the sheet. Quick create | `/import` (the first step), `/merge`, `/create` |
| Review of one proposal | Harnesses › Review (drawn) for a harness change. Checks › Fixes for a fix | The same | Pushed | `/health?tab=fixes&fix=` |
| First run | A full screen outside the shell | The same | The same | `/welcome` (new) |

**Active state.** A place under a section keeps that section's item active (Graph keeps Knowledge active. Fixes keeps Checks active). Search's own item is `current` on Search; on a phone the search button is `current` and no tab is active. Imports, Import into this workspace, New workspace and first run are under no section, so no item shows active there.

**The sidebar, top to bottom (expanded).**

1. App Lockup.
2. Workspace switcher (as drawn). The chevron opens the workspace menu.
3. "New skill" (as drawn). It shows only when creating a skill is real (app spec, gap 6).
4. Nav Item "Search", with `/` in its count slot.
5. Group **Workspace**: Overview, Skills, Knowledge, Harnesses, Checks, Personas.
6. Group **Work**: Projects, History.
7. Group **Agents**: one item per agent app found on this device.
8. Foot: Settings, and the collapse control.

### 3.3 What kind of layer each thing is

| Thing | Desktop and medium | Phone |
|---|---|---|
| A view of a section (Folders, Graph, Fixes, Tools, Runs, Checkers, Gates) | A `Tabs` row (line variant, the Top Tab look) under the page head, inside the list column; across the content where there is no list column (Graph) | The same row under the page head (question 2 in section 6.2) |
| An item of the section you are in | The detail column (expanded). A pushed screen (medium) | A pushed screen |
| An item of another section (a check opened from Overview, a run opened from a project) | A **peek**: a sheet over the right side, with "Open in …" | A pushed screen |
| Reading or editing at length (a note, a skill's document) | **Focus**: the list hides. Reading column and a side panel | A pushed screen. The panel's parts are one sheet |
| A short form (add a work item, a persona, an account) | `Dialog` size `form` (640) | A pushed full screen with `close` and a primary `checkmark` |
| A long flow (Import, New workspace) | A page with a step list beside the step | Pushed screens, one step each |
| A review before something is written (a fix, a merge, an installer, a fact change) | The review layout in the detail column, a peek, or a `viewer` dialog (960) ([Y-09](#y-09-fixes-and-the-one-review-pattern)) | A pushed screen with REJECT and APPROVE in words |
| A confirmation | `ConfirmDialog`, size `question` (480), focus on Cancel | Sheet |
| A menu (workspace, overflow, scope, filters) | Dropdown menu or popover | Sheet of Nav Items |
| An agent's call that waits | A `review` dialog (560) from the needs-you block | Sheet from the status strip |
| A settings section | The content beside the section list | A pushed screen from Settings |

Messages have their own five channels (4.0, "Messages").

### 3.4 The open "where does it go" questions, answered

The numbers are the open questions in [app-synapse.md](app-synapse.md), "Risks and open questions". Rows marked "decisions" are settled for all four apps by [cross-app-decisions.md](cross-app-decisions.md).

| Question | Answer |
|---|---|
| 1. The places not drawn | All stay. **Projects** and **History** get a second sidebar group, Work. **Graph** becomes a view of Knowledge, beside List and Folders (the graph has always been "one view among many", D84). **The Library's tree** is the Folders view. **Its editor** is the note itself. **Health's tabs**: Fixes and Tools become views of Checks. Scorecards move to Imports. **Imports, Merge and Create** hang off the workspace menu. "Import a folder" asks first where the folder goes. **The Approvals sheet** becomes a dialog opened from the needs-you block. |
| 2. A phone target | Unchanged from the app spec: the phone layouts are built and tested in a browser at 390 × 844 (and 844 × 390). Whether the Tauri window's minimum drops below 960 px is question 9 in section 6.2. |
| 3. Severity | The row's leading slot holds the severity mark: one of five shapes, with the word in a tooltip and for screen readers (`f-severity-icon`). The drawn short ID takes that slot when the engine has IDs ([Y-07](#y-07-checks-groups-severity-and-states)). |
| 4. Search, or the palette | Decisions §6: both. **Search** is a page with chips by kind; its desktop way in is a "Search" Nav Item. **⌘K** means "do or go by name"; its last row hands the words to Search ([Y-05](#y-05-search-and-the-command-menu)). |
| 5. Settings' scope | Decisions §5: `SettingsFrame`. On desktop the drawn screen becomes the first section, "Workspace", in one column. On a phone the drawn rows lead the Settings screen ([Y-29](#y-29-settings-frame)). |
| 6. Standing pane, or panels that overlay | Both, by one rule. A pane that is part of the page stands (list + detail). A panel that opens on demand lays over the content and never pushes it (peek, drawer, flyouts) ([Y-03](#y-03-panes-peeks-focus-and-cut-text)). Question 1 in section 6.2. |
| 7. macOS window buttons | In the open sidebar the lockup starts after the window buttons, on the same row. In the rail the mark sits under them ([Y-01](#y-01-desktop-shell)). |
| 11. Icon-only approvals on a phone | Decisions §10: a Float Button that shows its word (#3), even where a frame draws an icon (question for Sean). |
| 12. A full swipe that spends money | A full swipe on "Agent" opens the cost check and stops there. Nothing that spends runs from a swipe ([Y-02](#y-02-phone-chrome), [Y-08](#y-08-fix-with-an-agent)). |
| The phone's top-right button | Decisions §8: it pushes Settings, whose first group "You" holds the persona in focus, Personas and Agents ([Y-29](#y-29-settings-frame)). |
| The phone workspace switcher | Decisions §7: the whole page head on a tab root, with the chevron after the overline; the collapsed small title too. A sideways swipe on it steps through workspaces (DR §6). At medium width the page head opens a popover ([Y-02](#y-02-phone-chrome)). |
| The status strip's sheet | Two sections: Waiting on you, and Running ([Y-02](#y-02-phone-chrome)). |
| The desktop workspace dropdown | The drawn sheet's rows as a menu, then Imports, Manage workspaces and, last, "Add a workspace…" ([Y-01](#y-01-desktop-shell)). |
| Overflow menus on details | Copy link, Open in …, and the item's own secondary actions. Never the only path to a primary action. |

### 3.5 Steps to reach each place

Counted from the Overview. A step is one press.

| Place | Desktop | Phone |
|---|---|---|
| Any sidebar section | 1 | Skills, Knowledge, Harnesses: 1 (tab). Checks, Projects, History: 2 (Overview section, "All") |
| A view of a section (Graph, Fixes, Runs …) | 2 | 2 to 3 |
| Settings | 1 | 1 (the top-right button) |
| Personas, Agents | 1 | 2 (top-right button, then the row) |
| A settings section | 2 | 2 |
| Search | 1 (the item, `/` or ⌘K) | 1 |
| Imports | 2 (switcher, Imports) | 2 (page head, Imports) |
| Import a folder, New workspace | 3 (switcher, Add a workspace…, row) | 2 (long-press create, row) |
| A fix to review | 1 (the needs-you block's action) | 1 (the strip's action) |
| An agent's call to answer | 1 (the block's action) | 1 (the strip's action) |
| A project's work or asks | 2 | 3 |
| Resume a project | 3 (Projects, project, Resume). ⌘K then ⌘↵: 2 | 4 |
| A skill's document, a note's outline | 3 | 3 |

## 4. Briefs

One brief per area or flow. Each is written so two builders would build the same screen. Component names are the code exports of [unicron-contract.md](unicron-contract.md) section 5; `#n` is a row of its 5.1b table.

### 4.0 Conventions for every brief

These hold in every brief below, so the briefs do not repeat them.

**Layout**

- **Widths.** Compact is under 600 px (the phone chrome). Medium is 600 to 1023 px. Expanded is 1024 px and up. All come from `useViewport`. App code writes no shell media queries. Short screens (a phone on its side) use the shell's short-screen chrome (#11): a vertical tab bar and the bottom row as a trailing column. Synapse adds nothing to it.
- **The desktop page.** At 1440 px: sidebar x 48 to 252, content x 276 to 1392. The status line is the content's first row: breadcrumb left, status right, a hairline under it at y 63. Then the needs-you block where one shows (Y-04), then the page head (`PageHead` lg: overline, title in display-compact, count). Content is flush left and never wider than 1116 px.
- **List + detail.** List column 432 px, a vertical hairline, detail column 648 px. In a narrower window the detail gives up width first, down to 480 px, then the list, down to 320 px. Below that (content under 824 px) the sidebar shows as its rail, then the detail is pushed as at medium (SNA4). The app's default window (1320 px) leaves 996 px of content with the full sidebar, so both columns show there. The detail starts with `PageHead` md (overline, title in the title role), then `FieldRow`s, then `SectionHeader`s with their rows, then the action row: primary first, then secondary, as drawn.
- **Nothing chosen.** The detail column shows `EmptyState`: the section as overline (`SKILLS`), "Nothing open.", "Pick a {skill} to see it here." The first row is chosen by itself only where the list puts what needs the person first: Checks (Ready to review first), Fixes (Waiting first), Knowledge's List view (Needs a fix first) and Harnesses (Proposed first). Everywhere else nothing is chosen until a press.
- **Views.** A section with views shows them as `Tabs` (line variant, the Top Tab look, real tab semantics) right under the page head, above any filter chips, inside the list column (across the content where there is no list column). The view is in the address (`view` or `tab`) and remembered.
- **Medium.** The sidebar is its rail. List and detail are pushed screens: the list first, the detail after a press, with a back button (`arrow--left`) in the status line's leading slot; crumbs stay links. Peeks become pushed screens. Dialogs stay dialogs, capped at the viewport less 48 px (SNA5).
- **Spacing.** Sections 32 px apart. A section header to its first row 12. Rows touch, separated by their rules. An action row 24 below its content. Stacked Field Rows touch. Everything on the 4 px scale, inside a group at most half the space between groups (rules 5.4).

**Phone**

- **Detail screens.** `TopBar` with back, a small centred title and up to two actions. `FieldRow`s use `size="stacked"`. The bottom row is the detail variant (#2): two Float Buttons at most, no tab bar. The status strip shows above it on every screen, pushed screens too, so two bars at most.
- **Words on buttons.** A button that approves, allows or spends is `FloatButton extended` (#3) and shows its word, even where a frame draws an icon (decisions §10).
- **Forms.** A pushed full screen: `close` left, centred title, primary `checkmark` right, as drawn on New skill. The check mark's accessible name is the action's word.

**Layers and confirmations**

- **Sizes by name** (#15): `question` 480 for a confirmation, `review` 560 to read one thing and answer it, `form` 640 for a form, `viewer` 960 for a diff review or a merge. No other size. Menus are `DropdownMenu` or `Popover`. On a phone every layer is a `Sheet` (#16): content height, or full height when it holds a list.
- **Confirmation** (#17). Undo if the service can undo; ask if it cannot. Focus starts on Cancel. The yes repeats the verb that opened it, and is `destructive` only when something is removed.
- **Closing a form with typed text** asks "Discard changes?" with DISCARD and KEEP EDITING; focus starts on KEEP EDITING. Where a draft can be kept for the session it is kept instead, and the form says so (Resume, New workspace).
- **One primary action per screen or layer.** In list + detail the detail owns it. With a layer open, only its primary counts.
- **Review before a write.** Anything the app or an agent proposes, and any change that reaches beyond the file in front of the person (a fact change, a merge, an installer, an external, a connect), shows the change first and writes on **Approve** ([Y-09](#y-09-fixes-and-the-one-review-pattern)). The person's own typing in a file or a frontmatter field saves as it does today ([Y-12](#y-12-knowledge-folders-and-the-note-panel), [Y-13](#y-13-editing-a-file)). One exception: an agent fix across two or more checks ("Fix {n}", [Y-08](#y-08-fix-with-an-agent)) is made, checked, committed and merged with no review of each change (Sean, 2026-10-28); its cost check is the review. Approvals never run from a swipe, a link or a notification (D107: "links only show").

**Messages** (decisions §1: five channels)

| Kind | Where | Parts |
|---|---|---|
| Live: an agent or a run at work, a read in progress | Status line (desktop), status strip (phone) | `StatusItem` tone live; `Accessory` tone live |
| Finished | A toast, bottom left of the content (on a phone, the strip slot, SNA8) | One line, no full stop, the thing named. One action at most: **Undo** where the service can undo. Three at most. A control with its own copy button shows "Copied" for 2 s and raises no toast. |
| Waits on the person | One `NeedsYou` block at the top of the content column on every desktop screen ([Y-04](#y-04-shell-notices-and-states)); the yellow strip on a phone | Never two yellow shapes for one thing. Status lines are never yellow. Nav counts may use the needs-you tone. |
| Broken, and the person can fix it | One critical `Banner` at the top of the section it affects | The service's words and the one action that fixes it |
| News that can wait | One info `Banner` on the section root, dismissable | — |

- **A failed action.** One line in `critical-text` beside the control, in the service's own words. Nothing is written when an action fails, and the line says so ("Nothing was written: …"), as the code does today. A working button keeps its label (Button `loading`).
- **Lists.** Loading is `Skeleton` rows with a 20 px gap, never the agent motion. Empty is `EmptyState`: overline `{NAME} // 00`, title, one line of body, at most one action. A failed read with a last good list keeps the list under a critical `Banner` with the service's words and **Try again**. With nothing to show it is `EmptyState tone="critical"` with **Try again**.
- **The live color** (`secondary-live`) marks only an agent or a run at work: a running fix, a scan pass, an active session. Never a count, a selection or a link.

**Words, numbers and names**

- **Meta lines** are mono caps with ` // ` between facts. A missing fact is left out with its separator. Paths are mono, never forced to caps, and cut in the middle when too long.
- **Placeholders.** A word in curly braces, such as {n}, {workspace} or {label}, stands for the real value. It is never shown as written.
- **Real identifiers.** A check shows its own name (`identity.unique`). A proposal, a run, an import and an ask show their own ids, in mono, as written, in overlines and meta lines. Never in a button: button labels are set in caps. No invented short codes.
- **Counts and times.** Counts go through `counted()` in `lib/format.ts` so words agree in number (`f-grammar`). Counts in mono read with two digits (`07`), three from 100, a comma from 1,000; a mark caps at `99+`. Countdowns read `MM:SS` with a leading zero, and `NN S` under a minute. Rows keep relative times (`ago()`, `changedOn()`) as today (section 6.2, question 13).
- **Words with a meaning.** Every word that has a `Term` today (`lib/glossary.ts`: harness, criterion, run, attempt, ship and explore mode, supplied, measured, judged, decided by you, not counted, trusted tool) keeps it. New Terms: checker, gate, upkeep, baton, memory tier.
- **Names.** The app's name comes from `brand/brand.json` (D37). New places the name appears go through `scripts/name-ledger.py`.

**Behavior**

- **Disabled with a reason** (#37). A control the service cannot act on yet is disabled, stays in the tab order and shows its reason as a visible caption line under it, tied by `aria-describedby`. In a menu or sheet row the reason is the row's description. Never a tooltip only. This replaces today's `Later` wrapper. Never a control that fails after the press.
- **Row actions without a gesture** (decisions §10). An overflow button on the row on hover and focus, always on touch. The Menu key or Shift+F10 opens it. Right-click opens it.
- **Focus.** Opening a layer moves focus to its first field, or to its safest button when it has no field (Cancel, Deny). Closing returns focus to what opened it. Opening a detail moves focus to its title, not its first button.
- **Keys.** `?` opens the keys list ([Y-05](#y-05-search-and-the-command-menu)). ⌘K, `/`, ⌘, and ⌘\\ work everywhere outside a text field.
- **Motion.** Slides and swipes snap under reduced motion. The 3D graph is flat and still under reduced motion.
- **Themes.** Nothing in these briefs differs between graphite and stone unless the brief says so. The graph and the editor read their colors from the theme's variables.
- **Each new route and screen state** joins `SCREENS` in `app/scripts/a11y.mjs` and the screenshot run. A screen whose data the service lacks calls `sampleOnly()`.

---

### Y-01 Desktop shell

**Job.** Get to any place in one press, always know which workspace and place you are in, and see at a glance what is running and what waits on you.

**Entry.** Always present at medium and expanded widths. Replaces `TopBar.tsx`, `Rail.tsx` and `Page.tsx`'s header.

**Desktop layout.**

| Region | Parts, top to bottom | Content |
|---|---|---|
| Sidebar, 204 px (`AppFrameSidebar`) | 1. `AppLockup` | Mark and wordmark from `brand.json` |
| | 2. `Switcher` slot (as drawn) | Overline `WORKSPACE // 01 OF 03` from the workspaces list (with one workspace: `WORKSPACE`). Title: the open workspace's `name`. The chevron Float Button opens the workspace menu. |
| | 3. `Button` primary M, full width, "New skill" | Only when creating a skill is real (app spec, gap 6). Otherwise the row is absent and the sidebar has no primary. |
| | 4. `NavItem` "Search" (`search`) | `/` in its count slot. `current` on Search. |
| | 5. `NavSection` "Workspace" | `NavItem`s as drawn. Counts are real: Skills = `skills.length`. Knowledge = `coverage.files`. Harnesses = `harnesses.length`. Checks = issues that are yours (not upkeep, D193). Personas = the number of personas. Overview has no count. |
| | 6. `NavSection` "Work" | Projects (`roadmap`, count = number of batons from `projects`). History (`recently-viewed`, no count). |
| | 7. `NavSection` "Agents // 02 found" | One `NavItem` (`bot`) per agent app with `detected` true, with no count: the header says they were found. No Live or Off until the agent bridge exists (app spec, gap 10). With none found the group shows one item, "Agents", that opens the place. |
| | 8. Foot | `NavItem` Settings (`settings`), with a square mark (#7) when `updateBadge(status)` is true; pressing it then lands on Settings › About. At the row's end, an icon `Button` ghost `side-panel--close`: "Collapse sidebar", with `Kbd` ⌘\\ in its tooltip. |
| Status line (`AppFrameStatusLine`) | Left: breadcrumb. Right: up to two `StatusItem`s (#4), neutral or live | Breadcrumb: mono caps, ` // ` between crumbs, every crumb but the last a link (the way back, `f-page-header`). In a browser on sample data a `Badge` "SAMPLE" follows it. Right, by priority: (1) live: a run or a read in progress ([Y-08](#y-08-fix-with-an-agent), [Y-04](#y-04-shell-notices-and-states)). (2) The page's own fact, for example `CHECKED // 15:37`: the time the app last read `overview` (the query's `dataUpdatedAt`). On Overview and Checks that fact is a button, "Check again": it re-reads the workspace (`overview` refetch) and a toast says what the read did ("Checked {seen} files, {parsed} changed", from the `Report`). |
| Content | The needs-you block when something waits ([Y-04](#y-04-shell-notices-and-states)), then the routed place | — |

**Collapsed rail (56 px).** ⌘\\ or the collapse control. Top to bottom: the mark. `RailItem` `search`. An icon-only primary `Button` `add` when "New skill" exists. One `RailItem` per sidebar item, in the same order, with a hairline between groups. Agents is one `RailItem` (`bot`) for the whole group. Foot: Settings (with the update mark), then `side-panel--open`. Each item's tooltip gives its label and its count. Marks (#7): Checks = critical and high issues that are yours (today's badge rule), neutral tone. Harnesses = proposals waiting plus checkers waiting for trust, needs-you tone. Projects = runs held for your decision in projects (from `harnesses`, the count the Harnesses page shows today), needs-you tone. Totals do not show in the rail. The state is the preference `layout.rail_collapsed`, as today. While the sidebar is a rail, the page head opens the workspace popover (decisions §7); the rail has no workspace item.

**Workspace menu** (`DropdownMenu` from the switcher, sized to its content, `f-u-menu-width`; a `Popover` from the page head when the sidebar is a rail).

| Order | Rows |
|---|---|
| 1 | Overline `WORKSPACES // 03`. One `NavItem` per workspace: `folder` icon, `name`, count = `files` when known. The open one is `current`. |
| 2 | A hairline, then "Imports" (`document--import`, count = imports not yet written, opens `/import`, [Y-23](#y-23-import-a-folder-as-a-new-workspace)) and "Manage workspaces" (`settings`, Settings › Workspace) |
| 3 | Last: "Add a workspace…" (`add`). It opens a second menu: "Import a folder" ([Y-23](#y-23-import-a-folder-as-a-new-workspace)) and "New workspace" ([Y-25](#y-25-new-workspace)) |

Pressing a workspace switches (`workspace_open`) and closes the menu. The status line shows the live item `OPENING // {name}` while it works. A failure keeps the menu open with a critical line under that row, in the service's words. Where switching is not served yet, the other workspaces are disabled and each row's description gives the reason (#8, #37).

**macOS.** With the app's own title bar (`useTitleBar()`), the sidebar's first row and the status line row are the drag region. The lockup starts after the window buttons (x 88 instead of 48), on the same row. In the rail the mark sits under the buttons (y 44). Dialogs and sheets keep the drag strip (`TitleBarDragStrip`). Windows and the browser use the drawn positions.

**Medium.** The rail by default. Expanding the sidebar lays it over the content as a drawer with the menu scrim (#9). It never pushes the content. Esc or a press outside closes it. The Tauri window cannot be narrower than 960 px today, so medium shows only in a browser (section 6.2, question 9).

**Phone.** [Y-02](#y-02-phone-chrome).

**States.** While the workspace is first read: the sidebar shows its items without counts. A failed read: counts absent; the content shows the failure ([Y-04](#y-04-shell-notices-and-states)). An empty workspace: no counts and no "01 OF 03" (the drawn frame's slip, app spec).

**Keys and screen reader.** `nav` with the label "Places". Each `NavSection` is a labelled group. The current item has `aria-current="page"`. Shortcuts kept: ⌘K command menu, ⌘\\ collapse, ⌘, Settings, ⌘⇧C copy a link to what is on screen. New: `/` opens Search and `?` opens the keys list when focus is not in a field. A rail mark's count is part of the item's name ("Checks, 03 critical or high").

**Keeps and changes.** Keeps: every place, the collapse preference and its key, the update mark, Refresh (now "Check again"), all shortcuts, every workspace menu row of today (switch, Import as a new workspace and Import into it as "Add a workspace…" › "Import a folder", Create, Manage). Changes: the top bar goes away. The brand and the switcher move into the sidebar; Search becomes a Nav Item. The calls entry becomes the needs-you block ([Y-26](#y-26-ask-first-an-agents-call-waits)). The profile row goes away: the persona in focus moves to the Personas page head and Settings › Profile, Personas to its place, Settings to the foot item. The disabled Lock item is not rebuilt (Settings › Device and security says why locking waits; section 6.2, question 7). Count marks are squares (question 6). The page header's Back becomes breadcrumb links.

**Data.** `overview` (workspace, issues, coverage, upkeep), `skills`, `harnesses`, `projects`, `agent_apps`, `imports`, personas and workspaces through `settings/store.ts`, `updateStatusQuery`, `approvalsQuery`.

---

### Y-02 Phone chrome

**Job.** The same reach as the sidebar, in thumb range, with one place for what is live and what waits.

**Entry.** Compact width. The drawn chrome (top row, bottom row, status strip, scrolled state) is built by the drawn slice. This brief fills what the frames leave open.

**Tabs.** The four drawn tabs: Overview, Skills, Knowledge, Harnesses. Overview is the hub: its sections push Checks, Projects and History, and those screens keep the Overview tab active. A second tap on the active tab goes back to its root, scrolls to the top and reads again (#12). Checks is a pushed screen as drawn on Mobile 03 (back, no tab bar); the state board's scrolled and quick-create frames show the chrome's behavior and apply on tab roots as drawn.

**The workspace switcher** (decisions §7). On a tab root the whole `PageHead` is one button (#6 `switcher`): its overline, then a 16 px `chevron--down` after it. The collapsed small title is the same button. Each tab keeps its drawn overline, with real values:

| Tab | Overline |
|---|---|
| Overview | `{workspace} // WORKSPACE HEALTH` |
| Skills | `SKILLS // {n}` (the drawn "+3 this week" has no data, gap 5) |
| Knowledge | `KNOWLEDGE // {files} NOTES` (the drawn "+12 today" is left out) |
| Harnesses | `HARNESSES // {n} // {p} PROPOSED` |

The button's name is "Workspace {name}, switch". A tap opens the drawn switch sheet. A sideways swipe on the head steps to the next workspace where switching is served (DR §6). The sheet's rows: one `NavItem` per workspace, as drawn; then "Imports" (count of imports not yet written) and "Manage workspaces"; last "Add a workspace…", which opens a second sheet with "Import a folder" and "New workspace". The drawn last row, "Import a folder", moves into that second sheet.

**The top-right button** (`user--avatar`, name "Settings") pushes Settings ([Y-29](#y-29-settings-frame)). Its first group, "You", holds the persona in focus, Personas and Agents. It carries the square update mark when a build is ready (SNA1).

**The status strip** shows one `Accessory` on every screen, pushed screens included, above the bottom row. By this priority:

| Priority | Tone | Meta line | Title | Action |
|---|---|---|---|---|
| 1 | needs-you | `AGENT ASKS // 01:42` (the countdown) | `{tool} on {service}` | "Answer" ([Y-26](#y-26-ask-first-an-agents-call-waits)) |
| 2 | needs-you | `AWAITING YOUR REVIEW // 02` | The first proposal's title | "Review" ([Y-09](#y-09-fixes-and-the-one-review-pattern)) |
| 3 | needs-you | `SETUP CHANGES // 02` | "An agent asked for setup changes" | "Review" (Upkeep details, [Y-30](#y-30-settings-workspace-and-rules)) |
| 4 | needs-you | `RUNS TO DECIDE // 03` | The first run's task | "Decide" ([Y-16](#y-16-harnesses-runs-checkers-and-gates)) |
| 5 | live | `FIXING // 12 OF 55`, `SCANNING // PASS 02 OF 05` or `CHECKING // {workspace}` | What is running, in a few words | none. A tap opens the Now sheet |

A needs-you meta line ends with `// +{n}` when things of another kind wait too. On scroll the strip joins the bottom row with its tone and content kept: a yellow strip stays yellow (decisions §2; section 6.2, question 4). With nothing waiting and nothing running, the scrolled Overview and Checks show the drawn summary `CHECKS // {n} FAILING` in the neutral tone: it is a count, not an agent at work, so the drawn teal does not apply. A needs-you strip cannot be swiped away.

A tap or a swipe up on the strip opens the **Now sheet**: `SheetHeader` overline `NOW`, title "What needs you". `SectionHeader` "Waiting on you" with one `ListRow` per waiting thing (calls first, then proposals, setup changes and runs held for a decision), each with its secondary button (Answer, Review, Decide) and opening its place. `SectionHeader` "Running" with one row per run, its segmented `Progress`, and "Stop" where the service can stop it (`agent_fix_stop`). With nothing in either: `EmptyState` `NOW // 00`, "Nothing needs you.", "Nothing is running either."

**The create button.** A tap runs the section's own create: on Skills, New skill (when real). On the other tabs it opens quick create. Long-press or swipe up always opens quick create. Quick create lists only what works: "New skill" (when real), "Import a folder" ([Y-23](#y-23-import-a-folder-as-a-new-workspace)), "New workspace" ([Y-25](#y-25-new-workspace)). "New persona" joins when personas can be saved. "New check" is left out: there is no such call (app spec, gap 12).

**Search.** The bottom-left button opens Search with the bottom row kept, the search button `current` and no tab active ([Y-05](#y-05-search-and-the-command-menu)).

**Row swipes on the lists Figma does not draw.** Right is the leading action. Left reveals the trailing actions; the outermost is in bold. Every action is also in the row's overflow button (4.0).

| List | Right | Left | Full left swipe |
|---|---|---|---|
| Checks (drawn) | Open | The row's remedy, outermost: **Agent** (agent rows), **Draft** (automatic rows) or **Review** (rows ready to review). None on decision rows. Ignore joins when the engine can record and undo it. | Agent opens the cost check ([Y-08](#y-08-fix-with-an-agent)) and stops; nothing that spends runs from a swipe. Draft drafts (free, and it writes only a proposal to review, so it is `reversible`). Review opens the review. |
| Fixes, proposals, runs, waiting calls | Open | none | — (approvals never on a swipe) |
| Projects | Open | Copy link, **Resume** | Opens Resume ([Y-21](#y-21-resume)) and stops |
| Skills, Knowledge, Harnesses, History, Imports | Open | Copy link | — |
| Import findings | Open | Reject, **Accept** | Opens the finding and stops: accepting is a decision on a proposed fix, so it is never made by a swipe |
| Asks, sessions, settings rows | none | none | — |

Leading swipes start 24 px clear of the screen edge.

**Back.** A pushed screen's back button returns to where it was pushed from, with the list's scroll place and filters kept.

**States.** One workspace: the switch sheet lists it and the action rows.

**Keys and screen reader.** The strip is a `status` region; a needs-you strip is announced once when it arrives; its countdown and progress text are `aria-hidden`, and the announcements of 4.0 and [Y-26](#y-26-ask-first-an-agents-call-waits) go to one polite region (SNA9). Icon-only Float Buttons have names: "Settings", "Search", "Create".

**Keeps and changes.** Everything the profile menu and the workspace menu do today stays, moved into Settings' You group and the workspace sheet. New: the Now sheet.

**Data.** As [Y-01](#y-01-desktop-shell). `approvalsQuery`, `proposals`, `setup`, `harnesses`, `agent_fix_jobs`, `imports`.

---

### Y-03 Panes, peeks, focus and cut text

**Job.** One set of rules for how a thing opens, so the same press does the same thing everywhere. Answers `f-panel-overlay`, `f-open-in-place`, `f-issue-back`, `f-no-panel-link`, `f-page-header`, `f-hovercard` and `f-copy-output`.

**The rules.**

1. **A pane that is part of the page stands.** List + detail is the page's own layout. Picking a row changes the detail. Nothing slides and nothing is pushed aside.
2. **A panel that opens on demand lays over the content.** It never pushes or resizes what is under it. This covers the peek, the medium drawer, the note panel's flyouts, the graph's find results and every menu.
3. **An item of the section you are in** opens in the detail column.
4. **An item of another section opens as a peek** (#10): a sheet over the right 648 px of the content, no scrim, non-modal, so the page under it stays usable and picking another row changes the peek. Its head has: a back button when it was opened from another peek or a list inside one. The kind as an overline. The title. "Open in Checks" (or its own section) as a text button with `launch`. An overflow menu. `close`. Esc closes it. Closing clears it from the address.
5. **Focus** (#10) is for reading and editing at length. A `maximize` button in the detail head hides the list column. `minimize` brings it back. The address keeps it (`focus=1`). Used by notes ([Y-12](#y-12-knowledge-folders-and-the-note-panel)) and skill documents ([Y-11](#y-11-skills-domains-contract-document-load-set)).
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

**Arriving on a link.** The item is scrolled to, selected and ringed for a moment (no ring under reduced motion). An item that is gone shows a `Banner` in the detail: "That item isn't here any more." with "Back to list".

**Cut text (`f-hovercard`).** Any text that is cut shows in full on hover and on keyboard focus (`TruncatedText` #20 with SNA3): the card opens at the pointer's spot, stays there, wraps between a minimum and a maximum width, and aligns to the start of the line. Titles in list rows clamp at two lines. Meta lines at one. Paths cut in the middle. The app keeps one catch-all for cut text (today's `CutTextHovercard`), so no screen has to opt in.

**Words with a meaning.** `Term` stays: a dotted underline, the plain meaning in a `Tooltip` on hover and focus.

**Output you might copy (`f-copy-output`).** Every block of output or code is a `CodeBlock` (#42) or a `DiffBlock` (#43) with a copy action. Copying shows "Copied" in place for 2 s, says it to screen readers and raises no toast.

**Phone and medium.** A peek and a focus view are pushed screens. Flyouts are sheets.

**Keys and screen reader.** A peek is a `complementary` region named by its kind and title. Focus moves to its title on open and back to the row on close. `maximize` and `minimize` are one toggle button with `aria-pressed`.

**Keeps and changes.** Keeps: Copy link, ⌘⇧C, arrival, the source link, cut-text cards, `Term`. Changes: the detail sheet becomes the standing detail column inside a section and the peek across sections. `PaneBar` rows become the views row and the chip row.

---

### Y-04 Shell notices and states

**Job.** One place for each kind of message, so the person learns where to look. The five channels are in 4.0; this brief places Synapse's messages in them.

| What happens | Where it shows | Parts and words |
|---|---|---|
| A place is loading | In the place | The real page head, then `Skeleton` rows. Never the agent motion. |
| The workspace is being read | Status line (desktop). Status strip (phone) | Live item `CHECKING // {workspace}`. When done it becomes the page's fact, `CHECKED // 15:37`. |
| A read failed | In the place | With a last good view: `Banner` critical above it, "Couldn't read the workspace.", the service's words, "Try again". With nothing to show: `EmptyState tone="critical"` ([Y-35](#y-35-first-run-and-blocked-states)) |
| A run is going (agent fix, import scan, tool run) | Status line or strip | Live item with a segmented `Progress` and, where it can stop, "Stop" ([Y-08](#y-08-fix-with-an-agent)) |
| A finished action | Toast | 4.0. "Undo" where the service can undo (`undo`): approving a fix, bringing in a merge, changing a fact, applying a work or ask proposal. |
| Something waits on you | Desktop: the needs-you block, below. Phone: the strip ([Y-02](#y-02-phone-chrome)) | One at a time, by the priority below |
| Something is broken and you can fix it | A critical `Banner` at the top of the section it affects | A fix run that wasn't committed (Checks, [Y-08](#y-08-fix-with-an-agent)). A note that couldn't be saved or was deleted on disk ([Y-13](#y-13-editing-a-file)). An account whose sign-in expired (Settings › Accounts and repos, [Y-32](#y-32-settings-connections)). Built-in checks that fail their own test (Harnesses, [Y-16](#y-16-harnesses-runs-checkers-and-gates)) |
| An update is ready | A square mark on the Settings item, its rail item and the phone's top-right button; the rows in About | No banner, toast or strip (decisions §3) |
| Sample data (browser only) | `Badge` "SAMPLE" after the breadcrumb. On a phone, ` // SAMPLE` ends the page head's overline | Tooltip: "Sample data: the engine doesn't provide this yet". It stays a badge: this is sample data inside the real app, not a demo (decisions, cross-app finding 25) |
| A workspace brings preferences this app lacks | Dialog `form` (sheet on a phone), once per workspace. It cannot be dismissed, as today: nothing changes until the person picks | Overline `PREFERENCES // {workspace}`. Title "{workspace} brought its own preferences". One line: how many settings this app lacks and how many it sets differently. A scrolling list of each (name, value, where it applies), as today. Three `RadioRow`s: "Keep this app's" (default), "Combine" ("Adds what this app lacks and keeps its own where they differ."), "Use the workspace's". Primary "Use these". Caption: "You can change this later in Settings › Profile." Toast "Using {choice} for {workspace}" |
| The window closes during a run | Dialog ([Y-08](#y-08-fix-with-an-agent)) | — |
| The network is down | Beside the control that needs it | Synapse works on local files, so there is no app-wide offline state. Reading GitHub tickets, checking asks' copies, signing in and checking for updates each show their own failed-action line. |

**The needs-you block on desktop** (decisions §1, §2). One `NeedsYou` at the top of the content column on every desktop screen: on Overview in its drawn place under the metrics; on a list + detail screen at the top of the detail column; elsewhere right under the page head. One solid action and one text action (#40). It shows the first waiting kind by this priority:

| Priority | Kind | Title | Body | Solid / text |
|---|---|---|---|---|
| 1 | An agent's call counting down ([Y-26](#y-26-ask-first-an-agents-call-waits)) | `AGENT ASKS // {mm:ss}` | `{tool} on {service}`, as `{identity}` | "Answer" (opens the Ask first layer) / — |
| 2 | Proposals waiting (fixes and harness changes) | `AWAITING YOUR REVIEW // {n} {fixes or harness changes}` | The first two titles | "Review" (the first one's review) / "See all" (Checks › Fixes on Waiting, or Harnesses' Proposed section when all are harness changes) |
| 3 | Setup changes an agent asked for (D147) | `SETUP CHANGES // {n}` | "An agent asked for these. Nothing changes until you approve exactly what will change." | "Review" (Upkeep details) / — |
| 4 | Harness runs held for your decision | `RUNS TO DECIDE // {n}` | The first run's task and its project | "Decide" (the run as a peek) / "See all" (the project's Work, or the Workspace entry for runs with no project) |

- The title ends with `// +{n}` when things of another kind wait too.
- The block is never shown twice for one thing: on the place that lists that kind (Fixes on its Waiting chip, the Harnesses list's Proposed section, Upkeep details, the run's own detail) the block shows the next kind, or nothing.
- Overview lists the rest under a "Waiting on you" section ([Y-06](#y-06-overview-the-parts-not-drawn)); the Ask first layer lists other calls the same way.
- Issues that need your decision are failing checks, not requests: they stay in Checks' "Needs your decision" group and on Overview's Failing checks, not in the block.

**Keys and screen reader.** The status line is a `status` region. Countdowns and progress counters are `aria-hidden`; one visually hidden polite region announces a call's arrival, its 60, 30 and 10 seconds left, a run's quarter, half, three quarters and end (SNA9). The block is a region named by its title, announced once on arrival. Toasts are announced politely; an Undo toast can take focus (#19).

**Keeps and changes.** Keeps every message the app shows today. Changes: the calls entry and its toast become the block. Failures that were toasts become lines and Banners. The Sample tag moves from each page to the status line. The preferences prompt's three buttons become three choices and one primary.

---

### Y-05 Search and the command menu

**Job.** Search finds a thing by its words. The command menu does or goes by name (decisions §6). Answers open question 4 of the app spec.

**Entry.** Search: the "Search" Nav Item (sidebar), the first rail item, the phone's search button, `/`, and the command menu's last row. Command menu: ⌘K (Ctrl+K).

**Search on desktop** (the drawn frame, with real data).

| Order | Part | Content |
|---|---|---|
| 1 | Status line | Breadcrumb `SEARCH`. Right: `05 RESULTS` |
| 2 | `SearchField`, focused on arrival | Label "Search skills, knowledge, checks, harnesses, projects". The query lives in the address (`q`). |
| 3 | `FilterChipGroup` single | `ALL 05` and one chip per kind that has a result, each with its count (#25): Knowledge, Skills, Checks, Harnesses, Projects, Settings |
| 4 | Results, grouped under `SectionHeader`s with counts, in the order of each group's best match (today's ranking in `lib/palette.ts`) | Rows as the table below. Matched words use `Highlight` (#45). |
| 5 | Last row, always, when there is a query | `NavItem` `flow`: "What does “{query}” load?" It opens the load set ([Y-11](#y-11-skills-domains-contract-document-load-set)). |

| Kind | Source (already loaded) | Row title | Meta line | Opens |
|---|---|---|---|---|
| Knowledge | `files` | The path | `node_type`, when typed | The note |
| Skills | `skills` | `name` | `tier // hub` | The skill |
| Checks | `overview.issues` (yours) | `summary`, with the severity mark leading | The check's name `//` the first file | The issue, in its check ([Y-07](#y-07-checks-groups-severity-and-states)) |
| Harnesses | `harnesses` | `title` | `id // source` | The harness |
| Projects | `projects` | `title` | The lead of `next_action` | The project |
| Settings | `SETTINGS_SECTIONS` (label and keywords) | The section's label | Its group | The section |

Before typing, the page shows the field, the chips without counts, and "Opened lately" (the list `remember()` keeps). Nothing else: only what the app already stores (decisions §6).

**Search on a phone.** The top row and the bottom row stay; the search Float Button is `current` and no tab is active. The `SearchField` sits right under the top row as the focal point, focused, keyboard up. The chip row scrolls sideways (#25). Results as above.

**The command menu** (`Command` in a `form` dialog. Desktop and medium only).

| When | Groups, in order |
|---|---|
| Before typing | "Continue" (the first three batons in the projects list, newest change first, as today; ⌘↵ opens Resume). "Needs you" (fixes waiting, critical or high checks, blocked projects). "Opened lately". "Commands" |
| While typing | Commands, Places (Imports among them), Projects, Skills, Files, Settings: one ranking, groups ordered by their best match, as today. Then the last row: "Search everything for “{query}”", which opens Search with the query. |

Commands: Run checks now (re-reads the workspace and opens Checks, as today). Check again (re-reads in place; today "Refresh the index"). What will a request load?. Theme: System, Stone, Graphite. Work as {persona} (one per persona). Copy a link to this. Import a folder. New workspace. Collapse sidebar. Check for updates, Restart to update (when a build is ready), Reload app. Keys. In a browser only: the sample data at its extremes.

**The keys list** (`?`, or the Keys command). A `form` dialog titled "Keys": one `FieldRow` per key, the key as `Kbd` in the label (#22), what it does as the value. ⌘K, `/`, `?`, ⌘,, ⌘\\, ⌘⇧C; in a note ⌘S and ⌘-click; in Resume and the command menu ⌘↵; in the graph ← → + − F Home Esc; in a tree ↑ ↓ → ←. A phone with no keyboard has no keys list.

On a phone there is no command menu. Each command has a plain path: "Check again" on Overview and Checks (beside pull to refresh). Appearance in Settings. Persona in focus in Settings › You. Copy link in each overflow menu. Import and New workspace in quick create and the workspace sheet. Updates in Settings › About.

**States.** No results: `EmptyState` (section 5.4). Sources still loading: the groups that are ready show; a `Skeleton` row stands for the rest.

**Keys and screen reader.** In Search: arrow keys move through the results, Enter opens, Esc clears the field, a second Esc leaves for where you were. The result count is a `status`. In the command menu: arrows, Enter, ⌘↵ for a row's second action, Esc.

**Keeps and changes.** Keeps: the palette's ranking, its commands, Continue and Resume on ⌘↵, the simulator. Changes: content search gets its own page with chips and adds checks and harnesses, which the palette never searched. The palette's "what would this load" offer becomes the page's last row. The theme command names the three themes.

**Data.** `skills`, `files`, `overview`, `harnesses`, `projects`. `simulate` for the last row. No new call.

---

### Y-06 Overview: the parts not drawn

**Job.** Besides the drawn health hero: say what to do next, where the last session left off, and what the projects are waiting on. Today's Home does this. The drawn Overview does not show it yet.

**Entry.** The Overview nav item or tab. The drawn parts (hero, metrics, needs-you block, failing checks, activity) are built by the drawn slice with the honest values in the app spec.

**Desktop layout.** The drawn two columns stay: the right column 318 px, the main column what is left after a 24 px gap (774 px at 1440). Below a 600 px main column the right column drops under the main one. The default 1320 px window keeps two columns.

| Where | Part | Content, in reading order |
|---|---|---|
| Main, as drawn | `NeedsYou` block | The shell's block ([Y-04](#y-04-shell-notices-and-states)) in its drawn place. The drawn "Review H-09" reads "Review": ids stay in the overline. |
| Main, under the block (only when more than one thing waits) | `SectionHeader` "Waiting on you" with count | One `ListRow` per other waiting thing: title; meta = its kind `//` where it is; a secondary trailing action ("Answer", "Review", "Decide") |
| Main, as drawn | "Failing checks" | Header action "ALL", which opens Checks. A row opens the check as a peek. With nothing failing the header and "ALL" stay, with one line, "Nothing failing.", in `text-secondary`: "ALL" still reaches Fixes, Tools, Upkeep and Migration. |
| Main, under Failing checks | `SectionHeader` "Next steps" with count. Action "ALL" when more than three | The ranked list `nextSteps()` gives today, minus what the block and "Waiting on you" show, three rows. `ListRow` inline: title = the step's lead sentence. Meta = where it is from (the project's title, or `CHECKS`) `//` who it is for (`YOU`, `AGENT`, or the name the baton gives). Status = `REVIEW`, `BLOCKED` or `DECIDE`. A row opens the project, or the peek of the fix or check. "ALL" shows the rest in place. |
| Right, as drawn | "Activity // today" | `LogRow`s from today's rows of History ([Y-22](#y-22-history)). Header action "ALL" opens History. With none: the header and "ALL" stay, and a caption line "Nothing yet today." in `text-secondary`. |
| Right, under Activity | `SectionHeader` "Last session" | Meta `{project title} // {changedOn(modified)}`. "What happened" (the newest baton's `last_action`) in `type-body`, three lines, then "Show rest". Up to three next steps from its `next_action`, each with a `Badge` `YOU` or `AGENT` as today's card tags them. Text link "Open project". With neither field: "This baton has no last or next action." |
| Right, under Last session | `SectionHeader` "Projects" with count. Action "ALL" | The five batons changed last. `LogRow`: `ago` in the time slot, the title as text. A row opens the project. With no batons: the header and "ALL" stay (it reaches the Workspace entry), with "No projects yet." in `text-secondary`. |

**Metrics.** Each `Metric` is a link to its section (#38). The sub-line under a value shows only a real fact: Knowledge: `{typed} TYPED // {unknown} UNKNOWN` from `coverage`. Harnesses: `{n} PROPOSED` from `harnesses.proposals`. Personas: `{n} ACCOUNTS`. Skills: none.

**What moves off the page.** Home's per-fix actions ("Draft 12", "Fix 80", "See them") move to the group headers in Checks ([Y-07](#y-07-checks-groups-severity-and-states)). They stay one press away through "Failing checks → ALL".

**Phone layout.** The drawn screen, then the same order as desktop: "Waiting on you" (when more than one waits), "Failing checks" (three rows, "ALL"), "Next steps" (three rows, "ALL" pushes the whole list), "Activity" (four rows, "ALL" pushes History), "Last session" (three lines, "Open project"), "Projects" (three rows, "ALL" pushes Projects). Empty sections keep their header and "ALL" as above, so Checks, History and Projects are always one press away. A ghost `Button` S "Check again" sits at the end of the hero's caption line: the page head is the workspace switcher here, so it cannot hold a second button.

**States.** Empty workspace: as drawn. No batons: Last session is absent; Projects keeps its header. Loading: each part shows its header and `Skeleton` rows. Failed read: [Y-04](#y-04-shell-notices-and-states).

**Gestures.** Pull down re-reads the workspace; "Check again" does the same. Row swipes: Open only.

**Keys and screen reader.** Each part is a labelled region. The block's solid action is first in the tab order after the hero.

**Keeps and changes.** Keeps: next steps and their ranking, last session, the projects list, recent runs, the coverage numbers. Changes: Home's name and order. The health card's actions move to Checks. The session card is the right column.

**Data.** `overview`, `projects`, `proposals`, `harnesses`, `setup`, `agent_fix_jobs`, `tool_jobs`, `history`, `approvalsQuery`.

---

### Y-07 Checks: groups, severity and states

**Job.** Turn hundreds of findings into a few things to do, each with the action that fixes it. Answers `f-health-row`, `f-severity-icon`, `f-give-decision`, `f-upkeep-not-user` and open question 3 of the app spec.

**Entry.** The Checks nav item. Overview's "Failing checks → ALL". An issue opened from Search, a note, Overview or the tray (`?issue=`). The drawn list + detail is the base.

**Flow.** 1. Open Checks. 2. Read the groups, top to bottom. 3. Press a group's action to fix the whole group, or open one row. 4. In the detail, take the action the check offers.

**Desktop layout.**

| Order | Part | Content |
|---|---|---|
| 1 | Status line | `CHECKS // FAILING`. Right: `CHECKED // 15:37` (a button: "Check again") |
| 2 | `PageHead` lg | Overline `CHECKS // {n} FAILING`: checks that are yours. The drawn "212 of 218 pass" waits for totals (app spec, gap 1); the trend over runs lives in History. Title "Checks" with the same count. |
| 3 | Views (`Tabs`) | `Checks`, `Fixes 03` ([Y-09](#y-09-fixes-and-the-one-review-pattern)), `Tools 03` ([Y-10](#y-10-check-tools)) |
| 4 | `FilterChipGroup` single, as drawn | `FAILING n` (yours, the default). `UPKEEP n` (D193: what Synapse looks after). `MIGRATION n` (only while `overview.migrated` is false). "Passing" and "Ignored" join when the engine reports them (app spec, gaps 2 and 4). Its trailing action (#25): an icon `Button` ghost `filter`, "Severity": a menu of the five severities with counts, one at a time. While one is on, a removable `Chip` with its word follows the chips (its remove button: "Clear severity filter"). |
| 5 | The list, in groups | `SectionHeader` per group, with count and an action, in this order |

| Group (`lib/remedy.ts`) | Header | Header action | What the action does |
|---|---|---|---|
| `waiting` | "Ready to review" | "REVIEW" | Opens Fixes on the first waiting fix |
| `automatic` | "Synapse can fix" | "DRAFT {n}" | `draft_fixes` at once: free, no cost check, one change to review. Toast "Drafted {n} fixes" with "Review". |
| `agent` | "An agent can fix" | "FIX {n}" when the group spans two or more checks; "DRAFT {n}" when it holds one | Opens the cost check ([Y-08](#y-08-fix-with-an-agent)): bulk for Fix, draft for Draft (today's `isBulk` rule). During a run the action is replaced by the run's progress; after it, the run's result line stays in the header. |
| `decision` | "Needs your decision" | none | — |

**A row** is one check with all its issues (`CheckGroup`).

| `ListRow` slot | Content |
|---|---|
| `leading` | The severity mark of the worst issue: critical `misuse--outline`, high `warning--alt`, medium `warning--diamond`, low `information--square`, info `information`. Critical takes `critical-text`; the rest the default text color. The word is in the tooltip and read aloud. |
| title | `groupTitle(g)`: the check's title, else the single issue's summary, else the check's name |
| meta | `{n} ISSUES` (and ` OVER {n} FILES` when more) `//` the check's name, in mono |
| status | During a run: `Badge` live "FIXING", then "FIXED" or `Badge` warning "NEEDS A LOOK" |
| `action` (desktop) | One small secondary button for this check alone: "Review" (waiting); "Draft {n}" (automatic: `draft_fixes` at once; agent: the cost check in draft mode). None for a decision. Pressing it never opens the row. |

**The detail** (the drawn layout, with real fields).

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` md | Overline `{check} // {category} // {worst severity word}`. Title = `groupTitle(g)` |
| 2 | `FieldRow`s | `FILE`: the path, action "OPEN" (the note as a peek). With more than one: `FILES`: the count, and under the rows a list of paths, 20 at a time with "Show 20 more". `FIX KIND`: the kind in words. `WHY NO AGENT`: the reason from `overview.not_for_agents`, when there is one. |
| 3 | Overline "Suggested fix", then `type-body` | The fix in one plain sentence (`f-plain-change`): the issue's `fix`, or the check's when every issue shares it |
| 4 | `SectionHeader` "Issues" with count (only when the check holds more than one) | One `ListRow` per issue: title = its `summary`; meta = its first file. Trailing action by remedy: "Draft" (agent: the cost check scoped to that issue's files; automatic: `draft_fixes`), "Copy as prompt" (decision). Overflow: Open file, Copy link. |
| 5 | Action row | By remedy. `waiting`: primary "Review fix", secondary "Open file". `automatic`: primary "Draft fix" (`draft_fixes`, free), secondary "Open file". `agent`: primary "Fix with Claude Code" (`bot`, as drawn): the cost check in draft mode for this check; secondary "Copy as prompt"; text "Open file". `decision`: primary "Copy as prompt" (`issue_prompt`), secondary "Open file", and the `WHY NO AGENT` row shows (`f-give-decision`). No in-app agent run is offered for decision or upkeep issues (D193, D194). "Ignore" is left out until the engine can record and undo it. |

"Copy as prompt" shows "Copied" in place for 2 s (no toast), and a caption under the action row says: "Paste it into your agent. The fix it hands back comes here for review."

**A link to an issue** (`?issue=`) selects its check, opens the detail, then scrolls to that issue's row and rings it. A check with one issue shows that issue's own fields directly, with no Issues section.

**Upkeep chip.** A read-only list: `LogRow`-style rows with the check's name and how Synapse resolves it (`overview.upkeep`). One caption above: "Synapse looks after these. Nothing for you to do." No actions.

**Migration chip.** Read-only rows, one per rule, under one info `Banner`: "The model migration fixes these everywhere at once."

**Phone layout.** A pushed screen as drawn (Mobile 03): back, no tab bar, the strip. The page head's `actions` slot holds "Check again"; the views row sits under the head. Group headers and their actions as above. A row's action lives in the swipe and the overflow button. The detail is pushed; bottom row: neutral `overflow-menu--horizontal` (Copy as prompt, Open file, Copy link) and the primary `FloatButton extended` with its word: "FIX", "DRAFT", "REVIEW", or "COPY PROMPT" for a decision.

**States.** Nothing failing: `EmptyState` (section 5.4) with "Check again". One check with 500 files: one row; the detail pages its files. A severity filter with no match: "Nothing at this level." and "Clear filter". Failed read: 4.0. A run in progress, and a fix run that wasn't committed: [Y-08](#y-08-fix-with-an-agent).

**Gestures.** As drawn and [Y-02](#y-02-phone-chrome).

**Keys and screen reader.** The list is one list with group headings. A row's name is "{severity}, {title}, {n} issues". The row's `action` is a separate button after it in the tab order. ↑ and ↓ move between rows. Enter opens.

**Keeps and changes.** Keeps: the six groups, grouping by check, every issue's own detail, actions and link (D107), the bulk and single actions with today's bulk rule, the severity filter, upkeep kept apart from the person's issues, copy as a prompt. Changes: tabs become views. Severity moves to the leading mark. Tinted group bands become plain section headers. The trend line leaves the page for History.

**Data.** `overview` (issues, automatic, not_for_agents, upkeep, migrated), `proposals`, `draft_fixes`, `agent_fix_estimate`, `agent_fix_jobs`, `issue_prompt`, `history`.

---

### Y-08 Fix with an agent

**Job.** Before an agent spends anything: say what it will fix, what changes and what it will likely cost. Then show the run without asking for attention, and leave its result where the person looks. Answers `f-bulk-fix`, `f-draft-scope`, `f-plain-change`, `f-cost-settings`, `f-cost-interstitial`, `f-send-to-agent` and risk 12 of the app spec.

**Entry.** An agent group's "FIX {n}" or "DRAFT {n}", an agent row's "Draft {n}", an issue's "Draft", "Fix with Claude Code" in a detail, the "Agent" swipe. All open the same cost check. Nothing starts before its primary button. Fixes Synapse makes itself never come here: they are drafted for free ([Y-07](#y-07-checks-groups-severity-and-states)).

**Flow.**

1. **Cost check.** `Dialog` `form` (a full-height sheet on a phone).
2. **Start.** The dialog closes. The run lives in the background service.
3. **Running.** The status line or strip shows it. The rows being fixed show a mark.
4. **Done.** One result line in the agent group's header (D192), and a toast.

**The cost check.** Two modes, by today's `isBulk` rule.

| Order | Part | Draft: one check, or one issue's files | Fix: two or more checks |
|---|---|---|---|
| 1 | Dialog header | Overline `CLAUDE CODE // 52 FILES`. Title "Draft 52 fixes" | Overline `CLAUDE CODE // 80 ISSUES`. Title "Fix 80 issues" |
| 2 | Body | `SectionHeader` "What needs fixing": the file names, the first six, then "and 46 more" (opens the rest). `SectionHeader` "What changes": one plain sentence from the estimate's `change`. Caption: "Each fix waits for your review." | One sentence: "The fixes are made, checked, committed and merged. You don't review each change." No file list. |
| 3 | "Not included" (only when files are left out) | One line per reason, with its count | The same |
| 4 | `FieldRow`s | `LIKELY TOKENS` (compact: `1.2m`). `LIKELY COST` (a range: `$3.10 to $9.40`). `LIMITS`: the limits in force, from the preference or its defaults (`$1 a file // $20 a run`), action "CHANGE" (Settings › Agent tools and costs) | The same |
| 5 | `Banner` compact, warning (only when the estimate may reach a limit) | "This run may reach its limit. Files past the limit aren't started." | The same |
| 6 | Footer | Cancel. Primary "Draft 52" | Cancel. Primary "Fix 80" |

While the estimate loads, the cost rows are `Skeleton`s and the primary is disabled. If the estimate fails: a critical line with the service's words; the primary stays disabled. Focus starts on Cancel.

**Running.** Status line item, live tone: `FIXING // 12 OF 55`, a segmented `Progress`, and the action "STOP". On a phone: the live strip, with "Stop" in the Now sheet. In Checks, the group's header shows the same numbers in place of its action, and each row shows its mark ([Y-07](#y-07-checks-groups-severity-and-states)). "STOP" finishes the files in hand and starts no more (`agent_fix_stop`); the item then reads `STOPPING // 02 FILES LEFT`. The counter is `aria-hidden`; a quarter, a half, three quarters and the end are announced (SNA9).

**Done.** The result line stays in the agent group's header until the next run, with its buttons (D192, today's words). A toast says the same on top.

| Outcome (`state`) | Header line | Buttons | Toast |
|---|---|---|---|
| Drafted (`done`, no commit) | `Drafted {n}`, plus ` · {n} need a look` | Review, and Details when any need a look | "Drafted {n} fixes" with "Review" |
| Fixed and committed (`done`, commit) | `Fixed {n}`, plus ` · {n} need a look` | Details when any need a look | "Fixed {n} and committed" with "Details" |
| Stopped (`stopped`) | `Stopped · Drafted {n}` | Review, Details | "Stopped, {n} drafted" with "Review" |
| Cut short when Synapse closed (`interrupted`) | `Stopped when Synapse closed · {n} of {m} kept` | Review | — (it shows when the app opens again) |
| Failed (`failed`) | `Didn't finish` | Details (the run's own words) | "The fix run didn't finish" with "Details" |
| Made but not committed (`commit_failed`) | `Fixed {n}, not committed` | Details, titled "Why it wasn't committed" | — . A critical `Banner` at the top of Checks: "Fixed {n}, not committed.", the service's words, and "Commit again" (`commit`). It stays until the commit works. |

**Details** is a `form` dialog: overline `RUN // {started}`. Title "What the run did" (or "Why it wasn't committed"). A `CodeBlock` with the run's own words, or each file it could not fix and why. Close.

**Closing the window during a run.** `ConfirmDialog` `question`: title "Claude Code is still fixing". Body "The run continues in the background. Files already fixed are kept either way." Cancel (focused), secondary "Stop after these files", primary "Keep fixing and close".

**Phone.** The cost check is a full-height sheet. Its primary is a full-width `Button` with the word and the count. The "Agent" swipe opens it and stops there.

**States.** No agent can run here: the entry buttons are disabled with their reason (#37).

**Keeps and changes.** Keeps the whole flow, its words, every outcome and the lasting result line (D192). Changes: progress also shows in the status line. The estimate's numbers become three Field Rows. A commit that failed also raises a Banner at the top of Checks.

**Data.** `agent_fix_estimate`, `agent_fix`, `agent_fix_jobs`, `agent_fix_stop`, `commit`. The cost-limits preference (`agents.cost_limits`, `COST_LIMITS_KEY` and `DEFAULT_LIMITS` in `lib/cost.ts`, set in [Y-32](#y-32-settings-connections)).

---

### Y-09 Fixes and the one review pattern

**Job.** Every change an agent or the app proposes looks the same and is decided the same way: read what it does, read the change, approve or reject. This is D84's rule, in the drawn Review layout.

**Entry.** The `Fixes` view of Checks. The needs-you block. A "Ready to review" row. A toast's "Review". The drawn Harness change review is the same pattern under Harnesses.

**The review layout** (the drawn desktop frame `43:1066`, generalised).

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` md | Overline: the proposal's id (mono, as written) `//` `{n} FILES` `//` `DRAFTED {ago}`, and `// CLAUDE CODE` when the proposal is the `proposal` of an `agent_fix_jobs` entry. Title: what it does, as a sentence (`title`). |
| 2 | `FieldRow`s | The facts a person weighs: `WHAT IT DOES` (`why`), `WHAT TO WEIGH` (the review context's parts, `context`), and for a harness change the drawn rows (Adds, Runs on, Why) from the proposal. Rows with nothing to say are left out. |
| 3 | The change | A `DiffBlock` per file (#43): path, `+n −n`, a state Badge (ADDED, MODIFIED, DELETED, RENAMED). Added lines on the neutral wash, removed on `critical-soft`, the `+` and `−` always shown (decisions §11). The first file is open, the rest folded. With more than five files, a file list comes first and each row opens its diff. |
| 4 | Action row | Primary "Approve" (`checkmark`), secondary "Reject". The drawn "Approve H-09" reads "Approve": the id is in the overline. Nothing is written before Approve. Reject asks first, since a rejected proposal is not offered again (`ConfirmDialog`: "Reject this fix? It won't be offered again." Cancel focused, "Reject"). |
| 5 | After | Approve: toast "Approved" with "Undo"; the detail shows the new state, and an applied change has a secondary "Undo" (toast "Undone"). Reject: toast "Rejected". |

**Every use of the pattern.**

| What is reviewed | Where | Primary / secondary | Service calls | Brief |
|---|---|---|---|---|
| A harness change | Harnesses › Review (drawn) | Approve / Reject | `proposal`, `apply`, `dismiss` | drawn |
| A drafted fix | Checks › Fixes | Approve / Reject | `proposal`, `apply`, `dismiss`, `undo` | this brief |
| A fact changed everywhere | `viewer` dialog | Change in {n} files / Cancel | `impact`, `apply`, `undo` | [Y-14](#y-14-change-a-fact-everywhere) |
| A folder brought into this workspace | The merge plan page | Bring in {n} files / Cancel | `merge_plan`, `merge_apply`, `undo` | [Y-24](#y-24-import-into-this-workspace) |
| A work item, an answer, a dropped ask, a view update | `form` dialog from the project | Approve / Cancel | `work_add`, `ask_answer`, `ask_drop`, `work_view`, `asks_view`, `apply`, `undo` | [Y-18](#y-18-project-work-and-asks) |
| An installer's changes | `viewer` dialog from Settings | Apply / Cancel | `setup_plan`, `setup_apply` | [Y-30](#y-30-settings-workspace-and-rules) |
| A change to an external | `review` dialog from Settings | Apply / Cancel | `externals_plan`, `externals_apply` | [Y-32](#y-32-settings-connections) |
| Connecting an agent app | `viewer` dialog from the agent | Connect / Cancel | `surface_plan`, `surface_install` | [Y-28](#y-28-agents-detail-connect-hosted) |
| A checker's version to trust | The checker's detail | Trust this version / — | `harness_trust_tool` | [Y-16](#y-16-harnesses-runs-checkers-and-gates) |
| An import finding | The finding's peek | Accept / Reject (a decision recorded for the Write step, which can be undone with Undecide) | `import_review` | [Y-23](#y-23-import-a-folder-as-a-new-workspace) |

**The Fixes view.**

| Order | Part | Content |
|---|---|---|
| 1 | Status line | `CHECKS // FIXES`. Right: `03 WAITING` |
| 2 | `PageHead` lg and views | Overline `FIXES // 03 WAITING`. Title "Fixes". The views row with Fixes on |
| 3 | `FilterChipGroup` single | `WAITING n`, `APPLIED n`, `CLOSED n` (rejected, undone and replaced) |
| 4 | List | `ListRow`: title = the proposal's title. Meta = `{n} FILES // {ago}`, with `// CLAUDE CODE` as above. Status = `REVIEW`, `APPLIED`, `UNDONE`, `REJECTED` or `REPLACED`. Waiting comes first, so its first row is chosen on arrival (4.0) |
| 5 | Detail | The review layout. `FieldRow`s: `WHAT IT DOES`, `WHAT TO WEIGH`, `STATE`, `DRAFTED`. For an applied fix the action row is one secondary "Undo". For a replaced one, a `Banner` info names the proposal that replaced it. |

**Words.** The app says **Approve** and **Reject** for every proposal that writes files (decisions §12). Today it says Accept and Reject in one place and Apply and Dismiss in another. An agent's call keeps **Allow once** and **Deny**: it is a permission for one action, not a change to read.

**Phone layout.** A pushed screen as drawn (`42:232`): head, stacked `FieldRow`s, then the file list. A file row pushes its diff. Bottom row: neutral `FloatButton extended` "REJECT" (`close`) at the start, which asks first in a sheet, and primary `FloatButton extended` "APPROVE" (`checkmark`) at the end. The drawn frame shows icons only (section 6.2, question 16).

**States.**

| State | What shows |
|---|---|
| Nothing waiting | `EmptyState` (section 5.4) |
| The file changed since the draft | The approve fails and nothing is written. A critical `Banner` at the top of the detail: "The file changed since this was drafted. Nothing was written." with the service's words. The proposal stays. |
| A long diff | 80 lines, then "Show {n} more lines" |
| The run that filed it is blocked | `Banner` compact, warning, with the gate's note. Approve stays available |
| "Request changes" (drawn on the harness review) | Left out until an agent can receive it (app spec, gap 8) |

**Gestures.** None that decide. Right swipe opens.

**Keys and screen reader.** The detail opens with focus on its title. The diff is one focusable, scrollable region per file. The `+` and `−` marks are always present, so color is never the only sign.

**Keeps and changes.** Keeps: every proposal state, undo, the diff first. Changes: one layout and one pair of words for all of them; Reject asks first. Health's Fixes tab becomes a view of Checks.

**Data.** `proposals`, `proposal`, `apply`, `dismiss`, `undo`, `agent_fix_jobs`.

---

### Y-10 Check tools

**Job.** Run one of the workspace's own maintenance tools and read what it said. Today this is Health's Tools tab.

**Entry.** The `Tools` view of Checks. A tool run's row in History.

**Desktop layout.** List + detail.

| Part | Content |
|---|---|
| Status line | `CHECKS // TOOLS`. Right: `03 TOOLS` |
| List | One `ListRow` per offered run (`tools`): title = its `label` (Doctor, Harness, Nightly rebuild). Meta = what it does (`does`), one line. Status = its last run: `PASSED`, `FAILED`, `Badge` live "RUNNING", or `NOT RUN`. Trailing `action` "Run". Nothing is chosen until a press |
| Detail head | Overline `TOOL // {tool} // {run}`. Title = the label |
| `FieldRow`s | `DOES`. `WRITES`: "Nothing", "This workspace" or "Outside the workspace" (`safety`). `NETWORK`: "Uses it" or "No". `TIME LIMIT`: seconds. `LAST RUN`: started, outcome, how long |
| Sections | "Issues it raised" with count: rows that open the check as a peek. "Output": a `CodeBlock` of `stdout`. "Errors": a `CodeBlock` of `stderr`, only when there is any. |
| Action row | Primary "Run". A run that writes asks first (`ConfirmDialog` `question`, focus on Cancel): title "Run {label}?", then the tool's `does` line and today's sentence for its `safety` (`confirmText` in `lib/tools.ts`). Writes the workspace: "This writes files in your workspace directly, not as a proposal to review. Git keeps the versions it replaces." Writes outside: "This writes files outside your workspace, on this computer." Cancel / "Run". A read-only run needs no question. |

**Running.** The status line shows a live item `RUNNING // {label}`. The row's status is live. The detail's "Output" fills when the run ends.

**Phone.** List, then a pushed detail. Bottom row: primary `FloatButton extended` "RUN".

**States.** No tools: `EmptyState` (section 5.4), no action. Tools could not be read: 4.0. A run timed out: `LAST RUN` reads "Stopped at its time limit". A run that did not start: "{label} didn't start: {the service's words}" beside Run.

**Keys and screen reader.** The output blocks are focusable regions with a copy action.

**Keeps and changes.** Keeps everything. Changes: a view of Checks in place of a tab of Health. A failed run's issues still join Checks.

**Data.** `tools`, `tool_run`, `tool_jobs`.

---

### Y-11 Skills: domains, contract, document, load set

**Job.** Besides the drawn list and detail: keep the structure skills have (domain, foundation, hub, spoke), show the whole contract, let the document be read, and answer "what will this request load?"

**Entry.** The Skills nav item or tab. The load set also opens from Search's last row and the command menu.

**The list.** The drawn chips become: `ALL`, `FOUNDATIONS`, `HUBS`, `SPOKES`, `CROSS-CUTTING`, `FAILING`, each with its real count. The row scrolls sideways when it does not fit. Under `ALL` the list is grouped by `domain`: one folding `SectionHeader` per domain with its count (#26). Inside a domain the order carries the structure: foundations first, then each hub followed at once by its spokes, then cross-cutting skills. A row is the drawn `ListRow`: title = `name`. Meta = `tier // hub`, then `n TRIGGERS`. Status = the severity word of the worst issue on the skill's file (`CRITICAL`, `HIGH` …), or nothing. Use counts and "this week" are left out (app spec, gap 5). Nothing is chosen until a press.

**The detail.** The drawn head and rows, with every real field.

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` md | Overline `SKILL // {tier} // {domain}`. Title = `name`. Actions: `maximize` (the document, in focus), overflow (Edit, Open file, Copy link) |
| 2 | `type-body`, three lines | What it is for: the lead of `description` |
| 3 | `FieldRow`s | `HUB`. `TRIGGERS`: the words, or today's sentence "None: it loads only as another skill's prerequisite or hub", with the action "ADD". `NEEDS FIRST`. `GOVERNED BY`. `RELATED`. `DEFERS TO`. `SURFACES`. A row with no value is left out, except Triggers. Each skill name in a value is a link to that skill. |
| 4 | `SectionHeader` "Loads with “{first trigger}”" with count (the drawn "Load chain"), only when the skill has a trigger | `ListRow`s with a mono index: 01, 02 … from `simulate`'s `load`. Meta = the tier, and `THIS SKILL` on its own row. Status = the file's token estimate (`{n} TOKENS`). Under the rows a caption: "About {n} tokens in all, an estimate" (`simulate`'s `tokens`) |
| 5 | `SectionHeader` "Used by" with count | Rows from `backlinks`: the path. Meta = the kind of link. "Nothing links here." |
| 6 | `SectionHeader` "Checks" with count (only when the skill's file has issues) | One row per issue: its severity mark and summary. A row opens its check as a peek |
| 7 | Text button "Read document" | Opens focus |

**Focus: the document** (today's skill page). The list hides. Reading column, 720 px: the skill's document in live preview, read-only. Side panel, 312 px: the contract (parts 3 to 6 above). A wikilink in the document opens the skill it names, or the file. "Edit" opens the file in Knowledge ([Y-13](#y-13-editing-a-file)).

**Edit, and "ADD" triggers.** There is no skill form in the engine. A skill is changed through its file. So both open the file's **Properties** ([Y-12](#y-12-knowledge-folders-and-the-note-panel)) in a `form` dialog titled "Edit {name}": the frontmatter as a form built from the skill's schema. Each field saves on Enter or when focus leaves it, through the writer, as Properties does today; the footer's one button is "Done", which closes. On a phone the same form is a pushed screen whose `checkmark` ("Done") commits a field still being edited, then closes. A link at the foot: "Edit as text" opens the file. When the type has no schema the dialog says so and offers only that link.

**The load set** ("What will a request load?", journey 5). A peek on desktop, a pushed screen on a phone.

| Order | Part | Content |
|---|---|---|
| 1 | Head | Overline `LOAD SET`. Title "What a request loads" |
| 2 | `TextField` | Label "A request". Filled with the words that opened it. The answer updates as you type (`simulate`) |
| 3 | `SectionHeader` "Loads" with count | Indexed `ListRow`s in load order, foundations first. Meta = the tier, and `MATCHED` on matched skills. Status = the file's token estimate. Under the rows: "About {n} tokens in all, an estimate" |
| 4 | `SectionHeader` "Suggests" with count | Related skills, shown and never loaded |
| 5 | `SectionHeader` "Checks after" with count | The lenses that run after the work |

**Phone.** The drawn list and detail. The detail's `edit` button opens the Edit form as a pushed screen. "Read document" pushes it. The contract is a sheet from a neutral `information` Float Button in the bottom row.

**States.** No skills: `EmptyState` (section 5.4). Nothing chosen: 4.0. A chip with no match: "No skills here." A skill that is gone: `EmptyState` `SKILLS // NOT FOUND`, "No skill by this name.", with "Back to Skills". Routing still loading: `Skeleton` rows in part 4. A taken trigger in New skill: the Text Field's error state with the engine's words after the attempt. The app cannot pre-check it, since the skills list carries only a trigger count.

**Keys and screen reader.** Domain headers are buttons with `aria-expanded`. The load chain is an ordered list.

**Keeps and changes.** Keeps: the domain order, every contract field, the page with the document, the simulator and its token estimates, `f-domains-field` (no request field on the list). Changes: the tree becomes one grouped list. The sheet becomes the detail. The page becomes focus.

**Data.** `skills`, `file`, `backlinks`, `simulate`, `frontmatter`, `save`, `overview` (issues by file).

---

### Y-12 Knowledge: folders and the note panel

**Job.** Find a file by where it lives, not only by what changed lately. With a file open: see its outline, its properties, its facts, its links and its checks without losing room for the text. Answers `f-library-panel`.

**Entry.** The Knowledge nav item or tab. The views row. Any link to a file.

**The views.** The views row under the page head (4.0): `List` (the drawn "Needs a fix" and "Recent"; Needs a fix comes first, so its first row is chosen on arrival), `Folders`, `Graph` ([Y-15](#y-15-graph)). The view is kept in the address (`view`) and remembered.

A note for the drawn List view: `files` has no modified time, but `graph` gives one for every typed file (`GraphNode.modified`). "Recent" can be built from it today, for typed files, with no new call.

**Folders view: the list column.**

| Order | Part | Content |
|---|---|---|
| 1 | `SearchField` | Label "Filter files". While it has text the tree becomes a flat list of matches, each with its full path. |
| 2 | `NavSection` as a tree (#8, SNA6) | Folders in the workspace's own layout: `folder` or `folder--open`, the name, the count of files inside. Files: `document`, the title or file name. The mark (#7) shows the number of issues on the file when there are any; a file the index could not type (`class` unknown) has a square mark instead and "untyped" in its name. The folders that hold the open file start open. |

**The note (detail column), in both views.**

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` lg, as drawn | Overline `KNOWLEDGE // {folder} // {node_type}`. Title in display-compact = the file's title, else its name. Status `Badge` "READ-ONLY" when it cannot be written. Actions: `maximize` (focus), overflow (Copy link, Show in graph, Copy path) |
| 2 | A row of text buttons (`Button` ghost, small) | `OUTLINE 06`, `PROPERTIES`, `FACTS 02`, `CHECKS 01`. Each opens a flyout beside it: a `Popover` with a header (overline title, close) that also closes on a press outside (#18). A button with nothing behind it is left out. |
| 3 | The text | The editor in live preview ([Y-13](#y-13-editing-a-file)), its body in `type-response` as the drawn note. |
| 4 | `SectionHeader` "Links" with count, as drawn | "Links here": one row per backlink (`backlinks`): the source's path. Meta = how it links (`link`, `embed`, or the frontmatter field). "Links out": the wikilinks in this file. A row opens the note or the skill. "Nothing links here." / "No links in this file." |

**The flyouts.**

| Flyout | Content |
|---|---|
| Outline | The headings as an indented list. A press scrolls to the heading. "No headings." |
| Properties | The frontmatter as a form built from the file type's schema: one stacked `FieldRow` per field, with its control. A field saves on Enter or when focus leaves. Clearing an optional field removes it. An unset field reads "Not set". At the foot: "Edit as text" (scrolls the editor to the frontmatter). No schema: "This file's type has no schema, so its frontmatter is edited as text." Read-only: "This file can't be edited here." |
| Facts | One row per fact slot in the text: its value. "Where it's used": its home, the slots that copy it, the views that show it, plain mentions, and "some out of date" when so. The action "Change it everywhere" ([Y-14](#y-14-change-a-fact-everywhere)) |
| Checks | The issues that name this file, each opening the check as a peek. Fixes waiting for it, each opening its review. "The checks found nothing in this file." |

**Focus** (`maximize`). The list hides. Reading column, 720 px: the note. Side panel, 312 px: the **outline, always shown**, with the heading in view marked by the 2 px edge. Under it three `NavItem`s, Properties, Facts and Checks, each opening its flyout to the panel's left. Then "Links" as in part 4. This is the panel Sean described: the outline always there, the rest one press away, the text with the most room. In the browse layout the outline is one press away, because 648 px cannot hold both (section 6.2, question 10).

**Phone.** The drawn list and note. The note is pushed with the drawn top row (back, `overflow-menu--horizontal`) and is read-only until "Edit". Bottom row, two Float Buttons: neutral `information` ("Outline and details": one sheet with Outline first, then Properties, Facts and Checks) and primary `edit` ("Edit"). The Links section ends the note.

**States.** No file picked (Folders view, nothing in the address): the nothing-chosen state of 4.0 ("Pick a file to see it here."). The file is gone: `Banner` "This file isn't here any more." with "Back to list". A long note scrolls with its head; in focus the side panel keeps the outline in view. No files at all: the drawn empty workspace.

**Gestures.** Row swipes per [Y-02](#y-02-phone-chrome).

**Keys and screen reader.** The tree is a `tree`: ↑ ↓ move, → opens a folder, ← closes it or goes to its parent, Enter opens a file. Each flyout is a dialog named by its title. Esc closes it and returns focus to its button.

**Keeps and changes.** Keeps: the tree and its filter, the issues mark, every part of the file panel, Copy link. Changes: the tree is one of three views. The panel's tabs become flyouts. The standing panel exists only in focus.

**Data.** `files`, `file`, `backlinks`, `frontmatter`, `impact`, `overview` (issues by file), `proposals`, `graph` (for Recent).

---

### Y-13 Editing a file

**Job.** Change a file in place and never lose a change made somewhere else at the same time.

**Entry.** Any note in Knowledge. A rule file from Settings ([Y-30](#y-30-settings-workspace-and-rules)). "Edit" on a skill ([Y-11](#y-11-skills-domains-contract-document-load-set)). A link to a line (`item=`).

**The editor.** CodeMirror in live preview, in Unicron's type roles (section 1.3): text in `type-response` on the reading measure (as the drawn note), headings in `type-title` and `type-subtitle`, the frontmatter block in mono on `surface-raised`, links in `primary-text`. Markup shows only on the line being edited. `[[` offers the names files can be linked by, in a `Popover` list. ⌘-click (Ctrl-click) opens a link. Its tooltip says so. A fact slot reads as its value, with a hairline under it. Its markers show on the edited line.

**Saving.** The file saves by itself when typing pauses, and on ⌘S. The state is the page's fact: a neutral item in the status line on desktop, a meta line at the top of the content on a phone. A state that needs the person also puts a Banner at the top of the note (4.0).

| State (today's `SaveState`) | The fact | And |
|---|---|---|
| Saved | `SAVED // 14:02` | — |
| Typed, not saved yet (`dirty`) | `UNSAVED` | — |
| Saving | `SAVING` | — |
| Another app is writing the file (`busy`) | `WAITING // ANOTHER APP IS WRITING` | Its tooltip, today's sentence: "Another app is writing this file; saving again in a few seconds" |
| Could not save (`error`) | `NOT SAVED` | A critical `Banner`: "Couldn't save.", the service's words, "Try again" |
| Changed on disk while you edit (`conflict`) | `CHANGED ON DISK` | The warning Banner below, with "Review merge" |
| Deleted on disk (`deleted`) | `DELETED ON DISK` | The critical Banner below, with "Copy text" |

**Read-only.** The head carries the `Badge` "READ-ONLY" and the text does not take a cursor. A file the app cannot show at all: `EmptyState` "This file can't be edited here."

**Changed elsewhere.** A `Banner` compact, warning, above the text: "This file changed on disk while you were editing. Your next save merges the two; nothing is overwritten." Action: "Review merge". Changes that do not overlap are combined without asking.

**The merge** (`Dialog` `viewer`. A pushed screen on a phone).

| Order | Part | Content |
|---|---|---|
| 1 | Header | Overline `MERGE // {path}`. Title "The file changed on disk while you edited it" |
| 2 | One line | "{n} changes were combined. {n} places need your choice." |
| 3 | One block per place both sides changed | Overline `PLACE 01 OF 03`. Two `DiffBlock`s side by side (stacked on a phone), labelled `MINE` and `ON DISK`. A `RadioGroup` (#23): "Keep mine", "Keep the disk's", "Keep both". |
| 4 | Footer, sticky (`f-u-sticky-footer`) | Text button "Discard mine, use the disk's" (asks first: "Discard your changes to {file}?", Cancel focused, "Discard"). Cancel. Primary "Save merge" |

**Deleted elsewhere.** A `Banner` critical: "This file was deleted somewhere else. Your text is kept here until you leave." Action: "Copy text" ("Copied" for 2 s).

**A link to a line.** The cursor goes to the heading or anchor and the line is marked as the arrival. If it is gone: one line at the top of the note, "“{item}” isn't in this file any more.", and the cursor at the top.

**Phone.** The note opens read-only. "Edit" turns the top row into `close`, the small title and a primary `checkmark` ("Done"); the save state is the meta line at the top of the content. The keyboard pushes the text up. No bottom row while editing.

**Keys and screen reader.** The text is in the tab order and named by the file's title. The save state is a polite `status`. ⌘S saves at once. Esc leaves the text for the page.

**Keeps and changes.** Keeps every rule of today's editor (exact text, the file's own line endings, compare and swap, merge, autosave, leaving saves). Changes: the look. The save state's place. The merge's choices become radios with one primary.

**Data.** `file`, `save`.

---

### Y-14 Change a fact everywhere

**Job.** Change one fact in its home and see everything that follows before it is written (journey 6).

**Entry.** "Change it everywhere" in a note's Facts flyout or on a Properties field.

**Flow.** 1. Type the new value. 2. Preview what it reaches. 3. Approve. 4. Undo from the toast if it was wrong.

**Layout** (`Dialog` `viewer`. A pushed screen on a phone). One of the review uses in [Y-09](#y-09-fixes-and-the-one-review-pattern).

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

**States.** Finding where it is used: `Skeleton` rows in parts 3 to 5. The primary is disabled. The value is unchanged: the primary is disabled. Nothing copies it: part 3 lists only its home. A failure: "Nothing was written: {the service's words}", beside the primary.

**Keys and screen reader.** Focus starts in the field. Enter runs Preview, never the change.

**Keeps and changes.** Keeps the three groups, the preview step, undo. Changes: the layout joins the review pattern.

**Data.** `impact`, `proposal`, `apply`, `dismiss`, `undo`.

---

### Y-15 Graph

**Job.** See how the files connect: what clusters, what hangs loose, what a file touches. With a list that says the same for anyone who cannot or would rather not use a picture. Answers the nine graph notes (`f-graph-legend`, `-legend-toggle`, `-legend-collapse`, `-view-toggle`, `-icon-buttons`, `-find`, `f-graph-toggle-group`, `f-graph-legend-fab`, `f-graph-spheres`).

**Entry.** The `Graph` view of Knowledge. "Show in graph" on a note or a skill. A link (`/graph?node=`). The command menu.

**Desktop layout.** The Knowledge nav item stays active. The content is one full-width column. There is no list column.

| Order | Region | Content |
|---|---|---|
| 1 | Status line | `KNOWLEDGE // GRAPH`. Right: `1,204 FILES // 3,410 LINKS // 12 UNRESOLVED` (`nodes.length`, `edges.length`, `unresolved`) |
| 2 | `PageHead` lg and views | As Knowledge: overline, title, the views row with Graph on, across the content |
| 3 | Toolbar, one 48 px row | From the left: `ToggleGroup` of two icon buttons, "Graph" (`chart--network`) and "List" (`list`): one is always on. Icon toggle "Flatten" (key F). `Select` "Height": "By tier" or "By last change". `SearchField` "Find a file". At the end: `Button` ghost S with `filter` and the label "Filters", which reads "Filters 02" while two are on. Each icon button's tooltip gives its name and key. |
| 4 | The stage | Fills the rest of the window: the 3D scene on `surface-ground`, no frame. Bottom right: the keys as `Kbd` hints (← → turn, + − zoom, F flatten, Home reset, Esc let go) and, beside them, a `FloatButton` neutral M `legend`: "Legend". It toggles and shows `current` while the legend is open. The legend starts closed. |

**What the picture means.** A node's color is its type, from the swatches (#55). Its size is how many links it has. A solid line is a typed relation. A dashed line is a link in the text. Each kind of line has its own swatch. The selected node and its links take `primary-fill`. The rest dim. The live color is not used: nothing here is an agent at work. In 3D, with the camera off its axis, each area of a domain gathers into a sphere inside a shell drawn as a 1 px line in `line-rule`: no fill, no transparency, no blur. Hovering the shell names its hub or group. Flatten shows the 2D map as today.

**Legend** (`Popover` with `PopoverHeader`, #18: overline `LEGEND`, the text button "Show all", close).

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

**List view.** A `Table` (#31): File, Type, Region, Links out, Links in, Issues. Its header row stays in view and the selected node's row is marked (SNA2). Rows come in the order the graph gives, a page at a time with "Show more" (today's `LIST_PAGE`). A row selects the node and opens its details. It works by keyboard alone.

**Phone.** The Knowledge tab, the views row, Graph. The List opens first, as `ListRow`s: title = the label. Meta = `type // region`. Status = `n LINKS`. A "3D" chip beside "List" shows the stage full-bleed under the chrome: drag to turn, pinch to zoom, tap a node for its details in a sheet. Legend and Filters are sheets.

**States.**

| State | What shows |
|---|---|
| Reading | The toolbar, then a `Spinner` with "Reading the graph" centred on the stage. Not the agent motion. |
| No typed files | `EmptyState` `GRAPH // 00`, "Nothing to draw yet." |
| No WebGL | `EmptyState` "This computer can't draw the graph." Body: "The list has the same files and links." Action "Show list". |
| Reduced motion | The flat map, with no camera animation |
| Filters hide everything | "No file matches these filters." with "Clear filters" |

**Keys and screen reader.** The stage is one focusable application region named "Graph of 1,204 files". The keys above work when it has focus. The List is the screen-reader path and is one press away at all times.

**Keeps and changes.** Keeps: 3D and flat, both heights, the keys, the list, find, filters, the legend's toggles, node details, the address. Changes: Graph is a view of Knowledge, not a place of its own. The toolbar's two view buttons become one toggle group. The legend starts closed behind a floating button. Node colors come from Unicron's swatches.

**Data.** `graph` (nodes, edges, unresolved). No new call.

---

### Y-16 Harnesses: runs, checkers and gates

**Job.** Besides the drawn list and detail: see how each run was judged and give the decisions that are yours. Decide which checking tools to trust. See how each agent app reaches the gate.

**Entry.** The Harnesses nav item or tab. Views under the page head: `Harnesses` (drawn), `Runs`, `Checkers`, `Gates`. They are today's four tabs.

**Harnesses view: what the drawn frame leaves out.**

| Part | Content |
|---|---|
| Above the list, when built-in checks fail their own test | `Banner` critical: "2 built-in checks fail their own test, so their verdicts can't be trusted. Update the app." Action "Open About". |
| Decisions waiting in projects | Not a Banner: runs held for your decision are the needs-you block's fourth kind ([Y-04](#y-04-shell-notices-and-states)) and the Projects rail count |
| A row | Title = `title`. A `Badge` `V3` after it. Meta = `id // source`, then `NOT REVIEWED` in `critical-text` when so. Status = `87% SUPPLIED` (a `Term`). Supply is information: never a warning color. The Proposed section comes first, so its first row is chosen on arrival (4.0). |
| Detail head | Overline `HARNESS // {domain} // V{version}`. Title |
| `FieldRow`s | `DEFINED IN`: the source path, action "OPEN". `REVIEWED`: "Yes" or "Not reviewed". `SUPPLIED`: `87%`, and under it the guidance still missing, by name. `DECIDED BY YOU`: how many criteria wait on a person, or "All checked automatically" |
| `SectionHeader` "Criteria" with count (the drawn "Rules") | One row per criterion, read-only: index slot = `MUST`, `MUST NOT` or `SHOULD`. Title = the statement. Meta = how it is decided: "Measured by {check}", "Judged", "Decided by you", "Decided by you until its check is built", or "Not counted". Each of those words is a `Term`. The drawn toggles are not built: `harness_decide` records one run's verdict and cannot switch a rule (section 6.3). |

**Runs view.** List + detail. Nothing is chosen until a press.

| Part | Content |
|---|---|
| Row | Title = the task, or "No task given" in `text-secondary`. Meta = `harness // when // {n} ATTEMPTS // mode` (attempt and mode are `Term`s). Status = `PASSED`, `FAILED`, or `DECIDE` when it waits on you |
| Detail head | Overline `RUN // {harness} // {when} // ATTEMPT {n}`. Title = the task |
| `SectionHeader` "Your decision" with count (only when criteria wait on you) | One row per criterion: its statement, and a `ToggleGroup` of two, "Pass" and "Fail". A press records it (`harness_decide`); toast "Recorded: {criterion} passes". It can be changed while the run is open. No primary button: each press is its own small decision. |
| `Banner` compact, warning (only when blocked) | The gate's reason and note. When the harness changed since the run: "The harness changed since this run. The gate refuses it until the change is reviewed." Action "Review change". |
| `SectionHeader` "Criteria" with count | Rows: index = the level. Title = the criterion. Status = `PASS`, `FAIL`, `UNKNOWN` or `NOT RUN`. Meta = the note, and "not counted" when so |
| `SectionHeader` "Proposals filed in this run" with count | Rows that open the review. Caption: "A proposal never changes this run's verdict." |

**Checkers view.** The programs that check agents' work ("checker" is a `Term`). Nothing is chosen until a press.

| Section | Rows |
|---|---|
| "Waiting for your trust" with count | Title = the tool. Meta = the criteria it implements. A line with why no merge can vouch for this version |
| "Trusted" with count | The same. Status = `BY ITS MERGE` or `BY YOU` |
| "Built into the app" with count | A `Table`: Check, Rule, Reads, Planted cases, and `OK` or its problems |
| "Couldn't be read" with count | The path and why. Caption: "These aren't run or trusted until their manifest can be read. If one uses something this version doesn't know yet, update the app." |
| "Calibration" with count | Today's caption: "Every so often you write your own notes on a few pieces of work first, then fresh sessions review the same work without memory or your notes, and the app counts how many of your notes they raised. A round that's due shows up as an ask in its project." A `FieldRow` `A ROUND IS DUE` with single-choice chips: Weekly, Monthly, Quarterly, Off (`calibration.cadence`). One row per tool: title = the tool. Meta = `LAST ROUND {date} // {n} ROUNDS`. `detail` line = the round's own sentence (`line`). Status = `DUE`, `UP TO DATE` or `ROUNDS OFF`. Only counts show; your notes stay sealed. |

A checker's detail is a review use ([Y-09](#y-09-fixes-and-the-one-review-pattern)): overline `CHECKER // {tool} // {hash, 7 characters}`. `FieldRow`s `IMPLEMENTS`, `TRUSTED` ("By its merge", "By you", "Not yet"), `WHY`. `SectionHeader` "What you'd be trusting": every file the hash covers, each opening as a peek. Primary "Trust this version" (asks first: "Trust {tool} at this version? It runs as a check on agents' work. A new version asks again." Cancel focused, "Trust"). For one trusted by you: secondary "Stop trusting". It needs no confirmation, since it only tightens the gate. Text button "Check its intent again" (`harness_intent`).

**Gates view.** One caption: "A gate stops an agent from calling its work done until the harness passes." ("gate" is a `Term`.) One row per agent app (`surfaces`): title = its label. Meta = how it reaches the gate: "Stop hook", "MCP", "Rules only" or "None". Status = `CAN BLOCK` or `CAN'T BLOCK`. The detail is the one-sentence meaning (`gateSentence`) and the `note`.

**Phone.** The drawn list and detail. The views row under the head. Every detail is pushed. A run's "Pass" and "Fail" are full-width toggles in the row.

**States.** No harnesses: `EmptyState`. No runs: `EmptyState` (section 5.4). Reading: skeleton rows in the list's shape. Failed read: 4.0.

**Keys and screen reader.** Each "Pass / Fail" pair is a group named by its criterion, with `aria-pressed`. Result words are text, never color alone.

**Keeps and changes.** Keeps: all four tabs' content, decisions on a run, trust and its withdrawal, calibration and its cadence, the pointer to waiting decisions. Changes: tabs become views. Sheets become the detail column. "Checks" (the tab) is renamed "Checkers" so it is not confused with the Checks place. The decisions pointer becomes the needs-you block.

**Data.** `harnesses` (harnesses, runs, surfaces, checks, tools, calibration, unreadable, proposals), `harness_decide`, `harness_trust_tool`, `harness_intent`, `projects`, the `calibration.cadence` preference.

---

### Y-17 Projects: list and project

**Job.** Pick up a project where it was left: what happened last, what is next, what waits on you. Then hand it to an agent with Resume.

**Entry.** The Projects nav item (group Work). Overview's Projects section. The command menu's "Continue". A link (`/projects?project=&item=`). On a phone: Overview → Projects → "ALL".

**Desktop layout.** List + detail. Nothing is chosen until a press or a link (4.0): the list does not put what needs the person first.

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
| 2 | Action row | Primary "Resume" (`play`. [Y-21](#y-21-resume)). Secondary "Open baton" (the file in Knowledge). Overflow: Copy link, Open the status page (when the project has one) |
| 3 | `Banner` info (only when a link named an item that lives on the status page) | "This link points to {item} on the project's status page." Action "Open it there". With no published page: "… The project has no published status page." and no action. |
| 4 | "Last time" | Overline `LAST TIME`. The entry's lead in `type-lead`, three lines. Meta `{ago} // {who}`. Its detail in `type-body`, three lines. "Show rest". Then two `FieldRow`s: `WHERE IT WAS HEADING`, `NEXT ACTION`. With no history: "No history entry yet." |
| 5 | `SectionHeader` "Now", folding, open | One `FieldRow` per baton field, in the workspace's order (D57): label = the field's name in words. Value = its text. A field that says nothing ("None", "n/a") is left out. Each row's action is a `link` icon: "Copy a link to {field}". Each row is a place a link can land. |
| 6 | `SectionHeader` "Work" with count | [Y-18](#y-18-project-work-and-asks) |
| 7 | `SectionHeader` "Active work" with count | [Y-19](#y-19-sessions-and-active-work) |
| 8 | `SectionHeader` "Timeline" with count | The five newest moments. Action "ALL" ([Y-20](#y-20-timeline-connections-and-shared-context)) |
| 9 | `SectionHeader` "Connections" with count | [Y-20](#y-20-timeline-connections-and-shared-context) |
| 10 | `SectionHeader` "In the shared context" with count, folded | [Y-20](#y-20-timeline-connections-and-shared-context) |

Every section header folds (#26). Its count says what is inside while it is shut.

**The Workspace entry's detail.** Title "Workspace". One line: "What waits for you that belongs to no one project." Then up to three sections: "Runs with no project" (rows with the action "Decide", opening the run as a peek. Caption: "The gate couldn't tell which project these runs were for."), "Checkers waiting for your trust" (rows opening the checker, [Y-16](#y-16-harnesses-runs-checkers-and-gates)), "Harness changes" (rows opening the review). With none: "Nothing is waiting for you here."

**Phone.** The list is pushed from Overview. The project is pushed from the list: `TopBar` with back and overflow. "Last time", "Now" and "Work" in full. Then four `NavItem`s, each pushing its own screen with its count: Active work, Timeline, Connections, In the shared context. Bottom row: primary `FloatButton extended` "RESUME".

**States.** No batons: `EmptyState` (section 5.4). Nothing chosen: 4.0. Reading: the head and `Skeleton` rows. A project named in a link that is gone: `Banner` "That project isn't here any more." Past still loading: "Last time" shows a `Skeleton`. Resume is disabled until it is read.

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
| 1 | One meta line | `FROM {checklist path}` (a link to the file). When the tracker is GitHub: "The open issues in {repo} are this project's work list." with the secondary "Read from GitHub" (`project_worklist`. "Asking GitHub…" while it reads). |
| 2 | `Banner` compact, info (only when the baton's view is out of date) | "The baton's next-items view is out of date." Action "Update" (a proposal, reviewed like any other). The same for the asks view. |
| 3 | Sub-headers, one per goal | The goal's title. Its done test as the caption |
| 4 | Rows in working order (`order`) | Items, asks and held runs, as below |
| 5 | Text button "New item" | Opens the form below |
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
| 4 | Caption (for a decision) | "Approving also adds row {next id} to {decision log}; both files change, or neither." When the log lives in the project's repository: "{id} is held for this decision. Its log is in the project's repository." with "Copy row" ("Copied" for 2 s). |
| 5 | Action row | Primary "Propose answer". Text button "Drop it" (asks "Why drop it?", one line, kept in the file. Then "Propose") |
| 6 | The proposal | The review layout ([Y-09](#y-09-fixes-and-the-one-review-pattern)) in a `form` dialog: the diff of the asks file, and of the decision log when it changes. Primary "Approve". Cancel. Toast "Answer recorded" with "Undo". |

**New item** (`Dialog` `form`. A pushed form on a phone). Fields: "What needs doing" (one line). "Needs" (item ids, separated by commas). "Goal" (a `Select`. First choice "The current goal"). Primary "Propose". Then the same review dialog; its toast is "Item added" with "Undo". Closing either form with typed text asks "Discard changes?" (4.0).

**Copies on GitHub.** One `FieldRow` at the section's end: `COPIES`, value = `github:owner/name` or "Off".

| State | Actions |
|---|---|
| Off | Caption: how to turn copies on, with the header line to add in a `CodeBlock` |
| On | "Post copies" (asks first: "Post {n} questions to {repo} on GitHub?" Cancel focused, "Post {n}"). "Check for answers" (`asks_sync`) |
| Answers found | One row per answer: who wrote it, its words quoted, the action "Record it" (a proposal, reviewed as above). Caption: "Only an answer by the ask's own person is taken from a copy." |
| None found | "No new answers on the copies." |

**States.** No checklist: "No items yet. The first one starts the checklist beside the baton." No asks file: "No asks yet. An ask filed with `sy asks add` shows here." Nothing waiting: "Nothing is waiting on your answer." Reading: `Skeleton` rows. GitHub cannot be reached: the failed-action line beside the button.

**Gestures.** None on asks: an answer needs words.

**Keys and screen reader.** The list is one ordered list. An ask's name starts with "Ask", a held run's with "Run to decide". The answer's radios are one group named by the question.

**Keeps and changes.** Keeps: working order, asks above what they block, the "answer before" note, answer and drop as proposals, the decision row, copies and their checks, new items, view updates, problems. Changes: an ask opens as a peek in place of expanding in the list. The inline diff becomes the one review dialog.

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
| 1 | `FilterChipGroup` multiple, "Memory tiers to show" | `RECENT n`, `LONG-TERM n`, `RECORD n`. Recent and Long-term start on. Record (the baton's commits) starts off. "Memory tier" is a `Term`. |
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

**States.** Reading: `Skeleton` rows under each section's header. A failed read: a critical `Banner` with "Try again" above the last good rows, or `EmptyState tone="critical"` with nothing to show (4.0). GitHub cannot be reached: the failed-action line beside "Read tickets".

**Keys and screen reader.** A moment row is a button with `aria-expanded`. The tier chips are a group of toggle buttons.

**Keeps and changes.** Keeps: the three memory tiers, month groups, commits folded by default, tickets as resume context. Changes: nothing in what is shown. Rows take the List Row look.

**Data.** `project_timeline` (moments, notes), `project_connections`, `project_tickets`.

---

### Y-21 Resume

**Job.** Hand the project to an agent with a prompt that already knows where it left off. The person reads and edits the prompt first.

**Entry.** "Resume" on a project. ⌘↵ on a project in the command menu. The Projects swipe. All of them open this layer. None of them launches.

**Layout** (`Dialog` `form`. A pushed form on a phone).

| Order | Part | Content |
|---|---|---|
| 1 | Header | Overline `RESUME // {project title}`. Title "Resume with an agent" |
| 2 | `TextField` | Label "Anything to add". Placeholder "Such as “start with the failing test”" |
| 3 | `TextField` multiline, mono, 10 rows | Label "The prompt". Built from the baton, the last moments and the ticked tickets (`lib/resume.ts`). It can be edited. Its one copy action sits at its corner: "Copied" for 2 s, no toast. |
| 4 | Chips (only when tickets are ticked) | One removable `Chip` per ticket: `#12 {title}` |
| 5 | `RadioGroup` "Where it goes" | "A cloud session": Claude Code in the cloud, on the chosen folder's repository. "Here": Claude Code on this device, in the chosen folder. |
| 6 | `Select` "In the folder", for both choices | The project's checkouts and the workspace (first by default). One line under it: "Runs claude --cloud in a terminal window, on this folder's repository." or "Runs claude in a terminal window, in this folder, on this device." |
| 7 | Footer | Cancel. Primary "Resume" (`play`) |

**After.** `resume_launch` runs with the mode, the folder and the prompt. Toast: "A cloud session is starting in a terminal window" or "Claude Code is starting in {folder}". A failure keeps the dialog open with the service's words beside the primary.

**States.** The project's past is still being read: the prompt is a `Skeleton` and the primary is disabled. No checkout on this device and no workspace folder: the primary is disabled with that reason (#37).

**Keys and screen reader.** Focus starts in "Anything to add". ⌘↵ presses the primary. Esc closes. What was typed in "Anything to add" and edits to the prompt are kept for the session for this project, and the dialog says so in a caption when it opens again ("Your edits from earlier are kept.").

**Keeps and changes.** Keeps everything, including the folder for a cloud session and today's toasts. Changes: two buttons for "where" become one radio group, so the dialog has one primary. The footer's Copy button becomes the prompt's corner action.

**Data.** `project_timeline`, `project_connections`, `resume_launch`.

---

### Y-22 History

**Job.** One record of what happened in this workspace and who allowed it: runs, check results over time, and each time you let an agent past a gate.

**Entry.** The History nav item (group Work). Overview's "Activity → ALL". A link (`/history?override=`).

**Desktop layout.** List + detail.

| Order | Part | Content |
|---|---|---|
| 1 | Status line | `HISTORY`. Right: the newest row's time |
| 2 | `PageHead` lg | Overline `HISTORY`. Title "History" |
| 3 | `FilterChipGroup` single | `ALL`, `OVERRIDES n`, `RUNS n`, `CHECKS n` |
| 4 | List, newest first, with a day sub-header per day | Rows by kind, below |

| Kind (source) | Index | Title | Meta | Status |
|---|---|---|---|---|
| Override (`overrides`) | The time | The lead of your reason | `{gate in words} // {n} FILES // {device} // {surface}` | `SIGNED` with `checkmark--filled`, or `NOT VERIFIED` in `critical-text` with `warning--alt` (its tooltip: `verify_note`) |
| Agent fix run (`agent_fix_jobs`) | The time | "Agent fixes: {n} files" | Its one-line result | `DONE`, `STOPPED`, or `Badge` live "RUNNING" |
| Tool run (`tool_jobs`) | The time | The tool's label | How long it took | `PASSED`, `FAILED`, or live "RUNNING" |
| Check run (`history`) | The time | "Checks ran" | `0 CRITICAL // 2 HIGH // 4 MEDIUM // 0 LOW // 1 INFO` | — |

**An override's detail.**

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` md | Overline `OVERRIDE // {id} // {at}`. Title = "Let past {the gate, in words}" (`H25`: the employer-substance scan. `GATE`: the pre-push hold) |
| 2 | `FieldRow`s | `WHY, IN YOUR WORDS`: the reason (caption when masked: "An employer reference is masked, so the record itself passes the scan."). `HOW YOU CONFIRMED IT`: "Typed a code", "The host's Allow prompt" (with the permission mode), or "In a terminal". `WHERE`: `device // surface // session`, and whether it was asked for in chat or in a terminal. `COMMIT`: the short hash and subject, action "OPEN" (the web), or "Not committed yet". `SIGNATURE`: "Signed", or "Not verified" with its description: the `verify_note` and "The checks don't count this line." |
| 3 | `SectionHeader` "What went in" with count | Rows: the path. Meta = the rule. Status = `+{count}` over what was allowed |

A tool run's detail is [Y-10](#y-10-check-tools)'s. An agent fix run opens its proposal ([Y-09](#y-09-fixes-and-the-one-review-pattern)) or its Details ([Y-08](#y-08-fix-with-an-agent)). A check run's detail is five `FieldRow`s, one per severity, and "Open Checks".

**Overview's "Activity // today"** is this list filtered to today, as `LogRow`s.

**Phone.** Pushed from Overview. The chips scroll. Each detail is pushed.

**States.** Nothing yet, or no overrides: `EmptyState` (section 5.4). Nothing chosen: 4.0. Reading: `Skeleton` rows.

**Keys and screen reader.** The list is one list with day headings. `NOT VERIFIED` is read before the row's title.

**Keeps and changes.** Keeps: the overrides list and every fact of an override. Changes: History also lists runs (today on Home) and check runs (today a small line on Health), so one place holds the record. The three lists are merged in the app from calls that exist. No new call (section 6.2, question 11).

**Data.** `overrides`, `agent_fix_jobs`, `tool_jobs`, `history`.

---

### Y-23 Import a folder as a new workspace

**Job.** Point Synapse at a folder and get a checked, fixed, scored workspace beside it. The original is never changed, except a branch you ask for at the end (journey 3).

**Entry.** "Import a folder": the workspace menu's "Add a workspace…", quick create, the empty workspace's button (as drawn), the command menu. The Imports place: the workspace menu's and sheet's "Imports" row, the command menu's Places, a scorecard link and `/import?id=`.

**Flow.**

1. **Import a folder** asks two things: which folder, and where it goes.
2. "As a new workspace" opens the Imports place on the new import. "Into {workspace}" opens [Y-24](#y-24-import-into-this-workspace).
3. Five steps, top to bottom: snapshot, pre-pass, deep scan, review, write and score. An import can be left and come back to from Imports. Its state is kept by the service.

**Step 0: Import a folder** (`Dialog` `form`. A pushed form on a phone).

| Order | Part | Content |
|---|---|---|
| 1 | Header | Overline `IMPORT`. Title "Import a folder" |
| 2 | `TextField` | Label "The folder's full path". Placeholder `/Users/you/Documents/Research vault`. Helper "An Obsidian vault, an AGENTS.md repo, Cursor rules, a skills folder, or a workspace like this one." |
| 3 | `RadioGroup` "Where it goes" | "As a new workspace": "Synapse reads a copy, fixes what you approve and scores the result. The original is never changed, except a branch you ask for at the end." "Into {workspace}": "Its files join this workspace as one change you can undo." |
| 4 | Footer | Cancel. Primary "Continue" |

A path that cannot be read: the field's error state with the service's words.

**The Imports place** (`/import`). No nav item is active. Breadcrumb `WORKSPACES // IMPORTS // {name}`. List + detail; nothing is chosen until a press, except arriving from a new import, which opens it.

| Part | Content |
|---|---|
| `PageHead` lg | Overline `IMPORTS // 03`. Title "Imports". Actions: secondary "Import a folder" |
| List | One `ListRow` per import: title = `name`. Meta = the source path `//` `ago(created)`. Status = `READING`, `READY`, `Badge` live "SCANNING", `SCANNED`, `WRITTEN`, or `FAILED` in `critical-text`. Under the imports, `SectionHeader` "Scorecards" with count: one row per written workspace (`import_scores`), opening its scorecard. |
| Detail head | Overline `IMPORT // {source}`. Title = `name` |
| Step list (`Steps`, #32) | Five rows: 01 Snapshot and inventory, 02 Pre-pass, 03 Deep scan, 04 Review, 05 Write and score. Each shows `DONE`, `NOW`, `LATER` or `FAILED`. A press scrolls to the step. |
| The steps | Five folding sections (#26). The current one is open. The primary action belongs to the current step. |

| Step | Content |
|---|---|
| 01 Snapshot and inventory | `FieldRow`s: `SNAPSHOT`: `{n} FILES // {n} MARKDOWN // {n} LINKS // {commit}` (caption when so: "Uncommitted changes were left out."). `FORMAT`: the dialect, and what told Synapse so. `ACCOUNTED FOR`: `{accounted} OF {files}`, then `{typed} TYPED // {excluded} EXCLUDED // {unknown} UNKNOWN`. Before it is read: "Not read yet." |
| 02 Pre-pass | `FieldRow`s: `TO READ DEEPLY` (files). `SKILLS` (count). `ROUTING`: how skills are reached (routed, described, applied, invoked, bundled, named), and any that cannot be reached, by name. `RULE CHECKS`: one row per check with its severity mark and count |
| 03 Deep scan | Before: one line, "Read-only agents follow every path and link and record what they find." `FieldRow`s `PASSES`, `FILES`, `LIKELY TOKENS`. Primary "Scan". Text button "Skip scan" (a plain copy can be written without one). "Scan" opens the cost check: a `form` dialog with the same three numbers, two fields, "Stop each pass at ($)" and "Stop starting passes at ($)" (placeholder "No cap"), Cancel (focused) and primary "Start scan". During: one row per pass: its label, `{n} FILES`, and `WAITING`, live "READING", `COMPLETE`, `INCOMPLETE` (with its reason), `FAILED` or `NOT RUN`. Its cost when done. The status line shows `SCANNING // PASS 02 OF 05`. After: `FieldRow`s `FINDINGS` (and how many were taken back), `COVERED` (`{n} OF {n}`), `COST` (dollars and tokens), `PROBLEMS`. |
| 04 Review | The findings, below |
| 05 Write and score | `TextField` "Where it goes" (placeholder: the source's name with `-imported`. Helper "A full path to a new or empty folder, outside the original."). Primary "Write workspace". After: the scorecard, below, and the secondary "Open it" (disabled with its reason until another workspace can be opened). |

**Review of findings (step 04).**

| Order | Part | Content |
|---|---|---|
| 1 | `FilterChipGroup` single | `ALL n`, `WAITING n`, `ACCEPTED n`, `EDITED n`, `REJECTED n` |
| 2 | Sub-headers | "Domain: {name}" per domain, then "Across the workspace" |
| 3 | Rows | `leading` = the severity mark. Title = `summary`. Meta = `{category} // {first file}`. Status = your decision, or nothing while it waits. Phone swipes per [Y-02](#y-02-phone-chrome): no swipe decides. |
| 4 | A finding (peek. Pushed on a phone) | Overline `FINDING // {category} // {severity} // CONFIDENCE {level}`. Title = `summary`. "The fix it proposes": `proposed_fix`, and `KIND OF FIX`. "Evidence": each quote in a `CodeBlock` with `path:line` as its label, or "No quote: a rule check found it." "Where": the files. "Found by": `SOURCE` (a rule check or an agent) and the pass. Action row: primary "Accept". Secondary "Edit" (a `TextField` "The fix as you'd have it", then "Save"). Text button "Reject". Once decided: `YOUR DECISION` as a `FieldRow` and one secondary, "Undecide". |
| 5 | "Fixes for the original", after the review | One line: "{n} accepted. Their mechanical fixes can go back to the original as a branch for your review." (or "The original wasn't a git workspace, so its fixes are copied by hand."). Secondary "Send fixes back…", disabled with its reason when there is no git or nothing accepted. It opens a `ConfirmDialog` `question`: title "Send fixes back to {name}?", body today's words ("Fixes go back only through the original's own process. Your workspace gets a branch at the snapshot's commit, made beside your checkout so your work in progress is untouched; your hooks run as usual and nothing is pushed. An employer's workspace gets nothing from here."), a `RadioGroup` "Whose workspace is the original?" ("Mine: make a branch for my review", "An employer's: send nothing"), Cancel (focused) and the yes: "Make branch", or "Send nothing" for an employer's. After: `FieldRow`s `BRANCH`, `BASE`, `COMMIT`, `FILES`, `LEFT OUT`, and "Never pushed." |

**The scorecard.** One line: "9 of 12 gates pass", and beside it the count of failed gates at this source's write before, when there was one. Then a `Table` (#31): Gate (its number and name), Value, Target, and `PASS`, `FAIL` (`critical-text`) or `NOT MEASURED`. A row unfolds its examples and note. Every written workspace's scorecard is listed under "Scorecards" (`import_scores`). Today this is Health's "Create and import" tab.

**Phone.** Imports is pushed from the workspace sheet. The import is pushed with the one-line step folio (`STEP 03 // 05`, "Deep scan") and the same sections. A finding is pushed.

**States.** No imports: `EmptyState` (section 5.4) with "Import a folder". Reading the list failed: 4.0. A failed import: `Banner` critical at the top of the detail. A scan that did not start: "The scan didn't start: {the service's words}". Nothing written: "Nothing written: {the service's words}". Closing step 0 with a path typed: "Discard changes?" (4.0).

**Keys and screen reader.** The step list is an ordered list. The current step has `aria-current="step"`.

**Keeps and changes.** Keeps: the list of imports and coming back to one, all five steps, the cost said before the scan, accept / edit / reject / undecide, fix-back with its confirmation and its two answers, the scorecards. Changes: the imports picker (a select) becomes the list column. "New import" and "Import into this workspace" share one first step. Scorecards live here in place of Health.

**Data.** `imports`, `import_prepare`, `import_scan`, `import_findings`, `import_review`, `import_fixback`, `import_write`, `import_scores`.

---

### Y-24 Import into this workspace

**Job.** Bring another folder's files into the open workspace as one change that can be undone, after choosing what happens to each clash.

**Entry.** "Import a folder" with "Into {workspace}" chosen ([Y-23](#y-23-import-a-folder-as-a-new-workspace)). `/merge`.

**Flow.** 1. The service takes a read-only snapshot and plans where each file goes (`merge_plan`). 2. Read the plan by group. 3. Change any choice. 4. "Bring in": one proposal, applied whole. 5. Undo from the toast.

**Desktop layout.** One column, 720 px. No nav item is active. Breadcrumb `WORKSPACES // IMPORT INTO {workspace}`.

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

**States.** Planning: `Skeleton` sections under the head, with "Planning where each file goes". The plan failed: `EmptyState tone="critical"`, "Couldn't plan it.", the service's words, "Try again". Nothing to bring in: `EmptyState` (section 5.4). Apply failed: "Nothing written: {the service's words}", beside the primary. Leaving with a choice changed: "Discard changes?" (4.0).

**Keys and screen reader.** Section headers are buttons with their counts. Each `Select` is named by its file.

**Keeps and changes.** Keeps: the six groups, the per-item choices and their words, one proposal, undo. Changes: the folder is picked in the shared first step.

**Data.** `merge_plan`, `merge_apply`, `undo`.

---

### Y-25 New workspace

**Job.** Make a workspace that fits the person: six short questions, then every file shown before anything is written (journey 4).

**Entry.** "New workspace": the workspace menu, quick create, the command menu, first run ([Y-35](#y-35-first-run-and-blocked-states)). `/create`.

**Desktop layout.** List + detail, inside the shell. No nav item is active. Breadcrumb `WORKSPACES // NEW WORKSPACE`. The list column is the step list (`Steps`, #32). The detail column is the current step. Footer of the detail: secondary "Back", primary "Continue". On the last step, primary "Create workspace".

| Step | Title | Fields (labels as today) |
|---|---|---|
| 01 You | "A workspace for you" | One line: "Six short questions, then you see every file before anything is written. It goes into a new folder you pick." Fields: "Your name". "A short handle" |
| 02 Apps | "The AI apps you use" | "Apps": a chip per agent app, several can be on. Apps found on this device start on. "The one you use most": a `Select`. "Your devices": a field. |
| 03 Personas | "Work and personal" | "Whose workspace is it?": "Mine (personal, maybe some work)" or "For work only". "Work and personal": "Walled apart" or "Shared". "Your work, in a line". "What the work involves". "Personal interests". |
| 04 Skills | "What you work on" | One line: "Each domain becomes a skill written at your level." One folding block per skill: "Name". "Your level in it" ("Learning it for fun", "Know the basics", "Fluent", "Expert"). "Kind" ("A domain", "One job within a domain"). "Its domain". "What it does, and when to use it". "Phrases that should load it". "Seniority". A text button "Remove". Under the blocks: secondary "Add domain" and "Add job". |
| 05 Projects | "Projects" | "Your projects": one per line |
| 06 Preferences | "How you like to work" | "How replies should sound". "Who they're written for". "Never do these" |
| 07 Review | "Your workspace" | The plan (`create_plan`): `SectionHeader` "Files" with count, each row a path that unfolds its content in a `CodeBlock`. `SectionHeader` "The gate" with each gate's `PASS` or `FAIL`. `TextField` "Where it goes" (placeholder `/Users/you/Projects/{handle}-workspace`). `ToggleRow` "Make it a git repository with a first commit" (description: "Every change can be seen and undone." On by default) |

**After.** `create_write` runs. The detail shows the new workspace's scorecard ([Y-23](#y-23-import-a-folder-as-a-new-workspace)) and the secondary "Open it" (disabled with its reason until another workspace can be opened. The path is shown with a copy action).

**Phone.** One pushed screen per step: the one-line `Steps` folio under the top row (`STEP 02 // 07`), the fields stacked, and the primary `FloatButton extended` "CONTINUE" at the bottom right. Back is the top-left button.

**States.** A step with a missing required field: the field's error state on "Continue". Focus goes to it. Leaving with fields filled keeps what was typed until Synapse closes (decisions §10); coming back opens the step you left, with the caption "What you typed is kept until Synapse closes." The plan failed, or the gate fails: the Review step says which gate and why. "Create workspace" stays disabled, with the failing gate as its reason, while a gate that must pass fails. Nothing written: "Nothing written: {the service's words}".

**Keys and screen reader.** The step list is an ordered list with `aria-current="step"`. Later steps are disabled until reached. Enter in a one-line field goes to the next field, not the next step.

**Keeps and changes.** Keeps every step, field and choice. Changes: the row of step names becomes the step list. One primary per step.

**Data.** `create_plan`, `create_write`, `agent_apps` (to preselect apps), `import_scores`.

---

### Y-26 Ask first: an agent's call waits

**Job.** An agent wants to run a tool that may change something, for an identity whose rules say "ask first". The person has 2 minutes to say yes or no, without losing their place. No answer is a no.

**Entry.** It arrives by itself. Desktop: the needs-you block, first in its priority ([Y-04](#y-04-shell-notices-and-states)). Phone: the needs-you strip. With the window behind others: a system notification ([Y-34](#y-34-tray-and-notifications)). Each opens the same layer. No toast: a call is not finished.

**Flow.** 1. The block or strip shows what waits and the time left. 2. "Answer" opens the layer. 3. Read the call. 4. "Deny" or "Allow once". 5. A toast confirms. The layer closes when nothing is left.

**The arrival.**

| Where | Parts |
|---|---|
| Desktop, every screen | `NeedsYou`: title `AGENT ASKS // 01:42` (the soonest call's time; `// +1` when more wait). Body `{tool} on {service}`, as `{identity}`. Solid "Answer". |
| Phone | `Accessory` needs-you: meta `AGENT ASKS // 01:42`. Title `{tool} on {service}`. Action "Answer". It cannot be swiped away. |

**The layer** (`Dialog` `review`. A sheet on a phone).

| Order | Part | Content |
|---|---|---|
| 1 | Header | Overline `ASK FIRST // 02 WAITING`. Title "Waiting for your answer" |
| 2 | One line | "Each answer covers one call. No answer in 2 minutes is a no." |
| 3 | The first call: `AgentPrompt` (#44) | Overline `{service name} // 01:42`; under a minute `45 S`. Title: the tool, in mono, then "on {service name}". Line: "As {identity}, the identity your rules chose." A `CodeBlock` labelled `WHAT THE AGENT WROTE // NOT CHECKED` with the call's arguments (at most 400 characters), or "No arguments." "Deny" is the option marked `safe`: solid, with focus. "Allow once" is a text button. |
| 4 | The other calls | `SectionHeader` "Waiting on you" with count, then `ListRow`s: the tool and service, the identity, the time left, and a secondary "Answer" that makes it the prompt. When the first is answered, the next becomes the prompt. One yellow shape at a time. |

**After.** Toast "Denied: {tool} on {service}" or "Allowed once: {tool} on {service}". If the call was already gone: a line beside the buttons, "That call is no longer waiting."

**States.**

| State | What shows |
|---|---|
| Out of time | The prompt's overline reads `OUT OF TIME`, both buttons are disabled, and the call leaves the list at the next update |
| Nothing waiting (the layer opened from a stale notification) | `EmptyState` `ASK FIRST // 00`, "Nothing is waiting." |
| The app cannot answer (`reach` is off, not registered or blocked) | No block. Settings › Identities and access says why and how to fix it ([Y-32](#y-32-settings-connections)). |
| The answer failed | "Couldn't answer: {the service's words}" beside the buttons. The call stays |

**Gestures.** None. Approvals never run from a swipe. On a phone the prompt is the same `AgentPrompt`: "Deny" solid at full width, "Allow once" a text button under it.

**Keys and screen reader.** The layer opens with focus on "Deny". Enter presses the focused button only. Esc closes the layer and answers nothing. The timer text is `aria-hidden`; arrival and 60, 30 and 10 seconds left are announced (SNA9). The agent's words are marked as a quotation and are never rendered as anything but text.

**Keeps and changes.** Keeps: the 2 minutes, Deny first and as the default, the unchecked arguments shown as written, one answer per call, the answer toasts, the notification. Changes: the sheet becomes a dialog. The sidebar entry and the arrival toast become the needs-you block. The first call takes the needs-you look.

**Data.** `approvalsQuery` and the shell's `approvals_list` and `approvals_answer` commands (`lib/approvals.ts`, `timeLeftSpoken`).

---

### Y-27 Personas: edit, add, focus

**Job.** Besides the drawn list and detail: add a persona, change one, remove one, and say which persona this device works as.

**Entry.** The Personas nav item. Settings › You on a phone. "Manage" on Settings › Profile.

**The list.** The drawn rows. Real meta: `{n} ACCOUNTS // {how agents publish}`. The page head's `meta` names the persona in focus (`FOCUS // {label}`, or `NO FOCUS`), and its `actions` slot holds the secondary "New persona". Nothing is chosen until a press.

**The drawn detail, with real fields.**

| Order | Part | Content |
|---|---|---|
| 1 | `PageHead` md | Overline `PERSONA // {kind}` (Personal, Employer, Client, Other). Title = `label`. Status `Badge` "ACTIVE" on the persona this device is focused on (the drawn list's `ACTIVE`) |
| 2 | `Banner` (only for a real finding) | A finding from `access` that names this persona's identity: its title and detail, and its fix. The drawn "no device" banner shows only if the service reports it. |
| 3 | `FieldRow`s | `COMMITS AS`: `name // email`, or "No name set". `AGENTS PUBLISH`: "On a branch, for review" or "Straight to the main branch". `ACCOUNTS`: the count, action "SHOW" (the accounts under the rows: provider, login, state; each opens Settings › Accounts and repos). `COLOUR`: the colour's name with its swatch |
| 4 | Action row | Primary "Work as {label} here" (sets `persona.focus` on this device; toast "This device now works as {label}"). On the active persona: secondary "Stop focusing". Secondary "Edit". Overflow: Remove, Copy link. |

"Link a device" (drawn) is left out: devices cannot link yet (app spec).

**New and Edit** (`Dialog` `form`. A pushed form on a phone). Title "New persona" or "Edit {label}".

| Field | Control |
|---|---|
| "Name of the persona" | `TextField`. Placeholder "Acme, Freelance…" |
| "Kind" | `FilterChipGroup` single: Personal, Employer, Client, Other. Choosing Personal sets publishing to "Straight to the main branch". Any other sets "On a branch, for review". |
| "Commits as" | `TextField` |
| "Commit email" | `TextField`, email |
| "How agents publish" | Two `RadioRow`s: "On a branch, for review": "Agents open a pull request. Nothing reaches the main branch by itself." "Straight to the main branch": "Best for your own repos only." |
| "Colour" | A `FieldRow` with the colour's name and the action "CHANGE": a menu of five `NavItem`s with their `swatch` (#8): blue, green, amber, violet, rose, mapped to the swatches (#55). Helper: "Marks this persona's projects and accounts." |

Footer: in Edit, the text button "Remove persona" (asks first: "Remove {label}? Its accounts become unassigned." Cancel focused, "Remove", destructive). Cancel. Primary "Save" or "Create persona". Toasts: "{label} saved", "{label} removed, its accounts unassigned". Closing with typed text: "Discard changes?" (4.0).

In the app today persona writes wait on Stage 4: New persona, Save and Remove are disabled, each with its reason as a visible line (#37). Focus works now.

**Phone.** The drawn list. A row pushes the detail (not drawn): stacked `FieldRow`s. Top-right `edit`. Bottom row: primary `FloatButton extended` "WORK AS".

**States.** No personas: `EmptyState` (section 5.4). The workspace declares no identities: the same, with the body "This workspace declares no identities yet." Reading: `Skeleton` rows under the real head. A failed read: 4.0.

**Keys and screen reader.** The colour menu's rows are named by their colour. "ACTIVE" is part of the row's name.

**Keeps and changes.** Keeps: every field of the persona form, remove, the accounts link, focus. Changes: Personas leaves Settings for its own place (drawn). The focus choice leaves the profile menu for the detail, the page head, Settings' You group and the command menu. Persona cards become list + detail.

**Data.** Personas and accounts through `settings/store.ts` (from `access`), the `persona.focus` preference, `persona_save` and `persona_remove` when the service has them.

---

### Y-28 Agents: detail, connect, hosted

**Job.** See which agent apps are on this device, what each reads from the workspace, and connect or disconnect one with every change shown first. The drawn frames show live connections. The honest version is in the app spec (gap 10) and this brief fills in the rest.

**Entry.** An agent's item in the sidebar group. The Agents row in Settings' You group on a phone. `/agents?app=`.

**Desktop layout.** List + detail.

| Part | Content |
|---|---|
| `PageHead` lg | Overline `AGENTS // 02 FOUND`. Title "Agents". Overflow: "Check local model ports" (looks for local endpoints. They are not probed without this press) |
| List | `SectionHeader` "Found here" with count. `SectionHeader` "Not found here" with count. `SectionHeader` "Hosted" with count. A row: title = the app's `label`. Meta = `{n} ENTRIES PLACED // {n} PLACES READ`. Status = `CONNECTED`, `FOUND` or `NOT FOUND`. A hosted row: title = `title`. Meta = `CHECKED {date} // DUE {date}`. Status = `OK`, `DUE` or `PROBLEM` (`critical-text`). Nothing is chosen until a press. |
| Detail head | Overline `AGENT APP // {found or not} // {version}`. Title = `label` |
| `SectionHeader` "What it reads" with count | One row per location: the path in mono. Meta = `USER` or `MANAGED` `//` what it accepts `//` its size or entry count. Status = `MISSING` when it does not exist. `Badge` warning `OVER ITS LIMIT` when so |
| `SectionHeader` "How it's found" with count | One row per detection rule: the kind and value. Status = `FOUND`, `NOT FOUND` or `NOT TRIED`. The version. For an extension, the editors it is in |
| `SectionHeader` "Synapse's entries here" with count | Each entry Synapse placed in this app's config: its name, what it does in a few words, and `AS PLACED`, `CHANGED` or `MISSING` |
| Action row | Not connected: primary "Connect". Connected: secondary "Disconnect". |

**Connect** is a review use ([Y-09](#y-09-fixes-and-the-one-review-pattern)): `Dialog` `viewer`. Overline `CONNECT // {app}`. Title "Point {app} at this workspace". One line: "Your own lines are never edited. Disconnect puts each file back." One `DiffBlock` per file the plan writes (`surface_plan`). Primary "Connect" (`surface_install`). Cancel. When there is nothing to write: "It's all in place, or this app has nowhere it can be written." and only Close. **Disconnect** asks first: "Disconnect {app}? Each file goes back as it was." Cancel focused, "Disconnect".

**A hosted surface's detail.** Connectors and cloud environments sign in on the vendor's servers, out of Synapse's reach, so this is a checklist. Overline `HOSTED // {state}`. Title = `title`. "What to look at": `look`. `SectionHeader` "Repos it attaches" with count: a row per repo: the repo. Meta = `persona // identity // account`. A line with what it needs. Status = `REACHED`, `NOT REACHED` or `NOT CHECKED`. Problems as a `Banner` compact, warning. Caption: "Mixed personas are allowed: each repo keeps its own identity and walls." For a connector, two actions, each recording what you saw (`hosted_check` with its state): primary "It's off" and secondary "Still on". For a cloud environment, one: primary "Checked today". Caption under them: "This only records that you looked. It changes nothing at the vendor." `FieldRow`s `LAST CHECKED`, `DUE`.

**One link row at the list's end:** `FieldRow` `TOOLS IN EVERY APP`: "On" or "Off", action "CHANGE" (Settings › Agent tools and costs, [Y-32](#y-32-settings-connections)).

**Phone.** The drawn list. Every detail is pushed. Bottom row: the primary `FloatButton extended` with its word (CONNECT, or the hosted check's).

**States.** None found: `EmptyState` (section 5.4). Reading: `Skeleton` rows. The plan failed: "Couldn't plan it: {the service's words}". Nothing written: "Nothing written: {the service's words}".

**Keys and screen reader.** Result words are text. The diff regions are focusable.

**Keeps and changes.** Keeps: detection, locations, placed entries, connect and disconnect with a plan first, the hosted checklist, the model-ports check. Changes: Agent apps leaves Settings for the drawn Agents place. The keep-in-every-app switch and "Disconnect all" stay in Settings › Agent tools and costs.

**Data.** `agent_apps`, `agent_entries`, `surface_records`, `surface_plan`, `surface_install`, `surface_uninstall`, `hosted_surfaces`, `hosted_check`.

---

### Y-29 Settings frame

**Job.** Everything about the workspace, you, its connections and this device that a person can change by hand, findable in one list. The drawn Settings screen shows five settings; the app has sixteen sections. This brief is the frame that holds them all, built on `SettingsFrame` (#13, decisions §5). [Y-30](#y-30-settings-workspace-and-rules) to [Y-33](#y-33-settings-this-device) are the sections. Answers open question 5 of the app spec.

**Entry.** The Settings item at the sidebar's foot. ⌘,. The phone's top-right button. "CHANGE" links across the app. `/settings?section=`.

**The sections.** Twelve, in four overline groups (more than seven sections), plus the Plugins placeholder. The first is the drawn screen.

| Group | Section (id) | What it holds | From today's sections | Brief |
|---|---|---|---|---|
| Workspace | **Workspace** (`workspace`, opens first) | Upkeep, sources, imports, the workspaces on this device | Workspaces, Upkeep | [Y-30](#y-30-settings-workspace-and-rules) |
| | Rules and instructions (`rules`) | The files agents read | Rules & instructions | [Y-30](#y-30-settings-workspace-and-rules) |
| You | Profile (`profile`) | Name, email, persona in focus, sync and backup | Profile | [Y-31](#y-31-settings-you) |
| | Region and language (`region`) | Language, formats, time zone, other regions | Region & language | [Y-31](#y-31-settings-you) |
| | Appearance (`appearance`) | Theme and motion | Appearance | [Y-31](#y-31-settings-you) |
| | Notifications (`notifications`) | Which events tap you. Quiet hours | Notifications | [Y-31](#y-31-settings-you) |
| Connections | Accounts and repos (`accounts`) | Git accounts by provider | Accounts & repos | [Y-32](#y-32-settings-connections) |
| | Identities and access (`access`) | Identities, rules, activity | Identities & access | [Y-32](#y-32-settings-connections) |
| | Integrations (`integrations`) | MCP servers, CLIs, externals | Integrations | [Y-32](#y-32-settings-connections) |
| | Agent tools and costs (`agent-tools`) | Synapse's tools in agent apps. Cost limits | Agent costs, and the switch from Agent apps | [Y-32](#y-32-settings-connections) |
| `{profile.device}` (the computer's own name) | Device and security (`device`) | Start at login, lock | Device & security | [Y-33](#y-33-settings-this-device) |
| | About (`about`) | Version and updates | About | [Y-33](#y-33-settings-this-device) |

Two of today's sections become the drawn places: Personas ([Y-27](#y-27-personas-edit-add-focus)) and Agent apps ([Y-28](#y-28-agents-detail-connect-hosted)). The Plugins placeholder stays for now as a thirteenth row, last in Connections, showing one `EmptyState` (section 5.4); the recommendation is to leave it out until plugins exist (section 6.2, question 8). Old addresses still land: `personas` on /personas; `apps` and `agents` on /agents; `workspaces`, `upkeep` and `setup` on Workspace; `costs` on Agent tools and costs; `general` on Profile; `security` on Device and security.

**Desktop layout.**

| Region | Parts | Content |
|---|---|---|
| Status line | — | `SETTINGS // {section}`. Right: `{app name} {version}` (as drawn, from the update status) |
| Section list, 204 px | `SearchField` "Find a setting" (ten sections or more), then the four groups as overline `NavSection`s of `NavItem`s with icons | The field filters the list by a section's label, its keywords and its group, as today. No match: "Nothing matches “{words}”." The About item carries the square update mark when a build is ready. |
| Content, one column up to 720 px | The section head (#13): its title and one line on what it is for. Then `SectionHeader`s with `FieldRow`s and `ToggleRow`s, as drawn | — |

The drawn frame lays two columns of settings side by side. In the frame the content is one column; the drawn rows keep their look ([Y-30](#y-30-settings-workspace-and-rules)).

**A row.**

| Part | Content |
|---|---|
| `FieldRow` | Label in mono caps. The value or a control in the value slot. One text action at the end (`CHANGE`, `COPY`, `OPEN`). A `description` line when the label alone is not enough (#22) |
| `ToggleRow` | Label, one line of description, the `Switch` |
| Where it applies (D149) | In the row's `meta` slot, a small text button: `EVERYWHERE`, `ONLY FOR {persona}`, `ONLY ON THIS DEVICE` or `ONLY IN THE DESKTOP APP`, with `+1` after it when another place sets the value differently. It opens the scope menu. A setting that can live in only one place shows the words without a button. |

**Picking one of a few** (decisions §5). Up to four short choices: single-choice chips in the row. Choices that each need a sentence: `RadioRow`s. Five or more: a `CHANGE` action opening a menu (a sheet on a phone), with the current choice as the row's value. A choice whose number varies (personas) follows the same rule by its count.

**The scope menu** (`DropdownMenu`. A sheet on a phone). Overline "Where this applies". One radio row per place this setting may live. Then, when other places set it differently, overline "Set differently elsewhere": one row per place with its value, its place and the text action "RESET". Then, when the value here is this place's own: "Use the everywhere value here". A change is saved at once.

**Detail most people never need** sits under a folding `SectionHeader`, shut by default (#26): "How upkeep works", "Check a repo, and what this device holds", "For agents and files", "How the likely cost is worked out", "Quiet hours".

**Saving.** A switch, a chip or a menu choice saves at once. A text field saves on Enter or when focus leaves it. Success is silent. A failure puts the control back to its old value with one critical line beside it: "Couldn't save that: {the service's words}".

**Phone.** The top-right button pushes Settings, a screen with back and the title "Settings":

1. `SectionHeader` "You" (decisions §8): "Persona in focus", one `RadioRow` per persona (its kind as the description), then "No persona (ask each time)"; it sets `persona.focus` on this device at once. Then `NavItem`s Personas (count) and Agents (count found), each pushing its place.
2. The drawn rows, in their honest form: "Sources" (`FOLDER`, `GIT`) from Workspace. The drawn Checks and Notifications rows have no setting behind them and are left out (section 6.3).
3. "Find a setting", then the full section list as `NavItem`s in their groups. Each pushes its section: `TopBar` with back and the section's name; rows with `FieldRow` `size="stacked"`.

**Medium.** The section list is its own screen. A section is pushed from it, as list and detail are.

**States.** A control the service cannot serve yet: disabled with its reason as a visible line (#37). Reading: `Skeleton` rows under the real head. A failed read: 4.0.

**Keys and screen reader.** The section list is a `nav` named "Settings sections". The current one has `aria-current="page"`. Each control is named by its row's label. The scope button's name is "Where {setting} applies: {place}".

**Keeps and changes.** Keeps: grouping by what a person looks for (D150), one page pattern, the scope on every value (D149), Find a setting, disclosures, old addresses. Changes: sixteen sections become twelve and the placeholder, with two promoted to places and two pairs merged. Section names use "and". Cards with borders become rows on rules. Saves are silent.

---

### Y-30 Settings: Workspace and Rules

**Workspace** (the drawn screen). One line: "This workspace on this device: how it is kept up and where it lives."

| `SectionHeader` | Row | Control and words | Data |
|---|---|---|---|
| "Upkeep" | (caption) | "Keeps the workspace's hooks, rules and identities set up on this device." | — |
| | `ToggleRow` "Keep this device set up" | "Checks in the background, with no window open." | `upkeep.automatic` |
| | `FieldRow` `UPKEEP RUNS` | Chips "Every hour", "Once a day", "Once a week". Disabled while "Keep this device set up" is off, with the line "Turn on Keep this device set up first." | `upkeep.schedule` |
| | `ToggleRow` "Fix what's safe without asking" | "Only fixes that are backed up and can be undone. Anything touching identities, credentials, hooks or agent permissions waits for you." | `upkeep.fix_safe` |
| | `FieldRow` `STATUS` | "All set up", or "{n} changes wait for you". Then `LAST CHECKED {ago} // FOUND {n} // FIXED {n}`. Actions "CHECK NOW" and "DETAILS" | `upkeep.last`, `setup` |
| "Sources" | `FieldRow` `FOLDER` | The workspace's path, in mono. Action "COPY" ("Copied" for 2 s) | `workspace.path` |
| | `FieldRow` `GIT` | The remote, when there is one | `workspace.remote` |
| | `FieldRow` `PERSONA` | "Any persona" or one persona, by the choice rule ([Y-29](#y-29-settings-frame)) | `workspace.persona` |
| | `FieldRow` `FILES` | The count | `workspace.files` |
| | `FieldRow` `IMPORTS` | "{n} not yet written", or "None". Action "OPEN" (`/import`) | `imports` |
| "On this device" with count | One `ListRow` per other workspace | Title = its name. Meta = its path `//` `PERSONA {label}`. Trailing action "Open" (toast "{name} is open"). Overflow: Persona… (the persona menu), Import into this workspace, Copy path, Forget (asks first: "Forget {name}? Its files are untouched." Cancel focused, "Forget"; toast "{name} forgotten"). Header action "ADD": the "Add a workspace…" menu (Import a folder, New workspace). | workspaces |

Setup changes that agents asked for show in the needs-you block (priority 3, [Y-04](#y-04-shell-notices-and-states)); its "Review" opens Upkeep details.

Two honest notes. The drawn "Run checks" row and the "Agents may propose fixes" switch have no setting behind them and are left out (section 6.3): checks run on every change the service sees, and upkeep is a different schedule. In the app today the upkeep schedule, a workspace's persona and opening another workspace are not served, so those controls are disabled with their reason. Upkeep details is real.

**Upkeep details** (a pushed page: `SETTINGS // WORKSPACE // UPKEEP`). How upkeep works, and every step it can take (D147). No needs-you block here: it is the setup changes' own place.

| `SectionHeader` | Rows |
|---|---|
| "Asked by agents" with count | One row per request: title = why it was asked. Meta = `{from} // SETS UP` or `REMOVES` `{installer}` `// {ago}`. Actions "Preview" and "Dismiss". "No requests." |
| "Pinned rules" | `FieldRow` `PINNED AT`: the short commit, and whether it is on the main branch. Action "PREVIEW PIN" |
| "Drift" | The doctor's lines: a mark by level (drift, failed, missing, repaired, note) and its text. Where a line names an installer, the action "Preview". Header action "CHECK NOW". Caption: "Read-only: it compares what's installed here with the workspace's copies." |
| "Run an installer" | `FieldRow` `INSTALLER` with `CHANGE` (a menu of the workspace's installers). A `TextField` "Argument" (placeholder "Optional, such as codex"). Secondary "Preview". Caption: "A preview writes nothing." |
| "Running on their own" with count | Installers allowed to run when an agent asks: the name, when it was allowed, and `PAUSED: THE SCRIPTS CHANGED` when so. Action "Turn off". "None. Turn one on from an installer's preview." |
| "Recent runs" with count | The time. The label. `BY YOU` or `ON ITS OWN`. `OK` or `FAILED`. A row unfolds its output in a `CodeBlock`. |

**An installer's preview** is a review use ([Y-09](#y-09-fixes-and-the-one-review-pattern)): `Dialog` `viewer`. Overline `INSTALLER // {name}`. Title = its label. "Changes": the plan in a `DiffBlock`. Caption: "Each change is backed up first." For an installer that shapes identities, credentials, hooks or agent permissions, a `Banner` compact, warning: "This one always waits for your click." For the others, a `ToggleRow` "Let it run when an agent asks". Cancel. Primary "Apply". The approval covers exactly the change shown. Toast "{label} applied". When there is nothing to change: "Nothing to change." and only Close. When the workspace's installers cannot take approvals from the app: a `Banner` info says so and "Apply" is absent.

**Rules and instructions.** One line: "What every agent reads before it works here. Press one to edit it; it saves as you type."

| Order | Part | Content |
|---|---|---|
| 1 | `SearchField` | "Filter". No match: "No rule files match." |
| 2 | One `SectionHeader` per reader | The workspace's rules. What each agent app adds. How you like to work |
| 3 | `ListRow`s | Title = the file's name. Meta = its path. Action "EDIT" |
| 4 | Folding header "Where rules come from" | "Every agent reads the workspace's AGENTS.md first. An app's own file adds to it and never overrides a wall." A link to Knowledge. |

"EDIT" opens the file as a peek with the editor ([Y-13](#y-13-editing-a-file)) and "Open in Knowledge". Caption in the peek: "Saves as you type. If it changes elsewhere, you get both versions to merge."

**Phone.** Stacked rows. Upkeep details, a preview and the rule editor are pushed screens.

**States.** No installers in the workspace: Upkeep details shows "This workspace has no installers." Reading: `Skeleton` rows. A run that failed: its row reads `FAILED` and unfolds its output.

**Keeps and changes.** Keeps: every row, a persona per workspace, every step of setup approvals (D147), the rule files and their editor. Changes: Workspaces and Upkeep share one section. The schedule reads as upkeep's, not the checks'. The installer preview joins the review pattern. The rule editor opens as a peek.

**Data.** `setup`, `setup_plan`, `setup_apply`, `setup_permit`, `setup_dismiss`, `tool_run`, `files`, `file`, `save`, `imports`. Upkeep and workspaces through `settings/store.ts`.

---

### Y-31 Settings: You

Four sections. Every row carries its scope ([Y-29](#y-29-settings-frame)).

**Profile.** One line: "You, as every copy of the app knows you."

| `SectionHeader` | Row | Control and words | Key and scope |
|---|---|---|---|
| (head block) | `InitialTile` L with your initials. Your name. "On {device}, signed in to the computer as {user}" | — | `profile` |
| "About you" | `FieldRow` `NAME` | `TextField`. Description: "How the app greets you. Each persona keeps its own name for commits." | `profile.name`, everywhere |
| | `FieldRow` `EMAIL` | `TextField`, email. Description: "Where the app may reach you. Not shared with agents." | `profile.email`, everywhere |
| "Persona in focus" | `FieldRow` `ON THIS DEVICE` | "No persona (ask each time)" or a persona, by the choice rule. Description: "A repo's owner always decides its persona. Focus only picks the default." | `persona.focus`, device or app |
| | `FieldRow` `YOUR PERSONAS` | The count. Action "MANAGE" (Personas) | — |
| "Sync and backup" | `FieldRow` `SYNC BETWEEN YOUR DEVICES` | "Not linked yet", disabled with its reason as a visible line | — |
| | `ToggleRow` "Keep a backup in {workspace}" | "Import this workspace on a new account and your preferences come with it." | `prefs_backup_status` |
| | `FieldRow` `BACKUP` | "Backed up {ago}" or "No backup yet." Actions "BACK UP NOW" and "RESTORE WHAT'S MISSING". Under it, the choice made for this workspace ([Y-04](#y-04-shell-notices-and-states)) | `prefs_backup_now`, `prefs_choose` |

**Region and language.** One line: "Your language, your formats and where you are can each be different."

| `SectionHeader` | Row | Control |
|---|---|---|
| "Preview", first, on `surface-raised` | Seven `FieldRow`s: `DATE`, `SHORT`, `TIME`, `NUMBER`, `MONEY`, `WEEK`, `UNITS`, then `ALSO` (the other regions' time and money) | They change as the choices below change |
| (one row) | `FieldRow` `I'M IN` | `CHANGE`: a menu of regions, then "USE". Description: "Fills in formats, currency, units and time zone. Your language stays." Toast "Set up for {region}" |
| "Language" | `FieldRow` `LANGUAGE` | `CHANGE` menu. Description: "The app's own words are English for now." |
| "Formats" | `FORMATS FROM` and `CURRENCY` (`CHANGE` menus). `CLOCK`: chips "12-hour (2:30 PM)", "24-hour (14:30)". `WEEK STARTS ON` and `MEASUREMENTS`: chips | — |
| "Where you are" | `FieldRow` `TIME ZONE` | `CHANGE` menu. Description: "It can differ from your formats." |
| "Other regions" | One row per region: its name. Meta = its time zone. A `close` button "Remove {region}". Then "ADD REGION" (a menu) | — |
| Folding header "For agents and files" | "Files never change: dates stay YYYY-MM-DD, numbers plain." | — |

**Appearance.** One line: "How the app looks."

| Row | Control | Key |
|---|---|---|
| `FieldRow` `THEME` | Chips "System", "Stone", "Graphite" (decisions §5). Their tooltips: "Follows this computer", "Light", "Dark". | `appearance.theme`, any scope |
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

**States.** As [Y-29](#y-29-settings-frame). A backup that fails: "Couldn't use those preferences: {the service's words}" beside its buttons.

**Keeps and changes.** Keeps: every setting, its key and the places it may live. Changes: the Region preview leads its section. The theme's choices are named System, Stone and Graphite. Short choices become chips; long lists open from CHANGE.

**Data.** `prefs`, `set_pref`, `profile`, `settings`, `set_region`, `prefs_backup_status`, `prefs_backup_now`, `prefs_choose`.

---

### Y-32 Settings: Connections

Four sections.

**Accounts and repos.** One line: "The accounts agents use to reach your repos. Each works for one persona."

| Order | Part | Content |
|---|---|---|
| 1 | Action in the section head | Secondary "Add account" (it attaches an account that exists) |
| 2 | `Banner` critical (only when a sign-in expired) | "{login}'s sign-in to {host} expired. Agents can't reach its repos." Action "Sign in" (decisions §4: one broken connection while the rest works) |
| 3 | `Banner` compact, warning (only when so) | "{n} accounts belong to no persona, so no agent will use them." |
| 4 | One `SectionHeader` per provider, with count | GitHub, GitLab, Bitbucket, Azure DevOps, Self-hosted Git |
| 5 | An account row | Title = the login. Meta = `{host} // {owners it reaches} // PERSONA {label}`. Status = `CONNECTED`, `SIGNED OUT ON THIS DEVICE`, or `SIGN-IN EXPIRED` in `critical-text`. Trailing action "Sign in" when it is signed out or expired. Overflow: Persona… (a menu, "No persona" first), where the token is kept (words only), Sign out on this device, Remove account (asks first: "Remove {login}?" Cancel focused, "Remove"). |
| 6 | `SectionHeader` "Connect another provider" | One row per provider with no account: its name. Meta = what it reaches. Action "ADD" |
| 7 | Folding header "Check a repo, and what this device holds" | Today's diagnostics, read-only: "Needs attention" (each finding with its fix as a `CodeBlock` to copy and run in your own terminal). "This device". "Identities". "Which identity each owner gets". "Rules and walls". "Held on this device" (account names only, never a token). And "Ask for a connection": fields "Repo" and "Handed to", secondary "Ask", and the answer as `FieldRow`s (`REPO`, `OWNER CLASS`, `RULE`, `COMMITS AS`, `CREDENTIAL ROUTE`, `WHY`). Caption: "It names the connection and hands out no token." |

**Add account** (`Dialog` `form`. A pushed form on a phone). Provider chips. "Server address" (for a self-hosted or company server). "Username". "Works for" (a persona, by the choice rule. Helper: "An account works for one persona, so an agent on one side never reaches the other's repos."). "Organizations and users it reaches" (placeholder `acme-corp, acme-labs`. Helper: "Leave empty to fill in after you sign in."). Cancel. Primary "Sign in with {provider}" (`launch`, today's words). Toast "{login} on {host} connected". No token is ever shown.

**Identities and access.** One line: "Which account may act for each repo is decided by your rules, never by the agent asking." Views under the head: `Identities`, `Rules`, `Activity` (kept in the address as `tab`).

| View | Content |
|---|---|
| Identities | Caption: "This device is {class} in the policy." A `FieldRow` `ASK FIRST`: "Ready", or why the app cannot answer waiting calls and how to fix it. Action "CHECK AGAIN". Then one row per identity: title = its id. Meta = `{class} // {account}`. A line with its state: "Signs in", the error in words, or "Not checked yet". A line with what is on this device: the token (kept, held, locked or none) and the SSH key. Actions: "Connect" or "Reconnect". "Remove" (asks first: "Remove {id} from this device? Your rules stay." Cancel focused, "Remove"; toast "{id} removed from this device"). An identity the app cannot connect shows the button disabled with its reason as a visible line ("Not on this device", "Waits for signed builds"). When the access process is off: a `Banner` compact, warning, "Connecting needs the access process.", with the fix in one sentence. |
| The sign-in, under the identity's row | With a code: "Go to {address} and type this code." A `FieldRow` `size="display"`: `CODE`, the code in `type-code-display`, action "COPY". A text button "Open page". A line with a `Spinner`: "Waiting for {provider}". In the browser: "Finish signing in in your browser." and "Open sign-in page". Done: "Signed in as {account}. The access process keeps it." and the toast "{id} is connected". Failed: the reason in `critical-text` and "Try again". |
| Rules | "Problems" with count, as a `Banner` critical with one line each. "Rules": a `Table`, most specific first (a repo, then an owner, then a host). "Walls": rows with `locked`. Caption "Always on. No rule and no override can cross them." "Devices": which classes of identity each device may hold. This device is marked. "Try a request": chips "A repo", "A service", "Outside a repo". The fields for that kind. "From the folder" (optional). Secondary "Decide". The answer: one line, "Released: {identity}" or "Refused: {why}", then each step of the decision as an ordered list. Caption: "Nothing is handed out and nothing is logged." With no policy: `EmptyState` (section 5.4). Rules are edited as text: text button "Open policy". |
| Activity | Chips `ALL`, `REFUSED`, `GRANTED`. `FieldRow` `IDENTITY`: "Every identity", `CHANGE` (a menu). A `Table`: time, outcome, identity, what it was for. A `Badge` "OVERRIDE" where one applied. Refusals first. Empty: "No decisions yet." and "Each time git, gh or an agent asks for a credential, the decision is recorded here." No match: "Nothing matches." |

**Integrations.** One line: "Every MCP server and CLI your agents reach your accounts through. No token is ever shown."

| Part | Content |
|---|---|
| One `SectionHeader` per persona, with count | A row per connection: title = its name. A `Badge` `MCP` or `CLI`. Meta = `{service} // {identity} // {account}`. Status = `WORKING`, `NEEDS A FIX` (`critical-text`) or `NOT CHECKED YET`. A press unfolds: the problem in words, `TOOL POLICY`, `PLACED IN` (which agent apps), `ENDPOINT`. Caption when so: "Employer connections show only on a device that allows them." |
| `SectionHeader` "Externals" with count | Caption: "Other people's MCP servers, CLIs and skill packs this workspace uses, pinned exactly." A row per external: its id. Its kind. `OK`, `MISSING` or `DRIFT`. Overflow: Update (with a field "to", placeholder "latest"), Roll back, Install here, Remove (with a field "Why it's removed"). Header action "ADD": chips "npm" or "git URL", its address, "Its id here", "What it's for". Each of these ends in "Review". |
| The review of an external's change | A review use ([Y-09](#y-09-fixes-and-the-one-review-pattern)), `Dialog` `review`: the plan's steps as rows. `PIN`. Warnings. Caption "Apply makes exactly these changes, with this pin. If anything changed since, it's refused and you review again." Cancel. Primary "Apply". Toast "{id} updated" (or installed, rolled back, removed). A refusal: "Not applied: {the service's words}" beside the primary. |
| States | No manager: "This workspace has no externals manager, so there's nothing to manage here." Not trusted: a `Banner` compact, warning: "The externals manager runs only once you trust it at its current version, since it installs other people's code." with the command in a `CodeBlock`. Planning: "Asking the manager for its plan". |

**Agent tools and costs** (`agent-tools`). One line: "What Synapse keeps in your agent apps, and what an agent run may spend."

| `SectionHeader` | Row | Control and words |
|---|---|---|
| "Tools in every agent app" | `ToggleRow` "Keep Synapse's tools in every agent app" | "They go into each app found here, and back in when an app is new or an entry goes missing, every 5 minutes. Each file is backed up first." (`agent_tools_keep`; D197: this switch is the only approval) |
| | "Configs with placed entries" with count | A row per config file: its path. Its entries. `AS PLACED` or `CHANGED`. When placing needs your own terminal, the command in a `CodeBlock`. "None placed yet." |
| | Text button "Disconnect all", destructive | Asks first: "Take every entry out, and turn keeping off?" Cancel focused, "Disconnect all" (`agent_tools_remove`) |
| "Cost limits" | `FieldRow` `EACH FILE` | A dollar field. Description: "A file that reaches its limit stops." |
| | `FieldRow` `EACH RUN` | A dollar field. Description: "Once the run reaches its limit, the files left aren't started." A value of zero or less: the field's error, "A limit is an amount over $0." |
| Folding header "How the likely cost is worked out" | Text | "The same for every agent. Tokens are counted from the files a run reads and writes. Dollars are a range for each million tokens." with the two rates and one worked example (`lib/cost.ts`) |

**Phone.** Each section is a pushed screen. Tables become `ListRow`s: the first column is the title, the rest join the meta line.

**States.** Reading: `Skeleton` rows under the real head. A failed read: a critical `Banner` with "Try again" above the last good content, or `EmptyState tone="critical"` with nothing to show (4.0).

**Keys and screen reader.** The sign-in code is one string, read character by character, with a copy button beside it. Status words are text. Each views row is a tab list.

**Keeps and changes.** Keeps: every account, identity, rule, wall, the tester, the log, every connection and every external's action. No token is ever shown. Changes: tabs become views. The sign-in uses the display Field Row for its code. Agent costs joins the keep-tools switch in one section. An expired sign-in raises a Banner.

**Data.** `access`, `access_resolve`, `access_identities`, `access_rules`, `access_explain`, `access_activity`, the shell's identity commands (`lib/identities.ts`), `integrations`, `externals_plan`, `externals_apply`, `agent_entries`, `agent_tools_keep`, `agent_tools_remove`, the cost preferences.

---

### Y-33 Settings: This device

The group is titled with the computer's own name (`profile.device`), decisions §5.

**Device and security.** One line: "What only this computer can decide. Everything else follows your profile."

| `SectionHeader` | Row | Words |
|---|---|---|
| "This computer" | `FieldRow` `NAME` | `profile.device`. Description: "As the system names it." No action. |
| | `FieldRow` `THIS APP` | "Desktop app". Description: "Settings set only for the desktop app apply here, not in the menu bar or the command line." |
| | `ToggleRow` "Start when you sign in" | "Keeps the workspace checked with no window open. It runs as you, never as an administrator." (`autostart`) |
| "Security" | When the app can lock: `FieldRow` `LOCK`: "Unlocks with {method}. Locks after {n} minutes idle." The locked app then uses the focus frame as Lockdown F1 draws it (cross-app finding 6). | `settings.lock` |
| | When it cannot yet: `ToggleRow` "Lock with Touch ID or Windows Hello", disabled with its reason as a visible line | "Arrives once the app is signed. Until then nothing is locked, and saved fixes aren't encrypted." |

**About.** Unicron's update rows, as Field Row and Toggle Row (contract 5.1a), in the update kit's words (decisions §3).

| Row | Content |
|---|---|
| `UpdateStatusRow` | The version. Where updates come from. One status line. "Check for updates". "Restart to update" when a build is ready, else "Reload app" (browser). An error from a press shows under the buttons. Note under "Restart to update": "Restarting closes the app and its background service, then opens both again." |
| `AutoCheckSwitch` (only when updates are on) | "Check for updates automatically" |
| The release page link | Opens in the browser |

The square update mark on the Settings item, its rail item, the About item and the phone's top-right button ([Y-01](#y-01-desktop-shell)) leads here.

**Phone.** Stacked rows.

**States.** Reading: `Skeleton` rows. A check for updates that fails: its line under the buttons, as the kit does.

**Keeps and changes.** Keeps every row. Changes: the look, and the device group's name.

**Data.** `settings`, `profile`, `autostart`, `lib/updates.ts` (`release`).

---

### Y-34 Tray and notifications

**Job.** With no window open: say whether the workspace is fine, what waits on you and what is next. This is the service's native menu and the system's notifications. No Unicron part is used. The brief sets words, order and where each line opens.

**Entry.** The tray or menu-bar icon. A notification.

**The icon.** Five states, each with its own shape so it never rests on color: a tick (no issues), a bar (medium or low issues), an exclamation mark (critical or high), a square (locked), an outline (the workspace cannot be read). The colors stay as today: they follow the system's convention for a status icon, not the app's theme (section 6.2, question 19).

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

Today's disabled "Lock" line stays after "Open" until Sean answers. The recommendation is to leave it out until locking works (section 6.2, question 7). The tooltip stays: the workspace, the checks in words, then what waits on you.

**Notifications.** One kind of thing per notice, never the workspace's own text unless Settings asks for details and the service is unlocked (as today).

| Event | Title | Opens |
|---|---|---|
| A fix is ready | "A fix is waiting for review" | Its review ([Y-09](#y-09-fixes-and-the-one-review-pattern)) |
| A file was set aside for you to choose | "A file was set aside" | The file's merge ([Y-13](#y-13-editing-a-file)) |
| An account or setup problem | "Something needs your attention" | Settings › Identities and access, or Upkeep details |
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

**First run** (`AppFrameFocus`, #1: no sidebar, no tab bar, the lockup at the top of the 432 px column, one primary per step). While first run has one step it shows no folio; with three it shows `STEP 01 // 03` and so on.

| Step | Shows when | Head | Body | Primary / other |
|---|---|---|---|---|
| Connect your agents | Once per device, after the first good read of a workspace, when agent apps are found and none has Synapse's entries. Remembered with a device-scoped preference (`onboarding.agents`). | No folio today (`STEP 02 // 03` once three steps exist). Title "Connect your agents." | One line: "Synapse found these on this computer. Connecting lets each one read this workspace's rules and skills." One `ListRow` per app found: its label; meta = what will be placed. Then a `ToggleRow` "Keep them connected", **off**: "Synapse then writes its entries into new apps by itself, every 5 minutes. Turn it off any time in Settings › Agent tools and costs." Turning it on here is D197's approval. | Primary "Connect {n} apps" (the review of [Y-28](#y-28-agents-detail-connect-hosted) for all of them, in a `viewer` dialog). Text button "Not now" |
| Pick a workspace (when `workspace_open` exists) | No workspace on this device | `STEP 01 // 03`. Title "Point Synapse at a folder." | The drawn empty state's line: "It reads the harness, finds the skills, and builds your checks." A `TextField` "The folder's full path". | Primary "Open it". Text buttons "Import a folder" ([Y-23](#y-23-import-a-folder-as-a-new-workspace)) and "New workspace" ([Y-25](#y-25-new-workspace)) |
| Preferences (when the workspace brings its own) | As [Y-04](#y-04-shell-notices-and-states) | `STEP 03 // 03`. Title "Which preferences do you want here?" | The list and the three choices of [Y-04](#y-04-shell-notices-and-states) | Primary "Use these" |

After the last step the app opens on Overview. "Not now" also goes there. The step does not come back by itself, and Agents holds the same action.

**Blocked states.** Each is one `EmptyState`: in the focus frame when the shell cannot draw, in the content when it can.

| State | Where | Overline, title, body, action |
|---|---|---|
| The service is not running and could not be started | Focus frame, `tone="critical"` | `SERVICE // NOT RUNNING` · "Synapse's service isn't running." · The service's own words, such as "Its program isn't beside the app." · "Try again" |
| The workspace cannot be read | Content, with the sidebar, `tone="critical"` | `{workspace} // NOT READ` · "Couldn't read the workspace." · The service's words · "Try again" |
| Nothing in the workspace yet | Content | As drawn (Workspace — Empty) |
| No place at this address | Content. No nav item active | `NOT FOUND` · "There's no place at this address." · "Pick a place in the sidebar." · "Open Overview" |
| An item a link named is gone | The detail column | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| The graph cannot be drawn | The stage | [Y-15](#y-15-graph) |

**Phone.** The same screens. The primary is a full-width `Button` at the foot.

**Keys and screen reader.** Each blocked state's title is the page's heading and takes focus. "Try again" is the only button.

**Keeps and changes.** Keeps: every error's own words. Changes: errors that were a line of text become a state with one action. First run is new and uses only calls that exist.

**Data.** `agent_apps`, `agent_entries`, `surface_plan`, `surface_install`, `agent_tools_keep`, `prefs`, `set_pref`, `overview`.

## 5. Copy

The fewest words that work. Sentence case for titles, buttons and body. Mono caps (set by the type role, not typed in caps) for overlines, labels, status words and meta lines. Every place the app's name appears reads it from `brand/brand.json`; "Synapse" below stands for that value. Every string with a count goes through `counted()`. Each brief holds its own button words, toasts and lines. The shared word rules are decisions §12: "New {thing}" starts a create flow, "Add {thing}" attaches something that exists, "Create {thing}" is a form's yes, no "Make", no articles in button words, "Try again" everywhere, and toasts have no full stop.

### 5.1 Words that change across the app

| Today | Now | Why |
|---|---|---|
| Home | Overview | As drawn |
| Health. Issues | Checks. Failing checks | As drawn |
| Library | Knowledge | As drawn |
| Domains & skills | Skills | As drawn |
| Agent apps | Agents | As drawn |
| Accept / Reject. Apply / Dismiss (a proposal) | **Approve / Reject** | One pair of words for every change that is written (decisions §12) |
| Drafted, waiting for your review | Ready to review | Shorter |
| Fixes the app makes | Synapse can fix | Says who |
| Fixes Claude can draft | An agent can fix | Not tied to one agent |
| Refresh the index | Check again | Says what it does for the person |
| Harnesses → Checks (tab) | Checkers | Not confused with the Checks place |
| Harnesses → Agent gates | Gates | Shorter |
| Health → Create and import (tab) | Scorecards, inside Imports | Lives with what it scores |
| Import as a new workspace. Import into this workspace | Import a folder (then a choice), under "Add a workspace…" | One entry, as drawn; every switcher ends with "Add a …" (decisions §7) |
| Create a new workspace | New workspace | Decisions §12 |
| Waiting for you (an agent's call) | Ask first | The name Settings already uses |
| Branch and review. Commit directly | On a branch, for review. Straight to the main branch | Plain words |
| Light. Dark | System, Stone, Graphite | The themes' names (decisions §5). The tooltip says light or dark |
| Switch to dark (command) | Theme: System, Stone, Graphite | The same three words |
| Checked: it's off (a hosted connector) | It's off | Shorter; "Still on" and "Checked today" stay |
| Approve. Revoke (a checker) | Trust this version. Stop trusting | Not confused with approving a change |
| Persona focus (profile menu) | Work as {label} here | Says what it does |
| Agent costs (section) | Agent tools and costs | It also holds the keep-tools switch |
| Region & language, Accounts & repos and the other "&" names | "and" | Decisions §5 |
| Next (a step) | Continue | Decisions §4 |

### 5.2 Names to keep exactly

Never re-cased, shortened or translated: a check's name (`identity.unique`), ids of proposals, runs, imports, asks and work items, file paths, tool and installer names, harness ids and titles, persona labels, agent app labels (Claude Code, Codex, Cursor), provider names (GitHub, GitLab, Bitbucket, Azure DevOps), the workspace's name, the computer's name, baton field names as the workspace writes them, an agent's own words (always shown as a quotation). None of these goes in a button label.

### 5.3 Page heads

| Place | Overline | Title |
|---|---|---|
| Checks | `CHECKS // 06 FAILING` | Checks |
| Fixes | `FIXES // 03 WAITING` | Fixes |
| Tools | `TOOLS // 03` | Tools |
| Graph | `KNOWLEDGE // 1,204 NOTES` | Knowledge (the view says Graph) |
| Runs | `RUNS // 12` | Runs |
| Checkers | `CHECKERS // 05` | Checkers |
| Gates | `GATES // 03 AGENTS` | Gates |
| Personas | `PERSONAS // 03`, meta `FOCUS // {label}` | Personas |
| Agents | `AGENTS // 02 FOUND` | Agents |
| Projects | `PROJECTS // 07` | Projects |
| History | `HISTORY` | History |
| Imports | `IMPORTS // 03` | Imports |
| Import into this workspace | `IMPORT INTO {workspace} // {format}` | The source folder's name |
| New workspace | `NEW WORKSPACE // STEP 02 OF 07` | The step's title |
| Search | (none. The field leads) | — |
| Settings sections | (the frame's section head, #13) | The section's name, then one line |

### 5.4 Empty states

Each is the `EmptyState` component: overline, title, one line of body, at most one action. No illustration. An empty list's overline is `{NAME} // 00` (decisions §9); a word overline is only for a state that is not empty.

| Brief | Overline | Title | Body | Action |
|---|---|---|---|---|
| Every list + detail, nothing chosen (4.0) | The section (`SKILLS`, `PROJECTS` …) | Nothing open. | Pick a {skill} to see it here. | — |
| [Y-02](#y-02-phone-chrome) Now sheet | `NOW // 00` | Nothing needs you. | Nothing is running either. | — |
| [Y-05](#y-05-search-and-the-command-menu) Search | `SEARCH // 00` | Nothing matches. | Try fewer words, or another kind. | — |
| [Y-07](#y-07-checks-groups-severity-and-states) Checks | `CHECKS // 00` | Nothing is failing. | {n} files checked at {time}. | Check again |
| [Y-09](#y-09-fixes-and-the-one-review-pattern) Fixes | `FIXES // 00` | No fixes to review. | When a check has a fix, it shows here as a change to approve or reject. | — |
| [Y-10](#y-10-check-tools) Tools | `TOOLS // 00` | No workspace tools. | Doctor, the harness and the nightly rebuild show here once the workspace has a tool.json for each. | — |
| [Y-11](#y-11-skills-domains-contract-document-load-set) Skills | `SKILLS // 00` | No skills yet. | A skill shows here once the workspace has a SKILL.md for it. | — |
| [Y-11](#y-11-skills-domains-contract-document-load-set) A skill that is gone | `SKILLS // NOT FOUND` | No skill by this name. | It may have been renamed or removed. | Back to Skills |
| [Y-15](#y-15-graph) Graph, no files | `GRAPH // 00` | Nothing to draw yet. | The graph draws the files the index can type. | — |
| [Y-15](#y-15-graph) Graph, no WebGL | `GRAPH // CAN'T DRAW` | This computer can't draw the graph. | The list has the same files and links. | Show list |
| [Y-16](#y-16-harnesses-runs-checkers-and-gates) Harnesses | `HARNESSES // 00` | No harnesses yet. | A harness says what good work looks like here, so the gate can check it. | — |
| [Y-16](#y-16-harnesses-runs-checkers-and-gates) Runs | `RUNS // 00` | No runs yet. | A run starts when an agent checks its work against a harness. | — |
| [Y-17](#y-17-projects-list-and-project) Projects | `PROJECTS // 00` | No projects yet. | A project shows here once its folder has a SESSION-STATE.md. | — |
| [Y-22](#y-22-history) History | `HISTORY // 00` | Nothing has happened yet. | Runs, check results and overrides show here as they happen. | — |
| [Y-22](#y-22-history) Overrides | `OVERRIDES // 00` | No overrides yet. | Each time you let an agent past a workspace check shows here, with your reason. | — |
| [Y-23](#y-23-import-a-folder-as-a-new-workspace) Imports | `IMPORTS // 00` | Nothing imported yet. | Point Synapse at a folder. It reads a copy and changes the original only with a branch you ask for. | Import a folder |
| [Y-24](#y-24-import-into-this-workspace) Nothing to bring in | `IMPORT // 00` | Nothing new to bring in. | Everything in that folder is already here, or held back. | — |
| [Y-26](#y-26-ask-first-an-agents-call-waits) Ask first | `ASK FIRST // 00` | Nothing is waiting. | When an agent asks first, its call shows here. | — |
| [Y-27](#y-27-personas-edit-add-focus) Personas | `PERSONAS // 00` | No personas yet. | A persona is one side of your work, with its own name, accounts and rules. | New persona (disabled with its reason until personas can be saved) |
| [Y-28](#y-28-agents-detail-connect-hosted) Agents | `AGENTS // 00` | No agent apps found here. | Install one on this computer, then check again. | Check again |
| [Y-32](#y-32-settings-connections) Integrations | `INTEGRATIONS // 00` | No connections yet. | MCP servers and CLIs show here once your policy names them. | — |
| [Y-32](#y-32-settings-connections) No policy | `ACCESS // NO POLICY` | No policy yet. | Rules decide which account acts for each repo. | Open policy |
| [Y-29](#y-29-settings-frame) Plugins | `PLUGINS // LATER` | Plugins aren't here yet. | Installed plugins, what each may do and their updates will show here. | — |
| [Y-35](#y-35-first-run-and-blocked-states) Service down | `SERVICE // NOT RUNNING` | Synapse's service isn't running. | (the service's own words) | Try again |
| [Y-35](#y-35-first-run-and-blocked-states) Workspace not read | `{workspace} // NOT READ` | Couldn't read the workspace. | (the service's own words) | Try again |
| [Y-35](#y-35-first-run-and-blocked-states) No such place | `NOT FOUND` | There's no place at this address. | Pick a place in the sidebar. | Open Overview |

### 5.5 Status words

One word or two, mono caps, never color alone.

| Where | Words |
|---|---|
| Severity (tooltip and screen reader) | Critical · High · Medium · Low · Info |
| A check row | `{n} ISSUES` · FIXING · FIXED · NEEDS A LOOK |
| A proposal | REVIEW · APPLIED · UNDONE · REJECTED · REPLACED |
| A file in a diff | ADDED · MODIFIED · DELETED · RENAMED |
| A run (tool, fix) | RUNNING · PASSED · FAILED · DONE · STOPPED · NOT RUN |
| A harness run | PASSED · FAILED · DECIDE. A criterion: PASS · FAIL · UNKNOWN · NOT RUN |
| A checker | BY ITS MERGE · BY YOU. Calibration: DUE · UP TO DATE · ROUNDS OFF |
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
| A file | READ-ONLY |
| Saving | SAVED · UNSAVED · SAVING · WAITING · NOT SAVED |

## 6. Decisions changed and questions for Sean

### 6.1 Recorded decisions and what happens to them

Each change needs a new row in `docs/plan/decisions.md` (the next free ID is D216), written as "Proposed 2026-11-13, for Sean's review". The repo's rule: a decision changes only through a new row that names the one it replaces.

| # | Decision today | What this file proposes | Why |
|---|---|---|---|
| 1 | **D84**, layout: places, a list, the main view, an inspector | Sidebar, then list + detail (as drawn). The inspector's job is done by the detail column, the peek and the focus panel ([Y-03](#y-03-panes-peeks-focus-and-cut-text)). | The drawn design is a new layout |
| 2 | **F1** (Sean's review): what you select opens in a sheet, not a standing column. **`f-panel-overlay`** (2026-11-07): panels lay over the content. | A pane that is part of the page stands. A panel that opens on demand lays over the content and never pushes it. | Keeps Sean's rule for every panel and takes the drawn list + detail. Question 1 below. |
| 3 | **D84**, words: a proposal has Accept and Reject. (The code also says Apply and Dismiss.) | Approve and Reject, everywhere a change is written. Reject asks first, since it cannot be undone. | One pair of words (decisions §12). The drawn review says Approve |
| 4 | **D84**: "Home is the session card as a page" | Overview leads with the health hero (drawn). The session card's parts sit under it and beside it ([Y-06](#y-06-overview-the-parts-not-drawn)). | The drawn Overview |
| 5 | **D84**: "The graph is one view among many, always with a list" | Kept, and made literal: Graph is a view of Knowledge | — |
| 6 | **D150**: Settings has 16 sections, by what a person looks for | Kept as the rule. 12 sections in the shared `SettingsFrame`, named with "and". Personas and Agents become places (drawn). Workspaces and Upkeep merge into Workspace. Agent costs joins the keep-tools switch as Agent tools and costs. Plugins waits. | The drawn places. Decisions §5 |
| 7 | **F4**: Agent apps is a section of Settings | Agents is a place (drawn). Its two global controls stay in Settings › Agent tools and costs. | The drawn sidebar |
| 8 | **F7**: one command palette searches everything | ⌘K is "do or go by name", with its ranking and commands kept; its last row opens Search, a page for results by kind ([Y-05](#y-05-search-and-the-command-menu)). | The drawn Search page. Decisions §6 |
| 9 | **`f-sidebar-collapse`**: counts become circles on the icon | Square marks on the icon | The direction's rule: marks are squares. Question 6 |
| 10 | **D192**: a run's progress shows on the page, in few words; after a run, one line with its buttons | Kept, and the progress also shows in the status line. The result line stays in the agent group's header with Review, Details and Commit again; a commit that failed also raises a Banner at the top of Checks. | Live status goes in the status line (decisions §1); D192's lasting line is kept |
| 11 | **D199**: Ask first is a sheet, with a toast and a sidebar entry | A `review` dialog opened from the needs-you block (a sheet from the strip on a phone). The toast and the sidebar entry go. | A call waits on the person; it is not finished (decisions §1). Question 14 |
| 12 | **E1** (plan 13): one door to Settings, the profile menu | The sidebar's foot item (drawn), ⌘, and the phone's top-right button. The profile menu goes. | The drawn sidebar has no profile row. Decisions §8 |
| 13 | **D197**: one switch, "Keep these tools in every agent app", is the only approval | Kept. First run offers the same switch, off by default; turning it on there is the approval. | A switch on by default would give the approval for the person |

Unchanged and relied on: D37 (the name), D57 (baton fields), D79 (frontmatter edits), D88 (migration group), D107 (links to every item. Links only show), D147 (setup approvals), D149 (scopes), D151 (upkeep), D152 (region), D153 (accounts), D193 (upkeep is not the person's), D194 (issue as a prompt), D200 (hosted surfaces), `f-open-in-place`, `f-issue-back`, `f-no-panel-link`, `f-grammar`, `f-upkeep-not-user`.

### 6.2 Questions

Each says what is open, why it matters and what is needed, with the pick the briefs are written to, so work can go on while it waits. Questions 13 to 17 are the cross-app questions ([cross-app-decisions.md](cross-app-decisions.md#questions-for-sean)) that touch Synapse; one answer covers all four apps.

1. **Standing panes and overlaying panels.** On 2026-11-07 you asked that every side panel slide over the content and never push it. The 2026-11-12 screens show a list with a standing detail. This file treats the list + detail as the page, and anything that opens on demand (a peek, a drawer, a flyout) lays over it. Every section is built on this rule. **Needed:** yes, or "details should overlay too". Picked: yes.
2. **Views on a phone.** Decisions §8 opens a section's places from its page-head sheet, but on a phone tab root the page head is also the workspace switcher (§7), so it cannot open both. This file shows views (List, Folders, Graph; Harnesses, Runs, Checkers, Gates) as a row of tabs under the page head on every width. **Needed:** the tabs row, or the page head opens a views sheet and the switcher moves (for example to the top row). Picked: the tabs row.
3. **Where Projects, History and Graph live.** The drawn sidebar has no place for them. This file adds a second group, Work, with Projects and History, and makes Graph a view of Knowledge. **Needed:** approve, or name another home (for example Graph as its own sidebar item). Picked: as written.
4. **The scrolled phone strip.** Decisions question 4: a yellow strip keeps its yellow when it joins the bottom row (picked). The drawn scrolled frame shows a teal summary of failing checks; this file shows that summary only when nothing waits or runs, in the neutral tone, because it is a count, not an agent at work. **Needed:** keep the yellow, and accept the neutral summary. Picked: both.
5. **Projects on a phone.** The drawn tab bar has four tabs; Projects is two presses away through Overview. The alternative is a fifth tab. **Needed:** four tabs or five. Picked: four, as drawn, until there is a real phone build.
6. **Count marks on the collapsed sidebar.** Your 2026-11-07 note asks for circles; the 2026-11-12 direction makes every mark a square. **Needed:** squares or circles. Picked: squares.
7. **The Lock lines that do nothing.** The profile menu and the tray each show "Lock", disabled, because locking waits for a signed app. The profile menu is gone, so its line is not rebuilt. The tray's line stays for now; Settings › Device and security keeps the explanation. **Needed:** take the tray's line out too, or keep it disabled. Picked: take it out.
8. **The Plugins section.** A page that says "comes with Stage 5". **Needed:** leave it out until plugins exist, or keep the placeholder. Picked: leave it out (it stays in the build until you answer).
9. **The window's smallest width.** The Tauri window cannot go under 960 px, so the medium layout shows only between 960 and 1023 px and the phone layout never shows in the app. **Needed:** keep 960, or lower it once the narrow layouts pass their checks. Picked: lower it to 600 after slice 6.
10. **The note's outline.** You asked for the outline to show beside a file always. The drawn note sits in a 648 px column next to the list, with no room for it. This file shows the outline always in focus (the list hidden) and one press away in the drawn layout. **Needed:** accept, or have the list hide by itself whenever a note opens. Picked: as written.
11. **What History holds.** Today it lists only your gate overrides. This file also lists agent fix runs, tool runs and check runs, merged in the app from calls that exist, so Overview's "Activity" has somewhere to go. **Needed:** approve the merge, or keep History to overrides; and keep the name History, or call it Activity to match the drawn Overview section. Picked: merge, keep "History".
12. **Peeks.** From Overview, a failing check opens over the Overview (with "Open in Checks"), not on the Checks page, following your "open the thing in place" note. **Needed:** peek, or go to the page. Picked: peek.
13. **Dates in rows** (decisions question 7). Synapse's frames draw relative times ("2 h ago", "edited 14:02"); the app keeps `ago()` and `changedOn()`. **Needed:** relative or clock time, for all four apps.
14. **Needs-you on desktop** (decisions question 1). Picked: the block at the top of the content on every screen. The other form is a nav count everywhere with the block only on the item's own screen. Synapse's proposals can wait for days, so the block may sit on every screen for a long time.
15. **The safe answer solid in agent prompts** (decisions question 2). In Ask first, Deny is solid and focused; Allow once is text. **Needed:** confirm, or make the usual answer solid in all apps.
16. **Approving phone buttons that show their word** (decisions question 6). The drawn review (`42:232`) has icon-only reject and approve; this file shows REJECT and APPROVE. **Needed:** words or icons.
17. **Theme chip words** (decisions question 8): System, Stone, Graphite, with light and dark in tooltips. **Needed:** confirm the words.
18. **First run.** Only one step can be real today: connecting the agent apps found on this computer, with "Keep them connected" off. **Needed:** ship the one step now, or hold first run until all three exist. Picked: ship the one step.
19. **The tray icon's colors.** Green, amber, red and grey, fixed in the service, not from the theme. Each state also has its own shape. **Needed:** keep them, or re-pick from Synapse's theme. Picked: keep.
20. **Drawn frames this file departs from, for your yes.** (a) "Approve H-09" and "Review H-09" read "Approve" and "Review": proposal ids are long and buttons are set in caps; the id stays in the overline. (b) The switch sheet's last row "Import a folder" moves under "Add a workspace…" (decisions §7). Both keep their articles against decisions §12: "Import a folder" is drawn, and "Add a workspace…" is §7's own wording. (c) The drawn Settings rows "Run checks", "Agents may propose fixes" and "Failing checks" have no setting or event behind them and are left out. (d) The drawn harness rule toggles are shown read-only. (e) A skill with no triggers (the drawn ux-copy) shows no load chain, since the chain comes from a trigger. (f) The page-head overlines lose "+3 this week" and "+12 today", which have no data. (g) The Checks overline drops "212 of 218 pass" until the engine has totals.

### 6.3 Wishes: data a better design wants and the engine does not have

None of these is built in this pass (no new backend features). Each is shown in its honest form in the brief named.

| # | Wish | What it would make possible | Honest form today |
|---|---|---|---|
| 1 | Open a workspace from the app (`workspace_open`). Save personas, accounts and upkeep | Switching, first run's first step, every write in Personas and Accounts | Disabled with a visible reason ([Y-01](#y-01-desktop-shell), [Y-27](#y-27-personas-edit-add-focus), [Y-30](#y-30-settings-workspace-and-rules), [Y-32](#y-32-settings-connections)) |
| 2 | A modified time and a source on each file | "Recent" for every file. "edited 14:02". "+12 today" | `graph` gives a time for typed files ([Y-12](#y-12-knowledge-folders-and-the-note-panel)) |
| 3 | Trigger words in the skills list. Use counts | Checking a taken trigger before saving. "14 uses". "+3 this week" | The engine's answer after the attempt ([Y-11](#y-11-skills-domains-contract-document-load-set)) |
| 4 | Totals of checks, a health score, short check IDs, ignore with undo | The drawn Passing and Ignored chips, "212 of 218 pass", the hero score, K-14 | App spec gaps 1 to 4 ([Y-07](#y-07-checks-groups-severity-and-states)) |
| 5 | One count of asks waiting on you across all projects | A count on the Projects item and in the Work group's header | Runs held for a decision, from `harnesses` ([Y-01](#y-01-desktop-shell)) |
| 6 | A setting for when checks run, and one for "agents may propose fixes" | The drawn "Run checks" row and switch | Left out ([Y-30](#y-30-settings-workspace-and-rules)) |
| 7 | An event when a check starts failing. A "since" time per issue | The drawn notification and "SINCE 13:40" | Left out ([Y-31](#y-31-settings-you)) |
| 8 | Live agent state. "Request changes" on a proposal | The drawn Agents and Review | App spec gaps 8 and 10 ([Y-28](#y-28-agents-detail-connect-hosted), [Y-09](#y-09-fixes-and-the-one-review-pattern)) |
| 9 | Switch a harness rule on or off | The drawn rule toggles | Criteria read-only ([Y-16](#y-16-harnesses-runs-checkers-and-gates)) |
| 10 | Undo for a rejected proposal | Reject in one press, with Undo | Reject asks first ([Y-09](#y-09-fixes-and-the-one-review-pattern)) |
| 11 | Who drafted a proposal | An author on every proposal | `CLAUDE CODE` only for proposals of agent fix runs ([Y-09](#y-09-fixes-and-the-one-review-pattern)) |
| 12 | A native folder picker | Choosing a folder without typing its path | A path field ([Y-23](#y-23-import-a-folder-as-a-new-workspace), [Y-25](#y-25-new-workspace)) |
| 13 | One activity feed from the service | History without merging four lists in the app | Merged in the app ([Y-22](#y-22-history)) |
| 14 | The branch of the workspace's git checkout | The drawn "snds/workspace // main" | The remote only ([Y-30](#y-30-settings-workspace-and-rules)) |
| 15 | Device linking | "Link a device". Sync between devices | Left out, with its reason ([Y-27](#y-27-personas-edit-add-focus), [Y-31](#y-31-settings-you)) |
| 16 | A signed app | Lock | Disabled with its reason ([Y-33](#y-33-settings-this-device)) |

### 6.4 The feedback items and where each is answered

| Item | Answer | Brief |
|---|---|---|
| `f-panel-overlay` | Panels lay over. Panes stand | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| `f-open-in-place` | The peek | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| `f-issue-back`, `f-page-header` | Breadcrumb links. Back in a peek. Back on pushed screens and in the status line at medium width | [Y-01](#y-01-desktop-shell), [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| `f-no-panel-link` | Lists have no link. Items do | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| `f-sidebar-collapse` | The rail, with marks on what waits on you | [Y-01](#y-01-desktop-shell) |
| `f-top-bar` | The sidebar holds the brand and the switcher; Search is a Nav Item. The lockup clears the window buttons | [Y-01](#y-01-desktop-shell) |
| `f-hovercard` | Cut text shows in full at the pointer, wrapped (SNA3) | [Y-03](#y-03-panes-peeks-focus-and-cut-text) |
| `f-copy-output` | Every output block copies, with "Copied" in place | [Y-03](#y-03-panes-peeks-focus-and-cut-text), [Y-08](#y-08-fix-with-an-agent) |
| `f-health-row` | One row part with an optional button inside it | [Y-07](#y-07-checks-groups-severity-and-states) |
| `f-severity-icon` | The leading mark. The word in the tooltip | [Y-07](#y-07-checks-groups-severity-and-states) |
| `f-give-decision`, `f-send-to-agent` | Copy as prompt and Open file in the detail; no in-app agent for a decision | [Y-07](#y-07-checks-groups-severity-and-states) |
| `f-upkeep-not-user` | Upkeep is its own chip, read-only | [Y-07](#y-07-checks-groups-severity-and-states) |
| `f-bulk-fix`, `f-draft-scope`, `f-plain-change`, `f-cost-settings`, `f-cost-interstitial` | The cost check and its two modes | [Y-08](#y-08-fix-with-an-agent) |
| `f-library-panel` | Flyouts. The outline always shown in focus | [Y-12](#y-12-knowledge-folders-and-the-note-panel) |
| `f-domains-field` | No request field on Skills. The load set opens from Search | [Y-11](#y-11-skills-domains-contract-document-load-set) |
| The nine graph notes | Toggle group, icon buttons, find, legend behind a floating button, spheres | [Y-15](#y-15-graph) |
| `f-menu-label` | The workspace menu's overline | [Y-01](#y-01-desktop-shell) |
| `f-grammar` | `counted()` for every count | 4.0 |
| `f-u-menu-width`, `f-u-dialog-width`, `f-u-outside-dismiss`, `f-u-sticky-footer` | Kept in every menu, dialog and footer here | 4.0 |

## 7. Build order

The undrawn areas, fitted into the slices of [app-synapse.md](app-synapse.md) ("Build plan"). No brief adds a service method, so the window's allowlist and its count do not change. The new addresses (`/search`, `/personas`, `/agents`, `/welcome`) are client-side routes.

**Every slice is verified the same way first:** the repo's checks pass (`npm run build && npm test && npm run a11y && npm run ds:ratchet`, then `cargo fmt --all --check && cargo test -p sy-app`). Each screen state the slice adds is in `SCREENS` in `app/scripts/a11y.mjs`. Screenshots exist at 390 × 844, 844 × 390 and 1440 × 900 in graphite and stone, saved under `shots/built/synapse/undrawn/`. Each built screen passes the self-check of [rules.md](rules.md) section 12. The last column says what else shows the slice works.

| Slice (app spec) | Briefs that join it | Needs from Unicron | Also verify |
|---|---|---|---|
| 0 Decisions and the plan | Section 6.1's thirteen rows, as proposed decisions. `docs/plan/17-{name}.md` gains the navigation of section 3 | — | The rows exist with anchors. The name ledger passes |
| 4 Desktop shell | [Y-01](#y-01-desktop-shell), [Y-04](#y-04-shell-notices-and-states) | #4, #7, #9, #14, #19, #40, #57, SNA4, SNA9 | Keyboard walk of the sidebar and the rail. Unit tests: the status line's priority (run, then page fact); the needs-you block's priority (call, proposals, setup changes, held runs) and its absence on each kind's own place. Screenshots at 1440, 1320, 1024 and 960. The macOS inset in the built app. `/import` one press from the workspace menu |
| 5 List + detail, proven on Checks | [Y-03](#y-03-panes-peeks-focus-and-cut-text), [Y-07](#y-07-checks-groups-severity-and-states), [Y-08](#y-08-fix-with-an-agent), [Y-09](#y-09-fixes-and-the-one-review-pattern), [Y-10](#y-10-check-tools) | #6, #10, #15, #16, #17, #20, #21, #25, #26, #37, #42, #43, SNA3, SNA5 | A peek never moves the content under it (two screenshots). The cost check opens from every agent entry and never from an automatic one; nothing starts before its primary. Unit tests: grouping by remedy and by check; Fix or Draft by `isBulk`; each run outcome's header line. A link to an issue lands on its row. A decision issue offers no agent run. Reject asks first. The critical severity mark beside a selected row's magenta edge, checked for ΔE and APCA in both themes |
| 6 Phone chrome | [Y-02](#y-02-phone-chrome) | #2, #3, #5, #11, #12, SNA1, SNA7, SNA8 | Settings' You group and the Now sheet at 390 × 844. The strip's priority (unit test), on pushed screens too. A second tap on the active tab. Touch targets at least 44 px. The short-screen chrome at 844 × 390 |
| 7 Overview | [Y-06](#y-06-overview-the-parts-not-drawn) | #38, #40 | `nextSteps()` keeps its tests. Empty sections keep their header and "ALL". The right column drops under the main one below a 600 px main column |
| 8 Skills | [Y-11](#y-11-skills-domains-contract-document-load-set) | #8, #26 | The grouped list keeps today's order (unit test on the order function). The edit form saves one frontmatter key through the writer. The load set and its token figures match `simulate`. A skill with no triggers shows no load section |
| 9 Knowledge | [Y-12](#y-12-knowledge-folders-and-the-note-panel), [Y-13](#y-13-editing-a-file), [Y-14](#y-14-change-a-fact-everywhere) | #8, #18, #23, SNA6. The editor skin (app) | The editor round trip in `spikes/editor-roundtrip` still passes. The merge keeps both sides in a test with a planted conflict. Tree keys (↑ ↓ → ←). Every save state shows its word |
| 10 Harnesses and Review | [Y-16](#y-16-harnesses-runs-checkers-and-gates) | #31 | A decision is recorded once per press. Trusting asks first, withdrawing does not. Criteria have no toggle. The calibration cadence saves |
| 11 Personas, Agents, Settings, Search | [Y-05](#y-05-search-and-the-command-menu), [Y-27](#y-27-personas-edit-add-focus), [Y-28](#y-28-agents-detail-connect-hosted), [Y-29](#y-29-settings-frame), [Y-30](#y-30-settings-workspace-and-rules), [Y-31](#y-31-settings-you), [Y-32](#y-32-settings-connections), [Y-33](#y-33-settings-this-device) | #13, #22, #23, #32, #37, #45 | Every old settings address lands (`personas`, `apps`, `agents`, `workspaces`, `upkeep`, `setup`, `costs`, `general`, `security`). `controls.test.ts` and `prefs.test.ts` keep passing. Saves are silent; a failure puts the old value back. Search's chips match the result counts. The keys list opens on `?`. A hosted connector records "off" and "on" |
| 12 Gestures and states | The swipe table of [Y-02](#y-02-phone-chrome). [Y-26](#y-26-ask-first-an-agents-call-waits) | #44, SNA9 | No swipe approves, allows, accepts a finding or starts a paid run (a pointer-event script tries each full swipe). Deny has focus when the layer opens. The countdown is read at 60, 30 and 10 seconds only |
| 13a Projects (new) | [Y-17](#y-17-projects-list-and-project), [Y-18](#y-18-project-work-and-asks), [Y-19](#y-19-sessions-and-active-work), [Y-20](#y-20-timeline-connections-and-shared-context), [Y-21](#y-21-resume) | #21, #23, #26, #42, #55 | Each baton field's link lands on its row. An answer, a drop and an added item each show a diff before anything is written. `resume.test.ts` keeps passing. Resume never launches without its dialog and sends the folder in both modes |
| 13b History (new) | [Y-22](#y-22-history) | — | A unit test for the merge of the four lists by time. An override's link (`?override=`) lands on it |
| 13c Graph (new) | [Y-15](#y-15-graph) | #18, #31, #55, SNA2 | `graph.test.ts` keeps passing. The list works by keyboard alone. The stage is flat and still under reduced motion. The no-WebGL state shows when WebGL is off |
| 13d Workspace flows (new) | [Y-23](#y-23-import-a-folder-as-a-new-workspace), [Y-24](#y-24-import-into-this-workspace), [Y-25](#y-25-new-workspace) | #23, #31, #32 | `imports.test.ts`, `merge.test.ts` and `create.test.ts` keep passing. A scan never starts without the cost check. Fix-back never runs without its confirmation. "Import a folder" reaches both flows. Imports lists unfinished imports and every scorecard |
| 13e First run and blocked states (new) | [Y-35](#y-35-first-run-and-blocked-states) | #1, #28 | The step shows once per device and never again after "Not now". "Keep them connected" starts off. Each blocked state has one action and takes focus |
| 13f Tray words (new, small) | [Y-34](#y-34-tray-and-notifications) | — | `cargo test -p sy-service` (the status and notices tests name the words) |

**Order and parallel work.** Slices 0, 4 and 5 are serial, as in the app spec, because they change the same few files. After slice 5: slices 7 to 11 and 13a to 13d can run on two or three agents at once, for example A = 7, 10, 13b. B = 8, 9, 13c. C = 11, 13a, 13d. Slices 6 and 12 need one owner for the shell. 13e and 13f are last.

**Hot files** (one owner at a time): `Shell.tsx`, `router.tsx`, `lib/settings.ts`, `mock/data.ts`, `scripts/a11y.mjs`, `.dsa/baseline.json`, and the files the app spec already lists. `ProjectsView.tsx` (1,571 lines) is split by section before slice 13a so two briefs never edit one file.

**What waits on Unicron.** Slices 4 and 5 cannot finish without #4, #6, #9, #10 and #21. The rest of section 1.1 can arrive slice by slice; section 1.2's asks go to the next round. Until a part exists, the brief's screen is not built with a local look-alike. The gap is written in the slice's hand-off, as [apps-contract.md](apps-contract.md) section 2 says.

## 8. Critique and what changed

_Each finding was checked against the code, the rule or the frame it cites. "Real" means it held; all 68 did. S = the [system critic](critique/synapse-system.json) (34 findings), P = the [product critic](critique/synapse-product.json) (34), C = the [cross-app critic](critique/cross-app.json) by its finding number. The first draft (20:29) predated [cross-app-decisions.md](cross-app-decisions.md) and contract 5.1b (21:21–21:22), which explains most of them._

### 8.1 Cross-app decisions applied (binding)

- **§1 Five channels.** 4.0 "Messages" and Y-04 place every message. No needs-you status item and no arrival toast for a call. Broken and fixable states are critical Banners: a commit that failed (Y-08), a save that failed or a file deleted on disk (Y-13), an expired sign-in (Y-32), built-in checks that fail their own test (Y-16). Toasts sit bottom left, have no full stop, and copy controls show "Copied" in place.
- **§2 Needs-you.** One block at the top of the content on every desktop screen, with four kinds in order and `// +n` (Y-04). Other waiting things are rows under "Waiting on you" (Overview, the Ask first layer, the Now sheet). The Settings and Harnesses info Banners are gone. Deny is `safe`, solid and focused (Y-26). The scrolled strip keeps its yellow (question 4).
- **§3 Updates.** A square mark on the Settings item, its rail item, the About item and the phone's top-right button. The kit's words in About (Y-33). The word "Update" in a count slot is gone.
- **§4 First run.** `AppFrameFocus` at 432 px with the lockup at the top of the column, no folio for one step, "Not now", and "Continue" for next (Y-35, Y-25).
- **§5 Settings.** `SettingsFrame` with a 204 px list, overline groups, a section head, "Find a setting", names with "and", the device group named after the computer, silent saves, the choice rule, and the System, Stone, Graphite chips. The phone shows "You", then the drawn rows, then the sections (Y-29 to Y-33).
- **§6 Search and keys.** A "Search" Nav Item with `/`, and the first rail item. The phone keeps its bottom row with the search button `current`. Esc clears, then leaves. The breadcrumb starts with SEARCH. `SEARCH // 00`. `Highlight`. Only "Opened lately" before typing. ⌘K's last row searches. `?` opens the keys list (Y-05).
- **§7 Switchers.** The whole page head on a phone, the collapsed title too. A popover at medium width, with no workspace rail item. Every switcher ends with "Add a workspace…" (Y-01, Y-02).
- **§8 Phone places.** The top-right button pushes Settings with "You" first. A second tap on the active tab. "Check again" beside every pull to refresh. Views stay a tabs row, asked as question 2, because the page head is already the switcher.
- **§9 Errors and empty.** A failed read keeps the last view under a critical Banner, or shows `EmptyState tone="critical"`. A failed action gets a line beside its control. "Nothing open." in a detail with nothing chosen; the first row is chosen only in Checks, Fixes, Knowledge's List and Harnesses. `{NAME} // 00`. Working buttons keep their labels.
- **§10 Confirmations.** `ConfirmDialog` with focus on Cancel. "Discard changes?" for typed forms; Resume and New workspace keep drafts. `FloatButton extended` for approve, allow and spend. Row overflow on hover, focus and touch, the Menu key, Shift+F10 and right-click.
- **§11 Diffs.** ADDED, MODIFIED, DELETED, RENAMED and the neutral wash, as `DiffBlock` gives them. The old question 11 is gone.
- **§12 Words.** No articles in button words. New item, New persona, Create persona, Create workspace. Approve and Reject. Try again. "Import a folder" (drawn) and "Add a workspace…" (§7's own words) keep their articles (question 20).
- **§13 Numbers.** Two-digit counts, `01:42`, `45 S` under a minute, `PASS 02 OF 05`, `99+` on marks. Relative dates kept (question 13).
- **§14 Widths.** Dialog sizes by name. The short-screen chrome is inherited, with an 844 × 390 screenshot per slice. A back button in the status line at medium. Disabled reasons as visible lines.
- **§15 References.** Section 1 cites 5.1b numbers, with the first draft's SY ids in its Was column. References out of this file carry the app's name.

### 8.2 System critic

- **S1** Real. Section 1 rebuilt: 1.1 maps each part to its 5.1b number; 1.2 holds new asks SNA1 to SNA9; the parts no longer needed are listed as dropped. cross-app-decisions.md leads "Read with".
- **S2** Real. The block on every desktop screen; the status line holds neutral and live items only; the call's toast is gone. Slice 4's tests and 6.1 row 11 updated.
- **S3** Real. One form: the block, `// +n`, and "Waiting on you" rows. The two info Banners are gone.
- **S4** Real. Priority 4 deleted. The scrolled strip keeps its tone; the drawn summary is neutral and shows only when nothing waits or runs (question 4).
- **S5** Real. The You sheet is gone; Settings' first group is "You"; the square mark replaces the word (SNA1).
- **S6** Real. Search is a Nav Item and a rail item; the phone keeps its bottom row. The lockup slot and the TopBar search field are dropped.
- **S7** Real. The whole head is the button; each tab's overline is written out with real values; a popover at medium; "Add a workspace…" last, with "Manage workspaces" above it.
- **S8** Real. All seven points applied in Y-29 to Y-33.
- **S9** Real. Y-35 uses the 432 px focus frame, the lockup at the top, no folio for one step.
- **S10** Real. `DiffBlock` (#43) as is; the Synapse-only question removed.
- **S11** Real. The nothing-chosen state in 4.0 and 5.4; Projects no longer selects its newest row.
- **S12** Real. Every empty overline is `{NAME} // 00`; word overlines remain only for states that are not empty.
- **S13** Real (`Later.tsx` 8–19). A visible line tied by `aria-describedby`; in menus, the row's description.
- **S14** Real. One rule in 4.0; Resume and New workspace keep drafts for the session.
- **S15** Real. The short-screen line and 844 × 390 shots; `?` and the keys list; "Check again" on the phone's Overview and Checks.
- **S16** Real (the faint role is the index number's, figma-tokens.md line 75). Both lines, and the empty Overview lines, use `text-secondary`.
- **S17** Real (Mobile 09). The drawn top row stays; the bottom row has two buttons: `information` (one sheet, Outline first) and `edit`.
- **S18** Real. Views are a `Tabs` row under the page head, inside the list column, across the content on Graph. On a phone the same row, since the page head cannot open both the views and the switcher; asked as question 2.
- **S19** Real (`tauri.conf.json` width 1320). The shrink order in 4.0 (SNA4); Overview's right column drops under a 600 px main column; dialogs capped (SNA5).
- **S20** Real. A failed switch is a line in the menu; not committed and not saved are Banners; a missing anchor is a line in the note; refusals sit beside their buttons.
- **S21** Real. Articles stripped in every brief; New item, New persona; the drawn "Import a folder" listed in question 20. The old 5.5, a table that repeated each brief's button words and toasts, is removed so the words live in one place.
- **S22** Real. One-clause toasts; copy controls raise no toast; Resume has one copy control; the toast position is in 4.0.
- **S23** Real. Sizes by name everywhere; New item is a `form`.
- **S24** Real. A full swipe on a finding opens it and stops.
- **S25** Real (`Remedies.tsx` 120–126). The exception is written in 4.0.
- **S26** Real. Next steps follow Failing checks on both sizes, three rows, no trailing buttons.
- **S27** Real. Personas shows its count; the persona in focus moves to the Personas page head and Settings; agent items carry no count; Settings has the square mark. Old question 15 closed.
- **S28** Real. The strip shows on every phone screen; Checks is pushed as Mobile 03; the phone AgentPrompt matches desktop; the skill form has one save behavior (per field, "Done" closes).
- **S29** Real. A spacing line in 4.0.
- **S30** Real (app-synapse.md line 160). The note uses `PageHead` lg and `type-response`.
- **S31** Real. New persona joins quick create only when it can be saved; leading zeros throughout.
- **S32** Real (`CommandPalette.tsx` 114). Search drops Continue; ⌘K's Continue is described as it works.
- **S33** Real. States lines added to Y-20, Y-27, Y-32 and Y-33.
- **S34** Real. Slice 5 checks the critical mark beside the selected edge in both themes; the graph's shell is a 1 px rule with no fill.

### 8.3 Product critic

- **P1** Real (`ImportView.tsx` 52, `Rail.tsx` 239). "Imports" in the workspace menu, the sheet, Settings › Workspace and the command menu's Places; scorecards listed there; a slice 4 test.
- **P2** Real. As S2 and S20.
- **P3** Real (`Inspector.tsx` 191–214). A decision offers Copy as prompt and Open file, never an in-app agent run.
- **P4** Real (`HealthView.tsx` 357–365, `isBulk`). Automatic drafts call `draft_fixes` with no cost check; an agent header reads Fix only across two or more checks.
- **P5** Real (`Remedies.tsx` 355–391). Every outcome with today's words, the lasting header line, "Why it wasn't committed"; 6.1 row 10 rewritten.
- **P6** Real (`engine.ts` 167, `SkillsView.tsx` 104–116). Token estimates and the total shown; the wish removed.
- **P7** Real (`ProjectsView.tsx` 1502–1564). The folder for both modes, today's toasts and line, the primary disabled with no folder, edits kept.
- **P8** Real (`AgentAppsView.tsx` 220–243). "It's off" and "Still on" for a connector; "Checked today" for a cloud environment.
- **P9** Real (`lib/tools.ts` 76–81). Today's two sentences by safety.
- **P10** Real (`ImportView.tsx` 598–630). Fix-back asks first with today's words; the "never written" promise corrected.
- **P11** Real (D197). "Keep them connected" starts off; 6.1 row 13.
- **P12** Real (`SavedProposal`, `Project`). No author; `CLAUDE CODE` only for agent fix proposals; Last session meta without an agent; plain "Approve" and "Review"; question 20(a).
- **P13** Real (Mobile 16). The phone shows "You", the drawn rows' honest form, then the sections.
- **P14** Real. As S13.
- **P15** Real (`HealthView.tsx` 311–355, `Inspector.tsx` 261–311). An Issues section with each issue's actions; `?issue=` lands on its row.
- **P16** Real (`PrefsBackup.tsx` 117–150). No Cancel; the list of what differs and the "change this later" line kept.
- **P17** Real. As S4.
- **P18** Real. Counters `aria-hidden`; one polite region with the stated announcements (SNA9).
- **P19** Real (`Inspector.tsx` 84, 100–113). Reject asks first; wish 10 for an undo.
- **P20** Real. 4.0 scopes the review rule; the person's own typing saves as today.
- **P21** Real (`WorkspaceSections.tsx` 179, 216, 62–68). `UPKEEP RUNS`, disabled while upkeep is off; the drawn "Run checks" row left out; a persona per workspace kept.
- **P22** Real (`HarnessesView.tsx` 153). Criteria read-only; wish 9.
- **P23** Real (`SkillsView.tsx` 30–44). No load section without a trigger, today's sentence on the Triggers row, a Checks section, the worst severity as status.
- **P24** Real (`Run.ts`). The overline counts failing checks only; the trend lives in History.
- **P25** Real. Empty Overview sections keep their header and "ALL", with one line in `text-secondary`.
- **P26** Real. Every item applied (8.1).
- **P27** Real (`glossary.ts`, `settings.ts` 42). Terms kept and five added; "Agent tools and costs" (`agent-tools`); `agents` and `apps` land on /agents; "Work as {label} here"; "Sign in with {provider}".
- **P28** Real. As S24.
- **P29** Real (`LibraryView.tsx` 275–285). `UNSAVED` and `WAITING // ANOTHER APP IS WRITING`, keyed to today's states.
- **P30** Real (`HistoryView.tsx` 72, 122). `verify_note` in the tooltip and the Signature row.
- **P31** Real. As S32.
- **P32** Real (`Report.ts`). The time is the `overview` query's `dataUpdatedAt`.
- **P33** Real (`lib/cost.ts` 16). The state removed; the row shows the limits in force.
- **P34** Real (`CommandPalette.tsx` 79, `create.ts` 37). "Run checks now" left out of Tools' entries; "Six short questions" with seven steps.

### 8.4 Cross-app critic and what else changed

- **C1** section 1; **C2** Y-26; **C3** Y-04; **C4** 4.0 Messages; **C5** Y-01, Y-33; **C6** Y-32, Y-33; **C7** Y-29; **C8** Y-29 to Y-31; **C9** Y-05; **C10** Y-05; **C11** Y-01, Y-02; **C12** Y-02, Y-29; **C13** Y-35; **C14** 4.0; **C15** 4.0, 5.4; **C16** 4.0, Y-21, Y-25; **C17** Y-09, question 16; **C18** 5; **C19** 4.0; **C20** 4.0; **C21** 4.0; **C22** Y-09; **C23** Y-02, Y-04; **C24** 4.0; **C25** Y-04 (the badge stays); **C26** 4.0, section 7; **C27** section 1 and every outside reference.
- **Found while revising.** The draft had dropped the calibration cadence (`calibration.cadence`, Weekly to Off) and used its own abbreviations for a round; Y-16 keeps the cadence chips and shows the round's own sentence. On a phone, Overview's "Check again" sits beside the hero's caption, because the page head is the switcher there. `setup` now lands on Workspace. Questions 10, 11, 13 and 15 of the draft were settled by the decisions and are gone; the open ones are merged with the cross-app questions in 6.2.
