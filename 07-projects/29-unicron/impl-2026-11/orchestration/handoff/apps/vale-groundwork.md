# Vale groundwork: screenshot harness, baseline, and Unicron 0.24

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-13. For the agents who rebuild Vale next. Follow the commands as written. Picks up from an earlier agent that a usage limit stopped mid-task._

## Summary

- **Done:** one command, `pnpm shots`, takes a picture of every main screen (296 pictures). The baseline is saved. Vale is on `@unicron/ui` 0.24.0 and `@unicron/tokens` 0.16.0. Every check that can run here is green.
- **Repo:** `/home/user/Vale`, branch `claude/keen-ritchie-q2hgb2`, two new commits on top of `c6f1d92` (`origin/main`). **Not pushed.**
  - `d1ccce6` Screenshots of every screen from one command (ADR-0079)
  - `2887e40` unicron 0.24: current again before the redesign; selects make room for 16 px text (ADR-0080)
- **Baseline pictures:** `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/before/vale/` (296, at `c6f1d92`, Unicron 0.16).
- **The redesign's starting point:** `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/before/vale-unicron-0.24/` (296, at `2887e40`). Compare redesign work against this set.
- **The lockfile's `@snds/dsa` entries are exactly as on `origin/main`** in both commits (the importer entry and all 56 blocks only dsa brings in). A frozen install of everything else passes.
- **Not started:** the redesign. Nothing from slices 2 to 11 was begun.

## What I inherited, and what I did with it

| Inherited | Verdict | What I did |
|---|---|---|
| `package.json` + `pnpm-lock.yaml`: `playwright-core` 1.63.0 as a root dev dependency | Sound. 1.63.0 matches the Chromium in `/opt/pw-browsers` (revision 1243) | Kept. Proved the dsa entries unchanged and the rest frozen-install clean |
| `tools/screenshots/shots.mjs`, `scenes.mjs` (75 scenes) | Sound. Two of its runs were already deterministic | Kept the scenes as they were. Fixed a lint warning and made a relative `--out` mean the folder you typed it in. Added `README.md` (it was referenced but missing), the `pnpm shots` script, the `.gitignore` line, ADR-0079, and the README and architecture lines |
| `scratchpad/tools/vale/upnpm.sh`, `lock_dsa.py` and their snapshots | Sound. A round trip leaves the lockfile byte-identical | Used as they are. Added stronger checks beside them (below) |
| No baseline pictures | — | Took them |

## What changed in the repo

**Commit `d1ccce6` (harness, no app code):**

| File | What it is |
|---|---|
| `tools/screenshots/shots.mjs` | The runner: builds `apps/web`, serves `dist` on a free local port, drives Chromium through `playwright-core`, one picture per scene, size and theme. |
| `tools/screenshots/scenes.mjs` | The 75 scenes. Each reaches its screen by the names on screen. |
| `tools/screenshots/README.md` | How to use it, in 8 lines. |
| `package.json` | `"shots": "node tools/screenshots/shots.mjs"` and the `playwright-core` dev dependency. |
| `.gitignore` | `tools/screenshots/out/`. |
| `docs/decisions/0079-screenshots.md`, `docs/architecture.md`, `README.md` | The ADR, its index row, the repo-layout line, one line under "Getting started". |

How it works:
- The app's real UI code runs on the in-memory demo data a plain browser already gets (`apps/web/src/core/demo*.ts`). Nothing was added to product code.
- Any request that leaves the machine, any page error, or a screen that never settles fails that picture. The command then exits non-zero and names the picture.
- The clock is fixed at Thursday 2026-11-12 09:16 in Los Angeles, in `en-US`. Motion is off.
- Desktop is 1440 × 900, phone is 390 × 844 with touch, both at 1×. Light and dark set both the browser's color scheme and the app's own `theme` key (next-themes).

**Commit `2887e40` (Unicron 0.24):**

| File | Change |
|---|---|
| `apps/web/package.json`, `pnpm-workspace.yaml` | The two tarball URLs: ui 0.16.0 → 0.24.0, tokens 0.10.0 → 0.16.0. |
| `pnpm-lock.yaml` | The two unicron entries, plus `react-resizable-panels` 4.14.8 (new in ui 0.17). Integrity hashes match Warpcore's lockfile. |
| `components/editor-frame.tsx`, `features/mail/composer.tsx`, `features/calendar/booking-links.tsx` | `p-0` → `[--c-dialog-padding:0]` on `DialogContent`, as ui 0.17 asks. No pixel moved. |
| `features/oauth-sign-in.tsx`, `features/ai-settings.tsx` | `Spinner aria-hidden`: each sits in a `role="status"` that already speaks, and the 0.23 Spinner says "Loading" itself. |
| `features/grammar.tsx` | Swipe selects `w-56` → `w-56 shrink-0`. On a phone they had cut "Same as a short swipe" short. |
| `features/calendar/event-editor.tsx` | Time zone select `max-w-[60%]` → `max-w-[70%] pointer-fine:max-w-[60%]`. On a phone it had cut "Yours · Los Angeles (PST)" short; with a mouse it is unchanged. |
| `docs/decisions/0080-unicron-0-24.md`, `docs/architecture.md` | The ADR and its index row. |

What the bump changed on screen: **no desktop picture changed** (at most 39 pixels, a shade apart, which is noise). **62 phone pictures changed** (31 scenes, both themes). In every one, the only change is select text and the ⌘K search field at 16 px instead of 14 px (ui 0.18 keeps them at 16 px on touch so iOS doesn't zoom). I looked at 15 of the 31 scenes side by side, and the diff's boxes for the rest sit on a select or the ⌘K field; the two cut-off selects were the only breakage, and both are fixed.

Ratchet, counted by reading the source: **208 className overrides, 2 style overrides, 0 spread props, 16 raw elements**, equal to `.dsa/baseline.json`, before and after both commits.

## Starting state (on `c6f1d92`, a clean export of HEAD)

Node 22.23.4, pnpm 10.28.0. Web steps on a clean export, Rust steps on another clean export with build output outside the repo.

| Command | Result | Time |
|---|---|---|
| `pnpm install --frozen-lockfile` | **Fails**: `ERR_PNPM_FETCH_403` on `codeload.github.com/snds/dsa/tar.gz/a9343c1…` | 1 s |
| `upnpm.sh <dir> install` (the helper) | Pass. `package.json` and `pnpm-lock.yaml` byte-identical afterwards | 2 s |
| `pnpm typecheck` (`tsc -b`) | Pass | 21 s |
| `pnpm lint` (`oxlint`) | Pass | 1 s |
| `pnpm build` | Pass (the usual chunk-size warning, and Vite's note about `__dirname` in `vite.config.ts`) | 21 s |
| `pnpm --filter web build:demo` | Pass | 20 s |
| `pnpm --filter notes-relay test` | Pass, 18 of 18 | 4 s |
| `pnpm ds:ratchet` | **Cannot run here** (dsa can't be installed, and this task forbids cloning it). Counted by reading: 208 / 2 / 0 / 16, equal to the baseline | — |
| `cargo test -p pim-core` | Pass: 252 passed, 3 ignored | 126 s |
| `cargo test -p vale-push-relay` | Pass: 6 passed, 1 ignored | 79 s |
| `cargo clippy -p vale-push-relay --all-targets -- -D warnings` | Pass | 65 s |
| `cargo test -p pim-app -p vale-gateway` | Pass: 38 passed | 149 s |
| `cargo clippy -p pim-app -p vale-gateway --all-targets -- -D warnings` | Pass | 22 s |
| `cargo check -p vale-shell` (after `mkdir -p apps/web/dist && touch apps/web/dist/index.html`) | Pass | 98 s |
| Browser tests | **None exist in the repo** | — |
| CI `images`, `mail-integration`, `jmap-integration`, `release-main` | Not run: Docker's daemon is off and containers can't use the proxy; Dovecot needs an apt install; Stalwart needs a GitHub release download; the release needs macOS and Windows runners and secrets. None of them touch the web UI | — |

My two commits change no Rust file, so the Rust results stand for `2887e40` too.

## Commands from now on

Run everything from `/home/user/Vale`. Copy the paths whole.

**Install** (never `pnpm install` directly: it fails on dsa, and a partial install can rewrite the lockfile)

```sh
/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/tools/vale/upnpm.sh /home/user/Vale install
```

- To add or change a dependency, pass the pnpm arguments through the same helper: `…/tools/vale/upnpm.sh /home/user/Vale --filter web add <package>@<exact version>`.
- The helper takes dsa out, runs pnpm, then puts dsa's `package.json` line and lockfile blocks back and checks them. `node_modules` ends up without `@snds/dsa`, so `pnpm ds:ratchet` never runs here; use the check below.

**Check (before every commit)**

```sh
/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/bin/check.sh /home/user/Vale > /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/logs/check.txt 2>&1; echo "exit=$?"; cat /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/logs/check.txt
```

- Gate on `exit=0`. Never pipe the script: a pipe hides its exit code.
- It runs, in order: `pnpm typecheck`, `pnpm lint`, `pnpm --filter web build:demo`, `pnpm build`, `pnpm --filter notes-relay test`, the ratchet counted by reading, and, when any manifest or the lockfile differs from `origin/main`, the lockfile proof. About 35 seconds. Each step's log is `…/vale-gw2/logs/check-<step>.log`.
- **The ratchet by reading** (`vale-gw2/bin/count-overrides.cjs`) counts what dsa counts: `className` and `style` on elements imported from `@unicron/ui` (not inside another element's prop), spread props on them, and plain `<button>`s. On `c6f1d92` it gives exactly the baseline (208 / 2 / 0 / 16), and one added `className` makes it 209. It fails when any count is above `.dsa/baseline.json`. It does **not** count look-alikes: a new local component named or shaped like a Unicron one will still fail CI. When a count goes down, lower `.dsa/baseline.json` by hand in the same commit (keep its `dsaVersion`), and say "208 → N" in the ADR, as the repo does.
- **The lockfile proof** (`vale-gw2/bin/frozen-check.sh`) confirms dsa's lines are exactly `origin/main`'s, then runs `pnpm install --frozen-lockfile` on a copy of the manifests with only dsa removed. I checked that it fails on a mismatched version.
- **Rust**, only if a slice touches `crates/`, `apps/gateway` or `apps/web/src-tauri`: the six cargo commands above, with `CARGO_TARGET_DIR` in the scratchpad and `CARGO_INCREMENTAL=0` (the build output reached 6.2 GB; delete it afterwards, the disk had under 10 GB free). The script I used is `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/rust.sh` (it exports `c6f1d92`; change the commit).

**Screenshots (after every slice)**

```sh
pnpm shots --out /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale > /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/logs/shots.txt 2>&1; echo "exit=$?"; tail -4 /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/logs/shots.txt
```

- About 3 minutes 15 seconds for all 296: it builds the web app first, so the pictures are of your working tree. Exit non-zero means a picture failed; the log names it and says why.
- A subset: `pnpm shots --out <folder> -g calendar` takes every scene whose name contains "calendar". `--size phone` or `--theme dark` narrow further. `--no-build` reuses `apps/web/dist`. `pnpm shots --list` prints the scene names.
- **Do not run `pnpm shots` and `check.sh` at the same time.** Both write `apps/web/dist` (the demo build replaces it for a moment).
- Compare with the starting set:

```sh
python3 -I /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/bin/diff.py /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/before/vale-unicron-0.24 /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale --min 100
python3 -I /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-gw2/bin/pair.py <before-folder> <after-folder> <out-folder> mail-inbox-phone-dark.png …
```

  `diff.py` lists each picture that differs, by how many pixels and where. `pair.py` writes before | after | the differing pixels in red, side by side, to look at.
- **Treat under 100 differing pixels as noise.** Two runs of one build: 289 identical, 7 differing by at most 86 pixels, each by a shade.
- Picture names: `<scene>-<desktop|phone>-<light|dark>.png`. Desktop pictures are 900 px tall; the Figma desktop frames are 1024. Compare layout, not height.
- The browser: `playwright-core` finds `/opt/pw-browsers` here. If a session lacks `PLAYWRIGHT_BROWSERS_PATH`, it falls back to `/usr/bin/google-chrome`, a wrapper around the same Chromium; or set `VALE_SHOTS_CHROME=/opt/pw-browsers/chromium`. Never run `playwright install`.

## The 75 scenes and the nearest Figma frames

| Scenes | What they show today | Nearest Figma frames |
|---|---|---|
| `mail-inbox` | All inboxes, Inbox lane | M01, D01 list |
| `mail-unread`, `-starred`, `-snoozed`, `-waiting`, `-team`, `-archive`, `-screener`, `-newsletters` | The other lanes and filters | M05 / D01 folders (as lanes) |
| `mail-scheduled` | An empty lane (the demo has no scheduled mail) | M06, D04 (nearest) |
| `mail-conversation`, `mail-attachments`, `mail-html`, `mail-invitation` | A thread, attachments, an HTML message, an invitation | M02, D01 detail |
| `mail-summary` | The AI summary (the demo answers for a local model) | M02 / D01 summary block |
| `mail-sender` (phone only) | The sender panel | Not drawn |
| `mail-reply`, `mail-compose`, `mail-send-later`, `mail-send-later-time` | Reply, compose with a recipient, send later | M03, D02 |
| `mail-search`, `mail-search-none` | Search "cabin"; a search with no results | M04, D03 |
| `mail-snooze-menu`, `mail-archived-toast`, `mail-attachment-preview`, `mail-unsubscribe`, `mail-share`, `mail-split-new`, `mail-team-open-link` | Menus, the Undo toast, dialogs | Not drawn (toast → status strip) |
| `calendar` | Week from tablet up, agenda on a phone | D06, M08 |
| `calendar-agenda`, `calendar-day`, `calendar-week`, `calendar-month` | Each view | M08, D07 list, D06; month not drawn |
| `calendar-event`, `calendar-event-new` | Event detail, new event | M09, D07; M10, D08 |
| `calendar-calendars` (phone only), `calendar-add-calendars` | The calendars list, add holidays | D06 sidebar group |
| `calendar-find-time`, `calendar-quick-add`, `calendar-plan-task`, `calendar-booking-link`, `calendar-booking-page` | Planning, quick add, tasks, booking links | Not drawn |
| `contacts`, `contacts-person`, `contacts-edit`, `contacts-new` | List, person, edit, new | M11, M12, M13; D09, D10 |
| `contacts-smart-group` | New smart group | D09 groups |
| `contacts-share`, `contacts-duplicates`, `contacts-restore` | Share, duplicates, restore | Not drawn |
| `notes`, `notes-note` | List, a checklist note in a color | M14, M15, D11 |
| `notes-smart-folder` | New smart folder | D11 folders |
| `notes-cards`, `notes-map`, `notes-note-actions`, `notes-share`, `notes-lock`, `notes-link`, `notes-sketch`, `notes-import`, `notes-sync`, `notes-quick-note` | Cards, map, the note menu and its dialogs, import, sync, quick note | Not drawn (note menu → M15 overflow) |
| `settings`, `settings-accounts`, `-signatures`, `-mail`, `-calendar`, `-shortcuts`, `-ai`, `-phone` | The settings page and each section the demo shows | M16, D12 |
| `command-menu`, `keyboard-shortcuts`, `mini-calendar` | ⌘K, the `?` list, the menu-bar window | Not drawn |

Figma frames with no scene, because the app can't show them today: M05 folders sheet, M07 / D05 sync error, States 01 swipes (a gesture), States 02 scrolled, States 03 quick create, States 04 loading. Add their scenes when a slice builds them.

## Rules for the redesign agents

1. **Fix a scene in the same commit that changes its screen.** Scenes find things by accessible name ("Apps" navigation, "Accounts and settings", "Search mail", "New event", the `Inbox` list). When a slice renames or moves one, the scene fails with a locator error. Fix the scene; never delete it.
2. **Keep a scene's `name` when its screen changes,** so before and after pair up. Add a scene for each new screen or state (folders sheet, search state, sync banner, quick create, scrolled).
3. **Sample data stays in `apps/web/src/core/demo*.ts`** (a hot file: slice 11's owner only). A scene types only its own text.
4. **ADR numbers:** 0079 and 0080 are taken. The next free number is **0081**. Give parallel agents their numbers up front.
5. **`pnpm-lock.yaml`, `package.json`, `pnpm-workspace.yaml` change only through the helper,** and `check.sh` must pass its lockfile step.

## What is not done

- **Nothing is pushed.** The practice is a PR that Sean merges; pushes go through `https://github.com/snds/Mailbird` (the baton).
- **`pnpm ds:ratchet` itself never ran.** The counts are by reading, calibrated to the baseline; CI runs the real tool. Look-alikes aren't counted here.
- **`@snds/dsa` is still a codeload git dependency.** The spec's slice 0 wanted it moved to a release tarball; this task said to keep its entries exactly, so it stays, and every install here needs the helper.
- **No pixel comparison in the repo, and the harness is not in CI.** The diff tools live in the scratchpad. CI only installs `playwright-core`.
- **States the demo can't reach have no scene:** sync errors, loading, an empty inbox, the gateway's sections (Gateway updates, Team members), the desktop app's About. Two sizes only: no landscape, tablet or fold.
- **The spinner change was not heard with a screen reader.** It was checked by reading the 0.24 `Spinner` and `Icon` source.
- **The workspace baton** (`07-projects/24-vale/SESSION-STATE.md`) is not updated; its Live handoff still names `e1a70af`.
- **CI jobs not run here:** `images`, `mail-integration`, `jmap-integration`, `release-main` (reasons in the table above).

## What the spec got wrong, and surprises

1. **"The jump to current alone needs no code change."** It needed two. On a phone, selects and the ⌘K field grow from 14 to 16 px (ui 0.18), and two selects then cut their words short. Desktop is untouched. The spec's list of what changes on screen doesn't mention this at all.
2. **The ui 0.18 note says `Input` and `Textarea` stay at 16 px on touch. In the 0.24 package they don't:** both still read `text-base md:text-sm`, so a touch tablet (768 px and up) gets 14 px and iOS can still zoom. Only `NativeSelect` and `CommandInput` use the new `pointer-fine:text-sm`. That's a Unicron gap for every app, worth raising there.
3. **The Spinner's double announcement is in two places, not one.** The spec named `ai-settings.tsx`; `oauth-sign-in.tsx` also puts the spinner inside a `role="status"`.
4. **The dialog footers are 18 files, not 7:** 7 use `DialogFooter` and 11 more use `DialogActions`, which renders one. None of them is in the three `p-0` dialogs, so nothing broke.
5. **The screenshot plan.** The spec proposed one shot per Figma frame through `/opt/node22/lib/node_modules/playwright` and `channel: "chrome"`. The harness instead covers every screen the app has today (75 scenes), with `playwright-core` pinned in the repo, so it runs on any machine after an install.
6. **The ratchet needs no clone to check.** Counting from the source matches dsa's numbers exactly (dsa skips elements inside a prop such as `icon={<Icon />}`; without that rule the count is 231, not 208).
7. **Smaller:** the Vite build warns that `vite.config.ts` uses `__dirname`, which Vite's future native config loader won't support. Harmless today.
