# Hand-off: U2 integration (Unicron 1.0, round 2)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Integrator. Checkout `/home/user/unicron`,
branch `claude/keen-ritchie-q2hgb2`, tip `e03fa03`. Nothing pushed. No changeset. Working tree clean.
This run resumed an earlier integrator run that a container restart cut off (see section 2)._

## 1. State in one screen

All results are from the final tree (`e03fa03`), run in this order.

| Command | Result |
|---|---|
| `pnpm tokens:build` | exit 0 |
| `pnpm typecheck` | exit 0 (tokens syntax 20 scripts; ui + tests; playground) |
| `pnpm lint` | exit 0, **2 warnings** (was 3): `run-trace.tsx:97`, `agent-prompt.tsx:325`, both `set-state-in-effect`, both old |
| `pnpm lint:tokens` | exit 0: 283 tier-2/3 tokens (10 component files), 4 theme files × 28 slots, 23 type roles, 222 files no colour literals, 120 no motion literals |
| `pnpm build` | exit 0 |
| `pnpm test` | exit 0. Tokens: round-trip, foundation checks, Figma parity, contrast **2844 gated measures pass in 8 modes, 330 named exceptions reported, 424 report-only**. UI: icon data current (312), icon map current (323 names, 8 unmapped), codemod tests pass, vitest **100 files / 1165 tests** |
| `pnpm -r pack --dry-run` | exit 0 (tokens 0.16.0, ui 0.24.0, root, playground; no tarball written) |
| Browser tests: `cd apps/playground && PW_PORT=4851 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium npx playwright test` | **182 / 182** (motion, shell incl. every view mounts, foundations, shell-frame) |
| Phone overflow check (my script, 99 views × vale-stone + warpcore-graphite at 390 × 844, touch) | no sideways overflow, no page errors |
| `pnpm ds:ratchet` | not runnable here; read instead (section 5) |

Port check: 4851 was free (nothing listening; `/dev/tcp` connect refused). I started
`vite preview --port 4851 --strictPort` myself; its listener (pid 3423) had cwd
`/home/user/unicron/apps/playground` and served an `index.html` whose md5 equalled this checkout's
`dist/index.html`, before both test runs. I stopped it at the end; 4851 is free again. I killed
nothing I did not start.

## 2. Merge notes

The earlier run had already merged all eight branches in the order asked, one `--no-ff` merge commit
each, and I did not redo them:

| Merge | Conflicts and resolution (from the merge commits) |
|---|---|
| `c67878a` wt/foundation | none |
| `7b05857` wt/primitives | none |
| `b095a2f` wt/overlays | none |
| `9bee2e5` wt/security | none. `qrcode-generator` 2.0.4 is in `packages/ui/package.json`, the lockfile (3 entries) and `node_modules` |
| `341c1c1` wt/data-a | none |
| `2a06435` wt/data-b | none |
| `49b2813` wt/chat | `names.json`: union of foundation's eleven extras and chat's `stop--filled--alt`, sorted; `icons:build` regenerated (312 icons) |
| `c5d1dd6` wt/shell | `names.json`: `side-panel--close/open` were in foundation's extras and shell's `ui`; kept once in `ui`. `indicator.test`: shell's version (capsule checks moved onto TabBarItem's mark) |

All eight worktrees were clean and every `wt/*` tip is an ancestor of HEAD (checked at the start);
nothing needed committing there.

The earlier run also committed `758cd97`: one `index.ts` line per round-2 module (48 ui, 2 security),
the stop-gap re-exports removed, `./security/parts` and `./app-frame-context` mapped to `null` in
`exports` (so `./*` and `./security/*` do not publish them), views import from `@unicron/ui`,
`_chat-ui.ts` deleted, one focus helper (`lib/focus.ts`) for Dialog / Sheet / Popover, data-b's
SUMMARY patch applied, `recipes/legacy-fields.mjs` removed with its two SUMMARY ids, 63 dead or
re-declared knobs out of `component.json`.

Its uncommitted work (22 files) I read file by file and kept all of it: the shell demos and the
column / focus / bottom-row / context-panel / settings / dialog / sheet / adaptive / composer / chat
views on the real parts (`_shell-parts.tsx` deleted), `lib/format.ts`, and the `shots.mjs` phone
capture. One part of it broke four tests (section 3, first commit); I judged the change right and
updated those tests.

## 3. What I wired and fixed (my commits)

| Commit | What |
|---|---|
| `b99d6da` | **One home for counts and countdowns** (`lib/format.ts`: `formatCount`, `formatCountdown`). `formatListCount`, `formatNavCount`, `indicatorCount`, shell-frame's and security's `formatCountdown` call it and keep their names. Counts were already identical. **Countdowns were not:** security wrote `4 s` / `60 s`; decisions §13, chat and shell-frame write `04 S` / `01:00`. Security now follows §13. Its timers are all `type-overline`, so only the leading zero and the minute change on screen. Tests updated: `parts.test` (the helper), `approval-sheet.test` (`15 S left`, `01:00 left`, `55 S left`), `code-display.test` (`18 S`). |
| `2f87aaf` | **Cross-area requests.** `AutoCheckSwitch` is the shared `ToggleRow` (security → data-b), inside a wrapper that keeps `data-slot="auto-check-switch"` and its div props; test reads the rule on the inner row. `AgentPrompt` reply is `TextField multiline minRows={2}` (chat → primitives), which also drops a `className` on the legacy `Textarea`. `NavItem swatch` uses Tile's `swatchFillClasses` (one map; the label-ink fallback goes since the roles exist); test updated to `bg-(--swatch-03)`. `DiffBlock` uses `COPIED_FOR_MS` from code-block. Raw `<button>` → Base UI `Button` in `AdaptiveMenuItem` / `RadioItem` / `CheckboxItem` (phone rows), `ChatMessageMetaButton`, AgentPrompt's long-option rows. Codemod `SAME_WORD_NOTE` gains badge / category / history (foundation's ask); MAPPING.md regenerated. |
| `357231c` | **Playground**: commits the earlier run's view swaps, plus my DSA fixes: no spread props on system components (code-display ×12, list-row ×8, swipe-row ×4, tab-bar, the bottom row, Synapse's counts), no look-alike names (`Tabs` → `ValeSections`, `Step` → `SpacingStep`, `Tile` → `IconTile`), `item.tsx` renders links instead of raw `<button>`s. `shots.mjs` phone capture (data-a's and chat's ask to styles). |
| `e03fa03` | **Fixes the screenshots showed.** `SectionHeader variant="index"` with a 1–2 character title draws the letter in `type-number-index`, `// 04` in meta, no inline rule, 48 tall, as Lockdown Desktop / 01 draws `S // 04` (data-a's part drew an overline; the stand-in had drawn it right). Longer index titles keep the overline. Test extended. The dialog view's review rows and Lockdown's pushed detail rows are `size="stacked"` on a phone (they were middle-cut: `Win… dge 131`). |

What each demo now uses (all four are that app's first screen): ListRow (inline, message), FilterChipGroup,
SectionHeader (index letters), Steps, NeedsYou, FieldRow + FieldRowAction, SecretField, CodeDisplay,
SearchField, Metric (hero + four counts), segmented Progress, LogRow, MetaList, SummaryBlock, Prose,
FileChip, EmptyState, Composer.

## 4. Screenshots

`/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2-merged/`
— 428 pictures, all from the final build, `<view>__<theme>-<ground>__<w>x<h>.png`:

- every view (109) at 1440 × 900 in `warpcore-graphite` and `vale-stone` (218);
- 99 phone-relevant views at 390 × 844 in the same two (198). Left out at 390: showcase, motion,
  plain-css, icons, resizable-panes, app-frame-sidebar, -status-line, -top-bar, rail, top-tabs;
- `shell-warpcore`, `shell-vale`, `shell-lockdown`, `shell-synapse` in their own theme, graphite and
  stone, at both sizes (16).

Scripts and montages (scratch): `.../scratchpad/u2/scripts/` (`shots.sh`, `montage.py`,
`overflow.mjs`, `dsa-read.mjs`), `.../scratchpad/u2/view/`, logs in `.../scratchpad/u2/logs/`.

What I looked at, beside the Figma PNGs:

| Pictures | Seen |
|---|---|
| The four desktop demos vs `desktop-01-*` (Warpcore, Vale stone, Lockdown, Synapse stone) | Close to the frames: lockups, top bar / sidebar positions, crumbs and status line, head sizes, chips, list rows (heights, selected fill + edge, live progress), steps, the yellow block, Field Rows, the code with its 30 cells, the hero 94 / 100, the four counts, failing checks, activity. Figma frames are 1440 × **1024**, ours 900, so Warpcore's NeedsYou is below the fold of the detail column (it scrolls there). |
| The four phone demos vs `mobile-01` / `mobile-06` | Close: top row, heads, chips, rows, strips (live, needs-you), bottom rows with 4–5 tabs and the primary create. No status bar or home bar in a browser (shell-frame's documented choice). |
| Every changed view at 1440 and 390, and low-res sheets of all others (warpcore-graphite) | Nothing broken. Found and fixed: the letter headers and the dialog's phone rows (section 3). AgentPrompt's reply field checked before / after: same colours, now the 1.0 field box. |

## 5. ds:ratchet, by reading

`dsa-read.mjs` (round 1's, extended to `packages/ui/src`) on the final tree:

| Count, `apps/**` | Round 1 | Now | baseline.json |
|---|---|---|---|
| className on a system component | 12 | **12** | 13 |
| style overrides | 0 | 0 | 0 |
| spread props on a system component | 0 | **0** (was 27 after the merges) | 0 |
| raw `button` / `input` / `select` / `textarea` | 5 | **5** | 0 |
| look-alikes | 0 | **0** (was 3) | 0 |

Every remaining hit is in `views/showcase.tsx`, unchanged from round 1. As round 1 said, this counter
is not dsa (it reads 5 raw controls where the baseline says 0), so trust the direction, not the number.

Inside `packages/ui/src` (relative imports), 45 `className`s sit on other system components. Most are
pass-throughs (`className={className}`), Skeleton sizes and Icon placement, which is how the system
composes itself. Not changed this round; worth a look: AgentPrompt's `Kbd` (`bg-transparent
text-inherit` on the yellow), `risk-tier-badge`'s `TextAction` ink, NavItem's / TopTab's `NavMark` ink,
Command's `DialogHeader sr-only`, RunTrace's `SheetTitle font-mono`, SettingsFrame's `AppFrameList`
width and `AppFrameInset` layout. Raw `input`/`textarea`/`select` remain only inside the field
components that are those controls.

## 6. What a reviewer should distrust

- **The countdown words changed for security.** `formatCountdown(60)` was `60 s`, now `01:00`; under a
  minute `04 S` not `4 s`. It follows decisions §13 and the other two areas. The approval timer's text
  (`role="timer"`) and the code seconds read differently to a screen reader (`15 S left`).
- **I changed other areas' files**: security (`agent-prompt`, `parts`, `update-status` + test, three
  more tests), data-a (`section-header` + test, `diff-block`, `list-row`), shell-chrome (`nav-item` + test, `rail`), shell-frame (`app-frame-desktop`), chat (`chat-message`,
  `indicator`), overlays (`adaptive`), icons (`codemod/sync.mjs`), styles (`scripts/shots.mjs`). The
  owners should re-read those diffs.
- **The letter-header rule is my call**: "1–2 characters means a letter" is a heuristic in
  SectionHeader. An explicit prop would be cleaner; data-a should decide.
- **The views' look was judged at contact-sheet scale** for most of them; only the demos, the changed
  views and the two fixed spots were looked at full size. Hover, press and focus states were not shot.
- **The phone pictures** are taken by growing the screen to the page's height, not with Chromium's
  full-page capture. A view that sizes itself to `100vh` draws taller than on a real phone.
- Browser checks and pictures are **Chromium only**.

## 7. Open issues

1. **Security still draws its own Field Row and review frame** (`security/parts.tsx`: `rowClasses`,
   `TextAction`, `ReviewFrame`). Only `AutoCheckSwitch` moved onto a shared part. I did not swap the
   rest, because the shared parts lack what security's hand-off listed as conditions:
   - `FieldRow` has no container-query `auto` size. The security rows depend on it to stack in a phone column.
   - `FieldRow` has no slot for a status word before several word actions.
   - `AdaptiveDialog` / `DialogContent` / `SheetContent` lack a fixed slot between the header and the
     scrolling body (the countdown rule), a ref to the close control (large type focuses it first),
     and a full-screen phone form without the grabber.
   - `AdaptiveDialog` switches at `useViewport` compact (600); `ReviewFrame` switches at `sm` (640).

   Rewriting the frames of four safety-critical components is a change for the security and
   overlays owners, not an integration fix. The look is the same today.
2. **Not done from the requests:** the frame's `--frame-toast-left/bottom` (overlays → shell-frame;
   the c-shell lane's C6); a motion contract entry for the tab bar minimize (shell-chrome); the
   stylesheet's dead AppFrame grid rules and the line-109 comment (shell-frame → styles); retiring
   `showcase.tsx` and with it `app-frame-deprecated.tsx` (integrator; it still holds the only DSA hits);
   `overrides.json` for `toggle.tsx` (primitives → icons); the foundations spec's own `dark:` probe so
   `_primitives.tsx` can drop `dark:antialiased` (primitives → styles); an `exports` entry for
   `codemod/material-to-carbon.json` (round 1 item 9).
3. **Docs not touched** this round: the `docs/03-components.md` rows and conventions every hand-off
   lists, DESIGN.md swatches, `docs/05-consuming.md` plain.css, `docs/specs/security/agent-prompt.md`,
   the frosted-menu reversal in `04-patterns.md`. The changeset notes are in the nine hand-offs
   (section 5 of each). Left for the docs agent with the changeset.
4. **Differences from Figma I saw and left** (owners' documented choices): counts `12` not `012`
   (§13); SecretField `HOLD TO SHOW` not `REVEAL` (security §6.1); the Synapse phone hero's `/100` in
   code-display (Figma draws it small on the phone; Metric has no unit size); Lockdown's first letter
   header sits right under the search field (Figma leaves a gap); Synapse's agents have no Live / Off
   (no data in the demo).
5. Still from round 1: versions 0.24.0 / 0.16.0, no `packages/ui/LICENSE`, `--frozen-lockfile` install
   not run, WebKit / Firefox / real devices / forced colours not checked.

---

## 5.1c merge (the late round-2 additions, C1 to C20)

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Integrator. Checkout `/home/user/unicron`,
branch `claude/keen-ritchie-q2hgb2`, tip `2e1b8cb`, working tree clean. This run resumed an earlier
run of the same step that a container restart cut off. **This step pushed nothing.**_

### A. State in one screen

Every result is from the final tree, run in this order, 03:29 to 03:38 UTC. The tree of the tip
`2e1b8cb` is the tree of `89aeb1c` (section C says why there are two).

| Command | Result |
|---|---|
| `pnpm tokens:build` | exit 0 (global 158, semantic 111, component 178, 23 type roles, 4 themes) |
| `pnpm typecheck` | exit 0 |
| `pnpm lint` | exit 0, **2 warnings**, both old: `run-trace.tsx:97`, `agent-prompt.tsx:343` (`set-state-in-effect`) |
| `pnpm lint:tokens` | exit 0: 289 tier-2/3 tokens (10 component files), 4 themes × 28 slots, 23 type roles, 224 files no colour literals, 121 no motion literals |
| `pnpm build` | exit 0 |
| `pnpm test` | exit 0. Tokens: round-trip, foundation, Figma parity, contrast **2844 gated measures pass in 8 modes, 330 named exceptions, 424 report-only** (unchanged). UI: icon map current (323 names, 8 unmapped, 312 curated), codemod 34 / 34, vitest **101 files / 1306 tests** |
| `pnpm -r pack --dry-run` | exit 0 (tokens 0.16.0, ui 0.24.0, root, playground; no tarball written) |
| Browser tests: `cd apps/playground && PW_PORT=4873 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium npx playwright test` | **205 / 205** (was 199 on `wt/shell`; 6 new, section D) |
| Phone overflow (script `scratchpad/u2/scripts/overflow.mjs`, 101 views × vale-stone and warpcore-graphite, 390 × 844, touch) | no sideways overflow, no page errors. Before my fix: `needs-you` 421 / 390 in both |
| `pnpm ds:ratchet` | not run here. **CI ran it and passed** on `89aeb1c`, the same tree (run 43552387993: verify, motion and design-detect all green) |

Test counts add up: 1165 (round 2) + 40 (c-shell) + 96 (c-parts) = 1301 after the merges, + 5 here.

Port: 4873 was free (connect refused). I started `vite preview --port 4873 --strictPort` myself (pid
2123, working directory `/home/user/unicron/apps/playground`). Before each browser run and each shots
run the page it served had the md5 of this checkout's `dist/index.html`. I stopped it; 4873 is free.
I killed nothing I did not start.

### B. Merge notes

The earlier run made both merges and I did not redo them: `05549f6` `wt/shell` (C1 to C9), then
`4782ed6` `wt/overlays` (C10 to C20), one `--no-ff` commit each, **no conflicts**. `index.ts` needed
no line: both lanes only added names to modules that are already `export *`. Both tips are ancestors
of HEAD.

### C. Commits, and who made them

| Commit | Who | What |
|---|---|---|
| `1ea6e81` | another session, 03:01, while this step ran | Two view names CI's ratchet read as look-alikes (`swatches.tsx`, `run-trace.tsx`). Not mine. All my final checks and pictures include it |
| `89aeb1c` | another session, 03:34:58 | "Checkpoint": it committed this step's whole working tree (13 files) and **pushed it**. Every change in section D is in this commit |
| `2e1b8cb` | this step | An **empty** closing commit that says what the checkpoint holds. Not pushed; the branch is 1 ahead of origin |

I did not rewrite the checkpoint, because it was already on origin. My commit ends with the
`Claude Fable 5.2` line this session's attribution rule gives, not the `Claude Opus 5.5` line the
task text named. The two merge commits from the earlier run carry `Opus 5.5`.

### D. What I wired and fixed

The earlier run left 8 files uncommitted. I read each change and **kept all of them**:

| Change | Why it is right |
|---|---|
| `shell-vale`: a Search Nav Item with `/` above the first group; the update mark on the way into Settings (sidebar item, and the phone's top-right button); on a phone Archive raises a toast with Undo in a `Toaster` inside the frame | decisions §6 and §3; C1, C2, C6. `ValeInbox` takes an optional `toasterId`, so the `app-frame` view's boxes are unchanged |
| `shell-lockdown`: the Search item; the trailing ⋯ on the password and the code, "Show large type" first, then the parts' own `SecretFieldMenuItem` / `CodeDisplayMenuItem` | C18, Lockdown D242. The password reveals by holding, so its Show row draws nothing (the lane's rule) |
| `shell-synapse`: the Search item. `shell-warpcore`: the top-bar Search button names `/` (tooltip and `aria-keyshortcuts`) | decisions §6, C2 |
| `views/toaster.tsx`: two real frames with their own Toaster, instead of `--frame-toast-*` set by hand | c-shell's request to overlays |
| `field-row.tsx`: `last:*:-scroll-me-3` / `-2` on the last action | A click on Copy or ⋯ in a desktop detail slid the column 12 or 8 px sideways: the action reaches past the row's end, and focus scrolled it into view |
| 3 browser tests (Vale toast and Undo; Vale's key and mark; Lockdown's two menus and no slide) | they hold the wiring above |

What I added:

| Change | Why |
|---|---|
| **`app-frame.tsx`: the last content column keeps 16 of the page gutter past the content line** (`last:-me-4 last:pe-4`; a narrow detail adds the same 16 to its width) | The column's own clip ended on the content line, so the ⋯ (C18) and Copy were cut on the right: the end of the hover fill and the right side of the focus ring. The content is as wide as before: the four demos are pixel-identical at rest before and after (16 pictures). 3 unit tests, 2 browser tests (1440 and 1100) |
| **`needs-you.tsx`: the compact title is `relative`** | A title cut to one line that ends `// +1` let its screen-reader words escape the cut, and the page scrolled 31 px sideways on a phone (the lane's own phone picture had about 270 px of its top cut off by this). 1 unit test, 1 browser test |
| `packages/ui/package.json`: `"./app-frame-pull": null` | c-shell's request: one way in, through `app-frame` |
| `shell-frame.spec.ts`: the C8 check "the detail keeps 480" now measures the box less its end padding | Same strength as before; the column's box is 16 wider now |

### E. Screenshots

`/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2-merged/`
— **455 pictures**, every one re-taken from the final build:

- every view (112) at 1440 × 900 in `warpcore-graphite` and `vale-stone` (224);
- 101 phone views at 390 × 844 in the same two (202);
- the four shell demos in their own theme, graphite and stone, both sizes (16; 4 share a name with the above);
- 17 state pictures, `states__*`: Vale's archive toast, Lockdown's two menus, its pushed detail and
  its ⋯ sheet on a phone, Warpcore's Search tooltip; focus on the two ⋯ and on Copy, hover on Copy;
  the first chip's cut ring in Warpcore (open issue 1).

What I looked at:

| Pictures | Seen |
|---|---|
| The four demos, desktop and phone, own theme | Right. Search item, mark, menus and toast as wired. Nothing else moved |
| **Every picture the two lanes took (94) against the merged one, pixel by pixel** | Identical, except: `shell-vale` (the Search item and the mark, 4), `toaster` (rebuilt, 4), `needs-you` at 390 (the overflow fix, 2), and two that depend on time (`agent-prompt`'s countdown second, `secret-field`'s async read) |
| `toaster`, `nav-item`, `float-button`, `accessory`, `app-frame-toasts`, `-shrink`, `-pull`, `field-row`, `needs-you`, full size | Right |
| 24 other views the lanes' parts reach (frame views, dialogs, sheets, chat, security), desktop, and 12 on a phone | Contact-sheet scale only. Nothing broken |

Scripts and logs (scratch): `scratchpad/u2c/` — `logs/final3/` (each command's log), `states.mjs`,
`probe-ring*.mjs`, `probe-room.mjs` (99 last columns across every view at 1440, 1100 and 820: the content ends on
the content line and the box stays inside the frame), `scripts/shots3.sh`.

### F. What a reviewer should distrust

- **I changed files the lanes own:** `app-frame.tsx` (shell-frame), `needs-you.tsx` (c-parts),
  `field-row.tsx` (data-b), `tests/shell-frame.spec.ts` (styles), and their unit tests.
- **The column room rests on `:last-child`.** `SettingsFrame` wraps its list and detail in a
  `display: contents` box, so its detail always takes the room; a column placed after a
  `SettingsFrame` would sit 16 closer. A classic scrollbar on the last column would now sit 16 into the
  gutter (not seen: the scrollbars here are overlays).
- **The demos differ from Figma by what the decisions add:** the Search item moves the sidebar
  groups down in Vale, Lockdown and Synapse; Vale shows an update mark. Lockdown's desktop now
  has the Search item and the list's own search field (decisions §6 and Figma each ask for one).
- Chromium only. A negative `scroll-margin` on focus and the room were not checked in WebKit.
- The closing commit is empty; the work is in a commit named "Checkpoint".

### G. Open issues

1. **A focus ring at a column's start edge is still cut.** The first chip in Warpcore's list loses
   the left side of its ring (`states__shell-warpcore-focus-first-chip…png`). It is a round-2 defect
   of the frame, not of 5.1c. The fix needs the list's three fixed widths and `SettingsFrame`'s
   override, so I left it for shell-frame. The same holds for a pushed detail at medium width and for
   `ContextPanel` / `AppFrameSidePanel` as the last column.
2. **Requests not wired:** a motion contract entry for the pull (and the tab bar minimize): each
   needs a card in the Motion view and a trigger that is not a click. The owners' asks stand:
   `TooltipContent` `anchor`, the `key` and `link--off` icons, `RadioRow` `inset`, `Table`
   `maxHeight`, the AgentPrompt spec and its timed announcements, a `SwipeRow` under `onRefresh` on a
   device.
3. **Not in the demos**, because those screens hold no such part (the views show them): `onRefresh`,
   a compact NeedsYou in a layer's `notice`, `AgentPrompt layout="inline"`, a trigger FilterChip, a
   selectable Table.
4. **Docs not touched:** the `docs/03-components.md` rows, conventions and changeset notes in
   sections 4 and 5 of both lane hand-offs. No changeset.
5. **Seen and left:** a SecretField row is about 11 px taller while its value loads, so the rows
   under it move when the read ends. In a 294-wide dialog on a phone the compact NeedsYou title cuts
   its countdown (`01:40 …`). Security's copy countdown keeps its own live region inside a frame (C7
   covers StatusItem and Accessory only).
6. The lanes' questions for Sean stand: 5 in `u2c-shell.md` §11, 8 in `u2c-parts.md` §11.
