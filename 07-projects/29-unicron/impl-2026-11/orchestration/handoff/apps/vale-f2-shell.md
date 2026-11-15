# Vale f2-shell: the shell on Unicron's frame

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice f2 of the Vale rebuild. The shell is new at all three widths. Each section's own content keeps its old look inside it._

## Summary

- **Commit:** `dcb8341` "The shell on unicron's frame: sidebar, status line, the phone's floating rows, quick create (ADR-0083)" on `claude/keen-ritchie-q2hgb2` in `/home/user/Vale`, on top of `40504e7`. **Not pushed.**
- **Checks:** `check.sh` exit 0: typecheck, lint, build:demo, build, notes-relay 18 of 18, ratchet, lockfile.
- **Ratchet, read from the source:** className overrides **137 → 131**, plain buttons **16 → 15**, style 1, spread 0. `.dsa/baseline.json` is lowered. Look-alikes by the estimator: **0**.
- **Pictures:** `pnpm shots` 328 of 328 (the 300 from before, all with their old names, and 28 new shell pictures). Also `--size medium -g shell -g mail-inbox` 12 of 12, `--size landscape -g shell` 4 of 4, `--demo -g shell-demo` 4 of 4. Set: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-f2/`.
- **For Sean:** 14 pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/` (list below).
- **ADR:** 0083 is taken. The next free number is **0084**.

## What was built

### Expanded (1024 and up)

- `AppFrameSidebar`, named "Vale": lockup; the section's create button (COMPOSE, NEW EVENT, NEW CONTACT, NEW NOTE; it keeps the last section's on Settings); Search with `/` in its mark (opens the command menu); APPS // 04 with no counts; an empty slot for the section's groups (`app/section-groups.tsx`); Settings pinned at the foot with the update mark; the collapse control beside it.
- `AppFrameStatusLine`: `SECTION // PLACE`, the section a way back; the screen's fact at the end. Mail `SYNCED // 09:16`, Contacts `08 PEOPLE`, Notes `EDITED 07:16`, Calendar its range.
- List and detail on `AppFrameList` and `AppFrameDetail` (`components/master-detail.tsx`): "Nothing open." with "Pick a … to see it here."
- `PaneHeader` is gone. `components/page.tsx` exports `ScreenHead` (overline, title, meta, count, actions, switcher, below, and `short` for the short screen's title).
- Measured against Desktop / 01 at 1440: sidebar x 48, 204 wide; create at y 80; crumbs at y 28, hairline at y 63; list 276 to 708; rule at 720; detail from 744. All match.

### Medium (600 to 1023)

- The rail: mark, create as an icon, Search, the four sections, Settings, expand.
- One column. An open item pushes over the list; Back is in the status line's leading slot.

### Compact (under 600)

- Top row: lockup, and a Settings button (`user--avatar`) with the update mark.
- Bottom row: Search; four icon-only tabs; create (`edit` in Mail, `add` elsewhere).
- A second tap on the active tab returns to the section's first screen at the top and reads again. In Mail that is the Inbox.
- Scrolled: mark only, the place as the small title, hairline, the tab bar as one tab, the place strip in the row (`{LANE} // {ACCOUNT}` over the newest subject, no unread count).
- A pushed screen gets `TopBar` with Back. Settings has no bottom row.
- Pull to refresh through `useRefresh`.
- Measured against Mobile / 01: top row 48 tall, 16 px side margins; Search 16 to 64, tab bar 72 to 318, create 326 to 374. They match. The rows sit 16 px from the screen's top and foot, where Figma shows 52 and 760: the browser has no status bar or home bar, and the frame adds the device's safe areas.

### Quick create

- Rows: New message, New event, New contact, New note, and Quick note (named for what is open). A team member gets New message only.
- Opens by a long press or a swipe up on the phone's create button; by right-click, the Menu key or Shift+F10 on the sidebar's and the rail's. A plain press still creates.
- The label is `CREATE // LONG PRESS` on touch and `CREATE // RIGHT-CLICK` on a desktop.

### Limited shells

- **Team member:** no APPS group, no tab bar; Search and create stay.
- **Demo:** a compact info Banner, "You're exploring the demo. Nothing here is real.", RESET THE DEMO, not dismissible. Above the status line on a desktop; under the top row on a phone, where it stays as the page scrolls.

### Other

- **Keys:** ⌘, opens Settings. ⌘\ is the sidebar's own. `?`, ⌘K and ⌥N unchanged.
- **Width classes:** `hooks/use-media-query.ts` is deleted. `editor-frame.tsx`, `composer.tsx` and `calendar/index.tsx` read `useAppFrame()`. `openSettings()` picks "accounts" from the expanded width and the list of sections below it.
- **`app/screen.ts`:** `useScreenPlace`, `useScreenFact`, `usePlaceStrip`, `useRefresh`, `useScreenRoot`, `usePushedChrome`, `returnToRoot`, `factTime`.
- **`features/onboarding/`:** `FirstRunGate` (a pass-through), `startAddAccount()`, `startFirstRun()`. Both open Settings › Accounts. Mail's "Add account" calls `startFirstRun()`.
- **Scenario `update-ready`** and **`app/update-mark.ts`**.
- **Docs:** ADR-0083, its architecture row, the "Layout postures" section, a README paragraph.

### Scenes

- `helpers.mjs`: `area` uses the sidebar, the rail or the tab bar, and backs out of a phone's pushed screen first. New `sidebar`, `tabBar`, `settingsButton`. `toastGone` moves the pointer off the toast.
- New in `shell.mjs`: `shell-scrolled`, `shell-quick-create`, `shell-quick-create-desktop`, `shell-member`, `shell-demo`, `shell-medium`, `shell-landscape`, `shell-update-mark`, `shell-navigation`.
- What they assert, all passing: every section from the sidebar, the rail and the tab bar; Settings from the phone's button, the sidebar and ⌘,; ⌘\ collapses and expands; reselect returns to the top; quick create by long press, swipe up, right-click and Shift+F10; each of the five rows opens its flow; a member sees Mail only and no tab bar; the update mark on all three ways in; Tab goes sidebar then content; ⌘K and `?` open; Mail's account choice works from the page head.

## Pictures for Sean

All in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/`. I looked at each.

- `drawn/shell--scrolled__phone__graphite.png`, `__stone.png`
- `drawn/shell--quick-create__phone__graphite.png`, `__stone.png`
- `undrawn/shell--member__phone__…`, `__desktop__…` (graphite and stone)
- `undrawn/shell--demo__phone__…`, `__desktop__…` (graphite and stone)
- `undrawn/shell--landscape__landscape__graphite.png`, `__stone.png`

The two drawn ones were compared with `states-02-scrolled-dock-minimized.png` and `states-03-quick-create.png`. The chrome matches. The rows under it are still the old list rows, which the mail lane rebuilds.

## Self-check, rules.md §12 (phone and desktop inbox chrome)

Judged by eye and by the measurements above. The density meter was not run.

- **Density:** no hot spot in the chrome. The create button is the one solid primary on each screen.
- **Structure:** every chrome position is on the 4 px grid and matches the frames. Spacing is the frame's own.
- **Fidelity:** no glass, blur, shadow or gradient in the shell. The old phone tab bar's blur is gone.
- **Signal:** the identity color is on create and on the current item's soft tile only. No yellow, no live color.
- **Fails, inside the content, not the chrome:** the old list rows, lane tabs and round chips; the mail lane owns them.

## Left out, and why

- **The section groups in the sidebar** and the page head as a switcher: f3. The slot and the `switcher` prop are there.
- **Search as a place:** f4. Search opens the command menu.
- **Live status** in the strip and the status line: f5. Only the idle place strip is built, and only Mail sets one.
- **A pushed screen's own top-bar actions and bottom row:** none set. An open item keeps the action bar inside its pane. `usePushedChrome` is ready for the lanes.
- **`leadingInset`:** not set. The Tauri window keeps the system title bar, so nothing overlaps the lockup.
- **The update toast is not removed.** This slice only adds the mark.
- **Calendar** is one `AppFrameColumn` around its old panes. On a phone it stops above the bottom row's fade, so a band of ground shows there.
- **Shell knobs** `--c-shell-rail-*`, `-tabbar-height`, `-active-indicator` are deleted; `--c-shell-list-width` stays for the calendar's side list.

## Departures from the brief

- **Commit trailer** names Claude Fable 5.2, as the session's own attribution rule says, not Opus 5.5.
- **Files outside the owned list:**
  - `components/virtual-list.tsx`: the list measured its start from `offsetTop`, which is wrong inside the frame's column. It now measures against its scroller.
  - `tools/screenshots/shots.mjs`, `scenes.mjs`, `README.md`: a scene option `demo: true`, so `shell-demo` runs only with `--demo`.
  - `tools/screenshots/scenes/settings.mjs`: its helper uses the new Settings button.
  - `features/mail/index.tsx`: the empty state's button calls `startFirstRun()`.
- **An extra scene name,** `shell-quick-create-desktop`, so the drawn phone picture exports alone. `shell-navigation` holds the navigation checks.
- **Settings hides the section with React `Activity`,** not a hidden box. Two sets of frame columns cannot both register. One side effect: a note made a moment ago closes when Settings opens.
- **The update mark reads a small store** (`useDemoUpdate`) beside `useUpdates`, because the updater's client is read once and only in Tauri. The scenario sets that store. The settings lane may want the scenario to feed `useUpdates` itself when it builds About.
- **Page heads follow the briefs now** (Mail's `{LANE} // {ACCOUNT}` over "Today" and the date; `CONTACTS // 08` over "People"; `NOTES // 04`), not only the old titles.
- **Mail's select lost `className="w-auto"`** when it moved; it sizes itself in the actions slot.

## Unicron gaps

1. **A breadcrumb with `onClick` is a button and loses the capitals.** A button resets `text-transform`. `styles/shell.css` has one rule to restore it; delete it with the fix. Screen: every desktop screen.
2. **`AppFrameSidebar` draws its own create button, and `DropdownMenuContent` takes no `anchor`.** A menu cannot stand by that button. `QuickCreateMenu` lays an unseen trigger over the button it finds in the DOM. Ask: a `menu` on `AppFrameAction`, or `anchor` on the content. Screen: quick create on desktop and rail.
3. **The quick-create trigger sits under the menu scrim.** Figma draws the close button bright. On stone (64%) it is clearly dimmed. Screen: States / 03.
4. **A collapsed `PageHead` drops `actions`,** and a short screen always collapses it. `ScreenHead` moves them to a line under the head there. Screen: every list in landscape.
5. **`AppFrameTopRow` has no slot under the row.** The demo notice is a sticky block inside each column instead. Screen: the demo on a phone.
6. **Two mounted sets of columns confuse the frame** (scroller, head, back, detail-open are single values). `Activity` works around it. A way to mute a column would be cleaner.
7. **`IconButton` has no `loading`.** "Check for new mail" keeps its spinning icon class.

## Questions for Sean

1. Quick create's label on a desktop reads `CREATE // RIGHT-CLICK`. Fine, or one label everywhere?
2. The phone's small title is the place ("Inbox"), while the large title is "Today". Contacts then scrolls to "All contacts" under "People". Keep the place, or the head's title?
3. Mail's status fact uses the oldest sync of the accounts shown. Or the newest?
4. A second tap on Mail's tab returns to the Inbox from any lane. Right?
5. At medium width Settings opens on its list of sections, not on Accounts. Right?
6. DC12 and DC14 are recorded in ADR-0083 as proposals, with the three width classes and the sidebar's collapse.

## Not verified

- **`pnpm ds:ratchet` itself;** counted by reading, look-alikes by the estimator.
- **"Check for new mail":** the button shows only on the desktop core, which the demo is not. It moved unchanged; not pressed.
- **Pull to refresh:** wired; no touch pull was driven.
- **The sticky demo notice while scrolled** on a phone: seen at rest only.
- **The update mark from the real updater:** only the scenario's.
- **Tauri, WebKit, a real phone, a fold, screen readers.** Chromium on demo data only.
- **Medium and landscape** beyond the shell scenes and `mail-inbox`: other areas were not pictured there.
- **Of the 328 pictures** I looked at about 30 one by one or on sheets (`…/scratchpad/vale-f2/sheets/`); the rest passed their scenes unseen.
- **The scrolled picture** shows a short line under the hairline at the left: the lane tabs' edge, where the short demo list stops scrolling.
- **CI, Rust:** nothing pushed; no Rust file changed.
- **The workspace baton** is not updated; the orchestrator owns it.

## For the lanes

- A view inside the shell renders frame columns: use `MasterDetail`, or an `AppFrameColumn`. Put `<DemoBar in="column" />` first in any column you add.
- Say where you are: `useScreenPlace`, `useScreenFact`, `useRefresh`; on a phone `usePlaceStrip` and `usePushedChrome`.
- f3: fill `SectionGroups`; pass `current={null}` from `shell.tsx` once a group item is the current place.
- Do not put `ref` on `AppFrameList` or `AppFrameDetail`: it replaces the frame's own.
- No server of mine is left running.
