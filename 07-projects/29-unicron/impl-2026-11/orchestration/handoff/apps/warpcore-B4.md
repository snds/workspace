# Warpcore B4: the Artifacts and Envs tabs, the phone context sheet, the context strip and the Chat sheet

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane B, slice B4, on Unicron 1.0.0-pre.2. Worktree `/home/user/wt/warpcore-chat`, branch `wt/warpcore-chat`, port 5391 (artifact host 5392). Replaces the "BLOCKED" note of 2026-11-14 at this path. For B5, B6, the integrator, and Sean._

## Summary

- **Built.** The rest of U-09 (B1 owns it): the **Artifacts** tab on `ArtifactCard`s (CW02 `45:2630`) and the **Envs** tab on `FieldRow`s (CW03 `45:3003`; M4 `47:3773` as the Envs tab of the context sheet). The phone's **context sheet** (M2 `47:3311`), the **chat context strip** (M1 `47:3223`), and U-07's phone head (**Chat menu**) and its **Chat sheet** (B2 owns U-07).
- **Commit:** `44e6686` on `wt/warpcore-chat` (on B3's `5294110`). **Not pushed.**
- **Pictures for Sean** (phone, graphite and stone, 40): see "Pictures". Desktop `chat--panel-artifacts` and `chat--panel-envs` wait for B6's list column; the context sheet on its Tasks tab is after-merge (lane A's block).

## Built, screen by screen

### Artifacts tab (`chat/context-panel/artifacts-tab.tsx`; CW02)

| Section | Cards | Card |
|---|---|---|
| **Canvases** (count, action **New canvas**) | this chat's canvases, newest edit first | icon `document`, title, `Canvas // edited 14:04` |
| **Notes** (count, action **New note**) | this chat's notes | icon `notebook`, `Note // edited 13:20` |
| **Diffs** (count; only when there are any) | tasks with a proposal or a resolution | icon `compare`, the task's title, `Diff // 06 files // +34 −3` from `GET /api/tasks/<id>/diff`, fetched when the tab shows; `Diff // …` until then; a failed read falls back to the proposal's file count |
| **Pages in view** (no count; only when there are any) | fenced `html` blocks in the loaded replies | icon `code`, the page's `<title>` or "Page", `HTML // 11 lines // 14:26` |

- **New canvas / New note** make "Untitled canvas" / "Untitled note" in this chat at once (`POST /api/sessions/<id>/docs`) and open it with `openBeside` (until B5: `/docs/<id>?chat=<chat>`). The button keeps its word with `loading`; a failure is one critical line under its section, in the server's words.
- A card is a link (a modifier press keeps the new tab); a plain press opens it beside the chat: canvas and note at `/docs/<id>?chat=`, a diff at `/tasks/<id>/review` (fallbacks until B5). A **page** card brings its reply into view (`openBeside("page")` answers false until B5).
- No version text anywhere. Loading: skeleton rows. A failed first read: `EmptyState tone="critical"` with **Try again**; a failed later read keeps the cards with one critical line and **Try again**.
- **Empty:** `Artifacts // 00`, "Nothing made yet.", "Canvases, notes, pages and diffs from this chat appear here.", **New canvas** (one action; New note stays reachable from New doc, which defaults to the open chat).
- Count (B1's rule, unchanged): canvases + notes + diffs, pages never.

### Envs tab (`chat/context-panel/envs-tab.tsx`; CW03, M4)

| Section | Rows |
|---|---|
| **Model** | **Route** first ("Your desktop", "Cloud", "Cloud, as a fallback"), **Alias**, **Model**, **Context** `3,410 tokens`, **Cost** (sum of the loaded messages' `costUsd`) with **Spend** (a link to `/spend`). Before any reply: Alias only. |
| **This chat** | **Project** (the tag, or "None") with **Change**, which opens today's Project dialog from `list-dialogs.tsx` (B6 restyles it); **Work** "Stays on your desktop" for a work chat |
| **Repository** `01` | the latest task's repository and base branch as a `ListRow`, captioned "From this chat's latest task." Left out with no task. |
| **Workspace** | **Synapse**: `Attached // 02 files`, "Nothing matched", "Locked" or "Not reachable", from the latest task's `context`. Left out when it is null. |
| **Download sources** (count, **Manage** to `/settings/tasks`) | npm registry first, then every source for all projects or this chat's project: name, host, and `riskWord(sourceRisk(...))` |

No picker, no switch, no machines or connections. Replaces B1's interim details; "The last reply left your desktop" is now the Route row (and the reply's `// cloud`, B2).

### The context sheet (`chat/context-sheet.tsx`; M2, M4)

The four tab bodies in a `Sheet`: from the bottom over the whole screen on a phone or a short screen, a right side sheet at medium width (B1's). Head: `SheetOverline` `<chat title> // context`, `SheetTitle` the tab (**Tasks**, **Artifacts**, **Environment**, **Files**); the four chips as a single-choice `FilterChipGroup` (B1 gap 5). Named by overline and title together. Full height (convention 4.0: it holds a list), where M2 and M4 draw about half: it doesn't jump between tabs.

### The chat context strip (`chat/conversation.tsx`, `ContextStrip`; M1)

`Accessory role="status"`: `Context // 01 running` in the live tone with the newest running task, else `Context // 01 tasks // 02 artifacts` (neutral) with the newest task or artifact; nothing for a chat with neither. A tap or a swipe up (Accessory's `onOpen`) opens the context sheet (on Tasks while something runs, else the last tab). It is the lowest strip: it shows only while the shell's strip doesn't (needs you, offline, spend, new activity, finished) and never with the keyboard up.

**Where:** at the top of the chat, where F7 puts the shell's strips in a chat, not in the bottom row as M1 draws. Two bars at the bottom at most (rules §12): composer + bottom row. Unicron can't keep a strip in the bottom row unscrolled (F6 gap 4).

### The phone chat head (`PhoneChatHead`; M1, U-07)

`PageHead size="xs"` with `switcher` **Chat menu** (name: "<title>, Chat menu"): overline `Chat // Work // lockdown // Coding` with `chevron--down`, then the title. Collapsed on a short screen (the small title is still the button). A new chat: overline `Chat // new`, title "New chat" (Mobile 02), and the empty state under it drops its own `Chat // new` overline on the phone so it isn't said twice. Replaces today's bar on phone, short and fold (Show chats, the title, the model chip, Show context, New conversation): each is reachable from the Chat sheet, the bottom row's create, or the strip.

### The Chat sheet (`chat/chat-sheet.tsx`; undrawn, U-07)

Full-height bottom `Sheet`: overline **Chat**, title the chat's title.
- **This chat:** **Who answers** (status `Auto // Coding`; opens B3's picker as its sheet, `WhoAnswersSheet` in `model-picker.tsx`, focus back to the head after), then **Tasks**, **Artifacts**, **Envs**, **Files** with the tabs' counts (none at 0; none for Envs), each opening the context sheet on that tab.
- **Chats:** pinned first, then the five most recently updated (never this one, never archived), as F4's `ChatRow`s (no menu here); a row switches chat and closes the sheet. **All chats** last: the list sheet where the list is a sheet (no step to go back through), `/chats` elsewhere.

## Left out, and why

1. **Desktop pictures of the two tabs** (`chat--panel-artifacts`, `chat--panel-envs`): built and taken for builders; they wait for B6's list column before Sean sees them.
2. **The context sheet on Tasks** to Sean: after-merge (lane A's `TaskNeedsYouBlock` and rows).
3. **Machines, Connections, the environment picker, versions, Share, the diagram as steps (M3)**: no data (U-09).
4. **The strip in the bottom row** (M1): Unicron gap (F6 gap 4); see "Where" above.
5. **A page opened beside the chat**: B5. Until then its card scrolls to its reply.
6. **The needs-you square on the old phone Show context button**: the shell's yellow strip already says a task waits; the Tasks row in the Chat sheet carries the count.

## Unicron gaps

1. **(F6 gap 4, again) No strip in the bottom row without the scrolled state.** Screen: chat context strip (M1).
2. **`SheetContent aria-label` loses to `SheetTitle`.** Base UI names the popup by its title, so a host can't name a sheet ("Context") while showing another title. Warpcore passes `aria-labelledby` with the overline's and title's ids. Ask: honour `aria-label`, or a `label` prop. Screens: context sheet, Chat sheet.
3. **(B1 gap 2, again) `ContextPanelTab.count` is a number only**; the Chat sheet's rows show the same counts.
4. **No `ListRow` group for "rows that open a sheet"** with a trailing chevron: the Chat sheet's tab rows show a count status and no affordance glyph. Ask: an `action="chevron"` or `trailing` slot. Screen: Chat sheet.

## Questions for Sean

1. **The context strip at the top of the chat**, not in the bottom row (two bars at most). Fine until Unicron can hold it in the row?
2. **The context sheet at full height** (convention 4.0), where M2 and M4 draw about half.
3. **Strip counts:** `03 tasks` counts all of this chat's tasks, ended ones too (what the Tasks tab lists); the Tasks chip counts only those not ended.
4. **The empty Artifacts tab offers New canvas only** (one action); New note is in New doc. Or both buttons?
5. **Project "None"** with Change, for a chat with no project.
6. **The phone head drops New chat** (it's the bottom row's create on the Chat tab) and **Show chats** (All chats in the Chat sheet).

## For the integrator and other lanes

- **Foundation-owned file, one locator forced by this slice:** `e2e/phone-chrome.e2e.ts:128`, "a running task shows in the strip…": in a chat, `strip(page)` → `strip(page).and(page.locator(":not([data-context-strip])"))`, because the chat's own context strip (top of the chat) is an `Accessory` too. The bars-at-the-bottom check after it is unchanged and passes.
- **Lane-B files outside this slice's list, changed by the phone head:** `e2e/conversation.e2e.ts` (the phone picker opens from the Chat sheet's Who answers), `e2e/list-data.e2e.ts` and `e2e/shell-columns.e2e.ts` (the phone list opens from the Chat sheet's All chats), `src/chat/model-picker.tsx` (`WhoAnswersSheet`), and `role="group"` on the Tasks and Files tabs' loading boxes (axe, aria-prohibited-attr).
- **Deleted:** `chat/context-panel/interim-tabs.tsx` (B1's stand-ins; nothing imports it). **Now unused:** lane C's `Canvases` and `OpenCanvas`' in-panel use (`canvas/canvases.tsx`), and the `docId`/`setDocId` fields of `panel-state.tsx` only it read: the integrator's to delete.
- **Scenes** (`scenes/chat.ts`), new: `chat--context-strip` (phone; drawn M1), `chat--context-sheet` (phone, after-merge; M2), `chat--context-artifacts`, `chat--context-files` (phone; M2), `chat--envs-sheet` (phone; M4), `chat--chat-sheet` (phone; U-07), `chat--panel-artifacts`, `chat--panel-envs` (desktop, medium; CW02, CW03), `chat--panel-artifacts-pages`, `chat--panel-artifacts-empty` (phone, desktop, medium; U-09). `contextOn` and `chatList` reach the panel and the list through the Chat sheet on a phone. No world change: docs, diffs and sources were already in the stand-in.

## Tests

- **Unit:** `context-panel/state.test.ts` +4 (diff size, pages in loaded replies, sources for a chat, the strip's facts); `chat-sheet.test.ts` (new: pinned first, five recent, not this one, not archived).
- **`e2e/conversation-panel.e2e.ts`:** the Artifacts and Envs empty states (Envs: Model, This chat and npm, no Repository or Workspace); counts with pages not counted, the Diffs' metas, the page listed with no version text; Envs: Route first, model, tokens, Spend link, project, repository and caption, Synapse, sources filtered by project with risk words, no machines, a second chat, Manage; Change opens the Project dialog and saves; New canvas and New note make "Untitled …" in this chat and open the doc, then counted; each card opens its doc, review or reply; a note's Add to message from its address; on a phone: the head is the Chat menu (overline, name, rows, counts, picker, other chats, All chats); the Chat sheet reaches all four tabs while the shell's needs-you strip shows (and the context strip stands down); the strip says what runs, stands at the top, opens the sheet on Tasks; the neutral strip, and none for an empty chat; axe on the context sheet's four tabs, the Chat sheet and the strip in both grounds.

## Pictures

- **Sean** (`SHOTS_SEAN_OUT=/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore pnpm shots --sean --sizes phone -g '<the verify's pattern>'`): 40 pictures, phone, graphite and stone, in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore/`.
  - drawn/: `chat--context-strip` (M1), `chat--context-artifacts`, `chat--context-files` (M2), `chat--envs-sheet` (M4), `chat--conversation` (Mobile 01), `chat--new`, `chat--new-typing` (Mobile 02), `chat--model-picker` (Mobile 03).
  - undrawn/: `chat--chat-sheet` (U-07), `chat--reply-writing`, `chat--reply-failed`, `chat--not-found`, `chat--earlier`, `chat--markdown` (B2's), `chat--new-work`, `chat--new-trigger`, `chat--model-picker-new`, `chat--composer-waiting`, `chat--no-model`, `chat--no-model-viewer` (B3's).
  - Not sent: `chat--context-sheet` (Tasks tab, after-merge); desktop `chat--panel-artifacts`, `chat--panel-envs` (B6). Note: `drawn/chat--phone-composer*` in that folder are not this lane's (an earlier run); left alone.
- **Builders:** 186 at phone, desktop and medium in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/b4/` (`-g 'chat--|conversation|alias-picker|new-conversation'`).
- **Looked at:** `chat--context-strip` beside `cw-mobile-01-chat-context-strip.png`: overline `CHAT // LOCKDOWN // CODING` with the chevron and the title, the live `CONTEXT // 01 RUNNING` strip (top, not in the row), composer and full tab bar at the foot. `chat--context-artifacts` beside `cw-mobile-02-context-sheet.png`: `OPAQUE LOGIN // CONTEXT`, title, close, the four chips with counts, cards with tiles and arrows; differences: full height, sections by kind, no versions. `chat--envs-sheet` beside `cw-mobile-04-environment-sheet.png`: header and close at the drawn places, FieldRows in place of Machines / Connections. `chat--panel-artifacts` desktop graphite beside `cw-02-context-panel-artifacts.png`: chips at the drawn place, cards 400 wide with the same tile, title, meta and arrow; differences: Canvases / Notes / Diffs in place of "This chat" / "Task SEA-51", B6's list column, the shell's needs-you block. `chat--new` (2×) beside `mobile-02-chat-new.png`: `CHAT // NEW` and "New chat", then the empty state's title, body and chips. `alias-picker` phone beside `mobile-03-chat-agent-sheet.png`, now opened from the Chat sheet.
- **rules.md §12 by eye:** two bars at the bottom at most (composer, bottom row; the strip stands at the top, and tested); one primary per screen (Send, or create in the row) and none in the sheets; live ink only on the running strip, running rows and reply metas; one yellow shape (the shell's strip, which hides the context strip); no glass, gradient or blur; spacing on the scale (16 between sections in a sheet, 8 between cards, the strip 8 above the head).

## Verification

All from `/home/user/wt/warpcore-chat`, `WARPCORE_E2E_PORT=5391` (artifact host 5392). No `ss` here: `/proc/net/tcp` showed neither port listening before or after; every server was Playwright's own and stopped with its run. Logs in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/wc/b4-*`. Machine load 18 to 24.

| Check | Result |
|---|---|
| `vitest run src/chat` | 157 of 157 (11 files) |
| `e2e/conversation-panel.e2e.ts` | 54 of 54 |
| Related browser files (routes, form-factors, conversation, auto-alias, list-data, shell-columns, phone-chat-frame, reload-safe, phone-chrome, notices, keyboard, offline, returning, edit-copy, earlier, skip-to-latest, panes, artifacts, a11y) | all pass; last run after the final edit: 324 of 324 (`b4-e2e4.log`) |
| `pnpm check > wc/b4-check.log; echo exit=$?` | **exit=1**, only the API hook timeouts B1 to B3 also saw (monitor, pause, sources, gaming, tasks: "Hook timed out in 10000ms" in a migration `beforeAll`; files this slice doesn't touch) |
| Steps one by one (`b4-steps.log`) | API tests `--no-file-parallelism` 0 (all pass), web unit 450/450, contracts, monitor, sandbox, manifest, build, perf:bundle, ds:ratchet: all 0. a11y: 568 of 569; the one is `perf.e2e.ts` mid-range phone (lcpMs 4720/4340, readyMs 5434/4650 at load 24), which then **passed alone** on the same build |
| perf:bundle | initial JS 344.2 of 367.5 (B3: 341.8; the Chat sheet loads on first open), CSS 37.2 of 38.5, largest lazy 438.1, total 2278.7 of 2319.5. No budget raised |
| Look-alike script | 0 lines (baseline 0) |
| className on a Unicron part | none added, by reading (plain wrappers only); ds:ratchet passed, `.dsa` counts unchanged |
| Token lint | clean |
| Pictures | builders 186 of 186 (two phone `alias-picker` failures fixed by reaching the picker through the Chat sheet, then 2 of 2); Sean 40 of 40 |

## Not verified

- CI on GitHub (nothing pushed); `perf.e2e.ts` and the API suites in one parallel run on an idle machine.
- Real phones and screen readers (Chromium touch emulation only); the swipe up on the strip (Accessory's own gesture, not tested here).
- The integrator's run with lane A's and C's real seams (the context sheet's Tasks tab, the doc reader the cards open).
- A full `pnpm check` after the amend (new chat's overline, the phone `alias-picker` scene): typecheck, token lint, the chat unit tests and the 324 related browser tests ran on it.
