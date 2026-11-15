# Vale c1-settings-frame: Settings on SettingsFrame, and Accounts

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Lane notes-settings, slice c1 (briefs T0, T1 and T9; Desktop / 12 and Mobile / 16)._

## Summary

- **Commit:** `242f8c6` "Settings on unicron's SettingsFrame, and Accounts as rows (ADR-0104)" on `wt/vale-notes-settings` in `/home/user/wt/vale-notes-settings`, on top of `cf54a80`. **Not pushed.**
- **Checks:** `check-notes-settings.sh` exit 0. It ran typecheck, lint, build:demo, build, the notes-relay tests, the ratchet and the lockfile check.
- **Ratchet, counted by reading:** className **117 → 108**. The rest is unchanged: style 1, spread 0, raw buttons 14. `.dsa/baseline.json` is lowered. Both look-alike estimators find **0**.
  - Raw buttons did not fall. The old settings nav's `<button>` sat inside a `render` prop, which the count skips, so it was never counted.
- **Pictures:**
  - `pnpm shots` full run: 530 of 530 passed.
  - Against `shots/before/vale-foundation`, only `settings*` pictures differ.
  - `-g settings`: 74 of 74 passed, medium included. Set: `$SP/shots/after/vale-notes-settings/`.
- **For Sean:** 16 pictures in `$SP/shots/built/vale/` (I looked at them):
  - `drawn/settings--settings__{phone,desktop}__{graphite,stone}.png`
  - `undrawn/settings--{accounts,manage-account,appearance}__{phone,desktop}__{graphite,stone}.png`
- **ADR:** 0104. DC1 is recorded as Proposed, with app spec question 1.

## Built, screen by screen

**Settings (T0)** — `features/settings/index.tsx`, `sections.ts`
- The page is on unicron's `SettingsFrame`, driven by `sections.ts`. Each section now has a one-line `description`.
- **Groups:** four overline groups: ACCOUNTS, MAIL, CALENDAR AND NOTES and VALE. Each section keeps the condition it has today. A team member sees three sections and no groups.
- **Gateway updates** is no longer a section. Its rows show under About for the gateway's owner. The `gateway` id still lands on About.
- **Desktop:**
  - Page head: `SETTINGS // PERSONAL + WORK`, title "Settings".
  - The 204 px section list sits beside one column up to 720 px.
  - Breadcrumb: `SETTINGS // {SECTION}`.
  - Status: `Vale {version}`, only where the desktop updater knows the version. The web build shows none.
- **Phone and medium:**
  - The page head, then the drawn ACCOUNTS rows, then `ALL SETTINGS // 08` and the section list.
  - Each section pushes. The top bar's Back, or the status line's Back at medium width, returns to the list.
- **Find a setting:** a `SearchField` that looks through each section's name, line and keywords. It shows from ten sections up, counted on every section the person has, so it does not vanish while someone types.
- **Saving** (`settings/save.ts`, `save-failed.tsx`): changes save silently. A failed save leaves the control on its stored value, with one critical line under the row in the server's words. Mail's switches, choices and check interval use it.
- **Loading:** Accounts shows three skeleton rows while it reads.
- `section-header.tsx` is retired.

**Accounts (T1)** — `features/accounts.tsx`, `oauth-sign-in.tsx`, `settings/account-step.ts`, `settings/account-screen-head.tsx`
- **Caption:** one line by build: this device, a gateway, or the web demo.
- **ACCOUNTS NN:** one `FieldRow` per account.
  - Value: the provider's name, then the state after `//`.
  - Description: the address, then "Synced Thu 09:16", or the error in critical text.
  - Action: MANAGE, or SIGN IN in its loading state. A failed sign-in shows a critical line under the row.
- **ADD AN ACCOUNT:** six `NavItem`s in X8's order. A provider this build cannot add is off, with its reason as a visible line. Each opens today's form in the column. `startAddAccount()` opens Accounts and focuses the first provider.
- **GATEWAY** (the gateway's owner only): SIGNED IN · This gateway · SIGN OUT. It replaces the old button under the section list.
- **Manage**, pushed in the column: ADDRESS, PROVIDER, MAIL (with SIGN IN when it applies) and CALENDARS AND CONTACTS (CONNECT when not connected).
  - Then REMOVE ACCOUNT, a ghost-destructive button, asks through `useConfirm`. Focus starts on Cancel. `window.confirm` is gone.
  - On a desktop a text button "Accounts" leads back. Elsewhere the page's own Back closes Manage first.
- **Team member:** one block and SIGN OUT.

**Appearance (T9):** moved into the frame unchanged (THEME chips).

**Scenarios** in `core/demo-scenarios/settings.ts`: `settings-save-fails`, `sign-in-needed`, `gateway-owner`.

**Scenes** in `scenes/settings.mjs`. Every one asserts.

| Scene | What it checks |
|---|---|
| `settings` | Every section opens from the list at desktop, phone and medium. Back returns to the list where it is pushed. The list has one current item, and the sidebar's Settings item is `page`. The drawn `Gmail // sign-in needed` row has SIGN IN |
| `settings-phone-index` | The four groups |
| `settings-find` | No field under ten sections. Once a person has ten, typing narrows the list |
| `settings-accounts` | Pictures only |
| `settings-manage-account` | The four rows and REMOVE ACCOUNT |
| `settings-remove-account` | It asks, with focus on Cancel |
| `settings-save-failed` | The switch returns, one line shows, and no toast is raised |
| `settings-member` | Three sections and the block |
| `settings-gateway` | The owner's GATEWAY row, and the owner's sections |
| `settings-appearance` | The chips switch the whole app, the choice survives a reload, and the picture ends on its own theme |

- The kept scene names are unchanged.

## Self-check, rules.md §12 (Settings page, Accounts, Manage, Appearance; by eye, no density meter)

- **Density:** no hot spot. The heaviest element is the page title. The content column reads first.
- **Structure:** every row, header and list comes from unicron's parts, on the 4 px grid. There are 32 px between groups and the rows' own spacing inside them.
- **Fidelity:** no glass, gradient or shadow.
- **Signal:** the identity color appears only on the sidebar's COMPOSE, the current item's soft tile and the focus edge. Critical ink only carries errors and REMOVE ACCOUNT, always with words.
- **One primary:** the sidebar's create button. Settings adds none; the forms' Add account and Connect each stand alone in their screen.
- **Flaw:** on a phone there is a 56 px gap between `ALL SETTINGS // 08` and the first group. That gap is the frame's padding under the overview.

## Inventory (brief 2.6), kept row by row

- The page (ADR-0075): kept. It is now the frame, and ADR-0104 is a proposal.
- Accounts: kept. That includes the add forms for all six providers, the own-client form, connecting calendars, removing an account, signing in again, the team member's card and signing out of the gateway (now the GATEWAY row).
- Mail, Signatures and templates, AI, Notifications, Calendar (with the second zone), Shortcuts and Team members keep today's rows inside the frame.
- Gateway updates: kept, under About.
- About: kept. It shows on the desktop app.
- Appearance: kept.

## Left out, and why

- **Rows the frames draw with no data behind them (W4, W6):** undo-send, notify for, week numbers, week starts, default alert, the Summaries switch, and Follow system (Q11).
- **Notes section:** still hidden. It is c8's.
- **The drawn rows below ACCOUNTS on a phone:** none of them has a real setting.
- **Find a setting:** never shows yet. The most sections any build has is nine: the desktop app, or a gateway's owner. The field appears once Notes is shown. I proved the narrowing in a trial with the threshold set to 5 (`$SP/shots/trial-c1-find/`). That change is not committed.
- **Mail's success toasts** ("Images wait until you ask"): left for c7, which rebuilds Mail.
- **About's two groups** and `isDesktopApp()` for About: left for c9.

## Unicron gaps

1. **`SettingsFrame`'s current item:** the frame sets `aria-current="page"` on the open section, the same as the sidebar's Settings item. T0 asks for `true`. Screen: Settings on desktop.
2. **`SettingsFrame` "Find a setting":** the frame's `search` slot counts the filtered sections, so the field would disappear mid-search. Vale draws its own field in `head`. Ask: count every section, or add a `searchable` flag. Screen: Settings.
3. **`SettingsFrame` detail column:** it has no slot before the section head. On a phone the demo notice stands under the head. Screen: any section in `--demo`.
4. **Gap under the overview:** the frame's padding under `overview` (pb-8), plus the list inset, leaves 56 px between `ALL SETTINGS` and its first group. Screen: Settings on a phone.
5. **Section names in the list:** cut at 204 px ("Signatures and templ…", "AI summaries and repl…"). Screen: Settings on desktop.

## Asks for other lanes

- **mail-search** (owns `app/phone-chrome.tsx`): the phone's `TopBar` gets no `title` while a section is pushed. Mobile / 16 draws "Settings" centred there. The frame's section head shows the name, so this is not urgent.
- **mail-search:** the sidebar keeps Mail's groups while Settings is open (f3's question 7).

## Questions for Sean

1. **DC1 (app spec question 1):** should the shared `SettingsFrame` replace the flat page and ADR-0075's list?
2. Should provider names show as drawn ("Fastmail", "Gmail")? The demo's accounts are generic IMAP, so they read "IMAP".
3. "Find a setting" is hidden until ten sections exist, which is only after Notes is shown. Is that fine?
4. Should REMOVE ACCOUNT show in the web demo, where the demo's core refuses with its own words?

## Not verified

- `pnpm ds:ratchet` itself. The counts are by reading, and the look-alikes are the estimators'.
- A real OAuth sign-in again, CONNECT on a real core, and a removal that succeeds. In the demo all three throw, and I saw the error lines only.
- The real updater's version in the status line (Tauri only).
- The gateway owner's About and Team members. Their gateway endpoints are not stubbed, so they were not opened.
- The medium width's back button beyond the `settings` scene.
- Tauri, WebKit, a real phone and screen readers.
- No server of mine is left running. The harness stops its own.
