# Warpcore A5: Spend and the monitor review

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane A, slice A5 (the lane's last), worktree `/home/user/wt/warpcore-tasks`, branch `wt/warpcore-tasks`, on Unicron 1.0.0-pre.2. Drawn: Mobile 14 (`37:1970`, stone `53:7307`), Desktop 11 (`38:3768`, stone `53:7761`). Briefs: U-20, U-05. This replaces the stale "BLOCKED" note of 2026-11-14 that stood at this path._

## Summary

- **Built.** The Spend page (U-20) as drawn, with only the blocks that have data; `CapsLayer` as the one Caps layer (also for C4's phone Settings); the Monitor review (U-05) as a review-size dialog / full-height sheet, opened by the banner's Review and A3's `Monitor // NN` page-head entry. `docs/help/tasks.md` gains Spend and Monitor sections.
- **Commit:** `ecb3102` on `wt/warpcore-tasks` (on A4's `d548eeb`). **Not pushed.**
- **Pictures for Sean** (2x, phone 390 × 844 and desktop 1440 × 900, graphite and stone) in `SP/shots/built/warpcore/`:
  - `drawn/spend--page__{phone,desktop}__{graphite,stone}.png`
  - `undrawn/spend--{warning,paused,caps,caps-out-of-range,loading,failed,caps-failed}__*.png`
  - `undrawn/tasks--monitor-{review,empty}__*.png`
  - As the lane's last slice, every lane A Sean picture was re-taken: `pnpm shots --sean -g 'tasks--|spend--'`, 160 pictures, all passed (after-merge scenes excluded, as the runner does).
- **Agents' 1x pictures:** `SP/shots/after/warpcore/a5/` (phone, desktop, medium; light and dark), 62 pictures (`-g 'spend|tasks--monitor'`, which also re-takes the shell's two spend scenes). Before: `SP/shots/after/warpcore/a5-before/`. The old scene name `settings-spend` is kept (its Sean screen is now `page`).

## Built, screen by screen

### Spend, desktop and medium (drawn: Desktop 11)
- `/spend`, no tab active; the top bar's status carries `aria-current` (F3's, unchanged). A visually hidden `h1` "Spend".
- Hero: `Metric size="hero"`, label `Spend // Thursday 11.12` (the UTC day, which is the day the cap counts), value `$3.40`, delta `of $10.00 today`. Under it a segmented `Progress`, 64 segments, filled to the share spent, `tick` at 80%, named "Today" with the value text `$3.40 of $10.00` (`, paused` at the cap). Width: the reading column (720).
- Tones: ok `primary` (the page's one primary shape); warning `warning` + `Badge tone="warning"` "Near cap" in the Metric's badge slot; paused `critical` + `Badge tone="critical"` "Paused" and the line "Paid models wait until 00:00 UTC. Free local models still answer." The state reads `state`, or `warning` alone from an older server.
- Lower blocks on expanded: two columns (3fr / 2fr, 36 apart), as drawn. **By alias** (`SectionHeader` with count) as a `ul` of `ListRow`s: title the alias (`General`), plain meta `of $10.00` then `// near cap` or `// paused`, status `$2.10`, progress = share of its own cap (neutral ink while there's room, warning, critical). **Caps**: `FieldRow`s Daily cap and Per task with **Change**, then "Warns at 80%. Paid models wait at 100% until 00:00 UTC."
- Medium: the two lower blocks stack.
- Compared with D11 (graphite and stone): same hero position (overline at y 104), number, delta, 64-segment bar, By … and Caps blocks, Change words. Left out (brief): the four Metric tiles, This month, Monthly cap, Most expensive, the per-agent task lists. "By agent" is "By alias". "Per task default" is "Per task". The tick at 80% is added.

### Spend, phone (drawn: Mobile 14)
- F6's pushed chrome (back, no bottom row; the shell's `PhoneChrome` already did this for `/spend`). Default-size `Metric` (`$3.40` with `OF $10.00 TODAY` under it), 32 segments, then By alias full-bleed, then Caps with `FieldRow size="stacked" inset`.
- Compared with M14: same order and look; the Metric's default size adds its 2 px ink rule on top and puts the delta under the number (M14 draws it beside, no rule): Unicron gap 1. This month left out.

### States
- Loading: skeleton overline, number and bar (default `Skeleton` inside plain sized wrappers; no className on the part). Caps load on their own (two row skeletons).
- Spend failed with nothing to show: `EmptyState tone="critical"` "Spend couldn't be loaded." + **Try again**; Caps still show and work. Failed with a last good read (a re-read after a save): the page stays, with a compact critical Banner + Try again above it.
- Caps failed: "Caps can't be changed right now." and no rows.

### Caps layer (`CapsLayer`, U-20)
- `AdaptiveDialog size="form"`, a content-height sheet on a phone, titled "Caps". `TextField`s Daily cap (`$`, `/ 50`) and Per task (`$`, `/ 10`), decimal keyboard, whole cents, shown as `10.00`.
- Out of range (or empty): the field turns critical and one line "Daily $0–50, per task $0–10." shows under the fields (`role="alert"`). **Save** stays focusable, `aria-disabled`, described by that line; Enter and the button send nothing.
- Footer: **Cancel** (secondary) and **Save** (primary, `loading` while it works). Save PUTs both caps, then closes silently: no toast; the page reads spend again and the top bar's figure is read again (`refreshSpend`). Unchanged values close without a request. A failure: one critical line in the server's words; the layer stays.
- Closing with a change typed any way but Cancel (Escape, close button) asks `ConfirmDialog` "Discard changes?" (**Discard** / **Keep editing**, focus on Keep editing); Cancel discards at once. Outside clicks also ask.
- Focus starts on the field whose **Change** opened it.
- **Seam:** `CapsLayer({ open, onOpenChange })` works as before (it then reads the caps itself). New optional props: `caps` (skip the read), `focus` ("daily" | "task"), `onSaved(caps)`.

### Monitor review (U-05, `monitor/monitor-review.tsx`)
- `AdaptiveDialog size="review"`, `height="full"` on a phone. Overline `Monitor // 02 paused // 02 flagged` (an empty list left out), title "Monitor".
- **Paused** (`SectionHeader` + count, a `ul`): `ListRow` title, meta `BND-001 // MON-0007`; the row opens its task (closes the layer, `/tasks/<id>`); trailing secondary **Triage** named "Triage BND-001".
- **Flagged**: meta `PATH-002 // 3 sessions // 40m`, a status `Badge` Urgent (critical) or Next review (neutral), Triage.
- After `triageOpenedAt` (or once pressed here) Triage shows a `checkmark` and is named "Triage BND-001, opened" (the brief's "Triage, opened" with the row's code kept, since both are asked for).
- Foot line: "Triage opens Claude Desktop, with the prompt filled in." No primary.
- Phone: no buttons on rows; the status word joins the meta (`PATH-002 // urgent // 3 sessions // 2h`); Triage (and Open task on a paused row) are in the row's overflow menu.
- Everything cleared while open: `EmptyState` `Monitor // 00`, "Nothing held." (no overline in the header then). The layer still mounts only while something is held, and stays mounted while open.
- `monitor-banner.tsx`: the old right-hand `MonitorSheet` (hand-made Item rows, a bordered code chip, colored icons) is gone; `MonitorProvider` mounts `MonitorReview`; `openTriage` moved to `monitor-review.tsx` and is re-exported. The banner's Review and `useMonitorEntry().review` (A3's page head) open it.

## Files
- New: `src/monitor/monitor-review.tsx`, `src/spend/spend-page.test.tsx`, `e2e/monitor.e2e.ts`.
- Rewritten: `src/spend/spend-page.tsx`, `src/spend/caps-layer.tsx` (+ test), `e2e/spend.e2e.ts`, `e2e/shots/scenes/spend.ts`.
- Changed: `src/monitor/monitor-banner.tsx` (+ test), `e2e/shots/scenes/tasks.ts` (two monitor scenes), `e2e/shots/world/spend.ts` (`SPEND_WARNING`, `SPEND_PAUSED`, `spendFails`, `capsFail`; `NEAR_CAP` and `PAUSED` untouched for the shell's scenes), `e2e/shots/world/tasks.ts` (`MONITOR_REVIEW`), `docs/help/tasks.md`.
- Deleted (moved into the page): `src/spend/spend-settings.tsx` and its test (`SpendSettings`, the hand-made `SpendMeter` and warning pill, `CapsForm`). Nothing else imported them (checked in all three lane worktrees).
- **Outside my paths, one locator each, forced by this slice** (for the integrator):
  1. `e2e/routes.e2e.ts` (foundation) `/spend` row: `getByLabel("Daily cap")).toHaveValue("10")` → `getByRole("group", { name: "Daily cap" })).toContainText("$10.00")` (the cap is a FieldRow now, not an input).
  2. `e2e/shots/scenes/shell.ts` (foundation) `shell-top-bar-paused`: the same change.
  3. `e2e/conversation.e2e.ts` (lane B) "near the cap…": `getByText("Near cap")` → `getByText("Near cap", { exact: true })` (an alias row's meta now says `near cap` too). The page keeps `id="settings-spend"` on its column so that test's `#settings-spend` still holds.

## Tests
- Unit: `src/spend` 15, `src/monitor` 6 (21 of 21); web all 482 of 482 on the last full run. New: typed caps in whole cents; the day's words in UTC; `warning` from an older server; the page's blocks, marks at warning and paused; spend failed then Try again; caps failed; Change → layer focused on its field → save silent, page re-read; layer: reads or takes caps, out of range refused before sending with Save focusable and described, server words on failure, "Discard changes?" except on Cancel, no Save when caps can't be read. Monitor: overline, both lists, meta, badges, "Triage PATH-002, opened", foot line, no primary; Triage POSTs and marks; a paused row goes to its task.
- Browser: `spend.e2e.ts` 11 (laptop and phone: the page with 64/32 segments, no tab current and the status current, one primary shape, no sideways scroll, axe; the three tones; out of range refused before sending, Save focusable with its reason, a silent save re-reads page and top bar; Discard changes? vs Cancel with focus back on Change; the layer as a sheet on a phone). `monitor.e2e.ts` 6 (the dialog from the banner with axe in both grounds; Triage tells the monitor and marks; a paused row opens its task and the page-head entry survives Not now; "Nothing held."; the phone's full-height sheet with the status in the meta and Triage in the menu, axe; Open task from the menu).

## Unicron gaps
1. **`Metric` default size** draws the 2 px ink rule and stacks the delta under the value. M14 draws `$3.40` with "of $10.00 today" beside it and no rule. A `size="lead"` (number-metric with the hero's inline delta, no rule) would draw M14. Screen: Spend, phone.
2. **`Skeleton` default has no size of its own**; it is sized only by `className` (which the DSA counts). The app sizes it through a plain grid wrapper. A `size` or `shape` (`line`, `number-hero`, `bar`) would remove the wrapper. Screen: Spend, loading.
3. **`StatusItem` hover wash in stone**: the top bar's `Spend // …` text is 4.28:1 on the hover wash (axe serious) while the pointer rests on it after a click. Not this slice's part; the spend e2e moves the pointer off before axe. Screen: any page reached from the status (Spend).
4. **`ListRow` overflow button on a fine pointer** shows only on hover or focus; the phone sheet's menus are fine on touch. Not a defect, noted because the tests hover first.
5. Still open: A1–A4's (FloatButton off look and loading, FilterChipGroup describedby, footer reason alignment, sticky form footer).

## Asks of other owners
1. **F7 / integrator:** on `/spend` at the cap the phone's strip says `Spend // paused` over the page that says the same (`spend--paused__phone`). Hide the spend strip while `/spend` is on screen, as the needs-you strip hides in a chat.
2. **Lane C (C4):** `CapsLayer` for phone Settings: `<CapsLayer open onOpenChange />` reads the caps itself; pass `caps` if Settings already has them.
3. **Integrator:** the three single-locator edits above.

## Left out, and why
1. The four Metric tiles, This month, the monthly cap, Most expensive, and each agent's task list: the server has no such numbers (U-20).
2. Pull to refresh on Spend: not a list; the page reads on open, after a save and on Try again.
3. A per-alias cap change: the API has none (the alias caps follow the daily cap).

## Questions for Sean
1. The day overline `Spend // Thursday 11.12` uses the UTC day, since the cap resets at 00:00 UTC; late in the evening west of UTC it shows tomorrow's date. Fine, or the local day?
2. Alias bars are ink while there's room so the day's bar stays the page's one primary shape. Primary on all of them, as M14 hints?
3. "Triage BND-001, opened" combines the brief's two names. Fine?
4. Outside clicks on the Caps layer with a change typed also ask "Discard changes?" (brief 4.0 names Escape, scrim, close, Back). Keep?

## Not verified
- Real phones, touch, screen readers.
- What the review does when the person comes back from Claude Desktop after Triage (the test browser can't follow a `claude://` link, so the menu flow after Triage is tested on a fresh page).
- CI. Nothing pushed.

## Verification

From `/home/user/wt/warpcore-tasks`, `WARPCORE_E2E_PORT=5291` (artifact host 5292; both free when checked; every server stopped with its run). Load 15 to 25 from other lanes.

| Check | Result |
|---|---|
| `pnpm check > SP/wc/a5-check.log`, `a5-check2.log` | exit=1 both, only API "Hook timed out in 10000ms" in files this slice does not touch (monitor, pause, work, sources, gaming, tasks), as A1–A4 saw; the first run also had two web timing tests (conversation, shell) and the second run passed all web tests. Each step was then run alone: |
| API tests `--no-file-parallelism` | pass |
| Web unit tests | 482 of 482 after fixing a remount in the Caps block (481 of 482 before) |
| `pnpm build`, `pnpm perf:bundle` | pass: initial JS 366.7 of 367.5, CSS 37.2 of 38.5, largest lazy 438.1 of 451.5, total 2267.2 of 2319.5. No budget raised (initial JS has 0.8 KB left). |
| `pnpm ds:ratchet` | OK, no growth (overrides 2, look-alikes 0) |
| Look-alike script | 0 lines (an early `TriageButton` wrapper was turned into a render helper) |
| `pnpm lint:tokens`, typecheck | clean |
| `pnpm a11y` (all browser tests) | 593 of 595: conversation "Near cap" (fixed by locator 3) and phone-chrome "second press" (load timeout); then `conversation`, `phone-chrome`, `spend`, `monitor`, `routes`, `notices` together: 153 of 153 |
| Final `pnpm check > SP/wc/a5-check3.log` | exit=1 again, only the same API hook timeouts and one web timing test (`conversation.test.tsx` "keeps what was read back…", not touched here) at load 17 to 21. Then, on the committed code: web unit tests 482 of 482, typecheck and token lint clean. **No `pnpm check` exit=0 in this worktree under this machine's load**; CI is the backstop. |
| `pnpm shots --out SP/shots/after/warpcore/a5 -g 'spend\|tasks--monitor'` | 62 of 62 |
| `SHOTS_SEAN_OUT=SP/shots/built/warpcore pnpm shots --sean -g 'tasks--\|spend--'` | 160 of 160 |

### Pictures looked at
- `spend--page` beside `desktop-11-spend.png` and `mobile-14-spend.png` (graphite; stone by the Sean copies): hero, bar, blocks and Change words match; the differences are the brief's (no tiles, no month) and gap 1 on the phone.
- Warning, paused, caps (dialog and phone sheet), out of range, loading, failed, caps failed; monitor review (desktop dialog over Tasks, phone full sheet), monitor empty; medium for each.

## rules.md §12 self-check (by eye, both grounds)
- One primary: the day's bar on the page (no primary button); Save in the Caps layer; none in the Monitor review. The hero is exempt from hot spots.
- At most one yellow shape: none from these screens (warning is amber in Warpcore; the shell's needs-you is absent in these worlds). No live colour.
- Text on the 4 px grid from Unicron roles; spacing from the scale (24 between blocks, 36 between columns, 48 under the hero on desktop); widths from the reading column and the dialog sizes. No glass, no gradient, no literals (token lint clean), no className on a Unicron part (by reading: only plain `div`, `p`, `section`, `ul`, `form`, `h1`).
