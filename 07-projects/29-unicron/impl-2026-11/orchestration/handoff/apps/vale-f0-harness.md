# Vale f0-harness: screenshots by area, more sizes, scene options, demo scenarios

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice f0 of the Vale rebuild. Tooling only: no screen changed, no Unicron part used._

## Summary

- **Commit:** `9af7c33` "Screenshots by area, more sizes, and demo scenarios (ADR-0081)" on `claude/keen-ritchie-q2hgb2` in `/home/user/Vale`, on top of `2887e40`. **Not pushed.**
- **Checks:** `check.sh` exit 0 (typecheck, lint, build:demo, build, notes-relay 18/18, lockfile). Ratchet by reading **208 / 2 / 0 / 16**, unchanged.
- **Pictures:** `pnpm shots` 296 of 296; `diff.py` against `shots/before/vale-unicron-0.24` lists nothing on the first full run. A second full run (slower, 275 s) flagged one picture, `contacts-smart-group-desktop-dark`, at 188 pixels each one shade off (max delta 1). Three re-takes of that scene matched the baseline exactly, so it is anti-aliasing noise.
- **No pictures for Sean** from this slice (none were due). `$SP/shots/built/vale` was not written to.
- **ADR numbers:** 0081 is taken. The next free one is **0082**.

## What was built

### 1. Scenes by lane (`tools/screenshots/scenes/`)

| File | Scenes | Helpers it owns |
|---|---|---|
| `helpers.mjs` | — | `press`, `button`, `area`, `toastGone`, `ensure` (new, for asserts) |
| `shell.mjs` | none yet (chrome, status, quick create) | — |
| `mail.mjs` | 27 mail scenes (all `mail-*` except the two searches) | `conversation`, `lane`, `compose` (exported) |
| `search.mjs` | `mail-search`, `mail-search-none`, `command-menu`, `keyboard-shortcuts` | — |
| `calendar.mjs` | 15: the 14 `calendar*` scenes + `mini-calendar` | `calendarView`, `calendars`, `newEvent` |
| `contacts.mjs` | 8 | `person` |
| `notes.mjs` | 13 | `note`, `noteAction`, `notesMenu` |
| `settings.mjs` | 8 | `settings` (mail.mjs imports it for `mail-summary` and `mail-screener`) |
| `outside.mjs` | none yet (first run, the gateway's door) | — |

- `scenes.mjs` joins them and documents every option. The same 75 names. **Their order in `--list` changed** for seven: the two mail searches, ⌘K and `?` now follow mail; `mini-calendar` follows calendar. Nothing depends on the order.
- `toastGone` stayed in `helpers.mjs` because mail and calendar both use it; the brief listed `press, button, area` as the generic ones.
- The rule is in the README and the ADR: **a scene lives in the file of the lane that owns the screen it drives.**

### 2. Runner (`tools/screenshots/shots.mjs`)

- `-g` repeats; a scene runs when its name contains any value.
- Sizes: `desktop` 1440 × 900, `phone` 390 × 844, `medium` 768 × 1024, `landscape` 844 × 390 (the last three touch). `--size` repeats. A scene's `sizes` lists the sizes it has (default desktop + phone) and **replaces `only`**; a leftover `only` stops the run with "use sizes". `viewport: { width, height }` overrides the size's window (proven at 320 × 480).
- Scene options: `scenario` (a name or a list; written to `sessionStorage["vale.demo.scenario"]` by an init script, so it's there before the app's first line); `offline` (`context.setOffline(true)` once the app has loaded and settled); `loading` (settle ignores skeletons and `aria-busy`); `assert(app)` (runs on the still screen before the picture; a throw fails the picture, which is then not saved, and the run exits 1 naming it).
- `app` passed to `run`/`assert` is `{ page, size, phone, touch, viewport, theme, settle }` (`touch` and `viewport` are new).
- `--demo` builds with `build:demo` (`VITE_DEMO_APP=1`); the demo bar shows.
- `--sean`: only scenes with `sean: { kind, area, screen }`, at `deviceScaleFactor` 2, to `<folder>/<kind>/<area>--<screen>__<phone|desktop|landscape>__<graphite|stone>.png`. Medium is never exported. The folder is `--out`, else `$SP/shots/built/vale` from the environment; with neither, it stops and says so (it never writes a default). The runner checks `kind`, the name format, and that no two scenes export one file.
- A scene with an unknown option, bad `sizes`, or a malformed scenario name stops the run before a browser starts.
- Kept: fixed clock 2026-11-12 09:16 Los Angeles, `en-US`, motion off, the off-machine request ban, 1× outside `--sean`.

### 3. Demo scenarios (`apps/web/src/core/demo-scenarios.ts` + `demo-scenarios/*.ts`)

- Registry of seven area files (`shell`, `status`, `mail`, `calendar`, `contacts`, `notes`, `settings`), all registered; all empty except `shell.ts`, which has **`member`** (a team member, "Noor Haddad", Mail only). The name is the demo's own, not Figma's.
- `withDemoScenario(client, state)` reads `sessionStorage["vale.demo.scenario"]` once (comma-separated names run in order). No name: the client is returned untouched. Unknown name: it throws, so the page error fails the picture. Duplicate names across area files throw too (checked only when a scenario is asked for, so the plain demo can't break).
- A scenario gets `{ client, state, flags, wrap }`. `state` is the demo's live `accounts`, `messages` (with `files`), `outbox` map and `followUps` map; change them in place. `wrap("syncNow", (orig) => …)` replaces a method; wraps compose. Swipe slots: call `client.setSwipeActions(...)` (it sets synchronously).
- **Core diff, exactly:** `demo.ts` gets one import line and the `return { … }` becomes `return withDemoScenario({ … }, { ...state, outbox })` (2 lines). `client.ts`: `gatewayMe()` falls back to `demoFlags.member`; `isMember()` reads `gatewayMe()`; new `isDesktopApp()` (= `isTauri() || demoFlags.desktopApp`); new `demoFlags` object. That is a little more than "one line each": `member` had to be a person, not a boolean, or the member's Settings would read "You're signed in as undefined" and `useMe()` would call the member "owner". `isTauri()` is untouched, so `desktopApp` can never route a call to Tauri.
- `member` or `gatewayOwner` makes the returned demo client `remote: true`, as a gateway's client is.
- Scenario code is only in the lazy `demo-*.js` chunk; the main bundle (Tauri, gateway) carries only the empty `demoFlags` object.

### 4. Docs

`docs/decisions/0081-harness-and-scenarios.md`, its row in `docs/architecture.md`, and `tools/screenshots/README.md` (usage lines, the lane rule, scenarios, `--sean`).

## Proven (trial scenes and scenarios, not committed; all removed)

| Trial | Result |
|---|---|
| `pnpm shots -g mail-inbox -g calendar-week` | exactly those two scenes, 8 pictures |
| `--size medium -g mail-inbox`, `--size landscape -g mail-inbox` | 768 × 1024 and 844 × 390, looked at, both fine |
| `scenario: "member"` + assert "only Mail in Apps" | passes (phone tab bar and desktop rail show Mail only) |
| the same assert without the scenario | fails: "Calendar is in the navigation" |
| a scene that throws | fails by name, run exit 1 |
| `scenario: "no-such-scenario"` | fails: "the page threw: the demo has no scenario named …" |
| `--sean --out $SP/shots/f0-sean` with `sean: { kind: "undrawn", area: "trial", screen: "inbox" }`, sizes incl. landscape and medium | 6 files `undrawn/trial--inbox__{phone,desktop,landscape}__{graphite,stone}.png` at 780 × 1688, 2880 × 1800, 1688 × 780; medium skipped |
| `--sean` with no `--out` and no `SP` | stops: "--sean needs a folder" |
| `--demo` | `build:demo` ran; demo bar in the picture |
| `viewport: 320 × 480` on `/?mini` | 320 × 480 picture |
| a scenario seeding `lastError` + wrapping `syncNow` to hang | "Sync problem: …" shows in Accounts |
| `["trial-sync-error", "member"]` | the member's Settings: "You're signed in as Noor Haddad" |
| a scenario setting `gatewayOwner` | Settings lists Gateway updates and Team members |
| a scenario emptying `messages` | "You're all caught up." |
| a scenario wrapping `summarizeThread` to never answer | fails "still loading" without `loading`; passes with it, skeleton bars in the picture |
| `offline: true` + opening a conversation | fails "still loading" without `loading`; passes with it |

Trial pictures: `$SP/shots/f0-trial*`, `$SP/shots/f0-sean` (SP = `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad`).

## Left out, and why

- **No scenarios beyond `member`.** The brief said the area files start empty; each lane adds its own (sync error, outbox, swipes, empty inbox were proven as trials only).
- **`mini-calendar` keeps desktop and phone sizes,** not a 320-wide window, so the 296 pictures stay comparable. The calendar lane can set `viewport` and `sizes: ["desktop"]` when it rebuilds that window.
- **No `--scenes <file>` option for trial scenes.** I edited the files and restored them; a lane does the same.

## For the lanes (read before using)

1. A scenario is read when the demo client is created, which happens just after the first render. **The very first frame reads `isMember()` as false;** `Root` re-renders as soon as the client arrives (it subscribes through `useCore`), and `settle` waits past it. A component that reads a flag once and never re-renders would miss it.
2. **Offline is the browser's offline.** React Query pauses reads while `navigator.onLine` is false, so a screen that needs a new read shows its skeleton forever; set `loading` with `offline`. (This is also how the real web app behaves offline today: no words, just skeletons. That's for the status lane.)
3. **Gateway-only endpoints** (`/api/updates`, `/api/members`, `/api/session`) aren't core client methods, so a scenario can't answer them. The local server answers them with `index.html`, so Gateway updates would show a parse error. A scene that opens those sections needs a `page.route` stub (not built).
4. **`desktopApp` has no reader yet.** The settings lane switches About's `when: isTauri()` to `isDesktopApp()` when it builds About; its update calls stay behind `isTauri()` in `update-client.ts`.
5. A failed picture is no longer written at all (before, a page error found after the screenshot left the file). With `--sean`, a broken screen therefore never reaches Sean's folder.

## Unicron gaps

None: this slice uses no Unicron part.

## Questions for Sean

1. Is a team member called "Noor Haddad" in the demo's `member` scenario fine, or should the member be one of the demo's existing people (Sam Okafor, a studio colleague)?
2. The web app shows endless skeletons when the browser goes offline (React Query pauses reads, and nothing says "offline"). The redesign's status strip could say it. Worth a line in the status brief?

## Not verified

- `pnpm ds:ratchet` itself (dsa can't install here); counted by reading, as before. Look-alikes aren't counted, but this slice added no component.
- `isDesktopApp()` at runtime: nothing reads it yet. Checked by `tsc` and by reading.
- CI: the harness still isn't in CI, and nothing was pushed.
- Windows: the runner's `spawnSync(..., shell: true)` path for `build:demo` wasn't run on Windows (AGENTS.md: no browser tests there anyway).
- The workspace baton (`07-projects/24-vale/SESSION-STATE.md`) is not updated; the orchestrator owns it.
