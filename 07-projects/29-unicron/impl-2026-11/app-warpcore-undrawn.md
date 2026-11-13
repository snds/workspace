---
title: Warpcore — designs and build briefs for the areas Figma does not draw (2026-11)
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 32-warpcore]
---

# Warpcore — the areas Figma does not draw

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-13. Design only: no source code changed, nothing committed in `snds/warpcore`, the Figma file was not touched. Every design here is a proposal for Sean to review beside the built screens._
_Read with: [app-warpcore.md](app-warpcore.md) (what Figma draws and the build plan), [apps-contract.md](apps-contract.md), [unicron-contract.md](unicron-contract.md) sections 5 and 6, [rules.md](rules.md), and the [decision record](../design-direction-2026-11.md) ("DR")._

## Summary

- **What this is.** Sean asked on 2026-11-13 that the parts of each app outside the Figma redesign be redesigned too. This file designs every such part of Warpcore as a written brief. Build agents implement the briefs in code.
- **How much.** 62 areas found in the code. They are grouped into 26 briefs (U-01 to U-26).
- **The navigation in three lines.**
  1. Three sections: Chat, Docs, Tasks. Top tabs on desktop, the icon tab bar on a phone, a side rail on short screens.
  2. Three destinations that are not tabs: Search, Spend, Settings. Each has a button that shows "current". No tab shows active there.
  3. Everything else is a pushed screen, a sheet or a dialog under one of those six. Phone: sheets and pushed screens. Desktop: dialogs and list + detail.
- **Only real data.** Each brief names the fields the code has. Where the drawn design wants data the server does not have, the brief shows what is true today, and the wish is in section 6.
- **Nothing is dropped.** Every control the app has today stays reachable. Section 2 maps each one to its brief.

## 1. Unicron needs

Things these designs need that [unicron-contract.md](unicron-contract.md) sections 5.1 and 5.1a do not list. "Core" means more than this app would use it. "App" means Warpcore builds it in its own layer from Unicron parts.

| # | What | Screens that need it | Core or app |
|---|---|---|---|
| N-01 | **Count on Top Tab, mark on Tab Bar item.** `TopTab` gets `count` and `tone` (neutral, needs-you). `TabBarItem` gets a square `mark` with the same tones, and the count joins its accessible name. | The Tasks tab shows how many tasks wait on the person ([U-01](#u-01-top-bar-and-status-line), [U-02](#u-02-phone-chrome-extras)) | Core |
| N-02 | **Accessory can be dismissed.** An optional close control (`onDismiss`), never on the needs-you tone. | Finished-task strip, "new activity" strip ([U-04](#u-04-shell-notices)) | Core |
| N-03 | **AgentPrompt in the needs-you look.** Yellow field. The first option is the one solid button (`needs-you`), every other option is `needs-you-text`. A countdown text slot in the overline. An optional reply field on a `surface-ground` box inside the field. Focus ring `needs-you-on-fill`. Keeps today's behavior: safe answer, expiry, Y / N / 1–9 keys, sending state. | Task question ([U-13](#u-13-task-question)) | Core |
| N-04 | **Chrome for short screens.** When `useViewport().short` is true: `AppFrameTopRow` is not drawn, `AppFrameBottomRow` becomes a 48 px column on the trailing edge, `TabBar` gets `orientation="vertical"`, and `Accessory compact` can sit in the content's bottom-left corner. | Phones in landscape, folded iPhone Duo: 6 of the 15 tested sizes ([U-03](#u-03-sizes-tablet-landscape-fold)) | Core |
| N-05 | **Top bar status slot and collapse order.** `AppFrameTopBar` takes a `status` item (text, optional icon, tone neutral / warning / critical, optional `href`). At narrow widths it gives up space in a set order: status shortens, wordmark hides, the create button becomes icon-only. | Desktop and tablet top bar ([U-01](#u-01-top-bar-and-status-line)) | Core (shell) |
| N-06 | **List + detail that knows about folds.** The list + detail frame part splits at a vertical fold (book pose) and stacks at a horizontal fold (tabletop pose). Today's `FoldPanes` does this for one pair only. | Chat, Tasks, Docs on iPhone Duo and Android foldables ([U-03](#u-03-sizes-tablet-landscape-fold)) | Core (shell) |
| N-07 | **Context panel and beside pane can be resized.** `ContextPanel` and the pane that opens beside a chat take a drag handle with a keyboard path, minimum and maximum widths, and a remembered size (today's `ResizablePanes` behavior). At medium width `ContextPanel` opens as a right side sheet. | Chat workspace ([U-09](#u-09-context-panel-tabs), [U-10](#u-10-beside-pane-and-html-artifacts)) | Core (shell) |
| N-08 | **Small page head.** `PageHead size="sm"`: overline, a `type-subtitle` title, an actions slot. Also: `PageHead` `meta` may be a button. | Conversation head, beside pane head, detail heads, the Monitor entry on Tasks ([U-05](#u-05-monitor-review), [U-10](#u-10-beside-pane-and-html-artifacts)) | Core |
| N-09 | **Prose for model output, and a code block.** One set of styles for Markdown inside `ChatMessage`: headings, lists, quotes, tables, links, inline code, and a `CodeBlock` (raised surface, hairline, own horizontal scroll, focusable). All on the 4 px grid, text in `type-response`. | Every reply ([U-07](#u-07-conversation-states)) | Core |
| N-10 | **Match highlight.** A style for the words a search matched: `primary-soft` fill, default text color. | Search results ([U-19](#u-19-search)) | Core |
| N-11 | **Composer states.** `waiting` (queued while offline: the send button shows `time`, pressing it cancels), `disabled` with a line in the status slot, and a one-line size for short screens. | Offline, no models, landscape ([U-08](#u-08-composer-chips-and-the-model-picker)) | Core (chat) |
| N-12 | **Chat Message slots.** An `actions` slot (copy, edit) that is always shown on touch and shown on hover or focus with a pointer. `meta` may hold a button (it opens the reply's details). A streaming phase label. End marks ("cut off", "stopped"). | Conversation ([U-07](#u-07-conversation-states)) | Core (chat) |
| N-13 | **Segmented Progress tones.** `tone`: primary (the drawn spend bar), live, warning, critical. `segments`: 32 or 64. An optional tick at a value. | Spend bar and its near-cap and paused states ([U-20](#u-20-spend)) | Core |
| N-14 | **Toast with an action that can take focus.** After an action removes the focused row, focus can move to the toast's Undo and comes back to the list when the toast leaves. | Archive, unpin, remove source ([U-04](#u-04-shell-notices)) | Core |
| N-15 | **List Row detail line.** The inline layout takes one more line under the meta: a search snippet, or a second fact. `status` may hold a `Badge`. | Search results, model picker rows ([U-08](#u-08-composer-chips-and-the-model-picker), [U-19](#u-19-search)) | Core |
| N-16 | **Adaptive confirmation.** One part that is a `Dialog` on desktop and a `Sheet` on a phone: title, one line of body, Cancel, and one action (default or destructive). | Delete chat, delete doc, delete comment, remove provider ([U-06](#u-06-chats-list), [U-17](#u-17-canvas-and-note-editor), [U-18](#u-18-comments), [U-22](#u-22-models)) | Core |
| N-17 | **Width knobs.** Tier-3 knobs for the widths no source gives: chat list 270, context panel 400 (320 to 560), rail 48, beside pane 696 (480 minimum), dialogs 480 and 640, settings section list 270. | Chat workspace, Settings | Core (shell) |
| N-18 | **Icons.** Confirm these Carbon names are in the curated set: `filter`, `pin`, `archive`, `folder`, `trash-can`, `copy`, `security`, `game--console`, `cloud--offline`, `time`, `play`, `stop--filled`, `arrow--down`, `chevron--down`, `minimize`, `compare`, `notebook`, `download`, `list--checked`. | Throughout | Core |
| N-19 | **Editor skin.** BlockNote's content, slash menu and toolbar in the new type roles and surfaces. The Mermaid diagram theme in the new roles. | Canvas and note editor ([U-17](#u-17-canvas-and-note-editor)) | App (`app-extension.css`; the diagram theme is already named app-level in the contract) |
| N-20 | **Comment parts.** Comment box, quote, thread. Written to move to Unicron as tracker item w3-04, which waits on Yjs 14. Until then they stay in Warpcore, built from Unicron parts. | Comments ([U-18](#u-18-comments)) | App now, core later |

No new color token is needed except the match highlight (N-10), which reuses `primary-soft`.

## 2. Inventory

Every area the Figma page does not draw, found by walking the code in `apps/web/src`. "Today" is the file that holds it now.

### Shell

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 1 | Layout at tablet width, phone landscape, folds | `layout/layout.ts`, `shell/shell.tsx`, tested in `e2e/form-factors.e2e.ts` (15 sizes) | Picks a left column, a bottom capsule, a side pill or a header toggle | [U-03](#u-03-sizes-tablet-landscape-fold) |
| 2 | Keyboard open on a phone | Unicron `useViewport`, same test file | Bars leave; the message box stays above the keyboard | [U-03](#u-03-sizes-tablet-landscape-fold) |
| 3 | A desktop way into Search, a phone way into Spend | None | Not drawn, not built | [U-01](#u-01-top-bar-and-status-line), [U-19](#u-19-search), [U-20](#u-20-spend) |
| 4 | Count of tasks that wait on you, on the nav | `shell/shell.tsx` (`indicator`) | A dot and count on Tasks | [U-01](#u-01-top-bar-and-status-line), [U-02](#u-02-phone-chrome-extras) |
| 5 | Who is signed in | Header, chat list foot, Settings foot | Shows the email from `GET /api/me` | [U-21](#u-21-settings-frame) |
| 6 | App loading, signed out, failed to load | `chat/conversation.tsx` (`Notice`) | Full-area message with Sign in or Reload | [U-26](#u-26-first-run-and-blocked-states) |
| 7 | Sign-in expired while working | `chat/api.ts`, `chat/conversation.tsx` | "Your sign-in has expired. Your draft is saved." and Sign in | [U-04](#u-04-shell-notices) |
| 8 | Offline | `chat/connection.ts`, `chat/conversation.tsx` | One Offline mark; Send waits; a spoken notice | [U-04](#u-04-shell-notices), [U-08](#u-08-composer-chips-and-the-model-picker) |
| 9 | New-version banner, updating by itself | `shell/new-version.tsx` | Reloads on return when safe; otherwise offers Reload | [U-04](#u-04-shell-notices), [U-25](#u-25-updates) |
| 10 | Monitor banner and Monitor sheet | `monitor/monitor-banner.tsx` | Counts of paused tasks and flagged issues; a list with Triage | [U-04](#u-04-shell-notices), [U-05](#u-05-monitor-review) |
| 11 | "New activity" in another chat | `chat/conversation.tsx` (`ElsewhereBar`) | Offers to open a chat that moved on another device | [U-04](#u-04-shell-notices) |
| 12 | Undo | `shell/undo.tsx`, `settings/source-settings.tsx` | Six seconds to undo archive, unpin, remove source | [U-04](#u-04-shell-notices) |
| 13 | Spend near the cap, paused | `chat/conversation.tsx` (`SpendFigure`) | A warning mark that opens Spend settings | [U-01](#u-01-top-bar-and-status-line), [U-20](#u-20-spend) |
| 14 | Dragging the panel wider | Unicron `ResizablePanes`, `e2e/panes.e2e.ts` | Resize, remembered, with a keyboard path | [U-09](#u-09-context-panel-tabs) |
| 15 | Quick create: what "New doc" does; desktop equivalents | None | Drawn as a menu only | [U-02](#u-02-phone-chrome-extras), [U-16](#u-16-docs-list-and-new-doc) |

### Chat

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 16 | Chat list on a phone | A left sheet (`shell/shell.tsx`) | No phone frame shows the list at all | [U-06](#u-06-chats-list) |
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
| 31 | Facts about this chat | `chat/conversation-panel.tsx` | Alias, model, route, context size, cost, project, work | [U-09](#u-09-context-panel-tabs) |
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
| 43 | Workspace context chip | `tasks/context-chip.tsx` | Files and skills Synapse attached, or why none | [U-12](#u-12-plan-review), [U-09](#u-09-context-panel-tabs) |
| 44 | Task list: none, none for a filter, loading, failed, many | `tasks/tasks-place.tsx` | "Loading.", "None.", an empty state | [U-15](#u-15-task-list-and-detail-states) |
| 45 | An ended task | `tasks/task-detail.tsx`, `tasks/trace.tsx` | Outcome, link to the commit or pull request, changes, every step | [U-15](#u-15-task-list-and-detail-states) |
| 46 | Review with what the server has | `tasks/task-detail.tsx` (`Changes`) | Accept can be blocked; Accept pushes or opens a pull request; Patch download | [U-15](#u-15-task-list-and-detail-states) |
| 47 | Row swipes with what the server has | None | Pause does not exist | [U-15](#u-15-task-list-and-detail-states) |

### Docs

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 48 | Docs list with real groups; empty, loading, failed | `library/library.tsx` | Kinds are canvas and note; search and a kind filter | [U-16](#u-16-docs-list-and-new-doc) |
| 49 | New canvas, new note | `canvas/canvases.tsx` | Made inside a chat | [U-16](#u-16-docs-list-and-new-doc) |
| 50 | Canvas and note editor | `canvas/canvases.tsx`, `canvas/canvas-editor.tsx` | Live editing on every device; rename; delete; reconnecting | [U-17](#u-17-canvas-and-note-editor) |
| 51 | Diagram block, slash menu, formatting toolbar | `canvas/mermaid-block.tsx`, `canvas/canvas-editor.tsx` | A diagram written as text | [U-17](#u-17-canvas-and-note-editor) |
| 52 | Note: add to message | `canvas/canvases.tsx` | Puts the note's text in the message box, unsent | [U-17](#u-17-canvas-and-note-editor) |
| 53 | Comments on a canvas | `canvas/comments-dock.tsx`, `canvas/comment-thread.tsx` | Threads, replies, resolve, reopen, delete | [U-18](#u-18-comments) |

### Search, Spend, Settings

| # | Area | Today | What it does | Brief |
|---|---|---|---|---|
| 54 | Search: nothing typed, nothing found, failed, keyboard | Two separate searches | Not drawn | [U-19](#u-19-search) |
| 55 | Spend with the data that exists; near cap; paused | `settings/spend-settings.tsx` | Today, the cap, each alias | [U-20](#u-20-spend) |
| 56 | Changing the caps | `settings/spend-settings.tsx` | Two number fields, checked before sending | [U-20](#u-20-spend) |
| 57 | Settings as a page | `settings/settings-sheet.tsx`, `settings/open-settings.ts` | One long sheet; two deep links | [U-21](#u-21-settings-frame) |
| 58 | Model providers | `settings/provider-settings.tsx` (489 lines) | Connect, key, account ID, sign in, edit, plan, disconnect, remove, restore, add endpoint; read-only for people who are not owners | [U-22](#u-22-models) |
| 59 | Download sources | `settings/source-settings.tsx` | List with risk; add with an optional key; remove with Undo | [U-23](#u-23-task-settings-and-download-sources) |
| 60 | Appearance | `settings/settings-sheet.tsx`, `theme.ts` | Light, dark, system | [U-24](#u-24-appearance) |
| 61 | Updates: this app and the server | `settings/settings-sheet.tsx`, `settings/server-updates.tsx` | Auto-update switch, version, Reload; server check, Update, Reload server, command, history | [U-25](#u-25-updates) |
| 62 | First run: no models, no chats | `chat/conversation.tsx`, `chat/conversation-list.tsx` | A line of text each | [U-26](#u-26-first-run-and-blocked-states) |

Not a screen, kept as is: the home-screen install files and the status-bar color (`index.html`, `theme.ts`). Slice 0 of the build plan already updates their two first-paint colors.

Not in the code yet, so not designed here: the chat summary row of decision D13 (approved 2026-11-12, not built). When it lands it should use Unicron's `SummaryBlock`.

## 3. The whole navigation

One model for every width. It holds the drawn places and the undrawn ones.

### 3.1 Every place and how it shows

| Place | Under | Phone (under 600 px) | Medium (600 to 1023 px) | Desktop (1024 px and up) | Address |
|---|---|---|---|---|---|
| **Chat** | section 01 | Tab bar. The tab's root is the open chat, as drawn | Top tab | Top tab. Chat list, conversation, context panel | `/`, `/c/<id>`, `/new` |
| Chats list | Chat | Pushed screen. From the top-row `chat` button, or by tapping the Chat tab again | Pushed screen. From the `chat` button in the conversation head | A pinned 270 px column | `/chats` |
| Context panel: Tasks, Artifacts, Envs, Files | Chat | Sheet from the status strip (drawn) | Right side sheet, 400 px | Panel, 48 px rail, or hidden (drawn) | kept on the device |
| Beside pane: a page, a doc, a diff, a task | Chat | Pushed full screen | Takes the whole column | Beside the conversation (drawn for artifacts) | `/c/<id>?beside=<kind>:<id>` |
| Model picker | Chat | Sheet (drawn) | Popover | Popover | none |
| **Docs** | section 02 | List | List | List + reader | `/docs` |
| Doc reader and editor | Docs | Pushed | Pushed | Right column | `/docs/<id>` |
| Comments | a canvas | Dock under the doc | Dock under the doc | Column beside the text | none |
| New doc | create | Sheet | Dialog | Dialog | none |
| **Tasks** | section 03 | List | List | List + detail | `/tasks` |
| Task detail: plan review, running, question, hold, ended | Tasks | Pushed | Pushed | Right column | `/tasks/<id>` |
| Review | a task | Pushed (drawn) | Pushed | Its own two columns (drawn) | `/tasks/<id>/review` |
| New task | create | Full screen (drawn) | Dialog | Dialog (drawn) | `/tasks/new` on a phone |
| Monitor review | Tasks | Sheet | Dialog | Dialog | none |
| **Search** | destination | Bottom-left button (drawn) | Top-bar button | Top-bar button, the `/` key, Cmd or Ctrl + K | `/search?q=` |
| **Spend** | destination | First row of Settings. Also the strip when spend nears the cap | Top-bar status | Top-bar status (drawn) | `/spend` |
| Caps form | Spend, Settings | Sheet | Dialog | Dialog | none |
| **Settings** | destination | Top-right button. A list of sections; each pushes a screen | Top-bar button | Top-bar button. Section list + content | `/settings`, `/settings/<section>` |
| Provider detail, Add endpoint, Add source | Settings | Pushed | Dialog | Dialog | `/settings/models/<id>` for a provider |
| Quick create | chrome | Long-press or swipe up on create (drawn) | none | none | none |

Rules that hold everywhere:

1. **Active state is true.** On Search, Spend and Settings no tab is active. The Search and Settings buttons show Float Button's `current` state. The Spend status has `aria-current="page"`.
2. **A tab pressed twice goes to its list.** Chat goes to the Chats list. Docs and Tasks scroll their list to the top and fetch it again. This is also the non-gesture path for pull to refresh.
3. **Back.** The browser's Back, the phone's back gesture and the back button all pop one pushed screen. Sheets, dialogs and menus do not add a step to Back. Escape closes the top layer.
4. **Old addresses keep working.** `/library` opens `/docs`. `?settings=providers&signin=…` opens `/settings/models` with the sign-in result. The code's `openSettings("spend")` goes to `/spend`. `openSettings("providers")` goes to `/settings/models`.

### 3.2 The open "where does it go" questions, answered as proposals

| Question in [app-warpcore.md](app-warpcore.md#risks-and-open-questions) | Proposal |
|---|---|
| No way into Search on desktop | A 44 px Float Button `search` in the top bar, between the create button and Settings. Keys: `/` and Cmd or Ctrl + K. |
| No way into Spend on a phone | Settings opens with a Spend row first. The status strip also shows spend when it nears the cap. Two taps at most. |
| "New task" or "New chat" in the top bar | The button follows the active tab: New chat, New doc, New task. On Search, Spend and Settings it reads New chat. |
| Two layouts for the Chat tab | The chat workspace is the layout. Desktop 07's four "Task" rows become the Environments tab's facts. |
| Where the chat list is on a phone (not asked, but not drawn) | A pushed Chats screen. The Chat tab keeps the open chat as its root, as drawn. |
| What opens the agent sheet on a phone | The model chip above the composer. |
| What opens the environment sheet on a phone | Nothing: the picker has no data. The Envs chip in the context sheet shows what is true. |
| Where things the design left out go | Model providers, download sources, appearance and updates are Settings sections. Task questions, holds and the plan review live in the task. Pin and archive live on chat rows. |

### 3.3 Steps to reach each place

Counted from anywhere in the app. One step is one tap, click or key.

| Place | Phone | Desktop |
|---|---|---|
| Another chat | 2: Chats, then the row | 1: the row |
| A task that waits on you | 1: the strip's action | 1: the Tasks tab (the waiting task is first and selected) |
| Answer a task question | 2: strip, then the answer | 3 at most; 1 if the chat's panel is open |
| Review a diff | 2: strip, then the arrow | 3: Tasks, row, Review diff |
| A doc | 2: Docs tab, row | 2 |
| Search | 1 | 1, or one key |
| Spend | 2: Settings, Spend | 1: the status in the top bar |
| Connect a model provider | 4: Settings, Models, the provider, Connect | 3 |
| Change the theme | 3: Settings, Appearance, the chip | 3 |
| New task from a chat | 2: long-press create, New task | 2: panel's Tasks tab, New task |

## 4. Briefs

The drawn frames stay as drawn. A brief that touches a drawn screen says only what is added, and what replaces data the server does not have.

### 4.0 Conventions for every brief

These hold in every brief below, so the briefs do not repeat them.

- **Widths.** Compact is under 600 px (the phone chrome). Medium is 600 to 1023 px. Expanded is 1024 px and up. `short` is Unicron's flag for a screen with little height (a phone in landscape, a folded iPhone Duo). All four come from `useViewport`. App code writes no shell media queries.
- **Layers.** Desktop and medium: `Dialog`, 480 px wide for a confirmation or up to two fields, 640 px for a form. Menus are `DropdownMenu` or `Popover`. Phone: a `Sheet` at content height, or at full height when it holds a list or more than three fields. A long form on a phone is a pushed full screen with `TopBar`.
- **Destructive confirmation.** A dialog on desktop, a sheet on a phone (N-16). Cancel is `secondary`. The one action is `Button destructive` and repeats the verb that opened it.
- **One primary action per screen or layer.** With a layer open, only its primary counts.
- **Phone forms.** Fields stack. Field Rows use `size="stacked"`. The primary action is the primary Float Button `checkmark` at the top right, as drawn on New task. Its accessible name is the action's word.
- **Phone detail screens.** `TopBar` with back, a small centred title and up to two actions. The bottom row holds at most two Float Buttons (neutral left, primary right) and no tab bar, as drawn.
- **Lists.** Loading is `Skeleton` rows with a 20 px gap, never the AI motion. Empty is `EmptyState`: overline, title, one line of body, at most one action. A failed load is a `Banner tone="critical"` above the list with **Try again**; the last good list stays under it.
- **A failed action.** One line in `critical-text` beside the control, in the server's own words when it sent any (`ApiFailure.message`). Otherwise: "That didn't go through. Check your connection and try again." Offline: "You're offline. Try again when you're back."
- **Where status goes.** Live or ongoing status: the status strip on a phone, the status line in the desktop top bar, or the strip above the composer in a chat. A finished action: a toast. Something that waits on the person: needs-you, one per screen.
- **Meta lines** are mono caps with ` // ` between facts. A missing fact is left out, with its separator.
- **Times.** Rows use the short form the code has: `now`, `4m`, `3h`, `2d`, then `Nov 9`. Logs use `14:06`.
- **Focus.** Opening a layer moves focus to its first field, or to its title when it has none. Closing returns focus to what opened it. When a focused control goes away, focus moves to the nearest sensible control (the code's `refocusIfLost`).
- **Motion.** Slides and swipes snap under reduced motion. Generic loading never uses the AI-working motion.
- **Themes.** Nothing in these briefs differs between graphite and stone. HTML pages and diagrams take the app's tokens, so they follow the theme too.

### U-01 Top bar and status line

**Job.** Show where you are, what the app is spending, and the three things you can do from anywhere: create, search, settings.

**Entry.** Always present at medium and expanded widths.

**Desktop layout.** The drawn 64 px bar. Left to right: `AppLockup`, `TopTabs` (01 Chat, 02 Docs, 03 Tasks), then the right cluster in this order:

| Part | Component | Content and behavior |
|---|---|---|
| Status line | `AppFrameTopBar` status item (N-05), `type-meta` | One status at a time, see the table below. A link to `/spend` unless it says Offline. Empty until `GET /api/spend` has answered. |
| Create | `Button` primary, M, icon `add` | Label follows the tab: **New chat**, **New doc**, **New task**. On Search, Spend and Settings: **New chat**. |
| Search | `FloatButton` neutral, M, icon `search` | Opens `/search` with the field focused. `current` while on Search. |
| Settings | `FloatButton` neutral, M, icon `settings` | Opens `/settings`. `current` on any Settings address. The drawn frame shows it as Primary; `current` replaces that so the bar keeps one primary. |

The Tasks tab carries a count (N-01, tone needs-you) when `useNeedsYou().count` is above 0, as two digits: `02`.

**Status line content,** highest first:

| When | Text | Look |
|---|---|---|
| The server cannot be reached (`useOnline()` is false) | `Offline` | Icon `cloud--offline`, `text-label`. Not a link. |
| `spend.state` is `paused` | `Spend // paused // $10.00 of $10.00` | `critical-text`, icon `warning--alt` |
| `spend.warning` is true | `Spend // $8.20 of $10.00` | Icon `warning--alt`, warning tone |
| Otherwise | `Spend // $3.40 of $10.00` | As drawn |

Data: `todayUsd`, `capUsd`, `state`, `warning` from `GET /api/spend`, refreshed by each reply's cost event and when the window comes back into view.

**Medium width.** The same bar. It gives up space in this order: the status shortens to the amount (`$3.40`); the wordmark hides and the mark stays; the create button becomes an icon-only primary Float Button with the same name; the tab index numbers hide. Tabs keep their words.

**Phone.** No top bar. See [U-02](#u-02-phone-chrome-extras).

**States.** Loading: tabs and buttons show at once; the status slot is empty. Signed out: see [U-26](#u-26-first-run-and-blocked-states).

**Keyboard and screen reader.** `TopTabs` is a `nav` named "Sections"; arrow keys move between tabs. `/` focuses Search unless focus is in a field. Cmd or Ctrl + K does the same from anywhere. The Tasks tab's name includes the count: "Tasks, 2 need you".

**Keeps and changes.** Keeps the needs-you count on Tasks and the Settings button's name. Replaces the left pivot column and the header's email (the email moves to Settings).

### U-02 Phone chrome extras

**Job.** The drawn floating rows, plus the few things they need that no frame shows.

**Layout.**

| Part | Content |
|---|---|
| Top row, right | On the Chat tab: `FloatButton` L `chat` named **Chats**, then `settings`. On Docs and Tasks: `settings` only. Under 360 px wide the lockup shows its mark without the wordmark. |
| Tab bar | The Tasks item shows a needs-you mark (N-01) when a task waits. |
| Search button | Tap opens Search. On the Search screen it is `current`, not primary. The drawn frame has two primary buttons in that row; this fixes it. |
| Create button | Tap makes the tab's thing: a new chat, the New doc sheet, the New task screen. Long-press or swipe up opens quick create (drawn). |
| Status strip | One item at a time, by the priority in [U-04](#u-04-shell-notices). |

**Quick create.** The drawn menu: New task, New chat, New doc. New task opens [U-11](#u-11-new-task). New doc opens [U-16](#u-16-docs-list-and-new-doc).

**Keyboard open.** The top row, the bottom row and the strip hide. The composer and its chips sit on the keyboard. They come back when it closes.

**Gestures and their other paths.**

| Gesture | Other path |
|---|---|
| Long-press or swipe up on create | Go to the tab and tap create. For a keyboard or switch: the button has `aria-haspopup="menu"`, and Arrow Up opens the menu. |
| Swipe up on search | Tap it. |
| Swipe up on the strip | Tap the strip, or its action. |
| Slide along the tab bar | Tap a tab. |
| Pull down to refresh (Chats, Docs, Tasks lists) | Tap the active tab again. Lists also refresh by themselves on return and on a timer. |

**Keeps and changes.** Replaces the frosted capsule. Keeps the rule that nothing of the content sits under the chrome (tested today).

### U-03 Sizes tablet landscape fold

**Job.** One layout rule for the 15 sizes the app is tested at, so nothing is designed twice.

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

**Side rail (short screens).** Height is scarce, so the chrome moves to the trailing edge (N-04). This keeps today's tested behavior in the new look.

- A 48 px column, 12 px from the top, bottom and trailing edges. Top: `settings`. Bottom, upward from the edge: create (primary), the tab bar turned vertical (three 48 px tabs), `search`. With 8 px gaps that is 312 px, which fits the shortest tested screen (368 px).
- No top row and no lockup. The page head is its collapsed form: a small title on one line at the top of the content. On the Chat tab that line ends with the `chat` button (Chats), so the rail stays the same height on every tab.
- The strip is `Accessory compact` (190 px). In a chat it sits in the composer's row, before the field. Elsewhere it floats at the bottom left of the content.
- The composer is one line (N-11). The chips row stays, and hides with the keyboard.
- Detail screens keep `TopBar`. Their two action buttons take the tab bar's place in the rail.
- The content model is the phone's: lists push detail screens, layers are sheets.

**Medium.** The desktop top bar with the collapse order of [U-01](#u-01-top-bar-and-status-line), and one content column.

| Section | Medium layout |
|---|---|
| Chat | The conversation in a centred column, 720 px at most, with the drawn focus head: overline, title, and two Float Buttons, `chat` (pushes Chats) and `open-panel--right` (opens the context panel as a right side sheet). |
| Tasks, Docs | The list. A row pushes its detail or reader, with a back button in a `TopBar` at the top of the column. |
| Search, Spend | The drawn desktop column, as wide as fits. Spend's two lower blocks stack. |
| Settings | Section list (220 px) + content from 840 px. Below that, the phone model: a list that pushes. |
| Layers | Dialogs and popovers, as on desktop. Row swipes work on touch screens at any width. |

**Expanded, when the window is narrow.** Under 1280 px there is room for the conversation and one companion. Opening the context panel hides the chat list. The 48 px rail can always show. The conversation never goes under 480 px (400 px with a beside pane open).

**Folds.**

| Pose | Chat | Tasks and Docs | Search, Spend, Settings |
|---|---|---|---|
| Book (the fold runs top to bottom) | Conversation in one half, context panel in the other, always open, with no collapse control | List in one half, detail or reader in the other | Search: field and filter chips, then results. Spend: the hero and bar, then By alias and Caps. Settings: section list, then content. |
| Tabletop (the fold runs side to side) | Messages above the fold. Strip, chips and composer below it (as today) | List above, detail or reader below | One column above the fold; the lower half holds the page's second block where it has one |

Nothing is drawn across a fold. The top bar spans both halves in book pose.

**Keyboard open.** Compact and short: all floating chrome hides (see [U-02](#u-02-phone-chrome-extras)). Medium and up: nothing hides. At least 60 px of messages stay visible above the composer (tested today).

**Keeps and changes.** Keeps: the 15 sizes, the fold poses, the one-line composer in landscape, the rule that the page itself never scrolls. Changes: the pivot column and header toggle go; tabs come from the top bar from 600 px.

**Verification.** `e2e/form-factors.e2e.ts` is rewritten for the new parts and keeps all 15 sizes, the keyboard cases and both fold poses.

### U-04 Shell notices

**Job.** Tell the person about things that are not on the screen they are looking at, without stacking bars.

**Three classes, three places.**

| Class | Phone | Desktop and medium |
|---|---|---|
| Waits on the person | `Accessory tone="needs-you"` in the strip slot. It cannot be swiped away or dismissed. | A `NeedsYou` block (see each row) |
| Live or ongoing | `Accessory` neutral or live in the strip slot | The status line in the top bar; in a chat, the strip above the composer chips |
| A notice that can wait | `Banner` at the top of the content, on the three section roots only | The same `Banner` |

**Every notice.**

| Notice | Shown when (code) | Class | Phone | Desktop | Action | Dismiss |
|---|---|---|---|---|---|---|
| Sign-in expired | `signInNeeded`, or any request answered 401 | Waits | Strip: `Sign-in // expired`, "Sign in to carry on" | `NeedsYou` across the content column, under the top bar | **Sign in** (reloads the page, which is the way back through Cloudflare Access) | No |
| A task waits on you | `GET /api/tasks?state=needs_you` has tasks, and the oldest is not the one on screen | Waits | Strip. Meta says what the oldest one waits for: `Question // 28:14`, `Review // 6 files`, or `Monitor // BND-001`; `// +1` is added when more wait. Title: that task's title | The Tasks tab count. In a chat with the panel closed: the same strip above the composer | **Answer**, **Review** or **Open**. Each only opens the task's screen. | No |
| Offline | `useOnline()` is false | Live | Strip: `Offline`, "Reading only. Drafts are kept." | Status line `Offline` | None | No |
| Spend paused | `spend.state === "paused"` | Live | Strip: `Spend // paused`, "Paid models wait until 00:00 UTC" | Status line (U-01) | **Open** (Spend) | No |
| Spend near the cap | `spend.warning` | Live | Strip: `Spend // $8.20 of $10.00`, "Near today's cap" | Status line (U-01) | **Open** (Spend) | Yes; it returns at the next reply |
| New activity elsewhere | `elsewhere` is set | Live | Strip: `New activity`, that chat's title | Strip above the composer chips | **Open** | Yes ("Not now") |
| A background task finished (drawn) | A task of this chat ends while its chat is open | Live | As drawn | As drawn, above the chips | **Open task** (the drawn "Open report" has no report) | Yes; also gone once opened |
| A task is running (drawn) | A task is active | Live | As drawn | The rows themselves | **Open** | No |
| Monitor | `GET /api/monitor/attention` has paused or flagged items | Can wait | `Banner`: icon `security`, title "Monitor", body `02 paused // 01 flagged`. Tone `warning` when anything is paused or urgent, else `info` | Same | **Review** ([U-05](#u-05-monitor-review)) | Yes, until something new turns up (today's rule) |
| New version ready | `useNewerBuild()` found one and did not reload by itself | Can wait | `Banner tone="info"`: "New version ready" | Same | **Reload** | Yes ("Not now"), for that build |

**Strip priority on a phone.** One strip shows. Order: sign-in expired, a task waits on you, offline, spend paused, spend near the cap, new activity, finished task, running task, chat context (drawn). When the keyboard is open no strip shows.

**One needs-you at a time, on every width.** While the sign-in notice shows, no task's needs-you block or strip shows: nothing could be answered until the person signs in. On desktop, a task's block in the detail column counts as the screen's one needs-you, so the strip above a chat's composer is not drawn when that task is already open beside the chat.

**Banners.** One at a time: Monitor first, then the new version. They hide on short screens and while the keyboard is open, as today. They never show on pushed screens.

**Toasts.** `Sonner`, bottom centre on desktop, above the bottom row on a phone.

| Toast | Action | Time |
|---|---|---|
| "Archived Budget for audits" | **Undo** (unarchives, and reopens the chat if it was open) | 6 s (`UNDO_MS`) |
| "Unpinned Budget for audits" | **Undo** | 6 s |
| "Removed Company registry" | **Undo**. The source is really removed when the toast leaves, or when the person leaves that settings section (today's rule: its key can never be read back) | 6 s |
| "Caps saved", "OpenRouter connected", "Disconnected Groq", "Added to your message. It isn't sent yet." | None | 4 s |

After a keyboard action removes the focused row, focus moves to the toast's **Undo** and returns to the list when the toast leaves (N-14). This keeps a rule the code tests today.

**Screen reader.** Going offline says "You're offline. Your draft is kept." Coming back says "Back online." Banners and strips are `role="status"`. The sign-in notice is `role="alert"`.

**Keeps and changes.** Keeps every notice the app has and every rule about when it shows. Changes: Undo moves from a bar inside the list to a toast. Settings is now a page, so a toast can be reached from it. The spend warning moves from the chat header to the status line.

### U-05 Monitor review

**Job.** See what the session monitor paused or flagged, and open the triage session for each.

**Entry.** The Monitor banner's **Review**. After the banner is dismissed: a text button `Monitor // 03` in the Tasks page head's meta slot (N-08), shown while anything is paused or flagged. A held task's own **Triage** button ([U-14](#u-14-holds-gaming-and-stopping)).

**Flow.** 1. Open. 2. Read the two lists. 3. Press **Triage** on a row. Claude Desktop opens with the prompt filled in and not sent. The app tells the monitor it was opened. 4. Or press a paused row to go to its task.

**Desktop and medium.** `Dialog`, 640 px.

| Region | Content |
|---|---|
| Header | Overline `Monitor // 02 paused // 01 flagged`. Title "Monitor". Close button. |
| `SectionHeader` "Paused" with count | One `ListRow` per `paused` item. Title: `title`. Meta: `code // issueId` (for example `BND-001 // MON-0007`). The row opens the task. Trailing `Button secondary` S **Triage**. |
| `SectionHeader` "Flagged" with count | One `ListRow` per `flagged` item. Title: `title`. Meta: `code // 3 sessions // 2h` (`sessions`, `lastSeen`). Status: `Badge tone="critical"` "Urgent", or `Badge` neutral "Next review" (`severity`). Trailing **Triage**. |
| A row whose triage was opened | **Triage** shows a `checkmark` icon and is named "Triage, opened" (`triageOpenedAt`). |

No primary button in this layer. A section with nothing in it is not drawn.

**Phone.** A full-height `Sheet` with `SheetHeader` (same overline and title) and the same two sections.

**States.** The dialog only opens when there is something to show. If both lists empty while it is open: `EmptyState`, overline `Monitor // 00`, title "Nothing held.", no action.

**Keyboard and screen reader.** Each list is a `list`. The Triage button's name carries the row's code: "Triage BND-001".

**Keeps and changes.** Keeps both lists, Triage, the opened mark and "paused row opens its task". Changes: a right sheet becomes a dialog on desktop, and gains an entry that survives dismissing the banner.

**Data.** `MonitorAttention.paused[]`: `taskId`, `sessionId`, `issueId`, `code`, `title`, `triage`, `resumable`. `flagged[]`: `issueId`, `code`, `title`, `severity`, `sessions`, `lastSeen`, `triage`, `triageOpenedAt`. Polled every 30 s.

### U-06 Chats list

**Job.** Find a chat and switch to it. Keep the list tidy: pin, archive, rename, tag with a project, delete.

**Entry.** Desktop: the pinned column of the chat workspace. Phone and medium: the `chat` button, or the Chat tab pressed twice. Address `/chats`.

**Desktop layout.** The drawn 270 px column, top to bottom:

| Region | Component | Content |
|---|---|---|
| Head | Overline + two `FloatButton` M | `Chats // 014` (`sessions.length`). Buttons: `filter` named **View options** (`current` while a filter is on), and `chat` named **Hide chats** (the drawn button). |
| Filter line, only while a filter is on | `type-meta` + text button | `Archived // Work // Lockdown`, then **Clear** |
| Sections | `SectionHeader` with count | "Pinned" first, never grouped. Then by date (Today, Yesterday, This week, This month, Older), by project (names, then "No project"), or none. From `arrange()` in `list-view.ts`. |
| Rows | `ListRow` inline, meta style Plain | Title: `title`, or "Untitled chat". One line. Meta: `3h // Lockdown // Work` (`updatedAt`, `projectTag`, `partition`). Status, one of, highest first: `Needs you` (`needsYou`), `Running` in the live tone (`replyState === "running"`, or a reply this window follows), `Failed` (`replyState === "failed"`), the unread mark. The open chat is selected and has `aria-current="page"`. |
| Row menu | Overflow button on the row (hover or focus with a pointer, always on touch) | Rename, Project, Pin or Unpin, Archive or Unarchive, a rule, Delete |

There is no search field in the list. Search is its own destination ([U-19](#u-19-search)) and its Chats filter does this job.

**View options.** A `DropdownMenu` on desktop, a `Sheet` titled "View options" on a phone. Groups: **Sort by** Recent, Name. **Group by** Date, Project, None. **Show** Everything, Personal, Work (only once a work chat exists). **Project** All projects, then each project (only when one exists). **Archived only** (a checkbox). Stored on the device as today (`warpcore.listView`).

**Layers.**

| Layer | Content |
|---|---|
| Rename | Title "Rename chat". `TextField` "Name", 200 characters at most, filled in and selected. **Cancel**, **Save** (off while empty). |
| Project | Title "Project". Helper "Type a new one, or leave it empty for none." `TextField` "Project", 100 characters. Under it the person's other projects as a single-choice `FilterChipGroup`; picking one fills the field. **Cancel**, **Save**. |
| Delete | Confirmation. Title "Delete this chat?". Body names what goes: "Budget for audits, all its messages, and its 2 canvases and 1 note will be gone for good. Archive keeps it out of the way instead." Counts come from `GET /api/sessions/<id>/docs`. **Cancel**, **Delete**. |

A failed save keeps the layer open and says why inside it.

**Phone and medium.** A pushed screen. `TopBar`: back, "Chats", `filter`. The same sections and rows. Bottom row: `search` (opens Search on its Chats filter) left, primary `add` named **New chat** right.

**Gestures (touch).** Rows are `SwipeRow`.

| Swipe | Actions | Notes |
|---|---|---|
| Left (trailing) | **More** (neutral, `overflow-menu--horizontal`), then **Archive** (primary, outermost) | A full swipe archives. It is reversible: the toast offers Undo. More opens the row menu as a sheet. In the archived view the outer action is **Unarchive**. |
| Right (leading) | **Pin** or **Unpin** (neutral) | Starts 24 px clear of the screen edge. |

Delete is never on a swipe. It is in More, behind its confirmation.

**States.**

| State | Shows |
|---|---|
| No chats | `EmptyState`: overline `Chats // 00`, title "No chats yet.", body "Your chats will be listed here." No action: the composer is on screen. |
| Filters match nothing | Body "Nothing here with these options." Action **Clear**. |
| Loading | Skeleton rows |
| An action failed | The convention's one line, under the head |
| The open chat was archived | The app moves to a new chat. Undo comes back to it. |

**Keyboard and screen reader.** The list is a `nav` named "Chats"; each section is a `group` with its label. The row menu opens with Enter or the menu key. Status words are text, never color alone.

**Keeps and changes.** Keeps every action, the sections, the marks and their order, the stored view. Changes: the list's own search field goes to Search. "Conversation" becomes "chat" in every label. The New conversation button at the top of the list goes, because the top bar's create button does that job. The email at the foot moves to Settings.

**Data.** `Session`: `title`, `projectTag`, `partition`, `updatedAt`, `pinnedAt`, `archivedAt`, `replyState`, `needsYou`. Unread is kept on the device (`read-position.ts`). Archived chats come from `GET /api/sessions?archived=true`. A session does not record which alias answered, so a row cannot show the drawn "Claude Code".

### U-07 Conversation states

**Job.** Read and continue a chat while a reply is being written, when one fails, and when the chat is long.

**Head.** As drawn in the chat workspace. Overline: `Chat // Work // Lockdown // General`: the word Chat, `Work` for a work chat, the `projectTag`, and the alias of the last reply (or the chosen one before any reply). Title: `title`, "Untitled chat", or "New chat".

**A reply being written.** `ChatMessage role="agent" state="streaming"`.

| Moment (code) | Meta line, in the live color, after a `StatusOrb` | Body |
|---|---|---|
| Sent, no route yet (`live.route` is null) | `General // waiting` | Empty |
| Routed, no text yet | `General // thinking` | Empty |
| Text arriving | `General // writing` | Text in `type-response`, added with no animation, `aria-busy` |
| Stop pressed, or an edit is taking the turn back (`takingBack`) | `General // stopping` | What arrived so far |
| The route is the fallback (`routing === "fallback"`) | adds `// fallback` | |

- The composer's send button becomes **Stop** for the whole reply. Focus moves to the message box when the button swaps.
- The list follows the newest text unless the reader has scrolled up. Then a `FloatButton` neutral M `arrow--down` floats 16 px above the composer, centred. Its name is "Skip to the reply being written" during a reply and "Skip to the latest message" otherwise.
- When the reply ends, a polite live region says "Reply finished." Tokens are never read out one by one.

**A finished message.**

| Part | Content |
|---|---|
| Agent meta | `General // 14:03`, as drawn. The alias is a button named "Answered by General. Show details." It opens a `Popover` (hover, tap or Enter) with a `MetaList`: Model (`modelName(model)`, or "Not recorded"), Route (Primary or Fallback), Tokens (`1,204 in, 380 out`), Cost (`costUsd`). |
| End marks | `// cut off` when `status === "interrupted"`. `// stopped` when `cancelled`. |
| Actions (N-12) | Agent: **Copy**. The person's last message: **Edit**, **Copy**. Ghost 16 px icon buttons under the message. Copy flips to a `checkmark` named "Copied" for 1.5 s and says "Copied". |
| Edit | Takes the person's newest message and its reply back into the box, with the caret at the end. A reply being written stops first. Says "Your message is back in the box, to edit." |

**Markdown.** Rendered by `Prose` (N-09). `h1` and `h2` use `type-subtitle`; `h3` and `h4` use `type-body-strong`. Tables and code blocks scroll sideways inside themselves and can take focus. Links open in a new tab. Images are shown as links, never loaded (today's safety rule). Raw HTML is never rendered. A fenced `html` block becomes an Artifact Card ([U-10](#u-10-beside-pane-and-html-artifacts)).

**Layout.** Desktop: the drawn column, 720 px at most. The person's bubble is 300 px at most. Phone: as drawn. Medium: [U-03](#u-03-sizes-tablet-landscape-fold).

**States.**

| State (code) | Shows |
|---|---|
| Opening a chat | Three skeleton messages |
| Reading back (`earlier === "loading"`) | A `Spinner` pinned at the top centre of the list, named "Loading earlier messages". The message being read does not move. |
| The newest message has no reply (`canRetry`) | Under it, in `critical-text`: the server's notice, then `Button secondary` S **Try again** |
| A refused reply at the spend cap | The same line with the server's reason; the status line already says paused |
| Sign-in expired | The line, plus the needs-you notice of [U-04](#u-04-shell-notices) |
| The address names no chat | `EmptyState`: overline `Chat`, title "This chat isn't here.", body "It may have been deleted on another device.", action **New chat** |
| Offline | Messages already read on this device show (the offline store). The composer follows [U-08](#u-08-composer-chips-and-the-model-picker). |

**Keyboard and screen reader.** The message list is a focusable `group` named "Messages". Edit and Copy are in the tab order. Enter sends on a keyboard; Shift + Enter makes a line. On a touch keyboard Return makes a line and the button sends.

**Keeps and changes.** Keeps every behavior above; each has a test today. Changes: the chat's running cost leaves the head and moves to the Environments tab. The streaming phases get a word for "writing".

**Data.** `Message`: `content`, `status`, `alias`, `model`, `routing`, `inputTokens`, `outputTokens`, `costUsd`, `createdAt`. `LiveReply`: `text`, `route`. No task ID exists for the overline.

### U-08 Composer chips and the model picker

**Job.** Say who answers and what kind of chat this is, right where the message is typed.

**The chips row,** above the composer (the drawn slot). The drawn chips are a repository, a branch and a machine. A chat has none of those. These are the chips that are true:

| Chip | When | Component | Behavior |
|---|---|---|---|
| Model, new chat | No messages yet | Single-choice `FilterChipGroup`: **Auto**, then each alias (`General`, `Coding`, …), as drawn on Chat — New | Auto is chosen by default. Picking is remembered (`warpcore.aliasChoice`). While Auto is chosen the chip reads `Auto // Coding` as the person types, from the code's rule. |
| Model, in a chat | Has messages | One `FilterChip` with `chevron--down`: `General`, or `Auto // General` | Opens the picker |
| Work | New chat only | `FilterChip` used as a toggle: **Work** | On: the chat is created as work, and cloud aliases leave the picker. It cannot change later; the head's overline then says `Work`. |
| Repository | The chat has a task | `FilterChip`: `snds/lockdown // main` (the latest task's `repo`) | Opens the context panel on Environments |

No chip shows the inverted "active" look except the chosen one in the new-chat group.

**The picker.** Title "Who answers".

- Desktop and medium: a `Popover`, 420 px, anchored above the chip, as the drawn environment picker. Phone: the drawn sheet.
- Rows are `ListRow` inline with a detail line (N-15):

| Row | Title | Meta | Detail | Status |
|---|---|---|---|---|
| Auto | `Auto` | "Coding for code, files or errors. General otherwise." | | `Selected` when chosen |
| Each alias | `General` | `description` | `qwen3.6:35b // then gpt-oss-120b, claude-haiku-5-5` (`model`, then `hosted` and `fallback`), then `$0.42 today` when `GET /api/spend` lists the alias | `Selected` |

- The drawn "Online" and "Offline" are left out: no alias reports it.
- Keyboard: opens with focus on the selected row; arrows move; typing a letter jumps; Enter picks and closes; Escape closes. Today's "Find an alias" field goes: the list is short and type-ahead does its job.

**The composer.**

| State (code) | Field | Button | Status slot |
|---|---|---|---|
| Empty | Placeholder "Ask anything". Accessible name "Message". | **Send**, off | |
| Typing | Grows with its text to the code's maximum, then scrolls inside | **Send** | |
| Reply being written | | **Stop** ("Stopping" while it stops) | |
| Send pressed while offline (`waitingToSend`) | Keeps the text | `time` icon, named "Waiting to send. Cancel" (N-11) | "Sends when you're back online." |
| No alias available | | **Send**, off | "No models connected." and a text button **Connect** (opens `/settings/models`) |

A draft is kept per chat and survives a reload, a rotation and a fold (today's behavior).

**Phone.** As drawn: the composer above the bottom row, chips above it. With the keyboard open the chips stay and the floating rows hide.

**Keeps and changes.** Keeps Auto, the remembered choice, the Work switch at the start, drafts, waiting to send. Changes: the alias popover's search field goes; the Work toggle becomes a chip.

**Data.** `AliasInfo`: `alias`, `description`, `model`, `fallback`, `hosted`. `AliasSpend.todayUsd`. `partition`. The latest task's `repo.remote` and `repo.baseRef`.

### U-09 Context panel tabs

**Job.** Show what belongs to this chat: its tasks, what it made, where it runs, and the files its tasks touched. Sean asked for these four tabs (DR §7). Each one below shows only what the server has.

**Frame.** As drawn: four chips that act as tabs, and the collapse button. All four tabs always show, so the panel does not change shape between chats. A count shows only when it is above 0.

| Tab | Count |
|---|---|
| Tasks | This chat's tasks that have not ended |
| Artifacts | Canvases + notes + pages + diffs |
| Envs | None |
| Files | Files read and files changed by this chat's tasks, each path once |

**Tasks tab.**

| Region | Content |
|---|---|
| `SectionHeader` "This chat" with count, action **New task** | Opens [U-11](#u-11-new-task) with this chat chosen |
| Rows | `ListRow` inline, one per task of `GET /api/tasks?sessionId=`. Order: needs you, planned, running, ended. Title: `title`. Meta: `Coding // snds/lockdown // step 3 of 4` (`alias`, repo, `progress`). Status by `state`: `Planned`, `Queued`, `+ Running 02:14` in the live tone with the progress bar (`elapsedMs`, steps done of steps), `Paused`, `Needs you`, `Done`, `Stopped`, `Failed`. A row opens the task beside the chat ([U-10](#u-10-beside-pane-and-html-artifacts)). |
| The one block | Under the first task that waits on the person: its question ([U-13](#u-13-task-question)), its hold ([U-14](#u-14-holds-gaming-and-stopping)), or for a proposal a `NeedsYou` with body "6 files changed" and the solid action **Review**. Only one block shows. Other waiting tasks show `Needs you` on their row. |
| `SectionHeader` "Elsewhere" with count | Tasks of other chats that are running or waiting, from `GET /api/tasks`. Meta: `<chat title> // Coding`. A row goes to `/tasks/<id>`. The drawn tab lists other chats' tasks too; this keeps that. |
| Empty | Overline `Tasks // 00`, title "No tasks in this chat.", body "Coding work, in a sandbox. You check the plan, then review the changes.", action **New task** |
| The server cannot run tasks (`available` is false) | `Banner tone="info"`: "Tasks can't run on this server yet." |

**Artifacts tab.** Rows are `ArtifactCard`. A card opens beside the chat.

| Section | Rows from | Card |
|---|---|---|
| "Canvases", action **New canvas** | `GET /api/sessions/<id>/docs`, kind canvas | Icon `document`. Title. Meta `Canvas // edited 14:04`. |
| "Notes", action **New note** | Same, kind note | Icon `notebook`. Meta `Note // edited 13:20`. |
| "Pages" | Fenced `html` blocks in the loaded messages | Icon `code`. Title: the page's own `<title>`, or "Page". Meta `HTML // 124 lines // 14:06`. |
| "Diffs" | Tasks of this chat that have a diff | Icon `compare`. Title: the task's title. Meta `Diff // 6 files // +212 −48` (counted from `GET /api/tasks/<id>/diff`; before it loads, the file count alone). |

New canvas and New note make "Untitled canvas" or "Untitled note" in this chat at once and open it. No version text is shown: nothing stores versions. Empty: overline `Artifacts // 00`, title "Nothing made yet.", body "Canvases, notes, pages and diffs from this chat appear here.", action **New canvas**.

**Environments tab.** The drawn tab shows machines and connections. The server lists neither. This is what it can say about where the chat runs:

| Section | Rows (`FieldRow`) | From |
|---|---|---|
| "Model" | **Alias** `General`. **Model** `qwen3.6:35b`. **Route**: "Your desktop", "Cloud", or "Cloud, as a fallback". **Context** `12,480 tokens`. **Cost** `$0.42`, action **Spend**. | The last reply: `alias`, `model`, `routing`, `inputTokens`; the sum of `costUsd`. Before any reply: Alias only. |
| "This chat" | **Project** `Lockdown`, action **Change** (the Project layer of [U-06](#u-06-chats-list)). **Work** "Stays on your desktop", for a work chat only. | `projectTag`, `partition` |
| "Repository" with count 01 | One `ListRow`: title `snds/lockdown`, meta `main`. Under it, caption "From this chat's latest task." | The latest task's `repo` |
| "Workspace" | **Synapse**: `Attached // 6 files`, "Nothing matched", "Locked", or "Not reachable" | The latest task's `context.state`. Absent when the server has no Synapse link (`context` is null). |
| "Download sources" with count, action **Manage** | One `ListRow` per source that applies to this chat's project, plus npm: title `name`, meta the host, status the risk word of [U-23](#u-23-task-settings-and-download-sources) | `GET /api/sources`; Manage opens `/settings/tasks` |

Sections with nothing to show are left out. There is no environment picker and no on or off switch.

**Files tab.** No frame draws it. Two real kinds of file belong to a chat's tasks:

| Section | Rows | From |
|---|---|---|
| "Read by tasks" with count | Grouped under each task's title as an overline. A line of `Badge`s for the skills that matched (`skills`). One row per file: the file name in `type-code-inline`, the full path as meta (cut in the middle), status `~2k` (tokens). Foot line: "4 more didn't fit." with the paths in a tooltip (`left`). | `task.context` when `state` is `attached` |
| "Changed by tasks" with count | Grouped the same way. One row per file: path in `type-code-inline`, status **Added**, **Changed**, **Deleted** or **Renamed** with its icon. A row opens that task's diff beside the chat, at that file. | The task's proposal files, or the files in its diff |
| A task with no workspace context | One caption line under its overline: "Nothing in your workspace matched this task.", "Synapse is locked. Unlock it, then edit the task to pick again.", or "Synapse didn't answer, so this task runs without workspace context." | `context.state`: `none`, `locked`, `unreachable` |
| Empty | Overline `Files // 00`, title "No files yet.", body "Files appear when a task reads your workspace or changes a repo." No action. | |

**Rail and hidden (drawn).** Rail counts are the tab counts. The tasks item is `live` while a task of this chat runs. The panel's state (open, rail, hidden) is kept on the device and starts as the rail. When a task of this chat waits on the person and the panel is not open, a needs-you strip sits above the composer chips with **Open**, which opens the panel on Tasks.

**Resize.** The panel's inner edge is a drag handle: 320 to 560 px, 400 by default, remembered, movable with the arrow keys (N-07). This keeps today's tested behavior.

**Medium.** A right side sheet, 400 px, opened by the head's `open-panel--right` button. **Phone.** The drawn strip and sheet, with these same four tab bodies. **Book fold.** Always open in its half.

**Keyboard and screen reader.** The chips are a `tablist`; arrow keys move, and the tab body is the `tabpanel`. Only the first question on screen listens for the Y, N and number keys.

**Keeps and changes.** Keeps: this chat's tasks with answers in place, canvases and notes with their New buttons, every fact of today's details list, the context chip's content. Changes: one scrolling panel becomes four tabs; an open task or doc moves out of the panel to the beside pane.

### U-10 Beside pane and HTML artifacts

**Job.** Open one thing a chat made, next to the chat, without leaving it.

**What opens here.** A page (an HTML block from a reply), a canvas or note, a task's diff, a task.

**Entry.** An `ArtifactCard` in the message stream or the Artifacts tab. A task row in the Tasks tab. **Review** on a proposal. A file row in the Files tab.

**Desktop layout.** The drawn "Artifact open" frame. The chat list hides. The conversation keeps 600 px (400 at least). The pane takes the rest: 696 px by default, 480 at least, resizable (N-07).

| Region | Content |
|---|---|
| Head (`PageHead size="sm"`, N-08) | Overline and title by kind, below. Right: the kind's own actions, then `FloatButton` `maximize` (the pane takes the full width; it becomes `minimize`), then `close`. |
| Body | By kind, below. The body scrolls; the head stays. |

| Kind | Overline | Title | Own actions | Body |
|---|---|---|---|---|
| Page | `Artifact // page` | The page's `<title>`, or "Page" | A single-choice `FilterChipGroup` under the head: **Page**, **Code** | Page: the code's `ArtifactFrame` (a locked frame on the artifact host, in the app's theme, as tall as the page reports). Code: a `CodeBlock`. |
| Canvas or note | `Canvas // edited 14:04` | The doc's title | [U-17](#u-17-canvas-and-note-editor) | The editor |
| Diff | `Diff // 6 files // +212 −48` | The task's title | **Patch** | The review of [U-15](#u-15-task-list-and-detail-states) |
| Task | `Task // Running` (its state) | The task's title | `launch` named **Open in Tasks** | The task detail of [U-15](#u-15-task-list-and-detail-states), the same component as the Tasks section's right column |

The drawn **Share** button is left out: no link to an artifact exists.

**HTML blocks in a reply.** Today the code shows inline with a Code or Page switch. In this design the block is an `ArtifactCard` from its first line, so a long page does not push the reply's words off the screen.

1. While the reply is being written: the card's meta reads `HTML // writing` in the live tone. Opening it shows **Code** only, filling in as it arrives.
2. When the reply is complete: the meta reads `HTML // 124 lines`. Opening it shows **Page** first. Nothing runs until the person opens the card, which keeps today's rule.
3. If the server has no artifact host (`artifactOrigin()` is empty): the block stays a plain code block, as today.

**Phone.** Each kind opens as a pushed full screen, in the drawn pattern: `TopBar` with `close` and the title. A page shows the Page and Code chips under its overline and has no bottom row. A diff is `/tasks/<id>/review`. A task is `/tasks/<id>`. **Medium.** The pane takes the whole column, with `close` in its head.

**States.** The frame is loading: a `Skeleton` block. The doc or task is gone: `EmptyState` "This isn't here any more." with **Close**. Only one thing is open at a time; opening another replaces it. Changing chat closes the pane (today's rule). The address carries `?beside=`, so a reload or a rotation keeps it open.

**Keyboard and screen reader.** The pane is a `complementary` region named by its title. Escape closes it when focus is inside. Focus moves to the pane's title on open and back to the card or row on close.

**Keeps and changes.** Keeps: the locked frame and its theme, a task or doc open next to its chat. Changes: the inline Code or Page switch becomes a card and the pane; the default view after opening is Page.

### U-11 New task

**Job.** Tell an agent what to do, and where. The drawn form has Task, Workspace, Agent, Budget cap, Risk and a toggle. The server needs a repository and a chat, and has no workspace, risk or toggle. This is the drawn form with the real fields.

**Entry.** The top bar's **New task** on the Tasks tab. Create on the phone's Tasks tab. Quick create. **New task** in a chat's Tasks tab. **New task from this one** on an ended task (it fills every field from that task).

**Flow.** 1. Fill the form. 2. Press **Plan**. 3. If Chat is "New chat", the app first creates a chat named after the task (`POST /api/sessions`). 4. It creates the task (`POST /api/sessions/<id>/tasks`), which the server makes as `planned`. 5. The form closes and the task opens on its plan ([U-12](#u-12-plan-review)). Nothing runs yet.

**Desktop and medium.** The drawn 640 px dialog. Overline `New task`, then `// snds/lockdown` once Repo is valid. The title mirrors the first line of Task, as drawn; "New task" while it is empty.

| # | Field | Component | Rules |
|---|---|---|---|
| 1 | **Task** | `TextField` multiline, 3 rows, grows to 8 then scrolls | Needed. 100,000 characters at most. Placeholder "What should it do?" |
| 2 | **Chat** | `Select` | "New chat" first, then recent chats by `updatedAt`. Starts on the open chat when the form was opened from one; otherwise on "New chat". Helper: "The plan, questions and changes stay with this chat." |
| 3 | **Repo** | `TextField`, URL keyboard, no spell check | Needed. Placeholder `https://github.com/you/repo.git`. Starts with the chosen chat's latest task's repo, else the last one used on this device (`warpcore.taskRepo`). Checked when focus leaves: an https address, outside this server, with no login in it. |
| 4 | **Branch** | `TextField` | Starts as `main`. Sits beside Repo, at one third of the row. Checked when focus leaves. |
| 5 | **Alias** | Single-choice `FilterChipGroup` (drawn as Agent) | Each alias. Starts on `coding` when it exists. Helper: "Tasks never use a provider that may train on prompts." |
| 6 | **Budget cap** | `TextField`, number, leading `$`, trailing `/ 10` | Starts at the per-task cap from `GET /api/spend/caps` ($2.00 if that fails). $0 to $10, whole cents. Helper, as drawn: "Stops at the cap." |
| 7 | **Review** | A `FieldRow` with fixed text, no toggle | "You check the plan before it starts, and review the changes before anything lands." This replaces the drawn "Ask before merge" toggle, which could never be off. |

Footer: **Cancel** (secondary), **Plan** (primary, icon `list--checked`). The drawn button reads "Start task"; a task cannot start before its plan is checked, so the word changes.

The drawn Workspace and Risk fields are left out. A task takes its project from its chat.

**Phone.** The drawn full screen: `close`, "New task", primary `checkmark` named **Plan**. The same fields, stacked, in the same order. Repo and Branch are two rows.

**States.**

| State | Shows |
|---|---|
| Plan is off | Until Task and Repo are filled and every check passes |
| Sending | **Plan** shows its loading state; fields are locked |
| The server refused | A `Banner tone="critical"` above the footer with the server's sentence. Everything typed stays. |
| The form is closed with text in it | The text is kept until a task is planned or the page reloads. Reopening the form shows it. No "discard?" question. |
| The server cannot run tasks | The form still plans. The plan screen says so and holds Start. |

**Keyboard and screen reader.** Focus starts in Task. Cmd or Ctrl + Enter presses Plan. Each error is tied to its field (`aria-describedby`) and is said when it appears.

**Keeps and changes.** Keeps: instructions, repo, branch, the remembered repo, the Plan step. Adds two controls for things the API already takes and the form never sent: the alias and the cap. Changes: the form leaves the chat's panel and becomes global, so it gains the Chat field.

**Data.** `CreateTaskRequest`: `instructions`, `repo.remote`, `repo.baseRef`, `alias`, `spendCapUsd`. `policy` stays `auto` and `urgent` stays false, as today (see Q-16).

### U-12 Plan review

**Job.** Check and change the plan before anything runs. A task never starts by itself; it waits here for Start, however long.

**Entry.** Straight after Plan in [U-11](#u-11-new-task). Later: any task whose state is `planned`, from the Tasks list, the chat's Tasks tab, or Search. Address `/tasks/<id>`.

**Flow.** 1. Read the steps. 2. Edit, remove or add steps. 3. Press **Start**. If the steps changed they are saved first (`PATCH /api/tasks/<id>`), then the task starts (`POST …/start`). 4. The same screen turns into the running detail.

**Desktop.** The Tasks section's right column (534 px in the drawn frames). The same component fills the beside pane in a chat.

| Region | Component | Content |
|---|---|---|
| Head | Overline, title | `Planned // snds/lockdown // main` (`repo`). Title: `title`. |
| What was asked | `type-body` | `instructions`. Three lines, then a text button **Show all**. |
| "Plan" with count | `SectionHeader`, then an ordered list | One row per step: a `TextField` with the two-digit index in its leading slot (`01`) and a ghost icon button `close` in its trailing slot, named "Remove step 1". 500 characters a step. Remove is off when one step is left. Rows are 48 px high, 8 px apart. |
| Add | Text button, icon `add` | **Step**. Off at 30 steps. |
| "Runs with" | `SectionHeader`, then `FieldRow`s | **Alias** `Coding`. **Cap** `$2.00`. **Context**: `6 files // ~12k tokens`, action **Show**; or "No workspace context" with the reason as the value's second line. The row is absent when the server has no Synapse link. |
| Foot, pinned to the bottom of the column | Two buttons | **Start** (primary, icon `play`), **Cancel task** (secondary) |

**Context, shown.** **Show** opens what the context chip holds today. In a chat it switches the panel to Files. In the Tasks section it opens a `Popover` (a sheet on a phone) titled "Workspace context": the skills as `Badge`s, then each file with its token count, then "4 more didn't fit."

**Phone.** A pushed screen in the drawn task-detail pattern. Bottom row: neutral `close` named **Cancel task**, primary `play` named **Start**.

**States.**

| State | Shows |
|---|---|
| Every step is empty | **Start** is off. Empty steps are dropped when it is pressed. |
| The server cannot run tasks (`available` is false) | `Banner tone="info"` above the foot: "Tasks can't run on this server yet." **Start** is off. |
| Saving or starting | **Start** shows its loading state; steps are locked |
| Failed | The convention's line above the foot |
| Cancelled | The task ends as `stopped` and moves to Done. Toast "Task cancelled". No confirmation: nothing has run, and **New task from this one** brings it back. |

**Why this is not yellow.** The person made this task a moment ago, so the plan is the next step of their own action. It gets one primary button, not a needs-you block. The server also leaves planned tasks out of its needs-you count, and the count and the color should agree.

**Keyboard and screen reader.** The steps are an `ol` named "Plan"; each field is named "Step 1". Enter moves to the next step. Cmd or Ctrl + Enter presses Start. After a step is removed, focus moves to the step that took its place.

**Keeps and changes.** Keeps every control of today's plan card. Changes: a card in a narrow panel becomes a full detail screen; the context chip becomes a row.

**Data.** `TaskView`: `title`, `instructions`, `plan[]`, `repo`, `alias`, `spendCapUsd`, `context` (`state`, `skills`, `files[]`, `tokens`, `left[]`).

### U-13 Task question

**Job.** An agent stopped to ask something. Answer it fast, and see how long is left: the server answers "deny" by itself after 30 minutes.

**Entry.** The Tasks tab count. The needs-you strip of [U-04](#u-04-shell-notices): `Question // 28:14`, the task's title, action **Answer**. The task's row, which says `Needs you`.

**The block.** `AgentPrompt` in the needs-you look (N-03). It is the screen's one needs-you.

| Part | Content |
|---|---|
| Overline | `Question // denies in 28:14`. The time counts down on this device from the server's `expiresInMs`. |
| Body | `question`, with its line breaks, in `type-body`. Six lines, then it scrolls inside the block. |
| A yes-or-no question (`permission` is true) | Solid **Allow once**. Text buttons **Deny** and **Always for Lockdown** (the task's `projectTag`; "Always for this project" when there is no tag or the name is too long for the button). |
| An open question | A two-row `TextField` "Reply", solid **Reply**, text button **Deny** |
| Sending | The pressed button shows its loading state; the others are off |
| It failed | The block opens again with the convention's line |
| Time ran out | The server denies. The block goes at the next look. The activity log says "No answer in time: denied". |

**Where it sits.**

| Place | Position |
|---|---|
| Desktop, Tasks detail | The foot of the detail column, pinned, where the drawn review block sits |
| Phone, task detail | First thing under the title and summary, above Steps. Bottom row: neutral `close` named **Stop task**, and no primary button |
| Chat, context panel | Under the task's row in the Tasks tab |
| Chat, beside pane | The foot of the pane |

**Keys.** Y presses the first option and N the second, so Deny is second and one key can never allow for good. 3 presses Always. Only the first question on screen listens, and only while focus is not in a field. This is today's rule.

**Screen reader.** The block is `role="group"` named "Question from the task". The time left is said once on arrival, at 5 minutes and at 1 minute, never every second.

**Keeps and changes.** Keeps every answer, the timer, the keys, and answering from inside the chat. Changes: the look moves from a bordered card to the needs-you field.

**Data.** `TaskWaiting` of kind `question`: `question`, `permission`, `expiresInMs`. `POST /api/tasks/<id>/answer` with `once`, `always`, `deny`, or `reply` and its text.

### U-14 Holds gaming and stopping

**Job.** Say why a task is not moving, in a word and a mark, and offer the one thing the person can do about it.

| State (code) | List row | Detail | The person can |
|---|---|---|---|
| **Held by the monitor** (`waiting.kind === "monitor"`) | Status `Needs you`. Meta adds `// monitor`. | A `NeedsYou` block at the foot: overline `Monitor // BND-001 // MON-0007` (`code`, `issueId`), body `title`. Solid **Triage** (opens Claude Desktop with the prompt filled in, not sent). Text button **Go on**, only when `resumable`. | Look first, then let it go on |
| **Paused for a game** (`gaming.how === "paused"`) | Status `Paused`. Meta adds `// game`. | In the run row: a neutral `Badge` with the `game--console` icon, "Paused for a game". | Nothing. It goes on when the game ends. Stop still works. |
| **Moved for a game** (`gaming.how === "migrated"`) | Its normal status. Meta adds `// moved to strongest` (`alias`). | The same `Badge`: "Moved to strongest". | Nothing. It finishes there. |
| **Stopping** (`stopping` is true) | Status `Stopping` | The Stop button is off and reads **Stopping** until the run has ended | Wait |
| **The server cannot run tasks** (`available` is false) | | The info banner of [U-12](#u-12-plan-review) | Nothing |

- The gaming badge's accessible name is the full sentence the code has: "Paused while the desktop games. It goes on when the game ends." or "Moved from coding to strongest for a game. It finishes there."
- The activity log keeps the game's marks: "Paused for a game", "Moved for a game to strongest", "Game over: going on".
- A hold is not agent activity, so none of these use the live color.
- **Stop** has no confirmation, as today. It is a labelled button, never a full swipe, and a runaway task must be stoppable in one press.

**Phone.** The same blocks in the task detail, placed as in [U-13](#u-13-task-question). **Chat.** The monitor block can be the Tasks tab's one block.

**Keeps and changes.** Keeps every state and both monitor actions. Changes: **Triage** becomes the solid action and **Go on** the quiet one. Today it is the other way round (Q-07).

**Data.** `TaskWaiting` of kind `monitor`: `issueId`, `code`, `title`, `triage`, `resumable`. `TaskView.gaming`: `how`, `fromAlias`, `since`. `TaskView.stopping`.

### U-15 Task list and detail states

**Job.** The drawn Tasks screens, for every state the server has and with only the facts it has.

**List.**

| Part | Content |
|---|---|
| Chips | **All**, **Running**, **Waiting**, **Done**, each with its count. Waiting: `needs_you`. Running: `planned`, `queued`, `thinking`, `working`, `paused`. Done: `done`, `stopped`, `failed`. The three add up to All. (Today a paused task shows under All only.) |
| Order | Tasks that need you first, then newest `updatedAt` |
| Row | Index by position. Title: `title`. Meta: `<chat title> // Coding // 3h` (`sessionTitle`, `alias`, `updatedAt`), plus the marks of [U-14](#u-14-holds-gaming-and-stopping). Status: the state's word. A working task shows `+ Running 04:12` in the live tone and its progress (steps done of steps). |
| Page head overline | `Tasks // 03 running // 01 waiting on you`, from the same counts |

There is no `SEA-51` style ID, no workspace and no risk: the server has none.

| List state | Shows |
|---|---|
| No tasks at all | `EmptyState`: overline `Tasks // 00`, title "No tasks yet.", body "Give an agent coding work. You check the plan, then review the changes.", action **New task** |
| Waiting is empty (drawn) | As drawn. The body's last sentence uses the real count, or is left out at 0. |
| Running or Done is empty | Title "Nothing is running." or "Nothing has finished." No action. |
| Loading, failed | The conventions |
| Many | The list scrolls. The API returns every task; there are no pages. |

**Desktop detail.** The first row is selected on arrival, so the right column is never blank while the list has rows.

**Detail by state.** "Foot" is the pinned bottom of the detail column on desktop and the bottom row on a phone (neutral left, primary right).

| State | Head and body | Desktop foot | Phone bottom row |
|---|---|---|---|
| `planned` | [U-12](#u-12-plan-review) | **Start**, **Cancel task** | `close`, primary `play` |
| `queued`, `thinking`, `working` | The drawn running screen. Live row: `Running 04:12`, `$0.42 of $2.00 // step 3 of 4` (`elapsedMs`, `spentUsd`, `spendCapUsd`, `progress`). "Activity" with count: `LogRow`s from the trace. | **Stop**, **Open chat** (both secondary). No Pause. | `close` named **Stop task**; neutral `chat` named **Open chat** |
| `paused` | As running, with the game badge | The same | The same |
| `needs_you`, a proposal | As drawn | The drawn `NeedsYou`: solid **Review diff**; the text button is **Stop task** (the drawn "Pause task" does not exist) | As drawn: the primary arrow opens Review |
| `needs_you`, a question | [U-13](#u-13-task-question) | The question block | `close`, no primary |
| `needs_you`, a monitor hold | [U-14](#u-14-holds-gaming-and-stopping) | The hold block | `close`, no primary |
| `done` | Status `Done`, then `// changes applied` or `// changes rejected` (`resolution`). `outcome` as body text. A link **Pull request** or **Commit** (`resultUrl`, opens in a new tab). "Changes" with count: the file rows; a row opens its diff, read only. "Steps": `RunTrace`. | **Open chat** | Neutral `chat` |
| `stopped` | Status `Stopped`. `outcome`. "Steps". | **New task from this one** (primary), **Open chat** | Neutral `chat`, primary `renew` |
| `failed` | The drawn critical `Banner`: title "Failed", body `outcome` (the server's own line, for example that it reached its spend cap). No **Raise cap**: a cap cannot change after a task is made. "Steps". | **New task from this one** (primary), **Open chat**. These replace the drawn "Retry with $4.00 cap" and "Close task". | Neutral `chat`, primary `renew` (the drawn icon) |
| The task is gone | `EmptyState`: "That task isn't here any more." | | |

- Spend in the detail is `$0.42 of $2.00` with a 4 px segmented `Progress` that warns past 70% and turns critical past 90%, as the code's budget tone does.
- Steps for a running or ended task come from the trace: each step's title, state and time; under it its summary, the files it changed and the last line of its last command. Between steps, the marks: answers ("Allowed once", "Denied", "You: …"), "Stop asked", "Stopped", "Changes applied", "Changes rejected", notes, and the game marks.
- The drawn per-step results ("128 / 128 pass") are left out. A step says Done, shows the live mark while it runs, or says Next.

**Review** (the drawn Review diff screens), with what the server has:

| Part | Content |
|---|---|
| Summary | `6 files // +212 −48`, counted from the diff. The proposal's own `summary` as one line of body. No test counts. |
| File list | Path; **Added**, **Changed**, **Deleted** or **Renamed**. A text button **Patch** in the list's head downloads `<title>.patch`. |
| Diff | `DiffBlock` for the chosen file |
| Buttons | **Reject** (secondary). One primary, named by what Accept does (`applyAs`): **Push to main** (the task's `baseRef`), **Open pull request**, or **Accept** when the server does not say. |
| Accept is blocked (`applyBlocked` has text) | The primary is off. Above the buttons a `Banner tone="warning"` carries the server's reason. Today it is a tooltip on a disabled button, which a phone cannot show. |
| Line under the buttons | "Nothing lands from a swipe." The drawn line names main and a merge, which is only sometimes true. |
| After Accept or Reject | The screen goes back to the task, now ended |

Reject and Accept are one press each, as today. The review screen is the confirmation.

**Row swipes on a phone,** with what the server has:

| Swipe | Action | Notes |
|---|---|---|
| Left | **Stop** (neutral), on tasks that are queued, running, paused or waiting. **Cancel** on a planned task. | Never a full swipe: a stop cannot be undone. The row opens and stops. No **Pause** until the server has one. |
| Right | One action, only when the task waits: **Review** (a proposal; needs-you tone, as drawn), **Answer** (a question), **Open** (a monitor hold), **Plan** (planned; neutral) | It only opens the screen. Nothing is approved by a swipe. |
| Ended tasks | None | |

The other path for every swipe is the row's overflow menu: Open, Open chat, Stop.

**Keeps and changes.** Keeps: every state, the trace, the patch download, the result link, the blocked reason. Changes: the task detail leaves the chat's panel for the Tasks section (it can still open beside its chat, [U-10](#u-10-beside-pane-and-html-artifacts)); filters are renamed to the drawn four.

### U-16 Docs list and New doc

**Job.** Find a doc again, or start one.

**List.** The drawn list, with the groups that exist.

| Part | Content |
|---|---|
| Page head | Overline `Docs // 041` (the number of items). Title "Docs". |
| Sections | "Canvases" and "Notes", each with its count, newest edit first. These replace the drawn "Linked to tasks" and "Policies", which the server cannot tell apart. |
| Row | Title: `title`. Meta: `<chat title> // edited 3h` (`sessionTitle`, `updatedAt`). No status. |
| Desktop | The first doc is selected and shown in the reader |

Today's search field and kind filter are covered by Search (its Docs filter) and by the two sections.

| State | Shows |
|---|---|
| No docs | `EmptyState`: overline `Docs // 00`, title "No docs yet.", body "Canvases are shared with models. Notes are yours.", action **New doc** |
| Loading, failed | The conventions |

**New doc.** A doc always belongs to a chat, so the form asks which.

- Entry: the top bar's **New doc** on the Docs tab, create on the phone's Docs tab, quick create.
- Desktop and medium: `Dialog`, 480 px. Phone: `Sheet`. Title "New doc".

| Field | Component | Rules |
|---|---|---|
| **Title** | `TextField` | Optional. Placeholder "Untitled canvas" or "Untitled note", by kind. 200 characters. |
| **Kind** | Single-choice `FilterChipGroup`: **Canvas**, **Note** | One helper line that follows the choice. Canvas: "Shared work, for you and models to edit together." Note: "Yours. A model sees it only if you add it to a message." |
| **Chat** | `Select` | As in [U-11](#u-11-new-task): the open or most recent chat first; "New chat" at the top. |

Footer: **Cancel**, **Create** (primary). The new doc opens in the reader, ready to type in.

From a chat's Artifacts tab, **New canvas** and **New note** skip this form: they make the doc in that chat at once.

**Phone and medium.** The list is the tab's root. A row pushes the reader.

**Keeps and changes.** Keeps: every doc from every chat in one place, both kinds, opening one. Changes: Library becomes Docs; a doc opens in the Docs section's reader, where today it opens its chat with the panel on it (the reader's menu still has **Open chat**).

**Data.** `LibraryItem`: `id`, `sessionId`, `kind`, `title`, `sessionTitle`, `updatedAt`. `POST /api/sessions/<id>/docs` with `title` and `kind`.

### U-17 Canvas and note editor

**Job.** Read a doc and write in it, live with other devices and with models.

**Where it shows.** The Docs section's reader (drawn), and the beside pane in a chat. One component.

**Desktop layout.** The drawn reader column: text at 648 px.

| Region | Content |
|---|---|
| Overline | `Canvas // <chat title> // edited 13:40`. The drawn "Spec // SEA-51" has no data. |
| Title | `title`, as drawn |
| Under the title | Nothing. The drawn Owner, Reviewer and Status have no data. |
| Actions, right of the head (`FloatButton` M) | A comments button with the open count (canvas only, [U-18](#u-18-comments)). An overflow menu: **Rename**, **Add to message** (note only), **Open chat**, **Delete**. |
| Body | The BlockNote editor, in the new type roles (N-19). On desktop and medium it can be typed in at once; the drawn frame has no edit button there. |

**Phone.** The drawn reader: back, `edit`, overflow. It opens for reading, so scrolling never raises the keyboard. **Edit** makes it editable and the button becomes `checkmark` named **Done** (`current`, not primary). The editor's toolbar scrolls sideways above the keyboard.

**In the editor.**

| Thing | Behavior |
|---|---|
| Slash menu | Typing `/` lists the block kinds, and **Diagram** ("A flowchart or sequence, written as text"). Built from Unicron's menu parts. |
| Formatting toolbar | Shows on a selection. On a canvas it includes **Add comment**. |
| Diagram block | The drawn diagram, with `role="img"`. **Edit diagram** opens a text field "Diagram text" and **Done**. Text that cannot be drawn shows one critical line and keeps the last good drawing. |
| Other people | Their cursors show, with their name, in the primary color |

**Layers.**

| Layer | Content |
|---|---|
| Rename | The Rename layer of [U-06](#u-06-chats-list), titled "Rename canvas" or "Rename note" |
| Add to message (note) | Puts the note's text into its chat's message box, unsent. In the beside pane: toast "Added to your message. It isn't sent yet." From the Docs section: the app opens the chat with the text in the box, then the same toast. An empty note: "This note is empty." |
| Delete | Confirmation. Title "Delete this canvas?" or "Delete this note?". Body "<title> will be gone for good, on every device." **Cancel**, **Delete**. |

**States.**

| State (code) | Shows |
|---|---|
| Opening (`connecting`) | Skeleton lines |
| Connection lost (`away`) | One `type-meta` line under the head: `Reconnecting // edits sync when it's back`. Typing still works. |
| Gone (`refused`) | `EmptyState`: "This doc isn't here any more." |
| A long doc | The body scrolls; the head stays |

**Keyboard and screen reader.** The editor is named "Canvas content" or "Note content". Escape leaves the diagram text field. The overflow menu is reachable by Tab from the title.

**Keeps and changes.** Keeps: live sync, both kinds, the diagram block, add to message, delete with its question. Changes: the title is renamed through a layer, where today it is always an open field; the phone opens for reading; the sync layer itself is not touched (five canvas items wait on Yjs 14).

**Data.** `Doc`: `id`, `sessionId`, `kind`, `title`, `updatedAt`. Content moves over the sync connection only.

### U-18 Comments

**Job.** Talk about a passage of a canvas, and close the thread when it is settled. Notes have no comments.

**Flow.** 1. Select text. 2. **Add comment** in the toolbar. 3. Write, then **Comment**. 4. Others reply. 5. **Resolve**. A resolved thread can be reopened.

**Two layouts, by room.**

| Layout | When | Shape |
|---|---|---|
| Column | The editor area is 960 px or wider: the Docs section at expanded width | A 270 px column right of the text, behind a vertical rule. `SectionHeader` "Comments" with the open count. Shown or hidden by the head's comments button; remembered on the device. |
| Dock | Everywhere else: the beside pane, medium width, a phone | Under the editor, at most half its height. A 48 px bar "Comments" with the count opens and closes it (`aria-expanded`). On a phone it also has a grabber and can be dragged shut. |

**Content, the same in both.**

| View | Content |
|---|---|
| Writing a comment | The selected text as a two-line quote. `TextField` "Write a comment". **Cancel**, **Comment**. Tapping the canvas keeps the draft. |
| List | Open threads in the order they sit in the doc. Each row: the first comment, one line; the quoted text, one line, or "The text this was on is gone." Then `SectionHeader` "Resolved" with its rows. |
| One thread | A back link **All comments**. The quote. Each comment: author ("You" for the reader), date and time, text, and a ghost `trash-can` button named "Delete comment by <author>". **Resolve** or **Reopen** (secondary). A reply box "Reply" with **Reply**, absent on a resolved thread. |
| Delete a comment | Confirmation. "Delete this comment?" Body: "It will be gone for good, on every device." For the last one in a thread: "It's the last one in its thread, so the thread goes too, on every device." |
| Empty | "Select some text, then Add comment." |

Choosing a thread scrolls its text to the middle of the editor and marks it.

**Keyboard and screen reader.** Cmd or Ctrl + Enter sends a comment or reply; Enter makes a line. The region is named "Comments".

**Keeps and changes.** Keeps every action. Changes: on a wide Docs screen the comments sit beside the text they are about; today they are always under it.

**Data.** Threads live in the doc itself (`YjsThreadStore`), so they sync and save with it. Authors are stored by name.

### U-19 Search

**Job.** Find a task, a doc or a chat by its words, from anywhere.

**Entry.** Desktop: the top bar's search button, `/`, Cmd or Ctrl + K. Phone: the bottom-left button (drawn). Address `/search?q=opaque&in=all`.

**Layout.** As drawn: the field, the filter chips on desktop (**All**, **Tasks**, **Docs**, **Chats**, each with its count), then three sections with counts. This one screen replaces the chat list's search and the Library's search.

| Section | From | Row |
|---|---|---|
| Tasks | `GET /api/tasks`, filtered on this device by the words in `title` and `instructions` (no task search exists on the server) | As a task list row |
| Docs | `GET /api/docs?q=` | Title. Meta `canvas // <chat title> // edited 3h`. Detail line: `snippet`, with the matched words marked (N-10, N-15). |
| Chats | `GET /api/sessions/search?q=` | Title. Meta `3h // Lockdown`. Detail line: `snippet`, marked. A result is a chat, not one message. |

**States.**

| State | Shows |
|---|---|
| Nothing typed | The field has focus. One caption under it: "Search tasks, docs and chats." There are no recent searches, because none are stored. |
| Typing | Asks 200 ms after the last key. Punctuation alone does not search (today's rule). |
| Searching | Skeleton rows under each section header |
| Nothing found | `EmptyState`: overline `Search // 00`, title "Nothing matches.", body "Try fewer or different words." No action. |
| One search failed | That section shows the convention's line and **Try again**. The others still show. |
| A result opened | Its own screen: `/tasks/<id>`, `/docs/<id>`, `/c/<id>`. Back returns to the same results. |

**Phone.** As drawn, without filter chips. The search button is `current`. **Medium.** The desktop column.

**Keyboard and screen reader.** Arrow Down from the field moves into the results; Enter opens one. Escape clears the field, then leaves Search. The field is a `searchbox`. A live region says "4 results" when they arrive.

**Keeps and changes.** Keeps: search of chat titles and messages, and of doc titles and text, with matches marked. Adds task titles. Changes: three search places become one.

### U-20 Spend

**Job.** See what was spent today against the cap, by alias, and change the caps.

**Entry.** Desktop: the status line. Phone: the first row of Settings; the strip when spend nears the cap; the Cost row of a chat's Environments tab.

**Layout.** The drawn page, with the blocks that have data.

| Block | Content | From |
|---|---|---|
| Hero | `$3.40` as `Metric size="hero"`, then "of $10.00 today" | `todayUsd`, `capUsd` |
| Bar | Segmented `Progress` (64 segments on desktop, 32 on a phone), filled to the share spent, with a tick at 80% (N-13) | The same |
| "By alias" with count (drawn as "By agent") | `ListRow` per alias: title `General`, meta `of $10.00`, status `$2.10`. A paused alias adds `// paused` to its meta. | `aliases[]`: `alias`, `todayUsd`, `capUsd`, `state` |
| "Caps" | `FieldRow`s: **Daily cap** `$10.00`, **Per task** `$2.00`, each with **Change**. Then one caption: "Warns at 80%. Paid models wait at 100% until 00:00 UTC." | `GET /api/spend/caps` |

Left out, because the server has no such numbers: the four Metric tiles, "This month", the monthly cap, "Most expensive", and the task lists under each agent.

**States.**

| State (`spend.state`) | Shows |
|---|---|
| `ok` | The bar in the primary tone, as drawn |
| `warning` (80% and up) | The bar in the warning tone. A `Badge tone="warning"` "Near cap" beside the hero's caption. |
| `paused` (100%) | The bar in the critical tone. A `Badge tone="critical"` "Paused". One line: "Paid models wait until 00:00 UTC. Free local models still answer." |
| Loading | A skeleton hero and bar |
| Spend did not load | The convention's critical banner |
| Caps did not load | The Caps block shows one line, "Caps can't be changed right now.", and no rows |

**Change caps.** One layer for both caps. `Dialog` 480 px on desktop, `Sheet` on a phone. Title "Caps".

| Field | Rules |
|---|---|
| **Daily cap** | Number, leading `$`, trailing `/ 50`. $0 to $50, whole cents. |
| **Per task** | Number, leading `$`, trailing `/ 10`. $0 to $10, whole cents. |

Out of range: one line under the fields, "Daily $0–50, per task $0–10.", and **Save** is off. **Cancel**, **Save** (primary, on only when a value changed). Saved: the layer closes, toast "Caps saved", and the page reads spend again.

**Phone.** The drawn screen, plus the Caps block under By alias. **Medium.** The two lower blocks stack.

**Keeps and changes.** Keeps: today's figure, each alias, both caps and their limits, the warning and paused marks. Changes: Spend leaves the Settings sheet and becomes the drawn page; the caps open in a layer.

### U-21 Settings frame

**Job.** Hold the settings the app has, so each can be found by name.

The drawn Settings is one page with four groups: Agents, Budget, Review, Notifications. The app's real settings are longer and different: model providers and download sources are lists with forms. So Settings follows the shared pattern of the four apps: a section list, and one section at a time. The drawn row patterns (Section Header, Field Row with an action, Toggle Row) are what every section is made of. See Q-01.

**Sections.**

| # | Section | Address | Holds | Was drawn as |
|---|---|---|---|---|
| 01 | Models | `/settings/models` | Model providers ([U-22](#u-22-models)) | Agents |
| 02 | Budget | `/settings/budget` | **Today** `$3.40 of $10.00`, action **Spend**. **Daily cap** and **Per task**, each with **Change** (the layer of [U-20](#u-20-spend)). A fixed row, no toggle: **At the cap**, "Paid models wait until 00:00 UTC." | Budget, with a "Stop at the cap" toggle that could never be off |
| 03 | Tasks | `/settings/tasks` | The review rule and download sources ([U-23](#u-23-task-settings-and-download-sources)) | Review |
| 04 | Appearance | `/settings/appearance` | Theme ([U-24](#u-24-appearance)) | Not drawn |
| 05 | Updates | `/settings/updates` | This app and the server ([U-25](#u-25-updates)) | Not drawn |

The drawn Notifications group is left out: the app sends none.

**Desktop.** The drawn page head: overline `Settings // sean@example.com` (the signed-in email from `GET /api/me`, in place of the drawn "workspace"), title "Settings". Under it two columns split by a vertical rule:

- Left, 270 px: a `nav` of `NavItem`s with their index. The open one is `current`. Models shows the number connected as its count. Updates shows `1` when a version is on offer.
- Right, 720 px at most: the section. Its name as a `type-subtitle` heading, then `SectionHeader`s with `FieldRow`s and `ToggleRow`s.

`/settings` opens Models.

**Phone.** The drawn screen: back, "Settings". A list of `ListRow`s, each with one real fact as its status. A row pushes its screen (`TopBar`: back, the section's name).

| Row | Status |
|---|---|
| Spend (opens `/spend`) | `$3.40 of $10.00` |
| Models | `3 connected` |
| Budget | `$10.00 a day` |
| Tasks | `2 sources` |
| Appearance | `System` |
| Updates | `Up to date`, or `1.6.3 ready` |

Under the list, one `type-meta` line: `Signed in // sean@example.com`.

**Medium.** The desktop layout with a 220 px list from 840 px; under that, the phone's list.

**Rules kept from today.** The app never reloads itself for a new version while a Settings address is open, a layer is open, or a field has focus. A source waiting on Undo is removed for good when the person leaves the Tasks section.

**Keyboard and screen reader.** The section list is a `nav` named "Settings sections". Opening a section moves focus to its heading, so a screen reader starts where the eye does (today's rule for deep links).

**Keeps and changes.** Keeps every setting. Changes: a sheet becomes a page with addresses; Spend becomes its own page with a row here.

### U-22 Models

**Job.** Connect the cloud accounts that answer when the desktop cannot, and see what each one means for cost and privacy.

**Section.** Heading "Models". Caption: "When your desktop can't answer. Your messages go to that provider."

| Region | Content |
|---|---|
| `SectionHeader` "Providers" with count | One `FieldRow` per provider, in the drawn Agents pattern. Label: `label`. Value, first line: **Connected** or **Not connected**, then `Badge`s: **Free** or **Paid** (`plan`), **Rate-limited** (warning tone, `rateLimited`), **May train** (`trains`; its accessible name is "Its terms let it train on prompts. Tasks never use it."). Second line, `type-meta`: `general, coding // gpt-oss-120b`, one group per model. Action: **Manage** when connected, **Connect** when not. |
| `SectionHeader` "Removed" with count, only when something was removed | One `FieldRow` per `hidden` provider, action **Add back** |
| Under the lists | `Button secondary` **Add endpoint**. Text button **Restore defaults**. A link "How providers work" to the help page (`docs/help/providers.md`). |
| A person who is not an owner (`canEdit` is false) | Rows have no action. Caption: "Only owners can change providers." |

**Provider detail.** `Dialog` 640 px on desktop and medium; a pushed screen on a phone. Address `/settings/models/<id>`. Overline `Models // Free`. Title: the provider's name.

| State | Body | Primary |
|---|---|---|
| Not connected, with a key | **Account ID** (only when `needsAccountId`; 32 characters, digits and a to f). `SecretField` "<name> API key", with the link "Get a key from <name>" (`keysUrl`). Its models, read only. | **Connect**. While it checks: "Checking the key". A refused key stays in the box with the server's reason under it. |
| Not connected, OpenRouter (`signIn`) | One line: "You approve on OpenRouter's site and come straight back." A text button **Paste a key** shows the key field and makes Connect the primary. | **Sign in with OpenRouter** |
| Connected | `FieldRow`s: **Status** Connected, action **Disconnect**. **Key** "Saved. Never shown again.", action **Replace key** (or **Sign in again** for OpenRouter). **Plan**: a single-choice chip group **Free**, **Paid**, only when it has both; it applies at once. Then fields: **Name** (60 characters), and one field per alias, labelled with the alias, in mono, placeholder "Off". Emptying a field turns that alias off. | **Save**, on when the name or a model changed |
| Remove | A text button **Remove** in `critical-text` at the footer's left. It swaps the dialog's content for the question: "Remove Groq?", "Its key goes too. You can add it back later.", **Keep it**, **Remove** (destructive). On a phone the question is a sheet. | |

**Add endpoint.** `Dialog` 640 px; a pushed screen on a phone. Title "Add endpoint". Fields: **Name**. **Base URL** (starts as `https://`). **API key (optional)** as a `SecretField`. One field per alias, placeholder "Model ID, or empty". `ToggleRow` **May train on prompts**, on at first, with "Tasks won't use it while this is on." `ToggleRow` **Allow local network**, off at first, with "For a server on your LAN or Tailscale." Primary **Add**, on once there is a name, an http or https address, and at least one model.

**Other actions.**

| Action | Result |
|---|---|
| **Disconnect** | At once. The key is dropped; the provider stays listed. Toast "Disconnected Groq". |
| **Add back**, **Restore defaults** | At once. The list updates. |
| Coming back from OpenRouter | The address `?settings=providers&signin=connected` opens this section with the toast "OpenRouter connected." A failed one opens it with a critical `Banner`: "OpenRouter sign-in didn't finish.", action **Try again**. |

**States.** Loading: skeleton rows. Failed: the convention's banner with **Try again**.

**Phone.** The list's rows are stacked Field Rows. A detail screen's primary is the top-right `checkmark`.

**Keyboard and screen reader.** A key field never shows what was typed, and is never kept on the device. Each row's action is named with the provider: "Manage Groq".

**Keeps and changes.** Keeps every action in today's 489 lines, and who may use them. Changes: each provider's forms move from inside its card to a detail layer, so the list stays a list.

**Data.** `ProviderInfo`: `id`, `label`, `keysUrl`, `connected`, `aliases[]`, `plan`, `plans[]`, `trains`, `rateLimited`, `signIn`, `needsAccountId`, `custom`, `baseUrl`. `ProvidersResponse.hidden[]`, `canEdit`.

### U-23 Task settings and download sources

**Job.** Say what a task may do without asking: nothing lands unreviewed, and it can download only from listed places.

**Section.** Heading "Tasks".

| Region | Content |
|---|---|
| `SectionHeader` "Review" | One fixed `FieldRow`, no toggle: **Before anything lands**, "You review every task's changes." This is the drawn "Ask before merge", shown as the fact it is. The drawn "Risk 3 and up" row has no data and is left out. |
| `SectionHeader` "Download sources" with count, action **Add source** | Caption: "Where tasks can download from. Nothing else is reachable." Then one `FieldRow` per source. |

**A source row.**

| Part | Content | From |
|---|---|---|
| Label | `name` | |
| Value, first line | `url` in `type-code-inline`, cut in the middle when long | |
| Value, second line (`type-meta`) | `read only`, then `// your key` (it has a key), `// whole host` (the address has no path), `// built in` (npm), then `// all projects` or the project names | `keyHeader`, `parseSourceUrl`, `projects` |
| `Badge` | **Low risk** (neutral), **Medium risk** (warning), **Higher risk** (critical): `sourceRisk` 1, 2, 3. The word carries it; the tone only backs it up. These replace today's three colored bars. | |
| Action | **Remove**. Not on npm, which is always there. | |

**Remove.** The row leaves at once. Toast "Removed Company registry" with **Undo** for 6 seconds. The source is deleted for good when the toast leaves, or when the person leaves this section. A key can never be read back, which is why the delete waits.

**Add source.** `Dialog` 640 px; a pushed screen on a phone. Title "Add source".

| Field | Rules |
|---|---|
| **Name** | 80 characters. Placeholder "Company registry". |
| **Address** | Starts as `https://`. Checked as typed after 8 characters: an http or https address of a host outside this server, with no query and no login. |
| **Projects** | Names with commas between. Placeholder "All projects". |
| **Add a key** (text button; absent when `keysAllowed` is false) | Shows **Key header** (starts as `Authorization`) and **Key** (`SecretField`). A key needs an https address. |
| Preview | Under the fields, as soon as the address is valid: the same second line and risk `Badge` the row will have. It updates as the person types (`aria-live="polite"`). |

Primary **Add**. Errors follow the conventions.

**Phone.** Rows are stacked Field Rows. A left swipe shows **Remove** (neutral, never a full swipe).

**States.** Loading and failed: the conventions.

**Keeps and changes.** Keeps: npm always first, the risk level and what raises it, the key that goes in once, Undo. Changes: chips and bars become one meta line and one word.

**Data.** `DownloadSourceView`: `id`, `name`, `url`, `projects[]`, `keyHeader`. `SourcesResponse.keysAllowed`.

### U-24 Appearance

**Job.** Pick light or dark.

**Section.** Heading "Appearance". One `SectionHeader` "Theme", one `FieldRow`: label **Theme**, value a single-choice `FilterChipGroup`: **Light**, **Dark**, **System**.

- It applies at once and is kept on the device (`warpcore.theme`). The phone's status bar follows.
- Light is the stone ground and dark is graphite. The chips keep the ordinary words.
- The Warpcore theme itself (blue-violet and cyan) is fixed. There is nothing else to choose.

**Phone.** The same row, stacked. **Keyboard.** The chips are a radio group; arrows move the choice.

**Keeps and changes.** Keeps the three choices. Changes: a toggle group becomes chips in a Field Row.

### U-25 Updates

**Job.** Know which version is running and take a new one, for this app and, for owners, for the server.

**Section.** Heading "Updates". Built from Unicron's update rows (`UpdateStatusRow`, `AutoCheckSwitch`).

**"This app".**

| Row | Content |
|---|---|
| `UpdateStatusRow` | Label **Version**. Value: the server's version for owners (`1.6.2-main.…`), else this build's short name; "Development build" on a dev server. Action **Reload app**. When a newer build is on offer: value "New version ready", action **Reload**. |
| `ToggleRow` | **Update automatically**. "Loads a new version when you come back, unless you're typing." On unless turned off (`warpcore.autoUpdate`). |

**"Server".** Only for owners. For anyone else the API answers 404 and the block is not drawn.

| Row | Content (from `UpdateStatus`) |
|---|---|
| `UpdateStatusRow` | One line by `state`: "Not checked yet", "Checking", "Up to date", "1.6.3 available", "Updating // downloading" (the step: starting, downloading, checking images, backing up, restarting, self-test), "Restarting", or the error in `critical-text`. When checking is off: the server's reason (`off`). Action **Check for updates**. |
| Buttons, when an update is on offer and the helper is there | **Update to 1.6.3** (primary). **Reload server** (secondary, when `canReload`). |
| Blocked (`blockers` has tasks) | Both buttons are off. One line: "Waits for Migrate vault login, Add drift check" (the tasks' titles). |
| No helper, or a build that changes files outside the images (`install.kind === "command"`) | A read-only field with the command and a **Copy command** button. |
| `ToggleRow` | **Check every 6 hours** |
| "Recent" with up to 3 `LogRow`s | The version, then how it ended: nothing when it went well, "stopped at backing up: <error>", or "self-test failed"; then `backup 2026-11-09T031500Z`. |

While the server updates or restarts, the page looks again every 3 seconds, shows "Restarting", and reloads itself once the server is back on the new build.

**Phone.** The same rows, stacked. **Keyboard and screen reader.** The status line is `role="status"`.

**Keeps and changes.** Keeps every control and rule of decision D12. Changes: looks only. The one-click updates lane is still at work in these files; this brief restyles what it builds and does not change its flow.

### U-26 First run and blocked states

**Job.** Say what to do when the app cannot work yet. The code has no onboarding flow, so none is added. These are the full-area states it does have.

| State (code) | Where | `EmptyState` content | Action |
|---|---|---|---|
| No model is connected (`aliases` is empty) | The new chat screen, in place of the drawn empty state | Overline `Models // 00 connected`. Title "Connect a model." Body "Your desktop's, or a provider's. Nothing answers until one is connected." | **Connect** (opens `/settings/models`). The composer's Send is off. |
| A new chat, with models (drawn) | New chat | The drawn layout. Overline `Chat // new`. Title "What's next?" (today's words). Body "Ask anything. Tasks and docs you start here stay with this chat." The drawn body says chats attach to tasks, which is the wrong way round. The drawn `02 of 03 online` is left out. | None: the composer is the action |
| App loading (`status === "loading"`) | Whole content area | The shell and the page head show. Skeleton rows, as the drawn Loading frame. The drawn `Syncing // 3 agents` strip is left out. | |
| Signed out at the start (`status === "signed-out"`) | Whole content area. The top bar or top row shows the lockup only. | Overline `Sign-in // Cloudflare Access`. Title "Sign in to Warpcore." Body "Your drafts are kept on this device." | **Sign in** (reloads the page) |
| Nothing could load (`status === "failed"`) | The same | Overline `Connection`. Title "Can't reach Warpcore." Body "Check your connection. You may need to sign in again." | **Reload**. An app installed to a home screen has no reload button of its own. |

**Phone, medium, desktop.** The same content, centred in the content area. On short screens the body line hides and the title and action stay.

**Keeps and changes.** Keeps all five states and their actions. Changes: a line of small text becomes the Empty State component; the no-models note gains a title.

## 5. Copy

The words for every brief, in the fewest that work. Mono caps is a type style, so labels are written here in sentence case. Numbers are digits. A count in an overline has two digits (`02`); three for the big lists (`014`).

### 5.1 Words that change across the app

| Today | New | Why |
|---|---|---|
| Conversations, conversation | Chat, chat | The design's word |
| Untitled conversation | Untitled chat | |
| Library | Docs | The design's word |
| Places (the nav's name) | Sections | |
| Needs you, Running, Ended (task filters) | Waiting, Running, Done | The drawn chips |
| Accept | Push to main, Open pull request, or Accept | Says what it does |
| Alias | Alias | Kept (see Q-10) |

### 5.2 Names to keep exactly

Tests find controls by these names, and people already know them: **Message** (the box), **Send**, **Stop**, **Settings**, **Try again**, **Sign in**, **Reload**, **Undo**, **Rename**, **Project**, **Pin**, **Unpin**, **Archive**, **Unarchive**, **Delete**, **Copy message**, **Edit message**, **Triage**, **Go on**, **Plan**, **Start**, **Step 1**, **Remove step 1**, **Allow once**, **Deny**, **Reply**, **Patch**, **Reject**, **Connect**, **Disconnect**, **Replace key**, **Paste a key**, **Sign in with OpenRouter**, **Sign in again**, **Restore defaults**, **Check for updates**, **Reload app**, **Reload server**, **Copy command**, **Comment**, **Resolve**, **Reopen**, **Skip to the latest message**, **Skip to the reply being written**.

### 5.3 By brief

**U-01, U-02 Chrome**

| Where | Text |
|---|---|
| Create button | New chat · New doc · New task |
| Status line | `Spend // $3.40 of $10.00` · `Spend // paused // $10.00 of $10.00` · `Offline` |
| Button names | Search · Settings · Chats · Hide chats · Show context · Hide context |
| Tasks tab name with a count | Tasks, 2 need you |
| Quick create | New task · New chat · New doc |

**U-04 Notices**

| Notice | Meta or title | Line | Action |
|---|---|---|---|
| Sign-in expired | `Sign-in // expired` | Sign in to carry on. (Desktop body: Your draft is saved.) | Sign in |
| Task waits | `Question // 28:14` · `Review // 6 files` · `Monitor // BND-001` · `// +1` | the task's title | Answer · Review · Open |
| Offline | `Offline` | Reading only. Drafts are kept. | |
| Spend paused | `Spend // paused` | Paid models wait until 00:00 UTC | Open |
| Near the cap | `Spend // $8.20 of $10.00` | Near today's cap | Open |
| Elsewhere | `New activity` | the chat's title | Open · Not now |
| Task finished | `Finished 14:26 // $0.61` | the task's title | Open task |
| Monitor | Monitor | `02 paused // 01 flagged` | Review · Not now |
| New version | New version ready | | Reload · Not now |
| Toasts | Archived <title> · Unpinned <title> · Removed <name> · Caps saved · OpenRouter connected. · Disconnected <name> · Task cancelled · Added to your message. It isn't sent yet. | | Undo (first three) |
| Spoken | You're offline. Your draft is kept. · Back online. · Reply finished. · Copied · Your message is back in the box, to edit. | | |

**U-05 Monitor**

| Where | Text |
|---|---|
| Title, sections | Monitor · Paused · Flagged |
| Badges | Urgent · Next review |
| Buttons | Triage · "Triage, opened" (name) · Close |
| Empty | Overline `Monitor // 00` · Nothing held. |

**U-06 Chats**

| Where | Text |
|---|---|
| Head | `Chats // 014` · View options · Clear |
| Sections | Pinned · Today · Yesterday · This week · This month · Older · No project |
| Status | Needs you · Running · Failed |
| View options | Sort by: Recent, Name · Group by: Date, Project, None · Show: Everything, Personal, Work · Project: All projects · Archived only |
| Rename | Rename chat · Name · Cancel · Save |
| Project | Project · Type a new one, or leave it empty for none. |
| Delete | Delete this chat? · <title>, all its messages, and its 2 canvases and 1 note will be gone for good. Archive keeps it out of the way instead. · Cancel · Delete |
| Swipes | More · Archive · Unarchive · Pin · Unpin |
| Empty | `Chats // 00` · No chats yet. · Your chats will be listed here. |
| Filtered to nothing | Nothing here with these options. · Clear |

**U-07 Conversation**

| Where | Text |
|---|---|
| Titles | New chat · Untitled chat |
| Live meta | `General // waiting` · `// thinking` · `// writing` · `// stopping` · `// fallback` |
| End marks | `// cut off` · `// stopped` |
| Reply details | "Answered by General. Show details." (name) · Model · Route · Tokens · Cost · Primary · Fallback · Not recorded |
| No reply | Try again |
| Not found | `Chat` · This chat isn't here. · It may have been deleted on another device. · New chat |
| Loading earlier | "Loading earlier messages" (name) |

**U-08 Composer and picker**

| Where | Text |
|---|---|
| Placeholder | Ask anything |
| Chips | Auto · `Auto // Coding` · Work · `snds/lockdown // main` |
| Picker | Who answers · Auto: Coding for code, files or errors. General otherwise. · Selected · `$0.42 today` |
| Status slot | Sends when you're back online. · No models connected. · Connect |
| Send button, waiting | "Waiting to send. Cancel" (name) |

**U-09 Context panel**

| Tab | Text |
|---|---|
| Tabs | Tasks · Artifacts · Envs · Files |
| Tasks | This chat · Elsewhere · New task · Review · 6 files changed · Tasks can't run on this server yet. |
| Tasks, empty | `Tasks // 00` · No tasks in this chat. · Coding work, in a sandbox. You check the plan, then review the changes. · New task |
| Artifacts | Canvases · Notes · Pages · Diffs · New canvas · New note · Page · Untitled canvas · Untitled note |
| Artifacts, empty | `Artifacts // 00` · Nothing made yet. · Canvases, notes, pages and diffs from this chat appear here. · New canvas |
| Envs | Model · Alias · Route · Context · Cost · Spend · This chat · Project · Change · Work · Stays on your desktop · Repository · From this chat's latest task. · Workspace · Synapse · Download sources · Manage |
| Envs, values | Your desktop · Cloud · Cloud, as a fallback · `Attached // 6 files` · Nothing matched · Locked · Not reachable |
| Files | Read by tasks · Changed by tasks · Added · Changed · Deleted · Renamed · 4 more didn't fit. |
| Files, no context | Nothing in your workspace matched this task. · Synapse is locked. Unlock it, then edit the task to pick again. · Synapse didn't answer, so this task runs without workspace context. |
| Files, empty | `Files // 00` · No files yet. · Files appear when a task reads your workspace or changes a repo. |

**U-10 Beside pane**

| Where | Text |
|---|---|
| Overlines | `Artifact // page` · `Canvas // edited 14:04` · `Note // edited 13:20` · `Diff // 6 files // +212 −48` · `Task // Running` |
| Chips | Page · Code |
| Card meta | `HTML // writing` · `HTML // 124 lines` |
| Buttons | Maximize · Minimize · Close · Open in Tasks |
| Gone | This isn't here any more. · Close |

**U-11 New task**

| Where | Text |
|---|---|
| Title, overline | New task · `New task // snds/lockdown` |
| Labels | Task · Chat · Repo · Branch · Alias · Budget cap · Review |
| Placeholders | What should it do? · `https://github.com/you/repo.git` · main |
| Helpers | The plan, questions and changes stay with this chat. · Tasks never use a provider that may train on prompts. · Stops at the cap. |
| Fixed line | You check the plan before it starts, and review the changes before anything lands. |
| Select | New chat |
| Errors | Use an https address, with no login in it. · That isn't a branch name. · From $0 to $10. |
| Buttons | Cancel · Plan |

**U-12 Plan review**

| Where | Text |
|---|---|
| Overline | `Planned // snds/lockdown // main` |
| Sections | Plan · Runs with |
| Rows | Alias · Cap · Context · `6 files // ~12k tokens` · No workspace context · Show |
| Buttons | Step · Show all · Start · Cancel task |
| Popover | Workspace context |
| Toast | Task cancelled |

**U-13 Question**

| Where | Text |
|---|---|
| Overline | `Question // denies in 28:14` |
| Buttons | Allow once · Deny · Always for Lockdown · Always for this project · Reply |
| Strip | `Question // 28:14` · Answer |
| Log | Allowed once · Allowed for this project · Denied · No answer in time: denied · You: <reply> |

**U-14 Holds**

| Where | Text |
|---|---|
| Monitor block | `Monitor // BND-001 // MON-0007` · Triage · Go on |
| Game | Paused for a game · Moved to strongest |
| Row meta | `// monitor` · `// game` · `// moved to strongest` |
| Stop | Stop · Stopping |

**U-15 Tasks**

| Where | Text |
|---|---|
| Chips | All · Running · Waiting · Done |
| Status | Planned · Queued · Thinking · Working 2/5 · Paused · Needs you · Done · Stopped · Failed · Stopping |
| Head | `Tasks // 03 running // 01 waiting on you` |
| Empty | `Tasks // 00` · No tasks yet. · Give an agent coding work. You check the plan, then review the changes. · New task |
| Empty chips | Nothing waits on you. (drawn) · Nothing is running. · Nothing has finished. |
| Detail | Activity · Steps · Changes · `// changes applied` · `// changes rejected` · Pull request · Commit · Failed |
| Buttons | Stop · Stop task · Open chat · Review diff · New task from this one |
| Review | Reject · Push to main · Open pull request · Accept · Patch · Nothing lands from a swipe. |
| Swipes | Stop · Cancel · Review · Answer · Open · Plan |
| Gone | That task isn't here any more. |

**U-16, U-17, U-18 Docs**

| Where | Text |
|---|---|
| List | `Docs // 041` · Docs · Canvases · Notes |
| Empty | `Docs // 00` · No docs yet. · Canvases are shared with models. Notes are yours. · New doc |
| New doc | New doc · Title · Kind · Canvas · Note · Chat · Create · Shared work, for you and models to edit together. · Yours. A model sees it only if you add it to a message. |
| Reader | `Canvas // <chat> // edited 13:40` · Edit · Done · Rename · Add to message · Open chat · Delete |
| Diagram | Diagram · A flowchart or sequence, written as text · Edit diagram · Diagram text · Done |
| States | `Reconnecting // edits sync when it's back` · This doc isn't here any more. · This note is empty. |
| Delete | Delete this canvas? · Delete this note? · <title> will be gone for good, on every device. |
| Comments | Comments · Resolved · All comments · Write a comment · Comment · Reply · Resolve · Reopen · Select some text, then Add comment. · The text this was on is gone. |
| Delete comment | Delete this comment? · It will be gone for good, on every device. · It's the last one in its thread, so the thread goes too, on every device. |

**U-19 Search**

| Where | Text |
|---|---|
| Field | Search tasks, docs, chats (drawn) |
| Chips, sections | All · Tasks · Docs · Chats |
| Nothing typed | Search tasks, docs and chats. |
| Nothing found | `Search // 00` · Nothing matches. · Try fewer or different words. |
| Spoken | 4 results |

**U-20 Spend**

| Where | Text |
|---|---|
| Hero | `$3.40` · of $10.00 today |
| Sections | By alias · Caps |
| Rows | Daily cap · Per task · Change |
| Caption | Warns at 80%. Paid models wait at 100% until 00:00 UTC. |
| Badges | Near cap · Paused |
| Paused line | Paid models wait until 00:00 UTC. Free local models still answer. |
| Caps layer | Caps · Daily cap · Per task · Daily $0–50, per task $0–10. · Cancel · Save |
| Cannot load | Caps can't be changed right now. |

**U-21 to U-25 Settings**

| Where | Text |
|---|---|
| Sections | Models · Budget · Tasks · Appearance · Updates |
| Page head | `Settings // <email>` · Settings |
| Phone statuses | `3 connected` · `$10.00 a day` · `2 sources` · System · Up to date · `1.6.3 ready` |
| Foot | `Signed in // <email>` |
| Budget | Today · Spend · At the cap · Paid models wait until 00:00 UTC. |
| Models | When your desktop can't answer. Your messages go to that provider. · Providers · Removed · Connected · Not connected · Free · Paid · Rate-limited · May train · Manage · Add back · Add endpoint · How providers work · Only owners can change providers. |
| Provider detail | Account ID · <name> API key · Get a key from <name> · Checking the key · You approve on OpenRouter's site and come straight back. · Status · Key · Saved. Never shown again. · Plan · Name · Off · Save · Remove |
| Remove provider | Remove Groq? · Its key goes too. You can add it back later. · Keep it · Remove |
| Add endpoint | Add endpoint · Name · Base URL · API key (optional) · Model ID, or empty · May train on prompts · Tasks won't use it while this is on. · Allow local network · For a server on your LAN or Tailscale. · Add |
| OpenRouter return | OpenRouter connected. · OpenRouter sign-in didn't finish. · Try again |
| Tasks section | Review · Before anything lands · You review every task's changes. · Download sources · Where tasks can download from. Nothing else is reachable. · Add source · Remove |
| Source meta | `read only` · `your key` · `whole host` · `built in` · `all projects` |
| Risk | Low risk · Medium risk · Higher risk |
| Add source | Add source · Name · Company registry · Address · Projects · All projects · Add a key · Key header · Key · Add |
| Appearance | Theme · Light · Dark · System |
| Updates, app | This app · Version · Development build · New version ready · Update automatically · Loads a new version when you come back, unless you're typing. |
| Updates, server | Server · Not checked yet · Checking · Up to date · `1.6.3 available` · `Updating // downloading` · Restarting · Update to 1.6.3 · Waits for <task titles> · Check every 6 hours · Recent |

**U-26 Blocked states**

| State | Overline | Title | Body | Action |
|---|---|---|---|---|
| No models | `Models // 00 connected` | Connect a model. | Your desktop's, or a provider's. Nothing answers until one is connected. | Connect |
| New chat | `Chat // new` | What's next? | Ask anything. Tasks and docs you start here stay with this chat. | |
| Signed out | `Sign-in // Cloudflare Access` | Sign in to Warpcore. | Your drafts are kept on this device. | Sign in |
| Cannot load | `Connection` | Can't reach Warpcore. | Check your connection. You may need to sign in again. | Reload |

## 6. Decisions changed and questions for Sean

Each item says what it is, why it matters, and what is needed from you. Each has a proposal, so the build can go on while you are away. A "no" changes that one brief.

### 6.1 Questions

1. **Q-01. Settings becomes a list of sections.** The drawn Settings is one page with four groups. The real settings include two long lists with forms (model providers, download sources). **Why it matters:** this departs from two drawn frames. **Proposal:** five sections (Models, Budget, Tasks, Appearance, Updates), a section list beside the content on desktop, a list that pushes on a phone. The drawn rows are used inside each section ([U-21](#u-21-settings-frame)). **Alternative:** keep one long page, as drawn, with every section stacked. **Needed:** yes to sections, or the long page.
2. **Q-02. Where the chat list lives on a phone.** No phone frame shows a list of chats. The drawn Chat tab opens straight into one chat. **Proposal:** keep that, and add a Chats button at the top right that pushes the list; tapping the Chat tab twice does the same ([U-06](#u-06-chats-list)). **Alternative:** the Chat tab opens the list, and a chat is a pushed screen, like Tasks and Docs. That is more regular, and one tap further from typing. **Needed:** pick one.
3. **Q-03. One Search for everything.** Today the chat list and the Library each have a search field. **Proposal:** both go, and the Search page does it, with a Chats and a Docs filter. **Why it matters:** filtering the chat list as you type goes away. **Alternative:** keep a small filter field at the top of the chat list as well. **Needed:** yes, or keep the list's filter.
4. **Q-04. Undo moves to a toast.** The code keeps Undo in a bar inside the list, with a written reason: a toast cannot be reached while a sheet is open. The four apps now share the rule "a finished action is confirmed by a toast", and Settings is a page, so that reason no longer holds here. **Proposal:** toasts, with focus going to Undo after a keyboard action. **Alternative:** keep Undo in the list, where the row was. **Needed:** yes to toasts, or keep it in place.
5. **Q-05. A task opens beside its chat, and has a page in Tasks.** Today a task opens inside the chat's panel only. **Proposal:** the same task detail shows in two places: the Tasks section, and beside the chat when opened from the chat ([U-10](#u-10-beside-pane-and-html-artifacts)). **Alternative:** a task opened from a chat always leaves for the Tasks tab, with Open chat to come back. **Needed:** yes, or the simpler one-place version.
6. **Q-06. HTML in a reply becomes a card.** Today the code shows in the reply with a Code or Page switch, code first. **Proposal:** a card in the reply that opens the page beside the chat, page first once the reply is complete. A long page no longer pushes the reply's words away. **Why it matters:** the page now runs one click sooner. It still never runs unasked. **Needed:** yes, or keep code first.
7. **Q-07. On a monitor hold, Triage is the main button.** Today **Go on** is the solid button and **Triage** the quiet one. The monitor's point is that you look first. **Proposal:** swap them ([U-14](#u-14-holds-gaming-and-stopping)). **Needed:** yes or no.
8. **Q-08. A planned task is not shown as "needs you".** A plan waits for Start however long, but the server does not count it as waiting on you, and you made it a moment ago. **Proposal:** no yellow; one primary Start; it counts under the Running chip. **Alternative:** count planned tasks as Waiting everywhere, which needs the server's count to include them. **Needed:** yes, or ask for the server change.
9. **Q-09. The top-bar create button follows the tab.** New chat, New doc, New task; New chat on Search, Spend and Settings. This answers a question in the app spec. **Needed:** yes or no.
10. **Q-10. The word "alias".** The design says Agent with names like Claude Code. The server has aliases named general, coding and strongest, and the engine cannot be picked. **Proposal:** keep "alias" where a noun is needed, and title the picker "Who answers", as drawn. **Alternative:** rename alias to "model" across the app and the help page. **Needed:** which word.
11. **Q-11. An expired sign-in uses the yellow.** The shared rule says anything that waits on the person is needs-you. An expired sign-in blocks everything until you act. **Proposal:** the yellow strip on a phone and a yellow block on desktop ([U-04](#u-04-shell-notices)). **Alternative:** a warning banner, keeping yellow for agents only. **Needed:** yes, or the banner.
12. **Q-12. Docs open for reading on a phone, and the title is renamed in a layer.** Today a doc is always editable and its title is always an open field. **Proposal:** on a phone it opens for reading and Edit starts typing, as drawn; on desktop it is editable at once; Rename is in the doc's menu. **Needed:** yes or no.
13. **Q-13. New task and New doc ask for a chat.** The server attaches every task and doc to a chat. The global forms need one. **Proposal:** a Chat field that starts on the open chat, with "New chat" as a choice that makes a chat named after the task. **Why it matters:** starting tasks from the Tasks tab will add chats to the list. **Needed:** yes, or tell me tasks should only start from a chat.
14. **Q-14. Short screens get a side rail.** Phones in landscape and a folded Duo have too little height for a top row, a strip, a composer and a bottom row. **Proposal:** the chrome moves to the trailing edge, as the app does today ([U-03](#u-03-sizes-tablet-landscape-fold)). It needs a vertical Tab Bar in Unicron (N-04). **Alternative:** keep the bottom row and hide the top row; the message list then drops under the 200 px the tests ask for. **Needed:** yes or no.
15. **Q-15. No new "are you sure?" questions.** Stop, Reject, Accept, Disconnect and Cancel task stay one press, as today. Delete chat, delete doc, delete comment and remove provider keep their question. **Why it matters:** Reject ends a task for good, though its patch can still be downloaded. **Needed:** say if any of the five should ask first.
16. **Q-16. An "Urgent" switch on New task.** The API already takes `urgent` (move to a cloud model when a game starts, where a normal task pauses) and the form always sends false. **Proposal:** leave it out for now. **Alternative:** a Toggle Row "Urgent" with that one line. **Needed:** yes or no to adding it.
17. **Q-17. Comments beside the text on a wide screen.** Today comments always dock under the canvas, for a written reason: the canvas sat in a narrow panel. In the Docs section the reader is wide. **Proposal:** a comments column there, the dock everywhere else ([U-18](#u-18-comments)). **Needed:** yes, or dock everywhere.
18. **Q-18. The context panel starts as the rail, and always has four tabs.** Today the panel starts closed. **Proposal:** it starts as the 48 px rail with counts. All four tabs always show; one with nothing in it says so. The Tasks tab also lists other chats' running and waiting tasks under "Elsewhere", as the drawn frame does. **Needed:** yes or no.
19. **Q-19. Risk for a download source becomes a word.** Today: three colored bars. **Proposal:** a badge that says Low risk, Medium risk or Higher risk, with the reasons in one line beside it ([U-23](#u-23-task-settings-and-download-sources)). **Needed:** yes, or keep the bars as an app-level part.

### 6.2 Recorded decisions and what happens to them

| Decision | Status here |
|---|---|
| D3: Unicron only, gaps go through Unicron | Stands. Section 1 lists the gaps. |
| D8: tasks pause for a game by default; urgent ones move | Stands. Shown by [U-14](#u-14-holds-gaming-and-stopping). Q-16 asks about exposing "urgent". |
| D9: caps $0–50 a day and $0–10 a task | Stands. [U-20](#u-20-spend) uses the same limits. |
| D10: phone offline is read-only | Stands. [U-04](#u-04-shell-notices) says so in the strip. |
| D11: work chats and which models they may use | Stands. The Work chip takes cloud aliases off the picker, as the code does. The code's own words are "Stays on your desktop". |
| D12: one-click updates | Stands. [U-25](#u-25-updates) changes looks only. |
| D13: chat compactor, outcome rule, status block | Not built. Not designed here. |
| The code's rule "Undo stays in the list, never a toast" | Changed. See Q-04. |
| The code's rule "comments dock under the canvas" | Changed on wide screens only. See Q-17. |

### 6.3 Wishes: data a better design wants and the server does not have

None of these is built or faked. Each brief shows what is true today.

1. **Pause and resume a task.** The drawn swipe and buttons need `POST /api/tasks/<id>/pause` and `resume`.
2. **Which alias a chat last used,** on the session. Chat rows could then show who answered, as drawn.
3. **A short task ID,** to stand where the drawn `SEA-51` is.
4. **Artifact records:** a stored list with titles, versions and a link to share.
5. **Machines and connections** for a chat, and a way to choose where it runs.
6. **Files that belong to a chat,** and `@ a file` in the composer.
7. **Task search on the server.** Today the app filters titles itself.
8. **Spend by month, tasks run, average cost, tasks stopped at the cap.**
9. **Retry a failed task with a higher cap,** and raise a running task's cap.
10. **Reject with a note** (the drawn "Request changes").
11. **Per-step results,** such as tests passed.
12. **Tasks and docs that need no chat.**
13. **Planned tasks in the server's needs-you count,** if Q-08 goes the other way.
14. **Editing a download source.** The contract has the request shape; the API client and the app do not use it.
15. **Notifications.**

## 7. Build order

The undrawn areas join the slices of the build plan in [app-warpcore.md](app-warpcore.md#build-plan-slices). No new slice is needed. Each slice still ends with `pnpm check` green, and screenshots in graphite and stone.

| Slice | Undrawn briefs that join it | Needs from Unicron (section 1) | What makes it verifiable |
|---|---|---|---|
| 1 Shell | [U-01](#u-01-top-bar-and-status-line), [U-02](#u-02-phone-chrome-extras), [U-03](#u-03-sizes-tablet-landscape-fold), the slots of [U-04](#u-04-shell-notices) (strip, status line, banner, toasts), [U-26](#u-26-first-run-and-blocked-states). New addresses: `/chats`, `/tasks/new`, `/settings/<section>`, `?beside=`. Old ones redirect. | N-01, N-02, N-04, N-05, N-06, N-14, N-17 | `e2e/form-factors.e2e.ts` rewritten: all 15 sizes, the keyboard cases, both fold poses, nothing under the chrome. `e2e/offline.e2e.ts`, `e2e/reload-safe.e2e.ts`, `e2e/install.e2e.ts`, `e2e/keyboard.e2e.ts`. New unit test: strip priority picks one item. Shots at 390×844, 844×390, 382×580, 820×1180, 669×867 with a book fold, 1440×900. |
| 2 Chat workspace, desktop | [U-09](#u-09-context-panel-tabs), [U-10](#u-10-beside-pane-and-html-artifacts) | N-07, N-08 | `e2e/conversation-panel.e2e.ts`, `e2e/panes.e2e.ts`, `e2e/artifacts.e2e.ts` (the isolation tests must pass unchanged). New tests: each tab's empty state; a tab's count equals its rows; an HTML block is a card while it streams and opens Page when complete. Shots of each tab, filled and empty. |
| 3 Tasks | [U-11](#u-11-new-task), [U-12](#u-12-plan-review), [U-13](#u-13-task-question), [U-14](#u-14-holds-gaming-and-stopping), [U-15](#u-15-task-list-and-detail-states), [U-05](#u-05-monitor-review) | N-03, N-13, N-16 | `e2e/tasks.e2e.ts` and `tasks/tasks.test.tsx` rewritten: plans first, asks inside the task, a stop says Stopping until the run has ended, the context row. New tests: the three chips add up to All; Y and N answer only the first question; a blocked Accept shows its reason as text; New task with "New chat" makes one chat and one task. Shots of every row of the state table in U-15, phone and desktop. |
| 4 Chat screens and phone workspace | [U-06](#u-06-chats-list), [U-07](#u-07-conversation-states), [U-08](#u-08-composer-chips-and-the-model-picker) | N-09, N-11, N-12, N-15 | `e2e/list-data.e2e.ts`, `e2e/conversation.e2e.ts`, `e2e/edit-copy.e2e.ts`, `e2e/earlier.e2e.ts`, `e2e/skip-to-latest.e2e.ts`, `e2e/auto-alias.e2e.ts`, `e2e/returning.e2e.ts`, `e2e/shell-columns.e2e.ts`. Shots: a reply mid-stream, a failed reply, the picker, Chats on a phone, each layer. |
| 5 Gestures | The swipes of [U-06](#u-06-chats-list), [U-15](#u-15-task-list-and-detail-states) and [U-23](#u-23-task-settings-and-download-sources); the other paths in [U-02](#u-02-phone-chrome-extras) | None new | Pointer tests: a full swipe archives and Undo restores; Stop, Delete and Remove never run on a full swipe; a leading swipe only opens. Each swipe action is also in the row's menu and reachable by keyboard. |
| 6 Docs | [U-16](#u-16-docs-list-and-new-doc), [U-17](#u-17-canvas-and-note-editor), [U-18](#u-18-comments) | N-19, N-20 | `e2e/library.e2e.ts` (renamed for Docs), `e2e/canvas.e2e.ts`: two devices on one canvas, the diagram block, add to message, comments on both layouts and on a phone. The sync layer's files are not changed. Shots: reader, editor on a phone, comments column, comments dock. |
| 7 Search, Spend, Settings | [U-19](#u-19-search), [U-20](#u-20-spend), [U-21](#u-21-settings-frame), [U-22](#u-22-models), [U-23](#u-23-task-settings-and-download-sources), [U-24](#u-24-appearance), [U-25](#u-25-updates) | N-10, N-13, N-16 | `e2e/spend.e2e.ts`, `e2e/settings.e2e.ts`, `e2e/providers.e2e.ts` (the key is never kept on the device; OpenRouter comes back to `/settings/models`), `e2e/sources.e2e.ts`. New tests: one failed search leaves the other sections; a cap out of range is refused before it is sent; no auto-reload on a Settings address. Shots of each section, phone and desktop, and each layer. |
| 8 States and close-out | Every empty, loading and failed state not yet shot; the notices of [U-04](#u-04-shell-notices) wired to their sources; help pages in `docs/help/` for tasks, the chat workspace, download sources and updates | N-18 | `e2e/a11y.e2e.ts` on every new screen and layer. One screenshot for each row of every States table in section 4. A written check of each built screen against [rules.md](rules.md) section 12. |

**Order inside the lanes.** The app spec's three lanes still fit: lane A takes slices 3 and 5, lane B takes 2 and 4, lane C takes 6 and 7. Two cautions:

1. **Work already in flight.** The one-click updates lane owns `settings/server-updates.tsx` and `shell/new-version.tsx`. [U-25](#u-25-updates) and the new-version banner should be built by that lane or after it. The "Warpcore tasks UX" lane overlaps [U-11](#u-11-new-task) to [U-15](#u-15-task-list-and-detail-states); agree who owns `tasks/` before slice 3 starts.
2. **Unicron first.** Slices 1 and 3 need the most new Unicron parts (N-01 to N-06, N-03). If a part is late, build the slice without that part's screen and say so in the hand-off. Do not make a local copy (decision D3).

**Self-check for every screen built from these briefs:** one primary action in each layer; a selected row is `primary-soft` with the edge; the live color only on a running task, a streaming reply and an agent's name; at most one needs-you block or strip; reading text on the 4 px grid; gaps from the spacing scale, with twice the space between groups as inside them; no glass, no blur, no decorative gradient; every number and name on screen comes from a field named in its brief.
