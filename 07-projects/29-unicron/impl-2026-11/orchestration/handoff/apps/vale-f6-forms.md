# Vale f6-forms: forms and questions, built once

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice f6 of the Vale rebuild. It builds brief X6 and the form and question layers of section 3.2._

## Summary

- **Commit:** `eb782e9` "Forms and questions built once: the form layer, the leave guard, the confirm question (ADR-0087)" on `claude/keen-ritchie-q2hgb2` in `/home/user/Vale`, on top of `2426e85`. **Not pushed.**
- **Checks:** `check.sh` exit 0: typecheck, lint (no warnings), build:demo, build, notes-relay, ratchet, lockfile.
- **Ratchet, read from the source:** className overrides **129 → 122**; 1 style, 0 spread, 15 plain buttons. `.dsa/baseline.json` is lowered. Look-alikes by the estimator: **0**.
- **Pictures:** `pnpm shots` 464 of 464 (the 430 from before with their old names, and 34 new, medium width included). Set: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-f6/`. Against f5's set, only the form scenes differ (list below).
- **For Sean:** 8 pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/undrawn/`.
- **ADR:** 0087 is taken. The next free number is **0088**.

## What was built

### The form layer (`components/editor-frame.tsx`)

`FormLayer` is the layer. The form inside draws itself with `FormLayerForm`.

| Width | Form |
|---|---|
| Desktop and medium | A dialog: `form` 640, `compose` 720. Header: overline, the item's name as typed, the close button. Pinned footer: Cancel, then the one primary. `footerStart` stands at the footer's left |
| The phone's shells | The whole screen. `TopBar`: close, the title, the primary as a float button (`checkmark`; `send--alt` for mail). `footerStart` is a row at the foot. The sending strip stays below it |

- ⌘ or Ctrl+Enter runs the primary. Esc closes. A press outside never closes a form.
- The layer is named by overline and title: "New message Saturday ferry". The old names ("New message", "New event") still find it.
- `error` shows the server's words in a compact critical banner above the actions.
- The first field is the one marked `data-form-focus` (or the composer's `data-composer-focus`).
- On a phone the layer ends at `--keyboard-inset`, for every form.
- `EditorFrame` and `EditorHeader` are gone. Nothing else used them.

### The leave guard (`lib/leave-guard.ts`)

- `useLeaveGuard(dirty, discard?)`. `dirty` is a value or a function read when leaving.
- **In the form layer:** Esc, close and Cancel ask "Discard changes?". DISCARD closes. KEEP EDITING is the no and takes focus. Esc in the question keeps editing.
- **In the pane:** `guardPlaces` wraps the places store (`app/ui-store.ts`). A change of section, place, Search, Settings, a jump, an open note or the browser's Back waits for the answer. `leaveThen(run)` is for moves the store does not see (another row, a key that moves rows). `LeaveQuestion` is mounted in `App.tsx`.
- No form stands in the pane yet. I drove the guard with a trial (a guard in `Root`, a scene; both removed): section switch, KEEP EDITING, Settings with DISCARD, and Back with DISCARD passed at desktop and phone.

### The confirm question (`lib/confirm.tsx`)

`useConfirm()` returns `ask(question)` (a promise of the answer) and `question(children?, body?)` (the element to render). Over unicron's `ConfirmDialog`: 480 on a desktop, a sheet on a phone, focus on the no. `run` keeps it open while the yes works and shows the server's words if it fails. `tone` defaults to destructive. No caller yet.

### Forms on the layer

| Form | Asks when | Notes |
|---|---|---|
| Composer (`compose`) | it holds a recipient, subject, text or file. The signature alone does not count | Desktop: tools at the footer's left, Send with Send later at the right. Phone: Send in the top row; Send later is a clock button in the tools row |
| Event editor | a value differs from when it opened | |
| Contact editor | the same; pasted signature text counts | Still a dialog on a desktop until b6 |
| Split editor | the same | "Delete split" is `footerStart` |
| Smart group, smart folder | the same | "Delete group", "Delete folder" likewise |

- Fields are as they were. The layer pads the sides, so the rows lost their own side padding (`find-a-time.tsx` too).
- The three small forms show a failed save in the form's banner now, not a toast.

### Scenes

- New, all asserting: `discard-question`, `form-layer-compose`, `form-layer-split` (mail), `form-layer-event` (calendar), `form-layer-contact` (contacts), `form-layer-smart-folder` (notes). The form-layer scenes run at desktop, phone and medium.
- `helpers.mjs`: `discardQuestion`, `closeForm`, `formLayer` (parts and size, Esc untouched, asks with writing, KEEP EDITING, Ctrl+Enter).
- `discard-question` checks: an empty message closes at once; text asks; focus on KEEP EDITING; 480 wide, a sheet on a phone; Esc keeps; the close button asks; DISCARD closes; a message reopened by Undo asks; KEEP EDITING keeps it.
- Old scenes fixed: `shell.mjs` `leave` and `toast-placement` close a written message with `closeForm`.

## Pictures for Sean

In `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/vale/undrawn/`, phone and desktop, graphite and stone:

- `shell--discard-question__…`
- `shell--form-layer-compose__…`

I looked at the four stone pictures at 2× and the same screens in graphite at 1×.

**Self-check, rules.md §12** (by eye; the density meter was not run): parts and type are unicron's; one primary per layer (Send with its Send later half; DISCARD in the question); critical color carries the word DISCARD; no glass, shadow or gradient. Flaws:
- The question has only a title, so a 24 px gap stands empty between title and buttons.
- The composer's fields, format bar and tool row are the old ones inside the new layer. The mail lane rebuilds them (M6).
- The event editor shows its title twice: in the header and in its own field.

## Pictures that changed against f5

`mail-compose`, `mail-reply`, `mail-send-later`, `mail-send-later-time`, `mail-split-new`, `calendar-event-new`, `calendar-find-time`, `contacts-new`, `contacts-edit`, `contacts-smart-group`, `notes-smart-folder`. All are forms on the new layer. Nothing else differs by 100 pixels.

## Left out, and why

- **The per-feature questions** (remove account, remove member, delete event, merge, block sender, remove lock, stop sharing, cancel booking) and the two `window.confirm` calls: each lane's, with `useConfirm`.
- **UNDO on a deleted split, smart group or smart folder:** each lane's.
- **A message reopened from the Outbox going back to its time:** the mail lane's.
- **Overline `NEW MESSAGE // PERSONAL`, `REPLY //`, `FORWARD //`:** the composer says "New message" for all three. The mail lane's.
- **Quick Note, booking links, Save as template, calendar sets:** not moved onto the layer. Not in this slice's list.

## Departures from the brief

- **Commit trailer** names Claude Fable 5.2, as the session's attribution rule says.
- **The question stands beside the form, not nested in it.** Nested, unicron draws no scrim over the form (gap 1). The layer ignores a second close while the question is open.
- **`useConfirm` returns an element to render,** not a global host, so a body of `RadioRow`s redraws from the caller's state.
- **Files outside the owned list:** `app/ui-store.ts` (the store wrapped with `guardPlaces`, and the list of place keys), `App.tsx` (mounts `LeaveQuestion`), `features/calendar/find-a-time.tsx` (side padding), `scenes/helpers.mjs`, `scenes/shell.mjs` (`leave`).

## Unicron gaps

1. **A dialog nested in a dialog has no scrim.** A question over a form sat on the same surface. Screen: Discard changes?
2. **`DialogFooter sticky` takes the gap above it,** so the last field touches its rule. The layer adds 16 px in a wrapper. Screen: every form.
3. **`FloatButton` has no loading state.** A phone's primary is disabled while it saves. Screen: every phone form.
4. **`ConfirmDialog` with a title only** leaves an empty body gap. Screen: Discard changes?
5. **No part for a full-screen form.** The layer composes `SheetContent height="full"`, `TopBar` and `SheetBody`, and needs one `className` for the keyboard inset.
6. **A full-height sheet still draws the grabber.** Screen: every phone form.

## Questions for Sean

1. **DC4.** Forms are dialogs on a desktop. Right, or should an editor stay a side panel so the list stays in view?
2. **DC10.** A reply closed untouched asks, since it holds a recipient. Right, or only once something is typed?
3. Should "Discard changes?" carry one line under it ("What you wrote is lost.")?
4. On a phone, Send later is a clock button in the tools row. The brief wants a long press on Send plus a More sheet; fine until the mail lane builds it?
5. The header shows the name as typed, and the form's own field shows it again. Keep both?

## Not verified

- **`pnpm ds:ratchet` itself;** counted by reading, look-alikes by the estimator.
- **A real form in the pane.** Only the trial. Known limits (in the ADR): Back then KEEP EDITING leaves the history one step behind; quick create from another section opens its form while the question waits; Calendar's range is not guarded.
- **⌘+Enter.** Only Ctrl+Enter was driven.
- **`useConfirm`:** type-checked only; no caller.
- **A failed save's banner** in the three small forms: seen once by accident (a folder with no rule), not asserted.
- **The keyboard inset on iOS,** drag-and-drop of files onto the composer, the grabber's drag on a full-screen form, screen readers.
- **Tauri, WebKit, a real phone.** Chromium on demo data only.
- **Of 464 pictures** I looked at about 20; the rest passed their scenes unseen.
- **CI, Rust:** nothing pushed; no Rust file changed.
- **The workspace baton** is not updated; the orchestrator owns it.

## For the lanes

- A form: `<FormLayer open onClose size?>` around a keyed form that returns `<FormLayerForm overline title primary onSubmit error? footerStart?>`. Call `useLeaveGuard(dirty)` in it. Mark the first field `data-form-focus`. Do not pad the sides.
- After a save, call your own close. Only Esc, close and Cancel go through the guard.
- A form in the pane: `useLeaveGuard(dirty, closeIt)` outside any `FormLayer`. Wrap row picks and row keys in `leaveThen(() => select(id))`.
- A question: `const confirm = useConfirm()`, `await confirm.ask({ title, description, confirmLabel, run })`, and render `{confirm.question()}`.
- Scenes: `closeForm(app)` closes a written form; `formLayer(app, { open, write, primary, width })` checks a new form.
- No server of mine is left running.
