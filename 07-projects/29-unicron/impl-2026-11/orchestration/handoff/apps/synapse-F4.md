# Synapse F4: the phone's chrome, the Now sheet, quick create, the switch sheet, Ask first

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice F4 of the Synapse rebuild. For the orchestrator and the agents who run F5 to F7 and the lanes._

## Summary

- **Done.** One commit, `9837556`, on `claude/keen-ritchie-q2hgb2` in `/home/user/synapse`, on top of `fd9dede`. **Not pushed.**
- **Under 600 px the shell is the phone's floating chrome.** Each place's own content keeps its old look inside it until its lane rebuilds it.
- **Ask first is a dialog (a sheet on a phone)** built on Unicron's `AgentPrompt`. The arrival toast is gone.
- **The gate is green**: tsc, build, test, a11y, ledger, allow-list and schemas all 0; `NOT CHECKED` count 0.
- **`npm run a11y` now walks every screen twice** (1280×800, and a phone at 390×844) and measures touch targets on the phone.
- **Pictures for Sean:** 14, listed below. I looked at each.
- **Five things later slices must know first:**
  1. A pushed screen says its phone buttons with `usePhoneActions` (`shared/phone-actions.ts`). See "For the lanes".
  2. On a phone `Page` no longer scrolls its own content: the frame's column is the scroller. See "Outside the listed paths".
  3. A screen entry may say `maxWidth`, and `sean.pending`. See "Tools".
  4. A lane that rebuilds a screen must clear its touch targets: the gate fails on a built screen. See "Touch targets".
  5. Row buttons are `variant="ghost" size="sm"`, not a small secondary: `controls.test.ts` (D231) refuses a small outlined button.
- **Commit trailer.** `Co-Authored-By: Claude Fable 5.2`, as in F1 to F3: the session's own attribution rule names the model that wrote it.

## The gate, on the tip (`9837556`)

| Check | Result |
|---|---|
| `npx tsc --noEmit` | 0 |
| `npm run build` | 0 |
| `npm test` | 0: 241 tests, 240 passed, 1 skipped (17 new: 5 in `lib/approvals.test.ts`, 12 in `shell/phone/strip.test.ts`) |
| `npm run a11y` | 0: 129 screen states and 4 interruptions (2 at each size) × stone and graphite, 0 serious or critical, 0 `NOT CHECKED`, 0 touch targets under 44 px in the chrome or on a built screen |
| `python3 scripts/name-ledger.py` | 0 |
| `sy-allowlist.py` | 0 |
| `python3 scripts/check-schemas.py` | 0 |
| Scratch behaviour check (`scratchpad/tools/synapse-f4-check.mjs`) | 33 of 33, at both sizes |
| Look-alikes (`lookalikes.cjs`) | 3; the baseline says 3 |
| `npm run ds:ratchet` | **Not run** (not allowed here). CI runs it |
| cargo | Not run. No Rust file changed |

Logs: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/logs/synapse-F4/`.

Advisory a11y notes, not gating: 8 `heading-order` in Projects (4 at each size, as before); 62 `region` on menu groups (F3's); 4 `skip-link` on a phone (A skill's page, Settings: the first link in each is an in-page link whose target axe can't find; lanes B and C).

The scratch check confirms, at 1280×800 and 390×844:

- The call arrives as an "Answer" button; no toast and no sidebar entry.
- The layer opens with `document.activeElement` on Deny.
- `syDev.calls()` holds no `approvals_answer` before a press, nor after Esc.
- Enter on Deny answers; the toast reads "Denied: create_issue on Linear"; the layer closes.
- On a phone: every chrome control is named; Checks keeps Overview active; Search has no tab active; Settings is pushed; Back returns to where it was pushed from.

## What was built

### Phone chrome (`shell/phone/Chrome.tsx`, `tabs.ts`)

- **Top row.** `AppLockup`, and a `FloatButton` L `user--avatar` named "Settings". It pushes `/settings`, or About with the square mark when a build is ready.
- **Bottom row.** Search (`current` on `/search`, with no tab active); `TabBar` as links: Overview, Skills, Knowledge, Harnesses; create.
- **Checks, Projects and History** have a back button at the top (Mobile / 03) and keep the tab bar with Overview active (States / 02 and 03).
- **A second tap on the active tab** goes to the tab's root, scrolls to the top and reads again everything on show.
- **Every other screen is pushed**: `TopBar` with back, and the bottom row's detail variant with the screen's own actions. With none, the bottom row is left out and the strip sits at the foot.
- **Back** returns to the screen before, as it was. The chrome keeps its own trail of addresses, because the app's links are plain addresses as often as router calls and the router's own count missed them. Opened on a pushed screen, Back goes to its parent.
- **Scrolled, the scroll edges and the short screen** are the frame's own. Checked in pictures; Synapse adds nothing.

### Status strip (`Strip.tsx`, `strip.ts`)

- One `AppFrameAccessory` on every screen. Priority: an agent's call (`AGENT ASKS // 01:42`), proposals, setup changes, runs to decide, then what runs, then `CHECKS // 06 FAILING` in the neutral tone on a scrolled Overview or Checks.
- `// +n` ends a needs-you meta line.
- The text is one button that opens the Now sheet; the action is a sibling button. No strip can be dismissed.
- In the compact form (scrolled, or a short screen) the action shows as an arrow named by its word.
- While the Ask first layer is open, the strip and the desktop block leave the calls to it.

### Now sheet (`NowSheet.tsx`, `now.ts`)

- `NOW`, "What needs you". "Waiting on you": one row per thing, calls first, each with Answer, Review or Decide. "Running": one row per run with its segmented bar, and Stop for an agent's fixes (`agent_fix_stop`).
- Empty: `NOW // 00`, "Nothing needs you.", "Nothing is running either."

### Quick create (`QuickCreate.tsx`)

- A menu over the menu scrim; the create button turns into a primary close; `CREATE // LONG PRESS`.
- Rows today: Import a folder (`/import?new=1`), New workspace (`/create`). "New skill" joins when `places/skills/create.ts` says it is real.
- A tap opens it (or runs New skill on Skills, once real). A long press or a swipe up always opens it.

### Switch sheet (`SwitchSheet.tsx`, `shared/PlaceHead.tsx`)

- On a tab's root the whole page head is one button, with the chevron after the overline. Once scrolled, the small title is the same button.
- `WORKSPACES // 02`, "Switch workspace"; a row per workspace with its files; Imports; Manage workspaces; "Add a workspace…", which opens a second sheet with Import a folder and New workspace.
- A sideways swipe on the head steps through workspaces where switching is served.
- Tab roots get the drawn overlines with real values when the place passes none. On sample data the overline ends `// SAMPLE`.
- No needs-you block on a phone: the strip is the one yellow shape.

### Ask first (`shell/ask-first/AskFirst.tsx`, `lib/approvals.ts`)

- `AdaptiveDialog` size `review`. `ASK FIRST // 01 WAITING`, "Waiting for your answer", one line.
- The first call is `AgentPrompt`, in place on a phone too: `LINEAR // 01:42` (then `45 S`), the tool in mono, "As {identity}, the identity your rules chose."
- Deny is marked safe: solid, focused, key N. Allow once is a text button, key Y.
- `WHAT THE AGENT WROTE // NOT CHECKED` is a `CodeBlock` inside a quotation, 400 characters at most, or "No arguments."
- Other calls sit under "Waiting on you"; "Answer" on a row makes it the prompt.
- Toasts "Denied: …" and "Allowed once: …". The layer closes when nothing is left.
- States: out of time (the prompt's own); nothing waiting (`ASK FIRST // 00`); a failed answer ("Couldn't answer: …" in the prompt); a call already gone ("That call is no longer waiting.").
- A polite region says each call at 60, 30 and 10 seconds left. The block or the strip says its arrival.
- `components/Approvals.tsx` is now one re-export.

## Pictures for Sean

In `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/synapse/`, graphite and stone each:

| File | Compared with |
|---|---|
| `drawn/shell--switch-sheet__phone__…` | `mobile-14-workspaces-switch-sheet.png` and `-stone.png` |
| `drawn/shell--scrolled__phone__…` | `states-02-scrolled-dock-minimized.png` |
| `drawn/shell--quick-create__phone__…` | `states-03-quick-create.png` |
| `undrawn/shell--add-workspace-sheet__phone__…` | — |
| `undrawn/shell--now-sheet__phone__…` | — |
| `undrawn/ask-first--dialog__phone__…` and `__desktop__…` | — |

The chrome at rest was compared with `mobile-01-overview.png`. The shell parts are phone only; their desktop forms are F3's.

Take them again with `npm run shots -- --sean --only shell --viewport phone --out <folder>` and `--only ask-first`.

Differences from the drawn frames, each on purpose:

- **The page behind the chrome is today's Overview**, not the drawn one. Lane A rebuilds it.
- **Switch sheet**: folder icons, real names and file counts; Imports, Manage workspaces and "Add a workspace…" in place of the drawn last row.
- **Scrolled**: taken on Overview, so the title is "Overview" with its chevron, and the strip is yellow (a proposal waits in the sample). The drawn teal count strip needs nothing waiting; the sample always has something.
- **Quick create**: two rows, not four. The menu's rows are taller than drawn (Unicron's touch size).
- **No status bar or home bar**: this is a browser.

Working pictures: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/logs/synapse-F4/shots/` (phone and short, for Home, Domains & skills, Library, Harnesses and Health: issues).

## Self-check, rules 12

By eye, on the pictures above. The density meter was not run.

- One primary per layer: create in the bottom row; Deny in the Ask first layer.
- One yellow shape: the strip; inside Ask first, the prompt. The desktop block behind the scrim shows the next kind, dimmed.
- No glass, blur or decorative gradient. Spacing is Unicron's parts' own plus steps of the 4 px scale.

## For the lanes

- **`usePhoneActions({ top, start, end })`** in a pushed screen: `top` is up to two neutral float buttons in the top bar, `start` one neutral float button, `end` the primary. A button that approves, allows or spends is `extended`. The chrome cannot check these rules.
- **A tab root's overline**: pass your own to `PlaceHead` and the default goes. `// Sample` is added for you.
- **A detail pushed inside a tab** (`AppFrameDetail open`) still shows the tab root's chrome. `phoneScreen()` in `shell/phone/tabs.ts` goes by the address's path only. A lane that pushes a detail by a parameter must teach it, or the detail keeps the tab bar.
- **`Phone: …` entries** in `screens/shell.mjs` are the standing check of the chrome.

## Touch targets

The gate fails on a target under 44 px in the chrome, or on a screen whose entry has `sean` (not `pending`, and not for the other size only). It lists the rest: 142 controls on 39 screen states today, all on screens not rebuilt. Full list: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/logs/synapse-F4/a11y.json`, under `touch.advisory`.

| Screen (phone) | Count | Mostly |
|---|---|---|
| Health: an issue's sheet | 4 | 3 × `summary` 293×40; 1 × `a` 261×32 |
| Health: a waiting fix's sheet | 4 | 3 × `summary` 293×40; 1 × `a` 261×16 |
| Health: a tool run's sheet | 4 | 4 × `summary` 293×40 |
| Harnesses | 1 | 1 × `a` 54×18 |
| Harnesses: a harness's sheet | 2 | 2 × `summary` 293×40 |
| Harnesses: a run waiting for a person | 2 | 2 × `summary` 293×40 |
| Harnesses: gates | 1 | 1 × `summary` 38×16 |
| History: an override's sheet | 2 | 2 × `summary` 293×40 |
| Library | 6 | 6 × `button` 255×28 |
| Library: a file open | 12 | 10 × `button` 255×28; 2 × `button` 239×28 |
| Library: a link to a heading | 12 | 10 × `button` 255×28; 2 × `button` 239×28 |
| Graph: a node's sheet | 22 | 19 × `button` 261×20; 3 × `summary` 293×40 |
| Graph: the list | 32 | 32 × `button` 20×20 |
| Projects | 13 | 5 × `summary` 32×40; 1 × `button` 110×32; 1 × `button` 86×32; 1 × `input[data-slot=input]` 32×48 |
| Projects: a link to a status-page item | 13 | 5 × `summary` 32×40; 1 × `button` 110×32; 1 × `button` 86×32; 1 × `input[data-slot=input]` 32×48 |
| Domains & skills: a skill's sheet | 7 | 5 × `summary` 293×40; 1 × `button` 115×16; 1 × `a` 261×16 |
| A skill's page | 9 | 5 × `summary` 299×40; 1 × `button` 115×16; 1 × `button` 14×16; 1 × `button` 79×16 |
| Domains & skills | 2 | 2 × `button` 340×40 |
| Agents | 2 | 2 × `button` 340×36 |
| Settings: Agent apps | 2 | 2 × `button` 340×36 |
| Settings: general | 14 | 14 × `a` 215×32 |
| Settings: a section for later | 14 | 14 × `a` 215×32 |
| Settings: Identities & access, identities | 14 | 14 × `a` 215×32 |
| Settings: Identities & access, rules and the tester | 14 | 14 × `a` 215×32 |
| Settings: Identities & access, activity | 14 | 14 × `a` 215×32 |
| Settings: Workspace setup | 15 | 14 × `a` 215×32; 1 × `input[data-slot=input]` 32×48 |
| Settings: About | 14 | 14 × `a` 215×32 |
| Settings: Region & language | 14 | 14 × `a` 215×32 |
| Settings: Appearance | 14 | 14 × `a` 215×32 |
| Settings: Notifications | 14 | 14 × `a` 215×32 |
| Settings: Workspaces | 14 | 14 × `a` 215×32 |
| Settings: Rules & instructions | 14 | 14 × `a` 215×32 |
| Settings: Accounts & repos | 15 | 14 × `a` 215×32; 1 × `input[data-slot=input]` 32×48 |
| Settings: Integrations | 15 | 14 × `a` 215×32; 1 × `input[data-slot=input]` 32×48 |
| Settings: Agent costs | 14 | 14 × `a` 215×32 |
| Settings: Device & security | 14 | 14 × `a` 215×32 |
| Settings: an agent app's sheet | 4 | 4 × `summary` 293×40 |
| Import: a finding's sheet | 4 | 4 × `summary` 293×40 |
| Create: the first step | 1 | 1 × `button` 199×32 |

## Outside the listed paths

| File | Change | Why |
|---|---|---|
| `shell/Shell.tsx` (F3's) | Draws `PhoneChrome` on a phone; no longer pins the medium layout there; mounts `AskFirst` | The chrome has to be mounted |
| `shell/WaitingBlock.tsx` (F3's) | Leaves calls out while the Ask first layer is open | One yellow shape for one thing |
| `components/Page.tsx` | On a phone the content no longer scrolls inside the page | The frame's column must scroll for the chrome to follow |
| `components/ProjectsView.tsx` (lane A's) | `tabIndex={0}` on three `pre` blocks | At 390 px they scroll sideways, and the gate needs a scrolling region to take focus |
| `mock/approvals.ts` | An answer is noted for `syDev.calls()` | The check that nothing is answered before a press |
| `scripts/shots.mjs` | `maxWidth`; `--sean` leaves out `pending` entries | The phone's states; see below |
| `scripts/screens/agents.mjs`, `personas.mjs`, `search.mjs` | `pending: true` on the three `sean` entries F2 added | They are not rebuilt yet. Agents has two 36 px buttons and would fail the touch gate. C6 and B5 remove the word |
| `app/README.md`, `docs/plan/17-redesign-2026-11.md` | The slice recorded; `minWidth`, `maxWidth`, `viewport` | — |

## Tools

- An entry may say `maxWidth: 599`: a run at a wider size leaves it out.
- `sean: { …, pending: true }`: Sean will be sent this screen, and it is not rebuilt yet.
- `a11y.mjs` reports phone states as `<name> @ phone`. It applies `minWidth` and `maxWidth`, as F3 asked.
- The Ask first interruption finds "Answer" by text or by name, waits for the toast before it to leave, presses Deny (`button[data-safe]`), then waits for the layer to close and for the "Denied: " toast.
- A full a11y run takes about 4 minutes alone, longer beside other apps' runs.

## Left out, and why

- **"New skill", "New check", "New persona"** in quick create: no call behind them.
- **The teal `CHECKS // 06 FAILING` strip as drawn**: built in the neutral tone, as the brief says. Not pictured: the sample always has something waiting.
- **Running rows in the Now sheet's picture**: no sample run is live. The rows are unit-tested.
- **Full-width Deny on a phone**: `AgentPrompt` lays its options out itself (gap 3).
- **The CodeBlock inside the prompt**: it sits right under it (gap 2).
- **The frame's own polite region**: not exported (gap 4); Ask first has its own.
- **The exact name "Workspace {name}, switch"**: it reads "Overview, workspace {name}, switch" (gap 1).
- **Pull to refresh**: not wired. "Check again" is desktop only today; a second tap on the tab reads again.
- **Row swipes**: the lanes' (the swipe table of Y-02).
- **Settings' "You" group**: C7's.

## Unicron gaps

1. **`PageHead`'s switcher name always starts with the title.** `aria-label` is `{title}, {label}` and can't be replaced. Screen: every tab root.
2. **`AgentPrompt`'s body caps at six lines and scrolls**, so a `CodeBlock` inside it is cut. Ask: a slot between the body and the options that isn't capped. Screen: `ask-first--dialog`.
3. **`AgentPrompt` has no full-width option layout** for a phone sheet. Screen: `ask-first--dialog`, phone.
4. **`useFrameAnnouncement` and `AppFrameAnnounceContext` are not exported** from the package, so an app can't use the frame's one polite region. Screen: Ask first's 60, 30 and 10 seconds.
5. **`Accessory`'s action can't show its word in the compact form**; it needs an icon or it vanishes. On a short screen a needs-you strip then has no action at all unless the app passes a glyph. Screen: `shell--scrolled`, and 844×390.
6. **`AdaptiveDialog` has no `beforeContent`** (F3's gap 7): Ask first lost its macOS drag strip.
7. **`TabBar` with no active tab, minimized**: not looked at (Search, scrolled).

## Questions for Sean

1. **Checks on a phone**: Mobile / 03 draws a back button and no tab bar; States / 02 and 03 draw the lockup and the tab bar. Built: a back button and the tab bar with Overview active.
2. **The strip on the place that already lists the thing** (Fixes, Harnesses): it still shows there. The desktop block steps aside; the brief says the strip is on every screen.
3. **Row buttons as text** (Answer, Review, Decide, Stop): the brief says secondary; the control-height rule (D231) allows a small button only as text.
4. **The arguments under the prompt**, so the buttons come before them on screen (gap 2).
5. **The workspace's name in the overline** reads "workspace" in the sample; the real one is the folder's name.
6. **`OUT OF TIME`**: Unicron's word is "Timed out". Ask first swaps it in the part's word table. Should Unicron's change instead?
7. **Cross-app question 4** (the yellow kept when scrolled): built as picked.

## Not verified

- **A real phone, and WebKit.** Chrome only, with touch emulated.
- **Swipes by a finger**: up on the strip and on create, sideways on the head. The code paths were read; the long press was run by pointer events.
- **The sideways workspace step, and a failed switch.** Read, not seen.
- **The Tauri app.** Its window can't go under 960 px, so none of the phone chrome shows there.
- **Out of time, a failed answer, a call already gone, two calls at once.** The sample has one call that is always answered in time. Read, not seen.
- **The 60, 30 and 10 second announcements** with a screen reader. The points are unit-tested; the region was not listened to.
- **The update mark on the phone's Settings button.** Not pictured.
- **Toasts in the strip slot.** Seen under the top row beside a needs-you strip; the other three cases were not set up.
- **A keyboard on a phone** (the bottom row stepping aside).
- **Desktop pictures against F3's.** Not compared by pixel; the a11y walk and the Ask first pictures show the desktop shell unchanged.
- **The design-system ratchet.** CI's `dsa` is the real check. By reading: no `className` or `style` on a Unicron part in the new files.
- **Reduced motion.**

## Servers

Every server and browser I started is stopped, including the `vite preview` child each `npm run a11y` leaves. Other apps' servers were left alone.
