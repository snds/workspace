---
title: Unicron — Figma components (page "Unicron / Components")
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 24-vale, 26-synapse, 28-lockdown, 32-warpcore]
---

# Unicron — Figma components

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-13. Read from the Figma file, nothing was changed there._

**Source:** [Unicron explorations, page "Unicron / Components"](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=9-2) (file key `ibZp32eAXdv9lPID6AMSF7`, page id `9:2`).
**Tokens these components bind to:** [figma-tokens.md](figma-tokens.md) and [figma-tokens.json](figma-tokens.json).
**Decisions:** [design-direction-2026-11.md](../design-direction-2026-11.md).

## How to read this file

- **`$name`** is a Figma variable the part is bound to, for example `$primary/fill` or `$space/016`. Color roles are in the `Unicron / Theme` collection. `space`, `radius` and `size` are in `Unicron / Space`.
- **A bare number** is typed into Figma with no variable behind it. Each one is called out as "typed in". Almost all of them sit on the spacing scale anyway.
- **Type roles** are the text styles in `Unicron Type/`, written as `overline`, `ui/emphasis` and so on. Sizes are in [figma-tokens.md, section 6](figma-tokens.md#6-type-roles).
- **Sizing words:** *fixed* is a set pixel size. *Hug* shrinks to the content. *Fill* stretches to the parent.
- **To open a node:** `https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=<id with the colon as a dash>`. Each section links its node.
- All strokes are drawn inside the box. A border never adds to a size.
- Every component is drawn in one state unless a variant says otherwise. See [What is missing](#what-is-missing-or-inconsistent) for the states that do not exist.

## Inventory

27 components (17 with variants, 10 single) and 57 icon components. 57 variants in total across the 17 sets.

| # | Component | Node | Kind | Variants | Figma description |
|---|---|---|---|---|---|
| 1 | [List Row](#1-list-row) | `9:181` | set | 10 | yes (partly out of date) |
| 2 | [Button](#2-button) | `15:478` | set | 10 | yes |
| 3 | [Nav Item](#3-nav-item) | `15:487` | set | 2 | yes (partly out of date) |
| 4 | [Top Tab](#4-top-tab) | `15:498` | set | 2 | yes |
| 5 | [Filter Chip](#5-filter-chip) | `15:503` | set | 2 | yes |
| 6 | [Field Row](#6-field-row) | `15:512` | set | 3 | yes |
| 7 | [Metric](#7-metric) | `15:513` | single | – | yes |
| 8 | [Needs You](#8-needs-you) | `15:517` | single | – | yes |
| 9 | [Dock Tab](#9-dock-tab) | `20:1656` | set | 2 | none |
| 10 | [Tab Bar](#10-tab-bar) | `20:1657` | single | – | none |
| 11 | [Float Button](#11-float-button) | `20:1690` | set | 4 | none |
| 12 | [Accessory](#12-accessory-status-strip) | `20:1713` | set | 3 | none |
| 13 | [Swipe Action](#13-swipe-action) | `25:2042` | set | 3 | none |
| 14 | [App Lockup](#14-app-lockup) | `28:2297` | single | – | yes |
| 15 | [Text Field](#15-text-field) | `32:48` | set | 3 | none |
| 16 | [Toggle](#16-toggle) | `32:53` | set | 2 | none |
| 17 | [Toggle Row](#17-toggle-row) | `32:54` | single | – | none |
| 18 | [Section Header](#18-section-header) | `32:60` | single | – | none |
| 19 | [Empty State](#19-empty-state) | `32:64` | single | – | none |
| 20 | [Banner](#20-banner) | `32:89` | set | 2 | none |
| 21 | [Composer](#21-composer) | `32:91` | single | – | none |
| 22 | [Chat Message](#22-chat-message) | `32:103` | set | 2 | none |
| 23 | [Calendar Event](#23-calendar-event) | `32:116` | set | 2 | none |
| 24 | [Initial Tile](#24-initial-tile) | `32:121` | set | 2 | none |
| 25 | [Sheet Header](#25-sheet-header) | `32:122` | single | – | none |
| 26 | [Artifact Card](#26-artifact-card) | `44:85` | single | – | none |
| 27 | [Rail Item](#27-rail-item) | `44:106` | set | 3 | none |
| – | [Icons](#icons) | frame `18:738` | 57 components | – | none |

## Screenshots

One PNG per component, at 1× (one pixel per Figma pixel), saved outside the workspace in the session scratchpad:

`/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/`

| Component | File (full path) |
|---|---|
| List Row | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/list-row.png` |
| Button | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/button.png` |
| Nav Item | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/nav-item.png` |
| Top Tab | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/top-tab.png` |
| Filter Chip | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/filter-chip.png` |
| Field Row | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/field-row.png` |
| Metric | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/metric.png` |
| Needs You | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/needs-you.png` |
| Dock Tab | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/dock-tab.png` |
| Tab Bar | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/tab-bar.png` |
| Float Button | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/float-button.png` |
| Accessory | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/accessory.png` |
| Swipe Action | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/swipe-action.png` |
| App Lockup | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/app-lockup.png` |
| Text Field | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/text-field.png` |
| Toggle | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/toggle.png` |
| Toggle Row | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/toggle-row.png` |
| Section Header | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/section-header.png` |
| Empty State | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/empty-state.png` |
| Banner | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/banner.png` |
| Composer | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/composer.png` |
| Chat Message | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/chat-message.png` |
| Calendar Event | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/calendar-event.png` |
| Initial Tile | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/initial-tile.png` |
| Sheet Header | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/sheet-header.png` |
| Artifact Card | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/artifact-card.png` |
| Rail Item | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/rail-item.png` |
| Icons (all 57) | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/icons-carbon-20.png` |
| All of the above on one sheet, on the graphite ground | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/_contact-sheet-graphite.png` |
| Stone check: Vale phone, sync error (`53:2172`) | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/_context-vale-stone-mobile-sync-error.png` |
| Stone check: Vale desktop, inbox (`53:2398`) | `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron/_context-vale-stone-desktop-inbox.png` |

**These files are temporary.** The scratchpad goes away with the session. Re-export from the node ids above if they are needed later.

**What the visual check found:**

- The components page shows **graphite only**. It has no stone frames. The stone check used two Vale app screens, which place the same components in `vale / stone`.
- The drawn components match this written spec in both schemes: the selected row (soft fill and 2 px edge), active nav item, critical banner, float buttons, tab bar, composer and list rows.
- Six sets (List Row, Button, Nav Item, Top Tab, Filter Chip, Field Row) sit on a `$surface/ground` backing with the mode set to `warpcore / graphite`. **The other 21 have no backing**, so they show graphite colors on the page's light canvas (`#F5F5F5`). In their PNGs light text is close to invisible (Empty State, Metric, Sheet Header, Toggle Row, the icons). That is how the page is laid out. The components themselves are fine, as the contact sheet on a graphite ground shows.
- On the phone screen the active tab icon is `$text/body`. That matches the Tab Bar override and differs from the Dock Tab default. See [Dock Tab](#9-dock-tab).

---

## 1. List Row

[Open `9:181`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=9-181)

**Purpose (Figma description, quoted):** "One row for every list in Unicron. Inline: indexed items (tasks, vault items). Message: sender, subject, preview (mail, notifications). Selected uses primary/fill. Tone=Live colors the status with secondary/live for running work. Index sits 4px down so its 20px line centers on the 28px title line."

Two sentences of that description are out of date. Selected is now `$primary/soft` with a 2 px `$primary/fill` edge (changed in test run 02). The index is no longer nudged 4 px; the row aligns its children on the text baseline.

### Variant properties

| Property | Values | Default |
|---|---|---|
| `Layout` | Inline, Message | Inline |
| `State` | Default, Selected | Default |
| `Tone` | Neutral, Live | Neutral |
| `Meta style` | Label, Plain | Label |

Only 10 of the 16 combinations exist. **Message exists only with Tone = Neutral and Meta style = Label.**

| Variant | Node | Size as drawn |
|---|---|---|
| Inline, Default, Neutral, Label | `9:3` | 640 × 88 |
| Inline, Default, Live, Label | `9:44` | 640 × 88 |
| Inline, Selected, Neutral, Label | `9:85` | 640 × 88 |
| Inline, Selected, Live, Label | `9:126` | 640 × 88 |
| Inline, Default, Neutral, Plain | `13:402` | 640 × 92 |
| Inline, Default, Live, Plain | `13:443` | 640 × 92 |
| Inline, Selected, Neutral, Plain | `13:484` | 640 × 92 |
| Inline, Selected, Live, Plain | `13:525` | 640 × 92 |
| Message, Default (Neutral, Label) | `9:167` | 432 × 100 |
| Message, Selected (Neutral, Label) | `9:174` | 432 × 100 |

### Component properties

| Property | Type | Default | Drives |
|---|---|---|---|
| `Index` | text | "01" | Inline: Index text |
| `Title` | text | "Migrate vault login to OPAQUE" | Inline: Title |
| `Meta` | text | "SEA-51 // Lockdown // Claude Code" | Inline: Meta |
| `Status` | text | "Queued" | Inline: Status |
| `Sender` | text | "Mira Chen" | Message: Sender |
| `Time` | text | "09:14" | Message: Time |
| `Subject` | text | "Cabin for the 20th, confirmed" | Message: Subject |
| `Preview` | text | "Booked the two-bedroom. Check-in is after 3." | Message: Preview |
| `Show index` | boolean | true | Inline: shows the Leading column |
| `Show progress` | boolean | false | Inline: shows the Progress bar |
| `Unread` | boolean | true | Message: shows the Unread mark |

### Anatomy — Inline

Row: horizontal. Width fixed (640 as drawn; it stretches in use). Height hugs. Children align on the **text baseline**.

| Part | Spec |
|---|---|
| Row padding | top `$space/020` (20). Left and right `$space/016` (16). Bottom `$space/020` (20) for Label, `$space/016` (16) for Plain. |
| Row gap | `$space/024` (24) |
| Row border | top only, 1 px, `$line/rule` |
| Row fill | none (Default). `$primary/soft` (Selected). |
| **Edge** (Selected only) | 2 px wide, full row height, pinned to the left edge at x 0 and stretched top to bottom. Fill `$primary/fill`. It is positioned outside the layout flow, so it does not push the content. |
| **Leading** | Fixed 40 px wide column. Shown by `Show index`. Holds **Index**: `folio`, `$text/label`. |
| **Body** | Fills the remaining width. Vertical. Gap `$space/004` (4) for Label, `$space/006` (6) for Plain. Bottom padding `$space/000` (0) for Label, `$space/002` (2) for Plain. |
| Body → **Title** | `subtitle` (18/28), `$text/body`. Fills. Wraps to more lines. |
| Body → **Meta** | Label: `overline` (11/16, upper case), `$text/label`. Plain: `meta` (12/20), `$text/label`. One line, cut with an ellipsis. |
| Body → **Progress** | Hidden unless `Show progress`. Fills the body width up to a **max width of 360**. Top padding `$space/004` (4) for Label, `$space/006` (6) for Plain. 32 equal segments in a row, gap `$space/002` (2), each 4 px tall. As drawn, segments 1 to 19 are `$secondary/live` and 20 to 32 are `$line/rule`. |
| **Trailing** | Hugs. Holds **Status**: `overline`, right aligned. Color `$text/label` (Neutral) or `$secondary/live` (Live). |

Heights:

| Case | Height | How |
|---|---|---|
| Label | 88 | 20 + 28 + 4 + 16 + 20 |
| Plain | 92 | 20 + 28 + 6 + 20 + 2 + 16 |
| Label with progress | 100 | measured on 58 app-screen instances (body 60, progress 8) |
| Plain with progress | 108 | computed (20 + 28 + 6 + 20 + 6 + 10 + 2 + 16). No instance exists to measure. |
| Title on two lines | + 28 | measured (128 with progress) |

The only difference between Tone values is the Status color. The only differences between Meta style values are the Meta type role and the padding and gap numbers that keep the row on the 4 px grid.

### Anatomy — Message

Row: vertical. Width fixed (432 as drawn). Height hugs: 100 = 16 + 20 + 4 + 20 + 4 + 20 + 16.

| Part | Spec |
|---|---|
| Row padding | top and bottom `$space/016` (16). Left and right `$space/012` (12). |
| Row gap | `$space/004` (4) |
| Row border, fill, Edge | Same as Inline: top 1 px `$line/rule`. Selected adds `$primary/soft` and the 2 px `$primary/fill` edge. |
| **Header** | Horizontal, gap `$space/008` (8), aligned on the text baseline, fills. |
| Header → **Unread** | 6 × 6 square, `$text/body`. Shown by `Unread`. Its bottom sits on the baseline. |
| Header → **Sender** | `ui/emphasis` (15/20 SemiBold), `$text/body`. Fills. |
| Header → **Time** | `overline`, `$text/label`. Hugs. |
| **Subject** | `ui` (15/20), `$text/body`. Fills, wraps. |
| **Preview** | `caption` (13/20), `$text/label`. Fills, wraps. No line limit is set. App screens let it run to two lines. |

### States present

Default and Selected. No hover, pressed, focus, disabled, loading or swiped state.

### Unfinished or inconsistent

- The description is out of date in two places (see above).
- **Progress has no value property.** The 19 of 32 filled segments are fixed in the component. All 60 instances that show progress on the Warpcore page show the same 19 of 32. Code needs a real value (0 to 1, or a count out of 32).
- Message has no Live tone and no Plain meta style.
- The Unread mark is `$text/body`, not the identity color. That reads as intended (ink, not color), but it is not written down.
- The hidden Progress frame in the Label variants reports a stale height of 10. When shown it is 8 (4 padding + 4 bar), as measured on instances.
- Row swipe actions (see [Swipe Action](#13-swipe-action)) are not part of this component.

---

## 2. Button

[Open `15:478`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=15-478)

**Purpose (Figma description, quoted):** "Mono caps label on a 2px corner. Primary uses the app identity. The needs-you kinds only appear inside the yellow callout. Size S is for rows and toolbars."

### Properties

| Property | Type | Values or default |
|---|---|---|
| `Kind` | variant | Primary (default), Secondary, On needs-you, On needs-you outline, On needs-you text |
| `Size` | variant | M (default), S |
| `Label` | text | "Review diff" |
| `Show icon` | boolean | false |
| `Icon` | instance swap | default `Icon/add`. Any of the 57 icons. |

### Anatomy and sizes

Horizontal. Hugs its content in both directions. Content is centered. Children, in order: **Icon** (16 × 16, hidden by default), **Label** (`overline`).

| | M | S |
|---|---|---|
| Height | 40 | 32 |
| Padding top and bottom | `$space/012` (12) | `$space/008` (8) |
| Padding left and right | `$space/016` (16) | `$space/012` (12) |
| Gap (icon to label) | `$space/008` (8) | `$space/008` (8) |
| Corner radius | `$radius/control` (2), all four corners | same |
| Icon | 16 × 16 | 16 × 16 |
| Width with the default label | 109 | 101 |

### Kinds

| Kind | Fill | Border | Label and icon color | Nodes (M, S) |
|---|---|---|---|---|
| Primary | `$primary/fill` | none | `$primary/on-fill` | `15:462`, `15:464` |
| Secondary | none | 1 px `$text/body` | `$text/body` | `15:466`, `15:468` |
| On needs-you | `$needs-you/on-fill` | none | `$needs-you/fill` | `15:470`, `15:472` |
| On needs-you outline | none | 1 px `$needs-you/on-fill` | `$needs-you/on-fill` | `15:474`, `15:476` |
| On needs-you text | none | none | `$needs-you/on-fill` | `70:10201`, `70:10204` |

"On needs-you text" keeps the same padding as the other kinds, so it lines up beside a solid button.

### Rules from the direction note

- Inside a needs-you block there is one solid action. The second action is "On needs-you text".
- The needs-you kinds are only for use on the yellow.

### States present

One state per kind. **No hover, pressed, focus, disabled or loading.**

### Unfinished or inconsistent

- No destructive (critical) kind, although `critical/fill` and `critical/on-fill` exist as tokens.
- No icon-only button. Icon-only actions use [Float Button](#11-float-button).
- Both sizes are below the 44 px touch floor (`size/touch-min`). The description limits S to rows and toolbars. Nothing says how M meets the floor on a phone.
- On the Vale desktop screen the Primary button is stretched to the sidebar width with the icon shown ("Compose"). So a full-width use exists, but there is no property for it.

---

## 3. Nav Item

[Open `15:487`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=15-487)

**Purpose (Figma description, quoted):** "Sidebar item. Index, label, count. Active uses primary/soft so the list selection keeps the strong primary fill."

The second sentence is out of date: the list selection is now also `$primary/soft` (see List Row).

### Properties

| Property | Type | Values or default |
|---|---|---|
| `State` | variant | Default (`15:479`), Active (`15:483`) |
| `Index` | text | "01" |
| `Label` | text | "Mail" |
| `Count` | text | "012" |
| `Show index` | boolean | true |
| `Show count` | boolean | true |
| `Show icon` | boolean | false |
| `Icon` | instance swap | default `Icon/email` |

### Anatomy and sizes

Horizontal. Width fixed 204 as drawn. Height hugs to 36. Children centered vertically.

| Part | Spec |
|---|---|
| Padding | top and bottom `$space/008` (8). Left and right `$space/010` (10). |
| Gap | `$space/010` (10) |
| Corner radius | `$radius/control` (2) |
| Fill | none (Default). `$primary/soft` (Active). |
| **Index** | `folio`. `$text/faint` (Default), `$text/secondary` (Active). Shown by `Show index`. |
| **Icon** | 20 × 20. Hidden by default. Glyph `$text/secondary` (Default), `$text/body` (Active). |
| **Label** | `label` (14/20). Fills. `$text/secondary` (Default), `$text/body` (Active). |
| **Count** | `folio`. `$text/label` (Default), `$text/body` (Active). Shown by `Show count`. |

### States present

Default and Active. No hover, focus or disabled.

### Unfinished or inconsistent

- The description is out of date (see above).
- Index and Icon can both be on at once. The Vale desktop screen uses the icon with the index off. Nothing in the component says they are either-or.

---

## 4. Top Tab

[Open `15:498`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=15-498)

**Purpose (Figma description, quoted):** "Header navigation. The 2px indicator uses the app identity."

### Properties

| Property | Type | Values or default |
|---|---|---|
| `State` | variant | Default (`15:488`), Active (`15:493`) |
| `Index` | text | "03" |
| `Label` | text | "Tasks" |
| `Show icon` | boolean | false |
| `Icon` | instance swap | default `Icon/chat` |

### Anatomy and sizes

Vertical. Hugs both ways. 55 × 24 with the default text (16 row + 6 gap + 2 indicator). No padding.

| Part | Spec |
|---|---|
| Gap (row to indicator) | `$space/006` (6) |
| **Row** | Horizontal, gap `$space/006` (6). |
| Row → **Icon** | 16 × 16. Hidden by default. Glyph `$text/label` (Default), `$text/body` (Active). |
| Row → **Index** | `overline`, `$text/faint` in both states. |
| Row → **Label** | `overline`. `$text/label` (Default), `$text/body` (Active). |
| **Indicator** | Fills the width, 2 px tall. No fill (Default). `$primary/fill` (Active). No radius. |

### States present

Default and Active. No hover or focus.

### Unfinished or inconsistent

- There is no `Show index` property here, unlike Nav Item. The index always shows.
- The component has no padding, so its hit area is only 24 px tall. The spacing between tabs and the click target must come from the parent.

---

## 5. Filter Chip

[Open `15:503`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=15-503)

**Purpose (Figma description, quoted):** "Active filter is inverted ink, never the identity color, so it never competes with the selected row."

### Properties

| Property | Type | Values or default |
|---|---|---|
| `State` | variant | Default (`15:499`), Active (`15:501`) |
| `Label` | text | "All 12" |

### Anatomy and sizes

Horizontal. Hugs. Height 24. Width 58 with the default label.

| Part | Spec |
|---|---|
| Padding | top and bottom `$space/004` (4). Left and right `$space/008` (8). |
| Corner radius | **none (0, not bound)** |
| Fill | none (Default). `$text/body` (Active). |
| Border | none in both states |
| **Label** | `overline`. `$text/label` (Default). `$surface/ground` (Active). |

### Unfinished or inconsistent

- It is the only control with square corners. Every other control uses `$radius/control` (2). Not stated as a choice.
- The count is part of the label text ("All 12"). There is no separate count part.
- No hover, focus or disabled. Height 24 is far below the touch floor.

---

## 6. Field Row

[Open `15:512`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=15-512)

**Purpose (Figma description, quoted):** "Label, value, action. Display size is for one-time codes and other values read at a glance."

### Properties

| Property | Type | Values or default |
|---|---|---|
| `Size` | variant | Default (`15:504`), Display (`15:508`), Stacked (`65:10147`) |
| `Label` | text | "Username" |
| `Value` | text | "kestrel.04" |
| `Action` | text | "Copy" |
| `Show action` | boolean | true |

### Anatomy and sizes

Horizontal. Width fixed 648 as drawn. Height hugs. **No left or right padding.** Top border only, 1 px, `$line/rule`. Gap `$space/016` (16) in all three.

| | Default | Display | Stacked |
|---|---|---|---|
| Height | 52 | 64 | 64 |
| Padding top and bottom | `$space/016` (16) | `$space/012` (12) | `$space/012` (12) |
| Cross alignment | text baseline | text baseline | center |
| **Label** | `overline`, `$text/label`, **fixed 140 wide** | same | `overline`, `$text/label`, fills, on its own line above the value |
| **Value** | `code/inline` (15/20 mono), `$text/body`, fills | `code/display` (36/40 mono, +12% spacing), `$text/body`, fills | `code/inline`, `$text/body`, fills |
| **Action** | `overline`, `$text/body`, hugs | `overline`, **`$secondary/live`** | `overline`, `$text/body` |
| Extra | – | – | Label and Value sit in a **Body** column: vertical, gap `$space/004` (4), fills. |

Stacked was added in test run 03 for phones.

### Unfinished or inconsistent

- **The action color differs by size.** Display uses `$secondary/live`. Default and Stacked use `$text/body`. Nothing says whether that is on purpose.
- The action is plain text, not a Button. It has no hit area or state of its own.
- The 140 px label column is typed in.
- No masked (hidden password) state, though Lockdown needs one. `Icon/view` and `Icon/view--off` exist.
- In Stacked the Value is set to fill vertically as well. That has no visible effect and looks like a slip.

---

## 7. Metric

[Open `15:513`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=15-513)

**Purpose (Figma description, quoted):** "A number with its label and change. The 2px ink rule on top groups metrics without boxes."

Single component. Text properties: `Label` ("Skills"), `Value` ("145"), `Delta` ("+3 this week").

| Part | Spec |
|---|---|
| Layout | Vertical. Width fixed 175 as drawn. Height hugs to 104 (12 + 16 + 8 + 44 + 8 + 16). |
| Padding | top `$space/012` (12). Others 0. |
| Gap | `$space/008` (8) |
| Border | top only, **2 px**, `$text/body` |
| **Label** | `overline`, `$text/label` |
| **Value** | `number/metric` (44/44 Bold), `$text/body` |
| **Delta** | `overline`, `$text/label` |

Unfinished: the delta has no up, down or live tone. It is always `$text/label`.

---

## 8. Needs You

[Open `15:517`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=15-517)

**Purpose (Figma description, quoted):** "The one yellow block per screen: the thing waiting on the person. Same color in every app. Never more than one on screen."

Single component. Text properties: `Title` ("Awaiting your review // SEA-51"), `Body` ("Claude Code changed 6 files.").

| Part | Spec |
|---|---|
| Layout | Vertical. Width fixed 534 as drawn. Height hugs to 160 (24 + 16 + 16 + 24 + 16 + 40 + 24). |
| Padding | `$space/024` (24) on all sides |
| Gap | `$space/016` (16) |
| Fill | `$needs-you/fill` |
| Corner radius | none |
| **Title** | `overline`, `$needs-you/on-fill` |
| **Body** | `body/strong` (16/24 Medium), `$needs-you/on-fill`. Fills, wraps. |
| **Actions** | Horizontal, gap `$space/012` (12). Two Button instances: "Primary" = Button, On needs-you, M. "Secondary" = Button, On needs-you text, M. |

### Rules from the direction note

- One per screen.
- One solid action inside it. The second action is text only.
- No other solid primary within 96 px in the content. The phone bottom row is exempt.
- Approvals never happen on a swipe.

### Unfinished or inconsistent

- The two button labels are not exposed as Needs You properties. They are set on the nested buttons. Both default to "Review diff".
- No property hides the second action.

---

## 9. Dock Tab

[Open `20:1656`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=20-1656)

No Figma description. It is one tab inside the [Tab Bar](#10-tab-bar).

### Properties

| Property | Type | Values or default |
|---|---|---|
| `State` | variant | Default (`20:1648`), Active (`20:1652`) |
| `Label` | text | "Mail" |
| `Icon` | instance swap | default `Icon/email` |
| `Show label` | boolean | true |

### Anatomy and sizes

Vertical. **Fixed 72 × 40.** Content centered.

| Part | Spec |
|---|---|
| Padding | top and bottom `$space/004` (4). Left and right `$space/008` (8). |
| Gap | 4, typed in |
| Corner radius | `$radius/control` (2) |
| Fill | none (Default). `$primary/soft` (Active). |
| **Icon** | 20 × 20. Glyph `$text/label` (Default). `$primary/text` (Active). |
| **Label** | `overline`. `$text/label` (Default). `$text/body` (Active). Shown by `Show label`. |

### Unfinished or inconsistent

- **With the label on, the content does not fit.** Icon 20 + gap 4 + label 16 = 40, plus 8 of padding = 48, inside a fixed 40. The direction note says labelled tabs need 56 and that phones hide labels. But the default here is label on. Build the icon-only tab. Treat the labelled tab as not designed.
- **The active icon color is not settled.** The component says `$primary/text`. The Tab Bar overrides its active tab to `$text/body`, and the app screens show the `$text/body` version.

---

## 10. Tab Bar

[Open `20:1657`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=20-1657)

No Figma description. It is the floating bottom tab bar on phones.

Single component. One property: `Show tab 4` (boolean, default true).

| Part | Spec |
|---|---|
| Layout | Horizontal. Width fixed 286 as drawn. Height 48. |
| Height | `$size/control` (48). Min height and max height are also bound to `$size/control`. |
| Padding | `$space/004` (4) on all sides |
| Gap | 4, typed in |
| Corner radius | `$radius/control` (2) |
| Fill | `$surface/raised` |
| Border | 1 px, `$line/rule` |
| **Tab 1 to Tab 4** | Four Dock Tab instances. Each fills the width equally and fills the height (40). As drawn: Mail (Active, `Icon/email`), Calendar (`Icon/calendar`), Contacts (`Icon/user--multiple`), Notes (`Icon/notebook`). Tab 4 is shown by `Show tab 4`. |

### Rules from the direction note

- Phone bottom row: search on the left, this tab bar in the middle, the app's create action on the right.
- No labels on phones.
- When the page scrolls, the bar shrinks to the active tab and the status strip moves into the bottom row.
- Sliding along the bar scrubs between sections.

### Unfinished or inconsistent

- It supports 3 or 4 tabs only. There is no 2 or 5 tab form.
- At the drawn width each tab is 66.5 px wide, a half pixel.
- The labels show in the component (the Dock Tab default), although phones hide them.
- The scrolled (shrunk to the active tab) form is not a variant. It exists only on app-page state boards.
- Tab 1's icon is overridden to `$text/body`. See Dock Tab.

---

## 11. Float Button

[Open `20:1690`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=20-1690)

No Figma description. It is the square icon-only button used in the floating phone chrome and as a close button.

### Properties

| Property | Type | Values or default |
|---|---|---|
| `Kind` | variant | Neutral (default), Primary |
| `Size` | variant | M (default), L |
| `Icon` | instance swap | default `Icon/search` |

### Sizes and kinds

| Variant | Node | Size | Fill | Border | Icon glyph |
|---|---|---|---|---|---|
| Neutral, M | `20:1678` | 44 × 44, width and height `$size/touch-min` | `$surface/raised` | 1 px `$line/rule` | `$text/body` |
| Neutral, L | `20:1681` | 48 × 48, width and height `$size/control` | `$surface/raised` | 1 px `$line/rule` | `$text/body` |
| Primary, M | `20:1684` | 44 × 44, `$size/touch-min` | `$primary/fill` | none | `$primary/on-fill` |
| Primary, L | `20:1687` | 48 × 48, `$size/control` | `$primary/fill` | none | `$primary/on-fill` |

Corner radius `$radius/control` (2). Icon 20 × 20, centered. No padding.

### Rules from the direction note

- Every floating control is 48 (`size/control`). 44 (`size/touch-min`) is the floor.
- The create action sits at the bottom right in the primary fill. Long press or swipe up on it opens quick create.

Unfinished: no hover, pressed, focus or disabled state. No shadow, by design (no effects exist in the file).

---

## 12. Accessory (status strip)

[Open `20:1713`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=20-1713)

No Figma description. The direction note calls it the status strip: live status above the tab bar (undo send, running task, sign-in request, review waiting).

### Properties

| Property | Type | Values or default |
|---|---|---|
| `Tone` | variant | Neutral (`20:1691`), Live (`20:1698`), Needs you (`20:1706`) |
| `Meta` | text | "SEA-48 // Running 04:12" |
| `Title` | text | "Add baseline drift check" |
| `Show action` | boolean | true |

### Anatomy and sizes

Horizontal. Width fixed 358 as drawn. Height 48. Children centered vertically.

| Part | Spec |
|---|---|
| Height | `$size/control` (48). Min and max height also `$size/control`. |
| Padding | top and bottom `$space/004` (4). Left and right `$space/016` (16). |
| Gap | 12, typed in |
| Corner radius | `$radius/control` (2) |
| **Live mark** (Live only) | 8 × 8 square, `$secondary/live`. First child. |
| **Text** | Vertical, gap 0, fills. **Meta**: `overline`, one line with ellipsis. **Title**: `ui` (15/20), one line with ellipsis. |
| **Action** | A Button instance, size S. Shown by `Show action`. |

| Tone | Fill | Border | Meta | Title | Action |
|---|---|---|---|---|---|
| Neutral | `$surface/raised` | 1 px `$line/rule` | `$text/label` | `$text/body` | Button, Secondary, S |
| Live | `$surface/raised` | 1 px `$line/rule` | `$secondary/live` | `$text/body` | Button, Secondary, S |
| Needs you | `$needs-you/fill` | none | `$needs-you/on-fill` | `$needs-you/on-fill` | Button, On needs-you, S |

### Rules from the direction note

- Swipe up on the strip opens its sheet.
- A needs-you strip cannot be swiped away.
- On Warpcore a finished background task shows as a strip above the composer.

Unfinished: the action label is set on the nested button and defaults to "Review diff". The Live mark is static; no pulse or motion is defined.

---

## 13. Swipe Action

[Open `25:2042`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=25-2042)

No Figma description. It is one action tile revealed when a list row is swiped.

### Properties

| Property | Type | Values or default |
|---|---|---|
| `Tone` | variant | Primary (`25:2030`), Neutral (`25:2034`), Needs you (`25:2038`) |
| `Icon` | instance swap | default `Icon/archive` |
| `Label` | text | "Archive" |

### Anatomy and sizes

Vertical. **Fixed 80 × 96.** Content centered. No padding, no radius. Gap 6, typed in. Icon 20 × 20 above the Label (`overline`).

| Tone | Fill | Border | Icon and label |
|---|---|---|---|
| Primary | `$primary/fill` | none | `$primary/on-fill` |
| Neutral | `$surface/raised` | left only, 1 px `$line/rule` | `$text/body` |
| Needs you | `$needs-you/fill` | none | `$needs-you/on-fill` |

### Rules from the direction note

- Swipe left reveals actions. A full swipe runs the outermost one, which is the primary-filled one.
- Per app, left: Vale flag, snooze, **archive**. Warpcore stop, **pause**. Lockdown more, code, **copy password**. Synapse ignore, **hand to agent**. Right: Vale read, Warpcore review, Lockdown favorite, Synapse open.
- A full swipe may only run an action that can be undone. Approvals never happen on a swipe. Leading swipes start clear of the system back edge.

### Unfinished or inconsistent

- **The fixed height of 96 matches no List Row height** (88, 92 or 100). In code the tile must stretch to the row.
- The Needs you tone exists, yet the rule says approvals never happen on a swipe. What that tone is for is not written down.
- No critical (delete) tone.

---

## 14. App Lockup

[Open `28:2297`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=28-2297)

**Purpose (Figma description, quoted):** "App mark + wordmark. Mark is a placeholder (primary fill + initial) until real app icons exist; swap the Mark layer for the icon."

Single component. Properties: `Name` (text, "VALE"), `Initial` (text, "V"), `Show name` (boolean, true).

| Part | Spec |
|---|---|
| Layout | Horizontal. Fixed 120 × 48. Height `$size/control`. Children centered vertically. |
| Gap | 10, typed in |
| **Mark** | 32 × 32 square. Radius `$radius/control` (2). Fill `$primary/fill`. Holds **Initial**, centered: `subtitle` (18/28), `$primary/on-fill`. |
| **Name** | `brand/wordmark` (13/16 Bold, +12% spacing), `$text/body`. Shown by `Show name`. |

Notes:

- The name is typed in capitals ("VALE"). The style does not transform case.
- The fixed width of 120 is wider than the content (32 + 10 + 38 = 80 for "VALE").
- The direction note says the wordmark hides when the page scrolls. `Show name` covers that.

---

## 15. Text Field

[Open `32:48`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=32-48)

No Figma description.

### Properties

| Property | Type | Values or default |
|---|---|---|
| `State` | variant | Default (`32:33`), Focus (`32:38`), Error (`32:43`) |
| `Label` | text | "Email" |
| `Value` | text | "mira.chen@fastmail.com" |
| `Helper` | text | "Used for replies from this account." |
| `Show helper` | boolean | true |

### Anatomy and sizes

Vertical. Width fixed 358 as drawn. Height hugs to 92 (16 + 4 + 48 + 4 + 20). Gap `$space/004` (4).

| Part | Spec |
|---|---|
| **Label** | `overline`. Fills. |
| **Box** | Horizontal. Fills the width. Min height `$size/control` (48). Padding top and bottom `$space/012` (12). Padding left and right 16, typed in. Gap 8, typed in. Radius `$radius/control` (2). Fill `$surface/raised`. Children centered vertically. |
| Box → **Value** | `ui` (15/20), `$text/body`. Fills. One line with ellipsis. |
| **Helper** | `caption` (13/20). Fills. Shown by `Show helper`. |

| State | Box border | Label | Helper |
|---|---|---|---|
| Default | 1 px `$line/rule` | `$text/label` | `$text/secondary` |
| Focus | **2 px `$primary/fill`** | `$text/label` | `$text/secondary` |
| Error | **2 px `$critical/fill`** | `$critical/text` | `$critical/text` |

The border is inside the box, so the 2 px states do not change the size.

### Unfinished or inconsistent

- No empty or placeholder state, no disabled or read-only state, no multi-line form.
- No leading or trailing icon slot (search, reveal password, clear). The box already has a gap of 8, which suggests one was planned.
- Focus is shown only as a border change. There is no outer focus ring.
- No search field component. Search screens exist on the app pages.

---

## 16. Toggle

[Open `32:53`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=32-53)

No Figma description. One variant property: `State` = On (`32:49`, default), Off (`32:51`).

| Part | On | Off |
|---|---|---|
| Track | Fixed 44 × 24. Padding 4 on all sides, typed in. Radius `$radius/control` (2). | same |
| Track fill | `$primary/fill` | `$surface/raised` |
| Track border | none | 1 px `$line/rule` |
| **Knob** | 16 × 16 square, **no radius**. `$primary/on-fill`. Sits at the right. | 16 × 16 square. `$text/label`. Sits at the left. |

Knob travel is 20 px (44 − 8 − 16). Unfinished: no disabled, no focus, no motion spec. The 24 px height is below the touch floor, so the whole [Toggle Row](#17-toggle-row) should be the target.

---

## 17. Toggle Row

[Open `32:54`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=32-54)

No Figma description. Single component. Properties: `Label` (text, "Lock after 5 minutes"), `Description` (text, "Also locks when the screen sleeps."), `Show description` (boolean, true).

| Part | Spec |
|---|---|
| Layout | Horizontal. Width fixed 390 as drawn. Height hugs to 64 (12 + 40 + 12). Children centered vertically. |
| Padding | top and bottom 12, left and right 16. All typed in. |
| Gap | 16, typed in |
| Border | **bottom only**, 1 px, `$line/rule` |
| **Text** | Vertical, gap `$space/000` (0), fills. **Label**: `ui` (15/20), `$text/body`. **Description**: `caption` (13/20), `$text/secondary`, shown by `Show description`. |
| **Toggle** | A Toggle instance, On. |

Without the description the row is 48 tall (12 + 24 + 12).

### Unfinished or inconsistent

- **The rule is on the bottom.** List Row and Field Row put it on the top. A list that mixes them gets a double or a missing line.
- The toggle's on or off state is not a Toggle Row property. It is set on the nested Toggle.

---

## 18. Section Header

[Open `32:60`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=32-60)

No Figma description. Single component. Properties: `Title` (text, "Mail // folders"), `Count` (text, "012"), `Show count` (boolean, true).

| Part | Spec |
|---|---|
| Layout | Horizontal. Fixed 390 × 32. Children centered vertically. |
| Padding | left and right 16, typed in. Top and bottom 0. |
| Gap | 12, typed in |
| **Title** | `overline`, `$text/label` |
| **Count** | `meta` (12/20), `$text/label`. Shown by `Show count`. |
| **Rule** | A 1 px tall line that fills the remaining width. `$line/rule`. |

---

## 19. Empty State

[Open `32:64`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=32-64)

No Figma description. Single component. Properties: `Overline` (text, "Inbox // 000 unread"), `Title` (text, "Nothing left today."), `Body` (text, "New mail lands here. Snoozed messages come back at 8:00 AM."), `Show action` (boolean, true).

| Part | Spec |
|---|---|
| Layout | Vertical. Width fixed 390 as drawn. Height hugs to 240. Left aligned. |
| Padding | top and bottom 32, left and right 16. All typed in. |
| Gap | 12, typed in |
| **Overline** | `overline`, `$text/label`. Fills. |
| **Title** | `title` (32/36 Bold), `$text/body`. Fills, wraps. |
| **Body** | `body` (16/24), `$text/secondary`. Fills, wraps. |
| **Action** | Button, Secondary, M. Shown by `Show action`. Hugs, left aligned. |

It has no illustration or icon, by design (the direction note: delight comes from structure and type). Unfinished: the action label is set on the nested button and defaults to "Review diff".

---

## 20. Banner

[Open `32:89`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=32-89)

No Figma description.

### Properties

| Property | Type | Values or default |
|---|---|---|
| `Tone` | variant | Critical (`32:71`, default), Info (`32:80`) |
| `Title` | text | "Sync failed" |
| `Body` | text | "Fastmail refused the password. Mail from 09:16 on is not here yet." |
| `Icon` | instance swap | default `Icon/warning--alt` |
| `Show action` | boolean | true |

### Anatomy and sizes

Horizontal. Width fixed 358 as drawn. Height hugs (104 with the default text, where the body runs to three lines). Children centered vertically.

| Part | Spec |
|---|---|
| Padding | top and bottom 12, left and right 16. All typed in. |
| Gap | 12, typed in |
| Corner radius | `$radius/control` (2) |
| **Icon** | 20 × 20 |
| **Text** | Vertical, gap `$space/000` (0), fills. **Title**: `ui/emphasis` (15/20 SemiBold), `$text/body`. **Body**: `caption` (13/20), `$text/secondary`, wraps. |
| **Action** | Button, Secondary, S, in both tones. Shown by `Show action`. |

| Tone | Fill | Border | Icon glyph |
|---|---|---|---|
| Critical | `$critical/soft` | 1 px `$critical/fill` | `$critical/text` |
| Info | `$surface/raised` | 1 px `$line/rule` | `$text/body` |

### Unfinished or inconsistent

- The Info tone keeps the warning icon as its default. There is no information icon among the 57.
- Only two tones. No success and no warning.
- No dismiss (close) control.
- The action label is set on the nested button.

---

## 21. Composer

[Open `32:91`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=32-91)

No Figma description. Single component. One property: `Placeholder` (text, "Reply to Mira").

| Part | Spec |
|---|---|
| Layout | Horizontal. Width fixed 358 as drawn. Height 48, bound to `$size/control`. Children centered vertically. |
| Padding | left 16, right 4, top and bottom 0. All typed in. |
| Gap | 8, typed in |
| Corner radius | `$radius/control` (2) |
| Fill | `$surface/raised` |
| Border | 1 px, `$line/rule` |
| **Placeholder** | `ui` (15/20), `$text/label`. Fills. |
| **Send** | 40 × 40 square. Radius `$radius/control` (2). Fill `$primary/fill`. Holds `Icon/send--alt`, 20 × 20, glyph `$primary/on-fill`. |

### Unfinished or inconsistent

- **Only the empty state is drawn.** No typed text, no multi-line growth, no focus, no disabled send, no sending or stop state.
- The Send button is a one-off frame. It is not a Float Button or Button instance, and its icon cannot be swapped. A 40 px square primary button exists nowhere else.
- The direction note asks for environment chips above the composer and a status strip above it on Warpcore. Neither is part of this component.
- No attach control, though `Icon/attachment` exists.

---

## 22. Chat Message

[Open `32:103`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=32-103)

No Figma description.

### Properties

| Property | Type | Values or default |
|---|---|---|
| `Role` | variant | User (`32:96`, default), Agent (`32:100`) |
| `Meta` | text | "Claude Code // 14:03" |
| `Body` | text | "Message" |

### Anatomy and sizes

| | User | Agent |
|---|---|---|
| Layout | Vertical. Width fixed 358. Hugs to 68. Children **right aligned**. Gap `$space/004` (4). | Vertical. Width fixed 358. Hugs to 48. Left aligned. Gap `$space/004` (4). |
| **Meta** | `overline`, `$text/label` | `overline`, **`$secondary/live`** |
| **Body** | Inside a **Bubble**: `body` (16/24), `$text/body`, fills the bubble. | No bubble. `response` (17/28), `$text/body`, fills the full width. |
| **Bubble** | **Fixed 300 wide.** Hugs the height. Padding top and bottom 12, left and right 16 (typed in). Radius `$radius/control` (2). Fill `$surface/raised`. Border 1 px `$line/rule`. | – |

So the person's message is a raised, right-aligned box. The agent's reply is plain text across the column, in the larger `response` role, marked by the live color on its meta line.

### Unfinished or inconsistent

- The user bubble is a fixed 300 px. It does not shrink for a short message or cap at a share of the column.
- No parts for what an agent reply holds in practice: code blocks, lists, tool calls, attachments, a streaming state, an error state, or message actions (copy, retry).
- The default meta text is "Claude Code // 14:03" for both roles.

---

## 23. Calendar Event

[Open `32:116`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=32-116)

No Figma description.

### Properties

| Property | Type | Values or default |
|---|---|---|
| `Tone` | variant | Primary (`32:104`, default), Neutral (`32:110`) |
| `Time` | text | "16:30 – 17:15" |
| `Title` | text | "Dentist" |
| `Place` | text | "Sierra Dental, Roseville" |
| `Show place` | boolean | true |

### Anatomy and sizes

Horizontal. Width fixed 300 as drawn. Height hugs to 80 (8 + 64 + 8). No radius.

| Part | Spec |
|---|---|
| Padding | top and bottom 8, right 12, **left 0**. All typed in. |
| Gap | 12, typed in |
| **Bar** | 2 px wide. Fills the height inside the padding (64). |
| **Text** | Vertical, gap 2 (typed in), fills. **Time**: `meta` (12/20), `$text/label`. **Title**: `ui/emphasis` (15/20), `$text/body`. **Place**: `caption` (13/20), `$text/secondary`, shown by `Show place`. |

| Tone | Fill | Bar |
|---|---|---|
| Primary | `$primary/soft` | `$primary/fill` |
| Neutral | `$surface/raised` | `$line/rule` |

Unfinished: the bar stops 8 px short of the top and bottom, unlike the selected-row edge, which runs the full height. No past, tentative or all-day form.

---

## 24. Initial Tile

[Open `32:121`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=32-121)

No Figma description. It is the square avatar that shows a person's initials. One text property: `Initials` ("MC").

| | M (`32:117`, default) | L (`32:119`) |
|---|---|---|
| Size | fixed 40 × 40 | fixed 64 × 64 |
| Text | `ui/emphasis` (15/20) | `lead` (24/32) |

Both: content centered. Radius `$radius/control` (2). Fill `$surface/raised`. Border 1 px `$line/rule`. Text `$text/body`. No image form.

---

## 25. Sheet Header

[Open `32:122`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=32-122)

No Figma description. It is the top of a bottom sheet. Single component. Properties: `Overline` (text, "Lockdown // sign-in request"), `Title` (text, "Review sign-in").

| Part | Spec |
|---|---|
| Layout | Vertical. Width fixed 390 as drawn. Height hugs to 76 (8 + 4 + 8 + 48 + 8). Children centered horizontally. |
| Padding | top and bottom 8, left and right 16. All typed in. |
| Gap | 8, typed in |
| **Grabber** | 36 × 4 bar. `$line/grid-dot`. No radius. |
| **Row** | Horizontal, gap 12 (typed in), fills, centered vertically. |
| Row → **Text** | Vertical, gap 0, fills. **Overline**: `overline`, `$text/label`. **Title**: `lead` (24/32), `$text/body`. |
| Row → **Close** | Float Button, Neutral, L (48), with `Icon/close`. |

Unfinished: there is no sheet container component (surface, top radius, scrim). Only the header exists.

---

## 26. Artifact Card

[Open `44:85`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=44-85)

No Figma description. It is the card for a Warpcore artifact (a diff, a document) that opens beside the chat. Single component. Properties: `Title` (text, "OPAQUE migration diff"), `Meta` (text, "Diff // 6 files // v2"), `Icon` (instance swap, default `Icon/code`).

| Part | Spec |
|---|---|
| Layout | Horizontal. Width fixed 420 as drawn. Height hugs to 56 (8 + 40 + 8). Children centered vertically. |
| Padding | 8 on all sides, typed in |
| Gap | 12, typed in |
| Corner radius | `$radius/control` (2) |
| Fill | `$surface/raised` |
| Border | 1 px, `$line/rule` |
| **Tile** | 40 × 40. Radius `$radius/control` (2). Fill `$primary/soft`. Holds the Icon, 20 × 20, glyph `$primary/text`. |
| **Text** | Vertical, gap `$space/000` (0), fills. **Title**: `ui/emphasis` (15/20), `$text/body`, one line with ellipsis. **Meta**: `meta` (12/20), `$text/label`. |
| **Go** | `Icon/arrow--right`, 20 × 20, glyph `$text/label`. Not swappable. |

Unfinished: no selected (open) state and no hover.

---

## 27. Rail Item

[Open `44:106`](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=44-106)

No Figma description. It is one entry in the collapsed Warpcore context panel: an icon with a count.

### Properties

| Property | Type | Values or default |
|---|---|---|
| `State` | variant | Default (`44:94`), Active (`44:98`), Alert (`44:102`) |
| `Icon` | instance swap | default `Icon/task` |
| `Count` | text | "03" |

### Anatomy and sizes

Vertical. **Fixed 48 × 56.** Content centered. No padding. Gap 4, typed in. Radius `$radius/control` (2). Icon 20 × 20 above the Count (`overline`).

| State | Fill | Icon glyph | Count |
|---|---|---|---|
| Default | none | `$text/body` | `$text/label` |
| Active | `$primary/soft` | `$primary/text` | `$text/label` |
| Alert | none | `$secondary/live` | `$secondary/live` |

Unfinished: "Alert" uses the live color, not the needs-you or critical color. It reads as "has live activity". The name is misleading. There is no way to hide the count.

---

## Icons

[Open frame `18:738` "Icons / Carbon 20"](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7?node-id=18-738)

**57 icon components**, each named `Icon/<carbon name>`. The direction note says 51; six more were added after it was written.

How they are built:

- Each component is a 20 × 20 box with no fill. It holds one vector called **Glyph**.
- The glyph is a **filled outline**, not a stroke. It is the Carbon 32 px drawing scaled by 0.625. That is where "1.25 px line" comes from (Carbon's 2 px line × 0.625).
- The glyph fill is bound to `$text/body`. An instance overrides the glyph fill to recolor it. In code, draw the icon with the current text color and let the parent set the color.
- The glyph scales with the box. **There is no separate 16 px component.** A 16 px icon is the same component resized to 16, which gives a 1 px line (Carbon 32 × 0.5).
- **Sizes:** 20 by default. 16 only in compact controls: Button and Top Tab. (The direction note also lists chips and inline meta, but Filter Chip has no icon slot.)
- The icon frame is a wrapping row with 32 padding and 24 gaps. That is page layout only.

Every name matches an icon in `@carbon/icons` 11.92.0 (Apache-2.0), checked against the package's own metadata. "Carbon drawn sizes" is the list of sizes IBM drew by hand. Any other size is scaled from 32 by the package, the same way Figma does it here.

| Figma component | Node | Carbon icon (svg name) | Carbon module name | Carbon drawn sizes |
|---|---|---|---|---|
| `Icon/chat` | `18:743` | `chat` | `Chat` | 32 |
| `Icon/document` | `18:750` | `document` | `Document` | 32 |
| `Icon/task` | `18:756` | `task` | `Task` | 32 |
| `Icon/settings` | `18:762` | `settings` | `Settings` | 16, 32 |
| `Icon/email` | `18:767` | `email` | `Email` | 32 |
| `Icon/calendar` | `18:772` | `calendar` | `Calendar` | 32 |
| `Icon/user--multiple` | `18:780` | `user--multiple` | `UserMultiple` | 32 |
| `Icon/notebook` | `18:788` | `notebook` | `Notebook` | 32 |
| `Icon/star` | `18:793` | `star` | `Star` | 16, 32 |
| `Icon/edit` | `18:799` | `edit` | `Edit` | 32 |
| `Icon/send` | `18:804` | `send` | `Send` | 32 |
| `Icon/archive` | `18:810` | `archive` | `Archive` | 32 |
| `Icon/password` | `18:816` | `password` | `Password` | 32 |
| `Icon/locked` | `18:821` | `locked` | `Locked` | 32 |
| `Icon/time` | `18:827` | `time` | `Time` | 20, 32 |
| `Icon/wallet` | `18:833` | `wallet` | `Wallet` | 32 |
| `Icon/search` | `18:838` | `search` | `Search` | 16, 32 |
| `Icon/add` | `18:843` | `add` | `Add` | 32 |
| `Icon/send--alt` | `18:848` | `send--alt` | `SendAlt` | 32 |
| `Icon/checkmark` | `18:853` | `checkmark` | `Checkmark` | 20, 24, 32 |
| `Icon/copy` | `18:859` | `copy` | `Copy` | 32 |
| `Icon/view` | `18:865` | `view` | `View` | 16, 32 |
| `Icon/flow` | `18:870` | `flow` | `Flow` | 32 |
| `Icon/skill-level` | `18:877` | `skill-level` | `SkillLevel` | 32 |
| `Icon/book` | `18:888` | `book` | `Book` | 32 |
| `Icon/user--avatar` | `18:894` | `user--avatar` | `UserAvatar` | 16, 32 |
| `Icon/attachment` | `18:899` | `attachment` | `Attachment` | 32 |
| `Icon/dashboard` | `18:907` | `dashboard` | `Dashboard` | 32 |
| `Icon/checkmark--outline` | `18:913` | `checkmark--outline` | `CheckmarkOutline` | 32 |
| `Icon/folder` | `18:918` | `folder` | `Folder` | 32 |
| `Icon/arrow--right` | `18:923` | `arrow--right` | `ArrowRight` | 16, 20, 24, 32 |
| `Icon/warning--alt` | `18:930` | `warning--alt` | `WarningAlt` | 16, 32 |
| `Icon/pause` | `25:1984` | `pause` | `Pause` | 16, 32 |
| `Icon/close` | `25:1989` | `close` | `Close` | 32 |
| `Icon/overflow-menu--horizontal` | `25:1996` | `overflow-menu--horizontal` | `OverflowMenuHorizontal` | 32 |
| `Icon/view--off` | `25:2003` | `view--off` | `ViewOff` | 16, 32 |
| `Icon/bot` | `25:2010` | `bot` | `Bot` | 32 |
| `Icon/email--new` | `25:2016` | `email--new` | `EmailNew` | 32 |
| `Icon/flag` | `25:2021` | `flag` | `Flag` | 32 |
| `Icon/renew` | `25:2027` | `renew` | `Renew` | 32 |
| `Icon/arrow--left` | `33:47` | `arrow--left` | `ArrowLeft` | 16, 32 |
| `Icon/reply` | `33:52` | `reply` | `Reply` | 32 |
| `Icon/filter` | `33:57` | `filter` | `Filter` | 32 |
| `Icon/trash-can` | `33:65` | `trash-can` | `TrashCan` | 32 |
| `Icon/launch` | `33:71` | `launch` | `Launch` | 16, 32 |
| `Icon/location` | `33:77` | `location` | `Location` | 32 |
| `Icon/link` | `33:83` | `link` | `Link` | 32 |
| `Icon/code` | `33:90` | `code` | `Code` | 32 |
| `Icon/chevron--down` | `33:95` | `chevron--down` | `ChevronDown/ChevronDownGlyph` | 16, 32, glyph |
| `Icon/fingerprint-recognition` | `39:487` | `fingerprint-recognition` | `FingerprintRecognition` | 32 |
| `Icon/open-panel--right` | `44:47` | `open-panel--right` | `OpenPanelRight` | 32 |
| `Icon/open-panel--filled--right` | `44:52` | `open-panel--filled--right` | `OpenPanelFilledRight` | 32 |
| `Icon/terminal` | `44:58` | `terminal` | `Terminal` | 32 |
| `Icon/branch` | `44:63` | `branch` | `Branch` | 32 |
| `Icon/maximize` | `44:69` | `maximize` | `Maximize` | 16, 32 |
| `Icon/cloud` | `44:74` | `cloud` | `Cloud` | 32 |
| `Icon/data--base` | `44:82` | `data--base` | `DataBase` | 32 |

Where components use fixed icons: Composer (`send--alt`), Artifact Card (`arrow--right`), Sheet Header (`close`), Banner default (`warning--alt`), Swipe Action default (`archive`), Float Button default (`search`), Tab Bar (`email`, `calendar`, `user--multiple`, `notebook`), Button default (`add`), Nav Item and Dock Tab default (`email`), Top Tab default (`chat`), Rail Item default (`task`).

`Icon/send` and `Icon/send--alt` both exist. Only `send--alt` is used by a component.

---

## What is missing or inconsistent

### Across the whole library

1. **No interaction states.** No component has hover, pressed, focus-visible, disabled or loading. The only states drawn are selected or active (List Row, Nav Item, Top Tab, Filter Chip, Dock Tab, Rail Item), on and off (Toggle), and focus and error (Text Field). The implementers must define the rest, and there are no state color roles to build them from.
2. **18 of 27 components have no description.** Only the first eight and App Lockup do. Two of those nine are partly out of date (List Row, Nav Item).
3. **Typed-in numbers.** The first eight components bind every gap, padding and radius to a variable. The later ones bind radius and control height but type in most padding and gaps. Every typed-in value is still on the spacing scale (2, 4, 6, 8, 10, 12, 16, 32). They are marked "typed in" above.
4. **Fixed sizes with no token:** icon 20 and 16, Button height 40 and 32, Nav Item height 36, Dock Tab 72 × 40, Rail Item 48 × 56, Swipe Action 80 × 96, Toggle 44 × 24 with a 16 knob, Initial Tile 40 and 64, App mark 32, Composer send 40, Artifact tile 40, Sheet grabber 36 × 4, unread mark 6, live mark 8, the 2 px edge, bar and indicator, List Row leading column 40, Field Row label column 140, progress max width 360, chat bubble 300.
5. **Default widths are just the drawn size** (640, 432, 648, 534, 390, 358, 420, 300, 286, 204, 175, 120). In use the components stretch to their container. Do not treat these as specified widths.
6. **Which side the rule is on differs.** List Row and Field Row draw it on top. Toggle Row draws it on the bottom. Section Header draws it inline.
7. **Component set display.** Six sets have a ground backing and an explicit `warpcore / graphite` mode on the set frame. Twenty-one do not. The explicit mode is on the set, not on the variants, so it does not leak into instances. The rule "components never set a mode" still holds for the variants.

### Per component (short list; details are in each section)

| Component | Issue |
|---|---|
| List Row | Description out of date. Progress has no value property. Message lacks Live and Plain. |
| Button | No destructive kind, no icon-only form, no full-width property. Both sizes under 44. |
| Nav Item | Description out of date. Index and icon can both show. |
| Top Tab | No `Show index`. No padding, so the hit area is 24 px. |
| Filter Chip | Square corners, unlike every other control. |
| Field Row | Action color differs in Display. Action is bare text. No masked value. |
| Dock Tab | Label does not fit the fixed height. Active icon color disagrees with Tab Bar. |
| Tab Bar | 3 or 4 tabs only. Half-pixel tab width. No scrolled form. |
| Swipe Action | Fixed 96 height fits no row. Purpose of the Needs you tone is unclear. |
| Text Field | No placeholder, disabled or multi-line. No icon slot. |
| Toggle Row | Rule on the bottom. On or off is not exposed. |
| Banner | Info tone defaults to a warning icon. No dismiss. Two tones only. |
| Composer | Empty state only. Send is a one-off 40 px button. |
| Chat Message | Fixed 300 px bubble. No rich content, streaming or error. |
| Rail Item | "Alert" uses the live color. |
| Needs You, Accessory, Empty State, Banner | Nested button labels are not exposed and default to "Review diff". |

### Described in the direction note but not a component on this page

These may be drawn by hand on the app pages. They are not reusable components here: the scrim, the sheet container, dialog, menu, the phone top bar and its large and collapsed titles, the scroll-edge fade, the sidebar container, the Warpcore context panel and its tabs, environment chips, quick create, a search field, a standalone progress bar, checkbox, radio, select, tooltip and toast. Two more seen on the Vale desktop screen are also drawn by hand: the attachment chip ("PDF // Pine Hollow booking.pdf // 84 KB") and the summary block with a left edge.

### Open questions for Sean

1. Dock Tab active icon: `$primary/text` (the component) or `$text/body` (the Tab Bar and the screens)?
2. Field Row action: is `$secondary/live` in the Display size on purpose?
3. Filter Chip: square corners on purpose?
4. Swipe Action: what is the Needs you tone for, given that approvals never happen on a swipe?
5. Rail Item "Alert": should it mean live activity (as colored) or something that needs the person?
6. Toggle Row: move the rule to the top to match List Row and Field Row?
7. Labelled Dock Tab: drop it, or draw it at 56?
8. Icon count: the note says 51 and the file has 57. Update the note.
