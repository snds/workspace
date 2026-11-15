# Warpcore B5: the pane beside the chat, and HTML blocks as Artifact Cards

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane B, slice B5, on Unicron 1.0.0-pre.2. Worktree `/home/user/wt/warpcore-chat`, branch `wt/warpcore-chat`, port 5391 (artifact host 5392). Replaces the "BLOCKED" note of 2026-11-14 at this path. For B6, the integrator and Sean._

## Summary

- **Built.** U-10 in full: the pane beside the chat for a **page**, a **canvas** or **note**, a **diff** and a **task**. It registers with F3's `openBeside`, so the fallbacks used since B1 stop on desktop and at medium width. Chat workspace 06 (`45:4070`) and M3 (`47:3541`, for an HTML page).
- **HTML blocks in replies** are now `ArtifactCard`s from their first line: `HTML // writing` (`state="writing"`, C14) while the reply streams, then `HTML // 12 lines`.
- **Commit:** `3ab53ae` on `wt/warpcore-chat`, on top of B4's `44e6686`. **Not pushed.**
- **Pictures for Sean** (phone, graphite and stone): `drawn/chat--artifact-full-screen`, `undrawn/chat--html-card-writing` and `undrawn/chat--html-card`. B6 sends desktop `chat--beside-page`, `chat--beside-maximized` and `chat--beside-gone`. `chat--beside-task`, `chat--beside-diff` and `chat--beside-canvas` are marked after-merge.

## Built, screen by screen

### The address and the state (`chat/beside.ts`, new; `panel-state.tsx`)
- The pane's address is its only state: `/c/<id>?beside=page:<seq>.<n>|canvas:<id>|note:<id>|diff:<task>|task:<task>`, using F3's `route.ts` (not edited). A reload or a rotation keeps the pane. Changing chat drops it.
- `ChatPanelsProvider` registers with `registerBesidePane`:
  - **Desktop, medium and fold:** every kind opens beside the chat. Opening when nothing is open pushes one history step. Opening another while one is open replaces it, so only one thing is open at a time.
  - **Phone (compact or short):** a page opens as a pushed screen of the chat. Canvas, note, diff and task answer false, so they fall back to their own addresses: `/docs/<id>?chat=`, `/tasks/<id>/review` and `/tasks/<id>`, as the brief says.
- **Close** steps back over the history entry when the app pushed it; otherwise it replaces the address with the chat's.
- **Focus on close** goes back to the card or row that opened the pane. It first looks for it in the context panel or as a reply card, and waits up to 1.5 s for that part to be drawn again. Only then does it try other places, and finally the message box. A pointer press meanwhile cancels this.
- **Focus on open** goes to the pane's title, but only when the pane was opened from inside the app. Arriving by the address leaves focus where the page starts.
- A page's `n` counts from 1, as the brief says. B4's `pagesIn` counted from 0. It now counts from 1 and shares one parser (`artifacts/html-blocks.ts`) with the cards; `state.test.ts` was updated.

### Desktop, chat workspace 06 (`context-panel/workspace.tsx`)
- While the pane is open, the chat list, the context panel and its rail all hide. The head's Show chats and Show context hide too. Bringing the list back (Cmd or Ctrl + backslash) closes the pane.
- The layout is `ResizablePanes`:
  - **Conversation:** at least 400 px, plus the 24 px before the rule.
  - **Pane:** 696 px by default and at least 480 px, plus the 24 px after the rule.
  - **Handle:** "Resize the pane", with a grip. The width is remembered under `warpcore.beside`.
  - At 1440 px wide the split falls at x 672, as drawn.
- **Maximize** gives the pane the full width; the button then becomes Minimize (`aria-pressed`).
- When the pane closes, the panel reads its docs and this chat's tasks again, so a doc or task made in the pane shows at once.

### The pane (`chat/beside-pane.tsx`, new, loaded lazily)
- It is a `complementary` region named by its title.
- **Head:** `PageHead size="xs"` (see question 1), then the kind's own actions, then `FloatButton` maximize or minimize, then close. The head stays put and the body scrolls.
- **Escape** closes the pane while focus is inside it. A dialog the pane opened (in a portal) keeps its own Escape.

| Kind | Overline | Title | Own action | Body |
|---|---|---|---|---|
| Page | `Artifact // page` (`// writing` while written) | the page's `<title>`, or "Page" | `FilterChipGroup` **Page** / **Code** under the head | `ArtifactFrame fill` (new prop: as tall as the page reports, no cap), with a `Skeleton` block until the page has said its height; or `CodeBlock` labelled `12 lines` |
| Canvas, note | `Canvas // edited 14:04` | the doc's title | none (U-17's are in the reader) | lane C's `DocReader layout="beside"` |
| Diff | `Diff // 06 files // +34 −3` | the task's title | **Patch** (downloads the `.patch`) | lane A's `TaskReview layout="beside"` |
| Task | `Task // Running` (`Done`, `Needs you`…) | the task's title | `launch` **Open in Tasks** | lane A's `TaskDetail layout="beside"` |

- **A page still being written:** Code only. Page is disabled but stays focusable, with the reason under it: "The page runs once the reply is written." The code fills in as the text arrives.
- **A finished page** opens on Page first (question 9).
- **No artifact host:** the stream keeps the plain code block, and the pane shows Code only.
- **A page whose reply isn't loaded** is fetched alone: `GET /api/sessions/<id>/messages?after=<seq−1>&limit=1` (`api.messageAt`; no new endpoint).
- **A reply being written** gets the address `writingSeq` = the newest seq + 1. That is where the server keeps it.
- **States:**
  - Loading: a `Skeleton` block.
  - Gone (404, or no such block): the head's title is the kind's word, then `EmptyState` "This isn't here any more." with **Close**.
  - A failed read: `EmptyState tone="critical"` with **Try again**.
- **Medium** (820): the pane takes the whole column, with only close in its head.
- **Phone** (M3): a pushed screen with F6's `DetailChrome`. `TopBar` has close at the start and the title in the centre. Under it come the overline and the Page/Code chips. There is no bottom row, and the tab rows step aside.

### HTML blocks in replies (`artifacts/html-block.tsx`, `streaming-text.tsx`, `message-bubble.tsx`)
- A rehype step numbers each `pre > code.language-html` (`dataHtml`, from 1).
- `ReplyBlocks` context passes each card the reply's `seq` and whether it is being written. `LiveChatMessage` takes a new `writingSeq` prop.
- The card is a link to its address: a modifier press opens a new tab, and a plain press calls `openBeside("page", "<seq>.<n>")`. Its wrapper carries `data-opens="page:<seq>.<n>"`.
- The open card says so with `aria-current`, not `selected`. See Unicron gap 1.

## Left out, and why
1. **Share** (CW06, M3): no link to an artifact exists (brief).
2. **The diagram as steps** (M3's five List Rows) and `v1 of 1`: no structured diagram and no versions. A page shows as the page.
3. **M3's bottom row** (maximize and `launch`): the brief says a page has no bottom row on a phone.
4. **The task's needs-you block under the head:** lane A's `TaskDetail layout="beside"` draws its own head and block, and only lane A can change that. See "For the integrator".
5. **`selected` on the open card:** see Unicron gap 1.

## Unicron gaps
1. **`ArtifactCard selected`: the meta fails 4.5:1 on stone.** axe flagged `color-contrast: .type-meta` on the stone `primary-soft` fill. Ask: `label` ink for the meta when selected. Screen: an HTML card in a reply while its page is open beside the chat.
2. **`PageHead` has no way to focus its title.** It renders an `h1` with no ref and no tabIndex. The pane sets `tabIndex=-1` on it from the DOM to move focus there on open (U-10). Ask: a `titleRef`, or `focusTitle`. Screen: the beside pane, and any detail head that takes focus on open.
3. **`--c-app-frame-beside` and `--c-app-frame-beside-min` can't be read.** `app-extension.css` (lane C's file) re-maps them to 25/20 rem as a stand-in for the old panel. So the pane uses Unicron's defaults (43.5 and 30 rem) as constants in `workspace.tsx`. Ask, for the integrator and lane C: drop the stand-in, then read the knobs.
4. **(B1 gap again) `Skeleton` default has no size without `className`.** A block skeleton needs a plain grid wrapper. Ask: `size` or `height` props.

## Questions for Sean
1. **The pane's title at 24 px** (`PageHead size="xs"`, matching CW06 and the chat's head beside it), where the brief says `size="sm"` (32).
2. **Maximize hides the conversation completely** (no composer) until Minimize. Or keep a narrow conversation?
3. **On a phone a canvas or note opens at `/docs/<id>?chat=`** (lane C's reader screen), not as the chat's own pushed screen. Is that fine?
4. **Bringing the list back closes the pane** (expanded). Or should the list squeeze the conversation?
5. **The docs address question** stands: allow a one-doc read, or keep `?chat=`?

## For the integrator and other lanes
- **Foundation-owned file, one locator, forced by this slice:** `e2e/routes.e2e.ts:148`, the `/c/<id>?beside=task:` place. At medium width the pane has the whole column, so its `there` checks the pane (`complementary "Say hello"`) instead of the conversation's text. Desktop and phone are unchanged.
- **Double heads after merge:** the pane draws the head the brief asks for. Lane A's `TaskDetail` and `TaskReview` and lane C's `DocReader` in `layout="beside"` also draw their own: the interim versions here show a back arrow and the title, and lane A1 and lane C1 build a `PageHead` beside. When they merge, `layout="beside"` should drop the seam's head (overline, title, back) and keep its body and actions. The task's needs-you block should sit first under the head.
- **`TaskDetail`'s "Back to the conversation's things"** (beside) calls `setTaskId(null)`, which does not close the pane. That goes away with the head above.
- **New in lane B:** `chat/beside.ts` (address, open, close, focus) and `artifacts/html-blocks.ts` (the pure parser).
- **Exported:** `knob` from `workspace.tsx`.
- **Still unused, for the integrator to delete:** `panel-state.tsx`'s `docId`/`setDocId`/`requestDoc`/`pendingDoc` and `canvases.tsx` (as B4 said).
- **Scenes** (`scenes/chat.ts`), new:
  - Drawn: `chat--artifact-full-screen` (phone; M3), `chat--beside-page` (desktop, medium; CW06; B6 sends it).
  - Undrawn (U-10): `chat--beside-maximized` (desktop), `chat--beside-gone`, `chat--beside-page-writing`, `chat--html-card`, `chat--html-card-writing` (phone, desktop, medium).
  - After-merge: `chat--beside-task`, `chat--beside-diff`, `chat--beside-canvas` (desktop, medium; the canvas one has a sync server).
  - `artifact` (kept name) now opens the card.
  - Scenes for Sean use a world where nothing waits on the person (`TASKS_NOT_WAITING`), so the shell's strip, which is after-merge, isn't in them.
  - **World:** `<title>Login flow</title>` added to the page fixture; `PAGE_WRITING` and `PAGE_WRITTEN_SO_FAR` added.

## Tests
- **`artifacts.test.tsx`:** +10 tests:
  - `htmlBlocksIn`: order, nested fences skipped, `~~~`, an open block, titles and lines.
  - The card per block: numbered from 1, its lines, code hidden, writing state from the first line, plain code outside a reply.
  - `ArtifactFrame fill`/`onReady`.
  - `besideFor`/`besideKey`/`writingSeq`.
- **`artifacts.e2e.ts`:** the isolation tests' bodies are unchanged. The shared `showPage` helper now opens the card; the frame is still absent until then.
  - New: a writing card opens on Code, with Page disabled and its reason, the code filling in, and no frame; opening the finished card replaces it on Page.
  - New: a finished page, the pane named by its title with focus on it, the list hidden; a reload keeps it; Code; Escape returns focus to the card; Maximize and Minimize; Close returns focus.
  - New: a page whose reply isn't loaded is fetched with `?after=1&limit=1`; a gone page with Close.
  - New: the phone's pushed screen (no composer, no tab bar, Close).
- **`conversation-panel.e2e.ts`:**
  - Changed, the fallbacks now beside: Review, the Files row, the inline task row, New task's plan, New canvas and New note, the cards.
  - New: a task row opens beside, with the panel and list away, focus on the title, Close back to the row, Back, and Open in Tasks.
  - New: canvas, diff (overline and Patch) and page cards, with focus back after Close and after Escape.
  - New: a canvas closes when the chat changes, and a reload keeps it; the gone note; axe on task, diff and canvas beside the chat.

## Pictures
- **Sean** (`SHOTS_SEAN_OUT=$SP/shots/built/warpcore pnpm shots --sean --sizes phone -g 'chat--artifact-full-screen|chat--html-card'`): 6 of 6.
  - `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore/drawn/chat--artifact-full-screen__phone__{graphite,stone}.png`
  - `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore/undrawn/chat--html-card-writing__phone__{graphite,stone}.png`
  - `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore/undrawn/chat--html-card__phone__{graphite,stone}.png`
- **Builders:** 48 of 48 in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/b5/` (`-g 'chat--beside|chat--html|chat--artifact| artifact$'`, phone, desktop and medium, light and dark).
- **Looked at:**
  - `chat--beside-page` desktop beside `cw-06-artifact-open.png`. Same split at x 672 and the same head (overline, title, maximize, close top right) on both sides. Differences: a page where CW06 draws a diagram, no Share, a `Page`/`Code` chip row, and no list (as drawn).
  - `chat--artifact-full-screen` beside `cw-mobile-03-artifact-full-screen.png`. Close top left, centred title, overline under it, no tab bar. Differences: no share and no bottom row (brief), the page instead of steps (no data), and the chips.
  - Medium: the pane in the column.
  - Maximized, gone, the writing pane, and the after-merge task and diff (with the seams' own heads, as above).
- **rules.md §12 by eye:**
  - One primary per screen: Send in the chat. The pane has none, since Patch, Open in Tasks and the float buttons are neutral.
  - Live ink only on the writing reply and its card meta.
  - No yellow in Sean's pictures.
  - No glass, gradient or blur.
  - Spacing on the scale: 16 under the head, 24 either side of the rule, 8 between chips.
  - Reading text from the frame and Prose.

## Verification
All from `/home/user/wt/warpcore-chat`, `WARPCORE_E2E_PORT=5391`. Logs are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/wc/b5-*`. Machine load was 17 to 24 throughout. Every server was Playwright's own and stopped with its run; nothing listens on 5391 or 5392 now.

| Check | Result |
|---|---|
| `vitest run src/chat src/artifacts` | 180 of 180 |
| `artifacts.e2e.ts` + `conversation-panel.e2e.ts` + `routes.e2e.ts` + `a11y.e2e.ts`, after the last change | 160 of 160 (`b5-final.log`) |
| `pnpm check > wc/b5-check.log; echo exit=$?` | **exit=1**: only the API hook timeouts B1 to B4 also saw ("Hook timed out in 10000ms" in monitor, pause, work, gaming and tasks; files this slice doesn't touch) |
| API tests `--no-file-parallelism` | exit 0, all pass (`b5-api.log`) |
| Every other step one by one (`b5-steps.log`) | typecheck, token lint (clean), web unit 459/459, contracts, monitor, sandbox, manifest, build, perf:bundle, ds:ratchet: all pass. a11y: 573 of 576; see the next three rows |
| a11y failure 1: `routes.e2e.ts` medium beside | fixed (the locator above); passes |
| a11y failure 2: `perf.e2e.ts` mid-range phone | fails the same way **on B4's commit without this slice** at the same load (lcpMs 4548/4340, readyMs 4740/4650; `b5-perf-base.log`). Environmental |
| a11y failure 3: `conversation-panel.e2e.ts:769` (phone, "Chat sheet reaches every context tab") | pre-existing flake: 1 of 4 on B4's commit without this slice (`b5-e2e-base.log`). The question sheet of lane A's block opens over the context sheet; not this slice's code. Passed in the final run |
| perf:bundle | initial JS 344.1 of 367.5 (B4: 344.2; the pane is lazy), CSS 37.2 of 38.5, largest lazy 438.1, total 2288.9 of 2319.5. No budget raised |
| Look-alike script | 0 (baseline 0) |
| className on a Unicron part | none, by reading; ds:ratchet OK |

## Not verified
- A single green `pnpm check` run (API hook timeouts and perf at this load, as above).
- CI (nothing pushed).
- The pane with lane A's and lane C's real seams (after-merge).
- Real phones and screen readers.
- Dragging the resize handle (Unicron's part; only its presence and the default split were checked).
- A reply that the server keeps at a seq other than newest + 1 (for example if a tool message comes in between). Its open writing pane would then show "This isn't here any more." once the reply ends.
