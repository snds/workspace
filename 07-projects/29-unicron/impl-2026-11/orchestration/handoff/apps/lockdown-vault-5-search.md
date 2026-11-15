# Lockdown vault-5: Search, Quick access with GO TO, and the quick-access window

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `vault`, worktree `/home/user/wt/lockdown-vault`, branch `wt/lockdown-vault`. Not pushed._

## Summary

- **Commits on `wt/lockdown-vault`:** `2563305` holds **vault-4's** work. vault-4's session left it uncommitted: its desktop checks had passed and its web e2e was cut off. I committed it as it was, under its own message, so it would not mix into this slice. Its hand-off still says COMMIT_SHA and CHECKS_PLACEHOLDER. This slice's run of desktop, web and capture covers it. **This slice: `935497f`.**
- **Numbering:** this is doc **73** (`docs/plan/73-redesign-search.md`) with **D810 to D818**. The slice text said doc 72 with D800–D809, but vault-4 took both. The vault lane now runs two slots late, so the integrator settles the numbers at the fold.
- **Counts, by reading:** className on a unicron part: desktop 0 (baseline 4), popup 0. `lookalikes.cjs`: 0 look-alikes.

## Built, screen by screen

The pictures are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/`, at scale 2, in graphite and stone.

| Picture | State | What it shows |
|---|---|---|
| `drawn/search--results__phone__*` | `desktop-vault-search` (now phone only) | Mobile / 15. The field is labeled "Search Personal, Family and Work". The results are grouped by vault (`PERSONAL 01`, `FAMILY 01`, `WORK 01`) with the words highlighted. The search button is current. |
| `drawn/search--no-results__{phone,desktop}__*` | `desktop-vault-search-none` | Mobile / 14 and Desktop / 11: `SEARCH // 00`, "No item for zebra.", the drawn body text with the vault names, and NEW LOGIN. The breadcrumb reads `SEARCH` and the status line `00 RESULTS`. |
| `undrawn/search--results__desktop__*` | `desktop-vault-search-wide` (new) | Desktop / 11's frame with results. A result is open beside the list, and the status line reads `03 RESULTS`. |
| `undrawn/search--recently-used__{phone,desktop}__*` | `desktop-vault-search-recent` (new) | Before anything is typed: `RECENTLY USED 05`, newest first. |
| `undrawn/quick-access--items__desktop__*` | `desktop-palette-search` | ITEMS as compact ListRows. Each has the highlighted words and the mono line `user // host`. The key line under the list shows Enter Open, Ctrl+Enter Copy password and Fill in the browser. |
| `undrawn/quick-access--go-to__desktop__*` | `desktop-palette-go-to` (new) | "No matches. Try fewer letters." Under it is GO TO: Settings with its Ctrl+, key, then This PC, Browsers, Quick access, Appearance and the other sections. The last row is below them in the list's scroll. |
| `undrawn/quick-access--window-locked__desktop__*` | `desktop-quick-window-locked` | AppFrameFocus with the mark only, "Lockdown is locked.", UNLOCK as the one focused primary, and NOT NOW. |

- **Compared beside the Figma PNGs:** the field, its label, the groups with their counts, and the Empty State's words and button match. These differ on purpose (undrawn 6.3 and cross-app §9):
  - `SEARCH // 00` and `SEARCH` replace the drawn `RESULTS // 00` and `ITEMS // SEARCH`.
  - The detail pane says "Nothing open." where the frame is blank.
  - The field is unicron's SearchField, so it has a glyph and a clear button.
- **Known differences:**
  - On a desktop, the Empty State sits 16 px right of the field. This is EmptyState's own padding, the same on every list's empty state. On a phone it lines up with the field.
  - The phone's current search button is drawn in inverted ink, not the drawn primary green. That is the shell's FloatButton (found-3), not this slice.
- **Not sent:** `desktop-vault-search-scoped` (EVERYWHERE / FAMILY chips with `SEARCH // FAMILY`), `desktop-palette` (empty), `desktop-palette-crown-jewel`, `desktop-quick-window-open`. All of them were taken in `$S/shots/after/lockdown-vault/`.
- **Other widths:** I looked at 768×1024. The 844×390 landscape size was not taken.
- **rules.md §12, by eye:**
  - The field is the focal point and has the only focus border.
  - Each layer has one primary: UNLOCK in the window. The palette has none, and NEW LOGIN is secondary.
  - Highlight uses primary-soft. The live colour and yellow are not used.

## What changed

- `features/vault/search-view.tsx`:
  - The scope chips, RECENTLY USED, groups via `groupByVault`, and `ItemRow` with the row menu and phone swipes.
  - Escape twice goes back to the list Search came from.
  - Adds `useCrumb` and `useStatusItem`.
  - Adds the Banner for a failed row action.
- `features/vault/search-words.ts`:
  - `searchWith` is now heard by an open Search through `onSearchWith`.
  - Adds `rememberWhere` and `openedFrom`.
- `features/vault/item-row.tsx`: a `highlight` prop (additions only).
- `features/vault/vault-view.tsx`: records where it is for Search, and offers routes to the palette.
- `features/palette/quick-palette.tsx`:
  - Rebuilt per X4.
  - New props `onGo`, `onLock` and `surface` (additions only).
  - ⌘K is off at the compact width.
- `features/palette/palette-model.ts`: `goToRows` and `GO_TO_FROM = 2`.
- `features/palette/palette-routes.ts` (new): a stand-in. See the integrator asks.
- `app/quick-window.tsx`: the locked state uses AppFrameFocus.
- Tests:
  - `search-view.test.tsx` (new, 15).
  - `quick-palette.test.tsx`: every earlier test is kept, with counts now taken inside ITEMS, the new placeholder, and the shown code as a CodeDisplay. Plus 7 new tests.
  - `quick-window.test.tsx`: re-queries the main after the lock state arrives, plus 1 new test.
- Harness:
  - `states/vault.tsx`: 4 new states, `built` on 7, and the palette states without a phone width.
  - Palette fills now target `/^Search Lockdown$/`. Before, the All items field caught the fill.
- `apps/web/e2e/steps/search.ts`: the new placeholder, and `paletteResults` scoped to ITEMS.

## Left out, and why

- **The shown code sits under the list, not in its row.** A CodeDisplay has a real copy button, which is not allowed inside an option (axe nested-interactive).
- **The quick-access window's GO TO is Lock only.** The window has no host command to open a place in the main window, and adding one would be a backend change.
- **Escape from Search reached from Codes, Settings or Sharing** goes back to All items. Only the vault lists record where they are.
- **GO TO starts at two letters.** One letter matched nearly every place and buried the items.

## Asks for the integrator (hot files I may not edit)

1. **`App.tsx`:** pass `onGo={go}`, `onLock={lockNow}` and `surface="desktop"` to `<QuickPalette>`.
2. **`web-app.tsx`:** pass the same, with its own go, lock and `surface="web"`.
3. Then delete `features/palette/palette-routes.ts` and its `useOfferRoutes()` calls in `vault-view.tsx` and `search-view.tsx`.

Until then, the palette uses the shell `go` that VaultView and SearchView hand over. Lock calls `client.lock()` and fires a `visibilitychange`, so the lock watch sees the lock at once.

## Unicron gaps

1. There is no compact-row CommandItem. Quick access renders `ListRow` as `CommandItem` (through its `render` prop), which merges two class sets. Screen: Quick access.
2. `CodeDisplay layout="compact"` holds a button, so it cannot sit inside a command option. Screen: Quick access with a code shown.
3. `AppFrameFocus` is always a `<main>`, so the window swaps landmarks between states. Screen: the quick-access window.

## Questions for Sean

1. D811: the scope chips come from the list you were in. Archived and Recently deleted start chosen. Is that right?
2. D813: should GO TO start at two letters?
3. D816: is it fine for a shown code to sit under the list rather than in its row?
4. D818: the palette's line under each title reads `user // host` instead of the template name. Is that right?
5. New: should Escape go back to Codes or Settings when Search was opened from there? That needs the shell's `lastSection`.

## Not verified

- Not runnable here: `pnpm ds:ratchet` (counted by reading instead), WebKit, the Tauri shell's clippy and tests, and cargo deny and vet.
- The Lock stand-in in a real Tauri window.
- The quick-access window at its real size: the capture draws it in a 1440 page.
- A screen reader going through GO TO.

## Checks

`LANE=1 LOCKDOWN_REPO=/home/user/wt/lockdown-vault LOCKDOWN_E2E_PORT=8821 checks.sh vault-5 desktop web capture`: all 20 steps exit=0. That covers desktop lockfile, typecheck, lint, test (259 s), build, classname and bare; web install, wasm, typecheck, lint, test, build, cargo and e2e (536 s, including finish.spec's quick-access typo test and the web-vault find steps); and capture install, typecheck, lint, build and engines. The log is `$S/lockdown-gw/logs/vault-5/summary.txt`.

An earlier full `vitest run`, made while other lanes loaded the machine (load average 26), timed out 24 tests at 5 s. These were unrelated suites such as first-run and backups. The checks run above passed every one; no timeout was raised.

`pnpm shots --sizes 1440x900,390x844,768x1024 --only desktop-vault-search --only desktop-palette --only desktop-quick-window` runs strict with 0 failures, in `$S/shots/after/lockdown-vault`. `shots:built` took 18 pictures. All servers have stopped; port 8821 is free.
