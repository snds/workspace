---
title: Lockdown — the undrawn areas, designed as build briefs (Unicron 2026-11)
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 28-lockdown]
---

# Lockdown — the undrawn areas, designed as build briefs

_By Claude Fable 5.2 · Claude Code (cloud), 2026-11-13. Revised the same day by Claude Opus 5.5 · Claude Code (cloud) after two critics ([system](critique/lockdown-system.json), [product](critique/lockdown-product.json)), the [cross-app critic](critique/cross-app.json) and the [cross-app decisions](cross-app-decisions.md). Every finding and what it changed is in [section 8](#8-critique-and-what-changed). A design spec only: no source code changed, nothing committed in `snds/lockdown`, the Figma file untouched. Sean asked on 2026-11-13 that the areas outside his Figma redesign be redesigned too. He was away, so **every brief here is a proposal** for him to review beside the built screens. What he still has to answer is in [section 6](#6-for-sean)._

**Read with, in this order:** [cross-app-decisions.md](cross-app-decisions.md) (binding; where it and this file differ, it wins), [unicron-contract.md](unicron-contract.md) sections 5 and 6, [app-lockdown.md](app-lockdown.md) (what Figma draws, the code today, the rules that bind the build), [rules.md](rules.md), [apps-contract.md](apps-contract.md), and the [decision record](../design-direction-2026-11.md).

**Precedence.** A Figma frame wins for what it draws, with two exceptions: the changes cross-app-decisions.md makes, and the additions this file makes to drawn frames. Both are listed in [6.3](#63-changes-to-drawn-frames). Everything else here covers what the frames leave out.

**How to read the ids.** `D###` is a row in the repo's decision log (`docs/plan/decisions.md`). `R#` is a finding in the 2026-10-29 design review (`docs/design/2026-10-29-review.md`). `#n` is a part in the contract's round-2 list (unicron-contract 5.1b); `LA#` is a new ask in [1.2](#12-new-asks-not-in-51b). Brief ids (`X1`, `I2`, `T7` …) are in section 4; an id from another app's brief carries that app's name ("Vale X7"). A name in code font such as `desktop-item-conflict` is a state in the capture harness (`design/capture`), which is how a builder shows the screen.

**Four things to know first.**

1. **Nothing is dropped.** Every screen, panel, dialog and menu in `apps/desktop/src`, `apps/web/src` and `extension/src` is in the [inventory](#2-inventory) with a brief. Some move or merge. None goes away, at any width.
2. **Only real data.** Each brief names the fields it shows, from `apps/desktop/src/core/types.ts` and the feature clients. Where a better design wants data the core does not have, the brief builds the smaller true version, and the wish is in [6.4](#64-wishes-data-the-designs-want-and-the-core-does-not-have).
3. **Security parts stay security parts.** Secrets, codes, approvals and crown jewels are drawn only with Unicron's `SecretField`, `CodeDisplay`, `ApprovalSheet`, `CrownJewelGate`, `CrownJewelSurface`, `CrownJewelMark`, `LargeTypeView` and `RiskTierBadge`. No brief composes one from a Field Row and a Button. Every rule under "Rules that constrain the build" in the app spec still binds.
4. **Same pattern for the same job,** inside Lockdown (section 3 and 4.0) and across the four apps (cross-app-decisions.md). This design also answers review findings R8 to R15; each brief says which.

**Words used below.** *Compact* is under 600 px wide (the phone chrome). *Medium* is 600 to 1023 px. *Expanded* is 1024 px and up. *Pushed screen* is a full screen with a back button that replaces the tabs' content on a phone. *Gate* is the check the core runs before a protected action: Touch ID or Windows Hello where the computer has one, otherwise the master password. *Crown jewel* is the app's word for an item kept under the strongest protection (a recovery phrase, recovery codes). Button words and mono labels are written here in capitals; in code they are sentence case and the component sets the case.

---

## 1. Unicron needs

_Read first by the next Unicron round. Each row is a part these briefs use beyond what contract sections 5.1 and 5.1a give as is. "Was" is the id the first draft used (`L-##`); 5.1b's Source column cites it._

### 1.1 From the round-2 list (contract 5.1b)

| 5.1b | Part | What Lockdown uses | Briefs | Was |
|---|---|---|---|---|
| #1 | `AppFrameFocus` | the 432 px column, the App Lockup at the top of the column, folio `STEP 01 // 04` (none on a one-step flow), one primary | F1 to F4, W1, W2, X4 (the locked quick-access window) | L-05 |
| #2 | `AppFrameBottomRow` detail variant | `start` up to two neutral Float Buttons, `end` one primary Float Button (or #3); no tab bar | I1, H2, S2, S5, T5, T8 | L-04 |
| #3 | `FloatButton extended` | the phone yes of a form that shares, grants or approves: `SHARE`, `CREATE LINK`, `ADD`, `ASK THEM`, `THEY MATCH`, `ACCEPT`, `OPEN THEIR VAULTS`, `MOVE MY VAULT`, `TURN ON BACKUPS` | I7, S2 to S5, T5, T8 | — |
| #4 | `StatusItem` | tones neutral and live only (never needs-you); a 10-segment countdown; a text action (`STAY UNLOCKED`); the item as a button (`HEALTH // 03 TO FIX`); crumbs as links; the back slot at medium width | X2, 3.4 | L-06 |
| #5 | `Accessory` | `progress` (the idle countdown); tone live, neutral and needs-you | X2, X3 | L-06 |
| #6 | `PageHead` | `size`; `actions` (sort and Check again on Items; `ADD CODE` and `SIGN IN TV` on Codes; `CHECK NOW` on Health); `switcher` (the whole head is the button, and so is the collapsed small title; a sideways swipe steps the scope, starting 24 px clear of the left edge) | X1, V1, C1, H1, S1 | L-03 |
| #7 | `mark` on `NavItem`, `RailItem`, `TabBarItem` | counts per cross-app §13; the needs-you tone on Sharing; Health's count; the update mark on Settings | X1, X2, T0 | L-09, L-16 |
| #8 | `NavItem` | `level` (folders, nested tags, More); `expanded`; a trailing `action` (⋯); `description` (a vault's owner); `NavSection` trailing action (`+` for a new vault) | X1, V2, T0 | L-09 |
| #9 | `AppFrameSidebar` | the footer control slot (Lock beside Settings); a pinned footer over a scrolling middle; `leadingInset` for the macOS window buttons | X1, X5 | L-29 |
| #10 | List + detail | the fold-aware split | 4.0, X6 | — |
| #11 | Short-screen chrome | inherited as Unicron builds it | X6, 7 | — |
| #12 | `TabBar` | `onReselect` (a second tap goes to the tab's root, scrolls to the top, fetches again) | 3.3 | — |
| #13 | `SettingsFrame` | the whole of Settings: 14 sections in four groups, "Find a setting" | T0 to T10 | — |
| #14 | Width knobs | sidebar 204, list 432 (320 under 1280), detail 648, reading 648, settings list 204 | 4.0, T0 | 4.0 |
| #15 | Dialog sizes | question 480, review 560, form 640, viewer 960, full | 3.5 | L-18 |
| #16 | `AdaptiveDialog`, `AdaptiveMenu`, `AdaptivePopover` | every form, menu and picker | 3.5 | L-01 |
| #17 | `ConfirmDialog` | every question in X5 (and LA3) | X5 | L-02 |
| #18 | `PopoverHeader` | the generator options; the folder picker | E3, I4 | — |
| #19 | `Toaster` | bottom left of the content on desktop; one action; cap three; 6 s with an action, 4 s without (and LA4 on a phone) | X2 | L-14 |
| #20 | `TruncatedText` | `lines`; the middle cut for sites, addresses and hosts | X6, B1 | — |
| #21 | `ListRow` | `marks` (`CrownJewelMark`, a 16 px filled star); a status `Badge`; `size="compact"` (56 px: the popup, Quick access, lists in sheets); a trailing `action` (`FILL`, `OPEN`); `disabled`; the overflow button | V1, V3, X4, H1, S2 to S5, B1 | L-25 |
| #22 | `FieldRow`, `ToggleRow` | `description`; chips in the value slot (Theme, Density); `action` opening a menu (`CHANGE`); two text actions (`OPEN` and `COPY` on a website); a Badge after the value; `Kbd` in the label (the quick-access shortcut) | I1 to I4, H1, T0 to T10 | L-08 |
| #23 | `RadioGroup`, `RadioRow` | choices that each need a sentence; "Keep which?" for duplicates | T1, T5, T7, I4, I7, V3, F3, C2 | L-10 |
| #24 | `ChipField` | tags | E2, I4 | L-11 |
| #25 | `FilterChipGroup` `scroll`, chip `count` | the Items chip row (`ALL 248`); Search's scope chips. No fade at the cut edge: the row ends at the column edge with the last chip partly shown | X1, X4 | L-07 |
| #26 | `SectionHeader` `variant="index"` and `collapsible` (`summary`) | letter headers (`S // 04`); Details, More options, the type groups, Dismissed, Details on Status | V1, I1, I4, E1, E2, H1, T4 | L-26, L-27 |
| #27 | `Banner size="compact"` | notices inside a form or a pane: Caps Lock, the clock, an unverified vault, offline Sharing, the demo | F1, C1, V1, S1, T10 | L-12 |
| #28 | `EmptyState tone="critical"` | a list, pane or screen with nothing loaded | V1, I1, H1, F1, W1, W2 | L-13 |
| #29 | Segmented `Progress` | 3 segments (strength), 10 (the idle lock), 30 (a code), one per step (H4); tones neutral, live, critical | E2, F2, X2, A1, I9, H4 | L-17 |
| #30 | `FileChip` | press, a trailing Save or Remove, `busy` | I5, S4, T7 | L-15 |
| #32 | `Steps` | the steps of a "Something happened?" flow | H4 | — |
| #33 | `Tile` | the card art; the Wi-Fi guest card | I2, I9 | 1.3 |
| #34 | `TextField` number with steppers | the generator's length and word count | E3 | L-28 |
| #37 | Disabled with a visible reason | offline Sharing, quick unlock not ready, nothing to bring in, a merge that cannot run, alias watching without an account | S1, S4, F1, F2, T7, T9, V3 | — |
| #40 | `NeedsYou` `// +1` | more waiting | X3 | — |
| #41 | `Prose` `variant="body"` | a note's Markdown | I2 | L-19 |
| #42 | `CodeBlock` | an SSH or PGP public key, with copy | I2 | L-19 |
| #45 | `Highlight` | matched words in Search and Quick access | X4 | — |
| #49 | `SecretField` edit mode, remote buttons, `fillOnly` | every secret in a form; the phone's eye and copy buttons; fill-only shares | E2, I1, I7, I8 | L-20 |
| #50 | `CodeDisplay` layouts and the counter kind | `row`, `tile`, `field`, `compact`; `COUNTER 14` with `NEXT CODE`; five-character Steam codes | C1, I3, X4, B1 | L-21 |
| #51 | `ApprovalSheet` matching modes, sheet or dialog by width | none, compare, enter; the gate's route names the yes | A1, T2, T5, C2 | L-22 |
| #52 | `DigitGroups` | pairing codes, six digits, phrases, fingerprints, a device code, a server's key | A1, S2, T2, T5, C2, B1 | L-23 |
| #53 | `QrCode` | a guest card, a device code, your fingerprint | I9, T2, S2 | L-24 |
| #54 | Plain-CSS token sheet | the extension's in-page frames | B2, B3 | L-30 |
| #57 | Curated icon list | the icons named in the briefs | throughout | L-31 |

Used as 5.1 and 5.1a give them: `SearchField`, `Command`, `Kbd`, `Checkbox`, `Badge` tones, `Tabs` (line), `Switch`, `Skeleton`, `SheetHeader`, `Dialog`, `Tooltip`, `TopBar`, `MetaList`, `LogRow`, `Metric size="hero"`, `UpdateStatusRow`, `AutoCheckSwitch`, the security set (`CrownJewelGate`, `CrownJewelSurface`, `CrownJewelMark`, `LargeTypeView`, `RiskTierBadge`), and `AppLockup` with `showName={false}` (the mark alone) in the popup.

### 1.2 New asks (not in 5.1b)

| # | Ask | Briefs | Why |
|---|---|---|---|
| LA1 | The mark slot of #7 also takes a `Kbd`: the "Search" Nav Item shows `/` there. Same ask as Vale NA2 | X1, X4 | cross-app §6 puts that item in all four apps; #7 allows a count or a square only |
| LA2 | `FloatButton` takes the same `mark` as #7: the update mark on the phone's top-right button. Same ask as Vale NA3 | X2, T10 | cross-app §3 names that button; #7 does not list it |
| LA3 | `ConfirmDialog` takes children in its body, at 480: a `Checkbox` (turn off backups), a Text Field that arms the yes (developer reset). Same ask as Vale NA4 | T8, T10 | a question sometimes needs one more control |
| LA4 | `Toaster` on a phone takes the status-strip slot just above the bottom row, as Vale NA6 says. One addition: a needs-you strip never yields, and while one shows the toast sits under the top row instead | X2 | rules.md 5.4: two bars at the bottom at most; Lockdown's reminders can hold the strip for a long time |
| LA5 | A trailing overflow button (⋯) after the text actions of `FieldRow` (#22), `SecretField` (#49) and `CodeDisplay` `row`, `tile` and `field` (#50). Always shown; a menu on desktop, a sheet on a phone | I2, I3, I9, C1 | Show large type on any hidden field (D242) and a code's menu need a path that is not a gesture; no part has one |
| LA6 | Pull to refresh on the phone's content scroller (`onRefresh`): a pull past 64 px runs it; the strip shows the app's live status while it runs; under reduced motion the list does not stretch | V1, C1, H1, S1 | decision record §6; no part has it |
| LA7 | `Accessory`: its text area is one button (a tap or a swipe up opens the strip's place); `action` is a sibling button, never inside it. Same ask as Vale NA5 | X2, X3 | a button inside a button is invalid |
| LA8 | `NeedsYou size="compact"`: one line (the title and one solid action), 48 px, for the top of an open dialog or sheet. While it shows, the block behind the scrim is hidden, so there is one yellow shape | X3 | a passkey or pairing request lasts two minutes; one arriving while a form is open must still be seen |

### 1.3 Built in Lockdown's own layer

| Piece | Built from | Briefs |
|---|---|---|
| The card's inner layout (number groups, brand, expiry) and the guest card's layout | inside a `Tile` (#33); the QR is `QrCode` (#53) | I2, I9 |
| Print pages (recovery kit, emergency sheet, Wi-Fi card) | `LargeTypeView` print variant, black on white, the existing `[data-print-page]` rules | T3, I9 |
| Camera view (TV sign-in, a person's QR) | a `video` element in a square `surface-raised` panel with a hairline; status text under it | C2, S2 |
| Density setting (app-level in the contract) | `data-density="compact"` switches `ListRow` to `size="compact"` and the page gutter from 48 to 24 | T6 |
| The theme choice | stored on the device, not in `settings.cbor`: the desktop keeps it in `next-themes`' store; the web vault keeps it in local storage and `apps/web/src/theme.ts` applies it at start, with no inline script (CSP); the extension follows the browser | T6 |
| Markdown body of a note | the existing parser in `features/organization/markdown.ts`, rendered by `Prose` (#41) | I2 |
| The extension frames' classes (header, row, primary, secondary and text button, message, stop, arming cue) | `extension/static/ui.css`, from #54's roles only; Geist as files from the extension's own origin | B2, B3 |

### 1.4 Tokens

No new color role is needed. Three old Lockdown roles go away, and each needs a rule so nobody mints a replacement:

| Old role | What replaces it | Why |
|---|---|---|
| `--secure` ("verified" green) | A `Badge` with the word (`VERIFIED`, `COMPARED`, `PASSED`) in the neutral tone, with a `checkmark` icon | The primary is now green. A second green for "verified" would make a selected row, a primary button and "verified" look alike (app spec question 3). The word carries the meaning. |
| `--area-codes` (blue for Codes) | `secondary-live`, and only on the running countdown | The live color is for live activity. A code counting down is live. The Codes nav item is not. |
| `--attention` (amber) | `Badge tone="warning"` for a state word next to a factual value (`EXPIRES IN 6 DAYS`). The needs-you yellow only where something waits on the person (X3) | The yellow has one job. |

---

## 2. Inventory

_Every area the Lockdown Figma page does not draw, found by walking the code. Paths are under `apps/desktop/src/` unless they start with `apps/web/` or `extension/`. The last column is the brief in section 4. Drawn screens are in [app-lockdown.md](app-lockdown.md) and are not repeated; their undrawn states are in 2.13. 143 areas in all._

### 2.1 Shell and across the app

| # | Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|---|
| 1 | Views with no drawn entry: Favorites, Wi-Fi, Contacts, Archived, Deleted | `app/shell.tsx` (`VIEWS`), `features/vault/list-model.ts` | The list, filtered, with a count | [X1](#x1-places-the-sidebar-and-the-page-head-switcher), [V1](#v1-item-lists-beyond-all-items) |
| 2 | Views Expiring and Needs attention | same, and `features/organization/expiry.ts` | Items whose date is near; items with a conflict, a hidden passkey, a due reminder | [X1](#x1-places-the-sidebar-and-the-page-head-switcher), [H1](#h1-health-lists-and-states) |
| 3 | The eleven kinds with no drawn entry (Wi-Fi, SSH keys, API credentials, Documents, Identities, Bank accounts, Crypto wallets, Servers, Databases, Software licenses, Memberships, Custom) | `list-model.ts` (`KIND_LABELS`), group headers in `vault-view.tsx` | Today a group header in the list. The design filters by kind instead | [X1](#x1-places-the-sidebar-and-the-page-head-switcher) |
| 4 | Persona select | `app/shell.tsx` | A read-only list of personas | [T4](#t4-status) |
| 5 | Nav entries for Security, Sharing, Devices, Recovery, Status (web: Links, People, Devices, Security) | `app/shell.tsx` (`SCREENS`), `apps/web/src/app/web-app.tsx` (`WEB_SCREENS`) | Opens each screen | [X1](#x1-places-the-sidebar-and-the-page-head-switcher) |
| 6 | Lock | `app/shell.tsx`, `App.tsx` (`lockNow`) | Locks the vault now | [X5](#x5-confirmations-the-gate-and-lock) |
| 7 | Restart to update row | `features/updates/restart-row.tsx` | Shows only when an update is downloaded | [X2](#x2-status-line-status-strip-and-toasts), [T10](#t10-about-updates-and-developer-tools) |
| 8 | Backup line | `features/bridges/backup-indicator.tsx` | "Backed up 3 hours ago", "No backup yet", "Backups are off", "The last backup failed" | [X2](#x2-status-line-status-strip-and-toasts), [T8](#t8-backups) |
| 9 | The phone shell for undrawn places; medium width | the strip in `app/shell.tsx`, `components/master-detail.tsx` | One pane at a time | [X1](#x1-places-the-sidebar-and-the-page-head-switcher), [X6](#x6-sizes-long-content-and-keys) |
| 10 | Sort and group | `features/vault/vault-view.tsx` | Sort by title, recently changed, recently used. Group by kind or not (D93) | [V1](#v1-item-lists-beyond-all-items) |
| 11 | Quick access (⌘K) | `features/palette/quick-palette.tsx` | Find an item, open it, copy, show a code, fill in the browser | [X4](#x4-search-and-quick-access) |
| 12 | Quick-access window (system shortcut) | `app/quick-window.tsx` | The same, in its own small window | [X4](#x4-search-and-quick-access) |
| 13 | Search inside one view, vault, folder or tag | the query box in `vault-view.tsx`, `searchRows` | Narrows the list in front | [X4](#x4-search-and-quick-access) |
| 14 | Toasts | `App.tsx`, `app/lock-watch.ts`, `features/hygiene/secret-wipe.ts`, `features/updates/use-update-notices.ts`, every `onNotice` | Says what just happened | [X2](#x2-status-line-status-strip-and-toasts) |
| 15 | Idle-lock warning | `app/lock-watch.ts` | "Locking in 10 s without you", with Stay unlocked (D107) | [X2](#x2-status-line-status-strip-and-toasts) |
| 16 | Live notices: a sync from another device, a session ended elsewhere, a sync that failed, a split view | `App.tsx` (`useLive`, `warnOnSplit`) | Says what the server told this device | [X2](#x2-status-line-status-strip-and-toasts) |
| 17 | Reminders after unlock: kit test, master password, yearly drill | `features/depth/reminders.tsx` (`RemindersPrompt`) | Asks once each time one comes due | [X3](#x3-needs-you), [T3](#t3-recovery) |
| 18 | Daily notices: expiring items, a sign-in to sign out of, a passkey a site added | `expiry.ts`, `features/vault/use-away-reminder.ts`, `features/passkeys/use-passkey-upgrades.ts` | One toast with Show | [X2](#x2-status-line-status-strip-and-toasts) |
| 19 | The gate | `app/gate.tsx` | Asks for the master password (three tries) or a plain confirm before a protected action | [X5](#x5-confirmations-the-gate-and-lock) |
| 20 | Confirm and name prompts | `features/organization/name-prompt.tsx`, a `Dialog` in each feature, `components/labelled-actions.tsx` | Asks before a loss; asks for one name | [X5](#x5-confirmations-the-gate-and-lock) |
| 21 | Locked wash | `features/unlock/locked-wash.tsx` | The shell's shape with nothing readable in it | [F1](#f1-unlock-states-and-errors) |
| 22 | Typed-secret wipe | `features/hygiene/secret-wipe.ts` | Clears a half-typed password when the window is away (D315) | [X2](#x2-status-line-status-strip-and-toasts) |
| 23 | Demo bar, developer reset, developer menu | `devtools/*` | Only in development builds | [T10](#t10-about-updates-and-developer-tools) |
| 24 | Capture protection while a secret shows | `features/hygiene/hygiene-client.ts` | Screenshots come out blank | [4.0](#40-what-every-brief-assumes) |

### 2.2 Lists and organization

| # | Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|---|
| 25 | Row details the frames leave out: kind glyph, method glyphs, crown-jewel mark, copy button, row menu, the words Conflict copy, In the trash, Archived | `features/vault/item-row.tsx`, `features/organization/row-menu.tsx` | Tells rows apart; acts without opening | [V1](#v1-item-lists-beyond-all-items) |
| 26 | List states: error, empty for each view, nothing in this vault or folder, the note on a shared vault with unverified changes | `vault-view.tsx` (`EMPTY`) | Says why the list is empty or short | [V1](#v1-item-lists-beyond-all-items) |
| 27 | Vaults: new, rename, how long trashed items are kept, shared marks | `features/organization/organization-nav.tsx`, `name-prompt.tsx` | Makes and manages vaults | [V2](#v2-vaults-folders-and-tags) |
| 28 | Folders: tree, new, rename, remove, move to the top | `organization-nav.tsx` | Files items inside one vault | [V2](#v2-vaults-folders-and-tags) |
| 29 | Tags: tree, rename, take off every item | `organization-nav.tsx` | Labels across vaults | [V2](#v2-vaults-folders-and-tags) |
| 30 | Folder and tags for one item | `features/organization/organize-prompt.tsx`, `tags-editor.tsx` | Files, tags and stars one item | [I4](#i4-the-details-zone) |
| 31 | Possible duplicates | `features/organization/duplicates-review.tsx` | Merges same logins; trashes copies | [V3](#v3-possible-duplicates) |

### 2.3 Item detail

| # | Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|---|
| 32 | Header actions on desktop: Share, Edit, Trash, Restore, Delete now, Guest card | `features/vault/detail-pane.tsx` | Acts on the open item | [I1](#i1-the-detail-frame) |
| 33 | Layouts for every kind not drawn: one-time code, Wi-Fi, Router, SSH key, PGP key, API key, Document and its four variants, Identity and its seven variants (Contact among them), Bank account, Crypto wallet, Server, Email account, Database, Software license, Membership, Custom, a person's own templates | `detail-pane.tsx` (`layoutFor`), `app/templates.tsx`, `crates/vault/src/template.rs` | Draws each kind from its template (D110) | [I2](#i2-layouts-for-every-kind) |
| 34 | Field kinds: plain with Copy or Open, hidden, yes or no, paragraphs, card number in fours, a field linked to another item | `features/vault/item-field.tsx`, `linked-field.tsx` | One field of an item | [I2](#i2-layouts-for-every-kind) |
| 35 | Websites and how each matches pages | `detail-pane.tsx`, `org-model.ts` (`MATCH_RULES`) | Where a login fills | [I3](#i3-websites-passkeys-and-codes-on-an-item) |
| 36 | Passkeys on an item | `features/passkeys/passkeys-block.tsx` | Facts per passkey, hidden by the site with Undo, Delete | [I3](#i3-websites-passkeys-and-codes-on-an-item) |
| 37 | Codes on an item: several, counter codes, Steam, warnings, "Computing the code…" | `features/vault/code-display.tsx` | Shows and copies codes | [I3](#i3-websites-passkeys-and-codes-on-an-item) |
| 38 | Where it is: vault, folder, tags, star; move, archive, crown jewel on or off | `features/organization/place-panel.tsx` | Moves and classes one item | [I4](#i4-the-details-zone) |
| 39 | Who can get its values; emergency access for a crown jewel | `features/depth/item-protection.tsx` | Fill freely, Ask each time, Keep to the app (D245) | [I4](#i4-the-details-zone) |
| 40 | Include in exports and backups | `features/export/export-opt-in.tsx` | A crown jewel's own switch (D121) | [I4](#i4-the-details-zone) |
| 41 | Filling on this site | `features/bridges/fill-fix.tsx` | Never fill here; name a page's fields | [I4](#i4-the-details-zone) |
| 42 | Signed in elsewhere | `features/vault/away-block.tsx` | Logs a sign-in on a hotel TV and reminds (D237) | [I4](#i4-the-details-zone) |
| 43 | Files | `features/organization/files-panel.tsx` | Attach, save, remove; storage used | [I5](#i5-files) |
| 44 | History | `features/organization/history-view.tsx` | Every version; show one; restore one | [I6](#i6-history) |
| 45 | Share an item with someone or as a link; the link shown once; "Shared with you" | `features/sharing/item-share.tsx`, `link-once.tsx` | Shares one item | [I7](#i7-share-an-item) |
| 46 | A trashed item; Delete for good; Move to the trash? | `detail-pane.tsx` | Trash, restore, purge | [I8](#i8-item-states) |
| 47 | A conflict copy | `detail-pane.tsx`, `list-model.ts` (`conflictPair`) | Keep this copy or the other (D58) | [I8](#i8-item-states) |
| 48 | The look-alike warning and the item's own findings | `features/security/item-security.tsx` | Warns before you sign in there (D130) | [I8](#i8-item-states) |
| 49 | Crown-jewel surface and its gate; fill-only items; the risk tier badge | `features/vault/crown-jewel.tsx`, `item-field.tsx` | The strongest protection, drawn | [I8](#i8-item-states) |
| 50 | Show large type | `features/vault/large-type.tsx` | Reads across a room | [I9](#i9-large-type-and-the-wi-fi-guest-card) |
| 51 | Wi-Fi guest card | `features/vault/wifi-card.tsx` | A QR a guest's phone joins from; prints | [I9](#i9-large-type-and-the-wi-fi-guest-card) |
| 52 | Detail loading, could not open, nothing selected | `detail-pane.tsx`, `master-detail.tsx` | States of the pane | [I1](#i1-the-detail-frame) |

### 2.4 Create and edit

| # | Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|---|
| 53 | New item menu: 30 templates in four groups, plus your own | `features/vault/new-item-menu.tsx` | Picks what to make | [E1](#e1-choose-a-type) |
| 54 | The editor for every kind, new and edit | `features/vault/item-editor.tsx`, `field-control.tsx`, `editor-model.ts` | One form drawn from the template | [E2](#e2-the-editor-for-every-kind) |
| 55 | Secrets in the editor: keep, retype, generate, remove; the strength word | `field-control.tsx`, `use-strength.ts` | Changes a secret without showing it | [E2](#e2-the-editor-for-every-kind) |
| 56 | Generator options | `features/vault/generator-options.tsx` | Characters or words; what they make, in words | [E3](#e3-generator-options) |
| 57 | Fields of your own; link to another item | `item-editor.tsx`, `link-picker.tsx` | Adds a field by hand | [E2](#e2-the-editor-for-every-kind) |
| 58 | Hide your email address | `features/bridges/alias-field.tsx` | Makes a forwarding address | [E2](#e2-the-editor-for-every-kind) |
| 59 | Your templates | `features/vault/template-designer.tsx` | Designs a form of your own (D232) | [E4](#e4-your-templates) |
| 60 | Add a code | `features/codes/codes-view.tsx` (`AddCodeDialog`) | Pastes a set-up link | [C1](#c1-codes-add-find-and-states) |

### 2.5 Codes

| # | Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|---|
| 61 | Search codes, empty, the clock notice, counter codes, warnings | `codes-view.tsx`, `features/bridges/clock.tsx`, `use-codes.ts` | States of the Codes screen | [C1](#c1-codes-add-find-and-states) |
| 62 | Sign in a TV or console | `features/scan/scan-dialog.tsx`, `camera-view.tsx` | Scans the code a TV shows, then opens the real page | [C2](#c2-sign-in-a-tv-or-console) |

### 2.6 Health (today's Security screen)

| # | Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|---|
| 63 | Findings in three groups with counts; all clear; checking; error; when each check last ran; credits | `features/security/security-view.tsx` | The report | [H1](#h1-health-lists-and-states) |
| 64 | A finding's actions: What to do, the fix, Open item, Dismiss and snooze, Bring back | `finding-row.tsx`, `finding-actions.tsx` | Acts on one finding | [H2](#h2-a-finding-of-every-kind) |
| 65 | What to do (playbook) | `playbook-dialog.tsx` | Steps that end in how to confirm the fix | [H2](#h2-a-finding-of-every-kind) |
| 66 | Set-up guide | `features/bridges/setup-guide.tsx` | What a site offers for two-step sign-in | [H2](#h2-a-finding-of-every-kind) |
| 67 | Quantum-safe signatures line | `features/security/pq-status-line.tsx` | On, waiting for named devices, or can't check | [H1](#h1-health-lists-and-states) |
| 68 | Accounts you sign in with | `features/bridges/federation.tsx` | Which logins hang on Google, Apple and others | [H3](#h3-accounts-you-sign-in-with) |
| 69 | Something happened? | `features/bridges/incidents.tsx` | Seven guided flows | [H4](#h4-something-happened) |
| 70 | How these checks work | `features/security/security-settings.tsx` | Three settings | [T9](#t9-email-aliases-and-security-checks) |

### 2.7 Sharing

| # | Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|---|
| 71 | The Sharing screen; local-only; offline; paused; the emergency banner | `features/sharing/sharing-view.tsx`, `sharing-paused.tsx` | Eight sections on one page | [S1](#s1-sharing-home) |
| 72 | Your fingerprint | `sharing-view.tsx` | Digits to read out | [S2](#s2-people) |
| 73 | People: look up, compare fingerprints (typed, pasted, camera), forget | `people-section.tsx` | Pins a person's keys | [S2](#s2-people) |
| 74 | Check with a phrase | `features/depth/key-check.tsx` | Nine digits said aloud | [S2](#s2-people) |
| 75 | People who reset their account | `key-resets.tsx` | "Let them back in?" (D634) | [S2](#s2-people), [X3](#x3-needs-you) |
| 76 | A vault's members: rights, add, remove, history; held back; cannot be shared | `vault-sharing.tsx` | Manages one shared vault | [S3](#s3-a-vaults-members-households-and-shared-items) |
| 77 | Households | `vault-sharing.tsx` (`HouseholdsSection`) | One shared vault with an organizer | [S3](#s3-a-vaults-members-households-and-shared-items) |
| 78 | Items shared one by one | `sharing-view.tsx` | Sent and received | [S3](#s3-a-vaults-members-households-and-shared-items) |
| 79 | Share links; share some text | `links-section.tsx` | A link anyone with it can open | [S4](#s4-links) |
| 80 | Request links; answer a request | `links-section.tsx` | Asks someone for a secret | [S4](#s4-links) |
| 81 | Open a link; what it held | `links-section.tsx`, `opened-panel.tsx` | Reads a link's values one at a time | [S4](#s4-links) |
| 82 | Emergency access | `emergency-section.tsx` | Contacts, waits, requests, Stop | [S5](#s5-emergency-access) |

### 2.8 Approvals

| # | Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|---|
| 83 | A passkey request (drawn as the sign-in request; its other states are not) | `features/passkeys/passkey-approval-dialog.tsx` | A browser asks; the app answers | [A1](#a1-requests) |
| 84 | Browser pairing | `features/browsers/pairing-dialog.tsx` | Compare a code, then pair | [A1](#a1-requests) |
| 85 | Device approval (wired, drawn nowhere) | `features/approvals/approval-sheet.tsx` | Waits for the core to send requests | [A1](#a1-requests) |

### 2.9 Settings, and what moves into it

| # | Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|---|
| 86 | Settings sections not drawn: lock when out of view, your name, Reveal, Appearance, Approvals | `features/settings/settings-view.tsx` | Edits `settings.cbor` | [T0](#t0-the-settings-frame), [T1](#t1-this-mac-and-security), [T6](#t6-browsers-quick-access-appearance-and-codes) |
| 87 | Devices: list, revoke, only this device | `features/devices/devices-view.tsx` | Sees and revokes devices | [T2](#t2-devices) |
| 88 | Add a device | `features/depth/add-device.tsx`, `qr-code.tsx` | A code, a QR, six digits to compare | [T2](#t2-devices) |
| 89 | Signed in | `features/sessions/sessions-section.tsx` | Ends a session, or all others | [T2](#t2-devices) |
| 90 | Security keys | `features/depth/security-keys.tsx` | A second factor for new devices | [T2](#t2-devices) |
| 91 | Recovery: the kit and the drill | `features/recovery/recovery-view.tsx`, `features/account/kit-dialog.tsx` | Makes, replaces and tests the kit | [T3](#t3-recovery) |
| 92 | The kit page, shown once | `features/status/once-page.tsx` | Print, save as PDF, write down | [T3](#t3-recovery) |
| 93 | What the drill checks; how often the master password is asked | `features/depth/reminders.tsx` (`DrillSection`) | Facts and one setting | [T3](#t3-recovery) |
| 94 | Emergency sheet | `features/bridges/emergency-sheet.tsx` | One printable page with no secret | [T3](#t3-recovery) |
| 95 | Status: the proofs, Check now, account and sync, this device | `features/status/status-view.tsx` | Proves "locked, even from us" (D95) | [T4](#t4-status) |
| 96 | Register an account; Log in; an account without a Secret Key | `features/account/account-dialog.tsx`, `features/depth/join-device.tsx` (`OptOutRegister`) | Account forms | [T4](#t4-status) |
| 97 | Split-view warning; records held back | `features/server/server-checks.tsx` (`SplitWarning`), `status-view.tsx` | Says the server showed two histories | [T4](#t4-status) |
| 98 | Server: what discovery found, confirm its key, move the vault, Learn more | `features/server/server-settings.tsx`, `server-picker.tsx` | Chooses where the vault lives | [T5](#t5-server) |
| 99 | This server: restore drills, log mirrors | `features/server/server-checks.tsx` | The server's own health | [T5](#t5-server) |
| 100 | Browsers | `features/browsers/browsers-section.tsx` | Connects and unpairs browsers; the passkey offer | [T6](#t6-browsers-quick-access-appearance-and-codes) |
| 101 | Quick access and memory | `features/quick/quick-settings.tsx` | The system shortcut; what is kept out of swap | [T6](#t6-browsers-quick-access-appearance-and-codes) |
| 102 | One-time codes: correct for a wrong clock | `features/bridges/clock.tsx` (`ClockSetting`) | One switch | [T6](#t6-browsers-quick-access-appearance-and-codes) |
| 103 | Import wizard; restore from a backup | `features/import/import-wizard.tsx` | Brings data in | [T7](#t7-import-and-export) |
| 104 | Export | `features/export/export-dialog.tsx` | Takes data out | [T7](#t7-import-and-export) |
| 105 | Backups | `features/backups/backups-section.tsx` | Scheduled locked backups | [T8](#t8-backups) |
| 106 | Email aliases | `features/bridges/alias-settings.tsx` | Alias services; watching for breaches | [T9](#t9-email-aliases-and-security-checks) |
| 107 | About and updates | `features/updates/about-section.tsx` | Unicron's update rows | [T10](#t10-about-updates-and-developer-tools) |

### 2.10 First run and unlock

| # | Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|---|
| 108 | Unlock states: wrong password, Caps Lock, busy, lock reasons, quick unlock not ready, starting, can't start, not enrolled, a device that opens with its own key | `features/unlock/unlock-screen.tsx` | Everything the lock screen can say | [F1](#f1-unlock-states-and-errors) |
| 109 | First run: welcome, name and master password, kit, quick unlock, bring your passwords, the proof | `features/unlock/first-run.tsx`, `welcome.tsx`, `master-password-fields.tsx` | From nothing to an open vault | [F2](#f2-first-run) |
| 110 | I already use Lockdown | `features/unlock/join.tsx`, `features/depth/join-device.tsx` | Three ways to add this computer | [F3](#f3-i-already-use-lockdown) |
| 111 | Waiting for a security key or an email approval | `join-device.tsx` (`SecondFactorWait`) | A new device waits | [F3](#f3-i-already-use-lockdown) |
| 112 | Existing installs get a master password | `features/unlock/migration.tsx` | Three screens, once | [F4](#f4-existing-installs-and-a-forgotten-password) |
| 113 | Forgot your password | `features/unlock/forgot-password.tsx` | The kit, then a new password | [F4](#f4-existing-installs-and-a-forgotten-password) |

### 2.11 Web vault only

| # | Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|---|
| 114 | The reduced feature set | `apps/web/src/core/web-client.ts` (`notHere`), `web-depth-client.ts`, `web-finish-client.ts` | Refuses import, export, backups, files, the security report, the kit, vault and item sharing, in words | [W1](#w1-the-web-vault) |
| 115 | Sign in (three tabs), the security-key step, the email wait, too many tries, starting, can't start | `apps/web/src/features/sign-in-screen.tsx` | Signs in to an account. Never makes one (D176) | [W1](#w1-the-web-vault) |
| 116 | Unlock; Sign out of this tab | `apps/web/src/features/web-unlock-screen.tsx` | A fresh sign-in with the password | [W1](#w1-the-web-vault) |
| 117 | Links | `apps/web/src/features/links-view.tsx` | Text links and request links | [S4](#s4-links) |
| 118 | People | `apps/web/src/features/people-view.tsx` | Contacts and your code | [S2](#s2-people) |
| 119 | Web settings; This web vault | `apps/web/src/features/web-settings-view.tsx` | Settings that hold for this tab; the trust note (D180) | [W1](#w1-the-web-vault) |
| 120 | The web Security screen | `apps/web/src/features/web-security-view.tsx` | One line and one sentence | [H1](#h1-health-lists-and-states) |
| 121 | Link pages, no account needed | `apps/web/src/features/link-page.tsx` | Opens a share link; answers a request | [W2](#w2-link-pages-and-key-pages) |
| 122 | Key pages | `apps/web/src/features/key-pages.tsx` | Adds a security key; confirms a new sign-in | [W2](#w2-link-pages-and-key-pages) |

### 2.12 Browser extension (no Figma screen at all)

| # | Area or flow | Where it lives today | What it does | Brief |
|---|---|---|---|---|
| 123 | Popup: connecting, app not reachable, not paired, pairing code, locked | `extension/src/popup/popup.tsx` (`Link`, `OpenLockdown`) | Gets the browser and the app talking | [B1](#b1-popup) |
| 124 | Popup: logins for this page, Fill, Change password, the look-alike stop | `popup.tsx` (`SiteSection`) | Fills the page in front | [B1](#b1-popup) |
| 125 | Popup: search, copy, a code shown in place, "Close match" | `popup.tsx` (`Search`) | Quick access in the browser | [B1](#b1-popup) |
| 126 | Popup: Fix this page | `popup.tsx` (`FixSection`) | Names a page's fields, or never fill here | [B1](#b1-popup) |
| 127 | Popup: Hide my email | `popup.tsx` (`Aliases`) | A new alias into the page's email field | [B1](#b1-popup) |
| 128 | Fill menu, in the page | `extension/src/pages/frame.ts` (`renderMenu`), `extension/static/ui.css` | Offers logins, passkeys, codes, cards, identities, a strong password | [B2](#b2-fill-menu) |
| 129 | Pairing from the fill menu | `frame.ts` (`renderPairOffer`, `startPairing`) | Pairs from any sign-in page | [B2](#b2-fill-menu) |
| 130 | Save and update prompt, in the page | `frame.ts` (`renderPrompt`) | "Save this login for … in Lockdown?" | [B3](#b3-save-prompt-and-passkey-sheet) |
| 131 | Passkey sheet, in the page | `frame.ts` (`renderSheet`) | Saves or uses a passkey | [B3](#b3-save-prompt-and-passkey-sheet) |

### 2.13 Undrawn states of drawn screens

| # | Drawn screen | States the frame does not show | Brief |
|---|---|---|---|
| 132 | Items list | zero items, thousands, long titles, could not load, a vault with unverified changes | [V1](#v1-item-lists-beyond-all-items) |
| 133 | Item detail | long values, twelve websites, loading, could not open | [I1](#i1-the-detail-frame), [I3](#i3-websites-passkeys-and-codes-on-an-item) |
| 134 | New login | edit, an error on save, closing with changes, the other 29 templates | [E2](#e2-the-editor-for-every-kind) |
| 135 | Codes | zero, many, a clock that is off, a counter code | [C1](#c1-codes-add-find-and-states) |
| 136 | Health | nothing to fix, many findings, checking, a check that failed, the breach check off | [H1](#h1-health-lists-and-states) |
| 137 | Sign-in request | expired, declined, two at once, a wrong password at the gate, pairing | [A1](#a1-requests) |
| 138 | Vault switch sheet | one vault, many, folders, tags | [V2](#v2-vaults-folders-and-tags) |
| 139 | Locked | every error | [F1](#f1-unlock-states-and-errors) |
| 140 | Search | searching, many results, one vault only, search on desktop with results | [X4](#x4-search-and-quick-access) |
| 141 | Settings | what each `CHANGE` opens | [T1](#t1-this-mac-and-security) |
| 142 | Swipe actions | a row with nothing to copy, a trashed row, an archived row, a gated item | [V1](#v1-item-lists-beyond-all-items) |
| 143 | Loading strip | syncing, offline, a sync that failed | [X2](#x2-status-line-status-strip-and-toasts) |

**Out of scope.** The self-host server's own pages are plain HTML written by Rust (`bins/server`), and the app spec leaves them out. OS surfaces Lockdown does not draw (Touch ID, file dialogs, the print panel) are named in briefs only where a screen hands off to one.

---

## 3. The whole navigation

**The model in one sentence.** Three sections (Items, Codes, Health); two more places (Search and Settings); Sharing lives with the vaults; everything else opens over one of those as a pushed screen, a sheet or a dialog.

### 3.1 The places

| Level | Places | Phone (compact) | Medium | Desktop (expanded) |
|---|---|---|---|---|
| Sections | **Items**, **Codes**, **Health** | The icon tab bar, as drawn | A rail of icons | Sidebar groups `ITEMS` and `TOOLS`, as drawn |
| What Items shows (the *view*) | All items, Favorites, one kind (Logins, Passkeys, Cards, Notes and 12 more), Archived, Recently deleted | The chip row under the page head. A last chip, `MORE`, opens the rest | The same chip row | Nav Items in the `ITEMS` group. A `More` row opens the rest in place |
| Where Items looks (the *scope*) | All vaults, one vault, one folder, one tag | **The page head is the switcher** (#6). Tapping it opens the drawn Switch vault sheet | The page head opens the same list as a popover | Nav Items in the `VAULTS` group, with folders and tags as trees |
| Sharing | People, Vaults, Links, Emergency | Last row of the Switch vault sheet. The drawn `SHARED WITH` rows go straight to that vault's members | The same, in the popover | A `Sharing` Nav Item at the end of the `VAULTS` group |
| Search | All live items in every vault | The search button, as drawn | A rail item | A **`Search` Nav Item** above `ITEMS`, with `/` in its mark (LA1). Typing in the field at the top of All items (as drawn) also opens Search |
| Quick access | Items, places and Lock, by name from the keyboard | Not on a phone (the row swipes and the sheets do its job) | ⌘K | ⌘K, and the system shortcut's own window |
| Settings | 14 sections. Devices, Recovery and Status are three of them | The profile button, top right, pushes Settings. Sections push from it | Rail item at the bottom | `Settings`, pinned at the bottom of the sidebar; the `SettingsFrame` (#13) |
| Lock | One action | A `locked` Float Button in the Settings top bar | An icon button under the rail's Settings | An icon button beside `Settings` (#9) |
| Create | Every template | The create button; long-press for quick create (drawn) | An icon-only primary button at the top of the rail | `NEW ITEM` in the sidebar opens the same list as a menu |
| Outside the shell | Locked, first run, join, existing installs, forgot password; on the web: sign in, link pages, key pages | Full screens in the focus frame (#1) | same | same |

**Why Sharing sits with the vaults.** Sean's Switch vault sheet already has a `SHARED WITH` group, so the drawing puts sharing next to vaults. A vault is the main thing people share. Links and emergency access are the rest of the same job. One home on every width (Q1).

**Why Devices, Recovery and Status sit in Settings.** The drawn Settings already holds a Devices group and an Account group with the kit and "Sign out everywhere". These three are set-up and proof. A person visits them rarely, and each has a second way in from where it matters (a Health row, a Banner, a finding). This is cross-app §8: places that belong to the whole app open from the top-right button's screen (Q2).

**Why Needs attention and Expiring move into Health.** Both are lists of things to fix, and Health is the place for things to fix (Q7).

### 3.2 The sidebar on desktop

Top to bottom, 204 px wide, as drawn, with the additions in bold.

1. App Lockup.
2. `NEW ITEM`, the shell's one primary button. It opens the type menu ([E1](#e1-choose-a-type)).
3. **`Search`** (icon `search`), with `/` as a `Kbd` in its mark (LA1).
4. `ITEMS // 09 TYPES` (the number is how many kinds hold at least one item). Rows, each with its real count:
   - All items · **Favorites** · Logins · Passkeys · Codes · Cards · Notes
   - **More** (a row with a chevron; closed by default; its open state is remembered on this device). Inside: every other kind that holds an item, in the code's order (Wi-Fi, SSH keys, API credentials, Documents, Identities, Contacts, Bank accounts, Crypto wallets, Servers, Databases, Software licenses, Memberships, Custom), then **Archived** and **Recently deleted**. If the current view is inside More, More is open.
5. `VAULTS // 02`. One row per vault with its count. **A vault with folders has a chevron and opens its folder tree in place** (closed by default; open when the current place is inside it). **Tags** is one more row with a chevron and the tag tree inside. **Sharing** is the last row. Its mark counts only what waits on the person (X3), in the needs-you tone.
6. `TOOLS`. Health. Its mark is the number of things to fix ([H1](#h1-health-lists-and-states)).
7. Pinned at the bottom: `Settings` (with the update mark when an update is ready, [X2](#x2-status-line-status-strip-and-toasts)), and beside it the **Lock** icon button.

The groups between the button and the footer scroll when the window is short. The footer never scrolls away. ⌘\ collapses the sidebar to the rail of 3.4 and back. This answers review R11.

**Which row shows as current.** Exactly one: the deepest real place.

| You are in | Current row | Breadcrumb |
|---|---|---|
| A view across all vaults | That view's row | `ITEMS // CARDS` |
| A vault, folder or tag | That row. No view row is current. The kind chips move into the list pane ([V1](#v1-item-lists-beyond-all-items)) | `VAULTS // FAMILY // FINANCE` |
| Codes | Codes | `ITEMS // CODES` |
| Health, a finding, or an item opened from Health | Health | `TOOLS // HEALTH // TICKETMASTER` |
| Sharing | Sharing | `VAULTS // SHARING // PEOPLE` |
| Search | Search | `SEARCH`, or `SEARCH // FAMILY` while a place chip is chosen |
| Settings, any section | Settings. The section list marks the section | `SETTINGS // BACKUPS` |

### 3.3 The phone chrome on undrawn screens

- **Items, any view or scope.** The drawn top row, page head, chip row, bottom row with tabs. The page head overline names the scope and the type count (`FAMILY // 04 TYPES`, `ALL VAULTS // 09 TYPES`, `FAMILY // FINANCE // 02 TYPES`, `#WORK // 03 TYPES`). Its actions: sort, and a `renew` icon button named "Check again".
- **Codes and Health** keep the drawn chrome.
- **Pushed screens** (an item, a finding, a Sharing tab's detail, a Settings section, Sharing itself, Settings itself) drop the tab bar, as Mobile / 16 draws. Top bar: back, a small centered title, up to two actions. Bottom: the detail bottom row (#2) whenever the screen has a primary action, with the primary at the end; otherwise nothing. The status strip stays above it.
- **Search** keeps the bottom row with the search button current, as drawn. No tab shows active while Search is open.
- **Scrolled.** List screens follow the drawn scrolled state. On pushed screens the large title collapses into the top bar's small centered title, and the detail bottom row stays.
- **Pull to refresh** (LA6) on Items, Codes, Health and the Sharing lists. On Items, Codes and Sharing it syncs (`client.sync()`; `syncThenList` on the web) and the strip reads `SYNCING`. On Health it runs `CHECK NOW`. The plain path is "Check again" in the page head (Items, Codes, Sharing) or `CHECK NOW` (Health). So sync can always be asked for by hand.
- **A second tap on the active tab** goes to that tab's root, scrolls to the top and fetches again (#12).

### 3.4 Medium width (600 to 1023 px)

The desktop shell with the sidebar as a rail and one content column.

- **Rail, top to bottom:** the mark, an icon-only primary create button, Search, Items, Codes, Health; at the bottom Settings (with the update mark) and Lock. Built from `RailItem`. Health's count shows on its item.
- **Second level.** The rail has no views and no vaults. The page head is the switcher and the chip row is shown, exactly as on a phone. The switcher opens as a popover, not a sheet. Each vault, folder and tag row in it has its ⋯ ([V2](#v2-vaults-folders-and-tags)).
- **List and detail** are pushed in the one column. The way back is a back button in the status line's leading slot (#4); the crumbs stay links.
- **Layers** follow the desktop: dialogs, dropdown menus, popovers. Sheets are for under 600 px only.
- **Settings** shows its section list first, then the section pushed.

### 3.5 What opens where

One rule per kind of thing, so the same job looks the same everywhere. Sizes are #15's names.

| Kind of thing | Phone | Medium | Desktop |
|---|---|---|---|
| **An item, a finding, a person, a link, a grant** | Pushed screen | Pushed in the content column | The detail pane beside its list (432 px list, 648 px detail at 1440) |
| **A Settings section** | Pushed from the Settings list | Pushed | Content beside the section list |
| **A form** (new or edit item, add a code, share some text, add an emergency contact, a template, export, import) | Full screen. Top bar: close, title (subtitle role), one primary Float Button: `checkmark`, or `FloatButton extended` with its word when the yes shares, grants or approves (#3) | Dialog, form 640 | Dialog, form 640. Header: overline, title, close. Footer: `CANCEL` (secondary), then the one primary |
| **A menu** (overflow, sort, a row's `CHANGE`, the type list) | A sheet of Nav Items with a Sheet Header. Exception as drawn: quick create is a menu above the create button | Dropdown menu | Dropdown menu |
| **A picker** (generator options, a vault or folder to move to) | Sheet | Popover with a `PopoverHeader` | Popover with a `PopoverHeader` |
| **A review that ends in yes or no** (a request, add a device, a TV sign-in, a server's key) | Sheet with `ApprovalSheet` (#51); its yes is a worded button | Dialog, review 560 | Dialog, review 560, as drawn |
| **A question before a loss** | Sheet with the one action | Dialog, question 480 | Dialog, question 480 |
| **The gate** (master password) | Sheet | Dialog, question 480 | Dialog, question 480 |
| **A page to print or read large** (kit page, emergency sheet, Wi-Fi card, large type) | Full screen | Dialog, viewer 960 | Dialog, viewer 960 |

**Stacking.** At most two layers over a screen: a sheet or dialog, and over it one of a menu, a picker, a Question, a review that a needs-you line opened (LA8), or the gate. The gate is the one layer that may open over a Question or a review, because the core asks for it in the middle of the confirmed action. A form never opens a second form. Closing a layer returns focus to the control that opened it.

### 3.6 Reaching every place

Counted in taps from the Items list on a phone. Desktop is one less wherever the sidebar shows the target.

| To get to | Path | Taps |
|---|---|---|
| Favorites, Logins, Passkeys, Cards, Notes | chip | 1 |
| Any other kind, Archived, Recently deleted | `MORE` chip → row | 2 |
| Another vault | page head → vault | 2 |
| A folder or a tag | page head → vault's chevron or Tags → row | 3 |
| A vault's, folder's or tag's menu | page head → its ⋯ → row | 3 |
| Sort and group | the sort button on the title line → choice | 2 |
| Search | the search button | 1 |
| Sharing: People, Vaults, Links, Emergency | page head → Sharing → tab | 2 to 3 |
| One shared vault's members | page head → its `SHARED WITH` row | 2 |
| Needs attention, Expiring | Health tab → scroll to the list | 1 to 2 |
| Possible duplicates | Health tab → `DUPLICATES` row | 2 |
| Accounts you sign in with, Something happened? | Health tab → row in `MORE HELP` | 2 |
| Sign in a TV | Codes tab → the action on the title line | 2 |
| Devices, Recovery, Status, any Settings section | profile → section | 2 |
| Add a device | profile → Devices → `ADD DEVICE` | 3 |
| Import, Export | profile → Import and export → row | 3 |
| An update | profile (marked) → About | 2 |
| Lock | profile → Lock | 2 |
| Your templates | create → `Your templates` at the foot of the type sheet | 2 |
| History, Share, Move, Archive, Delete for an item | item → overflow → row; or the row's overflow | 2 to 3 |

### 3.7 The app spec's "where does it go" questions, answered as proposals

| App spec question | Proposal |
|---|---|
| 1. Where do the undrawn destinations go? | 3.1 and 3.2. Sharing with the vaults. Devices, Recovery, Status in Settings. Favorites as a view. The other kinds, Archived and Recently deleted under More. Needs attention and Expiring in Health. Wi-Fi and Contacts as kinds under More. Persona as a fact on Status. The backup line becomes a critical Banner only when a backup failed; the restart row moves to About with a mark on the way into Settings (cross-app §3). Lock beside Settings |
| 8. Default grouping, and the home for Sort, Find duplicates, Quick access and the row menu | By letter on desktop when sorted by title, as drawn; Sort and group stay as options ([V1](#v1-item-lists-beyond-all-items)). Find duplicates moves to Health, on desktop and web ([V3](#v3-possible-duplicates)). Quick access keeps ⌘K and loses its toolbar button ([X4](#x4-search-and-quick-access)). The row menu is each row's overflow button (on hover and focus, always on touch) and, on a phone, also the `MORE` swipe |
| 10. Five types drawn, seventeen exist | The type list shows the five most used first, then every other template in the code's four groups ([E1](#e1-choose-a-type)). Passkey is not in it. One-time code is |
| 12. Density setting | Kept (D92), as chips in Appearance ([T6](#t6-browsers-quick-access-appearance-and-codes)) |
| 13. Extension: tokens only, or designed? | Designed ([B1](#b1-popup) to [B3](#b3-save-prompt-and-passkey-sheet)) |
| 14. What opens the Switch vault sheet on a phone | The page head, and the collapsed small title. A sideways swipe on it steps through All vaults and each vault |
| 15. Scrolled strip tone | It stays yellow (Q6, cross-app question 4) |

Questions 2 to 7, 9 and 11 are about drawn screens and stay with the app spec; 6.1 repeats the ones this file touches.

### 3.8 Against the cross-app decisions

Followed throughout. How each section of cross-app-decisions.md was applied is in [8.1](#81-cross-app-decisions-applied-binding); the one place Lockdown keeps its own word is in [6.3](#63-changes-to-drawn-frames).

---

## 4. Briefs

_54 briefs. Each states the job, the way in, the layout at each width, the states, the keys, what the code keeps and what changes, and the data it shows. Brief ids: X across the app, V lists, I item, E create and edit, C codes, H health, S sharing, A approvals, T settings, F first run and unlock, W web vault, B browser extension._

### 4.0 What every brief assumes

Stated once here. A brief repeats one of these only to change it.

**Layouts by name** (3.5 has the sizes).

| Name | Desktop | Phone |
|---|---|---|
| **List + detail** | List pane 432 px, a hairline, detail pane 648 px (at 1440). Before a row is chosen the detail holds the "Nothing open." Empty State (States, below) | The list is a screen; a row pushes its detail |
| **Page** | Page head (overline, `type-display` title, count), then content in the 1116 px column: two columns of 534 px, or three of 348 px | Page head (`type-display-compact`), content in one column, 16 px gutters |
| **Form** | Dialog, form 640. Header: overline, `type-lead` title, close. Body: Text Fields, Toggle Rows, Field Rows. Footer, right-aligned: `CANCEL` (secondary), then one primary | Full screen. Top bar: close, title in `type-subtitle`, one primary Float Button: `checkmark`, or `FloatButton extended` with its word when the yes shares, grants or approves (cross-app §10) |
| **Menu** | Dropdown menu | Sheet: Sheet Header (overline, title, close), then Nav Items |
| **Question** | `ConfirmDialog`, question 480 (#17). Focus starts on `CANCEL`; the yes repeats the verb | The same as a sheet |
| **Review** | `ApprovalSheet` as a review 560 dialog (#51) | `ApprovalSheet` as a sheet |
| **Viewer** | Dialog, viewer 960 | Full screen |
| **Section** | Settings content beside the section list ([T0](#t0-the-settings-frame)) | A pushed screen from Settings |
| **Focus** | The focus frame (#1): one 432 px column | The same column, full width |

**Sizes between the drawn ones.** Proposals; the sources give only 390 and 1440. The knobs are #14's.

- From 1280 px: page gutters 48 px, list pane 432 px, the detail pane takes the rest up to 648 px and then the right gutter grows.
- 1024 to 1279 px: page gutters 24 px, list pane 320 px, detail pane the rest.
- A Field Row in a pane narrower than 480 px uses `size="stacked"`, on any device.
- Reading text (a note's body, a help paragraph) never runs wider than 648 px.

**Emphasis.**

- One solid primary per layer. On desktop the sidebar's `NEW ITEM` is the shell's primary. The content may hold one more, and only where a brief names it, as Desktop / 08 draws with "Open ticketmaster.com". This departs from apps-contract §5's one primary per screen; it is Q16.
- A destructive action is a text button in a list or a menu. It becomes the solid `destructive` button only inside its Question. This answers review R12: red is kept for the confirming step.
- At most one needs-you per screen ([X3](#x3-needs-you)).
- A state is said once: either the value is the state word, or a `Badge` with a tone and a word sits next to a factual value (a date, a count). Never both. Nothing rides on color or an icon alone.

**Security parts.**

- A hidden value is always a `SecretField` bound to the host contract in `features/vault/item-field.tsx`. A code is always a `CodeDisplay`. A yes or no to a request is always an `ApprovalSheet`. A crown jewel's body always sits in a `CrownJewelSurface`.
- **The gate.** When the core answers `approval_needed`, the gate opens ([X5](#x5-confirmations-the-gate-and-lock)). A brief that says "(gate)" means the action may ask. The approve button's words come from `client.approvalRoute()`: `APPROVE WITH TOUCH ID` only when the route is the platform check; otherwise `APPROVE`, then the gate asks for the master password.
- While a reveal, large type, a QR code or a shown code is on screen, the window is capture-protected (D316). Builders keep the existing `useCaptureProtect` calls.
- Locked means nothing readable is drawn. Every layer closes on lock; a dialog never survives it.

**Data.**

- Only fields the code has. A brief's "Data" line names them. A count is always computed from loaded rows or sent by the core.
- Counts (cross-app §13): two digits (`04`, `61`), three from 100 (`248`), a comma from 1,000 (`1,204`). A mark on an icon caps at `99+`. The accessible name is the plain number and its noun ("61 items"). The drawn three-digit counts (`004`, `061`) change (6.3).
- Dates in rows follow the frames until Sean answers Q20: `2026.10.02`; within a week `Today 09:02`, `Yesterday 18:40`, `MON 09:02`; this year `NOV 02`. Countdowns: `MM:SS` with a leading zero (`01:40 LEFT`), `NN S` under a minute (`08 S`).
- Times that come from settings or from a vault are read, never written as numbers: the clipboard's seconds from `clipboard_clear_secs` (or a copy's `clears_in_secs`), the days an item stays in Recently deleted from its vault's `trash_days`.
- Names are shown as written (Steam, not STEAM).
- **What loads at unlock.** The nav marks, the status line and the row words read `securityReport()` (the cached report) only. `securityCheck()` (the network breach and alert checks) runs only when Health opens and the report is more than a day old, as today, or on `CHECK NOW`. `sharing.overview()` is read at unlock, every 60 s while unlocked and online, and when Sharing opens; it is skipped with no account or a vault on this computer only. The reminders are read once after unlock, as today. The passkey and pairing polls (every 1.5 s) are kept.

**States.**

- **Empty:** the `EmptyState` component: overline `NAME // 00`, title, one line of body, at most one action. No icon tile, no illustration. Copy for each is in 5.2.
- **Nothing chosen in a detail column:** overline the section's name (`ITEMS`), title "Nothing open.", body "Pick an item to see it here." No action.
- **Loading:** a list shows the skeleton rows of States / 04. A working button keeps its label and shows its spinner (Button `loading`). Nothing uses the agent "working" motion.
- **Error, by kind** (cross-app §9). The core's sentence is shown as written.
  - A field: under the field.
  - A form that could not save: a compact critical `Banner` above the footer (on a phone, at the top of the form).
  - Any other failed action (a setting, a row's action, a merge): one critical line beside its control. A setting returns to its old value.
  - A failed read over a list or report that loaded before: keep it, with a critical `Banner` and `TRY AGAIN` above it.
  - A failed read with nothing to show: `EmptyState tone="critical"` with `TRY AGAIN`.
  - No error raises a toast.
- **Disabled:** a disabled control shows its reason as a visible line tied with `aria-describedby` and stays in the tab order (#37).
- **Offline:** the vault works without the server. Sync trouble is a critical Banner ([X2](#x2-status-line-status-strip-and-toasts)). Sharing reads its own `online` flag and disables what needs the server, each with its reason.
- **Web vault:** a feature the web refuses is not drawn there ([W1](#w1-the-web-vault) has the table). No dead control, anywhere.

**Messages.** Five channels, as cross-app §1: live in the strip and the status line; finished in a toast; waiting on you in the needs-you; broken and fixable in a critical Banner; news that can wait in a dismissable info Banner. [X2](#x2-status-line-status-strip-and-toasts) has each of Lockdown's.

**Gestures and row actions.** Item rows swipe ([V1](#v1-item-lists-beyond-all-items)). Every row with actions has an overflow button: shown on hover and focus with a pointer, always shown on touch. The Menu key or Shift+F10, and a right click, open the same menu. Every swipe action is also in that menu. Field Rows with more than their text actions get the trailing ⋯ of LA5. Pull to refresh is in 3.3.

**Keys and screen reader.**

- One `h1` per screen: the page head's title, or the detail's title when a detail is open on a phone. A desktop list pane with no visible head (All items, as drawn) carries its name as a heading only a screen reader reads. Section Headers are `h2`.
- Lists are `role="list"` with real list items (review R7).
- A pushed screen, a dialog or a sheet moves focus to its title. Closing returns focus to what opened it. Escape closes the top layer and never approves; in Search it clears the field first.
- Every icon-only control has a name. Every touch target is at least 44 px.
- Toasts and the status line speak politely. A needs-you speaks once when it arrives.
- Reduced motion: no slide, no countdown animation; states still change.

**Themes.** Nothing differs between graphite and stone unless a brief says so. Two things always do: a QR code and a print page are black on white in both. The person picks System, Stone or Graphite in Appearance ([T6](#t6-browsers-quick-access-appearance-and-codes)).

**Showing it.** Each brief ends with the capture states that show it (`design/capture`). Where no state exists, the slice adds one.

---

### X1 Places, the sidebar and the page-head switcher

**Job.** Get to any list or place in at most three steps, and always show where you are. Answers R11 and R15.

**Entry.** Always on screen while unlocked. The model is in [section 3](#3-the-whole-navigation); this brief gives the parts and the data.

**Desktop.** `AppFrameSidebar` (#9) with the rows of 3.2.

| Part | Component | Content and data |
|---|---|---|
| Search | `NavItem`, icon `search`; `/` as a `Kbd` in its mark (LA1) | Current while Search is open |
| Group label | `NavSection` overline | `ITEMS // 09 TYPES`: distinct `kind` among rows whose `state` is not `trashed` or `archived`. `VAULTS // 02`: `vaults.length`. `TOOLS` |
| A view | `NavItem` (icon, label, `mark` count, `current`) | Label from `VIEW_LABELS` or `KIND_LABELS`. Count: rows in that view. Icons as drawn for the six; the rest from #57 |
| More | `NavItem` with `expanded` (#8) | Children at `level` 1: kinds with one item or more that are not among the six, then Archived and Recently deleted (always shown, with their counts) |
| A vault | `NavItem` with `expanded` when `folders.length > 0`; trailing `action` ⋯ opens its menu ([V2](#v2-vaults-folders-and-tags)) | `VaultView.name`, `items`. Icon `user--avatar` for a vault that is yours alone, `user--multiple` when `sharing` is set, as drawn. A vault someone else owns shows `sharing.owner` as its `description` |
| A folder, a tag | `NavItem` with `level` | `FolderView.name`, parent by `parent`. Tags from rows' `tags`, nested at each `/` |
| Sharing | `NavItem`, icon `share`; `mark` in the needs-you tone | Key resets + emergency requests on you + key checks for you ([X3](#x3-needs-you)). No mark when none |
| Health | `NavItem`, as drawn; `mark` count | Things to fix ([H1](#h1-health-lists-and-states)) |
| Footer | `NavItem` Settings (update mark when one is ready) + icon button `locked` (#9) | The button's name is "Lock" |

**Phone.** The drawn chrome, plus:

- **Page head** as a switcher (#6): the whole head is the button, and so is the collapsed small title. Overline: the scope and the type count. Title: the view's name (`Items` for All items). Count: rows in view. Actions on the title line: sort ([V1](#v1-item-lists-beyond-all-items)) and "Check again" (3.3).
- **Chip row** (`FilterChipGroup type="single" scroll`, #25), named "Show": `ALL 248` · `FAVORITES` · `LOGINS` · `PASSKEYS` · `CARDS` · `NOTES` · `MORE`. Only the active chip shows its count, as drawn. A chip whose view is empty in this scope is left out, except `ALL`. When a view from More is active, its chip joins the row before `MORE` (`WI-FI 06`). The row ends at the column edge; no fade.
- **`MORE`** opens a sheet. Sheet Header: overline `ITEMS // FAMILY`, title "Show". Section Header `TYPES 07`, then one Nav Item per kind that holds an item (icon, plural name, count). Section Header `KEPT ASIDE`, then Archived and Recently deleted with counts. A tap picks the view and closes the sheet.
- **Tab bar:** Items, Codes, Health. Health carries a count mark when there is something to fix; its name says it ("Health, 3 to fix").
- **Top row:** the profile button carries the update mark when an update is ready (LA2).

**Medium.** The rail of 3.4. Page head and chip row as on a phone; the switcher and `MORE` open as popovers.

**States.**

- *Loading:* Nav Items show no count until rows arrive. Never `00` for "not known yet".
- *A new vault:* `ITEMS // 00 TYPES`, All items `00`, no More row, no Favorites chip.
- *Many vaults or folders:* the middle of the sidebar scrolls; the footer stays.
- *Long names:* one line, cut at the end, full name in a tooltip (`TruncatedText`).
- *Web vault:* the same sidebar. Health counts only what the web can know ([H1](#h1-health-lists-and-states)).

**Gestures.** A sideways swipe on the phone page head steps the scope: All vaults, then each vault. Sliding along the tab bar scrubs sections (decision record §6). Without a gesture: the sheet, and the tabs.

**Keys and screen reader.** The sidebar keeps its name "Sidebar" (the web end-to-end tests use it). Rows carry `aria-current="page"`. Tree rows carry `aria-expanded`; Left and Right close and open them; Up and Down move between rows. The chip row is a radio group. ⌘\ or Ctrl+\ collapses the sidebar.

**Keeps / changes.** Keeps the `Nav` object (`area`, `view`, `scope`, `device`) and the `Scope` model. `ListView` gains one value per kind (a list-model change only). The views Expiring and Needs attention stop being nav entries ([H1](#h1-health-lists-and-states)). The persona select, the six-screen group, the separator, the restart row, the backup line and the Lock row leave the sidebar for the homes in 3.7. The strip of buttons at phone width goes.

**Data.** `ItemSummary` (`kind`, `state`, `views`, `vault_id`, `folder`, `tags`, `favourite`), `VaultView`, `SecurityReport.counts`, `SharingOverview` (`resets`, `waiting_on_you`), `UpdateStatus.state`. When each is read is in 4.0 Data.

**Showing it.** `desktop-vault-filled`, `desktop-view-*`, `desktop-scope-vault-family`, `desktop-scope-folder-finance`, `desktop-nav-tag`, each at 390 and 1440.

---

### X2 Status line, status strip and toasts

**Job.** Say what the app is doing, what went wrong and what is new, each in its own channel (cross-app §1), without covering the work.

**1. Live: the status line (desktop) and the strip (phone).** One shows at a time: the first row that is true.

| # | What is true | Source | Desktop status line (right side) | Phone status strip |
|---|---|---|---|---|
| 1 | The idle lock is 10 seconds away | `LockState.idle_secs` against `idle_timeout_secs` (`app/lock-watch.ts`, D107) | `LOCKING IN 08 S`, live tone, a 10-segment countdown, action `STAY UNLOCKED` | `Accessory` live: `LOCKING IN 08 S` / "No activity", action `STAY`, the 10-segment `progress` |
| 2 | Opening the vault, syncing, or checking Health | between unlock and the first `list()`; while `sync()` runs; while `securityCheck()` runs | `OPENING YOUR VAULT`, `SYNCING` or `CHECKING`, neutral | `Accessory` neutral, as States / 04: `UNLOCKING` / "Opening your vault" |
| 3 | Nothing above | the screen | The screen's own line, as drawn: `HEALTH // 03 TO FIX` or `HEALTH // ALL CLEAR` (a button to Health) on Items and Sharing; `REFRESH EVERY 30 S` on Codes; `CHECKED 09:40` on Health; `03 RESULTS` on Search; the real version (`LOCKDOWN 1.8`) on Settings. Web vault: `SYNCED 14:31` | no strip |

A needs-you outranks all of these on a phone, because it takes the strip ([X3](#x3-needs-you)). On desktop it has its own block; the status line is never yellow. At medium width the status line's leading slot holds the back button (3.4).

**2. Finished: toasts** (`Toaster`, #19). Bottom left of the content on desktop; on a phone, the strip slot (LA4). One action at most. 6 s with an action, 4 s without. Three at most. No full stop; they name the thing.

| After | Toast | Action |
|---|---|---|
| A copy from a swipe, a menu or Quick access | "Copied the password for Steam, clears in 30 s" (label from `CopyTarget.label`, seconds from `Copied.clears_in_secs`) | none |
| Save | "Saved Steam", or "Saved Steam with a new password" when the core made the value | none |
| Move to Recently deleted | "Moved Steam to Recently deleted" | `UNDO` (`client.restore`) |
| Archive | "Archived Steam" | `UNDO` (`client.unarchive`) |
| Favorite, move to a vault, restore, merge, a finding dismissed or snoozed | today's sentences, without the full stop | `UNDO` only for dismiss and snooze (`securityRestore`) |
| A password you were typing was cleared (D315) | today's sentence, without the full stop | none |
| A gate cancelled where it helps | "Nothing was copied", "Nothing was shown" | none |

A control with its own copy (`SecretField`, `CodeDisplay`, a Field Row's `COPY`) raises no toast: it shows "Copied" for 2 s, and a secret's control then shows its own countdown and "Cleared".

**3. Waits on you:** [X3](#x3-needs-you).

**4. Broken, and the person can fix it: one critical `Banner`.** It sits at the top of the Items content column (desktop: above the list pane; phone: under the page head), and also at the top of the section it belongs to. One at a time, the first that is true. None can be dismissed; each leaves when it clears. No toast.

| # | What is true | Source | Banner (the core's words as the body) | Action | Also on |
|---|---|---|---|---|---|
| 1 | This device must sign in again | `Status.account.sign_in` (`reason`, `message`); the live notice `session_ended` | "Lockdown isn't syncing." | `SIGN IN` (opens the sign-in Form of [T4](#t4-status)) | Settings // Status |
| 2 | The server showed two histories | a sync line that holds "Split view" (D328) | the core's split-view sentence ("Your server may be showing you a different history from everyone else.") | `SEE STATUS` | Sharing, Settings // Status (no action there) |
| 3 | The last sync failed | the live notice `sync_failed`; a rejected `client.sync()` | "Couldn't sync." | `TRY AGAIN` (runs `client.sync()`) | — |
| 4 | Backups are on and the last one failed | `BackupStatus.last_error` | "The last backup didn't work." | `OPEN BACKUPS` | Settings // Backups ([T8](#t8-backups)) |

**5. News that can wait: one info `Banner`, dismissable,** at the top of All items. One at a time. Dismissed, it does not come back until the next day's notice.

| What | Source | Banner | Action |
|---|---|---|---|
| Something expires soon (once a day after unlock) | `expiry.ts` (D153) | today's sentence ("3 items expire soon") | `SHOW` (Health, at Expiring) |
| A sign-in to sign out of is due | `use-away-reminder.ts` (D237) | today's sentence | `SHOW` (opens the item) |
| A site added a passkey by itself | `use-passkey-upgrades.ts` (D312) | "github.com added a passkey to this login" | `SHOW` (opens the item) |

**An update** is none of these (cross-app §3): no status-line button, no strip, no toast. While `UpdateStatus.state === "ready"`, a mark sits on the Settings Nav Item, the Settings rail item and the phone's top-right button (#7, LA2), and About holds `RESTART TO UPDATE` ([T10](#t10-about-updates-and-developer-tools)).

**Keys and screen reader.** A status with an action is a button in the tab order after the breadcrumb. The countdown is announced once ("Locking in 10 seconds. Stay unlocked, button."), not every second. A channel-4 Banner is announced once when it arrives.

**Keeps / changes.** Keeps every source and every sentence. Changes where each shows, as 6.2 records: the idle warning (D107), the split-view toast (D328), the backup line (D274), the daily notices (D153, D237, D312) and the restart row. "Backed up 3 hours ago" and "No backup yet" stay in Settings and Health.

**Data.** As in the tables. There is no separate "offline" signal in the code today; being offline shows as Banner 3 with the core's reason (W10).

**Showing it.** `desktop-idle-toast`, `desktop-live-session-ended`, `desktop-live-split`, `desktop-backup-late`, `desktop-reminder-expiry`, `desktop-passkey-upgrade-toast`.

---

### X3 Needs-you

**Job.** Show the one thing that waits on the person, on whatever screen they are on, and take them to it.

**Entry.** By itself, when one of these is true. The list is in priority order. The first true one shows.

| # | What waits | Source | Title | Line | Solid action | Text action | Shows on |
|---|---|---|---|---|---|---|---|
| 1 | A browser asks to use a passkey | `PasskeyApproval` (`browser`, `text`, `expires_in_secs`) | `SIGN-IN REQUEST // 01:40 LEFT` | the request's `text` | `REVIEW` → [A1](#a1-requests) | `DECLINE` | every screen |
| 2 | A browser asks to pair | `PendingPairing` (`name`, `expires_in_secs`) | `PAIRING REQUEST // 01:40 LEFT` | "Chrome on Linux wants to pair." | `REVIEW` → [A1](#a1-requests) | `DECLINE` | every screen |
| 3 | A device asks to be approved (when the core sends these) | `PendingApproval` | `DEVICE REQUEST // 01:40 LEFT` | its what and who | `REVIEW` | none | every screen |
| 4 | Someone asked for emergency access to your vaults | `EmergencyView` with `mine` and `state === "requested"` (`other`, `release_at`) | `EMERGENCY ACCESS // OPENS NOV 20` | "alice@example.com asked for your vaults." | `REVIEW` → the grant ([S5](#s5-emergency-access)); on that grant's own screen, `STOP IT` | none | every screen |
| 5 | The open item is half of a conflict | `conflictPair()` ([I8](#i8-item-states)) | `CONFLICT // 2 COPIES` | "Two devices changed this item at the same time." | `KEEP THIS COPY` | `KEEP OTHER COPY` | that item only |
| 6 | Someone reset their account and waits to be let back in | `KeyResetView` (`login`, `words`) | `WAITING ON YOU` | the core's `words` (D634) | `LET THEM BACK IN` (gate) | `NOT NOW` | Sharing only |
| 7 | The recovery kit was never tested | `RemindersView.drill.kit_test_pending` | `RECOVERY KIT // NOT TESTED` | "Test your recovery kit." | `TEST IT NOW` → the drill form ([T3](#t3-recovery)) | `SKIP` → a Question whose one button is "I understand an untested kit can fail" (D251) | every screen, after unlock |
| 8 | The master password reminder is due | `RemindersView.password.due`, `every_days` | `MASTER PASSWORD // 14 DAYS` | "Type your master password once more." | `TYPE IT` → a one-field Form | `TOMORROW` | every screen, after unlock |
| 9 | The yearly drill is due | `RemindersView.drill.due` | `RECOVERY DRILL // DUE` | "Time for the recovery drill." | `RUN DRILL` | `NEXT WEEK` | every screen, after unlock |

**Rules.**

1. One per screen, and one yellow shape for one thing (cross-app §1). If a second one waits, the title ends with `// +1` (#40).
2. When a screen's own item (rows 5 and 6) loses to a higher one, it is drawn as an ordinary row with secondary buttons under a Section Header `WAITING ON YOU 01`. It never becomes a second yellow block.
3. For rows 1 to 3 the solid action never decides anything: it opens the review. `DECLINE` may act at once, and so may row 4's `STOP IT`, because taking access away never asks for the gate (D196, D221).
4. It cannot be swiped away and has no close control. It leaves when it is answered, when it expires, or when the person chooses the text action.
5. No other solid primary sits within 96 px of it in the content.

**Desktop.** The `NeedsYou` block (648 × 160 as drawn) at the top of the main content column: the top of the detail pane on a list + detail screen (as Desktop / 01); on a Page (Health, Sharing) under the page head, above anything else; on Settings, at the top of the section content. The second action is `needs-you-text`.

**Phone.** Every needs-you is the strip, the conflict included: `Accessory tone="needs-you"` in the strip slot. Meta is the title, title is the line cut to one line. The strip's action is `REVIEW` for rows 1 to 4, which opens the review where the no also sits (row 4 on its own grant's screen: `STOP IT`); `RESOLVE` for row 5 and `OPEN` for rows 6 to 9, which open a sheet with the line, the solid action as its primary and the text action as text. A tap on the strip's text or a swipe up does the same as its action (LA7). The strip also shows on full-screen forms, at the bottom edge. Scrolled, it joins the bottom row and **stays yellow** (departs from States / 02; Q6).

**Medium.** As desktop.

**States.**

- *Expired:* a request that runs out leaves by itself, and a toast says "Sign-in request ran out" (or "Pairing request ran out").
- *Arrived while locked:* it shows right after unlock.
- *Arrived while a dialog or sheet is open:* rows 1 to 3 have a time limit (two minutes, D208), so they show at the top of that layer as the compact needs-you line (LA8): the title and `REVIEW`. `REVIEW` opens the review over the dialog (3.5 allows it). The block behind the scrim is hidden while the line shows. Rows 4 to 9 wait behind the scrim and are there when the layer closes.

**Keys and screen reader.** The block is a region named by its title. It is announced once on arrival. The time left is not announced each second; it is spoken again at 30 seconds. Tab order: solid action, then text action.

**Keeps / changes.** Keeps the two polls (every 1.5 s), the answers through the gate, every word of D251, D252, D253 and D634. Changes: the pairing and passkey dialogs no longer open by themselves; they wait behind `REVIEW`, as the frames draw for the sign-in request (Q3). The reminders are no longer a dialog after unlock (Q4).

**Data.** As in the table. No "ago", no place and no account row: the requests do not carry them (app spec).

**Showing it.** `desktop-approval-passkey`, `desktop-approval-browser-pairing`, `desktop-reminder-kit-test`, `desktop-reminder-password`, `desktop-reminder-drill`, `desktop-sharing-emergency-requested`, plus a new state for a request arriving under the editor.

---

### X4 Search and Quick access

**Job.** Find an item by a few letters. From the keyboard, act on it or go anywhere by name.

**Two tools, two jobs.** *Search* is a place: results stay on screen, grouped by vault, and rows behave like list rows. *Quick access* is a keyboard dialog: type, press a key, done. Both exist today. Neither is merged into the other.

#### Search

**Entry.** Desktop: the `Search` Nav Item (3.2); `/` from anywhere; typing in the field at the top of All items, as drawn. Phone: the search button; swiping up on it does the same. Medium: the Search rail item.

**Flow.**

1. The field takes focus. Its label is "Search Personal and Family" (the vault names from `vaults`; "Search your vault" with one vault; "Search 7 vaults" with more than three).
2. Before typing: the field, the scope chips if any, and `RECENTLY USED 05`: up to five items by `last_used`, newest first (crown jewels by title only, D113). Nothing when nothing was used on this device.
3. Each key narrows the results at once (the rows are already loaded; nothing to wait for).
4. Results are grouped by vault under Section Headers with counts, as Mobile / 15 draws. With one vault there are no headers. Matched words are marked with `Highlight` (#45) in the title and the mono line; a crown jewel's in its title only.
5. A row opens the item. On a phone the rows swipe like list rows; every row has its overflow button.
6. Escape clears the field; a second Escape leaves Search for where the person was. On a phone, back or a tab leaves.

**Scope chips.** Search covers live items in every vault. Archived items stay out of it (D149). So that "search in here" is not lost, a chip row sits under the field when Search was opened from a narrower place: `EVERYWHERE` (selected) and that place (`FAMILY`, `FINANCE`, `#WORK`, or a kind view such as `CARDS`). Opened from Archived or Recently deleted, the chips are `EVERYWHERE` and `ARCHIVED` or `RECENTLY DELETED`, with the second selected. `EVERYWHERE` is kept because `ALL` is already the kind chip (cross-app §6 allows it).

**Desktop.** As Desktop / 11: the list pane holds the field, the chips if any, then results or the Empty State. Results use the letter-free grouped list. The detail pane shows the chosen result. Breadcrumb `SEARCH` (`SEARCH // FAMILY` while that chip is chosen); status `03 RESULTS`. The Search Nav Item is current.

**Phone.** As Mobile / 14 and 15. No tab is active.

**States.** *No results:* the Empty State, overline `SEARCH // 00`, "No item for netflix.", as drawn otherwise. Its action is `NEW LOGIN`, which opens the editor with the query as the website. The drawn `RESULTS // 00` and `ITEMS // SEARCH` change (6.3).

**Keeps / changes.** Keeps `searchRows()` (title, site, username, subtitle, `#tag`, folder path). Changes: the query box leaves every list but All items; the scope chips replace it (Q12).

#### Quick access

**Entry.** ⌘K or Ctrl+K inside the app (D111). The system shortcut opens its own window (D307). The toolbar button with the bolt icon goes; Settings // Quick access says the keys.

**Layout.** A `Command` dialog, form 640, the field focused, placeholder "Search your items and places".

1. **Items.** Compact rows (#21): title with `CrownJewelMark` if any, one mono line (username, site), a `Badge` `CLOSE MATCH` when `exact` is false. Matched words in `Highlight`.
2. **`GO TO`.** Places whose name matches: All items and each view, each vault, Codes, Health, Sharing and its four tabs, Settings and each Settings section; and the command Lock. Only places that exist on this surface (the web vault lists its own).
3. **Last row:** "Search everything for 'netf'", which opens Search with the query.
4. Under the list, one line of keys with `Kbd`: `↵` Open · `⌘↵` Copy password (the label follows `copy.label`) · `⌥↵` Show code · `⇧↵` Fill in the browser.

**States.** *Nothing saved:* "Nothing saved yet." *No match:* "No matches. Try fewer letters." (the GO TO rows and the last row still show). *A code shown:* `CodeDisplay layout="compact"` (#50) in the row for 30 seconds. *A crown jewel's copy:* the palette closes first, then the gate opens. *The window, locked:* the focus frame's mark, "Lockdown is locked.", `UNLOCK` (primary), `NOT NOW` (text).

**Phone.** Not offered. The swipe actions on search results and the sheets do the same jobs.

**Keys and screen reader.** As today (brief §6.1): Enter opens; Ctrl+Enter copies an exact match first; Alt+Enter shows a code; Shift+Enter fills. The list is a listbox in groups; the active row's actions are read as its description.

**Keeps / changes.** Keeps the core's index, the ranking, every key and D118's rule. Adds the GO TO group and the last row (app state, no core call).

**Data.** `ItemSummary` (`last_used` for recently used), `QuickHit.exact`, `CopyTarget`, `FillStarted`, the app's `Nav` places.

**Showing it.** `desktop-vault-search`, `desktop-vault-search-none`, `desktop-palette`, `desktop-palette-search`, `desktop-palette-crown-jewel`, `desktop-quick-window-open`, `desktop-quick-window-locked`, plus a new state for the GO TO group.

---

### X5 Confirmations, the gate and Lock

**Job.** Ask once, in plain words, before a loss or a protected action. Lock at once when asked.

#### Questions before a loss

A **Question** (#17): overline (the thing), title (the question), one line of body (what happens, and whether it can be undone), `CANCEL`, and one action that repeats the verb. Focus starts on `CANCEL`. Question 480 on desktop, a sheet on a phone.

| Action | Asks? | Why |
|---|---|---|
| Move to Recently deleted; archive; remove from favorites; take an item out of a folder; delete an extra duplicate | No. A toast with `UNDO` | The code can undo it |
| Delete for good; delete a passkey; remove a file; remove a folder; take a tag off every item; merge duplicates | Yes, destructive | Cannot be undone, or changes many items |
| Revoke a device; end a session; end all other sessions; remove a vault member; forget a person; delete a share or request link; end emergency access; unpair a browser; remove a security key | Yes, destructive. No gate: taking access away never asks for one (D196, D221) | Someone loses access |
| Keep this copy (a conflict); restore a version; replace the recovery kit; turn off backups; move the vault to a server | Yes, default action | A choice worth a second look |
| Close a form with typed text | "Discard changes?" with `DISCARD` and `KEEP EDITING`; focus on `KEEP EDITING` | Typed secrets would be lost |

#### The gate

**Entry.** By itself, when the core answers `approval_needed`.

**Layout.** Unicron's `CrownJewelGate`, as a question 480 dialog or a sheet. Overline `CONFIRM IT'S YOU`. Title: the reason ("To show Seed phrase"). A `SecretField` in edit mode labeled "Master password". Primary `CONFIRM`. Text `CANCEL`. Where the core names the `window` route (no account and no platform check), the body is one sentence that says plainly nothing is being checked, and the yes is the action's own verb (`SHOW`, `COPY`, `EXPORT`), with `CANCEL`.

**States.** *Wrong password:* the field's error, "That isn't the master password. 2 tries left." *Third wrong try:* the vault locks; the lock screen says "The password was wrong three times, so the vault locked." *Cancelled:* nothing happens; a toast says "Nothing was copied" or "Nothing was shown" where one helps. *Touch ID or Windows Hello:* the OS draws it; Lockdown draws nothing.

#### Name prompts

A Form with one Text Field (new vault, rename, new folder, rename tag). Title and hint as today. Primary: `CREATE VAULT`, `RENAME`, `CREATE FOLDER`.

#### Lock

**Entry.** Desktop: the `locked` icon button beside Settings. Phone: a `locked` Float Button in the Settings top bar. Quick access: the Lock command. The quick-access window and the palette close when it happens.

**Behavior.** No question, no animation. Content disappears first, then the lock screen draws ([F1](#f1-unlock-states-and-errors)). Every open layer closes.

**Keys and screen reader.** The gate's field is focused. Escape cancels and never confirms. Lock is a button named "Lock".

**Keeps / changes.** Keeps `GateProvider`, the three tries, every confirm's words. Changes: `LabelledActions` and `dialog-actions.css` go once the new Dialog keeps its labels at every width (review R1). Trash and archive stop asking and gain `UNDO` (Q14).

**Showing it.** `desktop-item-wallet-gate`, `desktop-item-trash-confirm`, `desktop-item-purge-confirm`, `desktop-devices-revoke`, `desktop-nav-new-vault`.

---

### X6 Sizes, long content and keys

**Job.** Keep every screen usable at any width, with any amount of content, from the keyboard.

**Long content.**

| Thing | Rule |
|---|---|
| A title in a row | One line, cut at the end |
| A site or an address in a mono line | One line, cut in the middle (`TruncatedText`, #20), the full value in a tooltip |
| A title in the detail | A kind drawn with card art (Card) uses `type-title`, as Mobile / 04. Every other kind: on desktop `type-display`, two lines, then cut at the end; on a phone `type-display-compact` on one line, and `type-title` up to two lines when it will not fit one |
| A value in a Field Row | Never wraps inside a word. A value longer than its column cuts in the middle; `COPY` takes all of it |
| A note | Wraps in a 648 px reading column; the pane scrolls |
| A list over 200 rows | Draw only the rows in view. Letter headers stay sticky |
| More than three of something on an item (websites, passkeys, files) | Show three, then a text action `SHOW ALL 12` |
| More than 12 chips | The row scrolls (#25) |

**Zero and many.** Every list brief names its Empty State. Counts follow 4.0 Data (`1,204`; `99+` on an icon).

**Keyboard map** (desktop; all exist today unless marked new). `?` opens this as a list, in Vale X7's form: an `AdaptiveDialog`, form 640, overline `KEYS`, title "Keyboard shortcuts", Field Rows with the key as a `Kbd` in the label, no primary.

| Keys | Does |
|---|---|
| ⌘K / Ctrl+K | Quick access: items, places, Lock |
| ⌘⇧Space / Ctrl+Shift+Space | The quick-access window |
| ⌘⇧L / Ctrl+Shift+L | Fill in the browser (the extension's command) |
| `/` (new) | Search |
| ⌘, / Ctrl+, (new) | Settings |
| ⌘\ / Ctrl+\ (new) | Collapse or show the sidebar |
| `?` (new) | This list |
| Up, Down in a list; Enter | Move; open |
| The Menu key or Shift+F10 on a row (new) | That row's menu |
| Escape | Close the top layer; in Search, clear the field, then leave |

**Folds and short screens.** Lockdown inherits the shell's short-screen chrome and fold split (#10, #11; cross-app §14). On a phone held sideways (844 × 390): the tab bar stands at the side (`TabBar orientation="vertical"`), the bottom row becomes a trailing column, and so does the detail bottom row (#2). On a fold, list and detail split at the hinge. When the keyboard is open on a phone, the bottom row hides and the form's primary stays in the top bar, which is why forms put it there.

**Keeps / changes.** No behavior is removed. The new keys need no decision.

---

### V1 Item lists beyond All items

**Job.** Show any slice of the vault as the same calm list, with enough on each row to pick the right one.

**Entry.** Any view or scope from [X1](#x1-places-the-sidebar-and-the-page-head-switcher).

**Desktop.** List + detail.

- **All items, sorted by title:** as Desktop / 01. The search field (typing opens Search, [X4](#x4-search-and-quick-access)), then letter headers (#26), then rows.
- **A kind, Favorites, Archived, Recently deleted:** as Desktop / 03. A Section Header with the view's name and count, then rows. No search field. The header's action slot holds `SORT`.
- **A vault, folder or tag:** a Section Header with the scope's name and count, then the chip row of X1 (the kinds present in this scope), then rows.

**Phone.** As Mobile / 01 for every view and scope.

**The row** (`ListRow layout="inline"`, 92 px, `metaStyle="plain"`, #21).

| Part | Shows | Data |
|---|---|---|
| Title | The item's title as written. After it (`marks`): `CrownJewelMark` when `crown_jewel`; a 16 px filled star when `favourite` | `title` |
| Mono line | A login: `site`. A note: `edited NOV 08`. Others: `subtitle` (the template's plain field: a network's name, a card's holder, a server's address). A crown jewel: nothing (D113) | `site`, `subtitle`, `edited_at` |
| Right-hand words | In All items, Favorites and scopes: the methods of a login (`PASSKEY + CODE`, `LOGIN`, `LOGIN + CODE`) or the kind's name (`CARD`, `WI-FI`, `SSH KEY`). In a kind view with more than one vault: the vault's name, as Desktop / 03 draws | `methods`, `kind`, `vault_id` |
| A state word after `//` | `// CONFLICT`, `// ARCHIVED`, `// DELETED`, `// SHARED` (`access` is set). On desktop, when the security report is loaded and names the item: `// WEAK`, `// REUSED`, `// BREACHED` | `conflict_copy`, `state`, `access`, `Finding.item_id` |
| Overflow button | ⋯, named "More for Steam". Shown on hover and focus with a pointer, always on touch (cross-app §10). Opens the row menu below | — |

No kind icon and no copy button are drawn on the row, as the frames show. Copying from the list is the swipe on a phone, ⌘K on desktop, and `COPY` in the detail. The right click, the Menu key and Shift+F10 open the same menu as the overflow button.

**Sort and group** (D93 kept as options).

- Desktop: an icon button `settings--adjust` in the search field's trailing slot, or `SORT` in the Section Header. Phone: an icon button on the page head's title line. Both open a Menu named "Sort and group".
- Sort: `A to Z` (default) · `Recently changed` · `Recently used`. Group: `By letter` (default on desktop with A to Z; on a phone the default is `None`, as drawn) · `By type` · `None`. `By letter` is offered only with A to Z.
- The choice is kept per device, for all lists.

**Swipes (phone)**, as States / 01, and what each row offers.

| Row | Left swipe, outermost last | Right swipe |
|---|---|---|
| A live item | `MORE`, `CODE` (only if `codes > 0`), then the quick copy named by `copy.label` (`PASSWORD`, `CARD NUMBER`, `WI-FI PASSWORD`); a full swipe runs it | `FAVORITE`, or `UNFAVORITE` |
| A live item with nothing to copy (`copy` is null) | `MORE` only. No full swipe | `FAVORITE` |
| A crown jewel, or an "Ask each time" item | The same actions. The swipe only asks: the gate opens before any value moves | `FAVORITE` |
| An archived item | `MORE`, then `UNARCHIVE` (full swipe runs it) | none |
| An item in Recently deleted | `MORE`, then `RESTORE` (full swipe runs it) | none |
| A fill-only shared item | none | none |

**The row menu** (the overflow button, `MORE`, right click): Add to favorites, Folder and tags…, Move to vault, Archive, Share…, History, Move to Recently deleted. In Recently deleted: Restore, Delete for good. It lists only what the person's `access` allows.

**Pull to refresh** (phone): syncs; "Check again" in the page head is the plain path (3.3).

**States.**

| State | What shows |
|---|---|
| Loading | Skeleton rows, as States / 04 |
| A reload failed over rows that loaded before | The rows stay. Above them a critical `Banner`: "Couldn't load your items." with the core's sentence and `TRY AGAIN` (today's `rowsError`, kept with the rows) |
| Nothing could load | `EmptyState tone="critical"` with the core's sentence and `TRY AGAIN` |
| Empty | The view's Empty State (5.2). In a scope: "Nothing here." |
| A shared vault with changes that did not verify | A compact info `Banner` above the rows with `VaultView.unverified` as written. Nothing to press (D573) |
| Recently deleted | A caption under the header. In one vault: "Kept for {trash_days} days, then deleted for good." from that vault. In All vaults: "Each vault keeps deleted items for its own time." Rows offer no copy |

**Keys and screen reader.** The list is one `role="list"`; each letter or type group is a named region ("S, 4 items"). A row's name is its title, then its right-hand words. The overflow button is in the tab order after its row.

**Keeps / changes.** Keeps `buildList`, `sortRows`, `rowsIn`, `inScope`, the row menu's calls and its visible menu button (now on hover and focus, always on touch). Changes: `groupRows` gains a letter grouping; the kind glyph, method glyphs and copy button leave the row; the group toggle merges into the sort menu. Grouping by letter as the desktop default supersedes part of D93 (app spec question 8).

**Data.** `ItemSummary`; `VaultView` (`name`, `trash_days`, `unverified`); `SecurityReport.findings` (desktop only).

**Showing it.** `desktop-vault-filled`, `-loading`, `-error`, `-empty`, `-sort-menu`, `-ungrouped`, `-row-menu`, `desktop-view-favourites`, `-wifi`, `-contacts`, `-archived`, `-deleted`, `-deleted-empty`, plus a new state for a failed reload over loaded rows.

---

### V2 Vaults, folders and tags

**Job.** Choose where the list looks, and keep vaults, folders and tags in order, at every width.

**Entry.** Desktop: the `VAULTS` group. Phone and medium: the page head.

**Phone: the Switch vault sheet**, as Mobile / 12, extended. Medium shows the same rows in a popover.

| Order | Part | Content |
|---|---|---|
| 1 | Sheet Header | Overline `VAULTS // 02`, title "Switch vault", close |
| 2 | Nav Items | **All vaults** (count of all live items) first, then each vault with its count; the current one marked. A vault with folders has a chevron: tapping the chevron opens its folders under it, at `level` 1; tapping the name picks the vault |
| 3 | Nav Item | **Tags**, with a chevron; opens the tag tree in place |
| 4 | Nav Item | New vault (`add`), as drawn. It ends the vault list (cross-app §7) |
| 5 | Section Header + List Rows | `SHARED WITH 03`, as drawn: one row per shared vault (`3 members // you own it`, `OWNER`). A row opens that vault's members ([S3](#s3-a-vaults-members-households-and-shared-items)) |
| 6 | Nav Item | **Sharing** (`share`), with a needs-you mark when something waits. Opens [S1](#s1-sharing-home) |

Each vault, folder and tag row carries its ⋯ (#8 trailing `action`), always shown on touch. It opens that row's menu as a Menu-layout sheet over the switch sheet (a popover's menu at medium width). The sheet opens at its content height and grows to full height when a tree opens.

**Desktop.** The same rows in the sidebar ([X1](#x1-places-the-sidebar-and-the-page-head-switcher)). Each vault, folder and tag row has its ⋯, shown on hover and focus with a pointer, always on touch. A `+` beside the `VAULTS` label starts a new vault.

**Menus** (Menu layout).

| On | Rows |
|---|---|
| A vault you can manage | New folder · Rename · Keep deleted items for… (7, 14, 30, 60, 90 days, a year; the current one checked) · Share… (opens its members) |
| A vault shared with you | Who has it (opens its members, read only) |
| A folder | New folder inside · Rename · Move to the top · Remove folder |
| A tag | Rename · Take off every item |

Each opens the name prompt or the Question of [X5](#x5-confirmations-the-gate-and-lock), with today's words.

**States.** *One vault:* the sheet shows All vaults and that vault; `SHARED WITH` is left out. *No folders, no tags:* no chevrons, no Tags row. *A vault that could not be created or renamed:* the core's sentence under the field; the prompt stays open. *A vault on this computer only:* Sharing opens its one-sentence Empty State.

**Keys and screen reader.** The sheet's rows are a tree (`role="tree"`), with the same arrow keys as the sidebar. The ⋯ has the name "Family options".

**Keeps / changes.** Keeps every call in `organization-nav.tsx` and the name prompts. Changes: folders and tags start closed (R11); All vaults is a row; Sharing has a row here; the menus that today show only from 768 px are reachable at every width.

**Data.** `VaultView` (`name`, `items`, `primary`, `trash_days`, `folders`, `sharing`), tags from rows.

**Showing it.** `desktop-nav-vault-menu`, `desktop-nav-new-vault`, `desktop-nav-tag`, `desktop-scope-vault-family`, plus new states for the sheet with folders open and a vault's menu over the sheet.

---

### V3 Possible duplicates

**Job.** Clean up after an import: merge logins that are the same, and move extra copies to Recently deleted.

**Entry.** Health → the `DUPLICATES` row under Protections ([H1](#h1-health-lists-and-states)), on desktop and in the web vault (the web client has `duplicates` and `mergeDuplicates`). After an import, the import's last step offers `FIND DUPLICATES` ([T7](#t7-import-and-export)). It leaves the list toolbar.

**Desktop.** List + detail under Health. Breadcrumb `TOOLS // HEALTH // DUPLICATES`.

- **List pane:** title "Duplicates"; Section Header `POSSIBLE DUPLICATES 04`. One row per group: title "github.com // kestrel04" (the group's `words`), mono line "3 items", right-hand word `SAME LOGIN`, `SAME PASSWORD` or `SAME CODE` (`reason`).
- **Detail pane, a group that can merge** (`mergeable`): overline `DUPLICATES // SAME LOGIN`, title the group's words. A `RadioGroup` "Keep which?" (#23) of `ListRow`s with a leading radio: the item's title, its vault (when more than one), "changed 2026.11.02", and a trailing `OPEN`. The most recently changed is chosen first. A caption: "Websites, codes, passkeys, notes and tags from the others join it. The others go to Recently deleted." Then one `MERGE` button (secondary), which opens the Question with today's words; a crown jewel asks first (gate, D152).
- **Detail pane, a group that cannot merge:** the same rows without radios, each with `OPEN` and, on every copy but the first, `DELETE` (text). Delete moves that copy to Recently deleted with a toast and `UNDO`. No `MERGE` button.

**Phone.** The list is a pushed screen from Health, titled "Duplicates"; a group pushes its detail. `MERGE` sits in the detail bottom row's end.

**States.** *Looking:* skeleton rows and the status `LOOKING FOR DUPLICATES`. *None:* Empty State, "No duplicates." *After a merge:* the group leaves the list; toast "Merged into github.com" with no `UNDO` (a merge cannot be undone; the others can be restored from Recently deleted). *A merge that failed:* one critical line beside `MERGE`.

**Keeps / changes.** Keeps `client.duplicates()`, merge and trash. Changes a dialog into list + detail, its home (Health, on desktop and web), and per-row merge actions into one "Keep which?" choice (cross-app §10).

**Data.** `DuplicateGroup` (`reason`, `words`, `ids`, `mergeable`), `ItemSummary`.

**Showing it.** `desktop-vault-duplicates`, plus `web-security-duplicates`.

---

### I1 The detail frame

**Job.** Read and use one item. The values you came for are first. Everything about the item itself waits behind one disclosure. Answers R8 and the phone half of R15.

**Entry.** A row; a search result; Enter in Quick access; `OPEN ITEM` on a finding; a row in Health's lists; `SHOW` on a Banner.

**Reading order, every kind, every width.**

| # | Part | Component | Content and data |
|---|---|---|---|
| 1 | Overline | `type-overline` | The kind, then what tells this one apart: a login's methods (`LOGIN // PASSKEY + CODE`), a variant (`IDENTITY // PASSPORT`), a brand (`CARD // VISA`). Then state words: `// SHARED WITH YOU`, `// ARCHIVED`, `// RECENTLY DELETED`, `// CONFLICT COPY` |
| 2 | Title | the role [X6](#x6-sizes-long-content-and-keys) names | The `title` field. After it: `CrownJewelMark` when `crown_jewel`; `RiskTierBadge` when `tier` is set |
| 3 | Mono line | `type-meta` | The first website's host, then `// edited 2026.11.08`. The frames say "added"; the item carries only `edited_at` (wish W3) |
| 4 | One notice | `NeedsYou` (desktop) or `Banner` | See [I8](#i8-item-states). At most one of each |
| 5 | **Use it** | Field Rows, `SecretField`, `CodeDisplay` | The kind's fields ([I2](#i2-layouts-for-every-kind)), its websites, passkeys and codes ([I3](#i3-websites-passkeys-and-codes-on-an-item)), its note, its files ([I5](#i5-files)) |
| 6 | **Details** | `SectionHeader collapsible` | Where it is, who can get its values, and the rest ([I4](#i4-the-details-zone)). Closed by default |

**Desktop.** The detail pane. Actions sit at the right end of the overline's line, all quiet: a star toggle (icon button, pressed when it is a favorite; the name says "Add to favorites" or "Remove from favorites"), `EDIT` (text button with the `edit` icon), and `⋯`. The frames do not draw these; the line has the room.

**Phone.** Top bar as Mobile / 02: back, `edit`, `⋯`. The bottom row follows what the item can give (#2, #49):

| The item's quick copy (`ItemSummary.copy`) | Start | End (primary) |
|---|---|---|
| A secret (password, card number, Wi-Fi password, key) | `view`: shows that field the way `settings.reveal` says: hold, or tap with a 30 s hide; on a crown jewel a gated 20 s tap (D97, D106). Its name says which ("Hold to show password", "Show password") | `copy`: copies it |
| A code | none | `copy` |
| None (a passkey-only login, a note with nothing secret) | no bottom row. The fingerprint button Mobile / 03 draws is left out until its job is decided, as the app spec says (Q17) | |
| An item in Recently deleted | none | `undo`: Restore |

**The `⋯` menu** (Menu layout). Only rows that apply and that the person's `access` allows:

Share… · Add to favorites · Folder and tags… · Move to vault · Archive · History · Signing in on a TV? (logins) · Keep as a crown jewel, or Stop keeping it as a crown jewel · Move to Recently deleted (critical text, last). In Recently deleted: Restore · Delete for good (critical text, last).

**Medium.** The detail is pushed; the back button is in the status line. Actions as desktop.

**States.**

| State | What shows |
|---|---|
| Loading | Skeleton: an overline bar, a title bar, four field rows |
| Could not open | `EmptyState tone="critical"`: "Couldn't open this item.", the core's sentence, the item's id in mono, `TRY AGAIN` |
| Nothing chosen (desktop) | The 4.0 Empty State: overline `ITEMS`, "Nothing open.", "Pick an item to see it here." |
| No fields yet | Under the title: "Nothing filled in yet." with the text action `EDIT` |
| View-only share | No `EDIT`, no delete; the menu holds only what `view` allows |

**Keys and screen reader.** The title is the `h1` on a phone and an `h2` on desktop (the list pane's head is the `h1`). The Use zone is a list of rows; each row's name is its label, then its value or "hidden".

**Keeps / changes.** Keeps `client.show`, the template lookup, the access rules, every panel's logic. Changes: the header buttons (Guest card, Share, Edit, Trash) become the cluster and the menu; the panels fall into two zones; "version 7" leaves the header for Details; `Block` becomes Section Header.

**Data.** `ItemDetail`, `TemplateView`, `ItemSummary.copy`, `ItemSummary.favourite`, `Settings.reveal`.

**Showing it.** `desktop-item-login-full`, `-loading`, `-error`, `-stress`, `-more-menu`, `-shared-view`, at 390 and 1440.

---

### I2 Layouts for every kind

**Job.** Draw any of the 17 kinds, their 14 variants and a person's own templates by one rule, so a new template needs no new design.

**The rule.** The Use zone draws the template's fields in the template's order (`TemplateView.fields`).

1. Fields that share a `section` sit under one Section Header with that name. The first section has no header: the overline already says what it is.
2. A field with no value is not drawn.
3. The control decides the row:

| Template control | Row |
|---|---|
| `text`, `email`, `phone`, `number`, `select` | Field Row: label, value, `COPY` |
| `url` | Field Row with two text actions, `OPEN` and `COPY` |
| `date`, `month` | Field Row, value as `2029.08.14` or `08/29`. An `expires_at` within its reminder lead adds a warning `Badge`: `EXPIRES IN 6 DAYS`, `EXPIRED` |
| `boolean` | Field Row, value "Yes" or "No" |
| `multiline` | A note block: label, then the text in `type-body`. A Note's `body` renders Markdown with `Prose` (#41) |
| `secret`, `secret-multiline` | `SecretField` in the Field Row look. `grouped` shows fours. Multiline keeps its line breaks, masked until shown. Its trailing ⋯ (LA5) holds Show large type |
| `totp` | `CodeDisplay layout="field"` |
| `passkey` | The passkey row of [I3](#i3-websites-passkeys-and-codes-on-an-item) |
| `linked` | The linked row of [I3](#i3-websites-passkeys-and-codes-on-an-item) |

4. Fields the item holds outside its template come last under `OTHER FIELDS` (an import's extras) or `YOUR FIELDS` (added by hand).
5. A crown jewel's whole Use zone sits in `CrownJewelSurface`.

**What each kind adds to the rule.**

| Template | Overline | Sections, in order | Its own parts |
|---|---|---|---|
| Login | `LOGIN // PASSKEY + CODE` | Sign-in (Username, Password, passkeys, codes, Sign-in method, Signed in with), Websites | Drawn. "No password; this login uses other methods." as a caption when it has none |
| Passkey | `PASSKEY // NO PASSWORD` | Passkey (Website, User name, Display name) | View only. Adds the facts of [I3](#i3-websites-passkeys-and-codes-on-an-item). Caption: "A passkey is made by a site and used from the browser." |
| One-time code | `CODE // STEAM`, `CODE // 6 DIGITS`, `CODE // COUNTER` | One-time code | The code full width; a text action `SHOW LARGE TYPE` |
| Wi-Fi network | `WI-FI // WPA2` (`wifi.security`) | Network (Network name, Password, Security, Hidden network, Enterprise identity) | A secondary button `GUEST CARD` under the fields ([I9](#i9-large-type-and-the-wi-fi-guest-card)); `SHOW LARGE TYPE` on the password |
| Router | `WI-FI // ROUTER` | Network, Router (Admin page, Admin username, Admin password, Model) | As Wi-Fi |
| SSH key, PGP key | `SSH KEY // ED25519` (`ssh.key_type`) | Private (Private key, Passphrase), Public (Public key, Fingerprint, Key type; PGP adds User ID, Algorithm, Expires), Use (Allowed hosts) | The public key is a `CodeBlock` (#42) with copy. Caption: "Never filled into a page." |
| API key | `API KEY // BEARER TOKEN` (`api.type`) | Credential (Key or token, Secret, Type), then Host name, Scopes, Expires, Rotation note | — |
| Payment card | `CARD // VISA` | Card (Card number, Name on card, Expires, Security code, PIN) | Drawn, with the card art on a `Tile` (#33). Caption: "Filling a card into a page always takes a second press." |
| Bank account | `BANK ACCOUNT // {bank.name}` | Account (Bank, Account holder, Account number, Routing or sort code), International (IBAN, SWIFT or BIC), then Branch, PIN | — |
| Note | `SECURE NOTE // EDITED NOV 08` | Note | Drawn. An empty note: "An empty note." with `EDIT` |
| Crypto wallet | `CRYPTO WALLET // CROWN JEWEL` | Wallet (Recovery phrase, Wallet password), then Wallet app, Network, Address | Always a crown jewel |
| Server | `SERVER // {server.host}` | Server (Address, Port), Sign-in (Username, Password), Admin console | — |
| Email account | `SERVER // EMAIL ACCOUNT` | Account (Email address, Password, Provider), Servers (Incoming server and port, Outgoing server and port, Connection security) | — |
| Database | `DATABASE // POSTGRESQL` (`db.type`) | Database (Database type, Server, Port, Database name), Sign-in, Connection options | — |
| Software license | `SOFTWARE LICENSE // {licence.publisher}` | License (License key, Licensed to, Registered email), then Version, Publisher, Download page, Purchased, Expires | — |
| Membership | `MEMBERSHIP // {member.organization}` | Membership (Organization, Member name, Member number, PIN), then Member since, Expires, Website | — |
| Identity | `IDENTITY` | Name, Contact, Address | — |
| Address, Business, Vehicle | `IDENTITY // ADDRESS` and so on | As their templates: Address and Contact; Business, Contact and Address; Vehicle, Registration and Insurance | — |
| Passport, Driver's license, National ID | `IDENTITY // PASSPORT` | The document's section, then Holder | The number is a `SecretField` |
| Contact | `CONTACT` | Name, Contact, Address | Caption: "Never used to fill a form." (D241) |
| Document | `DOCUMENT // {doc.type}` | Document type, Number, Issued by, Issued, Expires | Files come right after the fields ([I5](#i5-files)) |
| Medical record, Insurance policy, Outdoor license | `DOCUMENT // INSURANCE POLICY` | As their templates (Record, Health, In an emergency; Policy, Claims; License) | — |
| Recovery codes | `DOCUMENT // RECOVERY CODES // CROWN JEWEL` | Recovery (For, Recovery codes, Made) | Always a crown jewel |
| Custom item | `CUSTOM` | Notes, then Your fields | — |
| One of your own templates | The template's name in caps | Its fields in its order | — |

**Phone, medium, desktop.** The same rows. Field Rows are `stacked` on a phone and in any pane under 480 px.

**States.** A kind this build does not know falls back to the plain field list under `OTHER FIELDS` (kept from today).

**Keeps / changes.** Keeps `layoutFor`'s template-driven drawing. Changes: one rule in place of per-kind blocks; headings in one style (R8); the algorithm of a passkey moves into its details.

**Data.** `ItemDetail.fields` (`field_id`, `label`, `kind`, `hidden`, `value`, `mask`), `TemplateView.fields` (`control`, `section`, `grouped`, `secret`), `template`.

**Showing it.** One state per kind exists: `desktop-item-code-steam`, `-code-hotp`, `-card`, `-bank`, `-wifi`, `-router`, `-note`, `-identity`, `-passport`, `-contact`, `-insurance`, `-recovery-codes`, `-ssh`, `-pgp`, `-api`, `-wallet`, `-server`, `-database`, `-licence`, `-membership`, `-custom`, `-passkey`.

---

### I3 Websites, passkeys and codes on an item

**Job.** Show every way into one account as rows of the same weight, with the facts that help and none that do not.

**Websites.** One Field Row per `url.N` field.

- Label `WEBSITE`. Value: the address in mono, cut in the middle. Two text actions (#22): `OPEN` (the shell opens it; the webview navigates nowhere) and `COPY`.
- Description, only when the rule is not the default: the match rule in the brief's words ("Anywhere on this site", "This site and its sister sites", "Pages starting with this address", "Never offer here").
- More than three: three rows, then `SHOW ALL 12`.

**Passkeys.** One Field Row per passkey, as the frames draw the first.

- Label `PASSKEY`. Value: `{provider} // {created}` ("Lockdown // 2026.10.02"). Description: `user_name`.
- A `Badge` after the value when it applies: `HIDDEN BY THE SITE` (with a text action `UNDO`), or `ADDED BY THE SITE` until the item has been opened once.
- Action `DETAILS` opens a review 560 dialog (a sheet on a phone): overline `PASSKEY`, title the site (`rp_id`). Field Rows: User name · Display name · Made by (`provider`) · Syncs ("With your vault" when `backed_up`, otherwise "This device only") · Made · Last used ("on this computer", `last_used`) · Algorithm (`algorithm`). One text action, critical: `DELETE PASSKEY`.
- Delete opens a Question over the dialog (3.5). When `only_sign_in` is true the body is today's warning ("This is the only way into "Tailscale" that Lockdown holds…") and the button is `DELETE ANYWAY`. (gate)
- "Synced to 3 devices // Show" from the frame is not built: the core has no device list for a passkey (W9).

**Codes.** One `CodeDisplay layout="field"` per code, as Desktop / 01 draws: label (the issuer, or `ONE-TIME CODE`), the code, the seconds, the 30-segment rule. Its trailing ⋯ (LA5) holds Show large type.

| Case | What shows |
|---|---|
| Counter code (`variant === "hotp"`) | No rule and no seconds. `COUNTER 14`, and the text action `NEXT CODE`. A crown jewel's asks first (gate) |
| Steam | Five characters |
| A warning from the core (`issuer-equals-login`) | The component's own notice under the code |
| The code is not worked out yet | A skeleton bar where the code goes; then the core's sentence if it fails |
| A fill-only share | "One-time code: filled in the browser only." No code |

Clicking the code copies it; the component says "Cleared" only on a real clear (D119).

**A field linked to another item** (D235). A Field Row: label; value "Password from Router admin" with a `link` icon. If the target is a secret, the row is a `SecretField` that reveals and copies through this item (the core asks what the other item asks). If it is a code: `COPY CODE`. If plain: `OPEN ITEM`. If the target is gone: value "Points at an item or field that is gone.", `Badge` `BROKEN`.

**Phone, medium.** The same rows, stacked.

**Keeps / changes.** Keeps `PasskeysBlock`'s calls, `ItemCodeDisplay`, `LinkedField`. Changes: passkey cards become rows with a details dialog; "ES256" leaves the row (R8).

**Data.** `FieldView.match_rule`, `PasskeyView`, `CodeView`, `LinkView`.

**Showing it.** `desktop-item-login-many-sites`, `-login-passkey-only`, `-passkey-delete`, `-passkey-upgraded`, `-code-hotp`, `-code-issuer-warning`.

---

### I4 The details zone

**Job.** Hold what is true about the item itself, one row each, each changed in one small step. Answers R8 and R9.

**Entry.** The `DETAILS` header at the foot of every item. Closed by default; the app remembers on this device whether the person keeps it open. While closed it shows one line: `PERSONAL // FINANCE // FILL FREELY`.

**Rows.** Field Rows. A row shows only when it applies and the person may change the item.

| Label | Value | Action, and what it opens | Data |
|---|---|---|---|
| `VAULT` | Personal | `MOVE`: a Menu of vaults. A move seals the item again and gives it a new id; the detail follows it. (gate for a crown jewel) | `vault_id` |
| `FOLDER` | Finance, or "None" | `CHANGE`: the Form below | `organization.folder` |
| `TAGS` | Chips (`#work`, `#clients`), or "None" | `CHANGE`: the same Form | `organization.tags` |
| `WHO CAN GET ITS VALUES` | "Fill freely", "Ask each time" or "Keep to the app". Description: the core's `reason` when it is the default | `CHANGE`: a picker (a popover with a `PopoverHeader`; a sheet on a phone) of three `RadioRow`s with the tier's words. Asking less asks first (gate) | `ExposureView` |
| `FILLING ON THIS SITE` (logins) | "Lockdown decides", "Never fills here", or "2 fields fixed" | `CHANGE`: the Form below | `FillFix` |
| `SIGNED IN ELSEWHERE` (logins) | "Nowhere", or "Hotel room TV // reminds NOV 20" with a `Badge` `DUE` when `due` | `ADD`: the Form below. Each entry has `SIGNED OUT` | `AwayView` |
| `SHARED WITH` | "alice@example.com // view" | `STOP`: a Question ([I7](#i7-share-an-item)) | `SentShareView` |
| `CROWN JEWEL` | "Yes", "No", or "Always" (`crown_jewel_fixed`) | `CHANGE`: a Question with today's words. Stopping asks for the master password | `crown_jewel` |
| `VERSION` | `7 // edited 2026.11.08 14:02` | `HISTORY` ([I6](#i6-history)) | `version`, `edited_at` |

For a crown jewel, two Toggle Rows follow: "Include in emergency access" and "Include in exports and backups", each with its existing sentence. Turning one on asks first (gate). For a card: a read-only row `ASK BEFORE THE SECURITY CODE` with "Yes" or "No".

**The three small Forms.**

- **Folder and tags.** Folder (a Select of this vault's folders as a tree; "No folder"). Tags (the chip field, #24; known tags offered as you type; hint "A slash nests one tag under another: work/clients"). Toggle Row "Favorite". Primary `SAVE`.
- **Filling on {host}.** Toggle Row "Never fill on this site". Section Header `FIELDS FIXED 02`: one row per fix ("The field "login_id" is the user name", `REMOVE`). Then Text Field "Field name on the page", a Select for what it is, and `ADD FIX`. Caption: "The browser extension's popup can set these too." Primary `DONE`.
- **Signing in on a TV?** Text Field "Where" (placeholder "Hotel room TV"). Select "Remind me" (the code's choices). Primary `REMIND ME`.

**Phone.** The same rows, stacked. Menus and Forms follow 3.5.

**States.** *Web vault:* the export and backup switch is not drawn. *A share you cannot edit:* the zone shows `VAULT`, `VERSION` and `FROM` (who shared it) and nothing to press.

**Keeps / changes.** Keeps `PlacePanel`, `ItemProtection`, `FillFixPanel`, `AwayBlock`, `ExportOptIn`, `OrganizePrompt` and their calls. Changes: six stacked panels become one list of rows; the fill fix moves into a Form (R9).

**Data.** As in the table.

**Showing it.** `desktop-vault-organize`, `desktop-item-jewel-on`, `desktop-item-away-dialog`, `desktop-item-login-away`, `desktop-item-fill-only`.

---

### I5 Files

**Job.** Keep a scan, a receipt or a key file with the item, and get it back out.

**Entry.** In the Use zone, after the fields. For a Document it comes right after the first section.

**Layout.** Section Header `FILES 02` with the action `ATTACH`. Then one `FileChip` per file (#30): a type tag from `mime` (`PDF`), the `name`, the size. Pressing a chip saves it where the person chooses (the OS dialog). Its trailing control removes it, after a Question ("The item saves a new version without it. Earlier versions in its history still hold the file."). Under the chips, a caption when the account has a server: "1.2 GB of 5 GB used for files on your server." (`StorageView.used_words`, `quota_words`).

**States.** *None, and you can edit:* the header with `ATTACH` and the caption "No files." *None, view only:* no section. *Attaching or saving:* the chip is `busy`. *A crown jewel's file:* saving asks first (gate). *Web vault:* the section is not drawn.

**Keeps / changes.** Keeps `FilesPanel`'s two paths (the desktop reads from disk in chunks; the web reads in the page). Changes rows into chips.

**Data.** `AttachmentView` (`name`, `mime`, `size`), `StorageView`.

**Showing it.** `desktop-item-file-remove`, `desktop-item-insurance`.

---

### I6 History

**Job.** See what changed and when, and get an older version back without losing the current one.

**Entry.** Details → `HISTORY`; the `⋯` menu → History.

**Layout.** A dialog, form 640; a pushed screen on a phone. Header: overline `HISTORY // STEAM`, title "7 versions". Caption: "Every save is a version. Going back saves the old one again as the newest."

One row per version, newest first: `VERSION 7` with a `Badge` `CURRENT`; mono line `2026.11.08 14:02 // MacBook` (`edited_at`, `edited_by`); a line "Changed: Password, Website" (labels only, never a value). Text actions `SHOW` and `RESTORE`. A version whose keys are gone shows the `Badge` `DELETED FOR GOOD` and no actions.

`SHOW` opens that version under its row as Field Rows with every hidden value masked, and the caption "Hidden values stay hidden here; restore the version to use them." `RESTORE` opens a Question over the dialog (3.5; default action); a crown jewel's asks first (gate). Then a toast: "Version 4 of Steam is back as version 8".

**States.** *One version:* the list and no `RESTORE`. *Loading:* three skeleton rows.

**Keeps / changes.** Keeps `client.history`, show and restore. Changes the look only.

**Data.** `VersionView` (`n`, `edited_at`, `edited_by`, `changed`, `readable`, `current`).

**Showing it.** `desktop-item-history`.

---

### I7 Share an item

**Job.** Give one person one item, or hand anyone a link to a copy, and be able to stop.

**Entry.** The `⋯` menu → Share…, which offers two rows: "With someone…" and "As a link…". Only on the person's own items, never on a crown jewel, never in the web vault.

**With someone.** A Form, title "Share Steam".

- Select "With": the people pinned on this device (`ContactView.login`); one not yet compared reads "bob@example.com // not compared".
- Two `RadioRow`s under "They can": **View** ("See, copy and fill") and **Fill only** ("Lockdown fills it in the browser. It is never shown or copied.").
- Caption: "Only this item goes, locked to their key. You can stop at any time."
- Primary `SHARE` (gate); on a phone `FloatButton extended` "Share". Then a toast: "Shared Steam with bob@example.com".
- *Nobody pinned:* an Empty State in the Form: "Look someone up first.", action `OPEN PEOPLE`.

**As a link.** A Form, title "A link to Steam".

- Select "Lasts" (1, 3, 7, 14, 30 days). Select "Opens at most" (Once, 3 times, 10 times, Until it expires). A `SecretField` in edit mode, "Password (optional)", hint "Tell it to them another way."
- Caption: "Anyone with the link can open a copy of this item as it is now."
- Primary `CREATE LINK` (gate); on a phone `FloatButton extended` "Create link".
- Then **the link, shown once**, in the same layer. The link in a read-only mono field, cut in the middle. `COPY LINK` is the layer's one primary, full width under the field. After a copy, the line "Copied. The clipboard clears in {n} seconds." (`n` from the copy's `clears_in_secs`). Caption: "Send it in a way you trust. It isn't shown again after you close this." `DONE` closes: secondary in the desktop footer; on a phone, a text button in the top bar's leading place, and no top-right primary on this step.

**Stopping.** Details → `SHARED WITH` → `STOP`. A Question: "Stop sharing with bob@example.com?", body "The item moves to a new key. What they already saw, they may have kept.", action `STOP SHARING`. No gate (D196).

**An item shared with you.** The overline ends `// SHARED WITH YOU // VIEW`. Details shows `FROM alice@example.com`. A fill-only item shows, in place of every hidden value, "Fills in the browser only; never shown or copied." and has no reveal, no copy, no large type and no bottom row (D187).

**Phone.** The Forms are full screens.

**Keeps / changes.** Keeps `shareItem`, `sendItem`, `unshareItem`, `copyLink`. Changes: the Share button becomes a menu row; stopping now asks.

**Data.** `ContactView`, `SentShareView`, `ReceivedView`, `Access`, `Copied.clears_in_secs`.

**Showing it.** `desktop-item-share-menu`, `-share-person`, `-share-link`, `-share-link-once`, `-shared-view`, `-fill-only`.

---

### I8 Item states

**Job.** Say the one thing about this item that changes what the person should do, before the fields.

**The notice slot** sits between the mono line and the Use zone. It holds at most one `Banner`, and on desktop at most one `NeedsYou`. When more than one Banner applies, the first in this table shows and the rest become one text line under it ("2 more in Health").

| State | Trigger | What shows | Action |
|---|---|---|---|
| The site looks like another | a finding of kind `lookalike` for this item (D130) | Critical `Banner`, first and loudest: the finding's `title` and `detail` | `WHAT TO DO` opens the finding ([H2](#h2-a-finding-of-every-kind)) |
| A conflict | `conflictPair()` finds the other half (D58) | Desktop: `NeedsYou` (X3 row 5): "Two devices changed this item at the same time." Under it, in mono: `The other copy: edited NOV 02`. Phone: the strip ([X3](#x3-needs-you)); nothing in the slot | `KEEP THIS COPY`, `KEEP OTHER COPY`. Each opens a Question with today's words; the loser goes to Recently deleted |
| In Recently deleted | `state === "trashed"` | Info `Banner`: "In Recently deleted. Deleted for good after {n} days." (`n` from the item's vault's `trash_days`) | `RESTORE` on desktop. On a phone the Banner has no action, because the bottom row restores. Delete for good is in the `⋯` menu, critical, last: "Delete "Steam" for good?" with `DELETE FOR GOOD` |
| Archived | `state === "archived"` | Info `Banner`: "Archived. It still syncs and exports." | `UNARCHIVE` |
| Other findings | findings whose `item_id` is this item | `Banner`, critical for `urgent`, warning otherwise: the finding's `title` | `WHAT TO DO` |
| A site added a passkey | `PasskeyView.upgrade` | Info `Banner`: "Added by github.com on 2026.11.02, after a password sign-in." Gone after the item is opened once | none |

**A crown jewel.** The Use zone sits in `CrownJewelSurface` with its mark and word. A reveal is a tap that asks first (gate) and lasts 20 seconds (D106). Lists and search show only its title. It never offers Share.

**An item in Recently deleted** keeps its fields readable behind their masks. It has no `EDIT`, no copy on its row, and no bottom-row copy.

**Keeps / changes.** Keeps `ItemSecurity`, the conflict calls, restore and purge. Changes bordered sections into `Banner` and `NeedsYou`.

**Data.** `ItemDetail.state`, `Finding`, `ItemSummary.conflict_copy`, `VaultView.trash_days`.

**Showing it.** `desktop-item-lookalike`, `-conflict`, `-conflict-confirm`, `-trashed`, `-purge-confirm`, `-wallet`, `-wallet-gate`, `-wallet-revealed`, `-tier`.

---

### I9 Large type and the Wi-Fi guest card

**Job.** Read a value across a room, or let a guest join the Wi-Fi from their camera.

**Large type.**

- *Entry:* a visible text action `SHOW LARGE TYPE` on a Wi-Fi password and on a one-time code item. On every other hidden field it is the first row of the field's trailing ⋯ (LA5), reached by a tap, a click or the keyboard (D242: one action on any hidden field).
- *Layout:* Unicron's `LargeTypeView` as a Viewer: full screen on a phone, viewer 960 on desktop. The title says what it is, never the value ("Wi-Fi password · Home"). One primary: `DONE`.
- *Behavior (kept):* hides after two minutes, on blur and on lock. A crown jewel's asks first (gate).

**Wi-Fi guest card.**

- *Entry:* `GUEST CARD` on a Wi-Fi item. Not offered on a fill-only share.
- *Layout:* a Viewer (viewer 960; full screen on a phone). Overline `WI-FI // GUEST CARD`. Title "Join PineHollow-Guest". The card is a `Tile` (#33): the network's name, then a `QrCode` 240 px square on white (#53). Caption "Scan with a phone camera to join." A live line with a segmented countdown: `HIDES IN 48 S`. Secondary `PRINT CARD`. Primary `DONE`.
- *Behavior (kept):* hides after a minute, on blur and on lock; the minute stops while the print panel is up. The printed card shows the network and the password in words and prints alone.

**Keeps / changes.** Keeps `ShowLargeType`, `WifiCard` and every timer. Changes the look, and where large type's entry sits on ordinary fields (a visible ⋯, not a hidden gesture).

**Data.** `wifi.ssid`; the QR's bit grid from the core.

**Showing it.** `desktop-item-large-type`, `-large-type-code`, `-wifi-card`.

---

### E1 Choose a type

**Job.** Pick what to save in one step, with the common ones first and nothing missing.

**Entry.** Desktop: `NEW ITEM`. Phone: the create button. Long-press or swipe up on it: quick create. An Empty State's action.

**One list, two looks.** A Menu: a dropdown under `NEW ITEM` on desktop, the sheet of Mobile / 06 on a phone.

| Order | Part | Content |
|---|---|---|
| 1 | Sheet Header (phone) | Overline `NEW ITEM // PERSONAL VAULT`: the vault the item will go to (the scope's vault, else the primary one). Title "What are you saving?" |
| 2 | Five Nav Items, no header | Login · Card · Secure note · One-time code · Wi-Fi network. Each with its icon and the count of items of that template, as drawn, in two digits (`61`, `04`). On the Codes screen, One-time code is first. In a kind's view, that kind is first |
| 3 | Four groups, each a collapsible Section Header (#26), closed | `SIGN-INS AND MONEY`, `IDENTITIES AND DOCUMENTS`, `NETWORKS AND MACHINES`, `OTHER`: the code's groups (D231). Inside, every other creatable template by `name`, variants included (Passport, Vehicle, Router…), each with its count. On desktop each group is a submenu |
| 4 | `YOUR TEMPLATES 02` | The person's own templates by name. Shown only when there is one |
| 5 | Nav Item at the foot | "Your templates" opens [E4](#e4-your-templates) |

**Passkey is not in the list.** A site makes a passkey; a person cannot (app spec). The frame's "Passkey" row is replaced by Wi-Fi network.

**Quick create** (States / 03): Login, Card, Secure note, One-time code. No counts.

**States.** *The kinds did not load:* one line "The item kinds didn't load." and `TRY AGAIN`. *A scope's vault is view-only:* the overline names the primary vault instead.

**Keys and screen reader.** Type-ahead picks a row. The groups are disclosures with `aria-expanded`.

**Keeps / changes.** Keeps `templates.kinds`, the four groups and `onPick(templateId)`. Changes a dropdown into the adaptive list, and puts five first.

**Data.** `TemplateView` (`id`, `name`, `icon`, `creatable`), `UserTemplateView`, counts from rows' `template`.

**Showing it.** `desktop-vault-new-item-menu`, plus a phone state with one group open.

---

### E2 The editor for every kind

**Job.** Save or change any item with the fewest fields in view. Answers R10.

**Entry.** A pick in [E1](#e1-choose-a-type); `EDIT` on an item; `NEW LOGIN` on the search Empty State.

**Layout.** The Form of 3.5, as Mobile / 07 and Desktop / 05 draw for a new login. The dialog's title follows the main field as it is typed (the website, the network name, the title). Overline: `NEW LOGIN // PERSONAL VAULT`, or `EDIT LOGIN // PERSONAL VAULT`.

**Zone 1: the essentials.** Always in view.

| Template | Essentials, in order |
|---|---|
| Login | Website · Username (with a text action `NEW ALIAS` when an alias service is set up) · Password · Toggle Row "Add a one-time code", which opens a "Set-up link" field · `VAULT` row |
| Payment card | Card number · Name on card · Expires · Security code · `VAULT` |
| Note | Title · Note (6 lines at least) · `VAULT` |
| One-time code | The fields of "Add a code" ([C1](#c1-codes-add-find-and-states)) |
| Wi-Fi network, Router | Network name · Password · Security · `VAULT` |
| Every other template | Title · the fields of the template's first section · every `required` field · `VAULT` |

The `VAULT` row is a Field Row with `CHANGE` (a Menu of vaults), as drawn. Changing it resets the folder.

**Zone 2: `MORE OPTIONS`.** A collapsible Section Header (#26). Closed on a new item. Open on an edit when anything inside holds a value. Inside, in order:

1. One caption, said once: "A field left empty is taken off the item."
2. **Title**, for the kinds whose title is worked out when left empty (hint: "Left empty, the website's name is used.").
3. The template's remaining sections, each under its own Section Header, fields in template order.
4. For a login: more websites (`ADD WEBSITE`; each website has a Select "Matches" with the five rules), Sign-in method, Signed in with, Password rules.
5. `ORGANIZE`: Folder (Select), Tags (chip field), Toggle Row "Favorite".
6. `YOUR FIELDS`: fields added by hand, each with a remove control; then `ADD FIELD`, which opens one line: a label, a Select of kinds (`Templates.custom_kinds`: text, hidden, website, one-time code, link to another item and the rest), and `ADD`.
7. Toggle Row "Keep as a crown jewel", with today's sentence. A template that is always one shows a caption instead.

**Secrets** use `SecretField` in edit mode (#49). Its states:

| State | Shows | Text actions |
|---|---|---|
| New, to be generated (the default for a new login's password) | A placeholder "Made when you save" and the helper `20 characters: letters, digits and symbols // STRONG` (the template's `generator.words` and the core's preview). The value is never shown here: the core makes it on save (D112) | `OPTIONS` ([E3](#e3-generator-options)) · `TYPE ONE INSTEAD` |
| Typed | The masked text with Show. For a password only: a 3-segment strength rule (#29) and the core's word (`WEAK`, `FAIR`, `STRONG`) | `GENERATE` |
| Kept (an edit) | Empty, with "Left empty, it stays as it is." | `GENERATE` · `REMOVE` |
| To be removed | "Removed when you save." | `KEEP` |
| A passkey's material | "Made by a passkey provider; kept as it is." | none |

The frame shows a generated password in clear. That is not built (app spec question 11).

**A link to another item.** Two Selects: the item, then one of its fields, by title and label only. Caption: "Shows that item's value here; using it asks what that item asks."

**Footer.** `CANCEL`, then the primary: `SAVE LOGIN` (the template's name) for a new item, `SAVE` for an edit. On an edit, a caption left of the buttons: "Saves a new version. The old one stays in History."

**Phone.** Full screen. The primary is the `checkmark` Float Button in the top bar. `MORE OPTIONS` is the same disclosure.

**States.**

| State | What shows |
|---|---|
| Templates loading | Skeleton fields |
| A kind that cannot be edited here | One line: "This kind of item can't be edited here." and `CLOSE` |
| A required field is empty | The field's error under it; focus moves to it |
| The save failed | A compact critical `Banner` above the footer (on a phone, at the top of the form) with the core's sentence |
| Saving | The primary keeps its label and shows its spinner; fields are read-only |
| Closing with changes | The Question "Discard changes?" with `DISCARD` and `KEEP EDITING` (focus on `KEEP EDITING`) |
| The window was away and typed secrets were cleared (D315) | The fields are empty; the toast says so |

**Keys and screen reader.** Focus starts in the first empty essential. Enter in a one-line field saves, as a form does today. Each section is a group named by its header.

**Keeps / changes.** Keeps `editor-model.ts` (the rows, `keep`, `set`, `generate`, `remove`), the templates, the alias call, the link picker. Changes: essentials first; the empty-field rule said once; section titles as Section Headers; the organization block inside More options.

**Data.** `TemplateView`, `FieldTemplateView` (`required`, `section`, `control`, `generator`, `repeats`, `hint`), `EditorTarget`, `FieldChangeInput`, `GeneratorPreview`.

**Showing it.** `desktop-editor-new-login`, `-edit-login`, `-edit-card`, `-new-wifi`, `-new-passport`, `-save-error`, at 390 and 1440.

---

### E3 Generator options

**Job.** Choose what kind of password Lockdown makes, and see how strong that is, without seeing a password.

**Entry.** `OPTIONS` under a secret that is set to be generated.

**Layout.** A picker: a 360 px popover with a `PopoverHeader` (#18) on desktop, a sheet on a phone. Overline `GENERATOR`. Title "Password options".

| Part | Control |
|---|---|
| Kind | `Tabs` (line): `CHARACTERS` · `WORDS` |
| Characters | Number field "Length" (8 to 128, #34) · Toggle Rows "Digits", "Symbols", "No look-alikes" (description: "Leaves out 0 O 1 l I 5 S 2 Z 8 B, for typing on a TV.") · Text Field "Leave out" |
| Words | Number field "Words" (3 to 20) · Select "Between words" · Toggle Rows "A capital on each word", "A digit on one word" |
| What it makes | One line from the core's preview: `20 characters: letters, digits and symbols // about 128 bits`, then a `Badge` `STRONG`, `FAIR` or `WEAK`. When a site's own rules will apply instead: "github.com's published rules apply." |
| Actions | `USUAL RULE` (text). On a phone, `DONE` is the sheet's primary. On desktop there is no `DONE`: changes apply as made, and Escape, the close button or a click outside closes the popover, so the editor's primary stays the only solid button |

**States.** *Working out the strength:* the line reads "Working it out…". *Weak options:* the `Badge` is critical and the words say so; nothing is blocked.

**A generator on its own** (make a password without saving an item) does not exist today and would show a value. It is not built (wish W6).

**Keeps / changes.** Keeps `Recipe`, `generatorPreview` and D230's words. Changes inline fields into a picker.

**Data.** `Recipe`, `GeneratorPreview` (`words`, `bits`, `strength`, `site`).

**Showing it.** `desktop-editor-generator`, `desktop-editor-generator-words`.

---

### E4 Your templates

**Job.** Design a form of your own once, then make items from it.

**Entry.** "Your templates" at the foot of the type list.

**Layout.** A dialog, form 640; pushed screens on a phone. Two steps in one layer.

1. **The list.** Overline `YOUR TEMPLATES 02`. One compact row per template: its `name`, its `summary`, `3 FIELDS`. Text actions `CHANGE` and `DELETE`. Primary `NEW TEMPLATE`.
2. **The designer.** Title "New template", or the template's name. Text Fields "Name" and "What it's for". Section Header `FIELDS 03`: one line per field with a label, a Select of kinds, a Checkbox "Needed", icon buttons to move it up or down, and a remove control. Then `ADD FIELD`. Primary `SAVE TEMPLATE`. Back returns to the list.

Delete opens a Question over the dialog (3.5): "It goes to Recently deleted like an item. Items you made from it stay as they are."

**States.** *None yet:* Empty State, "No templates yet.", body "A template is a form of your own: a gym locker, a pet's microchip, a club's door codes.", action `NEW TEMPLATE`.

**Keys and screen reader.** Move up and move down are named "Move field 2 up". After a move, focus stays on the moved field.

**Keeps / changes.** Keeps `TemplatesManager`, `TemplateDesigner` and their calls. Changes the look only.

**Data.** `UserTemplateView` (`name`, `summary`, `fields`), `CustomKindView`.

**Showing it.** `desktop-editor-templates`, `desktop-editor-template-new`.

---

### C1 Codes: add, find and states

**Job.** Get the code you need in one glance and one press, add a new one, and be told when the clock would make codes wrong.

**Entry.** The Codes tab or Nav Item. The frames draw the filled screen (Mobile / 08, Desktop / 06).

**What the frames leave out.**

| Part | Desktop | Phone |
|---|---|---|
| Add a code | A text button `ADD CODE` at the right of the title line (#6 `actions`). `NEW ITEM` also puts One-time code first here | The create button, with One-time code first in the sheet |
| Sign in a TV | A text button `SIGN IN TV` beside it ([C2](#c2-sign-in-a-tv-or-console)) | An icon button `screen` on the title line, named "Sign in TV" |
| Find a code | A `SearchField`, 348 px, "Search issuers and accounts", left of those buttons. Shown from 10 codes up | The search button (Search finds the item; its `CODE` swipe copies) |
| Copy | A click anywhere on a tile copies. The component shows its countdown and "Cleared" | A tap on a row |
| A tile's or row's menu | The trailing ⋯ (LA5), shown on hover and focus; also a right click, the Menu key or Shift+F10: Open item · Show large type · Copy | The same ⋯, always shown, as a sheet |
| Columns | Three tiles at 1280 px and up, two below | Rows |

**A counter code** (`variant === "hotp"`): no segmented rule and no seconds. In their place `COUNTER 14` and the text action `NEXT CODE` (#50).

**The clock notice.** When this computer's clock is off from the account's server (`ClockView.verdict` is `corrected` or `too_far`), a compact `Banner` sits under the page head with the core's `words` and the action `CLOCK SETTINGS`. Warning tone when codes are being corrected; critical when the clock is too far off. Nothing shows while the clocks agree or there is no account.

**Add a code.** A Form, title "Add a code".

- `SecretField` in edit mode, "Set-up link". Hint: "Paste the otpauth:// or steam:// link the site gave you."
- Select "Keep it": "Inside a login" lists the live logins by title; "As its own item" is the default. Hint: "A code usually belongs to the login it protects."
- Text Field "Title", only for its own item. Hint: "Left empty, the issuer and account are used."
- Primary `ADD CODE`. A link the core refuses shows the core's sentence under the field.

The frame's toggle says "Scan the QR code". Adding a code by camera is not built (review R5, W11); the words say "paste".

**Pull to refresh** (phone): syncs; "Check again" in the page head is the plain path.

**States.**

| State | What shows |
|---|---|
| No codes | Empty State: `CODES // 00`, "No codes yet.", "Add one from the set-up link a site gives you.", action `ADD CODE` |
| Search finds nothing | Empty State: `SEARCH // 00`, "No code for fastmail." |
| Loading | Skeleton tiles or rows |
| A code about to expire | As drawn: the rule and the seconds turn critical. A copy in the last seconds takes the next code (kept) |
| The core's warning on a code | The component's notice inside the tile |

**Keys and screen reader.** A tile is a button named "Steam, kestrel.04, copy code". Its ⋯ follows it in the tab order. The digits are read one by one, never as a number. The countdown is not announced each second.

**Keeps / changes.** Keeps `useCodes`, `copy_code`, the add call, the clock check. Changes the toolbar buttons into title-line actions.

**Data.** `CodeView` (`issuer`, `account`, `title`, `variant`, `digits`, `period`, `current`, `next`, `seconds_left`, `counter`, `warnings`), `ClockView`.

**Showing it.** `desktop-codes-filled`, `-empty`, `-add`, `-search`.

---

### C2 Sign in a TV or console

**Job.** Sign in a TV by pointing a camera at its code, with no way to be tricked by a code someone sent.

**Entry.** `SIGN IN TV` on Codes; "Signing in on a TV?" is a different thing ([I4](#i4-the-details-zone)).

**Flow.** Two layers in sequence, as A1 and T2 do: a Form to read the code, then a Review to say yes.

1. **Read the code** (a Form: form 640; full screen on a phone). Overline `CODES // TV SIGN-IN`. Title "Sign in a TV or console". One sentence: "Point your camera at the code the TV shows. Codes sent to you, pasted or in a picture are how attackers get sign-ins approved." `Tabs` (line): `CAMERA` · `PICTURE` · `PASTE`.
   - *Camera:* the camera view, and one status line under it.
   - *Picture:* `CHOOSE PICTURE`. Caption: "Lockdown reads it, and tells you why it won't approve it."
   - *Paste:* Text Field "The code's address" and `CHECK IT`.
   No primary: reading a code moves on by itself.
2. **What it read** (the Review: an `ApprovalSheet`, #51, review 560 on desktop, a sheet on a phone). It replaces the Form. Title: the code's kind ("A TV or console sign-in", "A Steam sign-in", "Not a sign-in code" and the rest). Field Rows `SERVICE`, `PAGE` (the full domain) and `TV'S CODE` (`DigitGroups size="sm"`).
3. If the core's `decision` is `approve`: `RadioRow`s under "Sign in with" (each saved login for that service: title and username; last, "I'll sign in by hand"). Caption: "Only say yes if this is the TV or console in front of you, and it asked for this service." Buttons: `DON'T SIGN IN` (secondary) and `SIGN IN ON {HOST}` (primary; gate). On a phone both are worded buttons in the sheet, never an icon.
4. The real page opens in the browser. A toast says what happens next. If the page does not take the code in its address, the review stays and shows "Type this code on the page:" with the code in `DigitGroups`, and `DONE`.

**The yes is guarded by the component.** `ApprovalSheet`'s `origin` is set by the tab: `scan` for the camera, `push` for a picture or a paste. For `push` it renders no approve control at all, so the rule (D310) cannot be worked around.

**States.**

| State | What shows |
|---|---|
| The camera has trouble (none, in use, not allowed) | The camera's own sentence in the Camera tab only (R6), and `TRY AGAIN`. The other tabs still work |
| Refused (a picture, a paste, an unknown page) | In the review: a critical `Banner`, "Refused", then the core's `reason`. One button: `SCAN AGAIN`, back to the Form |
| Not something this computer can do (a passkey QR) | In the review: an info `Banner` with the core's `reason`, and `SCAN AGAIN` |
| Nothing found yet | The camera keeps looking; no error |

The window is capture-protected while a code shows.

**Keeps / changes.** Keeps `ScanClient`, the three ways in, the five-minute wait. Changes the yes into the security component and the second layer into a Review.

**Data.** `ScanOutcome` (`kind`, `decision`, `reason`, `service`, `host`, `code`, `code_in_url`, `accounts`), `ActivationStarted`.

**Showing it.** `desktop-codes-scan`, `desktop-codes-scan-paste`.

---

### H1 Health lists and states

**Job.** One place that says what to fix, in order, and what is already protecting the person. Answers R13.

**Entry.** The Health tab or Nav Item; the status line's `HEALTH // 03 TO FIX`; a Banner's `SHOW`.

**What the frames draw, built with real numbers.** The frames show a score out of 100, an "Old" count and a breach corpus size. The core has none of them (app spec). This brief uses these in their place (Q8):

| Frame | Built as | Data |
|---|---|---|
| Hero "92 /100" | `Metric size="hero"`: the number of things to fix, with `TO FIX` in mono beside it. In `primary-display` at every value, as drawn; "All clear." carries the zero state, not the color (Q9) | `counts.urgent + counts.important` + rows in the `attention` view |
| Metrics Weak, Reused, Old, Exposed | Weak (`OF 248 PASSWORDS`) · Reused (`PASSWORDS`) · Exposed (`IN BREACHES`) · **No second step** (`SITES`) in place of Old | findings counted by `kind`; `report.passwords` |
| "Fix first" | Three Section Headers with D125's names and sentences: `FIX NOW 01`, `FIX SOON 02`, `WORTH DOING 04` | findings by `severity` |
| "Good news" | `PROTECTIONS`, below | see the table |
| Sidebar "Health 092" | The same number as the hero, in the Nav Item's mark (`03`) | |

**Left column (desktop), or in this order on a phone.**

| Section | Rows | Row content |
|---|---|---|
| `FIX NOW`, `FIX SOON`, `WORTH DOING` | One per finding | Title: `item_title` (or the finding's `title` for an account alert). Mono line: `site`. Right-hand word: the kind (`WEAK`, `REUSED`, `BREACHED`, `NO SECOND STEP`, `LOOK-ALIKE`, `NEW SIGN-IN`, `EXPOSED EMAIL`). Opens [H2](#h2-a-finding-of-every-kind). More than five in Worth doing: `SHOW ALL 12` |
| `NEEDS ATTENTION 03` | Items in the `attention` view | Title and mono line as a list row. Right-hand word: `CONFLICT`, `PASSKEY HIDDEN`, `SIGN OUT DUE`, or `NEEDS ATTENTION`. Opens the item in Health's list + detail ([H2](#h2-a-finding-of-every-kind)); its notice says what to do ([I8](#i8-item-states)) |
| `EXPIRING 05` | Items in the `expiring` view, soonest first | Mono line: the kind and the date (`CARD // 2026.11.30`). Right-hand word from `expires_in_days`: `EXPIRED`, `IN 6 DAYS`, `IN 3 WEEKS`, `IN 2 MONTHS`. Opens the item the same way |
| `DISMISSED 04` (collapsible, closed) | Dismissed and snoozed findings | Mono line: `dismissed 2026.10.30` or `snoozed until NOV 20`. Text action `BRING BACK` |

**Right column (desktop), after the lists on a phone: `PROTECTIONS`.** Field Rows, one carrier per state (4.0): the value says the state; there is no Badge beside it.

| Label | Value | Action | Data |
|---|---|---|---|
| `BREACH CHECK` | "248 of 248 passwords checked // Today 09:40", or "Off" | `CHECK NOW`; when off, `TURN ON` (Settings // Security checks) | `report.breach` |
| `SIGN-IN ALERTS` | "Checked Today 09:40", "Off", or "Needs an account" | none | `report.alerts` |
| `PASSKEYS` | "61 logins have a passkey" | none | the `passkeys` view's count |
| `BACKUPS` | The core's status sentence: "Backed up 3 hours ago", "No backup yet", "The last backup didn't work", or "Off" | `OPEN` (Settings // Backups) | `BackupStatus` |
| `RECOVERY KIT` | "Tested 2026.10.01", "Made, not tested", or "None yet" | `OPEN` (Settings // Recovery) | `Status.recovery`, `DrillReminder` |
| `DEVICES` | "3 devices", or "Only this device" | `OPEN` (Settings // Devices) | `Status.devices` |
| `QUANTUM-SAFE SIGNATURES` | The core's `headline`. Description: its `explanation`. Devices it waits for are text links to that device in Settings | none | `PqStatus` |
| `DUPLICATES` | "Not checked", "4 groups", or "None" | `FIND` ([V3](#v3-possible-duplicates)) | `DuplicateGroup[]`, after it runs |

Then `MORE HELP`: two Nav Items, "Accounts you sign in with" ([H3](#h3-accounts-you-sign-in-with)) and "Something happened?" ([H4](#h4-something-happened)).

Last, one caption with the credits the code shows today (2fa.directory, its license and date; the passkey directory).

**Page actions.** `CHECK NOW` as a text button on the title line. It runs `securityCheck()`; while it runs the status line reads `CHECKING`, neutral. On a phone, pulling down does the same (3.3).

**States.**

| State | What shows |
|---|---|
| First load | Skeleton rows in both columns |
| Nothing to fix | Hero `00 TO FIX`. In the left column an Empty State: `HEALTH // 00`, "All clear.", "None of your 248 saved passwords is weak, reused or known from a breach." Protections still show |
| A check failed over a report that loaded before | The report stays. Above it, a critical `Banner` with the core's sentence and `TRY AGAIN` |
| The report could not load at all | `EmptyState tone="critical"` with the core's sentence and `TRY AGAIN`. Never an all-clear by default |
| The breach check is off | The Exposed metric shows `—` with `CHECK IS OFF` under it |
| Many findings | Each group scrolls with the page; the hero stays at the top |
| **Web vault** | No hero, no metrics, no Fix groups. `NEEDS ATTENTION`, `EXPIRING`, and Protections with `DEVICES`, `QUANTUM-SAFE SIGNATURES` and `DUPLICATES` only. One info `Banner`: "Checks for weak, reused and breached passwords are in the desktop app." |

**Keys and screen reader.** The hero is read as "3 to fix". Each section is a named list.

**Keeps / changes.** Keeps `client.security()`, the automatic re-check when Health opens and the report is more than a day old, D125's words, `PqStatusLine`'s data. Changes: stat tiles become Metrics; the Expiring and Needs attention views become lists here; the three settings move to Settings (R13); the quantum-safe line joins Protections (R13); Find duplicates moves here.

**Data.** `SecurityReport`, `Finding`, `ItemSummary` (`views`, `expires_in_days`, `expires_at`, `conflict_copy`, `warnings`), `BackupStatus`, `Status`, `PqStatus`.

**Showing it.** `desktop-security-filled`, `-empty`, `-checking`, `-dismissed`, `-error`, `-pq-on`, `-pq-unknown`, `desktop-view-expiring`, `desktop-view-attention`, `web-security`.

---

### H2 A finding of every kind

**Job.** Explain one finding and offer the one thing that fixes it. The frames draw this for a weak password (Mobile / 10, Desktop / 08); this brief covers the other six kinds and every action.

**Entry.** A row in Fix now, Fix soon or Worth doing; `WHAT TO DO` on an item's notice.

**Layout.** List + detail, as Desktop / 08. The list pane holds the three Fix groups, then `NEEDS ATTENTION` and `EXPIRING`. An item chosen from those two opens here as its own detail ([I1](#i1-the-detail-frame)); Health stays current and the breadcrumb is `TOOLS // HEALTH // {item}`. A finding's detail, top to bottom:

| # | Part | Content |
|---|---|---|
| 1 | Overline | `HEALTH // WEAK PASSWORD` (the kind in words). Status line: `FIX 1 OF 3` (its place in the list) |
| 2 | Title, mono line | `item_title`; `site` |
| 3 | `Banner` | Critical for `urgent`, warning otherwise. The finding's `title` and its whole `detail` sentence, wrapped, never cut |
| 4 | Field Rows | The field concerned as a `SecretField` (`field_id`). `ALSO USED ON`: one row per `related` item with `OPEN`, or "None" |
| 5 | `WHAT TO DO` | The playbook's `steps` as a numbered list in `type-body`. The last step says how to confirm the fix. This replaces the playbook dialog |
| 6 | `SET-UP GUIDE` (when the site has one) | "{site} offers {methods}." The site's own note, quoted. Lockdown's steps. Text links `ACCOUNT RECOVERY PAGE` and `ABOUT PASSKEYS THERE`. A caption with the sources |
| 7 | Actions | One primary, one secondary, one text action (below) |

**The actions by kind.**

| Kind | Primary | What it does |
|---|---|---|
| `weak`, `reused`, `breached` | `OPEN {SITE}` with `launch`, as drawn | Opens the site's change-password page (`securityChangePassword`). A toast says which page opened, in today's three wordings |
| `missing_2fa` | `TURN IT ON` | Opens the site's set-up page (`setup_url`) |
| `lookalike` | `OPEN ITEM` | Opens the login, so the address can be checked or the item binned |
| `new_sign_in` | `GO TO DEVICES` | Opens Settings // Devices |
| `exposed_email` | `OPEN {SITE}` when `change_password` is true; otherwise none | |

Secondary, always: `SKIP FOR NOW`, as drawn. It opens a Menu: Remind me in a week · Remind me in a month · Dismiss, I've dealt with it · (for `missing_2fa`) I already use two-step sign-in here. Then a toast with D132's words (no full stop) and `UNDO`, and the next finding opens.

Text action, when the finding has an item: `OPEN ITEM`.

The frame's sentence "Lockdown fills a new 24-character one" is replaced by the playbook's own steps, which promise only what the extension does.

**Phone.** A pushed screen, as Mobile / 10. The primary is the Float Button in the bottom row. `SKIP FOR NOW` and `OPEN ITEM` are in the top bar's `⋯`.

**States.** *The steps did not load:* "The steps didn't load." in their place. *A dismissed finding:* an info `Banner` "Dismissed 2026.10.30." with `BRING BACK`, and no other action. *A crown jewel:* its site is never shown; the title only.

**Keeps / changes.** Keeps every call and every word of D125, D129, D132, D261. Changes: one primary per finding in place of four or five buttons (R13); the playbook and the set-up guide are read in place.

**Data.** `Finding` (`kind`, `severity`, `title`, `detail`, `item_id`, `item_title`, `field_id`, `site`, `related`, `setup_url`, `change_password`, `playbook`, `dismissed`), `Playbook`, `SetupGuide`, `ChangeLink`.

**Showing it.** `desktop-security-playbook`, `-dismiss-menu`, `desktop-item-playbook`, `desktop-item-setup-guide`.

---

### H3 Accounts you sign in with

**Job.** Show which sites hang on a Google, Apple or Microsoft account, so the person knows what falls if that account does.

**Entry.** Health → `MORE HELP` → Accounts you sign in with. Not in the web vault.

**Layout.** List + detail. Breadcrumb `TOOLS // HEALTH // ACCOUNTS`.

- **List pane.** A caption: "If one of these accounts is lost or taken over, every site under it goes with it." Then `DID YOU SIGN IN? 02`: one row per observation the extension made ("Did you sign in to figma.com with Google?", mono line: how it was seen). Text actions `YES, NOTE IT` (or `YES, SAVE LOGIN` when no login exists) and `NO`. With more than one login for that site, a Select "Which login" sits in the row. Then `ACCOUNTS 03`: one row per provider: its name, mono line `12 SITES`, and a warning word from the core when it has one (`NO LOGIN SAVED`, `NO SECOND STEP`).
- **Detail pane.** Overline `SIGNED IN WITH`. Title: the provider. A warning `Banner` per warning from the core. Field Row `YOUR GOOGLE LOGIN`: the username with `OPEN`; or, when none is set, a Select of candidates and `USE THIS ONE`. Section Header `SITES 12`: one row per site (title, host), each opens its item.

**Phone.** The list is pushed from Health; a provider pushes its detail.

**States.** *None:* Empty State, "No accounts yet.", "When you sign in to a site with Google, Apple or Microsoft, the browser extension lists it here."

**Keeps / changes.** Keeps `federationMap` and its three calls. Changes cards into list + detail.

**Data.** `ProviderView`, `PendingView`, `MapLogin`.

**Showing it.** A new state; today it is part of `desktop-security-filled`.

---

### H4 Something happened?

**Job.** Walk the person through a bad day one step at a time, with their own items filled in.

**Entry.** Health → `MORE HELP` → Something happened?

**Layout.** List + detail. Breadcrumb `TOOLS // HEALTH // SOMETHING HAPPENED`.

- **List pane.** Seven rows, one per flow: its `title`, mono line its `when` ("Use this when…"), right-hand words `START`, `2 OF 6` or `DONE`.
- **Detail pane.** Overline `SOMETHING HAPPENED // 2 OF 6 DONE`. Title: the flow. A segmented `Progress` (#29, neutral) with one segment per step. When the flow is about one site, email or account: a Select ("Which site") and `START AGAIN WITH THIS`. Then the steps, as `Steps` (#32). Each step: a `Checkbox`, the step's title, its detail in `type-body`. The first open step carries a `NEXT` `Badge` after its title; the 2 px edge stays the mark of a selected row only. Under a step, its items (title, host) as checkbox rows with `OPEN`. A step that leads somewhere has one text action: `GO TO DEVICES`, `GO TO RECOVERY`, `CHECK NOW`. At the foot: `START OVER` (text), and a caption "Progress is kept on this computer only."

**Phone.** Pushed screens. The steps are the same rows.

**States.** *All done:* an info `Banner`, "Every step is done." *Loading a flow:* skeleton rows.

**Keys and screen reader.** A checkbox is named "Done: Change your Steam password".

**Keeps / changes.** Keeps the seven flows and their calls. Changes a dialog per flow into list + detail.

**Data.** `IncidentSummary`, `IncidentView`, `StepView`, `StepItem`.

**Showing it.** `desktop-security-incident`.

---

### S1 Sharing home

**Job.** One place for sharing with people, split by what the person wants to do. Answers R12.

**Entry.** Desktop: `Sharing` in the Vaults group. Phone: the Switch vault sheet. Also: a vault's menu → Share…; Recovery → Emergency access; a needs-you.

**Layout.** A Page.

- **Page head.** Overline `SHARING // 03 PEOPLE // 02 SHARED VAULTS`. Title "Sharing".
- **The needs-you block**, when one shows here ([X3](#x3-needs-you), rows 4 and 6), sits under the page head, as on every Page. Its action switches to the right tab and opens the row.
- **`Tabs` (line)** under it, each with its count: `PEOPLE 03` · `VAULTS 03` · `LINKS 04` · `EMERGENCY 01`. Each tab is a list + detail ([S2](#s2-people) to [S5](#s5-emergency-access)).
- **Emphasis.** The lists hold no primary; their actions are secondary or text. A tab's detail may hold one primary where its brief names it: `COMPARE FINGERPRINTS` (S2), `ACCEPT` and `OPEN THEIR VAULTS` (S5). On desktop that is the content's one primary beside `NEW ITEM` (Q16).

**Phone.** A pushed screen with no tab bar. Top bar: back, "Sharing", and a `renew` icon button "Check again". The needs-you is the strip. The tabs scroll sideways under the page head. Each tab shows its list first; a row pushes its detail; a detail's primary sits at the end of the detail bottom row (#2), as `FloatButton extended` with its word when it grants (#3). Pulling a list down reads `sharing.overview()` again.

**Medium.** As desktop, with list and detail pushed.

**States.**

| State | What shows |
|---|---|
| The vault is on this computer only (`account.local`) | The whole page is one Empty State: `SHARING`, "Sharing needs a server.", "You and the people you share with need a server you can all reach.", action `SET UP SERVER` (Settings // Server). No server words beyond that (doc 39 §1.8) |
| No account | The same, with "Sharing needs an account." |
| Offline (`online` is false) | A compact info `Banner` under the tabs: "You're offline. Sharing needs the server." Lists stay readable. Each action that needs the server is disabled with its reason under it: "Needs the server. You're offline." (#37) |
| Paused by a split view (`paused`) | The critical `Banner` of [X2](#x2-status-line-status-strip-and-toasts) with the core's sentence and `SEE STATUS` |
| Loading | Skeleton rows |
| A reload failed over lists that loaded before | The lists stay, with a critical `Banner` and `TRY AGAIN` above them |
| **Web vault** | Two tabs only: `PEOPLE` and `LINKS`. The web refuses vault, item and emergency sharing |

**Keeps / changes.** Keeps `sharing.overview()` and every section's calls. Changes one page of eight sections into four tabs; routine removals are text buttons, and red is kept for the Question (R12).

**Data.** `SharingOverview`.

**Showing it.** `desktop-sharing`, `-offline`, `-paused`, `desktop-status-local`, `web-links`, `web-people`.

---

### S2 People

**Job.** Know that a person's keys are really theirs before sharing anything with them.

**Entry.** Sharing → `PEOPLE`.

**List pane.**

1. A Field Row in display size: `YOUR FINGERPRINT`, the digits in `DigitGroups size="sm"` (#52), action `SHOW CODE`. That opens a question 480 dialog (a sheet on a phone) with a `QrCode` and the code to paste, with `COPY`. Caption: "Read this out when someone compares fingerprints with you."
2. Text Field "Look someone up by their sign-in" with `LOOK UP` (secondary). An error (a changed key, nobody by that name) shows under the field in the core's words.
3. `KEY CHECKS FOR YOU 01`, when someone started a phrase check: a row per check with `TYPE THEIR PHRASE`.
4. `PEOPLE 03`: one row per person: their `login`, mono line `03 DEVICES`, right-hand word `COMPARED` or `NOT COMPARED`.

**Detail pane.** Overline `PERSON // NOT COMPARED`. Title: their login. Field Rows: `FINGERPRINT` (`DigitGroups size="sm"`), `DEVICES`. A collapsible `DETAILS` holds what support needs (log entry, account id, quantum-safe keys yes or no). Actions:

- `COMPARE FINGERPRINTS`: the detail's one primary while they are not compared. Opens the Form below.
- `CHECK WITH PHRASE` (secondary).
- `FORGET` (critical text): a Question with today's words.

**Compare fingerprints** (a Form). One sentence: "Ask them to read out their fingerprint, in person or on a call you trust." Text Field "What they read out" (digits; hint "Spaces don't matter. The code under their QR can be pasted here too."). A text action `SCAN THEIR QR CODE` opens the camera view. Primary `THEY MATCH`; on a phone `FloatButton extended` "They match". A mismatch shows under the field: "It doesn't match. Don't share with this account."

**Check with a phrase.** A question 480 dialog (a sheet on a phone): nine digits in `DigitGroups`, "Say it in person or on a call you trust, never in a message. It works once.", then one line that follows the check (waiting, matched, or the core's words when it fails). The other side's Form: Text Field "Their phrase", hint "You get one try. If it's wrong, they start a new check."

**Someone reset their account.** The needs-you of [X3](#x3-needs-you) row 6, with D634's words.

**Phone.** The list is the tab's first screen; a person pushes their detail. `COMPARE FINGERPRINTS` sits at the end of the detail bottom row as `FloatButton extended` "Compare"; `CHECK WITH PHRASE` and `FORGET` are in the top bar's `⋯`.

**States.** *Nobody yet:* Empty State, `PEOPLE // 00`, "Nobody yet.", "Look someone up to share with them or name them an emergency contact."

**Web vault.** The same tab over the web's calls. The camera is the browser's.

**Keeps / changes.** Keeps lookup, verify, forget, the phrase check, the QR path. Changes digits as plain text into `DigitGroups`.

**Data.** `ContactView` (`login`, `fingerprint`, `qr`, `verified`, `devices`), `PhraseCheckView`, `PhraseIncoming`, `KeyResetView`.

**Showing it.** `desktop-sharing-compare`, `-phrase`, `-forget`, `web-people`.

---

### S3 A vault's members, households and shared items

**Job.** See who has each vault, change what they can do, and stop.

**Entry.** Sharing → `VAULTS`; a `SHARED WITH` row in the Switch vault sheet; a vault's menu → Share….

**List pane.**

- `VAULTS 03`: one row per vault. Title: its name. Mono line, in today's words: `Only you // 231 items`, `Yours // shared with 3 people`, or `alice's // 3 people`. Right-hand word: `OWNER`, or your right (`VIEW`, `EDIT`, `MANAGE`, `FILL ONLY`). A household adds `// HOUSEHOLD`.
- The header's action: `NEW HOUSEHOLD`. It opens a name prompt with the hint "A shared vault you organize. Billing isn't part of Lockdown." Its yes is `CREATE HOUSEHOLD` (gate).
- `ITEMS SHARED ONE BY ONE 02`: one row per item. Mono line: `With bob@example.com // view // since 2026.10.02`, or `From alice@example.com // view`. Text actions `OPEN` and, on one you sent, `STOP SHARING`.

**Detail pane (one vault).** Overline `VAULT // SHARED // 03 PEOPLE`. Title: the vault. Caption: "Everyone here holds the vault's key. What each can do is checked on their device and by the server."

| Section | Content |
|---|---|
| A notice, when the core sends one | `blocked`: an info `Banner` with its words (a crown-jewel vault cannot be shared). `held`: an info `Banner` with its words (D573); while it shows, the controls below are hidden (D572) |
| `MEMBERS 03` | One row per member: their login, with `Badge`s `YOU`, `OWNER`, `NOT COMPARED`. At the right, their right as a word. A manager also sees `CHANGE` (a picker of four `RadioRow`s with D187's words) and `REMOVE` |
| `ADD SOMEONE` (managers) | Select "Who" (people pinned here who are not members). Select "They can" (View by default). `ADD` (secondary; gate) |
| `HISTORY 12` (collapsible, closed) | One `LogRow` per signed change: time, then the core's words |

`REMOVE` opens a Question: ""Family" moves to a new key now and everyone else gets it. What they already saw, they may have kept." Action `REMOVE AND CHANGE KEY`. No gate (D196).

**States.** *Nobody pinned yet:* in place of the Select, "Look someone up under People first." with `OPEN PEOPLE`. *A viewer:* members only, nothing to press. *A vault that is yours alone:* "Only you." and `ADD SOMEONE`. *Offline:* `ADD`, `CHANGE` and `REMOVE` are disabled with "Needs the server. You're offline."

**Phone.** The list is the tab's first screen; a vault or an item pushes its detail. No primary: `ADD` stays a secondary button in its section.

**Keeps / changes.** Keeps `vault()`, `shareVault`, `setRight`, `removeMember`, the household calls. Changes a dialog into a detail pane.

**Data.** `VaultSharingView`, `MemberView`, `HistoryLine`, `HouseholdView`, `SentShareView`, `ReceivedView`.

**Showing it.** `desktop-sharing-vault`, `-vault-held`, `-vault-held-after`.

---

### S4 Links

**Job.** Send a secret to someone with no account, ask someone for one, and open what was sent to you.

**Entry.** Sharing → `LINKS`.

**List pane.**

1. Two secondary buttons: `SHARE TEXT` and `ASK FOR SECRET`.
2. `SOMEONE SENT YOU A LINK`: Text Field "Paste a share link or a request link", a `SecretField` in edit mode "Its password, if it has one", and `OPEN` (secondary). A share link opens in the detail pane. A request link opens the answer Form.
3. `SHARE LINKS 03`: one row per link you created. Title: `Created 2026.11.02`. Mono line: `expires NOV 20 // opened 1 of 3 // password`. Text action `DELETE`.
4. `REQUESTS 02`: one row per request. Title: `Asked NOV 01`. Mono line: `waiting // expires NOV 08`, or `answered NOV 03`. Text actions `OPEN ANSWER` and `DELETE`.

The lists do not show what a link was called: the list calls return no title (wish W8).

**Forms.**

| Form | Fields | Primary |
|---|---|---|
| Share text | "What it is (they see this)" · "The text" (6 lines) · "Lasts" · "Opens at most" · "Password (optional)" | `CREATE LINK`, then the link shown once ([I7](#i7-share-an-item)) |
| Ask for a secret | "What you're asking for (they see this)" · "Lasts" | `CREATE LINK`, then shown once, with "Send it to them. It works once, until it expires." |
| Answer a request | A line "They asked for: The Wi-Fi password" · "A name for it (optional)" · a `SecretField` "The secret" · the caption "Send it only if you know who sent you the link." | `SEND IT` |

On a phone each Form is full screen, and its yes is `FloatButton extended` with the word ("Create link", "Send it").

**Detail pane: an opened link or answer.** Overline `OPENED // SHARED WITH YOU`. Title: what it is, or "Shared with you". One row per value: a `SecretField` for a secret (it reveals and copies one value at a time), a Field Row for plain text, a `FileChip` with save for a file. Secondary `KEEP IN MY VAULT`; once pressed it leaves, and a caption takes its place: "Kept in your vault." Caption: "Kept here until you open another link or lock."

**Phone.** The list is the tab's first screen; an opened link or answer pushes its detail.

**States.** *None:* Empty State, `LINKS // 00`, "No links yet." *A link that will not open (expired, used up, wrong password):* the core's sentence under the field. *Offline:* `SHARE TEXT`, `ASK FOR SECRET` and `OPEN` are disabled, each with "Needs the server. You're offline."

**Web vault.** The same tab. Text links, requests and answers only (no item links).

**Keeps / changes.** Keeps every link call. Changes: "Open a share link" and "Answer a request link" become one field.

**Data.** `SendView` (`created_at`, `expires_at`, `max_views`, `views`, `password`), `RequestView`, `OpenedView`.

**Showing it.** `desktop-sharing-text-link`, `-request-link`, `-opened`, `web-links`.

---

### S5 Emergency access

**Job.** Name someone who can ask for your vaults if something happens to you, and stop a request you did not expect.

**Entry.** Sharing → `EMERGENCY`; Settings // Recovery → Emergency access; a needs-you.

**List pane.** One caption: "Someone you trust can ask for your vaults. You get a waiting period to stop it." A secondary button `ADD EMERGENCY CONTACT`. Then two groups:

- `YOUR EMERGENCY CONTACTS 02` and `PEOPLE WHO TRUST YOU 01`. One row per grant. Title: the other person. Mono line: `wait 7 days // 2 vaults`. Right-hand word, from `state`: `INVITED`, `ACCEPTED`, `ASKED FOR ACCESS`, `READY`, `OPEN`, `DECLINED`, `ENDED`.

**Detail pane (one grant).** Overline `EMERGENCY ACCESS // ACCEPTED`. Title: the other person. Field Rows: `WAITING PERIOD`, `VAULTS`, and, once asked, `OPENS` (`release_at`). Then what the person can do:

| Whose | State | Actions |
|---|---|---|
| Your contact | `invited`, `accepted` | `END IT` (critical text) |
| Your contact | `requested` | X3 row 4's block is this screen's one yellow, at the top of the detail, with the solid `STOP IT` here. The detail adds the line "They open your vaults 2026.11.20 14:00 unless you stop it." and `END IT` (critical text) |
| Your contact | `released` | `END IT`. Its Question says: "They already opened your vaults. Ending it stops new access, and you should change what matters." |
| They trust you | `invited` | `ACCEPT` (the detail's primary) and `DECLINE` (text) |
| They trust you | `accepted` | `ASK FOR ACCESS` (secondary). A Question says the wait starts and they are told |
| They trust you | `requested` | One line: "It opens 2026.11.20 14:00." |
| They trust you | `ready` | `OPEN THEIR VAULTS` (primary). A toast: "alice's vaults are open to read, in the sidebar" |

Then `WHAT HAPPENED 05`: one `LogRow` per step.

**Add an emergency contact** (a Form). Select "Who" (only people whose fingerprint you compared). Select "Waiting period" (1, 2, 3, 7, 14, 30 days; hint "How long you have to stop it after they ask."). Checkboxes "Which vaults". Caption: "The vaults you pick are sealed to their key now. The server hands them over only after they ask and the wait runs out." Primary `ASK THEM` (gate); on a phone `FloatButton extended` "Ask them".

**Phone.** The list is the tab's first screen; a grant pushes its detail. On a phone the request is the strip; on the grant's own screen the strip's action is `STOP IT`. `ACCEPT` and `OPEN THEIR VAULTS` sit at the end of the detail bottom row as `FloatButton extended`; `DECLINE` and `END IT` are text buttons in the content.

**States.** *Nobody compared yet:* in the Form, "Only someone whose fingerprint you compared can be an emergency contact." with `OPEN PEOPLE`. *None:* Empty State, `EMERGENCY // 00`, "No emergency contacts." *Offline:* actions that need the server are disabled with their reason.

**Keeps / changes.** Keeps the grant states and every step. Changes one long section into list + detail, and puts a request where it cannot be missed (R12).

**Data.** `EmergencyView` (`mine`, `other`, `state`, `wait_days`, `vaults`, `release_at`, `history`).

**Showing it.** `desktop-sharing-emergency-add`, `-emergency-requested`.

---

### A1 Requests

**Job.** Let the person say yes or no to something that asks for access, after seeing exactly what it is. The frames draw one review (Mobile / 11, Desktop / 09) with details the requests do not carry. This brief gives the real kinds and every state.

**Entry.** `REVIEW` on a needs-you ([X3](#x3-needs-you)). A review never opens by itself.

**Layout.** The Review of 3.5: Unicron's `ApprovalSheet` (#51) as a sheet on a phone and a review 560 dialog on desktop. Header as drawn: overline, title, close. Then Field Rows, one sentence, and two buttons: the no (secondary) and the yes (primary).

| Request | Overline | Title | Field Rows | Matching | The yes | The no |
|---|---|---|---|---|---|---|
| A passkey request | `SIGN-IN REQUEST // 01:40 LEFT` | the request's `text` ("Sign in to github.com as kestrel04") | `BROWSER` (`browser`) | none | `APPROVE WITH TOUCH ID`, or `APPROVE` (by the gate's route) | `DECLINE` |
| Browser pairing | `PAIRING REQUEST // 01:40 LEFT` | "Pair Chrome on Linux?" (`name`) | `BROWSER` (`name`), `KIND` (Chromium or Firefox) | compare: the `code` in `DigitGroups`, with "Approve only if the Lockdown extension in your browser shows this code." | `THEY MATCH` (gate) | `CODES DIFFER` |
| Add a device ([T2](#t2-devices)) | `NEW DEVICE // 09:12 LEFT` | "Add {device_name}?" | none | compare: six digits | `THEY MATCH` (gate) | `THEY DON'T MATCH` |
| A device asks (when the core sends these) | `DEVICE REQUEST` | its what and who | where, when | enter: the digits the other side shows | `APPROVE` (gate) | `DENY`, and the text action `THIS WASN'T ME` |

The pairing review ends with one sentence: "A paired browser can ask to fill the sign-ins, codes and cards on this computer. It never sees your vault."

**What the frame shows that is left out:** `ACCOUNT`, `DEVICE`, `NEAR`, `TIME`, "00:40 ago", and "Deny, and Lockdown locks this login". No request carries them, and the lock-on-deny does not exist (app spec question 6).

**States.**

| State | What shows |
|---|---|
| Just opened | The yes is disabled for the component's arming moment, and shows that it is about to work |
| Time running | The overline counts down. A segmented rule under the header empties (#29). Critical in the last 20 seconds |
| Ran out while open | The body is replaced by "This request ran out." One button: `CLOSE` |
| The gate asks | The gate opens over the review ([X5](#x5-confirmations-the-gate-and-lock)). Cancelling it returns to the review; nothing was approved |
| Working | The yes keeps its label and shows its spinner; the no is disabled, with "Waiting for the answer" under it (#37) |
| The answer failed | A compact critical `Banner` in the review with the core's sentence |
| Closed with the close button or Escape | Nothing is decided. The request keeps waiting in the needs-you until it runs out |
| A second request is waiting | It stays in the needs-you. It never opens by itself after the first |
| Answered | A toast: "Approved: Sign in to github.com as kestrel04" · "Declined: …" · "Paired Chrome on Linux" |

**Keys and screen reader.** Focus starts on the title, never on the yes. Tab order: the no, then the yes. Escape closes and decides nothing. The digits are read one by one. The time left is spoken at arrival and at 30 seconds.

**Keeps / changes.** Keeps both polls, the answers, the gate, D156's and D208's words. Changes: two plain dialogs become `ApprovalSheet`; closing no longer declines (today it does); nothing opens by itself. Q3 in section 6.

**Data.** `PasskeyApproval`, `PendingPairing`, `LinkView` (`sas`, `device_name`, `expires_at`), `PendingApproval`, `ApprovalRoute`.

**Showing it.** `desktop-approval-passkey`, `desktop-approval-browser-pairing`, `desktop-approval-sheet-seam`, `desktop-devices-add-compare`, each at 390 and 1440.

---

### T0 The Settings frame

**Job.** Hold every setting and every account-level place in one frame with a list of sections, so nothing hides in a long scroll.

**Entry.** Desktop: `Settings` at the foot of the sidebar; ⌘, or Ctrl+,. Phone: the profile button. Quick access: GO TO → a section. Any `OPEN` that names a section lands on it.

**The frame** is Unicron's `SettingsFrame` (#13): a section list of 204 px, one content column up to 720 px, overline groups (Lockdown has 14 sections, so it groups them), a section head of a title and one line, and "Find a setting" at the top of the section list (from ten sections up).

| Group | Sections | Brief |
|---|---|---|
| `THIS MAC` (or `THIS PC`, `THIS BROWSER`: the device's real kind) | This Mac · Browsers · Quick access · Appearance | [T1](#t1-this-mac-and-security), [T6](#t6-browsers-quick-access-appearance-and-codes) |
| `ACCOUNT` | Devices · Recovery · Status · Server | [T2](#t2-devices) to [T5](#t5-server) |
| `VAULT` | Import and export · Backups · Email aliases · Codes · Security checks | [T6](#t6-browsers-quick-access-appearance-and-codes) to [T9](#t9-email-aliases-and-security-checks) |
| `LOCKDOWN` | About | [T10](#t10-about-updates-and-developer-tools) |

**Desktop.** Breadcrumb `SETTINGS // THIS MAC`. The section list's Nav Items under the four group labels; the current one is marked. A section with something waiting shows a mark: Devices when a device is new, Recovery when the kit is untested, About when an update is ready. The content is the section head (title, one line: "This Mac" / "How Lockdown locks and copies on this computer.") and then the section's groups, one under another.

The first section, **This Mac**, is the drawn page in one column: Security, then Passkeys, then Devices, then Account (Desktop / 12 draws two columns; 6.3).

**Phone.** As Mobile / 16: top bar with back, "Settings" and the `locked` Float Button ([X5](#x5-confirmations-the-gate-and-lock)); then the drawn groups (Security, Passkeys, Devices). Below them, "Find a setting", a Section Header `ALL SETTINGS 13` and the other sections as Nav Items under the same group labels. Each pushes its screen. A section with a primary (Backups when off, Server's move) puts it at the end of the detail bottom row (#2).

**Medium.** The section list, then the section pushed.

**How a setting behaves** (cross-app §5).

- Up to four short choices: single-choice chips in the row (Density, Theme). Picking one saves at once.
- Choices that each need a sentence: `RadioRow`s shown in the section (Reveal).
- Five or more: `CHANGE`, opening a menu (a sheet on a phone) with the current one marked (Auto-lock, Clipboard, How often, Keep).
- A switch is a Toggle Row. It saves at once.
- Nothing has a Save button unless it holds typed text (a name, an address, a password). Then the button sits with that field.
- Saving is silent. A save that fails puts the control back to its old value, with one critical line under the row in the core's words.
- A change that needs the gate asks first (Include crown jewels, revoke, export).

**Web vault.** Four sections: This browser · Appearance · Devices · Server (its "This server" part only). The others do not exist there and are not listed.

**Keys and screen reader.** The section list is a `nav` named "Settings sections". The section's title is the content's `h2`. Up and Down move in the list; Enter opens.

**Keeps / changes.** Keeps every setting and its call. Changes one scroll of cards into sections; moves Devices, Recovery and Status in from the sidebar; moves the three security-check settings in from the Security screen (R13).

**Showing it.** `desktop-settings`, `desktop-settings-compact`, `web-settings`, at 390 and 1440.

---

### T1 This Mac and Security

**Job.** The settings a person changes most, on the page the frame draws.

**Entry.** Settings opens here.

**Rows.** The frame draws the first of each group. The rest are added in the same groups.

| Group | Row | Value and data | Control |
|---|---|---|---|
| `SECURITY` | `AUTO-LOCK` (drawn) | "After 5 minutes" (`idle_lock_secs`) | `CHANGE`: 1, 5, 10, 30 minutes · 1 hour · 4 hours · Never (no Never on the web) |
| | Toggle Row "Lock when the window is out of view" | `hidden_lock_secs`. Description: "After 5 minutes." | the switch |
| | Toggle Row "Touch ID" or "Windows Hello" (drawn) | Shown only where quick unlock works (`QuickUnlock.available`). Description: "Opens the vault. Lockdown still asks for your master password at each start and every 14 days." Where it does not work yet, a read-only Field Row with the core's `why` in its place | the switch |
| | `APPROVALS` | Read only: "Touch ID", "Master password" or "This window" (`ApprovalRoute.method`). Description: today's sentence for that route | — |
| | `CLIPBOARD` (drawn) | "Clears after 30 s" (`clipboard_clear_secs`). Description: "Cleared only if the clipboard still holds what Lockdown copied." | `CHANGE`: 10, 20, 30, 45, 60, 90 seconds |
| | `REVEAL` | Two `RadioRow`s in the section, with today's sentences: "Hold to reveal" ("Hold shows a value only while you press; release hides it.") and "Tap to reveal" ("Tap shows it until you tap again or 30 seconds pass, for anyone who cannot hold a pointer still.") (`reveal`, D97) | the radios |
| | `YOUR NAME` | The name on the lock screen (`Probe.name`) | `CHANGE`: a name prompt. Hint: "Shown when Lockdown is locked. It stays on this computer." |
| `PASSKEYS` | Toggle Row "Offer Lockdown's passkeys in browsers" | `browser_passkeys`. Description: "A paired browser offers the passkeys in Lockdown and can save new ones here." The frame's "Lockdown as passkey provider" is the system-wide provider, which is deferred (D122); this is the switch that exists | the switch |
| `DEVICES 03` (drawn) | The first three devices, this one first | As [T2](#t2-devices). The header's action `ALL` opens Devices | — |
| `ACCOUNT` (drawn) | `RECOVERY KIT` | "Tested 2026.10.01", "Made, not tested" or "None yet". Action `OPEN` (Recovery). The frame's `PRINT` cannot be built: a kit is shown once and never kept | — |
| | `OTHER SESSIONS` | "2 others". Action `END ALL`, with a Question. This is the frame's "Sign out everywhere"; the words say "other" because this device stays signed in | — |

One caption under Security: "The vault also locks when this computer wakes from sleep."

**Web vault ("This browser").** Auto-lock, the out-of-view switch ("this tab"), Clipboard (with the web's sentence about the page), Reveal. Then a group `THIS WEB VAULT`: a Field Row `SIGNED IN AS` (the login and the server's host), the trust note as a caption (D180), and a secondary button `SIGN OUT OF THIS TAB`.

**States.** *A local account:* the Account group shows the kit row only. *Checking what this computer offers:* the Approvals value reads "Checking…".

**Keeps / changes.** Keeps `useSettings().update`, the choices, the words. Changes native selects and toggle groups into Field Rows with menus and RadioRows.

**Data.** `Settings`, `LockState`, `QuickUnlock`, `ApprovalRoute`, `Probe.name`, `DeviceInfo`, `SessionView`, `Status.recovery`.

**Showing it.** `desktop-settings`, `web-settings`.

---

### T2 Devices

**Job.** See every device that can open the vault, add one, and cut one off. Answers R14 for this screen.

**Entry.** Settings // Devices; `ALL` on This Mac; a `new_sign_in` finding; the quantum-safe row in Health; the web link `#/devices`.

**Content.**

| Section | Rows | Actions |
|---|---|---|
| `DEVICES 03` | Field Row per device. Label: its name. Value: "Now" for this device, as drawn, or its last use from its session ("Today 09:02"), or "Added 2026.03.11" when it has no live session. Description: the platform, cased (macOS, iOS, Windows, Linux). `Badge`: `THIS DEVICE`, or `REVOKED 2026.10.02` | `REVOKE` (the frame's "Remove") on a live device that is not this one. A Question with today's words ("A revocation never comes back."), then the gate |
| Under the list | A secondary button `ADD DEVICE` | Opens the flow below |
| `SIGNED IN 04` | Field Row per session. Label: the device. Value: "last used Today 09:02". Description: `from 203.0.113.7 // signed in 2026.11.01`. `Badge` `THIS DEVICE` | `END` (a Question; no gate). Header action `END ALL OTHERS` |
| `SECURITY KEYS 01` | Caption: "A new device asks for one of these after your password." Field Row per key: its name; "added 2026.08.14 // last used NOV 02", or "not used yet" | `REMOVE` (gate). Header action `ADD KEY`, which opens the server's page in the browser; a toast says to come back |

Device ids and session ids sit in a collapsible `DETAILS` at the foot.

**Add a device.**

1. A review 560 dialog (a sheet on a phone). Title "Add a device". One sentence: "On the new device, choose "I already use Lockdown", then scan this code or type the one under it. It works once, for ten minutes." A `QrCode`. The code in `DigitGroups` with `COPY`. A segmented rule for the time left.
2. When the new device joins, the dialog becomes the compare review of [A1](#a1-requests): six digits, `THEY MATCH`, `THEY DON'T MATCH`.
3. A toast with the core's lines.

**States.** *Only this device:* under the list, one line: "Only this device. A second device is what gets you back in when this one is lost." *A local account:* Signed in and Security keys are not drawn; `ADD DEVICE` shows one sentence and `SET UP SERVER`. *Arriving with a device named:* that row is selected and scrolled into view. *Web vault:* Devices and Signed in.

**Keeps / changes.** Keeps `client.devices()`, revoke, the link calls, sessions, security keys. Changes: last-use comes from the session list; platform names are cased; ids move into Details.

**Data.** `DeviceInfo`, `SessionView`, `SecurityKeyInfo`, `LinkView`.

**Showing it.** `desktop-devices`, `-only-this`, `-revoke`, `-add`, `-add-compare`, `-end-session`, `-from-pq`, `web-devices`.

---

### T3 Recovery

**Job.** Make sure the person can get back in: make the kit, prove it works, and leave directions for a bad day.

**Entry.** Settings // Recovery; the kit row on This Mac; a Protections row in Health; a reminder ([X3](#x3-needs-you)). Not in the web vault.

**Rows.**

| Label | Value | Action |
|---|---|---|
| `RECOVERY KIT` | "None yet", "Made, not tested" or "Tested 2026.10.01" | `NEW KIT`. When a kit exists it asks first: "Your old kit page stops working." Then the master password (the gate), then the kit page |
| `RECOVERY DRILL` | "Passed 2026.10.01", or "Not run yet" | `RUN DRILL`: a Form with `SecretField`s "Secret Key" and "Recovery code", an optional "Master password", and a Toggle Row "Record a passing check as the drill". Primary `CHECK KIT` |
| `MASTER PASSWORD REMINDER` | "Every 14 days" (only where unlocking does not ask for it) | `CHANGE` |
| `EMERGENCY SHEET` | "One page for a future you. No secrets on it." | `OPEN`: the print page |
| `EMERGENCY ACCESS` | "2 contacts" | `OPEN` ([S5](#s5-emergency-access)) |

Then `WHAT THE DRILL CHECKS 04`: one row per check the core lists (the kit, the Secret Key kept here, each emergency contact's keys, the crown jewels they would get): its `words` and a `Badge` `OK` or `CHECK`.

**The kit page, shown once.** A Viewer (viewer 960; full screen on a phone). Overline `RECOVERY KIT // SHOWN ONCE`. Title "Your recovery kit". One sentence: "Shown once and never kept. Print it, save it as a file or write it down." The Secret Key and the recovery code in `LargeTypeView`'s print variant. A collapsible "The page as text". Secondary `PRINT` and `SAVE AS PDF…`. Primary `I HAVE IT`. The window is capture-protected. The printed page is black on white and prints alone.

**The emergency sheet.** The same dialog shape: the core's title, intro, sections and blank lines. `PRINT` and `DONE`.

**States.** *The drill fails:* the Form stays, with the core's sentence under the field it concerns. *The drill passes:* a toast with the core's lines.

**Keeps / changes.** Keeps the kit and drill calls, the reminders, the print path. Changes cards into rows; the stale "later" on trusted contacts goes (R5).

**Data.** `Status.recovery`, `DrillReminder`, `PasswordReminder`, `DrillCheck`, `OncePage`, `EmergencySheet`, `EmergencyView`.

**Showing it.** `desktop-recovery`, `-drill`, `-drill-failed`, `-kit-replace`, `-emergency-sheet`.

---

### T4 Status

**Job.** Prove "locked, even from us" on demand, show whether sync is healthy, and keep support's facts one step away. Answers R14 and R19.

**Entry.** Settings // Status; the status line when sync has trouble.

**Content.**

| Section | Rows | Actions |
|---|---|---|
| `LOCKED, EVEN FROM US` (D95) | One Field Row per proof, each with a `Badge` `VERIFIED` or `NOT YET`: `MASTER PASSWORD` ("Never leaves this computer.") · `SECRET KEY` ("Made here. The server has never seen it.", or "No recovery kit yet.") · `VAULT HISTORY` ("Signed by your devices") · `PUBLIC LOG` ("Checked Today 09:40") · `LOG MIRRORS` ("Other servers agree") | Header action `CHECK NOW` (secondary). A pass updates the values and badges, with no message. A failure is a critical `Banner` under the header with the core's words and what to do |
| `ACCOUNT AND SYNC` | `SERVER` (the host) · `LOGIN` · `LAST SYNC` · `SESSION` ("until 2026.11.14 02:00") | Header action `SYNC NOW` (text) |
| `THIS DEVICE` | `NAME` · `PERSONA` (the read-only persona, moved from the sidebar) · `DEVICES` ("3 // 1 revoked") · `ITEMS` | none |
| `DETAILS` (collapsible, closed) | A `MetaList`: identity folder, profile id, device id, vault id, head hash and number, public log entries, mirror answers, sync numbers. Then, when there are any, `HELD BACK UNTIL THEY VERIFY` with one line per record (D574) | none |

No solid primary in the content.

**States.**

| State | What shows |
|---|---|
| This device must sign in again | A critical `Banner` at the top with the core's `message` and `SIGN IN` (the Banner of [X2](#x2-status-line-status-strip-and-toasts)). That opens a Form: Server, Login name, Master password, and Secret Key only when a kit exists |
| This device was revoked | A critical `Banner` with the core's sentence. No log-in |
| A split view | A critical `Banner` with D328's whole sentence |
| No account | Account and sync holds one sentence and two secondary buttons, `REGISTER` and `SIGN IN`, each a Form. Registering without a Secret Key is a third Form with the Checkbox "I understand my password alone protects this account." |
| A local account | No server words. One line: "Your vault is kept on this computer only." and `SET UP SYNC` (Settings // Server) |

**Keeps / changes.** Keeps the proofs, `transparency`, sync, the account forms. Changes: ids, paths and hashes go into Details (R14); one of the two filled buttons goes (R19).

**Data.** `Status`, `AccountStatus`, `TransparencyView`, `MirrorCheck`, `PersonaInfo`.

**Showing it.** `desktop-status`, `-checked`, `-check-failed`, `-no-account`, `-register`, `-split`, `-local`, `-revoked`.

---

### T5 Server

**Job.** Say where the vault lives, and move it to a server the person trusts.

**Entry.** Settings // Server; `SET UP SERVER` or `SET UP SYNC` from Sharing, Devices or Status.

**Content.**

1. A Field Row `YOUR VAULT`: "On this computer only", or "Syncs with sync.example.com". A text action `LEARN MORE` opens a question 480 dialog with today's four paragraphs.
2. `SERVERS FOUND 02`: one `RadioRow` per server discovery found. Label: its host. Description: where it was found ("On your network"), its state ("Ready", "Can't reach it", "Needs https", "Not a Lockdown server", "This looks like Vaultwarden or Bitwarden", "Its key changed"), and "in use" for the current one. Only a ready one can be chosen. Text actions `LOOK AGAIN` and `TYPE ADDRESS` (a Text Field "Server address" and `CHECK`).
3. Choosing one opens a Review (an `ApprovalSheet` with `matching="none"`, review 560; a sheet on a phone): title "Use sync.example.com?"; Field Rows `ADDRESS`, `FOUND`, `SERVER KEY` (six groups in `DigitGroups size="sm"`), and `POLICY` when an organization set the key; one sentence, "Only continue if this is a server you or someone you trust runs."; then `CANCEL` and `USE THIS SERVER`.
4. For a vault on this computer only, a Form follows: "Move your vault to sync.example.com". Text Field "Login on this server". `SecretField` "Master password". Caption: "Moving copies your vault and its signed history. Nothing on this computer is lost." Primary `MOVE MY VAULT` (on a phone, at the end of the detail bottom row as `FloatButton extended`). While it copies, the Form is read-only and a live line reads `COPYING YOUR VAULT`. Then one sentence and `DONE`.
5. **This server** (when the account is on one; also in the web vault): a Field Row `RESTORE DRILL` with the server's own words and a `Badge` (`PASSED`, `NOT REPORTED`). `LOG MIRRORS 02`: one row per mirror with what it said. A multiline Text Field "Your own mirrors" (hint "One address per line, up to eight.") with `SAVE MIRRORS`.

**States.** *Nothing found:* "No Lockdown server found on this computer or your network." *An organization locked the choice:* the list shows that one server and no way to type another. *A split view:* the critical `Banner` of [T4](#t4-status).

**Keeps / changes.** Keeps discovery, the key confirmation, the move. Changes a radio list in a card into `RadioRow`s.

**Data.** `Candidate` (`address`, `sources`, `state`, `fingerprint`, `policy_key`, `locked`, `in_use`), `RestoreDrillView`, `MirrorsView`.

**Showing it.** `desktop-settings-server`, `-server-local`, `-server-move`.

---

### T6 Browsers, Quick access, Appearance and Codes

Four short sections.

**Browsers.**

- A Field Row `EXTENSION`: "Can reach this app", or "Can't reach this app: {problem}". When the core reports how it checks the caller, that sentence is the description; if every browser was refused, it is a critical `Banner` instead.
- `BROWSERS ON THIS COMPUTER 03`: one row per browser. A `Badge` `CONNECTED`, or the action `CONNECT`. Header action `CONNECT ALL` when more than one is not connected.
- `PAIRED 02`: one row per paired browser: its name, "Paired 2026.10.02", and `REMOVE` (a Question).

**Quick access.**

- A Toggle Row "Open quick access from anywhere", with the shortcut as a `Kbd` in its label (`HotkeyStatus.label`). When this computer will not give the shortcut, the core's `problem` is the description, in critical text.
- Caption: "⌘K inside Lockdown opens it too."
- A collapsible `DETAILS` with one read-only row: what the core keeps out of swap (`MemoryReport`).

**Appearance.**

- A Field Row `THEME` with single-choice chips `SYSTEM` · `STONE` · `GRAPHITE` (cross-app §5). Tooltips: Stone "Light", Graphite "Dark", System "Follows your device's light or dark setting." The change applies to the whole app at once. It is a choice stored on this device (1.3), not in `settings.cbor`: the desktop keeps it in `next-themes`' store; the web vault keeps it in local storage and `apps/web/src/theme.ts` applies it at start, with no inline script. The extension keeps following the browser.
- A Field Row `DENSITY` with chips `COMFORTABLE` · `COMPACT` (D92). Description: "Compact fits more on the screen." Compact switches list rows to the compact size (#21) and the desktop gutter to 24 px.

**Codes.** One Toggle Row "Correct for a wrong clock", with today's sentence as its description.

**Web vault.** Appearance, with both rows.

**Keeps / changes.** Keeps every call. The passkey offer switch moves to This Mac ([T1](#t1-this-mac-and-security)). Adds the Theme row (a device setting, no core field).

**Data.** `EndpointStatus`, `PairedBrowser`, `HotkeyStatus`, `MemoryReport`, `Settings.density`, `Settings.code_clock_correction`; the theme from the device's store.

**Showing it.** `desktop-settings`, `desktop-settings-browsers-refused`, `desktop-settings-compact`, plus a new state for each theme choice.

---

### T7 Import and export

**Job.** Bring everything in from another app, and take everything out, seeing what the file holds before anything happens.

**Entry.** Settings // Import and export: two Field Rows, `IMPORT` ("From another app or a backup", action `IMPORT…`) and `EXPORT` ("One file of your vault", action `EXPORT…`). First run offers import ([F2](#f2-first-run)). Backups offers restore ([T8](#t8-backups)). Not in the web vault.

**Import.** A Form in steps. The overline counts them: `IMPORT // STEP 01 // 03`.

| Step | Content | Primary |
|---|---|---|
| 1. Choose | Select "Where is it from?" (first: "Let Lockdown tell from the file"). Select "Into which vault". `CHOOSE FILE`, then the file as a `FileChip`. Caption: "Once it's in, delete the exported file. It holds your passwords in plain text." | `CHECK FILE` |
| 1b. Unlock (only when the file has its own password) | `SecretField` "The file's password", with the hint for that kind of file | `OPEN FILE` |
| 2. What it holds | Title: the core's summary ("248 items in this file: 240 new, 8 already here."). `WHAT THE FILE HOLDS`: one row per kind (`142 × Login`), then lines for attached files and crown jewels. `WHAT CAN'T COME ALONG 03`: the core's notes; the first 8, then `SHOW ALL 14` | `BRING IN 240 ITEMS`, or disabled with its reason under it, "Nothing to bring in" (#37) |
| 3. Done | Title: the report in one sentence. Caption: "You can delete the file you imported now." A text action `FIND DUPLICATES` ([V3](#v3-possible-duplicates)) | `DONE` |

While the core works, the step shows one live line ("Checking the file…", "Bringing it in…"), and the primary keeps its label with its spinner. A file the core refuses shows its reason in a compact critical `Banner`. A wrong password shows under the field.

**Restore from a backup** is the same Form, entered at step 1b or 2, with the overline `RESTORE // 2026.11.13 09:00`.

**Export.** One Form.

1. Select "What to export" (Every vault, or one).
2. `RadioRow`s "Kind of file", with today's five choices and their sentences, the recommended one first; a sixth, a file locked to a public key, where the build has it.
3. `WHAT THE FILE WILL HOLD`: the core's one-line summary; the crown jewels left out, by name; a list `NOT IN THIS KIND OF FILE`.
4. What that kind needs: a password twice (two `SecretField`s; "Use at least 8 characters."); or public keys (a multiline field); or, for an unprotected file, a warning `Banner` and the Checkbox "I understand this file won't be protected: anyone who gets it can read every password in it."
5. Primary `CHOOSE WHERE TO SAVE…` (gate). The OS dialog opens. Then a toast: "Saved to {folder}".

**Phone.** Full-screen steps; back goes one step.

**Keeps / changes.** Keeps the wizard's steps, the preview, the gate, D121, D142. Changes native selects into `RadioRow`s where the choice needs its sentence.

**Data.** `ImportFormatView`, `ImportPreview`, `ImportReport`, `ExportPreview`, `ExportChoice`.

**Showing it.** `desktop-settings-import`, `desktop-settings-export`, `desktop-settings-backup-restore`, `desktop-first-run-import`.

---

### T8 Backups

**Job.** Keep locked copies of the vault on a schedule, and show at a glance that they are still being made.

**Entry.** Settings // Backups; the status line when one fails; the Backups row in Health. Not in the web vault.

**When backups are off.** A short Form in the section.

- Field Row `FOLDER`: "None chosen yet", with `CHOOSE…`, which opens the OS dialog.
- Field Row `HOW OFTEN`: every hour, 6 hours, 12 hours, day or week (`CHANGE`, a menu).
- Field Row `KEEP`: the newest 3, 5, 10, 20 or 50 (`CHANGE`, a menu).
- Two `SecretField`s for the backup password. Hint: "You'll need it to restore on another computer."
- The section's one primary: `TURN ON BACKUPS` (gate). On a phone it sits at the end of the detail bottom row as `FloatButton extended`.

**When they are on.**

| Row | Value | Action |
|---|---|---|
| `BACKUPS` | The core's status sentence | `BACK UP NOW` (secondary) |
| `LAST BACKUP` | When, and when the next is due | none |
| Toggle Row "Include crown jewels" | D564's sentence for on or off. Under it, when it applies, D565's line: "Your next backup will be the first to include your 4 crown jewels." | Asks first, both ways (gate, D563) |
| `FOLDER`, `HOW OFTEN`, `KEEP` | As set | `CHOOSE…`, `CHANGE` |
| `BACKUP PASSWORD` | "Set" | `CHANGE…`: a Form (form 640) |
| `IN THE FOLDER 10` | One row per file: `2026.11.13 09:00 // 1.2 MB` | `RESTORE…` ([T7](#t7-import-and-export)) |

At the foot, a critical text button `TURN OFF BACKUPS`. Its Question (question 480, with the child of LA3) holds a Checkbox "Also forget the backup password on this computer" and says the files stay where they are.

**States.** *The last try failed:* the critical `Banner` of [X2](#x2-status-line-status-strip-and-toasts) at the top of the section: "The last backup didn't work." with the core's reason and `BACK UP NOW`. *Checking:* skeleton rows.

**Keeps / changes.** Keeps every backup call and D138, D563 to D565. Changes one long form into rows that save by themselves once backups are on.

**Data.** `BackupStatus`, `BackupFile`, `Chosen`.

**Showing it.** `desktop-settings-backups-off`, `-backups-crown-waiting`, `-backups-crown-off`, `desktop-backup-late`.

---

### T9 Email aliases and Security checks

**Email aliases.** Not in the web vault.

- One caption: "Give each site its own forwarding address from an alias service you use."
- `SERVICES 01`: one row per service set up: its name, `12 aliases made`, its domain. `REMOVE` (a Question; the service's key goes to Recently deleted).
- A secondary button `ADD SERVICE`: a Form with a Select of services, a `SecretField` "API key", "Your domain" (asked only where the service takes one) and "Your own server" (only where it can be self-hosted). Primary `SET IT UP`. A toast: "Its key is kept as a protected item".
- A Toggle Row "Watch my aliases for data breaches". Description: today's sentence. Disabled when there is no account, with its reason under it: "This needs an account." (#37).

**Security checks.** Moved here from the Security screen (R13).

- One caption: "Weak and reused passwords, two-step sign-in and look-alike websites are worked out on this computer. Nothing about them leaves it."
- A Toggle Row "Check my passwords against known data breaches", with today's sentence about the five characters.
- A Field Row `BREACH LIST`: "The public Pwned Passwords list", or the address set. `CHANGE` opens a Form (form 640) with one Text Field and today's hint.
- A Toggle Row "Find each site's change-password page before opening it", with today's sentence.

**Keeps / changes.** Keeps every call and sentence. Changes where the three check settings live.

**Data.** `AliasOverview`, `MonitoringView`, `Settings.breach_check`, `breach_endpoint`, `change_password_check`.

---

### T10 About, updates and developer tools

**About.** Unicron's `UpdateStatusRow` and `AutoCheckSwitch`, in the Field Row and Toggle Row look, under one group `THIS APP`. They carry the version, the channel, one status line, `CHECK FOR UPDATES`, `RESTART TO UPDATE` when one is ready, `RELOAD APP`, and "Get it from GitHub" where this copy cannot replace itself (D688). The switch reads "Check for updates automatically". The restart note stays: "Restarting locks Lockdown." While an update is ready, the way into Settings carries a mark ([X2](#x2-status-line-status-strip-and-toasts)); there is no toast, strip or status-line button for it (cross-app §3, Q11). A check someone asked for (the macOS menu) answers in About's status line. Not in the web vault.

**The demo** (development builds). While the demo is open, a compact info `Banner` is pinned above the status line on desktop and under the top row on a phone: "You're exploring the demo. Nothing here is real." Its action: `LEAVE THE DEMO`. It is on every screen, pushed screens too, and cannot be dismissed.

**Developer reset** (development builds). A Question, question 480, with a child (LA3): "Reset Lockdown on this computer?" The body lists what will be erased, from the shell's own plan. A Text Field: typing `reset` arms the destructive button `ERASE AND RESTART`.

**Keeps / changes.** Keeps the update kit and the devtools seams. Changes the look, and moves the restart row from the sidebar footer to here.

**Showing it.** `desktop-devtools-demo`, `desktop-devtools-reset`, `desktop-devtools-reset-restarting`.

---

### F1 Unlock states and errors

**Job.** Open the vault, and say plainly why it will not open when it will not.

**Entry.** Lockdown starts locked. Any lock returns here.

**Layout.** The focus frame, as Mobile / 13 and Desktop / 10. Plain ground behind it. The washed shell with skeleton rows is no longer drawn (changes the second half of D107; Q15).

**What is true today** (the app spec has the reasons): the master password field and a working `UNLOCK` are the screen. The fingerprint button is the primary only on a build where quick unlock works.

| Part | Content | Data |
|---|---|---|
| Overline | `LOCKED // IDLE 05:00` (idle, with the timer that fired) · `LOCKED // OUT OF VIEW` · `LOCKED // SLEEP` · `LOCKED`. The person's name follows when one is set: `// SAM` | `LockState.reason`, `idle_timeout_secs`, `Probe.name` |
| Title | "Lockdown is locked." | |
| Sentence | "Your vault is encrypted on this Mac. Your master password opens it." No vault names: nothing readable shows while locked | |
| Field | `SecretField` in edit mode, "Master password", with Show. Focused | |
| Primary | `UNLOCK`. On a phone, the primary Float Button with `unlocked`, named "Unlock" | |
| Under it | A text button: `FORGOT YOUR PASSWORD? USE YOUR RECOVERY KIT` ([F4](#f4-existing-installs-and-a-forgotten-password)) | |

**States.**

| State | What shows |
|---|---|
| Caps Lock on | A compact info `Banner` under the field: "Caps Lock is on." |
| Working | `UNLOCK` keeps its label and shows its spinner |
| Wrong password | Under the field: "That isn't the master password." After three tries the text button reads `STILL NOT IT? USE YOUR RECOVERY KIT` |
| Locked by three wrong tries at the gate | The sentence is replaced by: "The password was wrong three times, so the vault locked." |
| Quick unlock exists but is not ready | A secondary button `UNLOCK WITH TOUCH ID`, disabled, with the core's `why` as a caption under it; it stays focusable (#37) |
| Quick unlock works | That button is the primary, as drawn, and the OS prompt opens once by itself. `UNLOCK` stays as the secondary for the typed password |
| Starting | The lockup and a skeleton bar |
| Lockdown cannot start, or cannot open the vault | `EmptyState tone="critical"`: "Lockdown can't start.", the core's sentence, `TRY AGAIN` |
| An identity exists that does not list this device | Title "This device isn't enrolled yet.", then today's paragraph. No action |
| A join stopped part way | [F3](#f3-i-already-use-lockdown) opens instead |
| A device that opens with its own key | Sentence: "This device opens it with its own key." Primary `UNLOCK`. No field |

**Keys and screen reader.** Focus is in the field. Enter unlocks. The error is announced. Nothing behind the screen is reachable.

**Keeps / changes.** Keeps `probe`, the lock reasons, the tries, the kit link. Changes the name as a heading into the overline; drops the wash.

**Data.** `Probe`, `LockState`, `QuickUnlock`.

**Showing it.** `desktop-unlock-locked`, `-idle`, `-error`, `-starting`, `-cant-start`, `-not-enrolled`, `desktop-locked-wash-narrow`.

---

### F2 First run

**Job.** Take a person from nothing to an open vault, one question per screen, with no server words.

**Entry.** Lockdown starts with nothing on this computer.

**Layout.** The focus frame for every screen. Overline: the step folio. Title in `type-title`. One sentence, with a text button `LEARN MORE` that opens a question 480 dialog of short paragraphs and `GOT IT` (D94). Controls. Then buttons, full column width, labeled at every width: one primary, then a secondary, then a text button. This is the project's first-run plan (`first-run-plan-doc39.md` §1.9) in the new parts; its words are kept.

| Screen | Folio | Title | Controls | Primary | Others |
|---|---|---|---|---|---|
| Welcome | none | "Every way you sign in. Locked down, even from us." | When discovery found a server: a compact info `Banner`, "We found a Lockdown server on your network: sync.example.com" | `NEW VAULT` | `I ALREADY USE LOCKDOWN` (secondary). In development builds, the text button `EXPLORE DEMO` |
| Master password | `STEP 01 // 04` | "Choose your master password" | Text Field "Your name". `SecretField` "Master password" with a 3-segment strength rule and the core's word. `SecretField` "Type it again". Caption: "If you forget it, only your recovery kit gets you back in." | `CREATE MY VAULT` (it keeps its label while working) | `BACK` |
| Recovery kit | `STEP 02 // 04` | "Save your recovery kit" | The Secret Key and the recovery code in `LargeTypeView`. Secondary buttons `SAVE AS PDF` and `PRINT`. Checkbox "I saved, printed or wrote down the kit" | `CONTINUE`, enabled once the box is ticked | none |
| Quick unlock (only where the computer has it) | `STEP 03 // 04` | "Unlock with Touch ID?" | Caption: "You can change this later in Settings." | `USE TOUCH ID`. Disabled with the core's reason where it does not work yet | `NOT NOW` |
| Bring your passwords | `STEP 04 // 04` | "Bring your passwords" | Nav Items, one per app the build can import from, then "Other apps and authenticator files". Each opens Import ([T7](#t7-import-and-export)) with that app chosen. After one: "248 items brought in." | `CONTINUE` | `NOT NOW` |
| The proof (D95) | none | "Locked, even from us" | Three lines, each with a `checkmark`: the master password never leaves this computer; Lockdown has never seen the Secret Key; the vault's history is signed here | `OPEN VAULT` | none |

The folio counts three steps where the computer has no quick unlock.

**States.** *A master password under the floor:* the core's sentence under the field. *The two do not match:* under the second field. *The kit, after a minute away or on blur:* its values hide; one line "The kit is hidden while you're away from it." and `SHOW AGAIN`. *The PDF could not be saved:* a compact critical `Banner`. *A first run that stopped after the vault was made:* it opens again at the kit.

**Phone.** The same column. Buttons are full width at the foot of the column.

**Keys and screen reader.** Focus moves to the title on each step. One `h1` per screen.

**Keeps / changes.** Keeps the six screens, their order and every sentence. Changes `WelcomeScreen` into the focus frame.

**Data.** `FirstRunClient`, `OncePage`, `QuickUnlock`, `Candidate`, `ImportFormatView`.

**Showing it.** `desktop-first-run-welcome`, `-learn-more`, `-password`, `-weak-password`, `-kit`, `-kit-saved`, `-import`, `-proofs`.

---

### F3 I already use Lockdown

**Job.** Add this computer to a vault that exists, by the quickest way the person has.

**Entry.** `I ALREADY USE LOCKDOWN` on Welcome. A join that stopped part way.

**Layout.** The focus frame. Title "Add this computer to your Lockdown". Sentence: "Let a device you already use approve this one, or sign in to your server."

1. Three `RadioRow`s, "How to add this computer":
   - **Approve from another device.** "Show a code on a device that's signed in, then match six digits."
   - **Sign in with your login and password.**
   - **Use your recovery kit.**
2. The fields for that way:

| Way | Fields | Primary |
|---|---|---|
| Another device | When no server is known yet: the server list of [T5](#t5-server), or, when it found none, a Text Field "Server" (hint "Not needed when you paste the QR code's text."), as today. Text Field "Code from the other device" (hint "Ten letters and digits, like 7KQ2M-9XH4P.", today's words in `join-device.tsx`). A text button `SCAN QR CODE` where there is a camera | `JOIN`. Then six digits in `DigitGroups` and "Check that the other device shows the same digits." Once it approves there: "Login name", "Master password", and `FINISH` |
| Login and password | The server list of [T5](#t5-server). "Login". `SecretField` "Master password" (hint "The one you use on your other devices.") | `SIGN IN` |
| Recovery kit | The server list. "Login". "Secret Key" (hint "On your recovery kit page. It starts with A1-."). "Recovery code". "Master password" | `RECOVER` |

3. Before anything is sent to a server, the key review of [T5](#t5-server), whose yes here is `CONNECT`.
4. `BACK` (text) returns to Welcome.

**Waiting for a second factor.** The same frame. Title "Use your security key." Sentence: "Your account asks for a security key on a new device. Use it on the page that opened in your browser." A live line. Text buttons `OPEN PAGE AGAIN` and `CANCEL`. When the server mailed a link instead: title "Check your email." and the masked address.

**States.** *The other device said no, or the code ran out:* a compact critical `Banner` with the core's words and `TRY AGAIN`. *A pasted QR that is not Lockdown's:* under the field, "That QR code isn't a Lockdown device link."

**Keeps / changes.** Keeps the three ways, discovery, the sealed join and the Server field when no server is known. Changes the look only.

**Data.** `Candidate`, `JoinView` (`state`, `sas`, `words`), `Status`.

**Showing it.** `desktop-first-run-join`, `-join-confirm`, `-join-device`, `-join-denied`, `-join-no-server`.

---

### F4 Existing installs and a forgotten password

**Job.** Give an older install a master password once, and let a person who forgot theirs choose a new one with the kit.

**Entry.** By itself after an older install opens; `FORGOT YOUR PASSWORD?` on the lock screen.

**Layout.** The focus frame. No folio.

| Screen | Title | Controls | Primary | Others |
|---|---|---|---|---|
| An install with no account | "Lock your vault with a master password" | Name; master password with its strength rule; again | `LOCK MY VAULT` | none. There is no "Not now" (first-run plan Q2) |
| That install already has a kit | "Type your recovery kit" | "Secret Key"; "Recovery code" | `CONTINUE` | The text button `I DON'T HAVE IT`, which opens a Question ("Your old kit page stops working.") whose yes is `NEW KIT` |
| An install with an account on a server | "Unlock with your password from now on" | `SecretField` "Master password" | `CONTINUE` | When the server cannot be reached: one line saying so, and `CONTINUE FOR NOW` |
| Forgot, step 1 | "Use your recovery kit" | "Secret Key" (hint "It starts with A1-."); "Recovery code" | `CHECK KIT` | `BACK` |
| Forgot, step 2 | "Choose a new master password" | Master password with its strength rule; again. Sentence: "Your old password stops working once you save the new one." | `SAVE NEW PASSWORD` | `BACK` |

**States.** *A kit that does not open this vault:* back at step 1 with "That kit doesn't open this vault. Check each character against the page." *Working:* the primary keeps its label (`LOCK MY VAULT`, `SAVE NEW PASSWORD`) and shows its spinner.

**Keeps / changes.** Keeps the screens and words. Changes the look only.

**Showing it.** `desktop-migration-name`, `desktop-migration-server`, `desktop-unlock-forgot`, `desktop-unlock-forgot-new`.

---

### W1 The web vault

**Job.** Open the vault in a browser tab with the same screens, and never show a control the web cannot honor.

**What the web shows and hides.** The web vault compiles the desktop's views. Its client refuses some calls in words. The design never draws those.

| Place | In the web vault |
|---|---|
| Items, lists, search, Quick access (⌘K) | The same. No "Fill in the browser" in Quick access |
| Item detail | The same, without Files, Share…, the export and backup switch, and the passkey details' Delete |
| Create and edit | The same. `NEW ALIAS` is not offered |
| Codes | The same. Sign in a TV uses the browser's camera |
| Health | Needs attention, Expiring, three Protections rows (Devices, Quantum-safe signatures, Duplicates), one sentence ([H1](#h1-health-lists-and-states)) |
| Sharing | People and Links only |
| Settings | This browser · Appearance · Devices · Server (This server) |
| Recovery, Status, Import and export, Backups, Browsers, Email aliases, About, the system quick-access window | Not there |
| Status line | `SYNCED 14:31` by default (`last_sync_at`). Sync trouble is the critical Banner of [X2](#x2-status-line-status-strip-and-toasts) |

**Sign in.** The focus frame. Overline `WEB VAULT // SYNC.EXAMPLE.COM`. Title "Sign in." Sentence: "This tab becomes one of your devices until you sign out." `Tabs` (line): `SIGN IN` · `WITH A DEVICE` · `NO ACCOUNT YET?`

- *Sign in:* "Login name"; `SecretField` "Master password"; "Secret Key" (hint "From your recovery kit. Every new device needs it once, and this tab is a new device."). Primary `SIGN IN`.
- *With a device:* the first way of [F3](#f3-i-already-use-lockdown).
- *No account yet?:* two paragraphs in today's words: make the account in the app or with the command line; the web vault never makes one (D176). No button.

**States.**

| State | What shows |
|---|---|
| The account asks for a security key | Title "Use your security key." One sentence. Primary `USE MY SECURITY KEY`. `CANCEL` |
| The server mailed a link | Title "Check your email." A live line. `CANCEL` |
| Too many tries | A compact critical `Banner` with the server's words |
| Starting | The lockup and "Starting the vault…" |
| The page cannot start | `EmptyState tone="critical"`: "The web vault can't start." and the reason |

**Unlock.** As [F1](#f1-unlock-states-and-errors), with one more text button: `SIGN OUT OF THIS TAB`. The reasons say "tab" where the desktop says "window". Offline, the field's error says the server cannot be reached; the web cannot unlock without it.

**Signing out with changes not yet synced.** A Question: "Not synced, so still signed in." with the reason, and `SIGN OUT ANYWAY`.

**A session ended elsewhere.** The tab locks. The lock screen's sentence: "This tab's session was ended from another of your devices. Unlock with your password to sign in again."

**Keeps / changes.** Keeps `WebSession`, the refusals, the trust note. Changes: refusals are no longer reachable as error text, because their controls are not drawn.

**Showing it.** `web-sign-in`, `-sign-in-device`, `-sign-in-new`, `-sign-in-error`, `-sign-in-rate-limited`, `-sign-in-security-key`, `-sign-in-email-wait`, `web-starting`, `web-cant-start`, `web-unlock`, `web-unlock-wrong`, `web-vault`.

---

### W2 Link pages and key pages

**Job.** Let someone with no account open a link or answer a request, and let the app borrow the browser for a security key.

**Layout.** The focus frame, with no way into the vault.

| Page | Title | Content | Primary |
|---|---|---|---|
| A share link | "Someone shared something with you." | Sentence: "It was locked on their device. It opens here, in this tab." Facts as two mono lines: `2 VIEWS LEFT`, `OPENS UNTIL 2026.11.20`. When it has a password: `SecretField` "The link's password" | `OPEN LINK` |
| Opened | What it is, or "Shared with you" | An info `Banner`: "Keep what you need now. The link may not open again." One row per value: a `SecretField` for a secret, a Field Row for text, a `FileChip` with save for a file | none |
| A request link | "Someone asked you for a secret." | A line "They asked for: The Wi-Fi password". Text Field "What it is (optional)". `SecretField` "The secret". Caption: "What you send is locked to their key here." | `SEND` |
| Sent | "Sent." | "Only the person who asked can open it. The link takes no more answers." | none |
| Confirm a new sign-in (a key page) | "Confirm a new sign-in." | "MacBook is signing in to your account and asks for your security key. Use it only if that's you, right now." | `USE MY SECURITY KEY`. Then: "Done. Go back to the Lockdown app." |
| Add a security key (a key page) | "Add a security key." | Text Field "Name" (hint "So you can tell your keys apart later."). | `ADD KEY`. Then: "Added. You can close this tab." |

**States.** *A link that is gone, used up or expired:* `EmptyState tone="critical"` with the server's words. *Looking a request up:* a skeleton bar under the title.

**Keeps / changes.** Keeps both pages' calls. Changes the opened values' own Show and Copy buttons into `SecretField`.

**Showing it.** `web-link-share`, `web-link-share-opened`, `web-link-request`, `web-key-second-factor`, `web-key-add`.

---

### B1 Popup

**Job.** Fill the page in front in one press. Failing that, find and copy. Say plainly when the popup cannot act, and offer the way out. Answers R16.

**Entry.** The toolbar button.

**Frame.** 360 px wide, as tall as its content up to 600 px. `surface-ground`, 12 px padding. `data-theme="lockdown"`; light or dark follows the browser. Top line: the App Lockup's mark alone (`showName={false}`) on the left; on the right the page's host in mono caps, cut in the middle (`TICKETMASTER.COM`). A hairline under it. Reading text is 13 px or larger; overlines are the only smaller text.

**When the popup cannot act.** One centered column.

| State | Title | Body | Buttons |
|---|---|---|---|
| Connecting | — | A spinner and "Connecting to Lockdown…" | none |
| The app is not reachable | "Lockdown isn't reachable." | The link's `message` | `OPEN LOCKDOWN` (primary), `TRY AGAIN` (text) |
| Not paired | "Pair this browser." | "Pair it with the Lockdown app on this computer to fill and save sign-ins." | `PAIR WITH LOCKDOWN` (primary), `OPEN LOCKDOWN` (text) |
| Pairing | "Check the code." | The code in `DigitGroups` (`482 913`). "Check that Lockdown on this computer shows this code, then approve it there." A live line while it waits | none |
| Locked | "Lockdown is locked." | "Unlock it in the app to fill and search." | `OPEN LOCKDOWN` (primary) |

**When it can.** Top to bottom:

1. **A look-alike page:** a critical `Banner`: "Stop: {host} isn't {site}. It only looks like a site you have a login for. Lockdown won't fill here." No Fill buttons are drawn.
2. **`FOR GITHUB.COM 02`:** a Section Header with the text action `FIX THIS PAGE`. Then one compact row (#21) per login for this page. Title. Mono line: the username, or `PROTECTED` for a crown jewel. A `Badge` `FROM QUICK ACCESS` on one the app just asked to fill. A trailing `FILL` button: the first row's is the popup's one primary; the others are secondary. After it, a small `⋯` button whose menu holds "Change password".
3. **`HIDE MY EMAIL`** (only when an alias service is set up and the page is a website): one compact row per service, with a trailing `NEW ALIAS` (secondary).
4. **Search:** a `SearchField`, "Search Lockdown", focused when the popup opens. Results are compact rows: title, a `Badge` `CLOSE MATCH` when it is one, a mono line (`kestrel04 // github.com`, or `card // protected`). One trailing text action: `COPY PASSWORD` (the label follows the item), or `SHOW CODE`. A shown code appears in its row as `CodeDisplay layout="compact"` for 30 seconds and the action becomes `COPY CODE`. On a look-alike page the first press explains, and the action becomes `COPY ANYWAY` (D166).
5. **One status line** at the foot, in `type-caption`: the last thing that happened ("Filled Steam.", "Copied the password for Steam. Lockdown clears it in 30 seconds.", the seconds from the copy's `clears_in_secs`).

**Fix this page.** A second view inside the popup: a back button and the title "Fix this page". One sentence. A Toggle Row "Never fill on github.com". Then one row per field the page has: its name, a mono line (`password // now the password`), and a Select of what it is. Primary `SAVE FIX`. *No fields:* "This page has no fields Lockdown can name."

**Keys and screen reader.** Search has focus. Down moves into the results; Enter runs the row's action. Each state has one `h1`. The status line is a polite live region.

**Keeps / changes.** Keeps every message to the background script, the one-action-per-row rule, the 13 px floor. Changes: Change password moves into each row's menu; Fix this page becomes the section's action and a second view, in place of a disclosure. The popup's ratchet stays at 0: every look comes from Unicron props.

**Data.** `LinkState`, `PageMatches`, `LoginCandidate`, `SearchItem`, `ShownCode`, `AliasOption`, `PageField`, `SiteFixView`.

**Showing it.** `extension-popup-connecting`, `-no-app`, `-no-app-how`, `-unpaired`, `-pairing`, `-locked`, `-locked-opened`, `-results`, `-search`, `-code`, `-lookalike`, `-lookalike-copy`, `-fix`, `-hide-email`.

---

### B2 Fill menu

**Job.** Offer the right login inside the page, in a surface the page cannot imitate, cover or hurry.

**Entry.** Focus in a sign-in field on a page; the extension's shortcut.

**Rules that do not change** (D159, D206, D331, brief §6).

- An extension-origin frame in the top layer, fully opaque, 320 px wide.
- **Two heights only:** 64 px for a message, 232 px for a list or a question.
- Plain HTML and CSS that loads nothing a page could influence.
- Controls are disabled until the frame has been uncovered for 400 ms, and again whenever it is covered.
- Untrusted events are ignored.

**Look.** From the frame sheet (#54); the classes are Lockdown's own (1.3). `surface-raised`, a 1 px border in `text-label` so it holds on any page, 2 px corners. The host element keeps its shadow: it is what separates the frame from a page of the same color. Light or dark follows the browser.

| Part | Content |
|---|---|
| Header, 32 px | The mark (a 16 px square with "L"), `LOCKDOWN`, the page's host in mono (cut in the middle), a close button |
| A row, 48 px, a button | Title in `type-ui-emphasis`, with one mono caps word after it when it applies: `PASSKEY`, `RELATED SITE`, `SAME SITE`. Under it one mono line: the username · `PROTECTED` · `One-time code // kestrel04` · the card's or identity's subtitle |
| Row order | "Use a strong password" first on a new-password field (mono line: "Follows github.com's rules", or "Made by Lockdown // 128 bits, strong"). Then passkeys. Then logins, or codes, or cards and identities |
| After the list | A text button: "Use another device or security key" (only when passkeys are listed) |
| A question (the second press for a card, a code, a passkey, an "Ask each time" item) | The core's sentence. `FILL CARD`, `FILL CODE`, `SIGN IN` or `FILL` (primary), and `CANCEL` (secondary) |
| A message | One sentence in `type-caption`: "Lockdown is locked. Unlock it to fill." · the link's `message` |
| A stop | The sentence on `critical-soft` in `critical-text`, starting with the word "Stop:". It always takes the taller height, so it is never cut (R3): the look-alike stop; "Something on this page covers Lockdown's menu, so Lockdown won't fill."; a refusal's reason |
| Not paired | "Pair this browser with Lockdown to fill here." and `PAIR THIS BROWSER` (primary). Then the sentence and the pairing code in `type-code-display`, while it waits |

**Arming** (R17). While a control waits out its 400 ms it keeps its full colors and a 2 px rule under its label fills from the left. Armed, it is plainly enabled. Covered, it drops to 50%. Under reduced motion the rule is drawn whole and does not move.

**States.** *Nothing to offer:* the menu closes by itself. *The first press did not fill:* the stop, with the core's reason.

**Keys and screen reader.** The rows are a list of buttons named by title and line. Escape closes. The focus ring is the 2 px ink outline. The frame has one heading, "Lockdown".

**Keeps / changes.** Keeps `frame.ts`'s logic line for line. Changes `ui.css` for the frame sheet, the 10 px radius for 2 px, the system font for Geist (as files from the extension's own origin).

**Data.** `MenuData`, `LoginCandidate`, `WalletEntry`, `PasskeyOption`, `PasswordSuggestion`, `PickAnswer`.

**Showing it.** `extension-menu-logins`, `-protected`, `-passkeys`, `-code`, `-card`, `-card-confirm`, `-identity`, `-suggest`, `-lookalike`, `-locked`, `-unpaired`, `-pairing`, `-no-app`, `-covered`, `-arming`.

---

### B3 Save prompt and passkey sheet

**Job.** Ask one clear question in the page, after a sign-in or when a site wants a passkey.

Both follow every rule and the look of [B2](#b2-fill-menu).

**Save prompt.** 320 × 150 px. The 150 px heights here and in the passkey sheet are off the 4 px grid. They are kept as an accepted miss: they are the clickjacking-tested frame sizes in `frame.ts` (`heightFor`), and the page learns only these few heights.

- Header without a host. The question in `type-ui-emphasis`: "Save this login for github.com in Lockdown?", or "Update the password for github.com in Lockdown?" Under it the username in mono.
- `SAVE` or `UPDATE` (primary), and `NOT NOW` (secondary). Both armed as in B2.
- *It failed:* the stop, with the reason.

**Passkey sheet.** 360 px wide; 150 px, or 260 px with a list.

| State | Content | Buttons |
|---|---|---|
| Use one | "Sign in to github.com with a passkey". One row per passkey: title, the user name, the word `PASSKEY` | A row is the first press. Under the list: "Use another device or security key" (text) |
| Confirm | The core's sentence | `SIGN IN` (primary), `BACK` (secondary) |
| Working | "Checking it's you…", or "Saving the passkey…" | none |
| Save one | "Save a passkey for GitHub in Lockdown?" Under it: "As kestrel04, in your login “GitHub”.", or "…in a new login for github.com." | `SAVE PASSKEY` (primary), `CANCEL` (secondary), and the another-device text button |
| Already held | A stop: "Lockdown already holds a passkey for this account on github.com." | `OK` |
| Locked | "Lockdown is locked. Unlock it on this computer to use your passkeys here." | `TRY AGAIN` (primary), and the another-device text button |
| Covered, or refused | A stop with the reason | `OK` |

**Keeps / changes.** Keeps the two-press rule for signing in and the one armed press for saving (D206). Changes the look only.

**Data.** `SaveOffer`, `SheetData`, `PasskeyOption`, `PasskeyPlan`.

**Showing it.** `extension-prompt-save`, `-prompt-update`, `-prompt-arming`, `extension-sheet-get`, `-sheet-confirm`, `-sheet-create`, `-sheet-held`, `-sheet-locked`.

---

## 5. Copy

_The fewest words that work. Buttons are written here in the capitals the Button component draws; in code they are sentence case. Every string a brief quotes is in that brief; this section holds the rules and the empty states. (The first draft's per-brief string table repeated section 4 and is gone.)_

### 5.1 Words used everywhere

| Rule | Example |
|---|---|
| A button is a verb and its object, with no article (cross-app §12) | `ADD CODE`, `CREATE LINK`, `COPY LINK`, `END ALL` |
| "New {thing}" starts a create flow; "Add {thing}" attaches something that exists; "Create {thing}" is a form's yes when no better verb fits. No "Make" | `NEW ITEM`, `NEW KIT`, `NEW HOUSEHOLD`; `ADD DEVICE`, `ADD KEY`, `ADD EMERGENCY CONTACT`; `CREATE VAULT`, `CREATE FOLDER`, `CREATE LINK` |
| A text action on a row is one word | `COPY`, `OPEN`, `CHANGE`, `REVOKE`, `END`, `REMOVE`, `SHOW`, `RESTORE`, `DELETE` |
| The yes of a Question repeats the question's verb | "Remove bob@example.com?" → `REMOVE AND CHANGE KEY` |
| A state is said once: the value's word, or a `Badge` next to a fact | `COMPARED`, `THIS DEVICE`, `EXPIRES IN 6 DAYS` |
| Toasts have no full stop and name the thing | "Archived Steam", "Moved Steam to Recently deleted" |
| The 30-day holding place is "Recently deleted"; its length comes from the vault | the view, the chips, "Move to Recently deleted" |
| Set phrases (cross-app §4, §9, §10) | "Try again" everywhere; skip is "Not now"; `SIGN IN` for a broken connection; "That isn't the master password."; "Discard changes?" with `DISCARD` and `KEEP EDITING`; "Nothing open." |
| "Master password", never "account password" (first-run plan §1.8) | |
| No server words for a vault on this computer only | "Your vault is kept on this computer only." |
| An error is the core's sentence, unchanged | |
| A digit is a digit, in the count format of 4.0 | `03 TO FIX`, never "three" |
| US spelling (Sean's preference file) | Favorites, license, behavior |

**Words that change.**

| Today | Becomes | Why |
|---|---|---|
| Security (the screen) | Health | The frames. A wording decision for Sean (Q8) |
| Needs attention, Expiring (views) | The same words, as list headers in Health | [H1](#h1-health-lists-and-states) |
| Trash (the button), Deleted (the view), "the trash" | "Move to Recently deleted"; the view "Recently deleted" | Cross-app §12 |
| `Favourites`, `licence` (the code's copy) | Favorites, license | US spelling; the code's strings change in slice 4 |
| Revoke (a device) | `REVOKE` kept. The frame's `REMOVE` would hide that it never comes back | D-words |
| Sign out everywhere (frame) | `OTHER SESSIONS` and `END ALL` | This device stays signed in |
| Log in, Log in again | `SIGN IN` | Cross-app §4 |
| Emergency kit (frame) | Recovery kit | The code's and the docs' name for it |
| Sort · Group toggle | "Sort and group" | One menu |
| Quick access (the toolbar button) | No button. ⌘K | [X4](#x4-search-and-quick-access) |
| What to do (a dialog) | `WHAT TO DO` as a list header in the finding | [H2](#h2-a-finding-of-every-kind) |
| Manage sharing · Who has it | `MEMBERS` | [S3](#s3-a-vaults-members-households-and-shared-items) |
| Decline · Deny · Say no · The codes differ | `DECLINE` for a passkey request; `CODES DIFFER` and `THEY DON'T MATCH` where digits are compared; `DENY` only on a device request | Each says what the person saw |

**Names kept exactly** (recorded copy): D125's "Fix now", "Fix soon", "Worth doing" and their sentences · D187's four rights and their sentences · D245's "Fill freely", "Ask each time", "Keep to the app" · D154's five match rules · D148's crown-jewel questions · D251's "I understand an untested kit can fail" · D237's "Signing in on a TV?" · D634's reset question · D194's household hint · D166's look-alike stop · D161's save prompt · H2's drawn `SKIP FOR NOW` (a snooze, not a first-run skip) · every sentence the gate and the core return.

### 5.2 Empty states

Each is the Empty State component: overline `NAME // 00`, title, one line, at most one action.

| Where | Overline | Title | Body | Action |
|---|---|---|---|---|
| All items, a new vault | `ITEMS // 00` | Nothing saved yet. | Save a login from your browser, or add one here. | `NEW ITEM` |
| Favorites | `FAVORITES // 00` | No favorites yet. | Star an item to keep it here. | none |
| A kind (Cards) | `CARDS // 00` | No cards yet. | Add one and it shows here. | `NEW CARD` |
| Passkeys | `PASSKEYS // 00` | No passkeys yet. | Save one with Lockdown when a site offers it in your browser. | none |
| Contacts | `CONTACTS // 00` | No contacts yet. | Contacts are never used to fill a form. | `NEW CONTACT` |
| Archived | `ARCHIVED // 00` | Nothing archived. | Archive an item to keep it without it getting in your way. | none |
| Recently deleted, one vault | `RECENTLY DELETED // 00` | Nothing here. | Deleted items stay here for {trash_days} days, then go for good. | none |
| Recently deleted, all vaults | `RECENTLY DELETED // 00` | Nothing here. | Each vault keeps deleted items for its own time. | none |
| A vault, folder or tag | `FAMILY // 00` | Nothing here. | Nothing is filed here yet. | `NEW ITEM` |
| A kind inside a scope | `FAMILY // CARDS // 00` | No cards in Family. | — | `NEW CARD` |
| Search (drawn) | `SEARCH // 00` | No item for netflix. | as drawn | `NEW LOGIN` |
| Detail, nothing chosen | `ITEMS` | Nothing open. | Pick an item to see it here. | none |
| Codes | `CODES // 00` | No codes yet. | Add one from the set-up link a site gives you. | `ADD CODE` |
| Codes search | `SEARCH // 00` | No code for fastmail. | — | none |
| Health, nothing to fix | `HEALTH // 00` | All clear. | None of your 248 saved passwords is weak, reused or known from a breach. | none |
| Duplicates | `DUPLICATES // 00` | No duplicates. | Nothing shares a website and username, a password or a code. | none |
| Accounts you sign in with | `ACCOUNTS // 00` | No accounts yet. | When you sign in to a site with Google, Apple or Microsoft, the browser extension lists it here. | none |
| People | `PEOPLE // 00` | Nobody yet. | Look someone up to share with them. | none (the field is above) |
| Links | `LINKS // 00` | No links yet. | Share some text, or ask someone for a secret. | none (the buttons are above) |
| Emergency | `EMERGENCY // 00` | No emergency contacts. | Someone you trust can ask for your vaults if something happens to you. | `ADD EMERGENCY CONTACT` |
| Sharing, vault on this computer only | `SHARING` | Sharing needs a server. | You and the people you share with need a server you can all reach. | `SET UP SERVER` |
| Your templates | `TEMPLATES // 00` | No templates yet. | A template is a form of your own: a gym locker, a pet's microchip. | `NEW TEMPLATE` |
| A list with nothing loaded | `ITEMS // NOT LOADED` (critical) | Couldn't load your items. | the core's sentence | `TRY AGAIN` |
| An item that failed | `ITEM // NOT OPENED` (critical) | Couldn't open this item. | the core's sentence and the id | `TRY AGAIN` |
| Popup, app not reachable | `NOT CONNECTED` | Lockdown isn't reachable. | the link's message | `OPEN LOCKDOWN` |
| Quick access | — | Nothing saved yet. · No matches. Try fewer letters. | — | none |

Lists that are part of a longer page (Needs attention, Expiring, Dismissed, Files, Security keys, Signed in) are left out when empty. They do not get an Empty State.

---

## 6. For Sean

### 6.1 Questions

Each says what it is, why it matters, and what is needed. The pick stands until Sean answers. Questions marked "cross-app" are asked once for all four apps in [cross-app-decisions.md](cross-app-decisions.md#questions-for-sean).

**Q1. Sharing with the vaults?** Sharing is not in your frames. It is the last row of the Vaults group on desktop and of your Switch vault sheet on a phone. **Needed:** yes, or a Nav Item under Tools beside Health (reached from Settings on a phone). I recommend yes.

**Q2. Devices, Recovery and Status inside Settings?** Today they are three sidebar screens. Your Settings already holds a Devices group and the kit. Each keeps a second way in (a Health row, a Banner, a finding). **Needed:** yes, or list them under Tools on desktop. I recommend yes.

**Q3. Requests wait for you; nothing opens by itself?** Today a pairing or passkey request opens a dialog the moment it arrives, and closing it declines. Here it waits as the yellow strip or block until you press Review, and closing the review decides nothing. A dialog that appears while you are clicking can be answered by accident. The cost: one more press, and a request that arrives while a form is open shows as a one-line yellow bar at the top of that form (LA8). **Needed:** yes, or keep today's dialog. I recommend yes.

**Q4. Reminders as a needs-you, not a dialog?** The kit test, the master password reminder and the yearly drill appear after unlock as the yellow strip or block, with the same words and the same ways to skip. A strip can be left for later, so the kit test may be put off longer. **Needed:** yes or no. I recommend yes.

**Q5. Needs-you on desktop: the block on every screen?** Cross-app question 1; Lockdown's form is the one picked. The other answer is a nav count everywhere and the block only on the item's own screen. **Needed:** one answer for all four apps.

**Q6. The phone strip stays yellow when scrolled into the bottom row?** Cross-app question 4 (app spec question 15). States / 02 draws it neutral there. **Needed:** yes or no.

**Q7. Health holds Needs attention and Expiring?** Those two views leave the sidebar and become lists on Health, under the findings. **Needed:** yes, or keep both as views under More. I recommend yes.

**Q8. Health's numbers and names?** The frame shows a score of 92 out of 100, an "Old" count and "Good news". The code has no score and no password age. This shows the count of things to fix as the big number, "No second step" in place of "Old", your decided group names (Fix now, Fix soon, Worth doing) in place of "Fix first", and "Protections" in place of "Good news". It also renames the Security screen "Health", as drawn. **Needed:** (a) the count, as built; (b) a real score later, the count until then; or (c) other names. I recommend (b).

**Q9. Green for "verified" and for the hero?** The primary is now green, so verified, compared, tested and strong are a word in a neutral badge, never a color (app spec question 3). The Health hero stays in the drawn green at every value, so green never means "all clear". The other way is the hero in body ink, which also takes the drawn green off Health. **Needed:** yes, or the hero in body ink.

**Q10. Settings on the shared frame, your page in one column?** Settings has 14 sections, so it uses the one `SettingsFrame` of all four apps: a section list, "Find a setting", one content column up to 720 px. Your drawn page becomes the first section, "This Mac", with its four groups one under another instead of two columns. **Needed:** yes, or your page as drawn with the other sections listed under it.

**Q11. Updates as a quiet mark in a password manager?** Cross-app question 3. A ready update shows only as a mark on the way into Settings and a row in About; the restart row leaves the sidebar footer. A security fix may wait longer to be installed. **Needed:** one answer for all four apps.

**Q12. One search?** The search box leaves every list except All items, and a Search row joins the sidebar. Search always looks in every vault; a chip narrows it to the place you came from. Searching inside one folder takes one more tap. **Needed:** yes or no. I recommend yes.

**Q13. A failed backup as a Banner, no backup line?** You decided the sidebar's backup line (D274) so that a stopped backup is seen. Here a failed backup shows as a critical Banner at the top of Items until it works again; "Backed up 3 hours ago" lives in Settings and Health. **Needed:** yes or no. I recommend yes.

**Q14. Trash and archive without a question?** Moving an item to Recently deleted asks first today. Here it happens at once and a toast offers Undo; the item also stays in Recently deleted for the days its vault keeps. **Needed:** yes or no. I recommend yes.

**Q15. The lock screen?** Your frame says "Lockdown is locked." on plain ground. The first-run plan uses the person's name as the heading over a washed shell. This follows the frame, puts the name in the small line above, and drops the wash (D107). **Needed:** yes or no. I recommend yes.

**Q16. A second solid button in the content on desktop?** Desktop / 08 draws "Open ticketmaster.com" solid beside the sidebar's solid `NEW ITEM`. The rules allow one solid button per screen. This file follows your frame on the screens that need a main action (a finding, comparing fingerprints, accepting or opening emergency access, turning on backups). **Needed:** keep it, or make `NEW ITEM` secondary on those screens.

**Q17. The passkey item's fingerprint button?** Mobile / 03 draws a fingerprint button with no stated job; nothing in the app signs in with a passkey. It is left out, as the app spec says, so a passkey-only login has no bottom row. **Needed:** what it should do, if anything.

**Q18. The type list?** Five types first (Login, Card, Secure note, One-time code, Wi-Fi network), then every other template in your four groups. Passkey is not there, because a site makes a passkey. **Needed:** yes, or a different five.

**Q19. Approving phone buttons show their word?** Cross-app question 6. Lockdown's phone forms that share, grant or approve (Share, Create link, Ask them, They match) show their word. None of your drawn Lockdown frames has such a button as an icon, so nothing drawn changes. **Needed:** one answer for all four apps.

**Q20. Dates in rows: clock time or relative?** Cross-app question 7. Lockdown keeps the clock time its frames draw (`Today 09:02`, `NOV 02`). **Needed:** one answer for all four apps.

**Q21. Theme chips: System, Stone, Graphite?** Cross-app question 8. Lockdown gains the row; light and dark appear only in tooltips. **Needed:** confirm the words.

**Q22. The changes to drawn frames, as a set.** 6.3 lists each. **Needed:** accept, or strike rows.

### 6.2 Recorded decisions this design changes

Each is a proposal. The repo records it the way it records decisions (a row in `docs/plan/decisions.md`, flagged for Sean) in the slice that builds it.

| Decision | What it says | What changes | Why |
|---|---|---|---|
| D93 | The list is A to Z, grouped by type; sort and group are options | The desktop default group becomes by letter (as drawn). On a phone, none. By type stays an option. Kinds become filters | The frames. The app spec already flags this |
| D107 | A toast warns 10 seconds before the idle lock; behind the lock screen the shell stays as a wash | The warning moves to the status line and strip. The wash goes; the lock screen sits on plain ground | Live status has one home (Q15) |
| D111 | Quick access is ⌘K, with a toolbar button | The button goes. The keys stay, and Quick access gains GO TO | The frames draw no toolbar; cross-app §6 |
| D149, D153, D241 | Archived, Expiring and Contacts are views in the sidebar | Archived and Contacts move under More. Expiring becomes a list in Health; its four sections become the words on each row | A shorter sidebar (R11); one place for things to fix (Q7) |
| D152 | Find duplicates is a button on the list | It is a row in Health, on desktop and web, and a step after import. A merge is chosen with "Keep which?" and one `MERGE` | It is hygiene; cross-app §10 |
| D153, D237, D312 | Expiry, sign-out and passkey-upgrade notices are toasts after unlock | One dismissable info Banner at the top of All items | Cross-app §1: news that can wait |
| D156, D208 | Pairing and passkey requests open a dialog by themselves; closing it declines | They wait behind `REVIEW`. Closing decides nothing. One that arrives under an open dialog shows as a line at its top | A dialog under a moving pointer can be answered by accident (Q3) |
| D242 | Large type is one action on any hidden field | Still one action, now the first row of the field's ⋯ (a Wi-Fi password and a code item keep the visible text action) | The row keeps two words; the ⋯ is always shown, never a gesture |
| D251, D252, D253 | Reminders are a dialog after unlock | They are a needs-you. Every word and every skip rule is kept | One interrupt pattern; it does not block the vault (Q4) |
| D274 | The backup line always shows in the sidebar | A critical Banner on Items when a backup failed. The rest is in Settings and Health | The sidebar has no footer line in the frames; trouble is still seen (Q13) |
| D328 | A split view raises a toast that stays until dismissed | A critical Banner on Items, Sharing and Status that stays until the split clears | It cannot be dismissed and lost |
| D232 | "Your templates…" is in the New item menu | The same entry, at the foot of the type list | Kept; noted because the menu's shape changes |
| Auto-update (`docs/plan/60-auto-update.md`) | The restart row sits in the sidebar footer | It moves to About; a mark sits on the way into Settings | Cross-app §3 (Q11) |
| D196, D221 (reaffirmed) | Taking access away and ending a session never ask for the gate | Kept. Removals gain a Question (a confirm), not a gate | A confirm is not a check that it is you |

Review findings answered: R8 ([I1](#i1-the-detail-frame), [I4](#i4-the-details-zone)), R9 ([I4](#i4-the-details-zone)), R10 ([E2](#e2-the-editor-for-every-kind)), R11 ([X1](#x1-places-the-sidebar-and-the-page-head-switcher), [V2](#v2-vaults-folders-and-tags)), R12 ([S1](#s1-sharing-home)), R13 ([H1](#h1-health-lists-and-states), [H2](#h2-a-finding-of-every-kind), [T9](#t9-email-aliases-and-security-checks)), R14 ([T2](#t2-devices), [T4](#t4-status)), R15 (the phone shell throughout).

### 6.3 Changes to drawn frames

The frames win for what they draw, except these. Most follow cross-app-decisions.md; the rest are this file's additions.

| Frame | Drawn | Built | Source |
|---|---|---|---|
| Every desktop sidebar | `004`, `061`, `092` counts; six views; no Search row | Two-digit counts (`04`, `61`); a `Search` row above ITEMS; Favorites and More; vault and tag trees; Sharing; Lock beside Settings; the update mark | cross-app §6, §13; X1 |
| Desktop / 01 status line | `Health // 092 // 3 weak` | `HEALTH // 03 TO FIX` | H1, Q8 |
| Desktop / 11, Mobile / 14 | Breadcrumb `Items // Search`; overline `Results // 00`; All items current | Breadcrumb `SEARCH`; overline `SEARCH // 00`; the Search row current | cross-app §6 |
| Desktop / 12 | One page in two columns | This Mac as the first section of the `SettingsFrame`, one column; a Theme row; Density as chips | cross-app §5, Q10 |
| Desktop / 07, Mobile / 09 | Score "92 /100", Old, Good news | The count to fix, still green; No second step; Protections | Q8, Q9 |
| Desktop / 08, Mobile / 10 | "Lockdown fills a new 24-character one" | The playbook's own steps | H2 |
| Mobile / 01 | Chips All, Logins, Passkeys, Cards | Adds Favorites and `MORE`; sort and "Check again" on the title line; the overflow button always on rows | X1, V1, cross-app §8, §10 |
| Mobile / 02, 04 | The eye button | Follows the Reveal setting (hold, or tap) | I1, D97 |
| Mobile / 03 | A fingerprint primary button | Left out | Q17 |
| Mobile / 06 | Passkey among five types; `061`, `004` | Wi-Fi network in its place; two-digit counts | E1, Q18 |
| Mobile / 12 | Personal, Family, New vault, Shared with | Adds All vaults, Tags, Sharing, and a ⋯ on each vault row | V2 |
| Mobile / 16 | Settings rows only; "Remove"; "Sign out everywhere"; "Lockdown as passkey provider" | The full section list under the drawn rows; Lock in the top bar; `REVOKE`; `OTHER SESSIONS` with `END ALL`; "Offer Lockdown's passkeys in browsers" | T0, T1 |
| States / 02 | The needs-you strip turns neutral when scrolled | Stays yellow | Q6 |

**Departures from the cross-app decisions.** One. On a phone, Health's plain path for pull to refresh is its existing `CHECK NOW`, not "Check again": it starts the network breach check, and the word is today's (3.3).

### 6.4 Wishes: data the designs want and the core does not have

None of these is built. Each brief shows the smaller true version. (W12, W13 and W15 of the first draft are gone: going to a place, the theme and matched words need no core data, and are built in X4 and T6.)

| # | Wish | Wanted by | Shown today |
|---|---|---|---|
| W1 | A card's brand and last four digits in its list summary | V1 (the frame's `Visa // •••• 4417`) | the name on the card |
| W2 | When an item was deleted | V1, I8 ("deleted for good in 12 days") | the vault's number of days |
| W3 | When an item was first made | I1 (the frame's "added 2024.03.11") | when it was last edited |
| W4 | Which device a "new sign-in" finding is about | T2 (mark that device `NEW`), R14 | the finding links to Devices |
| W5 | What a request is about: the item, the account, the asking device, a place | X3, A1 (the frame's review) | the request's sentence and the browser's name |
| W6 | A generator that works without saving an item | E3 | none |
| W7 | The age of a password | H1 (the frame's "Old") | not shown |
| W8 | A link's or a request's title in the list calls | S4 | its date |
| W9 | Which devices hold a passkey | I3 (the frame's "Synced to 3 devices") | "With your vault" or "This device only" |
| W10 | A plain "offline" signal | X2 | the failed sync's reason |
| W11 | Adding a code with the camera | C1 (the frame's "Scan the QR code") | paste |
| W14 | A health score with a written formula | H1, Q8 | the count to fix |

---

## 7. Build order

The undrawn areas join the app spec's slices where they can. Slice 12 there ("Settings and the remaining screens") is too large for one pull request, so it is split into four. "Shots" means capture-harness images at 390 × 844 and 1440 × 900 in both themes, saved as the app contract says. "Needs" names 5.1b parts (`#n`) and new asks (`LA#`).

| Slice | From the app spec | Adds from this file | Needs from Unicron | Verifiable by |
|---|---|---|---|---|
| 3 | Shell | [X1](#x1-places-the-sidebar-and-the-page-head-switcher), [X2](#x2-status-line-status-strip-and-toasts), Lock from [X5](#x5-confirmations-the-gate-and-lock), [X6](#x6-sizes-long-content-and-keys) | #4, #5, #6, #7, #8, #9, #11, #12, #19, #25, #27, LA1, LA2, LA4, LA6, LA7 | A test that every `Area` and every view is reachable at 390, 800 and 1440 px by keyboard. A test that exactly one nav row is current on every place, Search included. A test that no update, error or daily notice raises a toast or a status-line button, and that the four channel-4 states each show one Banner. The keys `?`, `/`, ⌘, and ⌘\ work. Shots of the sidebar with More and a folder tree open, and 844 × 390 shots of Items, an item, the editor and Locked |
| 4 | List | [V1](#v1-item-lists-beyond-all-items), [V2](#v2-vaults-folders-and-tags), Search from [X4](#x4-search-and-quick-access) | #16, #17, #21, #26, #28, #45 | `list-model` tests for letter groups, kind views, scope chips and recently used. A test that each vault, folder and tag menu action is reachable at 390, 800 and 1440 px. A test that a failed reload keeps the rows with a Banner. The code's copy changes to US spelling (Favorites, license) with its tests. Shots of every `desktop-view-*` state and the Switch vault sheet with folders and a menu open |
| 4b (new, small) | — | Quick access from [X4](#x4-search-and-quick-access) | #21, #45, #50 | The palette's existing tests, plus a test that GO TO lists places and Lock and the last row opens Search with the query; shots of `desktop-palette*` and `desktop-quick-window-*` |
| 5 | Swipes | The swipe table in [V1](#v1-item-lists-beyond-all-items) | — | Tests: an archived row's full swipe unarchives; a row in Recently deleted offers no copy; a gated item never yields a value from a swipe; every swipe action is in the row's overflow menu |
| 6 | Item detail | [I1](#i1-the-detail-frame) to [I6](#i6-history), [I8](#i8-item-states), [I9](#i9-large-type-and-the-wi-fi-guest-card) | #2, #22, #24, #26, #30, #33, #41, #42, #49, #50, #53, LA5 | The existing detail tests, unchanged in meaning. One shot per kind (22 states). A test that the Details zone lists only rows that apply. A test that Show large type is reachable by tap and by keyboard on every hidden field (D242). A test that the phone's eye follows `settings.reveal` |
| 7 | Create and edit | [E1](#e1-choose-a-type) to [E4](#e4-your-templates) | #18, #29, #34, #49 | `editor-model` tests; a test that every creatable template opens with its essentials; the secret-wipe test; a test that "Discard changes?" offers `KEEP EDITING`; shots of `desktop-editor-*` |
| 8 | Codes | [C1](#c1-codes-add-find-and-states), [C2](#c2-sign-in-a-tv-or-console) | #50, #51, #52, LA5 | `codes-view` tests; a test that a picture or a paste renders no approve control; shots of `desktop-codes-*` |
| 9 | Health | [H1](#h1-health-lists-and-states) to [H4](#h4-something-happened), [V3](#v3-possible-duplicates) | #23, #26, #32, Metric hero | `security-view` tests; a test that the hero equals urgent + important + attention rows; a test that the web vault draws no Fix groups and does reach Duplicates; a test that a merge asks "Keep which?"; a test that nav counts read `securityReport()` only; shots of `desktop-security-*`, `web-security` and `web-security-duplicates` |
| 10 | Approvals | [X3](#x3-needs-you), [A1](#a1-requests), the gate from [X5](#x5-confirmations-the-gate-and-lock) | #40, #51, #52, LA8 | Tests: one needs-you at a time, by the priority table, and never two yellow shapes; a review never opens by itself; closing a review sends no answer; the yes label follows the gate's route; a request arriving under an open dialog shows the compact line. Shots of `desktop-approval-*` and `desktop-reminder-*` |
| 11 | Locked, unlock, first run | [F1](#f1-unlock-states-and-errors) to [F4](#f4-existing-installs-and-a-forgotten-password), [W1](#w1-the-web-vault)'s sign-in and unlock, [W2](#w2-link-pages-and-key-pages) | #1, #23, #27, #29, #37 | `unlock-screen`, `first-run`, `sign-in-screen` tests; a test that working buttons keep their labels; the web end-to-end sign-in; shots of `desktop-unlock-*`, `desktop-first-run-*` (with `desktop-first-run-join-no-server`), `web-sign-in*`, `web-link-*`, `web-key-*` |
| 12a | Settings | [T0](#t0-the-settings-frame), [T1](#t1-this-mac-and-security), [T6](#t6-browsers-quick-access-appearance-and-codes), [T9](#t9-email-aliases-and-security-checks), [T10](#t10-about-updates-and-developer-tools) | #13, #22, #23, #37, LA3 | A test that each setting saves at once and returns to its old value, with a line, on a failed save. A test that the Theme chips switch the whole app, survive a reload, and need no inline script on the web. Shots of every section |
| 12b (new) | Devices, Recovery, Status | [T2](#t2-devices) to [T5](#t5-server) | #51, #52, #53 | Their existing tests; a test that a local account shows no server words; shots of `desktop-devices-*`, `desktop-recovery-*`, `desktop-status-*`, `desktop-settings-server*` |
| 12c (new) | Import, export, backups | [T7](#t7-import-and-export), [T8](#t8-backups) | #30, #37, LA3 | The import and export tests; a test that the web vault draws neither; shots of `desktop-settings-import`, `-export`, `-backups-*` |
| 12d (new) | Sharing | [S1](#s1-sharing-home) to [S5](#s5-emergency-access), [I7](#i7-share-an-item), the rest of [W1](#w1-the-web-vault) | #3, #37, #52, #53 | The sharing tests; a test that a held vault hides its controls; a test that the web shows People and Links only; a test that offline controls carry their reason; shots of `desktop-sharing-*`, `desktop-item-share-*`, `web-links`, `web-people` |
| 13 | Extension | [B1](#b1-popup) to [B3](#b3-save-prompt-and-passkey-sheet) | #21, #54 | `pnpm test` in `extension` (red team, clickjacking, a11y, tokens); the popup's ratchet at 0; a test that the fill menu has two heights only; shots of every `extension-*` state |
| 14 | Fold and clean up | Record the decisions of 6.2; drop `LabelledActions`, `PaneHeader`, `NavRow`, the wash | — | Full CI |

**Order and lanes.** Slices 3 and 4 are serial, as the app spec says. After them, its three lanes hold: lane A takes 5, 6, 7; lane B takes 8, 9, 11, 12a, 12b, 12c; lane C takes 10, 12d, 13. Slice 12d waits for 10, because Sharing's needs-you uses its queue. Slice 4b can ride with lane A.

**What blocks on Unicron.** #49, #50 and #51 are security components; slices 6, 8 and 10 cannot start their security parts without them. #54 blocks the in-page half of slice 13. #13 blocks slice 12a. Everything else in section 1 can be stood in for one slice with a plain layout, but only as a recorded gap, never as a local look-alike.

---

## 8. Critique and what changed

_Each finding was checked against the code, the rule or the frame it cites. "Real" means it held. Ids: S = the system critic ([lockdown-system.json](critique/lockdown-system.json)), P = the product critic ([lockdown-product.json](critique/lockdown-product.json)), each numbered in its file's order; C = the cross-app critic's finding number ([cross-app.json](critique/cross-app.json)). To tighten the file, the old 5.3 (a table repeating section 4's strings) was removed; the strings that lived only there moved into their briefs, and stale ones (`TRASH THE OTHER`, `TRASH THIS COPY`) were dropped._

### 8.1 Cross-app decisions applied (binding)

- **§1 Five channels.** X2 rewritten around them: live rows only in the status line and strip; finished in toasts (times, cap three, phone placement LA4); broken and fixable as one critical Banner (sign in, split view, sync, backup); news that can wait as a dismissable info Banner (expiry, sign-out, passkey upgrade). No error raises a toast (4.0). Copy controls show "Copied" for 2 s.
- **§2 Needs-you details.** `// +1` after the title; a second waiting thing is a row under `WAITING ON YOU`; one yellow shape (S5's own block and I8's phone block removed); the scrolled strip stays yellow (Q6).
- **§3 Updates and About.** The status-line restart, the strip and the update toast are gone; a mark on Settings, the rail item and the phone's top-right button (LA2); About holds the rows under `THIS APP` (T10, Q11).
- **§4 Sign-in and first run.** `SIGN IN` for a broken connection (X2, T4); "That isn't the master password." (F1, X5); first run's skip is `NOT NOW` (F2); the focus frame at 432 (#1).
- **§5 Settings.** `SettingsFrame` (T0): one column up to 720, This Mac stacked, section heads, "Find a setting", silent saves with a line on failure; chips for Density and Theme, RadioRows for Reveal, CHANGE for five or more; the Theme row added (T6).
- **§6 Search and keys.** The Search Nav Item with `/` (LA1); `SEARCH` breadcrumb; `SEARCH // 00`; Escape clears, then leaves; `Highlight`; recently used from `last_used`; Quick access gains GO TO and "Search everything for …"; `?`, ⌘, and ⌘\ (X4, X6).
- **§7 Switchers.** The whole page head and the collapsed title are the button; "New vault" ends the vault list, as drawn (V2).
- **§8 Undrawn places on a phone.** Section places stay in the page-head sheet (Sharing); app-wide places in Settings (Devices, Recovery, Status); the second tap on a tab (#12); pull to refresh with "Check again" (3.3, LA6).
- **§9 Errors and empty.** A failed read keeps the last good list (V1, H1, S1); a failed action is a line by the control; "Nothing open." (I1, 5.2); `NAME // 00`; working buttons keep their labels (F1, F2, F4, A1, T7).
- **§10 Confirmations.** Focus on Cancel; "Discard changes?" with `KEEP EDITING`; the merge asks "Keep which?" with one `MERGE` (V3); worded phone buttons for sharing and granting (#3); row overflow on hover and focus, always on touch (V1, V2, C1).
- **§11 Diffs.** Not used in Lockdown.
- **§12 Words.** No "Make", no articles in button words, "Recently deleted", toasts without a full stop that name the thing (5.1); `LEAVE THE DEMO` kept as the decision writes it.
- **§13 Numbers.** Two-digit counts, three from 100, a comma from 1,000, `99+` on an icon; `1.2k` gone; countdowns `MM:SS` and `NN S`; dates stay clock time (Q20).
- **§14 Widths.** Dialog sizes by name (3.5); the medium back button in the status line (3.4); disabled reasons visible (#37); short-screen chrome inherited with 844 × 390 shots (X6, slice 3).
- **§15 References.** Section 1 cites 5.1b numbers and keeps the old L-ids in its "Was" column; other apps' ids carry the app's name.

### 8.2 System critic

- **S1** Real. Search Nav Item with `/`, `SEARCH` crumb, `SEARCH // 00` (Search and Codes search), Esc clears then leaves, `Highlight`; W15 deleted; the drawn labels listed in 6.3.
- **S2** Real. GO TO group, Lock, "Search everything for …" (X4); `?`, ⌘, and ⌘\ in X6; W12 deleted.
- **S3** Real. Counts per §13 in 4.0; `ITEMS // 00`; `1.2k` deleted; drawn counts in 6.3.
- **S4** Real. Update row, strip and toast removed; mark on the way into Settings (LA2); no toast for rows 2 to 4; no needs-you tone on the status line (#4); `SIGN IN` everywhere.
- **S5** Real, except one part: a form's save failure stays a compact Banner above the footer, which C14 records all four apps already agree on. Everything else changed in 4.0, T0, I1, F1, F2, F4, V1, H1, S1.
- **S6** Real. T0 on `SettingsFrame`; Density chips, Reveal RadioRows, Theme row; W13 deleted.
- **S7** Real. Back button in the status line at medium (3.4); short-screen layout in X6; 844 × 390 shots in slice 3.
- **S8** Real. Every phone needs-you is the strip (I8 changed); S5's own block removed, X3's block carries `STOP IT` on the grant's screen; Sharing's block under the page head; `// +1`.
- **S9** Real. S1 allows one primary per tab detail (Q16); 3.3 gives every pushed screen with a primary the detail bottom row; #3 on granting forms; phone paragraphs in S2 to S5.
- **S10** Real. `COPY LINK` is the one primary; `DONE` secondary on desktop and a leading text button on a phone (I7).
- **S11** Real. V3 uses a "Keep which?" RadioGroup and one `MERGE`. The radios sit in the detail pane, as C16 asks, not in a separate dialog.
- **S12** Real. C2 is a Form, then a Review (`ApprovalSheet`, 560 or a sheet) with worded buttons.
- **S13** Real. ListRow overflow (V1); ⋯ on code tiles and Field Rows (LA5); websites take `OPEN` and `COPY` in I2 and I3.
- **S14** Real. The trash Banner keeps one action (`RESTORE`, none on a phone); Delete for good moved to the ⋯ menu (I8).
- **S15** Real. 5.1 rewritten; every listed word changed in its brief; toasts lose the full stop; "Recently deleted"; `KEEP EDITING`; `NOT NOW`. "SIGN IN TV" was kept from the fix as the shortest form without an article.
- **S16** Real. Phone toasts take the strip slot (LA4, as Vale NA6), under the top row while a needs-you holds the strip.
- **S17** Real. No `DONE` in the desktop popover; changes apply as made (E3).
- **S18** Real. The hero is one color at every value; it keeps the drawn green, and the other choice is in Q9.
- **S19** Real. H4 uses `Steps` (#32) and a `NEXT` Badge; the edge stays for selection.
- **S20** Real (Mobile / 04 "Everyday card" is 13 characters). X6 and I1 now state the frames' rule: card art → `type-title`; others fall back when they will not fit.
- **S21** Real (`types.ts:502`; fixtures with 30 and 7). `trash_days` per vault in V1, I8 and 5.2; Q14 has no bare number.
- **S22** Real. Card art and the guest card on `Tile` (1.3, I2, I9).
- **S23** Real. T5's key check is a Review; T8 and T10 use `ConfirmDialog` with a child (LA3) at 480; each dialog has a named size.
- **S24** Real. Pull to refresh on Items, Codes, Health and Sharing, with "Check again" (3.3, LA6).
- **S25** Real. Disabled controls carry their reason in S1, S3, S4, S5, F1, T7, T9, A1; "Kept in your vault" is a caption.
- **S26** Real (row-menu.tsx 53–55; the preference file says US English). US spelling throughout; the code's strings change in slice 4; the old spelling question is gone.
- **S27** Real. Protections rows say their state once, with no Badges (H1); the rule is in 4.0.
- **S28** Real. `level` and `mark` used (X1, V2, section 1).
- **S29** Real. Opening and syncing are neutral on both surfaces (X2).
- **S30** Real. The chip row has no fade; it ends at the column edge (#25 row, X1).
- **S31** Real (`frame.ts` `heightFor`). Recorded in B3 as an accepted miss with its reason; the sizes are a security property.
- **S32** Real (`web-client.ts` refuses attachments). The web-path state was dropped from I5.
- **S33** Real. 3.3 says the title collapses on pushed screens and the bottom row stays.
- **S34** Real. The popup uses the mark alone (`showName={false}`); no new ask.

### 8.3 Product critic

- **P1** Real (`App.tsx` 251, `restart-row.tsx`). As S4; the restart row's move is recorded in 6.2.
- **P2** Real. Channels 4 and 5 in X2; D153, D237, D312 and D274 in 6.2. The backup Banner also shows on Items, so a stopped backup is still seen everywhere (Q13).
- **P3** Real. As S15; the window-route gate's yes is the action's verb (X5); `SIGN IN` replaces `LOG IN AGAIN` and `LOG IN`.
- **P4** Real. As S3 and S1; the three drawn values are rows of 6.3, under Q22.
- **P5** Real. As S6; the one-column This Mac is in 6.3 and Q10.
- **P6** Real (`Settings` has no theme field). The Theme row is stored on the device; the web applies it from `theme.ts` with no inline script (T6, 1.3).
- **P7** Real (`last_used`, `searchRows`). As S1, plus recently used before typing.
- **P8** Real. As S2.
- **P9** Real (`row-menu.tsx` 51 has a visible button today). The overflow is kept, on hover and focus, always on touch; the old question 12 is gone.
- **P10** Real (`detail-pane.tsx` 173–186). Websites take `OPEN` and `COPY`; large type is the first row of a visible ⋯ (LA5); D242's change is in 6.2.
- **P11** Real (`organization-nav.tsx` 148 `hidden md:flex`). ⋯ on every vault, folder and tag row in the sheet and the popover (V2); a reachability test in slice 4.
- **P12** Real (`web-client.ts` 159–160; the web mounts `vault-view.tsx`). The web vault keeps the `DUPLICATES` row (H1, W1, V3); a test in slice 9.
- **P13** Real. As S11.
- **P14** Real. As S8. On the grant's screen the block's own action is the solid `STOP IT` (S8's fix), rather than a separate destructive button, so there is one control.
- **P15** Real. As S7.
- **P16** Real (`App.tsx` 114–124 keep the rows on error). V1 and H1 keep the last good list with a Banner.
- **P17** Real (`join-device.tsx` 167–173). F3 keeps the Server field when no server is known; a capture state added.
- **P18** Real (`security-view.tsx` 74–107). 4.0 Data says what each surface reads and when, and that reads skip with no account.
- **P19** Real (D97, D106, `settings-view.tsx`). The phone's eye follows the Reveal setting (I1).
- **P20** Real. The fingerprint button is left out, as the app spec says (I1, Q17).
- **P21** Real (two-minute timeouts in both dialogs). A time-limited request shows inside an open layer (LA8); its cost is in Q3.
- **P22** Real. 3.5 allows a Question or a review over a dialog, with the gate over those, and says where focus returns.
- **P23** Real. Q16 asks it; the pick follows Desktop / 08.
- **P24** Real. As S9.
- **P25** Real. As S7 and S24.
- **P26** Real. Section 1 is now a map to 5.1b numbers, with eight new asks.
- **P27** Real (`App.tsx` 290–293). Items from Health open in Health's list + detail; Health stays current; the crumb is `TOOLS // HEALTH // {item}` (3.2, H1, H2).
- **P28** Real. As S25.
- **P29** Real. The split-view words are the core's sentence in a Banner; the log head and counts moved into Details on Status (T4).
- **P30** Real (`link-once.tsx` 52). Seconds from `clears_in_secs` (I7, B1); days from `trash_days` (V1, I8, 5.2).
- **P31** Real. As S16.
- **P32** Real (`vault-view.tsx` 141). A kind view gets its own chip (X4).
- **P33** Real. As S18.
- **P34** Real (D132 is about dismiss and snooze). X3, X5 and 6.2 cite D196 and D221.
- **P35** Not real. The example is the app's own copy: `join-device.tsx` line 80 says "The code is ten letters and digits, like 7KQ2M-9XH4P." The hint keeps it and says so.

### 8.4 Cross-app critic, findings that name Lockdown

- **C1** Section 1 is the 5.1b map; L-ids appear only in its "Was" column.
- **C3** Lockdown's needs-you form is the picked one; no needs-you tone on the status line (#4); Q5.
- **C4** The five channels in X2; daily notices are a Banner; toasts bottom left; copy feedback as decided.
- **C5** As S4; Q11.
- **C6** `SIGN IN` and the critical Banner; the focus frame kept; the wrong-password line.
- **C7** As S6.
- **C8** As P6; Q21.
- **C9** As S1.
- **C10** As S2.
- **C11** The whole page head and the collapsed title are the button (X1, 3.7); the desktop form stays as drawn.
- **C12** Sharing from the page-head sheet; Devices, Recovery and Status in Settings; the second tap on a tab; "Check again" and a sentence on asking for sync by hand (3.3).
- **C13** Skip is `NOT NOW`; no folio on one-step flows; the lockup at the top of the column.
- **C14** As P16 and S5; the form's Banner above the footer is kept, as this finding records.
- **C15** "Nothing open."; `NAME // 00`; labels kept on working buttons.
- **C16** As S11; focus on Cancel; `KEEP EDITING`.
- **C18** As S15 and S26.
- **C19** As S3.
- **C20** Reasons are visible lines (#37).
- **C21** As P9.
- **C23** `// +1`; the second waiting thing as a row; the scrolled strip (Q6).
- **C24** As S7.
- **C25** The demo Banner is compact and on every screen, pushed screens too, with `LEAVE THE DEMO` (T10).
- **C26** As S7.
- **C27** References to other apps carry the app's name ("Vale NA2", "Vale X7").
