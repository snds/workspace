# Lockdown vault-4: row swipes on a phone, with Lockdown's actions and their safety rules

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `vault`, worktree `/home/user/wt/lockdown-vault`, branch `wt/lockdown-vault`. Not pushed._

## Summary

- **Commit** on `wt/lockdown-vault`: COMMIT_SHA. The record in the repo is `docs/plan/72-redesign-swipes.md` (D800 to D807; D808 and D809 free).
- **Numbering departs from the slice text** (doc 71, D790–D799): vault-3 already took both. This is doc 72 with D800–D809. The vault lane runs one slot late, so vault-8 would reach D840, which is screens-1's. **The integrator should settle the vault lane's numbers.**
- **Built:** States / 01 Swipe actions (`51:8213`, stone `53:11782`), with brief V1's swipe table and rules.md 7.3's safety rules.
- **Counts (by reading):** className on a unicron part: desktop 0 (baseline 4), popup 0. Spread 0. Look-alikes 0 (`lookalikes.cjs`).

## Built, screen by screen

Pictures: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/drawn/`, scale 2, graphite and stone. Phone only: a swipe is a phone gesture, so there is no desktop picture.

| Picture | State | What it shows |
|---|---|---|
| `items--swipe-actions__phone__{graphite,stone}.png` | `desktop-vault-swipe-trailing` (new) | The list scrolled (the small "Items" title), Bluefin Bank (a login with a code) slid left: MORE and CODE neutral, PASSWORD outermost in the primary fill, 80 px tiles. |
| `items--swipe-favorite__phone__{graphite,stone}.png` | `desktop-vault-swipe-leading` (new) | Bluefin Bank alerts slid right: FAVORITE, the one leading tile, 80 px. |

- **Checked beside** `states-01-swipe-actions.png` and `-stone.png`: the tiles, their order, tones, icons and widths, the row's words sliding with it, and the scrolled chrome match. One difference is on purpose: the frame opens two rows at once; the app opens one at a time (pressing another row closes the first), so each side is its own state. The bottom row shows the active tab only while scrolled (found-5's shell, as States / 02).
- **844 × 390** (not sent; `$S/shots/after/lockdown-vault-land/`): the same tiles beside the rail; a phone on its side swipes. **768 × 1024**: medium width does not swipe (the ⋯ menu only), so the swipe states stop there by design.
- **rules.md §12, by eye:** one primary per layer (the outermost tile; the + is the bottom row's own layer); tiles on the 4 px scale, no radius, no glass or gradient; no yellow; the live colour unused; words in capitals from unicron, US spelling.

## What changed

- `features/organization/row-menu.tsx`: `swipeOffer(row)` (brief V1's table as tile names), `useRowSwipe(row, handlers, openMenu)` (the `SwipeRowAction`s, with the row menu's own calls and toasts), and a `swiped` prop on `RowMenuItems` that leaves out what the swipe repeats (Add to favorites, Unarchive, Restore).
- `features/vault/item-row.tsx`: a `swipe` prop. With it the row is `<li>` → `SwipeRow` → the same `ListRow` (as a `div`). MORE opens the row's own menu.
- `features/vault/vault-view.tsx`: passes `swipe` on a phone only (`frame.phone`: the phone and rail layouts).
- `features/vault/quick-copy.ts`: `useCodeCopy` (CODE: finds the code's field in the core's codes list, keeps only its id, copies through `copy_code` and the gate).
- Tests: `features/vault/swipe.test.tsx` (new, 12); `features/organization/row-menu.test.tsx` (the 390 px case reads Favorite and More where the desktop reads Add to favorites).
- Harness: `states/vault.tsx` (two states with `built`; `desktop-vault-reload-failed` picks `Favorite` on a phone); `states/steps/vault.ts` gains `swipeRow(title, side)`.
- Search (vault-5) reuses `ItemRow`; it swipes once it passes the same `swipe` handlers.

## Left out, and why

- **Medium width swipes.** The slice and brief say phone rows. A touch tablet at 768 keeps the ⋯ menu.
- **Haptics, and the frame's two rows open at once** (see above).
- **"More" in the ⋯ menu.** unicron lists every swipe action in the row's menu, MORE included, so the phone menu starts Favorite, More, Code, Password. "More" there reopens the same menu. unicron gap 1.

## Unicron gaps

1. `SwipeRow` lists `MORE` in the row's menu; there is no way to mark an action as the row's own menu. Screen: any phone item row's ⋯ menu.
2. `SwipeRowAction` has one `label` for tile and menu, so the menu says "Password", not "Copy password". Screen: the same menu.
3. The full-swipe line (60% of a 390 px row = 234 px) sits inside the three tiles' open width (240 px): a drag that shows all three fully may copy. Safe (a copy is reversible; a gated item still asks) but surprising. Screen: States / 01's trailing swipe.
4. `SwipeRow` has no `render` prop, so it needs a plain `<li>` around it in a list. Screen: every phone list.
5. No `openMenu()` from an action: MORE dispatches a `contextmenu` on the row. Screen: the MORE tile.

## Questions for Sean

1. D800: the swipes as brief V1's table: is FAVORITE on the right, and no right swipe on archived or deleted rows, right?
2. D803: the swipe actions at the top of the row's ⋯ menu, with Add to favorites dropped there as a repeat of Favorite: is that right, or keep both words?
3. D805: the copy tile says what it copies (WI-FI PASSWORD, RECOVERY PHRASE). A long word may wrap in 80 px. Shorter words (COPY), or as is?
4. New: should a touch tablet (medium width) swipe too?
5. New (gap 3): should a three-tile row be harder to full-swipe on a 390 px phone?

## Not verified

- These cannot run here, so they were not checked: `pnpm ds:ratchet` (counted by reading instead), WebKit, the Tauri shell's clippy and tests, cargo deny and vet.
- A real finger on a real phone; the capture and the tests use synthetic pointer events. No screen reader went through the tiles (they are `aria-hidden`; the menu is the path).
- The web vault's phone list swipes the same way (it mounts the same `VaultView`); its e2e does not swipe.

## Checks

CHECKS_PLACEHOLDER
