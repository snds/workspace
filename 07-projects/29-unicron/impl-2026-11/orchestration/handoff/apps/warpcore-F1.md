# Warpcore F1: harness for three lanes and for Sean's pictures

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice F1 of the Warpcore rebuild. Runs on today's Unicron 0.24; needs nothing from 1.0._

## Summary

- **Done.** One commit, `d73562e`, on `claude/keen-ritchie-q2hgb2` in `/home/user/warpcore`, on top of `66b54f0`. **Not pushed.**
- **No product change.** Nothing under `apps/web/src` changed. No dependency changed. The browser tests are the same 334, all passing.
- **`pnpm check`:** exit 0, 334 of 334 browser tests (log: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/wc/f1-check.log`).
- **The flake is fixed** by making the test wait, not by retrying or skipping. It failed 3 of 30 runs before, and 0 of 150 after.
- **No pictures for Sean.** This slice built no screen. A dry run proved the `--sean` output, then I deleted it. `shots/built/warpcore/` is still empty.

## Screens built

None. F1 is test and picture plumbing only, so there is nothing to compare with Figma and no Unicron gap.

## The scene API (`apps/web/e2e/shots/`)

| File | What it holds |
|---|---|
| `screens.shots.ts` | The runner only. It takes every scene at each of its sizes, in both grounds. |
| `scenes/<area>.ts` | One file per area: `shell`, `chat`, `tasks`, `docs`, `search`, `spend`, `settings`. Each exports `scenes: Scene[]`. |
| `support/scene.ts` | The `Scene` and `At` types, plus three steps several areas share for now: `conversation()`, `openPanel()`, `conversationList()`. |
| `support/sync.ts` | The Hocuspocus helper, moved here. Call `at.after(await syncServer(page))`. |

A `Scene` has these fields:

- `name`: the default run's picture name. Keep it when the screen changes.
- `area` and `screen`: Sean's picture name, `<area>--<screen>`.
- `kind`: `drawn` or `undrawn`.
- `frames`: Figma node ids. For an undrawn screen, the nearest frames, if any.
- `brief`: optional, for an undrawn screen (`"U-26"`).
- `sizes`: optional. Defaults to `["phone", "desktop"]`. Can add `"short"` (844 × 390) or `"medium"` (820 × 1180).
- `sean`: optional, `"now"` (the default) or `"after-merge"`.
- `world`: optional data laid over the stand-in's world, such as `EMPTY`.
- `draw(page, at)`: gets the page to the screen.
  - `at.size` is the size.
  - `at.narrow` is true below desktop width, where the list and panel are sheets.
  - `at.after(stop)` stops something once the picture is taken.

When the runner loads, two scenes sharing a `name`, or sharing an `area--screen`, stop the run.

### The 25 scenes as they stand

| Scene (`name`) | Sean name | Kind | Frames | Brief |
|---|---|---|---|---|
| first-run | shell--first-run | undrawn | 37:110, 38:3108 (nearest) | U-26 |
| new-conversation | chat--new | drawn | 37:110, 38:3108 | |
| alias-picker | chat--model-picker | drawn | 37:178 | |
| conversation | chat--conversation | drawn | 37:45, 38:2857, 45:2087, 45:3928 | |
| conversation-list | chat--chats-list | undrawn | 38:2857, 45:2087 (nearest) | U-06 |
| conversation-panel | chat--context-panel | drawn | 45:2087, 45:2630, 45:3003, 47:3311 | |
| artifact | chat--artifact | drawn | 45:4070, 47:3541 | |
| task-new | tasks--new | drawn | 37:1377, 38:2387 | |
| task-plan | tasks--plan | undrawn | | U-12 |
| task-question | tasks--question | undrawn | 37:944, 38:756 (nearest) | U-13 |
| task-running | tasks--running | drawn | 37:1425, 38:1585 | |
| task-review | tasks--review | drawn | 37:1180, 38:1252 | |
| task-failed | tasks--failed | drawn | 37:1508, 38:1928 | |
| tasks | tasks--list | drawn | 37:666, 38:756 | |
| tasks-needs-you | tasks--needs-you | drawn | 37:666, 38:756 | |
| tasks-empty | tasks--empty | undrawn | 37:1714, 38:2706 (nearest) | U-15 |
| library | docs--list | drawn | 37:367, 38:3257 | |
| library-empty | docs--empty | undrawn | | U-16 |
| canvas | docs--canvas | drawn | 37:631, 38:3257, 45:4070 | |
| conversation-search | search--chats | drawn | 37:1784, 38:3535 | |
| library-search | search--docs | drawn | 37:1784, 38:3535 | |
| settings-spend | spend--overview | drawn | 37:1970, 38:3768 | |
| settings | settings--overview | drawn | 37:2154, 38:4041 | |
| settings-providers | settings--models | undrawn | 37:2154, 38:4041 (nearest) | U-22 |
| settings-sources | settings--sources | undrawn | | U-23 |

- No scene opts into `short` or `medium` yet. Opting in would add pictures to the default run, and this slice had to keep it at exactly 100. Slice 1, the shell, should opt one screen into `short` for the 844 × 390 picture that cross-app §14 asks for.
- No scene is marked `after-merge` yet. A lane marks a scene that way when its picture depends on another lane's work.

## The world API (`apps/web/e2e/shots/world/`)

| File | Its slice of `World` | Calls it answers |
|---|---|---|
| `chat.ts` | `aliases`, `sessions`, `messages` | GET `/aliases`, `/sessions`, `/sessions/search`, `/sessions/:id`, `/sessions/:id/messages`, `/sessions/:id/replies/active` |
| `docs.ts` | `docs` (each a `Doc` plus a line of its text, for search) | GET `/docs`, `/sessions/:id/docs` |
| `tasks.ts` | `tasks`, `traces`, `diffs`, `attention` (the Monitor) | GET `/tasks`, `/tasks/:id`, `/tasks/:id/diff`, `/monitor/attention` |
| `settings.ts` | `me`, `health`, `updates`, `providers`, `sources` | GET `/me`, `/health`, `/updates`, `/providers`, `/sources` |
| `spend.ts` | `spend`, `caps` | GET `/spend`, `/spend/caps` |
| `kit.ts` | (shared) | The clock (`NOW`, `ago`, `MINUTE`, `HOUR`, `DAY`), `id()`, `answer()`, and the handler types |
| `index.ts` | `World` = every slice together; `WORLD`; `EMPTY` | Merges every area's handlers and runs `standIn(page, changes?)` |

**To add a call**, put one line in your area's `handlers`. The key is the method, a space, and the path after `/api`. `:name` matches one path segment, and a path with no `:name` wins over one with.

```ts
"PUT /spend/caps": ({ world, body }) => { world.caps = SpendCaps.parse(body); return { caps: world.caps }; },
"DELETE /sources/:id": ({ world, params }) => { /* … */ return answer(204); },
```

- A handler returns one of three things:
  - the JSON for a 200;
  - `answer(status, json?)` for any other status;
  - `undefined`, which means "this world doesn't have it": a 404, and the picture fails.
- Each picture gets its own `structuredClone` of the world, so a write handler may change `world` without touching the next picture.
- **To add data**, add a field to your area's `…World` type and its `world` object. Add it to `empty` too if a first visit should clear it. `index.ts` never changes.
- **A scene's own data** goes in `world: { … }`, and only the fields it changes. For example, `world: { spend: PAUSED }` with `PAUSED` exported from `world/spend.ts`.
- Every fixture still parses with `@warpcore/contracts` when the file loads. The page's clock is still fixed at 2026-11-12 14:26 UTC. The sync socket still closes unless a scene starts `syncServer`.
- Two cross-area reads remain, both read-only:
  - `tasks.ts` and `docs.ts` import the conversation ids and titles from `chat.ts`.
  - The docs handlers read `world.sessions`.

## The command

| Command | What it does |
|---|---|
| `pnpm shots [--out <dir>]` | As before: 100 pictures named `<scene>-<size>-<light|dark>.png`, at 1×. Scenes that opt in also get `medium` and `short`. |
| `pnpm shots --sizes phone` | Takes only that size. Accepts `phone`, `desktop`, `medium`, `short`, or a comma list. |
| `pnpm shots --sean` | Takes Sean's pictures at `deviceScaleFactor: 2`, named `<kind>/<area>--<screen>__<phone\|desktop\|short>__<graphite\|stone>.png`. They go to `--out`, else `SHOTS_SEAN_OUT`, else `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore`. Never at medium width (`--sizes medium` is refused). Scenes marked `after-merge` are skipped. |
| `pnpm shots --sean --after-merge` | The integrator's run, which includes the `after-merge` scenes. Without `--sean` the flag is refused, because the default run already takes every scene. |
| `-g <text>` | Passed to Playwright as before. Sean-mode titles are `<size>-<ground> <area>--<screen>`, so `-g settings` takes only the settings area. |

In a lane, after finishing one screen: `pnpm shots --sean -g "tasks--review"` writes its four pictures to Sean's folder.

## The port rule

- `WARPCORE_E2E_PORT` (default 5191) is the port of `vite preview`. The artifact host is always one port up, and `ARTIFACT_APP_ORIGINS` follows the app. `e2e/support/ports.ts` holds this. `playwright.config.ts` reads it, and the shots config inherits it.
- When `WARPCORE_E2E_PORT` is set and `VITE_ARTIFACT_ORIGIN` is not, `vite.config.ts` sets `VITE_ARTIFACT_ORIGIN=http://127.0.0.1:<port+1>`. It does this for `vite build` only, so the unit tests and `vite dev` never see it.
- `src/artifacts/origin.ts` is unchanged. `pnpm dev` (5190 with its host on 5192) and the 5191/5192 default work as before.
- **Build and test with the same value.** A build made with the variable set points artifacts at that port. `pnpm shots` and `pnpm check` build for you with whatever is in the environment.
- **One `apps/web/dist` per checkout.** Lanes that run at once need separate worktrees as well as separate ports. Suggested ports: lane A 5291, lane B 5391, lane C 5491, and the integrator on the default.

## `e2e/support/`

- `sizes.ts`:
  - `PHONE` 390 × 844, `DESKTOP` 1440 × 900, `MEDIUM` 820 × 1180 (opt-in), `SHORT` 844 × 390 (opt-in), and `SIZES` by name.
  - `FORM_FACTORS`: the 15 sizes from `form-factors.e2e.ts`, without that test's own `nav` expectation.
- `axe.ts`:
  - `WCAG_TAGS`.
  - `blockingViolations(page, within?)` returns serious and critical violations only, by rule, with where.
  - `expectNoBlockingViolations(page, within?)` is the call every new test uses.
- `ports.ts`: `APP_PORT`, `ARTIFACT_PORT`, `APP_ORIGIN`, `ARTIFACT_ORIGIN`. A bad value stops the run with a plain error.

## The flake (`reload-safe.e2e.ts:205`, now in `settings.e2e.ts`)

- **Cause.** The test's fake server reads each look at `/` with `route.fetch()`, then `response.text()`. After Reload, the reloaded page looks again on mount. The test's last checks (the draft and the address) pass quickly, so the test could end while the fake was still reading that look. Playwright drops what a route fetched when the browser context closes, and that drop is the "Response has been disposed" error. I confirmed this in `playwright-core` 1.64.1: the response bodies are cleared only when the context closes.
- **Fix.** The fake is now `offerNewBuild(page)`, which returns `end()`. `end()` stops offering the new build, and resolves only once every look already under way has been read and answered.
  - "offers a reload" calls `end()` before it clicks Reload. The reload then lands on the build the server offers, as after a real deploy.
  - "can wait" calls `end()` as its last step.
  - Nothing swallows errors, and every assertion is the same as before.
- **Evidence** (8 workers, built app):
  - Before: 3 of 30 runs failed with the exact error.
  - After: 90 of 90 runs of the three deploy tests, and 60 of 60 runs of the fixed test alone.
  - Also: `settings.e2e.ts --repeat-each 10` passed 170 of 170, and `reload-safe.e2e.ts --repeat-each 10` passed 110 of 110.

## Every moved test

Each test body is unchanged, except the flake fix. Each sits in a `describe` with the stand-in it ran against. Inside that `describe`, `open()` is the old file's own, as its comment says. I trimmed each copied stand-in to the routes its test reaches: the GETs it reads, plus the one write the fallback test makes.

| Test | From | To | New title prefix |
|---|---|---|---|
| the alias picker tells the truth about where a fallback goes | providers.e2e.ts | auto-alias.e2e.ts | `with model providers ›` |
| with no models, the composer's note opens Settings at Model providers | providers.e2e.ts | conversation.e2e.ts | `with model providers ›` |
| `in a conversation` describe (2 tests) | spend.e2e.ts | conversation.e2e.ts | unchanged |
| the conversation row shows the attention dot | tasks.e2e.ts | list-data.e2e.ts | `a task that needs you ›` (was `on a laptop ›`; the file's viewport is the same 1440 × 900) |
| `a new deploy` describe (3 tests, with the flake fix) | reload-safe.e2e.ts | settings.e2e.ts, beside `updating by itself` | unchanged |

- Test counts per file: reload-safe 14 → 11, settings 14 → 17, providers 15 → 13, auto-alias 7 → 8, conversation 33 → 36, spend 6 → 4, tasks 12 → 11, list-data 25 → 26. The total is still 334.
- `spend.e2e.ts` lost its `replyFails` option, which only the moved tests used.

## Verification

All of these were run from `/home/user/warpcore` on the final tree. Logs are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/wc/`.

| Command | Result |
|---|---|
| `pnpm install --frozen-lockfile` | Up to date |
| `pnpm check > …/wc/f1-check.log 2>&1; echo exit=$?` | **exit=0**. Token lint clean. web 205, api 636 (1 skipped), contracts 55, monitor 86, sandbox 82. Build, bundle budgets and DSA ratchet pass. **334 of 334** browser tests. |
| `pnpm --filter @warpcore/web build && … playwright test e2e/reload-safe.e2e.ts --repeat-each 10` | 110 of 110 |
| `WARPCORE_E2E_PORT=5291 pnpm --filter @warpcore/web build && WARPCORE_E2E_PORT=5291 … playwright test e2e/artifacts.e2e.ts` | 14 of 14. The build holds `127.0.0.1:5292`. The isolation test only passes with the app really on 5291, because it checks `location.port`. |
| `pnpm shots --out …/shots/after/warpcore/f1` | 100 pictures with the same 100 names as `shots/before/warpcore/`. 15 pictures differ, the worst by 20 pixels (noise is under about 50). |
| `SHOTS_SEAN_OUT=…/wc/sean-dry pnpm shots --sean -g settings` | 12 pictures: `drawn/settings--overview__…` and `undrawn/settings--{models,sources}__…`. `file` reports 780 x 1688 (phone) and 2880 x 1800 (desktop). I looked at one (graphite, 2×) and it was right. **Deleted afterwards.** |
| `--list` with a throwaway scene set to `sizes: [phone, desktop, short, medium]` and `sean: "after-merge"`, reverted at once | Default run: 8 tests, medium and short included. `--sean`: 0 tests. `--sean --after-merge`: 6 tests, short and no medium. |

## What was left out, and why

- **No pictures for Sean.** No screen was built, and old screens never go to Sean.
- **No scene opts into `short`.** The default run had to stay at exactly 100 pictures. That opt-in is slice 1's.
- **`form-factors.e2e.ts` still has its own list of 15 sizes.** It is not in this slice's paths, and slice 1 rewrites it. It can import `FORM_FACTORS` then.
- **Existing tests keep their own axe code.** The rule is that new tests use `support/axe.ts`. Rewriting 15 files would have touched every lane's files.
- **`settings.e2e.ts` still has its older `deploy()`, used by "updating by itself" and "turning it off".** It still catches and drops every error from its fake: "a reload can overtake this look". It isn't flaky as far as any run here shows, so I left it alone. It hides the same kind of failure the fixed test had, and could move to `offerNewBuild` later.
- **The workspace baton was not updated.** The orchestrator owns batons in this run.

## Outside the listed paths

- **`apps/web/e2e/artifacts.e2e.ts`.** Its `APP` and `HOST` constants and the init script's port check now come from `support/ports.ts`. Without this, the 5291 check cannot pass, because the file named 5191 and 5192. Lane B owns this file from slice 2 on.
- **New files beyond the listed ones:** `world/kit.ts` (the shared clock, ids and handler types), `shots/support/scene.ts` (the `Scene` type and the shared steps), and `e2e/support/ports.ts`. Each sits in a folder this slice owns.

## Unicron gaps

None. This slice draws nothing.

## Questions for Sean

1. **A temporary folder path is in the repo.** `scripts/shots.mjs` defaults Sean's folder to this run's scratchpad, as the brief asked. On his Macs that path means nothing. When the redesign ends, should the default go, so that `--sean` needs `SHOTS_SEAN_OUT` or `--out`?
2. **Scene names for his folder.** I chose the `area--screen` names, the drawn and undrawn split, and the frame ids in the table above. Examples: `chat--model-picker`, `spend--overview`, `settings--models`.
   - I called a screen drawn when a frame draws it at either size.
   - The chats list is undrawn, because no phone frame shows it.
   - "No tasks at all" is undrawn, because M12 and D06 show "nothing waiting", which is a different state.

## Not verified

- **CI on GitHub.** Nothing was pushed.
- **Windows.** The browser tests never run there.
- **Two runs at the same time on different ports, in two worktrees.** Only runs one after the other were made, on 5191 and on 5291.
- **Real `short` and `after-merge` pictures.** Those paths were checked with `--list` only, not by taking pictures.
- **CI images.** As noted in the groundwork hand-off, a test-only change still makes CI publish a new web image once this reaches `main`, because `deploy/release/plan.sh` hashes all of `apps/web`.

## Orchestrator note for F2 (2026-11-14)

F1 committed this session's scratchpad path (`/tmp/claude-0/…`) as the default for
`SHOTS_SEAN_OUT`. That path exists only in this cloud session. In F2, change the committed default
to a git-ignored folder inside the repo (for example `apps/web/shots-sean/`, added to `.gitignore`),
and keep passing `SHOTS_SEAN_OUT=/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore`
explicitly when taking pictures for Sean. Say so in F2's hand-off.
