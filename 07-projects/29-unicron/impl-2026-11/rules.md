---
title: Unicron implementation rules — distilled from the 2026-11 design documents
type: implementation-rules
status: Active
date: 2026-11-13
related_projects: [29-unicron, 24-vale, 26-synapse, 28-lockdown, 32-warpcore]
---

# Unicron implementation rules — 2026-11

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-13. A distillation, not a new decision. Nothing here is invented. Where the sources are silent it says "not specified"._

## 0. How to read this file

**Precedence.** The decision record and Sean's latest rules win over the four documents. The four documents are v0.1 and partly older than the decisions. Section 14 lists every place they disagree.

**Sources and citation keys.**

| Key | Source |
|---|---|
| DR §n | [Decision record](../design-direction-2026-11.md), section n. Wins every conflict. |
| VS | [Visual Style & Delight v0.1](https://claude.ai/artifact/9PKJPehNiKf4SDJkmHGi7K). Sections cited by heading. |
| UX | [UX Patterns & System Approach v0.1](https://claude.ai/artifact/BJFBB78dW6dfzb4eyk1UQt). |
| TP | [Visual Validation Test Plan v0.1](https://claude.ai/artifact/1LNjMfx6tPYb2RPMEmDLUk), main tab. Holds Sean's amended rules. |
| R01, R02, R03 | Run tabs 01–03 of the test plan (all 2026-11-12). |
| BI | [Brand Inspiration v0.1](https://claude.ai/artifact/YKMYCaUxBmjnSHLAmiH6EC). |

**A warning on coverage.** The UX Patterns document is short. It covers the AI chat layer and tokens only. Almost every mobile, gesture and shell rule below comes from the decision record and the test runs, not from UX Patterns. Many pattern details an implementer will want (breakpoints, durations, sheet behavior, multi-select) are not written anywhere. They are marked "not specified" and collected in section 14.

**Status words used below.** *Rule* = decided. *Superseded* = written in a v0.1 document, replaced by a later decision. *Proposal* = offered, not confirmed by Sean.

---

## 1. Aesthetic: Industrial Spec

1. **The look is Industrial Spec, grown from Soft Swiss.** Swiss/Bauhaus grid, Geist and Geist Mono, large type, mono caps labels with `//` separators, real IDs, square corners, hairline rules. (DR §1)
2. **Source grammar:** part catalogs, technical datasheets, equipment labels, with Swiss structure underneath. (BI, Round 2)
3. **Delight comes from structure and type**, never from decoration. (DR §1; VS, The stance)
4. **shadcn / Base UI is the anatomy guide only, not the look.** (DR §1)

### 1.1 Banned

- **Glass, blur, frosted surfaces.** (DR §1; VS, Shared foundations)
- **Gradients as decoration**, mesh gradients, gradient haze, purple haze. (DR §1; VS, The stance)
- **Glowing orbs and sparkle icons.** Any of glass, gradient haze, glowing orbs or sparkle icons is an automatic test flag. (TP, Dimension 3)
- **Fake data** in UI (see 1.3).
- **Stock photography.** Empty states use line-art diagrams. (BI, Round 2 table, Imagery)
- **Liquid Glass visual style.** Use Apple's UX, not its look. Sean: "Use the UX not the visual style." (DR §5)
- **The one allowed gradient** is the scroll-edge fade under mobile chrome: a masked fill bound to the theme ground, no blur. (DR §5; R01 scorecard: "The 132 gradient fills are the scroll-edge fade only.")

### 1.2 Corners, rules, borders

- **Control radius: 2 px. Square corners everywhere else.** (DR §1) Older radii in VS (6 to 8 px) are superseded; see 14.
- **Hairline rules instead of card borders.** No cards or borders around messages, only rules and space. (VS, Direction A; VS, Swiss reference screen)
- **Strokes never add height.** Draw rules and borders as inside strokes (or `box-shadow` / inset outline in CSS). (R01 fix 1; R03, Fixes made; VS, Draft type scale failure mode)
- Rule thickness in px: not specified beyond "hairline". VS uses 1 px for an inset field border and a tool-call frame (themes now superseded).

### 1.3 The real-data rule

- **Every label, code, number and mark in UI uses relevant, real data.** Fake data is allowed only in print or abstract composition. (DR §1)
- "Every label shows real data, or it doesn't appear." Coordinates with question marks, random codes and decorative barcodes are "cosplay". (BI, Round 2, Failure modes)
- **Use an item's real name as written.** Do not force caps on titles (Steam, Tailscale, Ticketmaster, not STEAM). (R01 fix 9; R03 fix 9)
- **Numbers are real identifiers:** task 014, item 03, build 1.6. (BI, Round 2 table, Numbers)

### 1.4 Labels, separators, IDs

- **Overline, meta, folio and label roles are mono caps.** Headlines stay grotesk (Geist). (BI, Round 2 table, Type; DR §1, §3)
- **`//` is the separator** in mono caps labels. (DR §1) Exact spacing around `//`: not specified.
- Earlier folio example used single slashes: `02 / CLAUDE / 14:32` with a hairline rule beneath. (VS, Swiss reference screen; theme superseded, pattern kept in spirit by DR §1)
- Tool-call header example: `RUN · test-suite · 2.4s` in mono caps with a 1 px rule frame. (VS, Terminal reference screen; theme superseded)

### 1.5 Marks (proposals, not confirmed)

- Corner brackets on focus and selection; one crosshair or register mark per screen as the signature. (BI, Round 2 table, Marks) **Not in the decision record.** Treat as a proposal. Focus-ring style is otherwise not specified.
- Progress drawn as segmented rules. (BI, Round 2 table, Rules) Proposal; DR §10 mentions progress bars on desktop list rows without a style.

### 1.6 Delight and motion

- **Motion is mechanical.** Things slide on the grid, snap to columns and baselines, and count up. Easing is crisp: fast out, firm stop. "No floaty easing anywhere." (VS, Shared foundations; Shared delight moves)
- **Everything respects reduced motion.** Every animated token needs a reduced-motion fallback. (VS, Shared foundations; UX, Validation hooks)
- **AI gets its own signal.** One motion and color treatment is reserved for "the model is working". Generic loading never borrows it. (VS, Shared foundations; TP, Dimension 4; UX, Token implications: `motion.ai.working` vs `motion.system.loading`)
- **Motion must not run constantly.** It needs strict rules about when it may move. (BI, Direction 2, Risk) The rules themselves: not specified.
- **Delight moves (VS, Shared delight moves):** structure reveal (on idle the 12-column grid fades in as hairlines, then out); numbering (eyebrow numerals and folios); scale contrast (one very large element per screen against small meta type). Whether each survives into Industrial Spec: not confirmed. Note the scale-contrast move meets Sean's later rule that content, not a heading, is the focal point in product UI (section 12.3).
- **Durations:** the only number given is 120 ms per column beat for the Swiss theme's stepping loader bar (2 px tall, snapping, never easing). (VS, Swiss reference screen; theme superseded) All other durations and easing curves: not specified.
- **Failure mode to avoid:** cold, corporate, "1970s annual report". Counterweight: scale, wit, motion. (VS, The stance)
- **Density is the second failure mode.** The reference posters are dense on purpose; a product screen cannot be. (BI, Round 2, Failure modes)

---

## 2. Color

### 2.1 System model

- **One system for every app.** Each app declares a **primary** (identity) and a **secondary** (live activity, agents). (DR §2)
- **Neutrals:** Graphite (dark) and Stone (light) are generated once and tinted by the app primary's hue. (DR §2)
- **Themes:** `Unicron / Theme` has 8 modes, `<app> / graphite|stone`. The frame (screen) sets the mode; components never do. (DR §2) In code: set the theme at the app or screen root, never inside a component.
- **Nothing is hard-coded.** Both themes come from the same variables. (DR §9) Hard-coded colors are measured as a defect. (R01, How the plan was applied)

### 2.2 Per-app hues (OKLCH hue angles)

| App | Primary | Secondary | Status |
|---|---|---|---|
| Warpcore | blue-violet 277 | plasma cyan 215 | Rule (DR §2) |
| Vale | Japanese indigo 228 | fog/steel teal 165 | Rule (DR §2) |
| Lockdown | signal green 152 | steel blue 245 | **Proposal, unconfirmed** (DR §2) |
| Synapse | magenta 352 | synaptic teal 195 | Rule (DR §2) |

Lightness and chroma values per role: not specified in any source. Take them from the Figma variables.

**Watch items (DR §2):** Lockdown green can read as "success". Synapse magenta and critical red sit close in hue.

### 2.3 Text contrast targets (APCA 0.0.98G)

| Text role | Target Lc |
|---|---|
| Body | 90 |
| Secondary | 75 |
| Labels and colored text | 60 |
| Large display | 45 |
| Text on fills | 75 |

(DR §2) "Contrast passes in both light and dark" is a validation hook. (UX, Validation hooks)

### 2.4 Global roles

- **`needs-you` yellow `#EDE54A`.** The same in every app and both themes. (DR §2)
- **`critical/*`:** `fill`, `on-fill`, `text`, `soft`. Added 2026-11-12 for errors. (DR §2)
- **`surface/scrim`:** near-black in every mode. (DR §10)
- **`primary/soft`:** the soft tint of primary, used for selected rows. (R01 fix 2; R02)
- **`text/body`:** icon glyph fill is bound to it. (DR §4)
- Success and warning roles: not specified. Other role names (`color.ai.active`, `color.ai.muted`) appear only in UX, Token implications, as proposals.

### 2.5 Emphasis rules

1. **The solid primary fill marks only the screen's one primary action.** (R01 fix 2; R03 fix 2; DR §10)
2. **A screen has exactly one primary button** for it to count as intended emphasis. With a sheet or dialog open, count only the layer above the scrim. (TP, Dimension 1; DR §10)
3. **Selected rows are not solid.** Selected = `primary/soft` fill + a 2 px primary edge on the left + default text colors. (R02, What changed; DR §10)
4. **The secondary (live) accent appears only on live or agent activity.** (DR §2; TP, Dimension 4; R01 scorecard)
5. **Accent coverage ceiling: 10% of the screen in primary.** Set as the run threshold; the plan itself leaves the ceiling open. Passing screens peaked at 6.0%. (R01, How the plan was applied; R03 final)
6. **No large primary-colored areas.** Lockdown card art is a raised neutral surface with a rule and a 4 px primary top edge. (R01 fix 7; R03 fix 7; DR §10)
7. **Needs-you guardrails** (all three, or it counts against density) (TP, Dimension 1; DR §10):
   1. At most one needs-you block or strip per screen.
   2. One solid action inside it. The other action is text-only: Button kind `On needs-you text`, no border.
   3. No other solid primary-colored shape within 96 px of it in the content area. The phone bottom row is exempt, because the strip sits in the status-strip slot beside the create button by design.
8. Do not let three heavy shapes compete (primary button, needs-you block, a solid selection). In Synapse a magenta selection beside critical red was a named defect. (R01 fix 2)

### 2.6 Scrims

`surface/scrim` at these opacities (DR §10; R01, Fixed during the run; R03 fix 6; stone updated to
Figma 2026-11-16, Unicron 109):

| Overlay | Graphite | Stone (role alpha 0.64) |
|---|---|---|
| Behind phone sheets | 50% | 64% |
| Behind desktop dialogs | 60% | 64% |
| Behind menus (quick-create, environment menu) | 32% | 64% |

Figma's stone frames dim 64% behind sheets, dialogs and menus alike (Vale Mobile / 05 and Desktop /
02, Lockdown Mobile / 11 and Desktop / 09, Warpcore Mobile / 03). The "about 32 / 38 / 20" this
table held came from multiplying the role's alpha by the graphite numbers; Figma wins.

Scrims must never be fully opaque; that was a defect. (R01, Fixed during the run)

---

## 3. Type

**Families:** Geist and Geist Mono. (DR §1) One role set shared by every theme. Components reference roles, never raw sizes. (DR §3; VS, Typography roles)

**Every line height is a multiple of 4.** (DR §3; VS, Chosen direction)

**Each role carries the same token set:** family, weight, size, line height, tracking, case, figure style (tabular or proportional). (VS, Typography roles)

### 3.1 The 23 roles (`Unicron Type/`)

Size/line-height from DR §3; extra values from R02 where DR is silent. Usage from VS (Typography roles), BI and the runs. "—" = not specified.

| Role | Size / line height | Where it is used |
|---|---|---|
| display | 72/68 | Empty-state hero, big moments. Largest size, tight tracking. |
| display/compact | 48 (R02: 48/48) | — (compact display; exact use not specified) |
| title | 32/36 | Section and view titles; large screen titles. Sheet Header on full-screen forms was offered (R01 fix 5) but the fix taken was the next row. |
| lead | 24/32 | Intro paragraph that opens a response or page. |
| subtitle | 18/28 | Section titles in panels and cards. **Phone top-bar titles** (R03 fix 5). |
| body | 16/24 | Default reading text. |
| body strong | 16/24 | Emphasis within body. |
| response | 17/28 | Model output text. |
| ui | 15/20 | Controls, buttons, menus. |
| ui emphasis | 15/20 | — (emphasized control text) |
| label | 14/20 | Form labels, tabs. Mono caps per BI Round 2. |
| caption | 13/20 | Supporting text under media or tables. |
| overline | 11/16, mono caps | Small label above a title. |
| folio | (R02: 12/20) | Running headers, page or step markers. Mono caps. |
| meta | (R02: 12/20) | Timestamps, model name, token counts. Mono caps. |
| code/inline | — | Inline code. Matches the surrounding line height. Always mono. |
| code/display | 36/40 | Large codes (for example one-time codes). Always mono. |
| number/hero | 168/148 | Hero numbers. |
| number/metric | 44 | Metric component values. |
| number/index | 28 | Index numerals (item 03, task 014). |
| number/count | 24 | Counts. |
| brand/wordmark | — | App wordmark in the App Lockup. |
| icon/glyph | — | Letter-placeholder mark glyph (see section 13). |

Notes:

- Weights, tracking and figure styles per role: not specified in the documents. Take them from Figma. VS says overline tracking is +8 to +12% and number roles use tabular figures.
- **Mixed-size text on one line aligns on the baseline**, not by box. (R03, Option A as applied; DR §10)
- Gap between an overline and its text: 4 px. (R03, Fixes made)
- Roles named in VS but absent from the 23 (headline, quote, eyebrow-number, response-heading-1 to 3, overline-sm/lg, code-block): see 14.

---

## 4. Icons

- **IBM Carbon** (Apache-2.0). Stay with Carbon. (DR §4)
- **20 px by default, 1.25 px line.** (DR §4)
- **16 px only in compact controls:** buttons, top tabs, chips, inline meta. (DR §4)
- Carbon ships almost everything at 32 px only; both sizes are scaled from 32. (DR §4)
- Glyph fill is bound to `text/body`. (DR §4)
- Icon slots (`Show icon`, `Icon` swap) exist on Nav Item, Button, Top Tab. (DR §8)
- Parked, do not use: Lucide, Tabler, a variable icon font. (DR §4)
- **No sparkle icons.** (TP, Dimension 3)
- VS advises icons sized to line-height multiples so they do not break the grid. (VS, Draft type scale failure mode)

---

## 5. Layout

### 5.1 Grids

- **Desktop reference:** 12 columns at 1440 px wide, 96 px outer margins, 24 px gutters. (VS, First full pass) This was the reference for the superseded themes; no newer desktop grid is written.
- **Reading column:** near 720 px (VS, Shared foundations); 720 to 768 px (UX, Core layout conventions). Reading measure must stay in range at every breakpoint. (UX, Validation hooks)
- **Phone grid** (columns, margins, gutters): not specified.
- **Layout is flush left.** Phone screens lean left by 8 to 19% of the width by design; that is not a balance failure. (R01, How the plan was applied)
- Column alignment has not been tested: Figma has no column grid to test against. (R01; R03 final)

### 5.2 Spacing scale

- **Multiples of 4.** Component padding and gaps use multiples of 4. (VS, Chosen direction)
- **The full list of allowed steps is not written in any document.** Values confirmed on-scale by the runs: 4, 12, 16, 20, 24, 28, 32. Confirmed off-scale: 18 (R01 fix 14). 2 and 6 were removed between an overline and its text (R03), but R02 still lists a 6 px title-to-meta gap in List Row (Plain meta). See 14.
- Older jump scale (8, 16, 24, 48, 96) and section gaps of 48 or 64 px belong to the superseded directions. (VS, Direction A; reference screens)

### 5.3 The 4 px grid and Sean's exemptions

- **Every component's box is on the 4 px grid.** Component heights step in 4 px. (R03, Fixes made; DR §10)
- **Hugging screen frames round up to the 4 px grid.** (R03, Fixes made)
- **Grid alignment applies to reading text:** body size and larger, outside controls. Its line box must sit on the 4 px grid. (TP, Dimension 2; DR §10)
- **Exempt:** small labels, meta, control text, and any text centered vertically against a control. Sean: "We lose grid alignment when we want vertical alignment which is a valid case." (DR §10; TP, Dimension 2)
- **Measure text boxes, not raw baselines** (option A). A text layer passes when its box is on the grid, or it shares a baseline with an on-grid line, or it is centered in a control of 48 px or less whose box is on the grid. (R02, Decision; R03, Option A as applied; DR §10)
- A true baseline grid (`text-box-trim`) and retuning roles were the options not taken. (R02, Decision)
- Known accepted miss: the Steam Guard code row in Lockdown. (R03 final)

### 5.4 Density and grouping

- **Space inside a group must be clearly smaller than space between groups.** Target ratio 1:2 or wider. (TP, Dimension 1)
- Worked values: 16 inside, 32 between (Lockdown card stack). Warpcore task stacks 16 / 32 and 12 / 24. (R03 fixes 13 and "Grouping") The R03 line "Button rows 12 to 16 px" reads as a change from 12 to 16.
- Never invert the ratio (28 inside, 16 between was a defect). (R01 fix 13)
- **Title to chip row:** 12 px or more (R01 fix 4). As built: 23 to 24 px from the title baseline to the chips (R03 fix 4).
- **Objects in view** (medians, not budgets): about 50 on a phone, 120 on desktop; the Warpcore chat workspace runs 240 to 270. No per-screen budget is set. (R01)
- **Density modes:** comfortable as default, compact for Lockdown or tool-heavy surfaces. Proposal only. (UX, Token implications; UX, Open questions)
- **Do not stack bottom bars.** Three bars at the phone bottom (about 150 px) was a defect; two is the limit. (R01 fix 12; R03 fix 12)

### 5.5 Breakpoints

**Not specified.** The only widths named are the 1440 px desktop reference and "phone". Tablet behavior: not specified.

### 5.6 Desktop shell

- **Sidebar:** Vale, Lockdown, Synapse. **Top tabs:** Warpcore. (DR §9)
- Components: Nav Item (sidebar), Top Tab, Section Header, Filter Chip. (DR §8)
- **Active state must be true.** On a destination that is not a nav item (Search, Spend), clear the active tab or add the destination. (R01 fix 8; R03 fix 8)
- Desktop list + detail is the common layout for selection. (R01 fix 2)
- Desktop list rows let the status column hug its text, so titles and progress bars sit wider. (DR §10)
- Sidebar width, collapse behavior, top-tab height: not specified.

### 5.7 Phone shell

See section 6. Summary: floating top row and bottom row over full-bleed content, with a scroll-edge fade. (DR §5)

---

## 6. Mobile floating chrome

Apple's floating pattern, Unicron's look. (DR §5)

### 6.1 Sizes

| Token | Value | Applies to |
|---|---|---|
| `size/control` | 48 | Every floating control, the tab bar, the status strip. Tab bar height, min and max are bound to it. |
| `size/touch-min` | 44 | The floor for any touch target. |
| Float Button | M 44 / L 48 | (DR §8) |
| Labelled tabs | 56 | Needed only if tab labels show. Mobile hides labels, so 48 holds. |

(DR §5) Phone bottom chrome sits on the 4 px grid. (R03, Fixes made)

### 6.2 Top row

- **Left:** App Lockup (mark + wordmark). **Right:** profile or settings. (DR §5)
- Large title sits below; phone top-bar titles use subtitle 18/28. (DR §5; R03 fix 5)

### 6.3 Bottom row

- **Left:** search. **Middle:** icon-only tab bar, fills the space. **Right:** the app's main create action, primary fill, in thumb reach. (DR §5)
- **No tab labels on mobile.** (DR §5)
- The create button is the bottom row's one solid primary shape; it is exempt from the needs-you 96 px rule. (TP, Dimension 1)

### 6.4 Status strip (accessory)

- Live status above the tab bar: undo send, running task, sign-in request, review waiting. (DR §5)
- Height: `size/control` (48). (DR §5)
- A needs-you strip uses this slot. It cannot be swiped away. (DR §6; TP, Dimension 1)
- Component: Accessory. (DR §8)

### 6.5 Scrolled (minimized) behavior

On scroll (DR §5):

1. The large title collapses to a small centered title.
2. The wordmark hides.
3. The tab bar shrinks to the active tab.
4. The status strip moves into the bottom row.

Result: two bars at most. (R03 fix 12)

The chrome minimizes on a scroll down past 64 px and comes back on any scroll up, as Safari's bar
does, and at the top. The rubber band below the end of a page is not a scroll up. (Decided
2026-11-16, Unicron 68; it came back only at the top before.) Timing: the motion roles, the tab
bar folding on `--motion-state` (the Motion view's "Tab bar minimize" card, Unicron 112).

### 6.6 Scroll edge

Content fades into the ground color under the chrome. Use a masked fill bound to the theme ground. No blur. (DR §5)

---

## 7. Gestures

### 7.1 Row swipes

Swipe left reveals actions. A full swipe runs the outermost, primary-filled action. Swipe right runs the single leading action. (DR §6)

| App | Left swipe (outermost in bold) | Right swipe |
|---|---|---|
| Vale | flag, snooze, **archive** | read |
| Warpcore | stop, **pause** | review |
| Lockdown | more, code, **copy password** | favorite |
| Synapse | ignore, **hand to agent** | open |

Component: Swipe Action. (DR §8)

### 7.2 Chrome gestures (DR §6)

- Slide along the tab bar to scrub sections.
- Scroll minimizes the bar.
- Long-press or swipe up on the create button opens quick-create.
- Swipe up on search opens app-wide search.
- Swipe up on the status strip opens its sheet.
- Swipe the top switcher sideways to change account, vault or workspace.
- Pull down to refresh.

### 7.3 Safety rules (DR §6)

1. **Approvals never happen on a swipe.** Sign-ins and merges open a review first.
2. **Needs-you strips cannot be swiped away.**
3. **Full swipes only run reversible actions.**
4. **Leading (right) swipes start clear of the system back-edge.** Inset in px: not specified.

Every gesture needs a non-gesture path: not stated in the sources. Thresholds, haptics: not specified.

---

## 8. UX patterns

### 8.1 Navigation

- Phone: icon-only tab bar in the bottom row (6.3). Desktop: sidebar or top tabs per app (5.6).
- Sections per app: not listed in the documents. Names that appear: Warpcore Tasks, Search, Spend, Review diff; Lockdown Items, health; Synapse Overview, Harnesses, Skills, Checks, Search. (R01; R03)
- History in a collapsible side rail for standalone assistant surfaces. (UX, Core layout conventions)
- BI proposes navigation as wayfinding (line markers, stop numbers). Not adopted in DR; see 14.

### 8.2 Sheets and dialogs

- **Phone uses sheets; desktop uses dialogs.** Scrims per 2.6. (DR §10)
- Sheet Header component. (DR §8)
- When a sheet or dialog is open, its one primary button is the only primary that counts. (TP, Dimension 1)
- A full-width primary button in a sheet is acceptable (Approve with Face ID). (R03, Final)
- Detents, drag-to-dismiss, dialog widths, focus handling: not specified.

### 8.3 Lists and rows

- **List Row** variants: Inline / Message; Meta style Label / Plain. (DR §8)
- **Heights: 88, 92 or 100 px.** The row rule is an inside stroke and adds no height. (R02; DR §10)
- **Title-to-meta gap:** 4 px (Label meta) or 6 px (Plain meta). (R02)
- Desktop: the status column hugs its text. (DR §10)
- Indexed rows with real identifiers. (BI, Round 2 table)

### 8.4 Selection

- **Selected row:** `primary/soft` fill + 2 px primary left edge + default text colors. Never solid primary. (R02; DR §10)
- Multi-select, bulk actions, selection on phone: not specified.

### 8.5 Forms (create and edit)

- **Field Row.** On phones use `Size=Stacked`: label above value. Values must never wrap mid-word; otherwise truncate in the middle. (R01 fix 3; R03 fix 3; DR §10)
- **Text Field:** box grows with its text. Minimum height 48, padding 12 px, internal gap 4. (R03, Fixes made)
- **Multi-line message field:** 6 lines minimum (144 px), wraps, never cuts the body. (R01 fix 10; R03 fix 10)
- Toggle and Toggle Row for settings. (DR §8)
- Every app has create forms, edit forms and settings. (DR §9)
- Phone full-screen forms: the top-bar title uses subtitle 18/28 so the screen has one first read. (R03 fix 5)
- Validation timing, error placement, save/cancel placement: not specified. Errors use `critical/*`. (DR §2)

### 8.6 Search

- Phone: search button at bottom-left; swipe up on it for app-wide search. (DR §5, §6)
- On a search screen the field is the focal point. (R03, Still open)
- Desktop search is its own destination; no nav item shows active unless one exists for it. (R01 fix 8)
- Result layout, scopes, recent searches: not specified.

### 8.7 Empty, loading and error states

- **Empty:** Empty State component (DR §8). Line-art diagrams, no stock photography (BI). The display role is for the empty-state hero (VS). The grid hairlines may surface on empty states or loading (VS, Shared foundations).
- **Loading:** skeleton with a 20 px gap (was 18, off scale). (R01 fix 14; R03 fix 14) Generic loading must not use the AI-working motion. (TP, Dimension 4)
- **Error:** `critical/fill`, `critical/on-fill`, `critical/text`, `critical/soft`. (DR §2) Every app has an error screen. (DR §9) Error layout and copy: not specified.
- **Message states** (chat): streaming, complete, error, regenerating. (UX, AI-specific components)

### 8.8 Notifications and banners

- Banner component exists. (DR §8) Its variants and placement: not specified.
- Live status goes in the status strip on phone, and above the composer in Warpcore chat (8.13). (DR §5, §7)
- Toasts: not specified.

### 8.9 Needs-you

- The system's interrupt signal: something waits on the person (sign-in request, review waiting). (DR §5; R03)
- **Forms:** a block (desktop content) or a strip (phone status-strip slot). Component: Needs You. (DR §8; R03)
- Yellow `#EDE54A` field, one solid dark action, second action as `On needs-you text` (no border). Example labels: Pause task, Deny, See both. (R03, Needs-you guardrails applied)
- Guardrails per 2.5 rule 7. Cannot be dismissed by swipe. Approvals open a review first. (DR §6)

### 8.10 Undo

- "Undo send" appears in the status strip. (DR §5)
- Full swipes run only reversible actions. (DR §6)
- Undo window length, undo for other actions: not specified.

### 8.11 Quick-create

- Long-press or swipe up on the create button. (DR §6)
- It opens as a menu over a 32% scrim (64% in stone, per 2.6). (R01, Fixed during the run; R03 fix 6)
- Menu contents per app: not specified.

### 8.12 Switching account, vault or workspace

- Swipe the top switcher sideways. (DR §6)
- Where the switcher sits in the top row, and its tap behavior: **not specified.** DR §5 lists only the lockup (left) and profile or settings (right). See 14.

### 8.13 Warpcore chat workspace (DR §7)

- **Context panel** beside the conversation, with tabs: background tasks, artifacts, environments (repo, machines, connections), files.
- It **collapses to a rail** (icons + counts) or **hides fully** for a chat-only focus view. Components: Rail Item, Dock Tab. (DR §8)
- **Artifacts open beside the chat.** Component: Artifact Card. On phone, artifacts are full screen.
- **Environment chips** above the composer pick the environment. The picker opens as a popover from the chip in place; do not draw a second anchor chip. (R01 fix 11; R03 fix 11) It uses the 32% menu scrim.
- **Status strip above the composer** shows a finished background task.
- **Phone:** the same parts open as sheets from the status strip. Bottom stack is two bars: the tab bar minimizes to the active tab and the status strip joins the bottom row. (R03 fix 12)
- Composer and Chat Message components; chat bubble gap 4. (DR §8; R03)
- Reading column near 720 to 768 px; input anchored at the bottom once a conversation starts, centered as the hero on the empty state. (UX, Core layout conventions)
- **AI-layer components proposed** (UX, AI-specific components): message block; phase indicator ("Searching", "Reading", "Writing", one line above the stream, finished phases collapse to badges); thinking state (live timer + expandable reasoning summary); citation chip (hover preview); tool-call card (action, inputs, result, collapsed by default); review-and-apply diff (accept or reject); starter prompts (fill the input without sending); model picker and context drawer; permission gate (approval card before a real action). These are proposals from v0.1; only Composer, Chat Message, Artifact Card and Rail Item are confirmed built. (DR §8)
- Panel widths, rail width: not specified.

### 8.14 Per-app specifics

- **Vale (mail):** sidebar on desktop. Swipes: flag, snooze, archive / read. Undo send in the status strip. Compose field 6 lines minimum. Calendar Event component. (DR §6, §8, §9; R03)
- **Warpcore (agent/chat workspace):** top tabs on desktop. Swipes: stop, pause / review. Chat workspace per 8.13. Tasks list with needs-you block; Review diff; Spend. Merges need a review, never a swipe. (DR §6, §7, §9; R01; R03)
- **Lockdown (password manager):** sidebar on desktop. Swipes: more, code, copy password / favorite. Sign-in requests appear as needs-you and open a review ("Approve with Face ID" / "Deny"). Item card art is neutral with a 4 px primary top edge. Item names as written. Card stack 16 inside / 32 between. "Clears after 90 s" appears as a setting value. Hues unconfirmed. (DR §2, §6, §10; R01; R03)
- **Synapse (agent harness / workspace):** sidebar on desktop. Swipes: ignore, hand to agent / open. Overview and Harnesses lists carry the needs-you strip. Keep magenta selection away from critical red. (DR §2, §6; R01; R03)
- Initial Tile and Metric components are available to all. (DR §8)

---

## 9. Component inventory (names to match in code)

List Row (Inline / Message; Meta style Label / Plain), Button (incl. kind `On needs-you text`), Nav Item, Top Tab, Filter Chip, Field Row (incl. `Size=Stacked`), Metric, Needs You, Dock Tab, Tab Bar, Float Button (M 44 / L 48), Accessory, Swipe Action, App Lockup, Text Field, Toggle, Toggle Row, Section Header, Empty State, Banner, Composer, Chat Message, Calendar Event, Initial Tile, Sheet Header, Artifact Card, Rail Item. Icons as `Icon/<name>` (51). (DR §4, §8, §10)

Token tiers assumed: global, semantic, component. Radius as a semantic set (`radius.control`, `radius.surface`, `radius.avatar`) is a proposal. (UX, Token implications)

---

## 10. Screens that exist as reference

Per app: phone row (15–16 screens), desktop row (12), state board (swipe, scrolled, quick create, loading). Warpcore adds the chat workspace (7 desktop, 4 phone). 138 frames per theme, 276 in all. Stone copies are named `<frame> / stone`. (DR §9)

Figma: [Unicron explorations](https://www.figma.com/design/ibZp32eAXdv9lPID6AMSF7). (DR)

---

## 11. Brand rules that bear on product UI

- **Voice:** not specified in any document. The only notes: warmth should come from "copy voice" (VS, Direction A, Risk), and the plain real-data rule (1.3).
- **App lockup:** mark + wordmark, top-left of the phone top row. The wordmark hides when scrolled. (DR §5) Component: App Lockup.
- **Mark:** a **letter placeholder** until real icons exist. Icon concepts were drawn and parked; Sean chose the letter. (DR §5) Type role: `icon/glyph`. Initial Tile is the related component. (DR §3, §8)
- **Wordmark:** set in the `brand/wordmark` type role. (DR §3) Its family, weight, case and tracking: not specified in the documents; take from Figma.
- **A color and a letter per product** (Warpcore, Vale, Lockdown, Synapse) keeps the family while giving each an identity. (BI, Direction 4) This matches DR §2's per-app primary.
- **Restraint plus one gesture:** a rational system with a single expressive mark. (BI, On Buro Blank) Guidance, not a rule.
- **The model's personality may live in how type behaves** (a count ticks up, text sets line by line). (BI, Direction 2; Recommendation) Proposal; bounded by 1.6.
- A custom display face: undecided. (BI, Open questions)

---

## 12. Visual validation: self-check for built screens

Run all four dimensions on each built screen, in both themes. (TP; R01–R03)

### 12.1 Pass bars

| Dimension | Weight | Pass bar |
|---|---|---|
| Spatial density | 35% | No hot spots, content reads first, grouping ratio met |
| Structure and rhythm | 25% | Reading text on grid 98%+, spacing on scale 95%+ |
| Aesthetic fidelity | 25% | Rubric average 4 or higher (1 to 5), zero clichés |
| Signal discipline | 15% | Zero misuse |

(TP, Scoring and pass bar)

### 12.2 Dimension 1: Spatial density (TP, Dimension 1)

| Check | How to measure | Bar |
|---|---|---|
| Local density | Sliding window over a 1x render: 64 px on phone, 96 px on desktop. Visual weight = APCA Lc of each pixel against its local background, divided by 106. | A hot spot is a mean weight above 0.30 across at least one full window. Zero hot spots. |
| Breathing room vs. weight | Ratio of clear space to element weight. | Heavy elements get more air. No number given. |
| Neighbor competition | Count high-weight elements within a radius of each other (96 px in the runs). | More than 1 is a flag. |
| Grouping clarity | Intra-gap to inter-gap ratio. | 1:2 or wider. |
| Balance | Weight centroid offset from the intended anchor. | Flush-left lean of 8 to 19% on phones is by design. |
| Content first | Judged per screen. | The content is the first read. |
| Object volume | Count per viewport. | No budget set. |

**Excluded from hot spots (Sean's amendments):**

1. **A screen's own headings and hero numbers.** They are meant to be heavy. (TP)
2. **Needs-you**, when it meets the three guardrails in 2.5. (TP; DR §10)
3. **The screen's single primary action**, when there is exactly one primary button. With a sheet or dialog open, count only the layer above the scrim. (TP; DR §10)

The meter uses APCA so that graphite and stone score alike. The older RGB color-distance meter over-flagged stone (112 screens) and must not be used. (R03, Density recalibrated)

Judged rubric (1 to 5): Does anything feel crowded or overwhelmed by its neighbor? Is the eye's path obvious? Does empty space feel intentional? (TP)

### 12.3 Content is the focal point

**In product UI the content is the focal point:** an open email, a password's details, a task, a note. Not the heading, not an illustration. The single-focal-point count (exactly 1 element at the top weight) applies only to marketing pages. (TP, Dimension 1; DR §10)

### 12.4 Dimension 2: Structure and rhythm (TP, Dimension 2)

- **Grid alignment:** share of reading text (body size and larger, outside controls) whose line box sits on the 4 px grid. **98% or higher.** Exemptions per 5.3. Count as on-grid within 1 px. (TP; R01)
- **Column alignment:** element edges on column lines. No bar set; not yet tested.
- **Spacing scale discipline:** share of gaps from the allowed steps. **95% or higher.**
- **Type role discipline:** distinct size/weight pairs in use against the role set. Target in the runs: 100% of text uses a role.

Reference result: 1,168 of 1,172 reading lines on the grid (99.7%), 134 lines exempt as vertically centered, spacing 100%. (R03)

### 12.5 Dimension 3: Aesthetic fidelity (TP, Dimension 3)

Judged, 1 to 5 each, average 4 or higher:

- Does it read as Swiss or Bauhaus, not generic SaaS?
- Does delight come from structure and scale, not decoration?
- Cliché check: any glass, gradient haze, glowing orbs or sparkle icons is an automatic flag.
- Theme character (written for the superseded themes; the runs judged "both themes read as one system" instead). (R01)
- Warmth: soft and inviting, not cold or corporate. Graphite scored 3: "runs cool and hard". (R01)

### 12.6 Dimension 4: Signal discipline (TP, Dimension 4)

- The accent appears only on AI or live activity and the primary action.
- Accent coverage under a ceiling: 10% in the runs.
- AI motion is never reused for generic loading.
- Misuse examples: solid primary on selected rows; a card filled 18.6% with primary. (R01)

### 12.7 Validation hooks from UX Patterns (UX, Validation hooks)

Reading measure in range at every breakpoint. AI signal only on AI states. Type scale ratios hold across density modes. Contrast passes in light and dark. Reduced-motion fallbacks for every animated token.

### 12.8 State of the reference set

All four dimensions pass on all 276 Figma screens under the amended rules. (R03, Final; DR §10) Not tested: column alignment, motion. The rubric was judged by Claude alone.

---

## 13. Quick reference: numbers

| Thing | Value | Source |
|---|---|---|
| Baseline / spacing unit | 4 px | DR §3; VS |
| Control radius | 2 px | DR §1 |
| Icon sizes | 20 px (1.25 px line); 16 px compact | DR §4 |
| `size/control` | 48 | DR §5 |
| `size/touch-min` | 44 | DR §5 |
| Labelled tab height | 56 | DR §5 |
| Float Button | M 44 / L 48 | DR §8 |
| List Row heights | 88, 92, 100 px | R02 |
| List Row title-to-meta gap | 4 px (Label) / 6 px (Plain) | R02 |
| Selected row edge | 2 px primary, left | R02 |
| Lockdown card top edge | 4 px primary | R03 |
| Text Field | min height 48, padding 12, gap 4 | R03 |
| Multi-line message field | 6 lines, 144 px | R03 |
| Overline-to-text gap | 4 px | R03 |
| Chat bubble gap | 4 px | R03 |
| Skeleton gap | 20 px | R03 |
| Group spacing | 16 inside / 32 between; 12 / 24 | R03 |
| Title baseline to chips | 23–24 px (12 px minimum gap) | R03; R01 |
| Needs-you clearance | 96 px from other solid primary | TP |
| Scrims (graphite) | 50% / 60% / 32% | DR §10 |
| Scrims (stone) | 64% for all three (alpha 0.64; Figma, Unicron 109) | R03; 2026-11-16 |
| Needs-you yellow | `#EDE54A` | DR §2 |
| APCA targets | 90 / 75 / 60 / 45 / 75 | DR §2 |
| Hot-spot window | 64 px phone, 96 px desktop | TP |
| Hot-spot threshold | mean weight > 0.30 (Lc ÷ 106) | TP |
| Grid pass bar | 98% of reading text | TP |
| Spacing pass bar | 95% | TP |
| Accent ceiling | 10% primary coverage | R01 |
| Desktop reference grid | 1440 wide, 12 columns, 96 margins, 24 gutters | VS |
| Reading column | 720 to 768 px | VS; UX |

---

## 14. Conflicts and open questions

### 14.1 Conflicts (the decision record and Sean's latest rules win)

| # | Topic | Older document says | Winning rule |
|---|---|---|---|
| 1 | Direction name | VS: "Chosen direction: Soft Swiss". BI Recommendation: Wayfinding plus Kinetic type. | Industrial Spec, grown from Soft Swiss. (DR §1) BI's own Round 2 names Industrial Spec, but its Recommendation section was never updated. |
| 2 | Radius | VS: 6 to 8 px on surfaces and controls; themes at 6, 8, 2 to 4 px. | 2 px control radius, square corners. (DR §1) |
| 3 | Typeface | VS: neo-grotesque (Helvetica Now, Neue Haas, Inter Display, Söhne); serif for responses. | Geist and Geist Mono. (DR §1) No serif is named. |
| 4 | Response text | VS: serif 18/28 (Soft Swiss) or sans 18/28 (Swiss theme). | response 17/28. (DR §3) |
| 5 | Type scale | VS draft: Display 64/68, H1 40/44, H2 28/32, H3 20/28, UI 15/24, meta 13/20. | The 23 roles in section 3. (DR §3) |
| 6 | Role set | VS: headline, quote, eyebrow-number, response-heading-1 to 3, overline-sm/lg, code-block ("accepted" in round two). | Not in the 23 roles. DR has number/* in place of eyebrow-number, one overline, code/inline and code/display. Do not add the VS roles. |
| 7 | Themes | VS and TP Method: three themes, Swiss, Editorial, Terminal. | 8 modes: 4 apps × graphite/stone. (DR §2) The TP Method (90 generated renders) was not what the runs did; they scored the Figma screens once. (R01) |
| 8 | Color model | VS: paper, ink, one signal red. BI Round 2: ink `#1C1C1C`, greys `#54565A` `#9B9FA6` `#E0E0E0`, signal orange. | Per-app primary + secondary on tinted Graphite/Stone. (DR §2) BI's hex values are not confirmed tokens. |
| 9 | One accent vs two | VS and TP Dimension 4: one accent for AI activity and the primary action. | Two roles: primary (identity, primary action) and secondary (live activity, agents). (DR §2) |
| 10 | Selected row | BI Round 2: "a solid orange band". | `primary/soft` + 2 px primary edge. (R02; DR §10) |
| 11 | Yellow | BI: "one highlight per screen". | Needs-you only, `#EDE54A`, at most one per screen. (DR §2; TP) |
| 12 | Baseline grid | VS: trim text to cap height and baseline (`text-box-trim`); every baseline on the grid. TP originally: baseline 98%+. | Option A: measure text boxes; grid applies to reading text only. (DR §10; TP as amended) |
| 13 | Focal point | VS: "one focal point per viewport"; "one very large element per screen". TP originally: exactly one focal point. | Content is the focal point in product UI; the single-focal count is for marketing pages only. (DR §10) |
| 14 | Spacing base | VS Direction A: 8 px base with jumps to 96. | Multiples of 4. (VS, Chosen direction; R01–R03) |
| 15 | Stone scrim | DR §10 first bullet: stone at 50% reads muddy, "try about 32% or a per-theme alpha". | Done: stone alpha 0.64. (R03; DR §10, run 03 bullet) The first bullet is stale. |
| 16 | Phone chat bottom | R01 fix 12: fold the status strip into the composer row while typing. | Tab bar minimizes to the active tab; status strip joins the bottom row. (R03 fix 12) |
| 17 | Title on phone forms | R01 fix 5: use the title role in the Sheet Header. | Phone top-bar titles use subtitle 18/28. (R03 fix 5) |
| 18 | Title-to-chip gap | R01 fix 4: titles sit 4 px above chips. | A misreading. It is 23 to 24 px; no change. (R03 fix 4) |
| 19 | Density meter | R01: color distance from the ground; hot spots counted on headings. | APCA Lc ÷ 106 against the local background; headings, hero numbers, guarded needs-you and the single primary action excluded. (TP) |
| 20 | Per-product color or state color | BI open question. | Answered: both. Identity color per app, plus global `needs-you` and `critical` state roles. (DR §2) |

### 14.2 Contradictions inside the winning sources

1. **"Validation has not been run on the new screens"** (DR §10, last line) sits beside "all four dimensions now pass on all 276 screens". Which screens are "new" is not said; the line follows the desktop status-column change. Assume desktop list rows changed after run 03 are unverified.
2. **Is 6 px on the spacing scale?** R02 sets a 6 px title-to-meta gap (Plain meta). R03 converts 2 and 6 px overline gaps to 4. The allowed steps are never listed.
3. **meta and folio sizes.** DR §3 gives none; R02 says 12/20. VS draft said 13/20 for meta.
4. **display 72/68** has a line height smaller than its size. It is written that way in DR §3 and R02; confirm it is intended.
5. **Role count.** DR §3 says 23; the list reaches 23 only by counting body strong and ui emphasis as roles.

### 14.3 Open questions (undecided or not written)

**Color**
- Lockdown hues (green 152, steel blue 245) are a proposal, unconfirmed. (DR §2)
- Lockdown green reading as "success"; Synapse magenta near critical red. No mitigation decided. (DR §2)
- Lightness/chroma per role, success and warning roles: not specified.
- Which color and motion is "the AI signal" under Industrial Spec: presumably the app secondary; not stated.

**Layout**
- Breakpoints, tablet behavior: not specified.
- Phone grid (columns, margins); current desktop grid: not specified.
- Full spacing-step list: not specified.
- Sidebar, panel and rail widths: not specified.
- Density modes (comfortable/compact) and which app needs compact first: open. (UX)
- Per-theme density budgets and a per-screen object budget: open. (TP)

**Patterns**
- Where the account/vault/workspace switcher sits in the top row. (DR §5 vs §6)
- Sheet detents, dismissal, dialog sizing, focus management.
- Multi-select and bulk actions.
- Form validation, error message placement and copy.
- Toasts; Banner variants.
- Undo window and scope.
- Search results layout.
- Quick-create menu contents per app.
- Keyboard shortcuts, focus-ring style (corner brackets are a BI proposal only).
- Non-gesture alternatives for each gesture; swipe thresholds; haptics.
- Whether artifacts or side panels are a core Unicron pattern or app-level. (UX, Open questions) DR §7 defines it for Warpcore only.
- Which of the nine proposed AI-layer components are in scope. (UX)

**Motion**
- All durations and easing curves except the superseded 120 ms loader beat.
- Rules for when type may move. (BI)
- Motion has never been tested. (R01; R03)

**Brand**
- Voice and tone: not written.
- Real app icons (letter placeholder for now). (DR §5)
- A custom or licensed display face. (BI)
- Whether Vale borrows from Tactile craft. (BI)
- Crosshair/register-mark signature, corner brackets, segmented progress rules: BI proposals, not confirmed.

**Validation**
- Who judges the rubric: Sean, a second model, or both. Claude alone so far. (TP; R03)
- Where the render pipeline runs (Synapse or standalone). (TP)
- Column alignment has no grid to test against. (R01)
- The accent ceiling (10%) and the neighbor radius (96 px) are run thresholds, not written into the plan's checks.
- R03's proposal to accept search screens and collapsed/swipe states as focal exceptions was overtaken by the content-first rule; the three screens it wanted fixed (Warpcore Review diff, Rail, Artifact full screen) have no recorded outcome.

**Housekeeping**
- No index frame per Figma page; frame names are ordered instead. (DR §10)
