# Synapse F3: the desktop and medium shell

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice F3 of the Synapse rebuild. For the orchestrator and the agents who run F4 to F7 and the lanes._

## Summary

- **Done.** One commit, `fd9dede`, on `claude/keen-ritchie-q2hgb2` in `/home/user/synapse`, on top of `7f5e407`. **Not pushed.**
- **The shell is new at medium and expanded widths.** Each place's own content keeps its old look inside it. No view file changed.
- **The gate is green**: build, test, a11y, ledger and allow-list all 0; `NOT CHECKED` count 0.
- **Pictures for Sean:** 16, listed below. I looked at each.
- **Four things later slices must know first:**
  1. `PlaceHead` takes Unicron's sizes, not the briefs' names. See "PlaceHead".
  2. A nav item with a count needs `spaced()` and a written-out count, or the a11y gate fails. See "Unicron gaps", 1.
  3. Lane A must rename the local `StatusItem` in `ProjectsView.tsx`. See "Look-alikes".
  4. Screen entries can now say `minWidth` and `viewport`. See "Tools".
- **Commit trailer.** `Co-Authored-By: Claude Fable 5.2`, as in F1 and F2: the session's own attribution rule names the model that wrote it.

## The gate, on the tip (`fd9dede`)

| Check | Result |
|---|---|
| `npx tsc --noEmit` | 0 |
| `npm run build` | 0 |
| `npm test` | 0: 224 tests, 223 passed, 1 skipped (11 new, in `src/shell/nav.test.ts`) |
| `npm run a11y` | 0: 63 screens and 2 interruptions × stone and graphite, 0 serious or critical, 0 `NOT CHECKED` |
| `python3 scripts/name-ledger.py` | 0 (one stale entry for `Rail.tsx` removed with `--write`) |
| `sy-allowlist.py` | 0 |
| `python3 scripts/check-schemas.py` | 0 |
| `npm run shots` | 254 of 254 (65 states) |
| Keyboard walk (scratch script) | 28 of 28 checks |
| Look-alikes (`lookalikes.cjs`) | 3; the baseline says 3 |
| `npm run ds:ratchet` | **Not run** (not allowed here). CI runs it |
| cargo | Not run. No Rust file changed |

Logs: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/logs/synapse-F3/`.

Advisory a11y notes, not gating: 4 `heading-order` in Projects (as before); 22 `region` notes on the workspace menu's groups (a menu sits outside the landmarks).

## What was built

### Sidebar (`shell/Sidebar.tsx`)

- Lockup from `brand/brand.json`. Switcher: `WORKSPACE // 01 OF 02` from the list, `WORKSPACE` with one; the workspace's name; the chevron opens the menu.
- Search, with `/` in its mark slot.
- Workspace: Overview, Skills, Knowledge, Harnesses, Checks, Personas. Work: Projects, History. Counts from `navCounts`; none on Overview or History.
- Agents: `AGENTS // 01 FOUND`, one item per app found, linking `/agents?app=`. One "Agents" item when none is found.
- Foot: Settings, with the square update mark and a link to About when a build is ready; Unicron's own collapse control.
- No "New skill": `places/skills/create.ts` says `canCreateSkill` is false.
- No counts while the workspace is read. Checked with `syDev.sample("loading:overview")`.
- Measured against Desktop / 01 at 1440: lockup y 40, switcher name y 118, sidebar x 48 to 252, content from x 276, crumbs y 36, hairline y 63. They match, bar the switcher's overline (y 88, drawn 84: Unicron's).

### Rail

- ⌘\ or the collapse control at the expanded width; always under 1024 px. State in `layout.rail_collapsed`, as before.
- The mark, Search, the items in order with hairlines between groups, one Agents item, Settings, expand.
- Marks: Checks neutral (critical and high that are yours); Harnesses and Projects in the needs-you tone. Each count is in the item's name ("Checks, 05 critical or high").
- Each group is in the tree twice, an open form and a rail form, and CSS shows the one that belongs. Reason: the frame draws the same children in the rail and in the medium drawer, and the app can't read which (see "Unicron gaps", 3).

### Workspace menu (`shell/WorkspaceMenu.tsx`, `shell/workspaces.tsx`)

- `WORKSPACES // 02`; one folder row per workspace with its file count; the open one current.
- A hairline; Imports with the count not yet written; Manage workspaces.
- Last: "Add a workspace…", opening Import a folder (`/import?new=1`) and New workspace (`/create`).
- `/import` is one press from the menu.
- Where switching isn't served, the other rows are disabled with the reason as a second line.
- A switch shows `OPENING // {name}` in the status line.
- While the sidebar is a rail, the page head is the button (chevron after the title) and opens the same rows as a popover of nav items.

### Status line (`shell/StatusLine.tsx`, `shell/status.ts`)

- Breadcrumb: workspace, place, view. Every step but the last is a link. This replaces Back. Search stands alone.
- `SAMPLE` badge after it, with the tooltip. It reads "Worst-case sample" when that sample is on (the top bar's old badge).
- End, by priority: a workspace being opened; then the first of fixing, scanning, running a tool, checking; then `CHECKED // hh:mm`.
- Fixing has the segmented bar and STOP (`agent_fix_stop`).
- On Overview and Checks, "CHECK AGAIN" follows the fact. Toast: "Checked 1,900 files, 0 changed". Checked in a browser.
- `usePlaceFact(text)` in `shell/Shell.tsx` lets a place set its own fact (Search's `05 results`, for B5).

### Needs-you block (`shell/WaitingBlock.tsx`, `shell/needs-you-words.ts`)

- One block under every place's head, by `needsYou`'s priority, with `// +n`.
- Suppressed by address: Fixes, the Harnesses list and its review, Upkeep's details, a run's own detail.
- Actions: Answer (opens today's Ask first sheet), Review, See all, Decide. Setup changes' Review goes to `/settings?section=workspace&details=upkeep`.
- The countdown is hidden from screen readers; the block is announced once.
- The rail's "Waiting for you" entry is gone. The arrival toast stays until F4.

### Keys (`shell/keys.ts`, `places/search/KeysList.tsx`)

- ⌘K, ⌘, and ⌘⇧C everywhere. `/` and `?` only outside fields and layers. ⌘\ is the frame's own.
- The keys list: a form dialog "Keys", one Field Row per key with the key as `Kbd`. Only keys that work today, in four groups.
- `useShellActions()` gives `collapse`, `openKeys`, `copyLink`, `checkAgain`. `CommandPalette` has today's props.

### Preferences question (`shell/prefs-question.tsx`)

- `AdaptiveDialog`, size form; a full-height sheet on a phone. No close button; Esc and an outside press do nothing.
- `PREFERENCES // {workspace}`, the title, one line, the list as Field Rows (name, value, where), three Radio Rows, "Use these", the caption, the toast.
- Focus starts on "Keep this app's".
- A failed answer shows one critical line in the dialog, not a toast.
- `INTERRUPTIONS` waits for "Use these", checks "Keep this app's" is chosen, and presses it.

### PlaceHead (`shared/PlaceHead.tsx`) and `Page.tsx`

- `PlaceHead`: `AppFramePageHead`, the workspace popover while the sidebar is a rail, then the block.
- **Sizes are Unicron's.** `md` (48/48) heads a place: the briefs call it "lg". `sm` (32/36) heads a detail: the briefs call it "md". Unicron's own `lg` is 72 px and is not used.
- `waiting={false}` turns the block off for a place that puts `WaitingBlock` somewhere of its own (Overview, a detail column).
- `Page`, `PageHeader`, `PaneBar` and `SampleTag` keep their props. `Page` is an `AppFrameColumn`: the head stays, the content scrolls under it.
- `SampleTag` draws nothing now. A few views keep an empty box where it sat.
- Legacy content sits 24 px in from the head, since each view pads itself. It goes as each lane rebuilds its place.

### Focus frame and stubs

- `/welcome` and a service that isn't running draw in `AppFrameFocus` with the lockup and no sidebar.
- `places/welcome/blocked.tsx`: `serviceDown(error)` matches the service's own words; `Blocked` is an `EmptyState` tone critical with "Try again".
- `places/welcome/first-run.ts`: `shouldShowFirstRun()` returns false.
- `places/skills/create.ts`: `canCreateSkill` false, `useNewSkill()`.

### macOS

- `leadingInset`: the lockup starts at x 88 at either gutter; the rail's mark sits 28 px lower.
- The sidebar and the status line carry the drag region. `TitleBarDragStrip` is 64 px tall now.

## Pictures for Sean

In `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/synapse/`, graphite and stone each:

- `drawn/shell--sidebar__desktop__…` (compared with `desktop-01-overview.png`, its stone twin and `desktop-11-search.png`)
- `undrawn/shell--rail__desktop__…`
- `undrawn/shell--workspace-menu__desktop__…`
- `undrawn/shell--add-workspace__desktop__…`
- `undrawn/shell--needs-you__desktop__…`
- `undrawn/shell--keys__desktop__…`
- `undrawn/prefs--question__desktop__…` and `__phone__…`

**The sidebar, rail, menus and keys list are desktop only.** Their phone forms come in F4.

Take them again with `npm run shots -- --sean --only Shell --out <folder>` and `--only prefs`. `--only Shell` does not include the question: its area is `prefs`.

Differences from the drawn sidebar, each on purpose: no "New skill"; Search and the Work group added; no Live or Off beside agents; real counts; "CHECK AGAIN" in place of "NO AGENT NEEDED".

Working pictures: `shots/after/synapse-F3/` (254). Every picture differs from F2's, as expected. Widths and medium: `logs/synapse-F3/widths/` and `medium/`.

## Self-check, rules 12

By eye, on the pictures above. The density meter was not run.

- One primary per layer: the shell adds none. The block's solid action is the needs-you kind.
- No glass, blur or decorative gradient. Spacing is Unicron's parts' own.
- Hot spots: the yellow block is on every screen while a proposal waits (question 1 below).
- The rail shows a scrollbar under about 930 px of height (Unicron gap 5). It is in `shell--rail`.

## Left out, and why

- **The disabled Lock line** of the profile menu is not rebuilt (Y-01, question 7). Persona in focus is still in Settings › Profile.
- **"New skill".** Not real yet.
- **The 60, 30 and 10 second announcements** of a call. F4 builds them with Ask first.
- **Loading and failed-read patterns.** F6's shared states.
- **Closing the sidebar's menu after a failed switch stays open.** Not possible: see gap 4. The menu closes on a press; a failure shows a critical line under the switcher, and under the row when the menu opens again.
- **Item names in the breadcrumb.** It stops at the place or its view.

## Outside the listed paths

| File | Change | Why |
|---|---|---|
| `app/package.json` | The test script also runs `src/shell/**/*.test.ts` | The slice's unit tests live with the shell |
| `app/src/components/Approvals.tsx` (F4's) | `ApprovalsRailEntry` removed | The rail entry goes; it imported `CountBadge` from `Rail.tsx` |
| `app/scripts/headless.mjs`, `shots.mjs` | `resize()`; an entry's `viewport` and `minWidth` | The medium drawer exists only at medium width; the menus only at 1024 and up |
| `docs/plan/decisions.md`, `17-redesign-2026-11.md` | D231 and Q23 say the test now holds the proposed rule; section 6 and the slice table record F3 | They said the test kept the old rule |
| `brand/name-ledger.json` | One stale entry removed | The ledger warned |
| `components/Page.tsx` | A "Graph" link on Knowledge and a "List" link on Graph | Graph has no sidebar item; nothing else reached it by pointer. Lane B replaces them with the views row |

## Tools

- An entry may say `minWidth: 1024`: a run at a narrower size leaves it out.
- An entry may say `viewport: { width, height }`: the window takes that size for the entry and goes back.
- `screens/shell.mjs` has `steps()` and `until()`. A step that finds nothing throws, so the entry fails instead of picturing the wrong state.
- F4's phone pass in `a11y.mjs` must apply `minWidth` too. Only `shots.mjs` does today.

## Look-alikes

Three, as the baseline: `Field` (CreateView), `ItemLine` (MergeView), and **`StatusItem` in `ProjectsView.tsx`**. That last one is new: the shell now uses Unicron's `StatusItem`, so the local name collides. `CountBadge` left, so the count did not grow. Lane A should rename it.

No `className`, `style` or spread on a Unicron part was added, by reading.

## Unicron gaps

1. **A nav item with a count fails axe's label-in-name rule** (WCAG 2.5.3, `label-content-name-mismatch`, serious). The label and count are drawn with no space in the text, so the item reads "Skills12" while its name is "Skills, 12". And the name says "3" where the item shows "03". The workaround here: `spaced(label)` adds a space after the label, and the mark's `label` is the count as written. Ask: a space between the two in `NavItem`, and the written form in the name. Screen: every screen. The other apps hit this as soon as they show counts and run this rule.
2. **`StatusItem`'s `label` breaks the same rule.** A button named "Check again" that shows "Checked // 15:37". Used `action` instead.
3. **`AppFrameRailContext` is not exported.** An app can't tell whether its sidebar children are drawn in the rail or the drawer. Screen: the Agents group, and counts against marks.
4. **`AppFrameSwitcher`'s menu can't be opened or closed by the app** (no `open`, `onOpenChange`). Screen: a failed workspace switch.
5. **The rail's middle shows a native scrollbar** when ten items don't fit (under about 930 px tall). Screen: `shell--rail`, and 960×600.
6. **The collapse control's tooltip always says ⌘\**, on Windows and Linux too.
7. **`AdaptiveDialog` has no `beforeContent`**, so the preferences question has no drag strip on macOS.
8. **A `Dialog` whose content scrolls and holds no control** can't be scrolled by keyboard (axe `scrollable-region-focusable`). The keys list makes its own list focusable.

## Questions for Sean

1. **The block on every screen** (cross-app question 1). It takes about 160 px on every place while a proposal waits. On Knowledge and Graph that is a third of the height at 900 px.
2. **"Check again" as words beside the fact**, not the fact itself as a button. The brief asked for the second; the accessibility gate refuses it (gap 2).
3. **Counts read out as written** ("Harnesses, 03"), so a screen reader may say "zero three" (gap 1).
4. **The place names changed in this slice**: Overview, Checks, Knowledge, Skills, in the sidebar, the heads and the command menu. Words inside the old views still say Health and Library until each lane rebuilds.
5. **Control heights (D231).** The test now holds the proposed rule. Six sized buttons in Settings still break it and are listed.
6. **Graph's way in.** A button on Knowledge's head for now.
7. **The breadcrumb puts Settings and Imports under the workspace's name.**

## Not verified

- **The macOS inset and the drag regions.** They need the built app on a Mac.
- **WebKit.** Chrome only.
- **The Tauri app.** Only the browser build on sample data ran.
- **The service-down screen.** No sample case gives the service's own words; the code path was read, not seen.
- **A failed workspace switch, and a disabled workspace row.** The sample always switches. Read, not seen.
- **Stop on a running fix, and the scan and tool items.** The words are unit-tested; no sample run was live while I looked.
- **The update mark on Settings.** Not pictured.
- **The design-system ratchet.** CI's `dsa` is the real check.
- **Phone width.** The rail layout at 390 px is cramped, as planned until F4. Checked only for breakage.
- **Reduced motion, hover and pressed states.** Not looked at.

## Servers

Every server and browser I started is stopped, including the `vite preview` child each `npm run a11y` leaves. Three `vite preview` processes on port 5691 belong to another app; I left them.
