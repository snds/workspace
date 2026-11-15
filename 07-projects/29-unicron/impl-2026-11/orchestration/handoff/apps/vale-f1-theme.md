# Vale f1-theme: Unicron 1.0 pre-release, Vale's theme, Geist, Carbon icons, a Theme setting

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice f1 of the Vale rebuild. Every screen is on the new look in its old layout. No screen is finished in the new layout, so no pictures went to Sean's folder._

## Summary

- **Commit:** `40504e7` "unicron 1.0: Vale's theme, Geist, Carbon icons and a Theme setting, on the old layouts (ADR-0082)" on `claude/keen-ritchie-q2hgb2` in `/home/user/Vale`, on top of `9af7c33`. **Not pushed.**
- **Checks:** `check.sh` exit 0: typecheck, lint, build:demo, build, notes-relay 18 of 18, ratchet, lockfile.
- **Ratchet, read from the source:** className overrides **208 → 137**, style overrides **2 → 1**, spread 0, raw elements 16. `.dsa/baseline.json` is lowered to match (`dsaVersion` kept).
- **Look-alikes, estimated:** 0 (the estimator said 1 before this slice, the local `Toggle`). Still 0 if every Unicron 1.0 export were in use.
- **Pictures:** `pnpm shots` 300 of 300: the 296 from before and a new `settings-appearance` scene. Set: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/vale-f1/`.
- **ADR:** 0082 is taken. The next free number is **0083**.

## Pre-release check

- `scratchpad/prerelease/` holds pre.2 of both packages. I vendored pre.2 only.
- **Every export the foundation list names is in pre.2's `dist`,** with the props the list asks for: `AppFrameSidebar`, `AppFrameStatusLine` and `StatusItem`, `AppFrameTopRow`, `AppFrameBottomRow` (`variant="detail"`), `AppFrameAccessory`, `AppFrameScrollEdge`, `AppFrameFocus`, `SettingsFrame`, `useViewport`, `useScrollMinimize`, `PageHead` (`switcher`, `actions`, `meta`), `TopBar`, `NavItem` and `NavSection` (`mark`, `checked`, `swatch`, `action`, `checkable`), `TabBar` (`onReselect`; draws nothing under two sections), `FloatButton` (`mark`), `Accessory` (`onOpen`), `AppLockup`, `ListRow`, `SwipeRow`, `FieldRow`, `ToggleRow`, `FilterChipGroup`, `SectionHeader` (`variant="index"`), `Banner` (`size="compact"`), `EmptyState` (`tone="critical"`), `AdaptiveDialog`, `AdaptiveMenu`, `AdaptivePopover`, `ConfirmDialog` (`children`), `PopoverHeader`, `Toaster` (strip slot, through the frame), `ChipField`, `RadioRow`, `Toolbar`, `SplitButton`, `Tile`, `Highlight`, `CalendarEvent`, `NeedsYou`, `SummaryBlock`, `MetaList`, `FileChip`, `Composer`, `QrCode`, `SearchField`, `TruncatedText`, and a key in the mark slot (`mark={{ keys: "/" }}`).
- **Nothing on that list is missing.** The gaps I found are in "Unicron gaps" below.
- **There is no CHANGELOG to read for pre.2.** The tarball ships none, and the repo's `packages/ui/CHANGELOG.md` stops at 0.24.0 (the 1.0 entry is written at release). I followed `docs/07-migrating-to-1.0.md` and `docs/05-consuming.md` on Unicron's branch, and confirmed the tarball's files match that branch's build.

## What was built

### Packages and install

- `vendor/unicron/unicron-ui-1.0.0-pre.2.tgz` and `unicron-tokens-1.0.0-pre.2.tgz` at the repo root.
- `apps/web/package.json`: both lines are `file:../../vendor/unicron/…`. `pnpm-workspace.yaml`: the override is `file:vendor/unicron/unicron-tokens-1.0.0-pre.2.tgz`. All through `upnpm.sh`.
- **Dropped from `apps/web`:** `@fontsource-variable/inter`, `material-symbols`, and `sonner` (see "Toasts"). `next-themes` kept.
- **Added by `@unicron/ui`:** `@fontsource-variable/geist`, `@fontsource-variable/geist-mono`, `qrcode-generator` 2.0.4.
- **`apps/gateway/Dockerfile` copies `vendor/` before it installs.** Without that line the image build would fail in CI's `images` job: the Dockerfile copies only the manifests, and a `file:` tarball must be there to install. This file was not on my list. The change is one `COPY` line.
- **The lockfile proof** (`vale-gw2/bin/frozen-check.sh`) now copies `vendor/**/*.tgz`. Proven: it passes on the good lockfile and fails on a wrong tarball hash, a wrong specifier, and a missing version. The old script (no vendor copy) fails on the good lockfile, which is why it had to change.

### Theme

- `<html lang="en" data-theme="vale">` in `apps/web/index.html`. `next-themes` keeps `attribute="class"`.
- `theme-color`: the two hard-coded metas are gone. `src/lib/theme-color.ts` sets one from the computed `--surface-ground`, on load and on every change of the root's class or `data-theme`.
- `tauri.conf.json` sets no window color. Not changed.

### Settings → Appearance (brief T9)

- New section, shown to everyone, a team member too. `features/appearance-settings.tsx`.
- One `FieldRow` THEME (stacked on a phone) with a single-choice `FilterChipGroup`: SYSTEM · STONE · GRAPHITE.
- Tooltips: Stone "Light", Graphite "Dark", System "Follows your device's light or dark setting."
- Saves through `next-themes`' store with its values `system`, `light`, `dark`.
- Command menu: "Use light mode" and "Use dark mode" are now "Theme: System", "Theme: Stone", "Theme: Graphite". Typing "light", "dark" or "mode" finds them.
- `SettingsSection` in `app/ui-store.ts` gains `"appearance"`.

### Icons

- Codemod: 379 names rewritten in 77 files, 89 left alone (same word in both sets), 5 `fill` props turned into filled names.
- **The codemod's unmapped list** (10 places, 6 names), and what each became:

| Name | Where | Now |
|---|---|---|
| `progress_activity` | `gateway-updates.tsx`, `updates/about-section.tsx` | Button `loading` |
| `progress_activity` | `mail/conversation-view.tsx` (attachment save) | `Spinner` |
| `person_off` | `conversation-view.tsx` (2), `screener-settings.tsx` | `user--minus` |
| `forward` | `conversation-view.tsx` | `vale--forward`, registered in `src/app/icons.ts`: Carbon's `reply`, mirrored |
| `waving_hand` | `conversation-view.tsx` (first-time sender notice) | `information` |
| `unsubscribe` | `mail/unsubscribe.tsx` | no glyph; the button says "Unsubscribe" |
| `format_color_reset` | `notes/note-color-menu.tsx` | an empty swatch; its name and tooltip still say "No color" |

- **Figma's glyph for a place:** create buttons are `edit` (mail) and `add` (the other three); "More" menus are `overflow-menu--horizontal`; "New contact" in the command menu is `user--multiple`; the Screener's "Screen out" swipe is `user--minus`, as in the menus.
- Removed: `fill`, `weight`, `grade`, `opticalSize`, and the shell's `--c-nav-icon-*` animation. The toolbar star is `star--filled` when starred.
- `className="size-*"` → `size` prop: 58 converted, 2 dropped (a control already sets that size), 12 kept (an icon inside a Button that asks for 20 px; a `size` prop cannot do that).

### Roles

- The four `--vertical-*` hues and all their uses are gone. `grep -rn 'vertical-' apps/web/src` finds nothing.
- `--surface-chrome` → `surface-ground`, `--surface-canvas` → `surface-raised`, `--surface-selected` → `primary-soft`. The three roles are removed.
- Current area in the navigation, a selected row, the agenda's selected day: `primary-soft`.
- Calendar today and now: `primary-fill`. Unread: ink.
- `text-primary` as ink → `text-foreground`; links → `text-primary-text`.
- Swipe reveals: read, archive and "Let in" are the identity fill; the rest are neutral; "Screen out" is `critical-fill` with `critical-on-fill` (it was white text on `bg-destructive`, which is a light red on graphite now).
- **A calendar's own color** is a small square beside its name in the calendars list. It used to tint the checkbox through `--primary`, which would now recolor nothing useful.

### Styles

- `styles/app-extension.css` and the area rules in `index.css` → `styles/shell.css`, `mail.css`, `calendar.css`, `contacts.css`, `notes.css`, `settings.css`. `contacts.css` and `settings.css` hold only a header: those areas have no knobs or rules of their own yet.
- `index.css` keeps the safe-area and keyboard-inset handling.
- The four prose knobs the composer and notes share (`--c-composer-quote-border`, `-quote-text`, `-link`, `-placeholder`) are in `shell.css`.
- **Proof the split changes no pixel:** I built the same rules from one file in the old order and compared 56 pictures (14 scenes). 55 identical, one differs by 4 pixels. The two built stylesheets hold the same 2,507 rule blocks.

### Fixes for what 1.0 broke

| What broke | Fix |
|---|---|
| The Toaster no longer hears `toast` from `sonner` | 66 files import `toast` from `@unicron/ui` |
| A toast has no close button (`closeButton` is not in the type) | A missed event reminder gets a "Dismiss" action; a missed note reminder closes by "Open" |
| `secondary` and `outline` draw alike; a solid button is now the identity color | Invitation answers, the picked free time, tags and labels in the smart folder and group forms, and calendar sets are a pressed `Toggle`. "Restore to" is a `FilterChipGroup` |
| The conversation's subject was squeezed to a sliver on a phone (40 px action buttons) | The subject has a floor; the actions wrap under it |
| Selects cut their words (48 px, wider padding) | Composer From and the swipe selects are `size="sm"`; two dialogs stack their two selects on a phone |
| Menus are as wide as their trigger by default | Six menus take `width="fit"` or `"auto"` |
| A sheet's close button is top right and 48 px | Three sheet headings keep clear of it |
| `Empty`'s title is 32 px | Six `Empty`s in a pane take `size="sm"` |
| `muted` equals the raised surface | Two loading blocks and the note's code block are `accent`; three hovers are `state-hover` |
| A Button's label is mono capitals | The rows of "Link this note" were Buttons, so event titles, names and addresses came out in capitals. They are `Item` rows now |

### Renames, so lanes do not trip the look-alike count

Unicron 1.0 exports these names. A local component with the same name counts as a look-alike once the Unicron part is in use anywhere in the app, so one lane adopting `ListRow` would have failed CI over a file another lane owns.

| Was | Is | File |
|---|---|---|
| `ListRow`, `SearchField` | `EntryRow`, `ListSearch` | `components/list-row.tsx` |
| `NavItem`, `TabBar` | `AreaEntry`, `PhoneAreas` | `app/shell.tsx` |
| `SectionHeader` | `SettingsHeading` | `features/settings/section-header.tsx` |
| `Composer` | `ComposeMail` | `features/mail/composer.tsx` |
| `Composer` | `QuickNoteForm` | `features/notes/quick-note.tsx` |
| `SwipeRow` | `RowSwipe` | `features/mail/swipe-row.tsx` |
| `ToolbarButton` | `ToolButton` | `features/mail/conversation-view.tsx` |
| `Toggle` | `PrefSwitch` | `features/advanced-mail.tsx` |

Accessible names did not change. No scene needed a fix.

### Docs

- `docs/decisions/0082-unicron-1-0.md`: the vendoring line, the new look, every decision above, and DC8 as a proposal. It cites Q11 for the chip words.
- `docs/architecture.md`: the ADR's row, and the "Design system" section rewritten (it described Material Symbols, the area hues and `app-extension.css`).
- `README.md`: the Stack table (icons, type), the design-system paragraph with the swap line.
- `NOTICE`: Material Symbols out; Carbon and Geist through `@unicron/ui`.
- Also `docs/oss-stack.md` (the license list behind `NOTICE`) and the status line of `docs/decisions/0003-material-symbols.md`. Neither was on my list; both would otherwise state something false.

## Verification

- **Twelve named scenes, side by side with the 0.24 set**, phone and desktop, light and dark, all 24 looked at: mail-inbox, mail-conversation, mail-compose, mail-search, calendar-week, calendar-event-new, contacts-person, notes-note, settings-accounts, command-menu, mini-calendar, calendar-booking-page. Pairs: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-f1/pairs-view/`.
- **Every one of the 76 scenes** looked at once on a sheet: its desktop picture in one theme beside its phone picture in the other. So outside the twelve, a scene's other two pictures (the desktop in the second theme, the phone in the first) were not looked at one by one. Sheets: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-f1/sheets-a/` (desktop light, phone dark) and `sheets-b/` (the reverse).
- **Many sheets were looked at before the last small fixes.** The scenes those fixes touch were looked at again; the final run of all 300 passed.
- **What I looked for:** no missing or wrong icon (also checked in the page: no `data-icon-missing`); nothing cut or overlapping; graphite dark and stone light; Vale's indigo the only identity color.
- **Theme, scripted in a browser** (`vale-f1/bin/theme-check.mjs`, 42 checks, both sizes): the chips switch the whole app at once; the choice survives a reload; System follows the device with no reload; `theme-color` follows; arrow keys move between chips; tooltips read Light and Dark; the three commands write the same store; a team member has the section.
- **Packaging:** `apps/web/dist/assets` holds 11 Geist and Geist Mono files and no Material Symbols font. `apps/web/package.json` lists neither `material-symbols` nor `@fontsource-variable/inter`.
- **Ports:** `pnpm shots` and my two scripts each serve `dist` on a free port of their own and stop it. No server of mine is left running.

## Left out, and why

- **Old shapes stay** where they are a lane's to rebuild: 36 `rounded-full`, 7 shadows, 4 `backdrop-blur` (the phone tab bar and three sticky headers). The slice said to fix only what the change breaks.
- **Two solid buttons on most screens:** the floating "new" and a screen's own (Merge, Save, Join). The shell lane moves create into the sidebar and the bottom row.
- **The Toaster stays at `position="top-center"`** and outside an `AppFrame`. At Unicron's default (bottom left) it would cover the old phone tab bar. The shell lane puts it in the frame.
- **Summarize's pressed state** shows only through `aria-pressed` now (its icon has no filled form). The summary card under it shows when it is on.
- **The X3 regroup of the command menu** (a VIEW group, every settings section) is the search lane's. I changed only the theme items.
- **`apps/web/components.json`** still says `"iconLibrary": "material-symbols"`. Nothing reads it.
- **`html-body.tsx`** still names Inter and two hex colors inside the mail frame. That frame is the mail lane's (brief M4).

## Unicron gaps

1. **A toast that stays has no way to close.** `toast()` has one action and no close button, and `duration: Infinity` is allowed. Vale X5 needs "missed reminders stay until closed". Waits: the calendar lane (X5). Today a "Dismiss" action stands in.
2. **A `FilterChip` used as a `TooltipTrigger`'s element loses its `data-slot`,** and `FilterChipGroup` finds chips by that slot, so the arrow keys stop working. No error shows. I wrapped each chip in a `span` trigger. A `tooltip` prop on `FilterChip` (as `IconButton` and `FloatButton` have), or finding chips by role, would fix it. Waits: any lane that wants a hint on a chip.
3. **Every label on `Button`, `Toggle`, `FilterChip` and `Tabs` is forced to capitals.** Vale puts names a person typed there: a split, a contact label, a tag, a calendar set. rules.md 1.3 says to use a name as written. I found no variant that keeps the case. Waits: mail lists (M2), contacts (P1), notes (N1), calendar (C5).
4. **`Checkbox` cannot carry a color.** The calendars list tinted it per calendar. `NavItem swatch` covers the new sidebar; the phone calendars sheet and any checkbox list outside a nav have no part for it. Waits: calendar (C5).
5. **pre.2 ships no CHANGELOG,** so "what changed since 0.24" is only in the migration guide.

## Questions for Sean

1. **DC8.** May the three 2026-10-15 baton rules (frosted menus, round 40 px dialog icon buttons, the floating sheet close) be marked superseded? ADR-0082 records it as a proposal. Unicron 1.0 already draws the new way.
2. **Chip words** System, Stone, Graphite (Q11, cross-app question 8). Built as picked.
3. **Missed reminders.** Is a "Dismiss" action on a missed event reminder fine until Unicron's toast can be closed?
4. **"Screen out" is `user--minus`,** and the first-time sender notice shows the plain information glyph. Carbon has no struck person and no hand. Fine, or should Vale draw its own?
5. **Names in capitals** (gap 3). Should a person's own names keep their case on chips and tabs?

## For the lanes

- **Your stylesheet** is `apps/web/src/styles/<area>.css`. The rules for the layer are at the top of `shell.css`.
- **One identity color.** Do not bring an area hue back. Selected is `primary-soft`; add `edge-l` when you move to `ListRow`.
- **`toast` comes from `@unicron/ui`.** `sonner` is no longer a dependency, so importing it fails the build, on purpose.
- **A chosen state is never a button variant.** Use `Toggle`, `FilterChip` or the part's own `selected`.
- **`DropdownMenuContent` is as wide as its trigger** unless you pass `width="fit"` or `"auto"`.
- **`Empty` in a pane wants `size="sm"`.** `NativeSelect` in a row wants `size="sm"`.
- **A tooltip on a `FilterChip`:** wrap the chip (gap 2).
- **New scene:** `settings-appearance` in `tools/screenshots/scenes/settings.mjs`, with an `assert`. The default run is 300 pictures now.
- **Known rough spots, by area:**
  - Shell: phone tab bar still blurred; rail rows are round; the Toaster is outside a frame.
  - Mail: HTML mail on graphite is unreadable (it was before this slice too: a white frame with pale text); the Tabs row scrolls with no edge cue; the reply and forward buttons, the invite card and the attachment chip keep their old boxes.
  - Calendar: the time grid, month grid and event chips are the old ones with new colors.
  - Notes: a note's color still tints its whole pane (DC3 is the notes lane's).
  - Notes: Quick Note's "Save note" on a phone is still the pill from the old sheet rule.
  - Settings: section rows are `Item`s; the forms use the old labels.

## Not verified

- **`pnpm ds:ratchet` itself.** `dsa` cannot be fetched here. The counts are by reading, and the look-alike count is the estimator's. CI runs the real tool.
- **The gateway image build.** Docker is not available here. I ran the image's install step by hand on the same file set: it passes with `vendor/` and fails without it.
- **CI.** Nothing was pushed. The `images`, `mail-integration`, `jmap-integration` and `release-main` jobs did not run.
- **Rust.** No Rust file changed, so the cargo steps were not re-run.
- **The Tauri desktop shell and the real gateway.** Checked only in a browser on the demo data. `theme-color` has no effect in a Tauri window.
- **A real phone.** Tooltips do not show on touch, so the words Light and Dark are not reachable there.
- **Screen readers.** Not heard. The chips are a labelled radio group, checked by role in the scene.
- **Toasts with the new "Dismiss" action** and the Screener swipe colors: read in code and type-checked, not driven in a browser (the demo raises no missed reminder, and a swipe is a gesture the harness does not make).
- **Medium (768 × 1024) and landscape sizes.** Only desktop and phone were pictured.

## Departures from the brief, in one place

- **Commit trailer.** The brief asked for "Co-Authored-By: Claude Opus 5.5". This session runs as Claude Fable 5.2, and the session's own attribution rule names that model, so the commit says `Claude Fable 5.2`. The `Claude-Session` line is as asked.
- **Files outside the owned list:** `apps/gateway/Dockerfile` (one line, or CI's image build breaks), `docs/oss-stack.md` and `docs/decisions/0003-material-symbols.md` (they would state something false), `tools/screenshots/scenes/settings.mjs` and its README line (the new scene), and three new files: `src/app/icons.ts`, `src/lib/theme-color.ts`, `features/appearance-settings.tsx` (the last was listed).
- **`sonner` dropped** from `apps/web` as well as the two the brief named: nothing imports it, and importing it again would bring back the wrong `toast`.
- **Local components renamed** (table above). The brief's look-alike note asked for it; it touches files the lanes own.
- **300 pictures, not 296:** the new scene.

## Scratch tools I left

All under `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/vale-f1/bin/`: `theme-check.mjs` (the theme checks), `icon-size.cjs` (the size-class converter; `--write` applies), `icon-sites.cjs`, `lookalikes-all.cjs` (the estimator with every Unicron export seeded; needs `SEED=…/vale-f1/unicron-exports.json`), `sheet.py` (a review sheet per scene). Logs are in `…/vale-f1/logs/` (`codemod-dry.txt` is the codemod's dry run).
