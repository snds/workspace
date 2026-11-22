---
title: Cross-app decisions — one answer for the same job in all four apps
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [24-vale, 26-synapse, 28-lockdown, 32-warpcore, 29-unicron]
---

# Cross-app decisions

_By Claude · Claude Code (cloud), 2026-11-13, as the orchestrator. Source: the cross-app critic's
27 findings ([critique/cross-app.json](critique/cross-app.json)) on the four undrawn-area briefs.
Each line below settles a place where the four briefs solved the same job in different ways. The
apps' revised briefs and the build agents follow this file. Where Sean's answer is still needed,
the line says so and the pick here stands until he answers ([questions](#questions-for-sean))._

## 1. Messages: five channels

| # | Kind | Where it shows |
|---|---|---|
| 1 | **Live** (running now) | phone status strip (`Accessory`); desktop status line or top bar status item |
| 2 | **Finished** | a toast, one action at most, bottom left of the content on desktop, three at most |
| 3 | **Waits on you** | `NeedsYou`: one block at the top of the content column on desktop. It shows on every screen for anything time-limited or blocking (an approval, a pairing or passkey request, a timed ask-first call); anything that can wait shows as a needs-you nav count everywhere and the block on the home screen only (settled 2026-11-16, Synapse Q4); the yellow status strip on a phone. Never two yellow shapes for one thing. Status lines are never yellow. Nav counts in the needs-you tone are allowed |
| 4 | **Broken, and the person can fix it** | one critical `Banner` at the top of the section it affects |
| 5 | **News that can wait** | one info `Banner` on the section root, dismissable |

- Vale's due reminders may stay toasts because they are timed: the one stated exception.
- A control with its own copy button shows "Copied" for 2 s and raises no toast.
- Toast times: Warpcore's. Cap: three.

## 2. Needs-you details

- A second waiting thing becomes an ordinary row with secondary buttons under a "Waiting on you"
  section header. The block shows `// +1` after its title when more wait.
- When the phone strip joins the bottom row on scroll, it keeps its yellow (question for Sean).
- Agent prompts (Warpcore task questions, Synapse "Ask first") use one Unicron part,
  `AgentPrompt` in the needs-you look. **The safe answer (Deny) is the solid button and takes
  focus**; Allow once and Always are text buttons. The part marks one option `safe`. Keys go by
  meaning, not position. An open question keeps Reply solid.
- Whether a needs-you block may hold two text actions: question for Sean; Unicron builds
  `secondaryActions` so either answer works.

## 3. Updates and About

- One form: a mark on the way into Settings (nav item, rail item, the phone's top-right button)
  and the update rows in **About**. No toast, no strip, no status-line button for an update.
- One exception: a web copy too old to talk to its server shows the info Banner (channel 5).
- Words from the update kit: "Check for updates", "Check for updates automatically",
  "Restart to update" (desktop), "Reload app" (web), "Reload server".
- Warpcore renames "Updates" to "About" with two groups, "This app" and "Server". Vale moves its
  gateway update rows under About as "Server".

## 4. Sign-in, lock, first run

- The whole app is closed until the person signs in or unlocks: the **focus frame**
  (`AppFrameFocus`, 432 px, the lockup at the top of the column, one primary).
- One connection is broken and the rest still works: channel 4, a critical Banner with SIGN IN.
- Wrong password: "That isn't the {name of the secret}."
- First run: steps in the focus frame. One step shows no folio. Skip is "Not now". Next is
  "Continue". Warpcore gets one step, "Connect a model.", primary Connect, text "Not now".

## 5. Settings

- One `SettingsFrame` in Unicron: section list 204 px on desktop; one content column up to 720 px;
  overline groups when there are more than seven sections; a section head of a title and one line.
- Phone: the drawn Settings rows first, the full section list under them; each section pushes.
- "Find a setting" from ten sections up.
- Names use "and", never "&". The device group uses the device's real name ("This Mac").
  Vale's T8 is "Notifications".
- Save: silent on success; on failure the control returns to its old value with one critical
  line beside it.
- Picking one of a few: up to four short choices = single-choice chips in the row; choices that
  each need a sentence = `RadioRow`s; five or more = a CHANGE action opening a menu (a sheet on a
  phone).
- Theme in all four apps: one Field Row "Theme" with chips **System, Stone, Graphite**; light and
  dark appear only in a tooltip. Lockdown adds the row (a stored choice on the device).

## 6. Search, command menu, keys

- Phone search: the field under the top row as the focal point, the bottom row kept, the search
  button `current`, no tab active.
- Desktop way in (sidebar apps): a "Search" Nav Item above the first group with `/` in its count
  slot. Warpcore: its top-bar search button.
- Before typing: the field and the chips, and recent items only where the app already stores them.
- Esc clears, then leaves. The breadcrumb starts with SEARCH. Empty overline: `SEARCH // 00`.
  Matched words use the shared `Highlight`.
- **Cmd/Ctrl+K** means "do or go by name" in all four; its last row is "Search everything for …".
  Lockdown keeps Quick access on Cmd+K and adds a GO TO group. Warpcore adds a small command menu.
- `?` opens the keys list in all four (Vale X7's form). Cmd+, opens Settings. Cmd+\ toggles the
  sidebar.

## 7. Switching account, vault, workspace

- Phone: the whole page head is the button; the chevron follows the overline; the collapsed small
  title stays a button. Medium width: the page head opens a popover.
- Every switcher ends with "Add an account…" (or vault, workspace).
- Desktop forms stay as each app draws them.

## 8. Reaching undrawn places on a phone

- A place that belongs to a section opens from that section's page-head sheet.
- A place that belongs to the whole app opens from the top-right button's screen, which is
  Settings in all four, with such places listed first (Synapse: a first group "You").
- A second tap on the active tab goes back to the tab's root, scrolls to the top and fetches
  again (built into `TabBar`).
- Every pull-to-refresh also has a plain "Check again" action.

## 9. Errors, empty, loading

- A failed read with a last good list: keep it, critical Banner with "Try again" above it.
  With nothing to show: `EmptyState tone="critical"` with "Try again".
- A failed action: a critical line beside the control, in the server's words.
- Nothing chosen in a detail column: the section as overline, "Nothing open.", "Pick a … to see it
  here." Auto-selecting the first row is allowed only where the list puts what needs you first.
- Empty overline: `NAME // 00`.
- A working button keeps its label (Button `loading`).

## 10. Confirmations and destructive actions

- Undo if the code can; ask if it cannot. A 480 px dialog on desktop, a sheet on a phone; the yes
  repeats the verb. **Focus starts on Cancel.**
- Closing a form with typed text: "Discard changes?" with DISCARD and KEEP EDITING. Keeping the
  draft for the session is the better answer where it is possible (Warpcore), and is allowed.
- Merging duplicates always asks: "Keep which?" radio and one MERGE button. Title "Duplicates".
- On a phone, a button that approves, allows or spends shows its word (`FloatButton extended`),
  even where a drawn frame shows an icon (question for Sean).
- Row actions without a gesture: an overflow button on the row on hover and focus, always on
  touch; the Menu key or Shift+F10; right-click.

## 11. Diffs

- One tint rule in `DiffBlock` for all eight themes. Synapse's primary-soft and critical-soft read
  as the same color (ΔEOK 0.033), so **added lines use a neutral wash** in every theme, removed
  lines use `critical-soft`, and the `+` and `−` marks always show.
- File states: ADDED, MODIFIED, DELETED, RENAMED.

## 12. Words

- "New {thing}" starts a create flow. "Add {thing}" attaches something that exists. "Create
  {thing}" is a form's yes when no better verb fits. No "Make". No articles in button words.
- "Approve" / "Reject" for agreeing to a change ("Push to main", "Open pull request" may name the
  result). "Try again" everywhere. "Recently deleted" for the 30-day holding place. "Leave the
  demo" for a demo notice.
- Toasts: no full stop; name the thing when there is one.

## 13. Numbers and times

- Counts in overlines, chips and badges: three digits (`012`), as every Figma sidebar draws them, a comma from 1,000; plain numbers in sentences ("3 new senders") (settled 2026-11-16, Unicron Q13). A mark on an icon caps at `99+`.
- Countdowns: `MM:SS` with a leading zero, and `NN S` under a minute.
- Dates in rows: clock time in all four apps, as the frames draw: the time today, the weekday this week, the date when older; the relative age goes in a tooltip (settled 2026-11-16).

## 14. Widths and short screens

- Focus frame 432. Dialog sizes by name: question 480, review 560, form 640, compose 720,
  viewer 960, full. Sidebar 204. Settings section list 204. Reading column up to 720.
- Warpcore's short-screen chrome (a vertical tab bar, the bottom row as a trailing column) and its
  fold split are the shell's behavior for all four apps. Each app adds an 844 × 390 screenshot.
- At medium width the way back is a back button in the status line's leading slot; crumbs stay
  links. Warpcore keeps its TopBar back button.
- Disabled controls show their reason as a visible line tied with `aria-describedby`, and stay in
  the tab order.

## 15. References

Brief ids collide across files. A reference that leaves its own file carries the app's name first
("Vale U4", "Warpcore U-04").

## Questions for Sean

_All eight were decided on 2026-11-16 when Sean delegated the open questions; see [rebuild-questions-decided.md](rebuild-questions-decided.md). 1 and 7 changed as noted above; the rest stand as picked._

1. Needs-you on desktop: the block on every screen (picked) or a nav count everywhere with the
   block only on the item's own screen.
2. The safe answer solid in agent prompts (picked) or the usual answer solid.
3. Updates as a quiet mark in Lockdown, a password manager, instead of a prompt.
4. The yellow kept when the phone strip is scrolled into the bottom row.
5. May a needs-you block hold two text actions.
6. May an approving phone button show its word where the frame draws an icon.
7. Dates in rows: relative or clock time.
8. Theme chip words: System, Stone, Graphite.
