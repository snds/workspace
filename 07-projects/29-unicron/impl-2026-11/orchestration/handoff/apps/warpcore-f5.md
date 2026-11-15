# Warpcore F5: Search, the command menu and the keys list

_By Claude Fable 5.2, finished by Claude Opus 5.5 after an account limit cut the first run off · Claude Code (cloud) · 2026-11-14. Slice F5 of the Warpcore rebuild, on Unicron 1.0.0-pre.2. For F6, F7, lanes A, B and C, the orchestrator, and Sean._

## Summary

- **Built.** One Search page for tasks, docs and chats at `/search?q=&in=`. A command menu on Cmd or Ctrl + K. A keys list on `?`. `/` goes to Search from anywhere. A Search button in the top bar, and in the phone's bottom row.
- **Removed.** The chat list's search field and the Docs search field. Their tests moved to `e2e/search.e2e.ts`.
- **Commit:** `2ef68c4` on `claude/keen-ritchie-q2hgb2` in `/home/user/warpcore`, on top of `540e77b`. **Not pushed.**
- **`pnpm check`:** exit=0 on the committed tree. Web 385, api 636 (1 skipped), contracts 55, monitor 86, sandbox 82, and 459 of 459 browser tests.
- **Pictures for Sean:** 12, desktop 1440 × 900 at twice the density, in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore/` (`drawn/` 2, `undrawn/` 10).
- **Pictures for builders:** 32 in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/f5/` (phone, desktop, medium; both grounds). The phone Search pictures stay there until F6 builds the phone chrome.

## What was built, screen by screen

### Search (`search--results`, drawn: Desktop 10 `38:3535`, Mobile 13 `37:1784`)

Files: `apps/web/src/search/` (`search-page.tsx`, `use-search.ts`, `words.ts`, `chat-actions.tsx`).

| Part | Built as |
|---|---|
| Field | `SearchField`, label "Search tasks, docs, chats", focused on arrival. Its role is `searchbox`. |
| Chips | `FilterChipGroup` named "Show": All, Tasks, Docs, Chats, each with its count once known. One scrolling line on a phone. |
| Sections | Tasks, Canvases, Notes, Chats. Each is a `SectionHeader` with its count, then F4's `TaskRow`, `DocRow` or `ChatRow`. Canvases and Notes are both under the Docs chip. |
| Tasks | `GET /api/tasks` once per visit, then matched on the device by title and instructions. Every word must start a word, as the server matches chats and docs. At 200 tasks the section ends with "Searches the newest 200 tasks." |
| Docs | `GET /api/docs?q=&kind=canvas`, then `kind=note`. The snippet is marked with `Highlight`. |
| Chats | `GET /api/sessions/search?q=`. An archived chat ends its meta line with `// archived`. The row keeps its menu: Rename, Project, Pin, Archive, Delete, with Undo for Archive and Unpin. |
| Limit | A section shows 30 rows at most. Past that its count is `30+` and it ends with "Showing the first 30. Add words to narrow it." |
| Live region | A polite status: "5 results", "1 result", "30+ results", "No results". |
| Width | Desktop: one 774 px column at the frame's left edge, as drawn. Medium: the same column, as wide as fits. Phone: the field under the top row, the chips under it. |

- **Address.** The words and the chip are in the address, written in place as you type. So a result's Back is the same results, and a reload keeps them. `in=all` is left out.
- **Timing.** It asks 200 ms after the last key. Words that arrive by the address are asked for at once. Punctuation alone asks for nothing.
- **Keys.** Arrow Down goes from the field into the results and along them. Arrow Up comes back. Enter opens a result. Escape empties the field, then leaves Search (Back; or Chat when you arrived by a link).
- **Beside the Figma frame.** Same field, chips, section headers and rows. Differences, all by the brief: no index number on the task row; Canvases and Notes in place of one Docs section; the field carries Unicron's search icon and clear button; rows are 92 px (plain meta), not 88; the phone has the chips (cross-app decisions §6).

### Search, nothing typed (`search--nothing-typed`, undrawn U-19)

The field with focus, and the four chips with no counts. Nothing else, and no request is made.

### Search, nothing found (`search--nothing-found`, undrawn U-19)

`EmptyState`: overline `Search // 00`, "Nothing matches.", "Try fewer or different words." No action. Every chip reads `00`.

### Search, one section failed (`search--section-failed`, undrawn U-19)

The failed section keeps its header and shows a compact critical `Banner`: "Chats couldn't be searched. Check your connection and try again." with **Try again**. The other sections show their rows. A chip whose count is not known shows no number, so All has none.

### Command menu (`shell--command-menu`, undrawn U-27)

File: `apps/web/src/shell/command-menu.tsx`. Cmd or Ctrl + K opens it from anywhere, and closes it.

| Group | Rows |
|---|---|
| Go to | Chat, Docs, Tasks, Search, Spend, Settings, Models, Tasks settings, Appearance, About |
| New | New chat, New doc, New task (through `openCreate`) |
| Chats | Pinned first, then the five newest. Typing looks through every loaded chat. |
| Theme | System, Stone, Graphite. They write `warpcore.theme` (system, light, dark). The one in use says "Current". |
| Help | Keyboard shortcuts |
| Search | Always last: `Search everything for "<words>"`, which opens `/search?q=`. With nothing typed it reads "Search everything for …" and opens Search. |

### Keys list (`shell--keys-list`, undrawn U-27)

File: `apps/web/src/shell/keys-list.tsx`. `?` outside a field opens it, and so does the command menu. `AdaptiveDialog`, form size, overline "Keys", title "Keyboard shortcuts". Four groups (Everywhere, Chat, Tasks, Docs) in two columns, each a `SectionHeader` over `FieldRow`s with the keys as `Kbd` in the label. It shows Ctrl on Windows and Linux and Cmd on a Mac. No primary action.

### The ways in (`apps/web/src/shell/shell.tsx`, `keys.ts`)

- **Top bar:** a `FloatButton` `search`, size M, between the create button and Settings. It is `current` on Search, and no tab is.
- **Phone:** the same button, size L, at the start of the bottom row (`AppFrameBottomRow start`), as Mobile 13 draws it. Without it a phone would have lost search when the two fields went.
- **`/`** outside a field goes to Search. Already there, it puts the caret back in the field.
- **Neither layer opens on a phone.**

## Things the next lanes should know

1. **The two layers load after the first paint, when the browser is idle.** They are not in the first load (the budget has 3.5 KB left). If the menu is still on its way when Cmd or Ctrl + K is pressed, plain keys are held until it arrives. Without that, a "y" typed for the menu could answer a task's question on the page behind.
2. **`ChatRow` has a new prop, `sayArchived`.** Only Search passes it.
3. **Search has its own copy of the chat row's actions** (`search/chat-actions.tsx`, `useChatActions`). `ConversationList` keeps its own. Lane B can make the list use the hook and delete the copy.
4. **`--c-search-column`** (774 px) is a new app knob in `app-extension.css`.
5. **Scene names changed.** `conversation-search` and `library-search` are gone, because their screens are. The new scenes are named as Sean's pictures are (`search--results`, `shell--keys-list`), so one `-g` finds them in both runs. The two shell scenes live in `scenes/search.ts`.
6. **`e2e/support/found.ts`** is a new shared stand-in for the two new test files.
7. **The Docs list keeps its kind filter.** Only its search field went. Lane C removes the filter with U-16.

## What was left out, and why

1. **The real phone chrome.** The phone Search page sits in F2's stand-in rows. F6.
2. **"Cmd Enter: Start" in the keys list.** The brief lists "Plan, or Start". Only Plan has that key today, so the list says Plan.
3. **The 200-task line when no task matches.** It shows at the foot of the Tasks section, so it shows only when a task matched.
4. **Recent searches.** None are stored, as the brief says.
5. **A picture at 844 × 390.** Not asked for in this slice.
6. **The workspace baton** is the orchestrator's.

## One thing done differently from the task text

- **The command menu is Unicron's `CommandDialog`**, form size, not `AdaptiveDialog` holding `Command`. `CommandDialog` is the part Unicron makes for this job. `AdaptiveDialog` would add a visible title, a close button and a second layer of padding around the list. It has no phone form, and none is wanted.
- **The commit's last lines name Claude Opus 5.5**, the model that finished the slice, as the run asked.

## Unicron gaps

1. **`Command` takes Ctrl + K for itself.** cmdk's vim keys (Ctrl + J, K, N, P) are on by default, so on Windows and Linux the key that opens a command menu cannot close it. Warpcore passes `vimBindings={false}`. `CommandDialog` should turn them off. Screen: the command menu.
2. **No knob for Warpcore's 774 px page column** (Desktop 10, and the list beside a task). Warpcore adds `--c-search-column`. Screen: Search.
3. **`FieldRow` cuts a short sentence in the middle.** A string value is cut as an address is ("Command…search"). The keys list wraps each value in `FieldRowValue truncate="wrap"`. A `truncate` prop on `FieldRow` would do. Screen: the keys list.
4. **A `ListRow` with a menu sets its status 12 px further in** than one without. In Search, "Needs you" on a chat does not line up with "Needs you" on a task. The same as F4's gap 4. Screen: Search.
5. **`EmptyState` is inset 16 px** from its column's edge. It lines up with the rows' text, not with the field above it. Screen: Search, nothing found.
6. Still open: F3's gaps 1 to 7 and F4's gaps 1 to 7.

## Questions for Sean

1. **Inside a doc, Cmd or Ctrl + K still makes a link**, as the editor always did. The command menu opens from everywhere else. Keep the editor's key, or give it to the menu?
2. **The keys list says "Cmd"**, the word, on a Mac. The other choice is the ⌘ sign.
3. **Docs results are two sections, Canvases and Notes**, under one Docs chip. The frame draws one Docs section.
4. **A section shows 30 rows at most**, for all four kinds. The server sends up to 30 chats and up to 100 of each kind of doc.
5. **A chip shows no number when its search failed.** The other choice is a mark that says it failed.
6. **Escape leaves Search by going back** to where you were. Arrived at by a link, it goes to Chat.
7. **Each new search shows row outlines** for a moment, in each section. The other choice is to keep the old rows until the new ones arrive.
8. **The command menu shows five recent chats** until you type.

## Tests

| File | Tests | What |
|---|---|---|
| `e2e/search.e2e.ts` (new) | 19 | The five moved ones: chat title and message text matched, marked and opened; nothing found; punctuation; doc text; notes only. New: tasks by title and instructions; an archived chat, and the row's menu; **one failed search leaves the other sections**; `30+` and the 200 line; nothing typed and the address; Arrow Down and Enter; **Escape clears, then leaves**; the top-bar button; no search field left in the chat list or Docs; a phone; axe on a laptop and a phone, both grounds, in four states. |
| `e2e/shell-keys.e2e.ts` (new) | 10 | **`/` focuses Search**; `/` and `?` are letters in a field; **Cmd or Ctrl + K opens the menu and its last row searches**; go to, new, a chat, the theme; **`?` opens the keys list**; a phone has neither; **axe on both layers**, laptop and iPad, both grounds. |
| `e2e/list-data.e2e.ts` | 3 fewer | The three search tests moved out. |
| `e2e/docs.e2e.ts` | 1 fewer | "Searches, marks, filters by kind" became "filters by kind, and has no search field". The punctuation test moved out. |
| `e2e/routes.e2e.ts` | same | `/search` now lands on itself, with its button marked. Not in this slice's list of files; it named the old hand-over. |
| Unit, new | 44 | `search/words.test.ts` (5), `search/search-page.test.tsx` (9), `shell/keys.test.tsx` (9), `shell/command-menu.test.tsx` (14), `shell/keys-list.test.tsx` (3), and in `shell/shell.test.tsx` (7 more), `chat/chat-row.test.tsx` (1 more). |

All axe checks go through `e2e/support/axe.ts`.

## Verification

All from `/home/user/warpcore`, with `WARPCORE_E2E_PORT=5991` (the artifact host on 5992). Both were free before, and are free now.

| Check | Result |
|---|---|
| `pnpm --filter @warpcore/web exec vitest run src/search src/shell` | Pass |
| The four named browser test files, plus `routes.e2e.ts` | 29 of 29, then 120 of 120 |
| `pnpm check > …/wc/f5-check.log 2>&1; echo exit=$?` | **exit=0** (try 1 of the retry loop, load 7.8). Three earlier full runs failed only in the API's migration hooks ("Hook timed out in 10000ms", `monitor`, `pause`, `work`, `sources` tests) while other agents held the machine's load at 10 to 15. Those files are untouched; the API's tests alone passed 636 of 636 then. F4 saw the same. One earlier run failed `form-factors.e2e.ts:104` (the phone's sections off-centre by the new Search button); the bottom row now keeps the create button's room at its end, and it passes. |
| `pnpm perf:bundle` (inside it) | Initial JS 352 of 354.5 KB (was 347.4). CSS 37.2 of 38.5. All JS 2231.3 of 2250.5. No budget raised. |
| Look-alike script | 0 lines (baseline 0). |
| className on a Unicron part, in the new files | None, by reading. |
| Pictures looked at | 13 of 44: the results on a desktop in both grounds beside `desktop-10-search.png`, on a phone beside `mobile-13-search.png`, and at medium width; a failed section; nothing found; nothing typed on a phone; the command menu in both grounds and at medium width; the keys list in both grounds. |
| rules.md §12, by eye | One primary per screen (the create button). No glass, no gradient. The live colour is not used. Spacing is from the scale. Not measured with the density meter. |
| Servers | Stopped. Nothing of anyone else's was touched. |

## Not verified

- **CI on GitHub.** Nothing was pushed.
- **Real devices, a real Mac keyboard and a screen reader.** "Cmd" on a Mac is checked in a unit test only.
- **Cmd or Ctrl + K inside a doc.** The shell leaves a key alone when the page has used it; a unit test covers that rule. It was not tried against the real editor.
- **The held keys on a slow connection.** A unit test covers it. No browser test slows the menu's load.
- **Short screens and a fold.** Search was drawn only at 390 × 844, 820 × 1180 and 1440 × 900.
- **The 31 pictures not opened.**
