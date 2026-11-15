# Warpcore B2: the conversation — messages, replies, states and the in-chat strip

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane B, slice B2, on Unicron 1.0.0-pre.2. Worktree `/home/user/wt/warpcore-chat`, branch `wt/warpcore-chat`, port 5391 (artifact host 5392). Replaces the earlier "BLOCKED" note of 2026-11-14 at this path. For B3 to B6, the integrator, and Sean._

## Summary

- **Built.** U-07's conversation on Unicron's `ChatMessage`, `Prose variant="response"`, `CodeBlock`, `Table`, `MetaList` in a `Popover`, `EmptyState`, `Skeleton`, `Spinner`, `FloatButton` and `Accessory`; the stream of Mobile 01 (`37:45`) and of CW01 and D07; and the desktop and medium half of U-04's in-chat strips (departure 6.4.3), which replace `ElsewhereBar`.
- **Commit:** `fa6e675` on `wt/warpcore-chat` (on B1's `c83f1af`). **Not pushed.**
- **Checks:** see Verification. Every step green on its own; the one-command `pnpm check` exited 1 on the API hook timeouts B1 also saw (files this slice does not touch; they pass serially), and `perf.e2e.ts` mid-range phone fails at machine load 22 to 36, as it does on B1's tree (below).
- **No pictures for Sean** (as the brief says: B3 rebuilds the composer, B4 the phone head, B6 the list column). Builders' pictures, 48: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/b2/`.

## Built, screen by screen

### Messages (`chat/message-bubble.tsx`)

- **The person's:** `ChatMessage role="user"`, meta `You // 14:02`, the bubble up to `--c-chat-bubble-max` (300).
- **A reply:** `ChatMessage role="agent"`, text in `type-response`, meta in the live colour: `General // 14:03`, then `// cloud` when the model is not local (`isLocalModel`) and `// fallback` when `routing === "fallback"`. The alias is a `ChatMessageMetaButton` named "Answered by General. Show details."; it opens a `Popover` (hover, tap, Enter) with a `MetaList`: **Model** (or "Not recorded"), **Route** (Your desktop / Cloud / "…, as a fallback"), **Tokens** `1,204 in, 380 out`, **Cost**. The old Primary/Fallback words and the Fallback badge are gone.
- **End marks:** `// cut off` (interrupted), `// stopped` (cancelled).
- **Actions:** Copy on every message with words; Edit and Copy on the person's last. Ghost 32 px buttons with 16 px icons (`Button size="icon-sm"`), shown on hover or focus with a fine pointer and always on touch (ChatMessage's own rule). Copy shows `checkmark` named **Copied** for 2 s (`COPIED_FOR_MS`), says it once, no toast.

### A reply being written (`chat/conversation.tsx`, `LiveMessage`)

- `ChatMessage state="streaming"`: `General // waiting` (no route; orb `queued`), `// thinking` (routed, no text; orb `thinking`), `// writing` (text arriving, no animation, the body `aria-busy`; orb `working`), `// stopping` (Stop pressed, or an edit taking the turn back), plus `// fallback` for a fallback route.
- **Stop** for the whole reply, focus kept in the box (unchanged). While stopping, Stop keeps its word with `loading` (busy, still focusable). If stopping fails, the server's line shows and the phase goes back to writing.
- The list follows new text unless the reader scrolled up; the `arrow--down` FloatButton now floats 16 px above the composer, named "Skip to the reply being written" or "Skip to the latest message" (unchanged names). "Reply finished." stays in the polite region.

### Markdown (`chat/streaming-text.tsx`)

- A small rehype step splits the reply's top level into runs of `Prose variant="response"` and, between them, `CodeBlock` (label = the fence's language, **Copy code**) and Unicron `Table`, 24 apart, as the Unicron playground lays them out (Prose's own `pre` and `table` rules would draw a box inside CodeBlock's box). Both scroll inside themselves and take focus. A block nested in a list or quote stays Prose's plain `pre`, focusable.
- h1 lead, h2/h3 subtitle, h4 and bold in the strong weight (Prose, C20); headings are read at level 3 and 4 (`aria-level`), under the chat's own. Links open a new tab; images are links; raw HTML never renders (tests kept). A fenced `html` block keeps today's `HtmlBlock` (code / page switch) around its CodeBlock until B5.

### States

| State | Shows |
|---|---|
| Opening a chat (the address names a chat that hasn't arrived) | Three skeleton messages (`Skeleton variant="row"`, the middle one on the person's side, 20 apart) |
| Reading back | `Spinner label="Loading earlier messages"` pinned top centre; the read message stays put (unchanged logic) |
| Newest message unanswered (`canRetry`) | Under the newest message (the person's, or the reply that broke off): the server's notice, or "No reply came.", in critical text (`role="alert"`), and `Button secondary sm` **Try again** — ChatMessage's error state |
| Refused at the cap | The same line with the server's reason |
| Sign-in expired | Unchanged: only the shell's banner |
| Address names no chat | `EmptyState`: overline `Chat`, "This chat isn't here.", "It may have been deleted on another device.", **New chat**. The address stays `/c/<id>` (it used to go to `/new` with a notice). |
| Offline | Messages already read show; with nothing kept, what showed stays (no endless skeleton) |

### The strip above the composer (desktop and medium; U-04, departure 6.4.3)

- One `Accessory role="status"` above the composer, one at a time, in the shell's order: **New activity** (neutral, that chat's title, **Open**, **Not now**), else a **finished task of this chat** (live, `Finished 14:26 // $0.61`, or Failed / Stopped, the task's title, **Open task** opening it beside the chat, dismissable, gone once opened or when another chat opens).
- The finished strip is detected from B1's `useChatTasks()` (a task of this chat going from not ended to ended while the chat is open), so it needs no shell change.
- On a short screen that is not a phone the strip is `compact` in the composer row. On the phone and the phone-chrome short screens, the shell's strip still speaks (F7), unchanged.

### conversation-state.tsx

One new field, `missing` (the id of a chat the server answered 404 for), set in `show()`'s 404 path instead of going to `/new`. No exported signature changed. The other 404 path (deleted on another device while open, in `catchUp`) is unchanged and still says "That conversation isn't here any more." on `/new`; `list-data.e2e.ts` tests it (B6's to align, if wanted).

## Left out, and why

1. **The head** is B1's (`context-panel/head.tsx`): overline and title already as U-07 asks; no cost in it. "Untitled conversation" → "Untitled chat" is in `title.ts`, used by F4's final rows and Search: left to B6 as B1 planned.
2. **The phone head and Chat sheet** (B4); **the composer** (B3: Unicron `Composer`, its chips, Return on touch keyboards, which today's code already does).
3. **A fenced html block as an Artifact Card** (B5).
4. **The compact strip in the composer row** is built but not pictured: at 844 × 390 the app uses the phone chrome, so the shell's strip shows instead.
5. **`CopyButton` for messages.** Used in CodeBlock; messages use a plain ghost `Button` with the same behaviour (gap 1).

## Unicron gaps

1. **`CopyButton` / `IconButton` mount a Tooltip each.** On a 260-message chat in jsdom the conversation took 3 to 4 times as long to draw (two unit tests timed out at 5 s). Ask: mount the tooltip lazily, or a `tooltip={false}` on CopyButton. Screen: every conversation.
2. **ChatMessage's live caret after block children.** With Prose blocks as the body, the 8 px live square lands on its own line under the text (see `chat--reply-*`). Ask: a caret slot the host can place, or inline it after the last block's text. Screen: a reply being written.
3. **Prose styles every `pre` and `table` inside it.** A `CodeBlock` or `Table` inside `Prose` gets a second box; the host must split the text (Warpcore does, with a rehype step). Ask: exclude `[data-slot=code-block] pre` and `[data-slot=table]` from Prose's rules. Screen: replies with code or tables.
4. **No `aria-level` story for rendered headings.** A model's `# Title` is an h1 in the page; Warpcore sets `aria-level` 3/4 so Prose still styles by tag.

## For the integrator and other lanes

- **Foundation-owned file, one locator:** `e2e/form-factors.e2e.ts:387`, "the reader keeps their place when a rotation only wraps the text again": `querySelectorAll("p")` → `querySelectorAll('[data-slot="chat-message"]')`, because the meta line is now a `p` and the bubble a `div`.
- **Scenes** (`scenes/chat.ts`), all undrawn, medium included where useful: `chat--reply` (screen `reply-writing`), `chat--reply-failed`, `chat--not-found`, `chat--earlier`, `chat--markdown`, `chat--strip` (`strip-finished`, desktop and medium), `chat--strip-activity` (desktop and medium). The `conversation` scene keeps its name. World (`world/chat.ts`): `SESSION.gone` (answered 404), `activeReplies`, `ASKED_NOW`, `WRITING`, `WRITTEN_SO_FAR`, `WRITING_ROUTE`, `UNANSWERED`, `LONG_CHAT`. The reply's stream, the held earlier page and the finished task's second look are `page.route`s in the scenes. The verify's `-g 'chat--conversation|…'` does not match the scene `conversation`; use `-g 'conversation$|chat--reply|chat--not-found|chat--earlier|chat--markdown|chat--strip'`.
- **Who sends Sean what:** B4 the phone pictures of these scenes, B6 the desktop ones. `chat--strip` mounts lane A's `TaskRow` in the stream and the shell's needs-you block: after-merge for the block.
- **perf.e2e.ts:** the reply text is now the largest paint, so `lcpMs` tracks `readyMs` (4456 vs 4531, 4708 vs 4968 here) where it used to equal FCP. Under this machine's load B1's tree fails the same test on `readyMs` and `longTaskMs`. On an idle CI runner it should pass; if `lcpMs` fails there, its budget (4340) sits under `readyMs`'s (4650), and the integrator decides. No budget raised here.

## Questions for Sean

1. **The missing chat keeps its address** (`/c/<id>` with "This chat isn't here."), rather than moving to `/new` as before. Fine?
2. **Route words** in the details: "Your desktop", "Cloud", "Cloud, as a fallback"; for a reply with no recorded model, "Not recorded" (or "The fallback").
3. **The finished strip opens the task beside the chat** (`openBeside`, `/tasks/<id>` until B5), as the inline rows do; the phone's shell strip goes to `/tasks/<id>`.

## Tests

- **Unit (`conversation.test.tsx`):** phases waiting → thinking → writing; no `// cloud` on a local reply; `// cloud // fallback` and "Cloud, as a fallback"; `// cut off`, `// stopped`; Stop busy with `// stopping` during an edit; new: CodeBlock with Copy code and Table outside Prose, two Prose runs in the response variant; heading levels.
- **conversation.e2e.ts:** the meta `// cloud // fallback`; `// cut off`; new: a cloud reply carries `// cloud` and a local one doesn't, the details with `1,204 in, 380 out`; new: code scrolls inside itself, is focusable, and Copy code copies.
- **edit-copy.e2e.ts:** new: Copied for about 2 s, the clipboard, no toast.
- **keyboard.e2e.ts:** Tab from the list reaches Edit message and Copy message, then the reply's Copy.
- **returning.e2e.ts:** the offer is the strip (`[data-slot=accessory]`, role status, meta "New activity", the chat's title, Open, Not now).
- **reload-safe.e2e.ts:** an address that goes nowhere: the empty state, the address kept, no composer, New chat goes to `/new`.
- earlier.e2e.ts, skip-to-latest.e2e.ts: unchanged, pass.

## Verification

All from `/home/user/wt/warpcore-chat`, `WARPCORE_E2E_PORT=5391`; every server was Playwright's own and stopped with its run (no `ss` on this machine; the runs' own servers came up on 5391/5392). Logs in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/wc/b2-*`.

| Check | Result |
|---|---|
| `vitest run src/chat` | 148 of 148; all web unit tests 441 of 441 (`b2-web-unit.log`) |
| The seven owned browser files | pass (66 of 66 plus reload-safe 11 of 11 after the last edits; also in the full run) |
| `pnpm check > wc/b2-check.log` | exit=1: API hook timeouts only (monitor, pause, work, sources, gaming, tasks), as B1 |
| Steps one by one | typecheck 0, lint:tokens 0, API tests `--no-file-parallelism` 0, other packages' tests 0 (web 441/441 after gap 1's fix), manifest test 0, build 0, perf:bundle 0 (initial JS 354.9/367.5, CSS 37.3/38.5, total 2269/2319.5), ds:ratchet 0 (an Accessory spread was caught and removed), a11y: 539 of 541, then form-factors fixed (one locator, above) and passing; `perf.e2e.ts` mid-range phone fails at load 22 to 36, as on B1's tree (B1's build: readyMs 4906/4650, longTaskMs 756/650) |
| Look-alike script | 0 lines (baseline 0) |
| className on a Unicron part | none added, by reading; `.dsa` counts unchanged (2 className, 0 spread) |
| `pnpm shots --out shots/after/warpcore/b2 -g …` | 48 of 48: conversation, new-conversation, chat--reply, chat--reply-failed, chat--not-found, chat--earlier, chat--markdown at phone, desktop, medium; the two strips at desktop and medium; both grounds |
| Looked at | `conversation-phone-light` beside `mobile-01-chat-conversation.png`: the bubble right with `YOU // 14:05`, replies full width with the live meta `CODING // 14:05 // CLOUD // FALLBACK`; differences: today's phone head (B4), composer (B3), the shell's yellow strip. Desktop: the stream in CW01's column beside B1's rail. `chat--strip-desktop-light` beside `cw-04-rail-task-finished.png`: live `FINISHED 14:26 // $0.61`, "Run the full test suite", **Open task**, dismiss, above the composer. `chat--reply` (writing), `chat--reply-failed` (line and Try again under the bubble), `chat--not-found`, `chat--earlier` (spinner top centre), `chat--markdown` (CodeBlock and Table) in both grounds. |
| rules.md §12 by eye | reading text in the type roles (response 17/28, body, overline), gaps 4 (meta to body), 16, 24 on the scale; live colour only on reply metas, the writing orb and the live strip; one yellow shape (the shell's); one primary (Send, or the top bar's) plus the shell's; no glass or gradient |

## Not verified

- CI on GitHub (nothing pushed); `perf.e2e.ts` on an idle machine.
- Real devices and screen readers (Chromium's touch emulation only).
- The compact strip in the composer row (no size reaches it with the desktop chrome).
- The integrator's run with lane A's and C's real seams.
