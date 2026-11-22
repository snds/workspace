---
title: Unicron 1.0 build contract — names, theme model, icons, components, ownership
type: implementation-spec
status: Active
date: 2026-11-13
related_projects: [29-unicron, 24-vale, 26-synapse, 28-lockdown, 32-warpcore]
---

# Unicron 1.0 build contract

_By Claude · Claude Code (cloud), 2026-11-13. The orchestrating session wrote this from Sean's
[decision record](../design-direction-2026-11.md), the Figma read-out ([figma-tokens.md](figma-tokens.md),
[figma-components.md](figma-components.md)), [rules.md](rules.md) and the
[code map](unicron-repo-map.md). Every build agent reads this file first and follows it exactly.
Where Figma and the decision record are silent, the choice below is the orchestrator's proposal
and is listed in section 9 for Sean._

**Precedence:** Sean's decision record → Figma values → this contract → the four v0.1 docs.
If you find this contract wrong against Figma, do not silently diverge: write the conflict in your
hand-off file and follow Figma for a drawn value, the contract for a name.

## 0. Release shape

- One **major**: `@unicron/tokens` 1.0.0 and `@unicron/ui` 1.0.0. One changeset, written by the
  integrator. Build agents do **not** add changesets.
- A breaking change ships with a codemod (repo rule). It ships inside `@unicron/ui` as the bin
  `unicron-codemod` (section 4).
- Old names stay as aliases wherever a rename would silently drop a Tailwind class (section 1.4).
- Branch: `claude/keen-ritchie-q2hgb2`. Agents work in git worktrees on `wt/<name>` branches and
  never push. The integrator merges.

## 1. Theme model

### 1.1 Two axes

| Axis | Values | Mechanism |
|---|---|---|
| App | `warpcore`, `vale`, `lockdown`, `synapse` | `data-theme="<app>"` on `<html>` (or any subtree root) |
| Ground | graphite (dark), stone (light) | unchanged: `.dark` = graphite; `:root, .light` = stone |

So Figma mode `vale / graphite` is `<html data-theme="vale" class="dark">`. Components never set
either axis. With no `data-theme`, the values are Figma's default mode (warpcore).

### 1.2 Tier 1: theme slots (`--g-theme-*`)

The app axis lives in tier 1 as **slots**, one per Figma primitive, per ground. Tier 2 reads the
stone slot in `:root, .light` and the graphite slot in `.dark`, so the cascade resolves any nesting.

- Slot names (use the Figma **role** names, not the legacy primitive names `bg/surf/org/…`):
  `ground, raised, rule, grid-dot, faint, label, secondary, body, primary-fill, primary-on-fill,
  primary-text, primary-soft, primary-display, live`.
- CSS: `--g-theme-graphite-<slot>` and `--g-theme-stone-<slot>`.
- Sources: `packages/tokens/tokens/themes/<app>.json` (one per app, hex values copied exactly from
  [figma-tokens.json](figma-tokens.json), each with the Figma variable id in `$description`).
  `global.json` carries the default (warpcore) so the path exists with no attribute.
- Build output, all in the one `dist/tokens.css`: `:root { …defaults… }` then
  `[data-theme="<app>"] { …28 slot values… }` per app.
- Shared, not per app (in `global.json`): `needs-you.fill` `#EDE54A`, `needs-you.on-fill` `#1C1C1C`;
  `critical.{fill,on-fill,text,soft}.{graphite,stone}`; `scrim.graphite` `#000000`,
  `scrim.stone` `#141618` at alpha 0.64 (baked in, as in Figma).
- A parity check (`packages/tokens/scripts/figma-parity.mjs`, run in `pnpm test`) compares every
  theme value with a checked-in snapshot of the Figma read-out (`tokens/figma/theme-2026-11.json`).
- The old `--g-neutral-*` ramp and accent ramps stay, unchanged, because apps alias them. They are
  legacy: no core role may point at `--g-neutral-*` after this work except `success/warning/info`
  which keep their accent ramps.

### 1.3 Tier 2: roles

Canonical roles are named as in Figma (path joined with `-`). Flat keys in `semantic.json`.

| Figma role | CSS variable | Light (stone) → | Dark (graphite) → |
|---|---|---|---|
| `surface/ground` | `--surface-ground` | `{theme.stone.ground}` | `{theme.graphite.ground}` |
| `surface/raised` | `--surface-raised` | stone.raised | graphite.raised |
| `surface/scrim` | `--surface-scrim` | `{scrim.stone}` | `{scrim.graphite}` |
| `line/rule` | `--line-rule` | stone.rule | graphite.rule |
| `line/grid-dot` | `--line-grid-dot` | stone.grid-dot | graphite.grid-dot |
| `text/body` | `--text-body` | stone.body | graphite.body |
| `text/secondary` | `--text-secondary` | stone.secondary | graphite.secondary |
| `text/label` | `--text-label` | stone.label | graphite.label |
| `text/faint` | `--text-faint` | stone.faint | graphite.faint |
| `primary/fill` | `--primary-fill` | stone.primary-fill | graphite.primary-fill |
| `primary/on-fill` | `--primary-on-fill` | … | … |
| `primary/text` | `--primary-text` | … | … |
| `primary/soft` | `--primary-soft` | … | … |
| `primary/display` | `--primary-display` | … | … |
| `secondary/live` | `--secondary-live` | stone.live | graphite.live |
| `needs-you/fill` | `--needs-you-fill` | `{needs-you.fill}` | same |
| `needs-you/on-fill` | `--needs-you-on-fill` | `{needs-you.on-fill}` | same |
| `critical/fill` | `--critical-fill` | `{critical.fill.stone}` | `{critical.fill.graphite}` |
| `critical/on-fill` | `--critical-on-fill` | … | … |
| `critical/text` | `--critical-text` | … | … |
| `critical/soft` | `--critical-soft` | … | … |

Every one of these is exposed to Tailwind under the same name (`--color-surface-ground` →
`bg-surface-ground`, `text-primary-text`, `bg-primary-soft`, `text-secondary-live`,
`bg-needs-you-fill`, `text-needs-you-on-fill`, `bg-critical-soft`, `border-line-rule`, …).

### 1.4 The shadcn contract stays, as aliases

Existing role names keep working. Each is a same-tier reference to a canonical role, or a
`color-mix()` of references where Figma has no role.

| Existing role | Now |
|---|---|
| `background` | `{surface-ground}` |
| `foreground`, `card-foreground`, `popover-foreground`, `accent-foreground`, `secondary-foreground` | `{text-body}` |
| `card`, `popover`, `muted`, `secondary` | `{surface-raised}` |
| `accent` (hover and highlight fill) | `color-mix(in oklab, {text-body} 8%, {surface-raised})` |
| `support-foreground` | `{text-secondary}` |
| `muted-foreground`, `muted-foreground-on-fill` | `{text-label}` |
| new `faint-foreground` | `{text-faint}` |
| `primary` / `primary-foreground` | `{primary-fill}` / `{primary-on-fill}` |
| `border` | `{line-rule}` |
| `input` | `{line-rule}` (Figma draws field borders as hairlines; see 9.4) |
| `ring` | `{text-body}` (focus is a solid 2 px ink outline; see 6.2) |
| `destructive` | `{critical-text}` |
| `attention` | `{needs-you-fill}`; `attention-foreground` and `attention-surface` keep a readable amber on stone and take the yellow on graphite (tokens agent solves against the gate) |
| `running`, `running-foreground` | `{secondary-live}`; `running-surface` = `color-mix(in oklab, {secondary-live} 6%, {surface-ground})` (was 14%; at 14% live text on it read Lc 55.6 to 58.6, under the 60 floor; Unicron 27, 2026-11-16) |
| `success*`, `warning*`, `info*` | keep their accent ramps; steps re-picked only if a floor fails on the new grounds |
| `protected` / `-foreground` | `{text-body}` / `{surface-ground}` |
| `sidebar` | `{surface-ground}`; `sidebar-accent` → `{primary-soft}`; `sidebar-border` → `{line-rule}`; `sidebar-foreground` → `{text-secondary}`; `sidebar-accent-foreground` → `{text-body}`; `sidebar-primary*` → primary; `sidebar-ring` → ring |

New state and diff roles (not in Figma; proposals, section 9):

| Role | Value | Use |
|---|---|---|
| `state-hover` | `color-mix(in oklab, {text-body} 6%, transparent)` | hover wash on neutral, transparent controls and rows |
| `state-pressed` | `color-mix(in oklab, {text-body} 10%, transparent)` | pressed wash |
| `diff-added` | a neutral wash: `color-mix(in oklab, {text-body} 8%, {surface-ground})` ([cross-app decisions](cross-app-decisions.md) §11: Synapse's primary-soft and critical-soft read as one color) | added line wash; the `+` and `−` marks always show, color never carries the meaning alone |
| `diff-removed` | `{critical-soft}` | removed line wash |

Solid fills (`primary-fill`, `critical-fill`, the needs-you button) show hover as the fill at 90%
opacity over its background and pressed at 80%, as today's `pfg-hover` / `pfg-active` recipes do.

### 1.5 Scrim

`bg-surface-scrim` is the color. The layer opacity is a tier-3 knob per ground. Graphite:
`--c-scrim-sheet: 0.5`, `--c-scrim-dialog: 0.6`, `--c-scrim-menu: 0.32`. Stone: 1 for all three,
so stone dims at the role's own 0.64 behind sheets, dialogs and menus alike, as Figma's stone
frames draw it (updated 2026-11-16, Unicron 109; it read "the same number in both grounds", which
dimmed stone half as much as drawn). A scrim is never opaque and never blurred. No `backdrop-blur`
anywhere.

### 1.6 Sizes, radius, strokes, spacing

| Token | Tier 1 | Role / Tailwind |
|---|---|---|
| `size/control` 48 | `size.control` 3rem | `--size-control`; Tailwind `--spacing-control` → `h-control`, `size-control`, `min-h-control` |
| `size/touch-min` 44 | `size.touch-min` 2.75rem | `--size-touch-min`; `--spacing-touch-min` |
| `radius/control` 2 | `radius.base` = 0.125rem | `--radius` = 2 px; **every** step `--radius-sm … --radius-4xl` = 2 px |
| `radius/none`, `radius/round` | 0, 999px | `rounded-none`, `rounded-full` (Tailwind's own) |
| stroke 1 px | `stroke.rule` 1px | `--stroke-rule` |
| stroke 2 px | `stroke.emphasis` 2px | `--stroke-emphasis` |

- Spacing has no tokens: Tailwind's 4 px unit is `space/004`. Half steps 2, 6, 10, 14
  (`0.5`, `1.5`, `2.5`, `3.5`) are for inside a component only.
- `rounded-full` is no longer a control shape. Each component that used it re-decides from Figma
  (section 5). Marks (unread, live, indicator dots) are **squares**.
- **Strokes never add height.** A rule on a hug-height part is an inset shadow, not a border.
  Utilities (ui styles agent): `rule-t`, `rule-b`, `rule-l`, `rule-r` (1 px `--line-rule`, composable),
  `rule-box` (1 px all sides), `rule-box-emphasis` (2 px, color from `--rule-color`, default
  `--primary-fill`), `edge-l` (2 px `--primary-fill` left edge for selected rows). A box with a fixed
  height may use a real border.

## 2. Type

- Families: `font.sans` = `"Geist Variable", "Geist", ui-sans-serif, system-ui, sans-serif`;
  `font.mono` = `"Geist Mono Variable", "Geist Mono", ui-monospace, SFMono-Regular, Menlo, monospace`.
  Packages: `@fontsource-variable/geist`, `@fontsource-variable/geist-mono` (replace Inter).
- The 23 roles live in `packages/tokens/tokens/type.json` (DTCG typography composites, values from
  [figma-tokens.md §6](figma-tokens.md#6-type-roles)). The build emits
  `--type-<role>-{family,weight,size,leading,tracking}` and the ui stylesheet defines one
  `@utility type-<role>` each. Role names in code (slash → dash):
  `display, display-compact, title, lead, subtitle, body, body-strong, response, ui, ui-emphasis,
  label, caption, overline, folio, meta, code-inline, code-display, number-hero, number-metric,
  number-index, number-count, brand-wordmark, icon-glyph`.
- `type-overline` sets `text-transform: uppercase` (the only role with a case). Number roles and the
  mono roles set `font-variant-numeric: tabular-nums`.
- Mixed sizes on one line align on the baseline (`items-baseline`).
- Legacy utilities stay as deprecated aliases: `type-page-title` → title, `type-section-title` →
  subtitle, `type-group-title` → label, `type-support` → caption. `type-body`, `type-body-strong`,
  `type-meta` and `type-overline` keep their names and take the new values. `type-measure` stays.
- Components use `type-*` utilities, never raw `text-sm` / `text-xs` / `font-medium`.

## 3. Motion

Unchanged. The motion roles and recipes shipped on 2026-11-12 stand. New moving parts (tab bar
minimize, title collapse, swipe, sheet) use existing roles and recipes, add a contract entry and a
Motion card for any new recipe, and stop under reduced motion. Generic loading never uses the
StatusOrb/RunTrace "working" motion.

## 4. Icons: Carbon

- Source: `@carbon/icons` (Apache-2.0), 32 px art. A script
  (`packages/ui/scripts/build-icons.mjs`) reads the curated list `packages/ui/src/icons/names.json`
  and writes `packages/ui/src/icons/data.gen.ts` (name → inner SVG markup). The generated file is
  checked in; `pnpm test` fails if it is stale.
- Component: `<Icon name="arrow--right" />`. `name` is typed `IconName` (the curated union; Carbon's
  own svg names, e.g. `user--multiple`, `chevron--down`). It renders an inline
  `<svg viewBox="0 0 32 32" fill="currentColor" aria-hidden="true" data-slot="icon">`.
  `size`: `"md"` = 20 px (default), `"sm"` = 16 px, or a number. Color comes from the parent's text color.
- 16 px only inside compact controls: Button, Top Tab, chips, inline meta. Components pass `size="sm"`
  themselves; callers do not.
- Removed (breaking): the Material Symbols font and its import, the `fill`, `weight`, `grade`,
  `opticalSize` props, the `--c-icon-*` knobs. A "current" nav item no longer fills its icon.
- Curated set = Figma's 57 + what `packages/ui` needs + a Carbon match for every Material name the
  four apps use (252 names). The map is `packages/ui/codemod/material-to-carbon.json`
  (`"material_name": "carbon--name"`, or `null` with a `_notes` entry when no honest match exists).
- App-only glyphs: `registerIcons({ name: "<svg inner markup>" })` plus the
  `UnicronIconRegistry` interface for module augmentation. Core's curated set is the default home;
  an app registers its own only for a glyph Carbon lacks.
- Codemod: `unicron-codemod icons <dir> [--dry]` (bin of `@unicron/ui`, Node built-ins only).
  It rewrites string literals on `name=`/`icon=` JSX attributes and `icon:`/`iconName:` object
  properties when the value is a known Material name, lists what it could not map, and never guesses.
  `tsc` catches the rest because `IconName` no longer accepts Material names.
- No sparkle icons. `NOTICE` gains the Carbon attribution.

## 5. Components

Names follow Figma. `kind`, `size`, `tone` props mirror the Figma properties. Every root has
`data-slot`, variants use `cva`, sizes and colors come from roles and tier-3 knobs.

### 5.1 Map

| Figma component | Code export(s) | File (`packages/ui/src/components/ui/`) | Owner |
|---|---|---|---|
| Button | `Button` restyled; variants `default` (Primary), `secondary` (ink outline; `outline` is an alias), `ghost` (text only), `destructive` (critical fill), `link`, `needs-you`, `needs-you-outline`, `needs-you-text`. Sizes `default` = M 40, `sm` = S 32, `lg` = 48 (`size-control`); icon sizes are squares of the same heights. `block` stretches to the container. Label is `type-overline`. Icon 16. `loading` shows a spinner and sets `aria-busy`. | `button.tsx` | primitives |
| Text Field | `TextField` (label, control, helper, error; `multiline` with `minRows`, default 6 for message fields; leading and trailing slots). `Input`, `Textarea`, `InputGroup`, `Field`, `Label`, `Select`, `NativeSelect`, `Checkbox` restyled to the same box: `surface-raised`, 1 px rule, min height `size-control`, 2 px inside border `primary-fill` on focus and `critical-fill` on error. | `text-field.tsx` + existing | primitives |
| Toggle | `Switch` restyled: 44 × 24 track, square 16 knob, 2 px radius. (Code's `Toggle` stays the pressed button.) | `switch.tsx` | primitives |
| Empty State | `Empty*` restyled; `EmptyState` (overline, title, body, action) | `empty.tsx` | primitives |
| Initial Tile | `InitialTile` (`size` m 40 / l 64); `Avatar` restyled square | `initial-tile.tsx`, `avatar.tsx` | primitives |
| (existing) | `Badge`, `Chip`, `Kbd`, `Separator`, `Skeleton` (20 px gap rows), `Progress` (+ `variant="segmented"`, 32 segments, 4 px tall, 2 px gap, live fill), `Spinner` (SVG arc, not an icon), `Tabs` (line variant = Top Tab look), `Toggle`, `ToggleGroup`, `ButtonGroup`, `Collapsible`, `ScrollArea`, `ResizablePanes`, `Item` restyled to the direction | existing files | primitives |
| Sheet Header | `SheetHeader` (grabber 36 × 4 `line-grid-dot` on the draggable adaptive sheet only, overline, `type-lead` title, close = FloatButton L); sheet container square, `surface-raised` (updated 2026-11-16, Unicron 109: Figma draws sheets on the raised surface), scrim knob | `sheet.tsx` | overlays |
| (existing overlays) | `Dialog` (header with overline, footer actions, 640 default width), `Popover`, `DropdownMenu`, `Select` list, `Tooltip`, `Command`, `Sonner`: solid `surface-raised`, 1 px rule, 2 px radius, **no glass, no blur**, scrim knobs. Menu rows are Nav Items, as Figma's two drawn menus build them: the label role in `text-secondary`, the open row on `primary-soft` in body ink, a count at the end (updated 2026-11-16, Unicron 109) | existing files | overlays |
| Security set, update kit | see 5.1a | existing files | security |
| App Lockup | `AppLockup` (`name`, `initial`, `showName`, `mark` slot) | `app-lockup.tsx` | shell |
| Float Button | `FloatButton` (`kind` neutral / primary, `size` m 44 / l 48, `icon`, `label` for the accessible name, `current` state, `onLongPress`) | `float-button.tsx` | shell |
| Dock Tab, Tab Bar | `TabBar`, `TabBarItem` (icon only, height `size-control`, 3 to 5 tabs, `minimized` shows the active tab only, slide-to-scrub). Active icon `primary-text` on `primary-soft`, as Figma's Dock Tab (20:1656) and 32 phone frames draw it (updated 2026-11-16, Unicron 109; was `text-body`, from Vale Mail's one override). | `tab-bar.tsx` | shell |
| Accessory | `Accessory` (`tone` neutral / live / needs-you, `meta`, `title`, `action`, `compact`) | `accessory.tsx` | shell |
| Nav Item | `NavItem` (index, icon, label, count, `current`), `NavSection` | `nav-item.tsx` | shell |
| Top Tab | `TopTabs`, `TopTab` (index, label, icon, 2 px indicator; 48 px hit area) | `top-tabs.tsx` | shell |
| Rail Item | `Rail`, `RailItem` (`state` default / active / live; count optional) | `rail.tsx` | shell |
| (pattern) | `PageHead` (overline, large title, count; collapses on scroll to a small centred title), `TopBar` (phone detail screens: back, small centred title, actions) | `page-head.tsx`, `top-bar.tsx` | shell |
| (pattern) | `ContextPanel` (three states: open with tabs, rail, hidden; tab strip looks like Filter Chips and has tab semantics) | `context-panel.tsx` | shell |
| (existing) | `AppFrame` family restructured for the new shells (5.2), `useViewport` | `app-frame.tsx` | shell |
| List Row | `ListRow` (`layout` inline / message, `selected`, `tone` neutral / live, `metaStyle` label / plain, index, title, meta, status, progress **value**, sender, time, subject, preview, unread) | `list-row.tsx` | data |
| Swipe Action | `SwipeRow`, `SwipeAction` (`tone` primary / neutral / needs-you; tiles stretch to the row; section 6.4) | `swipe-row.tsx` | data |
| Field Row | `FieldRow` (`size` default / display / stacked, label, value slot, action) | `field-row.tsx` | data |
| Filter Chip | `FilterChip`, `FilterChipGroup` (`type` multiple / single = radio semantics; square corners; 44 px hit area by pseudo-element) | `filter-chip.tsx` | data |
| Section Header | `SectionHeader` (title, count, inline rule, action slot) | `section-header.tsx` | data |
| Toggle Row | `ToggleRow` (label, description, Switch props; `rule` top or bottom, default top to match other rows) | `toggle-row.tsx` | data |
| Metric | `Metric` (label, value, delta with tone) | `metric.tsx` | data |
| Needs You | `NeedsYou` (title, body, `action`, `secondaryAction`) | `needs-you.tsx` | data |
| Banner | `Banner` (`tone` critical / info / warning / success, icon, title, body, action, optional dismiss) | `banner.tsx` | data |
| Calendar Event | `CalendarEvent` (`tone` primary / neutral, time, title, place) | `calendar-event.tsx` | data |
| (gap) | `DiffBlock` (file header, `+` / `−` lines on `diff-added` / `diff-removed`, horizontal scroll), `LogRow` (mono time + text) | `diff-block.tsx`, `log-row.tsx` | data |
| Composer | `Composer` (autosizing field, send / stop, `chips` and `status` slots above, attach slot; states empty, typing, sending, streaming) | `composer.tsx` | chat |
| Chat Message | `ChatMessage` (`role` user / agent, meta, body; bubble hugs its text up to `--c-chat-bubble-max` 300 px; `state` streaming / error) | `chat-message.tsx` | chat |
| Artifact Card | `ArtifactCard` (icon, title, meta, `selected`) | `artifact-card.tsx` | chat |
| (existing agent set) | `StatusOrb`, `IndicatorMark`, `RunTrace`, `AgentPrompt` restyled: live = `secondary-live`, needs-you = the yellow, square marks | existing files | chat |

### 5.1a Gap components (drawn on app pages or needed by the apps; not on the components page)

| Need (who asked) | Code export(s) | File | Owner |
|---|---|---|---|
| Checkbox in the new look (Vale notes, all forms) | `Checkbox` restyled: square, 2 px radius, ink check; done text may strike through in a row | `checkbox.tsx` | primitives |
| Status words with a tone (Synapse STALE / CLASH, all apps) | `Badge` restyled: mono caps, square; `tone` neutral / live / needs-you / critical / warning / success | `badge.tsx` | primitives |
| Search field (Lockdown, all apps) | `SearchField` = `TextField` with a leading `search` icon and a clear button | `text-field.tsx` | primitives |
| Initial Tile with a photo and a small size (Vale) | `InitialTile` gains `src` and `size="s"` (24) | `initial-tile.tsx` | primitives |
| Dialog shell (all four) | `Dialog`: header (overline, `type-lead` title, close FloatButton), body, footer actions; widths as ranges | `dialog.tsx` | overlays |
| Sheet container (all four) | `SheetContent`: square, `surface-raised`, scrim knob; a grabber only on the draggable adaptive sheet (Unicron 54); detents kept simple (content height, full) | `sheet.tsx` | overlays |
| Menu, popover, quick create (all four) | `DropdownMenu`, `Popover`, `Select` list: solid, square 2 px, rule border, menu scrim knob for quick create | existing | overlays |
| Cut-off text (Synapse `f-hovercard`) | `TruncatedText`: one line with ellipsis; full text in a tooltip on hover and focus when it is cut | `truncated-text.tsx` | overlays |
| Toast, tooltip, command menu (Vale, Lockdown) | `Sonner`, `Tooltip`, `Command` restyled | existing | overlays |
| Code with a segmented countdown (Lockdown) | `CodeDisplay` restyled: `type-code-display`, 30-segment countdown in `secondary-live`, `critical-fill` near expiry | `security/code-display.tsx` | security |
| Secret in the Field Row look (Lockdown) | `SecretField` restyled to sit in a `FieldRow` (masked value, Reveal / Copy as words, countdown, "Cleared"); host contract unchanged | `security/secret-field.tsx` | security |
| Approval review (Lockdown) | `ApprovalSheet`, `CrownJewel`, `RiskTierBadge`, `LargeTypeView` restyled; every safety behavior kept (number match, arming delay, timeout, origin rule) | `security/*.tsx` | security |
| Update rows | `UpdateStatusRow`, `AutoCheckSwitch` restyled as Field Row / Toggle Row | `update-status.tsx` | security |
| Page header with side meta (all four) | `PageHead` gains `meta` (e.g. `THU 11.12`) and `count` | `page-head.tsx` | shell |
| Desktop top line (Vale, Lockdown) | `AppFrameStatusLine`: breadcrumb left, status right, hairline below | `app-frame.tsx` | shell |
| Sidebar frame, switcher, collapse (Synapse `f-sidebar-collapse`, Lockdown vaults, Vale accounts) | `AppFrameSidebar` with a `Switcher` slot (overline, title, chevron) and a collapsed rail state built from `RailItem` | `app-frame.tsx` | shell |
| Calendar list toggles (Vale) | `NavItem` gains `checked` (menu-item-checkbox semantics) | `nav-item.tsx` | shell |
| Scroll-edge fade (all four) | `AppFrameScrollEdge` | `app-frame.tsx` | shell |
| File chip (Vale attachments) | `FileChip` (type tag, name, size) | `file-chip.tsx` | data |
| Meta block (Vale message head) | `MetaList`, `MetaItem` (mono label over value, in columns) | `meta-list.tsx` | data |
| Hero number (Lockdown health, Warpcore spend) | `Metric` gains `size="hero"` (`type-number-hero`, unit, label) | `metric.tsx` | data |
| Activity row (Warpcore, Synapse) | `LogRow` | `log-row.tsx` | data |
| Diff (Warpcore, Synapse) | `DiffBlock` | `diff-block.tsx` | data |
| Model output mark (Vale summary, all apps) | `SummaryBlock`: 2 px `secondary-live` left edge, overline in `secondary-live`, body lines | `summary-block.tsx` | chat |

App-level, not core (each app builds these in its own layer from core tokens and parts): Vale's week
strip, time grid, month grid, recipient field, date and time pickers and rich-text toolbar;
Lockdown's card art and density setting; Warpcore's sequence-diagram theme; per-calendar and
per-note colors.

### 5.1b Round 2 additions: the merged needs of the four undrawn-area briefs

The four briefs asked for 105 things; the cross-app critic merged them into 58 parts
([critique/cross-app.json](critique/cross-app.json), finding 1) and the orchestrator settled the
conflicts in [cross-app-decisions.md](cross-app-decisions.md). Round 2 builds these on top of 5.1
and 5.1a. The last column is the round-2 owner (section 8). "Source" ids are the briefs' own.

| # | Part and what it adds | Source | Owner |
|---|---|---|---|
| 1 | `AppFrameFocus`: a centred column, width knob 432, optional folio, one primary; for sign-in, unlock, first run | Vale U5, Lockdown L-05, Synapse SY-05, Warpcore U-26 | shell-frame |
| 2 | `AppFrameBottomRow` detail variant: start, fill, end slots, no tab bar | Vale U4, Lockdown L-04, Synapse SY-06, Warpcore 4.0 | shell-frame |
| 3 | `FloatButton extended`: icon plus a visible word (approve, allow, spend on a phone) | Synapse SY-06, Warpcore | shell-chrome |
| 4 | `StatusItem` for `AppFrameStatusLine` and `AppFrameTopBar`: square mark or icon, text, tone neutral / live / warning / critical (never needs-you), text action, countdown, segmented progress, button or link; two at most; crumbs as links; one Badge; a back slot; Warpcore's top-bar collapse order | Vale U6, Lockdown L-06, Warpcore N-05, Synapse SY-01 | shell-frame |
| 5 | `Accessory`: `progress`, `onDismiss` (never on needs-you), tone critical | Vale U6, Lockdown L-06, Warpcore N-02 | shell-chrome |
| 6 | `PageHead`: `size` lg / md / sm, `actions` slot, `switcher` (the whole head is the button), a status Badge slot, meta as a button | Vale U3, Lockdown L-03, Warpcore N-08, Synapse SY-04 | shell-chrome |
| 7 | One `mark` API on `TabBarItem`, `TopTab`, `RailItem`, `NavItem`: a count or a square mark, tone neutral / needs-you, joined to the accessible name; counts follow decisions §13 | Lockdown L-16, L-09, Warpcore N-01, Synapse SY-02a, SY-08 | shell-chrome |
| 8 | `NavItem`: `level`, `expanded`, trailing `action`, `description`, tone critical, `swatch`, `disabled`; `NavSection` trailing action | Vale U15, Lockdown L-09, Synapse SY-08 | shell-chrome |
| 9 | `AppFrameSidebar`: a footer control slot (collapse, Lock), a pinned footer over a scrolling middle, a drawer at medium width, `leadingInset` for macOS window buttons | Lockdown L-29, Synapse SY-02, Vale 3.3 | shell-frame |
| 10 | List + detail: `peek`, `focus`, a side panel, a fold-aware split, a resizable companion pane | Synapse SY-03, Warpcore N-06, N-07, Vale | shell-frame |
| 11 | Short-screen chrome: `TabBar orientation="vertical"`, the bottom row as a trailing column; inherited by all four | Warpcore N-04 | shell-chrome (TabBar), shell-frame (layout) |
| 12 | `TabBar` hidden with fewer than two sections; a second tap on the active tab calls `onReselect` | Vale U22, decisions §8 | shell-chrome |
| 13 | `SettingsFrame`: section list 204, content up to 720, overline groups past seven sections, a section head of title and one line, a phone list that pushes, "Find a setting" from ten sections | decisions §5 | shell-frame |
| 14 | One table of width knobs: sidebar, rail, list, detail, reading, side panel, settings list, context panel | Warpcore N-17, Synapse SY-24, Lockdown 4.0, Vale 3.3 | shell-frame |
| 15 | Dialog sizes by name: question 480, review 560, form 640, compose 720, viewer 960, full | all four | overlays |
| 16 | `AdaptiveDialog`, `AdaptiveMenu`, `AdaptivePopover`: dialog, menu or popover on desktop, a sheet on a phone | all four | overlays |
| 17 | `ConfirmDialog`: focus starts on Cancel; default or destructive; the yes repeats the verb | all four, decisions §10 | overlays |
| 18 | `PopoverHeader` (overline, title, close) | Synapse SY-19, Warpcore U-12, Vale | overlays |
| 19 | `Toaster`: offset read from the frame (bottom left of the content on desktop), one focusable action, focus hand-back after a removal, default times, cap three | all four, decisions §1 | overlays |
| 20 | `TruncatedText`: `lines`, a middle cut | Synapse SY-20, Lockdown X6 | overlays |
| 21 | `ListRow`: `leading`, `marks`, a status Badge, a `detail` line, a trailing `action`, `size="compact"`, `disabled`, an overflow menu button (decisions §10); message layout `count`, `tag`, `account`, `previewLines` | Vale U7, Lockdown L-25, Warpcore N-15, Synapse SY-07 | data-a |
| 22 | `FieldRow` and `ToggleRow`: `description`, a control in the value slot, `action` as any trigger, two text actions, a Badge after the value, Kbd in the label, a `meta` slot | Vale U14, Lockdown L-08, Synapse SY-10, Warpcore U-24 | data-b |
| 23 | `RadioGroup` in the new look, and `RadioRow` (a choice with a sentence) | Vale U26, Lockdown L-10, Synapse SY-14 | primitives |
| 24 | `ChipField` (the Text Field box holding chips) and `Chip` tone critical | Vale U16, Lockdown L-11, Synapse SY-10 | primitives |
| 25 | `FilterChipGroup` `scroll`, chip `count`, a trailing action | Vale U20, Lockdown L-07, Synapse SY-21, Warpcore U-15, U-19 | data-a |
| 26 | `SectionHeader` `collapsible` (one `summary` line) and `variant="index"` (letter headers) | Lockdown L-26, L-27, Synapse SY-12, Vale P1 | data-a |
| 27 | `Banner size="compact"` | Vale U10, Lockdown L-12, Synapse SY-21, Warpcore U-11 | data-b |
| 28 | `EmptyState tone="critical"` | Vale U19, Lockdown L-13, Synapse SY-21, Warpcore U-26 | primitives |
| 29 | Segmented `Progress`: `segments` 3 to 64, tone neutral / primary / live / warning / critical, `tick` | Lockdown L-17, Warpcore N-13, Synapse SY-21, Vale U6 | primitives |
| 30 | `FileChip`: press, trailing action, busy, critical, thumbnail | Vale U11, Lockdown L-15 | data-a |
| 31 | `Table` (header row of overlines, rule rows, numeric columns in mono) | Synapse SY-09, Warpcore | data-a |
| 32 | `Steps` (a vertical list of steps; one folio line on a phone) | Synapse SY-13 | data-b |
| 33 | `Tile` (a raised panel with a primary top edge; Lockdown's card art uses it) | Vale U17, Lockdown | data-b |
| 34 | `TextField` number type with steppers | Lockdown L-28 | primitives |
| 35 | `Toolbar` (a row of ghost icon buttons and separators, roving focus) | Vale U8, Warpcore, Synapse | primitives |
| 36 | `SplitButton` (a primary pair that counts as one primary) | Vale U27 | primitives |
| 37 | Disabled with a visible reason: a `disabledReason` line tied by `aria-describedby`; the control stays focusable (contract 6.3 is amended by this) | Synapse SY-11, Vale X8, Lockdown F1, Warpcore U-15 | primitives (Button, fields), data-b (rows) |
| 38 | `Metric` and `LogRow` as links | Synapse SY-22 | data-b (Metric), data-a (LogRow) |
| 39 | `CalendarEvent`: `swatch`, compact, selected, a mark | Vale U13 | data-b |
| 40 | `NeedsYou` `secondaryActions` (up to two text actions) and the `// +1` suffix | Vale U9, decisions §2 | data-b |
| 41 | `Prose` with `variant` body / response (headings, lists, links, quotes, inline code, tables) | Lockdown L-19, Warpcore N-09 | chat |
| 42 | `CodeBlock` with copy and an optional label | Warpcore N-09, Synapse SY-16, Lockdown L-19 | chat |
| 43 | `DiffBlock` for many files: header, `+n −n`, a state Badge (ADDED, MODIFIED, DELETED, RENAMED), fold, show more, copy, wrap; the neutral added wash | Synapse SY-15, Warpcore U-15, decisions §11 | data-a |
| 44 | `AgentPrompt` in the needs-you look, a countdown, a reply field, one option marked `safe` that is solid and takes focus | Warpcore N-03, Synapse SY-17, decisions §2 | chat |
| 45 | `Highlight` for matched words (`primary-soft` behind the match) | Warpcore N-10, Synapse SY-21, Vale X2, Lockdown X4 | data-a |
| 46 | `Composer`: `waiting`, `disabled` with a line, a one-line size, a second leading action | Warpcore N-11, Vale U28 | chat |
| 47 | `ChatMessage`: `actions`, meta as a button, a phase label, end marks | Warpcore N-12 | chat |
| 48 | `SummaryBlock`: states, children, footer, actions | Vale U12 | chat |
| 49 | `SecretField` edit mode, remote buttons, `fillOnly` | Lockdown L-20, Vale T5, T7, N5, Warpcore U-22, U-23 | security |
| 50 | `CodeDisplay` layouts row / tile / field / compact, and the counter kind | Lockdown L-21 | security |
| 51 | `ApprovalSheet` matching modes; sheet or dialog by width | Lockdown L-22 | security |
| 52 | `DigitGroups` (digits in groups for reading aloud and comparing) | Lockdown L-23 | security |
| 53 | `QrCode` (SVG, no `data:` URL, strict-CSP safe) | Lockdown L-24, Vale P2 | security |
| 54 | A plain-CSS token sheet for extension frames (`@unicron/tokens/plain.css`: no `@theme`, no nesting) | Lockdown L-30 | foundation |
| 55 | `swatch-01` to `swatch-12` color roles, solved for both grounds, for calendars, notes and labels | Vale U23, Synapse SY-23 | foundation |
| 56 | `edge-t` and `edge-b` utilities (2 px primary edges, like `edge-l`) | Vale U24 | foundation |
| 57 | The curated icon list from Lockdown L-31, Warpcore N-18, Synapse SY-25 | three | foundation |
| 58 | `Comment` (author, time, text, actions) | Vale U18, Warpcore N-20 | app-level in both until Warpcore tracker item w3-04 |

**Already in the contract (extend, do not rebuild):** Dialog and Sheet shells, the sidebar Switcher
slot and collapsed rail, AppFrameStatusLine, PageHead meta and count, segmented Progress,
TruncatedText, FileChip, MetaList, LogRow, DiffBlock, SummaryBlock, Metric hero, Checkbox, Badge
tones, SearchField, Kbd, ButtonGroup, Collapsible, ResizablePanes, Command, Sonner, Banner tones and
dismiss, Accessory compact, FloatButton `current`, ContextPanel, the update rows.

**App-level (stay out of core):** Vale's recipient field, month grid, pickers, week strip, time grid,
key capture, sketch and scan tools, HTML mail frame; Lockdown's print pages, camera view, density
setting; Warpcore's editor skin and diagram theme; Synapse's graph stage, editor skin, merge
chooser, severity marks, scope menu and tray.

### 5.1c Round 2 late additions: the revised briefs' new asks

The four revised briefs (section 1.2 "New asks" in each `app-<name>-undrawn.md`) asked for 31
things beyond 5.1b; merged, they are 20 parts. They are built **after the round-2 merge**, in two
lanes: **c-shell** (worktree `/home/user/wt/unicron-shell`) and **c-parts** (worktree
`/home/user/wt/unicron-overlays`), then merged before the round-2 reviewers. Where a row amends a
5.1a or 5.1b row, this row wins.

| # | Part and what it adds | Source | Lane |
|---|---|---|---|
| C1 | `FloatButton` takes the same `mark` as 5.1b #7 (a count or a square, tone neutral or needs-you, joined to the accessible name). Uses: the update mark on the Settings button (decisions §3), an open-comments count, a square while a filter is on | Vale NA3, Warpcore NA1, Lockdown LA2, Synapse SNA1 | c-shell |
| C2 | The mark slot of 5.1b #7 also takes a `Kbd`: the "Search" Nav Item shows the search key (`/`) there (decisions §6) | Vale NA2, Lockdown LA1 | c-shell |
| C3 | `NavItem checked` uses real roles inside a `nav`: a checkable row is `role="checkbox"` (calendars); a one-of-many row is `role="radio"` in a labelled group (accounts). `menuitemcheckbox` only inside a menu. **Amends 5.1a** | Vale NA1 | c-shell |
| C4 | `NavSection tree`: opt-in tree keys, `role="tree"` with `treeitem` children, ↑ ↓ move, → opens or goes to the first child, ← closes or goes to the parent, Enter opens, Home and End | Synapse SNA6 | c-shell |
| C5 | `Accessory`: the text area is one button (a tap or a swipe up opens the strip's place); `action` is a sibling button, never inside it | Vale NA5, Warpcore NA6, Lockdown LA7, Synapse SNA7 | c-shell |
| C6 | `Toaster` on a phone: with no strip, the toast takes the strip's slot just above the bottom row. A strip that shows (needs-you, offline, a sync) stays shown, and the toast stacks 8 above it. A strip with an action (undo send) is never covered: new toasts wait until it ends. Never under the top row, where it covered the page head and the switcher (updated 2026-11-16, Synapse 10, Vale 15). The frame tells the Toaster which case applies | Vale NA6, Warpcore NA7, Lockdown LA4, Synapse SNA8 | c-shell |
| C7 | `StatusItem` and `Accessory`: countdown and progress text are `aria-hidden`; an `announce` string goes to one visually hidden polite live region owned by the frame, so a screen reader does not read every tick | Synapse SNA9 | c-shell |
| C8 | List + detail shrink order as frame behavior: when the content is narrower than list minimum + gap + detail minimum (320 + 24 + 480 = 824 px, as knobs), the sidebar shows as its rail first; narrower still, the detail is pushed as at medium width | Synapse SNA4 | c-shell |
| C9 | Pull to refresh on the phone content scroller (`onRefresh` on the frame's main scroller): a pull past 64 px runs it; the status strip shows the app's live status while it runs; under reduced motion the list does not stretch. Every app still offers a plain "Check again" action (decisions §8) | Lockdown LA6 | c-shell |
| C10 | Dialog sizes cap at the viewport minus 48 px; below a size's own width the dialog uses `full` | Synapse SNA5 | c-parts |
| C11 | `ConfirmDialog` takes children in its body at 480: `RadioRow`s, a short list of consequence lines (an icon and one sentence each), a `Checkbox`, or a Text Field that arms the yes (`confirmDisabled` with a `disabledReason`). Focus still starts on Cancel | Vale NA4, Lockdown LA3 | c-parts |
| C12 | `Banner size="compact"`: the text wraps when it must and is never cut | Vale NA7 | c-parts |
| C13 | `FilterChip` as a trigger: `kind="trigger"` with a trailing `chevron--down` and `aria-haspopup`, or `kind="button"` (a plain action); neither has an active look | Warpcore NA2 | c-parts |
| C14 | `ArtifactCard state="writing"`: the meta in the live tone after a `StatusOrb` while a reply is still writing the block | Warpcore NA3 | c-parts |
| C15 | `AgentPrompt`: each option names its key (`key: "y" \| "n" \| "3"`), so keys follow meaning, not position; and `layout="inline"`: at compact width the options show in place, with no Answer button and no sheet. **Clarifies 5.1b #44** | Warpcore NA4 | c-parts |
| C16 | `Table`: a selected row (`primary-soft` and the 2 px edge, `aria-selected`) and a header row that stays in view inside the table's own scroll | Synapse SNA2 | c-parts |
| C17 | `TruncatedText`: the full text opens at the pointer's spot and stays put, wraps between a minimum and a maximum width (knobs), and aligns to the start of the line; on keyboard focus it opens from the element. **Amends 5.1a and 5.1b #20** | Synapse SNA3 | c-parts |
| C18 | A trailing overflow button (⋯) after the text actions of `FieldRow` (5.1b #22), `SecretField` (#49) and `CodeDisplay` `row`, `tile` and `field` (#50): always shown; an `AdaptiveMenu` (a menu on desktop, a sheet on a phone). Items come from the app. The security parts' reveal, copy and clipboard rules apply to every item that reveals or copies | Lockdown LA5 | c-parts |
| C19 | `NeedsYou size="compact"`: one line (the title and one solid action), 48 px, for the top of an open dialog or sheet. While a compact one shows, the full block behind the scrim is hidden, so one yellow shape shows | Lockdown LA8 | c-parts |
| C20 | **Not a new type role.** Warpcore NA5 asked for "response strong" (17/28, strong weight). `Prose variant="response"` draws `strong`, `b` and `h4` at the response role's size and leading in the strong weight, inside Prose; no 24th role. Whether to name it as a role is a question for Sean | Warpcore NA5 | c-parts |

### 5.2 Shells (the shell agent owns the detail)

Apps must not lay out system components with `className` (their DSA ratchets count it), so the
frame parts carry the layout.

- **Phone:** content is full bleed. `AppFrameTopRow` floats: `AppLockup` left, one or two
  `FloatButton` right. `AppFrameBottomRow` floats: search `FloatButton` (L) left, `TabBar` fills,
  create `FloatButton` (L, primary) right. `AppFrameAccessory` is the status-strip slot above the
  bottom row. On scroll (`useScrollMinimize`): `PageHead` collapses to a small centred title, the
  wordmark hides, the tab bar shrinks to the active tab, the strip moves into the bottom row, a
  hairline appears under the top row. At most two bars at the bottom. `AppFrameScrollEdge` is the
  fade under the chrome: a masked `surface-ground` fill, **no blur**.
- **Desktop sidebar** (Vale, Lockdown, Synapse): `AppFrameSidebar` holds `AppLockup`, an optional
  full-width primary `Button`, `NavSection`s of `NavItem`s under `SectionHeader`-style overlines, and
  a footer item. Same ground as the page, separated by space, not a fill.
- **Desktop top bar** (Warpcore): `AppFrameTopBar` holds `AppLockup`, `TopTabs`, and a right cluster.
- List + detail columns, the reading column (720–768 px) and the context panel are frame parts too.
- The old floating frosted nav capsule and pivot go away. Fold and short-screen rules in
  `useViewport` are kept.
- **Width classes** (proposal; the sources name only 390 and 1440): compact (under 600 px) = the
  phone chrome; medium (600 to 1023 px) = the desktop shell with one content column, the sidebar
  collapsed to its rail or the top bar kept, list and detail as pushed screens; expanded (1024 px
  and up) = the full desktop shell with list + detail. The frame parts switch by themselves from
  `useViewport`; apps write no shell media queries.

## 6. States the Figma file does not draw (proposal, applied to every component)

1. **Hover:** neutral or transparent parts take `state-hover`; solid fills go to 90%.
   **Pressed:** `state-pressed`; solids 80%. Existing `motion-press` recipes stay.
2. **Focus-visible:** a 2 px solid outline in `--ring` (ink), offset 2 px, on every control.
   Inside a needs-you block the ring is `needs-you-on-fill`. Text Field keeps Figma's 2 px inside
   border in `primary-fill` and adds no outer ring.
3. **Disabled:** 50% opacity, no pointer events (today's convention).
4. **Loading:** `aria-busy`, spinner in the icon slot, label kept.
5. **Selected / current:** `primary-soft` fill, 2 px `primary-fill` left edge on rows, default text
   colors. Never a solid primary. Filter Chip active is inverted ink (`text-body` fill,
   `surface-ground` label), never the identity color.
6. Touch targets: any control under 44 px tall extends its hit area to `size-touch-min` with a
   pseudo-element on coarse pointers.

### 6.4 Swipe rows

Left swipe reveals trailing actions; the outermost is primary-filled. A full swipe runs it only
when that action is declared `reversible`; otherwise the row opens and stops. Right swipe runs the
single leading action, starting 24 px clear of the screen edge. An action marked `confirm` (approvals)
is never run by a swipe: it only opens its review. A `needs-you` Accessory cannot be swiped away.
Every action is also reachable without a gesture: a keyboard path and an overflow menu on the row.
Thresholds: reveal past 24 px, snap open past half the actions' width, full swipe past 60% of the
row width. Uses `rubberBand()` and the spring tokens. Stops under reduced motion (snaps).

## 7. Mechanics for every build agent

- **Read:** this file, then the section of [figma-components.md](figma-components.md) for each of
  your components, [rules.md](rules.md) sections 1 to 8, and [unicron-repo-map.md](unicron-repo-map.md)
  §4. Look at the component screenshots listed in figma-components.md before and after you build.
- **Worktree:** you are given a directory. Work only there. Commit to its branch with clear
  messages. Never push, never touch another worktree or `/home/user/unicron` itself.
- **Installing:** `pnpm install` cannot fetch `@snds/dsa` here. Use
  `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/tools/upnpm.sh <your-dir> install`
  (and the same wrapper for `add`). `pnpm ds:ratchet` cannot run here; CI runs it. Do not clone, build or run `snds/dsa` yourself. Keep to its rules:
  no `className` on a system component inside the playground or another component (add a variant),
  no raw `<button>` / `<input>` in the playground.
- **Only your files.** The ownership table in section 8 is strict. If you need a change in a file
  you do not own, write the request in your hand-off file; do not make it.
- **Tier-3 knobs:** your own file `packages/tokens/tokens/component/<your-area>.json` (the build
  merges the directory). **Contrast recipes:** your own file
  `packages/tokens/scripts/recipes/<your-area>.mjs`. **Playground:** your own view files
  `apps/playground/src/views/<name>.tsx` (auto-registered). Never edit `showcase.tsx`,
  `index.ts`, `component.json`, `contrast.mjs` unless you own them.
- **No raw values** in `packages/ui/src`: no color, motion, or px literals outside tier-3 knobs.
  `pnpm lint:tokens` must pass.
- **Header lines** on a new hand-written component:
  `// Owned component (not generated): <one line>` then
  `// Promoted from: Seeded in snds/unicron (2026-11 design direction, Figma <node id>; no app PR, no DSA record)`.
- **Tests:** a `*.test.tsx` beside each component (roles, names, ARIA state, keyboard, pinned key
  classes). Update pinned classes when you restyle an existing component.
- **Strict CSP:** Lockdown's web vault runs with `style-src 'self'`, `font-src 'self'` and no inline
  script. So no component may inject a `<style>` tag at run time, write a `style` attribute into
  static markup or an HTML string, or load a font or image from a `data:` URL. Setting a style
  through React's `style` prop or the CSSOM is fine. Fonts ship as files.
- **WebKit:** the Mac apps run in WKWebView. Use nothing Chromium-only for masks, scroll-driven
  effects or SVG; test the scroll-edge fade and segmented bars for WebKit syntax.
- **Accessibility:** real semantics first (button, link, tab, radio, switch), names for icon-only
  controls, keyboard paths for every gesture.
- **Real data** in playground specimens: use the text Figma shows; no lorem, no fake codes.
- **Done means:** `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test`
  green in your worktree, your components screenshotted from the playground in at least
  `vale / stone` and `warpcore / graphite` and compared by eye with the Figma PNGs, and a hand-off
  file at `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/handoff/unicron/<your-name>.md`
  (never inside the repo): what you built, exports to add to `index.ts`, rows for
  `docs/03-components.md`, requests to other owners, open questions, and anything you could not
  finish, stated plainly.

## 8. Ownership

| Area | Owns (only this agent edits) |
|---|---|
| **tokens** | `packages/tokens/**` except `tokens/component/<area>.json` and `scripts/recipes/<area>.mjs` owned by others; `docs/02-tokens.md` |
| **styles** | `packages/ui/src/styles/**`, font dependencies, `apps/playground/src/App.tsx` + the view registry and theme switcher, `apps/playground/tests/**`, `apps/playground/playwright*.ts` |
| **icons** | `packages/ui/src/components/icon.tsx`, `icon-button.tsx`, `packages/ui/src/icons/**`, `packages/ui/scripts/build-icons.mjs`, `packages/ui/codemod/**`, `tools/shadcn-material/**`, `packages/ui/components.json`, `NOTICE` |
| **primitives**, **overlays**, **security**, **shell-chrome**, **shell-frame**, **data-a**, **data-b**, **chat** | the files named in 5.1, 5.1a and 5.1b for that owner (the round-2 task names them), their tests, their knob file, recipe file and playground views |
| **foundation** (round 2) | additions only: `packages/tokens/tokens/global.json` and `semantic.json` (swatches, diff-added), `packages/tokens/scripts/build.mjs` (the plain-CSS sheet), `packages/ui/src/styles/index.css` (edge utilities), `packages/ui/src/icons/names.json` and the generated icon data |
| **integrator** | `packages/ui/src/index.ts`, `packages/ui/package.json` exports and bin, `pnpm-lock.yaml` at merge, `apps/playground/src/showcase.tsx` (retired into views), `docs/**` except `02-tokens.md`, `DESIGN.md`, `README.md`, `.changeset/**`, `.dsa/baseline.json` |

`packages/ui/package.json` dependencies: styles adds the fonts, icons adds `@carbon/icons`; the
integrator reconciles the file and the lockfile at merge.

## 9. For Sean: choices made here that are not in the decision record

1. **App names live in the core** as four theme files. Unicron's written rule says the core stays
   generic. Figma's `Unicron / Theme` collection has the eight modes, so the code mirrors it, and
   the contrast gate can then run on all eight in one place. Alternative: each app declares its two
   hues and the gate runs in four repos.
2. **`Calendar Event` left the core in 1.1** (decided 2026-11-16, Unicron 2): it carries a domain
   noun and only Vale has a calendar. Vale builds it in its own layer from core parts; Figma moves
   it to a Vale page.
3. **Version 1.0.0** for both packages, with the icon codemod.
4. **Field borders are hairlines** (`line-rule`), as drawn. Today's gate holds control borders to
   3:1. The gate now holds focus and error borders to 3:1 and reports the resting border.
5. **States** (hover, pressed, focus ring, disabled, loading) are not drawn in Figma. Section 6 is
   the proposal.
6. **Default theme** with no `data-theme` is Figma's default mode (warpcore).
7. **Scrim** is one color role plus an opacity knob per use.
8. **Legacy ramps** (`--g-neutral-*`) stay for the apps' own layers and are not re-tinted.
9. Figma loose ends decided: Tab Bar active icon is `primary-text` (was `text-body`; updated to Figma 2026-11-16, Unicron 109); Toggle Row's rule defaults to the
   top; Filter Chip keeps square corners; Rail Item "Alert" is named `live`; Field Row's action is
   `text-body` in every size except Display, which keeps `secondary-live` as drawn.
10. **"Response strong" is not a 24th type role** (5.1c C20). Prose's response variant draws bold
    text at the response size in the strong weight. Alternative: add it to Figma and the role set.
11. **The phone toast takes the status-strip slot**, and with a strip showing it stacks 8 above
    the strip (5.1c C6; decided 2026-11-16, Synapse 10: it no longer moves under the top row).
