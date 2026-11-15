# Hand-off: u2c-shell (Unicron 1.0, round 2 late additions, lane c-shell: C1 to C9)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14._

**Branch** `wt/shell`, worktree `/home/user/wt/unicron-shell`, 4 commits on top of the merged round 2
(`e03fa03`). Nothing pushed. Working tree clean.

```
9e14a8e Fixes the late-addition screenshots showed: a visible mark on a current float button; toast width in a pinned desktop frame
29838b9 Playground: views and browser checks for the shell's late additions
e194f53 Shell late additions C5-C9: strip and toasts, one polite region, shrink order, pull to refresh
12f63de Shell late additions C1-C4: one mark on FloatButton, the key hint, real roles and tree keys for the nav
```

## 1. State

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test` | **exit 0** on the final tree. Lint: the same 2 old warnings (`run-trace.tsx:97`, `agent-prompt.tsx:326`), none new. lint:tokens: 287 tokens, 224 files no colour literals, 121 no motion literals. Contrast: 2844 gated measures pass, 330 named exceptions (unchanged; no new exception). Vitest **101 files / 1205 tests** (was 100 / 1165). |
| Browser suite, all specs (`PW_PORT=4861 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium npx playwright test` in `apps/playground`) | **199 / 199** (was 182). 17 new, in `tests/shell-frame.spec.ts` (section 6). |
| Port check | 4861 was free before each run (`/dev/tcp` refused); Playwright started its own `vite preview` there from this checkout and stopped it. For a probe I started `vite preview --port 4862` myself; its listener's cwd was `/home/user/wt/unicron-shell/apps/playground`; I stopped it (both the npx wrapper and the vite child). 4861 and 4862 are free. The one preview still running on this machine (`:37385`, cwd `/home/user/wt/unicron-overlays/...`) is the c-parts agent's; I did not touch it. |
| `pnpm ds:ratchet` | Not runnable here. By hand: the new and changed views put no `className` on a system component and use no raw `<button>`/`<input>` (plain `div`/`ul` only; a `style` on a plain wrapper div sets one knob in the shrink view). |
| Screenshots | 42 in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2/u2c-shell/`, `warpcore-graphite` and `vale-stone`: nav-item, float-button, accessory, tab-bar, top-tabs, rail, app-frame-toasts, app-frame-shrink, app-frame-pull, app-frame-status-line, app-frame-sidebar, shell-vale, toaster at 1440x900; the phone ones (nav-item, float-button, accessory, tab-bar, app-frame-toasts, app-frame-pull, shell-vale, toaster) also at 390x844. |

## 2. What I built, per row

All in `packages/ui/src/components/ui/`. One new file: `app-frame-pull.tsx` (+ test). Knobs in
`packages/tokens/tokens/component/shell-frame.json`.

### C1 FloatButton mark (`float-button.tsx`, the mark in `rail.tsx`)

`FloatButton mark` was already the shared one (5.1b #7, `resolveNavMark` + `NavMark` from `rail.tsx`);
nothing copied. Added: a key hint (`{ keys }`) works on it as on the nav items (C2), and on a
**current** (inverted) button a neutral mark takes the ground (`bg-background`) so it does not vanish
into the ink (found in the screenshots: the update square on a current Settings button was invisible).
Tests pin a count (`03`), a needs-you count ("2 waiting on you"), a square ("Filter on"), 0 draws
nothing, the current-button inks.

### C2 Kbd in the mark slot (`rail.tsx` and every host)

`mark={{ keys: "/", shortcut?: "Meta+K", label? }}`. **Joined by `aria-keyshortcuts`, not by
"shortcut /" in the name.** Why: the existing NavItem tests already pinned it; the name stays the
visible label, so a voice user says "Search" and the name is not padded with a bare punctuation token
("Search, shortcut slash"); `aria-keyshortcuts` is the ARIA property made for this and does not change
what a screen reader reads as the name. The cost: NVDA reads `aria-keyshortcuts` less reliably than
JAWS and VoiceOver (see section 9). New helper `markKeyShortcuts(mark, ...hostKeys)`, used by
`NavItem`, `TabBarItem`, `TopTab`, `RailItem`, `FloatButton` (before, only NavItem set it). After a
label (NavItem, TopTab) the keys draw as a `Kbd` in the mark slot; on an icon (FloatButton,
RailItem, a collapsed NavItem, TabBarItem) there is no room, so `NavMark` draws nothing there and the
host's tooltip shows the `Kbd` (`NavMarkTooltipKeys`). FloatButton joins its long-press keys after:
`aria-keyshortcuts="/ Shift+Enter"`. `shortcut` is the ARIA form when the drawn keys differ (`⌘K` →
`Meta+K`).

### C3 NavItem checked: real roles (`nav-item.tsx`) — amends 5.1a

| `NavSection checkable` | List | Item | Keys |
|---|---|---|---|
| `multiple` (calendars) | a `group` named by the heading, holding a `list` | `checkbox`, `aria-checked` | each its own Tab stop; Space toggles; arrows are left to the screen reader |
| `single` (accounts) | the `ul` is a `radiogroup` named by the heading (list items `role="none"`) | `radio`, `aria-checked` | one Tab stop (the checked one); ↑ ↓ ← → move **and choose**, wrapping; Home, End |
| none | — | `checkbox` | Space toggles |

No menu role anywhere in NavItem/NavSection. The look is unchanged (the square box, ink fill with the
check; a square in the square for a radio). Tests updated (the two `menuitem*` tests rewritten, not
deleted) and extended.

### C4 NavSection `tree` (`nav-item.tsx`)

Opt-in `tree` prop. The `ul` is `role="tree"` named by the heading (the outer group role goes, so the
name is not read twice); items are `treeitem` with `aria-level` = `level + 1`, `aria-expanded` when
they have `expanded`, `aria-current="page"` on the current place. One Tab stop (focused, else current,
else first). ↑ ↓ move without opening and stop at the ends; → opens a closed item, or goes to the first
child of an open one, nothing on a leaf; ← closes an open item, or goes to the parent; Home, End;
Enter is the item's own click (goes to its place; an item with no place opens and closes). In a tree
the chevron of an item with a place is a pointer-only `span` (`aria-hidden`, out of the tab order), so a
tree item holds no button. The app renders children after their parent, one `level` deeper, while
it is open (a hidden branch is skipped by the keys). Without `tree` a section stays a list of links,
whatever the levels (pinned by a test). In a collapsed (rail) section the tree is off.

### C5 Accessory (`accessory.tsx`)

Already built by shell-chrome as asked (text area = one Base UI button; action and dismiss are
siblings; no dismiss on needs-you). Tests now pin it: no `button` inside another in five forms
(open + object action + dismiss, open + node action, compact glyph action, needs-you, critical with
swipe only), a press on the action does not open, needs-you ignores `onDismiss`. New prop
**`countdown`** (seconds): drawn after the meta as decisions §13 writes it (`// 08 S`, `// 01:34`),
`aria-hidden`, so the open button's name does not tick.

### C6 Toaster in the strip slot (`app-frame*.tsx`, `sonner.tsx`)

The frame tells the Toaster two things:

- **The strip's state** (`AppFrameStripState`): `none`, `live-action` (a strip with an action: undo
  send), `live` (no action), `needs-you`. `AppFrameAccessory` registers it while it shows
  (`stripStateFor(tone, hasAction)`; neutral counts as `live`, **critical as `needs-you`**). The
  frame root shows it as `data-strip`.
- **Where to stand**, as CSS variables on the frame root, measured off the frame's own box:
  `--frame-toast-left`, `--frame-toast-bottom`, `--frame-toast-top`, and on a phone
  `--frame-toast-width`. Phone: 16 from the sides, the strip's width, bottom = 8 above the bottom
  row's bar (the strip's slot), top = the top row's foot; no bottom row: 16 from the foot. Desktop:
  left = the content area's left edge, bottom = 24 above the foot (unchanged place: bottom left of the
  content; cap three unchanged).

The Toaster (`toastPlacementFor(phone, strip)`):

| Strip | Toast |
|---|---|
| none | in the strip's slot above the bottom row |
| `live` | in the slot; the frame hides the strip (`data-yield`, `invisible`, `inert`, `aria-hidden`) while toasts show, then it comes back. A strip already scrolled into the row stays (it is out of the slot's way) |
| `live-action` | **new toasts wait** (held in a queue per Toaster `id`, shown in order with their full time when the strip ends; `toast.dismiss(id)` takes a waiting one out; `waitingToasts(id?)` counts them). Toasts **already up** when such a strip arrives move under the top row for the rest of their time |
| `needs-you` | under the top row; the strip never gives way |

`Toaster` must sit **inside** the `AppFrame` to read this (outside, it behaves as before). A contained
frame (`contained`) is now `contain: paint`, so it is the box of its own fixed layers (its toasts).
In a window under 600 a desktop-layout frame keeps the toast's own width (sonner's phone rule would
size it from the content's left offset).

### C7 One polite region per frame (`app-frame.tsx`, `app-frame-context.ts`)

`AppFrame` renders one `sr-only` `role="status"` `aria-live="polite"` region
(`data-slot="app-frame-announcer"`). `StatusItem` and `Accessory` hand it their sentence
(`useFrameAnnouncement`) instead of each rendering a region; outside a frame they keep their own (a
standalone strip still needs one). Said: when the sentence changes; on arrival only for news (a
strip; a live, warning or critical StatusItem; any item with its own `announce`), so the screen's quiet
fact ("Synced // 09:16") is not read on every navigation. Sentences that arrive in the same tick are
said together, once each; a repeat of the region's last sentence is not re-read (so a strip that
remounts when it moves into the bottom row on scroll is not read twice). Countdowns and progress are
`aria-hidden` in both parts.

### C8 List + detail shrink order (`app-frame.tsx`, `app-frame-desktop.tsx`)

`shrinkFor({ width, gutter, sidebar, sidebarWidth, railWidth, sidebarGap, listMin, gap, detailMin })`
→ `none` | `rail` | `push`. Need = `--c-app-frame-list-compact` (320) + `--c-app-frame-split-gap`
(24, new knob) + `--c-app-frame-detail-min` (480) = 824 of content. At the expanded width, on a
screen that has both an `AppFrameList` and an `AppFrameDetail` (they register themselves): the
sidebar shows as its rail first (`frame.sidebarRail`; expanding it then opens the drawer, as at
medium, ⌘\ included); narrower still, `split` is false and the detail is pushed as at medium (its back
in the status line). The root shows `data-shrink`. With the default knobs and the 204 sidebar: full
from 1100, rail from 1024 to 1099; with no sidebar or a collapsed one, a push needs a narrower window
than 1024, so in practice `push` happens only when an app widens a knob (the view shows it with
`--c-app-frame-detail-min: 40rem`). Apps write no media query.

### C9 Pull to refresh (`app-frame-pull.tsx`, the columns)

`onRefresh` on `AppFrameList`, `AppFrameDetail`, `AppFrameColumn` (on a phone each is the frame's
main scroller while it shows; on a desktop it does nothing). Also exported: `usePullToRefresh(el, {
onRefresh, enabled })` for an app's own scroller, `pullOffsetFor`.

- Pointer events on the column. Starts only at scrollTop 0 and only when the first move (past
  `--c-app-frame-pull-slop`, 8) is down and more down than sideways; up, sideways or not at the top
  is the browser's (scroll, a row's swipe). At the top the column takes
  `touch-action: pan-x pan-down pinch-zoom` (`data-pull-ready`), so the browser gives a downward
  finger to the pull and keeps scroll and zoom.
- The content follows with `rubberBand()` up to `--c-app-frame-pull-max` (128); let go past
  `--c-app-frame-pull-threshold` (64 of finger travel) and `onRefresh` runs once; the content goes
  back on `--motion-state` / `--motion-ease-move`. A promise keeps the column `aria-busy` and blocks a
  second pull until it settles. The app shows its live status in the strip meanwhile (the view does).
- A mark in the gap under the top row: `arrow--down` short of the line, `renew` past it (body ink),
  `aria-hidden`.
- Reduced motion: the content does not move; the mark lays over the content's top (48 high, on the
  ground) and changes at the line.
- Scroll-minimize is untouched: the column never scrolls during a pull (browser test checks).
- WebKit (no `pan-down`): when the browser cancels the pointer for its own bounce at the top, the
  bounce is read instead (`scrollTop` below −64 runs it once). Not verified on WebKit (section 9).
- A keyboard user never needs it: every app keeps its plain "Check again" (decisions §8); the view
  shows one in the page head.

## 3. Exports to add to `packages/ui/src/index.ts`

**Nothing to add.** Every new name reaches the root through the existing `export *` lines
(`app-frame`, `float-button`, `nav-item`, `rail`, `sonner`); `app-frame.tsx` re-exports
`app-frame-pull`. New public names: `markKeyShortcuts`, `NavMarkTooltipKeys` (rail);
`shrinkFor`, `stripStateFor`, `toastPlacementFor`, types `AppFrameShrink`, `AppFrameStripState`,
`AppFrameToastPlacement`, `ShrinkInput`, `AppFrameRefreshProps`; `usePullToRefresh`,
`pullOffsetFor`, types `PullState`, `PullToRefreshOptions` (app-frame); `waitingToasts` (sonner).
Typecheck of `index.ts` passed (no `export *` name clash). Integrator: `./*` in `packages/ui`'s
`exports` would also publish `app-frame-pull` as a subpath; map it to `null` like
`./app-frame-context` if you want one way in.

## 4. Rows for `docs/03-components.md`

| Module | Exports (changed or new) | Family | Base |
|---|---|---|---|
| `rail` (the mark) | `NavMarkProp` `{ keys, shortcut?, label? }`; `markKeyShortcuts`; `NavMarkTooltipKeys` | Shell · Navigation | — |
| `float-button` | `mark` incl. a key hint (tooltip + `aria-keyshortcuts`); the mark on a current button takes the ground | Action | Base UI Button / Tooltip |
| `nav-item` | `NavSection checkable`: `multiple` = group of a list of `checkbox`es, `single` = `radiogroup` of `radio`s; `NavSection tree` (tree, treeitem, arrow keys); `NavItem level` is `aria-level` in a tree | Shell · Navigation | ul + link/button (useRender) |
| `accessory` | `countdown` (aria-hidden); `announce` goes to the frame's region inside an AppFrame | Shell · Feedback | div + Base UI Button |
| `app-frame` | `onRefresh` on `AppFrameList` / `AppFrameDetail` / `AppFrameColumn`; `usePullToRefresh`, `pullOffsetFor`; `shrinkFor`, `stripStateFor`, `toastPlacementFor`; the frame's polite region; `data-shrink`, `data-strip`; `--frame-toast-left/bottom/top/width` | Shell · Layout | div / section |
| `app-frame` (desktop) | `StatusItem announce` goes to the frame's region; `AppFrameSidebar` shows as its rail when a list + detail needs the room | Shell · Desktop | — |
| `sonner` | `Toaster` reads the frame (put it inside `AppFrame`); `waitingToasts` | Feedback | sonner |

Conventions to add: one polite region per frame (status parts never own a live region inside one);
toasts on a phone use the strip's slot and obey the strip; a pull is never the only way (keep "Check
again"); a key hint rides in `aria-keyshortcuts`, never in the name.

## 5. What breaks for the apps (changeset notes)

- **`NavSection checkable`**: `menu` / `menuitemcheckbox` / `menuitemradio` are gone. `multiple`
  items are `checkbox`es, each a Tab stop (no arrow keys); `single` items are `radio`s in a
  `radiogroup` whose arrow keys **choose** as they move (call `onCheckedChange` on each step). An app
  test that queried `menuitemcheckbox` now queries `checkbox` / `radio`.
- **`StatusItem` / `Accessory` inside an `AppFrame`** no longer render their own `role="status"`;
  the frame's one region speaks. A test that looked for a status inside the item should look at
  `[data-slot="app-frame-announcer"]` (after a tick). A neutral StatusItem without `announce` is no
  longer said on arrival, only on change.
- **`Toaster`** must be inside the `AppFrame` to take the strip's slot and follow the strip. At the
  app root (as the playground's own is) it keeps the old window-corner place.
- **The sidebar** shows as its rail on list + detail screens between 1024 and 1099 (default knobs),
  and its expand opens the drawer there.
- **`AppFrame contained`** is `contain: paint`: a fixed child is placed against the frame.
- `aria-keyshortcuts` now appears on TabBarItem / TopTab / RailItem / FloatButton that carry a key hint.

## 6. Tests

Unit (vitest): `nav-item.test` (radio group: roles, one Tab stop, arrows choose, wrap, Home/End;
checkboxes: each a Tab stop, Space; tree: roles, levels, ↑↓ stop at ends, → open / first child, ←
close / parent, Home/End, Enter, pointer chevron, no tree without the prop), `rail.test`
(`markKeyShortcuts`, keys at a corner), `float-button.test` (C1 marks, current inks, key hint),
`accessory.test` (no nested buttons in five forms, sibling action, no needs-you dismiss, countdown),
`sonner.test` (placement table; no strip; live yields and returns; live-action holds, then shows when
the strip ends; toasts already up move to the top; needs-you → top; dismissing a waiting toast;
desktop place, cap three, width rule), `app-frame.test` (`shrinkFor` at 1440, 1280, 1100, 1099,
1024, 944, 943 with full / rail / no sidebar and knob changes; the frame at 1440 / 1050 / widening;
no shrink without a detail; one region per frame; countdown hidden; said once and on change),
`app-frame-pull.test` (resistance and cap; touch-action at the top; past 64 runs once on lift and
busy until settled; short does nothing; up / sideways / not at top is not a pull; minimize untouched;
reduced motion; WebKit bounce; desktop has none; list and pushed detail each).

Browser (`tests/shell-frame.spec.ts`, Chromium): toast in the slot 8 above the bar, 16 in, the
strip's width; live strip hidden and the toast at its place; no toast while an undo strip is up; toast
just under the top row with a needs-you strip; desktop toast at the content's left, 24 above the foot;
the shrink view's three frames; the real Vale shell at 1440 / 1100 / 1099 / 1024; pull to refresh by
**real touch drags through Chromium's input pipeline (CDP)**: past the line (strip shows, `aria-busy`,
no minimize, content back), short of it, a scroll up, reduced motion.

## 7. Against Figma

Looked at every picture; beside `shots/unicron/nav-item.png`, `float-button.png`, `accessory.png`,
`tab-bar.png`, `rail-item.png`, `top-tab.png`. The drawn parts are unchanged: the nav item rows,
float buttons, strips, tabs and rail items match as the round-2 hand-offs describe (counts `12` not
`012`, decisions §13). Nothing in C1 to C9 is drawn in Figma: the radio/checkbox boxes keep
shell-chrome's look; the tree uses the drawn row with the indent knob; the toast, the pull mark and the
squeezed sidebar are built from the contract text and existing parts. Fixed from the pictures: the
invisible mark on a current float button; a pinned desktop frame's toast squashed in a phone window;
the pull view's frames not shrinking on a phone. Still differs, and why: in the needs-you case the
toast lies over the page head under the top row (that is the rule: the top is the free place); the
rail at 1024–1099 hides groups below the fold of a short frame (the rail's middle scrolls, as built).

## 8. Decisions no source states (proposals)

1. C2: `aria-keyshortcuts`, not "shortcut /" in the name (reasons in 2/C2). On an icon the key shows
   in the tooltip.
2. C3: a one-of-many row is a true radio group, so the arrow keys choose as they move (APG; same as
   `FilterChipGroup single`). Checkboxes are each a Tab stop with no arrow keys.
3. C4: no wrap at the tree's ends; RTL does not swap → and ←; a hidden branch is skipped; a trailing
   `action` in a tree stays a Tab stop (reachable by keyboard, though a button beside a tree item is
   not a child ARIA allows in a tree; I kept access over the validator).
4. C6: critical strips count as needs-you (never covered); neutral strips count as live (give way).
   Toasts already up when an undo strip arrives move under the top row rather than being taken
   down and shown again. The decision depends on the strip's state only, not on the scroll, so a
   toast never jumps when the page scrolls.
5. C7: arrival is said only for news; a repeat of the last sentence is not re-read; sentences in
   one tick are joined.
6. C8: applies only to a screen with a list and a detail mounted; `split-gap` is a knob (24) rather
   than the actual column padding (12 + 24).
7. C9: threshold measured on the finger's travel (64), not the content's (which moves less);
   fires on lift (Android's habit); in WebKit's bounce fallback it fires at the line (iOS's habit);
   no spinner: the app's strip is the status, as C9 says; the mark is a down arrow, then `renew`.
8. Knobs added: `app-frame.split-gap` 1.5rem, `pull-threshold` 4rem, `pull-max` 8rem,
   `pull-slop` 0.5rem.

## 9. Not done, not verified (plainly)

- **WebKit, Firefox, real phones, forced colours, RTL: not checked.** Chromium only. WebKit has no
  `touch-action: pan-down`, so on iOS the pull rests on the bounce fallback, which assumes WebKit
  reports a negative `scrollTop` for an element scroller during its bounce. I believe it does; nobody
  has seen it here. If it does not, the pull does nothing on iOS and "Check again" is the way.
- **Screen readers not run.** The frame region, the radio group, the tree and `aria-keyshortcuts` were
  checked by roles and attributes only. NVDA's reading of `aria-keyshortcuts` is weaker than JAWS's
  and VoiceOver's.
- A toast that `takeFocus` and had to wait takes focus when it finally shows (maybe much later).
  Not handled; an undo-send window is 10 s.
- With a keyboard up on a phone the strip and tab row hide; toast placement then is the frame's last
  measurement, not the keyboard's top. Not handled.
- Two Toasters in one frame, or one Toaster for two frames: not designed for (one per frame).
- The shell demos (`shell-*.tsx`) were not given `onRefresh`, the Search key item or the update mark:
  Figma does not draw them on those frames, and the demos are compared with Figma. The new views show
  all of it.
- No motion contract entry or Motion card for the pull (follow + snap back on `--motion-state`); see
  requests.
- No new contrast recipe: every pair the new parts paint is a core pair (label and body ink on the
  ground for the pull mark; the ground on ink for a mark on a current float button = the current
  button's own glyph pair).

## 10. Requests to other owners

1. **Integrator**: docs rows (section 4) and changeset notes (section 5); optionally map
   `./app-frame-pull` to `null` in `exports`; a motion contract entry for the pull, e.g.
   `{ id: "pull-to-refresh", recipe: "AppFrame column pull", properties: ["transform"], duration: "--motion-state", easing: ["--motion-ease-move"], frequency: "occasional", reduced: "The content does not move; the mark shows in place.", reducedProperties: [] }`.
2. **Overlays**: please re-read my edits to `sonner.tsx` (the hold queue, the frame read, the width
   rule) and `sonner.test.tsx`. The `toaster` view still sets `--frame-toast-*` by hand on a Stage; it
   could show a real frame now (`app-frame-toasts` does).
3. **Apps (all four)**: put `<Toaster />` inside `AppFrame`; keep a "Check again" next to any
   `onRefresh`; Vale/Lockdown pass `countdown` to the undo/reminder strips and `announce` a stable
   sentence; pass `{ keys: "/" }` on the Search Nav Item and `{ square: true, label: "Update ready" }`
   on the Settings float button (decisions §3, §6).
4. **Data-a**: a `SwipeRow` in a column with `onRefresh` gets the intersection of touch-actions at the
   top (`pan-down` only). Its horizontal swipe is JS either way, so it should be fine; worth a look on
   a device.

## 11. Questions for Sean

1. Accounts as a radio group: the arrow keys switch the account as they move (built, the standard).
   Or move focus only and Space picks?
2. Toasts already up when an undo-send strip arrives: move under the top row (built), or come down
   and show again after the strip?
3. Should a critical strip be treated like needs-you for toasts (built: never covered)?
4. C8 applies per screen: at 1024–1099 the sidebar is a rail on list + detail screens and full on
   others, so it changes as you move between sections. Keep, or make the rail the rule for the whole
   app at that width?
5. Pull to refresh fires on lift (built) or as soon as the line is passed (iOS's habit)?
