# Vale c8-settings-notes-keys-ai: Notes, Shortcuts and gestures, AI summaries and replies

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane notes-settings, slice c8 (briefs T5, T6, T7). No drawn frames._

## Summary

- **Commits:** `3794d4b` (the slice) and `dcb1598` (Notes' import and export lines wrap on a phone) on `wt/vale-notes-settings` in `/home/user/wt/vale-notes-settings`, on top of `652f26c`. **Not pushed.**
- **Checks:** `check-notes-settings.sh` exit 0: typecheck, lint (no warnings), build:demo, build, relay tests, the ratchet and the lockfile proof.
- **Ratchet (counted by reading):** className **80 → 74** (baseline lowered in the commit), style 0, spread 0, raw buttons 11 (unchanged; the key capture adds none). Look-alike estimator: 0.
- **Pictures:** full `pnpm shots`: 820 of 832 passed. The 12 failures are all in mail-search's scene files (see Asks): `mail-summary` and `search-all` (4 each) break because of this slice's changes, with a tested patch; `mail-screener` (4) was already broken by c7's rename (c7's ask). Every `settings*` and `notes*` scene passes, medium included. Lane set in `$SP/shots/after/vale-notes-settings/`.
- **For Sean:** 32 PNGs at 2× in `$SP/shots/built/vale/undrawn/`:
  - `settings--{notes,encryption,sync-setup,import,shortcuts,shortcuts-capture,ai,ai-key}__{phone,desktop}__{graphite,stone}.png`
- **ADR:** 0111 (`docs/decisions/0111-settings-notes-keys-ai.md`) with its row in `docs/architecture.md`.

## Built, screen by screen

- **Settings › Notes (T5)**, new section, `features/notes/notes-settings.tsx`; shown to everyone except a team member (CALENDAR AND NOTES group). The demo now has nine sections; a gateway owner and the desktop app have ten, so "Find a setting" shows for them.
  - SYNC: SYNC BETWEEN DEVICES (Off / Connecting… / Up to date / "Not syncing" + the relay's words in critical text) with SET UP or CHANGE. END-TO-END ENCRYPTION Off/On with TURN ON (off with "Needs sync between devices." until a relay is set). Once on: KEY as a `SecretField` (hold to show, Copy, 90 s clipboard clear).
  - Set-up form (`relay-dialog.tsx`, form layer 640 / full screen on a phone): RELAY ADDRESS, ACCESS TOKEN (keychain or gateway helper), ENCRYPTION KEY only for an encrypted relay, TURN ON SYNC or SAVE, TURN OFF SYNC. Silent save; a refusal stays in the form as a compact critical banner.
  - Encryption question (`relay-setup.ts`): `useConfirm` + `ConfirmDialogConsequences` with three lines; yes TURN ON loads while it unshares and saves the key; focus on Cancel.
  - READING: the two ToggleRows, silent saves with the failure line.
  - MOVING: IMPORT opens the import form (`import-dialog.tsx`): three NavItems with one line each, primary CHOOSE A FOLDER…, secondary CHOOSE FILES…, segmented Progress + "Importing…", "Imported N notes." + DONE, the caption. EXPORT: toast "Saved notes to {path}".
  - The Notes More menu is removed from the notes page head. `openSyncSetup()` now opens Settings › Notes; new `openNotesImport()` opens it with the import form (the empty list's IMPORT).
- **Shortcuts and gestures (T6)**, `features/grammar.tsx`:
  - A picture of the tiles as set (two rows, as States / 01: leading, then trailing), plain bars, `aria-hidden` + `inert`. Four FieldRows LEADING / TRAILING, OUTER ("A full swipe runs it.") / MIDDLE / INNER → slots `right` / `left` / `leftLong` / `rightLong`, CHANGE opening an AdaptiveMenu of `SWIPE_CHOICES`.
  - KEYS IN MAIL, KEYS IN CALENDAR: a FieldRow per command, a ghost Button with the key as a Kbd; capture ("Press a key…", Esc cancels); a taken key swaps with toast "Swapped with {command}"; ADD KEY; REMOVE in the row's menu. Label column widened through the `--c-field-row-label-width` knob in `styles/settings.css`.
  - THESE DON'T CHANGE: Esc, ?, ⌘K, ⌥N (hidden for a team member), ⌘, ⌘\ ⌘Z (Ctrl on non-Mac).
  - RESET KEYS (secondary) disabled with "Nothing differs from the defaults."; once used, toast with UNDO. Caption "Keys follow you to every device on your account."
- **AI summaries and replies (T7)**, `features/ai-settings.tsx`: caption first; MODEL RUNS as four RadioRows; address Text Field (saves on leave); MODEL as CHANGE + menu, or a Text Field when the server lists none/can't be asked; API KEY write-only + SAVE, then "Saved in your system keychain" (or the gateway's sealed store) with REPLACE and REMOVE (asks first); CONNECTION row (Checking… / Connected. / error + TRY AGAIN); "What's sent" caption kept. No toasts.
- **Scenarios** (`core/demo-scenarios/settings.ts`): `settings-kept` now also keeps notes prefs, swipes, keys, AI prefs and whether a key is saved; new `notes-synced`, `notes-encrypted`, `ai-local`.
- **Scenes** (all asserting except where noted):
  - `scenes/settings.mjs`: kept `settings-shortcuts`, `settings-ai`; new `settings-notes`, `settings-notes-kept`, `settings-sync-setup`, `settings-sync-from-notes`, `settings-encryption-confirm`, `settings-encryption-on`, `settings-shortcuts-capture`, `settings-shortcuts-kept`, `settings-ai-key`, `settings-ai-kept`. `settings` and `settings-phone-index` now count nine sections.
  - `scenes/notes.mjs`: kept names `notes-import` (now from the empty list into Settings › Notes), `notes-sync`, `notes-more` (no More menu; every item works from Settings › Notes), `notes-relay-error` and `notes-share-no-relay` (OPEN SYNC lands on Settings › Notes). The `notesMenu` helper is replaced by `notesSettings`.

Brief asserting scenes, where: remap + swap toast → `settings-shortcuts-capture`; encryption three lines + focus on Cancel → `settings-encryption-confirm`; More menu gone and every item in Settings › Notes → `notes-more`; `openSyncSetup()` → `settings-sync-from-notes`, `notes-relay-error`, `notes-share-no-relay`; rows survive a reload → `settings-notes-kept`, `settings-sync-setup`, `settings-encryption-on`, `settings-shortcuts-kept`, `settings-ai-kept`.

## Inventory (brief 2.5 last row, 2.6), kept row by row

- Sync between devices: kept (set up, change, turn off, the status, the relay's error).
- End-to-end encryption: kept (turn on with its three consequences, the key with copy, pasting a key, replacing a key).
- Import (folder and files, the report) and Export: kept.
- Find text in images, Move checked items down: kept.
- Swipes (four slots, every choice, the Screener's caption): kept.
- Keys (every command, capture, swap, remove, add, reset): kept, plus UNDO on reset.
- AI (four providers, addresses, models listed or typed, keys saved/replaced/removed, the connection check and its error, "What's sent"): kept.

## Self-check, rules.md §12 (Notes, Shortcuts; also AI; by eye, no density meter)

- Only unicron parts on the 4 px grid; groups 32 apart; rows keep their own spacing. Plain elements only for layout and the picture's bars (`bg-surface-raised`, the token Skeleton uses).
- One primary at most: Notes and Shortcuts add none on the page (RESET KEYS is secondary); forms have one (TURN ON SYNC/SAVE, CHOOSE A FOLDER…/DONE); the question's yes; AI's SAVE on the key form is the one primary there.
- No hot spot, glass, gradient or shadow. The identity fill appears only on the picture's primary tiles (as the swipe draws them) and the primaries. Critical ink only on errors and REMOVE.
- **Flaws:** the key rows are 64 px tall (a 32 px button in a 52 px row); FieldRow's overflow button sits on the label's baseline, a little above the key; on a phone the import form's primary is an icon float button (the form layer's rule), so CHOOSE A FOLDER… shows as a folder glyph.

## Left out, and why

- **Departures from the brief** (small, for Sean): the swipe picture is two rows (leading, trailing) rather than one, so four 80 px tiles fit at 390 px. DONE is the import form's primary (the form layer always has one) and Cancel still shows beside it on desktop. A new device joining an encrypted relay sees ENCRYPTION KEY only after the relay has said it needs one (the banner's OPEN SYNC leads there); before, the field was always there.
- The brief's glyphs `key` and `link--off` are not in unicron's set: `password` and `unlink` stand in.
- W6: no Summaries switch.

## Unicron gaps

1. **Icons `key` and `link--off`** missing from the curated Carbon set. Screen: Settings › Notes, "Turn on end-to-end encryption?".
2. **Key capture / FieldRow:** FieldRow has no slot for a control that should sit vertically centred with its trailing overflow; the ⋯ rides the label baseline. Screen: Shortcuts and gestures.
3. **Skeleton as a still picture:** Skeleton always means loading (it pulses, and the harness waits on it). A static "placeholder bar" variant would let the swipe picture use a unicron part. Screen: Shortcuts and gestures.
4. **FieldRow label column** at 140 px cuts long command names onto two lines; Vale widens it through the knob for the key rows only. Screen: Shortcuts and gestures.

## Asks for other lanes

- **mail-search, needed at the merge** (owns `scenes/mail.mjs` and `scenes/search.mjs`; I did not edit them). Tested patch: `$SP/handoff/apps/vale-c8-asks-mail-search.patch` (with it, `-g mail-summary -g search-all` passed 8 of 8; then reverted).
  - `mail-summary` picks the model with `selectOption` on a "Model" combobox. MODEL is now a row with CHANGE and a menu: press `group "Model"` › `Change`, then `menuitemradio` (a `radio` in the sheet on a phone) "llama3.2".
  - `search-all` asserts that Notes is *not* a settings section (`!names.includes("Notes")`). Notes is shown now: `names.includes("Notes")`.
  - `mail-screener` still needs c7's ask (the switch is named "Screener").

- **mail-search** (owns `components/editor-frame.tsx`): an optional prop on `FormLayerForm` to leave out Cancel once a form's work is done (the import form's DONE).
- **mail-search** (owns `lib/keys.ts`): `FIXED_KEYS` lists only Esc, ⌘K, ⌥N and ?; T6 lists ⌘, ⌘\ and ⌘Z too, so `grammar.tsx` keeps its own list of seven facts. Moving those three into `FIXED_KEYS` would give X7's list and T6 one source.
- **mail-search** (a1, the swipe slot mapping): `grammar.tsx` shows tiles with today's words (Read, Archive, Star, Tomorrow, Next week, Remind, Newsletters) and the brief M1 slot map. If a1 changes tile words or the mapping, the picture's `TILE` table and `SLOTS` follow at the merge.
- **mail-search** (command menu): the AI section's line changed to "Summaries and suggested replies from a model you choose." and Notes is a new section in `sections.ts`; nothing in the command menu needs to change.

## Questions for Sean

1. The swipe picture as two rows (leading, trailing) instead of one: fine?
2. Should OPEN SYNC (banner, share form) open the set-up form directly, rather than Settings › Notes? I followed the slice: the section.
3. RESET KEYS: I added UNDO on its toast, since the reset can't be taken back otherwise. Keep, or ask first instead?
4. REMOVE on a saved API key now asks first (the key can't come back). Keep?

## Not verified

- `pnpm ds:ratchet` itself (counts by reading; look-alikes by the estimator).
- A real relay, real encryption round trip on two devices, the system keychain, a real model server, the desktop's clipboard clear. All ran on Chromium with demo data; the demo's relay is a refused local socket shown as up to date by a scenario.
- Screen readers, WebKit, Tauri, a real phone.
- I looked at about 14 pictures; the rest passed their asserting scenes unseen.
- No server of mine is left running; the harness serves on port 0 and stops its own.
