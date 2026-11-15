# Vale c4: first run and adding an account (brief X8)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Lane notes-settings, worktree `/home/user/wt/vale-notes-settings`, branch `wt/vale-notes-settings`. Not pushed._

## Summary

- **Commit:** `b62991b` First run in the focus frame, and adding an account as its second step (ADR-0107).
- **Checks:** `check-notes-settings.sh` exit 0: typecheck, lint (0 warnings), build:demo, build, the notes-relay tests, the ratchet and the lockfile.
- **Ratchet, counted by reading:** className 92 → 92, style 0, spread 0, plain buttons 12. None of the files this slice owns had an override left to remove, and the new screens add none, so `.dsa/baseline.json` is unchanged. The look-alike estimator finds 0.
- **Scenes:** `pnpm shots -g onboarding -g settings -g shell -g mail-inbox -g search`: 172 of 172 pass. `--size medium -g onboarding`: 12 of 12 pass.
- **Pictures for Sean** (2×, in `$SP/shots/built/vale/undrawn/`), each looked at: `onboarding--welcome`, `onboarding--add-account`, `onboarding--browser-wait`, `settings--add-account`, phone and desktop, graphite and stone (16 files).

## Built, screen by screen

**The gate** (`features/onboarding/first-run-gate.tsx`, `first-run.ts`)
- It decides once, when the first accounts read settles. First run shows when there is no account, the person is not a team member, and NOT NOW was not chosen on this device (`localStorage` `vale.first-run.not-now`).
- It draws nothing until the read settles. A failed read lets the app in.
- The app stays mounted and hidden while first run shows (`Activity`).
- `startFirstRun()` (Mail's ADD ACCOUNT) now opens step 1. `startAddAccount()` is unchanged.

**Step 1: welcome** (`first-run-screens.tsx`)
- The frame is `AppFrame` > `AppFrameFocus`, with the lockup and the folio `Step 01 // 02`.
- `PageHead sm`: WELCOME, then "Add your first account.", then the storage line for this build.
- The six providers come from `ProviderList` (`accounts.tsx`), the same list as Settings' ADD AN ACCOUNT.
- A provider this build cannot add is off. Its reason shows as a line tied by `aria-describedby`, and it stays in the tab order.
- Then "Calendars and notes on this device work without an account." and a text button NOT NOW. This step has no primary.

**Step 2: add {provider}** (`accounts.tsx` `AddAccountStep`; `onboarding/add-place.ts` and `add-form.tsx`)
- One form serves both places. In the focus frame its head is BACK plus the page head "Add {provider}". In Settings it uses the pushed screen's head.
- Password providers use `TextField`s:
  - Always: EMAIL ADDRESS, NAME ON SENT MAIL, and the secret with its help line and HOW link.
  - Other (IMAP): USERNAME, plus INCOMING (IMAP) and OUTGOING (SMTP), each with SERVER, PORT and SECURITY.
  - Other (JMAP): SESSION URL and USERNAME.
  - CALENDARS AND CONTACTS only where the preset asks for it.
  - ADD ACCOUNT, with "Checked before saving." under it.
- Gmail and Outlook show:
  - the browser line, the three scopes and the "stays" line;
  - the optional address field;
  - a compact info Banner about the warning page;
  - CONTINUE IN BROWSER. While it waits it keeps its word in the loading state, with "Finish signing in in your browser", the line about coming back, and CANCEL.
  - Then USE YOUR OWN CLIENT or CHANGE CLIENT.
- The own-client form has CLIENT ID, CLIENT SECRET (Google only), the instructions, the guide link, SAVE CLIENT, REMOVE CLIENT and CANCEL. A build with no client opens on it.
- Errors show in a compact critical Banner above the primary. The form keeps what was typed. CANCEL ends the wait quietly.
- On a phone the primary is full width at the foot and sticks above the keyboard (`--keyboard-inset`).
- CONNECT under Manage now uses `TextField`s too.

**Done:** Mail opens with `FIRST SYNC // {name}` and the toast "Added {address}". From Settings, adding returns to the list with the same toast.

**Demo scenarios** (`core/demo-scenarios/settings.ts`): `accounts-addable`, `wrong-password`, `oauth-waits`, `first-run-skipped`.

**Scenes**
- `outside.mjs`:
  - pictures: `onboarding-welcome`, `-password`, `-imap`, `-wrong-password`, `-oauth-wait`, `-own-client`, `-done`;
  - asserting only: `-disabled-provider` and `-not-now` (NOT NOW enters the app and survives a reload; Mail's ADD ACCOUNT reopens step 1).
- `settings.mjs`: `settings-add-account` and `settings-add-account-done`.

## Brief section-2 inventory, kept row by row

- **First run and adding an account** (Mail's empty state, `accounts.tsx`, `oauth-sign-in.tsx`): kept.
  - Every provider, field, help line, link, scope line and warning is still there, and so are the own-client form and its remove.
  - Mail's empty state stays for anyone who chose NOT NOW.
- **Accounts** (T1): the rows, MANAGE and SIGN IN, CONNECT, REMOVE, the gateway's SIGN OUT and the member's block are unchanged. ADD AN ACCOUNT now opens step 2 in the column.

## rules.md §12 self-check (welcome step, both themes)

- **Density:** the only heavy thing is the title, and the screen's heading is exempt. The rows and lines are light, so there are no hot spots. Groups are 32 apart and items 16 or 4 apart, so the ratio is 1:2 or wider.
- **Structure:** every text uses a role (overline, title, body, label, caption, folio). Spacing is on the 4 px scale (gaps 4, 16, 32; the frame's 48). Reading text sits on the 4 px grid.
- **Aesthetic:** no glass, no gradient, no cards. It is rules and space. Both themes differ only through tokens.
- **Signal:** the identity color is only the lockup tile. There is no primary on this step (decisions §4 allows this), and nothing is live.
- Step 2 and Settings have one primary each.

## Left out, and why

- **The default demo never shows first run.** It always has its sample accounts, and the web preview cannot add an account. Only the `no-account` scenario reaches it.
- **No Esc or browser Back from step 2 to step 1.** BACK is a button. Esc inside a filled form would risk losing the typing.
- **Settings on a phone:** the primary is sticky but not pinned to the screen's foot when the form is shorter than the screen. The pushed column has no fill to push against.

## Unicron gaps

- **`AppFrameFocus` has no foot slot for the primary on a phone** (X8 phone; also Lockdown and Synapse unlock and sign-in). Vale builds it with a sticky plain `div`, using `--keyboard-inset` and the safe-area inset.
- **No text-link part.** Help lines use a plain `<a>` with `underline` for HOW and the step-by-step guide.

## Requests to other owners

- **mail-search:** any scene that wants Mail's no-account state should now use `scenario: ["no-account", "first-run-skipped"]`. With `no-account` alone, first run takes over the screen.
- **mail-search (`mail/index.tsx`):** the empty state's ADD ACCOUNT still uses the old `Empty*` parts. Brief M1 wants `EmptyState` "MAIL" with the body "Gmail, Outlook, iCloud, Fastmail or any IMAP account." The call to `startFirstRun()` stays.

## Questions for Sean

1. Is BACK, a text button above the step 2 title, the right way back to step 1? The brief names none.
2. Step 2 titles name the provider ("Add Gmail"), and the two Others read "Add IMAP account" and "Add JMAP account". Is that right?
3. Should first run also open for a gateway's owner who has no account? It does today, because the brief's conditions do not exclude it.
4. The folio reads "Step 01 // 02" because the folio role sets no case. Should it be in capitals, as the brief writes it?

## Not verified

- A real browser sign-in, a real server's refusal, and a real CANCEL. The demo scenarios stand in for the core's behavior.
- The on-screen keyboard lifting the primary on a real phone.
- The Tauri desktop app.
- `pnpm ds:ratchet` itself. The counts come from reading the source, and the look-alikes come only from the estimator.
