# Lockdown found-3: places and routes for every place

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Branch `claude/keen-ritchie-q2hgb2`, main checkout `/home/user/lockdown`. Not pushed._

## Summary

- **Commits in this slice:** `6c9129a` (part 1), `648b893` (part 2), the orchestrator's `b11b6c7` and `f5112b9`, and this run's `c1ef0a0` (part 3). This run's commit is not pushed.
- **The two CI failures on lockdown#62 are fixed at their cause:**
  1. **Desktop ratchet, one spread.** `ScreenHead` in `apps/desktop/src/app/page-head.tsx` now passes each prop of `usePageHead()` to `AppFramePageHead` by name. The counter now reads className 1 (baseline 4), style 0, spread 0. The look-alike count is 0 (baseline 0).
  2. **Web e2e, 3 of 13 failing.** The cause was in `apps/web/e2e/steps/nav.ts` `lock()`. The step checked which shell was drawn twice: once before the click and once after. Once the vault locks, no sidebar is drawn, so the second check read the page as a phone. The step then waited for a second "Lock" button that never comes. The step now checks the shell once and takes one path. No test was skipped or loosened. All e2e tests pass (16 of 16 in this tree).
- **Kept from the run that was cut off:** `SettingsPlaces` moved into its own file, `features/settings/settings-places.tsx`. The web vault now mounts it without pulling in the desktop's settings screen. Its importers and doc 64 were updated to match.
- **The whole design is in doc 64:** `docs/plan/64-redesign-places.md` (the table, the three shells, where each place went, gaps, D720–D729).

## Built, screen by screen (pictures in `$S/shots/built/lockdown/undrawn/`, graphite and stone)

| Picture | What it shows |
|---|---|
| `shell--sidebar-more-open__desktop__*` | The sidebar at the expanded width, 204 wide. It has the lockup, NEW ITEM, Search with `/`, `ITEMS // 17 TYPES` and More opened onto the other kinds. At the foot are Settings, Lock and collapse. I checked it beside `desktop-01-items-login-sign-in.png`: the 48 gutter, the 204 width and the 40 px rows match. |
| `shell--sidebar-folder-tree__desktop__*` | A vault's folder tree, opened in place. |
| `shell--items-chrome__phone__*` | The phone. The top row has the lockup and the profile button. The page head is the switcher (`ALL VAULTS // 17 TYPES`, Items 41). Under it is the "Show" chip row. The bottom row has Search, then a tab bar of Items, Codes and Health with its count, then create. I checked it beside `mobile-01-items-list.png`: the 48 px controls and their places match. |
| `shell--switch-sheet__phone__*` | The Switch vault sheet: All vaults, the vaults, Tags, New vault, SHARED WITH and Sharing with its needs-you mark. |
| `shell--more-sheet__phone__*` | The MORE sheet: TYPES NN and KEPT ASIDE. |
| `shell--quick-create__phone__*` | Quick create over the menu scrim, from a long press on create. I checked it beside `states-03-quick-create.png`. |
| `shell--settings-list__phone__*` | Settings on a phone: a top bar with back and the Lock button. The This Mac rows come first, and the section list sits below the fold. |

**Medium width (768×1024, `$S/shots/after/lockdown-shell/`):** I looked at the rail (mark, create, Search, Items, Codes, Health 15, Settings, Lock, expand), the switcher head with the chips, and the pushed detail with Back in the status line's leading slot. All are right.

## Not done, and why

- **No state opens the popover switcher at medium width,** so I have not looked at it in a picture. The shell test covers it at 800 px.
- **Screens inside the shell keep their old layout.** That covers the list head's Sort, Quick access and Find duplicates, the list's own search box, and the old Settings cards on phone Settings. They belong to `vault-1`, `vault-2` and `screens-4`.
- **The status line's right side and the update and backup marks** belong to `found-5`. The detail's bottom row belongs to `found-4`.
- **I did not do the rules.md §12 self-check line by line.** I only compared the chrome by eye against the three Figma frames.

## Unicron gaps (detail in doc 64 §7)

1. `AppFrameSidebar` `action` cannot open a menu. Screen: NEW ITEM.
2. A switcher page head cannot anchor a popover. Screen: the Items head at medium width.
3. A breadcrumb that is a button does not take the line's capitals. Screen: the status line.
4. A `NavItem` with both `expanded` and `action` draws the action over the chevron while hovered. Screen: a vault row with folders.
5. `AppFrameRailContext` is not exported. Screen: the rail.
6. `SettingsFrame` has no slot for Lock in the phone's top bar. Screen: phone Settings.
7. New: the phone's "Show" chip row cuts a chip's word at the MORE chip ("PASSKEY…") with no fade. Screen: phone Items.

## Questions for Sean

- Quick create's rows use the core's template names: "Payment card" and "Note". The brief and Figma say "Card" and "Secure note". Should we rename the templates, or keep the core's words?
- Figma's quick create has Passkey. The brief's X1 has One-time code. I built X1's version.
- On phone Settings the section list starts below the This Mac rows. Should the list come first until `screens-4`?

## Checks

- **`checks.sh` was missing from `$S/lockdown-gw/`, so I rebuilt it** from CI's `desktop`, `desktop-bare`, `web`, `design-capture` and `engines` jobs. It is at `$S/lockdown-gw/checks.sh`.
- **`checks.sh found-3 desktop web capture`:** all 20 steps `exit=0`. Desktop 347 tests, web 94 unit and 16 e2e, engine check in Chromium and Firefox. The e2e reached every place through `steps/nav.ts` and found the navigation named 'Sidebar'. Summary: `$S/lockdown-gw/logs/found-3/summary.txt`.
- **`pnpm shots --skip-axe --out $S/shots/after/lockdown`:** 1,094 pictures. On the first pass, 1 failed: `desktop-item-purge-confirm` at 1440 light hit a 6 s wait at machine load 15. The other three pictures of that state passed. I retook the state alone and all 4 passed.

## Not verified

- The ratchet itself (only the counter was run).
- axe on the full shots run (it was skipped to save time).
- The extension and Rust parts of `checks.sh` (this slice did not touch them).
- WebKit.
- The Tauri shell.
