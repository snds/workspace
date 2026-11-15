# Warpcore F3: addresses, navigation, the top bar, medium width, the sections

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice F3 of the Warpcore rebuild, on Unicron 1.0.0-pre.2. For the lanes that build on it, the orchestrator, and Sean._

## Summary

- **Built.** Every place has an address. The top bar (brief U-01) is in, from 600 px. Chat, Docs, Tasks, Spend and Settings are sections or pages under it. The medium width (600 to 1023 px) has its own layout.
- **Commit:** `ae09ea8` on `claude/keen-ritchie-q2hgb2` in `/home/user/warpcore`. **Not pushed.** `pnpm check` exit 0: 415 of 415 browser tests.
- **Three things the design draws are held back,** because Unicron 1.0's parts fail Warpcore's accessibility checks with them. They are the first three Unicron gaps below. Each is one line to turn on once Unicron is fixed.
  1. The tab numbers (`01`, `02`, `03`).
  2. The count on the Tasks tab (`02`). A needs-you square shows instead, with the count in the tab's name.
  3. The warning ink on the spend status near the cap. The warning mark shows instead, in the quiet ink.
- **No pictures for Sean.** What sits under the bar is still today's screens. 122 pictures for the builders are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/f3/`.

## Addresses

`apps/web/src/chat/route.ts` reads and writes them. `routeFor(pathname, search)` gives a `Route`; `pathFor(route)` writes it back. `sectionOf(route)` says which tab it is under.

| Address | `Route.kind` | What shows today | Tab |
|---|---|---|---|
| `/` | `home` | The newest chat. Its own address, `/c/<id>`, replaces `/` in place. With no chats, `/new`. | Chat |
| `/new` | `new` | A new chat | Chat |
| `/c/<id>` | `session` | That chat | Chat |
| `/c/<id>?beside=page:<seq>.<n>\|canvas:<id>\|note:<id>\|diff:<task>\|task:<task>` | `session` with `beside` | The chat. `beside` is read into the route and nothing draws it yet (lane B, slice B5). | Chat |
| `/chats` | `chats` | At medium width: today's chat list as a pushed screen, with the bar's Back. Anywhere else: the chat, with its list shown, at `/`. | Chat |
| `/docs` | `docs` | Today's list (was the Library) | Docs |
| `/docs/<id>?chat=<chat>` | `doc` | Hands over, in place, to `/c/<chat>` with the doc open in the panel, as today. Back returns to `/docs`. Without `?chat=` it finds the chat in the docs list. | Chat, once it has handed over |
| `/tasks` | `tasks` | Today's list | Tasks |
| `/tasks/new` | `task-new` | Hands over, in place, to the newest chat with its panel on Tasks and focus on **New task** | Chat, once it has handed over |
| `/tasks/<id>` | `task` | Today's `TaskDetail`, beside the list from 1024 px, pushed over it below | Tasks |
| `/tasks/<id>/review` | `task-review` | The same, scrolled to Changes, with focus on it | Tasks |
| `/search?q=&in=` | `search` | Hands over, in place, to where today's searches are: `/docs` when `in=docs`, else the chat list (`/chats`) | Docs or Chat |
| `/spend` | `spend` | Today's spend settings, as a page | none |
| `/settings` | `settings` | Today's Settings sections, as a page | none |
| `/settings/<models\|tasks\|appearance\|about>` | `settings` with `section` | The same page, scrolled to that section, focus on its heading | none |
| `/settings/models/<id>` | `settings` with `provider` | The models section. The provider id is read into the route and nothing uses it yet. | none |

An address it does not know is `/`, as before.

**Old addresses** (`redirectFor`, applied in place by `settleAddress()` before anything reads the address, and by `navigate`):

| Old | Now |
|---|---|
| `/library` | `/docs` |
| `?settings=providers&signin=connected\|failed` on any address | `/settings/models`, and the models section says how the sign-in went. The API still sends the browser to the old form (`apps/api/src/app.ts` line 128). |
| `?settings=spend`, `/settings/spend` | `/spend` |
| `/settings/updates` | `/settings/about` |
| `/settings/providers` | `/settings/models` |
| `openSettings("spend")` | `/spend` |
| `openSettings("providers")` | `/settings/models` |

`settings/open-settings.ts` is now only that shim. New code calls `navigate`.

## The navigation API (`apps/web/src/shell/navigation.tsx`)

| Call | What it does |
|---|---|
| `useRoute()` | The `Route` the address names. The same object until the address changes. |
| `useSection()` | `"chat"`, `"docs"`, `"tasks"`, or `null` on Search, Spend and Settings. |
| `navigate(path, { replace })` | Goes there. A push is one step for Back. `replace` is for an address that stands in for another. An old address is turned into today's first. |
| `goBack(fallback)` | A back button's press. It pops the pushed screen. Arrived at from a link, with none of this app's screens behind it, it goes to `fallback` in place instead of leaving the app. |
| `openBeside(kind, id)` | Opens a page, canvas, note, diff or task beside the chat. See the fallbacks below. Returns false when there is nowhere to go. |
| `registerBesidePane(open)` | For lane B (B5). The pane takes over `openBeside`; it answers false for what it cannot show, and the fallback runs. Returns how to remove it. |
| `useInAppLinks()` | Mounted once, in `Shell`. A plain click on any `<a href>` to this app navigates in place. So tabs and the spend status are real links: they open in a new tab with a modifier key. |
| `settleAddress()`, `signInOutcome()` | Used by `Shell` and the shim. |

- `chat/route.ts` also has the lower level: `goTo(path, "push" \| "replace")`, `onRouteChange(listener)`, `currentRoute()`, `pushedScreens()`, and the path builders (`sessionPath`, `docPath`, `taskPath`, `taskReviewPath`, `settingsPath`, and the `*_PATH` constants).
- **Never call `history.pushState` yourself.** Nothing would hear it. `goTo` tells every reader.
- **Do not change the address while a screen is being drawn** (in a `useState` starter, for example). React draws the screen again when the address moves under it, and the second draw reads a different address. This cost an hour here: the sign-in answer was read once and lost.

### `openBeside` fallbacks (until B5 registers its pane)

| Kind | Goes to |
|---|---|
| `task` | `/tasks/<id>` |
| `diff` | `/tasks/<id>/review` |
| `canvas`, `note` | `/docs/<id>?chat=<the open chat>` |
| `page` | Nowhere. It stays the block it is inside its reply. Returns false. |

Nothing calls `openBeside` yet. The chat panel's own task and canvas buttons still open inside the panel, as today.

## Place state left the chat

- `ConversationProvider` no longer has `place`, `openLibrary`, `openTasks` or `openConversations`. It listens to the address.
  - On a chat address it opens that chat. If it is already open, nothing loads again.
  - On any other address it closes the open chat, as going to Tasks or the Library did before. **This now includes Settings and Spend,** which were a sheet over the chat. A reply being written carries on at the server, and is picked up again on return. The draft is kept.
  - On `/chats` it leaves the open chat alone.
- `useAppStatus()` (in `chat/conversation-state.tsx`) gives the frame `status`, `spend`, `refreshSpend`, `signInNeeded`, `online` and `elsewhere`.
- `spend` is refreshed by each reply's cost event, when the window comes back into view, and after the caps are saved (`refreshSpend`).
- `shell/list-panel.tsx` is now `chat/panel-state.tsx`. Every field is kept. Added:
  - `ListPanel.mode` can be `"pushed"` (medium width). `ListPanel.show()` and `dismiss()`.
  - `requestDoc(chat, doc)`: asks for a doc in its chat's panel.
  - `pendingCreate`, `requestCreate(kind)`, `clearPendingCreate()`: the create button's hand-over to the panel.
  - `ChatPanelsProvider` holds the state that `Shell` held.
- `showTask` and `showDoc` are still fields, and now navigate. The three callers (the Tasks list, the Docs list, the Monitor sheet) call `navigate` themselves.

## The top bar (brief U-01)

In `shell/shell.tsx`, on Unicron's `AppFrameTopBar`.

| Part | Built as | Notes |
|---|---|---|
| Lockup | `AppLockup` | |
| Tabs | `TopTabs` named "Sections", three `TopTab` links: Chat `/`, Docs `/docs`, Tasks `/tasks` | Arrow keys, Home and End move along them (`shell/keys.ts`). Pressing Chat while on a chat does not leave it; it brings a hidden list back. |
| Tasks count | A needs-you square, name "Tasks, 2 need you" | Held back: see gap 2. |
| Spend | `StatusItem`, a link to `/spend` | `Spend // $3.40 of $10.00`. Short form `$3.40`. Critical with `Spend // paused // …` when paused. Near the cap: the `warning--alt` mark in the quiet ink (gap 3). Empty until `GET /api/spend` answers. `aria-current="page"` on `/spend`. |
| Create | `AppFrameTopBar`'s `action` | "New chat", "New doc" or "New task" by section; "New chat" on Spend and Settings. See below. |
| Settings | `FloatButton`, `current` on every settings address | Carries a square mark, name "Settings, update ready", while `useNewerBuild()` or `useServerUpdateOffer()` says so. Never primary. |

- **The create button** (`shell/create.tsx`, `useOpenCreate()`): a chat goes to `/new`. A doc or a task opens the open chat, or the newest one, with its panel on Tasks and Canvases and focus on **New task** or **New canvas**. With no chat at all it goes to `/new`. F4 replaces the inside with `NewDocLayer` and `NewTaskLayer`.
- **`useServerUpdateOffer()`** (`shell/status.tsx`) reads `GET /api/updates` once at the start and when the window comes back into view. A 404 or any failure means no offer.
- **Medium width.** The collapse is Unicron's own, and a test walks it from 1023 to 600 px: the status's words go first, then the wordmark, the button's word, the tabs' words. The spend never hides. Margins are 24 px.
- **Keys** (`shell/keys.ts`): Cmd or Ctrl + comma opens Settings. Cmd or Ctrl + backslash shows or hides the chat list; at medium width it opens `/chats`, and goes back from it.
- **Not built here, as planned:** the search button (F5), the Offline status (F7).

## Sections and sizes

| Width | Chat | Tasks | Docs, Spend, Settings |
|---|---|---|---|
| From 1280 px | List (270), conversation, panel | List, and the task beside it | One column |
| 1024 to 1279 px | The same, but an open panel hides the list, and showing the list closes the panel | The same | The same |
| 600 to 1023 px | The conversation alone in the 720 px column. Two float buttons in its head: `chat` (to `/chats`) and `open-panel--right` (the panel as a side sheet). `/chats` is a pushed screen. | The task is a pushed screen, with the bar's Back | The same |
| Under 600 px, short screens, a book-pose fold | F2's stand-in rows. The list is a sheet. | The task is pushed over the list; its own back button returns | The same. Settings starts with a **Spend** button. |

- `layout/layout.ts` now has only `listModeFor` (`pinned`, `pushed`, `sheet`) and `listFitsBesidePanel` (1280 px). `navigationFor` is gone: Unicron's frame picks the shell.
- Docs, Tasks, Spend and Settings are lazy chunks (`docs-section`, `tasks-section`, `spend-page`, `settings-page`). Chat loads with the app.
- `shell/notices.tsx` (a new file, not in the brief's list): the new-version banner and the Monitor banner are drawn once and moved into whichever section shows (`<ShellNotices />`, first in its main column). Each new section needs one `<ShellNotices />`. Without this a banner the person had put away came back at every tab.
- Moved: `library/library.tsx` to `docs/docs-list.tsx` (`DocsList`), `settings/spend-settings.tsx` and its test to `spend/`, `settings/settings-sheet.tsx` to `settings/settings-page.tsx`.

## Words changed (brief 5.1, the three in this slice)

- The nav's name: Places to **Sections**.
- The place: Conversations to **Chat**. The sheet's title on a phone: **Chats**.
- Library to **Docs**: the section, its heading, "Search docs", "Docs couldn't be loaded."
- **Left for lane B** (they are in `chat/` files it rebuilds, and eight test files outside this slice find controls by them): "New conversation", "Show conversations", "Hide conversations", "Search conversations", "Conversation panel", the list's nav name "Conversations".

## What was left out, and why

1. **Tab numbers, the Tasks count, the warning ink.** Unicron gaps 1 to 3.
2. **A task's own back button stays** inside today's `TaskDetail` (lane A's file), with its old name ("Back to the conversation's things"). At medium width the bar's Back is the one that shows; the inner one is hidden there by a selector in `tasks/tasks-section.tsx`. Lane A removes both when it rebuilds the detail.
3. **The open row in the Tasks list is not drawn selected.** It has `aria-current` and `data-open`. Today's `Item` has no selected look; lane A's `ListRow` does.
4. **`/tasks/<id>/review` is not a screen of its own.** It is the detail scrolled to Changes. `Changes` is not exported from lane A's file.
5. **`/search` has no page** (F5). **`/settings/models/<id>` has no provider page** (lane C).
6. **Settings keeps today's section names** ("Updates", "Model providers", "Download sources") and today's order. `/settings/about` lands on "Updates". Lane C renames them with `SettingsFrame`.
7. **On a phone, spend shows only near the cap or when paused** (in the top row), as the chat's head did. Otherwise Spend is reached through Settings. The strip is F6 and F7.
8. **The chat's head no longer shows the session's cost.** It is in the panel ("Cost"), as it always was.
9. **The workspace baton** is the orchestrator's.

## Unicron gaps

1. **`TopTab index` fails axe twice on every tab.** Screen: the top bar, everywhere.
   - `color-contrast`: the number is `text-text-faint` on the ground, in both grounds.
   - `label-content-name-mismatch` (WCAG 2.5.3): the link's `aria-label` is the label alone ("Chat"), and its visible text is "01 Chat". `aria-hidden` does not take text out of this rule.
   - Fix: draw the number outside the link's text (a pseudo-element reading a data attribute), or give it an ink that passes.
2. **A count mark on `TopTab` or `FloatButton` fails the same rule.** Screens: the Tasks tab; the Settings button's `01` (same as F2's gap 2).
   - The visible text becomes "Tasks02" (the spans have no space between them), which no name can hold. Even "Tasks, 02 need you" fails.
   - Fix: as above. Then Warpcore passes `{ count, tone: "needs-you", label }` and `index`.
3. **`StatusItem tone="warning"` fails contrast on stone.** `text-warning` is `--g-amber-550`, a fill colour, on `#EFF0F5`: under 4.5 to 1 at the overline size. Critical and neutral pass. Screen: the spend status near the cap. All four apps' status lines will hit it.
4. **`StatusItem` as a link cannot be marked current.** Its props land on the wrapper, so `aria-current="page"` is on a `div`, not on the link. Screen: the spend status on `/spend`. It needs a `current` prop.
5. **`StatusItem label` fails 2.5.3 by design.** `label` replaces the name, and the words stay visible. Not used here for that reason.
6. **`TopTabs` has no arrow keys.** The brief asks for them; the app adds them (`moveAlong` in `shell/keys.ts`). `rovingTarget` is not exported.
7. **Frame parts update one after another on a resize.** Each `useViewport()` caller subscribes to `resize` by itself, and the browser runs React between two listeners. So for a moment `AppFrameCompanion` has the new placement while the app still has the old width. Seen as: a rotated iPad rebuilt the conversation at the old width, then re-wrapped it and moved the reader. Worked around in `chat/chat-section.tsx` (`lg:max-w-none`). A single subscription in `useViewport` would end it.
8. Still open from F2: the icon map loads whole (gap 1 there).

## Questions for Sean

1. **Tab numbers and the Tasks count** wait on Unicron (gaps 1 and 2). Is the square with "Tasks, 2 need you" acceptable until then? The count itself is in the Tasks list's "Needs you" filter.
2. **Near the cap** the spend status shows the warning mark in the quiet ink (gap 3). The other choice is to say it in words: `Spend // near cap // $8.20 of $10.00`.
3. **Going to Settings or Spend now closes the open chat** (they are pages). A reply carries on and is picked up on return, and the draft is kept, but the chat loads again. Keeping the chat alive under every page is possible and is a bigger change to `ConversationProvider`. Wanted?
4. **The Chat tab** goes to the newest chat when you come from another section, as before. The brief says "Chat's root is the open chat". That needs the same change as question 3.
5. **`/tasks/new`, `/docs/<id>` and `/search` hand over to today's screens** and their own address is replaced. So a link to one of them works, and Back skips it. This lasts until F4 and F5.
6. **On a phone, Spend is a button at the top of Settings** until the phone chrome and strip are built. Fine for now?
7. **Two controls for one job in the chat's head at medium width** are float buttons (list, panel), as the focus frame draws. The phone and the laptop keep today's ghost buttons until lane B.

## Tests

- **New:** `e2e/routes.e2e.ts` (69 tests): every address at 1440 × 900 and 820 × 1180, the old addresses, the bare address, Back and Forward, layers add no step, the create button, the keys, the arrow keys, the full bar with axe in both grounds, and the bar's collapse from 1023 to 600 px. `src/chat/route.test.ts` (37): every address read and written back, old addresses, `goTo`.
- **Rewritten:** `src/shell/shell.test.tsx` (33), `src/layout/layout.test.ts` (26).
- **Renamed:** `e2e/library.e2e.ts` to `e2e/docs.e2e.ts`, with three new tests (`/library`, a doc's own address, Back from a doc).
- **Changed for a moved control** (names and addresses; no assertion dropped):
  - `e2e/shell-columns.e2e.ts`: tabs are links named Chat, Docs, Tasks. The list at an iPad in portrait and an open Duo is a screen at `/chats`, not a sheet: three tests per size replace one. New: the 1280 px rule.
  - `e2e/settings.e2e.ts`: a reload on Settings comes back to Settings; Back leaves it (was Escape).
  - `e2e/spend.e2e.ts`: Spend opens from the status (or, on a phone, from Settings). The saved cap is checked in the bar too.
  - `e2e/conversation.e2e.ts`: the three "near the cap" and "paused" checks read the top bar's status. "Uses Unicron's warning colours" became "uses Unicron's warning mark": it checks the mark is there and is drawn in Unicron's own ink. **Please look at this one:** the old test checked a warning fill, which the status never has.
  - `e2e/tasks.e2e.ts`: a task from the list opens at `/tasks/<id>`; Back returns to the list. The Tasks tab's name is "Tasks, 1 needs you".
  - `e2e/form-factors.e2e.ts`, `e2e/perf.e2e.ts`, `e2e/conversation-panel.e2e.ts`, `e2e/providers.e2e.ts`, `e2e/sources.e2e.ts`: names only.
  - `e2e/auto-alias.e2e.ts` (not in the brief's list): one Escape became Back, since Settings is a page.
  - `src/chat/conversation.test.tsx`: the header-spend test became two tests of `useAppStatus` (the cost event, and the refresh on return). `src/monitor/monitor-banner.test.tsx`: a paused task goes to `/tasks/<id>`.
- `shell/new-version.tsx` changed by more than the export: with Settings a page, "no reload while Settings is open" could no longer look for a dialog. It now also holds off on `/settings` and `/spend`. The test that covers it is unchanged and passes.

## Scenes (`pnpm shots`)

- Names kept, so before and after pair up. `library`, `library-empty`, `library-search` now open `/docs`.
- Settings scenes open `/settings`, `/settings/models`, `/settings/tasks`. `settings-spend` opens `/spend`.
- Task scenes open `/tasks/<id>`; `task-review` opens `/tasks/<id>/review`.
- Eight scenes now also draw at `medium` (820 × 1180): conversation, conversation-list, conversation-panel, tasks, task-running, library, settings, settings-spend.
- New scene `shell-top-bar-paused` (desktop, medium, phone; `after-merge`): spend paused, an update on offer, two tasks waiting. New fixtures: `PAUSED` in `world/spend.ts`, `UPDATE_OFFERED` in `world/settings.ts`.

## Verification

All from `/home/user/warpcore`, with `WARPCORE_E2E_PORT=5691` (the artifact host on 5692). Both ports were free before, and are free now.

| Check | Result |
|---|---|
| Commit | `ae09ea8` on `claude/keen-ritchie-q2hgb2`, on top of `6dd44f0` (the orchestrator's CI fix, which landed while this slice was being built). **Not pushed.** |
| `pnpm check > …/wc/f3-check.log 2>&1; echo exit=$?` | **exit=0**, on the tree that was committed. Web 270 unit tests, api 636 (1 skipped), contracts 55, monitor 86, sandbox 82. **415 of 415** browser tests. |
| `pnpm perf:bundle` (inside it) | Initial JS 341 of 354.5 KB (was 344), CSS 37.2 of 38.5, largest lazy chunk 438.1 of 451.5, all JS 2202.6 of 2250.5. No budget raised. Lazy chunks: `docs-section`, `tasks-section`, `spend-page`, `settings-page`. |
| `pnpm ds:ratchet` (inside it; it runs here) | No growth: 2 className overrides, 0 of everything else. |
| Look-alike script | 0 lines (baseline 0). |
| `pnpm lint:tokens` | Clean. |
| `pnpm shots --out …/shots/after/warpcore/f3` | 122 of 122, taken from the committed tree. |
| Pictures looked at | The bar beside `desktop-01-tasks-needs-you.png`, `stone-desktop-01-tasks-needs-you.png`, `cw-01-context-panel-tasks.png`, `desktop-11-spend.png` and `desktop-12-settings.png`: same lockup, tab places, spend text, create button and Settings button; Settings is `current` (inverted), not primary. Differences: no tab numbers, a square where Tasks draws `02` (gaps 1 and 2). Also opened: chat, chat list, panel, tasks, a task, review, docs, settings, spend, at desktop, medium and phone, in both grounds across them (about 20 of the 122). |
| Servers | Stopped. Nothing of anyone else's was touched. |

**`pnpm check` took eleven tries.** The machine has 4 cores and carried a load of 12 to 28 from the other apps' agents the whole time. Under that, the unit-test step timed out in files this slice does not touch (six API test files at "Hook timed out in 10000ms", and two web tests that draw 200 messages). Each of those passes alone. The passing run started when the load fell under 5. Logs of five failed tries: `…/wc/f3-check-failed-<n>.log`.

## Not verified

- **CI on GitHub.** Nothing was pushed.
- **Real devices.** No iPad, no phone, no fold, no screen reader. The medium width was checked only in a browser at 820 × 1180, 669 × 867, 951 × 585, 744 × 1133 and 884 × 1104.
- **The update mark from a newer web build** (`useNewerBuild`). The mark from a server update is tested. The newer-build path shares the same line of code and has no test of its own.
- **`useNewerBuild` now runs twice** (the banner and the bar), so the app looks at `/` twice each time. Harmless, and the settings tests pass, but one shared look would be better. `shell/new-version.tsx` was to change by its export only, so this was left.
- **About 100 of the 122 pictures** were taken without error and not opened.
- **Docker, Windows:** as in F2.
