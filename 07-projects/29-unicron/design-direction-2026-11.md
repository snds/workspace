---
title: Unicron design direction — Industrial Spec, app identities, floating mobile chrome
type: design-decisions
status: Active
date: 2026-11-12
related_projects: [29-unicron, 24-vale, 26-synapse, 28-lockdown, 32-warpcore]
---

# Unicron design direction — 2026-11-12

_By Claude Opus 5.5 · Claude Code (cloud). Decisions are Sean's unless marked as a proposal. The work lives in Figma; this note is the durable record of what was decided and why._

**Figma:** [Unicron explorations](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7) (in Sean's Centric drafts by his choice; personal work, no employer data). Pages: `Unicron / Components`, `Vale`, `Warpcore`, `Lockdown`, `Synapse`, `Archive — explorations`.
**Docs:** [Visual Style & Delight v0.1](https://claude.ai/artifact/9PKJPehNiKf4SDJkmHGi7K) · [UX Patterns v0.1](https://claude.ai/artifact/BJFBB78dW6dfzb4eyk1UQt) · [Visual Validation Test Plan v0.1](https://claude.ai/artifact/1LNjMfx6tPYb2RPMEmDLUk) · [Brand Inspiration v0.1](https://claude.ai/artifact/YKMYCaUxBmjnSHLAmiH6EC).

## 1. Aesthetic

- **Industrial Spec**, grown from Soft Swiss. Swiss/Bauhaus grid, Geist and Geist Mono, large type, mono caps labels with `//` separators, real IDs, square corners (2 px control radius), hairline rules. Overlaps Sean's personal "SNDS Rebrand" on purpose.
- **No glass, no gradients as decoration.** Delight comes from structure and type.
- **Real data rule:** every label, code, number and mark in UI uses relevant, real data. Fake data only in print or abstract composition.
- shadcn / Base UI is the anatomy guide only, not the look.

## 2. Color

- **One system for every app.** Each app declares a primary (identity) and a secondary (live activity, agents). Graphite (dark) and Stone (light) neutrals are generated once and tinted by the primary's hue.
- **Hues (OKLCH):** Warpcore blue-violet 277 + plasma cyan 215; Vale Japanese indigo 228 + fog/steel teal 165; Lockdown signal green 152 + steel blue 245 (proposal, unconfirmed); Synapse magenta 352 + synaptic teal 195.
- **Text roles are solved against APCA 0.0.98G:** body Lc 90, secondary 75, labels and colored text 60, large display 45, text on fills 75.
- **Global roles:** `needs-you` yellow (`#EDE54A`) is the same in every app. `critical/*` (fill, on-fill, text, soft) added 2026-11-12 for errors; it did not exist before.
- **Figma variables:** `Unicron / Theme` has 8 modes (`<app> / graphite|stone`). Frames set the mode; components never do (explicit modes on components leak into instances).
- **Watch:** Lockdown green can read as "success". Synapse magenta and critical red sit close in hue.

## 3. Type

23 roles in `Unicron Type/`, one role set shared by every theme: display 72/68, display/compact 48, title 32/36, lead 24/32, subtitle 18/28, body 16/24 (+strong), response 17/28, ui 15/20 (+emphasis), label 14/20, caption 13/20, overline mono 11/16 caps, folio, meta, code/inline, code/display 36/40, number/hero 168/148, number/metric 44, number/index 28, number/count 24, brand/wordmark, icon/glyph. Every line height sits on the 4 px baseline.

## 4. Icons

- **IBM Carbon** (Apache-2.0). Stay with Carbon.
- **Sizes:** 20 px by default (1.25 px line), 16 px only in compact controls (buttons, top tabs, chips, inline meta). Carbon ships almost everything at 32 px only, so both sizes are scaled from 32.
- Considered and parked: Lucide or Tabler with square caps (rounded corners stay, so they never read as Carbon); a variable icon font (no mature open-source non-Material option; Signals has 62 icons).
- In Figma as `Icon/<name>` components (51), glyph fill bound to `text/body`.

## 5. Mobile chrome (Apple's floating pattern, Unicron's look)

Use Apple's **UX**, not Liquid Glass. Sean: "Use the UX not the visual style."

- **Bottom row:** search (left), icon-only tab bar (fills the middle), the app's main create action (right, primary fill, in thumb reach). No tab labels on mobile.
- **Top row:** app lockup left (mark + wordmark; mark is a letter placeholder until real icons exist), profile or settings right. Icon concepts were drawn and parked; Sean chose the letter placeholder.
- **Sizes:** `size/control` = 48 for every floating control, the tab bar and the status strip. Tab bar height, min and max are bound to it. `size/touch-min` = 44 is the floor. Labels-on tabs need 56; mobile hides labels, so 48 holds.
- **Status strip (accessory):** live status above the tab bar (undo send, running task, sign-in request, review waiting).
- **Scrolled:** the large title collapses to a small centered title, the wordmark hides, the tab bar shrinks to the active tab, the status strip moves into the bottom row.
- **Scroll edge:** content fades into the ground color under the chrome (a masked fill, bound to the theme), no blur.

## 6. Gestures

- **Row swipes:** left reveals actions, full swipe runs the outermost (primary-filled) one. Vale: flag, snooze, **archive** / right: read. Warpcore: stop, **pause** / right: review. Lockdown: more, code, **copy password** / right: favorite. Synapse: ignore, **hand to agent** / right: open.
- **Chrome:** slide along the tab bar to scrub sections; scroll minimizes the bar; long-press or swipe up on the create button opens quick-create; swipe up on search for app-wide search; swipe up on the status strip opens its sheet; swipe the top switcher sideways to change account, vault or workspace; pull down to refresh.
- **Safety rules:** approvals never happen on a swipe (sign-ins, merges open a review first); needs-you strips cannot be swiped away; full swipes only run reversible actions; leading swipes start clear of the system back-edge.

## 7. Warpcore chat workspace (Sean's ask, 2026-11-12)

- A **context panel** beside the conversation with tabs: background tasks, artifacts, environments (repo, machines, connections), files.
- It **collapses to a rail** (icons + counts) or **hides fully** for a chat-only focus view.
- **Artifacts open beside the chat.** Environment is picked from chips above the composer. A finished background task shows as a status strip above the composer.
- Phone: the same parts as sheets from the status strip; artifacts full screen.

## 8. Components added in Figma

List Row (Inline / Message; Meta style Label / Plain), Button, Nav Item, Top Tab, Filter Chip, Field Row, Metric, Needs You, Dock Tab, Tab Bar, Float Button (M 44 / L 48), Accessory, Swipe Action, App Lockup, Text Field, Toggle, Toggle Row, Section Header, Empty State, Banner, Composer, Chat Message, Calendar Event, Initial Tile, Sheet Header, Artifact Card, Rail Item. Icon slots (`Show icon`, `Icon` swap) on Nav Item, Button, Top Tab.

## 9. Screens built (graphite)

Per app page: phone row (15–16 screens), desktop row (12), state board (swipe, scrolled, quick create, loading). Warpcore adds the chat workspace (7 desktop, 4 phone). 138 frames. Every app covers its sections, details, create and edit forms, settings, search, an empty state, an error and sheets. Desktop: sidebar for Vale, Lockdown and Synapse; top tabs for Warpcore.

**Stone (light), 2026-11-12:** every frame is copied with ` / stone` added to its name and the frame set to `<app> / stone`. The copies sit below the graphite rows (+4300 on Vale, Lockdown and Synapse; +6800 on Warpcore), with a label above. Nothing is hard-coded, so both themes come from the same variables.

## 10. Open

- No index frame per page; frame names are ordered instead.
- Full-screen scrims use the `surface/scrim` role (near-black in every mode) at 50% behind phone sheets, 60% behind desktop dialogs and 32% behind menus. They were fully opaque until the 2026-11-12 test run. Stone at 50% reads muddy, so try about 32% or a per-theme alpha.
- **Test run 01 (2026-11-12):** all 276 screens checked against the [test plan](https://claude.ai/artifact/1LNjMfx6tPYb2RPMEmDLUk#d0538f53-d4d9). Aesthetic passed (rubric 4.0). Density, structure and signal failed. Baselines on the 4 px grid: 50.4%, because List Rows are 1 px off the grid. Selected rows use the solid primary fill. Spacing on scale: 99.8%. Type roles: 100%. The 14 ranked fixes are in the run tab. The first two are component changes.
- **Test run 02 (2026-11-12),** after those two fixes ([run tab](https://claude.ai/artifact/1LNjMfx6tPYb2RPMEmDLUk#b2b45b7d-1136)). List Row: the rule no longer adds height, so rows are 88, 92 or 100 px and all 828 instances sit on the grid. Selected rows are now primary/soft plus a 2 px primary edge. Graphite hot spots dropped from 49 to 29 screens. Baselines only moved from 50.4% to 52.4%, because 11 of the 23 type roles cannot put a baseline on the grid when their box is on the grid. Sean was offered three ways to handle baselines: A, measure text boxes; B, a true baseline grid; C, retune the roles. He then asked for all the fixes, and Claude took **option A**.
- **Test run 03 (2026-11-12),** after all fixes ([run tab](https://claude.ai/artifact/1LNjMfx6tPYb2RPMEmDLUk#dc2d1fd8-d46d)). Signal and aesthetic now pass. Structure is 88% of text on the grid under option A, against a 98% bar. Density still flags 29 dark screens, all on deliberate focal elements. Changes: Field Row has a new `Size=Stacked` for phones. Strokes never add height, and every component is on the 4 px grid. Mixed-size text on one line aligns on the baseline. Phone top-bar titles use the subtitle role. Stone scrim alpha is 0.64. Lockdown card art is neutral with a primary top edge. The run 01 title-to-chip finding was a misreading on Claude's part. Proposed plan changes: count a hot spot only when it isn't the screen's single focal element; accept search screens and collapsed or swipe states as focal exceptions; calibrate visual weight to APCA for stone.
- **Sean's rules (2026-11-12), now in the test plan:**
  - **Grid alignment applies to reading text:** body size and larger, outside controls. Labels, meta, control text and anything centered vertically against a control are exempt. Sean: "We lose grid alignment when we want vertical alignment which is a valid case."
  - **In product UI the content is the focal point:** an open email or a password's details, not headings or illustration. The single-focal-point check applies only to marketing pages.
  - Re-scored under these rules, structure passes at 99.7% and content-first passes. Density's strict bar still flags headings and hero numbers.
  - **Needs-you (Sean agreed, 2026-11-12):** it counts as intended emphasis when there is one per screen, one solid action inside it (the second action is text-only: new Button kind `On needs-you text`), and no other solid primary within 96 px in content. The phone bottom row is exempt. The density meter now uses APCA against the local background and excludes headings. Graphite density passes everywhere. Sean also approved counting a screen's single primary action (top layer above any scrim) as intended emphasis. **All four dimensions now pass on all 276 screens.**
- Desktop list rows now let the status column hug its text, so titles and progress bars sit wider than in older screens.
- Validation testing against the test plan has not been run on the new screens.
