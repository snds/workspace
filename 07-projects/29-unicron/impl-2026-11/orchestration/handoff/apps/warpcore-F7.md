# Warpcore F7: notices, needs-you, toasts and the states that close the app

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice F7 of the Warpcore rebuild, on Unicron 1.0.0-pre.2. Briefs U-04 and U-26; drawn frame States 04 (`51:6352`, stone `53:8419`). For lanes A, B and C, the integrator, and Sean._

## Summary

- **Built.** The five channels of cross-app §1 as slots in the shell: the phone's one status strip picked by `pickStrip()`, one `NeedsYou` block at the top of the content on desktop and medium, one banner at a time (sign-in, Monitor, too-old copy), toasts on Unicron's `Toaster` (`useToast`, `useUndoToast`), Offline in the top bar, the update mark instead of the new-version banner, and the focus frame for signed out, can't reach and the first run. The app's loading state is States 04.
- **Replaced.** `shell/undo.tsx` (deleted) and its four callers; `NewVersionBanner`; the Monitor's hand-made bar; the conversation's Loading / Sign in / Reload notices, its Offline badge, its sign-in line and its screen-reader announcer; F3's near-cap status in the phone's top row; F6's running strip (now one kind of the strip).
- **Not committed** (see Verification): `pnpm check`'s only red step that is this slice's is the **total JS budget, 2251.9 of 2250.5 KB** (the Toaster's lazy chunk, 8.5 KB gz, is most of the +15 since F6). Raising it is the same call as the initial budget's; by perf-budgets.json's rule (measured + 3%) it would be about 2319.5, with a `Perf-budget-raised:` line in the commit. The initial JS budget was raised to 367.5 by Sean's call while I worked (`613c97a`) and passes (364.2). F6's work is still uncommitted in the same tree and shares files with this slice (shell.tsx, phone-chrome.tsx, scenes/shell.ts, install.e2e.ts, phone-chrome.e2e.ts), so F6 and F7 can only go in together. Nothing pushed.

## What was built, screen by screen

### The phone's strip (`shell/notices.tsx`)

`pickStrip(state)` is pure and tested: needs you, offline, spend paused, spend near the cap, new activity, a finished task, a running task, chat context; nothing while the keyboard is open. `DISMISSABLE_STRIPS` = near cap, new activity, finished: `onDismiss` is stripped from every other kind (and Unicron refuses it on needs-you anyway). Each strip is `AppFrameAccessory role="status"`; its text area opens its place and its action is a sibling button (C5).

| Kind | Meta // title | Action | Dismiss |
|---|---|---|---|
| Needs you (yellow) | `Question // 28:14 // +1`, `Review // 06 files // +1`, `Monitor // BND-001`; the task's title | Answer / Review / Open (only opens the task) | never |
| Offline (neutral) | `Offline` // "Drafts are kept. Messages send when you're back." | none | no |
| Spend paused (critical) | `Spend // paused` // "Paid models wait until 00:00 UTC" | Open (Spend) | no |
| Near the cap (neutral) | `Spend // $8.20 of $10.00` // "Near today's cap" | Open (Spend) | yes, until today's spend moves (the next reply) |
| New activity (neutral) | `New activity` // the chat's title | Open | yes ("Not now") |
| Finished (live) | `Finished 14:26 // $0.61` // the task's title (Failed / Stopped for those ends) | Open task | yes; gone once opened |
| Running (live) | F6's `Running // 04:12 // +2` | Open | no |

- **In a chat on a phone** the strip stands at the top of the conversation (a plain `Accessory`), where ElsewhereBar was, because the composer is the chat's second bar: at the foot it would be a third (F6 gap 4). Running and chat context don't show there (F6's rule; lane B's context strip). Lane B moves it into the row.
- **ElsewhereBar** is hidden at compact width; desktop and medium keep it until B2's strip above the composer.
- **The yellow keeps its colour in the bottom row** when scrolled (Unicron's own).
- **While a toast is up or waiting**, a strip whose action only repeats a press on the strip sets the action aside, so the toast can take the slot (see gap 2).
- **While the app loads** no strip shows (States 04 draws the head and rows only).

### Needs you on desktop and medium (`shell/needs-you.tsx`)

One Unicron `NeedsYou` at the top of the content column on every screen, for the task that has waited longest: title the task's, `// +1` when more wait, body `Denies in 28:14` (ticks), `06 files changed // +212 −48` (the `+ −` once `GET /api/tasks/:id/diff` answers), or `Held by the monitor // BND-001`. One solid action, Answer / Review / Open, which only opens the task: in its own chat, the conversation panel on that task; anywhere else, `/tasks/<id>`. No dismiss. It hides on the task's own page (`/tasks/<id>`, `/review`), while a task's own block is on screen (`useOwnNeedsYou`), and while the sign-in banner shows.

### Banners (one at a time, `pickBanner`)

1. **Sign-in expired**, critical, `role="alert"`: "Your sign-in has expired." / "Your draft is saved." / **Sign in** (reloads). Shown on every screen, pushed ones too, for `signInNeeded` or any request answered 401 after the app has loaded (`onApiTrouble` in chat/api.ts). The conversation no longer says it a second time.
2. **Monitor** on Unicron's `Banner`: icon `security`, title "Monitor", `02 paused // 01 flagged`, warning when anything is paused or urgent and info otherwise, **Review** opens today's monitor sheet (until A5), Not now until something new turns up, `compact` on short screens.
3. **This copy is too old**, info, "This copy of Warpcore is out of date." / **Reload app**, only when a newer build is on offer and an answer failed the client's schema; Not now hides it for that build, kept on the device.

With the keyboard up only the sign-in banner stays. Each section's own failed-list banner stays the section's (lanes).

### Toasts (`shell/toasts.tsx`)

Unicron's `Toaster` in the frame: bottom left of the content on desktop, three at most; the strip slot on a phone. 6 s with Undo, 4 s without, no full stop, the thing named. Moved callers: Archive and Unpin in the chat list and in Search, Remove source in Settings. After a keyboard removal focus goes to Undo and back to the list when the toast leaves. Remove source's timer lives above the page: leaving Settings neither brings the row back nor ends Undo; the source leaves the server when the toast's time is up. The toast module (sonner's copy) is fetched once the app is idle; a failed fetch never takes the app down, and what waits on a toast's time still happens after that time.

### Top bar

`StatusItem` Offline (neutral, `cloud--offline`, not a link) outranks the spend status. Screen reader: "You're offline. Your draft is kept." (said by the status or the strip that shows it, or by the shell where neither does) and "Back online.".

### New version (decisions §3)

No banner: the update mark on Settings (F3/F6's) is the one form. The reload-on-return rules are unchanged (`build-watch.ts` untouched): never on a settings address, with a layer open, or with a field focused.

### The states that close the app (U-26, `shell/focus-frame.tsx`)

`AppFrameFocus` as the frame's only child, lockup at the top, one primary:

- **Signed out:** `Sign-in // Cloudflare Access`, "Sign in to Warpcore.", "Your drafts are kept on this device.", **Sign in**.
- **Can't reach:** `EmptyState tone="critical"`, `Connection`, "Can't reach Warpcore.", "Check your connection. You may need to sign in again.", **Try again** (reloads).
- **First run:** no model, `canEdit` from `GET /api/providers` (asked only when there's no model), no `warpcore.firstRun` on the device, and not a settings address: `Welcome`, "Connect a model.", the body, **Connect** (to `/settings/models`) and a text **Not now** (kept on the device).
- Short screens drop the body line.
- **Loading (drawn, States 04):** the shell stands; the page shows `AppFramePageHead` (`Tasks // Loading`, "Tasks") and five `Skeleton variant="row"`, no strip. The chat section stays mounted while loading and draws the same head (a plain `PageHead`, which doesn't hand its title to the phone chrome) and rows in its own column, so the conversation is there the moment the app has loaded.

## The APIs for every lane

```ts
// shell/needs-you.tsx
useOwnNeedsYou(taskId: string | null | undefined): { more: number }
```
Call it in a task's own needs-you block, with the task's id while it waits (null otherwise). While mounted, the shell's top block and the phone strip show nothing; `more` is how many other tasks wait, for the block's `// +1` (`NeedsYou more`). Already called by `TaskNeedsYouBlock` (tasks/task-block.tsx), so A1's detail, B1's panel tab and B5's beside pane get it if they keep that block; a new block calls it itself. The task's own page (`/tasks/<id>`, `/review`) counts as its own block without a call.

```ts
// shell/toasts.tsx
useToast(): (title: string, options?: { description?: string; action?: { label: string; onClick: () => void };
  takeFocus?: boolean; returnFocus?: HTMLElement | null | (() => HTMLElement | null | undefined); onGone?: () => void }) => void
useUndoToast(): (u: { what: string; undo: () => void; done?: () => void; takeFocus?: boolean; returnFocus?: ... }) => void
useToastsPending(): boolean
UNDO_MS = 6_000
```
- `useToast` for "Cancelled <task>", "Connected OpenRouter", "Added to your message, not sent": no full stop, name the thing.
- `useUndoToast`: `done` runs once Undo's time has passed (or the toast was swiped away) and never after Undo. Pass `takeFocus: true` after a keyboard action removed the focused control, and `returnFocus` for where focus goes when the toast leaves.
- Inside a modal sheet or dialog a toast can't be reached (gap 1): close the layer first, as the chat list's sheet does.

Also: `pickStrip`, `pickBanner`, `STRIP_ORDER`, `DISMISSABLE_STRIPS` (shell/notices.tsx); `useAppStatus()` gains `signInExpired`, `unreadable`, `dismissElsewhere`, `models`; `useNeedsYou()` gains `tasks` (oldest first) and `at`; `onApiTrouble(listener)` in chat/api.ts.

## Files

New: `shell/needs-you.tsx`, `shell/toasts.tsx`, `shell/focus-frame.tsx`, `shell/notices.test.ts`, `shell/new-version.test.ts`, `e2e/notices.e2e.ts` (18 tests). Rewritten: `shell/notices.tsx`, `shell/new-version.tsx`, `monitor/monitor-banner.tsx`. Deleted: `shell/undo.tsx`.
Changed in the owned list: `shell/shell.tsx`, `tasks/tasks-state.tsx` (`NeedsYouProvider` renamed `WaitingTasksProvider`: the look-alike scan matched it to Unicron's), `chat/conversation.tsx`, `chat/conversation-state.tsx`, `chat/conversation-list.tsx`, `chat/chat-row.tsx` (a comment), `settings/source-settings.tsx`, the e2e files, scenes/shell.ts, world/{tasks,settings,spend}.ts.
**Outside the owned list, the least each needed:** `e2e/conversation.e2e.ts` (the phone's near-cap is the strip; one init line for the first run), `chat/api.ts` (`onApiTrouble`: 401s and schema failures; 15 lines), `tasks/task-block.tsx` (one `useOwnNeedsYou` call), `search/chat-actions.tsx` (a fourth Undo caller), `shell/phone-chrome.tsx` (F6's: the strip is `ShellStrip`), `e2e/search.e2e.ts`, `e2e/routes.e2e.ts` (one init line: Not now already chosen), `e2e/phone-chrome.e2e.ts` (the running-strip test's world has no waiting task now), `chat/conversation.test.tsx`, `settings/source-settings.test.tsx`, `shell/shell.test.tsx`.

## Tests

- **Unit** (`vitest run src/shell src/monitor src/tasks`, all pass): `notices.test.ts`: the strip order (each kind beats every lower one), no strip with the keyboard up, only three kinds dismissable and never needs-you, the banner order and the keyboard rule, the oldest waiting task with `more`, the own block and the task's page hiding the top block, sign-in hiding needs-you. `new-version.test.ts`: when the too-old banner shows, Not now per build. `shell.test.tsx`: signed out, can't reach, first run (owner, Not now kept; non-owner straight in), Offline in the bar and "Back online.". `monitor-banner.test.tsx`: tones, counts, compact. `source-settings.test.tsx`: Undo in a toast, removal after its time, leaving Settings keeps both.
- **Browser, new** `e2e/notices.e2e.ts`: with a question and a review waiting, no screen of nine shows two needs-you shapes (counted by the yellow's colour, nav marks excepted), at 390 × 844 and 1440 × 900, and the three list screens show exactly one; the block's words, `// +1`, time, Answer opening `/tasks/<id>`; the review's `+2 −1`; Answer in its own chat opens the panel; Offline in the bar, not a link, said once; the phone strip's yellow, words, no dismiss, Answer; offline > paused > near cap, near cap dismissable; the Monitor on every screen and Not now; sign-in over the Monitor with nothing yellow; too-old with Not now kept through a reload; **toasts cap at three**, bottom left, no full stop; signed out and can't reach in the focus frame (432 column, one primary, no chrome, axe) at both sizes; first run, Not now kept; Connect; loading.
- **Updated:** install.e2e.ts's two Notice tests (focus frame; Reload is Try again) and its `signedIn` (now with chats and a model, since nothing loading closes the app); settings.e2e.ts's updating-by-itself, new-deploy and turning-it-off tests (the mark, never a banner; Reload app from Settings); keyboard.e2e.ts (focus on Undo in the toast); list-data.e2e.ts (Undo; on a phone the sheet makes way, gap 1); sources.e2e.ts (toast, focus on Undo, and a new test: Undo's time runs above the page); reload-safe.e2e.ts (one alert, the banner); search.e2e.ts, routes.e2e.ts, phone-chrome.e2e.ts as above.

## Unicron gaps

1. **The Toaster stands under every modal layer.** A toast raised from inside a `Sheet` sits under its scrim and can't be pressed (Playwright: the sheet overlay intercepts the tap). Warpcore closes the chat list's sheet before its Undo toast. Fix: the Toaster above layers, exempt from their outside-press and inert. Screen: the chat list on a phone.
2. **A strip with an action holds toasts until it ends** (C6's `live-action`), which is right for undo send but wrong for a strip whose action is a shortcut (Open). Warpcore drops such an action while a toast is pending. Fix: an `Accessory` flag that its action is a shortcut, or hold only for a strip with `countdown`/`progress`. Screen: every phone strip.
3. **`EmptyState` keeps its own 16 inset inside `AppFrameFocus`**, so its text starts 16 in from the column (32 from a phone's edge); Warpcore pads the lockup to line up. Fix: an `inset` option, or a focus-frame variant. Screens: signed out, can't reach, first run.
4. **`Accessory` has no glyph for the neutral tone**; U-04 draws near-cap with `warning--alt`. Screen: the near-cap strip.
5. **`Accessory countdown` renders after the whole meta**, so `Question // 28:14 // +1` needs the app to draw the time (an `aria-hidden` span). Fix: a `more` prop, or the countdown at a position. Screen: the needs-you strip.
6. **`Skeleton variant="row"` has no phone inset:** States 04 draws the bars 16 in and the rules full bleed; Warpcore insets the whole rows (`AppFrameInset`), so the rules are inset too. Screen: loading.
7. **`NeedsYou` has no guard against the primary within 96 px** at the top of a column under the top bar's create button; not measured. Screen: every desktop screen with a waiting task.
8. Still open: F6's 1 to 7 (gap 4, the strip in the row without the scrolled state, is why a chat's strip stands at its top), F5's, F4's, F3's.

## Left out, and why

1. **Chat context strip** (cw M1) and **the strip above the composer on desktop** (B2, U-04's part lane B builds): new activity and finished show there once B2 lands; on desktop ElsewhereBar stays meanwhile, and the finished strip is phone-only.
2. **A second waiting task as a row under "Waiting on you"**: the Tasks list (lane A).
3. **Each section's failed-list banner**: the sections' own (convention 4.0; lanes). Tasks' list still says it as a line.
4. **The toasts with no Undo** ("Cancelled …", "Connected OpenRouter", "Added to your message, not sent"): their flows are other lanes'; `useToast` is ready.
5. **The new chat's no-model state** (U-26): B3.
6. **A toast scene for the pictures**: the stand-in world answers no PATCH yet; the toasts are tested in the browser instead.

## Questions for Sean

1. **A chat on a phone shows its one strip at the top of the conversation**, not above the row, until lane B puts it in the row. Otherwise it would be three bars at the foot.
2. **Archiving from the chat list's sheet closes the sheet**, so the Undo toast can be reached (gap 1).
3. **Loading's overline is `Tasks // Loading`**: no count is known yet; the drawn `Syncing // 3 agents` strip is left out.
4. **The first run never shows on a settings address**, and Connect ends it for the visit without remembering it (only Not now is kept).
5. **A finished strip for a failed or stopped task** says `Failed 14:26` / `Stopped 14:26`.
6. **The desktop needs-you block takes the column it's put in**: on Docs and Settings that is the full content width, wider than the centred page. Lanes may place it in their reading column.
7. **Leaving Settings no longer removes a source at once**: it waits for Undo's time wherever the person is; closing the tab first keeps the source.

## Verification

All from `/home/user/warpcore`, with `WARPCORE_E2E_PORT=7291` (artifact host 7292); both were free, and every server Playwright started stopped with its run. Machine load 5 to 27 (other agents).

| Check | Result |
|---|---|
| `pnpm typecheck`, `pnpm lint:tokens` | Pass |
| `vitest run src/shell src/monitor src/tasks` | Pass (all) |
| Web unit tests, all | 37 files pass |
| `pnpm check` | **exit=1** (`scratchpad/wc/f7-check.log`): four API files timed out in hooks ("Hook timed out in 10000ms": monitor, pause, sources, gaming) at load 21; F6 saw the same. Alone each passes (13, 8, 8, 9). So the steps after it were run one by one: |
| `pnpm build` | Pass |
| `pnpm perf:bundle` | **Fails on total JS: 2251.9 of 2250.5.** Initial 364.4 of 367.5 (raised in `613c97a`), CSS 37.3 of 38.5, largest lazy 438.1 of 451.5 pass. The Toaster's chunk is 8.5 KB gz and lazy. Raising the total is the same call as the initial one. |
| `pnpm ds:ratchet` | OK, no growth (two spreads onto `Accessory` found on the way and written out by name) |
| Look-alike script | 0 lines (baseline 0); four found and renamed on the way |
| className on a Unicron part | None, by reading: layout wrappers only |
| `pnpm a11y` (every browser test, 512) | 508 of 512 on the first full run; the four were fixed or are load: two phone conversation tests (near-cap is the strip now) and one first-run collision, updated and passing; **`perf.e2e.ts` mid-range phone `readyMs`** is over 4650 at this machine's load: the same build measured 4453, 4527, 4797, 4798, 4814, 4962, 5022, 5069 ms as the benchmark moved from 143 to 230 ms; everything else in it passes. Not re-run as one full pass after the fixes; the final run of the 14 touched files is 264 of 264. |
| The named browser files | notices 18/18; install, settings, keyboard, list-data, sources, offline, reload-safe, search, routes, phone-chrome: 183/183 |
| `pnpm shots --out …/after/warpcore/f7 -g "shell\|first-run"` | 56 pictures |
| Sean: `pnpm shots --sean -g 'shell--signed-out\|shell--cant-reach\|shell--first-run\|shell--loading'` | 16 pictures |

### Pictures

- **Sean (now):** `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore/undrawn/shell--{signed-out,cant-reach,first-run}__{phone,desktop}__{graphite,stone}.png` and `…/built/warpcore/drawn/shell--loading__{phone,desktop}__{graphite,stone}.png`. Loading looked at beside `states-04-loading.png`: same lockup, Settings, head (overline, large title), five two-bar rows with rules, bottom row with Tasks active and the needs-you square; differences: no Syncing strip (left out by the brief), the overline says `Loading` not counts, the rules are inset 16 (gap 6).
- **After merge (builders):** `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/f7/`: `shell-needs-you` (phone, medium, desktop), `shell-monitor`, `shell-strip-spend`, `shell-top-bar-paused` (the phone strip is now the yellow one), `shell-phone-chrome` (the running strip as drawn, with no waiting task), plus F6's.
- Rules §12 by eye: one primary per screen (the focus frames' one button; Not now is text), no glass, no gradient, the live colour only on running and finished strips, one yellow shape.

## Not verified

- **The phone start-up budget** (`perf.e2e.ts`, mid-range phone, `readyMs` 4650): over at this machine's load, under once at a lower load (above). Needs a quiet machine or CI.
- **One full `pnpm a11y` pass after the last fixes** (the touched files were re-run: 264 of 264).
- Real devices and screen readers (the announcements are checked as text in live regions only).
- WebKit; CI; Windows.
- The 96 px rule around the needs-you block (gap 7); the density meter was not run.
- A toast's position on a phone over a chat's composer (it takes the strip slot, 8 above the row).
