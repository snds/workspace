---
title: Unicron 1.0 — questions for Sean
type: open-questions
status: Active
date: 2026-11-14
related_projects: [29-unicron, 24-vale, 26-synapse, 28-lockdown, 32-warpcore]
---

# Unicron 1.0: questions for Sean

_By Claude Fable 5.2 · Claude Code (cloud), 2026-11-14. The docs and release-prep step wrote this.
It merges every "question for Sean" and every flagged exception from the 22 build hand-offs, the
two review-fix passes, and [contract section 9](unicron-contract.md#9-for-sean-choices-made-here-that-are-not-in-the-decision-record).
Duplicates are folded into one line._

**Nothing here blocks the build.** Each line says what was built, and the other way it could go.
If you agree with what was built, you do nothing. If you want the other way, say the number.

**How it is laid out.** One numbered list, in five groups:

1. Theme model and core rules (1 to 14)
2. Contrast and accessibility, with the measured numbers (15 to 34)
3. Components and states (35 to 92)
4. Icons (93 to 101)
5. Release (102 to 115)

**Start with these nine.** They change the most, or they touch a rule you wrote.

- **1 and 2:** four app names, and a calendar part, now live in the core. Your rule says the core
  stays generic.
- **15 and 16:** Figma's text colours have no room to spare. 330 measured pairs sit just under
  their contrast floor, all listed, none hidden.
- **17:** on graphite, a field's focus border and error border are under the 3:1 that the
  accessibility standard (WCAG) asks for.
- **6:** stone scrims are now the full 64% Figma draws. The contract had said about half of that.
- **35:** hover, pressed, focus, disabled and loading are not drawn in Figma. Every one is a
  proposal.
- **102:** both packages go to 1.0.0.
- **103:** the stylesheet grew by half. Warpcore's 25 kB budget cannot hold.

The code and docs are on [snds/unicron#96](https://github.com/snds/unicron/pull/96). Where a line
names a doc, it is in that pull request.

---

## 1. Theme model and core rules

1. **App names in the core.** Built: four theme files (`warpcore`, `vale`, `lockdown`,
   `synapse`) in `@unicron/tokens`, because Figma's `Unicron / Theme` holds all eight modes, and
   one contrast check can then measure every app. This bends principle 1 ("Core stays generic").
   The principle's text is unchanged; the docs say plainly that it is bent. Other way: each app
   declares its two hues in its own layer, and the contrast check runs in four repos.
2. **`CalendarEvent` in the core.** Built: it is a core component, because it is on Figma's
   `Unicron / Components` page. Only Vale has a calendar, and the name carries a domain noun,
   which the contributing rules say core declines. Other way: move it to Vale's own layer.
3. **The 1.0 components skipped the promotion loop.** Built: about 60 new components were seeded
   from your design direction and the Figma file, with no app pull request and no analytics
   record. Each file's header says so, and the promotion log has a row for each group. Principle
   3 says a component is promoted only after it repeats. Other way: none for 1.0; after 1.0 the
   loop applies again. Worth a look later: any part that only one app ends up using.
4. **The default theme.** Built: with no `data-theme`, an app gets Warpcore's colours (Figma's
   default mode). Other way: no default, so a missing attribute shows at once.
5. **Scrim as one role and three knobs.** Built: `surface-scrim` is the colour; how much shows is
   a knob for a sheet, a dialog and a menu. Other way: three colour roles.
6. **Stone scrims at 64%.** Built: on stone, every layer dims by the role's own 64%, as every
   stone frame in Figma draws it. The contract (1.5) and rules.md (2.6) said about 32%, 38% and
   20%. The first build followed them and a reviewer measured it against Figma. Other way: the
   lighter stone scrim. The contract and rules.md still hold the old numbers; they need a
   correction either way.
7. **The old colour ramps stay.** Built: `--g-neutral-*` and the accent ramps keep their names and
   values, because Vale and Lockdown alias them. They are not tinted by the app. Other way:
   remove them in a later major, once no app reads them.
8. **Lockdown's live colour.** Built: steel blue (hue 245), as Figma has it. Your decision record
   marks it "proposal, unconfirmed". Other way: your pick.
9. **Width classes.** Built: under 600 is the phone chrome; 600 to 1023 is the desktop shell with
   one column; 1024 and up is list and detail side by side. The sources name only 390 and 1440.
   A phone on its side (844 wide) gets the short-screen layout, not the 600 one. Other way: other
   breakpoints.
10. **"Response strong" is not a 24th type role.** Built: bold text in a model's reply is the
    response size (17/28) in the strong weight, inside `Prose` only. Warpcore asked for a role.
    Other way: add it to Figma and to the role set.
11. **Sans number roles use proportional figures.** Built: `number-hero`, `number-metric` and
    `number-index` use Geist's proportional figures, as Figma draws them ("145" is 71px wide; 77
    with tabular figures). The contract (section 2) asked for tabular. Other way: tabular
    wherever a number can change.
12. **Two type roles carry a default colour.** Built: `type-overline` and `type-meta` take the
    label ink unless a colour class is on the same element. In Figma no text style has a colour.
    Other way: no role sets a colour, and every use adds its own.
13. **Counts read `12`, not `012`.** Built: the cross-app decision (section 13) says two digits
    (`07`, `12`, `248`). Every Figma sidebar writes three (`012`). Other way: three digits, as
    Figma.
14. **A plain-CSS page follows the browser only when asked.** Built: in `plain.css` (for
    Lockdown's extension frames), a root with no class is stone; `class="system"` follows the
    browser's light or dark setting. Other way: follow the browser by default.

## 2. Contrast and accessibility

The check measures every pair a component paints, in all 8 modes. "Lc" is the APCA contrast
number (higher is easier to read). The floors are yours: body 90, secondary 75, labels and
coloured text 60, large display 45, text on a fill 75, a solid shape 30.

Today: 2,916 measured pairs pass. **330 pairs in 76 recipes miss, and are listed by name.** None
is a colour an agent chose: each is Figma's own value. The full table is in
[02 · Tokens → Exceptions](https://github.com/snds/unicron/blob/claude/keen-ritchie-q2hgb2/docs/02-tokens.md#exceptions-figma-values-under-a-floor).

15. **Text colours have no room to spare.** Figma solved each text colour against the page
    ground, right at its floor. On any surface a little closer to the text, it lands just under.

    | What | Where | Measures | Floor |
    |---|---|---|---|
    | label text on a raised surface (a placeholder) | graphite | Lc 59.3 to 59.6 | 60 |
    | label, identity and live text on a selected row | both | Lc 56.5 to 59.9 | 60 |
    | body text on a selected row, and on the critical tint | stone | Lc 85.1 to 87.5 | 90 |
    | identity, live and critical text on a raised surface | graphite | Lc 59.0 to 59.97 | 60 |
    | critical text on the critical tint | graphite | Lc 58.2 | 60 |
    | identity display text on a raised surface | vale, lockdown, synapse graphite | Lc 44.0 to 44.6 | 45 |

    Built: the values are unchanged and each miss is a named exception. Other ways: (a) give the
    label and the coloured text roles about 3 Lc more on graphite in Figma, which clears most of
    the list in one change; (b) accept the misses; (c) lower the floors.
16. **Hover and pressed push text under its floor.** The proposed washes (6% and 10% of ink) take
    text up to Lc 16.2 under, in many modes. Body and secondary text would hold under a 4% hover.
    Label text on graphite holds under no wash at all. Built: reported, not blocked. Other way:
    a lower floor for a passing state, or lighter washes.
17. **Focus and error borders on graphite are under 3:1.** A field's 2px focus border (identity
    colour) and its error border (critical) measure 2.59:1 to 2.97:1 on graphite. WCAG 1.4.11
    asks for 3:1. The same edge on an invalid button, switch or checkbox. Built: Figma's colours,
    reported. Other way: a lighter identity and critical fill on graphite, or a different border
    colour.
18. **A field's resting border is a hairline.** It measures 1.26:1 to 1.43:1. Before 1.0 the
    check held it to 3:1. Built: as drawn; the field is found by its raised fill and its text.
    Other way: a stronger resting border.
19. **Solid fills on graphite are quiet.** The identity fill and the critical fill measure
    Lc 16.7 to 26.8 against the page and raised surfaces; progress cells too. The floor for a
    solid has been 30. Built: reported. Other way: keep 30 and lighten the fills, or drop the
    floor for solids. Related: should a countdown's last ticks be the critical text colour on
    graphite, where the critical fill is hard to see?
20. **The yellow on stone has no lightness contrast.** As a shape on stone it measures Lc 0.0 to
    11.9 (floor 30). A block reads by its hue and its dark text. A small mark does not. Built: a
    small needs-you mark gets an ink hairline round it, and `attention` text is amber on stone.
    Other way: a darker yellow on stone.
21. **Body and secondary text on stone are too close.** Lc 9.6 to 9.8 apart; the floor is 10.
    Built: reported. Other way: move one of them in Figma.
22. **Look-alike colours.** Measured as a distance (under 0.05 two colours read as the same):
    Lockdown's selected row and the success tint on graphite are 0.007 apart. Synapse's selected
    row and the critical tint are 0.033 apart on both grounds. Synapse's identity fill and the
    critical fill are 0.12 apart. Built: reported; and a diff's added line is a neutral wash in
    every app, so Synapse's added and removed lines read apart. Other way: move a hue.
23. **The red swatch is the critical text colour on graphite.** `swatch-01` is `#FF9F97`,
    critical text is `#FF978A` (0.020 apart). Built: kept, because a calendar's red is never an
    error. Other way: start the twelve hues 15° over, which moves the ochre nearer the yellow.
24. **Swatches read pastel on graphite.** They are solved to Lc 62 so they also hold as words.
    Other way: stronger colours, used as marks only.
25. **The faintest text has no target.** `text-faint` measures Lc 17 to 20 on graphite and 30 to
    45 on stone. Built: reported, and the docs say it is never the only way to read something.
    Other way: give it a floor.
26. **`warning` and `info` look different.** Built: re-picked so text on them holds Lc 75. On
    stone, warning is a dark ochre with white text, not a bright amber with black text. Other
    way: keep the old look and accept Lc 62 and 72.
27. **Live text on its own wash.** Lc 55.6 to 58.6 (floor 60). The 14% wash is the contract's.
    Other way: a lighter wash.
28. **Three more near misses.** A label on a pressed solid button (80%) is Lc 72.6 to 74.5 on
    Vale and Lockdown stone (floor 75). A current float button, pressed, is 68.2 to 68.4 on
    graphite (75). Body text on a diff's added line is 84.0 to 84.4 on stone (90). Built:
    reported.
29. **Squeezed tabs on a very short screen.** At 667 × 320 with four tabs, the vertical tab bar
    shrinks so the create button stays on screen. The tabs are then 25 to 31 tall, under the
    44px touch floor. Other way: scroll the bar, or drop a tab.
30. **A key hint is not in the control's name.** Built: the Search item's `/` rides in
    `aria-keyshortcuts`, so the name stays "Search". One screen reader (NVDA) reads that less
    reliably than the others. Other way: "Search, shortcut slash" in the name.
31. **A button beside a tree item.** In an opt-in tree, an item's trailing action stays a button
    you can tab to. A strict checker says a tree may not hold one. Built: access first. Other
    way: move the action into a menu.
32. **Three places with no "disabled, and why" line.** `Select`, `NativeSelect` and `RadioRow`
    cannot stay focusable while refusing a change. Built: wrap them in a `Field` with the reason.
    Other way: build it later.
33. **Countdowns are not announced on a schedule.** Warpcore asked for 5 and 1 minutes left;
    Synapse for 60, 30 and 10 seconds. Not built. Also: a copied secret's countdown keeps its own
    announcement inside a frame, where the frame's single one covers only status lines and
    strips.
34. **Swipe rows do not mirror for right-to-left.** Leading is always the left. No app is
    right-to-left today.

## 3. Components and states

### States, everywhere

35. **States are a proposal.** Figma draws none. Built: hover is a 6% ink wash (a solid fill goes
    to 90%); pressed is 10% (80%); focus is one 2px ink ring, 2px clear; disabled is 50%; loading
    keeps the label and shows a spinner. Other way: your own values.
36. **A loading button is not dimmed.** Built: full strength, busy, and it keeps focus. Other
    way: dim it like a disabled one.
37. **"On" is inverted ink.** Built: a pressed toggle, a chosen segment, an active filter chip
    and a current float button are ink with the ground's colour on top, never the identity
    colour. Other way: the soft identity tint.
38. **A row's focus ring is inside the row.** Built: so a scroller never clips it. Other way: the
    standard ring outside.
39. **Disabled with a reason.** Built: a control that is off for a reason the person can fix
    shows the reason under it and stays reachable by keyboard. This amends the contract's plain
    50% rule.

### Controls and forms

40. **Checkbox.** Built: ink with a check. Vale's Notes frame draws a done item as an
    identity-coloured square with no check. Other way: Vale's frame.
41. **Radio.** Built: a square with an ink square inside. Other way: a round radio, as the one
    round control.
42. **Field labels are mono caps overlines, always.** Including a long one ("A new backup
    password (leave empty to keep the one you have)"). Other way: long labels move to the helper
    line.
43. **Read-only fields.** Built: no fill, a hairline, the value still selectable. Other way: the
    raised box with no focus border.
44. **Tabs.** Built: the default is a square segmented control in inverted ink; `line` is the Top
    Tab look. Other way: retire the segmented one.
45. **Spinner.** Built: one eased turn a second. Other way: a stepped turn, eight positions.
46. **Chip text.** Built: the caption role, as written (names are never forced to capitals).
    Other way: mono, like a label.
47. **Is a 24px icon button needed?** The smallest is 32. A chip's remove is its own 24px button.
48. **The long-press key.** Built: Shift+Enter, the context-menu key, or a right click. Other
    way: another key.
49. **Is a plain progress bar needed?** Figma draws only the segmented one. Built: both. Also:
    Warpcore's Spend frames draw the segmented bar 8 tall; the part has only the 4px one.
50. **Filter chip, square corners.** Built: square, as the contract settled. A trigger chip shows
    the pressed wash while its picker is open. Figma draws that chip inverted. Other way:
    inverted while open.
51. **Empty composer.** Built: Send is at full strength and does nothing, as Figma's one drawn
    state shows. The contract said dimmed. Other way: dim it.

### Layers

52. **Dialog close button.** Built: 44 (M), as every drawn dialog. The task text said 48 (L).
53. **Sheets are the raised surface.** Built: as drawn (sampled from the frames). The contract
    said the page ground.
54. **A plain bottom sheet's grabber.** Built: it shows but does not drag; only the adaptive
    sheet drags. Other way: make it drag, or hide it when it cannot.
55. **Dialog sizes are exact.** Built: a question is 480 whatever it holds. Other way: a range
    around each width.
56. **A dialog in a narrow window goes full.** Built: below its size plus 48, it takes the whole
    window, height included. Other way: full width only.
57. **Toasts.** Built: a column of three on a desktop, at the bottom left of the content; one at
    a time on a phone, in the status strip's slot. Other way: sonner's stacked pile; or always
    under the top row on a phone.
58. **Toasts and the strip.** Built: a toast waits while an undo strip is up. A needs-you strip
    never gives way: the toast sits under the top row. A critical strip is treated the same.
    Toasts already showing when an undo strip arrives move under the top row. Other way: they
    come down and show again after.
59. **The menu is 4px shorter than drawn.** Figma leaves 12 under the last row; the build has 8,
    which is what the Figma read-out gives as padding.
60. **The popover is 320 wide.** Figma's one popover (Warpcore) is 420.
61. **The cut-off text's full view.** Built: the tooltip's inverted look, at the pointer. Other
    way: Synapse's raised card look.
62. **A critical banner can be dismissed.** Built: any tone can. Other way: only `info`.

### Shell

63. **Scrubbing the tab bar.** Built: the section is picked when the finger lifts. Other way:
    switch live as it passes each tab.
64. **The vertical tab bar's tabs.** Built: 40, as drawn on the phone bar. Warpcore's brief
    counts 48.
65. **A minimized tab bar and the keyboard.** Built: one tab, arrow keys off, a second press
    goes back to the top. Other way: expand it when focus enters.
66. **The large page head's count.** Built: in the code-display role, as measured on Warpcore's
    desktop head. Is that the rule for every app?
67. **A critical status strip.** Built: it borrows the critical banner's look. Other way: a strip
    is never critical; use a banner.
68. **When the chrome comes back.** Built: it minimizes past 64px and returns only at the top.
    Other way: on any scroll up, as Safari's bar does.
69. **A phone in a browser, with no safe areas.** Built: the rows sit 16 from the top and the
    foot. Figma draws 52 and 36 with the status bar and home bar. Other way: match Figma even in
    a browser.
70. **Sidebar rail width.** Built: 48. Synapse's brief says 56.
71. **A side panel's rule.** Built: every column draws its rule. Synapse's frame shows none on
    its activity column.
72. **The status line's text.** Built: 4px under the centre of its 64px box, as the frames
    measure.
73. **Accounts as a radio group.** Built: the arrow keys switch the account as they move (the
    standard). Other way: move focus only, and Space picks.
74. **The sidebar between 1024 and 1099.** Built: it is a rail on list + detail screens and full
    on others, so it changes as you move between sections. Other way: a rail for the whole app at
    that width.
75. **Pull to refresh.** Built: it fires when you let go. Other way: as soon as the line is
    passed.
76. **Small phones in a browser.** At 375 × 553 or 360 × 560 (both browser bars showing), the
    frame cannot tell the phone from a folded Duo, and draws the side rail. Other way: none
    found; it needs a signal the browser does not give.
77. **Small differences from the frames, left as they are.** Vale's desktop list title is 4px
    low. Synapse's phone header is 12 low. Lockdown's desktop search field is 32 high. Warpcore's
    phone demo opens on Tasks, where Figma's first phone screen is Chat.

### Rows and data

78. **An overflow button on every phone row.** Built: always shown on touch, under the status.
    It costs a 32px control. Other way: swipe and long press only.
79. **A right swipe.** Built: the same rules as a left swipe (open past half; a full swipe runs
    it only when it can be undone). Other way: always run its one action.
80. **The needs-you swipe tile.** Built: it is for an approval, and only opens the review. Is
    that what it is for?
81. **Diffs.** Built: the path as typed, in mono (a path is case-sensitive); the `+` in ink, the
    `−` in critical. Figma draws the path in capitals and the `+` in the identity colour.
82. **Activity rows.** Built: 40 tall, as Synapse. Warpcore draws 32.
83. **Toggle Row.** Built: the rule on top, to match other rows; side padding only when asked.
    Figma draws the rule at the bottom and 16 at the sides.
84. **Field Row.** Built: its text action is body ink, except the Display size, which keeps the
    live colour as drawn.
85. **Metric, up and down.** Built: a direction only (a caret), never green or red, because
    spend going down is good and checks going down is not. Other way: a tone that says good or
    bad.
86. **The hero number's unit.** Built: on the number's baseline (your rule for mixed sizes).
    Figma bottom-aligns the boxes, which puts it 8px lower.
87. **A one-time code.** Built: a tile is 172 tall (on the 4px grid); Figma's is 170. On an item,
    the code is centred with no rule above, as drawn. Other way: left, in the value column.
88. **The needs-you block.** Built: it announces itself to a screen reader each time it appears.
    Other way: once a session. Its compact form has a 32px action in a 48 line. Other way: 40.
89. **A selected calendar event.** Built: it looks exactly like the "next" one, as Vale asked.
    Is that distinct enough?
90. **A selectable table.** Built: arrow keys move, Enter or Space choose. Other way: the row is
    chosen as focus moves.
91. **Message actions keep their row.** Built: hidden actions hold 36px under each message, so
    nothing jumps on hover. Other way: lay them over the message.

### Agents and security

92. **A group of calls, each with what was built first.**
    - Status orb: square marks, with round Carbon glyphs for queued, paused, done and stopped.
      Other way: square glyphs; or keep the orb as the one round mark.
    - Agent prompt words: "Deny" and "Allow once", the safe answer first and solid. Before:
      "Allow" and "Deny".
    - Agent prompt keys: Y and N by meaning; 1 and 2 no longer answer the defaults. Other way:
      digits by place as well.
    - Agent prompt countdown: the time only (`QUESTION // 28:14`). Warpcore's brief writes
      "denies in 28:14".
    - Secret field words: "Show" and "Hold to show", not Figma's "Reveal", so the visible word
      stays in the name the apps already test.
    - A field that reveals only while held has no Show row in its menu.
    - Closing a review denies, as before 1.0. Lockdown's brief wants closing to decide nothing;
      that is `dismiss="keep"`, opt-in.
    - The trust tier is a row in every review. Other way: only when it is not "Built in".
    - A live countdown inside a crown jewel loses its colour (the surface is inverted) and keeps
      its words.
    - A copy in a code's last 3 seconds takes the next code. This differs from 1Password and was
      already flagged.
    - The security set still draws its own Field Row and review frame. It reads the shared size
      and width knobs, so it cannot drift. The full swap needs five things added to the shared
      parts first.

## 4. Icons

93. **Mapping choices worth a look** (all in `codemod/MAPPING.md`, each with its reason):
    - `error` → `warning`. Carbon's own `error` is a slashed circle, which reads as "blocked",
      so `block` → `error`.
    - `snooze`, `timer`, `schedule` → `time`, as Figma draws them. Lockdown's Codes and Expiring
      views both get a clock.
    - `passkey` → `locked`, `credit_card` → `wallet`, `sticky_note_2` → `document`,
      `inventory_2` → `folder`, `shelves` → `user--avatar`, as Lockdown's frames draw them. Some
      pairs then share a glyph.
    - `pan_tool` → `stop-sign`; `front_hand` → `user--feedback`. Carbon draws no hand.
    - `wand_stars` → `bot`. No sparkle icons.
    - `unarchive`, `restore_from_trash` → `reset`.
    - `shield`, `security`, `verified_user` → `security`. Carbon has no plain shield.
94. **Eight names have no Carbon match:** `forward`, `person_off`, `unsubscribe`,
    `waving_hand`, `format_color_reset` (Vale), `foundation` (Synapse), `timer_off`, and
    `progress_activity` (which is the Spinner).
95. **`forward` for Vale.** A mail app needs it; Carbon has `reply` and no forward. Built:
    nothing in the core. Other ways: Vale registers a mirrored `reply`; or the core gains one
    drawn glyph (the contract says the core is Carbon only).
96. **`timer` and `snooze`.** Should they keep their own Carbon icons, not Figma's `time`? It
    would undo Lockdown's double clock.
97. **Icon size is fixed in px.** Built: 20 and 16, as attributes, so a control can size its own
    icon. Icons do not grow with the root font size. Other way: size knobs.
98. **The extras.** The curated set is 312 icons (Figma's 57, 8 the parts need, 195 the apps
    use, 52 extras); the data is 105 kB. Keep or cut the extras?
99. **Panel icons.** `left_panel_*` now draws arrows (`side-panel--*`); `right_panel_*` keeps
    Figma's `open-panel` glyphs. One family for both sides?
100. **Two icons asked for and not added:** `key` and `link--off` (Vale).
101. **Material names outside the code.** Lockdown's Rust templates and stored user templates
     carry 33 Material names. The codemod cannot reach them. `iconFromMaterial()` translates one
     when it is read. This is a Lockdown task. One doc line still says Material Symbols on
     purpose: the Android row of the risk-tier spec.

## 5. Release

102. **Version 1.0.0** for `@unicron/tokens` and `@unicron/ui`, in one major, with the icon
     codemod and a migration guide (`docs/07-migrating-to-1.0.md`). The three pending motion
     changesets fold into it. Other way: a 0.x release with the old names kept longer.
103. **The stylesheet grew.** `@unicron/ui/styles` is 249 kB (38.3 kB gzip) in a Vite app, from
     157 kB (25.5 kB). A lean entry gets a whole app to about 33 kB. Warpcore's 25 kB budget
     cannot hold. Your call: set the budget again, or cut further (a file per theme is not
     built).
104. **One new dependency: `qrcode-generator` 2.0.4** (MIT, no dependencies, no install script),
     for `QrCode`. It shows in Lockdown's lockfile. Lockdown itself passes its own grid from
     Rust and never runs it. Other way: copy an encoder into `@unicron/ui`.
105. **The toast module is a copy of sonner** with one step removed (the style tag it adds at
     load), so toasts work under Lockdown's strict policy. A check holds the copy to the
     installed version. Apps must import `toast` from `@unicron/ui`. Lockdown and Synapse import
     it from `sonner` today.
106. **Deprecated frame names stay for now.** `AppFrameNav`, `AppFrameNavItem` and
     `AppFrameNavEnd` still compile, as a plain row. When do they go: with 1.1, or once all four
     apps have moved?
107. **Not tested anywhere but Chromium.** Nobody has run this in WebKit (the Mac apps' web
     view), Safari, Firefox, on a real phone, with a screen reader, in forced colours, or right
     to left. Three things rest on reading alone: the scroll edge's mask, pull to refresh on iOS
     (which has no `pan-down`), and the diff box taking focus in WebKit.
108. **The analytics ratchet cannot run in these sessions.** CI runs it on the pull request.
     The old showcase page is gone, and with it every override the playground had; after the
     merge, lower the baseline with `pnpm ds:ratchet --update`.
109. **The contract and rules.md are out of date in four places.** The build followed Figma, and
     the promotion log records each: stone scrims (contract 1.5, rules.md 2.6); the active tab's
     icon is the identity text colour, not body ink (contract 9.9 and the Tab Bar row); menu
     rows are Nav Items (the overlays row); sheets are the raised surface. Say if you would
     rather keep the written rule in any of them.
110. **App names in the docs.** The docs name four consumers: Vale, Warpcore, Lockdown and
     Synapse, and say Vale "was called Mailbird". The repo map implies that rename; you have not
     confirmed it in this work. `CONTRIBUTING.md` also names Fontface as an app that installs
     the tarballs. That line was kept: is Fontface still a consumer?
111. **Licence files.** Both packages now carry a copy of the Apache licence, which their
     manifests already promised. `NOTICE` names Carbon, sonner and the Geist fonts (SIL Open
     Font License; installed as packages, not shipped here). The tokens package has no `NOTICE`
     of its own: does it hold anything derived from Mailbird or shadcn/ui that needs one?
112. **Two moving parts have no motion contract.** The tab bar's minimize and the pull to
     refresh run on the motion roles, but have no card in the Motion view and no browser check.
113. **The playground shows one theme at a time.** The light and dark columns side by side are
     gone; the bar switches the app and the ground. Enough?
114. **CI draws text a few px wider than these sessions.** The cause is not pinned down. The
     browser checks now pin gaps and heights, not text widths.
115. **Commit trailers differ.** The task text named "Claude Opus 5.5". The fix passes and this
     step ran on Claude Fable 5.2 and say so in their commits.

---

## Where the rest is

- The same job across the four apps: [cross-app-decisions.md → Questions for Sean](cross-app-decisions.md#questions-for-sean) (8).
- Each app's own questions: section 6 of `app-<name>-undrawn.md`.
- What was measured and how: the hand-offs in [orchestration/](orchestration/README.md).
