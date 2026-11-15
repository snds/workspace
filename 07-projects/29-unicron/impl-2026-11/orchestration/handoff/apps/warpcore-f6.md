# Warpcore F6: phone chrome, short screens, folds and the keyboard

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice F6 of the Warpcore rebuild, on Unicron 1.0.0-pre.2. For F7, lanes A, B and C, the integrator, and Sean._

## Summary

- **Built.** The phone's floating chrome on Unicron's frame parts (Mobile 06, States 02, States 03; briefs U-02, U-03): the top row, the bottom row with a `TabBar`, quick create, the running-task strip, the scroll edge, the side rail on short screens, the book-pose fold, and the keyboard rules. Three APIs for every lane: `DetailChrome`, `useSectionRefresh`, `useReselect`.
- **Replaced.** F2's stand-in rows (Search, three float buttons, an empty slot) and F4's phone "New task" / "New doc" heading buttons.
- **Not committed.** One gate is red: the initial JS bundle budget, **356.8 of 354.5 KB** gzipped (+4.8 KB over F5's 352). Every other step of `pnpm check` passes. Raising the budget is the repo's own procedure (perf-budgets.json, measured + its 3% margin = 367.5, with a `Perf-budget-raised:` line in the commit), but my edit to that gate file was refused by this session's permission check, so the decision and the commit are the orchestrator's (or Sean's). The work is in the working tree of `/home/user/warpcore` on `claude/keen-ritchie-q2hgb2`, uncommitted, nothing pushed.
- **Pictures for Sean:** F5's phone Search screens, now in the real chrome (below). The Tasks-based pictures (S02, S03, the 844 × 390) are `after-merge`.
- **Pictures for builders:** `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/f6/`.

## What was built, screen by screen

### The phone chrome (`shell/phone-chrome.tsx`; drawn: Mobile 06 `37:666`, stone `53:7124`)

| Part | Built as |
|---|---|
| Top row | `AppFrameTopRow`: `AppLockup` (mark only under 360 px; the wordmark stays as screen-reader text), and Settings (`FloatButton` L) with the update mark, `current` on settings addresses. F3's near-cap `StatusItem` still sits beside Settings until F7 moves it into the strip. |
| Bottom row | `AppFrameBottomRow`: Search (L, neutral, `current` on `/search`), `TabBar navigation="links"` named "Sections" (Chat `/`, Docs `/docs`, Tasks `/tasks`; the needs-you square on Tasks with "Tasks, 2 need you"), and create (L, the row's one primary). No tab is active on Search, Spend or Settings. |
| Create | A tap makes the tab's thing through `openCreate` (`/new`, New doc form, New task form). On Search, Spend, Settings: a chat. |
| Status strip | `AppFrameAccessory tone="live"`: `Running // 04:12`, the task's title, **Open**. A tap or a swipe up on the strip opens `/tasks/<id>` too. More than one running: the longest-running one and `// +N`. Scrolled: compact in the row, `Tasks // 03 running`. Not on that task's own page or its chat. Reads `GET /api/tasks?state=working|thinking|queued` every 15 s, only while the phone chrome shows; the clock ticks on the device between. |
| Scroll edge | Unicron's own fade under both rows (`AppFrameScrollEdge` inside the rows). F2's stand-in knobs that zeroed it are gone, except in the chat section, where the composer ends the column and nothing scrolls under the row (`[data-composer-foot]` in `app-extension.css`, a stand-in until lane B moves the composer into the chrome). |
| Scrolled | The frame's own `useScrollMinimize`: wordmark hides, small centred title (the page head's), tab bar shrinks to the active tab, strip joins the row, hairline. Tested on Search. On Tasks and Docs it starts once lane A/C make the column the scroller (today's lists scroll inside themselves). |

### Quick create (`shell/quick-create.tsx`; drawn: States 03 `51:6120`, stone `53:8396`)

`DropdownMenu` with the menu scrim, above create, right edges aligned: overline `Create // long press`, rows **New task**, **New chat**, **New doc** (icons task, chat, document). Create turns into a primary `close` named "Close quick create" while open. Ways in: hold (FloatButton `onLongPress`), swipe up (`useSwipeUp`), Arrow Up, Shift+Enter and the context-menu key. The button says `aria-haspopup="menu"`. A plain tap still makes the tab's thing (the menu ignores `trigger-press`). Escape closes and gives focus back.

### Search, Spend and Settings on a phone

- **Search** (Mobile 13): top row is a `TopBar` with Back (`goBack("/")`); the bottom row stays, Search `current` and neutral, no tab active (cross-app §6). Swipe up on Search opens it as a tap does.
- **Spend** (Mobile 14) and **Settings** (Mobile 15): pushed screens through `DetailChrome`: Back, the title "Settings" on Settings, no bottom row.

### Short screens (U-03 side rail)

Unicron's `rail` layout: no top row; a 48 px column 16 px from the top, foot and trailing edge, with Settings at its top and, from the foot up, create, the vertical `TabBar`, Search. The page head (once sections use `AppFramePageHead`) draws collapsed by itself; the strip is compact at the foot of the content. Sizes: 382 × 580, 385 × 571, 594 × 368, 667 × 375, 844 × 390, 956 × 440.

### Folds

- **Book pose:** the phone frame stays (F2's pin, Unicron gap 4), so the conversation and its panel take a half each. The bottom row and a lone strip keep to the second half (a stand-in rule in `app-extension.css`), the top row's lockup and Settings already sit one in each half. **Nothing of the chrome crosses the fold** (tested).
- **Tabletop:** unchanged: messages above the fold, composer below (tested).
- **Not built:** Tasks and Docs list + detail in the two halves at a book fold (see gaps).

### Keyboard

Compact and short: top row, bottom row, rail column and strip all step aside (the frame's rules); at least 60 px of messages stay above the composer. Medium and up: nothing hides. Tested on chat and on Search with a strip.

## The APIs for every lane

### `DetailChrome` (`shell/detail-chrome.tsx`)

```tsx
<DetailChrome
  title?: string                 // small centred title; leave out while the page head shows it (the frame fills it in on scroll)
  back?: () => void | { onBack, label? }   // "Back" by default
  leading?: ReactNode            // in back's place: a close button on a full-screen form
  actions?: ReactNode            // up to two neutral FloatButton size="l" at the top row's end
  start?: ReactNode              // up to two neutral FloatButton size="l" at the bottom row's start
  end?: ReactNode                // one primary FloatButton size="l"; `extended` for approve, allow, spend, Stop, Cancel task
/>
```

- Mount it anywhere in a pushed screen. While mounted, the shell's tab rows step aside (`useDetailChromeShown()`), the strip stays.
- No `start` and no `end`: no bottom row (a reader).
- Short screens: the frame puts `start`/`end` in the rail where the tab bar was; the `TopBar` stays at the top of the content.
- From 600 px it draws nothing: the top bar's Back holds the way back.
- Two mounted: the newest draws; the one before returns when it unmounts.
- The shell already mounts one for `/spend` and `/settings*`. Lane C's `SettingsFrame` phone list can mount its own for a section; it wins while mounted.

### `useSectionRefresh(fn)` (`shell/refresh.ts`)

```ts
const refresh = useSectionRefresh(() => load());   // fn may return a promise
<AppFrameList onRefresh={refresh.onRefresh}>       // pull to refresh on a phone (contract C9)
<Button variant="ghost" loading={refresh.checking} onClick={refresh.checkAgain}>Check again</Button>
```

Both run `fn` and the shell's own reads (needs-you, running tasks, spend). The newest registered section wins. **No section registers yet**: lanes A and C wire their lists (Tasks, Docs) and add the Check again action in the page head (decisions §8).

### `useReselect(section, fn)` (`shell/refresh.ts`)

A second press on the active `TabBar` tab goes to the section's root (`/tasks`, `/docs`; Chat stays on the open chat), runs every read again (`useSectionRefresh`'s and the shell's), and scrolls the content to the top, or runs `fn` instead of the scroll when a screen registered one. Chat registers "go to the newest message" in `chat/chat-section.tsx`.

## Files

New: `shell/phone-chrome.tsx`, `shell/detail-chrome.tsx`, `shell/quick-create.tsx`, `shell/refresh.ts`, `shell/running.ts` (the running-tasks read, so the shell can poll it), their tests (`detail-chrome.test.tsx`, `refresh.test.tsx`), `e2e/phone-chrome.e2e.ts`.
Changed: `shell/shell.tsx`, `chat/chat-section.tsx` (the reselect hook only), `app-extension.css` (two stand-ins, documented), `tasks/tasks-place.tsx` and `docs/docs-list.tsx` (F4's phone heading buttons removed, as F4's hand-off asked), `e2e/form-factors.e2e.ts`, `e2e/install.e2e.ts`, `e2e/perf.e2e.ts`, `e2e/shots/scenes/shell.ts`, `src/shell/shell.test.tsx`. `layout/layout.ts` needed no change.

## Tests

- **`e2e/form-factors.e2e.ts`** rewritten against the U-03 table, all 15 sizes (from `support/sizes.ts`'s `FORM_FACTORS`): width class and frame layout per size; phone rows (48 high, 16 from the edges, one primary), rail geometry, top bar; touch targets ≥ 44 (read from Unicron's hit area on a touch screen); nothing of the content under the chrome; never more than two bars at the bottom; a list screen with the strip; room to read; axe. Kept: CSS-units, turning, folding a Duo, both rotation tests, the landscape composer. Keyboard: the five old cases now also check the rail and the strip; two new cases on a screen with a strip. Book pose: also "nothing drawn across the fold". 76 tests.
- **`e2e/phone-chrome.e2e.ts`** (new, 16): the rows as drawn and axe; Search `current` with no tab active; the strip and its Open; a tap on create; quick create by hold, by swipe up, by keyboard (Arrow Up, Escape, Shift+Enter, arrows); swipe up on Search; reselect goes to the root, the top, and fetches again; scrolled state; Settings and Spend as pushed screens; axe with quick create open in both grounds; the narrow lockup; no phone chrome on a laptop.
- **`e2e/install.e2e.ts`**: new, the status bar's colour equals the phone top row's band, both grounds.
- **`e2e/perf.e2e.ts`**: taps the tab bar's links (were buttons). Budgets unchanged.
- **Unit:** `shell/shell.test.tsx` phone tests rewritten for links, Settings as a pushed screen, create; `refresh.test.tsx` (7), `detail-chrome.test.tsx` (4).

## Scenes (`pnpm shots -g shell`)

New, all `after-merge` (they sit over Tasks, which lane A rebuilds): `shell-phone-chrome` (phone, short, medium, desktop; drawn 37:666), `shell-scrolled` (phone; drawn 51:5902), `shell-quick-create` (phone; drawn 51:6120), `shell-duo-folded` (382 × 580, borrowing the medium size so it never goes to Sean). `shell-top-bar-paused` on a phone now draws over Docs (Spend is a pushed screen there).

The book-pose pictures can't be a scene: Playwright's `page.screenshot` resets the device metrics before it shoots, which takes the fold away. They were taken with a script that uses the page's own capture (`Page.captureScreenshot`): `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/wc/zz-book.e2e.ts`.

## Unicron gaps

1. **`TabBar navigation="links"` and `onReselect`.** A press on the active link runs `onReselect` and also follows the link. Preventing the link stops `onReselect` too (the item checks `defaultPrevented`). Warpcore runs its reselect from the item's own click. Fix: the bar prevents the active link's navigation itself when `onReselect` is given. Screen: the phone tab bar.
2. **`AppFrameBottomRow` runs across a book-pose fold.** Stand-in rule in `app-extension.css` keeps the row and a lone strip in the second half. Screen: every phone screen at a book fold.
3. **Desktop shell's fold grid is misaligned by its gutters** (F2 gap 4, measured again: at 669 wide the fold panes run 24 to 645 with 330/9/330 columns inside, so the detail ends at 937). So the shell keeps the phone frame at a book fold, where `AppFrameList`/`AppFrameDetail` don't split. **Tasks and Docs lists cross the fold** there. Screen: Tasks, Docs at a book fold.
4. **No way to keep the strip in the bottom row without the scrolled state.** Chat (cw M1) draws the context strip in the row with the wordmark showing. Pinning `minimized` would also hide the wordmark and add the small title. Warpcore hides the running strip in a chat for now (two bars with the composer). Screen: chat on a phone (lane B).
5. **`DropdownMenuTrigger render={<FloatButton/>}` replaces the button's `data-slot="float-button"`** with `dropdown-menu-trigger`. Looks unaffected; anything keyed on the slot misses it. Screen: create.
6. **The menu scrim covers the trigger.** States 03 draws create (now Close) bright above the scrim; `DropdownMenuContent scrim` dims it with the page. Screen: States 03.
7. **Quick create menu width.** Drawn 240 px; `width="auto"` gives the menu knob's minimum (about 160). No width option fits. Screen: States 03.
8. Still open: F3's 1 to 7, F4's 1 to 7, F5's 1 to 5.

## Left out, and why

1. **Pull to refresh and Check again in sections.** The API is built; the lists are lanes A and C's files.
2. **Tasks/Docs scrolled state** waits on the lanes' lists being the column's scroller (or calling `useAppFrame().setScroller`).
3. **Strip priority and the other notices** (needs-you, offline, spend, new activity, finished): F7. The near-cap status stays beside Settings until then.
4. **The book-pose top bar split per half** (U-03): needs gap 3. The phone frame's top row gives the same split.
5. **`DetailChrome` in task, review and doc screens:** lanes A and C mount it when they rebuild those screens; today's screens keep their own back buttons and the tab rows.

## Questions for Sean

0. **The initial JS budget** (354.5 KB) needs raising for the phone chrome, to 367.5 by the file's margin, or something else must leave the first load. Which?

1. On a phone, **Settings and Spend are pushed screens** (Back, no bottom row) as Mobile 14 and 15 draw them. The Settings button is `current` only where it shows (top bar).
2. **Search on a phone has Back in the top row** (Mobile 13), not the lockup and Settings.
3. **No running-task strip inside a chat on a phone**, so the bottom never holds three bars. Lane B's chat context strip in the row (cw M1) takes that place.
4. **More than one running:** `Running // 04:12 // +2`, the longest-running first.
5. The strip's **Open** repeats what a tap on the strip does (both drawn and briefed).

## Verification

All from `/home/user/warpcore` with `WARPCORE_E2E_PORT=6191` (artifact host 6192); both were free, and the servers Playwright started are stopped. Machine load was 16 to 27 throughout (other agents).

| Check | Result |
|---|---|
| `pnpm typecheck`, `pnpm lint:tokens` | Pass, clean |
| `pnpm --filter @warpcore/web exec vitest run` | 397 of 397 (35 files) |
| `vitest run src/shell src/layout` | Pass |
| API, contracts, monitor, sandbox unit tests | Pass alone. Inside `pnpm check` four tries failed only on "Hook timed out in 10000ms" in API files this slice doesn't touch (monitor, pause, work, sources, gaming, tasks) and once on a web timing test (`conversation.test.tsx`, earlier messages), all under load 17+; each passes alone (API 126 of 126 in those files, web 32 of 32). F3 and F4 saw the same. Logs: `scratchpad/wc/f6-check-failed-{1,2,3}.log`. |
| `pnpm build` | Pass |
| `pnpm perf:bundle` | **Fails:** initial JS 356.8 of 354.5. CSS 37.3 of 38.5, largest lazy 438.1, all JS 2236.8 of 2250.5 pass. Measured: the phone chrome is 6.0 KB of initial JS (without it, 350.8); TabBar 0.9, quick create 0.3, the strip (Accessory and the formats) 1.8, the rest the chrome's code. Loading the chrome or the strip lazily made it worse (356.6 and 358.6): Rolldown then splits shared modules (route, use-viewport, app-frame-context, focus) into small chunks that gzip worse. The bundler's chunking config is not this slice's. |
| `pnpm ds:ratchet` | OK, no growth (it runs here) |
| Look-alike script | 0 lines (baseline 0) |
| className on a Unicron part in the new code | None, by reading. Plain wrappers only (`<div className="contents">` around `AppFrame`). |
| `pnpm a11y` (every browser test, axe, form factors, phone perf budgets) | **493 of 493** |
| The four named browser files | form-factors 76/76, phone-chrome 16/16, install + shell-columns, perf: pass |
| `pnpm shots --out …/after/warpcore/f6 -g "shell\|search--"` | Pass |
| Sean: `SHOTS_SEAN_OUT=…/shots/built/warpcore pnpm shots --sean --sizes phone -g search--` | 8 pictures (below) |

### Pictures

- **Sean (now):** `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore/drawn/search--results__phone__{graphite,stone}.png`, and `undrawn/search--{nothing-typed,nothing-found,section-failed}__phone__{graphite,stone}.png`. Looked at beside `mobile-13-search.png`: Back at the top, the field as focal point, chips, sections, the bottom row with Search `current` (inverted, not primary), no tab active, one primary (create). Difference from the frame: the running strip shows above the row (the world has a running task); the frame's tab bar showed Tasks active, which cross-app §6 corrects.
- **Builders:** `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/f6/`: `shell-phone-chrome-{phone,short,medium,desktop}-{light,dark}`, `shell-scrolled-phone-*`, `shell-quick-create-phone-*`, `shell-duo-folded-medium-*` (382 × 580), `shell-book-pose-{chat,tasks}-medium-*` (669 × 867, fold at 330), `shell-top-bar-paused-*`, the Search scenes. Compared with `mobile-06-tasks-list.png`, `stone-mobile-06-tasks-list.png`, `states-02-…`, `states-03-quick-create.png`: rows 48 high, 16 px margins, one primary in the bottom row, Search neutral, strip 48 high 8 above the row, quick create above create with its right edge on create's. Differences: Tasks content is today's (lane A); the scrolled picture isn't minimized yet (today's list scrolls inside itself); the quick create menu is narrower than the drawn 240; create's Close sits under the menu scrim (drawn above it).
- Rules §12 by eye: one primary per layer, no glass, no gradient (the scroll edge is a masked ground), live colour only on the running strip and running rows.

## Not verified

- **Real devices.** Gestures are emulated: the hold with a mouse, the swipes with synthetic pointer events, the keyboard with a visual-viewport stand-in, the fold with Chromium's display feature. A real touch may start a browser pan that cancels the swipe (`pointercancel`).
- **WebKit:** the scroll-edge mask and the fold rule's `env(viewport-segment-left 1 0)`.
- **CI, Docker, Windows.** Nothing pushed.
