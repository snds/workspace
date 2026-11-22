# Warpcore groundwork: screenshot harness and baseline

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-13. For the agents who rebuild Warpcore next. Follow the commands as written._

## Summary

- **Done:** one command, `pnpm shots`, takes a picture of every main screen. The baseline is saved. Every check is green.
- **Repo:** `/home/user/warpcore`, branch `claude/keen-ritchie-q2hgb2`, one new commit `66b54f0` on top of `1f79d9a`. **Not pushed.**
- **No product code changed.** Nothing under `apps/web/src` was touched. No dependency was added or bumped. Unicron stays at ui 0.24.0 and tokens 0.16.0.
- **Baseline:** 100 pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/before/warpcore/`.
- **Not started:** the redesign. No slice of the build plan has begun.

## What changed (commit `66b54f0`)

| File | What it is |
|---|---|
| `apps/web/e2e/shots/screens.shots.ts` | The list of screens ("scenes"). One Playwright test per scene, per size, per theme. |
| `apps/web/e2e/shots/world.ts` | A stand-in for the API: one small, fixed set of conversations, messages, tasks, docs, spend, providers and sources. |
| `apps/web/playwright.shots.config.ts` | The browser tests' config, pointed at `e2e/shots` and `*.shots.ts`. |
| `apps/web/scripts/shots.mjs` | The runner: builds the web app, then runs Playwright with that config. |
| `apps/web/package.json`, `package.json` | A `shots` script in each. |
| `apps/web/tsconfig.json` | Adds the new config file to the typecheck. `e2e/` was already in it. |
| `README.md` | A "Screenshots" section, 8 lines, under "Run it locally". |

How it works, in short:

- It serves the **built app** (`vite preview` on port 5191) and the artifact host (port 5192). These are the same two servers the browser tests use.
- The app's real UI code runs. Only the API is replaced, with `page.route`, as every browser test in the repo does.
- Every answer in `world.ts` is parsed with the schemas in `@warpcore/contracts` when the file loads. A fixture that does not match the server's shapes stops the run.
- A call the stand-in has no answer for gets a 404 **and fails that picture**, with the message "the app asked the stand-in API for something it doesn't have". So a screen cannot draw an error state by accident.
- The page's clock is fixed at 2026-11-12 14:26 UTC. Relative times ("21m", "Yesterday") read the same on every run.
- The canvas scene starts a real Hocuspocus sync server (a dev dependency the repo already has) and types the text in, because a canvas's words live in the sync document and not in the API.

## Starting state (before my commit, on `1f79d9a`)

Node 22.23.4, pnpm 10.28.0. All run from `/home/user/warpcore`.

| Command | Result | Time |
|---|---|---|
| `pnpm install --frozen-lockfile` | Pass, already up to date | 1 s |
| `pnpm typecheck` | Pass | 10 s |
| `pnpm lint:tokens` | Pass, "clean" | 1 s |
| `pnpm test` | Pass: web 205, api 636 (1 skipped), contracts 55, monitor 86, sandbox 82, provider-admin 73, gamewatch 32, ollama-repair 24, profiles 20, artifacts 8, release manifest 6 | 28 s |
| `pnpm build` | Pass | 8 s |
| `pnpm perf:bundle` | Pass: initial JS 291.8 of 295.5 KB, CSS 24.4 of 25, largest lazy chunk 438.1 of 451.5, total JS 2132 of 2176.5 | 1 s |
| `pnpm ds:ratchet` | Pass, no growth | 9 s |
| `pnpm a11y` | Pass: **334 of 334** | 3 min 58 s |

After my change, before the commit: `pnpm check` as one command, exit code **0**, 334 of 334 browser tests. The known flake (`e2e/reload-safe.e2e.ts:205`) did not fail in either full run.

## Commands from now on

Run all of them from `/home/user/warpcore`.

**Install**

```sh
pnpm install --frozen-lockfile
```

**Check (before every commit)**

```sh
pnpm check > /tmp/warpcore-check.log 2>&1; echo "exit=$?"
```

- Gate on that exit code. A redirect to a file is fine. **Never pipe `pnpm check`** into another command: the pipe hides its exit code (the baton records a bad commit made that way).
- It takes about 5 minutes. The browser tests are 4 of them.
- If it fails and the **only** failing test is `e2e/reload-safe.e2e.ts:205`, rerun that file alone and say so in your report:

```sh
pnpm --filter @warpcore/web exec playwright test e2e/reload-safe.e2e.ts
```

**Screenshots (after every slice, and whenever you want to look)**

```sh
pnpm shots --out /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore
```

- About 1 minute for all 100. It builds the web app first, so the pictures are always of your working tree.
- The command exits non-zero if any picture could not be taken, and prints which scene stopped and why.
- A relative `--out` folder is taken from the directory you typed the command in. Without `--out`, pictures go to `apps/web/test-results/screens`, which the next `pnpm check` clears.
- A subset: `pnpm shots --out <folder> -g "tasks"` takes scenes whose title matches. Titles look like `phone-dark task-review`, so `-g "phone-dark task-review"` takes one picture, and `-g "task"` takes every task scene.
- **Do not run `pnpm shots` and `pnpm check` at the same time.** They share `apps/web/dist` and ports 5191 and 5192.
- `pnpm check` does not run the pictures. It does typecheck the harness. So a slice can pass `pnpm check` with a broken scene: run `pnpm shots` too.

**Picture names:** `<scene>-<desktop|phone>-<light|dark>.png`. Desktop is 1440×900, phone is 390×844, both at 1×. `light` and `dark` are the app's stored theme choice (`warpcore.theme`). After slice 0, light is stone and dark is graphite.

## The 25 scenes

| Scene | What it shows today | Nearest Figma frames |
|---|---|---|
| `first-run` | `/` with nothing made yet | Not drawn (Chat new: M02, D08) |
| `new-conversation` | `/new`, the centred composer | M02, D08 |
| `alias-picker` | The alias popover open | M03 |
| `conversation` | A 6-message chat with code, a table and a list | M01, D07, CW01, CW05 |
| `conversation-list` | The list. Pinned on desktop, a left sheet on the phone | D07 list, CW01 list |
| `conversation-search` | The list searched for "opaque" | M13, D10 |
| `conversation-panel` | The panel: task cards, canvases, notes, reply details | CW01 to CW03, CW M2 |
| `task-new` | The New task form, filled in | M09, D05 |
| `task-plan` | A planned task's plan card, waiting for Start | Not drawn |
| `task-question` | A task asking for permission | Not drawn |
| `task-running` | A running task's detail and trace | M10, D03 |
| `task-review` | A proposal: 6 changed files, one diff open, Accept and Reject | M08, D02 |
| `task-failed` | A task stopped at its spend cap | M11, D04 |
| `tasks` | The Tasks place, 7 tasks in 6 states | M06, D01 |
| `tasks-needs-you` | The same, filtered to "Needs you" | M06, D01 |
| `tasks-empty` | The Tasks place with no tasks | M12, D06 |
| `library` | The Library, 6 docs | M04, D09 |
| `library-search` | The Library searched for "opaque" | M13, D10 |
| `library-empty` | The Library with no docs | Not drawn |
| `canvas` | A canvas open in the panel, with text | M05, D09, CW06 |
| `artifact` | An HTML artifact running inside a reply | CW06, CW M3 |
| `settings` | Settings, top: appearance and updates | M15, D12 |
| `settings-spend` | Settings, scrolled to Spend | M14, D11 |
| `settings-providers` | Settings, scrolled to Model providers | M15, D12 |
| `settings-sources` | Settings, scrolled to Download sources | Not drawn |

## Rules for the redesign agents

1. **Update the scenes in the same commit that changes a screen.** Scenes find things by their accessible names ("Library", "Show conversation panel", "Tasks"). When a slice renames or moves one, the scene fails with a plain locator error. Fix the scene, do not delete it.
2. **Keep a scene's `name` when its screen changes.** The before and after pictures then pair up by file name. Add a new scene for a new screen (Search, Spend and Settings as pages, `/tasks/<id>`, and so on).
3. **New data goes in `world.ts`, never in `apps/web/src`.** It must parse with the contract schemas. A new endpoint needs a line in `answer()`. Only GET is answered today; a scene that needs a write must add it.
4. **Treat under about 50 differing pixels as noise.** Two runs of the same build differed in 22 of 100 pictures, by at most 42 pixels each, all on rounded corners and focus rings. Nothing bigger moved.
5. **Desktop pictures are 900 px tall. The Figma desktop frames are 1024 px tall.** Compare layout, not exact height.

## What is not done

- **No comparison tool.** The pictures are for looking at. There is no pixel-diff and no pass or fail on appearance.
- **Not in CI.** CI still uploads only `apps/web/test-results/shots` (the 24 pictures the browser tests take).
- **Only two sizes.** The other 14 sizes in `e2e/form-factors.e2e.ts` (landscape phones, folds, iPads) have no picture here.
- **States with no scene:** offline, sign-in expired, failed load, a reply streaming, a reply that failed, the new-version banner, the monitor banner and hold, the gaming mark, spend warning and paused, an update on offer, a task stopping, the archived list, the list's view menu and row menu, rename and delete dialogs, the comments dock, the provider and source forms, and a filter or search that matches nothing.
- **The flaky test is not fixed.** `e2e/reload-safe.e2e.ts:205` is unchanged.
- **The workspace baton is not updated.** `07-projects/32-warpcore/SESSION-STATE.md` still shows 2026-11-08.
- **Nothing was pushed or deployed.**

## Surprises, and what the spec got wrong

1. **`?settings=spend` does not exist.** The spec says Settings opens from `?settings=spend|providers`. Only `?settings=providers` is read from the address (`settings/open-settings.ts`, for the return from a provider's sign-in). Spend opens only from inside the app.
2. **"The machine's own Chrome" is Playwright's Chromium here.** `/usr/bin/google-chrome` is a 3-line wrapper that runs `/opt/pw-browsers/chromium` (Chrome for Testing 153) with `--no-sandbox`. So the repo's `channel: "chrome"` works as it is. No `executablePath` and no `playwright install` are needed.
3. **The flake did not show.** The spec saw 333 of 334. Both full runs here were 334 of 334. The browser tests took about 4 minutes here, not 5.
4. **Each browser-test run clears `apps/web/test-results` first.** So the 24 pictures the spec mentions are only ever from the last run, and `pnpm check` also clears `test-results/screens`. Use `--out`.
5. **On a phone, a task's question is two sheets.** The question opens as its own bottom sheet on top of the panel sheet, and the same question shows behind it (see `task-question-phone-*.png`). The spec does not mention it. It matters for the Needs You pattern.
6. **A canvas will not open without a sync server.** The Docs reader (slice 6) needs the same Hocuspocus set-up the `canvas` scene has, and its text has to be typed in or seeded through the sync server.
7. **The browser tests' logs are full of `http proxy error`.** `vite preview` passes `/api` on to port 8787, and most tests do not fake `/api/monitor/attention` or `/api/tasks?state=needs_you`. It is harmless noise, not a failure.
8. **The README is behind the code.** It still says "Status: W0 — skeleton" and lists 4 paths. The repo has 9 apps and working chat, docs and tasks.
9. **A test-only change still publishes a web image.** `deploy/release/plan.sh` hashes all of `apps/web`, so once `66b54f0` reaches `main`, CI publishes a new web image with an identical app in it, and servers will be offered an update. The coordinator should expect it.
