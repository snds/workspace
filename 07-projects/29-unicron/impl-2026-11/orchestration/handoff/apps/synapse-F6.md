# Synapse F6: row actions, swipes and list states, proven on Checks

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice F6 of the Synapse rebuild._

## Summary

- **Done.** One commit, `32e568a`, on `claude/keen-ritchie-q2hgb2` in `/home/user/synapse`. **Not pushed.**
- Two commits landed on the branch between F5 and this slice from elsewhere (`1510559` name ledger, `9770930` removing `components/HealthView.tsx` and `HealthRow.tsx`). F5's commit had left those two files in the tree, so `tsc` failed at `23700ba`. I had deleted them too before I saw `9770930`; my commit doesn't touch them.
- **New shared parts:** `app/src/shared/row-actions/` and `app/src/shared/list-states/`. Every lane can use them.
- **Checks** now has swipes, row menus, real loading, empty and failed states, and the severity filter's no-match state.
- **Gate green.** Look-alikes 3, baseline 3.

## The gate (working tree at commit)

| Check | Result |
|---|---|
| `npx tsc --noEmit` | 0 |
| `npm run build` | 0 |
| `npm test` | 0: 288 tests, 287 pass, 1 skipped (15 new: 8 row-action flags, 7 list states) |
| `npm run a11y` | 0: 158 screen states and 4 interruptions × 1280×800 and 390×844 × stone and graphite. 0 serious or critical. 0 `NOT CHECKED`. 0 touch targets under 44 px in the chrome or on a built screen |
| `python3 scripts/name-ledger.py` | 0 |
| `python3 scripts/check-schemas.py` | 0 |
| `python3 scripts/template-check.py` | 0 |
| `sy-allowlist.py .` | 0: 94 called, 101 allowed, 0 missing. No new service method |
| Look-alikes (`lookalikes.cjs`) | 3 (Field, ItemLine, StatusItem; all older). Baseline 3 |
| `npm run ds:ratchet` | Not run here. By reading: no `className` on a Unicron part in the new files |
| cargo | Not run. No Rust changed |

Logs: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/logs/synapse-F6/`. One advisory note is new: a11y's best-practice `region` on the open menu of "Checks: row overflow". It is the same note F3's menus have, and it doesn't gate.

## Headless checks (phone 390×844, the built app, sample)

Scratch probe: `scratchpad/tools/synapse-f6-probe.mjs`, with pointer events like a finger's.

- **Full left swipe on an agent row (Agent).** The cost check opened ("Shorten 3 skill descriptions"). `syDev.calls()` had 0 `agent_fix`.
- **Full left swipe on a "Synapse can fix" row (Draft).** `draft_fixes` was called exactly once. The toast read "Drafted 2 fixes" with Review.
- **A right swipe that starts at x 10, inside the 24 px back edge.** The row stayed closed.
- **The same swipe from x 48.** It opened the check (`?check=frontmatter.portable`).

## What was built

### `shared/row-actions` (one declaration per row)
- `RowActions = { leading?, trailing?, menu? }`. An action is one of two kinds:
  - **`run`**, optionally `reversible`.
  - **`confirm: true` with `review`.** It has no `run` at all, so nothing in a row can run it.
- `long` is optional: fuller words for the desktop menu, where the tile's word is short ("Agent" becomes "Fix with Claude Code").
- `RowWithActions` (ListRow props plus `actions`):
  - **On a phone:** `<li>` > Unicron `SwipeRow` > `ListRow`. Unicron supplies the 24 px edge, the thresholds, rubber band, snap and the swipe items in the row's menu.
  - **Wider:** `ListRow render=<li>`, whose menu lists the same actions in the same order, then a rule, then the menu's own items. The overflow button shows on hover and focus, and always on touch. Shift+F10, the Menu key and a right click also open it.
- `model.ts` holds the pure rules (`toSwipe`, `swipeActions`, `fullSwipe`, `menuOrder`), with tests:
  - a full swipe never runs a non-reversible action;
  - a confirm action is only ever reviewed, from a swipe, a tile or the menu;
  - a disabled action does nothing;
  - the menu order is fixed.

### `shared/list-states`
- `listState()` (pure, tested) decides between loading, empty, failed-kept, failed and list.
- `ListRead` draws each state:
  - **Loading:** Skeleton rows (five, the Unicron row skeleton with its 20 px gap) as a `status` region. Never the agent motion.
  - **Empty:** `EmptyState` with the overline `{NAME} // 00`, which can be overridden.
  - **Failed, with an older list held:** a critical `Banner` with the service's words and Try again, above the kept list.
  - **Failed, nothing held:** `EmptyState tone="critical"` with the overline `{NAME} // NOT READ`, the service's words and Try again.
- `LoadingRows` is exported for lists that need only the skeleton.

### Checks
- **Swipes (States / 01):**
  - Right: Open (`document`, reversible).
  - Left, the remedy's one action, outermost and primary:
    - **Agent** (`bot`, confirm): opens the cost check and stops. Disabled while a run goes.
    - **Draft** (`tools`, reversible): `draft_fixes`.
    - **Review** (`test-tool`, confirm): opens the waiting fix.
  - Decision, upkeep and migration rows: Open only.
  - Ignore is left out (no backend).
- **Row menus:** Open, the remedy action, then Copy link. The desktop row keeps its own small action button (Draft 03, Fix…). It never opens the row.
- **Loading (States / 04):**
  - The real head: overline "Checks", title, no count.
  - No chips until the read answers, so no invented `00`.
  - Skeleton rows underneath.
  - The status line or strip says `CHECKING // {workspace}`. `shared/hooks.ts` `useLive` now falls back to the open workspace's name from the workspace list while the first read has no overview.
  - No invented progress.
- **Nothing failing:** `CHECKS // 00`, "Nothing is failing.", "1,900 files checked at 14:26.", Check again.
- **Severity:** the filter button in the chip row opens the five severities with counts, one at a time. While a severity is on, a removable Chip shows it ("Clear severity filter"). No match: `CHECKS // 00`, "Nothing at this level.", Clear filter.
- **500 files:** one row, `01 ISSUE OVER 500 FILES`. The detail lists the files 20 at a time with "Show 20 more" (F5's paging, now exercised).
- **Failed read, both forms,** through `ListRead`.

### Sample cases (`mock/cases.ts`) and entries (`scripts/screens/checks.mjs`)
- **Cases:**
  - `checks:none`
  - `checks:500-files`
  - `checks:stale`: the first overview answers and every later one fails.
  - `syDev.reread(method)` re-reads one query, as a pushed service change would.
- **Entries:**
  - Checks: loading (`sample: "loading"`)
  - Checks: nothing failing
  - Checks: a failed read
  - Checks: a failed read with nothing to show (`failed:overview`)
  - Checks: 500 files
  - Checks: severity filter
  - Checks: no match at this level
  - Checks: phone swipe
  - Checks: phone swipe right
  - Checks: row overflow (Shift+F10)

## Pictures for Sean

Folder: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/synapse/`. Each picture is in graphite and stone, at 2×.

| File | Compared with |
|---|---|
| `drawn/checks--swipe__phone__…` (left: Agent revealed) | `states-01-swipe-actions.png`, `-stone.png` (row 1) |
| `drawn/checks--swipe-open__phone__…` (right: Open revealed) | the same frames (row 2) |
| `drawn/checks--loading__phone__…` | `states-04-loading.png` |
| `undrawn/checks--loading__desktop__…` | — |
| `undrawn/checks--row-overflow__desktop__…` | — |
| `undrawn/checks--severity__{phone,desktop}__…` | — |
| `undrawn/checks--no-match__{phone,desktop}__…` | — |
| `undrawn/checks--nothing-failing__{phone,desktop}__…` | — |
| `undrawn/checks--failed-read__{phone,desktop}__…` (list kept under the banner) | — |
| `undrawn/checks--failed-read-empty__{phone,desktop}__…` | — |
| `undrawn/checks--500-files__{phone,desktop}__…` | — |

These differences from the drawn frames are on purpose:

- **One swipe per picture.** The frame shows two rows open at once. A press anywhere outside an open row closes it, so a person can't reach that state. The left and right reveals are two pictures.
- **The swiped list isn't the scrolled form.** The rows are the F5 list (checks grouped by remedy).
- **No Ignore tile** (no backend).
- **Loading:** no "06 FAILING" in the head and no "218 checks // 41 done" in the strip, because neither is known while reading.
- **The phone loading picture's strip is the yellow "Setup changes // 01".** The sample's setup request isn't held back by the loading case, and something waiting outranks something live (decisions 1 and 2). The desktop picture shows the live item `CHECKING // WORKSPACE` in the status line.
- **The skeleton's hairlines are inset 16 px on a phone.** The frame draws them full width. See Unicron gaps.

## Self-check (rules 12), by eye on every picture

- One primary per layer: the detail's, or the swipe's outermost tile while it is open.
- One yellow shape.
- No glass, blur or gradient.
- Skeletons use the generic pulse.
- Live colour only on the Checking item.
- Spacing comes from Unicron parts and the 4 px scale.

The density meter was not run.

## Left out, and why
- **Ignore,** in the swipe and the menu: the engine can't record or undo it (app spec, gap 4).
- **The scrolled title in the swipe picture:** the frame's scrolled form isn't scripted.
- **Lists other than Checks** don't use `RowWithActions` and `ListRead` yet. They are the lanes' own (A, B, C), and F7 for Fixes. Tools and Fixes still have their own loading code.

## Unicron gaps
1. **`Skeleton variant="row"` has no inset.** On a phone it sits in `AppFrameInset`, so its hairlines are inset 16 px, while ListRow's run full width. The frame draws them full width. Screen: `checks--loading` (phone).
2. **`SwipeRowMenuItems` uses the tile's word in the phone menu** ("Agent"). A `menuLabel` per action would let a screen reader hear "Fix with Claude Code". On desktop the app passes the fuller words itself. Screen: `checks--swipe`.
3. F5's gaps 1 to 3 and F4's still stand.

## Questions for Sean
1. **The tiles:** "Agent", "Draft", "Review" as drawn, with fuller words only in the desktop menu. OK?
2. **The loading head:** "Checks" with no count until the read answers. The frame shows the last count. Keep the honest form?
3. **A failed re-read:** the shell's status line still says `CHECKED // {time}` of the last good read, beside the banner. Should the fact change to the failure (the shell's, not this slice's)?

## Not verified
- A real phone, WebKit, the Tauri window.
- The DSA ratchet (CI runs it).
- The reduced-motion snap. It is Unicron's code path. The probe's emulated reduced motion still showed a 0.12 s transition on the row content, which may be another property's transition. Not pictured.
- Draft and the cost check against the real service (sample only).

## Servers
My `vite preview` on port 4937 is stopped. The a11y and shots runs stop their own. Three `vite preview` servers (ports 4346, 4871, 4558) were not started by me and were left running.
