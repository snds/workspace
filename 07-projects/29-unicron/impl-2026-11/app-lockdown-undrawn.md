---
title: Lockdown — the undrawn areas, designed as build briefs (Unicron 2026-11)
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 28-lockdown]
---

# Lockdown — the undrawn areas, designed as build briefs

_By Claude Fable 5.2 · Claude Code (cloud), 2026-11-13. A design spec only: no source code changed, nothing committed in `snds/lockdown`, the Figma file untouched. Sean asked on 2026-11-13 that the areas outside his Figma redesign be redesigned too. He was away when this was written, so **every brief here is a proposal** for him to review beside the built screens. The questions it leaves for him are in [section 6](#6-decisions-changed-and-questions-for-sean)._

**Read with:** [app-lockdown.md](app-lockdown.md) (what Figma draws, the code today, the rules that bind the build), [rules.md](rules.md), [apps-contract.md](apps-contract.md), [unicron-contract.md](unicron-contract.md) sections 5 and 6, and the [decision record](../design-direction-2026-11.md). Where this file and a Figma frame disagree on a drawn screen, the frame wins. This file covers what the frames leave out.

**How to read the ids.** `D###` is a row in the repo's decision log (`docs/plan/decisions.md`). `R#` is a finding in the 2026-10-29 design review (`docs/design/2026-10-29-review.md`). `L-##` is a Unicron need in section 1. Brief ids (`X1`, `I2`, `T7` …) are in section 4. A name in code font such as `desktop-item-conflict` is a state in the capture harness (`design/capture`), which is how a builder shows the screen.

**Four things to know first.**

1. **Nothing is dropped.** Every screen, panel, dialog and menu in `apps/desktop/src`, `apps/web/src` and `extension/src` is in the [inventory](#2-inventory) with a brief. Some move or merge. None goes away.
2. **Only real data.** Each brief names the fields it shows, from `apps/desktop/src/core/types.ts` and the feature clients. Where a better design wants data the core does not have, the brief builds the smaller true version, and the wish is in section 6.3.
3. **Security parts stay security parts.** Secrets, codes, approvals and crown jewels are drawn only with Unicron's `SecretField`, `CodeDisplay`, `ApprovalSheet`, `CrownJewelGate`, `CrownJewelSurface`, `CrownJewelMark`, `LargeTypeView` and `RiskTierBadge`. No brief composes one from a Field Row and a Button. Every rule under "Rules that constrain the build" in the app spec still binds.
4. **This design answers review findings R8 to R15.** Those eight were waiting on Sean. Each brief says which one it answers.

**Words used below.** *Compact* is under 600 px wide (the phone chrome). *Medium* is 600 to 1023 px. *Expanded* is 1024 px and up. *Pushed screen* means a full screen with a back button that replaces the tabs' content on a phone. *Gate* means the check the core runs before a protected action: Touch ID or Windows Hello where the computer has one, otherwise the master password. *Crown jewel* is the app's word for an item kept under the strongest protection (a recovery phrase, recovery codes).

---

## 1. Unicron needs

_Read first by the next Unicron build round. Each row is something these designs need that sections 5.1 and 5.1a of the [Unicron contract](unicron-contract.md) do not list. "Core" means more than Lockdown will use it. "App" means Lockdown builds it in its own layer from core parts. Where Vale's or Warpcore's undrawn spec asks for the same thing, the row says so, so the three asks become one piece of work._

### 1.1 Shared with the other apps (one build serves all)

| # | Need | What it is | Lockdown briefs | Same ask as | Level |
|---|---|---|---|---|---|
| L-01 | **Adaptive overlays** | One family that picks the layer by width. A dialog from 600 px and a sheet below. A dropdown menu from 600 px and a sheet of Nav Items below. A popover from 600 px and a sheet below. Same children in both. | Every menu, picker and form: V1, V2, I1, E1, E3, A1 and most others | Vale U1, Warpcore N-16 | Core |
| L-02 | **Confirm preset** | `ConfirmDialog` on L-01: overline, title, one line of body, Cancel, and one action (default or destructive). The action is that layer's one primary. | X5 and every "asks first" | Vale U2, Warpcore N-16 | Core |
| L-03 | **`PageHead` switcher and actions** | (a) `switcher`: the overline and title become one button with a 16 px `chevron--down`. It opens a sheet or popover. On a phone a sideways swipe on it steps through a list of values. The collapsed small title keeps the button. (b) A trailing `actions` slot on the title line for up to two icon buttons. (c) `size="sm"`: overline and a `type-subtitle` title, for a section inside a page. | X1 (the vault switcher), V1 (sort), C1, S1, T0 | Vale U3, Warpcore N-08 | Core |
| L-04 | **Detail bottom row (phone)** | `AppFrameBottomRow` for pushed screens, as drawn on Mobile / 02 to 05 and 10: `start` (up to two neutral Float Buttons), `end` (one primary Float Button). No tab bar. | I1, H2 | Vale U4 | Core |
| L-05 | **Focus frame** | `AppFrameFocus`: no sidebar and no tab bar. App Lockup at the top of one column, 432 px wide on desktop (the drawn Locked screen), full width less 16 px gutters on a phone. An optional step folio (`STEP 02 // 04`) in the overline. One primary action. | F1 to F4, W1, W2, T3 (kit page) | Vale U5 | Core |
| L-06 | **Status with tone, action and countdown** | `AppFrameStatusLine` status slot: `tone` neutral / live / critical / needs-you, an optional text `action`, an optional segmented `progress`, and it can be a button. `Accessory`: an optional `progress` (a segmented rule on its bottom edge) and the `critical` tone. | X2 (sync, offline, update ready, the lock countdown) | Vale U6, Warpcore N-05 | Core |
| L-07 | **Filter Chip row that scrolls, with counts** | `FilterChipGroup scroll`: one line, scrolls sideways, fades into the ground at the cut edge (the masked fill, no blur). Chips take a `count` (drawn: `ALL 248`). | X1, V1, X4 | Vale U20 | Core |
| L-08 | **`FieldRow` description, control, two actions** | A `description` line (caption) under the value. The value slot may hold a control (Select, Text Field, chips). `action` accepts a menu trigger, so `CHANGE` can open a list of choices. Up to two text actions on one row (`COPY` and `OPEN` on a website). A `Badge` may sit after the value. | I1 to I4, T1 to T10 | Vale U14 | Core |
| L-09 | **`NavItem` tree, action and caption** | `depth` (indent by 16 px a level) with `expanded` and a chevron for a row that has children (folders, nested tags, "More"). A trailing `action` shown on hover and focus (the vault's menu). A `description` caption under the label. `countTone="needs-you"` for a count that waits on the person. | X1, V2, E1, S1, T0 | Vale U15 | Core |
| L-10 | **Radio in the new look** | `RadioGroup` restyled (a square mark, like the checkbox), and `RadioRow`: label and one line of description, built like Toggle Row. | T5 (server list), T7 (kind of file), I4 (who can get its values), F3, C2 | Vale U26 | Core |
| L-11 | **A field box that holds chips** | The Text Field box with chips and an input inside, growing by rows, with the same label, helper, focus and error states. | E2 and I4 (tags) | Vale U16 | Core |
| L-12 | **`Banner` compact** | `size="compact"`: one line (icon, text, one text action), 40 px tall, for a notice inside a form or a pane. | F1 (Caps Lock), C1 (clock), V1 (unverified vault), S1 (paused) | Vale U10 | Core |
| L-13 | **`EmptyState` critical tone** | `tone="critical"`: the overline takes `critical-text`. For a list or a screen that could not load. | V1, I1, H1, F1 | Vale U19 | Core |
| L-14 | **Toasts clear of the chrome, with an action** | `Toaster` reads its offset from the frame: above the status strip and bottom row on a phone, bottom left of the content on desktop. A toast takes one text action (`UNDO`, `SHOW`) that can take focus. | X2 | Vale U21, Warpcore N-14 | Core |
| L-15 | **`FileChip` actions and states** | `onPress`, a trailing action (`save` or `remove`), `busy`, and a `critical` state (over the size limit). | I5, S4, T7 | Vale U11 | Core |
| L-16 | **Tab bar mark** | `TabBarItem` gets a square `mark`. Its count joins the tab's accessible name ("Health, 3 to fix"). `NavItem` already has `count`. | X1 (Health) | Warpcore N-01 | Core |
| L-17 | **Segmented `Progress` options** | `segments` (3 for password strength, 30 for a countdown) and `tone` (neutral ink, live, critical). | E2, F2 (strength), A1 (time left) | Warpcore N-13 | Core |
| L-18 | **Dialog widths by name** | 480 (a question), 560 (a review, as drawn on Desktop / 09), 640 (a form, as drawn on Desktop / 05), 960 (a page to print or a viewer). | 4.0 and every dialog | Vale U29, Warpcore N-17 | Core |
| L-19 | **Prose styles** | One set of styles for Markdown on the 4 px grid in `type-body`: headings, lists, check lists, quotes, inline code, a code block with its own sideways scroll. Lockdown's secure notes render Markdown. | I2 (Note) | Warpcore N-09 | Core |

### 1.2 New asks from Lockdown

| # | Need | What it is | Lockdown briefs | Level |
|---|---|---|---|---|
| L-20 | **`SecretField` in edit mode, and its remote buttons** | (a) The edit-mode field in the Text Field look, one line and `multiline`, with its states: empty, typed (with a strength slot), kept ("Left empty, it stays as it is"), to be generated, to be removed. Text actions under it: `GENERATE`, `OPTIONS`, `REMOVE`. (b) A way for two Float Buttons in the phone's detail bottom row (L-04) to drive one named `SecretField` through the same host contract: the eye holds to reveal, the primary copies. The buttons own nothing. They forward the press. (c) A `fillOnly` state that shows words in place of the value and no actions. | E2, I1, I8 | Core (security) |
| L-21 | **`CodeDisplay` layouts and the counter kind** | Four layouts of the one component: `row` (phone list, drawn on Mobile / 08), `tile` (desktop grid, Desktop / 06), `field` (inside an item, Desktop / 01) and `compact` (one line, for the palette and the popup, shown for 30 seconds). A counter-based code (HOTP) has no countdown: it shows `COUNTER 014` and a `NEXT CODE` text action. A Steam code has 5 characters. The warning slot ("issuer equals your sync login") and the clock notice keep their place. | C1, I3, X4, B1 | Core (security) |
| L-22 | **`ApprovalSheet` matching modes, adaptive** | `matching="none"` (facts, then approve), `matching="compare"` (it shows digits; the person presses "They match" or "They don't match") and today's `matching="enter"`. A sheet under 600 px, a 560 px dialog above. The approve label comes from the host (the gate's route). The time left shows as a segmented rule in the header (L-17). When the request's origin does not allow a yes, it renders no approve control (today's rule, kept). | A1, T2 (add a device), C2 | Core (security) |
| L-23 | **`DigitGroups`** | Read-only digits or letters set large in `type-code-display` (or `type-number-count` at `size="sm"`), in groups, with an accessible name that reads them one by one. No countdown, no copy unless asked. For a pairing code, six digits to compare, a nine-digit phrase, a fingerprint, a device code, a server's key. Today these are plain text; the recorded gap is "no fingerprint component". | A1, S2, T2, T5, C2, B1 | Core (security) |
| L-24 | **`QrCode`** | A square code from a bit grid the host supplies. Black on white in both themes (cameras need it), a quiet zone, a text alternative. Today two local copies draw it. | I9, T2, S2 | Core, or app if only Lockdown wants it |
| L-25 | **`ListRow` marks, badge and a compact size** | Inline layout: a `marks` slot after the title for `CrownJewelMark` and one 16 px icon (a filled star). `status` may hold a `Badge` (a word with a tone). `size="compact"`: title and one meta line in 56 px, for the popup, the quick-access results and the lists inside sheets. | V1, X4, B1 | Core |
| L-26 | **Index section header** | `SectionHeader variant="index"`: the drawn letter header (`S // 04`): the letter in `type-number-index`, the count in `type-meta`, 48 px tall, sticky inside its scroll area. Still open from the app spec (gap 7). | V1 | Core |
| L-27 | **Collapsible section header** | `SectionHeader collapsible`: the header is a button with `aria-expanded`, a chevron and a one-line `summary` shown while closed. | I4, E2, H1, T4 | Core |
| L-28 | **Number field with steps** | `TextField type="number"` with `−` and `+` buttons in the trailing slot, `min`, `max`, arrow keys. | E3 | Core |
| L-29 | **Sidebar footer with a second control** | `AppFrameSidebar` footer: one Nav Item (Settings) and one icon button beside it (Lock). The Nav Sections between the create button and the footer scroll; the footer stays pinned. | X1, X5 | Core (shell) |
| L-30 | **A plain-CSS sheet for extension frames** | Two files shipped by Unicron for pages that cannot load a bundle: the roles for one app theme in both grounds (switched by `prefers-color-scheme`), and classes for a header, a row, a primary, a secondary and a text button, a message, a stop message and the arming cue. Fonts as files. Still open from the app spec (gaps 15 and 16) and review R4. | B2, B3 | Core |
| L-31 | **Icons** | A Carbon match in the curated set for each of these (names are proposals; confirm against `material-to-carbon.json`): `wifi`, `terminal`, `api`, `identification`, `document--blank`, `finance`, `currency`, `bare-metal-server`, `data--base`, `license`, `badge`, `category`, `user--profile`, `star--filled`, `archive`, `trash-can`, `hourglass`, `share`, `devices`, `renew`, `security`, `cloud`, `upload`, `download`, `data-backup`, `email`, `qr-code`, `camera`, `printer`, `tag`, `folder--add`, `chevron--right`, `chevron--down`, `settings--adjust`, `view--off`, `unlocked`, `restart`, `logout`, `link`, `undo`, `checkmark--filled`, `information`, `screen`. | Throughout | Core |

### 1.3 Built in Lockdown's own layer

| Piece | Built from | Briefs |
|---|---|---|
| Card art (confirmed app-level by the contract) and the Wi-Fi join card | `surface-raised`, a hairline, a 4 px `primary-fill` top edge, `QrCode` (L-24) | I2, I9 |
| Print pages (recovery kit, emergency sheet, Wi-Fi card) | `LargeTypeView` print variant, black on white, the existing `[data-print-page]` rules | T3, I9 |
| Camera view (TV sign-in, a contact's QR) | a `video` element in a square `surface-raised` panel with a hairline; status text under it | C2, S2 |
| Density setting (confirmed app-level by the contract) | `data-density="compact"` switches `ListRow` to `size="compact"` (L-25) and the page gutter from 48 to 24 | T6 |
| Markdown body of a note | the existing parser in `features/organization/markdown.ts` with the prose styles (L-19) | I2 |

### 1.4 Tokens

No new color role is needed. Three old Lockdown roles go away, and each needs a rule so nobody mints a replacement:

| Old role | What replaces it | Why |
|---|---|---|
| `--secure` ("verified" green) | A `Badge` with the word (`VERIFIED`, `COMPARED`, `PASSED`) in the neutral tone, with a `checkmark` icon | The primary is now green. A second green for "verified" would make a selected row, a primary button and "verified" look alike (app spec question 3). The word carries the meaning. |
| `--area-codes` (blue for Codes) | `secondary-live`, and only on the running countdown | The live color is for live activity. A code counting down is live. The Codes nav item is not. |
| `--attention` (amber) | `Badge tone="warning"` for a state word (`EXPIRES IN 6 DAYS`, `NOT TESTED`). The needs-you yellow only where something waits on the person (X3) | The yellow has one job. |

---
