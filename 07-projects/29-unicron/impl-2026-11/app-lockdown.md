---
title: Lockdown — 2026-11 redesign, discovery and build plan
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 28-lockdown]
---

# Lockdown — 2026-11 redesign: Figma screens, the code today, the build plan

_By Claude Fable 5.2 · Claude Code (cloud VM), 2026-11-13. Discovery only: no source changed, nothing committed, Figma read-only. Decisions: [design-direction-2026-11.md](../design-direction-2026-11.md). Figma: [Lockdown page](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=30-1995) (file `ibZp32eAXdv9lPID6AMSF7`, page `30:1995`). Repo `/home/user/lockdown` (`snds/lockdown`, main `0a3f7f0`)._

_How to read the ids: `D###` is a row in the repo's decision log, [docs/plan/decisions.md](https://github.com/snds/lockdown/blob/main/docs/plan/decisions.md). The flagged and audit decisions also have an anchor on [Lockdown's status page](https://claude.ai/artifact/662Gqj3VZUFpjSnvsfgEqp) as `#d<number>` (for example [D101](https://claude.ai/artifact/662Gqj3VZUFpjSnvsfgEqp#d101), [D375](https://claude.ai/artifact/662Gqj3VZUFpjSnvsfgEqp#d375)); ones Sean decided directly, such as D93 and D122, are in the log only. `R#` is a finding in [docs/design/2026-10-29-review.md](https://github.com/snds/lockdown/blob/main/docs/design/2026-10-29-review.md). A Figma node id opens as `…?node-id=<id with ":" written as "-">`._

_Read with the two contracts written after this discovery began: [apps-contract.md](apps-contract.md) and [unicron-contract.md](unicron-contract.md). Where they are more specific than this file, they win: the theme attribute (`data-theme="lockdown"`), the three width classes (compact under 600 px, medium, expanded from 1024 px), the component names in code (`SwipeRow`, `AppFrameScrollEdge`, …) and the Unicron 1.0 release shape. The Unicron contract (section 5.1a) already takes up gaps 1 to 6, 9, 10 and 11 from the list below, and the hero number from gap 7. It treats card art (8) and the density setting (13) as Lockdown's own. Still open after it: the letter group header (7), a checked Carbon mapping for all of Lockdown's icons (12), the `attention` name collision (14), a token sheet for the extension's frames (15) and a design for the extension (16)._

## Summary

- **Figma:** 64 frames on the page. 32 graphite (16 phone, 12 desktop, 4 states) and 32 stone copies. The stone copies are structurally identical (checked on all 32 pairs, node by node: type, name, size, visibility and text all match). Only the frame's `Unicron / Theme` mode differs (`lockdown / graphite` → `lockdown / stone`).
- **What the screens map to:** the **desktop row** is the Tauri desktop app (`apps/desktop`) and, at wide widths, the web vault (`apps/web`), because the web vault compiles the desktop's own views. The **phone row** has no native target today. Native mobile is deferred (D122). The phone screens can only land on the same React UI at narrow width: the web vault in a phone browser, the desktop window made narrow, and the capture harness at 390 px. The **extension** (popup and in-page frames) has **no Figma screen**.
- **Code:** React 19, Vite 8, Tailwind 4, no router (one `nav` state object), `@unicron/ui` 0.22.0 / `@unicron/tokens` 0.14.0 on desktop, web and capture; 0.12.0 / 0.6.0 on the extension. Light and dark follow the system through a `.dark` class. There is no app theme yet.
- **Checks here:** every UI check CI runs was run in this container and passed, except the Tauri shell build and the WebKit engine check. Web vault: 50 unit tests and 13 end-to-end tests. Desktop UI: 285 component tests, build, ratchet. Extension: 80 browser tests. Capture harness: typecheck, lint, build, engine check, screenshots. Two workarounds were needed: `pnpm install --frozen-lockfile` fails for `apps/desktop` and `extension` because the private `@snds/dsa` tarball is refused (HTTP 403 from `codeload.github.com`), and the container's Playwright browser is the wrong build. Exact commands and times are under [Verification commands](#verification-commands).
- **Biggest gaps between design and code:** the design shows a remote sign-in request with place and "locks this login", a health score out of 100, an "old password" count, a passkey-provider switch and per-passkey device sync. The core has none of these. Touch ID unlock is decided but not built: it needs the Developer ID signed app, so its button is drawn disabled today. The design also drops about half of today's navigation (Sharing, Devices, Recovery, Status, seven smart views, folders, tags, Lock) without saying where they go.
- **Rules that bind the build:** this is a security product. Secrets never pass through the UI as strings, reveals and copies go through Unicron's security components, approvals run through a gate in the app window, and the web vault's Content Security Policy (CSP) allows no inline style or script. See [Rules that constrain the build](#rules-that-constrain-the-build).

## Figma inventory

Screenshots are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/lockdown/`. File names below are relative to that folder. Every graphite frame was captured and looked at (32 images); five stone frames were captured and looked at (three phone-size, two desktop).

Rows on the canvas: phone row at y=400, desktop row at y=1500, state board at y=2800 (label `51:8212`), stone label `53:10446` at y=4100, stone phone row y=4700, stone desktop row y=5800, stone state board y=7100 (label `53:10447`). Stone copies sit +4300 below their graphite frame.

### Phone row (390 × 844, theme `lockdown / graphite`)

| # | Node | Frame name | x | Screenshot | Stone copy |
|---|---|---|---|---|---|
| 01 | `40:45` | Lockdown / Mobile / 01 Items — List | 100 | `mobile-01-items-list.png` | `53:10448` (`mobile-01-items-list-stone.png`) |
| 02 | `40:357` | Mobile / 02 Item — Login | 550 | `mobile-02-item-login.png` | `53:10476` |
| 03 | `40:442` | Mobile / 03 Item — Passkey | 1000 | `mobile-03-item-passkey.png` | `53:10534` |
| 04 | `40:483` | Mobile / 04 Item — Card | 1450 | `mobile-04-item-card.png` | `53:10554` |
| 05 | `40:539` | Mobile / 05 Item — Secure note | 1900 | `mobile-05-item-secure-note.png` | `53:10583` |
| 06 | `40:575` | Mobile / 06 New item — Type sheet | 2350 | `mobile-06-new-item-type-sheet.png` | `53:10601` |
| 07 | `40:915` | Mobile / 07 New item — Login | 2800 | `mobile-07-new-item-login.png` | `53:10631` |
| 08 | `40:954` | Mobile / 08 Codes | 3250 | `mobile-08-codes.png` | `53:10644` |
| 09 | `40:1201` | Mobile / 09 Health | 3700 | `mobile-09-health.png` | `53:10854` |
| 10 | `40:1394` | Mobile / 10 Health — Weak password | 4150 | `mobile-10-health-weak-password.png` | `53:10878` |
| 11 | `40:1441` | Mobile / 11 Sign-in request — Review | 4600 | `mobile-11-sign-in-request-review.png` | `53:10897` (`mobile-11-sign-in-request-review-stone.png`) |
| 12 | `40:1775` | Mobile / 12 Vaults — Switch sheet | 5050 | `mobile-12-vaults-switch-sheet.png` | `53:10930` |
| 13 | `40:2146` | Mobile / 13 Locked | 5500 | `mobile-13-locked.png` | `53:10960` |
| 14 | `40:2171` | Mobile / 14 Search — No results | 5950 | `mobile-14-search-no-results.png` | `53:10975` |
| 15 | `40:2225` | Mobile / 15 Search — Results | 6400 | `mobile-15-search-results.png` | `53:10989` |
| 16 | `40:2401` | Mobile / 16 Settings | 6850 | `mobile-16-settings.png` | `53:11007` |

### Desktop row (1440 × 1024, theme `lockdown / graphite`)

| # | Node | Frame name | x | Screenshot | Stone copy |
|---|---|---|---|---|---|
| 01 | `41:720` | Desktop / 01 Items — Login + sign-in | 100 | `desktop-01-items-login-sign-in.png` | `53:11022` (`desktop-01-items-login-sign-in-stone.png`) |
| 02 | `41:1147` | Desktop / 02 Item — Passkey | 1640 | `desktop-02-item-passkey.png` | `53:11111` |
| 03 | `41:1522` | Desktop / 03 Item — Card | 3180 | `desktop-03-item-card.png` | `53:11163` |
| 04 | `41:1813` | Desktop / 04 Item — Secure note | 4720 | `desktop-04-item-secure-note.png` | `53:11212` |
| 05 | `41:2089` | Desktop / 05 New item — Login | 6260 | `desktop-05-new-item-login.png` | `53:11252` |
| 06 | `41:2487` | Desktop / 06 Codes | 7800 | `desktop-06-codes.png` | `53:11308` |
| 07 | `41:2803` | Desktop / 07 Health | 9340 | `desktop-07-health.png` | `53:11557` |
| 08 | `41:3131` | Desktop / 08 Health — Weak password | 10880 | `desktop-08-health-weak-password.png` | `53:11600` |
| 09 | `41:3394` | Desktop / 09 Sign-in request — Review | 12420 | `desktop-09-sign-in-request-review.png` | `53:11645` (`desktop-09-sign-in-request-review-stone.png`) |
| 10 | `41:3784` | Desktop / 10 Locked | 13960 | `desktop-10-locked.png` | `53:11701` |
| 11 | `41:3804` | Desktop / 11 Search — No results | 15500 | `desktop-11-search-no-results.png` | `53:11710` |
| 12 | `41:3911` | Desktop / 12 Settings | 17040 | `desktop-12-settings.png` | `53:11738` |

The desktop frames are 1440 × **1024**, not 900. Build screenshots are taken at 1440 × 900 as the brief asks; the layouts are top-anchored, so only the empty space below shortens. The sidebar's Settings row sits at y=952 in Figma and must pin to the bottom at 900.

### State board (390 × 844, theme `lockdown / graphite`)

| # | Node | Frame name | x | Screenshot | Stone copy |
|---|---|---|---|---|---|
| 01 | `51:8213` | States / 01 Swipe actions | 100 | `states-01-swipe-actions.png` | `53:11782` (`states-01-swipe-actions-stone.png`) |
| 02 | `51:8443` | States / 02 Scrolled — dock minimized | 550 | `states-02-scrolled-dock-minimized.png` | `53:11805` |
| 03 | `51:8659` | States / 03 Quick create | 1000 | `states-03-quick-create.png` | `53:11823` |
| 04 | `51:8898` | States / 04 Loading | 1450 | `states-04-loading.png` | `53:11847` |

### Stone check

- Script check on all 32 pairs: same node count and same type, name, size, visibility and text at every position. No structural difference found.
- Looked at five stone frames (phone 01, phone 11, states 01, desktop 01, desktop 09) beside their graphite pairs. What changes is colour only:
  - Ground is a pale green-grey; text is near-black; the primary green is darker.
  - The selected row and active nav item use a light green soft fill with the 2 px primary edge.
  - Phone sheets and desktop dialogs are near-white. The scrim is a grey veil, lighter than graphite's.
  - The needs-you yellow (`#EDE54A`) and its black button are the same in both themes.
  - The code countdown bar is a darker steel blue on stone.
- So: document graphite; stone is "same structure, mode `lockdown / stone`".

### Components used on the page (instance names as in Figma)

List Row (`Layout=Inline`, `State=Default|Selected`, `Tone=Neutral`, `Meta style=Plain`), Filter Chip (`State=Active|Default`), Field Row (`Size=Stacked` on phone, `Size=Default` on desktop), Text Field (`State=Default|Focus`), Toggle Row with Toggle (`State=On`), Section Header, Metric, Banner (`Tone=Critical`), Empty State, Needs You, Accessory (`Tone=Needs you|Neutral`), Tab Bar with Dock Tab (`State=Active|Default`), Float Button (`Kind=Neutral|Primary`, `Size=L` on phone, `Size=M` for dialog close), Button (`Kind=Primary|Secondary|On needs-you|On needs-you text`, `Size=M|S`), Nav Item (`State=Default|Active`), Sheet Header, Swipe Action (`Tone=Neutral|Primary`), App Lockup. Icons (`Icon/<name>`, Carbon): `user--avatar`, `search`, `password`, `time`, `checkmark--outline`, `add`, `arrow--left`, `overflow-menu--horizontal`, `edit`, `view`, `copy`, `fingerprint-recognition`, `launch`, `close`, `checkmark`, `locked`, `wallet`, `document`, `folder`, `user--multiple`, `settings`, `warning--alt`, `star`.

Not used on this page: Top Tab, Composer, Chat Message, Calendar Event, Initial Tile, Artifact Card, Rail Item, List Row `Layout=Message`.

### Variables and type roles bound on the parts that are not components

Read from the graphite frames, skipping everything inside a component instance. These are the pieces the app (or a new Unicron component) has to draw, so their bindings are listed here. Names are the Figma variable and text-style names.

| Drawing | Fill / stroke variables | Type roles | Sizes |
|---|---|---|---|
| Frame ground | `surface/ground` | — | — |
| Page header: overline, title, count | `text/label` (overline, count), `text/body` (title) | `overline`; `display/compact` on phone, `display` on desktop; `title` for the two-word phone titles ("Everyday card", "Cabin Wi-Fi"); `meta` for the count and the site beside a title | phone title 48 high; desktop title 68 high |
| Phone centred small title | `text/body` | `subtitle` | — |
| Desktop breadcrumb / status line | `text/body` (breadcrumb), `text/label` (status) | `overline` | rule `line/rule`, 1116 × 1 |
| Pane divider, hairlines | `line/rule` | — | 1 px |
| Letter group header ("S // 04") | `text/label` | `number/index` (letter), `meta` (count) | 48 high |
| Code on an item (R7K2N) | `text/body` | `code/display` | 40 high |
| Code in the phone Codes list | `text/body` | `number/count`; issuer `ui/emphasis`, account `meta` | row 100 high, padding 14 / 16, gap 8, `line/rule` stroke |
| Code tile on desktop | panel `surface/raised`, 1 px `line/rule` | code `number/metric`; issuer `ui/emphasis`; account `meta` | 348 × 170, padding 20, gap 10 |
| Countdown ticks | lit `secondary/live`; unlit `line/rule`; near expiry `critical/fill` | seconds: `overline` in `secondary/live`, or `critical/text` near expiry | 30 ticks, 4 high; 8 wide on phone, 19 on the desktop item, 7 in a tile |
| Hero number ("92", "/100") | `primary/display`; "/100" in `text/label` | `number/hero`; `code/display` | 148 high |
| Card art | panel `surface/raised`, 1 px `line/rule`; top edge `primary/fill`, 4 high | `overline`, `number/count` (number), `folio` (expiry, CVC) | phone 358 × 172, padding 20; desktop 420 × 164, padding 24 |
| Note and help text | `text/secondary` | `caption` (short help), `body` (notes, next step), `response` (one desktop note body) | — |
| Phone sheet | `surface/raised`, `line/rule` stroke | — | bottom padding 40 |
| Desktop dialog | `surface/raised`, 1 px `line/rule` | title `lead` | 640 and 560 wide |
| Quick-create menu | `surface/raised`, 1 px `line/rule` | `overline` | 240 × 196, padding 8, gap 4 |
| Scrim | `surface/scrim` at 0.50 behind phone sheets, 0.60 behind desktop dialogs, 0.32 behind the quick-create menu | — | full frame |
| Scroll edge | a rectangle filled `surface/ground`, under a linear-gradient mask (alpha 0 → 1 → 1) | — | 390 × 204 at the bottom of the phone frame |
| Loading rows | bars `surface/raised`; rows stroked `line/rule` | — | bars 12 high, 180–260 wide; rows 76 high, padding 20 / 16, gap 10 |

Component sizes seen on this page: List Row 92 high; Field Row 52 (`Default`) and 64 (`Stacked`); Nav Item 36; Section Header 32; Metric 104 high; Sheet Header 76; Text Field 48 without a label, 68 with one, 92 with a helper line; Button `M` 40; Float Button `L` 48 and `M` 44; Tab Bar 246 × 48 (48 × 48 when minimized); Accessory 358 × 48 (190 wide in the minimized row); Swipe Action 80 wide; Filter Chip 24 high; Needs You 648 × 160; Banner 84 high on phone, 64 on desktop. Page gutter 16 on phone, 48 on desktop; 24 between desktop columns.

## Screens

Positions are in frame pixels. "Overline" means the small mono caps label with `//` separators.

### Shared phone chrome (seen on 01, 06, 08, 09, 11, 12, States)

- **Status bar:** "9:41" at top left (device chrome, not app UI). Home indicator bar at the bottom.
- **Top row (y=52, 48 high):** App Lockup at left (green square with "L", wordmark "LOCKDOWN"). Float Button `Neutral L` with `user--avatar` at right.
- **Page header:** overline at y=116, large title at y=136 (48 high), a small count beside the title.
- **Bottom row (y=760, 48 high):** Float Button `Neutral L` `search` at left (x=16). Tab Bar in the middle (x=72, 246 wide) with three icon-only Dock Tabs: `password` (Items), `time` (Codes), `checkmark--outline` (Health). Float Button `Primary L` `add` at right (x=326).
- **Status strip:** Accessory at y=704 (358 × 48), directly above the bottom row, when there is live status.
- **Scroll edge:** a "Scroll edge" group covers y=640–844: content fades into the ground colour under the chrome.

### Phone 01 — Items list (`40:45`)

- **Purpose:** the home screen. Everything in the current vault, filtered by type.
- **Content:** overline "Personal vault // 6 types"; title "Items" with count "248". Filter Chips: "All 248" (active), "Logins", "Passkeys", "Cards" (the row is 270 px wide; more chips are implied off-screen but not drawn).
- **List:** six List Rows, 92 px each: Steam / store.steampowered.com / "Passkey + code"; Spotify / spotify.com / "Passkey"; Stripe / dashboard.stripe.com / "Login"; Synology / quickconnect.to / "Login + code"; Tailscale / login.tailscale.com / "Passkey"; Ticketmaster / ticketmaster.com / "Login // weak". Title at left, site in mono under it, the sign-in methods as mono caps words at right. No kind icon, no copy button, no row menu.
- **Status strip:** Accessory `Tone=Needs you` (yellow): "Sign-in request // 00:40 ago", "Steam on a Windows PC", Button `On needs-you S` "Review".
- **Interactions implied:** row → item detail (02–05). Chip → filter. "Review" → sign-in sheet (11). Search button → search (14/15). `add` → type sheet (06); long press → quick create (States 03). Avatar → settings (16). Overline or lockup → vault switch sheet (12); the trigger is not drawn.

### Phone 02 — Item, Login (`40:357`)

- **Purpose:** one login with every way to sign in.
- **Top row:** Float Button `arrow--left` (back) at left; `edit` and `overflow-menu--horizontal` at right. No lockup.
- **Header:** overline "Login // passkey + code"; title "Steam"; "store.steampowered.com" in mono beside the title.
- **Fields (Field Row `Stacked`, 64 px):** Username "kestrel.04" with action "Copy"; Password "••••••••••••••" with "Reveal"; Passkey "Lockdown // 2026.10.02" (no action).
- **Code block (not a component):** label "Steam Guard"; code "R7K2N" in large mono; "18 S" in the secondary blue at right; a bar of 30 small segments (8 × 4 each), about 18 lit in blue.
- **More fields:** Website "store.steampowered.com" with "Open".
- **Note block:** label "Protected"; text "The recovery secret has its own key. It never autofills and never reaches an agent."
- **Bottom row:** Float Button `Neutral L` `view` (eye) at left; Float Button `Primary L` `copy` at right. No tab bar on a detail.
- **Interactions implied:** eye reveals the password; primary copies the password; Copy, Reveal and Open act on their rows; edit opens the editor; overflow opens the item's menu.

### Phone 03 — Item, Passkey (`40:442`)

- **Top row:** back at left; overflow at right (no edit).
- **Header:** overline "Passkey // no password"; title "Tailscale"; "login.tailscale.com".
- **Fields:** Account "kestrel.04@proton.me"; Created "2026.08.14 // this phone"; Last used "Today 09:02 // MacBook"; Synced to "3 devices" with action "Show".
- **Note block:** "How it works" — "Tailscale never had a password for this account. Signing in asks for Face ID, then Lockdown answers for you."
- **Bottom row:** only a Float Button `Primary L` `fingerprint-recognition` at right. What it does is not stated (see open questions).

### Phone 04 — Item, Card (`40:483`)

- **Header:** overline "Card // Visa"; title "Everyday card" (36 high, a smaller title role than 02).
- **Card art (not a component):** a neutral panel 358 × 172 with a 4 px primary top edge: "Visa // personal", "•••• •••• •••• 4417", "Expires 08/29", "CVC •••".
- **Fields:** Number "•••• 4417" with "Reveal"; Security code "•••" with "Reveal"; Billing ZIP "95814"; Autofill "Checkout pages only".
- **Chrome:** back, edit, overflow at top; eye at bottom left; primary `copy` at bottom right.

### Phone 05 — Item, Secure note (`40:539`)

- **Header:** overline "Secure note // edited NOV 08"; title "Cabin Wi-Fi".
- **Fields:** Network "PineHollow-Guest" with "Copy"; Password "••••••••••" with "Reveal".
- **Note block:** label "Note"; body text "Router is behind the wood stove. Restart it if the signal drops after 22:00. Booking PH-20817, Nov 20 to 22."
- **Chrome:** back, edit, overflow at top; only the primary `copy` button at the bottom (no eye).

### Phone 06 — New item, type sheet (`40:575`)

- **Purpose:** pick what to save. Opens from the `add` button.
- **Behind:** the Items list (no chips, no status strip) under a Scrim.
- **Sheet (y=512, 332 high):** a grabber; Sheet Header with overline "New item // personal vault", title "What are you saving?" and a close Float Button. Five Nav Items with icon, name and a count at right: Login 142, Passkey 061, Card 004, Secure note 023, One-time code 018.
- **Interactions implied:** a row opens the form for that type (07). Close or scrim dismisses.

### Phone 07 — New item, Login (`40:915`)

- **Purpose:** the create form, full screen.
- **Top row:** Float Button `close` at left; centred title "New login" (subtitle role); Float Button `Primary L` `checkmark` at right (save).
- **Fields:** Text Field "Website" = "github.com"; Text Field "Username" = "kestrel04"; Text Field "Password" in `Focus` state (green border) showing "q7#Vw2!mLx9@Rk4$Tz8&Hn3p" in clear, with helper "Generated // 24 characters, symbols on. Strong."
- **Toggle Row:** "Add a one-time code" / "Scan the QR code GitHub shows after sign-in." (on).
- **Field Row:** Vault "Personal" with action "Change".
- **No bottom row.** Save is the top-right primary button; close cancels.

### Phone 08 — Codes (`40:954`)

- **Header:** overline "Codes // 018 // refresh every 30 s"; title "Codes" with count "018". Tab Bar: Codes tab active.
- **List (rows 100 px, not a component):** issuer and account at left, code in mono at right, a 30-segment bar and seconds left under them. Steam / kestrel.04 / "R7K2N" / "18 S"; GitHub / kestrel04 / "482 193" / "23 S"; Fastmail / kestrel.04@proton.me / "019 552" / "4 S" — its bar and seconds are red (about to expire); Synology / admin / "330 918" / "23 S"; Stripe / kestrel.04 / "771 404" / "23 S".
- **Interactions implied:** tap a row to copy its code (not drawn as a control).

### Phone 09 — Health (`40:1201`)

- **Header:** overline "Health // checked 09:40"; hero number "92" in the primary green (148 px tall) with "/100" in mono beside it.
- **Metrics (three Metric tiles, each with a top rule):** Weak "03" "of 248"; Reused "02" "sites"; Exposed "00" "breaches".
- **Section Header** "Fix first" with count "03". List Rows: Ticketmaster / "ticketmaster.com // 9 characters" / "Weak"; Synology / "quickconnect.to // same as router" / "Reused"; Stripe / "dashboard.stripe.com // 2019" / "Old" (fading under the chrome).
- **Tab Bar:** Health tab active. Row → the fix screen (10).

### Phone 10 — Health, weak password (`40:1394`)

- **Top row:** back only. **Header:** overline "Health // fix 1 of 3"; title "Ticketmaster".
- **Banner `Tone=Critical`** (dark red fill, red border, `warning--alt`): "Weak password" / "9 characters, all lowercase. A laptop guesses this in under an hour."
- **Fields:** Password "•••••••••" with "Reveal"; Last changed "2021.03.14"; Also used on "None".
- **Note block:** "Next step" — "Open ticketmaster.com, choose Change password, and Lockdown fills a new 24-character one."
- **Bottom row:** primary Float Button `launch` at right (open the site).

### Phone 11 — Sign-in request, review sheet (`40:1441`)

- **Behind:** the Items list under a Scrim.
- **Sheet (y=388 to bottom):** grabber; Sheet Header overline "Sign-in request // 00:40 ago", title "Steam on a Windows PC", close button. Field Rows: Account "kestrel.04"; Device "Windows 11 // Edge 131"; Near "Sacramento, CA"; Time "14:31". Text: "Not you? Deny, and Lockdown locks this login until you change the password." Buttons: `Secondary M` "Deny" with `close` icon; `Primary M` "Approve with Face ID" with `fingerprint-recognition` icon.
- **Rule shown:** the approval is two explicit, labelled buttons inside a review sheet. It is never a swipe.

### Phone 12 — Vaults, switch sheet (`40:1775`)

- **Sheet (y=468):** Sheet Header overline "Vaults // 02", title "Switch vault", close. Nav Items: "Personal" 231 (`Active`, `user--avatar`), "Family" 017 (`user--multiple`), "New vault" (`add`). Section Header "Shared with" "03". List Row: Family / "3 members // you own it" / "Owner".
- **Interactions implied:** a vault row switches the list's scope and closes; "New vault" starts creating one; the Family row opens that vault's sharing.

### Phone 13 — Locked (`40:2146`)

- **Content (y=260–608, left aligned):** App Lockup; overline "Locked // idle 05:00"; display title "Lockdown is locked."; text "Personal and Family are encrypted on this phone. Face ID opens them."; Text Field label "Master password", placeholder "Type instead of Face ID".
- **Bottom:** primary Float Button `fingerprint-recognition` at right. No top row, no tab bar.

### Phone 14 — Search, no results (`40:2171`)

- **Top row:** back only. **Field:** Text Field `Focus`, label "Search Personal and Family", value "netflix".
- **Empty State:** overline "Results // 00"; title "No item for netflix."; text "Nothing in Personal or Family matches. Save it from the browser next time you sign in, or add it here."; Button `Secondary M` "New login".
- **Bottom row:** the search Float Button is now `Primary` (search is the active mode); Tab Bar and `add` stay.

### Phone 15 — Search, results (`40:2225`)

- Same chrome as 14, value "git". Results grouped by vault: Section Header "Personal" "02" — GitHub / "github.com // kestrel04" / "Login + code"; GitLab / "gitlab.com // kestrel.04" / "Passkey". Section Header "Family" "01" — Gitea at home / "git.home.arpa" / "Login".

### Phone 16 — Settings (`40:2401`)

- **Top row:** back at left; centred title "Settings". No bottom row.
- **Security:** Field Row Auto-lock "After 5 minutes" / "Change"; Toggle Row "Face ID" / "Opens the vault and approves sign-ins." (on); Field Row Clipboard "Clears after 90 s" / "Change".
- **Passkeys:** Toggle Row "Lockdown as passkey provider" / "Apps and sites save passkeys here." (on).
- **Devices 03:** Field Row "This phone" "Now"; "MacBook" "Today 09:02" / "Remove".

### Shared desktop chrome (frames 01–09, 11, 12)

- **Sidebar (x=48, 204 wide, on the ground colour, no panel fill):** App Lockup at y=16. Button `Primary M` "New item" with `add`, full width, at y=80. Group "Items // 06 types": Nav Items All items 248 (`folder`), Logins 142 (`password`), Passkeys 061 (`locked`), Codes 018 (`time`), Cards 004 (`wallet`), Notes 023 (`document`). Group "Vaults // 02": Personal 231, Family 017. Group "Tools": Health 092 (`checkmark--outline`). Pinned at the bottom: Settings (`settings`). Active Nav Item: primary soft fill, counts in mono at right.
- **Top bar (y=28):** breadcrumb overline at left of the content area (x=276), for example "Items // All"; a status overline at right ("Health // 092 // 3 weak"); a 1 px rule under both at y=63.
- **Panes:** list pane x=276–708 (432 wide); a 1 px vertical rule at x=720; detail pane x=744–1392 (648 wide).

### Desktop 01 — Items, Login with sign-in request (`41:720`)

- **List pane:** Text Field placeholder "Search 248 items". Items grouped **by first letter**: a large "S" with "// 04", rows Spotify, Steam (`State=Selected`: primary soft fill plus 2 px primary left edge), Stripe, Synology; "T" "// 02", rows Tailscale, Ticketmaster.
- **Detail pane:** overline "Login // passkey + code // Steam Guard"; display title "Steam"; mono "store.steampowered.com // added 2024.03.11".
- **Needs You (648 × 160, solid yellow):** overline "Sign-in request // 00:40 ago"; "Steam on a Windows PC is asking to sign in as kestrel.04."; Button `On needs-you M` "Review sign-in" (black fill); Button `On needs-you text M` "Deny" (text only).
- **Fields (Field Row `Default`, 52 px, label column then value then action):** Username / Copy; Password / Reveal; Passkey "Lockdown // 2026.10.02". Steam Guard code row: label, "R7K2N" large mono centred, "18 S", 30-segment bar across the pane. "Protected" note.

### Desktop 02 — Item, Passkey (`41:1147`)

- Sidebar: Passkeys active. Breadcrumb "Items // Passkeys". The list is the same letter-grouped list with Tailscale selected (the list is not filtered to passkeys in the drawing).
- Detail: overline "Passkey // no password"; title "Tailscale"; fields Account, Created, Last used, Synced to / "Show"; "How it works" text (says Touch ID here).

### Desktop 03 — Item, Card (`41:1522`)

- Sidebar: Cards active. Breadcrumb "Items // Cards". List pane: Section Header "Cards" "04" (no search field, no letter groups); rows Everyday card / "Visa // •••• 4417" / "Personal" (selected); Travel card / "Mastercard // •••• 0932" / "Personal"; Family card / "Visa // •••• 6120" / "Family"; Library card / "Sacramento PL // 2900..." / "Family". The right-hand meta is the **vault name** here, not the method.
- Detail: overline "Card // Visa // personal"; title "Everyday card"; card art 420 × 164 with the primary top edge; fields Number / Reveal, Security code / Reveal, Billing ZIP, Autofill "Checkout pages only" / "Change".

### Desktop 04 — Item, Secure note (`41:1813`)

- Sidebar: Notes active. List: Section Header "Notes" "023"; rows Cabin Wi-Fi / "edited NOV 08" / "Personal" (selected); Router admin / "edited OCT 21" / "Family"; Passport numbers / "edited 2025.06.02" / "Family"; Recovery codes // GitHub / "edited 2024.01.17" / "Personal".
- Detail: overline "Secure note // edited NOV 08"; title "Cabin Wi-Fi"; Network / Copy; Password / Reveal; "Note" body text.

### Desktop 05 — New item, Login (`41:2089`)

- **Dialog (640 × 592, centred, over a Scrim; not a component):** header with overline "New login // personal vault", title "github.com" (the title follows the website typed), close Float Button `Neutral M`. Body: Text Fields Website, Username, Password (`Focus`, generated, helper line), Toggle Row "Add a one-time code", Field Row Vault "Personal" / "Change". Footer at right: Button `Secondary M` "Cancel"; Button `Primary M` "Save login" with `checkmark`.

### Desktop 06 — Codes (`41:2487`)

- Sidebar: Codes active. Breadcrumb "Items // Codes"; right status "Refresh every 30 s". Full-width page (no list/detail split): overline "Codes // 018"; display title "Codes".
- **Grid of code tiles (3 columns, 348 × 170, raised panel with a hairline border; not a component):** issuer, account in mono, the code in a large heavy sans (not mono), 30-segment bar and seconds. Steam R7K2N 18 S; GitHub 482 193 23 S; Fastmail 019 552 4 S (red); Synology 330 918; Stripe 771 404; Cloudflare 204 667.

### Desktop 07 — Health (`41:2803`)

- Sidebar: Health active. Breadcrumb "Tools // Health"; right "Checked 09:40". Overline "Health // personal + family"; hero "92" in green with "/100".
- **Metrics (four):** Weak 03 "of 248"; Reused 02 "sites"; Old 07 "over 3 years"; Exposed 00 "breaches".
- **Two columns of lists:** Section Header "Fix first" 03 with rows Ticketmaster / Weak, Synology / Reused, Stripe / Old. Section Header "Good news" 02 with rows "No breaches" / "checked against 15.2 B leaked accounts" / "00"; "Passkeys" / "61 sites no longer need a password" / "061".

### Desktop 08 — Health, weak password (`41:3131`)

- Breadcrumb "Tools // Health // Ticketmaster"; right "Fix 1 of 3". List pane: Section Header "Fix first" 03 with the three rows, Ticketmaster selected.
- Detail: overline "Health // weak password"; title "Ticketmaster"; "ticketmaster.com"; Banner `Critical`; fields Password / Reveal, Last changed, Also used on "None"; text "Open ticketmaster.com, choose Change password, and Lockdown fills a new 24-character one."; Button `Primary M` "Open ticketmaster.com" with `launch`; Button `Secondary M` "Skip for now".

### Desktop 09 — Sign-in request, review (`41:3394`)

- **Dialog (560 × 476, centred, over a Scrim):** overline "Sign-in request // 00:40 ago"; title "Steam on a Windows PC"; close. Field Rows Account, Device, Near, Time. Text "Not you? Deny, and Lockdown locks this login until you change the password." Footer: Button `Secondary M` "Deny" with `close`; Button `Primary M` "Approve with Touch ID" with `fingerprint-recognition`.

### Desktop 10 — Locked (`41:3784`)

- No sidebar, no top bar. One 432-wide column, left aligned, centred on the page: App Lockup; overline "Locked // idle 05:00"; display title "Lockdown is locked."; "Personal and Family are encrypted on this Mac. Touch ID opens them."; Text Field "Master password" / "Type instead of Touch ID"; Button `Primary M` "Unlock with Touch ID".

### Desktop 11 — Search, no results (`41:3804`)

- Breadcrumb "Items // Search"; right "00 results". List pane: Text Field `Focus` with label "Search Personal and Family", value "netflix". Empty State in the list pane: "Results // 00", "No item for netflix.", the same text, Button `Secondary M` "New login". The detail pane is empty.

### Desktop 12 — Settings (`41:3911`)

- Sidebar: Settings active. Breadcrumb "Settings"; right "Lockdown 1.8". Overline "Settings // this Mac"; title "Settings". Two columns (534 wide each).
- **Left:** Section Header "Security": Auto-lock "After 5 minutes" / Change; Toggle Row "Touch ID" / "Opens the vault and approves sign-ins."; Clipboard "Clears after 90 s" / Change. Section Header "Passkeys": Toggle Row "Lockdown as passkey provider".
- **Right:** Section Header "Devices" 03: This Mac "Now"; iPhone "Today 09:41" / Remove; iPad "NOV 02" / Remove. Section Header "Account": Emergency kit "Saved 2025.01.04" / Print; Sign out everywhere "3 devices" / Sign out.

### States 01 — Swipe actions (`51:8213`)

- Scrolled chrome (small centred title "Items", lockup shows only the "L" mark).
- **Trailing swipe (row 1, Steam, slid 240 px left):** three Swipe Actions, 80 px each: "More" (`overflow-menu--horizontal`, neutral), "Code" (`time`, neutral), "Password" (`copy`, `Tone=Primary`, outermost).
- **Leading swipe (row 3, Stripe, slid 80 px right):** one Swipe Action "Favorite" (`star`, `Tone=Primary`).

### States 02 — Scrolled, dock minimized (`51:8443`)

- Top: lockup collapsed to the "L" mark; small centred title "Items"; avatar button; a hairline under the top row at y=111. The large title, overline and chips are gone.
- Bottom row: search button; the Tab Bar shrunk to one 48 px tab (the active one); the status strip moved into the row as an Accessory `Tone=Neutral` (190 wide) with two lines, "Personal vault // 248" and "Sign-in request // St…" (truncated); the `add` button.
- Note: in the bottom row the sign-in request is drawn in the **neutral** tone, not yellow.

### States 03 — Quick create (`51:8659`)

- The list dims under a Scrim. The `add` button becomes a primary `close`. A menu panel (240 × 196) anchored above it: overline "Create // long press"; Nav Items Login, Passkey, Card, Secure note (no counts).

### States 04 — Loading (`51:8898`)

- Header: overline "Personal vault // 248"; title "Items". Five skeleton rows (two grey bars each, hairline between rows). Accessory `Tone=Neutral` above the bottom row: "Unlocking // Personal + Family" / "Decrypting 248 items".

## Navigation model and flows

### Sections

| Place | Phone | Desktop |
|---|---|---|
| Items (home) | Tab 1 (`password` icon); filter chips All / Logins / Passkeys / Cards (… more) | Sidebar group "Items": All items, Logins, Passkeys, Codes, Cards, Notes |
| Codes | Tab 2 (`time`) | Sidebar "Codes" (inside the Items group) |
| Health | Tab 3 (`checkmark--outline`) | Sidebar group "Tools": Health |
| Vaults | Switch sheet (12) | Sidebar group "Vaults": Personal, Family |
| Settings | Avatar button, top right → full-screen Settings with back | Sidebar bottom: Settings |
| Create | Primary `add` button, bottom right → type sheet → form; long press → quick create | Primary "New item" button at the top of the sidebar → dialog |
| Search | Search button, bottom left → search screen (button turns primary) | Search field at the top of the list pane |

- **Status strip uses:** a pending sign-in request (needs-you, with "Review"); unlock progress ("Unlocking // … / Decrypting 248 items", neutral); when scrolled, the vault name plus the pending request, inside the bottom row.
- **Desktop top bar:** breadcrumb at left, one line of status at right (health summary, "Refresh every 30 s", "Checked 09:40", "Fix 1 of 3", "00 results", the app version on Settings).
- **Switcher:** the vault. On desktop it is the sidebar's Vaults group. On phone it is the switch sheet; the decision record also allows a sideways swipe on the top switcher.
- **Row swipes (phone):** left reveals More, Code, **Password** (copy password; a full swipe runs it). Right reveals Favorite.
- **Safety rules (decision record §6, and they matter most here):**
  - Approvals never happen on a swipe. A sign-in request always opens the review sheet or dialog first.
  - A needs-you strip cannot be swiped away.
  - A full swipe only runs a reversible action (copy; favourite).
  - A leading swipe starts clear of the system back edge.

### Flows

1. **Open an item:** Items list (01) → tap a row → detail (02–05) → back. Desktop: select a row; the detail fills the right pane (D01–D04).
2. **Copy a password:** detail → primary copy button (phone) or the row's Copy action (desktop). Or from the list: swipe left, full swipe (States 01).
3. **Create:** `add` (01) → type sheet (06) → form (07) → save (top-right check) → the new item's detail. Desktop: "New item" → dialog (D05) → "Save login". Shortcut: long press `add` → quick create (States 03) → form.
4. **Edit:** detail → `edit` → the same form, filled (not drawn).
5. **Search:** search button (01) → search screen with focus → results grouped by vault (15) or the empty state (14) → "New login" opens the form with the query. Desktop: type in the list pane's field (D11).
6. **Codes:** Codes tab (08) / sidebar Codes (D06) → tap a code to copy.
7. **Health:** Health tab (09) / sidebar Health (D07) → a "Fix first" row → fix screen (10 / D08) → "Open (site)" or "Skip for now" → next ("Fix 1 of 3").
8. **Sign-in request:** the strip (01) or the Needs You block on the item (D01) → "Review" → sheet (11) / dialog (D09) → "Deny" or "Approve with Face ID / Touch ID". "Deny" is also offered as a text button on the desktop Needs You block.
9. **Switch vault:** open the switch sheet (12) → pick a vault. Desktop: click a vault in the sidebar.
10. **Lock and unlock:** idle → Locked (13 / D10) → biometric button, or type the master password → loading (States 04) → Items.
11. **Settings:** avatar (phone) or sidebar Settings → Settings (16 / D12) → "Change", "Remove", "Print", "Sign out".
12. **Scroll:** on scroll the chrome collapses (States 02); pull down to refresh (decision record §6; not drawn).

## Code today

### The UI packages and which the redesign touches

| Package | What it is | Unicron today | Redesign |
|---|---|---|---|
| `apps/desktop` | Tauri 2 shell. React UI in `src/`, Rust shell in `src-tauri/` (feature `shell`). | ui 0.22.0, tokens 0.14.0 | **Yes.** All views live here. Matches the Figma desktop row, and the phone row at narrow width. |
| `apps/web` | Web vault, served by the self-host server at `/vault/`. Core compiled to WebAssembly in a worker. | ui 0.22.0, tokens 0.14.0 | **Yes, by construction.** It imports the desktop's views (`@/…` alias points at `apps/desktop/src`; `apps/web/src/index.css` has `@source "../../desktop/src"`). Its own screens: sign-in, unlock, Links, People, web Settings, key pages, link page (`apps/web/src/features/`). |
| `design/capture` | The design-review harness: mounts the real desktop, web and extension UI over a fake core and one fixture. | ui 0.22.0, tokens 0.14.0 | **Yes.** It is the screenshot tool for verification, and it compiles all three surfaces. |
| `extension` | MV3 extension, Chromium and Firefox. Popup in React on Unicron (`src/popup/popup.tsx`, 561 lines, self-contained). In-page frames in plain HTML and CSS (`src/pages/frame.ts`, `static/ui.css`, `static/tokens.css`). | ui 0.12.0, tokens 0.6.0 | **Partly.** No Figma screen. It needs the version jump and the new theme; its layout is not designed. |
| Rust crates and `bins/` | Core, server, CLI. | — | No, except where a design feature needs new core data (see gaps). The server's own admin pages are plain HTML from Rust and are out of scope. |

There is **no native mobile target** and no Tauri mobile build (`apps/desktop/src-tauri/` has no `gen/android` or `gen/apple`). Native mobile and OS-level integration are deferred (D122). The web vault has no web app manifest and no service worker. "Mobile" today means the responsive web UI only.

### How the three surfaces share UI code

- `apps/web` and `design/capture` compile `apps/desktop/src` directly. A change to a desktop view changes the web vault and the harness in the same commit. The last Unicron bump (`630b1de`, PR #59) says so: "The desktop, the web vault and the review harness move together".
- Each of the four packages is **its own pnpm root** with its own `pnpm-lock.yaml` and `pnpm-workspace.yaml`. A Unicron bump edits all of them.
- The extension shares no view code with the app. Its popup imports `@unicron/ui` components itself. Its in-page frames import nothing a page could influence; they get Unicron's colours from `extension/static/tokens.css`, which `extension/scripts/tokens-css.mjs` generates from the installed `@unicron/tokens` (test: `extension/test/tokens.spec.ts`).

### Framework, routing, state, styling

- React 19.2, Vite 8, TypeScript 5.9, Tailwind 4 through `@tailwindcss/vite`, Base UI, `sonner` toasts, `next-themes` (used by the desktop only; the web vault follows the system setting itself).
- **No router.** `apps/desktop/src/App.tsx` holds `nav: { area, view, scope?, device? }` in React state. `Area` = `vault | codes | security | devices | recovery | status | settings | sharing | people`. The web vault has the same in `apps/web/src/app/web-app.tsx`, plus a few hash routes (`#/devices`, link and key pages).
- State is React state and context providers. Each host capability is a "client" behind a provider (`core/client.ts`, `features/*/…-client.ts`), bound to Tauri commands on desktop (`src/app/tauri-*.ts`), to the worker on the web (`apps/web/src/core/web-*.ts`) and to the fake core in the harness.
- Styling: `@import "@unicron/ui/styles"`, then `apps/desktop/src/styles/app-extension.css` (Lockdown's roles and density knobs) and `dialog-actions.css`. The web vault imports the same two files from the desktop folder.

### Where Unicron is consumed

- **Dependencies:** `@unicron/ui` and `@unicron/tokens` as GitHub release tarball URLs in each `package.json`; an `overrides` entry for `@unicron/tokens` and a `patchedDependencies` entry in each `pnpm-workspace.yaml`.
- **Patches:** `patches/@unicron__ui@0.22.0.patch` and `patches/@unicron__ui@0.12.0.patch`. Both make `Icon` draw a glyph by codepoint, because Apple's WebKit does not shape ligatures in SVG text (docs/plan/38-mac-fixes.md §2). `apps/desktop/scripts/icon-codepoints.ts` is the Vite plugin that feeds it.
- **Tokens CSS:** `@import "@unicron/ui/styles"` in `apps/desktop/src/index.css`, `apps/web/src/index.css`, `design/capture/src/styles.css`, `extension/src/popup/popup.css`; the generated `extension/static/tokens.css`.
- **App-extension tokens:** `apps/desktop/src/styles/app-extension.css` (233 lines). Roles: `--surface-chrome`, `--surface-canvas`, `--surface-selected`, `--surface-locked`, `--secure` (+ `-foreground`, `-text`), `--danger`, `--attention` (+ `-foreground`, `-text`), `--area-codes` (+ `-foreground`, `-text`), `--sidebar`. Density knobs `--c-row-height`, `--c-nav-row-height`, `--c-page-gutter`, `--c-shell-list-width`, `--c-shell-sidebar-width`, welcome-layout knobs, switched by `:root[data-density="compact"]`. Print rules for `[data-print-card]` and `[data-print-page]`. Rule of the file: aliases only, no raw values.
- **Components:** imported across `apps/desktop/src` (about 608 `className=` uses in non-test files). The six security components come from sub-paths: `@unicron/ui/security/approval-sheet`, `…/crown-jewel`, and SecretField, CodeDisplay, LargeTypeView, RiskTierBadge.
- **Icons:** Material Symbols names through Unicron's `Icon` / `IconName` (for example `inventory_2`, `passkey`, `timer`, `content_copy`). The design uses IBM Carbon.

### Theme and light/dark today

- Desktop: `next-themes` `ThemeProvider attribute="class" defaultTheme="system" enableSystem` in `App.tsx`. It writes an inline script, which the desktop CSP allows.
- Web vault: `apps/web/src/theme.ts` `followColorScheme()` toggles `.dark` from `prefers-color-scheme`, because the web CSP runs no inline script.
- Extension frames: `@media (prefers-color-scheme: dark)` only; a frame cannot be given a class.
- There is **no user setting for theme** (Settings → Appearance holds density only) and no app-level theme attribute.

### Current screens and the file behind each

| Screen (area) | File (under `apps/desktop/src/`) |
|---|---|
| Shell: sidebar, nav rows | `app/shell.tsx` (`AppShell`, `NavRow`) |
| Root, providers, area switch, toasts | `App.tsx` |
| Vault list + detail (`vault`) | `features/vault/vault-view.tsx`, `components/master-detail.tsx` (`MasterDetail`, `PaneHeader`) |
| List row, list model (views, sort, group, kinds, icons) | `features/vault/item-row.tsx`, `features/vault/list-model.ts`, `features/organization/row-menu.tsx` |
| Item detail, fields, code, crown jewel, Wi-Fi card, large type | `features/vault/detail-pane.tsx`, `item-field.tsx`, `code-display.tsx`, `crown-jewel.tsx`, `wifi-card.tsx`, `large-type.tsx`, `linked-field.tsx` |
| Item editor, generator, templates, new-item menu | `features/vault/item-editor.tsx`, `field-control.tsx`, `generator-options.tsx`, `template-designer.tsx`, `new-item-menu.tsx` |
| Vaults, folders, tags in the sidebar | `features/organization/organization-nav.tsx`, `name-prompt.tsx`, `organize-prompt.tsx`, `place-panel.tsx` |
| Codes (`codes`) | `features/codes/codes-view.tsx`, `use-codes.ts` |
| Security (`security`) — the design's "Health" | `features/security/security-view.tsx`, `finding-row.tsx`, `finding-actions.tsx`, `playbook-dialog.tsx`, `item-security.tsx`, `security-settings.tsx`, `pq-status-line.tsx` |
| Settings (`settings`) | `features/settings/settings-view.tsx` plus sections from `server/`, `backups/`, `browsers/`, `quick/`, `bridges/alias-settings.tsx`, `updates/about-section.tsx`, `sessions/` |
| Devices (`devices`) | `features/devices/devices-view.tsx`, `features/depth/add-device.tsx`, `join-device.tsx`, `security-keys.tsx` |
| Sharing (`sharing`) | `features/sharing/*` |
| Recovery (`recovery`), kit | `features/recovery/recovery-view.tsx`, `features/account/kit-dialog.tsx` |
| Status (`status`) | `features/status/status-view.tsx`, `once-page.tsx` |
| Unlock, first run, join, migration, forgot password | `features/unlock/*` (`unlock-screen.tsx`, `first-run.tsx`, `welcome.tsx`, `locked-wash.tsx`, …) |
| Quick-access palette (⌘K) and quick window | `features/palette/quick-palette.tsx`, `app/quick-window.tsx` |
| Approvals: passkey request, browser pairing, device approval seam, gate | `features/passkeys/passkey-approval-dialog.tsx`, `features/browsers/pairing-dialog.tsx`, `features/approvals/approval-sheet.tsx`, `app/gate.tsx` |
| TV sign-in scan | `features/scan/scan-dialog.tsx` |
| Web-only: sign-in, unlock, Links, People, Settings, Security line | `apps/web/src/features/*.tsx`, shell use in `apps/web/src/app/web-app.tsx` |
| Extension popup; in-page menu, save prompt, passkey sheet | `extension/src/popup/popup.tsx`; `extension/src/pages/frame.ts` |

### The navigation shell today

- **Desktop width (`md`, 48 rem and up):** a left sidebar (`--c-shell-sidebar-width`, 240 px) on `bg-surface-chrome` with: a read-only persona select; ten views (All items, Favourites, Passkeys, Codes, Wi-Fi, Contacts, Expiring, Needs attention, Archived, Deleted) with counts; Vaults with folders, and Tags (`OrganizationNav`); a separator; six screens (Security, Sharing, Devices, Recovery, Status, Settings; the web vault has Links, People, Devices, Security, Settings); a footer with the restart row and backup line; Lock. Then a list pane (384 px) and a detail pane.
- **Phone width (below `md`):** there is a layout, but it is the one the 2026-10-29 design review calls broken (R15). The sidebar becomes a horizontally scrolling strip of buttons across the top. `MasterDetail` shows one pane at a time with a Back button. There is no tab bar, no floating chrome, no sheet navigation, no gestures.
- Unicron's `AppFrame`, `AppFrameNav` and `useViewport` (ui 0.18–0.21) are **not used** anywhere in Lockdown.
- The list groups **by kind** by default with a sort menu (title, recently changed, recently used) and a group toggle (D93, Sean's decision). The pane header also has Quick access (⌘K), Find duplicates and the New item menu.

### Local components that the new Unicron components would replace

| Local today | Replaced by |
|---|---|
| `NavRow` in `app/shell.tsx` (a ghost `Button` with a depth spacer) | Nav Item |
| The sidebar strip and `AppShell` layout | the new desktop sidebar pattern; Tab Bar, Dock Tab, Float Button, App Lockup, Accessory on phone |
| `PaneHeader`, `MasterDetail`'s header and Back bar | page header (overline + title + count) and the phone top row |
| `ItemRow` (Unicron `Item` + media icon + method glyphs + copy button) | List Row `Inline` |
| List group header `h2` in `vault-view.tsx` | Section Header; the letter header |
| `Section` in `settings-view.tsx`, `Block` in `detail-pane.tsx` | Section Header |
| Plain label/value rows around fields | Field Row (with SecretField inside for hidden values) |
| "Item styled as tiles" for stats (brief §11.1) | Metric |
| Bordered `role=alert` sections (brief §11.1: no Alert/Callout) | Banner |
| `Empty*` usage in list and detail | Empty State |
| `NewItemMenu` (dropdown) | type sheet / quick-create menu built from Nav Items, Sheet Header |
| `LabelledActions` + `styles/dialog-actions.css` (keeps words on dialog buttons below `sm`) | Button at every width, if the new dialog and sheet footers keep labels (then delete the workaround) |
| `Skeleton variant="row"` use | the loading rows of States 04 |

Keep, never replace by hand: SecretField, CodeDisplay, LargeTypeView, CrownJewel*, ApprovalSheet, RiskTierBadge (see rules).

### Tests, CI and what ran here

CI is `.github/workflows/ci.yml`. The jobs that touch UI code, with their steps in order:

| CI job | Directory | Steps |
|---|---|---|
| `desktop` (desktop shell) | `apps/desktop` | apt: WebKitGTK and friends → `pnpm install --frozen-lockfile` → `pnpm typecheck` → `pnpm lint` → `pnpm test` → `pnpm build` → `pnpm ds:ratchet` → `cargo clippy -p lockdown-desktop --all-targets --features shell,dev-reset,demo-vault -- -D warnings` → `cargo test -p lockdown-desktop --features shell,dev-reset,demo-vault` |
| `desktop-bare` | `apps/desktop` | install → `pnpm typecheck && pnpm test && pnpm build` with `LOCKDOWN_DEVTOOLS=off` → `../../packaging/devtools/check.sh absent dist` → plain-join checks → clippy and tests with `--features shell` only |
| `web` | `apps/web` | install → `pnpm exec playwright install --with-deps chromium` → `pnpm build:wasm` → `pnpm typecheck` → `pnpm lint` → `pnpm test` → `pnpm build` → `cargo build -p lockdown-server -p lockdown-cli` (+ three fixture tools) → `pnpm e2e` |
| `design-capture` | `design/capture` | install → `pnpm typecheck` → `pnpm lint` |
| `engines` (desktop UI in WebKit and Chromium, Linux and macOS) | `design/capture` | install → `pnpm exec playwright install --with-deps <engines>` → `pnpm build` → `pnpm engine:check --engines <engines> --out <dir>` |
| `extension` | `extension` | install → Chromium and Firefox → `pnpm run build:wasm` → `pnpm run build:native` → `pnpm typecheck` → `pnpm build` → `pnpm ds:ratchet` → `pnpm test` |
| `check`, `deny`, `vet` | repo root | `cargo fmt --all --check`; `cargo clippy --workspace --all-targets -- -D warnings`; `cargo test --workspace --no-fail-fast`; `cargo deny check`; `cargo vet --locked` |

Test kinds:

- **Unit and component:** Vitest + Testing Library + jsdom. `apps/desktop/src/**/*.test.tsx`, `apps/web/src/**/*.test.ts(x)`.
- **End to end:** Playwright 1.56.1. `apps/web/e2e/*.spec.ts` (six files, about 250 role and label selectors) drive the real server and wasm core. `extension/test/*.spec.ts` drives the built extension, a native host and a red-team suite, with axe in `a11y.spec.ts`.
- **Visual:** no pixel-diff gate. `design/capture` produces PNGs at 1280, 900 and 390 px wide in light and dark plus axe results (`pnpm capture`), and a static review build (`pnpm review:build`). `pnpm engine:check` fails when an icon does not draw as one glyph or a print page would print the app behind it.
- **Lint:** `oxlint` with two React rules only (`apps/desktop/.oxlintrc.json`). There is no lint against hard-coded colours.
- **DSA ratchet:** `dsa.config.json` at the repo root scans `apps/desktop/src/**/*.tsx` against `@unicron/ui`; baseline `apps/desktop/.dsa/baseline.json` = **4** `classNameOverrides`, 0 style overrides, 0 spread props, 0 look-alikes. `extension/dsa.config.json` scans `src/popup/**/*.tsx`; baseline **0** everywhere. The ratchet fails when a count rises. A `className` on a Unicron component counts, so the redesign must get its look from Unicron props and tokens, not from classes.

Results in this container are under [Verification commands](#verification-commands).

### Rules that constrain the build

These come from the repo's docs and decision log. Each one limits how the redesign may be built. `docs/plan/11-desktop-design-brief.md` (the design contract, v1.0) and `docs/plan/10-desktop-shell.md` §3 are the sources unless a decision is named.

**Secrets and the UI**

- No secret crosses the bridge as a JavaScript string. `reveal` answers with raw bytes; the webview decodes once and zeroes the buffer; the string lives only in the component that shows it, for at most 30 s, and is dropped on hide, window blur, unmount and lock.
- Nothing secret lives in React state beyond the revealed field's lifetime. Lists and details hold masked summaries only.
- **The SecretField host contract.** Hidden values are shown and copied only through Unicron's `SecretField`, bound by `features/vault/item-field.tsx` as a `SecretFieldReferenceHost`: `host.copyRef()` asks the core to copy by item id and field, so no bytes cross the bridge for a copy; it returns the shell's copy number; `host.clipboardHolds(copy)` and `host.clear(copy)` use that number, so "Cleared" is only ever said about our own copy (D105, D115, D119). Reveal mode comes from settings: press-and-hold by default, toggle with a 30 s auto-hide as the option (D97). Inside a crown-jewel surface the reveal is a tap with a 20 s lifetime (D106). The redesign may restyle SecretField in Unicron; it may not rebuild reveal or copy from a Field Row and a Button in the app.
- Codes: the seed never reaches a shell. The Codes view draws values the core computed; copy goes through `copy_code` on the Rust clipboard path; Unicron's `CodeDisplay` owns the countdown and says "Cleared" only on a real clear.
- Typed secrets: a half-typed password clears when the window hides or after a minute out of focus, with a toast (D315, `features/hygiene/secret-wipe.ts`).

**Clipboard**

- A copy clears itself after a timer: default 30 s, range 10–90 s (the design's "Clears after 90 s" is inside the range). The clear runs only if the clipboard still holds what Lockdown wrote (a BLAKE3 hash is kept, never the value) and no later copy happened.
- Copies are marked to stay out of clipboard history and cloud clipboard (D316).
- In the web vault a copy goes through the page and may clear a later copy of the person's own (D178). Linux Wayland: copy works only while Lockdown has focus.

**Approvals and gates**

- Approvals, crown-jewel reveals, exports and device enrolment happen only in the app window or an OS surface, never in a web page. The extension can request them; it cannot host them (brief §6 rule 2, D98).
- Protected actions run a gate in the core first (D101): the platform check (Touch ID, Windows Hello) or the master password, asked through Unicron's `CrownJewelGate` in `app/gate.tsx`. The app window's plain confirm is never user verification (D207).
- "Approve" gate applies to: share a vault or item, pair a browser, approve a device, approve a TV sign-in, and more. Taking access away (remove a member, end a session, dismiss a finding) never asks (D132, D196, D221).
- Device codes are approved only when scanned from a screen in front of the person. `ApprovalSheet`'s `origin` prop encodes this; for a pasted or pushed code the component renders no approve control at all (brief §6 rule 4, D99, D310).
- Escape never approves. Approve, deny and "This wasn't me" are all reachable by keyboard.
- Dialog actions keep their words at every width (review R1): nothing security-relevant rides on an icon alone or on colour alone (brief §6 rule 5). Severities, tiers and states are words.

**Screen**

- While a reveal, large type, the Wi-Fi card or a shown code is drawn, the window is capture-protected (D316).
- Locked is the default state. Lock is never an animated transition; locked content disappears first, then the unlock screen draws. Behind the unlock screen nothing readable may be drawn (brief §4).

**Content Security Policy**

- **Desktop** (`apps/desktop/src-tauri/tauri.conf.json`): `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self' data:; connect-src ipc: http://ipc.localhost; object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'; frame-src 'none'`. Capabilities: `core:default` only.
- **Web vault** (`bins/server/src/web_vault.rs`, with a test that forbids `unsafe-inline`, `unsafe-eval`, `http` and `*`): `default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self'; connect-src 'self'; img-src 'self' data:; style-src 'self'; font-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'`.
- **Extension pages:** `script-src 'self' 'wasm-unsafe-eval'; object-src 'self'`.
- What this means for the redesign: no remote fonts or icon files (Geist, Geist Mono and Carbon must ship in the bundle; on the web as files, since `font-src` has no `data:`); no injected `<style>` tags and no inline scripts on the web (a Toaster that injects styles was already worked around); no remote images.

**Extension**

- In-page surfaces are fully opaque, at least 240 × 44 px, in an extension-origin frame in the top layer. Controls stay disabled until the frame has been visible and uncovered for 400 ms and ignore untrusted events (D159, D206, D331). The fill menu has two heights only.
- The frames load nothing a page could influence: plain HTML, `tokens.css`, `ui.css`.

**Dependencies and supply chain**

- **Rust:** `deny.toml` (cargo-deny): yanked crates denied, a licence allow-list, wildcards denied, unknown registries and git sources denied except `snds/ecosystem-identity` and `snds/app-updates`. `supply-chain/` (cargo-vet): audits imported from six public sets plus exemptions in `config.toml`; CI runs `cargo vet --locked`. A new crate needs a licence on the list and a vet entry, and the slice doc says so (examples: D458, D609, D666).
- **JavaScript:** each package is its own pnpm root; CI installs with `--frozen-lockfile`; `onlyBuiltDependencies` lets only `@snds/dsa` run an install script (`apps/web` and `design/capture` allow none); Unicron comes as pinned release tarballs with integrity hashes in the lockfile; local changes to a dependency are a named patch in `patches/`. Playwright is pinned at 1.56.1. `.github/workflows/reproducible.yml` rebuilds the extension zip and checks it is byte-identical, so its lockfile changes are visible there.
- A redesign should add **no new runtime dependency** to the app packages. Anything new (a gesture helper, an icon package, fonts) should arrive inside `@unicron/ui` / `@unicron/tokens` and be recorded.

**Decisions, slices and docs**

- `docs/plan/decisions.md` is the decision log: one table row per decision, `D###`, newest at the bottom, each with a "Plain version" sentence and a status. The last row is **D692**. Slices take a block of ten numbers (slice 59: D680–D689).
- Who decides (D38): Sean decides scope and anything a person sees or does; security-model details are the building session's call, recorded and tagged "audit item". Decisions that change what a person sees are **flagged for Sean** (D375 is the last review of those).
- Each slice has a numbered plan doc, `docs/plan/NN-name.md` (latest: `61-server-updates.md`). Its shape: a status line, "For future agent" (TL;DR, read with, do not), numbered sections, "Tests and what is not proven", "Gaps", **"unicron host-contract gaps"** (what Unicron was missing; "none hit" when none), "Proposed decisions". After the slice merges, a "Fold slice N: D###–D###" commit copies the decisions into `decisions.md`.
- Also kept current: `docs/plan/11-desktop-design-brief.md` (screen inventory §3.2–§3.5, token roles §8, recorded gaps §11), `docs/plan/10-desktop-shell.md` (§3 secret handling, §4 the app-extension table), `docs/plan/12-feature-status.md` / `feature-status.json`, `design/capture` states for every new screen, and the vault baton `07-projects/28-lockdown/SESSION-STATE.md` plus the status page (rebuilt with `build-roadmap.py`).
- Commits: personal-solo repo; work lands as squash-merged PRs titled "Slice N: …" or by subject, with the Unicron versions in the title when they change. Each commit ends with the session trailer lines, as recent commits do. The baton's own lesson: local runs with a shared cargo target can mislead, so CI on a clean checkout is the real check.

**How a Unicron bump is recorded (precedent: `630b1de`, and D115–D119)**

1. `package.json` (both tarball URLs), `pnpm-workspace.yaml` (`overrides` and `patchedDependencies`) and `pnpm-lock.yaml`, in every package that moves.
2. The patch in `patches/`: ported to the new version, or deleted when Unicron ships the fix. Say which in the commit.
3. For the extension: regenerate `static/tokens.css` (`node scripts/tokens-css.mjs`).
4. A commit title that names the versions ("… @unicron/ui 0.12 -> 0.22, tokens -> 0.14").
5. The slice doc's "unicron host-contract gaps" section, and a decision row when the bump changes behaviour or look (D115–D119 did).
6. The ratchet baseline may only fall. Re-run the capture, since screenshots shift.

**From the baton**

- The Live handoff names no redesign work. Its "In-flight / do-not-touch" line (a builder on `slice/cli-popup`, D440–D449) is older than the Last action (2026-11-07, slice 59 merged, "No builder running"); `git log` shows main at `0a3f7f0` with that work long merged. Treat nothing as in flight, and confirm with Sean before starting.
- Waiting on Sean: design review items R8–R15 and several wording decisions. The redesign answers R8 (flat item detail), R10 (the editor), R11 (the sidebar), R13 (Security) and R15 (phone width) by a new design; say so when recording decisions.
- Builder rules for parallel work: export `CARGO_PROFILE_DEV_DEBUG=line-tables-only` and `CARGO_INCREMENTAL=0`; with a shared cargo target, touch the crate roots before each cargo run; run one `--features shell` or bundle build at a time; give each end-to-end run its own binaries and port (`LOCKDOWN_SERVER_BIN`, `LOCKDOWN_CLI_BIN`, `LOCKDOWN_E2E_PORT`, `LOCKDOWN_TEST_BINS`).
- Blocked elsewhere and not part of this work: CXF bytes, the D493 group container.

## Screen-to-code map

"Restyle" keeps the structure; "restructure" changes it; "new" has no code today.

| Figma screen | Code today | Change |
|---|---|---|
| Phone chrome (top row, bottom row, tab bar, strip, scroll) | `app/shell.tsx` strip + `MasterDetail` | **New** phone shell. |
| Desktop chrome (sidebar, top bar, panes) | `app/shell.tsx`, `organization-nav.tsx`, `master-detail.tsx` | **Restructure:** new groups, New item button in the sidebar, breadcrumb and status bar; panes lose their chrome fill. |
| Phone 01 / Desktop 01 list | `vault-view.tsx`, `item-row.tsx`, `list-model.ts` | **Restructure:** List Row with methods as words; filter chips by kind (phone); letter grouping (desktop); search field. Sort, palette, duplicates and the row menu need a new home. |
| 02–05 / D01–D04 item detail | `detail-pane.tsx`, `item-field.tsx`, `code-display.tsx`, kind layouts | **Restructure:** header (overline, display title, site), Field Rows, code row with segmented countdown, card art, note block, phone bottom buttons. Everything else the detail holds today (websites and match rules, files, sharing, protection, history, tags, lookalike warning, conflict copy, crown-jewel surface) is not drawn and must be restyled by the same rules. |
| 06 type sheet, States 03 quick create | `new-item-menu.tsx` | **Restructure:** sheet on phone, long-press menu; the list must hold every creatable template, not five. |
| 07 / D05 new login | `item-editor.tsx`, `field-control.tsx`, `generator-options.tsx` | **Restructure:** full-screen form on phone, dialog on desktop; essentials first. |
| 08 / D06 Codes | `codes-view.tsx` over Unicron `CodeDisplayList` | **Restructure:** rows on phone, 3-column tiles on desktop, segmented countdown. |
| 09 / D07 Health | `security-view.tsx` | **Restructure** + data gaps (score, old). Rename Security → Health is a wording decision. |
| 10 / D08 Health fix | `finding-row.tsx`, `finding-actions.tsx`, `playbook-dialog.tsx`, `item-security.tsx` | **Restructure:** a finding becomes a list + detail pair with one primary action. |
| 11 / D09 sign-in review; strip; Needs You | `passkey-approval-dialog.tsx`, `approvals/approval-sheet.tsx` (drawn nowhere), `pairing-dialog.tsx` | **Restructure** around real pending requests + data gaps. |
| 12 vault switch sheet | `organization-nav.tsx` (sidebar Vaults), `name-prompt.tsx`, `sharing/vault-sharing.tsx` | **New** sheet on phone; data exists. |
| 13 / D10 Locked | `unlock/unlock-screen.tsx`, `welcome.tsx`, `locked-wash.tsx`; web: `web-unlock-screen.tsx`, `sign-in-screen.tsx` | **Restyle / restructure.** The biometric button exists but is disabled (quick unlock is not built). First run, join, migration and forgot-password share the layout and are not drawn. |
| 14, 15 / D11 Search | the query box in `vault-view.tsx`; `quick-palette.tsx` | **Restructure:** a search mode on phone; results grouped by vault; empty state with "New login". |
| 16 / D12 Settings | `settings-view.tsx` and its sections; `devices-view.tsx`; `recovery-view.tsx`; `sessions-section.tsx` | **Restructure** + gaps. Today's Settings has many more sections than drawn. |
| States 01 swipe | none | **New.** |
| States 02 scrolled | none | **New.** |
| States 04 loading | `Skeleton variant="row"` in `vault-view.tsx`; unlock spinner | **Restyle** + strip. |
| Not drawn at all | Sharing, Devices (as a screen), Recovery, Status, first run, join, kit, import/export, backups, palette, scan dialog, web Links / People / sign-in, extension popup and frames, server pages | Restyle by the new components and rules; decide their place in the navigation. |

### What must change in the shell

**Desktop**

- Sidebar: App Lockup; primary "New item" button; groups Items / Vaults / Tools; Settings pinned at the bottom; Nav Items with Carbon icons and mono counts. No panel fill; the 204 px column sits on the ground with 48 px page gutters.
- Top bar: breadcrumb overline from `nav` (area, view, scope, selected item) and a status overline at right, with a hairline under them.
- Panes: list 432 px, hairline divider, detail 648 px at 1440; decide how they flex at other widths (not drawn).
- Dialogs: header (overline, title, close), body, footer with labelled buttons, over a scrim (60% per the decision record).

**Phone (below the breakpoint)**

- Top row: App Lockup at left; avatar Float Button at right (→ Settings). On pushed screens: back at left, actions at right, an optional centred small title.
- Bottom row: search Float Button, icon-only Tab Bar (Items, Codes, Health), primary create Float Button. Every control 48 px (`size/control`), touch floor 44.
- Status strip (Accessory) above the bottom row.
- Scrolled: large title collapses to a small centred title; wordmark hides; Tab Bar shrinks to the active tab; the strip moves into the bottom row.
- Scroll-edge fade: a masked fill bound to the ground colour under the chrome; no blur.
- Sheets with a grabber and Sheet Header over a scrim (50%); full-screen forms with close and a primary check.
- Safe areas and the on-screen keyboard (Unicron's `AppFrame` already handles page lock, safe areas and keyboard; whether the new chrome builds on it is the Unicron plan's call).

**Gestures (Lockdown's actions and limits)**

- Trailing swipe: More (opens today's row menu from `features/organization/row-menu.tsx`: favourite, folder and tags, move to another vault — which runs the gate — and archive), Code (copy the current one-time code through `copy_code`), Password (copy through the core's `copy_secret`; the full swipe runs it).
- Leading swipe: Favorite (toggle; exists today in the row menu).
- A row offers only what it holds: `row.copy` is null for items with nothing to copy and for trashed rows; `row.codes` is 0 for items without a code. Hide or disable those actions; never show a dead one.
- Copy on a swipe still runs the gate. A crown jewel or an "Ask each time" item must open the gate in the app window after the swipe; the swipe alone never releases a value.
- Every swipe action also exists without a drag (WCAG 2.5.7, brief §7): through the row's menu, the keyboard and the detail screen.
- The sign-in strip cannot be swiped away, and no approval or denial runs on a swipe. "Swipe up on the status strip opens its sheet" opens the review; it decides nothing.
- Chrome gestures from the decision record (scrub along the tab bar, long press or swipe up on create, swipe up on search, sideways swipe on the vault switcher, pull to refresh = sync) come after the tap paths work.

**Theming**

- The app must run on `lockdown / graphite` (dark) and `lockdown / stone` (light): primary signal green (hue 152), secondary steel blue (hue 245), neutrals tinted by the primary.
- Today's mechanism is a `.dark` class from the system setting. The new theme needs an app identity on top (how Unicron exposes it is the Unicron plan's call; Lockdown sets it once, statically, in `apps/desktop/index.html`, `apps/web/index.html`, the capture harness pages and the popup page — not from an inline script on the web).
- `app-extension.css` must be rewritten onto the new roles. `--surface-chrome`, `--surface-canvas`, `--surface-selected` map to the new ground and selected-row roles. `--secure` (green "verified"), `--attention` and `--area-codes` (blue for Codes) need a decision each: the primary is now green, the secondary is now blue, and the system gains `needs-you` yellow and `critical`.
- The extension frames need the new roles in `static/tokens.css` and still switch by `prefers-color-scheme`.

**Icons and fonts (the build pipeline that changes with them)**

- Today icons are the Material Symbols font. Three Vite configs (`apps/desktop`, `apps/web`, `design/capture`) load the `iconCodepoints` plugin from `apps/desktop/scripts/icon-codepoints.ts`; `src/app/icon-codepoints.ts` (imported in both `main.tsx` files) hands the codepoints to the patched `Icon`; `patches/@unicron__ui@*.patch` adds that hook. When Unicron ships Carbon as SVG and drops the icon font, all of this goes in one slice: the plugin, the import, its test, both patches and the `patchedDependencies` entries.
- `design/capture/scripts/engine-check.ts` (CI job `engines`) measures that each icon draws as **one glyph** 24 px wide. With SVG icons that check has to be rewritten (for example: every icon has a non-empty box), not deleted, because it is the WebKit guard.
- `apps/web/vite.config.ts` already sets `assetsInlineLimit: 0`, so font files stay files and pass `font-src 'self'`. Keep it. The new font packages must not be loaded from a CDN or inlined.
- The same config has a `sonnerWithoutInlineStyle()` step that strips sonner's injected CSS and **throws** if sonner's code no longer matches. A Unicron release that moves sonner's version can break the web build there; check it on every bump.
- The web build also bakes subresource-integrity hashes and the wasm hash into the page; new assets go through the same plugin with no extra work, but nothing may be fetched at run time from another origin.

### What the design shows that the code has no data for

Rule: no fake data in product UI. Each row says the smallest honest build.

| Design shows | What exists | Smallest honest implementation |
|---|---|---|
| **Sign-in request** from another computer ("Steam on a Windows PC is asking to sign in as kestrel.04"), with Device, **Near** (a place), Time, "00:40 ago"; "Deny, and Lockdown locks this login until you change the password." | `PasskeyApprovalDialog`: a paired browser on this computer asks to use a passkey. The request carries `request_id`, `browser`, `text` and `expires_in_secs` only (`features/passkeys/passkey-client.ts`); it is polled every 1.5 s and answered through the Approve gate. Browser pairing works the same way. Adding a device is started from this device (`features/depth/add-device.tsx`: both sides show six digits, then the Approve gate), so it is not an incoming request. TV sign-in is a camera scan. `DeviceApproval` is wired and "drawn nowhere"; the core has no `approvals()` call. No place, no account or device rows, no received time, no item id, no "lock this login". | Drive the strip, the Needs You block and the review from **real pending requests only** (today: passkey requests and pairing). Show what the request carries: its text, the browser, and the time left before it expires. Leave out "Near" and "ago". Use the existing decline wording. Show the Needs You block on an item only when a request names that item (it does not today, so the block waits for that field). Do not write "locks this login". The remote-device request and the lock-on-deny are new core features: propose them as their own slices with decisions. |
| "Approve with **Face ID / Touch ID**" | The Approve gate picks platform check, password or window confirm per device (`approval_route`, D101). | Label the button from the gate: "Approve with Touch ID" only when the platform check is the route; otherwise "Approve", then the password gate. |
| **Health score "92 /100"** | `SecurityReport`: findings with severity (urgent, important, suggested), counts by severity, total passwords, breach check state. No score. | Do not invent a score in the UI. Either add a score to the core with a written formula (a decision, flagged for Sean), or make the hero the number of things to fix. The sidebar count "Health 092" and the top-bar "Health // 092 // 3 weak" follow the same choice. |
| Metric **"Old 07 // over 3 years"**, row meta "Old", "Last changed 2021.03.14" | Finding kinds: `breached`, `reused`, `weak`, `missing_2fa`, `lookalike`, `new_sign_in`, `exposed_email`. No password-age finding. Item history exists. | Show metrics for the kinds the core reports (Weak, Reused, Exposed, and "No second step" if wanted). Leave "Old" out until the core has it. Show "Last changed" only if the item's history gives the field's date. |
| "checked against **15.2 B** leaked accounts" | `report.breach` has `enabled`, `source`, `checked_at`, `checked`, `unchecked`. No corpus size. | "No breaches // checked (time)" with the count of passwords checked. |
| "Lockdown fills a new 24-character one"; "Skip for now"; "Fix 1 of 3" | `change_password` link per finding (`ChangeLink`), playbooks, snooze and dismiss. The extension fills. | "Open (site)" uses the change-password link. "Skip for now" = snooze. The sentence should promise only what the paired extension does. |
| Passkey detail: "Created … // this phone", "Last used … // MacBook", "**Synced to 3 devices** / Show" | `PasskeyView` has `rp_id`, `user_name`, `provider`, `created`, `last_used` (this computer only), `backup_eligible`, `backed_up`, `hidden`, `only_sign_in`. No device names and no count of devices. | Show Account, Created, Last used (saying "on this computer"), and "Syncs" yes or no from `backed_up`. Add device names and a device count only when the core reports them. |
| Passkey detail's primary **fingerprint** button | Passkeys are used through the browser extension; nothing in the app "signs in". | Leave it out until its meaning is decided (open question). |
| "**Passkey**" as a type to create (type sheet, quick create) | A passkey is made by a site through a provider; `NewItemMenu` leaves it out on purpose. | Leave it out of create lists. |
| Type sheet with **five** types and counts | About 17 creatable templates in three groups, variants (Passport, Vehicle, Router), and the person's own templates. | The sheet lists every template: the common ones first, the rest under Section Headers or "More types". Counts per kind come from the rows. |
| Generated password shown **in clear** in the form | The editor's secret fields are masked with reveal; the generator runs in the core; strength comes from the core (zxcvbn) for typed candidates. | Keep the field masked with reveal unless Sean decides a fresh generated password may show. The helper line ("24 characters, symbols on. Strong.") comes from the generator options and the core's strength word. |
| "**Add a one-time code** — Scan the QR code GitHub shows" | A code is added by pasting an `otpauth://` link or secret. The camera exists for TV sign-in, not for adding a code (review R5). | The toggle reveals the existing code field. Say "scan" only when camera capture for codes is built. |
| Card field "**Autofill**: Checkout pages only / Change" | Item protection ("Fill freely", "Ask each time"), "ask before the security code" for cards (D238). No "checkout pages only" rule seen. | Show the item's real fill setting in that row, with its real words. |
| Locked: "**Personal and Family** are encrypted on this Mac"; "**Touch ID opens them**"; "Unlock with Touch ID" as the primary action | `unlock-screen.tsx`: the profile name as the title, a sentence from the lock reason, the master password field with Show / Hide, a primary "Unlock", a recovery-kit link. Quick unlock (Touch ID, Windows Hello) is designed but not built: `frc.quickUnlock()` (`quick_unlock_status`) reports `{ kind, available, why }`, first run and Settings → Lock offer it, and the unlock screen draws "Unlock with Touch ID" / "Unlock with Windows Hello" as an outline button that is **`disabled`**. It needs a key the OS holds behind the fingerprint, which needs the Developer ID signed app (`docs/plan/39-first-run.md`, R4 and Q1). When built, the master password is still asked at each start and at least every 14 days. Nothing readable may show while locked, so vault names are not used. The web vault has no quick unlock. | Keep the password field and a working "Unlock" as the primary action. Make the biometric button primary only on a build where quick unlock works; until then keep it out, or disabled with its reason (`why`). Use a sentence without vault names. "Locked // idle 05:00" can come from the real lock reason; a running idle time only if the core reports it. |
| Loading strip "Decrypting **248** items" | The count is known only after the list loads. | "Opening your vault" without a number, or the number once the core reports progress. |
| Settings: "**Lockdown as passkey provider**" switch | OS-level passkey provider is deferred (D122). Passkeys work through the extension. | Hide the row until the capability exists. |
| Settings: "Face ID / Touch ID — opens the vault and approves sign-ins" as a switch | Settings → Approvals is a read-only sentence saying how this device confirms protected actions (platform check, password or window). Settings → Lock holds the quick-unlock choice, which is not built yet (above). | Show the approvals route as a read-only Field Row. Show the switch only where quick unlock works, and describe only what it does on this device. |
| Settings: Devices with "Remove"; "Sign out everywhere"; "Emergency kit — Saved (date) / Print"; "Lockdown 1.8" | Devices screen with revoke (gated). Sessions section with "End" per session and "End all other sessions" (`features/sessions/sessions-section.tsx`). Recovery kit dialog with print and PDF. The real version string from the build. | Devices rows from `status` with Revoke. "Sign out everywhere" binds to "End all other sessions" and should say "other". Kit row with Print; a saved date only if stored. Show the real version. |
| Search "Search Personal and Family"; results grouped by vault | Search over the loaded rows; rows carry `vault_id`. | Build the label from the vault names; group results by vault in the list model. |
| Desktop list grouped by **first letter**; cards and notes lists show the **vault** as the row's meta | Group by kind or none (D93). | Add a letter grouping and a per-view meta choice to `list-model.ts`. Changing the default supersedes part of D93: record it. |
| Six "types" in the sidebar | Seventeen kinds; ten views; folders; tags; six more screens; Lock. | See open questions. Nothing that exists may become unreachable. |

## Unicron needs (components, tokens, gaps)

### New Unicron components Lockdown uses, and where

| Component (decision record §8) | Screens |
|---|---|
| App Lockup | phone top row, sidebar, Locked |
| Float Button (L 48, M 44) | phone top and bottom rows, detail actions, dialog and sheet close |
| Tab Bar, Dock Tab | phone bottom row; minimized state |
| Accessory (needs-you, neutral) | sign-in strip, unlock progress, scrolled bottom row |
| Nav Item (with icon slot and count) | sidebar, type sheet, quick create, vault switch sheet |
| Button (Primary, Secondary, On needs-you, On needs-you text; M, S) | New item, dialog footers, Needs You, empty state, health fix |
| List Row (Inline; Default, Selected; Meta style Plain) | items, search results, health lists, cards and notes lists, vault sharing row |
| Filter Chip | phone items list |
| Field Row (Default on desktop, Stacked on phone) | item details, review sheet, settings, editor's vault row |
| Text Field (Default, Focus) | search, editor, master password |
| Toggle, Toggle Row | editor ("Add a one-time code"), settings |
| Section Header | lists, settings, sheets |
| Metric | Health |
| Needs You | item detail (desktop) |
| Banner (Critical) | health fix |
| Empty State | search with no results; every empty list |
| Sheet Header | every phone sheet |
| Swipe Action | list rows on phone |

### Tokens Lockdown needs

- The `lockdown / graphite` and `lockdown / stone` theme modes, with the text roles solved against APCA.
- `needs-you` (fill and on-fill) and `critical/*` (fill, on-fill, text, soft).
- `surface/scrim` with its three alphas (sheet, dialog, menu) and the stone value.
- `size/control` 48 and `size/touch-min` 44; the 2 px control radius; hairline rule colour.
- Colour roles bound outside components on this page: `surface/ground`, `surface/raised`, `surface/scrim`, `line/rule`, `text/body`, `text/secondary`, `text/label`, `primary/fill`, `primary/display`, `secondary/live`, `critical/fill`, `critical/text`.
- Type roles bound outside components on this page: `overline`, `meta`, `ui`, `ui/emphasis`, `display`, `display/compact`, `title`, `subtitle`, `lead`, `body`, `response`, `caption`, `folio`, `code/display`, `number/hero`, `number/metric`, `number/index`, `number/count`. The components add their own (for example `label` and `brand/wordmark`).
- Geist and Geist Mono as bundled font files (CSP).
- Carbon icons at 20 and 16.

### Gaps to raise (not in the decision record's component list)

1. **Code display with a segmented countdown.** The 30-segment bar, seconds label, blue while live and critical red near expiry, as a phone row and a desktop tile. Unicron's `CodeDisplay` / `CodeDisplayList` (a security component with a ring) must gain this look; the app must not draw codes itself.
2. **SecretField in the Field Row look.** Label, masked value, "Reveal" / "Copy" as words, hold-to-reveal, the copy countdown and "Cleared". Also the edit-mode field in the Text Field look, and the phone's eye and copy Float Buttons bound to the same host.
3. **ApprovalSheet in the review-sheet look.** The design composes the review from Sheet Header, Field Rows and two Buttons. The real component adds number matching, an arming delay, a timeout, "This wasn't me" and the origin rule. The Figma drawing shows none of these. Unicron needs to restyle ApprovalSheet (and CrownJewelGate) rather than have apps compose approvals by hand.
4. **Crown-jewel treatment, RiskTierBadge, LargeTypeView** in the new look. Not drawn anywhere.
5. **Dialog (desktop).** The two desktop dialogs are plain frames: header with overline, title and close; body; footer. Sheet Header exists; a Dialog component in the new look is not listed. Same for the **Sheet container** (grabber, scrim) and the **quick-create menu / Dropdown menu / Popover** panel.
6. **Page header and top bar.** Overline + display title + count (phone and desktop), the phone top row with a centred small title, the desktop breadcrumb and status line. Not components in Figma.
7. **Letter group header** ("S // 04") and the **hero number** block ("92 /100").
8. **Card art** (neutral panel with a primary top edge). Probably app-level; needs tokens only.
9. **Skeleton rows** and the **scroll-edge fade** as shipped pieces.
10. **Search field.** The design uses Text Field for search (no search icon, a label above when focused).
11. **Toast.** Lockdown uses toasts for every notice (copied, saved, cleared, sync errors, a split view that stays until dismissed). No toast is drawn. Is the Accessory strip meant to replace some of them?
12. **Icons for all 17 item kinds and the rest of the app.** The Figma set has 51 Carbon icons; this page uses 23. Lockdown uses Material Symbols names in hundreds of places (Wi-Fi, SSH key, API credential, document, identity, bank account, crypto wallet, server, database, licence, membership, custom, sharing, devices, shield, archive, trash, sort, merge, bolt, …). A Carbon mapping for the whole `IconName` set is needed, and it decides whether the icon-codepoint patch and Vite plugin can go.
13. **Density.** Lockdown has a comfortable / compact setting (D92, D475) wired to `--c-row-height` and friends. The design shows one density (92 px list rows, 52 / 64 px field rows, 36 px nav items). Does the setting stay?
14. **`attention` name collision (check on the next bump).** `@unicron/tokens` 0.15.0 added core status roles named `success`, `attention` and `running`. Lockdown's `app-extension.css` defines its own `--attention` and `--attention-foreground` and a `--color-attention` theme entry. Its rule is to override no core role, so the 0.24 / 0.16 bump must rename or drop the local alias.
15. **A plain-CSS token sheet for the extension frames** is still generated locally (brief §11.1); the new theme makes a shipped one more useful.
16. **Extension popup and in-page frames have no design.**

### What each version jump requires

Latest released: `@unicron/ui` 0.24.0, `@unicron/tokens` 0.16.0. The redesign itself needs a later release that carries the new theme and components; these jumps are the groundwork.

**Desktop, web vault, capture: ui 0.22.0 → 0.24.0, tokens 0.14.0 → 0.16.0**

- Additive releases. 0.23.0: `AgentPrompt`, `Progress` (including `variant="segmented"`), `Collapsible`, `RunTrace`, `StatusOrb`, an `indicator` prop, status roles `success` / `attention` / `running`, motion roles `--motion-spin` / `--motion-pulse`, a system-wide reduced-motion layer, and `Spinner` now has a `label` that reaches screen readers. 0.24.0: `indicator` on Button, IconButton and ToggleGroupItem; more `StatusOrb` states.
- To do: resolve the `--attention` collision (gap 14). Check tests and end-to-end selectors that touch a `Spinner` (it now has an accessible name). Port `patches/@unicron__ui@0.22.0.patch` to 0.24.0: Unicron's source at 0.24.0 (`/home/user/unicron/packages/ui/src`) still has no codepoint drawing, so the patch is still needed for icons in Apple's WebKit. Update three `package.json`, three `pnpm-workspace.yaml` (override and patch entry) and three lockfiles together. Re-run the capture; expect small shifts from the reduced-motion layer only.
- Useful afterwards: `Collapsible` and `Progress` remove two recorded workarounds (brief §11.1).

**Extension: ui 0.12.0 → 0.24.0, tokens 0.6.0 → 0.16.0** (twelve minor releases)

- 0.13.1: icons draw in WebKit (anchor change). 0.14.0 / tokens 0.8.0: secondary text one level lower (`--muted-foreground`), `--muted-foreground-on-fill`, text roles (`type-*`), icons keep their case. 0.15.0 / tokens 0.9.0: a third text level (`--support-foreground`); descriptions use it. 0.16.0 / tokens 0.10.0: dialog widths become ranges, stronger focus and invalid rings, `.light` scope, motion roles, pressed states, underlined inline buttons. 0.17.0 / tokens 0.11.0: `--c-dialog-padding`, `Popover`, `Select`, `ResizablePanes` (adds the `react-resizable-panels` dependency to the package). 0.18–0.21 / tokens 0.12–0.14: `AppFrame` family. 0.22: update rows. 0.23–0.24: as above.
- To do: move tokens through the `overrides` entry; regenerate `static/tokens.css` with `node scripts/tokens-css.mjs` (the script throws if a role it names no longer exists, and `test/tokens.spec.ts` fails if the sheet is stale); delete `patches/@unicron__ui@0.12.0.patch` and point the popup at the same patch as the app; re-run the popup's axe suite (`test/a11y.spec.ts`) because secondary text colours change twice on the way (0.14 and 0.15); keep the popup ratchet at 0; check the bundle for the new dependency; the reproducible-build workflow will show the lockfile change. The popup's body text must stay at 13 px or more (review R16).
- Result: the popup and the app draw from one token version again, which the workspace file's own comment says is the intent.

## Build plan (slices)

Each slice is one PR that passes every check on its own. Riskiest first. "Shots" means capture-harness images at 390 × 844 and 1440 × 900 in `lockdown / graphite` and `lockdown / stone`.

| # | Slice | What | Verified by |
|---|---|---|---|
| 0 | **Bump to the current release** (independent, can start now) | ui 0.24.0 / tokens 0.16.0 in all four packages; the extension catches up from 0.12 / 0.6; fix the `--attention` collision; port or drop the icon patches; regenerate `extension/static/tokens.css`. No redesign. | All UI jobs' commands; capture diff against today (small); popup axe suite; ratchets unchanged (4 and 0). |
| 1 | **Theme, type and icons** (riskiest: touches every screen, the CSP and WebKit) | Adopt the Unicron release with the Industrial Spec theme. Set the Lockdown theme. Rewrite `app-extension.css` onto the new roles. Bundle Geist and Geist Mono. Map every `IconName` to Carbon. No layout change. | Unit and e2e suites; `pnpm engine:check` (icons and print in WebKit and Chromium); web e2e proves the CSP still holds; shots of the existing capture states in both themes; an APCA spot check of the roles Lockdown adds. |
| 2 | **Capture harness sizes** (small, enables every later check) | Add 390 × 844 and 1440 × 900 viewports and the theme pair to `design/capture`; add fixture items that match the Figma content shape. | `pnpm typecheck && pnpm lint && pnpm build && pnpm capture --only desktop-vault`. |
| 3 | **Shell** | Desktop sidebar, top bar, panes. Phone top row, bottom row, tab bar, create button, strip slot, scrolled collapse, scroll-edge fade. Navigation model and where every existing destination lives. | Component tests for navigation (every `Area` reachable at both widths, by keyboard); web e2e with updated selectors (`navigation` named "Sidebar" is used today); shots of every area's first screen. |
| 4 | **List** | List Row, methods as words, filter chips, letter grouping, Section Headers, search states, empty states, loading rows. | `list-model` tests (grouping, filters, counts); shots: phone 01, 14, 15, States 04; desktop 01, 03, 04, 11. |
| 5 | **Swipe actions and safety** | Swipe Action on rows with Lockdown's actions; full-swipe copy through the gate; non-drag equivalents; the strip cannot be dismissed. | Tests: a gated item never yields a value from a swipe alone; trashed rows offer no copy; keyboard and menu equivalents exist; reduced motion. Shots: States 01. |
| 6 | **Item detail** | Header, Field Rows over SecretField, code row, card art, note block, per-kind layouts, phone bottom buttons, the undrawn panels restyled. | Existing `detail-pane`, `item-field`, `crown-jewel`, `vault-depth-detail` tests still pass unchanged in meaning; shots: phone 02–05, desktop 01–04, plus crown jewel, conflict copy, trashed, many sites. |
| 7 | **Create and edit** | Type sheet, quick create, form as full screen (phone) and dialog (desktop), essentials first. | `item-editor`, `editor-model`, `new-item-menu`, `vault-depth-editor` tests; secret-wipe test; shots: phone 06, 07, States 03, desktop 05. |
| 8 | **Codes** | Phone rows and desktop tiles on the restyled CodeDisplay. | `codes-view` tests (copy by reference, "Cleared" only on a real clear, digits read one by one); shots: phone 08, desktop 06. |
| 9 | **Health** | Security view as Health: hero, Metrics, Fix first, Good news, the fix pair with Banner. Honest numbers only. | `security-view` tests; shots: phone 09, 10, desktop 07, 08; web vault shows only what it supports. |
| 10 | **Approvals** | Strip, Needs You block and review sheet / dialog from real pending requests; ApprovalSheet and gate in the new look; pairing. | `approval-sheet`, `pairing-dialog`, `passkeys-block`, `labelled-actions` tests; a test that no approve control renders for a pushed code; a test that the button label follows the gate route; shots: phone 01 (with strip), 11, States 02, desktop 01, 09. |
| 11 | **Locked, unlock, first run** | Locked screen, unlock, loading strip, the welcome layouts, web sign-in and unlock. | `unlock-screen`, `first-run`, `locked-wash`, `sign-in-screen` tests; web e2e sign-in; shots: phone 13, desktop 10, first-run states. |
| 12 | **Settings and the remaining screens** | Settings in Section Header / Field Row / Toggle Row form with all current sections; vault switch sheet; Devices, Sharing, Recovery, Status, Links, People restyled. | Their existing tests; shots: phone 12, 16, desktop 12, and one per remaining screen. |
| 13 | **Extension** | Popup and frames on the new theme; popup rows on List Row if Sean wants; frames keep their rules. | `pnpm test` in `extension` (red team, clickjacking, a11y, tokens, manifest, package); popup ratchet 0; capture's extension states. |
| 14 | **Fold and clean up** | Remove dead workarounds (`LabelledActions` if unneeded, codepoint plugin if unneeded), update the brief, doc 10, feature status, decisions, baton, status page. | Full CI; ratchet lower than 4 if possible. |

### Parallel work

- Slices 0, 1, 2 and 3 are serial. They all edit the hot files.
- After slice 3, three lanes can run at once without colliding:
  - **Lane A (vault):** slices 4 → 5 → 6 → 7. Owns `features/vault/*`, `features/organization/row-menu.tsx`, `components/master-detail.tsx`.
  - **Lane B (screens):** slices 8, 9, 11, 12. Owns `features/codes/*`, `features/security/*`, `features/unlock/*`, `features/settings/*`, `features/devices/*`, `features/sharing/*`, `features/recovery/*`, `features/status/*`, `apps/web/src/features/*`.
  - **Lane C (edges):** slices 10 and 13. Owns `features/approvals/*`, `features/passkeys/*`, `features/browsers/*`, `app/gate.tsx`, `extension/*`.
- **Hot files (one owner at a time):** `apps/desktop/src/App.tsx`, `apps/desktop/src/app/shell.tsx`, `apps/web/src/app/web-app.tsx`, `apps/desktop/src/styles/app-extension.css`, both `index.css`, the four `package.json` / `pnpm-lock.yaml` / `pnpm-workspace.yaml` sets, `patches/`, `apps/desktop/.dsa/baseline.json`, `design/capture/src/states/*.tsx` and `src/fixture/*` (split state files per lane), `apps/web/e2e/web-vault.spec.ts`, `docs/plan/decisions.md` (reserve a D block per lane up front), `docs/plan/11-desktop-design-brief.md`.
- The baton's builder rules apply (disk, shared target, one shell build at a time, private e2e ports).

## Verification commands

### What CI runs for UI code

```sh
# apps/desktop  (CI job: desktop)
cd apps/desktop && pnpm install --frozen-lockfile
pnpm typecheck && pnpm lint && pnpm test && pnpm build && pnpm ds:ratchet

# apps/web  (CI job: web)
cd apps/web && pnpm install --frozen-lockfile
pnpm build:wasm          # needs: rustup target add wasm32-wasip1
pnpm typecheck && pnpm lint && pnpm test && pnpm build
(cd ../.. && cargo build -p lockdown-server -p lockdown-cli)
pnpm e2e                 # Playwright, Chromium

# design/capture  (CI jobs: design-capture, engines)
cd design/capture && pnpm install --frozen-lockfile
pnpm typecheck && pnpm lint && pnpm build
pnpm engine:check --engines chromium --out <dir>
pnpm capture --out <dir> --widths 390,1280 --themes light,dark   # screenshots + axe

# extension  (CI job: extension)
cd extension && pnpm install --frozen-lockfile
pnpm run build:wasm && pnpm run build:native
pnpm typecheck && pnpm build && pnpm ds:ratchet && pnpm test
```

The capture takes widths, not heights (`BASE_HEIGHT` is 800 and the page grows to its content), and names themes `light` / `dark`. Slice 2 adds the 390 × 844 and 1440 × 900 viewports.

### Results in this container (2026-11-13, Linux x86-64, Node 22.23, pnpm 10.28, Rust 1.97)

Two things in this container differ from CI, and both were worked around without touching the repo:

- **`@snds/dsa` cannot be installed.** `pnpm install --frozen-lockfile` in `apps/desktop` and `extension` stops with `ERR_PNPM_FETCH_403 GET https://codeload.github.com/snds/dsa/tar.gz/cc4cb05…`. So for those two packages the checks ran in a scratch copy of the repo (`/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/ld-copy`) with `@snds/dsa` removed from `package.json` and `pnpm install --no-frozen-lockfile`. The ratchet ran from a `git clone` of `snds/dsa` at the pinned commit (git access to it works), built with `tsc`, as `node <dsa>/dist/cli.js ratchet --config …`.
- **The Playwright browser is the wrong build.** The container has Chromium build 1243 in `/opt/pw-browsers`; Playwright 1.56.1 wants build 1194, and every browser test fails at launch with "Executable doesn't exist". `PLAYWRIGHT_BROWSERS_PATH=<a scratch folder> pnpm exec playwright install chromium` downloads the right one (104 MB) and then the suites run.

Also done to the container, outside the repo: `rustup target add wasm32-wasip1` and `wasm32-unknown-unknown`. The repo's working tree is clean (`git status --short` is empty); installs left only ignored `node_modules` folders and one ignored `dist`. The `node_modules` in `apps/desktop` and `extension` are partial (their installs failed); a later `pnpm install` repairs them.

Left in the scratchpad for the build agents of this session (all under `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/`):

- `pw/` — Playwright 1.56.1's Chromium (build 1194) and Firefox. Use as `PLAYWRIGHT_BROWSERS_PATH`.
- `dsa-src/dist/cli.js` — `@snds/dsa` at the pinned commit `cc4cb05`, built. Run as `node …/dsa-src/dist/cli.js ratchet --config <config>`.
- `cargo-tools/bin/wasm-bindgen` — the CLI at 0.2.129, the version `crates/wasm/Cargo.toml` pins. Put the folder on `PATH` for `pnpm run build:wasm` in `extension`.
- `ld-copy/` — the scratch copy of the repo with everything built (wasm, server, CLI, native host, both bundles). Its `package.json` files differ from the repo's by the removed `@snds/dsa` line only.
- `lockdown-checks/` — every log, with `summary*.txt`. `lockdown-capture-smoke/` — twelve screenshots of today's app at 390 and 1280 px, light and dark.

| Check | Command | Where | Result | Time |
|---|---|---|---|---|
| Web: install | `pnpm install --frozen-lockfile` | repo, `apps/web` | pass | 1–3 s (store warm) |
| Web: typecheck | `pnpm typecheck` | repo | pass | 11 s |
| Web: lint | `pnpm lint` | repo | pass | under 1 s |
| Web: unit tests | `pnpm test` | repo, before the wasm build | pass: 45 tests, 5 skipped (`src/worker/core.test.ts` skips without the wasm file) | 11 s |
| Web: unit tests | `pnpm test` | copy, after the wasm build | **pass: 13 files, 50 tests** | 9 s |
| Web: wasm core | `pnpm build:wasm` (after `rustup target add wasm32-wasip1`) | copy | pass | 303 s (cold cargo) |
| Web: build | `pnpm build` | repo, without the wasm | fails by design: "apps/web/wasm/lockdown_web.wasm is missing: run `pnpm build:wasm` first" | 1 s |
| Web: build | `pnpm build` | copy, with the wasm | pass | 3 s |
| Web: e2e binaries | `cargo build -p lockdown-server -p lockdown-cli` and the three fixture tools from the CI job | copy | pass | 149 s |
| Web: end to end | `PLAYWRIGHT_BROWSERS_PATH=… LOCKDOWN_E2E_PORT=8811 pnpm e2e` | copy | **pass: 13 of 13** | 327 s |
| Web: end to end | `pnpm e2e` with the container's own browser | copy | fails at browser launch (wrong Chromium build), then hangs; stopped by hand | — |
| Capture: install, typecheck, lint, build | `pnpm install --frozen-lockfile`, `pnpm typecheck`, `pnpm lint`, `pnpm build` | repo, `design/capture` | pass | 2 s, 12 s, under 1 s, 2 s |
| Capture: engine check | `PLAYWRIGHT_BROWSERS_PATH=… pnpm engine:check --engines chromium --out <dir>` | copy | pass: 617 icons over 8 screens, 0 not one glyph | 14 s |
| Capture: screenshots | `PLAYWRIGHT_BROWSERS_PATH=… pnpm capture --out <dir> --only desktop-vault-filled --only desktop-item-login-full --widths 390,1280 --themes light,dark` | copy | pass: 12 images, plus `axe.json` and `manifest.json` | 26 s |
| Desktop: install | `pnpm install --frozen-lockfile` | repo, `apps/desktop` | **fail: 403 on `@snds/dsa`** | 2 s |
| Desktop: typecheck | `pnpm typecheck` | copy, without `@snds/dsa` | pass | 15 s |
| Desktop: lint | `pnpm lint` | copy | pass | 1 s |
| Desktop: component tests | `pnpm test` | copy | **pass: 51 files, 285 tests** | 142 s |
| Desktop: build | `pnpm build` | copy | pass | 3 s |
| Desktop: ratchet | `node <dsa>/dist/cli.js ratchet --config ../../dsa.config.json` (what `pnpm ds:ratchet` runs) | copy | pass: `classNameOverrides` 4 of 4, the other three 0 | 17 s |
| Extension: install | `pnpm install --frozen-lockfile` | repo, `extension` | **fail: 403 on `@snds/dsa`** | 1 s |
| Extension: ratchet | `node <dsa>/dist/cli.js ratchet --config dsa.config.json` | copy | pass: all four counts 0 | 6 s |
| Extension: typecheck | `pnpm typecheck` | copy, before the wasm build | fails by design: `Cannot find module '../../pkg/lockdown_wasm.js'` | 9 s |
| Extension: wasm | `pnpm run build:wasm` (after `rustup target add wasm32-unknown-unknown` and `cargo install wasm-bindgen-cli --version 0.2.129 --locked`, 69 s) | copy | pass | 69 s |
| Extension: native host | `pnpm run build:native` | copy | pass (it builds `lockdown-desktop`'s `browser-endpoint` example without the `shell` feature, so no WebKitGTK is needed) | 30 s |
| Extension: typecheck | `pnpm typecheck` | copy, after the wasm build | pass | 2 s |
| Extension: build | `pnpm build` (Chromium and Firefox) | copy | pass | 2 s |
| Extension: browser tests | `PLAYWRIGHT_BROWSERS_PATH=… pnpm exec playwright install chromium firefox`, then `pnpm test` | copy | **pass: 80 of 80** (red team, clickjacking, a11y, passkeys, bridges, tokens, manifest, package, Firefox) | 138 s |
| Rust: format | `cargo fmt --all --check` | copy | pass | 2 s |
| Desktop: Tauri shell | `cargo clippy` / `cargo test -p lockdown-desktop --features shell,…`, `pnpm tauri dev` | — | **not run:** `webkit2gtk-4.1` and `gtk+-3.0` are not installed (`pkg-config` finds neither). `apt-get` lists `libwebkit2gtk-4.1-dev`, so a session allowed to install system packages could run them. | — |
| Rust: workspace | `cargo clippy --workspace …`, `cargo test --workspace`, `cargo deny check`, `cargo vet --locked` | — | not run (not UI checks; `cargo-deny` and `cargo-vet` are not installed here). The pure-Rust crates do build here, as the wasm and server builds above show. | — |
| WebKit engine check | `pnpm engine:check --engines webkit` | — | not run; CI installs WebKit on its own runners. | — |

What this means for the build agents:

- The web vault and the capture harness can be fully checked here, end to end and with screenshots, once the pinned Chromium is fetched.
- The desktop UI's and the extension's checks all pass here, but only in a copy without `@snds/dsa`. To run them in place as CI does, the session needs `codeload.github.com/snds/dsa` allowed.
- Every check that ran was green on main `0a3f7f0`. The only steps not run are the Tauri shell build, the WebKit engine check, and the Rust workspace's clippy, tests, deny and vet.
- The current capture has no state for the new screens and no 390 × 844 or 1440 × 900 viewport. Its fixture is "Sam Rivera" with invented `.example` brands (the harness README forbids real sites), so build screenshots will match the Figma structure, not its strings.

## Risks and open questions

**For Sean (each changes what a person sees)**

1. **Where do the undrawn destinations go?** Sharing, Devices, Recovery, Status, Favourites, Wi-Fi, Contacts, Expiring, Needs attention, Archived, Deleted, folders, tags, the persona select, the backup line, the restart row and **Lock** are in today's sidebar and not in the design. The phone has three tabs. Proposal to react to: desktop keeps them as further Nav Items under Items ("More") and Tools; phone reaches them from the avatar screen (Settings) and from extra filter chips; Lock sits in both and in the palette.
2. **The theme is still a proposal.** Green 152 + steel blue 245 is marked "proposal, unconfirmed" in the decision record.
3. **Green can read as "success".** Watch item from the decision record, and sharper here: Lockdown already uses green to mean "verified / secure" (`--secure`), and the health score is drawn in the primary green. With a green primary, a selected row, a primary button and "verified" all look alike. Rule 5 (words, never colour alone) covers the meaning; the open choice is whether "verified" keeps a hue at all.
4. **Blue for codes.** The countdown uses the secondary steel blue and goes red near expiry. Today blue is the Codes "wayfinding" hue (`--area-codes`). Does that role fold into the secondary?
5. **Health score.** Add a real score to the core, or lead with the count to fix? And is "Security" renamed "Health"?
6. **The remote sign-in request.** Is "another device asks, this one approves" a planned feature (with place and lock-on-deny), or was it drawn to show the pattern? The honest build shows passkey and pairing requests only.
7. **Biometric unlock as the primary action.** It is decided but not built (it waits for the signed app), so the drawn Locked screen cannot ship as drawn yet. Vault names on the lock screen are a security-model question.
8. **Default grouping** by letter instead of by kind (supersedes part of D93), and the home for Sort, Find duplicates, Quick access and the row menu on desktop, which the design does not draw.
9. **The passkey screen's fingerprint button:** what does it do?
10. **Type list:** five types drawn, about seventeen exist; "Passkey" and "One-time code" are drawn as creatable.
11. **Generated password in clear** in the new-login form.
12. **Density setting** (comfortable / compact): keep or drop.
13. **Extension:** restyle by tokens only, or design the popup?
14. **Vault switch on phone:** what opens the sheet (the overline, the lockup, a swipe)?
15. **Scrolled strip tone:** the pending sign-in is yellow above the bar but neutral inside the minimized bar (States 02). The rule says a needs-you strip stays visible; should it stay yellow?

**Risks**

- **Security components.** The Figma file draws secrets, codes and approvals with generic parts. If builders follow the drawing literally they will bypass SecretField, CodeDisplay and ApprovalSheet. Unicron must ship those in the new look first (gaps 1–4); slices 6, 8 and 10 depend on it.
- **CSP on the web vault** (`style-src 'self'`, `font-src 'self'`, no inline script): fonts, icons, any gesture or animation helper that injects a `<style>` tag, and theme selection must all work under it. The web e2e suite is the check. The web build already guards two of these (`assetsInlineLimit: 0`, the sonner step); see "Icons and fonts" above.
- **WebKit.** The Mac app runs in WKWebView. Icons broke there once (doc 38). Carbon as SVG may remove the ligature problem; `pnpm engine:check` must stay green. Mask-based scroll fades and segmented bars need a WebKit look too.
- **The ratchet.** Baseline 4 `className` overrides on desktop, 0 in the popup. A redesign done with Tailwind classes on Unicron components raises it and fails CI. Layout wrappers in app code are plain elements and are fine; looks belong in Unicron.
- **Selectors.** About 250 role and label selectors in `apps/web/e2e` and many more in component tests name today's controls ("Sidebar", "Search", "New item", "Copy password"). Keep accessible names stable where the design allows, and change tests in the same slice as the control.
- **Phone layout is new ground.** No tab bar, sheets or gestures exist. Slice 3 is the largest piece of new behaviour. Swipes need care with the system back edge, scroll containers and screen readers.
- **Two surfaces, one view tree.** Every desktop change ships to the web vault. The web vault refuses several features (import, export, backups, attachments, Security report, kit, passkeys, sharing); each restyled screen must still hide them there.
- **Tauri build not checked here.** WebKitGTK and GTK 3 development packages are not installed in this container (`pkg-config` finds neither `webkit2gtk-4.1` nor `gtk+-3.0`), so `cargo clippy/test -p lockdown-desktop --features shell` and `pnpm tauri dev` cannot run as is. `apt-get` can see `libwebkit2gtk-4.1-dev`, so they could be installed; this was not done. CI covers it.
- **`pnpm install --frozen-lockfile` fails here** for `apps/desktop` and `extension`: the pinned `@snds/dsa` tarball from `codeload.github.com` is refused with 403 in this session. A build agent in the same kind of container needs that host allowed (or the repo attached) before it can run those two packages' checks as CI does.
- **Stale baton.** The Lockdown baton's header says 2026-10-29 and its do-not-touch line is out of date. It should be refreshed before builders start.
- **Design details not determinable from the file:** how panes flex between 390 and 1440; tablet widths; hover, focus and pressed states on this page (they live on the components page); the sheet for "More"; the edit form; error states other than search-empty and the critical banner (no network error, sync error, wrong password or expired request is drawn); dialog behaviour on phone for confirmations.
