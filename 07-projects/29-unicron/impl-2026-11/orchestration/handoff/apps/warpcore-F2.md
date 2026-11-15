# Warpcore F2: Unicron 1.0 pre-release, Warpcore's theme, Geist and Carbon icons

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice F2 of the Warpcore rebuild. An earlier run of this slice was cut off by an account limit; this run reviewed its uncommitted work, kept it, finished the slice and committed._

## Summary

- **Done.** One commit, `b48d5cf`, on `claude/keen-ritchie-q2hgb2` in `/home/user/warpcore`, on top of `d73562e`. **Not pushed.**
- **Versions:** `@unicron/ui` 1.0.0-pre.2 and `@unicron/tokens` 1.0.0-pre.2, from `vendor/unicron/` (byte-identical to the two files in the scratchpad's `prerelease/`). Carbon icons 11.92.0 arrive inside the UI package.
- **`pnpm check`:** exit 0. Unit tests: web 206, api 636 (1 skipped), contracts 55, monitor 86, sandbox 82. The DSA ratchet ran here and passed. **335 of 335** browser tests (one more than before; see "Tests changed"). Log: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/wc/f2-check.log`. The run used `WARPCORE_E2E_PORT=5791`.
- **Pictures:** 100, in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/f2/`. Before-and-after sheets: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/wc/f2-sheets/`.
- **No pictures for Sean.** These are still the old screens, on new parts.

## What was built

No screen was redesigned. Every one of the 25 scenes keeps its layout and now draws with Unicron 1.0.

| Part | What changed |
|---|---|
| Install | Both tarballs in `vendor/unicron/`. `apps/web/package.json` names them with `file:../../vendor/unicron/…`. The override in `pnpm-workspace.yaml` is `file:./vendor/unicron/unicron-tokens-1.0.0-pre.2.tgz`. pnpm resolves that path from the repo root: a fresh checkout installed with `--frozen-lockfile --offline` and got one copy of the tokens. The swap line from the contract is in `pnpm-workspace.yaml` and in the commit message. |
| Images | `deploy/Dockerfile` copies `vendor` before `pnpm fetch`. `deploy/release/plan.sh` has `vendor` in `common`. |
| NOTICE | Unicron, Carbon icons (Apache-2.0) and Geist (OFL-1.1). |
| Theme | `<html lang="en" data-theme="warpcore">`. `theme.ts` only toggles `dark`; nothing removes `data-theme`. |
| First paint | `#eff0f5` (stone) and `#18191d` (graphite). 1.0 keeps `--c-app-frame-edge` and points it at the ground, so `theme.ts` still reads it and `install.e2e.ts` still catches drift. |
| Icons | The codemod rewrote 93 sites in 26 files. The rest were fixed by hand (list below). No `fill`, `weight`, `grade` or `opticalSize` is left. |
| Roles | Old primary used as ink is now ink: the spend bar (`bg-foreground`), a diff's hunk line (`text-foreground`), another device's cursor in a canvas (`--foreground`). Links are `text-primary-text`. A commented passage is `--primary-soft`. The selected row in the list is Unicron's own: primary-soft with the left edge. |
| `app-extension.css` | `--surface-slot` points at `--surface-ground`. Roles are declared once on the core's four selectors. The BlockNote overrides are re-pointed, and nothing else in the editor is touched. |
| Artifacts | `theme-snapshot.ts` also reads tokens from `.light` and `[data-theme]` blocks, so an HTML artifact gets the 1.0 roles as the page computes them. `artifacts.e2e.ts` checks for Geist Variable. |
| Mermaid | `mermaid-block.tsx` builds Mermaid's `base` theme from the 1.0 roles, as hex, and falls back to Mermaid's own theme when no stylesheet is loaded. |
| Sean's folder | `pnpm shots --sean` with no folder now writes to `apps/web/shots-sean/`, which git ignores (the orchestrator's note on F1). Keep passing `SHOTS_SEAN_OUT=/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/warpcore` for pictures in this run. |

## Removed parts and their stand-ins (F3 and F6 replace these)

Unicron 1.0 has no `AppFramePivot`, `AppFrameHeader`, floating `AppFrameNav` capsule, `AppFrameSidebar` (as a list) or `AppFrameDetail`. All stand-ins are in `apps/web/src/shell/shell.tsx`, in `Places`.

| Gone | Stand-in | Notes |
|---|---|---|
| Pivot column (desktop, tablet) | `AppFrameTopBar` with `AppLockup`, the three places and Settings | The places moved from the left edge to the top. This is close to what F3 draws. |
| Header (phone) | `AppFrameTopRow` with the lockup and Settings | **The signed-in address no longer shows in the phone header.** It is still at the foot of the conversation list and in Settings. |
| Nav capsule (phone) | `AppFrameBottomRow` | On a short screen the frame moves the row to its trailing column by itself. |
| `AppFrameNavItem` | `FloatButton` in a plain `<nav aria-label="Places">` | Not `TabBar`: the deprecated nav can't stand as a column, and its items don't draw the needs-you mark. |
| Count on Tasks | A needs-you square, with "N waiting for you" in the button's name | 1.0 draws a count as "01" but names it "1", which fails axe's label-in-name rule. See gaps. |
| `AppFrameSidebar` | `AppFrameList size="narrow"` | |
| `AppFrameDetail` | `AppFrameCompanion` | The `data-slot` is now `app-frame-companion-main`. |
| Header toggle group at tablet width | Gone: the top bar serves from 600 wide | |
| Fold (book pose) | `layout="phone"` on `AppFrame` when the panel sits across a fold | 1.0's desktop shell has gutters outside its fold grid. |

Three knobs in `app-extension.css` are also stand-ins, each with a comment: `--c-app-frame-scroll-edge` (0), `--c-app-frame-scroll-edge-solid`, and `--c-app-frame-beside` (25rem, the old panel width).

Other small changes forced by 1.0:

- "Skip to latest" is a `FloatButton`.
- The Settings sheet's body is inside `SheetBody`.
- The composer has one row on a short screen.
- A segmented `Progress` is told its segment count.
- `role="listitem"` wrappers came off where 1.0's rows carry the role themselves.

## Icon names the codemod could not map

It left 13 sites, all strings outside an icon attribute. Each was changed by hand:

- `tasks/trace.tsx`: `play_arrow` → `play`, `pan_tool` → `stop-sign`, `stop_circle` → `stop--outline`, `error` → `warning`, `block` → `error`, `check` → `checkmark`, `info` → `information`.
- `tasks/tasks.test.tsx`: the four gaming marks (`pause--outline`, `game--console`, `play`, `arrows--horizontal`).
- `reply` and `close` are the same word in Carbon.

Places use the names the frames show: `chat`, `task`, `document`, `settings`. The dry run is saved at `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/wc/f2-codemod.txt`.

## Budget raises

Each new number is the measured one plus the file's own margin (3% bundle, 25% phone). The commit carries a `Perf-budget-raised:` line.

| Budget | Was | Measured now | New |
|---|---|---|---|
| Initial JS (gzip KB) | 295.5 (measured 291.8) | 344 | 354.5 |
| Initial CSS | 25 (24.4) | 37.1 | 38.5 |
| All JS | 2176.5 (2132) | 2184.5 | 2250.5 |
| Phone first paint (ms) | 2850 (about 2400 here) | 2840 to 3136 over 8 runs | 3530 |
| Phone ready (ms) | 4410 | 3996 to 4648; over the old budget in 3 of 8 runs | 4650 |

The largest lazy chunk did not move. `vite.config.ts` is unchanged: `Icon` imports the map statically, so a separate chunk would still load with the app and still count.

## Tests changed

Tests outside the slice's listed paths changed because they named parts 1.0 removed. No test was deleted or skipped.

- `install.e2e.ts`: the two hex values. "The edges show the header's colour" became "the app's own ground": the body matches the frame's ground, and the top bar has no fill.
- `shell-columns.e2e.ts`: places are in the top bar, above the list and content. Three places, with Settings beside them, where the pivot held four buttons. The sideways-phone composer check is tighter (±20 px, was −80 to +40).
- `form-factors.e2e.ts`: `nav: "none"` became `"top"`, with real checks on the top bar. Float gap is 16 (was 12). Target width is now checked too, and Tasks is included.
  - **One assertion was reshaped; please check it.** "The reader keeps their place when a rotation rebuilds the layout" kept its exact `scrollTop === 400` check, but at iPad portrait to landscape, because that is the rotation that still rebuilds the layout. The open-Duo rotation no longer rebuilds anything in 1.0, so its test (new, hence 335) checks that the same message is still at the top after the text wraps again.
  - The landscape composer may be 48 px tall (was 44): one line of a 1.0 field.
- `conversation-panel.e2e.ts`, `tasks.e2e.ts`: slot names (`app-frame-companion-main`, `nav-mark` with `data-tone=needs-you`).
- Unit tests: the shell's places, icon names, `data-icon-name` in place of ligature text, "Deny in 01:30", and a wait for the half second 1.0's prompt ignores keys.

## Verification

All from `/home/user/warpcore`, on the final tree.

| Check | Result |
|---|---|
| `pnpm install`, then `pnpm install --frozen-lockfile` | Up to date, lockfile unchanged |
| Fresh checkout (a detached worktree of `b48d5cf`), `pnpm install --frozen-lockfile --offline` | Pass. ui and tokens both 1.0.0-pre.2, one tokens copy. Worktree removed. |
| `pnpm typecheck` | exit 0 |
| `rg 'Material Symbols\|opticalSize\|material-symbols' apps/web/src` | Nothing |
| `pnpm check` | exit 0, 335 of 335 |
| Look-alike script | 0 lines (baseline 0) |
| `pnpm shots --out …/shots/after/warpcore/f2` | 100 of 100 |
| Pictures | Looked at 14 of the 25 scenes on before-and-after sheets, both sizes and grounds across them: same layout, Warpcore's colours, Geist, Carbon drawings, no ligature words. |
| Theme, in a real page | `dataset.theme === "warpcore"` throughout. Dark, Light, Dark in Settings switched `.dark` each time. Body font is Geist Variable. |
| `--surface-ground` | `#18191d` and `#eff0f5`, in the page and in the pictures. The Figma frames `mobile-06-tasks-list.png` and `stone-mobile-06-tasks-list.png` sample to the same two values. |
| Servers | The preview I started on 5793 is stopped. Nothing else was started or killed. |

## Unicron gaps

1. **The icon map loads whole, with the app.** `dist/icons/data.gen.js` holds 311 drawings (100 KB, 32 KB gzipped). `Icon` imports it statically, so it can't be split or tree-shaken. Warpcore uses about 60. It is most of the 52 KB added to initial JS. Every screen needs it.
2. **A count on a `FloatButton` mark fails axe.** The mark shows "01" and the name says "1" (label-in-name). The shell shows a square and puts the count in the name. Needs it: the Tasks place (F3).
3. **`AppFrameNav` (deprecated) can't stand as a column** on a short screen, and its items don't draw a needs-you mark. Needs it: the shell (F3), unless `TabBar` covers both.
4. **The desktop shell has gutters outside its fold grid**, so a book-pose fold has to use the phone layout to keep content off the hinge. Needs it: chat with its panel on a foldable (F3, F6).
5. **The frame no longer says what sits under the content.** A tabletop fold needs it, so the shell sets `--app-frame-below` by hand.

## Left out, and why

- **Appearance toggle:** unchanged, as the brief says. The Theme row is C4's.
- **The editor skin:** only BlockNote's overrides were re-pointed. The rest is C2's.
- **`.dsa/baseline.json`:** unchanged. The ratchet passed against it.
- **The workspace baton:** the orchestrator owns it.

## Questions for Sean

1. The phone header no longer shows who is signed in (the stand-in has no room for it). Is the list's foot and Settings enough until F3?
2. Old screens now show Unicron's defaults in places you may not want: the permission sheet's solid button is Deny, and labels are mono caps. These go when each screen is rebuilt. Say if any should be fixed sooner.
3. First paint on the reference phone is about 0.6 s slower. Is that acceptable until Unicron can split its icons?

## Not verified

- **Docker.** It cannot run here. The `COPY vendor` line and `vendor` in `plan.sh` are unbuilt and unrun.
- **CI on GitHub.** Nothing was pushed. CI's perf ratchet should accept the commit, since the script finds the `Perf-budget-raised:` line locally.
- **Windows and real iOS.** No rotation, fold or status bar was checked on a device.
- **11 of the 25 scenes' pictures** were not opened by me in this run, though all 100 were taken without error and the earlier run had also looked through them.
- **Phone timings are noisy here.** Other agents shared the machine, and the old build also went over its ready budget once in three runs.
