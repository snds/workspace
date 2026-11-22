# Lockdown vault-3: vaults, folders and tags (the sidebar's trees, the Switch vault sheet and popover, their menus and name prompts)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `vault`, worktree `/home/user/wt/lockdown-vault`, branch `wt/lockdown-vault`. Not pushed._

## Summary

- **Commit** on `wt/lockdown-vault`: `8e43c5d`. The record in the repo is `docs/plan/71-redesign-vaults.md` (D790 to D798; D799 free).
- **Numbering departs from the slice text** (doc 70, D780–D789), because vault-2 already took doc 70 and D780–D787. This is doc 71 with D790–D799. The lane runs one slot late from here on, so vault-8 would collide with screens-1 (D840). **The integrator should settle the vault lane's numbers.**
- **Built:** brief V2 (and X5's name prompts and questions for these rows).
- **Counts (by reading):** className on a unicron part: desktop 0 (baseline 4), popup 0. Spread 0. Look-alikes 0 (`lookalikes.cjs`).

## Built, screen by screen

Pictures are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/`. They are scale 2, in graphite and stone.

**Drawn**

- `drawn/vaults--switch-sheet__phone__*` (state `desktop-nav-switch-sheet`). I checked it beside `mobile-12-vaults-switch-sheet.png`. These match the frame: the Sheet Header (`VAULTS // 03`, Switch vault, close), the Nav Items with their counts, New vault ending the vaults, SHARED WITH with the Family row (`3 members // you own it`, OWNER).
- These differences come from the brief or the data:
  - All vaults comes first and is current, because the list has no scope.
  - Each vault with folders has a chevron.
  - There is a Tags row.
  - Sharing is the last row, with its needs-you mark.
  - The fixture has three vaults.
- One difference has no reason: the SHARED WITH row's title sits 16 px in from the gutter (unicron gap 6).

**Undrawn** (all of them in `undrawn/`):

| Picture | State | What it shows |
|---|---|---|
| `vaults--folders-open` phone, desktop | `desktop-nav-folders-open` (new) | Phone: the sheet with Personal's folders and the tag tree opened by their chevrons; the sheet grows. Desktop: Personal opened in the sidebar's tree. |
| `vaults--menu` phone, desktop | `desktop-nav-vault-menu` | A vault's ⋯ menu: New folder, Rename, Keep deleted items for…, Share…. Desktop: a menu beside the sidebar. Phone: a Menu sheet over the Switch vault sheet. |
| `vaults--name-prompt` phone, desktop | `desktop-nav-new-vault` | New vault: a Form with one Text Field and CREATE VAULT. Desktop: a dialog. Phone: a sheet over the switch sheet. |
| `vaults--sidebar-trees` desktop | `desktop-nav-sidebar-trees` (new) | `VAULTS // 03` with its +, Personal open on Finance (current), Taxes' ⋯ shown on focus. |
| `vaults--folder-menu` phone, desktop | `desktop-nav-folder-menu` (new) | New folder inside, Rename, Remove folder. |
| `vaults--keep-deleted` phone, desktop | `desktop-nav-keep-deleted` (new) | The six choices, with the vault's 60 days checked. |
| `vaults--remove-folder` phone, desktop | `desktop-nav-remove-folder` (new) | The question, with focus on CANCEL and the critical REMOVE FOLDER. |
| `items--tag` phone, desktop | `desktop-nav-tag` | The list narrowed to #travel. |
| `items--folder` phone, desktop | `desktop-scope-folder-finance` | The list narrowed to Personal / Finance. |

- **Medium, 768 × 1024** (not sent): `desktop-nav-popover` (new) shows the same rows as a popover, with the folders open. The menus at 768 open as menus over the popover. I looked at all of these and they are right.
- **844 × 390** (not sent): the popover and a menu over it run past the bottom of the screen (gap 5).
- **rules.md §12, checked by eye:**
  - One primary per layer (CREATE VAULT; REMOVE FOLDER is the question's one solid).
  - Rows are 40 apart. Spacing is on the 4 px scale.
  - No glass and no gradients.
  - The selected rows use primary-soft.
  - The only yellow is the Sharing mark.

## What changed

- `features/organization/organization-nav.tsx`:
  - Every vault, folder and tag row is an `OrgEntry` (a `NavItem` whose ⋯ action is an `AdaptiveMenu`).
  - The Menu key, Shift+F10 and right click open the row's menu.
  - Keep deleted items for… is a second page of the vault's menu.
  - Each vault's menu follows the person's right.
  - The switcher keeps its list of buttons, each wrapped as a list item, and gains the tree's arrow keys.
  - Toasts now go through `notify`. A failed change is a compact critical Banner.
  - The words changed: Create vault, Create folder, Remove folder, Keep deleted items for…
- `features/organization/name-prompt.tsx`:
  - `NamePrompt` is an `AdaptiveDialog` Form with a `TextField`, with the error under the field.
  - `ConfirmPrompt` is unicron's `ConfirmDialog`.
  - `LabelledActions` is no longer used here.
- `features/organization/org-model.ts`: adds `TRASH_DAYS`, `trashDaysWords`, `canManageVault`, `canFileInVault`, `vaultMenuOffers` and `folderMenuOffers`.
- Tests:
  - `organization-nav.test.tsx` now has 16 tests, 9 of them in the real `AppShell` at 1440, 800 and 390 px, keyboard only.
  - `org-model.test.tsx` gains 4 tests.
- Harness:
  - `states/vault.tsx`: the 5 named states gained `built`, and 7 states are new.
  - `states/steps/vault.ts` gains `openBranch`, `orgMenu`, `orgMenuRow`, `focusOrgRow` and `besideSidebar`.

## Left out, and why

- **`role="tree"` on the switcher's rows.** Two frozen foundation files read these rows as `list "Vaults"` with `Expand {name}` buttons: `steps/shell.ts` `tree()` and `app/shell.test.tsx` `treeRow`. The rows have the tree's keys. **Request to the integrator:** move both to a tree once unicron gap 1 is closed.
- **"Share…" on an already shared vault.** That vault keeps "Members" (D792), because the frozen `shell.test.tsx` presses the menuitem "Members". A vault that is not shared yet shows Share….
- **The sheet growing to full height when a tree opens.** The shell sets `height="content"` (`app/shell.tsx`, frozen). The content still grows with the rows; the pictures show this.
- **The ⋯ always showing on touch** is unicron's `pointer-coarse`. The capture's browser has a fine pointer, so the phone pictures show the ⋯ only when it opens a menu.

## Unicron gaps

1. `NavSection tree` always draws its heading, so it cannot sit under a Sheet Header or PopoverHeader. Screen: the Switch vault sheet and popover.
2. `AdaptiveMenu` has no submenu or second page. Screen: a vault's Keep deleted items for….
3. A desktop `AdaptiveMenu` does not show its `title`. Screen: Keep deleted items for… on a desktop.
4. A `NavItem` with both `expanded` and `action` draws the ⋯ over the chevron on hover (found-3's gap, still true). Screen: a sidebar vault row with folders.
5. `AdaptivePopover` and `DropdownMenu` do not cap their height and scroll on short screens. Screen: the switcher popover and a vault menu at 844 × 390.
6. The `ListRow` inside a Sheet Body is indented 16 px past the gutter. Screen: SHARED WITH in the Switch vault sheet.

## Questions for Sean

1. D790: should every vault, folder and tag row have a ⋯ at every width, including on a phone over the switch sheet?
2. D791: a vault shared with you offers only Who has it (view), or also New folder (edit). Is that right?
3. D792: Share… on a vault that is not shared, Members on one that is. Or should it be "Share…" everywhere, as the brief has it?
4. D793: Keep deleted items for… as a second page of six radio choices, saved as soon as one is picked. Is that right?
5. New: should the name prompt be the form size (640) on a desktop, or the question size (480) for a single field?

## Not verified

- These cannot run here, so they were not checked:
  - `pnpm ds:ratchet` (I counted by reading instead)
  - WebKit
  - the Tauri shell's clippy and tests
  - cargo deny and vet
- No real screen reader went through the menus.
- The always-on ⋯ on a real touch screen.

## Checks

- **`LANE=1 … checks.sh vault-3 desktop web capture`** (summary: `$S/lockdown-gw/logs/vault-3/summary.txt`):
  - 19 of 20 steps exit=0. That includes web-e2e (16 of 16, port 8821; shared-quiet.spec opened a vault through `steps/nav.ts`), engines and capture.
  - desktop-bare failed with 13 "Test timed out in 5000ms" at load 23. All 13 were in files this slice does not touch (unlock, first run, editor, export, server, duplicates). The same suite passed in desktop-test in that run.
  - The failing files passed when run alone, 29 of 29.
- **`vault-3b desktop`**, re-run at load 19: every step exit=0, including desktop-bare. No timeout was raised and nothing was skipped.
- **`count-classname.mjs`:** desktop className 0 (baseline 4), spread 0, popup 0. `lookalikes.cjs`: 0.
- **`pnpm shots --sizes 1440x900,390x844,768x1024 --only desktop-nav --only desktop-scope`:** 64 pictures, strict, 0 failed. These are in `$S/shots/after/lockdown-vault/`.
  - The first pass failed 2. `desktop-nav-sidebar-trees` was taken at 768, where no sidebar shows; its sidebar steps now run only beside the sidebar.
- **`pnpm shots:built --only desktop-nav --only desktop-scope`:** 40 files, exit 0 (2 drawn, 38 undrawn).
- **844 × 390:** 3 states, looked at, in `$S/shots/after/lockdown-vault-land/`.

No server I started is still running. The capture and e2e servers stop with their runs.
