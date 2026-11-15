# Lockdown review fixes

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Repo `/home/user/lockdown`, branch `claude/keen-ritchie-q2hgb2`. **Not pushed.** Web e2e port `LOCKDOWN_E2E_PORT=8893` (free when checked). Every server was Playwright's own and stopped with its run; the review tools served `dist/` on port 0 and closed it._

## Commits

Five commits on `27f8606`:

- `0197dff` must-fix and the first should-fix batch (page heads, the note's copy, the tree, contrast, the popup, Health above the vaults, quick create, the note body, Keep this copy, Search's empty state, Settings h1, the switcher's last row).
- `13487e9` whole chips, Share… in the ⋯, phone forms, 844 × 390 actions, Health's columns and phone lists, Add a device's copy, the drawn desktop states.
- `12a1f73` SHARED WITH rows full bleed, the harness check that Health stays above the footer.
- `6976e0b` the Devices row's label ink on its selected fill.
- `78e6447` Settings' head back to md over its section list.

**Pictures:** `pnpm shots:built --out $S/shots/built/lockdown`, strict, 1,128 of 1,128 with axe (every screen: the sidebar order and page heads changed everywhere), then `desktop-devices` and `desktop-settings` re-taken after the last two commits; the landscape pair `drawn/items--list__landscape__{graphite,stone}.png` re-taken too. Looked at beside Figma: D06, D08, D12, D02, M01, the switch sheet, quick create, Search none, 844 × 390 Items.

**Checks** (`checks.sh fix1`, logs in `$S/lockdown-gw/logs/fix1/`): 26 steps, 25 `exit=0`. Desktop 704 of 704 and desktop-bare; web unit; capture typecheck, lint, build, engines (Chromium, Firefox); extension wasm, native, typecheck, build, ext-test with Firefox; `cargo fmt`. The one red step was `web-e2e`: 15 of 16, `finish.spec.ts` "a paste of the same code is refused" timed out at 3 min while the camera read the previous test's code under load. Re-run: that file 5 of 5, then the whole e2e 16 of 16 (`$S/ld-fix/e2e2.log`). After the last commit's late edits: organization and shell tests 73 of 73, capture typecheck and lint again.

**Counted by reading:** className on a Unicron component: desktop 0 (baseline 4), popup 0 (baseline 0). Look-alikes (`lookalikes.cjs`): desktop 0, popup 0 (baseline 0).

**Reproducible extension zips:** `build && SOURCE_DATE_EPOCH=1700000000 package`, twice, identical: chromium `09ae76b5…3fab`, firefox `41f804c3…ed08` (new hashes: the popup changed).

**Keyboard:** Tab from the page start at 1440 now goes New item → Search → All items (tree, one stop) → Health → New vault → Personal (tree, one stop) → Settings → Lock → … ; no ⋯ stop in the trees.

## Each finding, in one line

### Must-fix

1. **Desktop page head 32 px (D06, D12).** Fixed. `usePageHead` uses `PageHead size="lg"` (type-display) at the expanded width, `md` on a phone and at medium width. Settings takes `md`: its head stands over the 204 section list, where lg cut it to "Setting" (`78e6447`); D12 draws it smaller than D06's Codes. No desktop page passes a count beside the title (Codes keeps it in the overline, as drawn), so nothing turns into `type-code-display`.
2. **Secure note with a password has no bottom row (Mobile / 05).** Fixed in the app layer. When the core names no quick copy, the phone row copies the item's first secret field (`bottomCopyOf`), with the eye, through the field's own gate. New detail-model test.
3. **axe on every desktop screen (undrawn lens).** Fixed for the tree and the selected-row contrast; not for the names. (a) The VAULTS tree's ⋯ is now out of the tab order and hidden from assistive tech inside the tree; the row's Menu key, Shift+F10 and right click open the same menu, and closing it returns focus to the row. axe on `desktop-vault-filled` and `desktop-item-login-full` 1440, both themes, has no `aria-required-children` and no `color-contrast` left. (b) Label-in-name: a Unicron gap (below). Counts: pictures with each rule, 1,128 built pictures, before (merge run) → now: aria-required-children critical 286 → 6 (only while a tree row's ⋯ menu is open: Base UI puts its portal's `span[aria-owns]` in the tree; Unicron gap), color-contrast serious 77 → 1 (an inert chip under the MORE sheet's scrim, `shell-more-sheet` 390 light), label-content-name-mismatch serious 336 → 334 (Unicron gap), region 180 → 176, landmark-unique 34 → 34 (the editor's sections share names), heading-order 4 → 4 (the recovery kit page). Source: `manifest--2026-11-15T15-45-42-550Z-14568.json` plus the two re-takes after it.
4. **Popup usernames in capitals (B1).** Fixed. Every popup row's mono line is the plain meta role, drawn as written; a popup.css stand-in sets it to 13 px (the R16 floor) until Unicron has a 13 px mono row role. The e2e now checks the line is mono, not capitals, 13 px or more, and shows the stored username.
5. **VAULTS tree: button in a tree, every item a Tab stop (code lens).** Fixed as in 3. The tree is one Tab stop (Unicron's roving); a test checks the tree has no button for assistive tech and exactly one Tab stop. The real fix (the action owned by the tree item) is a Unicron gap.
6. **Selected row meta 4.21:1 on stone.** Fixed with the stand-in Warpcore holds for the same gap: inside a selected ListRow the label ink is the secondary ink (`app-extension.css`).

### Should-fix

7. **Drawn desktop states (D01 to D04).** Fixed in the harness. D02, D03, D04 open their item from Passkeys, Cards and Notes; every drawn item state scrolls the selection into view and drops the driver's focus ring (`asClicked`). `items--list` on a desktop stays "Nothing open." (decisions §9); D01's pair is `item--login`.
8. **Phone field rows inset, Figma full bleed.** Not fixed: Unicron gap. `FieldRow` has `inset`, but `SecretField` and `CodeDisplay layout="field"` have none, so the Use zone cannot bleed without the secrets breaking the line.
9. **Health rows inset twice; Shared with row.** Fixed. Health's lists are full bleed on a phone (titles under the Section Header at 16); the switch sheet's SHARED WITH rows too.
10. **Quick create 165 wide.** Fixed: 240, the menu's own knob on `[data-quick-create]`, as Warpcore.
11. **Chip row cut at PASSKEY.** Fixed. The row shows whole chips only: All and the one showing, then the rest in order until one does not fit; the others are under MORE.
12. **Tab bar shrinks with no Accessory (States / 01).** Not fixed: Unicron gap (the frame's scroll-minimize always shrinks the tabs).
13. **Approve label wraps (D09).** Not fixed: Unicron gap. The footer belongs to `ApprovalSheet`; its "This wasn't me" shares the line.
14. **Health fix geometry (D08).** Fixed: the list is the knob's full 432, 12 to the rule, 24 to the detail, as Items.
15. **Search empty state at 292 (D11).** Fixed in the list pane (a plain wrapper steps back its 16 beside the sidebar). The detail's "Nothing open." still has EmptyState's own 16 (Unicron gap: a flush EmptyState).
16. **Health under the footer at 1440 × 900.** Fixed: TOOLS / Health stands above the vault trees. New harness check in `desktop-vault-filled`: strict shots fail if Health's row ends under the footer.
17. **Note body in body ink.** Fixed: secondary ink, through Prose's body role on a plain wrapper (Unicron gap: Prose tone).
18. **Mask indent in SecretField.** Not fixed: Unicron gap.
19. **axe counts not reported.** Reported in 3; not claimed zero. Also fixed on the way: the Devices row you are sent to (`desktop-devices-from-pq`, 4.21:1) takes the secondary label ink (`6976e0b`).
20. **Popup capitals (undrawn).** Same as 4.
21. **Chip row: a More view not shown active; PASSKEY cut.** Fixed by 11: the view picked from MORE is always kept in the row, active, before MORE.
22. **Health under the footer (undrawn).** Same as 16.
23. **844 × 390: no STAY, no Check again.** Fixed. In the compact strip STAY keeps a glyph (`unlocked`), so the strip keeps it and "Stay unlocked, button." is true. Items' Sort and Check again stand at the top of the list at that size. Health's CHECK NOW was already reachable there (probe: `CHECK NOW@633,8`). The root cause (compact Accessory and collapsed PageHead drop worded actions) is a Unicron gap.
24. **Medium Settings has no h1.** Fixed. A pushed section's one h1 is its name: the phone's top bar title is the section ("Devices"), and at medium width an unseen h1 names it. Shell test checks one h1 per pushed section at each width. The SettingsFrame's own section head stays an h2 (Unicron gap).
25. **Add a code and New vault as bottom sheets.** Fixed: both (and every name prompt) are the whole screen on a phone with close and the checkmark (`FullScreenEntry`, app level, as the item editor). Not done: routing phone Add a code through the create sheet (C1); a question for Sean.
26. **Switcher does not end with its add row.** Fixed: New vault is last, after SHARED WITH and Sharing; the words stay "New vault" (§12: it makes one; §7 says "Add a vault…"). The popover's ⋯ is not missing: NavItem shows it on hover and focus with a pointer, always on touch, so a still picture has none.
27. **Share as its own button.** Fixed: Share… is a row of the item's ⋯; the head keeps Edit. Tests and the harness open it from the menu.
28. **Keep this copy in red.** Fixed: the default variant (nothing is lost; X5).
29. **Reading text off the 4 px grid.** Not fixed: Unicron gap (Dialog and AppFrameFocus centring, ListRow and Badge 6 px gaps).
30. **Add a device copy skips the shell's clipboard; no DigitGroups.** Copy: fixed by removing COPY (navigator.clipboard had no clear and no history marker; the core has no plain-string copy, listed for Sean). DigitGroups: not done; it puts its spelled text in the element's text, and the web e2e reads the code and compares the digits by text on both sides, so both sides must move together (gap).
31. **Label in name (NavItem, TabBar, CodeDisplay).** Not fixed: Unicron gap. The visible count is padded ("03") and sits with no space after the label; the name says "3 items".
32. **Two Tab stops per list row.** Not fixed: Unicron gap (ListRow's overflow button is always a Tab stop; no roving list). The row's Menu key and Shift+F10 already open the same menu.
33. **Merge's "not folded" list.** Share… and the 844 × 390 actions are folded (27, 23). Still open: generator tabs (a frozen e2e uses `selectOption`), FIND DUPLICATES lands on Health (Duplicates is not a place yet), `use-code-host.ts` repeats `ItemCodeDisplay`, device digits on DigitGroups (30), `retryTemplates`, `qrPath`, `labelled-actions`, the `backups` Banner place.

## What stays open

- Unicron gaps, each with its screen:
  1. NavItem in a `tree`: its trailing action must belong to the tree item (sidebar VAULTS, every desktop screen). The app hides the ⋯ from assistive tech there.
  2. Accessible names that leave out visible text: NavItem and TabBar counts ("Favorites, 3 items" shows "Favorites03"), CodeDisplay copy buttons (desktop Codes 390, item detail 390, popup code).
  3. ListRow selected meta ink on `primary-soft` (stone 4.21:1; D01 and every selected row). App stand-in.
  4. A 13 px mono row role (popup rows). App stand-in.
  5. Prose `tone="secondary"` (note body, Mobile / 05, Desktop / 04). App stand-in.
  6. A named 240 menu width (States / 03). Knob.
  7. A flush EmptyState for a padded pane (Desktop / 11 list and every desktop "Nothing open.").
  8. Compact Accessory keeps a worded action; collapsed PageHead keeps its actions (844 × 390 idle lock, Items).
  9. SettingsFrame's section head as the h1 when pushed (medium and phone Settings).
  10. A full-screen form on a phone in AdaptiveDialog (Add a code, name prompts; Vale lists the same).
  11. `inset` on SecretField and CodeDisplay `field` (Mobile / 02 to 05, 10, 11, 16).
  12. SecretField's first mask dot 10 px right of the label (Mobile / 02, 04; desktop details).
  13. ApprovalSheet's footer wraps the primary label beside "This wasn't me" (D09).
  14. The tab bar shrinks on scroll with no Accessory (States / 01).
  15. Reading text off the 4 px grid: Dialog and AppFrameFocus centring, ListRow and Badge 6 px gaps (history dialog 1440, first run 768, Recovery, Backups, Codes add 390).
  16. ListRow's overflow button as a second Tab stop on every row (Items at every width).
  17. FilterChipGroup scroll-edge fade (the app now shows whole chips only).
  18. DigitGroups' text form (Add a device's code and compare digits).
  19. FilterChip's label on its open fill in stone, 3.94:1 (the MORE chip, medium width and up; see Second pass).
  20. AdaptiveMenu's portal owner (`span[aria-owns]`) inside a NavItem tree while a row's ⋯ is open (sidebar VAULTS; see Second pass).
- Core gap: a clipboard copy of a plain string with the timer and the history marker (Add a device's COPY).
- Not run here: `ds:ratchet` (counted by reading: className on a Unicron component, desktop 0 (baseline 4), popup 0 (baseline 0); look-alikes 0 and 0), WebKit, the Tauri shell, Rust clippy, tests, deny and vet.

## Questions for Sean (every Lockdown hand-off, de-duplicated)

**Raised by this pass**

1. Add a device's COPY is gone until the core can copy a plain string through the shell's clipboard. Add that core call, or accept no copy?
2. Phone Add a code: from the create sheet's "One-time code" (C1), or keep its own button on the Codes head (edges-5 D962)?
3. A switcher's last row: "New vault" (§12, it makes one) or "Add a vault…" (§7)?
4. The popup's mono line is 13 px plain meta by a stand-in. Ask Unicron for a 13 px mono row role?

**Shell, words and look**

5. Theme row words System / Stone / Graphite, before Density, kept on the device (D700, Q21, cross-app 8).
6. Green means Lockdown, not "verified"; VERIFIED in the success tone or neutral (D701, screens-7)?
7. A ready update as a quiet mark only (Q11, cross-app 3); the macOS menu's update check opens About instead of a toast.
8. Needs-you: the block on every screen (D761, cross-app 1); the strip stays yellow scrolled (D762, cross-app 4); no wash while locked (D764); the block above or under the item's title?
9. Button labels in the popup and in-page frames are 11 px mono capitals (R16 said 13 px); the long "USE ANOTHER DEVICE OR SECURITY KEY" wraps. Shorter label?
10. Template names "Payment card" / "Note" against the frames' "Card" / "Secure note"; Quick create follows X1 (One-time code), not Figma (Passkey).
11. Dates in rows: clock or relative ("Backed up 9 hours ago", D917; cross-app 7).
12. Should `/` and ⌘, work while a dialog is open (D732)? Key descriptions in mono (Field Row value) or body text? The quick-access shortcut's wording on Windows.
13. The status line on Settings: `LOCKDOWN // 1.8.0` or major.minor?

**Items and the detail**

14. Detail as one frame with Details shut (D770, R8); Move to Recently deleted with UNDO and no question (D772); Show large type in the field's ⋯ (D773).
15. The phone's bottom row by the quick copy, no fingerprint button (D774); a note with a password gets the eye too (Mobile / 05 draws copy only). Keep the eye?
16. Passkeys as rows, facts under DETAILS (D775). ADD only on "Nowhere" (D823)?
17. Letters on desktop All items only (D780); rows in words only (D781); typing in All items' field opens Search (D783).
18. Swipes as V1's table (D800); swipe actions at the top of the ⋯ (D803); copy tiles that say what they copy (D805); swipes on a touch tablet; a harder full swipe with three tiles?
19. Search: scope chips from the list you came from (D811); GO TO from two letters (D813); a shown code under the list (D816); `user // host` in the palette (D818); Escape back to Codes or Settings.
20. Vault rows' ⋯ at every width (D790); a shared vault's rights (D791); Share… vs Members (D792); Keep deleted items for… as a second page (D793); the name prompt at 640 or 480 on a desktop.
21. Item states: one Banner and a line to Health (D830); the conflict block with KEEP THIS COPY solid (D831); look-alike title words (D832); a printed password in groups of three (D834); COPY on a trashed item?
22. Item details: the export switch in the web vault (D827); no toast for tier, fill fix and crown-jewel switches (D822); "(usual)" tier word (D828); DUE as a warning Badge.
23. Health: the count to fix as a green hero (D836); Protections as Field Rows; a weak password's Banner warning or critical; four Metrics 2 × 2 on a phone; the solid OPEN {SITE} beside NEW ITEM (D838).

**Requests, devices, sharing**

24. Requests wait behind REVIEW and closing decides nothing (D920, D921); the review shows only what the request knows (D922); THEY MATCH / CODES DIFFER (D923); DECLINE on the block declines at once; "Review sign-in"/"Deny" (frames) or REVIEW/DECLINE (X3)?
25. Devices: keep the core's gate on revoke and remove-key (D931); closing Add a device declines the link (D933); "Only this device" as one line (D935); "Added {date}" vs "last used" words (D930); Devices stays in Settings (D939).
26. In-page frames: host cut keeping 12 characters (D949); "Stop:" on every stop (D944); covered at 50% (D945).
27. Popup: "For this page 02" or "For github.com 02" (D954); badges on their own line (D955); a code's digits that are also a copy control (D957).
28. Codes: search from ten codes on desktop only (D964); refused picture or paste as a Review (D967); large type of a code that does not follow the code (D963).
29. Editor: the core makes a new login's password by default and may show it in clear (D974); Wi-Fi in Passkey's place (D970); the phone form's grabber (D973); "Periods" for "Full stops" (D978).
30. Sharing: "Your code to paste" stays on screen; typing the read-out digits (D985); no reset offline (D982); households with the vaults (D987); tab counts read aloud?
31. Links and emergency: row 4 on every screen with STOP IT on its own screen (D994); ACCEPT / DECLINE / END IT / OPEN THEIR VAULTS (D996); Questions before deleting a link or stopping a share (D992, D998); STOP IT on a "Ready" contact; a pasted share link leaves the web vault (D999).

**Sign-in, Settings, data**

32. Lock screen as drawn with the login in the overline (D840, Q15); UNLOCK primary with a disabled Touch ID and its reason (D842); the phone's unlock glyph (D843); "this Mac" not the device's name; the web core's wrong-password words vs cross-app §4; link secrets revealed by a press (D848).
33. Join: the server key as a Question on Cancel (D862); Secret Key and recovery code masked while typed (D868); named yeses (D861); only CANCEL while the six digits show (D864); M2 says CONTINUE or LOCK MY VAULT?
34. Settings: This Mac as the first section (D870, Q10); "Offer Lockdown's passkeys in browsers" (D873); "Added NOV 02" and a gated REVOKE (D875); RECOVERY KIT with OPEN (D876); About's SERVER points to Server (D877); Find a setting ignores "Lockdown"; at medium width the device's rows first or the section list first?
35. Settings sections: REMOVE a browser asks first (D881); the passkey offer on This Mac only (D882); no toasts for switches (D888); SecretField for the API key and the drill's fields at the cost of React state (D889, D892).
36. Recovery: REPLACE KIT as a default yes (D891); no toast for a new kit's notes (D893); the stone paper on screen (D894); the password interval as chips (D898); Recovery, Status and Server inside Settings (Q2).
37. Status: no filled button (D902); a passing CHECK NOW says nothing (D903); SIGN IN kept on the SESSION row (D904); "Use <host>?" before the move form (D908).
38. Data: BRING IN off with "Nothing to bring in" (D912); turning backups off asks first (D918); the shortened crown-jewel toast (D919); crown jewels in locked backups (D138, D560); the export Form's six Radio Rows, fold the unprotected kinds?
39. Recorded decisions this rebuild changes: D107, D328, D153, D237, D312, D274 and the restart row (D750 to D756); reminders as needs-you rows (D760).

## Second pass

_Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Three findings from the verifier's recheck. All three are caused inside Unicron. None can be fixed in Lockdown without a className, a local look-alike or a patch to the vendored tarball. So this pass changes no product code and makes no commit. Each one is now a Unicron gap, with its root cause and the screens it affects. No built picture changed, so `shots/built/lockdown/` was not re-taken._

### 1. NavItem and TabBar names that leave out visible text (gap 2, sharpened)

- **The app's part is not the cause.** The app passes `mark={{ count, label: "41 items" }}`, so the name is "All items, 41 items". axe's rule needs the visible words to appear in the name, in order. Once Unicron is fixed, the name "all items 41 items" contains them.
- **Cause 1, no word break.** The label span and the count span sit side by side with no whitespace between them. axe joins the text nodes with `''` (axe-core 4.14 `visibleVirtual`). The visible text becomes "All items41", and `Intl.Segmenter` reads `items41` as one word (checked: `["all","items41"]`). No name the app can give contains that word.
- **Cause 2, zero padding.** `formatNavCount` draws 3 as "03" (cross-app §13). `resolveNavMark` says "3". The token "03" is never in the name.
- **Why the app cannot override it.** `mergeProps(…, props, ownProps, …)` in nav-item.js puts `ownProps["aria-label"]` last, as the verifier found.
- **The fix belongs in Unicron.** Leave out `aria-label`. Name the item from its visible text, with a space or an sr-only separator between label and count, and an sr-only unit. Or build the name from the count as drawn ("Favorites 03"). The fix applies to `nameWithMark` in rail.js, which NavItem, TabBarItem, TopTab and FloatButton all use. Screens: every desktop and web screen with the sidebar (332 of 1,054 pictures), and the phone tab bar's Health count.

### 2. FilterChip's label on its open fill, in stone (new gap 19)

- **It is real, but not on the screen the finding names.** In `shell-more-sheet` at 390 × 844 the opaque sheet covers the MORE chip. `elementFromPoint` at the label's centre returns the sheet's menu row, so no one sees the chip there. axe still scored it. The first pass called the chip "inert", which was wrong. It is `aria-hidden` and covered.
- **Where it shows.** From the medium width up, MORE opens as a menu, and the chip stays visible with `aria-expanded=true`. At 844 × 390 the label is `#656a66` on the open fill. The fill is 10 % of the ink (`oklab(0.2 … / 0.1)`) over stone, so the ratio is 3.94:1, under 4.5:1 for 11 px text. Graphite passes. Picture: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/review/lockdown/second-pass/more-open-844x390-light.png`.
- **Unicron gap 19.** Give FilterChip's label body ink on its expanded or pressed fill, as NavItem does on its current tile. Or use a lighter open fill in stone. Screens: Items' MORE chip at medium width and up (stone), and under the phone sheet (covered there).

### 3. The ⋯ menu's portal owner inside the VAULTS tree (new gap 20)

- **Confirmed.** Base UI 1.9's `FloatingPortal` renders a hidden `<span aria-owns=…>`, plus focus guards, at the place where `Menu.Portal` sits in the React tree. That happens while a non-modal popup is open (`FloatingPortal.js:136, 197`). `AdaptiveMenu` renders its trigger and `DropdownMenuContent` together, and NavItem's `action` slot puts both inside `ul[role=tree] > li[role=none]`. So while the menu is open, the tree owns a generic with `aria-owns`, and through it the `menu`.
- **The app cannot move it.** AdaptiveMenu has no detached handle, no `modal` option and no portal-placement option. `container` moves only the popup, not the owner span. Using Base UI's `Menu.createHandle` directly would be a local look-alike.
- **Unicron gap 20.** One of these: AdaptiveMenu takes a detached trigger handle, so a row's menu can render outside the tree; NavItem renders its `action` slot outside the `role=tree` children; or DropdownMenu opens modal, which renders no guards. Screens: desktop sidebar VAULTS with a vault or folder ⋯ open (`desktop-nav-vault-menu`, `desktop-nav-folder-menu`, `desktop-nav-keep-deleted`, 1440, both grounds).

### Checks

- Repo: no file changed, so there is nothing to commit. The probe script was temporary and was removed. `git status` is clean on `claude/keen-ritchie-q2hgb2`. The earlier checks still stand.
- Servers: the probe used the harness's own server on port 0, opened and closed in-process. No server is left running.
