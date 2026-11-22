---
title: Warpcore — designs and build briefs for the areas Figma does not draw (2026-11)
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 32-warpcore]
---

# Warpcore — the areas Figma does not draw

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-13. Revised the same day by Claude Opus 5.5 · Claude Code (cloud) after two critics ([system](critique/warpcore-system.json), [product](critique/warpcore-product.json)), the [cross-app critic](critique/cross-app.json) and the [cross-app decisions](cross-app-decisions.md). Every finding and what it changed is in [section 8](#8-critique-and-what-changed). Design only: no source code changed, nothing committed in `snds/warpcore`, Figma untouched. Every design here is a proposal for Sean to review beside the built screens. What he still has to answer is in [section 6](#6-for-sean)._

**Read with, in this order:** [cross-app-decisions.md](cross-app-decisions.md) (binding; where it and this file differ, it wins), [unicron-contract.md](unicron-contract.md) sections 5 and 6, [app-warpcore.md](app-warpcore.md) (what Figma draws, the code today, the build plan), [rules.md](rules.md), [apps-contract.md](apps-contract.md), and the [decision record](../design-direction-2026-11.md) ("DR").

**Precedence.** A Figma frame wins for what it draws, except where this file changes it (each change is in [6.3](#63-changes-to-drawn-frames)) or cross-app-decisions.md does. A reference that leaves this file carries the app's name ("Warpcore U-04").

## Summary

- **What this is.** Sean asked on 2026-11-13 that the parts of each app outside the Figma redesign be redesigned too. This file designs every such part of Warpcore as a written brief. Build agents implement the briefs in code.
- **How much.** 62 areas found in the code, plus three the cross-app decisions add (a command menu, a keys list, a first-run step). They are grouped into 27 briefs (U-01 to U-27).
- **The navigation in three lines.**
  1. Three sections: Chat, Docs, Tasks. Top tabs on desktop, the icon tab bar on a phone, a side rail on short screens.
  2. Three destinations that are not tabs: Search, Spend, Settings. No tab shows active there.
  3. Everything else is a pushed screen, a sheet or a dialog under one of those six. Phone: sheets and pushed screens. Desktop: dialogs and list + detail.
- **Five channels for messages** (cross-app §1). Live status: the phone strip or the top-bar status. A finished action: a toast. Something that waits on the person: one needs-you block or strip. A broken thing the person can fix: a critical Banner. News that can wait: an info Banner.
- **Only real data.** Each brief names the fields the code has. Where the drawn design wants data the server does not have, the brief shows what is true today, and the wish is in [6.5](#65-wishes-data-a-better-design-wants).
- **Nothing is dropped.** Every control the app has today stays reachable. Section 2 maps each one to its brief.

## 1. Unicron needs

_Read first by the next Unicron round. Each row is a part these briefs use beyond what contract sections 5.1 and 5.1a give as is. "Was" is the id the first draft used; 5.1b's Source column cites it._

### 1.1 From the round-2 list (contract 5.1b)

| 5.1b | Part | What Warpcore uses | Briefs | Was |
|---|---|---|---|---|
| #1 | `AppFrameFocus` | The 432 px column, the App Lockup at the top, one primary. One step, so no folio. | U-26 | — |
| #2 | `AppFrameBottomRow` detail variant | `start`: up to two neutral Float Buttons. `end`: one primary. No tab bar. | 4.0, U-12, U-13, U-15 | — |
| #3 | `FloatButton extended` | A visible word on a phone for Start, Approve (or its applyAs word), Reject, Stop and Cancel task | U-12, U-13, U-15 | — |
| #4 | `StatusItem` in `AppFrameTopBar` | The spend status: tones neutral, warning, critical; a link to `/spend`. Offline: neutral, not a link. The top bar's collapse order. | U-01 | N-05 |
| #5 | `Accessory` | `onDismiss` (near the cap, new activity, a finished task; never on needs-you). Tone critical (spend paused). | U-04 | N-02 |
| #6 | `PageHead` | `size="sm"` (conversation, beside pane and task detail heads). `actions` (Check again, the Monitor entry). `switcher`: the phone chat head opens the Chat sheet. `meta` as a button. | U-05, U-07, U-10, U-15 | N-08 |
| #7 | `mark` on `TopTab`, `TabBarItem`, `RailItem`, `NavItem` | The Tasks count in the needs-you tone; the rail counts; the update mark on the About item | U-01, U-02, U-09, U-21 | N-01 |
| #10 | List + detail | The fold-aware split. The resizable companion pane (context panel, beside pane), with a keyboard path and a remembered width. | U-03, U-09, U-10 | N-06, N-07 |
| #11 | Short-screen chrome | `TabBar orientation="vertical"` and the bottom row as a trailing column. Warpcore's design, now the shell's for all four apps. | U-03 | N-04 |
| #12 | `TabBar` `onReselect` | A second tap on the active tab | U-02 | — |
| #13 | `SettingsFrame` | The whole Settings page | U-21 to U-25 | — |
| #14 | Width knobs | Chat list 270, context panel 400 (320 to 560), rail 48, beside pane 696 (480 at least), settings list 204, reading column 720 | U-03, U-09, U-10 | N-17 |
| #15 | Dialog sizes | `question`, `review`, `form`. No other size is used. | 4.0 | N-17 |
| #16 | `AdaptiveDialog`, `AdaptiveMenu`, `AdaptivePopover` | Every layer: a dialog, menu or popover on desktop, a sheet on a phone | 4.0 | N-16 |
| #17 | `ConfirmDialog` | Delete chat, doc or comment. Remove provider. Disconnect. Reject. Cancel task. | 4.0 | N-16 |
| #18 | `PopoverHeader` | The "Who answers" picker, the "Workspace context" popover, the chat picker in New task and New doc | U-08, U-11, U-12 | — |
| #19 | `Toaster` | Bottom left of the content on desktop. Three at most. One action. Focus goes to Undo after a keyboard removal and comes back after. Times 6 s with Undo, 4 s without. | U-04 | N-14 |
| #20 | `TruncatedText` | The middle cut for file paths and source addresses | U-09, U-15, U-23 | — |
| #21 | `ListRow` | `marks` (unread). A status Badge. A `detail` line (search snippets, picker descriptions, a provider's "May train"). A trailing `action` (Triage, Remove, Answer). The overflow button (chats, tasks, search results). | U-05, U-06, U-08, U-09, U-15, U-19, U-22, U-23 | N-15 |
| #22 | `FieldRow`, `ToggleRow` | A control in the value slot (the theme chips, a provider's Plan chips). `description`. `Kbd` in the label (the keys list). | U-22, U-24, U-25, U-27 | — |
| #25 | `FilterChipGroup` | `scroll` (search chips on a phone, task chips). Chip `count`. | U-15, U-19 | — |
| #26 | `SectionHeader` `collapsible` | "Runs with", closed to one summary line | U-15 | — |
| #27 | `Banner size="compact"` | A form's failure above its footer. The Monitor banner on short screens. | 4.0, U-04 | — |
| #28 | `EmptyState tone="critical"` | A list with nothing to show after a failed read. "Can't reach Warpcore." | 4.0, U-26 | — |
| #29 | Segmented `Progress` | Tones primary, warning, critical, live. 64 segments on desktop, 32 on a phone. A tick at 80%. | U-15, U-20 | N-13 |
| #31 | `Table` | Tables in replies | U-07 | — |
| #35 | `Toolbar` | The editor's formatting toolbar, under the editor skin (1.3) | U-17 | — |
| #37 | Disabled with a visible reason | Plan, Start, Approve when `applyBlocked`, Add step, Remove step, Rename's Save, Add endpoint's Add | 4.0, U-11, U-12, U-15 | — |
| #40 | `NeedsYou` | The `// +1` suffix | U-04, U-15 | — |
| #41 | `Prose` `variant="response"` | Markdown in replies | U-07 | N-09 |
| #42 | `CodeBlock` | Code in replies, a page's Code view, the update command | U-07, U-10, U-25 | N-09 |
| #43 | `DiffBlock` | Many files: header, `+n −n`, a state Badge (Added, Modified, Deleted, Renamed), fold, show more, copy, wrap; the neutral wash for added lines | U-15 | — |
| #44 | `AgentPrompt` | The needs-you look, the countdown, the reply field, Deny marked `safe` (solid, focused on arrival) | U-13 | N-03 |
| #45 | `Highlight` | Matched words in results | U-19 | N-10 |
| #46 | `Composer` | `waiting`, `disabled` with a line, the one-line size | U-08 | N-11 |
| #47 | `ChatMessage` | `actions`, meta as a button, a phase label, end marks | U-07 | N-12 |
| #49 | `SecretField` edit mode | A provider's key, a source's key | U-22, U-23 | — |
| #57 | Curated icon list | `filter`, `pin`, `archive`, `folder`, `trash-can`, `copy`, `security`, `game--console`, `cloud--offline`, `time`, `play`, `stop--filled`, `arrow--down`, `chevron--down`, `minimize`, `compare`, `notebook`, `download`, `list--checked`, `work` | throughout | N-18 |
| #58 | `Comment` | App-level in Warpcore until tracker item w3-04 (it waits on Yjs 14) | U-18 | N-20 |

Used as 5.1 and 5.1a give them: `SearchField`, `MetaList`, `Kbd`, `Badge` tones, `Switch`, `Skeleton`, `SheetHeader`, `Command`, `Tooltip`, `TopBar`, `Collapsible`, `UpdateStatusRow`, `AutoCheckSwitch`, `Metric` and `Metric size="hero"`, `LogRow`, `RunTrace`, `StatusOrb`, `ContextPanel`, `ArtifactCard`.

### 1.2 New asks (not in 5.1b)

| # | Ask | Briefs | Why |
|---|---|---|---|
| NA1 | `FloatButton` takes the same `mark` as #7 (a count or a square, joined to the accessible name). Uses: the update mark on the Settings button (top bar and phone top row), the open-comments count on a canvas head, a square on View options while a filter is on. Same ask as Vale NA3. | U-01, U-02, U-06, U-17 | #7 covers four parts and not this one. Decisions §3 puts the update mark on this button. |
| NA2 | `FilterChip` as a trigger, not a toggle: a trailing `chevron--down` with `aria-haspopup` (the model chip opens the picker), or a plain button (the repository chip opens Envs). No active look. | U-08 | rules 8.13: the picker opens from the chip in place. #25 has no trigger form. |
| NA3 | `ArtifactCard` `state="writing"`: the meta in the live tone after a `StatusOrb`, while a reply is still writing the block | U-10 | 5.1 gives icon, title, meta and selected only |
| NA4 | `AgentPrompt`: each option names its key (`key: "y" \| "n" \| "3"`), so keys follow meaning, not order. And `layout="inline"`: the options show in place at compact width, with no Answer button and sheet. | U-13 | Decisions §2 says keys go by meaning; #44 does not say how. Today's part keys by index and opens a sheet on a phone (`agent-prompt.tsx` lines 400 and 303). |
| NA5 | A type role "response strong": 17/28 in the strong weight, for `h4` and bold text in a reply. For Sean to approve. It is a weight, not one of the response-heading roles rules 14.1 bans. | U-07 | `body strong` is 16/24, smaller than the reply text around it |
| NA6 | `Accessory`: the text area is one button; `action` is a sibling button. Same ask as Vale NA5. | U-04 | A button inside a button is invalid |
| NA7 | `Toaster` on a phone takes the status-strip slot above the bottom row. Same ask as Vale NA6. | U-04 | rules 5.4: two bars at the bottom at most |

### 1.3 Built in Warpcore's own layer

- **Editor skin.** BlockNote's content, slash menu and toolbar in the type roles and surfaces, on `Toolbar` (#35). The Mermaid diagram theme in the same roles. In `app-extension.css`. Was N-19.
- **Comment parts** until w3-04 (#58).
- **No new color token.** Matches use `Highlight` (`primary-soft`).

## 2. Inventory

Every area the Figma page does not draw, found by walking the code in `apps/web/src`. "Today" is the file that holds it now.

### Shell

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 1 | Layout at tablet width, phone landscape, folds | `layout/layout.ts`, `shell/shell.tsx`, tested in `e2e/form-factors.e2e.ts` (15 sizes) | Picks a left column, a bottom capsule, a side pill or a header toggle | [U-03](#u-03-sizes-tablet-landscape-fold) |
| 2 | Keyboard open on a phone | Unicron `useViewport`, same test file | Bars leave; the message box stays above the keyboard | [U-03](#u-03-sizes-tablet-landscape-fold) |
| 3 | A desktop way into Search, a phone way into Spend | None | Not drawn, not built | [U-01](#u-01-top-bar-and-status-line), [U-19](#u-19-search), [U-21](#u-21-settings-frame) |
| 4 | Count of tasks that wait on you, on the nav | `shell/shell.tsx` (`indicator`) | A dot and count on Tasks | [U-01](#u-01-top-bar-and-status-line), [U-02](#u-02-phone-chrome-extras) |
| 5 | Who is signed in | Header, chat list foot, Settings foot | Shows the email from `GET /api/me` | [U-21](#u-21-settings-frame) |
| 6 | App loading, signed out, failed to load | `chat/conversation.tsx` (`Notice`) | Full-area message with Sign in or Reload | [U-26](#u-26-first-run-and-blocked-states) |
| 7 | Sign-in expired while working | `chat/api.ts`, `chat/conversation.tsx` | "Your sign-in has expired. Your draft is saved." and Sign in | [U-04](#u-04-shell-notices) |
| 8 | Offline | `chat/connection.ts`, `chat/conversation.tsx` | One Offline mark; Send waits; a spoken notice | [U-04](#u-04-shell-notices), [U-08](#u-08-composer-chips-and-the-model-picker) |
| 9 | New-version banner, updating by itself | `shell/new-version.tsx` | Reloads on return when safe; otherwise offers Reload | [U-25](#u-25-about) |
| 10 | Monitor banner and Monitor sheet | `monitor/monitor-banner.tsx` | Counts of paused tasks and flagged issues; a list with Triage | [U-04](#u-04-shell-notices), [U-05](#u-05-monitor-review) |
| 11 | "New activity" in another chat | `chat/conversation.tsx` (`ElsewhereBar`) | Offers to open a chat that moved on another device | [U-04](#u-04-shell-notices) |
| 12 | Undo | `shell/undo.tsx`, `settings/source-settings.tsx` | Six seconds to undo archive, unpin, remove source | [U-04](#u-04-shell-notices) |
| 13 | Spend near the cap, paused | `chat/conversation.tsx` (`SpendFigure`) | A warning mark that opens Spend settings | [U-01](#u-01-top-bar-and-status-line), [U-20](#u-20-spend) |
| 14 | Dragging the panel wider | Unicron `ResizablePanes`, `e2e/panes.e2e.ts` | Resize, remembered, with a keyboard path | [U-09](#u-09-context-panel-tabs) |
| 15 | Quick create: what "New doc" does; desktop equivalents | None | Drawn as a menu only | [U-02](#u-02-phone-chrome-extras), [U-16](#u-16-docs-list-and-new-doc) |

### Chat

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 16 | Chat list on a phone | A left sheet (`shell/shell.tsx`) | No phone frame shows the list at all | [U-06](#u-06-chats-list), [U-07](#u-07-conversation-states) |
| 17 | Chat list sections and marks | `chat/conversation-list.tsx`, `chat/list-row.tsx`, `chat/list-view.ts` | Pinned first; groups by date or project; unread, running, failed, needs-you marks | [U-06](#u-06-chats-list) |
| 18 | Row menu: rename, project, pin, archive, delete | `chat/list-row.tsx`, `chat/list-dialogs.tsx` | Three dialogs; archive and unpin with Undo | [U-06](#u-06-chats-list) |
| 19 | Sort, group, filter, archived | `chat/list-view-menu.tsx` | One menu, remembered on the device | [U-06](#u-06-chats-list) |
| 20 | Search inside the chat list | `chat/conversation-list.tsx` | Titles and message text, with the match marked | [U-19](#u-19-search) (merged) |
| 21 | A reply being written; Stop | `chat/conversation.tsx` (`LiveMessage`), `chat/streaming-text.tsx` | "Waiting for", "Thinking", text as it arrives, "Stopping" | [U-07](#u-07-conversation-states) |
| 22 | Copy a message; edit the last one | `chat/message-bubble.tsx` | Edit takes the last turn back into the box | [U-07](#u-07-conversation-states) |
| 23 | Reply details; fallback mark; cut off, stopped | `chat/message-bubble.tsx` (`ProvenanceLabel`) | Model, route, tokens, cost in a popover | [U-07](#u-07-conversation-states) |
| 24 | Chat errors: no reply, try again, chat not found, deleted elsewhere | `chat/conversation.tsx` | A line of text and a button | [U-07](#u-07-conversation-states) |
| 25 | Earlier messages; skip to latest | `chat/conversation.tsx` | Loads 100 at a time; an arrow when scrolled up | [U-07](#u-07-conversation-states) |
| 26 | Markdown in replies | `chat/streaming-text.tsx` | Headings, lists, tables, code, links; images become links | [U-07](#u-07-conversation-states) |
| 27 | HTML block shown as a page | `artifacts/html-block.tsx`, `artifacts/artifact-frame.tsx` | Code first; a switch runs it in a locked frame | [U-10](#u-10-beside-pane-and-html-artifacts) |
| 28 | Alias picker in a chat; Auto | `chat/alias-picker.tsx`, `chat/auto-alias.ts` | A searchable popover; Auto picks once from the first message | [U-08](#u-08-composer-chips-and-the-model-picker) |
| 29 | Work chats | `chat/conversation.tsx`, `chat/list-view.ts` | A toggle at the start, a badge after, a list filter | [U-08](#u-08-composer-chips-and-the-model-picker), [U-06](#u-06-chats-list) |
| 30 | "No models are connected yet" | `chat/conversation.tsx` | A line with a link to Settings | [U-26](#u-26-first-run-and-blocked-states) |
| 31 | Facts about this chat; "The last reply left your desktop" | `chat/conversation-panel.tsx` | Alias, model, route, context size, cost, project, work; the privacy line first | [U-07](#u-07-conversation-states), [U-09](#u-09-context-panel-tabs) |
| 32 | Context panel: Tasks tab with real data | `tasks/task-pane.tsx` | This chat's tasks, with questions answered in place | [U-09](#u-09-context-panel-tabs) |
| 33 | Context panel: Artifacts tab with real data | `canvas/canvases.tsx`, `tasks/task-detail.tsx`, `artifacts/` | Canvases, notes, diffs, HTML pages | [U-09](#u-09-context-panel-tabs) |
| 34 | Context panel: Environments tab | None | Drawn with data the server lacks | [U-09](#u-09-context-panel-tabs) |
| 35 | Context panel: Files tab | None (`tasks/context-chip.tsx` holds the nearest data) | No frame shows its content | [U-09](#u-09-context-panel-tabs) |
| 36 | A task or a doc open beside the chat | `chat/conversation-panel.tsx` | It takes over the panel | [U-10](#u-10-beside-pane-and-html-artifacts) |

### Tasks

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 37 | New task: repo, branch, chat, alias, cap | `tasks/task-pane.tsx` (`NewTask`) | Instructions, repo and branch, inside a chat | [U-11](#u-11-new-task) |
| 38 | Plan review before a task starts | `tasks/task-pane.tsx` (`PlanCard`) | Edit, add, remove steps; Start or Cancel | [U-12](#u-12-plan-review) |
| 39 | Task question | `tasks/task-question.tsx` | Allow once, Deny, Always, or a reply; denies itself after 30 minutes | [U-13](#u-13-task-question) |
| 40 | Monitor hold on a task | `tasks/monitor-hold.tsx` | Shield, rule code, Triage, Go on | [U-14](#u-14-holds-gaming-and-stopping) |
| 41 | Gaming mark; paused | `tasks/gaming-mark.tsx`, `tasks/trace.tsx` | Held for a game, or moved to another alias | [U-14](#u-14-holds-gaming-and-stopping) |
| 42 | Stopping; "tasks can't run on this server" | `tasks/task-pane.tsx` | Says Stopping until the run ends | [U-14](#u-14-holds-gaming-and-stopping) |
| 43 | Workspace context chip | `tasks/context-chip.tsx` | Files and skills Synapse attached, or why none; shown for every task | [U-12](#u-12-plan-review), [U-15](#u-15-task-list-and-detail-states), [U-09](#u-09-context-panel-tabs) |
| 44 | Task list: none, none for a filter, loading, failed, many | `tasks/tasks-place.tsx` | "Loading.", "None.", an empty state | [U-15](#u-15-task-list-and-detail-states) |
| 45 | An ended task | `tasks/task-detail.tsx`, `tasks/trace.tsx` | Outcome, link to the commit or pull request, changes, every step | [U-15](#u-15-task-list-and-detail-states) |
| 46 | Review with what the server has | `tasks/task-detail.tsx` (`Changes`) | Accept can be blocked; Accept pushes or opens a pull request; Patch download | [U-15](#u-15-task-list-and-detail-states) |
| 47 | Row swipes with what the server has | None | Pause does not exist | [U-15](#u-15-task-list-and-detail-states) |

### Docs

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 48 | Docs list with real groups; empty, loading, failed | `library/library.tsx` | Kinds are canvas and note; search and a kind filter, both asked of the server | [U-16](#u-16-docs-list-and-new-doc) |
| 49 | New canvas, new note | `canvas/canvases.tsx` | Made inside a chat | [U-16](#u-16-docs-list-and-new-doc) |
| 50 | Canvas and note editor | `canvas/canvases.tsx`, `canvas/canvas-editor.tsx` | Live editing on every device; rename; delete; reconnecting | [U-17](#u-17-canvas-and-note-editor) |
| 51 | Diagram block, slash menu, formatting toolbar | `canvas/mermaid-block.tsx`, `canvas/canvas-editor.tsx` | A diagram written as text | [U-17](#u-17-canvas-and-note-editor) |
| 52 | Note: add to message | `canvas/canvases.tsx` | Puts the note's text in the message box, unsent | [U-17](#u-17-canvas-and-note-editor) |
| 53 | Comments on a canvas | `canvas/comments-dock.tsx`, `canvas/comment-thread.tsx` | Threads, replies, resolve, reopen, delete | [U-18](#u-18-comments) |

### Search, Spend, Settings

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 54 | Search: nothing typed, nothing found, failed, keyboard | Two separate searches | Not drawn | [U-19](#u-19-search) |
| 55 | Spend with the data that exists; near cap; paused | `settings/spend-settings.tsx` | Today, the cap, each alias with its own meter | [U-20](#u-20-spend) |
| 56 | Changing the caps | `settings/spend-settings.tsx` | Two number fields, checked before sending | [U-20](#u-20-spend) |
| 57 | Settings as a page | `settings/settings-sheet.tsx`, `settings/open-settings.ts` | One long sheet; two deep links | [U-21](#u-21-settings-frame) |
| 58 | Model providers | `settings/provider-settings.tsx` (489 lines) | Connect, key, account ID, sign in, edit, plan, disconnect, remove, restore, add endpoint; read-only for people who are not owners | [U-22](#u-22-models) |
| 59 | Download sources | `settings/source-settings.tsx` | List with risk; add with an optional key; remove with Undo | [U-23](#u-23-task-settings-and-download-sources) |
| 60 | Appearance | `settings/settings-sheet.tsx`, `theme.ts` | Light, dark, system | [U-24](#u-24-appearance) |
| 61 | Updates: this app and the server | `settings/settings-sheet.tsx`, `settings/server-updates.tsx` | Auto-update switch, version, Reload; server check, Update, Reload server, command, history | [U-25](#u-25-about) |
| 62 | First run: no models, no chats | `chat/conversation.tsx`, `chat/conversation-list.tsx` | A line of text each | [U-26](#u-26-first-run-and-blocked-states) |

Added by the cross-app decisions, not in the code today: the command menu and the keys list ([U-27](#u-27-command-menu-and-keys-list)), the first-run step ([U-26](#u-26-first-run-and-blocked-states)).

Not a screen, kept as is: the home-screen install files and the status-bar color (`index.html`, `theme.ts`). Slice 0 of the build plan already updates their two first-paint colors.

Not in the code yet, so not designed here: the chat summary row of decision D13 (approved 2026-11-12, not built). When it lands it should use Unicron's `SummaryBlock`.

## 3. The whole navigation

One model for every width. It holds the drawn places and the undrawn ones.

### 3.1 Every place and how it shows

| Place | Under | Phone (under 600 px) | Medium (600 to 1023 px) | Desktop (1024 px and up) | Address |
|---|---|---|---|---|---|
| **Chat** | section 01 | Tab bar. The tab's root is the open chat, as drawn | Top tab | Top tab. Chat list, conversation, context panel | `/`, `/c/<id>`, `/new` |
| Chat sheet | the chat's page head | The whole head is the button (U-07): who answers, this chat's context, chats | none | none | none |
| Chats list | Chat | Pushed. From "All chats" in the Chat sheet | Pushed. From the focus head's `chat` button | The pinned 270 px column | `/chats` |
| Context panel: Tasks, Artifacts, Envs, Files | Chat | Sheet. From the Chat sheet's rows, or the chat context strip (drawn) | Right side sheet, 400 px | Panel, 48 px rail, or hidden (drawn) | kept on the device |
| Beside pane: a page, a doc, a diff, a task | Chat | Pushed full screen | Takes the whole column | Beside the conversation (drawn for artifacts) | `/c/<id>?beside=…` (U-10) |
| Model picker | Chat | Sheet (drawn). From "Who answers" in the Chat sheet, or the new chat's model chip | Popover from the model chip | Popover from the model chip | none |
| **Docs** | section 02 | List | List | List + reader | `/docs` |
| Doc reader and editor | Docs | Pushed | Pushed | Right column | `/docs/<id>` |
| Comments | a canvas | Dock under the doc | Dock under the doc | Column beside the text, or the dock | none |
| New doc | create | Sheet | `form` dialog | `form` dialog | none |
| **Tasks** | section 03 | List | List | List + detail | `/tasks` |
| Task detail: plan review, running, question, hold, ended | Tasks | Pushed | Pushed | Right column | `/tasks/<id>` |
| Review | a task | Pushed (drawn) | Pushed. Two columns from 840 px | Its own two columns (drawn) | `/tasks/<id>/review` |
| New task | create | Full screen (drawn) | `form` dialog | `form` dialog (drawn) | `/tasks/new` on a phone |
| Monitor review | Tasks | Sheet | `review` dialog | `review` dialog | none |
| **Search** | destination | Bottom-left button (drawn) | Top-bar button | Top-bar button, the `/` key, the command menu's last row | `/search?q=&in=` |
| **Spend** | destination | First row of Settings. The strip near or at the cap | Top-bar status | Top-bar status (drawn) | `/spend` |
| Caps form | Spend; the phone's Daily cap row | Sheet | `form` dialog | `form` dialog | none |
| **Settings** | destination | Top-right button: Spend, the drawn rows, then the section list | Top-bar button, `SettingsFrame` | Top-bar button, `SettingsFrame` | `/settings`, `/settings/<section>` |
| Provider detail, Add endpoint, Add source | Settings | Pushed | `form` dialog | `form` dialog | `/settings/models/<id>` for a provider |
| Command menu, keys list | anywhere | none (no keyboard) | Cmd or Ctrl + K; `?` | Cmd or Ctrl + K; `?` | none |
| Quick create | chrome | Long-press or swipe up on create (drawn) | none | none | none |
| Signed out, can't reach, first run | the whole app | Focus frame | Focus frame | Focus frame | any |

Rules that hold everywhere:

1. **Active state is true.** On Search, Spend and Settings no tab is active. The Search and Settings buttons show Float Button's `current` state. The Spend status has `aria-current="page"`.
2. **A second tap on the active tab** (`TabBar onReselect`, #12) goes to the tab's root, scrolls it to the top and fetches again. Chat's root is the open chat, so it scrolls to the newest message. Docs and Tasks: their list.
3. **Back.** The browser's Back, the phone's back gesture and the back button all pop one pushed screen. Sheets, dialogs and menus do not add a step to Back. Escape closes the top layer.
4. **Old addresses keep working.** `/library` opens `/docs`. `?settings=providers&signin=…` opens `/settings/models` with the sign-in result. `openSettings("spend")` goes to `/spend`; `openSettings("providers")` to `/settings/models`. `/settings/updates` opens `/settings/about`.

### 3.2 The open "where does it go" questions, answered as proposals

| Question in [app-warpcore.md](app-warpcore.md#risks-and-open-questions) | Proposal |
|---|---|
| No way into Search on desktop | A 44 px Float Button `search` in the top bar, between the create button and Settings. The `/` key. The command menu's last row, "Search everything for …". |
| No way into Spend on a phone | Settings opens with a Spend row first (decisions §8: whole-app places first). The strip also shows spend near or at the cap. |
| "New task" or "New chat" in the top bar | The button follows the active tab: New chat, New doc, New task. On Search, Spend and Settings it reads New chat. |
| Two layouts for the Chat tab | The chat workspace is the layout. Desktop 07's four "Task" rows become the Environments tab's facts. |
| Where the chat list is on a phone (not drawn) | The chat's page head opens the Chat sheet, with recent chats and "All chats" (decisions §8). The Chat tab keeps the open chat as its root, as drawn. |
| What opens the agent sheet on a phone | "Who answers" in the Chat sheet; in a new chat, the model chip in the empty state. |
| What opens the environment sheet on a phone | Nothing: the picker has no data. The Envs tab shows what is true. |
| Where things the design left out go | Model providers, download sources, appearance and About are Settings sections. Task questions, holds and the plan review live in the task. Pin and archive live on chat rows. |
| What the close button means on the phone review screen | Neither: the screen has a labelled Reject and a labelled approve button, and Back leaves (U-15). |

### 3.3 Steps to reach each place

Counted from anywhere in the app. One step is one tap, click or key.

| Place | Phone | Desktop |
|---|---|---|
| A recent chat | 2: the chat head, the row | 1: the row |
| Any chat | 3: the chat head, All chats, the row | 1: the row (or Search) |
| This chat's context panel | 2: the chat head, a tab row. 1 when the chat context strip shows | 1: the rail or the tab |
| A task that waits on you | 1: the strip's action | 1: the needs-you block's action |
| Answer a task question | 2: the strip, then the answer | 2: the block's Answer, then the answer |
| Review a diff | 2: the strip, then Review diff | 2: the block's Review, then Review diff |
| A doc | 2: Docs tab, row | 2 |
| Search | 1 | 1, or one key |
| Spend | 2: Settings, Spend | 1: the status in the top bar |
| Connect a model provider | 4: Settings, Models, the provider, Connect | 3 |
| Change the theme | 3: Settings, Appearance, the chip | 3, or the command menu |
| New task from a chat | 2: long-press create, New task | 2: the panel's Tasks tab, New task |

## 4. Briefs

The drawn frames stay as drawn. A brief that touches a drawn screen says only what is added, and what replaces data the server does not have.

### 4.0 Conventions for every brief

These hold in every brief below, so the briefs do not repeat them.

- **Widths.** Compact is under 600 px (the phone chrome). Medium is 600 to 1023 px. Expanded is 1024 px and up. `short` is Unicron's flag for a screen with little height (a phone in landscape, a folded iPhone Duo). All four come from `useViewport`. App code writes no shell media queries.
- **Layers** (decisions §14). `AdaptiveDialog`, `AdaptiveMenu` or `AdaptivePopover`: a dialog, menu or popover on desktop and medium, a `Sheet` on a phone. Dialog sizes by name: `question` for confirmations and one-field layers (Rename, Project); `review` for the Monitor list; `form` for New task, New doc, Caps, provider detail, Add endpoint, Add source, the command menu and the keys list. A phone sheet sits at content height, or full height when it holds a list or more than three fields. A long form on a phone is a pushed full screen with `TopBar`.
- **Confirmations** (decisions §10). Undo if the code can, ask if it cannot. Undo: archive, unpin, remove source. Ask, with `ConfirmDialog` (`question` size, a sheet on a phone): delete chat, delete doc, delete comment, remove provider, Disconnect, Reject, Cancel task. Focus starts on **Cancel** (secondary). The yes repeats the verb and is destructive. One exception, for Sean: Stop stays one press ([6.4](#64-departures-from-the-cross-app-decisions)).
- **Closing a form with typed text.** **Cancel** discards; it is the person's answer. Closing any other way (Escape, the scrim, the close button, Back) with changed text: New task and New doc keep the draft for the session (decisions §10 allows it); every other form asks "Discard changes?" with **Discard** and **Keep editing**. A secret typed into a form is never kept.
- **One primary action per screen or layer.** With a layer open, only its primary counts.
- **Phone forms.** Fields stack; Field Rows use `size="stacked"`. A full-screen form's primary is the primary Float Button `checkmark` at the top right, as drawn on New task, named with the action's word. Sheets keep their footer buttons. A primary that leaves the app or must show its word (Connect, Sign in with OpenRouter) is a full-width `Button` in the body.
- **Phone detail screens.** `TopBar` with back, a small centred title and up to two actions. `AppFrameBottomRow` detail variant (#2): up to two neutral Float Buttons at the start, one primary at the end, no tab bar. A button that approves, allows or spends shows its word (`FloatButton extended`, decisions §10). So do Stop and Cancel task, which cannot be undone.
- **Lists.** Loading is `Skeleton` rows with a 20 px gap, never the AI motion. Empty is `EmptyState`: overline `<Name> // 00`, title, one line of body, at most one action. A failed read with a last good list: keep the list, with a critical `Banner` and **Try again** above it. With nothing to show: `EmptyState tone="critical"` with **Try again**. On a phone, every list that pulls to refresh also has a **Check again** text action in its page head (decisions §8).
- **Capped lists.** The server sends the newest 200 tasks, 100 chats, 100 canvases, 100 notes, and 30 results per search kind. A list that comes back at its limit shows the count as `200+` (never a bare number) and ends with one `type-meta` line: "Showing the newest 200." Chats and docs add "Search finds older ones." Chip counts and overlines built on a capped list take the plus too.
- **Nothing chosen in a detail column** (decisions §9): overline the section's name, title "Nothing open.", one line "Pick a … to see it here." Only Tasks selects its first row by itself, because its list puts what waits on the person first.
- **A failed action.** One line in `critical-text` beside the control, in the server's own words when it sent any (`ApiFailure.message`). Otherwise: "That didn't go through. Check your connection and try again." Offline: "You're offline. Try again when you're back." A failed setting returns the control to its old value with that line. A saved setting says nothing (decisions §5).
- **A control that is off** says why in one visible line under it, tied with `aria-describedby`, and stays in the tab order (#37). Each brief gives the line.
- **A working button keeps its label** (Button `loading`, decisions §9).
- **Where messages go:** the five channels of [U-04](#u-04-shell-notices).
- **Meta lines** are mono caps with ` // ` between facts. A missing fact is left out, with its separator.
- **Numbers** (decisions §13). Counts shown as data (overlines, chips, marks, statuses, section headers) have two digits (`07`), three from 100, a comma from 1,000. A mark on an icon caps at `99+`. Numbers inside a sentence are plain ("2 canvases"). Countdowns are `MM:SS` with a leading zero, then `NN S` under a minute (`45 S`). Rows use the relative times the frames draw: `now`, `4m`, `3h`, `2d`, then `Nov 9` (question 7). Logs use `14:06`.
- **Row actions without a gesture** (decisions §10): an overflow button on the row on hover and focus, always on touch; the Menu key or Shift+F10; right-click.
- **Focus.** Opening a layer moves focus to its first field, or to its title when it has none. A confirmation focuses Cancel. Closing returns focus to what opened it. When a focused control goes away, focus moves to the nearest sensible control (the code's `refocusIfLost`).
- **Words** follow decisions §12. Button words are sentence case in code; the component sets the capitals.
- **Motion.** Slides and swipes snap under reduced motion. Generic loading never uses the AI-working motion.
- **Themes.** Nothing in these briefs differs between graphite and stone. HTML pages and diagrams take the app's tokens, so they follow the theme too.

### U-01 Top bar and status line

**Job.** Show where you are, what the app is spending, and the three things you can do from anywhere: create, search, settings.

**Entry.** Always present at medium and expanded widths.

**Desktop layout.** The drawn 64 px bar. Left to right: `AppLockup`, `TopTabs` (01 Chat, 02 Docs, 03 Tasks), then the right cluster in this order:

| Part | Component | Content and behavior |
|---|---|---|
| Status | `StatusItem` (#4), `type-meta` | One status at a time, from the table below. A link to `/spend` unless it says Offline. Empty until `GET /api/spend` has answered. |
| Create | `Button` primary, M, icon `add` | Label follows the tab: **New chat**, **New doc**, **New task**. On Search, Spend and Settings: **New chat** (question 17). |
| Search | `FloatButton` neutral, M, icon `search` | Opens `/search` with the field focused. `current` while on Search. |
| Settings | `FloatButton` neutral, M, icon `settings`, `mark` (NA1) | Opens `/settings`. `current` on any Settings address; the drawn frame shows it as Primary, and `current` replaces that so the bar keeps one primary. The update mark (`01`, neutral) shows while a new version of this app or the server is on offer (decisions §3). |

The Tasks tab carries a `mark` (#7): the count of tasks that wait on the person, in the needs-you tone, two digits (`02`). Decisions §1 allows a nav count in that tone; Unicron owns its look.

**Status content,** highest first:

| When | Text | Tone, icon |
|---|---|---|
| The server cannot be reached (`useOnline()` is false) | `Offline` | Neutral, `cloud--offline`. Not a link. |
| `spend.state` is `paused` | `Spend // paused // $10.00 of $10.00` | Critical, `warning--alt` |
| `spend.warning` is true | `Spend // $8.20 of $10.00` | Warning, `warning--alt` |
| Otherwise | `Spend // $3.40 of $10.00` | Neutral, as drawn |

Data: `todayUsd`, `capUsd`, `state`, `warning` from `GET /api/spend`, refreshed by each reply's cost event and when the window comes back into view.

**Medium width.** The same bar with 24 px side margins. It gives up space in this order: the status shortens to the amount (`$3.40`); the wordmark hides and the mark stays; the create button becomes an icon-only primary Float Button with the same name; the tab index numbers hide; the tabs go icon-only, keeping their names and a tooltip. The status never hides: it is the way into Spend. At 600 px the last form needs about 510 px.

**Phone.** No top bar. See [U-02](#u-02-phone-chrome-extras).

**States.** Loading: tabs and buttons show at once; the status slot is empty. Signed out: [U-26](#u-26-first-run-and-blocked-states).

**Keyboard and screen reader.** `TopTabs` is a `nav` named "Sections"; arrow keys move between tabs. The Tasks tab's name includes the count: "Tasks, 2 need you". Keys from anywhere: `/` focuses Search unless focus is in a field; Cmd or Ctrl + K opens the command menu; `?` the keys list; Cmd or Ctrl + , Settings; Cmd or Ctrl + \ shows or hides the chat list ([U-27](#u-27-command-menu-and-keys-list)).

**Keeps and changes.** Keeps the needs-you count on Tasks and the Settings button's name. Replaces the left pivot column and the header's email (the email moves to Settings).

### U-02 Phone chrome extras

**Job.** The drawn floating rows, plus the few things they need that no frame shows.

**Layout.**

| Part | Content |
|---|---|
| Top row, right | `settings` on every tab, with the update mark (NA1). Under 360 px wide the lockup shows its mark without the wordmark. |
| Tab bar | The Tasks item shows a `mark` (#7) in the needs-you tone while a task waits. |
| Search button | Opens Search. On the Search screen it is `current`, not primary. The drawn frame has two primary buttons in that row; this fixes it. |
| Create button | Makes the tab's thing: a new chat, the New doc sheet, the New task screen. Long-press or swipe up opens quick create (drawn). |
| Status strip | One item at a time, by the priority in [U-04](#u-04-shell-notices). |
| The chat's page head | The Chat tab's way to other chats and to this chat's context ([U-07](#u-07-conversation-states)). |

**Quick create.** The drawn menu: New task, New chat, New doc. New task opens [U-11](#u-11-new-task). New doc opens [U-16](#u-16-docs-list-and-new-doc).

**Keyboard open.** The top row, the bottom row and the strip hide. The composer sits on the keyboard. They come back when it closes.

**Gestures and their other paths.**

| Gesture | Other path |
|---|---|
| Long-press or swipe up on create | Go to the tab and tap create. For a keyboard or switch: the button has `aria-haspopup="menu"`, and Arrow Up opens the menu. |
| Swipe up on search | Tap it. |
| Swipe up on the strip | Tap the strip (NA6); its action is a separate button. |
| Slide along the tab bar | Tap a tab. |
| Pull down to refresh (Chats, Docs, Tasks lists) | **Check again** in the page head. Lists also refresh by themselves on return and on a timer. |

A second tap on the active tab goes to its root, its top, and fetches again (3.1 rule 2).

**Keeps and changes.** Replaces the frosted capsule. Keeps the rule that nothing of the content sits under the chrome (tested today).

### U-03 Sizes tablet landscape fold

**Job.** One layout rule for the 15 sizes the app is tested at, so nothing is designed twice. Decisions §14 makes the short-screen chrome and the fold split the shell's behavior in all four apps.

**The rule.** Width class picks the shell. `short` overrides it. A fold splits list from detail.

| Tested size | Class | Shell |
|---|---|---|
| 375×667, 390×844, 344×882 | compact | Phone chrome |
| 382×580, 385×571 (folded iPhone Duo, two windows) | compact, short | Side rail |
| 594×368 (folded Duo, landscape) | compact, short | Side rail |
| 667×375, 844×390, 956×440 (phones in landscape) | short | Side rail |
| 669×867, 744×1133, 820×1180, 884×1104 | medium | Top bar, one column |
| 951×585 (Duo open, landscape) | medium | Top bar, one column; two at a fold |
| 1180×820 | expanded | Full desktop |

**Side rail (short screens).** Height is scarce, so the chrome moves to the trailing edge (#11). This keeps today's tested behavior in the new look.

- A 48 px column, 16 px from the top, bottom and trailing edges. Top: `settings`. Bottom, upward from the edge: create (primary), the tab bar turned vertical (three 48 px tabs), `search`. With 8 px gaps that is 312 px; with the margins, 344 px, which fits the shortest tested screen (368 px).
- No top row and no lockup. The page head is its collapsed form: a small title on one line at the top of the content. On the Chat tab that line is the chat head button ([U-07](#u-07-conversation-states)).
- The strip is `Accessory compact` (190 px). In a chat it sits in the composer's row, before the field. Elsewhere it floats at the bottom left of the content.
- The composer is one line (#46). No chips row in a chat (two bars at most).
- Detail screens keep `TopBar`. Their two action buttons take the tab bar's place in the rail.
- The content model is the phone's: lists push detail screens, layers are sheets.

**Medium.** The desktop top bar with the collapse order of [U-01](#u-01-top-bar-and-status-line), and one content column.

| Section | Medium layout |
|---|---|
| Chat | The conversation in a centred column, 720 px at most, with the drawn focus head: overline, title, and two Float Buttons, `chat` (pushes Chats) and `open-panel--right` (opens the context panel as a right side sheet). |
| Tasks, Docs | The list. A row pushes its detail or reader, with a back button in a `TopBar` at the top of the column (decisions §14). |
| Review | Two columns (files, diff) from 840 px; one column below. |
| Search, Spend | The drawn desktop column, as wide as fits. Spend's two lower blocks stack. |
| Settings | `SettingsFrame` switches between its two forms by itself. |
| Layers | Dialogs and popovers, as on desktop. Row swipes work on touch screens at any width. |

**Expanded, when the window is narrow.** Under 1280 px there is room for the conversation and one companion. Opening the context panel hides the chat list. The 48 px rail can always show. The conversation never goes under 480 px (400 px with a beside pane open).

**Folds.**

| Pose | Chat | Tasks and Docs | Search, Spend, Settings |
|---|---|---|---|
| Book (the fold runs top to bottom) | Conversation in one half, context panel in the other, always open, with no collapse control | List in one half, detail or reader in the other | Search: field and chips, then results. Spend: the hero and bar, then By alias and Caps. Settings: section list, then content. |
| Tabletop (the fold runs side to side) | Messages above the fold. Strip and composer below it (as today) | List above, detail or reader below | One column above the fold; the lower half holds the page's second block where it has one |

Nothing is drawn across a fold. In book pose the top bar's two clusters sit one in each half: the lockup and tabs in the first, the status and buttons in the second.

**Keyboard open.** Compact and short: all floating chrome hides (see [U-02](#u-02-phone-chrome-extras)). Medium and up: nothing hides. At least 60 px of messages stay visible above the composer (tested today).

**Keeps and changes.** Keeps: the 15 sizes, the fold poses, the one-line composer in landscape, the rule that the page itself never scrolls. Changes: the pivot column and header toggle go; tabs come from the top bar from 600 px.

**Verification.** `e2e/form-factors.e2e.ts` is rewritten for the new parts and keeps all 15 sizes, the keyboard cases and both fold poses.

### U-04 Shell notices

**Job.** Tell the person about things that are not on the screen they are looking at, without stacking bars. The five channels of decisions §1, applied.

| # | Channel | Phone | Desktop and medium |
|---|---|---|---|
| 1 | Live | `Accessory` in the strip slot | The top-bar `StatusItem`; in a chat, the drawn strip above the composer (DR §7) |
| 2 | A finished action | A toast in the strip slot (NA7) | A toast, bottom left of the content (#19) |
| 3 | Waits on the person | `Accessory tone="needs-you"` in the strip slot. It cannot be swiped away or dismissed. On scroll it joins the bottom row and keeps its yellow (question 4). | One `NeedsYou` block at the top of the content column, on every screen (question 1) |
| 4 | Broken, and the person can fix it | One critical `Banner` at the top of the content | The same |
| 5 | News that can wait | One info `Banner` on the section root, dismissable | The same |

**Every notice.**

| Notice | Shown when (code) | Ch. | Phone | Desktop | Action | Dismiss |
|---|---|---|---|---|---|---|
| Sign-in expired | `signInNeeded`, or any request answered 401, after the app has loaded | 4 | `Banner tone="critical"`, title "Your sign-in has expired.", body "Your draft is saved." On every screen, pushed ones too: every section needs it. | Same | **Sign in** (reloads the page, the way back through Cloudflare Access) | No |
| A task waits on you | `GET /api/tasks?state=needs_you` has tasks, and the oldest one's own block is not on screen | 3 | Strip. Meta: `Question // 28:14`, `Review // 06 files`, or `Monitor // BND-001`, then `// +1` when more wait. Title: that task's title. | `NeedsYou`. Title: the task's title, then `// +1` when more wait. Body: `Denies in 28:14`, `06 files changed // +212 −48`, or `Held by the monitor // BND-001`. | **Answer**, **Review** or **Open**. Each only opens the task: in its own chat, the context panel on Tasks; anywhere else, `/tasks/<id>`. | No |
| Offline | `useOnline()` is false | 1 | Strip, neutral: `Offline`, "Drafts are kept. Messages send when you're back." | Status `Offline` | None | No |
| Spend paused | `spend.state === "paused"` | 1 | Strip, tone critical: `Spend // paused`, "Paid models wait until 00:00 UTC" | Status, critical (U-01) | **Open** (Spend) | No |
| Spend near the cap | `spend.warning` | 1 | Strip, neutral, icon `warning--alt`: `Spend // $8.20 of $10.00`, "Near today's cap" | Status, warning (U-01) | **Open** (Spend) | Yes; it returns at the next reply |
| New activity elsewhere | `elsewhere` is set | 1 | Strip, neutral: `New activity`, that chat's title | The strip above the composer | **Open** | Yes ("Not now") |
| A task of this chat finished (drawn) | A task of the open chat ends | 1 | Strip, live: `Finished 14:26 // $0.61`, the task's title | The strip above the composer, live, as drawn | **Open task** (the drawn "Open report" has no report) | Yes; gone once opened |
| A task is running (drawn) | A task is active and the open screen is not its chat | 1 | Strip, live, as drawn: `Running // 04:12`, the task's title | The rows themselves | **Open** | No |
| Chat context (drawn) | In a chat that has a task or an artifact | 1 | Strip, as drawn: `Context // 02 running` (live) or `Context // 03 tasks // 04 artifacts` (neutral); title: the newest running task, else the newest task or artifact. A tap opens the context sheet. No strip when the chat has nothing. | none | The strip itself | No |
| Monitor | `GET /api/monitor/attention` has paused or flagged items | 5 (see 6.4) | `Banner`: icon `security`, title "Monitor", body `02 paused // 01 flagged`. Tone `warning` when anything is paused or urgent, else `info`. On every screen, pushed ones too (plan rule w6-03). `size="compact"` on short screens. | Same | **Review** ([U-05](#u-05-monitor-review)) | Yes, until something new turns up (today's rule) |
| This copy is too old | A newer build is on offer (`useNewerBuild()`) and an answer from the server failed the client's schema (`schema.parse` in `chat/api.ts` threw) | 5 | `Banner tone="info"`: "This copy of Warpcore is out of date." | Same | **Reload app** | Yes ("Not now"), for that build |
| A list failed to load | The section's read failed | 4 | The convention of 4.0, in that section | Same | **Try again** | No |

**One needs-you at a time** (rules 2.5 rule 7). A screen never shows two yellow shapes. A task's own block (in its detail, the beside pane, or the context panel's Tasks tab) is the screen's one needs-you; while it is on screen the strip or the top block shows nothing, and the own block's title takes `// +1` when others wait. While the sign-in Banner shows, no needs-you shows: nothing could be answered until the person signs in. A second waiting task is never a second block: it is an ordinary row under a "Waiting on you" `SectionHeader` (decisions §2).

**Strip priority on a phone.** One strip shows. Order: a task waits on you, offline, spend paused, spend near the cap, new activity, a finished task, a running task, chat context. When the keyboard is open no strip shows.

**Banners.** One at a time, in this order: sign-in, a failed list, Monitor, the too-old copy. On short screens each is `size="compact"`. While the keyboard is open only the sign-in Banner stays.

**Toasts** (#19). Bottom left of the content on desktop; the strip slot on a phone (NA7). Three at most. No full stop; they name the thing.

| Toast | Action | Time |
|---|---|---|
| "Archived Budget for audits" | **Undo** (unarchives, and reopens the chat if it was open) | 6 s (`UNDO_MS`) |
| "Unpinned Budget for audits" | **Undo** | 6 s |
| "Removed Company registry" | **Undo** ([U-23](#u-23-task-settings-and-download-sources) owns the timer) | 6 s |
| "Cancelled <task title>", "Connected OpenRouter", "Added to your message, not sent" | None | 4 s |

A saved setting raises no toast (decisions §5). A copy button shows "Copied" for 2 s and raises no toast (decisions §1). After a keyboard action removes the focused row, focus moves to the toast's **Undo** and returns to the list when the toast leaves (#19). This keeps a rule the code tests today.

**Screen reader.** Going offline says "You're offline. Your draft is kept." Coming back says "Back online." Banners and strips are `role="status"`. The sign-in Banner is `role="alert"`.

**Keeps and changes.** Keeps every notice the app has and every rule about when it shows. Changes: an expired sign-in is a critical Banner, not yellow. A waiting task on desktop is a block at the top of the content column, not only the tab count. The new-version banner gives way to the update mark (U-25), except for a copy too old to read the server. Undo moves from a bar inside the list to a toast. The spend warning moves from the chat header to the status.

### U-05 Monitor review

**Job.** See what the session monitor paused or flagged, and open the triage session for each.

**Entry.** The Monitor banner's **Review**. After the banner is dismissed: a text button `Monitor // 03` in the Tasks page head's `actions` (#6), shown while anything is paused or flagged. A held task's own **Triage** ([U-14](#u-14-holds-gaming-and-stopping)).

**Flow.** 1. Open. 2. Read the two lists. 3. Press **Triage** on a row. Claude Desktop opens with the prompt filled in and not sent. The app tells the monitor it was opened. 4. Or press a paused row to go to its task.

**Desktop and medium.** `AdaptiveDialog`, `review` size.

| Region | Content |
|---|---|
| Header | Overline `Monitor // 02 paused // 01 flagged`. Title "Monitor". Close button. |
| `SectionHeader` "Paused" with count | One `ListRow` per `paused` item. Title: `title`. Meta: `code // issueId` (for example `BND-001 // MON-0007`). The row opens the task. Trailing `action` (#21): `Button secondary` S **Triage**. |
| `SectionHeader` "Flagged" with count | One `ListRow` per `flagged` item. Title: `title`. Meta: `code // 3 sessions // 2h` (`sessions`, `lastSeen`). Status Badge: "Urgent" (critical) or "Next review" (neutral), from `severity`. Trailing **Triage**. |
| A row whose triage was opened | **Triage** shows a `checkmark` icon and is named "Triage, opened" (`triageOpenedAt`). |
| Foot | One `type-meta` line: "Triage opens Claude Desktop, with the prompt filled in." |

No primary button in this layer. A section with nothing in it is not drawn.

**Phone.** A full-height `Sheet` with `SheetHeader` (same overline and title) and the same two sections. Rows hold the title and the meta; the status word joins the meta (`BND-001 // urgent`). **Triage** is in the row's overflow menu, with **Open task** for a paused row.

**States.** The layer only opens when there is something to show. If both lists empty while it is open: `EmptyState`, overline `Monitor // 00`, title "Nothing held.", no action.

**Keyboard and screen reader.** Each list is a `list`. The Triage button's name carries the row's code: "Triage BND-001".

**Keeps and changes.** Keeps both lists, Triage, the opened mark and "paused row opens its task". Changes: a right sheet becomes a dialog on desktop, and gains an entry that survives dismissing the banner.

**Data.** `MonitorAttention.paused[]`: `taskId`, `sessionId`, `issueId`, `code`, `title`, `triage`, `resumable`. `flagged[]`: `issueId`, `code`, `title`, `severity`, `sessions`, `lastSeen`, `triage`, `triageOpenedAt`. Polled every 30 s.

### U-06 Chats list

**Job.** Find a chat and switch to it. Keep the list tidy: pin, archive, rename, tag with a project, delete.

**Entry.** Desktop: the pinned column of the chat workspace. Phone: "All chats" in the Chat sheet ([U-07](#u-07-conversation-states)). Medium: the focus head's `chat` button. Address `/chats`.

**Desktop layout.** The drawn 270 px column, top to bottom:

| Region | Component | Content |
|---|---|---|
| Head | Overline + two `FloatButton` M | `Chats // 14` (`sessions.length`; `100+` at the cap). Buttons: `filter` named **View options**, with a square `mark` (NA1) while a filter is on; `chat` named **Hide chats** (the drawn button). |
| Filter line, only while a filter is on | `type-meta` + text button | `Archived // Work // Lockdown`, then **Clear** |
| Sections | `SectionHeader` with count | "Pinned" first, never grouped. Then by date (Today, Yesterday, This week, This month, Older), by project (names, then "No project"), or none. From `arrange()` in `list-view.ts`. |
| Rows | `ListRow` inline, meta style Plain | Title: `title`, or "Untitled chat". One line. Meta: `3h // Lockdown // Work` (`updatedAt`, `projectTag`, `partition`). Status word, one of, highest first: `Needs you` (`needsYou`), `Running` in the live tone (`replyState === "running"`, or a reply this window follows), `Failed` (`replyState === "failed"`). Unread: a square in `marks` (#21). The open chat is `selected` with `aria-current="page"`. |
| Row menu | The overflow button (#21), the Menu key, Shift+F10, right-click | Rename, Project, Pin or Unpin, Archive or Unarchive, a rule, Delete |
| Foot, at the cap | `type-meta` | "Showing the newest 100. Search finds older ones." |

There is no search field in the list. Search is its own destination ([U-19](#u-19-search)) and its Chats chip does this job.

**View options.** `AdaptiveMenu`; on a phone a sheet titled "View options". Groups: **Sort by** Recent, Name. **Group by** Date, Project, None. **Show** Everything, Personal, Work (only once a work chat exists). **Project** All projects, then each project (only when one exists). **Archived only** (a checkbox). Stored on the device as today (`warpcore.listView`).

**Layers.**

| Layer | Content |
|---|---|
| Rename (`question`) | Title "Rename chat". `TextField` "Name", 200 characters at most, filled in and selected. **Cancel**, **Save**. Save is off while the field is empty, with the line "A name is needed." |
| Project (`question`) | Title "Project". Helper "Type a new one, or leave it empty for none." `TextField` "Project", 100 characters. Under it the four most recent of the person's other projects as a single-choice `FilterChipGroup`; picking one fills the field. **Cancel**, **Save**. |
| Delete (`ConfirmDialog`) | Title "Delete this chat?". Body names what goes: "Budget for audits, all its messages, and its 2 canvases and 1 note will be gone for good. Archive keeps it out of the way instead." Counts come from `GET /api/sessions/<id>/docs`. **Cancel**, **Delete**. |

A failed save keeps the layer open and says why inside it.

**Phone and medium.** A pushed screen. `TopBar`: back, "Chats", `filter` (with its mark). On a phone the page head's actions hold **Check again**. The same sections and rows. Bottom row: `search` left (opens Search with its Chats chip chosen, visible on a phone too), primary `add` named **New chat** right.

**Gestures (touch).** Rows are `SwipeRow`.

| Swipe | Actions | Notes |
|---|---|---|
| Left (trailing) | **More** (neutral, `overflow-menu--horizontal`), then **Archive** (primary, outermost) | A full swipe archives. It is reversible: the toast offers Undo. More opens the row menu as a sheet. In the archived view the outer action is **Unarchive**. |
| Right (leading) | **Pin** or **Unpin** (neutral) | Starts 24 px clear of the screen edge. |

Delete is never on a swipe. It is in the row menu, behind its confirmation.

**States.**

| State | Shows |
|---|---|
| No chats | `EmptyState`: overline `Chats // 00`, title "No chats yet.", body "Your chats will be listed here." No action: the composer is on screen. |
| Filters match nothing | Body "Nothing here with these options." Action **Clear**. |
| Loading, failed | The conventions of 4.0 |
| An action failed | The convention's one line, under the head |
| The open chat was archived | The app moves to a new chat. Undo comes back to it. |

**Keyboard and screen reader.** The list is a `nav` named "Chats"; each section is a `group` with its label. Enter opens a chat. Status words are text, never color alone.

**Keeps and changes.** Keeps every action, the sections, the marks and their order, the stored view. Changes: the list's own search field goes to Search. "Conversation" becomes "chat" in every label. The New conversation button at the top of the list goes, because the top bar's create button does that job. The email at the foot moves to Settings.

**Data.** `Session`: `title`, `projectTag`, `partition`, `updatedAt`, `pinnedAt`, `archivedAt`, `replyState`, `needsYou`. Unread is kept on the device (`read-position.ts`). Archived chats come from `GET /api/sessions?archived=true`. A session does not record which alias answered, so a row cannot show the drawn "Claude Code".

### U-07 Conversation states

**Job.** Read and continue a chat while a reply is being written, when one fails, and when the chat is long. On a phone, reach other chats and this chat's context from it.

**Head, desktop and medium.** As drawn in the chat workspace. Overline: `Chat // Work // Lockdown // General`: the word Chat, `Work` for a work chat, the `projectTag`, and the alias of the last reply (or the chosen one before any reply). Title: `title`, "Untitled chat", or "New chat".

**Head, phone.** The drawn overline (CW M1), which is the whole page head. It is a button (`PageHead switcher`, #6) named "Chat menu", with a `chevron--down` after the overline (decisions §7). Collapsed on scroll, the small title stays the button. It opens the **Chat sheet** (decisions §8: the section's places open from its page head; question 12):

| Region | Content |
|---|---|
| `SheetHeader` | Overline `Chat`, title: the chat's title |
| "This chat" | `ListRow` **Who answers**, status `General` (opens the picker of [U-08](#u-08-composer-chips-and-the-model-picker)). Then **Tasks**, **Artifacts**, **Envs**, **Files**, each with its count; each opens the context sheet on that tab ([U-09](#u-09-context-panel-tabs)). |
| "Chats" | Pinned chats first, then the five most recently updated (not this one). Title and meta `3h`. A row switches to that chat. Last row: **All chats**, which pushes `/chats`. |

**A reply being written.** `ChatMessage role="agent" state="streaming"`.

| Moment (code) | Meta line, in the live color, after a `StatusOrb` | Body |
|---|---|---|
| Sent, no route yet (`live.route` is null) | `General // waiting` | Empty |
| Routed, no text yet | `General // thinking` | Empty |
| Text arriving | `General // writing` | Text in `type-response`, added with no animation, `aria-busy` |
| Stop pressed, or an edit is taking the turn back (`takingBack`) | `General // stopping` | What arrived so far |
| The route is the fallback (`routing === "fallback"`) | adds `// fallback` | |

- The composer's send button becomes **Stop** for the whole reply. Focus moves to the message box when the button swaps. While it stops, Stop keeps its label with Button `loading`.
- The list follows the newest text unless the reader has scrolled up. Then a `FloatButton` neutral M `arrow--down` floats 16 px above the composer, centred. Its name is "Skip to the reply being written" during a reply and "Skip to the latest message" otherwise.
- When the reply ends, a polite live region says "Reply finished." Tokens are never read out one by one.

**A finished message.**

| Part | Content |
|---|---|
| Agent meta | `General // 14:03`, as drawn. Then `// cloud` when the reply's model is not a local one (`isLocalModel`), or `// fallback` when `routing === "fallback"`. This keeps today's privacy line, "The last reply left your desktop", where the eye is. The alias is a button named "Answered by General. Show details." It opens a `Popover` (hover, tap or Enter) with a `MetaList`: Model (`modelName(model)`, or "Not recorded"), Route (Your desktop, Cloud, or Cloud, as a fallback), Tokens (`1,204 in, 380 out`), Cost (`costUsd`). |
| End marks | `// cut off` when `status === "interrupted"`. `// stopped` when `cancelled`. |
| Actions (#47) | Agent: **Copy**. The person's last message: **Edit**, **Copy**. Ghost 16 px icon buttons under the message, always shown on touch, on hover or focus with a pointer. Copy flips to a `checkmark` named "Copied" for 2 s and says "Copied". No toast. |
| Edit | Takes the person's newest message and its reply back into the box, with the caret at the end. A reply being written stops first. Says "Your message is back in the box, to edit." |

**Markdown.** Rendered by `Prose variant="response"` (#41). `h1` uses `type-lead`; `h2` and `h3` use `type-subtitle`; `h4` and bold text use "response strong" (NA5). Inline code uses `type-code-inline`. Code blocks are `CodeBlock` (#42) with Copy; tables are `Table` (#31). Both scroll sideways inside themselves and can take focus. Links open in a new tab. Images are shown as links, never loaded (today's safety rule). Raw HTML is never rendered. A fenced `html` block becomes an Artifact Card ([U-10](#u-10-beside-pane-and-html-artifacts)).

**Layout.** Desktop: the drawn column, 720 px at most. The person's bubble is 300 px at most. Phone: as drawn. Medium: [U-03](#u-03-sizes-tablet-landscape-fold).

**States.**

| State (code) | Shows |
|---|---|
| Opening a chat | Three skeleton messages |
| Reading back (`earlier === "loading"`) | A `Spinner` pinned at the top centre of the list, named "Loading earlier messages". The message being read does not move. |
| The newest message has no reply (`canRetry`) | Under it, in `critical-text`: the server's notice, then `Button secondary` S **Try again** |
| A refused reply at the spend cap | The same line with the server's reason; the status already says paused |
| Sign-in expired | The line, plus the sign-in Banner of [U-04](#u-04-shell-notices) |
| The address names no chat | `EmptyState`: overline `Chat`, title "This chat isn't here.", body "It may have been deleted on another device.", action **New chat** |
| Offline | Messages already read on this device show (the offline store). The composer follows [U-08](#u-08-composer-chips-and-the-model-picker). |

**Keyboard and screen reader.** The message list is a focusable `group` named "Messages". Edit and Copy are in the tab order. Enter sends on a keyboard; Shift + Enter makes a line. On a touch keyboard Return makes a line and the button sends.

**Keeps and changes.** Keeps every behavior above; each has a test today. Keeps the "left your desktop" signal as `// cloud` on the reply. Changes: the chat's running cost leaves the head and moves to the Environments tab. The streaming phases get a word for "writing". On a phone, the head is the way to other chats and to the context.

**Data.** `Message`: `seq`, `content`, `status`, `alias`, `model`, `routing`, `inputTokens`, `outputTokens`, `costUsd`, `createdAt`. `LiveReply`: `text`, `route`. No task ID exists for the overline.

### U-08 Composer chips and the model picker

**Job.** Say who answers and what kind of chat this is, right where the message is typed.

**Where the chips sit.** DR §7 puts environment chips above the composer. A chat has no environment the server knows (question 13), so the drawn slot holds the chips that are true.

| Where | Chips |
|---|---|
| A new chat, every width | In the empty state, as drawn on Chat — New (phone and desktop): the model chips, then **Work** |
| A chat, desktop and medium | The drawn row above the composer: the model chip, then the repository chip when the chat has a task |
| A chat, phone and short screens | No chips row, so the bottom stays two bars (rules 5.4). "Who answers" is in the Chat sheet ([U-07](#u-07-conversation-states)). |

| Chip | Component | Behavior |
|---|---|---|
| Model, new chat | Single-choice `FilterChipGroup`: **Auto**, then each alias (`General`, `Coding`, …), while there are four choices or fewer (decisions §5). With more: one chip as a trigger (NA2) reading `Auto` or the choice, which opens the picker. | Auto is chosen by default. The choice is remembered (`warpcore.aliasChoice`). While Auto is chosen the chip reads `Auto // Coding` as the person types, from the code's rule. |
| Work, new chat | `FilterChip` used as a toggle, icon `work`, `aria-pressed`. On: the active look (inverted ink, contract 6.5). | On: the chat is created as work, and aliases that are not local leave the picker (the code's rule; see question 14). It cannot change later; the head's overline then says `Work`. |
| Model, in a chat | `FilterChip` as a trigger (NA2), `chevron--down`: `General`, or `Auto // General` | Opens the picker |
| Repository, in a chat | `FilterChip` as a button (NA2): `snds/lockdown // main` (the latest task's `repo`) | Opens the context panel on Envs |

Only the chosen model chip and Work, when on, show the active look.

**The picker.** `PopoverHeader` (#18) title "Who answers".

- Desktop and medium: a `Popover`, 420 px, anchored above the chip, as the drawn environment picker. Phone: the drawn sheet.
- Rows are `ListRow` inline with a `detail` line (#21). Facts go in the meta; the sentence goes in the detail, which wraps.

| Row | Title | Meta | Detail |
|---|---|---|---|
| Auto | `Auto` | | "Coding for code, files or errors. General otherwise." |
| Each alias | `General` | `qwen3.6:35b // $0.42 today` (`model`; spend when `GET /api/spend` lists the alias) | `description`. Then "Then gpt-oss-120b, claude-haiku-5-5" (`hosted`, `fallback`). |

- The chosen row is `selected` (the soft fill and the edge) and its status reads `Selected`.
- The drawn "Online" and "Offline" are left out: no alias reports it.
- Keyboard: opens with focus on the selected row; arrows move; typing a letter jumps; Enter picks and closes; Escape closes. Today's "Find an alias" field goes: the list is short and type-ahead does its job.

**The composer** (#46).

| State (code) | Field | Button | Status slot |
|---|---|---|---|
| Empty | Placeholder "Ask anything". Accessible name "Message". | **Send**, off | |
| Typing | Grows with its text to the code's maximum, then scrolls inside | **Send** | |
| Reply being written | | **Stop** (keeps its label with `loading` while it stops) | |
| Send pressed while offline (`waitingToSend`) | Keeps the text | `time` icon, named "Waiting to send. Cancel" | "Sends when you're back online." |
| No alias available | | **Send**, off | "No models connected." and a text button **Connect** (opens `/settings/models`). This line is Send's reason. |

A draft is kept per chat and survives a reload, a rotation and a fold (today's behavior).

**Phone.** The composer above the bottom row, as drawn. With the keyboard open the floating rows hide.

**Keeps and changes.** Keeps Auto, the remembered choice, the Work switch at the start, drafts, waiting to send. Changes: the alias popover's search field goes; the Work toggle becomes a chip; the drawn environment chips hold model and repository facts (question 13).

**Data.** `AliasInfo`: `alias`, `description`, `model`, `fallback`, `hosted`. `AliasSpend.todayUsd`. `partition`. The latest task's `repo.remote` and `repo.baseRef`.

### U-09 Context panel tabs

**Job.** Show what belongs to this chat: its tasks, what it made, where it runs, and the files its tasks touched. Sean asked for these four tabs (DR §7). Each one below shows only what the server has.

**Frame.** As drawn: four chips that act as tabs, and the collapse button. All four tabs always show, so the panel does not change shape between chats. A count shows only when it is above 0.

| Tab | Count |
|---|---|
| Tasks | This chat's tasks that have not ended |
| Artifacts | Canvases + notes + diffs. Pages are not counted: only the loaded messages are known. |
| Envs | None |
| Files | Files read plus files changed, each path once. `…` until the changed files have loaded. |

**States on desktop.**

| State | What shows | From here |
|---|---|---|
| Open | The panel, 400 px (320 to 560) | The panel head's collapse button goes to Rail |
| Rail (the default) | A 48 px rail with each tab's icon and count; the Tasks item is `live` while a task of this chat runs | A rail item opens the panel on that tab. **Hide context** at the rail's foot goes to Hidden. |
| Hidden (focus) | The conversation only, with the drawn focus head | The head's `open-panel--right` (**Show context**) goes to Open |
| A beside pane is open | The pane; the chat list, the panel and the rail hide (drawn) | Closing the pane returns to the state before |

The chat list shows or hides with **Hide chats** and **Show chats**, or Cmd or Ctrl + \. Under 1280 px, opening the panel hides the list; the focus head's `chat` button brings the list back and turns the panel to the rail. The state is kept on the device.

**Tasks tab.**

| Region | Content |
|---|---|
| The one block | At the top of the tab, for the oldest task of this chat that waits on the person: its question ([U-13](#u-13-task-question)), its hold ([U-14](#u-14-holds-gaming-and-stopping)), or for a proposal a `NeedsYou`: title the task's title, body `06 files changed // +212 −48`, solid **Review** (opens the diff beside the chat), text **Stop task**. Its title takes `// +1` when more wait. |
| `SectionHeader` "Waiting on you" with count | The other waiting tasks of this chat: ordinary rows with a trailing `Button secondary` S (#21): **Answer**, **Review** or **Open** (decisions §2) |
| `SectionHeader` "This chat" with count, action **New task** | One `ListRow` per task of `GET /api/tasks?sessionId=`. Order: planned, running, ended. Title: `title`. Meta: `Coding // snds/lockdown // step 3 of 4` (`alias`, repo, `progress`). Status by `state`: `Planned`, `Queued`, `+ Running 02:14` in the live tone with the progress bar (`elapsedMs`, steps done of steps), `Paused`, `Done`, `Stopped`, `Failed`. A row opens the task beside the chat ([U-10](#u-10-beside-pane-and-html-artifacts)). New task opens [U-11](#u-11-new-task) with this chat chosen. |
| `SectionHeader` "Elsewhere" with count | Tasks of other chats that are running or waiting, from `GET /api/tasks`. Meta: `<chat title> // Coding`. A row goes to `/tasks/<id>`. The drawn tab lists other chats' tasks too; this keeps that. |
| Empty | Overline `Tasks // 00`, title "No tasks in this chat.", body "Coding work, in a sandbox. You check the plan, then review the changes.", action **New task** |
| The server cannot run tasks (`available` is false) | `Banner tone="info"`: "Tasks can't run on this server yet." |

**Artifacts tab.** Rows are `ArtifactCard`. A card opens beside the chat.

| Section | Rows from | Card |
|---|---|---|
| "Canvases", action **New canvas** | `GET /api/sessions/<id>/docs`, kind canvas | Icon `document`. Title. Meta `Canvas // edited 14:04`. |
| "Notes", action **New note** | Same, kind note | Icon `notebook`. Meta `Note // edited 13:20`. |
| "Diffs" | Tasks of this chat that have a diff: one that waits on a proposal, or one whose `resolution` is set. Known without a fetch. | Icon `compare`. Title: the task's title. Meta `Diff // 06 files // +212 −48`, from `GET /api/tasks/<id>/diff`, fetched when the tab opens; `Diff // …` until then. |
| "Pages in view" | Fenced `html` blocks in the loaded messages | Icon `code`. Title: the page's own `<title>`, or "Page". Meta `HTML // 124 lines // 14:06`. |

New canvas and New note make "Untitled canvas" or "Untitled note" in this chat at once and open it. No version text is shown: nothing stores versions. Empty: overline `Artifacts // 00`, title "Nothing made yet.", body "Canvases, notes, pages and diffs from this chat appear here.", action **New canvas**.

**Environments tab.** The drawn tab shows machines and connections. The server lists neither. This is what it can say about where the chat runs:

| Section | Rows (`FieldRow`) | From |
|---|---|---|
| "Model" | **Route** first: "Your desktop", "Cloud", or "Cloud, as a fallback". Then **Alias** `General`, **Model** `qwen3.6:35b`, **Context** `12,480 tokens`, **Cost** `$0.42` with action **Spend**. | The last reply: `model`, `routing`, `alias`, `inputTokens`; the sum of `costUsd`. Before any reply: Alias only. |
| "This chat" | **Project** `Lockdown`, action **Change** (the Project layer of [U-06](#u-06-chats-list)). **Work** "Stays on your desktop", for a work chat only. | `projectTag`, `partition` |
| "Repository" with count `01` | One `ListRow`: title `snds/lockdown`, meta `main`. Under it, caption "From this chat's latest task." | The latest task's `repo` |
| "Workspace" | **Synapse**: `Attached // 06 files`, "Nothing matched", "Locked", or "Not reachable" | The latest task's `context.state`. Absent when the server has no Synapse link (`context` is null). |
| "Download sources" with count, action **Manage** | One `ListRow` per source that applies to this chat's project, plus npm: title `name`, meta the host, status the risk word of [U-23](#u-23-task-settings-and-download-sources) | `GET /api/sources`; Manage opens `/settings/tasks` |

Sections with nothing to show are left out. There is no environment picker and no on or off switch.

**Files tab.** No frame draws it. Two real kinds of file belong to a chat's tasks. Rows use the drawn Review file row: the path as the title, cut in the middle when long (#20), and a status word.

| Section | Rows | From |
|---|---|---|
| "Read by tasks" with count | Grouped under each task's title as an overline. A line of `Badge`s for the skills that matched (`skills`). One row per file, status `~2k` (tokens). Then a text button "4 more didn't fit" that opens a list of those paths under it (`Collapsible`). | `task.context` when `state` is `attached` |
| "Changed by tasks" with count | Grouped the same way. Status **Added**, **Modified**, **Deleted** or **Renamed**. A row opens that task's diff beside the chat, at that file. | The task's proposal `files`, or its diff, fetched when the tab opens |
| A task with no workspace context | One caption line under its overline: "Nothing in your workspace matched this task.", "Synapse is locked. Unlock it, then edit the task to pick again.", or "Synapse didn't answer, so this task runs without workspace context." | `context.state`: `none`, `locked`, `unreachable` |
| Empty | Overline `Files // 00`, title "No files yet.", body "Files appear when a task reads your workspace or changes a repo." No action. | |

**Resize.** The panel's inner edge is a drag handle: 320 to 560 px, 400 by default, remembered, movable with the arrow keys (#10). This keeps today's tested behavior.

**Medium.** A right side sheet, 400 px, opened by the head's `open-panel--right`. **Phone.** The context sheet, opened from the Chat sheet's rows or from the chat context strip (drawn), with these same four tab bodies. **Book fold.** Always open in its half.

**Keyboard and screen reader.** The chips are a `tablist`; arrow keys move, and the tab body is the `tabpanel`. Only the first question on screen listens for the Y, N and 3 keys.

**Keeps and changes.** Keeps: this chat's tasks with answers in place, canvases and notes with their New buttons, every fact of today's details list, the context chip's content. Changes: one scrolling panel becomes four tabs, starting as the rail (question 23); an open task or doc moves out of the panel to the beside pane; the "left your desktop" line becomes the Route row (first here) and the reply's `// cloud` (U-07).

### U-10 Beside pane and HTML artifacts

**Job.** Open one thing a chat made, next to the chat, without leaving it.

**What opens here.** A page (an HTML block from a reply), a canvas or note, a task's diff, a task.

**Entry.** An `ArtifactCard` in the message stream or the Artifacts tab. A task row in the Tasks tab. **Review** on a proposal. A file row in the Files tab.

**Address.** `?beside=page:<seq>.<n>` (the message's `seq`, and the n-th fenced `html` block in it, from 1), `canvas:<id>`, `note:<id>`, `diff:<task id>`, `task:<task id>`. When a page's message is not loaded, the app fetches it (`?after=<seq − 1>`). A reload or a rotation keeps the pane open.

**Desktop layout.** The drawn "Artifact open" frame. The chat list, the panel and the rail hide. The conversation keeps 600 px (400 at least). The pane takes the rest: 696 px by default, 480 at least, resizable (#10).

| Region | Content |
|---|---|
| Head (`PageHead size="sm"`, #6) | Overline and title by kind, below. Right: the kind's own actions, then `FloatButton` `maximize` (the pane takes the full width; it becomes `minimize`), then `close`. |
| A needs-you block | A task's block sits under the head, never at the pane's foot, so it stays clear of the composer's send button (rules 2.5 rule 7) |
| Body | By kind, below. The body scrolls; the head stays. |

| Kind | Overline | Title | Own actions | Body |
|---|---|---|---|---|
| Page | `Artifact // page` | The page's `<title>`, or "Page" | A single-choice `FilterChipGroup` under the head: **Page**, **Code** | Page: the code's `ArtifactFrame` (a locked frame on the artifact host, in the app's theme, as tall as the page reports). Code: a `CodeBlock`. |
| Canvas or note | `Canvas // edited 14:04` | The doc's title | [U-17](#u-17-canvas-and-note-editor) | The editor |
| Diff | `Diff // 06 files // +212 −48` | The task's title | **Patch** | The review of [U-15](#u-15-task-list-and-detail-states) |
| Task | `Task // Running` (its state) | The task's title | `launch` named **Open in Tasks** | The task detail of [U-15](#u-15-task-list-and-detail-states), from the part under its title (the pane head is the task's head) |

The drawn **Share** button is left out: no link to an artifact exists.

**HTML blocks in a reply.** Today the code shows inline with a Code or Page switch. In this design the block is an `ArtifactCard` from its first line, so a long page does not push the reply's words off the screen.

1. While the reply is being written: the card is `state="writing"` (NA3), meta `HTML // writing` in the live tone. Opening it shows **Code** only, filling in as it arrives.
2. When the reply is complete: the meta reads `HTML // 124 lines`. Opening the card runs the page: **Page** shows first (question 9).
3. If the server has no artifact host (`artifactOrigin()` is empty): the block stays a plain code block, as today.

**Phone.** Each kind opens as a pushed full screen, in the drawn pattern: `TopBar` with `close` and the title. A page shows the Page and Code chips under its overline and has no bottom row. A diff is `/tasks/<id>/review`. A task is `/tasks/<id>`. **Medium.** The pane takes the whole column, with `close` in its head.

**States.** The frame is loading: a `Skeleton` block. The doc, task or page is gone: `EmptyState` "This isn't here any more." with **Close**. Only one thing is open at a time; opening another replaces it. Changing chat closes the pane (today's rule).

**Keyboard and screen reader.** The pane is a `complementary` region named by its title. Escape closes it when focus is inside. Focus moves to the pane's title on open and back to the card or row on close.

**Keeps and changes.** Keeps: the locked frame and its theme, a task or doc open next to its chat (question 8). Changes: the inline Code or Page switch becomes a card and the pane; opening a finished page's card runs it (today the code shows first, and the page runs only on the switch).

### U-11 New task

**Job.** Tell an agent what to do, and where. The drawn form has Task, Workspace, Agent, Budget cap, Risk and a toggle. The server needs a repository and a chat, and has no workspace, risk or toggle. This is the drawn form with the real fields.

**Entry.** The top bar's **New task** on the Tasks tab. Create on the phone's Tasks tab. Quick create. **New task** in a chat's Tasks tab. **New task from this one** on an ended task: it fills every field from that task, the plan included.

**Flow.** 1. Fill the form. 2. Press **Plan**. 3. If Chat is "New chat", the app first creates a chat named after the task's first line (`POST /api/sessions`), and the form's Chat field switches to that chat, so a retry never makes a second one. 4. It creates the task (`POST /api/sessions/<id>/tasks`), which the server makes as `planned`. 5. The form closes and the task opens on its plan ([U-12](#u-12-plan-review)). Nothing runs yet.

**Desktop and medium.** The drawn dialog, `form` size. Overline `New task`, then `// snds/lockdown` once Repo is valid. The title mirrors the first line of Task, as drawn; "New task" while it is empty.

| # | Field | Component | Rules |
|---|---|---|---|
| 1 | **Task** | `TextField` multiline, 3 rows, grows to 8 then scrolls | Needed. 100,000 characters at most. Placeholder "What should it do?" |
| 2 | **Chat** | A picker: a field-like trigger that opens an `AdaptivePopover` with `PopoverHeader` "Chat" and a `Command` list, filtered as the person types | "New chat" first, then chats by `updatedAt`, newest first. Starts on the open chat when the form was opened from one; otherwise on "New chat". Helper: "The plan, questions and changes stay with this chat." |
| 3 | **Repo** | `TextField`, URL keyboard, no spell check | Needed. Placeholder `https://github.com/you/repo.git`. Starts with the chosen chat's latest task's repo, else the last one used on this device (`warpcore.taskRepo`). Checked when focus leaves: an https address, outside this server, with no login in it. |
| 4 | **Branch** | `TextField` | Starts as `main`. Sits beside Repo, at one third of the row. Checked when focus leaves. |
| 5 | **Alias** | Single-choice `FilterChipGroup` (drawn as Agent) while there are four aliases or fewer; otherwise a `FieldRow` with **Change**, opening a menu (decisions §5) | Starts on `coding` when it exists. Helper: "Tasks never use a provider that may train on prompts." |
| 6 | **Budget cap** | `TextField`, number, leading `$`, trailing `/ 10` | Starts at the per-task cap from `GET /api/spend/caps` ($2.00 if that fails). $0 to $10, whole cents. Helper, as drawn: "Stops at the cap." |
| 7 | **Review** | A `FieldRow` with fixed text, no toggle | "You check the plan before it starts, and review the changes before anything lands." This replaces the drawn "Ask before merge" toggle, which could never be off. |
| 8 | **Plan**, only from New task from this one | `FieldRow`, text action **Clear** | `04 steps // from Migrate vault login`. Sent as `plan`. Clear drops it, and the server plans afresh. |

Footer: **Cancel** (secondary), **Plan** (primary, icon `list--checked`). The drawn button reads "Start task"; a task cannot start before its plan is checked, so the word changes. While Plan is off, the line under it reads "Needs a task and a repo." or the first field's error.

The drawn Workspace and Risk fields are left out. A task takes its project from its chat.

**Phone.** The drawn full screen: `close`, "New task", primary `checkmark` named **Plan**. The same fields, stacked, in the same order. Repo and Branch are two rows. The Chat picker is a sheet.

**States.**

| State | Shows |
|---|---|
| Sending | **Plan** shows its loading state; fields are locked |
| The server refused | A `Banner tone="critical" size="compact"` above the footer with the server's sentence. Everything typed stays; a chat made in step 3 stays chosen. |
| Closed with text in it | Cancel discards. Closed any other way, the text is kept until a task is planned or the page reloads; reopening the form shows it (4.0). |
| The server cannot run tasks | The form still plans. The plan screen says so and holds Start. |

**Keyboard and screen reader.** Focus starts in Task. Cmd or Ctrl + Enter presses Plan. Each error is tied to its field (`aria-describedby`) and is said when it appears.

**Keeps and changes.** Keeps: instructions, repo, branch, the remembered repo, the Plan step. Asks for a chat (question 20). Adds three things the API already takes and the form never sent: the alias, the cap and, from an earlier task, its plan. Changes: the form leaves the chat's panel and becomes global, so it gains the Chat field.

**Data.** `CreateTaskRequest`: `instructions`, `repo.remote`, `repo.baseRef`, `alias`, `spendCapUsd`, `plan`. `policy` stays `auto` and `urgent` stays false, as today (question 21).

### U-12 Plan review

**Job.** Check and change the plan before anything runs. A task never starts by itself; it waits here for Start, however long.

**Entry.** Straight after Plan in [U-11](#u-11-new-task). Later: any task whose state is `planned`, from the Tasks list (its Planned chip), the chat's Tasks tab, or Search. Address `/tasks/<id>`.

**Flow.** 1. Read the steps. 2. Edit, remove or add steps. 3. Press **Start**. If the steps changed they are saved first (`PATCH /api/tasks/<id>`), then the task starts (`POST …/start`). 4. The same screen turns into the running detail.

**Desktop.** The Tasks section's right column (534 px in the drawn frames). The same component fills the beside pane in a chat.

| Region | Component | Content |
|---|---|---|
| Head | Overline, title | `Planned // snds/lockdown // main` (`repo`). Title: `title`. |
| What was asked | `type-body` | `instructions`. Three lines, then a text button **Show all**. |
| "Plan" with count | `SectionHeader`, then an ordered list | One `TextField` per step that grows with its text (48 px at least), with the two-digit index (`01`) in its leading slot and a ghost icon button `close` named "Remove step 1" in its trailing slot, both on the first line. 500 characters a step. 8 px apart. Remove is off when one step is left; its line reads "A plan needs one step." |
| Add | Text button, icon `add` | **Add step**. Off at 30 steps, with the line "30 steps at most." |
| "Runs with" | `SectionHeader collapsible` (#26), open here, then `FieldRow`s | **Alias** `Coding`. **Cap** `$2.00`. **Context**: `06 files // ~12k tokens`, action **Show**; or "No workspace context" with the reason as the value's second line. Context is absent when the server has no Synapse link. |
| Buttons, under the content | Three buttons | **Start** (primary, icon `play`), **Cancel task** (secondary), **Open chat** (secondary) |

**Context, shown.** **Show** opens what the context chip holds today. In a chat it switches the panel to Files. In the Tasks section it opens an `AdaptivePopover` with `PopoverHeader` "Workspace context": the skills as `Badge`s, then each file with its token count, then "4 more didn't fit."

**Phone.** A pushed screen in the drawn task-detail pattern. `TopBar` overflow menu (drawn): **Open chat**. Bottom row: `FloatButton extended` neutral **Cancel task** (`stop--filled`), `FloatButton extended` primary **Start** (`play`), because Start spends (decisions §10).

**States.**

| State | Shows |
|---|---|
| Every step is empty | **Start** is off, with the line "Every step is empty." Empty steps are dropped when it is pressed. |
| The server cannot run tasks (`available` is false) | **Start** is off, with the line "Tasks can't run on this server yet." |
| Saving or starting | **Start** shows its loading state; steps are locked |
| Failed | The convention's line above the buttons |
| Cancel task | `ConfirmDialog`: "Cancel this task?", body "Nothing has run. It moves to Done as stopped, and New task from this one can plan it again." **Cancel**, **Cancel task**. Then the toast "Cancelled <title>". |

**Why this is not yellow.** The person made this task a moment ago, so the plan is the next step of their own action. It gets one primary button, not a needs-you block. The server also leaves planned tasks out of its needs-you count, and the count and the color should agree (question 11).

**Keyboard and screen reader.** The steps are an `ol` named "Plan"; each field is named "Step 1". Enter moves to the next step. Cmd or Ctrl + Enter presses Start. After a step is removed, focus moves to the step that took its place.

**Keeps and changes.** Keeps every control of today's plan card. Changes: a card in a narrow panel becomes a full detail screen; the context chip becomes a row; Cancel asks first.

**Data.** `TaskView`: `title`, `instructions`, `plan[]`, `repo`, `alias`, `spendCapUsd`, `context` (`state`, `skills`, `files[]`, `tokens`, `left[]`).

### U-13 Task question

**Job.** An agent stopped to ask something. Answer it fast, and see how long is left: the server answers "deny" by itself after 30 minutes.

**Entry.** The needs-you strip or block of [U-04](#u-04-shell-notices) (`Question // 28:14`, action **Answer**). The Tasks tab's count. The task's row, which says `Needs you`.

**The block.** `AgentPrompt` in the needs-you look (#44, NA4). It is the screen's one needs-you.

| Part | Content |
|---|---|
| Overline | `Question // denies in 28:14`, counting down on this device from the server's `expiresInMs`; under a minute, `Question // denies in 45 S`. `// +1` follows when more wait. |
| Body | `question`, with its line breaks, in `type-body`. Six lines, then it scrolls inside the block. |
| A yes-or-no question (`permission` is true) | Solid **Deny**, marked `safe`. Text buttons **Allow once** and **Always for Lockdown** (the task's `projectTag`; "Always for this project" when there is no tag or the name is too long). In that order. |
| An open question | A two-row `TextField` "Your answer", solid **Reply**, text button **Deny** |
| Sending | The pressed button shows its loading state; the others are off |
| It failed | The block opens again with the convention's line |
| Time ran out | The server denies. The block goes at the next look. The activity log says "No answer in time: denied". |

**Focus.** Opening the task's screen moves focus to **Deny** (decisions §2), unless focus is in a field. A block that arrives while the person is busy elsewhere does not take focus.

**If Sean allows only one text action in a needs-you** (question 3): Always leaves the button row and becomes a checkbox "Always for Lockdown" above it; with it ticked, Allow once answers `always`.

**Where it sits.**

| Place | Position |
|---|---|
| Desktop, Tasks detail | The foot of the detail column, where the drawn review block sits. It stays in view while the column scrolls. The row of **Stop** and **Open chat** sits above it. |
| Phone, task detail | First thing under the title and summary, above Steps, with its options in place (NA4). Bottom row: `FloatButton extended` neutral **Stop**; no primary. **Open chat** is in the `TopBar` overflow menu. |
| Chat, context panel | The top of the Tasks tab |
| Chat, beside pane | Under the pane head |
| Any other screen | The top block or the strip of [U-04](#u-04-shell-notices), whose **Answer** opens one of the places above |

**Keys.** By meaning, whatever the order on screen (NA4): Y allows once, N denies, 3 allows always. These are today's meanings, and one key can never allow for good. Only the first question on screen listens, and only while focus is not in a field.

**Screen reader.** The block is `role="group"` named "Question from the task". The time left is said once on arrival, at 5 minutes and at 1 minute, never every second.

**Keeps and changes.** Keeps every answer, the timer, what each key does, and answering from inside the chat. Changes: the look moves from a bordered card to the needs-you field; Deny is the solid button (question 2); the reply button reads Reply (today Send); on a phone the options show in place (today an Answer button opens them in a sheet).

**Data.** `TaskWaiting` of kind `question`: `question`, `permission`, `expiresInMs`. `POST /api/tasks/<id>/answer` with `once`, `always`, `deny`, or `reply` and its text.

### U-14 Holds gaming and stopping

**Job.** Say why a task is not moving, in a word and a mark, and offer the one thing the person can do about it.

| State (code) | List row | Detail | The person can |
|---|---|---|---|
| **Held by the monitor** (`waiting.kind === "monitor"`) | Status `Needs you`. Meta adds `// monitor`. | A `NeedsYou` block, placed as in [U-13](#u-13-task-question): title `Monitor // BND-001 // MON-0007` (`code`, `issueId`), body `title`, then "Triage opens Claude Desktop, with the prompt filled in." Solid **Triage**. Text button **Go on**, only when `resumable`. | Look first, then let it go on |
| **Paused for a game** (`gaming.how === "paused"`) | Status `Paused`. Meta adds `// game`. | In the run row: a neutral `Badge` with the `game--console` icon, "Paused for a game". | Nothing. It goes on when the game ends. Stop still works. |
| **Moved for a game** (`gaming.how === "migrated"`) | Its normal status. Meta adds `// moved to strongest` (`alias`). | The same `Badge`: "Moved to strongest". | Nothing. It finishes there. |
| **Stopping** (`stopping` is true) | Status `Stopping` | **Stop** keeps its label with `loading` until the run has ended; the status says `Stopping` | Wait |
| **The server cannot run tasks** (`available` is false) | | Start's reason line of [U-12](#u-12-plan-review) | Nothing |

- The gaming badge's accessible name is the full sentence the code has: "Paused while the desktop games. It goes on when the game ends." or "Moved from coding to strongest for a game. It finishes there."
- The activity log keeps the game's marks: "Paused for a game", "Moved for a game to strongest", "Game over: going on".
- A hold is not agent activity, so none of these use the live color.
- **Stop** is one press, as today: a runaway task must stop at once ([6.4](#64-departures-from-the-cross-app-decisions)). It is a labelled button, never a full swipe.

**Chat.** The monitor block can be the Tasks tab's one block.

**Keeps and changes.** Keeps every state and both monitor actions. Changes: **Triage** becomes the solid action and **Go on** the quiet one; today it is the other way round (question 10).

**Data.** `TaskWaiting` of kind `monitor`: `issueId`, `code`, `title`, `triage`, `resumable`. `TaskView.gaming`: `how`, `fromAlias`, `since`. `TaskView.stopping`.

### U-15 Task list and detail states

**Job.** The drawn Tasks screens, for every state the server has and with only the facts it has.

**List.**

| Part | Content |
|---|---|
| Chips | `FilterChipGroup scroll` (#25), each with its count: **All**, **Planned**, **Running**, **Waiting**, **Done**. Planned: `planned`. Running: `queued`, `thinking`, `working`, `paused` (a paused row says Paused). Waiting: `needs_you`. Done: `done`, `stopped`, `failed`. The four add up to All. Planned is added to the drawn four, so a plan that waits for Start is never out of sight (question 11). |
| Order | Tasks that need you first, then newest `updatedAt` |
| Row | No index: the server has no task number, and a position would read as one (rules 1.3; wish 3). Title: `title`. Meta: `<chat title> // Coding // 3h` (`sessionTitle`, `alias`, `updatedAt`), plus the marks of [U-14](#u-14-holds-gaming-and-stopping). Status: the state's word. A working task shows `+ Running 04:12` in the live tone and its progress (steps done of steps). The overflow button (#21): **Open**, **Open chat**, **Stop** or **Cancel task**. |
| Page head | Overline `Tasks // 03 running // 01 waiting on you`, then `// 01 planned` when any; the numbers are the chips' counts. Count `/12` (`/200+` at the cap). Actions: the Monitor entry ([U-05](#u-05-monitor-review)); **Check again** on a phone. |
| Foot, at the cap | "Showing the newest 200." |

| List state | Shows |
|---|---|
| No tasks at all | `EmptyState`: overline `Tasks // 00`, title "No tasks yet.", body "Give an agent coding work. You check the plan, then review the changes.", action **New task** |
| Waiting is empty (drawn) | As drawn. The body's last sentence uses the real count, or is left out at 0. |
| Planned, Running or Done is empty | Title "Nothing is planned.", "Nothing is running." or "Nothing has finished." No action. |
| Loading, failed | The conventions |

**Desktop detail.** The first row is selected on arrival, so the right column is never blank while the list has rows. Decisions §9 allows it here: the list puts what waits on the person first.

**The detail, every state.** Head: overline `<State> // <repo> // <branch>` (`Needs you // snds/lockdown // main`), title `title`. The drawn `SEA-51 // Claude Code // risk 2` has no data. Parts used below:

- **What was asked:** `instructions`, three lines, then **Show all** (as drawn on Needs you).
- **Runs with:** `SectionHeader collapsible` (#26), closed to one line, `Coding // $2.00 cap // 06 files`. Open: Alias, Cap, Context with **Show** (as in [U-12](#u-12-plan-review)), and on a running task the instructions too. Today's context chip shows for every task; this keeps it.
- **Steps:** `SectionHeader` "Steps" with count. One indexed `ListRow` per step of `plan[]` (the index is the step's real number). No meta line. Status: `Done`, the live mark while it runs, `Next`, `Failed` or `Stopped`. A row opens its trace under it: the step's summary, the files it changed, the last line of its last command, and the marks between steps (answers such as "Allowed once", "Denied", "You: …"; "Stop asked", "Stopped", "Changes applied", "Changes rejected", notes, the game marks). The drawn "Your review", "Merge" and per-step results ("128 / 128 pass") are left out: they are not plan steps, and nothing records results.
- **Activity:** `LogRow`s from the trace, as drawn on Running.
- **Changes:** `SectionHeader` "Changes" with count and a text button **Patch** in its head (downloads `<title>.patch`). File rows as in Review; a row opens its diff, read only.
- **Spend:** `$0.42 of $2.00` with a 4 px segmented `Progress` (#29) that warns past 70% and turns critical past 90%, as the code's budget tone does.

**Detail by state.** Desktop buttons sit under the content, as drawn on Running and Failed. On a phone: the drawn `TopBar` overflow menu holds **Open chat**, and **Patch** when the task has a diff.

| State | Body | Desktop buttons | Phone bottom row |
|---|---|---|---|
| `planned` | [U-12](#u-12-plan-review) | **Start**, **Cancel task**, **Open chat** | Extended **Cancel task**; extended primary **Start** |
| `queued`, `thinking`, `working` | As drawn: the live row `Running 04:12`, `$0.42 of $2.00 // step 3 of 4` (`elapsedMs`, `spentUsd`, `spendCapUsd`, `progress`); Activity. Plus Runs with, closed. | **Stop**, **Open chat** (both secondary). No Pause. | Extended neutral **Stop** (`stop--filled`) |
| `paused` | As running, with the game badge | The same | The same |
| `needs_you`, a proposal | What was asked, Runs with, Steps. At the foot, the drawn `NeedsYou`: solid **Review diff**; text **Stop task** in place of the drawn "Pause task", which does not exist. | **Open chat** above the block | As drawn: neutral **Stop** (extended, in place of the drawn Pause), primary arrow named **Review diff** (it opens the review; it approves nothing) |
| `needs_you`, a question | The same, with the block of [U-13](#u-13-task-question) | **Stop**, **Open chat** above the block | Extended **Stop**; no primary |
| `needs_you`, a monitor hold | The same, with the block of [U-14](#u-14-holds-gaming-and-stopping) | **Stop**, **Open chat** above the block | Extended **Stop**; no primary |
| `done` | Status `Done // changes applied` or `// changes rejected` (`resolution`). `outcome` as body text. A link **Pull request** or **Commit** (`resultUrl`, new tab). Changes. Runs with, closed. Steps. | **Open chat** | Neutral `chat` named **Open chat** |
| `stopped` | Status `Stopped`. `outcome`. Changes, when it has a diff. Steps. | **New task from this one** (primary), **Open chat** | Neutral `chat`; primary `renew` named **New task from this one** |
| `failed` | The drawn critical `Banner`: title "Failed", body `outcome` (the server's own line, for example that it reached its spend cap). No **Raise cap**: a cap cannot change after a task is made. Changes, when it has a diff. Steps. | **New task from this one** (primary), **Open chat**. These replace the drawn "Retry with $4.00 cap" and "Close task". | Neutral `chat`; primary `renew` (the drawn icon) |
| The task is gone | `EmptyState`: "That task isn't here any more." | | |

**Review** (the drawn Review diff screens), with what the server has:

| Part | Content |
|---|---|
| Summary | `06 files // +212 −48`, counted from the diff. The proposal's own `summary` as one line of body. No test counts. |
| File list | The path, cut in the middle when long (#20); the state word **Added**, **Modified**, **Deleted** or **Renamed** (decisions §11). **Patch** in the list's head. |
| Diff | `DiffBlock` (#43) for the chosen file: added lines on the neutral wash, removed lines on `critical-soft`, `+` and `−` always shown |
| Buttons | **Reject** (secondary). One primary, named by what approving does (`applyAs`): **Push to main** (the task's `baseRef`), **Open pull request**, or **Approve** when the server does not say. |
| Approving is blocked (`applyBlocked` has text) | The primary is off. The server's reason is a visible line under the buttons, tied with `aria-describedby`; the primary stays in the tab order (#37). Today it is a tooltip on a disabled button, which a phone cannot show. |
| Reject | `ConfirmDialog`: "Reject these changes?", body "The task ends and nothing lands. The patch can still be downloaded." **Cancel**, **Reject**. |
| Approve | One press: this screen is the review that approvals open first (DR §6) |
| After either | The screen goes back to the task, now ended |

**Review on a phone.** `TopBar`: back (leaves the review, decides nothing), title "Review", action `download` named **Patch**. Bottom row: `FloatButton extended` neutral **Reject** at the start; `FloatButton extended` primary at the end with the `applyAs` word (decisions §10; question 5). The drawn frame shows an X and a checkmark with no words. A blocked reason sits as a line above the bottom row. **Medium:** two columns from 840 px.

**Row swipes on a phone,** with what the server has:

| Swipe | Action | Notes |
|---|---|---|
| Left | **Stop** (neutral), on tasks that are queued, running, paused or waiting. **Cancel task** on a planned task; it opens its question. | Never a full swipe: neither can be undone. The row opens and stops. No **Pause** until the server has one. |
| Right | One action, only when the task waits: **Review** (a proposal; needs-you tone, as drawn), **Answer** (a question), **Open** (a monitor hold), **Plan** (planned; neutral) | It only opens the screen. Nothing is approved by a swipe. |
| Ended tasks | None | |

The other path for every swipe is the row's overflow menu (4.0).

**Keeps and changes.** Keeps: every state, the trace, the patch download, the result link, the blocked reason, the context chip. Changes: the task detail leaves the chat's panel for the Tasks section (it can still open beside its chat, [U-10](#u-10-beside-pane-and-html-artifacts)); filters are renamed to the drawn four, plus Planned; Reject asks first.

### U-16 Docs list and New doc

**Job.** Find a doc again, or start one.

**List.** The drawn list, with the groups that exist. It asks twice, `GET /api/docs?kind=canvas` and `?kind=note`, so each kind gets its own newest 100 (today's kind filter asks the server the same way).

| Part | Content |
|---|---|
| Page head | Overline `Docs // 41` (canvases plus notes; with a plus when either is capped). Title "Docs". On a phone the actions hold **Check again**. |
| Sections | "Canvases" and "Notes", each with its count, newest edit first. These replace the drawn "Linked to tasks" and "Policies", which the server cannot tell apart. A section at its cap ends with "Showing the newest 100. Search finds older ones." |
| Row | Title: `title`. Meta: `<chat title> // edited 3h` (`sessionTitle`, `updatedAt`). No status. |
| Desktop reader, nothing chosen | Overline `Docs`, title "Nothing open.", line "Pick a doc to see it here." A doc opens when the person picks it, or from its address. The drawn frame shows a doc already open; the list does not put what waits on the person first, so nothing is picked for them (decisions §9). |

Today's search field and kind filter are covered by Search (its Docs chip, with Canvases and Notes as two sections) and by the two sections here.

| State | Shows |
|---|---|
| No docs | `EmptyState`: overline `Docs // 00`, title "No docs yet.", body "Canvases are shared with models. Notes are yours.", action **New doc** |
| Loading, failed | The conventions |

**New doc.** A doc always belongs to a chat, so the form asks which.

- Entry: the top bar's **New doc** on the Docs tab, create on the phone's Docs tab, quick create.
- `AdaptiveDialog`, `form` size; a sheet on a phone. Title "New doc".

| Field | Component | Rules |
|---|---|---|
| **Title** | `TextField` | Optional. Placeholder "Untitled canvas" or "Untitled note", by kind. 200 characters. |
| **Kind** | Single-choice `FilterChipGroup`: **Canvas**, **Note** | One helper line that follows the choice. Canvas: "Shared work, for you and models to edit together." Note: "Yours. A model sees it only if you add it to a message." |
| **Chat** | The chat picker of [U-11](#u-11-new-task) | The open or most recent chat first; "New chat" at the top. A new chat is named after the doc's title, or "Untitled canvas" or "Untitled note"; once made, the field switches to it. |

Footer: **Cancel**, primary **Create canvas** or **Create note** (it follows Kind). The new doc opens in the reader, ready to type in. Closed any other way than Cancel, the form keeps its draft for the session (4.0).

From a chat's Artifacts tab, **New canvas** and **New note** skip this form: they make the doc in that chat at once.

**Phone and medium.** The list is the tab's root. A row pushes the reader.

**Keeps and changes.** Keeps: every doc from every chat in one place, both kinds, opening one. Changes: Library becomes Docs; a doc opens in the Docs section's reader, where today it opens its chat with the panel on it (the reader's menu still has **Open chat**).

**Data.** `LibraryItem`: `id`, `sessionId`, `kind`, `title`, `sessionTitle`, `updatedAt`. `POST /api/sessions/<id>/docs` with `title` and `kind`.

### U-17 Canvas and note editor

**Job.** Read a doc and write in it, live with other devices and with models.

**Where it shows.** The Docs section's reader (drawn), and the beside pane in a chat. One component.

**Desktop layout.** The drawn reader column: text at 648 px (600 while the comments column shows, [U-18](#u-18-comments)).

| Region | Content |
|---|---|
| Overline | `Canvas // <chat title> // edited 13:40`. The drawn "Spec // SEA-51" has no data. |
| Title | `title`, as drawn |
| Under the title | Nothing. The drawn Owner, Reviewer and Status have no data. |
| Actions, right of the head (`FloatButton` M) | A comments button with the open count as its `mark` (NA1) and `aria-expanded` (canvas only). An overflow menu: **Rename**, **Add to message** (note only), **Open chat**, **Delete**. |
| Body | The BlockNote editor, in the editor skin (1.3). On desktop and medium it can be typed in at once; the drawn frame has no edit button there. |

**Phone.** The drawn reader: back, `edit`, overflow. It opens for reading, so scrolling never raises the keyboard. **Edit** makes it editable, and the button becomes `checkmark` named **Done**. The editor's toolbar scrolls sideways above the keyboard.

**In the editor.**

| Thing | Behavior |
|---|---|
| Slash menu | Typing `/` lists the block kinds, and **Diagram** ("A flowchart or sequence, written as text"). Built from Unicron's menu parts. |
| Formatting toolbar | Shows on a selection. On a canvas it includes **Add comment**. |
| Diagram block | The drawn diagram, with `role="img"`. **Edit diagram** opens a text field "Diagram text" and **Done**. Text that cannot be drawn shows one critical line and keeps the last good drawing. |
| Other people | Their cursors show in ink (`text-body`), with their name in an outlined label. Not the identity color, which now marks the one primary action (apps-contract §2). |

**Layers.**

| Layer | Content |
|---|---|
| Rename | The Rename layer of [U-06](#u-06-chats-list), titled "Rename canvas" or "Rename note" |
| Add to message (note) | Puts the note's text into its chat's message box, unsent. In the beside pane: the toast "Added to your message, not sent". From the Docs section: the app opens the chat with the text in the box, then the same toast. An empty note: the line "This note is empty." beside the menu. |
| Delete | `ConfirmDialog`: "Delete this canvas?" or "Delete this note?", body "<title> will be gone for good, on every device." **Cancel**, **Delete**. |

**States.**

| State (code) | Shows |
|---|---|
| Opening (`connecting`) | Skeleton lines |
| Connection lost (`away`) | One `type-meta` line under the head: `Reconnecting // edits sync when it's back`. Typing still works. |
| Gone (`refused`) | `EmptyState`: "This doc isn't here any more." |
| A long doc | The body scrolls; the head stays |

**Keyboard and screen reader.** The editor is named "Canvas content" or "Note content". Escape leaves the diagram text field. The overflow menu is reachable by Tab from the title.

**Keeps and changes.** Keeps: live sync, both kinds, the diagram block, add to message, delete with its question. Changes: the title is renamed through a layer, where today it is always an open field; the phone opens for reading (question 19); the sync layer itself is not touched (five canvas items wait on Yjs 14).

**Data.** `Doc`: `id`, `sessionId`, `kind`, `title`, `updatedAt`. Content moves over the sync connection only.

### U-18 Comments

**Job.** Talk about a passage of a canvas, and close the thread when it is settled. Notes have no comments.

**Flow.** 1. Select text. 2. **Add comment** in the toolbar. 3. Write, then **Comment**. 4. Others reply. 5. **Resolve**. A resolved thread can be reopened.

**Two layouts, by room.**

| Layout | When | Shape |
|---|---|---|
| Column | The reader's content box is 880 px or wider (the Docs section at 1440 px gives 894) | The text narrows to 600 px. A 32 px gap with a vertical rule, then a 240 px column: `SectionHeader` "Comments" with the open count. Shown or hidden by the head's comments button; remembered on the device. |
| Dock | Everywhere else: the beside pane, medium width, a phone | Under the editor, at most half its height. A 48 px bar "Comments" with the count opens and closes it (`aria-expanded`). On a phone it also has a grabber and can be dragged shut. |

**Content, the same in both.**

| View | Content |
|---|---|
| Writing a comment | The selected text as a two-line quote. `TextField` "Write a comment". **Cancel**, **Comment**. Tapping the canvas keeps the draft. |
| List | Open threads in the order they sit in the doc. Each row: the first comment, one line; the quoted text, one line, or "The text this was on is gone." Then `SectionHeader` "Resolved" with its rows. |
| One thread | A back link **All comments**. The quote. Each comment (#58): author ("You" for the reader), date and time, text, and a ghost `trash-can` button named "Delete comment by <author>". **Resolve** or **Reopen** (secondary). A reply box "Reply" with **Reply**, absent on a resolved thread. |
| Delete a comment | `ConfirmDialog`: "Delete this comment?", body "It will be gone for good, on every device." For the last one in a thread: "It's the last one in its thread, so the thread goes too, on every device." |
| Empty | "Select some text, then Add comment." |

Choosing a thread scrolls its text to the middle of the editor and marks it.

**Keyboard and screen reader.** Cmd or Ctrl + Enter sends a comment or reply; Enter makes a line. The region is named "Comments".

**Keeps and changes.** Keeps every action. Changes: on a wide Docs screen the comments sit beside the text they are about; today they are always under it (question 22).

**Data.** Threads live in the doc itself (`YjsThreadStore`), so they sync and save with it. Authors are stored by name.

### U-19 Search

**Job.** Find a task, a doc or a chat by its words, from anywhere.

**Entry.** Desktop: the top bar's search button, `/`, and the command menu's last row, "Search everything for …". Phone: the bottom-left button (drawn). Address `/search?q=opaque&in=all`.

**Layout** (decisions §6). The field, as the focal point. Under it the chips **All**, **Tasks**, **Docs**, **Chats**, each with its count: on desktop as drawn, on a phone as a scrolling row (`FilterChipGroup scroll`), which the drawn phone frame leaves out. Then the sections with counts. This one screen replaces the chat list's search and the Library's search.

| Section | From | Row |
|---|---|---|
| Tasks | `GET /api/tasks`, filtered on this device by the words in `title` and `instructions` (no task search exists on the server). It covers the newest 200 tasks; at that cap the section ends with "Searches the newest 200 tasks." | As a task list row |
| Canvases, Notes (both under the Docs chip) | `GET /api/docs?q=` with `kind=canvas`, then `kind=note` | Title. Meta `<chat title> // edited 3h`. `detail` line: `snippet`, with the matched words in `Highlight` (#45). |
| Chats | `GET /api/sessions/search?q=` (archived chats included) | Title. Meta `3h // Lockdown`, then `// archived` for an archived chat. `detail` line: `snippet`, marked. The row's overflow menu is the Chats list's. A result is a chat, not one message. |

The server sends 30 results per kind at most. A section at 30 shows `30+` and ends with "Showing the first 30. Add words to narrow it."

**States.**

| State | Shows |
|---|---|
| Nothing typed | The field has focus, with the chips. No caption and no recent searches: none are stored. |
| Typing | Asks 200 ms after the last key. Punctuation alone does not search (today's rule). |
| Searching | Skeleton rows under each section header |
| Nothing found | `EmptyState`: overline `Search // 00`, title "Nothing matches.", body "Try fewer or different words." No action. |
| One search failed | That section shows the convention's line and **Try again**. The others still show. |
| A result opened | Its own screen: `/tasks/<id>`, `/docs/<id>`, `/c/<id>`. Back returns to the same results. |

**Phone.** The field under the top row, the chips under it, the bottom row kept, the search button `current`, no tab active (decisions §6). **Medium.** The desktop column.

**Keyboard and screen reader.** Arrow Down from the field moves into the results; Enter opens one. Escape clears the field, then leaves Search. The field is a `searchbox`. A live region says "4 results" when they arrive.

**Keeps and changes.** Keeps: search of chat titles and messages, of doc titles and text with matches marked, and of notes only (the Notes section). Adds task titles. Changes: three search places become one (question 16).

### U-20 Spend

**Job.** See what was spent today against the cap, by alias, and change the caps.

**Entry.** Desktop: the status. Phone: the first row of Settings; the strip near or at the cap; the Cost row of a chat's Environments tab.

**Layout.** The drawn page, with the blocks that have data.

| Block | Content | From |
|---|---|---|
| Hero | `$3.40`, then "of $10.00 today". Desktop: `Metric size="hero"`. Phone: the default `Metric` size, as drawn (`$3.40` at the hero size is wider than the screen). | `todayUsd`, `capUsd` |
| Bar | Segmented `Progress` (64 segments on desktop, 32 on a phone), filled to the share spent, with a tick at 80% (#29) | The same |
| "By alias" with count (drawn as "By agent") | `ListRow` per alias: title `General`; meta `of $10.00` (the alias's own cap), then `// near cap` or `// paused`; status `$2.10`; the row's `progress` value is its share of its own cap, as today's per-alias meter | `aliases[]`: `alias`, `todayUsd`, `capUsd`, `state` |
| "Caps" | `FieldRow`s: **Daily cap** `$10.00`, **Per task** `$2.00`, each with **Change**. Then one caption: "Warns at 80%. Paid models wait at 100% until 00:00 UTC." | `GET /api/spend/caps` |

Left out, because the server has no such numbers: the four Metric tiles, "This month", the monthly cap, "Most expensive", and the task lists under each agent.

**States.**

| State (`spend.state`) | Shows |
|---|---|
| `ok` | The bar in the primary tone, as drawn |
| `warning` (80% and up) | The bar in the warning tone. A `Badge tone="warning"` "Near cap" beside the hero's caption. |
| `paused` (100%) | The bar in the critical tone. A `Badge tone="critical"` "Paused". One line: "Paid models wait until 00:00 UTC. Free local models still answer." |
| Loading | A skeleton hero and bar |
| Spend did not load | The conventions of 4.0 |
| Caps did not load | The Caps block shows one line, "Caps can't be changed right now.", and no rows |

**Change caps.** One layer for both caps: `AdaptiveDialog`, `form` size; a sheet on a phone. Title "Caps".

| Field | Rules |
|---|---|
| **Daily cap** | Number, leading `$`, trailing `/ 50`. $0 to $50, whole cents. |
| **Per task** | Number, leading `$`, trailing `/ 10`. $0 to $10, whole cents. |

Out of range: one line under the fields, "Daily $0–50, per task $0–10.", which is also **Save**'s reason while it is off. **Cancel**, **Save** (primary). Saved: the layer closes, and the page reads spend again. No toast.

**Phone.** The drawn screen, plus the Caps block under By alias. **Medium.** The two lower blocks stack.

**Keeps and changes.** Keeps: today's figure, each alias with its meter, both caps and their limits, the warning and paused marks. Changes: Spend leaves the Settings sheet and becomes the drawn page; the caps open in a layer.

### U-21 Settings frame

**Job.** Hold the settings the app has, so each can be found by name.

The drawn Settings is one page with four groups: Agents, Budget, Review, Notifications. The app's real settings are longer: model providers and download sources are lists with forms. All four apps use one `SettingsFrame` (#13, decisions §5): a 204 px section list, one content column up to 720 px, and a section head of a title and one line. The drawn row patterns are what each section is made of.

**Sections.**

| # | Section | Address | Line under the title | Holds | Was drawn as |
|---|---|---|---|---|---|
| 01 | Models | `/settings/models` | Accounts that answer when your desktop can't. | Model providers ([U-22](#u-22-models)) | Agents |
| 02 | Tasks | `/settings/tasks` | What a task may do without asking. | The review rule and download sources ([U-23](#u-23-task-settings-and-download-sources)) | Review |
| 03 | Appearance | `/settings/appearance` | How Warpcore looks on this device. | Theme ([U-24](#u-24-appearance)) | Not drawn |
| 04 | About | `/settings/about` | Versions of this app and the server. | This app and the server ([U-25](#u-25-about)) | Not drawn |

The drawn Budget group has no section of its own: it would repeat the Spend page's Caps block row for row. Its rows live on the Spend page and at the top of the phone's Settings. The drawn Notifications group is left out: the app sends none.

**Desktop.** The drawn page head: overline `Settings // sean@example.com` (the signed-in email from `GET /api/me`, in place of the drawn "workspace"), title "Settings". Then the frame. The section list is a `nav` of `NavItem`s with their index; the open one is `current`. Models shows the number connected as its count (`03`). About shows the update mark (#7) while a version is on offer. `/settings` opens Models.

**Phone** (decisions §5 and §8). `TopBar`: back, "Settings". Then, in order:

1. **Spend**, a `ListRow` with status `$3.40 of $10.00`. It pushes `/spend`. Whole-app places come first.
2. **The drawn rows, with real data.** `SectionHeader` "Models" with count: one `ListRow` per connected provider (its name as written, status `Connected`), each opening its detail. `SectionHeader` "Budget": `FieldRow` **Daily cap** `$10.00` with **Change** (the Caps layer of [U-20](#u-20-spend)), and a fixed `FieldRow` **At the cap**, "Paid models wait until 00:00 UTC." `SectionHeader` "Review": the fixed row **Before anything lands**, "You review every task's changes."
3. **`SectionHeader` "All settings"**: the four sections as rows, each with one fact: Models `03 connected`, Tasks `02 sources`, Appearance `System`, About `Up to date` or `1.6.3 ready` with the update mark. A row pushes its section (`TopBar`: back, the section's name).
4. One `type-meta` line: `Signed in // sean@example.com`.

**Medium.** `SettingsFrame` switches between the two forms by itself.

**Rules kept from today.** The app never reloads itself for a new version while a Settings address is open, a layer is open, or a field has focus.

**Keyboard and screen reader.** The section list is a `nav` named "Settings sections". Opening a section moves focus to its heading, so a screen reader starts where the eye does (today's rule for deep links). Cmd or Ctrl + , opens Settings.

**Keeps and changes.** Keeps every setting. Changes: a sheet becomes a page with addresses; Spend becomes its own page with a row here; Updates becomes About.

### U-22 Models

**Job.** Connect the cloud accounts that answer when the desktop cannot, and see what each one means for cost and privacy.

**Section.** Title "Models" and its line. Then the caption "Your messages go to the provider that answers."

| Region | Content |
|---|---|
| `SectionHeader` "Providers" with count | One `ListRow` per provider (#21). Title: `label`, as written. Meta: `free // general, coding // gpt-oss-120b` (`plan`, then each model with the aliases it serves), then `// rate-limited` (`rateLimited`). `detail` line, only when `trains`: "May train on prompts. Tasks never use it." Status Badge: `Connected` or `Not connected`. The row opens the provider's detail; its name is "Manage Groq" or "Connect Groq". |
| `SectionHeader` "Removed" with count, only when something was removed | One `ListRow` per `hidden` provider, trailing action **Add back** |
| Under the lists | `Button secondary` **Add endpoint**. Text button **Restore defaults**. |
| A person who is not an owner (`canEdit` is false) | Rows open the detail read only. Caption: "Only owners can change providers." |

**Provider detail.** `AdaptiveDialog`, `form` size; a pushed screen on a phone. Address `/settings/models/<id>`. Overline `Models // free`. Title: the provider's name.

| State | Body | Primary |
|---|---|---|
| Not connected, with a key | **Account ID** (only when `needsAccountId`; 32 characters, digits and a to f). `SecretField` (#49) "<name> API key", with the link "Get a key from <name>" (`keysUrl`). Its models, read only. | **Connect**. It keeps its label with `loading` while the key is checked. A refused key stays in the box with the server's reason under it. |
| Not connected, OpenRouter (`signIn`) | One line: "You approve on OpenRouter's site and come straight back." A text button **Paste a key** shows the key field and makes Connect the primary. | **Sign in with OpenRouter** |
| Connected | `FieldRow`s: **Status** Connected, action **Disconnect**. **Key** "Saved. Never shown again.", action **Replace key** (or **Sign in again** for OpenRouter). **Plan**: single-choice chips **Free**, **Paid**, only when it has both; it applies at once, silently. Then fields: **Name** (60 characters), and one field per alias, labelled with the alias, in mono, placeholder "Off". Emptying a field turns that alias off. | **Save**. With nothing changed it just closes. |
| Remove | A text button **Remove** in `critical-text` at the footer's left. `ConfirmDialog`: "Remove Groq?", "Its key goes too. You can add it back later." **Cancel**, **Remove**. | |

On a phone, Connect and Sign in with OpenRouter are full-width Buttons in the body; Save is the top-right `checkmark`.

**Disconnect.** `ConfirmDialog`: "Disconnect Groq?", body "Its key is dropped and can't be shown again. Connect it again with a key." **Cancel**, **Disconnect**. After it, the row says Not connected; no toast.

**Add endpoint.** `AdaptiveDialog`, `form` size; a pushed screen on a phone. Title "Add endpoint". Fields: **Name**. **Base URL** (starts as `https://`). **API key (optional)** as a `SecretField`. One field per alias, placeholder "Model ID, or empty". `ToggleRow` **May train on prompts**, on at first, with "Tasks won't use it while this is on." `ToggleRow` **Allow local network**, off at first, with "For a server on your LAN or Tailscale." Primary **Add**; while it is off, its line reads "Needs a name, an http or https address, and one model."

**Other actions.**

| Action | Result |
|---|---|
| **Add back**, **Restore defaults** | At once. The list updates. |
| Coming back from OpenRouter | `?settings=providers&signin=connected` opens this section with the toast "Connected OpenRouter". A failed one opens it with a critical `Banner`: "OpenRouter sign-in didn't finish.", action **Try again**. |

**States.** Loading: skeleton rows. Failed: the conventions.

**Keyboard and screen reader.** A key field never shows what was typed, and is never kept on the device: closing a form with a key in it asks "Discard changes?" (4.0).

**Keeps and changes.** Keeps every action in today's 489 lines, and who may use them. Changes: each provider's forms move from inside its card to a detail layer, so the list stays a list; Disconnect asks first. The first draft's link to a help page is left out: the app serves no help pages yet (wish 15).

**Data.** `ProviderInfo`: `id`, `label`, `keysUrl`, `connected`, `aliases[]`, `plan`, `plans[]`, `trains`, `rateLimited`, `signIn`, `needsAccountId`, `custom`, `baseUrl`. `ProvidersResponse.hidden[]`, `canEdit`.

### U-23 Task settings and download sources

**Job.** Say what a task may do without asking: nothing lands unreviewed, and it can download only from listed places.

**Section.** Title "Tasks" and its line.

| Region | Content |
|---|---|
| `SectionHeader` "Review" | One fixed `FieldRow`, no toggle: **Before anything lands**, "You review every task's changes." This is the drawn "Ask before merge", shown as the fact it is. The drawn "Risk 3 and up" row has no data and is left out. |
| `SectionHeader` "Download sources" with count, action **Add source** | Caption: "Where tasks can download from. Nothing else is reachable." Then one `ListRow` per source. |

**A source row** (`ListRow`, #21).

| Part | Content | From |
|---|---|---|
| Title | `name`, as written | |
| Meta | `read only`, then `// your key` (it has a key), `// whole host` (the address has no path), `// built in` (npm), then `// all projects` or the project names | `keyHeader`, `parseSourceUrl`, `projects` |
| `detail` line | `url` in `type-code-inline`, cut in the middle when long (#20) | |
| Status Badge | **Low risk** (neutral), **Medium risk** (warning), **Higher risk** (critical): `sourceRisk` 1, 2, 3. The word carries it; the tone only backs it up. These replace today's three colored bars (question 24). | |
| Trailing action | **Remove**. Not on npm, which is always there. | |

**Remove.** The row leaves at once. The toast "Removed Company registry" offers **Undo** for 6 s. The timer lives above the Settings page, in the app's undo store, so Undo still works if the person leaves the section; the source is deleted when the toast leaves. If the app closes first, nothing is deleted and the source is still listed next time. A key can never be read back, which is why the delete waits.

**Add source.** `AdaptiveDialog`, `form` size; a pushed screen on a phone. Title "Add source".

| Field | Rules |
|---|---|
| **Name** | 80 characters. Placeholder "Company registry". |
| **Address** | Starts as `https://`. Checked as typed after 8 characters: an http or https address of a host outside this server, with no query and no login. |
| **Projects** | Names with commas between. Placeholder "All projects". |
| **Add a key** (text button; absent when `keysAllowed` is false) | Shows **Key header** (starts as `Authorization`) and **Key** (`SecretField`). A key needs an https address. |
| Preview | Under the fields, as soon as the address is valid: the meta line and the risk `Badge` the row will have. It updates as the person types (`aria-live="polite"`). |

Primary **Add**. Errors follow the conventions. Closing with typed text asks "Discard changes?", since the form may hold a key.

**Phone.** The same rows. No swipe: Remove is already on the row.

**States.** Loading and failed: the conventions.

**Keeps and changes.** Keeps: npm always first, the risk level and what raises it, the key that goes in once, Undo. Changes: chips and bars become one meta line and one word; Undo outlives leaving the section.

**Data.** `DownloadSourceView`: `id`, `name`, `url`, `projects[]`, `keyHeader`. `SourcesResponse.keysAllowed`.

### U-24 Appearance

**Job.** Pick light or dark.

**Section.** Title "Appearance" and its line. One `FieldRow` **Theme** whose value is a single-choice `FilterChipGroup` (#22): **System**, **Stone**, **Graphite** (decisions §5; question 6). Stone has the tooltip "Light", Graphite "Dark".

- It applies at once, silently, and is kept on the device. The stored values stay `light`, `dark` and `system` in `warpcore.theme`, so nothing already saved changes. The phone's status bar follows.
- The Warpcore theme itself (blue-violet and cyan) is fixed. There is nothing else to choose.

**Phone.** The same row, stacked. **Keyboard.** The chips are a radio group; arrows move the choice. The command menu's Theme group does the same.

**Keeps and changes.** Keeps the three choices. Changes: a toggle group becomes chips in a Field Row, named after the two grounds.

### U-25 About

**Job.** Know which version is running and take a new one, for this app and, for owners, for the server. Decisions §3 renames Updates to About.

**Section.** Title "About" and its line. Built from Unicron's update rows (`UpdateStatusRow`, `AutoCheckSwitch`), in two groups.

**"This app".**

| Row | Content |
|---|---|
| `UpdateStatusRow` | Label **Version**. Value: the server's version for owners (`1.6.2-main.…`), else this build's short name; "Development build" on a dev server. Action **Reload app**. When a newer build is on offer: value "New version ready", the same action. |
| `ToggleRow` | **Update automatically**. "Loads a new version when you come back, unless you're typing." On unless turned off (`warpcore.autoUpdate`). The kit's "Check for updates automatically" would misname it: the app always checks, and this switch decides whether it reloads by itself. |

**"Server".** Only for owners. For anyone else the API answers 404 and the group is not drawn.

| Row | Content (from `UpdateStatus`) |
|---|---|
| `UpdateStatusRow` | One line by `state`: "Not checked yet", "Checking", "Up to date", "1.6.3 available", "Updating // downloading" (the step: starting, downloading, checking images, backing up, restarting, self-test), "Restarting", or the error in `critical-text`. When checking is off: the server's reason (`off`). Action **Check for updates**. |
| Buttons, when an update is on offer and the helper is there | **Update to 1.6.3** (primary). **Reload server** (secondary, when `canReload`). |
| Blocked (`blockers` has tasks) | Both buttons are off. Their reason line: "Waits for Migrate vault login, Add drift check" (the tasks' titles). |
| No helper, or a build that changes files outside the images (`install.kind === "command"`) | The command in a `CodeBlock` with **Copy command** |
| `ToggleRow` | **Check for updates automatically**, "When the server starts, and every 6 hours." |
| "Recent" with up to 3 `LogRow`s | The version, then how it ended: nothing when it went well, "stopped at backing up: <error>", or "self-test failed"; then `backup 2026-11-09T031500Z`. |

**The update mark.** While either group has a version on offer, the About item and the Settings button carry the mark (`01`). No banner, no toast (decisions §3). The one exception is the too-old copy of [U-04](#u-04-shell-notices).

While the server updates or restarts, the page looks again every 3 seconds, shows "Restarting", and reloads itself once the server is back on the new build.

**Phone.** The same rows, stacked. **Keyboard and screen reader.** The status line is `role="status"`.

**Keeps and changes.** Keeps every control and rule of decision D12, and the app's reload on return. Changes: the section's name, the server switch's words, the new-version banner gives way to the mark. The one-click updates lane is still at work in these files; this brief restyles what it builds and does not change its flow.

### U-26 First run and blocked states

**Job.** Say what to do when the app cannot work yet. When the whole app is closed, the focus frame (decisions §4); when only models are missing later, an empty state in the new chat.

| State (code) | Where | Content | Action |
|---|---|---|---|
| App loading (`status === "loading"`) | The shell and the page head, with skeleton rows, as the drawn Loading frame. The drawn `Syncing // 3 agents` strip is left out. | | |
| Signed out at the start (`status === "signed-out"`) | `AppFrameFocus` (#1): the lockup at the top of the column | Overline `Sign-in // Cloudflare Access`. Title "Sign in to Warpcore." Body "Your drafts are kept on this device." | Primary **Sign in** (reloads the page) |
| Nothing could load (`status === "failed"`) | `AppFrameFocus`, with `EmptyState tone="critical"` | Overline `Connection`. Title "Can't reach Warpcore." Body "Check your connection. You may need to sign in again." | Primary **Try again** (reloads the page; an app installed to a home screen has no reload button of its own) |
| First run: no model (`aliases` is empty), the person can change providers (`canEdit`), and has not chosen Not now on this device (`warpcore.firstRun`) | `AppFrameFocus`. One step, so no folio. | Overline `Welcome`. Title "Connect a model." Body "Your desktop's, or a provider's. Nothing answers until one is connected." | Primary **Connect** (opens `/settings/models`). Text button **Not now** (enters the app; kept on the device) |
| No model, after Not now, or for someone who is not an owner | The new chat, in place of the drawn empty state | Overline `Models // 00 connected`. Title "Connect a model." Body as above; for someone who is not an owner, "Ask an owner to connect one." | **Connect** (owners only). The composer's Send is off, with its line. |
| A new chat, with models (drawn) | New chat | The drawn layout. Overline `Chat // new`. Title "What's next?" (today's words). Body "Ask anything. Tasks and docs you start here stay with this chat." The drawn body says chats attach to tasks, which is the wrong way round. The drawn `02 of 03 online` is left out. The chips of [U-08](#u-08-composer-chips-and-the-model-picker) sit under the body. | None: the composer is the action |

**Every width.** The focus frame is the same column at every width. On short screens the body line hides and the title and action stay.

**Keeps and changes.** Keeps all five states and their actions. Changes: signed out and can't-reach become the focus frame; Reload becomes Try again; a first-run step is added for owners with no model.

**Data.** `status` from the conversation state; `aliases`; `GET /api/providers` (`canEdit`), read only when no alias exists; `warpcore.firstRun` on the device.

### U-27 Command menu and keys list

**Job.** Do or go anywhere by name, from the keyboard (decisions §6). New: the code has neither.

**Command menu.** Cmd or Ctrl + K, from anywhere. `AdaptiveDialog`, `form` size, holding `Command`. Field "Type a command or search". Groups, filtered as the person types:

| Group | Rows |
|---|---|
| Go to | Chat, Docs, Tasks, Search, Spend, Settings, then Models, Tasks settings, Appearance, About |
| New | New chat, New doc, New task |
| Chats | Pinned, then recent chats by name (from the loaded list) |
| Theme | System, Stone, Graphite |
| Help | Keyboard shortcuts |
| Last row, always | "Search everything for "<typed words>"" (opens `/search?q=`) |

**Keys list.** `?` when focus is not in a field, or the command menu's "Keyboard shortcuts". `AdaptiveDialog`, `form` size, in Vale X7's form: overline `Keys`, title "Keyboard shortcuts", `SectionHeader`s, then `FieldRow`s with the key as a `Kbd` in the label (#22) and what it does as the value. Two columns from 600 px. No primary.

| Group | Keys |
|---|---|
| Everywhere | `/` Search · Cmd K Commands and search · Cmd , Settings · Cmd \ Show or hide chats · `?` This list · Esc Close the top layer · Menu or Shift F10 A row's menu |
| Chat | Enter Send · Shift Enter New line |
| Tasks | Y Allow once · N Deny · 3 Always allow · Cmd Enter Plan, or Start |
| Docs | `/` (in a doc) Block menu · Cmd Enter Send a comment |

On Windows and Linux the list shows Ctrl for Cmd. At medium width Cmd or Ctrl + \ opens Chats, since there is no column to show.

**Phone.** Neither: a phone has no keyboard. Everything in them has a tap path.

**Keeps and changes.** Adds both. `/` keeps its job; Cmd or Ctrl + K no longer focuses Search.

## 5. Copy

The words for every brief are in the brief, in the fewest that work. The first draft's 5.3 (a table repeating section 4's strings) is gone; strings that lived only there moved into their briefs. Mono caps is a type style, so labels are written in sentence case. Numbers follow 4.0.

### 5.1 Words that change across the app

| Today | New | Why |
|---|---|---|
| Conversations, conversation | Chat, chat | The design's word |
| Untitled conversation | Untitled chat | |
| Library | Docs | The design's word |
| Places (the nav's name) | Sections | |
| Needs you, Running, Ended (task filters) | Planned, Running, Waiting, Done | The drawn chips, plus Planned |
| Accept | Push to main, Open pull request, or Approve | Says what it does (decisions §12) |
| Send (a reply to a task's question) | Reply | Decisions §2 |
| Cancel (a plan) | Cancel task | Names what ends |
| Step (the add button) | Add step | Decisions §12 |
| Create (a new doc) | Create canvas, Create note | Decisions §12 |
| Changed (a file) | Modified | Decisions §11 |
| Updates (the settings section) | About | Decisions §3 |
| Check every 6 hours | Check for updates automatically | The update kit |
| Light, Dark, System | System, Stone, Graphite | Decisions §5 |
| Reload (can't reach) | Try again | Decisions §12 |
| Alias | Alias | Kept (question 18) |

### 5.2 Names to keep exactly

Tests find controls by these names, and people already know them: **Message** (the box), **Send**, **Stop**, **Settings**, **Try again**, **Sign in**, **Undo**, **Rename**, **Project**, **Pin**, **Unpin**, **Archive**, **Unarchive**, **Delete**, **Copy message**, **Edit message**, **Triage**, **Go on**, **Plan**, **Start**, **Step 1**, **Remove step 1**, **Allow once**, **Deny**, **Patch**, **Reject**, **Connect**, **Disconnect**, **Replace key**, **Paste a key**, **Sign in with OpenRouter**, **Sign in again**, **Restore defaults**, **Check for updates**, **Reload app**, **Reload server**, **Copy command**, **Comment**, **Resolve**, **Reopen**, **Skip to the latest message**, **Skip to the reply being written**.

The tests that find a name changed in 5.1 are updated in the same slice (apps-contract §6).

## 6. For Sean

Each item says what it is, why it matters, and what is needed. Each has a pick, so the build can go on while you are away. A "no" changes that one brief.

### 6.1 Questions

**From the cross-app decisions, as they touch Warpcore** (one answer serves all four apps):

1. **Needs-you on desktop.** Picked: one block at the top of the content column on every screen ([U-04](#u-04-shell-notices)). Other answer: the Tasks count everywhere, and the block only on the task's own screen. **Needed:** which.
2. **The safe answer is the solid one.** Picked: Deny is solid and takes focus; Allow once and Always are text ([U-13](#u-13-task-question)). Other answer: Allow once solid. **Needed:** which.
3. **Two text actions in a needs-you.** A yes-or-no question needs Allow once and Always beside the solid Deny; rules 2.5 allows one. Picked: both. If not, Always becomes a checkbox (U-13). **Needed:** yes or no.
4. **The phone strip keeps its yellow** when it joins the bottom row on scroll. Picked: yes. **Needed:** yes or no.
5. **Words on approving phone buttons.** The drawn phone Review shows an X and a checkmark. Picked: **Reject** and **Push to main** (or Open pull request) as words ([U-15](#u-15-task-list-and-detail-states)); **Start** too ([U-12](#u-12-plan-review)). **Needed:** yes or no.
6. **Theme chip words:** System, Stone, Graphite, with Light and Dark in tooltips ([U-24](#u-24-appearance)). **Needed:** yes, or the plain words.
7. **Dates in rows.** Picked: relative (`3h`), as Warpcore's frames draw. **Needed:** relative or clock time.

**Warpcore's own:**

8. **A task opens beside its chat, and has a page in Tasks.** Today a task opens inside the chat's panel only. **Picked:** both places show the same detail ([U-10](#u-10-beside-pane-and-html-artifacts)). **Alternative:** a task opened from a chat always goes to Tasks, with Open chat to come back. **Needed:** which.
9. **A finished HTML page runs when its card is opened.** Today the code shows first, and the page runs only on a switch. **Picked:** a card in the reply; opening it shows Page ([U-10](#u-10-beside-pane-and-html-artifacts)). It still never runs unasked. **Alternative:** open on Code, Page one press more. **Needed:** which.
10. **Triage is the solid action on a monitor hold**, Go on the quiet one; today it is the reverse ([U-14](#u-14-holds-gaming-and-stopping)). Triage opens Claude Desktop through a `claude://` link, which does nothing on a phone or a computer without it; the block says where it opens. **Alternative:** Go on stays solid on a phone. **Needed:** yes, or the alternative.
11. **A planned task is not needs-you.** The server leaves it out of its count, and the person made it a moment ago. **Picked:** no yellow; a Planned chip and `// 01 planned` in the Tasks overline so it stays in sight ([U-15](#u-15-task-list-and-detail-states)). **Alternative:** count it as Waiting, which needs the server's count to change. **Needed:** yes, or the server change.
12. **The Chat tab on a phone** opens the open chat, as drawn; other chats are in the head's Chat sheet ([U-07](#u-07-conversation-states)). **Alternative:** the tab opens the list, and a chat is a pushed screen, like Tasks and Docs. **Needed:** which.
13. **The chips above the composer.** DR §7 says the environment is picked there; the server has no environments. **Picked:** the slot holds the model and repository chips (and Work in a new chat) until it has ([U-08](#u-08-composer-chips-and-the-model-picker)). **Alternative:** keep the row for environments only, and move the model picker into the head. **Needed:** which.
14. **Where a Work chat's data goes.** D11 and dec-08 say work sessions always go to Claude. The code does the opposite: a work chat answers only from local models, refuses others, and says "Stays on your desktop" (`apps/api/src/sessions/replies.ts`). The briefs keep the code. **Needed:** local only, or always Claude.
15. **Offline on a phone.** D10 says read-only. The code already queues a message to send later and keeps canvas edits to sync; the briefs keep that, and the strip says so ([U-04](#u-04-shell-notices)). **Needed:** keep the code, or go back to read-only.
16. **One Search for everything.** The chat list and the Library lose their own search fields ([U-19](#u-19-search)). **Alternative:** keep a small filter at the top of the chat list as well. **Needed:** yes, or keep the filter.
17. **The top bar's create button follows the tab:** New chat, New doc, New task; New chat on Search, Spend and Settings ([U-01](#u-01-top-bar-and-status-line)). **Needed:** yes or no.
18. **The word "alias".** The design says Agent with names like Claude Code; the server has aliases (general, coding, strongest) and the engine cannot be picked. **Picked:** "alias" where a noun is needed; the picker is titled "Who answers". **Alternative:** "model" across the app and the help page. **Needed:** which.
19. **Docs open for reading on a phone**, and the title is renamed in a layer ([U-17](#u-17-canvas-and-note-editor)). Today a doc is always editable and its title always an open field. **Needed:** yes or no.
20. **New task and New doc ask for a chat**, since the server attaches each to one; "New chat" makes one named after the task or doc ([U-11](#u-11-new-task)). **Why it matters:** starting tasks from the Tasks tab adds chats to the list. **Alternative:** tasks and docs start only from a chat. **Needed:** which.
21. **An "Urgent" switch on New task.** The API takes `urgent` (move to a cloud model when a game starts, where a normal task pauses); the form always sends false. **Picked:** leave it out. **Needed:** yes or no to adding it.
22. **Comments beside the text on a wide screen** ([U-18](#u-18-comments)); the dock everywhere else. Today they always dock, because the canvas sat in a narrow panel. **Needed:** yes, or dock everywhere.
23. **The context panel starts as the rail and always has four tabs**, and its Tasks tab lists other chats' tasks under "Elsewhere", as drawn ([U-09](#u-09-context-panel-tabs)). Today the panel starts closed. **Needed:** yes or no.
24. **A source's risk is a word**, not three colored bars ([U-23](#u-23-task-settings-and-download-sources)). **Alternative:** keep the bars as an app-level part. **Needed:** which.
25. **A "response strong" type role** (17/28, strong weight) for `h4` and bold text in replies (NA5). **Alternative:** `h4` at the subtitle size, and bold at body strong. **Needed:** yes or no.

Settled since the first draft, so removed: Settings as sections (decisions §5, was Q-01), Undo in a toast (§1, was Q-04), an expired sign-in (§4: a critical Banner, was Q-11), the short-screen side rail (§14, was Q-14), and no new questions (§10, was Q-15; Stop is in 6.4).

### 6.2 Recorded decisions and what happens to them

| Decision | Status here |
|---|---|
| D3: Unicron only, gaps go through Unicron | Stands. Section 1 lists the gaps. |
| D8: tasks pause for a game by default; urgent ones move | Stands. [U-14](#u-14-holds-gaming-and-stopping). Question 21 asks about "urgent". |
| D9: caps $0–50 a day and $0–10 a task | Stands. [U-20](#u-20-spend). |
| D10: phone offline is read-only | In question: the code goes beyond it (question 15). |
| D11: work sessions always Claude | In question: the code does the opposite (question 14). |
| D12: one-click updates | Stands. [U-25](#u-25-about) changes looks and names only. |
| D13: chat compactor, outcome rule, status block | Not built. Not designed here. |
| DR §7: environment chips above the composer | In question 13. |
| Plan rule w6-03: a monitor banner in every open session | Kept: on every screen ([6.4](#64-departures-from-the-cross-app-decisions)) |
| The code's rule "Undo stays in the list, never a toast" | Changed by decisions §1 |
| The code's rule "comments dock under the canvas" | Changed on wide screens only (question 22) |
| The code's rule "the code shows first" for HTML | In question 9 |

### 6.3 Changes to drawn frames

Beyond leaving out data the server does not have (each brief says what):

1. **Settings** (Desktop 12, Mobile 15): sections in `SettingsFrame`; the phone keeps the drawn rows first, with real data; the Budget rows live on Spend (decisions §5).
2. **Docs** (Desktop 09): no doc opens by itself (decisions §9).
3. **Task rows** (Desktop 01 to 06, Mobile 06): no index; a Planned chip; `/12` for `/012` (decisions §13).
4. **Phone Review** (Mobile 08): labelled Reject and approve buttons; Patch in the top bar (question 5).
5. **Phone task detail** (Mobile 07, 10): Pause becomes Stop with its word; the drawn overflow menu holds Open chat and Patch.
6. **Desktop task detail** (Desktop 01, 03, 04): one "Runs with" line; Stop and Open chat above a needs-you block.
7. **Phone Search** (Mobile 13): the chips under the field (decisions §6).
8. **The top bar** (every desktop frame): the Settings button is `current`, not primary; it carries the update mark.
9. **Phone chat** (CW M1): the overline is a button that opens the Chat sheet.
10. **New task** (Desktop 05, Mobile 09): a Chat field; "Start task" becomes Plan.

### 6.4 Departures from the cross-app decisions

1. **Stop is one press** (decisions §10 says ask when it cannot be undone). A runaway task spends money and changes a repo; it must stop at once. Stop always shows its word and is never a full swipe. **Needed:** yes, or Stop asks too.
2. **The Monitor banner shows on every screen**, pushed ones included, not only on section roots (channel 5). Plan rule w6-03 says a banner appears in every open session; it is a security signal. **Needed:** yes, or section roots only.
3. **Two live notices in a desktop chat** (a finished task of this chat, new activity elsewhere) use the drawn strip above the composer (DR §7), not the top-bar status.
4. **"Update automatically" keeps its name** for the app's switch: the kit's "Check for updates automatically" would misname it (U-25).

### 6.5 Wishes: data a better design wants

None of these is built or faked. Each brief shows what is true today.

1. **Pause and resume a task.** The drawn swipe and buttons need `POST /api/tasks/<id>/pause` and `resume`.
2. **Which alias a chat last used,** on the session. Chat rows could then show who answered, as drawn.
3. **A short task ID,** for the drawn `SEA-51` and the rows' index.
4. **Artifact records:** a stored list with titles, versions and a link to share.
5. **Machines and connections** for a chat, and a way to choose where it runs.
6. **Files that belong to a chat,** and `@ a file` in the composer.
7. **Task search on the server.** Today the app filters the newest 200 itself.
8. **Spend by month, tasks run, average cost, tasks stopped at the cap.**
9. **Retry a failed task with a higher cap,** and raise a running task's cap.
10. **Reject with a note** (the drawn "Request changes").
11. **Per-step results,** such as tests passed.
12. **Tasks and docs that need no chat.**
13. **Planned tasks in the server's needs-you count,** if question 11 goes the other way.
14. **Editing a download source.** The contract has the request shape; the API client and the app do not use it.
15. **Help pages served by the app** (for example `/help/providers`, built from `docs/help`), so Settings can link "How providers work".
16. **Counts from the server** for tasks, chats and docs, and paging past the newest 200 or 100.
17. **Notifications.**

## 7. Build order

The undrawn areas join the slices of the build plan in [app-warpcore.md](app-warpcore.md#build-plan-slices). No new slice is needed. Each slice still ends with `pnpm check` green, and screenshots in graphite and stone.

| Slice | Undrawn briefs that join it | Needs from Unicron (section 1) | What makes it verifiable |
|---|---|---|---|
| 1 Shell | [U-01](#u-01-top-bar-and-status-line), [U-02](#u-02-phone-chrome-extras), [U-03](#u-03-sizes-tablet-landscape-fold), the slots of [U-04](#u-04-shell-notices) (strip, status, banners, toasts, the top needs-you block), [U-26](#u-26-first-run-and-blocked-states), [U-27](#u-27-command-menu-and-keys-list). New addresses: `/chats`, `/tasks/new`, `/settings/<section>`, `?beside=`. Old ones redirect. | #1, #4, #5, #6, #7, #10, #11, #12, #14, #16, #17, #19, NA1, NA6, NA7 | `e2e/form-factors.e2e.ts` rewritten: all 15 sizes, the keyboard cases, both fold poses, nothing under the chrome. `e2e/offline.e2e.ts`, `e2e/reload-safe.e2e.ts`, `e2e/install.e2e.ts`, `e2e/keyboard.e2e.ts`. New tests: the strip priority picks one item; no screen shows two needs-you shapes; Cmd or Ctrl + K opens the command menu and its last row searches; `?` opens the keys list; Cmd or Ctrl + , opens Settings; signed out and can't reach use the focus frame; Not now is kept. Shots at 390×844, 844×390, 382×580, 820×1180, 669×867 with a book fold, 1440×900. |
| 2 Chat workspace, desktop | [U-09](#u-09-context-panel-tabs), [U-10](#u-10-beside-pane-and-html-artifacts) | #6, #10, #14, NA3 | `e2e/conversation-panel.e2e.ts`, `e2e/panes.e2e.ts`, `e2e/artifacts.e2e.ts` (the isolation tests must pass unchanged). New tests: each tab's empty state; a tab's count equals its rows, and pages are not counted; an HTML block is a card while it streams and shows Page when a finished one is opened; `?beside=page:` reopens the same block after a reload. Shots of each tab, filled and empty, and of each panel state. |
| 3 Tasks | [U-11](#u-11-new-task) to [U-15](#u-15-task-list-and-detail-states), [U-05](#u-05-monitor-review) | #2, #3, #17, #20, #26, #29, #37, #40, #43, #44, NA4 | `e2e/tasks.e2e.ts` and `tasks/tasks.test.tsx` rewritten: plans first, asks inside the task, Stop keeps its label until the run has ended, the context row. New tests: the five chips add up to All; Y allows once, N denies and 3 always allows whatever the order, and Deny has focus on arrival; a blocked approve shows its reason as text and stays focusable; Reject and Cancel task ask, with focus on Cancel, and Stop does not; a refused task after "New chat" leaves exactly one chat; New task from this one sends the plan; a list at its cap shows `200+`. Shots of every row of the state table in U-15, phone and desktop. |
| 4 Chat screens and phone workspace | [U-06](#u-06-chats-list), [U-07](#u-07-conversation-states), [U-08](#u-08-composer-chips-and-the-model-picker) | #18, #21, #41, #42, #46, #47, NA2, NA5 | `e2e/list-data.e2e.ts`, `e2e/conversation.e2e.ts`, `e2e/edit-copy.e2e.ts`, `e2e/earlier.e2e.ts`, `e2e/skip-to-latest.e2e.ts`, `e2e/auto-alias.e2e.ts`, `e2e/returning.e2e.ts`, `e2e/shell-columns.e2e.ts`. New tests: the phone chat head opens the Chat sheet, which reaches every context tab while any strip shows; a reply from a cloud model carries `// cloud`; Copied shows for 2 s; Work on has the active look and `aria-pressed`. Shots: a reply mid-stream, a failed reply, the picker, the Chat sheet, Chats on a phone, each layer. |
| 5 Gestures | The swipes of [U-06](#u-06-chats-list) and [U-15](#u-15-task-list-and-detail-states); the other paths in [U-02](#u-02-phone-chrome-extras) | None new | Pointer tests: a full swipe archives and Undo restores; Stop and Delete never run on a full swipe; a leading swipe only opens. Each swipe action is also in the row's menu and reachable by keyboard. A removed source's Undo still works after leaving Settings. |
| 6 Docs | [U-16](#u-16-docs-list-and-new-doc), [U-17](#u-17-canvas-and-note-editor), [U-18](#u-18-comments) | #58, the editor skin (1.3) | `e2e/library.e2e.ts` (renamed for Docs), `e2e/canvas.e2e.ts`: two devices on one canvas, the diagram block, add to message, comments in both layouts (the column at 1440 × 900) and on a phone. New test: arriving at Docs opens no doc. The sync layer's files are not changed. Shots: the empty reader, the reader, the editor on a phone, the comments column, the dock. |
| 7 Search, Spend, Settings | [U-19](#u-19-search) to [U-25](#u-25-about) | #13, #22, #25, #29, #45, #49 | `e2e/spend.e2e.ts`, `e2e/settings.e2e.ts`, `e2e/providers.e2e.ts` (the key is never kept on the device; OpenRouter comes back to `/settings/models`), `e2e/sources.e2e.ts`. New tests: one failed search leaves the other sections; a cap out of range is refused before it is sent; no auto-reload on a Settings address; a saved setting raises no toast; the theme chips store light, dark and system; the update mark shows on Settings and About. Shots of each section, phone and desktop, and each layer. |
| 8 States and close-out | Every empty, loading and failed state not yet shot; the notices of [U-04](#u-04-shell-notices) wired to their sources; help pages in `docs/help/` for tasks, the chat workspace, download sources and About | #57 | `e2e/a11y.e2e.ts` on every new screen and layer. One screenshot for each row of every States table in section 4. A written check of each built screen against [rules.md](rules.md) section 12. |

**Order inside the lanes.** The app spec's three lanes still fit: lane A takes slices 3 and 5, lane B takes 2 and 4, lane C takes 6 and 7. Two cautions:

1. **Work already in flight.** The one-click updates lane owns `settings/server-updates.tsx` and `shell/new-version.tsx`. [U-25](#u-25-about) and the too-old banner should be built by that lane or after it. The "Warpcore tasks UX" lane overlaps [U-11](#u-11-new-task) to [U-15](#u-15-task-list-and-detail-states); agree who owns `tasks/` before slice 3 starts.
2. **Unicron first.** Slices 1 and 3 need the most new Unicron parts. If a part is late, build the slice without that part's screen and say so in the hand-off. Do not make a local copy (decision D3).

**Self-check for every screen built from these briefs:** one primary action in each layer; a selected row is `primary-soft` with the edge; the live color only on a running task, a streaming reply and an agent's name; at most one needs-you block or strip; reading text on the 4 px grid; gaps from the spacing scale, with twice the space between groups as inside them; no glass, no blur, no decorative gradient; every number and name on screen comes from a field named in its brief.

## 8. Critique and what changed

_Each finding was checked against the code, the rule or the frame it cites. "Real" means it held. Ids: S = the [system critic](critique/warpcore-system.json) (30 findings), P = the [product critic](critique/warpcore-product.json) (35; its summary says 19 should-fix, its list holds 18), C = the [cross-app critic](critique/cross-app.json) by its finding number. To tighten the file, the old 5.3 (a table repeating section 4's strings) was removed._

### 8.1 Cross-app decisions applied (binding)

- **§1 Five channels.** U-04 rewritten around them, with a channel for every notice. Toasts bottom left of the content (#19), in the strip slot on a phone (NA7), three at most, named, no full stop. Copy shows "Copied" for 2 s with no toast (U-07). Saved settings raise no toast.
- **§2 Needs-you.** One block at the top of the content column on every desktop screen; the yellow strip above the composer is gone. A task's own block hides the top one. A second waiting task is a row under "Waiting on you"; `// +1` on the block. AgentPrompt: Deny is `safe`, solid and focused; keys by meaning (NA4); Reply solid on an open question. The scrolled strip keeps its yellow (question 4). Two text actions, with a fallback (question 3).
- **§3 Updates and About.** Updates is now About, with This app and Server. The update mark on the Settings button (NA1) and the About item. The new-version banner is gone, except for a copy too old to read the server. The server switch reads "Check for updates automatically"; the app's switch keeps its name (6.4).
- **§4 Sign-in and first run.** Signed out and can't reach use `AppFrameFocus`; the first-run step "Connect a model." with Connect and Not now. An expired sign-in mid-session is a critical Banner with Sign in. Q-11 closed.
- **§5 Settings.** `SettingsFrame`: 204 px list, content up to 720, a section head of a title and one line. The phone shows Spend, then the drawn rows, then the sections. Silent saves with a failure line. The choice rule moved the New task alias and the new chat's model chips to a menu past four choices. Theme chips System, Stone, Graphite.
- **§6 Search and keys.** Phone Search keeps the bottom row and gains the chips. The nothing-typed caption went. Esc clears, then leaves. `Search // 00`. `Highlight`. Cmd or Ctrl + K is a command menu (U-27) whose last row searches; `?`, Cmd + , and Cmd + \ added.
- **§7 Switchers.** The phone chat head is the whole button, with the chevron after the overline; collapsed, the small title stays the button.
- **§8 Undrawn places on a phone.** The Chat sheet holds this chat's context and the chats; Settings lists Spend first; `onReselect` for the second tap; Check again on every list that pulls to refresh.
- **§9 Errors, empty, loading.** A failed read keeps the last list, or shows `EmptyState tone="critical"`. Docs opens nothing by itself; Tasks still selects its first row, and says why. `// 00` overlines. Working buttons keep their labels (Connect, Stop).
- **§10 Confirmations.** `ConfirmDialog` with focus on Cancel. Reject, Disconnect and Cancel task now ask; Stop is the stated departure (6.4). Cancel discards, "Discard changes?" otherwise, New task and New doc keep their drafts. `FloatButton extended` for Start, the approve button and Reject. Row overflow with the Menu key, Shift+F10 and right-click.
- **§11 Diffs.** Added, Modified, Deleted, Renamed; the neutral wash for added lines.
- **§12 Words.** Approve; Try again; Add step; Create canvas and Create note; Cancel, not "Keep it".
- **§13 Numbers.** Two-digit counts (`Chats // 14`, `Docs // 41`, `03 connected`), `99+` on marks, `45 S` under a minute, relative dates kept (question 7).
- **§14 Widths.** Dialog sizes by name; the settings list 204; the short-screen chrome is the shell's; TopBar back kept at medium; disabled reasons visible.
- **§15 References.** Section 1 cites 5.1b numbers, with the old N ids in its Was column. References out of this file carry the app's name.

### 8.2 System critic

- **S1** Real (`tasks/store.ts` 132, `sessions/store.ts` 53–55, `docs/store.ts` 8). 4.0 "Capped lists"; Docs asks per kind; Search says it covers the newest 200 tasks; wish 16.
- **S2** Real. Each part mapped to 5.1b: #21's trailing action, `marks` and overflow; #20's middle cut; Files rows reuse the Review file row. New asks NA1 (FloatButton mark), NA2 (chip as trigger), NA3 (card writing). Accessory critical comes from #5; near the cap is neutral with an icon. No "pressed" needed: the comments button uses `aria-expanded`, a filter uses the mark.
- **S3** Real. Settled by decisions §1 and §2: the top block, no yellow above the composer, a task's own block hides the top one, and the beside pane's block sits under its head.
- **S4** Real (no phone frame draws chips above the composer). No chips row in a phone chat; a new chat's chips stay in the empty state with Work last; "Who answers" is in the Chat sheet. The alias could not be its own button: decisions §7 makes the whole head one.
- **S5** Real. The Chat sheet reaches every tab whatever the strip shows; at zero the context strip does not show.
- **S6** Real (`task-detail.tsx` 206). Stop and Open chat above every needs-you block; Open chat beside Start; on a phone in the drawn overflow menu.
- **S7** Real (Mobile 08). Phone Review written out: back leaves, extended Reject and approve, the reason line, Patch in the top bar.
- **S8** Real (`agent-prompt.tsx` 64–65, 415). Settled by decisions §2. Field "Your answer", button Reply, recorded as a change. Phone options in place (NA4).
- **S9** Real. One overline rule for every state, What was asked, one Steps design without "Your review" or "Merge", Activity on running; the beside pane starts below its title.
- **S10** Real. Stop and Cancel task are extended Float Buttons with `stop--filled`; `close` only closes.
- **S11** Real (`isTaskActive`). A Planned chip and `// 01 planned`; Running keeps paused tasks, whose rows say Paused; question 11 updated.
- **S12** Real. U-04 gives each notice its channel and tone; a tap on the strip opens its place (NA6).
- **S13** Settled by decisions §1, which allows a nav count in the needs-you tone; the look is #7's; the name says "need you".
- **S14** Real. `h1` lead, `h2` and `h3` subtitle, `h4` and bold "response strong" (NA5, question 25); inline code in `type-code-inline`.
- **S15** Real (894 px at 1440). The column shows from 880 px: text 600, gap 32, column 240.
- **S16** Real (Field Row labels are fixed 140 px caps). Providers and sources are List Rows; Field Rows stay for single facts in the detail.
- **S17** Real (500 characters a step). Steps grow with their text.
- **S18** Real. U-09 has a state table; the beside pane hides the list, the panel and the rail.
- **S19** Real (`sessions/store.ts` 97). Chips on phone Search; `// archived` and the row menu on chat results; Notes as its own section.
- **S20** Real. Monitor's phone rows put Triage in the overflow; Connect and Sign in are full-width body buttons; the tick is for full-screen forms only; the phone Spend hero uses the default Metric.
- **S21** Real (`canvas-editor.tsx` 89). Cursors in ink with an outlined label. Models set no cursor, so none is live-colored.
- **S22** Real (`api.ts` 61–63). Pages are listed "in view" and not counted; a diff is known from a proposal or a resolution, its numbers fetched when the tab opens.
- **S23** Real. The Budget section, the source swipe and the picker's sentence-in-meta are gone.
- **S24** Real (`message-bubble.tsx` 52, `spend-settings.tsx`, `conversation-panel.tsx` 51). `// fallback` on finished replies; `// near cap` and each alias's meter; `// cloud` and Route first.
- **S25** Real, as an estimate. 24 px margins at medium; the tabs go icon-only last; the status never hides.
- **S26** Real. Review has two columns from 840 px.
- **S27** Real. The rail sits 16 px from the edges; at a book fold the top bar's clusters take one half each.
- **S28** Real. "4 more didn't fit" is a button that opens the list.
- **S29** Real (Desktop 03, 04). Buttons sit under the content, as drawn; the needs-you block keeps its drawn place at the foot and stays in view.
- **S30** Real. The chosen picker row is `selected`; the top-row Chats button is gone, so `chat` no longer shows twice on the phone; banners have one order.

### 8.3 Product critic

- **P1** Real (`task-question.tsx` 17–24). Deny is `safe`; keys by meaning (NA4); the slice-3 test checks meaning.
- **P2** Real. Phone Review has extended Reject and approve; back leaves; Start is extended too.
- **P3** Real. The Chat sheet from the head; 3.3 counts two steps, one with the context strip.
- **P4** Real. U-26 rewritten in the focus frame with the first-run step; the sign-in Banner in U-04; Q-11 removed. Reload became Try again (decisions §12).
- **P5** Real. The top block on every desktop screen; "Waiting on you" rows in the panel.
- **P6** Real. U-27 added; `?`, Cmd + , and Cmd + \; `/` kept.
- **P7** Real. About; the mark; the banner kept only for a copy too old to read the server, found when an answer fails the client's schema while a newer build is on offer; the kit's words.
- **P8** Real. System, Stone, Graphite; stored values unchanged.
- **P9** Real. `SettingsFrame` at 204 everywhere; the 220 and 270 widths are gone.
- **P10** Real. Toasts bottom left; "Caps saved" and "Disconnected" gone; no full stops.
- **P11** Real. As S1.
- **P12** Real. Docs opens nothing on arrival.
- **P13** Real (`replies.ts` 159). Work's on look, `aria-pressed` and the `work` icon.
- **P14** Real (`tasks.ts` 66 has `plan`). Reject, Disconnect and Cancel task ask; Stop is 6.4's departure; New task from this one sends the plan; Cancel, not "Keep it".
- **P15** Real (`monitor-banner.tsx` 141, 165). Every screen, compact on short ones, hidden only by the keyboard; listed in 6.4.
- **P16** Real (`conversation-panel.tsx` 51). `// cloud` on the reply and Route first in Envs.
- **P17** Real (`waitingToSend`). The strip says messages send when back; D10 is question 15.
- **P18** Real (`source-settings.tsx` 244–250). The delete waits for the toast wherever the person goes; the timer lives above Settings.
- **P19** Real. The Chat field switches to the made chat; chats are named after the task or doc; a test.
- **P20** Real. An overline for every state, Runs with, Patch in Changes.
- **P21** Real. As S22.
- **P22** Real. `?beside=page:<seq>.<n>`, by the message's `seq`, which the messages API pages by; fetched when not loaded.
- **P23** Real. Four chips at most, else a trigger; the Chat field is a searchable picker.
- **P24** Real. Approve, Modified, the reason line, Copied for 2 s, `45 S`, Connect keeps its label, two-digit counts.
- **P25** Real. Sizes by name.
- **P26** Real. `onReselect`, the Chat sheet, Check again.
- **P27** Real (Mobile 15). Spend, the drawn rows, then the sections; heads with a line.
- **P28** Real. Chips on phone Search.
- **P29** Real (`apps/web/public`, no help route). The link is left out; wish 15.
- **P30** Real. One rule in 4.0, not quite as proposed: short layers ask too, since decisions §10 says a closed form with typed text asks; Cancel itself discards without a question.
- **P31** Real (DR §7). Question 13.
- **P32** Real (README D11, `replies.ts` 158). Question 14.
- **P33** Real (`html-block.tsx` 28–29). "Opening the card runs the page"; question 9.
- **P34** Real (`triage.ts` 45–46). The hold block and the Monitor foot say where Triage opens; question 10.
- **P35** Real. Read with lists cross-app first; the position index is gone (wish 3); Q-04 and Q-11 closed.

### 8.4 Cross-app critic, findings that name Warpcore

- **C1** Section 1 cites 5.1b numbers; U-26 uses #1, the phone buttons #3, the widths and sizes #14 and #15, the theme row #22.
- **C2** As P1. **C3** As P5.
- **C4** Toasts bottom left, Warpcore's times, three at most, Copied for 2 s.
- **C5** About, the mark, the kit's words, the one banner.
- **C6** The focus frame when signed out; mid-session expiry as channel 4, the critic's recommendation.
- **C7** `SettingsFrame`, the phone's drawn rows first, silent saves.
- **C8** The theme chips, with Light and Dark in tooltips.
- **C9** The phone search layout; the caption went; `Search // 00`.
- **C10** The command menu, `?`, Cmd + , and Cmd + \.
- **C12** The chat head opens Chats; the Spend row stays first; `onReselect`; Check again.
- **C13** The first-run step; the empty state kept for those who skip.
- **C14** U-26 takes the critical tone and Try again; failed reads follow the two-way rule.
- **C15** Tasks selects its first row and says why; Docs does not; `// 00`; labels kept.
- **C16** Focus on Cancel; keeping the draft is the allowed exception.
- **C17** Start is extended on the plan screen; the Review words (question 5).
- **C18** Approve, Try again, named toasts without a full stop.
- **C19** Two-digit counts, `45 S`, relative dates (question 7).
- **C20** The blocked reason is a visible line, not a Banner, and the button stays focusable.
- **C21** The Menu key, Shift+F10 and right-click join the overflow button.
- **C22** Modified; the neutral added wash.
- **C23** The strip keeps its yellow (question 4); `// +1`; a second waiting task is a row.
- **C24** The TopBar back button stays at medium.
- **C26** The side rail and the fold split are the shell's (#10, #11).
- **C27** References carry the app's name; section 1 keeps a Was column.
