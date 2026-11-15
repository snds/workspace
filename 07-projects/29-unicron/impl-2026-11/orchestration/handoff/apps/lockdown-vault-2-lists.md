# Lockdown vault-2: the item lists (rows, views, kinds, sort and group, empty, loading, error)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `vault`, worktree `/home/user/wt/lockdown-vault`, branch `wt/lockdown-vault`. Not pushed._

## Summary

- **Commit** on `wt/lockdown-vault`: `38d72d6`. The record in the repo is `docs/plan/70-redesign-lists.md` (D780 to D787; D788, D789 free).
- **Numbering departs from the slice text** (doc 69, D770–D779), because vault-1 took doc 69 and D770–D777. This is doc 70 with D780–D789. Later vault slices keep moving one on; vault-8 would collide with screens-1 (D840). **The integrator should settle the vault lane's numbers.**
- **Built:** brief V1 (rows, every view and kind, scopes, sort and group, the row menu, every state), X6's long lists, 5.2's empty states.
- **Counts (by reading):** className on a unicron part: desktop 0 (baseline 4), popup 0. Look-alikes 0 (`lookalikes.cjs`).

## Built, screen by screen

Pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/`, `__phone__` (390 × 844) and `__desktop__` (1440 × 900), graphite and stone, scale 2.

**Drawn** (`drawn/items--<screen>`):

| Picture | State | Beside Figma |
|---|---|---|
| `items--list` | `desktop-vault-filled` | Desktop / 01's list pane: the search field "Search 41 items", letter headers `A // 02`, 92 px rows with the title, the mono site and the methods in words at the right. Differences, each from data or the brief: the field's trailing slot holds Sort and group and Check again; rows of other kinds say their kind (`IDENTITY`, `CARD`); a row with no plain field has no mono line (66 px). Mobile / 01: the shell's head (`ALL VAULTS // 17 TYPES`, Items 41, the chips) plus the sort and Check again buttons on the title line; no letters on a phone (as drawn). Phone 01's yellow strip is edges-1's; its slot sits above the bottom row as drawn when a reminder is in the fixture. |
| `items--loading` | `desktop-vault-loading` | States / 04: five skeleton rows, no count, the strip "Unlocking // Opening your vault" (found-5's honest words, no "Decrypting 248"). The bars sit 16 in from the edge; the hairlines run the column's width. |

**Undrawn** (`undrawn/items--<screen>`): `error` (nothing loaded: critical Empty State with TRY AGAIN), `failed-reload` (rows kept under a critical Banner), `empty` (beside the sidebar its NEW ITEM is the way in; on a phone and at medium the Empty State's NEW ITEM opens the New item menu), `long` (300 rows, only those in view drawn), `sort-menu`, `recently-changed`, `row-menu`, `favorites`, `passkeys`, `cards` (Desktop / 03's list pane: `CARDS 02`, SORT, the vault as each row's words, no letters), `wi-fi`, `contacts`, `archived`, `recently-deleted` (the caption from each vault's `trash_days`), `recently-deleted-empty`, `vault` (the Family scope: its header and the chips of the kinds it holds), `web-list` (the web vault).

Looked at 768 × 1024 and 844 × 390 too (`$S/shots/after/lockdown-vault-v2/`, not sent). At medium the shell's switcher head with the chips, the sort beside Check again. On a phone on its side the shell draws the page head collapsed with no actions, so the list adds its sort button in a row above the rows (see gaps).

## What changed

- `features/vault/vault-view.tsx`: the whole list (heads by width, the sort menu kept per device, states, empty words, the windowed groups, the reported findings).
- `features/vault/item-row.tsx`: unicron `ListRow` (inline, plain meta, compact by density, `<li>`), marks, words, the menu.
- `features/vault/list-model.ts`: `GroupBy` gains `letter` (D780), `defaultGroup`, `groupFor`, `letterOf`, `viewOfKind`, `scopeChips`, `monoLine`, `methodWords`, `findingWords`, `rowWords`.
- `features/organization/row-menu.tsx` (`RowMenuItems`) and new `row-menu-layers.tsx` (History and Delete for good, once per list); `org-model.ts` gains `rowMenuOffers`.
- `features/vault/quick-copy.ts`: X2's toast words (`copiedWords`, `cancelledWords`).
- **Outside the slice's listed paths, in the vault lane:** `detail-model.ts` exports `kindWord`; `search-view.tsx` (vault-5's) starts with what was typed in All items' field (new `search-words.ts`), goes back to All items when that field is emptied, draws its rows in a `<ul>`, and its rows lose the copy button; `palette/quick-palette.test.tsx` names the new toast words.
- Harness: `states/vault.tsx`: 18 states gained `built`; new `desktop-vault-reload-failed` and `desktop-view-cards`; the search states go through the Search place; the row-menu steps match `/^More for …/`; the palette states open with Ctrl+K (the toolbar button is gone); `desktop-vault-duplicates` reaches the review through Health.

## Left out, and why

- **Share… in the row menu**: `ItemShare` (edges-8) cannot open from a menu (as vault-1).
- **Swipes and a copy from the list on a phone**: the V1 swipe table is its own slice (slice 5).
- **Find duplicates in the web vault's list stays**: the web's Health (`WebSecurityView`) has no rows to open the review with, and `web-app.tsx` is frozen. **Request to the integrator / vault-8:** pass rows and the open-item callback to `WebSecurityView`, then drop the button (`surface === "web"` in `vault-view.tsx`).
- **Check again on a phone held sideways**: the shell's collapsed page head drops its actions; the pull still runs a sync. Foundation's to settle.

## Unicron gaps

1. `ListRow`'s ⋯ name joins `menuLabel` and the whole title line, marks included ("More for Bluefin Bank Favorite"). Screen: every row with a mark.
2. `ListRow`'s title wraps; X6 wants one line cut at the end. Screen: a long title in any list.
3. `ListRow` keeps its menu's open state inside, so found-4's `useRowMenuKeys` cannot drive it (it handles the same keys itself).
4. No windowed list part; `useWindow` is app code. Screen: a list over 200 rows.
5. A collapsed `AppFramePageHead` (short screens) drops `actions`. Screen: Items at 844 × 390.

## Questions for Sean

1. D780: letters on a desktop's All items and none on a phone, as drawn; D93's by-type kept in "Sort and group". Supersedes D93's default.
2. D781: rows in words only (no glyphs, no copy button); the vault as the words in a kind view.
3. D783: typing in All items' field opens Search, and emptying it returns to the list. Fine?
4. New: letters only in All items; a kind, a view or a scope is one list unless grouped by type (Desktop / 03 draws no letters). Right?

## Not verified

- `pnpm ds:ratchet` (counted by reading), WebKit, the Tauri shell's clippy and tests, cargo deny and vet: not runnable here.
- The window's scroll math and sticky letters in a test (jsdom has no layout); `items--long` shows them.
- A real screen reader through the row menu.

## Checks

- `LANE=1 … checks.sh vault-2 desktop web capture` (`$S/lockdown-gw/logs/vault-2/summary.txt`): 19 of 20 exit=0; web-e2e failed 1 (finish.spec: two "New item" buttons, the sidebar's and the empty All items'). Fixed: the Empty State no longer repeats NEW ITEM beside the sidebar.
- `vault-2b` (same three groups, after the fix): web-e2e 16 of 16 (the find flow through `steps/search.ts`/`items.ts` passes: typing in All items opens Search, emptying returns to the list), capture typecheck, lint, build and engines exit=0. desktop-test and desktop-bare failed at load 23 on "Test timed out in 5000ms" (first-run, item-editor, template-designer, and two of my row-menu tests). I split the row-menu tests into lighter ones (no timeout raised, nothing weakened).
- `vault-2c desktop` (after that): every step exit=0 except desktop-test, 4 failures at load 20 in files this slice does not touch (3 timeouts, 1 scrambled `user.type`); the same suite in desktop-bare in that run passed 460 of 460, and those three files re-run alone pass 11 of 11. The known load timeouts of found-1, found-5 and vault-1.
- `count-classname.mjs`: desktop 0 (baseline 4), popup 0. `lookalikes.cjs`: 0.
- `pnpm shots --sizes 1440x900,390x844,768x1024,844x390 --only desktop-vault --only desktop-view --only web-vault --only desktop-scope --only desktop-palette`: 256 pictures; 8 failed on the first pass (the sort button and Check again missing on a phone on its side; a phone's sort sheet uses another role); fixed and those 4 states retaken at all 4 sizes (`--skip-axe`): 40 of 40. So 0 failures.
- `pnpm shots:built --only desktop-vault --only desktop-view --only web-vault --only desktop-scope`: 76 files, exit 0 (4 drawn, 72 undrawn). Note: the later `desktop-vault-*-empty` change only drops a button beside the sidebar; `items--empty__desktop__*` were taken after it.
- No server of mine is left running (the capture server and the e2e server stop with their runs). Disk had 2.7 GB free at the start (under the 3 GB guide, which is for making worktrees; this lane's worktree already existed).
