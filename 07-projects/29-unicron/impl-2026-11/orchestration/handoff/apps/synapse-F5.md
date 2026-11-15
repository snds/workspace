# Synapse F5: list beside detail, peeks and focus, proven on Checks

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice F5 of the Synapse rebuild. An earlier run of this slice was cut off by an account limit; this run reviewed its uncommitted work, kept it (each change judged sound), fixed the one gate failure it left, ran the gate and committed._

## Summary

- **Done.** One commit, `23700ba`, on `claude/keen-ritchie-q2hgb2` in `/home/user/synapse`, on top of `9837556`. **Not pushed.** Trailer: Claude Opus 5.5.
- **Shared pattern:** `app/src/shared/list-detail/` (ListDetail, DetailColumn with the focus toggle, ViewsRow, NothingChosen, DetailActions, Gone, copy link, useAddressSelection, useAddressFocus, widths), `app/src/shared/peek/` (registry by glob over `places/*/peek.tsx`, Peek, PeekHost, openPeek), `shared/severity.tsx` (SeverityMark), `shared/agent-fix.ts`, `shared/format.tsx`.
- **Checks rebuilt** on it (`app/src/places/checks/`). HealthView and HealthRow are deleted (their content lives in the place folder). Scorecards moved to Imports.
- **Gate green** (table below). Look-alikes 3, baseline 3.

## The gate (working tree at commit)

| Check | Result |
|---|---|
| `npx tsc --noEmit` | 0 |
| `npm run build` | 0 |
| `npm test` | 0: 273 tests, 272 pass, 1 skipped |
| `npm run a11y` | 0: 140 screen states and 4 interruptions at 1280×800 and 390×844 × stone and graphite; 0 serious or critical; 0 `NOT CHECKED`; 0 touch targets under 44 px in the chrome or on a built screen (139 listed on screens not rebuilt) |
| `python3 scripts/name-ledger.py` | 0 (ledger drops HealthView.tsx and Inspector.tsx, which no longer name the product) |
| `python3 scripts/check-schemas.py` | 0 |
| `python3 scripts/template-check.py` | 0 |
| `sy-allowlist.py` | 0: 94 called, 101 allowed, 0 missing |
| Look-alikes (`lookalikes.cjs`) | 3 (Field, ItemLine, StatusItem; all older); baseline 3 |
| `npm run ds:ratchet` | Not run here. By reading: no `className` on a Unicron part in the new files |
| cargo | Not run; no Rust changed |

Logs: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/logs/synapse-F5/`.

The one fix this run made: the earlier run's a11y failed with `NOT CHECKED Phone: second tap on the active tab` (both themes), because Checks is now a pushed screen with no tab bar. The entry in `scripts/screens/shell.mjs` now starts from Projects (Overview active) and checks the same thing; it was not loosened.

## What was built, screen by screen

### List beside detail (Y-03, contract 5.1c C8)
- `ListDetail` on `AppFrameList` / `AppFrameDetail`: list 432, a rule, detail 648. `widths.ts` states the give-way order in numbers (detail to 480, then list to 320, then the sidebar as its rail, then push); `widths.test.ts` holds it. At medium and on a phone the detail is pushed (back in the status line / top bar).
- Selection in the address (`check=`, D107) via `useAddressSelection`; a pushed detail adds a history step, a split one replaces.
- `NothingChosen`: section overline, "Nothing open.", "Pick a check to see it here." Checks chooses its first row by itself (its list puts what needs you first), only beside the detail.
- `ViewsRow`: line Tabs bound to `tab`, under the head and above the chips. Replaces the pane bar; `controls.test.ts`'s pane-bar rule is now the views-row rule.
- `DetailActions`: one declaration renders the inline row (primary first, 24 under the content) at medium and expanded, and registers `usePhoneActions` on a phone.
- Focus: maximize/minimize toggle (`aria-pressed`), `focus=1`.
- Arrival: scroll, select, ring (no ring under reduced motion); a gone item shows "That item isn't here any more." with Back to list.
- Copy link in every detail and peek overflow; Cmd+Shift+C presses it.

### Peek (Y-03 rule 4)
- `AppFramePeek`, non-modal, right 648, no scrim; back when opened from another peek; kind as overline; title; Open in {section} (launch); overflow with Copy link; close; Esc. `peek=<kind>:<id>`, closing clears it and returns focus to the opener.
- Kinds, each in its place's `peek.tsx` with today's sheet content: checks `check`, `fix`, `fixrun`; harnesses `proposal`, `run`; knowledge `file`; skills `skill`; graph `node`; workspaces `finding`; projects `doc`.
- `InPlace.tsx` now opens peeks (`useOpenInPlace` kept as the alias). Grep: nothing under `app/src/shared`, `InPlace.tsx` or `DetailSheet.tsx` imports from `places/` or a lane component except the peek glob (`shared/hooks.ts` and `shared/agent-fix.ts` read `components/settings/store`, a store, not a component).
- **The page under a peek does not move:** pxdiff of 1440×900 shots with and without a peek, Checks and Overview, both themes: 0 pixels differ left of the peek's edge (x 743 on Checks, x 720 on Overview).

### Checks (drawn: Mobile 03 `42:392`, Mobile 04 `42:657`, Desktop 03 `43:1292`)
- PageHead lg `CHECKS // {n} FAILING`, title Checks with the count; Check again in the head's actions on a phone.
- Views Checks, Fixes n, Tools n (Fixes and Tools show today's content in the new frame until F7 and A2).
- Chips FAILING n (default), UPKEEP n, MIGRATION n (only while `overview.migrated` is false); upkeep and migration are read-only lists as Y-07 words them.
- Groups by remedy, with header actions: Ready to review (REVIEW), {app name from brand.json} can fix (DRAFT n: `draft_fixes`, toast with Review), An agent can fix (FIX n or DRAFT n by `isBulk`, opening today's cost check), Needs your decision (none). The decisions sheet folds into its group; `remedy=decision` lands on it.
- Row: SeverityMark of the worst issue, title, `{n} ISSUES // {check}`, a run Badge during a run, a trailing action on desktop that never opens the row.
- Detail: PageHead md `{check} // {category} // {severity}`; FieldRows FILE (OPEN as a file peek) or FILES (20 at a time, Show 20 more), FIX KIND, WHY NO AGENT; Suggested fix; Issues; the action row by remedy; Copy as prompt shows Copied for 2 s with its caption.
- `?issue=` selects its check and rings the issue; `from` is ignored.
- Phone: pushed (back, no tab bar, the strip), views under the head, detail pushed with a neutral overflow FloatButton and the extended primary (FIX, DRAFT, REVIEW, COPY PROMPT).
- SeverityMark: critical `misuse--outline` in critical-text, high `warning--alt`, medium `warning--diamond`, low `information--square`, info `information`; the word in the tooltip and read aloud. `severity-marks.test.ts`.
- Health's Scores tab is a Scorecards section on `/import`; `/health?tab=scores` redirects there.
- `lib/remedy.ts` group titles follow Y-07; `remedyTitle` puts the app's name in; `isBulk` tested.
- Glossary gains Checker, Gate, Upkeep, Baton, Memory tier.

### Screen entries
Kept names now show the new screens: `Health: issues`, `Health: an issue's sheet`, `Health: create and import` (lands on Scorecards). New in `screens/checks.mjs`: Checks: a check open; an issue link; upkeep; migration; focus; a peek over Overview.

## Shrink order (working shots of `Health: issues`)
At `--size 1320x860`, `--size 960x600` and `--viewport medium`, both themes, in `logs/synapse-F5/widths/`. Looked at: 1320 keeps list and detail with the detail narrowed; 960 and medium show the list alone with the detail pushed.

## Pictures for Sean

`/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/synapse/`, graphite and stone each:

| File | Compared with |
|---|---|
| `drawn/checks--list__{desktop,phone}__…` | `desktop-03-checks-failing-detail.png`, `mobile-03-checks-failing.png` |
| `drawn/checks--detail__{desktop,phone}__…` | `mobile-04-check-detail.png`, the detail column of desktop 03 |
| `undrawn/checks--upkeep__{desktop,phone}__…` | — |
| `undrawn/checks--migration__{desktop,phone}__…` | — |
| `undrawn/checks--peek__{desktop,phone}__…` | — (a pushed screen on a phone) |
| `undrawn/checks--focus__desktop__…` | — |

Differences from the drawn frames, on purpose: rows are checks grouped by remedy (Y-07), not single issues with IDs like `K-14` (no such IDs in the data); the needs-you block stands at the top of the detail (Y-04); no "212 OF 218 PASS" (no passing count in the data); no Ignore (no backend); sample names and counts, not Figma's.

## The critical mark beside the selected row's edge

Measured on the selected row's 2 px edge (`primary`) and the mark (`critical-text`), from pixels:

| Theme | Mark | Edge | ΔEOK mark vs edge | APCA mark vs edge | Mark on the selected row: ΔEOK / APCA |
|---|---|---|---|---|---|
| stone | rgb(99,40,36) | rgb(171,0,106) | 18.7 | Lc 11.2 | 54.7 / Lc 75.8 |
| graphite | rgb(252,200,194) | rgb(185,13,117) | 39.3 | Lc −56.8 | 60.7 / Lc −77.6 |

In stone the two are close in lightness (Lc 11). They stand 16 px apart and the mark carries its own shape and word, so meaning never rests on the colour; question 2 below.

## Self-check, rules 12
By eye on every picture: one primary per layer (the group's or the detail's action; on a phone the extended float); one yellow shape (the block or the strip); no glass, blur or decorative gradient; spacing from Unicron parts plus the 4 px scale. The density meter was not run.

## Left out, and why
- Ignore, passing and ignored counts, issue IDs (no data or backend).
- Fixes and Tools redesign (F7, lane A); row swipes and list states (F6).
- Pull to refresh on Checks: `onRefresh` is wired to the frame; not tested by finger.

## Unicron gaps
1. `AppFramePeek` has no slot for an inline action row under the content; the app adds a plain wrapper (`data-slot=detail-actions`). Screen: `checks--peek`.
2. A FieldRow's action hangs 12 px past the row, which makes a peek body scroll sideways; the app clips it. Screen: `checks--peek`.
3. No Unicron SeverityMark; built app-level from Icon (contract lists the map; ask whether it belongs in Unicron). Screen: `checks--list`.
4. Earlier slices' gaps (F4 1 to 7) still stand.

## Questions for Sean
1. Checks on a phone is now pushed with no tab bar (Mobile / 03), which reverses F4's choice (States / 02 drew the tab bar). Which?
2. The critical mark and the selected edge in stone are close in lightness (Lc 11). Keep, or move the mark further from primary?
3. Rows are checks grouped by remedy, not issues: OK as the Y-07 brief proposes?
4. Scorecards under Imports: right home?

## Not verified
- A real phone, WebKit, the Tauri window.
- The DSA ratchet (CI runs it).
- Reduced motion by picture (the ring's code path read and the arrival unit-tested).
- Draft/Fix actions against the real service; the cost check before Fix (sample only).
- Pull to refresh and swipes by finger.

## Servers
Two `vite preview` servers left by the earlier, cut-off run of this slice (ports 4346 and 4871, serving `/home/user/synapse/app`) are still running: stopping them was refused by the permission system in this session. Please stop them (`pkill -f "vite preview --port 4346"`, `pkill -f "vite preview --port 4871"`). This run's own a11y server (port 4316) is stopped.
