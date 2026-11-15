# Vale c7-settings-mail-calendar: Mail, Signatures and templates, Calendar, Notifications

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane notes-settings, slice c7 (briefs T2, T3, T4, T8). No drawn frames._

## Summary

- **Commit:** `652f26c` on `wt/vale-notes-settings` in `/home/user/wt/vale-notes-settings`, on top of `720e772`. **Not pushed.**
- **Checks:** `check-notes-settings.sh` exit 0. It ran typecheck, lint (no warnings), build:demo, build, relay tests, the ratchet and the lockfile check.
- **Ratchet (counted by reading):** className 80 → 80, style 0, spread 0, raw buttons 11. The baseline is unchanged.
  - The count did not fall because the old overrides in these files sat on plain elements, which the count skips.
  - The only counted overrides left in this lane are in `grammar.tsx`, `relay-dialog.tsx` and `import-dialog.tsx`, which belong to c8 and T5.
- **Look-alikes:** the estimator found 0.
- **Pictures:** `pnpm shots -g settings` passed 126 of 126 (desktop, phone and medium; graphite and stone). They are in `$SP/shots/after/vale-notes-settings/`.
- **For Sean:** 28 PNGs at 2× in `$SP/shots/built/vale/undrawn/`:
  - `settings--{mail,senders,signatures,signature-edit,template-form,calendar,notifications}__{phone,desktop}__{graphite,stone}.png`
- **ADR:** 0110, with its row in `docs/architecture.md`.

## Built, screen by screen

These are in `section-bodies.tsx` and the files the slice owns. The new shared parts are `settings/setting-block.tsx` (an overline group, a region named by its header) and `settings/row-size.ts`.

- **Mail (T2)**
  - READING: three RadioRows for REMOTE IMAGES, and chips for MARK AS READ with the chosen choice's line under them.
  - REPLYING: three ToggleRows. Write below the quote is off, with its reason shown, while quoting is off.
  - SENDING: UNDO SEND "10 seconds", read from `UNDO_SECONDS`, with no action.
  - CHECKING: CHANGE opens an AdaptiveMenu: a menu on desktop, a sheet on a phone.
  - SCREENER: the Screener toggle.
  - SENDERS YOU DECIDED: shows a count. Each row is a compact ListRow with one or two tags and the way back. A second decision is in the row's menu.
  - Every save is silent. The old toasts are gone.
- **Signatures and templates (T3)**
  - One FieldRow per account, showing the signature's first line or "No signature".
  - EDIT opens the form layer with the RichEditor and FormatBar, and SAVE.
  - TEMPLATES shows a count and NEW TEMPLATE. Each template is a row with the subject as its meta. Pressing a row opens the form: NAME, SUBJECT with its helper, the text, and SAVE TEMPLATE.
  - DELETE is in the row's menu. Its toast "Deleted {name}" has UNDO.
  - Closing a form with changes asks "Discard changes?".
- **Calendar (T4)**
  - CALLS.
  - MENU BAR, which is not shown on a gateway. Show what's next is off, with its reason, while the menu bar is off.
  - TIME: SECOND TIME ZONE (ZonePicker), and WEEK STARTS from `firstDayOfWeek()` as a fact.
- **Notifications (T8)**
  - Two RadioRows. "On the phone's schedule" saves at once.
  - The relay form: address with the set-up guide, token ("Saved. Leave empty to keep it."), and the UnifiedPush address. The primary is CONNECT TO RELAY, then SAVE. A failure shows a compact critical Banner.
  - ACCOUNTS ON THE RELAY: each account has the tag INSTANT, WAITING or NEEDS ATTENTION.
  - SEND A TEST shows the toast "Test sent".
- **Scenarios** (`core/demo-scenarios/settings.ts`):
  - `settings-save-fails` now also fails the Screener, Calendar and Notifications saves.
  - New: `settings-kept` (saved settings survive a reload in the tab), `senders-decided` and `relay-connected`.
- **Scenes** (`scenes/settings.mjs`), all asserting:
  - Names kept: `settings-mail`, `settings-signatures`, `settings-calendar`, `settings-phone`, `settings-second-zone`, `settings-save-failed` (now on "Quote the message").
  - New: `settings-mail-kept`, `settings-senders-decided`, `settings-signature-edit`, `settings-template-form`, `settings-template-delete`, `settings-calendar-kept`, `settings-calendar-save-failed`, `settings-notifications-relay`, `settings-notifications-schedule`.

## Inventory (brief 2.6), kept row by row

- **Mail:** every row is kept: images, mark as read, quoting, write below, receipts, the check interval, the Screener, and decided senders with every way back.
- **Signatures and templates:** kept. Each account's signature, and a template's new, edit, delete and undo.
- **Calendar:** kept. Calls, both menu-bar switches, and the second zone.
- **Notifications:** kept. Both modes, the relay form with all three fields and the guide link, account status with errors and notes, the relay's error, and the test.

## Self-check, rules.md §12

Checked on Mail and on Notifications, by eye. The density meter was not run.

- **Parts:** only unicron parts, on the 4 px grid. Groups are 32 apart, and each row keeps its own spacing.
- **Primary:** one per screen at most. Mail and Calendar add none. Notifications has CONNECT TO RELAY or SAVE, and SEND A TEST is secondary.
- **Hot spots:** none. There is no glass, gradient or shadow.
- **Signal:** critical ink only on failure lines and on DELETE. Tags carry their meaning in words.

**Flaws:**
- On a phone, a sender row with two tags squeezes the name to three lines (see the Unicron gaps).
- ListRow's 16 px inset puts its text 16 px right of the FieldRow labels above it.

## Left out, and why

- **No data behind them:** Notify for (W4), the Summaries switch (W6), week numbers and the default alert (W4). Undo send is shown as a fact.
- **No account:** "Add an account first." is coded, but the section is not shown without an account, as T0 says.
- **The "Phone's schedule" tag** stays for accounts the relay can't watch. The brief names only three tags, but dropping it would hide something true.

## Unicron gaps

1. **ListRow compact with two badges at 390 px:** the title wraps to three lines. A tag line under the title, or badges that wrap, would fix it. Screen: Settings › Mail on a phone.
2. **ListRow and FieldRow insets differ:** ListRow insets 16 px and FieldRow none, so mixed lists in one group don't line up. Screen: Mail › Senders you decided; Templates.
3. **RadioRow has no group label:** the REMOTE IMAGES label comes from a stacked FieldRow around a RadioGroup. Screen: Mail.

## Asks for other lanes

- **mail-search** owns `scenes/mail.mjs`. In the `mail-screener` scene (line 465), the switch is now named "Screener", not "Screen first-time senders". This must change at the merge, or that scene fails.

## Questions for Sean

1. The brief draws no description for "Calendar in the menu bar". I kept "While it's on, closing the window keeps Vale running there." because it says what the switch does. Keep it?
2. Show what's next used to be hidden while the menu bar is off. It now shows, off, with its reason. Which do you prefer?
3. WEEK STARTS shows "From your device's region." as its description. Is that wanted, or should it show the bare fact?

## Not verified

- `pnpm ds:ratchet` itself. The counts were made by reading, and look-alikes come from the estimator.
- A real core, relay or phone push, and the desktop menu bar. Everything ran on Chromium with demo data.
- Screen readers, WebKit and Tauri.
- I looked at about 12 of the pictures. The rest passed their asserting scenes but were not looked at.
- No server of mine is left running. The harness serves on port 0 and stops its own server.
