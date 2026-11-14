# Hand-off: shell-chrome (Unicron 1.0, round 2, shell stage 1)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-13._

**Branch** `wt/shell`, worktree `/home/user/wt/unicron-shell`, 5 commits on top of `5a7b148`
(the tip of `claude/keen-ritchie-q2hgb2` after the round-1 fixes). Nothing pushed. Working tree clean.

```
f81c588 PageHead test: a real Button in the actions slot
15338cb TabBar: tab colours answer on the fast role; folding away stays on the state role
1064884 Shell chrome: a swipe that lifts past the strip or the head still counts
9fbf945 Shell chrome: playground views, contrast recipes, Banner inks on the critical strip
6002bb7 Shell chrome: AppLockup, TabBar, Accessory, NavItem, TopTabs, Rail, PageHead, TopBar; FloatButton extended and mark
```

## 1. State in one screen

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test` | **Passes** (exit 0) in the worktree, **after a `pnpm --filter @unicron/ui build`** (section 5, item 1). Lint: the same 3 warnings as before. Vitest 44 files / 587 tests (was 36 / 490). Codemod 34/34. Contrast: 1329 gated measures pass, 261 named exceptions (none new), 13 new recipes. |
| Playground browser suite (`PW_PORT=<free> PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium pnpm --filter playground test:motion`) | **83 / 83** (the 9 new views mount with no page error). Use a free port: on 4417 another agent's preview server answered and the run tested its build. |
| My real-browser checks (Chromium, scratch script) | **27 / 27**: heights (tab bar 48, tab 40, strip 48, nav item 36, rail and collapsed nav item 48 × 56, top tab hit 48, indicator 2, lockup 48 with a 32 mark, live mark 8 × 8); slide-to-scrub picks on lift; arrow keys wrap; the focus ring on a tab is 2px solid; minimized bar 48 wide with one visible tab; the compact strip fills the row; minimize moves on `--motion-state` and snaps under reduced motion; tab hit area 44 on a touch phone; swipe up on a strip opens it (also when the finger lifts past the strip); switcher arrow keys; title roles 72/68, 48/48, 32/36. Script: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shell-chrome-work/verify.mjs` |
| `pnpm ds:ratchet` | Not run (cannot run here). Checked by hand: the views put no `className` on a system component and use no raw `<button>`/`<input>`; the components pass no `className` to `Button`. |
| Screenshots | 30, in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2/shell-chrome/`: 9 views × `warpcore-graphite`, `vale-stone` at 1440x900, and the 6 phone views (app-lockup, tab-bar, accessory, page-head, top-bar, float-button) at 390x844. Looked at each beside its Figma PNG and the app frames (section 7). |

## 2. What I built

All in `packages/ui/src/components/ui/`, each with a test file beside it. Knobs in
`packages/tokens/tokens/component/shell-chrome.json`, recipes in
`packages/tokens/scripts/recipes/shell-chrome.mjs`, views in `apps/playground/src/views/`.
Every part is controlled by props; nothing reads the viewport or the scroll, so the frame drives them.

### The mark (`rail.tsx`; contract 5.1b #7, plus the FloatButton ask from Vale NA3, Lockdown LA2, Warpcore NA1, Synapse SNA1)

One prop, `mark`, on `TabBarItem`, `TopTab`, `RailItem`, `NavItem` and `FloatButton`:

| `mark` | Draws | Joins the name |
|---|---|---|
| `12` or `{ count: 12 }` | the count, written as decisions §13 writes counts: `07`, `12`, `248`, `1,204`; at an icon's corner it stops at `99+` | "12", or `label` |
| `{ count: 1, tone: "needs-you" }` | the count on the yellow, in its own ink | "1 waiting on you", or `label` |
| `{ square: true, label: "Update ready" }` | a 6px square (ink; or the yellow inside an ink hairline for `tone: "needs-you"`) | `label` (required) |
| `{ keys: "/" }` | a `Kbd` (Vale NA2, Lockdown LA1: Search's key) | nothing; sets `aria-keyshortcuts` |

A count of 0 draws nothing. Placement is the host's: after the label in the folio role (NavItem), in
the overline role (TopTab), at the icon's top right (TabBarItem, FloatButton), under the icon
(RailItem). The mark is `aria-hidden`; its words are in the host's name. Exported helpers:
`NavMark`, `formatNavCount`, `resolveNavMark`, `nameWithMark`, `rovingTarget` (the arrow-key helper
the bars share), types `NavMarkProp`, `NavMarkTone`, `NavMarkResolved`, `NavMarkPlacement`.

### AppLockup (`app-lockup.tsx`, Figma 28:2297)

| Prop | Notes |
|---|---|
| `name` | As written ("Vale"); the wordmark sets capitals with CSS, so a screen reader reads a word |
| `initial` | Default: the name's first letter, upper case |
| `showName` | Default true. False hides the wordmark (`sr-only`), the name stays the accessible name |
| `mark` | The real app mark, in the 32px square instead of the placeholder |
| `render` | Base UI `useRender`: `render={<a href="/" />}` or a router link makes it the way home |

32px mark on the 2px corner, `primary-fill` with the initial in `type-subtitle` `primary-on-fill`;
wordmark `type-brand-wordmark` `text-body`; 10px apart; `h-control`.

### TabBar, TabBarItem (`tab-bar.tsx`, Figma 20:1657, 20:1656; 5.1b #11, #12)

| Prop | Notes |
|---|---|
| `label` | The bar's accessible name ("Sections") |
| `value`, `onValueChange` | Controlled |
| `onReselect(value)` | A second tap (click, Enter, Space) on the active tab. On a minimized bar the one visible tab is the active one, so this is also the way back to the top |
| `navigation` | `tabs` (default): a `tablist` of `tab`s, one tab stop, arrow keys move the selection (automatic activation), Home and End. `links`: a `nav` of links (`href` or `render`), `aria-current="page"`, arrow keys move focus |
| `orientation` | `horizontal` (fills the row: `grow basis-0`), `vertical` (a 48px column for short screens; the arrow keys go up and down) |
| `minimized` | Only the active tab, 48 wide (48 high when vertical). `flex-grow`, `flex-basis` and `gap` move on `--motion-state` / `--motion-ease-move`; the other tabs fade and leave the tab order; snaps under reduced motion. No scrub and no arrow keys while minimized |
| TabBarItem `value`, `icon`, `label`, `mark`, `href`, `render` | Icon only, 20px. `label` is the accessible name |

Raised surface, `rule-box`, 4px padding and gap, 2px corner, `h-control`. Tabs share the width and
fill the height (40); active = `primary-soft` with the icon in `text-body` (contract 9.9); resting
icon `text-label`; the contract's washes on hover and press; `hit-area` gives 44 on a coarse
pointer. **Slide to scrub:** a press that slides past `--c-tab-bar-scrub-slop` (8px) along the bar
becomes a scrub; the tile under the finger shows as active; the lift picks it (tabs: `onValueChange`;
links: the link is clicked, so a router link navigates); the click the lift makes is swallowed; a
cancelled pointer picks nothing. **Hidden** when it has fewer than two items (renders nothing).
Any number of tabs from two.

### Accessory (`accessory.tsx`, Figma 20:1713; 5.1b #5, Vale NA5, Lockdown LA7, Warpcore NA6, Synapse SNA7, SNA9)

| Prop | Notes |
|---|---|
| `tone` | `neutral` (raised, hairline, label meta), `live` (the 8px square live mark, live meta), `needs-you` (the yellow, its own ink, `on-needs-you`), `critical` (new: the critical Banner at strip size: `critical-soft`, a `critical-fill` inset edge, `warning--alt` in `critical-text`, body title, secondary meta) |
| `meta`, `title` | Overline and `ui`, one line each, cut with an ellipsis |
| `action` | A node, or `{ label, onClick, icon }` from which it draws a `Button size="sm"`: `secondary`, or `needs-you` on the yellow |
| `compact` | The form inside the bottom row: fills the row (`grow basis-0`), text cut, and an object action shows only as its glyph (`icon-sm`, named by `label`) or not at all |
| `onOpen`, `openLabel` | The text area is one button (never wrapping the action) that opens the strip's place; `openLabel` is its description |
| `onSwipeUp` | A swipe up past `--c-accessory-swipe-threshold` (24px), more up than sideways, watched until the lift anywhere on the page. Defaults to `onOpen`; with no `onOpen` it is also the text area's press, so it has a keyboard path |
| `onDismiss`, `dismissLabel` | A ghost close button at the end. **Ignored on `needs-you`** |
| `progress` | `{ value, max, segments = 10, tone }`: a segmented `Progress` along the bottom (16px in, 2px up), `aria-hidden` |
| `announce` | The one polite `role="status"` region. Default: the title. Put a stable sentence here so a ticking meta is not read each second |

48 high (`h-control`), 4 / 16 padding, 12 gap, 2px corner.

### NavItem, NavSection (`nav-item.tsx`, Figma 15:487; 5.1a, 5.1b #7, #8)

NavItem:

| Prop | Notes |
|---|---|
| `label`, `icon`, `index` | Label `type-label`; icon 20; index folio, `aria-hidden` |
| `mark`, `count` | The mark (count at the end, folio); `count` is shorthand |
| `current` | `primary-soft` tile, every part in `text-body`, `aria-current="page"` |
| `href` / `render` / `onClick` | A link with `href` or `render`, a button otherwise |
| `checked`, `onCheckedChange` | A checkable item: a 16px box before the icon (hairline in label ink; on = ink fill with the check; one-of-many = a square in the square). Role: `menuitemcheckbox` / `menuitemradio` inside `NavSection checkable`, `checkbox` elsewhere (Vale NA1's point: menu roles only inside a menu) |
| `level` | Steps in by `--c-nav-item-indent` (30px: icon + gap) per level |
| `expanded`, `onExpandedChange` | With a place to go: a separate trailing chevron button (`aria-expanded`, "Expand Folders"). Without one: the whole item is the disclosure, with a decorative chevron |
| `action` | One trailing control (a ghost icon `Button`). A mouse sees it on hover and focus, over the count; touch always sees it |
| `description` | A second line (caption, label ink; secondary on the current tile), tied by `aria-describedby` |
| `tone="critical"`, `toneLabel` | Critical ink and a 16px `warning--alt`; ", error" joins the name. On the current tile everything stays body ink (critical text there is under the floor); the glyph and the words carry it |
| `swatch` | 1–12: an 8px square of `--swatch-NN` in the icon's place (falls back to label ink until the swatch roles exist) |
| `disabled` | Half strength, `aria-disabled`, stays focusable so its `description` (the reason) is read; presses do nothing |

8 / 10 padding, 10 gap, 2px corner, 36 high with one line. Hover and pressed are the contract's
washes on the whole row; the current tile keeps its fill.

NavSection: `title` (overline, `text-label`), `count` (joined as ` // 04`, read as ", 4"), `action`
(beside the heading, kept out of its 16px line), `collapsed` (every item draws as a `RailItem`, its
label as the accessible name and a tooltip; the heading stays for assistive tech), `checkable`
(`multiple` / `single`: the list is a `menu`, one tab stop, Up/Down/Home/End). The group is a
`role="group"` named by its heading; the list is a `ul role="list"` (or `menu`). Items are 4px apart;
the space between sections is the sidebar's (Vale draws 28).

### TopTabs, TopTab (`top-tabs.tsx`, Figma 15:498)

TopTabs: `label`, a `nav`. TopTab: `label`, `index`, `icon` (16), `current` (`aria-current="page"`),
`mark`, `href` / `render` (a link). Row of icon, index (faint) and label in the overline role, 6px
apart; a 2px indicator 6px below, `primary-fill` when current, as wide as the row. 12px padding on
every side makes the hit area 48 without moving the drawn parts; tabs 8px apart. Hover and pressed:
the contract's washes, label and icon to body ink.

### Rail, RailItem (`rail.tsx`, Figma 44:106)

RailItem: `label` (accessible name and tooltip), `icon`, `state` (`default`, `active` with
`aria-current` (`true` unless you pass `page`), `live`), `mark` / `count` (optional), `liveLabel`
(default "live", joined to the name). 48 × 56 from knobs, icon over count 4px apart; active =
`primary-soft`, icon `primary-text`; live = icon and count in `secondary-live`. Rail: a vertical
`toolbar`, one tab stop (the active item), arrow keys and Home/End, 8px apart; `edge` (`right`,
default, or `left`) sends the tooltips away from the screen's edge. `railItemVariants({ state })` is
exported for parts drawn as one.

### PageHead (`page-head.tsx`; 5.1a, 5.1b #6)

| Prop | Notes |
|---|---|
| `title` | The page's `h1` |
| `overline` | Overline, label ink, 4px above the title |
| `size` | `lg` display (72/68), `md` display/compact (48/48, default), `sm` title (32/36) |
| `count` | On the title's baseline. A number is written per §13; a string is shown as given (`"/012"`). Folio; at `lg` the code/display role (measured on Warpcore's desktop head) |
| `meta`, `metaPosition`, `onMetaClick`, `metaLabel` | A fact in the folio role on the baseline (default) or on its own line under the title (`"below"`: Lockdown's desktop detail). With `onMetaClick` it is a button |
| `status` | A Badge after the title |
| `actions` | At the end of the head, bottom-aligned; they wrap under the title when the line is too short |
| `switcher` | `{ label, onSwipe, ...button props }`: the whole head is one button ("Personal, Switch workspace"), stretched over it under the meta and status; a chevron follows the overline. `onSwipe("next" / "previous")`: a sideways swipe over 48px (twice as sideways as down), not starting within 24px of the left edge, watched until the lift; ArrowLeft/ArrowRight do the same (`aria-keyshortcuts`) |
| `collapsed` | One small centred title (subtitle role) in a 48px line, still the `h1`, arriving on the existing `motion-pop` recipe. With a switcher the small title stays a button with its chevron |

### TopBar (`top-bar.tsx`)

`onBack` (a 48 neutral `FloatButton` `arrow--left`), `backLabel` ("Back"), `start` (another control in
its place: a form's close), `title` (subtitle role, centred whatever the ends hold, cut before it
reaches them; leave it out until the head has scrolled away), `titleAs` (`p` by default, `h1` for a
screen with no head), `actions` (up to two float buttons, 8px apart). 48 high.

### FloatButton (`float-button.tsx`, now mine; 5.1b #3)

Added `extended` (shows `label` as a mono caps word beside the glyph; same height, `px-4`, `gap-2`;
no tooltip, since the word is there; long press kept) and `mark` (at the glyph's corner, words in
the name). Nothing else changed; the existing tests pass unchanged.

## 3. Exports to add to `packages/ui/src/index.ts`

```ts
export * from "./components/ui/accessory"
export * from "./components/ui/app-lockup"
export * from "./components/ui/nav-item"
export * from "./components/ui/page-head"
export * from "./components/ui/rail"
export * from "./components/ui/tab-bar"
export * from "./components/ui/top-bar"
export * from "./components/ui/top-tabs"
```

`float-button` is already exported. `rail.tsx` exports `rovingTarget`; it is meant to be public (the
frame and other bars can share it), but export the file by name if you would rather not.
**Then change the 9 views to import from the root** (section 5, item 1):
`sed -i -E 's#from "@unicron/ui/(app-lockup|tab-bar|accessory|nav-item|top-tabs|rail|page-head|top-bar)"#from "@unicron/ui"#' apps/playground/src/views/*.tsx`
and merge the duplicate import lines that leaves.

## 4. Rows for `docs/03-components.md`

| Module | Exports | Family | Base |
|---|---|---|---|
| `app-lockup` | `AppLockup` (`name`, `initial`, `showName`, `mark`, `render`), `AppLockupProps` | Shell | div (useRender) |
| `tab-bar` | `TabBar` (`label`, `value`, `onValueChange`, `onReselect`, `navigation`: tabs, links; `orientation`: horizontal, vertical; `minimized`), `TabBarItem` (`value`, `icon`, `label`, `mark`, `href`, `render`), `TabBarProps`, `TabBarItemProps`, `TabBarNavigation`, `TabBarOrientation` | Shell · Navigation | tablist / nav, buttons or links (useRender) |
| `accessory` | `Accessory` (`tone`: neutral, live, needs-you, critical; `meta`, `title`, `action`, `compact`, `onOpen`, `openLabel`, `onSwipeUp`, `onDismiss`, `progress`, `announce`), `AccessoryProps`, `AccessoryTone`, `AccessoryAction`, `AccessoryProgress` | Shell · Feedback | div + Base UI Button, Button, Progress |
| `nav-item` | `NavItem` (`label`, `icon`, `index`, `mark`/`count`, `current`, `checked`, `level`, `expanded`, `action`, `description`, `tone`, `swatch`, `disabled`, `href`/`render`), `NavSection` (`title`, `count`, `action`, `collapsed`, `checkable`), their props types, `NavItemSwatch`, `NavItemTone`, `NavSectionCheckable` | Shell · Navigation | link or button (useRender); group + list or menu |
| `top-tabs` | `TopTabs` (`label`), `TopTab` (`label`, `index`, `icon`, `current`, `mark`, `href`/`render`), props types | Shell · Navigation | nav of links (useRender) |
| `rail` | `Rail` (`edge`), `RailItem` (`label`, `icon`, `state`: default, active, live; `mark`/`count`, `liveLabel`), `railItemVariants`; the mark: `NavMark`, `NavMarkProp`, `NavMarkTone`, `NavMarkResolved`, `NavMarkPlacement`, `formatNavCount`, `resolveNavMark`, `nameWithMark`; `rovingTarget` | Shell · Navigation | toolbar of Tooltip + Base UI Button |
| `page-head` | `PageHead` (`title`, `overline`, `size`: lg, md, sm; `count`, `meta`, `metaPosition`, `onMetaClick`, `metaLabel`, `status`, `actions`, `switcher`, `collapsed`), `PageHeadProps`, `PageHeadSize`, `PageHeadSwitcher`, `PageHeadSwipe` | Shell | h1 + Base UI Button |
| `top-bar` | `TopBar` (`title`, `titleAs`, `onBack`, `backLabel`, `start`, `actions`), `TopBarProps` | Shell | FloatButton |
| `float-button` (changed) | adds `extended`, `mark` | Action | as before |

For the conventions list: one `mark` prop on every navigation item (count per §13, square with a
label, key hint) whose words join the name; a gesture always has a key or a press (scrub = arrow
keys, swipe up = the strip's text area, switcher swipe = ArrowLeft/Right, long press = Shift+Enter);
a swipe watches its lift on the page; the chrome parts carry their own layout in their row (`grow`)
so apps put no `className` on them.

## 5. Requests to other owners

1. **Integrator (CI order).** The views import the new parts from their subpaths
   (`@unicron/ui/tab-bar`), because `index.ts` is not mine. The playground's `tsconfig` maps only
   the bare `@unicron/ui` to source; a subpath resolves through `dist`, so **`pnpm typecheck` fails
   on a checkout with no `packages/ui/dist`** (16 errors, checked by moving `dist` away) and needs a
   ui build first, as CI's `verify` job does not. Add the exports (section 3), then switch the view
   imports to the root with the `sed` line above; or add `"@unicron/ui/*": ["../../packages/ui/src/components/ui/*.tsx"]` to the playground's `paths`.
2. **Integrator / motion contracts (`lib/motion/contracts.ts`, the Motion view).** Contract §3 asks
   for a contract entry and a Motion card for new moving parts. I added **no new recipe class**:
   the tab bar's minimize is a Tailwind transition of `flex-grow`, `flex-basis` and `gap` on
   `--motion-state` / `--motion-ease-move` (the tabs: `opacity`, `visibility`, `flex-grow` on the same;
   colours on `--motion-fast`); the collapsed title uses the existing `motion-pop`. If you want the
   minimize gated by the browser check, add an entry like
   `{ id: "tab-bar-minimize", recipe: "TabBar minimized", properties: ["flex-grow","flex-basis","gap","opacity","visibility","height"], duration: "--motion-state", easing: ["--motion-ease-move"], frequency: "frequent", reduced: "Snaps.", reducedProperties: ["opacity"], exception: "Layout, not transform: the strip beside it takes the room the bar gives up." }` and a card that toggles `minimized`.
3. **Shell-frame (next in this worktree).** How the parts expect to be driven:
   - Phone bottom row: `FloatButton size="l"` search, `TabBar` (it fills: `grow basis-0`), `FloatButton kind="primary" size="l"` create, 8px apart. Scrolled: `TabBar minimized` and, after it, `Accessory compact` (it takes the freed room). Two bars at most.
   - Top row: `AppLockup showName={!scrolled}`, then `PageHead collapsed` as the centred small title (it is 48 high and centres itself), then the right `FloatButton`. Detail screens: `TopBar` and pass `title` once the head has scrolled away.
   - Sidebar: `NavSection`s of `NavItem`s, 28px apart; `NavSection collapsed` for the rail (items become 48 × 56 rail items). The Warpcore context panel rail: `Rail` of `RailItem`s.
   - Short screens: `TabBar orientation="vertical"` in the trailing column.
   - `onReselect` and the second-tap behaviour (back to the root, scroll to the top, fetch again) are the app's or the frame's to run; the bar only reports it.
   - Keyboard users on a minimized bar find one tab (arrows are off while minimized). Consider expanding the bar when focus enters it, or leave reselect as the way back.
   - `AppFrameNavItem` still exists in `app-frame.tsx` (the old capsule). Its job is `TabBarItem`'s now.
4. **Foundation.** `NavItem swatch` reads `--swatch-01` … `--swatch-12` (contract 5.1b #55), with a
   label-ink fallback until they exist. If the roles get other names, tell me (or the frame agent)
   and the static class map in `nav-item.tsx` changes.
5. **Primitives.** Accessory progress passes a Progress `tone` per strip tone; there is no neutral
   Progress tone yet (5.1b #29 adds one). A neutral strip's bar takes Progress's default for now
   (live, for segmented).
6. **Tokens (contrast).** Every new exception needs a SUMMARY row in `contrast.mjs` (yours). I added
   none: the pairs that only the chrome paints are measured in `recipes/shell-chrome.mjs` and all
   pass; every other pair the chrome paints is exactly a core pair (same paint, same stack, same
   numbers), listed in that file's exported `sameAsCore` with the core recipe that measures it.
   The misses among them (marked `*`) are already named exceptions in the core. If you would rather
   each component carried its own rows, the list there is the exceptions block to paste, with the
   SUMMARY ids to add.

## 6. What breaks for the apps

Nothing that exists changes, except FloatButton gaining two optional props. The new parts replace
patterns the apps built themselves: their own nav items and page headers, `AppFrameNav`/
`AppFrameNavItem` as the phone tab bar (the frame stage retires those), Vale's and Lockdown's
`--c-nav-*` knobs. Counts are now written as decisions §13 says (`12`, not the frames' `012`):
an app that typed `"012"` passes the number.

## 7. Against Figma: what still differs, and why

Looked at every screenshot beside `shots/unicron/<component>.png`, the contact sheet, and the
phone list, scrolled (`states-02`) and desktop frames of all four apps.

| Part | Matches | Differs, and why |
|---|---|---|
| AppLockup | 32 mark, initial, wordmark, 10 gap, 48 | Width hugs (Figma's 120 is the drawn frame). The wordmark is upper-cased by CSS from `name` (Figma types capitals) |
| TabBar | 48, raised, hairline, 4/4, active tile and body icon | No labels (Figma's Dock Tab default shows them; the note says phones hide them, and the labelled tab does not fit). Any number of tabs from two. The minimized form is the `states-02` boards' 48 square with the 40 tile. The vertical bar's tabs are 40 squares (136 for three); Warpcore's brief counts 48 each (144): I kept the drawn tile |
| Dock Tab marks | — | Not drawn anywhere: the corner count and the square are my drawing (an overline-high ink box, the yellow for needs-you) |
| Accessory | 48, 4/16 padding, 12 gap, tones, the 8px live mark, the S action | `critical` is not drawn: it is the critical Banner's look. The progress bar's place (bottom edge, 16px in, 2px up) is not drawn. Specimens are 384 wide (Figma 358): the page column |
| NavItem | 36 high, 8/10, 10 gap, inks per state | Counts per §13 (`12`, Figma `012`). The check box, the tree chevrons, the trailing action, description, swatch and the critical glyph are not drawn |
| TopTab | Row, 6 gap, 2px indicator, inks | The 12px padding (the hit area) is mine; Figma has none |
| RailItem | 48 × 56, inks per state | A square mark sits where the count goes (not drawn) |
| PageHead | Overline 4px over the title; md 48/48; lg 72/68 with `/012` in code/display (measured on the Warpcore desktop frame: 36px mono, 25.9px advance); sm 32/36; side meta on the baseline; Lockdown's desktop meta under the title | Not a Figma component; built from the frames. `type-title` balances its lines, so "Migrate vault / login to OPAQUE" breaks where the frame breaks "Migrate vault login to / OPAQUE" (the style agent's `text-wrap`) |
| TopBar | 48, back 48 at the start, two actions 8 apart | Not a component in Figma |
| FloatButton extended | Same heights and fills | Not drawn: a word in the Button label role, 16px padding |

## 8. Decisions no source states (proposals)

1. **One home for the mark**: `rail.tsx` (I own no shared file); `NavMark` and its helpers are public.
2. **Mark drawing**: a neutral corner count is an inverted ink box (as a current float button), a
   needs-you count is the yellow with its ink; squares are 6px (the unread mark's size); a needs-you
   square has an ink hairline so it shows on stone. A count of 0 draws nothing.
3. **Mark words**: a count says the number unless `label` says more; a needs-you count says "{n}
   waiting on you"; a square must have a `label`.
4. **TabBar semantics**: tabs by default (a tablist with automatic activation, which is the arrow
   keys' scrub), links as an option. A scrub commits on lift, not as the finger passes each tab.
   Arrow keys are off while minimized.
5. **Minimize motion**: `flex-grow`/`flex-basis`/`gap` on `--motion-state` (layout, so the strip
   beside it can take the room). Reduced motion snaps (the stylesheet's rule).
6. **Accessory**: the text area is a button only when it opens something; the strip is not itself a
   live region (a ticking meta would be read every second), one sr-only `role="status"` is.
   `critical` = the critical Banner's inks. The progress bar sits on the bottom edge.
7. **NavItem**: a link with `href`, a button otherwise; `checked` uses menu roles only inside a
   checkable NavSection, `checkbox` elsewhere; the trailing action shows over the count on hover for
   a mouse and beside it on touch; the disclosure chevron trails (so icons stay in one column); on
   the current tile a critical item is body ink plus its glyph.
8. **NavSection count** is joined into the overline as ` // 04` (as the sidebars draw `APPS // 04`).
9. **PageHead**: `lg` count in code/display (measured); actions bottom-aligned and wrapping under
   the title; the switcher is a stretched button over the head (an `h1` cannot sit inside a
   button); swipe to the left = next.
10. **TopBar title** is a `p` by default (the page head below is the `h1`).
11. **Knobs**: sizes that are Figma fixed sizes with no variable (mark 32, live mark 8, rail 48 × 56,
    square 6, corner count height 16, indent 30) are knobs; behaviour distances (scrub slop 8,
    strip swipe 24, head swipe 48, edge 24) are knobs read at the press with fallbacks, as the float
    button's long press does.

## 9. Not done, or not verified

- **Not verified on WebKit, Firefox, a real phone, forced colors or right-to-left.** Everything I
  use is supported in Safari 16 (`:has()`, `color-mix`, pointer media queries, `touch-action`), but
  nobody has looked. The swipe and scrub were driven with a mouse in Chromium and with jsdom events.
- **Not run**: `pnpm ds:ratchet`, the `design-detect` job, `pnpm install --frozen-lockfile` (no
  dependency change), `pnpm -r pack --dry-run`.
- **Swatches** show the label-ink fallback in my pictures; the real colours arrive with the foundation.
- **Lockdown LA6 (pull to refresh), SNA6 (NavSection as a full tree with → and ← keys), LA8, the
  Toaster asks**: not mine or not in 5.1b; not built. `level` + `expanded` give the look and a
  disclosure button, not tree keyboard semantics.
- **The frame is not built** (the next agent's): nothing drives `minimized`, `collapsed` or
  `showName` from a real scroll yet; the views use a switch.
- **No motion contract entry** (section 5, item 2).

## 10. Questions for Sean

1. Counts: the frames draw `012`; cross-app decisions §13 says `12`. I followed §13. Keep?
2. A scrubbing finger: pick the section on lift (built), or switch live as it passes each tab?
3. The vertical (short-screen) tab bar: 40px tabs as drawn on the phone bar (built), or 48 as Warpcore's brief counts?
4. On a minimized bar, should the keyboard expand it (or keep the arrows working)?
5. `PageHead size="lg"`: is the count in code/display (as measured on Warpcore's desktop head) the rule for every app's large head?
6. The critical status strip borrows the critical Banner's look. Right, or should a strip never be critical (a Banner instead)?
