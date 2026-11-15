# Lockdown found-4: keys and the ? list, pushed-screen chrome, short screens and folds, long content

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Branch `claude/keen-ritchie-q2hgb2`, main checkout `/home/user/lockdown`. Not pushed._

## Summary

- **Commits:** `7a32390` (the slice) and `d7d0b42` (a harness step that raced the row load). The record is `docs/plan/65-redesign-sizes-and-keys.md` (D730 to D739).
- **Keys.** `app/keys.ts` is the one table of keys. `?` opens the keys list. `/` and ⌘, moved into `useAppKeys`, and all three now wait while a layer is open or a field has focus (D732: that is a small change to `/` and ⌘,). `useRowMenuKeys()` gives a row the Menu key, Shift+F10 and right click. The lanes still have to attach it to their rows.
- **Pushed phone screens.** `useDetailBottomRow({ start, end })` (`app/detail-bottom-row.tsx`) and `useDetailTopBar(actions)` (`components/master-detail.tsx`). The screen hands its buttons up and the shell draws them. Each hook returns whether its part is drawn, so the screen keeps its own buttons at 1440. No lane uses them yet.
- **Short screens and folds** come from unicron's frame. Lockdown writes no layout for them. The tests and the 844 × 390 pictures show they work.
- **Long content:** the X6 table is written in doc 65 §3 as the rule each lane applies. The shell could not apply `TruncatedText` to nav names or crumbs, because those unicron parts take a `string` (gap 1). The shell draws no host.

## Built, screen by screen

| Picture | What |
|---|---|
| `$S/shots/built/lockdown/undrawn/shell--keys__desktop__graphite.png`, `…__stone.png` | `?` over All items. KEYS over "Keyboard shortcuts", ten Field Rows with each key as a `Kbd`, and the close button. There is no primary. I checked both themes. No phone picture, because a phone has no keys. |
| `$S/shots/after/lockdown-landscape/*--w844x390-*.png` (not for Sean; a check) | Items: the tab bar stands vertical in the trailing column, with profile at the top, then Search, Items, Codes, Health 15 and create. The page head draws its small form. Item: the top bar's back is at the top of the content. The trailing column is empty because no lane fills the detail bottom row yet. Editor: a form dialog, because 844 is medium width; it scrolls inside. Locked: the focus column scrolls. |

## Changed

`apps/desktop/src/app/{keys.ts, keys-dialog.tsx, detail-bottom-row.tsx}` (new), `keys.test.tsx` (11 tests) and `detail-bottom-row.test.tsx` (7 tests), both new. Also changed: `shell.tsx`, `top-row.tsx`, `bottom-row.tsx`, `components/master-detail.tsx`, `design/capture/src/states/shell.tsx` (new state `shell-keys`), `states/steps/shell.ts` (`openKeys()`, `VAULT_OPEN`), and the new `docs/plan/65-redesign-sizes-and-keys.md`. `App.tsx` and `web-app.tsx` did not need changes: the shell mounts the keys list for both, and the web vault's list leaves out the quick-access window.

**The harness fix.** At 844 × 390 the page head draws its collapsed form. That form's `h1` holds the switcher button, so the heading reads "Items, Switch vault". The shared `VAULT_OPEN` wait now accepts that name. Before the fix, every desktop state stopped at 844 × 390.

## Left out, and why

- **The lanes' rows, details and forms** are not in this slice. That covers row-menu keys on rows, the detail bottom row on an item, the detail title rule, the middle cut, SHOW ALL n, and drawing only the rows in view over 200. Doc 65 gives each as a rule with its hook.
- **No state shows the detail bottom row filled,** because no screen uses the hook yet. The test covers it at 390 and 844 × 390.
- **A fold picture.** The harness cannot fake viewport segments. The fold is covered by the test only.

## Unicron gaps (doc 65 §7)

1. `NavItem` labels and `AppFrameStatusLine` crumbs are `string`s cut by CSS. A cut name can never be read whole: there is no tooltip and no way to pass `TruncatedText`. Screens: the sidebar and the breadcrumb.
2. `AppFrameBottomRow variant="detail"` stays up while the keyboard is open. That is right for a composer and wrong over a form; Lockdown hides it itself. Screens: any pushed screen with a field.
3. There is no frame-level way for a pushed screen to hand up its top-bar actions and bottom row, so each app carries its own context. Ask: `AppFrameDetail` could take `topBarActions` and `bottomRow`.
4. `KbdGroup` is a `kbd` that wraps `kbd`s. This is noted only; I am not asking for a change.

## Questions for Sean

1. D732: should `/` and ⌘, stop working while a dialog is open? Before this slice they moved the page under the dialog.
2. In the keys list the quick-access window shows the core's label for the system shortcut, as this computer names it. The fixture names it "⌥ Space" even on Linux, which is fixture data. Is that wording right on Windows?
3. In the keys list, what each key does is set in mono, because that is how a Field Row draws its value. Would you rather a keys list used body text?

## Checks

- `checks.sh found-4 desktop web capture`: all 20 steps `exit=0` (desktop 365 tests, desktop-bare, web unit and e2e, capture, engine check in Chromium and Firefox). Summary: `$S/lockdown-gw/logs/found-4/summary.txt`.
- Desktop: 365 tests (was 347), typecheck and lint clean (old warnings only).
- `count-classname`: desktop 1 (baseline 4), popup 0. Look-alikes: 0.
- `pnpm shots --skip-axe --out $S/shots/after/lockdown`: 1,096 pictures. Strict mode failed 2 single pictures, `desktop-view-archived` (1440 dark) and `desktop-view-deleted` (1440 light), at machine load 19. The other three pictures of each state passed. The cause was a race in `steps/shell.ts`: the More step looked for More before the rows had loaded. I fixed that step and retook every More state (`desktop-view-archived`, `-deleted`, `-wi`, `-contacts`, `shell-sidebar-more`): 22 of 22 passed.
- `pnpm shots --sizes 844x390 --only …` (the four states): 10 of 10 pass, after the `VAULT_OPEN` fix.
- `pnpm shots:built --only shell-keys`: 2 of 2.

## Not verified

- axe (the shots ran with `--skip-axe`).
- The ratchet itself (I counted by reading), WebKit, the Tauri shell, and the extension and Rust parts of `checks.sh` (this slice touched neither).
- A real phone keyboard and a real fold. Both are covered only by jsdom tests that set the values the frame reads.
- The rules.md §12 self-check was done by eye on the keys list only (below). The 844 × 390 pictures are of other lanes' screens.

## §12 self-check: the keys list

- Density: one dialog and ten rows, with no hot spot. Each `Kbd` stands alone in its 140 px label column.
- Structure: rows are 72 px with a hairline above each; the space inside a group is smaller than the space between groups. The Esc row wraps to two lines without cutting a word.
- Fidelity: unicron parts only (`AdaptiveDialog`, `FieldRow`, `FieldRowValue`, `Kbd`, `KbdGroup`). No color, spacing or radius of the app's own, no glass, no gradient.
- Signals: there is no primary. The one solid control is the close button's outline, and nothing in the list uses the identity color.
