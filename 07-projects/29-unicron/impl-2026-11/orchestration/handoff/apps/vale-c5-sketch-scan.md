# Vale c5: sketches, scans and images (briefs N3, N4)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane notes-settings, worktree `/home/user/wt/vale-notes-settings`, branch `wt/vale-notes-settings`. Not pushed._

## Summary

- **Commit:** `e77ebe6` Sketches, scans and images on unicron: viewer layers, toolbars, the viewer (ADR-0108).
- **Checks:** `check-notes-settings.sh` exit 0 (typecheck, lint with 0 warnings, build:demo, build, relay tests, ratchet, lockfile).
- **Ratchet, counted by reading:** className 92 → 87, style 0, spread 0, plain buttons 12 → 11. `.dsa/baseline.json` lowered in the commit. Look-alike estimator: 0. (It flagged `ScanSheet` and `SketchSheet` as near `Sheet` once their root became a single local component, so the exports are now `ScanDocument` and `SketchPad`. `note-editor.tsx` imports the new names; nothing else imported them.)
- **Scenes:** `-g notes -g shell -g search -g status`: 276 of 276 pass. The slice at medium: 18 of 18 pass. Final run after the rename: 50 of 50.
- **Pictures for Sean** (2×, `$SP/shots/built/vale/undrawn/`, each looked at): `notes--sketch`, `notes--scan-capture`, `notes--scan`, `notes--image-viewer`. Each one at phone and desktop, in graphite and stone (16 files).

## Built, screen by screen

**Sketch** (`sketch-sheet.tsx`, `sketch-store.ts`)
- It is an `AdaptiveDialog` at size viewer (960). On a phone it fills the screen.
- **Header:** SKETCH, then "Sketch" or "Edit sketch", then close.
- **Paper:** the canvas sits on `--c-sketch-paper`. The paper wrapper carries the `light` class, so the empty caption "Draw with a mouse, a finger or a pen." uses the stone ink in both themes.
- **Toolbar "Drawing tools":** it sits above the canvas on a desktop and below it on a phone, where it scrolls sideways. It holds:
  - Pen, Marker and Eraser (toggles; one is always pressed);
  - the inks as `ToggleGroup` squares on paper;
  - Thickness: Fine, Medium and Bold, drawn as square bars;
  - Undo, Redo and Clear (Clear asks nothing);
  - More room, and Full screen on desktop only.
- **Primary:** ADD TO NOTE, or SAVE SKETCH when editing, beside CANCEL.
- **Closing with new strokes** asks "Discard changes?", with focus on KEEP EDITING.
- **Phone:** a new sketch is upright (1000 × 1600), in the same stored format.
- **A sketch this device can't edit** opens as its picture with "This sketch can't be edited here.". It used to show an error toast.

**Scan** (`scan-sheet.tsx`)
- It is a viewer layer titled "Scan a document", with the overline `SCAN // PAGE 01`.
- **Capture step:**
  - It shows the line "The text in it becomes searchable. It is read on this device.".
  - TAKE A PHOTO is the primary and CHOOSE A FILE the secondary.
  - Once there are pages, a text button ADD N PAGES TO NOTE appears.
  - A photo that can't be read shows a compact critical Banner.
- **Adjust step:**
  - The photo has four corner handles. Each is named, for example "Top left: 12% across, 8% down". The arrow keys move a handle by 1%, and by 5% with Shift.
  - Beside the photo is the page as it will be added, squared and in the chosen look.
  - LOOK is a `FilterChipGroup`.
  - WHOLE PHOTO is kept.
  - The pages so far are `FileChip`s, each with Remove.
  - The buttons are RETAKE, NEXT PAGE and ADD TO NOTE (or ADD N PAGES TO NOTE).
  - Closing with a page taken asks first.

**Image in a note** (`note-image.tsx`)
- On hover or focus, a `Toolbar` "Image" appears: View, Edit sketch, Text in image and Describe. On touch screens it is always shown. Pressing it does not move the note's selection.
- **Text in image** is a popover (a sheet on a phone) with COPY (`useCopy`) and ADD TO NOTE.
- **Describe** is a popover with a `TextField`. Enter or closing keeps the text; Esc drops it.
- **Placeholders:**
  - a Skeleton while loading;
  - "Unlock notes to see this image." for a locked note;
  - "This image isn't on this device yet.";
  - a labelled web-image placeholder with SHOW FROM {host}.

**Viewer** (`image-viewer.tsx`)
- It fills the screen at every width.
- **Header:** the overline `IMAGE 02 // 03`, then the description as the title ("No description yet" when there is none), then Actual size (a toggle), Save image and Close.
- **Previous and next:** neutral FloatButtons at the sides on desktop and medium widths. On a phone they sit at the start of a bottom row. Swipe and ← → work too.

**Scenario:** `notes-images` (in `core/demo-scenarios/notes.ts`). "Icon axis ideas" holds a sketch, the hue ramps and a scanned page whose text has already been read.

**Scenes** (`notes.mjs`)
- `notes-sketch` keeps its name and now draws two strokes.
- New scenes:
  - `notes-sketch-empty`
  - `notes-sketch-edit` (asserts draw, clear, undo, redo, the discard question, add, edit and save)
  - `notes-scan-capture`
  - `notes-scan-adjust`
  - `notes-scan-corners` (asserts the arrow keys and the announced name)
  - `notes-scan-pages` (asserts two pages added from files)
  - `notes-image-toolbar`
  - `notes-image-text`
  - `notes-image-viewer` (asserts buttons on a phone and ← → on a desktop)

## Brief section-2 inventory, kept row by row

- **Sketches** (`sketch-sheet`, `lib/sketch`): everything is kept: pen pressure, the three tools, every ink, three thicknesses, undo and redo with their keys, clear, More room, add, and edit-replaces. `lib/sketch.ts` is unchanged.
- **Scans, text in images, the viewer:**
  - Kept: camera and file, auto-found corners, dragging and arrow keys on the corners, the whole photo, the three looks, multi-page, removing a page, and "Scanned document, page N of M".
  - Kept: View, Edit sketch, Text in image (copy and add), the description, the blocked web image with its show button, and the locked and missing placeholders.
  - Kept in the viewer: fit or actual size, Save (core on Tauri, download on web), previous and next, swipe, and the arrow keys.
  - `lib/scan.ts` and `image-text-runner.tsx` are unchanged.

## rules.md §12 self-check (sketch viewer, both themes; by eye, no meter run)

- **Density:** the drawing is the content and reads first. The heaviest marks are the pressed tool and the pressed ink (inverted ink), plus the single primary, which is exempt. No hot spot. Groups sit 12 or 24 apart; items in the toolbar sit 4 apart, separated by hairlines.
- **Structure:** every text uses a role (overline, lead title, caption, button). Spacing is on the 4 px scale.
- **Aesthetic:** square throughout. The round dots are gone. No glass, gradient or shadow.
- **Signal:** one primary per layer. The identity color appears only on the primary. Ink colors appear only as content squares on the paper.

## Left out, and why

- **The desktop viewer's previous and next are not drawn as a detail bottom row**, and on a phone they are not unicron's `AppFrameBottomRow`. That part registers with the app frame, so a second one inside a layer would clobber the shell's own row. The phone row is a plain layout div holding FloatButtons (see the gaps below).
- **"More room (full screen)"** is split into two controls: More room (taller paper, today's feature) and a Full screen toggle on desktop. I did this so nothing is lost.
- **The look is not drawn over the whole photo.** It made the desk noise. It is shown on the result preview instead.

## Unicron gaps

1. **`AppFrameBottomRow` cannot be used inside a layer** (screen: the image viewer on a phone). The fix needs a detail-row variant that does not register with the frame.
2. **`SheetHeaderActions` does not reserve room in `SheetHeader`** (screen: the image viewer). Vale pads a wrapper by 112 px. On a phone a long description wraps to three lines next to the three buttons.
3. **`ToolbarToggle` takes no children** (screen: sketch inks and thickness). They use a `ToggleGroup` nested in the `Toolbar` instead. That works, because Base UI shares the arrow keys.
4. **A full-size dialog keeps its full height when its content is short** (screen: sketch and scan at medium width), which leaves an empty lower half.

## Requests to other owners

- **mail-search (`app/phone-chrome`, the frame):** none needed. A layer-safe detail row (gap 1) would replace the plain row in `image-viewer.tsx`.

## Questions for Sean

1. Should a new phone sketch be upright (1000 × 1600) while a desktop sketch stays landscape?
2. Is it right to split the brief's "More room (full screen)" into More room and Full screen?
3. On the adjust step, is it right to show the result preview beside the photo instead of drawing the look over the photo?
4. Should the image toolbar always show on touch screens (no hover there), as built?

## Not verified

- A real camera, pen pressure, a real swipe, and the on-device reader on a real scan. The scenario sets the text.
- The Tauri save path, which only runs in the desktop app.
- `pnpm ds:ratchet` itself. I counted by reading, and the look-alikes come only from the estimator.
- Screen readers: names and roles are asserted by scenes but were not heard.
- **Servers:** `pnpm shots` and my debug driver (`$SP/c5dbg/`) use port 0 and stop themselves. Nothing is left running.
