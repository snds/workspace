# Vale f8-writing: the recipient field, the rich-text field, the format bar

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-14. Slice f8 of the Vale rebuild. It builds the shared writing parts of brief 1.4 and takes the lanes' starting pictures. I resumed an earlier run that an account limit cut off. I kept its uncommitted work, checked it, fixed it and finished it._

## Summary

- **Commit:** `cf54a80` "Writing parts built once: the recipient field, the rich-text field and the format bar (ADR-0089)" on `claude/keen-ritchie-q2hgb2` in `/home/user/Vale`, on top of `ccdfc91`. **Not pushed.** The orchestrator makes the three lane worktrees from this commit.
- **Checks:** `check.sh` gave exit 0. It ran typecheck, lint, build:demo, build, notes-relay, the ratchet and the lockfile check.
- **Ratchet, read from the source:** className overrides went from **118 to 117**. The rest is 1 style, 0 spread and 14 plain buttons. The estimator finds **0 look-alikes**. I lowered `.dsa/baseline.json`.
- **Pictures:** all 496 of 496 passed. The after set is in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-f8/`.
- **Lanes' before set:** all 496 of 496 passed, in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/before/vale-foundation/`. Both sets come from the tree that was committed.
- **For Sean:** 8 pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/undrawn/`:
  - `mail--recipients__{phone,desktop}__{graphite,stone}.png`
  - `notes--format-bar__{phone,desktop}__{graphite,stone}.png`
- **ADR:** 0089 is now taken. The next free number is **0090**.

## What I inherited, and what I did with it

| Inherited (uncommitted) | Verdict | What I did |
|---|---|---|
| `components/recipient-field.tsx` and `recipients.ts` | Sound, apart from one problem: `{...input}` spread onto `ChipField` raised spread props from 0 to 1, so the ratchet failed | Removed the spread. The props are now explicit: `placeholder`, and `focusFirst` for the composer's first focus. `inputMode="email"` is now always on |
| `components/rich-editor.tsx`, `use-rich-editor.ts`, `format-bar.tsx` | Sound, apart from one problem: Link lost the chosen words. When focus came back to the text, the caret moved, so the link went in as new text | The link layer now keeps the range that was chosen when it opened, and applies the link or removes it on that range |
| Callers moved onto the parts (composer, event form, signatures, templates, note, team draft) | Sound | In the composer, the Cc button sat low beside the box. It now stands level with the box |
| Scenes `mail-recipients`, `mail-format-bar`, `notes-format-bar`, and the `formatBar` helper | Sound, apart from one problem: Ctrl+A did not select the text in headless Chromium, so the run failed | They select the text with `selectText()`. The scene now also checks that the words are selected before it presses Link |
| ADR-0089 and its architecture row | Not written | Wrote both |

## What was built, screen by screen

- **Compose (`mail-compose`, `mail-reply`, `form-layer-compose`):**
  - FROM is a labelled select.
  - TO and CC are recipient fields. CC is a text button beside the To box.
  - SUBJECT is a `TextField`.
  - MESSAGE is the rich-text field, with the format bar on the bottom edge of its box.
- **Recipients (`mail-recipients`, new, asserting, for Sean):**
  - Chips show the person's name. The address is in a tooltip and is read out after the name.
  - The list shows up to six suggestions: an Initial Tile S, the name and the address in mono.
  - Enter or a comma takes a suggestion. An address typed out in full is kept as typed. A pasted list splits on commas and semicolons.
  - Backspace takes the last chip off, and each chip's remove button takes that chip off.
  - Text that is not an address becomes one critical chip, read out as "not an address". The line "Fix or remove the address in red." appears under the field.
  - Send is then off. On desktop it points at that line through `aria-describedby`. Ctrl+Enter does not send either.
  - Esc closes only the list. The input is a combobox with `aria-expanded`, `aria-controls` and `aria-activedescendant`.
- **Format bar in mail (`mail-format-bar`, new, asserting):**
  - The buttons, in order: Bold, Italic, Link, Bulleted list, Numbered list, Quote, Code.
  - The bar is one Tab stop. ArrowRight, Home and End move along it.
  - Bold goes on and off over the selection, and focus stays in the text.
  - Link opens a popover on desktop and a sheet on a phone. It refuses `ftp:` and says why. It links the selected words, focus comes back to the text, the toggle shows as on, and Remove takes the link off.
- **Note (`notes-note`, `notes-format-bar`, new, asserting, for Sean):**
  - The note uses the shared bar with Heading and Checklist added, then Link to a note, Add image, Scan a document and Sketch.
  - On desktop the bar is docked at the foot of the column. On a phone it is in keyboard mode: it sits above `--keyboard-inset` and scrolls sideways, and End brings its last button into view.
  - Checklist shows as on in a checklist row.
- **Signatures (`settings-signatures`):** each account has a rich-text field named `{ACCOUNT} // {ADDRESS}`, with its bar and a secondary SAVE. Templates use the same field.
- **New event (`calendar-event-new`, `form-layer-event`):** guests are now the recipient field, labelled INVITE. The form does not save while a guest is not an address.
- **Team draft:** "Reply together" uses the rich-text field. Someone reading along gets no bar.

Pictures that differ from f7 by more than 100 pixels are compose, send later, the event form and the zone and date pickers opened from it, the note scenes, signatures, the discard question and copy-blocked. All of these screens hold a field or a bar that changed. I looked at 12 of them.

## Left out, and why

- **The composer's Formatting toggle, its More menu, and the phone bar above the keyboard in compose** (brief M6) belong to the mail lane. The bar's `keyboard` mode is built and the note uses it. Compose keeps its bar on the field.
- **Signatures and Templates as Field Rows with EDIT** (brief T3) belong to the settings lane.
- **The INVITE helper lines in the brief's words, and the rest of the event form** (brief C3) belong to the calendar lane. The old invitation line stays.
- **The note's tint** (DC3) and the `[[` popover belong to the notes lane.
- **One file outside the owned list:** `features/notes/note-detail.tsx`. Two class changes make the note column fill the pane, so the docked bar sits at its foot.

## Unicron gaps

1. **`ChipField` has no trailing slot.** Brief M6 puts CC in the field's trailing slot, so CC stands beside the box instead. Screen: compose.
2. **`ChipField` has no built-in suggestion list or combobox mode.** The app hangs a `Popover` from an invisible trigger and builds the listbox itself. Screens: compose and the event form.
3. **`FormLayer`'s phone float button cannot take `aria-describedby`.** On a phone, Send is off, but it does not point at its reason. Screen: compose on a phone.
4. **There is no rich-text field box.** `RichEditor` composes `fieldBoxVariants` and `Label` by hand. Screens: compose, signatures, templates and the team draft.
5. **`Toolbar` has no "never take focus on press" option.** A wrapper `div` calls `preventDefault` on mousedown. Screen: every format bar.

## Questions for Sean

1. **Code in mail's format bar.** The brief lists it, and mail never had it before. Should it stay?
2. **CC placement.** CC sits beside the To box, not inside its trailing slot. Is that fine, or should I ask Unicron for the slot?
3. **INVITE wording.** The event form's guest field is labelled INVITE, as brief C3 has it. It used to say "Guests". Is the new word right?

## Not verified

- **`pnpm ds:ratchet` itself.** I counted by reading and estimated look-alikes with the tool.
- **Screen readers.** The chip names, the combobox and the toolbar roles are only checked by the scenes. Nothing was heard with a real screen reader.
- **The on-screen keyboard on a real phone.** I did not test `keyboard` mode against a real iOS or Android keyboard. The scenes run with an inset of 0.
- **Paste** was tested with a synthetic `ClipboardEvent`, not the system clipboard.
- **A stray hairline in the desktop recipients picture.** A rule shows to the right of the suggestion list, at the level of the list's bottom edge. I did not trace which element draws it.
- **Pictures.** Of the 496, I looked at about 16.
- **CI and Rust.** Nothing was pushed, and no Rust file changed.
- **The workspace baton** is not updated. The orchestrator owns it.
- **Servers.** `pnpm shots` starts and stops its own server. I left none running. `ss` is not installed here, so I could not list ports.

## For the lanes

- **A recipient field:**
  `<RecipientField id label value onChange onProblem? placeholder? focusFirst? />`
  The value is the old string. Check it with `hasWrongAddress(value)`. The reason line's id is `recipientProblemId(id)`.
- **A rich-text field:**
  `const editor = useRichEditor({ html, placeholder, focusFirst, label, compact })`
  then `<RichEditor editor label fill? bar={<FormatBar editor />} />`
- **A format bar:**
  `<FormatBar editor heading? checklist? actions? mode="field|docked|keyboard" />`
  Pass `ToolbarButton`s in `actions`. The knobs are `--c-format-bar-*` in `styles/mail.css`.
- **The scene helper:** `formatBar(app, within, names)` in `helpers.mjs` asserts the order, the single Tab stop, the keys, and Bold.
