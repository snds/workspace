---
title: Synapse — 2026-11 redesign, discovery and build plan
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 26-synapse]
---

# Synapse — 2026-11 redesign: what is drawn, what the code is, and the plan

_By Claude Fable 5.2 · Claude Code (cloud), 2026-11-13. Discovery only: no source changed, nothing committed, Figma read-only. Source decisions: [design-direction-2026-11.md](../design-direction-2026-11.md). Shared extracts: [README.md](README.md) (`figma-tokens.json`, `rules.md`, and the component and repo maps other agents write)._

## Summary

- **The design is a new information architecture, not a reskin.** Figma draws six sections (Overview, Skills, Knowledge, Harnesses, Checks, Personas) plus Agents, Search and Settings. The app today has eight places (Home, Library, Graph, Domains & skills, Health, Harnesses, Projects, History) plus Settings, Import, Create and Merge. Projects, Graph, History, Import, Create and Merge are **not drawn**. Sean must say whether they stay (restyled), move, or go. This is the first open question.
- **64 frames on the page** (plus 3 text labels): 32 graphite and 32 stone copies. Each theme has 16 phone screens, 12 desktop screens, 4 state frames and no index frame. All 32 pairs were compared node by node by script: same tree, names, sizes, positions, text and component properties. The only difference is the scrim alpha (below).
- **Navigation:** desktop is a 204 px sidebar with no top bar. Phone is Apple's floating pattern: lockup and profile on top; search, a four-icon tab bar and a create button at the bottom; a status strip above the tab bar.
- **There is no phone app today.** `app/` is a Tauri 2 desktop window with a 960 px minimum width. "Phone" can only mean the same web UI at a narrow width (browser on sample data), unless a Tauri mobile target or a PWA is added. That is the second open question.
- **Checks here:** `npm run build`, `npm test`, `npm run a11y`, `npm run ds:ratchet` and `cargo fmt --all --check` all pass in this Linux container. `cargo test -p sy-app` also passes, after installing Tauri's system libraries with `apt-get` (they are not in the container by default).
- **Biggest gaps:** a 0–100 health score, pass and ignored counts, short check IDs, "ignore a check", live agent status, skill use counts, harness rule toggles, a create-skill call and push notifications have no backend. Unicron has none of the 27 new components in code yet, no `synapse / graphite|stone` theme, no Geist, no Carbon icons.

## Figma inventory

File `ibZp32eAXdv9lPID6AMSF7`, page `30:1996` "Synapse". Screenshots are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/synapse/` (39 PNG files at 1x; the path column gives the file name in that folder). Every graphite frame and seven stone frames were saved and looked at.

Rows on the canvas: phone row y=400, desktop row y=1500, state board y=2800 (label `51:10907` above it). Stone copies sit 4300 px lower (phone y=4700, desktop y=5800, states y=7100) under the label `53:14044` "Synapse // Stone (light) // same screens, synapse / stone mode". Graphite frames set `Unicron / Theme = synapse / graphite`; stone frames set `synapse / stone`.

### Phone row (390×844)

| Graphite id | Stone id | Name | x | Screenshot |
|---|---|---|---|---|
| `42:45` | `53:14046` | Mobile / 01 Overview | 100 | `mobile-01-overview.png`, `mobile-01-overview-stone.png` |
| `42:232` | `53:14069` | Mobile / 02 Harness change — Review | 550 | `mobile-02-harness-change-review.png` |
| `42:392` | `53:14088` | Mobile / 03 Checks — Failing | 1000 | `mobile-03-checks-failing.png` |
| `42:657` | `53:14107` | Mobile / 04 Check — Detail | 1450 | `mobile-04-check-detail.png` |
| `42:693` | `53:14125` | Mobile / 05 Skills — List | 1900 | `mobile-05-skills-list.png` |
| `42:961` | `53:14151` | Mobile / 06 Skill — Detail | 2350 | `mobile-06-skill-detail.png` |
| `42:1159` | `53:14168` | Mobile / 07 Skill — New | 2800 | `mobile-07-skill-new.png` |
| `42:1198` | `53:14185` | Mobile / 08 Knowledge — List | 3250 | `mobile-08-knowledge-list.png` |
| `42:1463` | `53:14206` | Mobile / 09 Knowledge — Note | 3700 | `mobile-09-knowledge-note.png` |
| `42:1607` | `53:14221` | Mobile / 10 Harnesses — List | 4150 | `mobile-10-harnesses-list.png` |
| `42:1840` | `53:14243` | Mobile / 11 Harness — Detail | 4600 | `mobile-11-harness-detail.png` |
| `42:1888` | `53:14258` | Mobile / 12 Personas | 5050 | `mobile-12-personas.png` |
| `42:2021` | `53:14268` | Mobile / 13 Agents — Disconnected | 5500 | `mobile-13-agents-disconnected.png`, `mobile-13-agents-disconnected-stone.png` |
| `42:2168` | `53:14280` | Mobile / 14 Workspaces — Switch sheet | 5950 | `mobile-14-workspaces-switch-sheet.png`, `mobile-14-workspaces-switch-sheet-stone.png` |
| `42:2384` | `53:14307` | Mobile / 15 Workspace — Empty | 6400 | `mobile-15-workspace-empty.png` |
| `42:2440` | `53:14322` | Mobile / 16 Settings | 6850 | `mobile-16-settings.png` |

### Desktop row (1440×1024)

| Graphite id | Stone id | Name | x | Screenshot |
|---|---|---|---|---|
| `43:735` | `53:14336` | Desktop / 01 Overview | 100 | `desktop-01-overview.png`, `desktop-01-overview-stone.png` |
| `43:1066` | `53:14441` | Desktop / 02 Harness change — Review | 1640 | `desktop-02-harness-change-review.png`, `desktop-02-harness-change-review-stone.png` |
| `43:1292` | `53:14499` | Desktop / 03 Checks — Failing + detail | 3180 | `desktop-03-checks-failing-detail.png` |
| `43:1679` | `53:14556` | Desktop / 04 Skills — List + detail | 4720 | `desktop-04-skills-list-detail.png` |
| `43:2186` | `53:14614` | Desktop / 05 Skill — New | 6260 | `desktop-05-skill-new.png`, `desktop-05-skill-new-stone.png` |
| `43:2334` | `53:14666` | Desktop / 06 Knowledge — List + note | 7800 | `desktop-06-knowledge-list-note.png` |
| `43:2782` | `53:14715` | Desktop / 07 Harnesses — List + detail | 9340 | `desktop-07-harnesses-list-detail.png` |
| `43:3137` | `53:14767` | Desktop / 08 Personas | 10880 | `desktop-08-personas.png` |
| `43:3393` | `53:14812` | Desktop / 09 Agents — Disconnected | 12420 | `desktop-09-agents-disconnected.png` |
| `43:3647` | `53:14857` | Desktop / 10 Workspace — Empty | 13960 | `desktop-10-workspace-empty.png` |
| `43:3753` | `53:14885` | Desktop / 11 Search | 15500 | `desktop-11-search.png` |
| `43:4083` | `53:14928` | Desktop / 12 Settings | 17040 | `desktop-12-settings.png` |

### State board (390×844)

| Graphite id | Stone id | Name | x | Screenshot |
|---|---|---|---|---|
| `51:10908` | `53:14969` | States / 01 Swipe actions | 100 | `states-01-swipe-actions.png`, `states-01-swipe-actions-stone.png` |
| `51:11134` | `53:14991` | States / 02 Scrolled — dock minimized | 550 | `states-02-scrolled-dock-minimized.png` |
| `51:11352` | `53:15009` | States / 03 Quick create | 1000 | `states-03-quick-create.png` |
| `51:11592` | `53:15033` | States / 04 Loading | 1450 | `states-04-loading.png` |

### Stone check

- **Method:** one read-only script walked all 32 graphite/stone pairs and compared every visible node's type, name, position, size, text, opacity and component properties. Result: 0 differences in 32 pairs.
- **The one real difference** is in a paint, which that walk does not read: the scrim. `surface/scrim` at 50% (phone sheet), 60% (desktop dialog) and 32% (quick-create menu) in graphite; **64% in all three places in stone**. The scrim color also differs by theme (`#000000` graphite, `#141618` stone). So scrim alpha must be a per-theme token, not a constant per overlay type.
- **Seen in the stone screenshots:** the wordmark, hero number and selected row all re-tint correctly. The needs-you yellow is the same in both themes. The Filter Chip's active state inverts (white fill in graphite, near-black fill in stone).

### What every frame uses

Component instances counted across the 32 graphite frames: List Row 98 (Inline; 78 Plain default, 6 Plain selected, 9 Label default, 1 Label selected, 4 Live), Nav Item 128, Float Button 62 (L neutral 36, L primary 13, M neutral 13), Field Row 38 (22 Default, 16 Stacked), Section Header 28, Filter Chip 26, App Lockup 22, Button 26, Tab Bar 10 (Dock Tab 37), Toggle Row 10, Text Field 7, Metric 4, Accessory 4, Banner 3, Swipe Action 3, Empty State 2, Needs You 1, Sheet Header 1. Icons are `Icon/<carbon name>`: `dashboard`, `skill-level`, `book`, `flow`, `checkmark--outline`, `user--avatar`, `bot`, `warning--alt`, `settings`, `search`, `add`, `close`, `checkmark`, `arrow--left`, `chevron--down`, `edit`, `overflow-menu--horizontal`, `view--off`, `document`, `user--multiple`, `folder`, `chat`.

Text styles in use (all `Unicron Type/…`): overline 367, folio 153, label 134, subtitle 124, meta 113, code/inline 46, ui/emphasis 23, display/compact 22, ui 21, brand/wordmark 20, lead 16, caption 15, title 10, body 4, response 4, number/metric 4, number/hero 3, code/display 1, body/strong 1.

Fills are all bound to theme variables. Frame ground is `surface/ground`; sheets, dialogs, menus and skeleton bars are `surface/raised`; the hero number is `primary/display`. Corner radius on dialog, sheet and menu is 0. No effects (no shadows, no blur).

Synapse theme values (from `figma-tokens.json`): `primary/fill` `#B90D75` / `#AB006A`; `primary/text` `#FF8FCC` / `#A52C6D`; `primary/soft` `#3A1B29` / `#FDD2E3`; `primary/display` `#FA59AC` / `#AB006A`; `secondary/live` `#31C8C9` / `#007778`; `critical/fill` `#BE2323` / `#B7191C`; `critical/soft` `#3E1F1B` / `#FFD9D3`; `surface/ground` `#1C181A` / `#F4EEF0`; `surface/raised` `#242022` / `#FDF7F9`; `line/rule` `#373133` / `#D8D0D3`; `needs-you/fill` `#EDE54A` in both (graphite / stone).

## Screens

Shared phone chrome, so it is not repeated below:

- **Status bar:** time "9:41" at top. Home indicator bar at the bottom.
- **Top row (y=52, 48 px controls):** on a tab's root screen, `App Lockup` ("S" tile + "SYNAPSE" wordmark) left and `Float Button` Neutral/L with `user--avatar` right. On a pushed screen, `Float Button` Neutral/L with `arrow--left` left, and an optional action right (`edit`, `overflow-menu--horizontal`). On a form or sheet-like screen, `close` left, a centered title in the subtitle role, and a primary `checkmark` right.
- **Heading block:** an overline in mono caps with `//` separators at y=116, then the large title (display/compact 48) at y=136, with an optional small count beside it (folio).
- **Bottom row (y=760, 48 px):** `Float Button` Neutral/L `search` left; `Tab Bar` with four icon-only `Dock Tab`s (`dashboard`, `skill-level`, `book`, `flow` = Overview, Skills, Knowledge, Harnesses); `Float Button` Primary/L `add` right. Only tab roots show this row.
- **Status strip:** `Accessory` at y=704, 358×48, above the bottom row.
- **Scroll edge:** a 204 px tall group at the bottom: a `surface/ground` rectangle under a linear-gradient mask (clear at the top, solid from 40% down). No blur.

Shared desktop chrome:

- **Sidebar (x=48, width 204, no fill of its own, no divider):** `App Lockup` at y=16. Workspace switcher at y=76: overline "Workspace // 01 of 03", the workspace name in the title role, and a `Float Button` Neutral/M `chevron--down`. `Button` Primary/M "New skill" with `add`, full width, at y=160. Group "Workspace" with six `Nav Item`s, each with an icon and a mono count on the right: Overview, Skills 145, Knowledge 1204, Harnesses 009, Checks 218, Personas 003. Group "Agents // 02 of 03 live" with three `Nav Item`s: Claude Code "Live", Codex "Live" (`bot` icon), Cursor "Off" (`warning--alt` icon). `Nav Item` "Settings" (`settings`) pinned at y=952.
- **Content header (x=276 to 1392):** a breadcrumb overline left at y=28 (for example "Checks // Failing"), a status overline right (for example "212 of 218 pass"), and a hairline at y=63. There is no top bar, no search field and no back button.
- **List + detail:** list column x=276, width 432; a vertical hairline at x=720; detail column x=744, width 648. The selected `List Row` uses `State=Selected` (primary/soft fill plus a 2 px primary left edge).

### Mobile 01 Overview (`42:45`) and Desktop 01 Overview (`43:735`)

- **Purpose:** the workspace's health at a glance, and what needs the person.
- **Phone layout:** overline "Personal // workspace health"; hero number "94" (number/hero 168, `primary/display`) with "/100" in mono; lead line "212 of 218 checks pass."; caption "6 need attention. 2 changes wait for your review."; `Section Header` "Failing checks" with count "03 of 06"; three `List Row`s (Inline, Plain): "K-14 · Note links to a missing file · knowledge/legion · SINCE 13:40", "S-03 · Skill has no trigger words · skills/ux-copy · FAILING", "H-07 · Harness points at a renamed folder · harness/visual-qa · FAILING". Status strip: `Accessory` Tone=Needs you, "Awaiting your review // 02", "Harness changes from agents", with a `Button` On needs-you/S "Review".
- **Desktop layout:** the same hero at x=276 with "/100" in code/display 36. Beside it at x=600: "212 of 218 checks pass.", a 44-segment bar (8×4 px segments, 42 in `primary/fill`, 2 in `line/rule`), and the caption. A row of four `Metric`s (175 px each, a 2 px top rule): Skills 145 "+3 this week", Knowledge 1,204 "+12 today", Harnesses 9 "2 proposed", Personas 3 "11 accounts". A `Needs You` block (774×160, yellow): "Awaiting your review // 02 harness changes", "Claude Code and Codex proposed changes to visual-qa and the UI harness.", `Button` On needs-you/M "Review H-09" and `Button` On needs-you text/M "See both". Then "Failing checks 03 of 06" with the same three rows. Right column (x=1074, width 318): `Section Header` "Activity // today 04" and four plain rows: "14:02 Imported 12 notes from Obsidian", "13:40 Check K-14 started failing", "11:15 Skill ux-copy updated", "09:02 Codex connected". Header right: "Checked // 15:37 // no agent needed".
- **Interactions implied:** a failing-check row opens Check detail. "Review" opens the harness change review. "See both" opens the Harnesses list (or the review list). A `Metric` likely opens its section (not drawn as a link).
- **States:** empty (Mobile 15, Desktop 10), loading (States 04), switch sheet (Mobile 14).

### Mobile 02 and Desktop 02 Harness change — Review (`42:232`, `43:1066`)

- **Purpose:** read an agent's proposed harness change and approve it or send it back.
- **Phone:** pushed screen with back. Overline "H-09 // proposed by Claude Code // 3 files"; title "Visual QA: add a baseline drift check" (title role, two lines). `Field Row` Stacked ×3: Harness "visual-qa"; Adds "1 check // drift > 2 px fails"; Runs on "Every Figma page save". `Section Header` "Files 03". `List Row`s: "harness/visual-qa/drift.ts · +84 −0 · NEW", "harness/visual-qa/config.ts · +6 −1 · CHANGED", "checks/H-09.md · +22 −0 · NEW". Bottom: `Float Button` Neutral/L `close` left, `Float Button` Primary/L `checkmark` right. No tab bar.
- **Desktop:** sidebar has Harnesses active. Breadcrumb "Harnesses // H-09 // review"; right "Proposed 2 h ago". List column: overline "Proposed // 02", title "Review", two rows: "H-09 · Visual QA: baseline drift check · Claude Code // 3 files · REVIEW" (selected), "H-04 · UI: flag glass and gradients · Codex // 1 file · REVIEW". Detail: the same overline and title; `Field Row` Default ×3: Adds "1 check // drift over 2 px fails", Runs on "Every Figma page save", Why "K-14-style renames broke 3 screenshots last week". A diff block (bordered, mono): a file line "// harness/visual-qa/config.ts", one removed line on `critical/soft`, two added lines on `primary/soft`. Buttons: `Button` Secondary/M "Request changes" (`chat`) and `Button` Primary/M "Approve H-09" (`checkmark`).
- **Interactions implied:** approve applies the change; request changes sends it back to the agent (a comment step is implied by the `chat` icon but not drawn). On phone, a file row opens its diff (not drawn). The phone's two bottom buttons carry icons only, so the close button's meaning (dismiss, or reject) is not stated.
- **Note:** phone and desktop show different fields (phone has "Harness" and the file list; desktop has "Why" and an inline diff). Treat the union as the content.

### Mobile 03 Checks — Failing (`42:392`); Desktop 03 Checks — Failing + detail (`43:1292`)

- **Purpose:** every check, filtered by state.
- **Phone:** pushed screen with back, no tab bar. Overline "Checks // 212 of 218 pass"; title "Checks" with count "218". `Filter Chip`s: "Failing 06" (active), "Passing 212", "Ignored 04". Six `List Row`s, each with a short mono ID on the left, a title, a mono path under it and a mono caps status on the right: K-14 "Note links to a missing file" knowledge/legion SINCE 13:40; S-03 "Skill has no trigger words" skills/ux-copy FAILING; H-07 "Harness points at a renamed folder" harness/visual-qa FAILING; S-11 "Two skills claim one trigger" skills/figma, skills/figma-use FAILING; P-02 "Persona Work has no device" personas/work FAILING; K-22 "Note older than 180 days" knowledge/homeassistant STALE. The list runs under the bottom edge (the frame shows the scrolling case).
- **Desktop:** Checks active in the sidebar. Breadcrumb "Checks // Failing"; right "212 of 218 pass". List column with the same chips and six rows, K-14 selected. Detail: overline "K-14 // knowledge // since 13:40"; title "A knowledge note links to a missing file"; `Field Row`s: Note "knowledge/legion/factions.md" with action "Open"; Link "../art/palette-v2.md"; What changed "Renamed to palette.md at 13:38". Overline "Suggested fix" and a body paragraph: "Point the link at art/palette.md. An agent can make the change and open it for your review." Buttons: `Button` Primary/M "Fix with Claude Code" (`bot`) and `Button` Secondary/M "Ignore" (`view--off`).
- **Interactions implied:** a chip filters; a row opens the detail (pane on desktop, push on phone); swipe actions as in States 01.

### Mobile 04 Check — Detail (`42:657`)

- **Purpose:** one check's facts and its fix, on phone.
- **Layout:** back. Overline "K-14 // knowledge // since 13:40"; title (two lines). `Field Row` Stacked ×3 as on desktop ("Open" action on the Note row). "Suggested fix" block. Bottom: `Float Button` Neutral/L `view--off` (ignore) left and `Float Button` Primary/L `bot` (hand to agent) right.
- **Interactions implied:** "Open" goes to the note; the bot button hands the fix to an agent; the eye-off button ignores the check. Both are icon-only, so each needs an accessible name and a tooltip or long-press label.

### Mobile 05 Skills — List (`42:693`); Desktop 04 Skills — List + detail (`43:1679`)

- **Purpose:** browse skills by tier and see which have problems.
- **Phone:** tab root (Skills tab active). Overline "Skills // 145 // +3 this week"; title "Skills" count "145". Chips: "All 145" (active), "Hubs 12", "Spokes 98", "Failing 02". Rows (title + mono meta + optional right label): ux-copy "spoke // lead-ui-designer // 14 uses" NO TRIGGERS; design-foundations "foundation // 31 uses this week"; figma "hub // 22 uses this week" CLASH; close-out "cross-cutting // after every output"; self-improve "cross-cutting // 3 mints this week". The first row's meta is cut with an ellipsis on phone.
- **Desktop:** breadcrumb "Skills // ux-copy"; right "145 skills // +3 this week". List as above with ux-copy selected. Detail: overline "Skill // spoke // edited WED"; title "ux-copy"; `Field Row`s: Hub "lead-ui-designer"; Triggers "None" with action "Add"; Used "14 times this week"; Check "S-03 // failing". `Section Header` "Load chain 04" and four `List Row`s (Meta style=Label, 88 px, with a mono index): 01 design-foundations FOUNDATION; 02 found-type SPOKE; 03 lead-ui-designer HUB; 04 ux-copy THIS SKILL.
- **Interactions implied:** a load-chain row opens that skill; "Add" opens trigger editing; the Check row opens the check.

### Mobile 06 Skill — Detail (`42:961`)

- Same content as the desktop detail, as a pushed screen: back left, `edit` float button right. `Field Row` Stacked ×4, "Load chain 04", four rows.
- **Interaction implied:** `edit` opens the skill's form (the New skill form, filled in; not drawn).

### Mobile 07 Skill — New (`42:1159`); Desktop 05 Skill — New (`43:2186`)

- **Purpose:** create a skill.
- **Phone:** full screen. Top row: `close` left, centered title "New skill", primary `checkmark` right. `Text Field` "Name" = "release-notes". Label "Tier" with chips Foundation, Hub, Spoke (active), Cross. `Text Field` "Hub" = "engineering". `Text Field` "Triggers" (focused, primary border) = "release notes, changelog, what shipped", helper "Words that load this skill. Two skills can't share one."
- **Desktop:** a 640×516 dialog on `surface/raised` with a 1 px border, square corners, no shadow, over a 60% scrim. Header: overline "New skill // personal", title "release-notes" (it mirrors the name field), `Float Button` Neutral/M `close`. Same fields; the fourth chip reads "Cross-cutting". Footer: `Button` Secondary/M "Cancel", `Button` Primary/M "Create skill" (`checkmark`).
- **Interactions implied:** the sidebar's "New skill" button and the phone's `+` open it. The helper text implies validation that a trigger is not already taken (error state not drawn).

### Mobile 08 Knowledge — List (`42:1198`); Desktop 06 Knowledge — List + note (`43:2334`)

- **Purpose:** notes, with the ones that need a fix first.
- **Phone:** tab root (Knowledge tab active). Overline "Knowledge // 1,204 notes // +12 today"; title "Knowledge". `Section Header` "Needs a fix 02": legion/factions.md "edited 13:38 // 1 broken link" K-14; homeassistant/zigbee.md "edited MAY 02 // 194 days" K-22. `Section Header` "Recent 12": unicron/type-roles.md "edited 14:02 // imported from Obsidian"; workspace/routing-map.md "edited 11:15"; design/apca-thresholds.md "edited 09:40".
- **Desktop:** breadcrumb "Knowledge // unicron // type-roles.md"; right "1,204 notes // +12 today". List as above with type-roles.md selected. Detail: overline "Knowledge // unicron // edited 14:02"; title "Type roles" (display/compact); two body paragraphs in the response role; `Section Header` "Links 03"; rows: unicron/color-roles.md "linked from 4 notes"; design/apca-thresholds.md "linked from 9 notes"; skills/found-type "skill // spoke".
- **Interactions implied:** a row opens the note; a link row opens that note or skill. There is no folder tree, no filter and no editor drawn.

### Mobile 09 Knowledge — Note (`42:1463`)

- The desktop detail as a pushed screen: back left, `overflow-menu--horizontal` right (menu contents not drawn). Read-only body, "Links 03", three rows.

### Mobile 10 Harnesses — List (`42:1607`); Desktop 07 Harnesses — List + detail (`43:2782`)

- **Purpose:** harnesses, with agent proposals first.
- **Phone:** tab root (Harnesses tab active). Overline "Harnesses // 09 // 02 proposed"; title "Harnesses" count "009". `Section Header` "Proposed by agents 02": H-09 "Visual QA: baseline drift check" "Claude Code // 3 files // 2 h ago" REVIEW; H-04 "UI: flag glass and gradients" "Codex // 1 file // yesterday" REVIEW. `Section Header` "Active 07": visual-qa "41 checks // Claude Code, Codex" ON; a11y-visual "18 checks // APCA 0.0.98G" ON. Status strip: the same needs-you `Accessory` as Overview.
- **Desktop:** breadcrumb "Harnesses // visual-qa"; right "9 harnesses // 2 proposed". List: "Proposed 02" (two rows), "Active 07" (visual-qa selected, a11y-visual, close-out "12 checks // every output" ON). Detail: overline "Harness // active since SEP 14"; title "visual-qa"; `Field Row`s: Checks "41 // 1 failing (H-07)"; Agents "Claude Code, Codex"; Runs on "Figma save, pull request". `Section Header` "Rules"; `Toggle Row`s: "Baseline grid — Text sits on the 4 px baseline." (on); "Neighbor spacing — Flags crowding under 8 px between groups." (on); "No glass — Blocks blur and gradient fills." (off).
- **Interactions implied:** a proposed row opens Review; an active row opens the harness; a toggle turns a rule on or off.

### Mobile 11 Harness — Detail (`42:1840`)

- The desktop detail as a pushed screen: back left, `overflow-menu--horizontal` right. Checks reads "41 // 1 failing". Three `Toggle Row`s.

### Mobile 12 Personas (`42:1888`); Desktop 08 Personas (`43:3137`)

- **Purpose:** the personas and which accounts and devices each has.
- **Phone:** pushed screen with back (no tab bar). Overline "Personas // 03 // 11 accounts"; title "Personas". Rows with a letter on the left: A Personal "06 accounts // this phone, MacBook" ACTIVE; B Work "04 accounts // own device" P-02; C Studio "02 accounts // shared". No persona detail is drawn for phone.
- **Desktop:** Personas active. Breadcrumb "Personas // Work"; right "3 personas // 11 accounts". List with Work selected. Detail: overline "Persona // B"; title "Work"; `Banner` Tone=Critical "P-02 // no device — Work says it runs on its own device, but no device is linked. Agents can't reach its 4 accounts."; `Field Row`s: Accounts "04" action "Show"; Device "None linked" action "Link a device"; Agents "Claude Code".
- **Interactions implied:** "Show" lists accounts; "Link a device" starts device linking (neither drawn).

### Mobile 13 and Desktop 09 Agents — Disconnected (`42:2021`, `43:3393`)

- **Purpose:** which agents are connected, and the error case.
- **Phone:** pushed screen with back. Overline "Agents // 02 of 03 live"; title "Agents". `Banner` Tone=Critical with `warning--alt`: "Cursor disconnected — Lost the connection at 02:40. Its 2 skills fall back to Claude Code until it returns." and `Button` Secondary/S "Reconnect". Rows (Meta style=Label): Claude Code "64 skills // last call 14:05" LIVE (Tone=Live, teal label); Codex "38 skills // last call 13:12" LIVE; Cursor "2 skills // since 02:40" OFF (neutral).
- **Desktop:** the sidebar's Cursor item is active. Breadcrumb "Agents // Cursor"; right "02 of 03 live". List of three, Cursor selected. Detail: overline "Agent // off since 02:40"; title "Cursor"; the same banner with "Reconnect"; `Field Row`s: Skills "2 // falling back"; Last call "02:38 // ux-copy"; Connection "MCP over localhost:7712".
- **This is the page's error state.**

### Mobile 14 Workspaces — Switch sheet (`42:2168`)

- **Purpose:** change workspace or add one.
- **Layout:** the Overview behind a scrim (50% graphite, 64% stone). A bottom sheet (390×292, `surface/raised`, square corners, a grab handle): `Sheet Header` overline "Workspaces // 03", title "Switch workspace", close button. Four `Nav Item`s: Personal "94" (active, `user--avatar`); Work "81" (`document`); Studio "—" (`user--multiple`); "Import a folder" (`add`).
- **Interactions implied:** tapping a workspace switches and closes; "Import a folder" starts an import. What opens the sheet on phone is not drawn (the decision record says the top switcher is swiped sideways; the overline "Personal // workspace health" is the likely tap target).

### Mobile 15 and Desktop 10 Workspace — Empty (`42:2384`, `43:3647`)

- **Purpose:** a workspace with nothing indexed.
- **Phone:** tab root. Overline "Studio // new workspace"; title "Studio". `Empty State`: overline "Health // not checked yet", heading "Nothing to check yet.", body "Point Synapse at a folder or a git repo. It reads the harness, finds the skills, and builds your checks.", `Button` Secondary/M "Import a folder".
- **Desktop:** switcher shows "Studio". Breadcrumb "Studio // Overview"; right "Not checked yet". The same `Empty State` (680×240) with overline "Studio // new workspace".
- **Drawing slip to ignore:** the desktop sidebar still shows the Personal workspace's counts (145, 1204, …) and "01 of 03". An empty workspace should show no counts.

### Desktop 11 Search (`43:3753`)

- **Purpose:** search across the workspace.
- **Layout:** no nav item active. Breadcrumb "Search"; right "05 results". `Text Field` (focused) labelled "Search skills, knowledge, harnesses" with the query "palette". Chips: "All 05" (active), "Knowledge 03", "Checks 01", "Skills 01". Grouped results (width 774): `Section Header` "Knowledge 03": art/palette.md "edited 13:38 // renamed from palette-v2.md"; legion/factions.md "links to palette-v2.md" K-14; unicron/color-roles.md "edited NOV 10". "Checks 01": K-14 row. "Skills 01": uid-color-for-ui "spoke // lead-ui-designer".
- **Interactions implied:** typing filters live; a chip narrows to one kind; a row opens the item.
- **Not drawn:** a phone search screen (only the search button exists), and what opens Search on desktop (the sidebar has no search control).

### Mobile 16 and Desktop 12 Settings (`42:2440`, `43:4083`)

- **Purpose:** the workspace's settings.
- **Phone:** pushed screen: back left, centered title "Settings". `Section Header` "Checks": `Field Row` "Run checks — Every save + nightly 03:00" action "Change"; `Toggle Row` "Agents may propose fixes — Proposals wait for your review." (on). "Sources": `Field Row` "Obsidian vault — ~/Projects/workspace" "Change"; `Field Row` "Git — snds/workspace // main" "Change". "Notifications": `Toggle Row` "Failing checks — Push when a check starts failing." (on).
- **Desktop:** Settings active in the sidebar. Breadcrumb "Settings"; right "Synapse 0.9". Overline "Settings // Personal"; title "Settings". Two columns (534 px each): left "Checks" and "Notifications"; right "Sources".
- **Note:** the design shows 5 settings. The app has 16 settings sections today (see Code today).

### States 01 Swipe actions (`51:10908`)

- **What is drawn:** the Checks list in its scrolled form (a small centered title "Checks", the lockup collapsed to its "S" tile, a hairline under the top row). Row 1 is dragged left 160 px and shows two 80 px `Swipe Action`s: "Ignore" (Tone=Neutral, `view--off`) and, outermost, "Agent" (Tone=Primary, `bot`). Row 2 is dragged right 80 px and shows one leading `Swipe Action` "Open" (Tone=Primary, `document`).
- **Rule from the decision record:** a full left swipe runs the outermost action (hand to agent). Right swipe opens.

### States 02 Scrolled — dock minimized (`51:11134`)

- **What is drawn:** the same scrolled top row. In the bottom row the `Tab Bar` shrinks to one 48 px `Dock Tab` (the active one, `dashboard`), and an `Accessory` Tone=Live (190×48, a teal square marker) takes the freed space: "Checks // 06 failing" / "2 changes to review" (cut with an ellipsis). Search and create stay.
- **Note:** the active tab is `dashboard` while the title is "Checks". So Checks belongs to the Overview tab on phone.

### States 03 Quick create (`51:11352`)

- **What is drawn:** a 32% scrim (64% in stone) over the Checks list. The create button becomes a primary `close`. A 240×196 menu on `surface/raised` with a 1 px border sits above it: overline "Create // long press"; `Nav Item`s "New skill" (`skill-level`), "New check" (`checkmark--outline`), "New persona" (`user--avatar`), "Import a folder" (`folder`).

### States 04 Loading (`51:11592`)

- **What is drawn:** the heading is real ("Checks // 06 failing", "Checks"). Five skeleton rows: two 12 px bars each (`surface/raised`) with row hairlines. Status strip: `Accessory` Tone=Live "Checking // Personal" / "218 checks // 41 done".

## Navigation model and flows

### Sections

| Section | Phone | Desktop | Create | Detail |
|---|---|---|---|---|
| Overview | tab 1 (`dashboard`) | sidebar | — | — |
| Skills | tab 2 (`skill-level`) | sidebar, count | New skill | pane / push |
| Knowledge | tab 3 (`book`) | sidebar, count | — | pane / push |
| Harnesses | tab 4 (`flow`) | sidebar, count | — | pane / push; Review for proposals |
| Checks | pushed from Overview (no tab) | sidebar, count | "New check" in quick create only | pane / push |
| Personas | pushed (entry not drawn; likely the profile button) | sidebar, count | "New persona" in quick create only | pane; none on phone |
| Agents | pushed (entry not drawn) | sidebar group, one item per agent | — | pane; list only on phone |
| Settings | pushed (entry not drawn; likely the profile button) | sidebar foot | — | — |
| Search | bottom-left button (screen not drawn) | page with no entry drawn | — | — |

### Controls

- **Create:** phone `+` (tap: the section's main create, New skill is the only form drawn; long-press or swipe up: quick create with New skill, New check, New persona, Import a folder). Desktop: the sidebar's "New skill" button. New check and New persona forms are not drawn anywhere.
- **Search:** phone bottom-left button; swipe up on it for app-wide search (decision record). Desktop page `43:3753`.
- **Workspace switcher:** desktop dropdown beside the workspace name (menu not drawn; use the sheet's content). Phone bottom sheet `42:2168`.
- **Profile / settings:** the phone's top-right `user--avatar` button. Its target is not drawn. Proposed: it opens a sheet with Personas, Agents and Settings, since those three have no other phone entry.
- **Status strip uses:** needs-you "Awaiting your review // 02" with a Review button (Overview, Harnesses); live "Checking // Personal — 218 checks // 41 done" (a run in progress); scrolled live summary "Checks // 06 failing — 2 changes to review". Swipe up opens its sheet (not drawn). A needs-you strip cannot be swiped away.
- **Row swipes:** left reveals Ignore then Agent; a full left swipe hands the row to an agent. Right reveals Open. Drawn on check rows only.
- **Scrolled:** large title collapses to a small centered title; wordmark hides, the "S" tile stays; tab bar shrinks to the active tab; the status strip moves into the bottom row.

### Flows

1. **Daily check:** Overview → tap a failing check → Check detail → "Fix with Claude Code" (phone: bot button) → the fix arrives later as a proposal → needs-you strip → Review → Approve.
2. **Review a harness change:** needs-you strip or `Needs You` block "Review H-09" → Review (desktop: list of proposals + detail; phone: one proposal) → Approve, or Request changes. "See both" → Harnesses with the Proposed group.
3. **Triage checks:** Overview → Checks → chip (Failing, Passing, Ignored) → swipe left: Ignore, or full swipe: hand to agent; swipe right: Open.
4. **Skills:** Skills → chip → skill detail → a load-chain row → another skill. Detail → "Add" triggers, or `edit`. `+` → New skill → check mark saves.
5. **Knowledge:** Knowledge → note → a link row → another note or a skill. A "Needs a fix" row's ID (K-14) ties it to its check.
6. **Harnesses:** Harnesses → active harness → toggle rules. Proposed row → Review.
7. **Personas (desktop):** Personas → persona → "Link a device" / "Show" accounts.
8. **Agents:** sidebar agent item (desktop) → agent detail → "Reconnect" when off.
9. **Switch workspace:** switcher → pick; an empty workspace lands on the Empty state → "Import a folder".
10. **Search:** search → type → chip → open a result.

## Code today

### Rules and conventions (from the repo and the baton)

- **Profile:** `personal-solo`. Direct commits to `main` are fine; commits use the personal `snds` identity. No employer names, org names or tokens anywhere in the repo.
- **Name:** the app's name lives only in `brand/brand.json` (D37). Code reads it (`import brand from "@brand/brand.json"`); identifiers use the `sy` prefix. Any new place the name appears must be added through `python3 scripts/name-ledger.py` (CI runs it). The Figma lockup's "SYNAPSE" wordmark and "S" tile must come from the brand file, not a string in a component.
- **Decisions:** `docs/plan/decisions.md` is one table, newest at the bottom, columns ID · Date · Decision · Why · Rejected. Each row has an anchor `<a name="d###"></a>`, linked as `decisions.md#d107`. The latest is **D215**; the next free ID is D216. A decision changes only through a new row that names the one it replaces. Proposed rows start with "**Proposed <date>, for Sean's review**" and approved ones with "**Approved by Sean <date> ("his words")**". Code comments cite IDs (D84, D107, D193 …) and feedback anchors (`f-top-bar`).
- **Plans:** `docs/plan/NN-name.md`, numbered 00–16 (two files share 13). The app's plan is `docs/plan/03-app-experience.md` (places, screens, links, key journeys, design and accessibility). Stage trackers are `docs/stage-N/STAGE-N.md`. A redesign of this size needs a new plan file (17) and decision rows (see Build plan, slice 0).
- **Decisions this redesign would replace** (each needs a new row): D84 (Fontface's layout: places, main view, inspector, 52 px top row), D89/D90 (on Unicron, Inter, Material Symbols), the F1 review ("what you select opens in a sheet, not a standing column") and D150 (Settings' 16 sections by what a person looks for).
- **Baton, do not touch:** the local snapshots, scorecards and scan folders in `~/Projects/synapse-sandbox/` (none are in this container). Nothing in `app/` is marked in-flight. Open items that touch UI: plan 16 step 6b (replay sessions in the app) and plan 14 A3–A5 wait on Stage 4/5.
- **Floorplan:** `floorplan/` is not in this checkout (it is local to the Mac that built it), so the code was read directly.
- **Docs to update with UI work:** `app/README.md` (it still says `@unicron/ui` 0.8.1 and tokens 0.7.0; the package is on 0.22.0 / 0.14.0), `docs/plan/03-app-experience.md`, the decision log, and the workspace's `07-projects/26-synapse/checklist.md` for feedback items.

### UI packages

| Path | What | Touched by the redesign |
|---|---|---|
| `app/` | The only UI. React 19, TypeScript 5.8, Vite 6, Tailwind v4 (`@tailwindcss/vite`), `@unicron/ui`. | Yes, all of it |
| `app/src-tauri/` | Tauri 2 shell, crate `sy-app`. Desktop only: macOS and Windows (D4). No `gen/` folder, so no iOS or Android target. Window 1320×860, **min 960×600**. | The method allowlist; window minimum if narrow layouts are wanted in the app |
| `crates/` | Engine, `sy` CLI, tray service. No UI. | Only if new service methods are added |
| `site/`, `spikes/` | A site stub and technical spikes. | No |

There is no web deployment, no PWA manifest, no browser extension and no mobile build. `npm run dev` serves the same UI in a plain browser on sample data (port 1430), marked "Sample".

### Framework, routing, state, styling

- **Router:** TanStack Router with hash history, `app/src/router.tsx`. Selection and filters live in the address (`#/health?issue=…`), so a reload or a link lands on the same view (D107). Deep links use the `sy-app://` scheme.
- **Data:** TanStack Query. `app/src/lib/engine.ts` exports `api<T>(method, params)`, the one door to the backend. In the app it calls the Tauri command `api`; in a browser it answers from `app/src/mock/data.ts` (`sampleApi`). The service pushes change events and `followEngine` invalidates queries. Types in `app/src/generated/` are exported from Rust and checked by CI.
- **Preferences:** `usePref` in `app/src/components/settings/store.ts` (theme, collapsed rail, cost limits).
- **Styling:** Tailwind utility classes on Unicron components. `app/src/index.css` imports `@unicron/ui/styles`, then `app/src/app-extension.css`.

### Unicron today

- **Versions:** `@unicron/ui` 0.22.0 and `@unicron/tokens` 0.14.0, pinned to GitHub Release tarballs in three places in `app/package.json` (two dependencies and one `overrides` entry), plus `package-lock.json`.
- **Where it is consumed:** `src/index.css` (`@import "@unicron/ui/styles"`: Tailwind, tokens, Inter, Material Symbols); `src/lib/updates.ts` (`@unicron/ui/update-status`); and component imports in about 50 files. Most used: `Icon` (36 files), `cn` (28), `Button` (27), `Spinner` (19), `Badge` (18), `Input` (15), `NativeSelect` (14), `Empty*` (14), `Dialog*` (11), `IconButton` (10), `ToggleGroup` (8), `Tooltip` (6), `Switch` (6), `Sheet*` (6), `Field*` (6), `Item*` (5), `DropdownMenu*` (5), `Tabs` (3), `Command*` (1), `Toaster`, `UpdateStatusRow`, `AutoCheckSwitch`, `AdaptiveSheetContent`.
- **Not used:** `AppFrame`, `AppFrameNav`, `AppFramePivot`, `AppFrameSidebar`, `AppFrameDetail`, `useViewport`, `FoldPanes` (Unicron's shell for phones and foldables, added in ui 0.18–0.21). The app has its own shell.
- **App-extension tokens (`src/app-extension.css`):** status roles `--danger-*`, `--warning-*`, `--caution-*`, `--info-*`, `--success-*`, `--neutral-*`, `--brand-*` (surface and text each), five `--persona-*` marks, the title-bar inset, the detail-sheet width rule under 1100 px, and the arrival ring. They are built from Unicron's hue angles (`--g-hue-*`) and exposed through an `@theme inline` block.
- **Theme switching:** `useAppTheme` in `src/components/Shell.tsx` toggles the `dark` class on `<html>` from the `appearance.theme` preference (light, dark, system), mirrors it to `localStorage` for first paint, calls `syncWindowTheme` for the window buttons, and passes it to the toaster. There is no app theme: Synapse runs on Unicron's default palette with a purple brand accent.
- **Icons and type:** Material Symbols Rounded (a 5.4 MB font; names like `monitor_heart`) and Inter. The design uses Carbon and Geist / Geist Mono.

### What the jump from ui 0.22.0 / tokens 0.14.0 to ui 0.24.0 / tokens 0.16.0 requires, on its own

Read from `packages/ui/CHANGELOG.md` and `packages/tokens/CHANGELOG.md` in `/home/user/unicron`. Every change in 0.23 and 0.24 is an addition; no export was removed.

1. **Change the three URLs** in `app/package.json` (both dependencies and the `overrides` entry for tokens) and refresh `package-lock.json`. Unicron's support window is "the current and previous minor" (`docs/05-consuming.md`), so 0.22 is already outside it.
2. **Fix a real token-name collision.** Tokens 0.15 adds the status roles `success`, `attention` and `running`, each with `-foreground` and `-surface`. `app-extension.css` already defines `--success-surface` (and `--color-success-surface` in its `@theme` block), and it loads after Unicron, so the app's value would override Unicron's for Unicron's own components (the new `Progress`, `StatusOrb`). Rename or drop the app's `success-*` pair, and decide whether `warning`/`info` map onto `attention`/`running`.
3. **Audit the `Spinner` uses** (71 lines in 19 files). `Spinner` now takes a `label` and is announced to screen readers; before it was `aria-hidden`. Places that hide it by hand (for example `IndexRefresh` in `TopBar.tsx` passes `role="presentation" aria-label="" aria-hidden`) should keep doing so; places that sit beside their own "Reading…" text may now be read twice. Re-run `npm run a11y`.
4. **Motion:** `animate-spin` and `animate-pulse` now run on motion roles, and Unicron ships a system-wide reduced-motion layer. The app's own `motion-reduce:` classes and the `prefers-reduced-motion` block for `[data-arrived]` become redundant but do no harm. Check `Skeleton` and the spinners by eye.
5. **Nothing else is required.** Optional, and worth doing in the same pass because each removes local code:
   - `Progress` (0.23) replaces `src/components/Progress.tsx`, whose comment says "the design system has no progress component yet". Its `variant="segmented"` is close to the Overview's 44-segment bar.
   - The `indicator` prop on `Button`, `IconButton`, `Item` (0.23–0.24) replaces `CountBadge` and `UpdateBadge` placement in `src/components/Rail.tsx`.
   - `AgentPrompt` with `expiresAt` + `safeAnswer` (0.23–0.24) matches `WaitingCall` in `src/components/Approvals.tsx` ("No answer in 2 minutes is a no").
   - `StatusOrb` (idle, working, needs-you, done, failed, offline, queued, paused, stopped) fits `RunBadge` in `src/components/Status.tsx` and the agents' Live/Off state.
   - `RunTrace` and `Collapsible` fit the agent-fix run details.
6. **Ratchet:** if a look-alike goes away (the local `Progress` is a likely one of the 3), lower `.dsa/baseline.json`; the ratchet only fails when a count grows.

This jump does **not** bring the 2026-11 direction. That needs a later Unicron release (see Unicron needs).

### Routes and components today

| Address | Component file | What it is |
|---|---|---|
| `/` | `src/components/HomeView.tsx` | Home: next steps, last session, projects, Health card, recent runs |
| `/health` (`issue`, `severity`, `tab`, `fix`, `run`, `remedy`, `from`) | `HealthView.tsx`, `HealthRow.tsx`, `Remedies.tsx`, `Inspector.tsx` | Issues grouped by remedy, fixes, tools, scores |
| `/harnesses` (`harness`, `run`, `tab`) | `HarnessesView.tsx` | Harnesses, runs, checks, gates, proposals |
| `/history` (`override`) | `HistoryView.tsx` | Gate overrides and receipts |
| `/library` (`file`, `item`) | `LibraryView.tsx`, `Editor.tsx` (lazy, CodeMirror) | File tree, editor, inspector |
| `/graph` (`node`, `view`, `flat`, `height`) | `GraphView.tsx`, `Graph3D.tsx` (lazy, three.js) | 3D and list graph |
| `/projects` (`project`, `resume`, `item`) | `ProjectsView.tsx` (1,571 lines) | Batons, timeline, work, asks |
| `/skills` (`skill`) | `SkillsView.tsx` | Domains & skills tree, skill sheet |
| `/skill` (`path`) | `SkillPage.tsx` (lazy) | A skill's document beside its contract |
| `/settings` (`section`, `app`, `tab`) | `SettingsView.tsx`, `settings/*.tsx`, `AgentAppsView.tsx`, `AccessDetails.tsx`, `SetupSection.tsx` | 16 sections in 4 groups: You, Workspace, Connections, This device |
| `/import`, `/merge`, `/create` | `ImportView.tsx`, `MergeView.tsx`, `CreateView.tsx` | Import as new, import into this, create a workspace |
| `/apps` | redirect to `/settings?section=apps` | |
| `/$place` | `PlaceView.tsx` | Places not built yet |

Overlays owned by the shell: `CommandPalette.tsx` (⌘K), `Approvals.tsx` ("ask first" sheet, D199), `DetailSheet.tsx` (the detail panel every list uses), `InPlace.tsx` (open a sheet where you are), `Hovercard.tsx` (cut-off text), `QuitGuard.tsx`, `PrefsSourcePrompt`.

### Navigation shell today

- **Desktop:** `Shell.tsx` renders `TopBar.tsx` (52 px: brand mark and name, workspace switcher, search button with ⌘K, refresh) over a two-column grid: `Rail.tsx` (232 px, or 48 px collapsed to icons with ⌘\) and the routed `Page`. `Page.tsx` gives each place a 48 px `PageHeader` with a back button and a title. A selection opens a `DetailSheet` that slides over the page (`f-panel-overlay`).
- **macOS:** the window has no separate title bar; `TitleBar.tsx` makes the top row the drag region, and the brand starts after the traffic lights (`pl-21`).
- **Narrow widths:** none designed. The window cannot go under 960 px. One media query (under 1100 px) makes the detail sheet full width. There is no tab bar, no bottom chrome and no touch gesture code.
- **Rail places:** Home, Library, Graph, Domains & skills, Health, Harnesses, Projects, History; Settings and the profile menu at the foot; an approvals entry; count badges as circles (`CountBadge`).

### Local components the new Unicron components would replace

| Local | File | Replaced by |
|---|---|---|
| `Rail`, `PlaceLink`, `itemClass`, `CountBadge` | `Rail.tsx` | Nav Item (with count), App Lockup |
| `TopBar` brand block | `TopBar.tsx` | App Lockup; sidebar switcher |
| `PageHeader`, `PaneBar` | `Page.tsx` | overline + title heading block (no component in the list: a gap) |
| `HealthRow`, `IssueRow`, `SkillRow`, project and file rows | `HealthRow.tsx`, `HealthView.tsx`, `SkillsView.tsx`, `HomeView.tsx`, `LibraryView.tsx` | List Row |
| `Fact`, `SheetSection` | `DetailSheet.tsx` | Field Row, Section Header |
| `Section` (three copies) | `HomeView.tsx`, `HarnessesView.tsx`, `ImportView.tsx`, `MergeView.tsx` | Section Header |
| `Notice` (two copies), the inline error block in Home | `HealthView.tsx`, `ImportView.tsx`, `HomeView.tsx` | Banner |
| `SeverityBadge`, `RunBadge`, `HealthLabel` | `Status.tsx` | List Row meta labels; Live tone |
| `Progress` | `Progress.tsx` | Unicron `Progress` (already in 0.23) |
| `Diff` | `Diff.tsx` | no component in the list: a gap |
| `Hovercard` | `Hovercard.tsx` | no component in the list: a gap (its comment says "this is the shape to upstream") |
| `Later` | `settings/Later.tsx` | keep (disabled-with-reason wrapper) |
| Settings `Controls` | `settings/Controls.tsx` | Field Row, Toggle Row |

### How UI-to-backend calls are allowed and tested

- **The rule (threat T2):** the window can call only service methods named in `const ALLOWED: [&str; 101]` in `app/src-tauri/src/lib.rs` (line 81). The Tauri command `api` refuses anything else with "the window may not call <method>".
- **The count is part of the type.** It is a fixed-size array, so adding a method without raising `101` (or two branches each adding methods and merging cleanly) breaks the build. This already happened: after a clean stack merge the count read 70 for 73 methods and `main` did not build (snds/synapse#28). The workspace session log's lesson: "after merging a stack, build main itself; a clean merge can still leave a fixed-size array count wrong."
- **The test:** `every_method_the_window_calls_is_on_the_list` in the same file scans every `.ts`/`.tsx` under `app/src` except `mock/` and `generated/` for `api("name")` or `api<T>("name")` and fails if a name is missing from `ALLOWED`. `methods_off_the_list_are_refused` checks the refusal. Both run with `cargo test -p sy-app`.
- **Sample-only data:** a screen whose backend does not exist yet must call `sampleOnly()` (in `engine.ts`), which throws inside the app, so the allowlist never names a method the service lacks.
- **What a new screen must do:** (1) add the service method in `crates/` first; (2) add its name to `ALLOWED` and raise the count; (3) add a sample answer in `src/mock/data.ts`, or the browser, the a11y run and any screenshot run break; (4) if it returns a new Rust type, run `cargo test --workspace export_bindings` and commit `app/src/generated/`; (5) run `cargo test -p sy-app`; (6) after merging parallel branches, build and test `main` itself.

### Tests and checks

- **Unit:** Node's built-in runner on `src/lib/*.test.ts` (`npm test`; 127 tests). Logic only: formats, links, cost, grammar, merge. No component tests.
- **Accessibility:** `npm run a11y` (`scripts/a11y.mjs`) drives the machine's Chrome headless over the DevTools protocol, with axe-core plus APCA rules, on a hard-coded `SCREENS` list (37 screen states) in light and dark. Gate: WCAG 2.2 A/AA, contrast by APCA Bronze. New routes must be added to `SCREENS`, and `THEMES` must learn the new theme names.
- **Browser / e2e / visual:** none. No Playwright, no screenshot comparison, no Storybook.
- **Rust:** `cargo fmt`, `cargo clippy -D warnings`, `cargo test` (the app crate on Linux; the rest on macOS and Windows nightly).
- **DSA ratchet:** `app/dsa.config.json` scans `src/**/*.tsx` against `@unicron/ui`. `.dsa/baseline.json` holds classNameOverrides 2, styleOverrides 0, spreadProps 0, lookAlikes 3. `npm run ds:ratchet` fails if any count grows. Passing `className` to a Unicron component, spreading props onto one, inline `style`, or building a look-alike all count. This is the main lint on UI code; there is no ESLint and no separate hard-coded-color lint in this repo.
- **Other CI gates that UI work can trip:** generated TypeScript types current; name ledger; schema checks.

## Screen-to-code map

| Figma screen | Today | Work |
|---|---|---|
| Overview (`42:45`, `43:735`) | `/` `HomeView.tsx` (`HealthCard`, `RecentRuns`) | Restructure. Hero score and pass counts have no data (gaps 1, 2). Next steps, last session and the projects list are not drawn (open question 1). |
| Harness change — Review (`42:232`, `43:1066`) | `HarnessesView.tsx` (`RunSheet`, `ProposalLink`), `ProjectsView.tsx` (`HarnessChanges`), `Inspector.tsx` (`ProposalDetails`), `Diff.tsx` | Restructure into a list + detail route. Proposals, apply and dismiss exist (`proposals`, `proposal`, `apply`, `commit`, `undo`, `dismiss`, `harness_decide`). "Request changes" has no call (gap 8). |
| Checks list + detail (`42:392`, `42:657`, `43:1292`) | `/health` `HealthView.tsx`, `IssueDetails` in `Inspector.tsx` | Rename Health to Checks and restructure: flat rows with chips in place of remedy groups and severities. "Fix with <agent>" exists (`agent_fix`, `agent_fix_estimate`, `issue_prompt`). Ignore, Passing and Ignored counts and short IDs do not (gaps 2, 3, 4). Health's Fixes, Tools and Scores tabs are not drawn. |
| Skills list + detail (`42:693`, `42:961`, `43:1679`) | `/skills` `SkillsView.tsx`, `/skill` `SkillPage.tsx` | Restructure: flat list with tier chips in place of the domain tree; detail pane in place of the sheet. Tier, hub, trigger count and load chain exist. Use counts and edited day do not (gap 5). |
| Skill — New (`42:1159`, `43:2186`) | none (`CreateView.tsx` has a `SkillEditor` inside workspace creation only) | New dialog (desktop) and full screen (phone). No create-skill call (gap 6). |
| Knowledge list + note (`42:1198`, `42:1463`, `43:2334`) | `/library` `LibraryView.tsx` (tree, CodeMirror editor, inspector with outline, links, checks) | Restructure, or add a read view beside the editor. Links and per-file checks exist (`backlinks`, `file`). "Recent" needs a modified time on `Entry` (gap 7). The editor and tree are not drawn (open question 1). |
| Harnesses list + detail (`42:1607`, `42:1840`, `43:2782`) | `/harnesses` `HarnessesView.tsx` (`HarnessSheet`) | Restructure to list + detail with Proposed and Active groups. Rule toggles need checking against criteria and gates (gap 9). |
| Personas (`42:1888`, `43:3137`) | `/settings?section=personas`, `settings/YouSections.tsx`, `AccessSection.tsx`, `AccessDetails.tsx` | Promote to a top-level place. Personas and identities exist (`access`, `access_identities`). "Link a device" belongs to Stage 4. |
| Agents (`42:2021`, `43:3393`) | `/settings?section=apps`, `AgentAppsView.tsx` | Promote to a place. "Detected on this computer" exists (`agent_apps`, `agent_entries`). Live/Off, last call, skills per agent and Reconnect do not (gap 10; Stage 5's agent bridge). |
| Workspaces — Switch sheet (`42:2168`) | `WorkspaceSwitcher` in `Rail.tsx` (a dropdown) | Restyle; sheet on phone. Per-workspace score is gap 1. |
| Workspace — Empty (`42:2384`, `43:3647`) | `Empty` uses per view; "No baton yet" in Home | New Overview empty state; "Import a folder" goes to `/import`. |
| Search (`43:3753`) | `CommandPalette.tsx` (projects, skills, files, commands) | New page, or restyle the palette. Grouped results by kind with chips are new; the data is already loaded client-side (`skills`, `files`, `overview`). Commands (theme, refresh, updates) have no place in the drawn search (open question 4). |
| Settings (`42:2440`, `43:4083`) | `/settings` with 16 sections | Restyle with Field Row and Toggle Row. The five drawn settings map onto Upkeep, Workspaces, Accounts & repos and Notifications. Keep the other sections (open question 5). Push notifications are gap 11. |
| States 01 Swipe | none | New gesture layer (phone widths only). |
| States 02 Scrolled | none | New shell behavior. |
| States 03 Quick create | none | New menu. New check and New persona have no form or call (gap 12). |
| States 04 Loading | "Reading the workspace…" text, `Skeleton` in two files | New skeleton rows; the live strip maps to the index refresh and agent-fix progress (`useFixProgress`). |
| Not drawn | `/projects`, `/graph`, `/history`, `/import`, `/merge`, `/create`, `/skill`, Health tabs, Approvals sheet, 11 settings sections | Open question 1. Until answered: keep them reachable and restyle with the new components. |

### Design features with no backend, and the smallest honest version

1. **Health score "94 /100" (and 94 / 81 per workspace).** The engine gives issues by severity and file coverage. `Score` and `import_scores` score an import or a created workspace, not the live one. *Smallest honest version:* show the real count as the hero ("6" open issues, or "212 of 218" once gap 2 is closed) and add the 0–100 score only when the engine defines one. Never compute a made-up score in the UI.
2. **"212 of 218 checks pass", "Passing 212".** `Overview` lists failures only. *Smallest:* add a total to the engine's report; until then show the Failing chip alone with its real count and hide the bar and the Passing chip.
3. **Short check IDs (K-14, S-03).** The engine names checks like `identity.unique` and the UI builds ids as `check:first-file`. *Smallest:* show the check's real name in the mono slot. Short IDs are a model decision (a new D row), not a UI one.
4. **Ignore a check; "Ignored 04".** No call. Upkeep (D193) and gate overrides are different things. *Smallest:* leave Ignore out of the swipe and the detail until the engine can record and undo it. A full swipe must stay reversible.
5. **Skill use counts ("14 uses", "31 uses this week"), "edited WED", "+3 this week".** `Skill` has path, name, description, tier, hub, domain and trigger count only. Route logs exist per device in the workspace (plan 16) but are not exposed. *Smallest:* show tier, hub and trigger count; omit use counts and deltas.
6. **Create a skill.** No method. `save` writes a file in the Library. *Smallest:* hide "New skill" behind the real capability. If `save` can create a new `SKILL.md` (not confirmed here; read `sy-write` first), build the form on it and run the checks afterwards; otherwise add a `skill_create` method that goes through the writer and the trigger-clash check.
7. **Knowledge "Recent", "edited 14:02", "+12 today", "imported from Obsidian".** `Entry` has no modified time or source. *Smallest:* add `modified` to `Entry`; until then show only "Needs a fix" (from issues by file) and the plain file list.
8. **"Request changes" on a proposal.** No call sends a comment back to the agent. *Smallest:* show Approve and Dismiss (both exist) and leave Request changes out until Stage 5.
9. **Harness rule toggles.** `harness_decide` records a person's decision on a criterion and `harness_trust_tool` trusts a tool. Whether a criterion can be switched off from the app was not confirmed. *Smallest:* show the rules read-only with their state, and add the toggle where `harness_decide` already covers it.
10. **Agents Live/Off, last call, skills per agent, Reconnect, "MCP over localhost:7712".** There is no agent bridge yet (Stage 5). *Smallest:* list agent apps as "Found on this device" or "Not found", with what Synapse installed for each (`agent_entries`). No Live label, no Reconnect, no critical banner, no "02 of 03 live" in the sidebar.
11. **Push notifications, "this phone".** There is no phone app. The tray service notifies on desktop. *Smallest:* label the toggle for what exists (a desktop notification), or hide it.
12. **New check, New persona.** No forms, no calls. *Smallest:* quick create lists only what works: New skill (after gap 6) and Import a folder.
13. **Activity // today.** Partly there: `history`, `project_timeline`, `access_activity`, agent-fix jobs, tool runs. There is no one merged feed. *Smallest:* build the list from recent runs (as `RecentRuns` does) and label it so.
14. **"Checked // 15:37 // no agent needed".** Real: `overview.report` has the read time and duration.
15. **Nightly schedule "Every save + nightly 03:00".** The service has a daily tick (plan 16); whether its time is a setting was not confirmed.

## Unicron needs (components, tokens, gaps)

### New components Synapse uses, and where

| Component (Figma) | Screens |
|---|---|
| App Lockup | every tab root, sidebar |
| Nav Item (icon slot, count) | sidebar, switch sheet, quick-create menu |
| Tab Bar + Dock Tab | phone tab roots, scrolled state |
| Float Button (L 48, M 44; Neutral, Primary) | all phone chrome; desktop switcher chevron; dialog close |
| Accessory (Needs you, Live) | Overview, Harnesses, Loading, Scrolled |
| Needs You + Button kinds `On needs-you` and `On needs-you text` | desktop Overview; inside the needs-you Accessory |
| List Row (Inline; Plain and Label meta; Default, Selected; Neutral and Live tone) | every list |
| Section Header (with count) | Overview, Review, Skill detail, Knowledge, Harnesses, Search, Settings |
| Field Row (Default, Stacked; action slot) | every detail, Settings |
| Filter Chip | Checks, Skills, Search, New skill (tier) |
| Metric | desktop Overview |
| Button (Primary, Secondary; S, M; icon slot) | sidebar create, detail actions, dialog footer, banner, empty state |
| Text Field (Default, Focus; helper) | New skill, Search |
| Toggle Row + Toggle | Harness detail, Settings |
| Banner (Critical; action slot) | Agents, Personas |
| Empty State | empty workspace |
| Sheet Header | switch sheet |
| Swipe Action (Neutral, Primary) | swipe state |

Not used by Synapse: List Row Message layout, Top Tab, Composer, Chat Message, Calendar Event, Initial Tile, Artifact Card, Rail Item.

### Tokens

- The whole `Unicron / Theme` role set in the `synapse / graphite` and `synapse / stone` modes (21 theme variables; values in `figma-tokens.json`): `surface/ground`, `surface/raised`, `surface/scrim`, `line/rule`, `line/grid-dot`, `primary/fill`, `primary/on-fill`, `primary/text`, `primary/soft`, `primary/display`, `secondary/live`, `needs-you/*`, `critical/*`, and the text roles.
- `size/control` 48 and `size/touch-min` 44; the space scale; the 23 type roles; Geist and Geist Mono; Carbon icons at 20 and 16.
- How the app picks its theme in code does not exist yet. Unicron today has `:root, .light` and `.dark` only (no `data-theme`, no graphite or stone in `packages/`). The app needs one attribute or class pair set in `Shell.tsx`, for example `data-theme="synapse"` plus the existing `dark` class mapped to graphite and its absence to stone.

### Gaps to raise (drawn in Synapse, not in the decision record's component list)

1. **Dialog.** Desktop New skill is a bare frame: header (overline, title, close), body, footer. Sheet Header covers the phone sheet only.
2. **Sheet container.** The sheet's surface, grab handle and scrim are plain frames.
3. **Menu / popover.** The quick-create menu and the desktop workspace dropdown are plain frames of Nav Items.
4. **Diff block.** File line, removed line on `critical/soft`, added lines on `primary/soft`, mono text.
5. **Segmented progress bar.** The Overview's 44 segments are rectangles. Unicron code already has `Progress variant="segmented"` (0.23); the Figma library has no match.
6. **Skeleton row.** Loading bars are rectangles.
7. **Page heading block.** Overline + large title + count, and its collapsed form (small centered title). Used on every screen; not a component.
8. **Scroll-edge fade.** A masked fill; needs a code primitive bound to `surface/ground`.
9. **Activity row.** Mono time + text, 40 px.
10. **Sidebar frame and workspace switcher.** The desktop sidebar is hand-placed (overline, title, chevron Float Button). No collapsed state is drawn, though Sean asked for one (`f-sidebar-collapse`). Rail Item exists in Figma and may be the answer.
11. **Hovercard for cut-off text** (`f-hovercard`). The design truncates meta lines with an ellipsis in three places and offers no way to read them.
12. **Scrim alpha per theme.** Three graphite values and one stone value on one variable: needs tokens such as `scrim/sheet`, `scrim/dialog`, `scrim/menu` per mode.
13. **A warning or stale tone.** "STALE" and "CLASH" labels are neutral text. The app has five severities with their own colors and icons today. The theme has only critical, needs-you and live.
14. **Text Field error state.** New skill's helper says two skills can't share a trigger; no invalid state is drawn.
15. **Success / approved state.** Nothing drawn for after Approve or Create (toast, strip or inline).

### Watch item: magenta beside critical red

- `primary/fill` is hue 352 and `critical/fill` is a red close to it. Measured values: `#B90D75` against `#BE2323` in graphite; soft tints `#3A1B29` against `#3E1F1B`.
- **Where they touch in Synapse:** the diff block (removed line on critical/soft directly above added lines on primary/soft; the two dark tints are hard to tell apart in `desktop-02-harness-change-review.png`); the critical Banner beside a selected row (Agents, Personas); the primary "Fix with Claude Code" button near failing labels.
- **Rules for the build:** never let color alone carry "error" or "removed". The diff keeps its − and + marks; the banner keeps its `warning--alt` icon and a border; failing labels stay words. Add a contrast check between `primary/soft` and `critical/soft` to the visual test, and ask Unicron whether the diff's added lines should use a neutral or the live teal instead of primary.

## Build plan (slices)

Riskiest first. Each slice ends with the checks in the next section passing and a screenshot set at phone 390×844 and desktop 1440×900 in graphite and stone.

**Slice 0 — decisions and the plan (no code).** Sean answers open questions 1–5. Write `docs/plan/17-<name>.md` and the decision rows (D216 and up) that replace D84, the F1 sheet rule and the parts of D89/D90 and D150 that change. *Verify:* the rows exist with anchors; `python3 scripts/name-ledger.py` passes.

**Slice 1 — Unicron 0.24 / tokens 0.16 on its own.** The six steps above: URLs, the `success-surface` collision, the Spinner audit, optional swaps (`Progress`, `indicator`). *Verify:* build, test, a11y, ratchet; screenshots unchanged apart from the swaps. Small, and it proves the upgrade path before the big one.

**Slice 2 — theme and foundations (highest risk; waits on a Unicron release with the 2026-11 direction).** Bump to that release. Set the `synapse` theme and map `dark` to graphite and light to stone in `Shell.tsx`. Swap Inter for Geist and Material Symbols for Carbon (every `Icon name=` in about 36 files; one mapping table). Rebuild `app-extension.css`: delete status roles that Unicron now owns; keep only what Synapse alone has. *Risk:* this touches every screen at once and can fail the APCA gate. *Verify:* a11y in both themes (update `THEMES`), screenshots of all 37 existing screen states, the bundle no longer ships the 5.4 MB icon font.

**Slice 3 — screenshot harness.** `app/scripts/shots.mjs`, built like `a11y.mjs` (same headless Chrome over the DevTools protocol, no new dependency): each route at 390×844 and 1440×900 in both themes, on sample data. Needed by every later slice, so it comes early. *Verify:* it runs here (`/usr/bin/google-chrome` exists) and writes the PNG files.

**Slice 4 — desktop shell.** Replace `TopBar` + `Rail` with the sidebar: lockup, workspace switcher, create button, Nav Items with real counts, Settings at the foot. Content header with breadcrumb and status. Decide where the macOS traffic lights sit (the lockup is drawn at x=48, y=16, where the window buttons are today). Keep ⌘K, ⌘\\, ⌘, and ⌘⇧C. The Agents group appears only with real data (gap 10). *Verify:* a11y, keyboard walk of the sidebar, screenshots at 1440 and at the 960 minimum.

**Slice 5 — list + detail pattern, proven on Checks.** One layout component: two panes on desktop (432 + rule + 648), push on narrow widths, selection in the address as today. Move Health to it: Filter Chips, List Rows, the detail with Field Rows and the real "Fix with <agent>" flow (the cost check dialog stays, `f-cost-interstitial`). *Verify:* unit tests for the filter and address logic; a11y on `/health` states; screenshots against `43:1292`.

**Slice 6 — phone chrome (only if open question 2 says yes).** Under a breakpoint: top row, bottom row (search, Tab Bar, create), status strip, scroll-edge fade, scrolled collapse, safe areas. Consider Unicron's `AppFrame` and `useViewport` instead of new code. *Verify:* screenshots at 390×844 against `42:45`, `51:11134`; touch targets at least 44 px; a11y at the phone size.

**Slices 7–11 — one section each, independent after slice 5:**

- **7 Overview** (`HomeView.tsx`): hero with real numbers only, Metrics, Needs You from waiting proposals, failing checks, activity from recent runs, empty state.
- **8 Skills** (`SkillsView.tsx`, `SkillPage.tsx`): chips, list, detail with load chain; New skill only if gap 6 is closed.
- **9 Knowledge** (`LibraryView.tsx`): list with "Needs a fix", note read view with links; the editor stays reachable.
- **10 Harnesses + Review** (`HarnessesView.tsx`, `Inspector.tsx`, `Diff.tsx`): Proposed and Active groups, detail, review route with Approve and Dismiss.
- **11 Personas, Agents, Settings, Search** (`settings/*`, `AgentAppsView.tsx`, `CommandPalette.tsx`): promote Personas; Agents in its honest form; Settings on Field Row and Toggle Row; search page.

*Verify each:* its routes added to `a11y.mjs` and `shots.mjs`; `cargo test -p sy-app` if any call was added; screenshots against the frame ids in the map.

**Slice 12 — gestures and states.** Row swipes (left: hand to agent, which opens the cost check first; right: open), quick create, skeleton rows, the live strip during a refresh. *Safety:* a full swipe never spends money or approves anything; it opens the same confirm the button opens. Needs-you strips cannot be dismissed. Leading swipes start clear of the back edge. *Verify:* unit tests for the swipe thresholds; a pointer-event script in the screenshot harness for the revealed state.

**Slice 13 — the undrawn places.** Projects, Graph, History, Import, Merge, Create, per the answer to open question 1.

### Parallel work

- Slices 0–5 are serial: they all change the same few files.
- Slices 7–11 can run on 2–3 agents at once: for example A = 7 + 10, B = 8 + 9, C = 11. Slice 6 can run beside them if one agent owns the shell.
- **Hot files (one owner at a time, or merge by hand):** `app/src/components/Shell.tsx`, `Rail.tsx`, `TopBar.tsx`, `Page.tsx`, `DetailSheet.tsx`; `app/src/router.tsx`; `app/src/index.css`, `app/src/app-extension.css`; `app/src/lib/engine.ts`; `app/src/mock/data.ts`; `app/scripts/a11y.mjs` (`SCREENS`); `app/.dsa/baseline.json`; `app/package.json` and its lock; and above all **`app/src-tauri/src/lib.rs`** (`ALLOWED` and its count).
- **Rule for parallel branches:** only one branch at a time adds to `ALLOWED`. After every merge, run `cargo test -p sy-app` and `npm run build` on `main` itself.

## Verification commands

Run in this container (Linux, Node 22.23.4 where CI uses Node 24, Rust 1.99.0 from `rust-toolchain.toml`, Chrome at `/usr/bin/google-chrome`) on `main` at `e776479`. The tree was clean before and after.

| Command (from `/home/user/synapse/app` unless noted) | In CI | Result here | Time |
|---|---|---|---|
| `npm ci` | yes (`npm ci --no-audit --no-fund` after `corepack enable`) | pass | 20 s |
| `npm run build` (`tsc --noEmit && vite build`) | yes | pass (a chunk-size warning only) | 32 s |
| `npm test` | yes | pass: 126 passed, 1 skipped, 0 failed | 3 s |
| `npm run a11y` | yes | pass: 37 screens × 2 themes, 0 serious or critical; 524 advisory APCA Silver notes | 5 min |
| `npm run ds:ratchet` | yes | pass: 2 / 0 / 0 / 3, no change | 18 s |
| `cargo fmt --all --check` (repo root) | yes | pass | 2 s |
| `apt-get install -y --no-install-recommends libwebkit2gtk-4.1-dev libxdo-dev libssl-dev libayatana-appindicator3-dev librsvg2-dev` | yes (with `build-essential`) | installed; `pkg-config --exists webkit2gtk-4.1` then succeeds | 53 s |
| `cargo test -p sy-app` (repo root) | yes | pass: 11 passed, 0 failed, including both allowlist tests | 6 min 35 s (cold build) |

Not run here: `cargo clippy --workspace --all-targets -- -D warnings`, `cargo test --workspace export_bindings`, the Python gates (`check-schemas.py`, `name-ledger.py`, `t3-check.py`, `t2-check.py`, `template-check.py`, `bundle-access.py --self-test`), `sy score --corpus T4`, and the editor round trip in `spikes/editor-roundtrip`. They do not touch UI code except the generated-types step, which matters only when a Rust type the UI reads changes. CI also runs macOS and Windows tests nightly and a Windows debug build (`npm run tauri build -- --debug --no-bundle`); those cannot run in this container.

The gate for a UI slice, in order:

```bash
cd /home/user/synapse/app && npm ci --no-audit --no-fund
npm run build && npm test && npm run a11y && npm run ds:ratchet
cd /home/user/synapse && cargo fmt --all --check && cargo test -p sy-app
```

## Feedback items: answered or still open

From `07-projects/26-synapse/app-feedback-2026-10-28.md` and `app-feedback-2026-11-07.md`. "In code" means the code already carries the anchor today.

| Item | Status against the redesign |
|---|---|
| `f-bulk-fix`, `f-draft-scope`, `f-plain-change`, `f-cost-settings`, `f-cost-interstitial` | Not drawn. In code (`Remedies.tsx`, `settings/CostsSection.tsx`). **Keep**; the new "Fix with <agent>" and the swipe must go through the same cost check. |
| `f-top-bar` | **Answered another way.** The sidebar holds the brand and the workspace picker, so the traffic lights no longer crowd the picker. Search has no drawn home on desktop: open. |
| `f-page-header` | **Partly.** Headings stay with the content. The desktop design has no back control; the phone has one. |
| `f-open-in-place` | **Partly.** List + detail keeps you in place on desktop. The "review the source item" link is not drawn. In code (`InPlace.tsx`). |
| `f-health-row` | **Answered another way.** List Row replaces it and row actions move to the detail and to swipes. Confirm List Row can hold an optional trailing button for desktop. |
| `f-graph-legend`, `-toggle`, `-collapse`, `-view-toggle`, `-icon-buttons`, `-find`; `f-graph-toggle-group`, `f-graph-legend-fab`, `f-graph-spheres` | **Open.** Graph is not in the design. |
| `f-domains-field` | **Answered.** The Skills screens have no request field. |
| `f-library-panel` | **Open.** The Knowledge note shows links only; no outline, no flyouts. |
| `f-u-menu-width`, `f-u-dialog-width`, `f-u-outside-dismiss`, `f-u-sticky-footer` | Shipped in Unicron (tokens 0.10 changelog names this review). The new Dialog, Sheet and Menu (gaps 1–3) must keep them. |
| `f-panel-overlay` | **Conflict to settle.** Sean asked that panels slide over the content and never push it. The desktop design shows a standing detail pane beside the list. |
| `f-no-panel-link` | Moot: no panel link is drawn. A single item's Copy link (D107) is not drawn either: open. |
| `f-issue-back` | **Answered.** The list stays in view on desktop; the phone has a back button. |
| `f-sidebar-collapse` | **Open.** No collapsed sidebar is drawn, and counts are plain mono numbers, not circle badges. |
| `f-grammar` | Not a design matter. In code (`lib/grammar.test.ts`). New strings must pass it. |
| `f-menu-label` | **Replaced.** The switcher now reads "Workspaces // 03 — Switch workspace". |
| `f-severity-icon` | **Replaced, with a question.** The design shows no severity at all, only Failing, Stale, Since. Open question 3. |
| `f-hovercard` | **Open**, and needed: the design truncates text (gap 11). In code (`Hovercard.tsx`). |
| `f-give-decision` | **Answered** for harness changes (Review with Approve) and checks (Fix, Ignore). |
| `f-upkeep-not-user` | Consistent. In code (D193): upkeep issues are not shown as the person's. |
| `f-copy-output` | **Open.** The diff block has no copy control. In code (`CopyBlock.tsx`). |
| `f-send-to-agent` | **Answered.** "Fix with Claude Code", the phone's bot button and the Agent swipe. |

## Risks and open questions

1. **What happens to the places that are not drawn?** Projects (batons, work, asks, resume), Graph, History, Import, Merge, Create, the Library's editor, Health's Fixes, Tools and Scores tabs, the Approvals sheet and 11 Settings sections. Projects is where the baton and Sean's asks live; dropping it would remove daily features. *Proposal:* keep them all, restyled, in a second sidebar group, until Sean decides.
2. **Is there a phone target?** The design draws 20 phone frames and says "this phone" and "Push". The app is desktop only with a 960 px minimum. Choices: (a) phone frames guide only a narrow desktop layout; (b) lower the window minimum; (c) serve the UI as a web app or PWA (needs the service reachable from a phone, which the security plan does not allow today); (d) a Tauri mobile build. Slices 6 and 12 depend on this.
3. **Severity.** The engine has five levels and the app shows them by icon. The design has none. Drop them from lists, or keep an icon in the row's meta slot?
4. **Search.** A page (as drawn) or the ⌘K palette (as built)? The palette also runs commands (theme, refresh, update, copy link). Where do those go? What opens Search on desktop?
5. **Settings.** The design shows 5 settings; the app has 16 sections. Is the drawn screen a sample of the style, or the intended scope?
6. **Standing detail pane against `f-panel-overlay`.** Sean's 2026-11-07 note and the F1 review both say details open over the content. The 2026-11-12 design shows a fixed pane. The later design probably wins, but it should be said in a decision row.
7. **macOS window buttons.** The app draws its own title bar; the lockup is drawn where the traffic lights sit. The sidebar needs a top inset on macOS or the lockup moves.
8. **Magenta beside red** (see the watch item). Highest in the diff block.
9. **The Unicron release this depends on does not exist yet.** 0.24.0 has none of the new components, themes, fonts or icons. Slice 2 onward waits for it. Unicron's current `AppFrameNav` is described as a "floating glass capsule", which the new direction rules out; the phone chrome should not be built on it until it changes.
10. **The ratchet during a restyle.** New layouts tempt `className` overrides on Unicron components; the baseline allows 2. Anything missing must go upstream as a component or a prop, which slows slices 5–11. Agree with the Unicron work on a fast path.
11. **Icon-only primary actions on phone** (approve, hand to agent, ignore, save). Each needs a name for assistive tech and some visible hint. Approve by one tap on an unlabeled check mark is close to the "approvals never happen by accident" rule.
12. **A full-swipe "hand to agent" spends money.** The rule says full swipes run only reversible actions. The agent's output is a proposal, which is reversible, but the cost is not. The plan routes the swipe through the cost check.
13. **Sample data and the real-data rule.** The browser build, the a11y run and the screenshot run all use `src/mock/data.ts`. That is fine for tests, but product UI must never show sample values as real: keep the "Sample" marking, and never copy the Figma's example numbers (94, 212 of 218, K-14) into code.
14. **The allowlist count.** Any slice that adds a call can break `main` after a clean merge. See the rule under Parallel work.
15. **Not determined here:** whether `save` can create a new file; whether `harness_decide` can switch a rule off; whether the daily tick's time is configurable; what the profile button, the overflow menus, the status strip's sheet, the phone search screen and the desktop workspace dropdown contain (none are drawn). `get_design_context` was not called for any frame (the Figma rate limit was hit once during screenshots); structure came from read-only Plugin API scripts instead.
