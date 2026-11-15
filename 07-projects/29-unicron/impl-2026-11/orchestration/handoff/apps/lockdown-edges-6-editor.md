# Lockdown edges-6: New item, the editor for every kind, the generator, your templates (briefs E1 to E4)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `edges`, worktree `/home/user/wt/lockdown-edges`, branch `wt/lockdown-edges`. Not pushed._

## Summary

- **Commit:** `29dad6c` on `wt/lockdown-edges`. Record: `docs/plan/89-redesign-editor.md` (D970 to D979).
- **Built:** New item as one list with two looks (menu with submenus on desktop, sheet with closed Section Headers on a phone; five kinds first with two-digit counts, no Passkey); quick create kept and built; the editor as a Form (640 dialog; a full-height layer with TopBar close / name / checkmark primary on a phone and on short screens), essentials first and More options; secrets on `SecretField` edit mode in five states; Add a one-time code toggle; VAULT row with CHANGE; NEW ALIAS on Username; save error as a compact critical Banner; "Discard changes?" with focus on KEEP EDITING; the generator as a picker (AdaptivePopover/sheet, no DONE, Badge strength); Your templates as one layer (list and designer, Checkbox Needed, focus kept on move, delete asks).
- **Counts (by reading):** className on a unicron part: desktop 0 (baseline 4), popup 0. Look-alikes: 1, the vault lane's `QrCode` in `wifi-card.tsx` (unchanged; none from this slice).

## For the integrator (read first)

1. **Pass the rows to the menu:** `app/shell.tsx` `CreateMenu` can pass `rows={rows}` to `NewItemMenu` (new optional prop); until then the menu reads `client.list()` once per opening, for the counts.
2. **Type sheet title:** brief/Mobile 06 say "What are you saving?"; it stays "New item" because frozen `app/shell.test.tsx` finds the sheet as `dialog` named "New item". Change `title` in `new-item-menu.tsx` and that one test line at the fold.
3. **Generator kind as tabs:** brief E3 says CHARACTERS · WORDS tabs; it stays a select labelled "Make" because frozen `apps/web/e2e/web-vault.spec.ts` calls `selectOption` on it. Swap at the fold with that spec line.
4. **`useTemplates()` has no retry:** the menu's "The item kinds didn't load." has no TRY AGAIN (a dead control otherwise). Ask found-3's owner for `retryTemplates`.
5. `ItemEditor` props and `EditorTarget` fields unchanged; `NewItemMenu` gained `rows?`; `GeneratorOptions` gained `onUsualRule?`; `AliasField` gained `onError?`; `QuickCreateItems` unchanged.
6. `apps/web/e2e/steps/editor.ts`: `newItem` now strips counts from row names, looks inside the group submenus, maps "Make a template" to the foot's "Your templates", and opens More options after the editor opens; `add` clicks SAVE {KIND} (closing the generator picker first); `editor()` excludes the picker's popover. The specs are untouched.

## Built, screen by screen

Pictures at scale 2 in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/` (48 files, graphite and stone).

| Picture | Kind | State | What |
|---|---|---|---|
| `new-item--type-sheet` (phone) | drawn (Mobile / 06) | `desktop-vault-new-item-sheet` (new) | NEW ITEM // PERSONAL VAULT, the five with counts, four closed groups, YOUR TEMPLATES 01, Your templates |
| `new-item--type-sheet-group` (phone) | undrawn | `desktop-vault-new-item-sheet-group` (new) | IDENTITIES AND DOCUMENTS open, every variant with its count |
| `new-item--menu` (desktop) | undrawn | `desktop-vault-new-item-menu` (now desktop widths only) | the dropdown under NEW ITEM, submenus |
| `new-item--quick-create` (phone) | drawn (States / 03) | `desktop-vault-quick-create` (new) | CREATE // LONG PRESS, four rows, create turned to close |
| `new-item--login` | drawn (Mobile / 07, Desktop / 05) | `desktop-editor-new-login` | title follows the website, Website · Username (NEW ALIAS) · Password made when you save (`20 characters… // STRONG`) · code toggle on with its field · VAULT/CHANGE · More options shut; CANCEL + SAVE LOGIN / checkmark |
| `new-item--edit-login` | undrawn | `desktop-editor-edit-login` | EDIT LOGIN // PERSONAL VAULT, kept secrets (GENERATE, REMOVE), More options open, History caption, SAVE |
| `new-item--card` | undrawn | `desktop-editor-edit-card` | the card's essentials then More options |
| `new-item--wifi` | undrawn | `desktop-editor-new-wifi` | Network name typed into the title |
| `new-item--passport` | undrawn | `desktop-editor-new-passport` | a variant from its group: Title, Passport section |
| `new-item--save-error` | undrawn | `desktop-editor-save-error` | compact critical Banner "Not saved" with the core's sentence (above the footer; top of the form on a phone) |
| `new-item--generator`, `-generator-words` | undrawn | `desktop-editor-generator(-words)` | the picker: GENERATOR / Password options, Make, Length or Words with steppers, Toggle Rows, the core's line and Badge, no DONE |
| `new-item--templates`, `-template-new` | undrawn | `desktop-editor-templates`, `-template-new` | YOUR TEMPLATES 01 rows with CHANGE/DELETE; the designer with BACK + SAVE TEMPLATE |

Compared beside `mobile-06`, `mobile-07`, `desktop-05`, `states-03`: same order, sizes and controls; differences are the listed 6.3 changes (Wi-Fi in Passkey's place, two-digit counts), the masked/"made when you save" password (app spec's honest version), the sheet title "New item" (integrator 2), More options under the essentials (brief), the full-screen form's grabber (unicron gap 3), 16 px field gaps as drawn. Looked at, not sent: every state at 768 × 1024 (dialog 640) and 844 × 390 (the full-height layer with the checkmark in the top bar), in `$S/shots/after/lockdown-edges-e6/`.

## Left out, and why

- New login's password is not generated by default (D974): frozen `finish.spec.ts` types into it at once. GENERATE is one press.
- Generated password shown in clear (Figma): not built; Sean decides (app spec Q11).
- TRY AGAIN when kinds fail (integrator 4). "Card" / "Secure note" words: the core's template names stay (found-3's question).
- Template designer on a phone wraps its field line onto two lines (fine to use, not elegant; a `FieldRow`-style editable row would need a unicron part).

## Unicron gaps (doc 89 §6)

1. `SecretField` text actions cannot be a popover trigger (no `render`/`ref`): the generator picker anchors to an unseen point. Screen: `new-item--generator`.
2. No `AdaptiveMenuSub`: groups are hand-switched between `DropdownMenuSub` and `SectionHeader collapsible`. Screens: `new-item--menu`, `-type-sheet-group`.
3. No full-screen phone form layer (`AdaptiveDialog presentation="screen"`): built from `Sheet height="full"` + `TopBar`; it keeps the grabber. Screens: `new-item--login`, `-edit-login`, `-save-error` (phone).
4. The sheet title is the dialog's name, so a visible title can't differ from the name tests use. Screen: `new-item--type-sheet`.

## Questions for Sean

1. D974: should a new login's password be made by the core by default (brief), and may a fresh generated password show in clear (Mobile / 07)?
2. D970: Wi-Fi network in Passkey's place in the five; counts in two digits.
3. D973: the full-screen phone form keeps a grabber (until unicron gap 3) — acceptable?
4. Template names "Payment card", "Note" vs the frames' "Card", "Secure note" (also found-3).
5. D978: separators "Periods" (US) for "Full stops".

## Checks

`$S/ld-edges/checks-lane.sh` (the lane copy of checks.sh: no cargo/wasm/native builds) at port 8841, logs in `$S/lockdown-gw/logs/`:

- `edges-6b` (desktop web capture, on the committed tree): **20 of 20 `exit=0`**. Desktop 462 of 462 tests, desktop-bare, build, classname; web unit 94 of 94, **web-e2e 16 of 16** (web-vault create and edit, vault depth with the variant, your template, the generator picker and the Wi-Fi card; finish.spec's typed-password memory test; shared-quiet's notes); capture typecheck, lint, build, engines (Chromium, Firefox).
- An earlier run `edges-6` at machine load 20+ had 5 s timeouts across many files (mine and others') and one real failure in the e2e step helper (a second group's submenu trigger under the first one's submenu); the helper now reopens the menu per group, and `editor-organize`'s long test was split in two (same assertions). No timeout was raised.
- Strict `pnpm shots --out $S/shots/after/lockdown-edges-e6 --sizes 1440x900,390x844,768x1024,844x390 --only desktop-vault-new-item-menu --only desktop-editor`: 86 of 86, exit 0 (at 844 × 390 the checkmark primary is in the top bar). `pnpm shots:built` for the new-item states: 48 files, exit 0.
- `count-classname.mjs`: desktop 0 (baseline 4), popup 0. `lookalikes.cjs`: 1 (the vault lane's `QrCode`).

## Not verified

- `pnpm ds:ratchet` (snds/dsa answers 403; never cloned). Counted by reading as above.
- Lane mode: no cargo, wasm or native build; Rust unchanged. Tauri shell clippy/tests (no WebKitGTK), the WebKit engine check, cargo deny and vet.
- A real phone keyboard over the full-screen form; VoiceOver/TalkBack on the sheet's disclosures; axe was skipped on the first look-runs (the strict run had axe on).

## Servers

The e2e servers on port 8841 and the capture runs' own ports stopped with their runs. None of mine is left running.
