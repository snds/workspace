# Synapse groundwork: screenshots, a real accessibility gate, Unicron 0.24

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-13. For the agents who rebuild Synapse next. Follow the commands as written._

## Summary

- **Done:** `npm run shots` pictures every screen (55 states, 220 pictures). `npm run a11y` now checks the screens, not the sample's dialog in front of them. Unicron is on ui 0.24.0 and tokens 0.16.0, with the `--success-surface` collision resolved. Plan 17 is written as a draft with 21 questions for Sean. Every check is green.
- **Repo:** `/home/user/synapse`, branch `claude/keen-ritchie-q2hgb2`, three new commits on top of `e776479`. **Not pushed.**
  - `1ec00fa` the screenshot tool, the shared screen list and walker, the accessibility gate's walk, and the two faults it found.
  - `488e7c4` Unicron 0.24.0 / tokens 0.16.0; the app's `success-*` pair becomes `positive-*`.
  - `3c637f0` `docs/plan/17-redesign-2026-11.md`.
  - Each commit was checked on its own: `1ec00fa` in a separate worktree on Unicron 0.22 (build, tests, ratchet, a11y all pass), and the tip in the repo.
- **Baseline:** 220 pictures plus `shots.json` in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/before/synapse/`, taken at the tip `3c637f0`. 220 of 220, no failures.
- **Not started:** the redesign. No screen was redesigned. No decision row was written.

## What I inherited, and what I did with it

The earlier agent left a working harness but stopped mid-task. What I found:

| Left behind | State | What I did |
|---|---|---|
| `scripts/headless.mjs`, `screens.mjs`, `shots.mjs` | Sound. 221 pictures, none failed. | Kept. Added a shared `walk()` so a11y and shots reach screens the same way. Fixed two bugs (below). |
| `scripts/a11y.mjs` | Refactored onto the shared files, but still opened each screen in a new document and **never answered the sample's dialog**. | Moved it onto `walk()`. |
| `screens.mjs` list | Grew from 37 to 53 screens. One route was stale. | Kept the 53. Fixed the stale route. |
| `scripts/.probe-a11y.mjs` | Scratch. | Deleted. |
| `docs/plan/17-redesign-2026-11.md` | Its §6 said the bump and the two a11y fixes were built. **None of it was in the tree.** `package.json` was still on 0.22 / 0.14. | Built what it described. Rewrote §6 from what I measured. Added the links to the undrawn brief and the cross-app decisions. |
| The baseline pictures | 220 good pictures, but taken on Unicron 0.22, with the stale route. | Kept them as the pre-bump reference in `.../scratchpad/shots/synapse-pre-bump-e776479/`. Retook the baseline at the tip. |

## What changed

| File | What |
|---|---|
| `app/scripts/shots.mjs` | The picture tool. Builds the working tree into a temp folder, serves it with `vite preview`, and drives Chrome over the DevTools protocol. Fixed clock (2026-11-12 14:26 Los Angeles), time zone and locale, so dates read the same each run. |
| `app/scripts/screens.mjs` | The one list of screens (`SCREENS`), plus `INTERRUPTIONS`: what the sample puts in front of the app on every page load, and how to answer it. |
| `app/scripts/headless.mjs` | The browser: `launch`, `show`, `go`, `settle`, `arrive`, `walk`. |
| `app/scripts/a11y.mjs` | Same gate rules as before (WCAG 2.2 A/AA, APCA Bronze). Now walks with `walk()`, and fails when a screen can't be reached. |
| `app/package.json`, lock | `shots` script. Unicron URLs at ui 0.24.0 and tokens 0.16.0, in all three places. Lock refreshed with npm 11, so only the two packages changed. |
| `app/src/app-extension.css` + 12 components | `--success-surface` / `--success-text` became `--positive-surface` / `--positive-text`. Classes `bg-positive-surface` and `text-positive-text`. Same values. |
| `app/src/components/ProjectsView.tsx` | The two blocks of lines to paste now use `text-foreground`. They were Lc 70.9 against a floor of 75. |
| `app/src/components/settings/IntegrationsSection.tsx` | List rows now have `role="listitem"`, as every other `ItemGroup` in the app does. |
| `app/README.md` | A "Screenshots" section. Versions corrected (it said ui 0.8.1, tokens 0.7.0, 3 class overrides). |
| `.gitignore` | `/app/.shots/`. |
| `docs/plan/17-redesign-2026-11.md` | The plan (slice 0). Every open point is a question for Sean. It links `app-synapse-undrawn.md` and `cross-app-decisions.md`, and marks their picks as proposals that stand until he answers. |

## Starting state (on `e776479`, before any of my changes)

Node 22.23.4, npm 10.9.9, cargo 1.99.0. Checked in a clean worktree of `e776479`. Chrome is `/usr/bin/google-chrome`, a wrapper that runs `/opt/pw-browsers/chromium` (Chrome for Testing 153) with `--no-sandbox` as root. The scripts find it by themselves.

| Command | Result | Time |
|---|---|---|
| `npm ci --no-audit --no-fund` | Pass | 14 s |
| `npm run build` | Pass (chunk-size warning only) | 14 s |
| `npm test` | Pass: 127 tests, 126 passed, 1 skipped | 2 s |
| `npm run ds:ratchet` | Pass: 2 / 0 / 0 / 3, no change | 11 s |
| `npm run a11y` | Pass: 37 screens × 2 themes, 0 serious or critical, 527 advisory APCA Silver notes. **But it was checking the dialog** (see Surprises 1). | 4 min 26 s |
| `cargo fmt --all --check` | Pass | 1 s |
| `cargo test -p sy-app` | Pass: 11 passed, both allow-list tests included. The system libraries are still installed (`libwebkit2gtk-4.1-dev`, `libxdo-dev`, `libssl-dev`, `libayatana-appindicator3-dev`, `librsvg2-dev`, `build-essential`). | 6 min 53 s cold |

## End state (tip `3c637f0`)

| Command | Result | Time |
|---|---|---|
| `npm ci --no-audit --no-fund` | Pass | 16 s |
| `npm run build` | Pass | 16 s |
| `npm test` | Pass: 126 passed, 1 skipped | 2 s |
| `npm run a11y` | Pass: **53 screens and 2 sample interruptions × 2 themes**, 0 serious or critical. 4,805 advisory Silver notes. 4 `heading-order` best-practice notes in Projects. | 1 min 42 s |
| `npm run ds:ratchet` | Pass: 2 / 0 / 0 / 3, no change | 11 s |
| `cargo fmt --all --check` | Pass | 1 s |
| `cargo test -p sy-app` | Pass: 11 passed | 12 s warm |
| `python3 scripts/name-ledger.py --self-test` and `python3 scripts/name-ledger.py` | Pass, "name ledger: OK" | 2 s |
| `python3 scripts/check-schemas.py` | Pass | 1 s |
| `python3 scripts/template-check.py --self-test` and `python3 scripts/template-check.py` | Pass, 11 files | 1 s |
| `npm run shots` | 220 of 220 | 4 min |

Not run: `cargo clippy`, `cargo test --workspace export_bindings`, `t3-check.py`, `t2-check.py`, `sy score`, the editor round trip. No Rust code changed.

## Commands from now on

Run them exactly as written. Logs go to the shared scratchpad.

**Install**

```sh
cd /home/user/synapse/app && corepack enable && COREPACK_ENABLE_DOWNLOAD_PROMPT=0 npm ci --no-audit --no-fund
```

**Check (before every commit), in this order**

```sh
L=/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/logs/synapse; mkdir -p $L
cd /home/user/synapse/app
npm run build > $L/build.log 2>&1; echo "build=$?"
npm test > $L/test.log 2>&1; echo "test=$?"
npm run a11y > $L/a11y.log 2>&1; echo "a11y=$?"
npm run ds:ratchet > $L/ratchet.log 2>&1; echo "ratchet=$?"
cd /home/user/synapse
cargo fmt --all --check; echo "fmt=$?"
cargo test -p sy-app > $L/cargo.log 2>&1; echo "cargo=$?"
python3 scripts/name-ledger.py > $L/ledger.log 2>&1; echo "ledger=$?"
```

- Every number must be 0. Gate on the exit code, never on a pipe (a pipe hides it).
- **Build before a11y, every time.** `npm run a11y` serves `app/dist/` as it finds it and builds only when there is none. Skip the build and it checks old code.
- If `npm run a11y` prints `NOT CHECKED <screen>`, the walk could not reach that screen. That fails the run. Fix the screen or its entry in `screens.mjs`. Never delete the entry.
- Add `cargo test --workspace export_bindings` and commit `app/src/generated/` when a Rust type the UI reads changes. After adding a method to `ALLOWED` in `app/src-tauri/src/lib.rs`, raise the array's count.

**Screenshots (after every slice)**

```sh
cd /home/user/synapse/app && npm run shots -- --out /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/synapse
```

- About 4 minutes. It builds the working tree first.
- Exit code 0 means every picture was taken. 1 means one failed; the line says which and why.
- Subsets: `--only "<text>"` (a screen's name or file name), `--viewport desktop|phone`, `--theme light|dark`. A subset run updates its own lines in that folder's `shots.json` and keeps the rest.
- Names: `<state>-<desktop|phone>-<light|dark>.png`. Desktop 1440×900, phone 390×844, both at 1×. Light and dark are the system setting the browser reports. The app follows it until someone picks a theme. After slice 2, light is stone and dark is graphite.
- Run shots and a11y one after the other, not together. They use different ports, but sharing the CPU makes their waits slower.

**Compare before and after.** The repo has no compare tool. A scratch one is here:

```sh
python3 -I /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/tools/pxdiff.py <before folder> <after folder>
```

It prints, for each picture, how many pixels differ and the largest change in a channel.

## Noise: what differs between two runs of the same code

I compared three full runs: before the bump, after it, and at the tip. Apart from the changes I meant to make, these were the only differences. Treat them as noise:

- Up to about 60 pixels with a channel change of 1. This is anti-aliasing, mostly in light.
- `the-workspaces-preferences-question-*`: sometimes shows the "Waiting for you" rail item. The agent's call is due 4 s after load, and the picture lands either side of it.
- `ask-first-an-agents-call-waiting-*`: the countdown reads 1:58 or 1:57. A toast may still be fading out.
- `command-palette-*`: the text caret blinks, and a scrollbar fades out. On the phone, this can touch about 4,300 pixels.
- `library-a-link-to-a-heading-*`: the arrival ring fades over 2.4 s.
- `home-desktop-light` lists a logged `favicon.ico` 404 in `shots.json`. The browser build has no favicon. It is harmless.

The 3D graph barely moved: at most 30 pixels, by 1.

## The 55 states and their nearest Figma frames

| States (file names without the size and theme) | Today | Nearest frames |
|---|---|---|
| `home` | Home | Overview M01 `42:45`, D01 `43:735` |
| `health-issues`, `health-an-issues-sheet` | Health | Checks M03 `42:392`, D03 `43:1292`; check detail M04 `42:657` |
| `health-waiting-fixes`, `health-a-waiting-fixs-sheet` | Health's fixes | Change review M02 `42:232`, D02 `43:1066` (undrawn brief Y-09) |
| `health-tools`, `health-a-tool-runs-sheet`, `health-create-and-import` | Health's other tabs | Not drawn (Y-10) |
| `harnesses`, `harnesses-a-harnesss-sheet` | Harnesses | M10 `42:1607`, M11 `42:1840`, D07 `43:2782` |
| `harnesses-recent-runs`, `harnesses-checks`, `harnesses-gates`, `harnesses-a-run-waiting-for-a-person` | Harnesses' tabs, a held run | Not drawn (Y-16) |
| `domains-and-skills`, `domains-and-skills-a-skills-sheet`, `a-skills-page` | Domains & skills | Skills M05 `42:693`, M06 `42:961`, D04 `43:1679` |
| `library`, `library-a-file-open`, `library-a-link-to-a-heading` | Library | Knowledge M08 `42:1198`, M09 `42:1463`, D06 `43:2334` |
| `graph`, `graph-a-nodes-sheet`, `graph-the-list` | Graph | Not drawn (Q1; Y-15) |
| `projects`, `projects-a-link-to-a-status-page-item` | Projects | Not drawn (Q1; Y-17) |
| `history`, `history-an-overrides-sheet` | History | Not drawn (Q1; Y-22) |
| `settings-personas-and-access` | Settings › Personas | Personas M12 `42:1888`, D08 `43:3137` |
| `settings-agent-apps`, `settings-an-agent-apps-sheet` | Settings › Agent apps | Agents M13 `42:2021`, D09 `43:3393` |
| `settings-general` (Profile), `settings-workspace-setup` (Upkeep), the other 12 `settings-*` | Settings, all 16 sections | Settings M16 `42:2440`, D12 `43:4083` |
| `command-palette` | ⌘K palette | Search D11 `43:3753` (Q6) |
| `import-ready-to-scan`, `import-the-review`, `import-a-findings-sheet`, `import-into-this-workspace`, `create-the-first-step` | Import, Merge, Create | Not drawn (Y-23 to Y-25) |
| `the-workspaces-preferences-question` | Sample's first dialog (D149) | Not drawn |
| `ask-first-an-agents-call-waiting` | Ask first sheet (D199) | Not drawn (Y-26) |
| `an-address-with-no-place` | `PlaceView` | Not drawn |

Two names are older than their sections: `settings-general` is Profile, and `settings-workspace-setup` is Upkeep. They were kept so the a11y history and the pictures still pair up.

**The phone pictures are the desktop layout at 390 px.** The app has no narrow layout, and the window cannot go under 960 px. Text overlaps and the page scrolls sideways. That is the honest state today, not a broken picture.

## Rules for the redesign agents

1. **A new screen goes into `SCREENS` in `app/scripts/screens.mjs`, once.** It then gets the a11y gate and the pictures. Give it sample data in `app/src/mock/`. A screen with no sample answer breaks the browser build, a11y and shots.
2. **Keep a state's `name` when its screen changes**, so before and after pair up by file name. Add a new entry for a new screen. Never delete an entry to make a run pass.
3. **The interruptions depend on today's words and markup.** `INTERRUPTIONS` waits for a dialog button reading "Keep this app's", a toast button "Review", a "Deny" button, and a sheet titled "Waiting for your answer" with `data-slot=sheet-close`. The undrawn brief moves Ask first into a dialog (its §6.1, row 11), and cross-app §2 moves it onto `AgentPrompt`. **The slice that changes either one must update `INTERRUPTIONS` in the same commit.** Otherwise a11y and shots fail with "something still covers the app". That is the intended failure. Do not loosen `COVERED` or the walk.
4. **Keep the "Sample" marking. Never copy Figma's example numbers into code.**
5. **Desktop pictures are 900 px tall. The Figma desktop frames are 1024 px tall.** Compare layout, not height.
6. **Lockfile changes:** run `npx -y npm@11 install` in `app/`, not the container's npm 10. The lock was written by npm 11 (CI uses Node 24). npm 10 deletes the `libc` field from about 27 entries.

## What is not done

- **Not pushed.** The workspace baton (`07-projects/26-synapse/SESSION-STATE.md`) is not updated.
- **No decision rows.** R1 to R9 in plan 17 wait for Sean. Plan 17 is not added to `07-roadmap.md` or `03-app-experience.md`. It is a draft.
- **Q19, status roles:** the app still uses its own warning, info and positive colours. It has not moved onto Unicron's `attention`, `running` and `success`.
- **Q20, spinners:** Unicron's announced spinner is left as it ships. Of the 59: 34 sit beside their own words; 23 replace an icon while work runs (21 inside buttons, so the button reads "Loading Apply"); 1 is hidden by hand (refresh); 1 is named "Fixing".
- **Optional swaps:** the spec's optional Unicron swaps were not made. `Progress` could replace the local `Progress.tsx`. `indicator` could replace `CountBadge`. `AgentPrompt` could replace `WaitingCall`. `StatusOrb` could replace `RunBadge`.
- **Motion:** not checked by eye. No screen at rest shows a spinner or skeleton. Reduced motion was not pictured.
- **No 844×390 picture.** Cross-app §14 asks for one. It is one more line in `VIEWPORTS` in `shots.mjs`.
- **No compare tool in the repo, and pictures are not in CI.** The a11y walk is in CI already, because `npm run a11y` is.
- **States with no picture:**
  - the workspace switcher and profile menus;
  - a Create step after the first;
  - an empty workspace;
  - a failed load;
  - an update on offer;
  - the quit guard;
  - the cost check before Fix with an agent.
- **Commit identity:** the commits are by "Claude <noreply@anthropic.com>", the container's git config. The README says the `snds` identity comes from the remote URL on Sean's machines. I did not change the config.

## Surprises, and what the spec got wrong

1. **The a11y gate mostly checked one dialog.** The sample raises the preferences question on every page load, and `a11y.mjs` opened every screen in a new document without answering it. Base UI makes the page inert behind a modal, so axe skipped it. On every screen without a sheet of its own, the gate measured only the dialog. The spec's "pass: 37 screens × 2 themes" was true, and nearly meaningless. Walking the real screens found two gate failures at once (Projects contrast, Integrations list roles). The advisory notes went from 527 to 4,805.
2. **A screen in the a11y list was stale.** "Harnesses: a run waiting for a person" pointed at `run-98163414cc31b57a`. The sample replaced that run later. So it showed Harnesses with nothing open, and nobody noticed. It now uses `run-c517c0ba11a5a24b`, the sample's held run.
3. **The `--success-surface` collision was latent, not visible.** The spec says the app's value would override Unicron's "for Unicron's own components (the new Progress, StatusOrb)". In ui 0.24 no component reads `--success-surface`; Progress and StatusOrb read `--success` and `--success-foreground`. The rename still mattered, because any later Unicron use or a `bg-success-surface` class would have taken the app's value. Pictures before and after the bump differ only by noise. No token value and no style rule changed between 0.14/0.22 and 0.16/0.24; both only grew.
4. **The Spinner count:** the spec's "71 lines in 19 files" counts imports. There are 59 `<Spinner` uses in 19 files.
5. **Plan 17 had claimed work that was never in the tree.** It said the bump, the rename and the a11y fixes were built. None were. §6 now says only what was measured.
6. **The README was further behind than the spec says.** Besides 0.8.1 and 0.7.0, it said the ratchet baseline holds 3 class overrides. It holds 2, plus 3 look-alikes.
7. **The a11y gate is faster now.** It takes 1 min 42 s for 110 states, against 4 min 26 s for 74. It opens one window per theme instead of a document per screen. Whether that is the check Sean wants is Q21 in plan 17.
8. **Chrome is not WebKit.** The Mac app renders in WebKit, and the repo has `scripts/webkit-shot.swift` for that. It needs a Mac. These Chrome pictures and the a11y run cannot catch WebKit-only faults. The script's own note says Unicron's icons once drew nowhere in WebKit while every Chrome check passed. Run it on the Mac before shipping slice 2 (fonts and icons).

## Orchestrator note (2026-11-13, 23:10 UTC): disk

The disk ran low (1.8 GB free), so `/home/user/synapse/target` (9.9 GB of Rust build cache) was
deleted. This rebuild changes the interface only, so **do not run `cargo` steps** (`cargo fmt`,
`cargo test -p sy-app`, clippy, `export_bindings`) unless a slice changes a file under `crates/` or
`app/src-tauri/`. CI runs them on the pull request. If a slice must touch Rust, set
`CARGO_TARGET_DIR` to a folder in the scratchpad and `CARGO_INCREMENTAL=0`, and delete the folder
when the slice is done. A cold build adds about 8 GB.

## Orchestrator note (2026-11-14): the name ledger

CI runs `python scripts/name-ledger.py` and fails when a new or changed file names the product and
is not in `brand/name-ledger.json` (it failed on plan 17). After adding or renaming any doc or
source file that says "Synapse", run `python3 scripts/name-ledger.py`; if it reports `untracked`,
run `python3 scripts/name-ledger.py --write`, read the diff, and commit `brand/name-ledger.json`
with the slice. Add this to every slice's checks.
