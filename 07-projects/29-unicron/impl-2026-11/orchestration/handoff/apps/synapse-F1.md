# Synapse F1: Unicron 1.0 pre-release 2, the theme, Carbon icons, Geist, roles

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice F1 of the Synapse rebuild. For the orchestrator and the agents who run F2 to F7 and the lanes._

## Summary

- **Done.** One commit, `317757f`, on `claude/keen-ritchie-q2hgb2` in `/home/user/synapse`, on top of `e847fc8`. **Not pushed.**
- **A re-skin.** No screen moved and nothing works differently. All 55 states (53 screens, 2 interruptions) still load.
- **Every part the next slices need is in pre.2.** StatusItem (#4), PageHead (#6), AppFrameSidebar (#9), list + detail (#10), ListRow (#21) and the shrink order (C8) are all there. **F3 to F6 can start.** Nothing is missing from 5.1, 5.1a, 5.1b #1 to #57 or 5.1c C1 to C20.
- **The gate is green**: build, test, a11y, ratchet, ledger and allowlist all 0; `NOT CHECKED` count 0.
- **One thing every later slice must know:** Synapse's accessibility check and Unicron 1.0's inks disagree, and the app's layer now strengthens four inks to pass. Read "The accessibility check and the inks" below before building anything.
- **No pictures for Sean.** Nothing was redesigned. Working pictures are in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/synapse-F1/` (220 of 220).
- **Commit trailer.** The commit says `Co-Authored-By: Claude Fable 5.2`, not Opus 5.5 as the task text asked. Fable 5.2 is the model that wrote it, and the session's own attribution rule names it.

## The gate, on the final tree

| Check | Result |
|---|---|
| `npx tsc --noEmit` | 0 |
| `npm run build` | 0 |
| `npm test` | 0: 126 passed, 1 skipped |
| `npm run a11y` | 0: 53 screens and 2 interruptions × stone and graphite, 0 serious or critical, 0 `NOT CHECKED`. 6,027 advisory Silver notes (4,805 before); 526 unmeasured (512 before, same reasons) |
| `npm run ds:ratchet` | 0: 2 / 0 / 0 / 3, unchanged |
| `python3 scripts/name-ledger.py` | 0 ("name ledger: OK"; `app/index.html` added to the ledger) |
| `python3 -I …/tools/sy-allowlist.py /home/user/synapse` | 0: 94 methods called, 101 allowed, 0 missing |
| `npm run shots` | 220 of 220. `pxdiff` against the baseline: 0 identical, 220 differ |
| `grep -rli 'material symbols' dist` | nothing |
| Fonts in `dist/assets` | 11 Geist files, the largest 29 kB. No 5 MB font |
| `package.json` | `file:vendor/unicron/` three times |
| `git check-ignore` on `app/vendor/unicron/*.tgz` | finds nothing |
| `npm ci --no-audit --no-fund` from the lock | 0, 209 packages |

Logs: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/logs/synapse-F1/`. No cargo was run; no Rust file changed.

## What changed, by area

No screen was rebuilt, so there is no screen-by-screen list. Every screen changed in the same six ways.

1. **Packages.** `app/vendor/unicron/` holds both pre.2 tarballs. Both dependency lines and the tokens override use one `file:` path. `sonner` is no longer a direct dependency. The lock was refreshed with `npx -y npm@11 install` only; its diff holds only Unicron, Geist, `qrcode-generator`, and the removal of Inter, `material-symbols` and the direct `sonner` line.
2. **Theme.** `index.html` sets the app's `data-theme` on `<html>`. `Shell.tsx` reads that value once and keeps it there, so the theme's name is typed in one file. The `dark` class is graphite, its absence stone.
3. **Theme controls.**
   - Settings › Appearance: one `FieldRow` "Theme" with a single-choice `FilterChipGroup`: System, Stone, Graphite. Tooltips: "Follows this computer", "Light", "Dark". The scope menu ("where this applies") sits in the row's `meta` slot.
   - The stored values are still `light`, `dark`, `system`.
   - Palette: "Theme: Stone", "Theme: Graphite", "Theme: System". The one that changes the ground comes first, so one theme command still shows before typing, as the old switch did.
   - Checked in a browser: pressing each chip, arrow keys, Home and End, the three tooltips, the palette command, `localStorage`.
4. **Icons.** See "Icons" below.
5. **Type.** Geist and Geist Mono load from Unicron's stylesheet. The Inter and Material wording is gone from `index.css` and `app-extension.css`.
6. **Roles.** See "Roles" below.

### Fixed because 1.0 broke it at run time

- **Toasts.** Unicron's `Toaster` no longer hears `sonner`'s own `toast`. All 31 files now import `toast` from `@unicron/ui`. The sample's "Review" toast still shows, so `INTERRUPTIONS` is unchanged.
- **Grey fills.** `muted` is now the same colour as a card, so the app's 24 `bg-muted` fills (7 of them translucent) vanished on cards. They are `bg-accent` now. 26 hover fills moved to `hover:bg-state-hover`, as the migration guide says.
- **Selected rows.** 12 app-drawn rows used `bg-accent` or `border-primary` for selection. They now use `bg-primary-soft` with the 2 px edge (`edge-l`).
- **`updates.test.ts`.** 1.0's update kit says "Check for updates automatically", not "Check automatically". The test takes the new word. Nothing was loosened.
- **Dialogs, sheets, buttons, badges, the 2 px radius, the spinner:** looked at on every screen, in both grounds. None needed a change. `Badge variant` still works (it is deprecated, not removed).

### One change outside the listed paths

`app/src/mock/data.ts`, one line. A sample ask read "Material Symbols, same as the app." It now names Carbon. Two reasons: the sentence had become untrue, and the task's own check (`grep -rli 'material symbols' dist`) found it in the bundle.

## Entry check: what pre.2 exports

`@unicron/ui` 1.0.0-pre.2 exports 425 values and 278 types from its root. Full lists:

- `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/syn-f1/exports.txt` (one per line, `v` value or `t` type)
- `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/syn-f1/ticks-final.md` (the table below)

**Ticks: 122 of 122 rows, no gap.** Each row was checked against the installed `.d.ts` files (the export, and the props the contract names). Four rows needed a look by hand because the prop has another name than the contract's wording; they are marked.

| Contract | Part | In pre.2 |
|---|---|---|
| 5.1 | Button (variants, sizes, block, loading) | yes |
| 5.1 | TextField, Input, Textarea, InputGroup, Field, Label, Select, NativeSelect, Checkbox | yes |
| 5.1 | Switch | yes |
| 5.1 | Empty*, EmptyState | yes |
| 5.1 | InitialTile, Avatar | yes |
| 5.1 | Badge, Chip, Kbd, Separator, Skeleton, Progress, Spinner, Tabs, Toggle, ToggleGroup, ButtonGroup, Collapsible, ScrollArea, ResizablePanes, Item | yes |
| 5.1 | SheetHeader, Sheet | yes |
| 5.1 | Dialog, Popover, DropdownMenu, Tooltip, Command, Toaster | yes |
| 5.1 | AppLockup | yes |
| 5.1 | FloatButton | yes |
| 5.1 | TabBar, TabBarItem | yes |
| 5.1 | Accessory | yes |
| 5.1 | NavItem, NavSection | yes |
| 5.1 | TopTabs, TopTab | yes |
| 5.1 | Rail, RailItem | yes |
| 5.1 | PageHead, TopBar | yes |
| 5.1 | ContextPanel | yes |
| 5.1 | AppFrame family, useViewport | yes |
| 5.1 | ListRow | yes |
| 5.1 | SwipeRow, SwipeAction | yes |
| 5.1 | FieldRow | yes |
| 5.1 | FilterChip, FilterChipGroup | yes |
| 5.1 | SectionHeader | yes |
| 5.1 | ToggleRow | yes |
| 5.1 | Metric | yes |
| 5.1 | NeedsYou | yes |
| 5.1 | Banner | yes |
| 5.1 | CalendarEvent | yes |
| 5.1 | DiffBlock, LogRow | yes |
| 5.1 | Composer, ChatMessage, ArtifactCard | yes |
| 5.1 | StatusOrb, IndicatorMark, RunTrace, AgentPrompt | yes |
| 5.1a | SearchField | yes |
| 5.1a | InitialTile src, size s | yes |
| 5.1a | TruncatedText | yes |
| 5.1a | CodeDisplay, SecretField, ApprovalSheet, CrownJewel*, RiskTierBadge, LargeTypeView | yes |
| 5.1a | UpdateStatusRow, AutoCheckSwitch | yes |
| 5.1a | PageHead meta, count | yes |
| 5.1a | AppFrameStatusLine | yes |
| 5.1a | AppFrameSidebar + AppFrameSwitcher + collapsed rail | yes |
| 5.1a | NavItem checked | yes |
| 5.1a | AppFrameScrollEdge | yes |
| 5.1a | FileChip | yes |
| 5.1a | MetaList, MetaItem | yes |
| 5.1a | Metric size hero | yes |
| 5.1a | SummaryBlock | yes |
| #1 | AppFrameFocus | yes |
| #2 | AppFrameBottomRow detail variant | yes |
| #3 | FloatButton extended | yes |
| #4 | StatusItem | yes |
| #5 | Accessory progress, onDismiss, tone critical | yes |
| #6 | PageHead size, actions, switcher, a status Badge (the prop is `status`), meta as a button (`onMetaClick`) | yes |
| #7 | mark API on TabBarItem, TopTab, RailItem, NavItem | yes |
| #8 | NavItem level, expanded, action, description, tone, swatch, disabled | yes |
| #9 | AppFrameSidebar footer, drawer, leadingInset | yes |
| #10 | List + detail: AppFrameList, AppFrameDetail, AppFramePeek, AppFrameSidePanel, focus, companion | yes |
| #11 | Short-screen chrome: TabBar orientation vertical | yes |
| #12 | TabBar onReselect | yes |
| #13 | SettingsFrame | yes |
| #14 | Width knobs (`--c-app-frame-sidebar-width`, `-rail-width`, `-list`, `-detail`, `-reading`, `-side-panel`, `-settings-list`) | yes |
| #15 | Dialog sizes by name | yes |
| #16 | AdaptiveDialog, AdaptiveMenu, AdaptivePopover | yes |
| #17 | ConfirmDialog | yes |
| #18 | PopoverHeader | yes |
| #19 | Toaster (frame offset, one action, focus hand-back, times, cap) | yes |
| #20 | TruncatedText lines, middle cut | yes |
| #21 | ListRow leading, marks, badge, detail, action, size compact, disabled, overflow menu; message count, tag, account, previewLines | yes |
| #22 | FieldRow, ToggleRow: description, control, action, two actions, badge, Kbd, meta | yes |
| #23 | RadioGroup, RadioRow | yes |
| #24 | ChipField, Chip tone critical | yes |
| #25 | FilterChipGroup scroll, count, action | yes |
| #26 | SectionHeader collapsible, variant index | yes |
| #27 | Banner size compact | yes |
| #28 | EmptyState tone critical | yes |
| #29 | Progress segments, tone, tick | yes |
| #30 | FileChip press, action, busy, critical, thumbnail | yes |
| #31 | Table | yes |
| #32 | Steps | yes |
| #33 | Tile | yes |
| #34 | TextField number with steppers | yes |
| #35 | Toolbar | yes |
| #36 | SplitButton | yes |
| #37 | disabledReason | yes |
| #38 | Metric and LogRow as links | yes |
| #39 | CalendarEvent swatch, compact, selected, mark | yes |
| #40 | NeedsYou secondaryActions, more count | yes |
| #41 | Prose | yes |
| #42 | CodeBlock | yes |
| #43 | DiffBlock many files | yes |
| #44 | AgentPrompt needs-you look, countdown, reply, safe | yes |
| #45 | Highlight | yes |
| #46 | Composer waiting, disabled line, one-line, second leading action | yes |
| #47 | ChatMessage actions, meta button, phase, end marks | yes |
| #48 | SummaryBlock states, children, footer, actions | yes |
| #49 | SecretField edit mode, remote buttons, fillOnly | yes |
| #50 | CodeDisplay layouts, counter kind | yes |
| #51 | ApprovalSheet matching modes | yes |
| #52 | DigitGroups | yes |
| #53 | QrCode | yes |
| #54 | @unicron/tokens/plain.css | yes |
| #55 | swatch-01 to swatch-12 | yes |
| #56 | edge-t, edge-b utilities | yes |
| #57 | curated icons (Synapse SY-25 and the frames' names) | yes |
| C1 | FloatButton mark | yes |
| C2 | mark slot takes Kbd (keys) | yes |
| C3 | NavItem checked roles (checkbox, radio) | yes |
| C4 | NavSection tree | yes |
| C5 | Accessory text area is one button (onOpen/onPress) | yes |
| C6 | Toaster takes the phone status-strip slot | yes |
| C7 | announce on StatusItem and Accessory | yes |
| C8 | List + detail shrink order (`AppFrameShrink`: `none`, `rail`, `push`; `shrinkFor`; knobs `--c-app-frame-list-narrow`, `-detail-min`) | yes |
| C9 | Pull to refresh (onRefresh) | yes |
| C10 | Dialog size cap, full below own width | yes |
| C11 | ConfirmDialog children, `confirmDisabled` | yes |
| C12 | Banner compact wraps | yes |
| C13 | FilterChip kind trigger, button | yes |
| C14 | ArtifactCard state writing | yes |
| C15 | AgentPrompt option keys, layout inline | yes |
| C16 | Table selected row, sticky header | yes |
| C17 | TruncatedText at the pointer, min and max width | yes |
| C18 | Overflow button on FieldRow, SecretField, CodeDisplay | yes |
| C19 | NeedsYou size compact | yes |
| C20 | Prose response strong (no 24th role) | yes |

The value exports, for searching:

<details><summary>425 values</summary>

Accessory, AdaptiveDialog, AdaptiveMenu, AdaptiveMenuCheckboxItem, AdaptiveMenuGroup, AdaptiveMenuItem, AdaptiveMenuRadioGroup, AdaptiveMenuRadioItem, AdaptiveMenuSeparator, AdaptivePopover, AdaptiveSheetContent, AGENT_PROMPT_MAX_BUTTON_LABEL, AGENT_PROMPT_MAX_BUTTONS, AGENT_PROMPT_REPLY, AgentPrompt, agentPromptAnnouncements, agentPromptAnswerLabel, agentPromptCopy, agentPromptKeys, agentPromptLayout, agentPromptStateCopy, AppFrame, AppFrameAccessory, AppFrameBottomRow, AppFrameColumn, AppFrameCompanion, AppFrameDetail, AppFrameFocus, AppFrameInset, AppFrameList, AppFrameMain, AppFrameNav, AppFrameNavEnd, AppFrameNavItem, AppFramePageHead, AppFramePeek, AppFrameReading, AppFrameScrollEdge, AppFrameSidebar, AppFrameSidePanel, AppFrameStatusLine, AppFrameSwitcher, AppFrameTopBar, AppFrameTopRow, AppLockup, ApprovalSheet, approvalSheetAnnouncements, approvalSheetComparePrompt, approvalSheetCopy, approvalSheetOriginCopy, approvalSheetOverline, approvalSheetWords, ArtifactCard, AutoCheckSwitch, Avatar, AvatarBadge, AvatarFallback, AvatarGroup, AvatarGroupCount, AvatarImage, Badge, badgeVariants, Banner, bannerIcons, bannerVariants, Button, ButtonGroup, ButtonGroupSeparator, ButtonGroupText, buttonGroupVariants, buttonVariants, CalendarEvent, calendarEventVariants, canCheckForUpdates, captionFor, ChatMessage, chatMessageCopy, ChatMessageMetaButton, Checkbox, CheckDraw, Chip, ChipAction, ChipField, ChipRemove, classifyChar, cn, CodeBlock, codeBlockCopy, CodeDisplay, codeDisplayAnnouncements, CodeDisplayList, CodeDisplayMenuItem, codeDisplaySegments, Collapsible, CollapsibleContent, CollapsibleTrigger, Command, CommandDialog, CommandEmpty, CommandGroup, CommandInput, CommandItem, CommandItemAction, commandItemActionShortcut, CommandList, CommandSeparator, CommandShortcut, Composer, composerCopy, ConfirmDialog, ConfirmDialogConsequence, ConfirmDialogConsequences, ContextPanel, COPIED_FOR_MS, CopyButton, copyButtonCopy, CrownJewelGate, crownJewelGateErrors, CrownJewelMark, CrownJewelSurface, DETAIL_MIN_WIDTH, detailPlacementFor, Dialog, DialogAction, DialogActions, DialogBody, DialogClose, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogOverlay, DialogOverline, DialogPortal, dialogSizeName, DialogTitle, DialogTrigger, DiffBlock, DigitGroups, digitGroupSize, DropdownMenu, DropdownMenuCheckboxItem, DropdownMenuContent, DropdownMenuGroup, DropdownMenuItem, DropdownMenuLabel, DropdownMenuPortal, DropdownMenuRadioGroup, DropdownMenuRadioItem, DropdownMenuSeparator, DropdownMenuShortcut, DropdownMenuSub, DropdownMenuSubContent, DropdownMenuSubTrigger, DropdownMenuTrigger, Empty, EmptyContent, EmptyDescription, EmptyHeader, EmptyMedia, EmptyOverline, EmptyState, EmptyTitle, emptyVariants, encodeQrModules, Field, fieldBoxVariants, FieldContent, FieldDescription, FieldDisabledReason, FieldError, FieldGroup, FieldLabel, FieldLegend, FieldRow, FieldRowAction, FieldRowOverflow, FieldRowValue, fieldRowVariants, FieldSeparator, FieldSet, FieldTitle, FileChip, FilterChip, FilterChipGroup, filterChipVariants, FloatButton, floatButtonLongPressKeys, floatButtonVariants, FoldPanes, formatCountdown, formatListCount, formatNavCount, formatPromptCountdown, formatRunDuration, groupCode, groupValue, Highlight, highlightParts, Icon, IconButton, iconFromMaterial, iconNames, indicatorCopy, indicatorCount, indicatorLabel, IndicatorMark, indicatorOnControl, indicatorsOf, InitialTile, initialTileVariants, Input, InputGroup, InputGroupAddon, InputGroupButton, InputGroupInput, InputGroupText, InputGroupTextarea, isExpandedWidth, isIconName, isPhoneLayout, Item, ItemActions, ItemContent, ItemDescription, ItemFooter, ItemGroup, ItemHeader, ItemMain, ItemMedia, ItemSeparator, ItemTitle, Kbd, KbdGroup, Label, labelVariants, LargeTypeView, ListRow, LogRow, MetaItem, MetaList, Metric, middleCut, MINIMIZE_RESTORE_AT, motionContracts, nameChar, NativeSelect, NativeSelectOptGroup, NativeSelectOption, NavItem, NavMark, NavMarkTooltipKeys, NavSection, NeedsYou, NeedsYouProvider, OverflowMenu, overflowMenuLabel, PageHead, parseDiffLines, parseUnifiedDiff, Popover, PopoverClose, PopoverContent, PopoverDescription, PopoverHeader, PopoverTitle, PopoverTrigger, Progress, progressBudgetThresholds, progressDefaultSegments, ProgressIndicator, ProgressLabel, ProgressTrack, ProgressValue, Prose, proseVariants, QrCode, qrCodeTooLongText, qrPath, RadioGroup, RadioGroupItem, RadioRow, Rail, RailItem, railItemVariants, registerIcons, ResizableHandle, ResizablePane, ResizablePanes, RiskTierBadge, riskTierCopy, riskTiers, riskTierUnverifiedAnnouncement, rubberBand, RunTrace, runTraceCopy, ScrollArea, ScrollBar, SearchField, SecretField, secretFieldAnnouncements, secretFieldErrors, secretFieldFillOnlyText, SecretFieldMenuItem, SecretFieldRemoteButton, secretFieldWords, secretStrengthFromScore, SectionHeader, Select, SelectContent, SelectGroup, SelectItem, SelectLabel, SelectScrollDownButton, SelectScrollUpButton, SelectSeparator, SelectTrigger, SelectValue, Separator, SettingsFrame, Sheet, SheetBody, SheetClose, SheetContent, SheetDescription, SheetFooter, SheetHeader, SheetHeaderActions, SheetOverline, SheetTitle, SheetTrigger, SHORT_HEIGHT, Skeleton, skeletonVariants, speakChar, spellCode, spellDigitGroups, spellSecret, spellValue, Spinner, SplitButton, splitDigitGroups, StatusItem, StatusOrb, statusOrbCopy, statusOrbStates, Step, Steps, StepsFolio, stepStatusWords, SummaryBlock, summaryBlockCopy, swatchFillClasses, SwipeAction, swipeActionVariants, SwipeRow, SwipeRowMenuItems, Switch, TabBar, TabBarItem, Table, TableBody, TableCaption, TableCell, TableFooter, TableHead, TableHeader, TableRow, Tabs, TabsContent, TabsList, tabsListVariants, TabsTrigger, Textarea, TextField, Tile, tileVariants, toast, toastDurations, Toaster, toastPlacementFor, Toggle, ToggleGroup, ToggleGroupItem, ToggleRow, toggleVariants, Toolbar, ToolbarButton, ToolbarGroup, ToolbarSeparator, ToolbarToggle, Tooltip, TooltipContent, TooltipProvider, TooltipTrigger, TopBar, TopTab, TopTabs, TruncatedText, TRUNCATION_MARK, updateLine, UpdateStatusRow, updateWords, useAdaptiveSheet, useAppFrame, useAppFrameColumnShown, useCopyCountdown, useCrownJewel, useDisabledReason, useFieldRow, useLayerOpen, useMediaQuery, useNeedsYouCompactShowing, usePullToRefresh, useReducedMotion, useResizablePaneRef, useResizablePanesLayout, useScrollMinimize, useSecretFieldRemote, useShake, useSwipeRowActions, useViewport, VIEWPORT_WIDTHS, viewportWidthFor, withViewTransition

</details>

## Icons

`npx unicron-codemod icons src --dry`, then for real, over `.ts` and `.tsx`: 383 sites in 40 files, 73 left because the word is the same in both sets. It was run once. **Do not run it again**: it would rename Carbon names that are also Material names.

### Names with no Carbon match (the map gives `null`)

| Material name | Where | Pick | Why |
|---|---|---|---|
| `progress_activity` | `Status.tsx`, a tool run that is running | `<Spinner />`, hidden from screen readers | The word "Running" sits beside it. 1.0: a spinner is not an icon |
| `progress_activity` | `ProjectsView.tsx` `ITEM_MARK.doing` | `in-progress` | A work item's state, not something loading. It never spun |
| `foundation` | `SkillsView.tsx`, foundation skills | `layers` | Foundations load first: the base layer. Carbon has no building-on-a-base glyph |

No icon was registered with `registerIcons`. The curated set had every name needed.

### The removed `fill` prop (12 sites)

| Site | What it does now |
|---|---|
| Rail and Settings nav items (current) | Nothing: the row's fill and `aria-current` mark it, as the contract says |
| Workspace rows (rail menu, Settings › Workspaces) | `folder--open` for the open workspace, `folder` for the rest |
| Workspace switcher, brand mark | Plain `folder`, plain `chart--relationship` |
| Import's steps | `checkmark--filled` when done, `warning--filled` when it stopped: the fill marked a state, so it is kept |
| Status chips and severity icons | Outline glyphs. Shape, colour and the word still tell them apart |
| Graph's filter button | The funnel had a filled form for "some are on". Carbon has none in the set. The button now shows the count beside the funnel (`02`) and keeps "Filters: 2 on" as its name |

### Places take the frames' names

| Place | Icon |
|---|---|
| Home | `dashboard` |
| Library | `book` |
| Graph | `chart--network` (also its view toggle and empty states) |
| Domains & skills | `skill-level` (also skills in the palette) |
| Health | `checkmark--outline` (also "Run checks now" and the Library's Checks control) |
| Harnesses | `flow` |
| Projects | `roadmap` |
| History | `recently-viewed` |
| Settings › Personas | `user--avatar` (Profile moved to `user`, so the two differ) |
| Settings › Agent apps | `bot` |

Everything else follows the codemod's map. **Severity icons** follow the map too (`warning--hex`, `warning--alt`, `warning`, `information`, `text--long-paragraph`). The undrawn brief's five marks (Y-07: `misuse--outline`, `warning--alt`, `warning--diamond`, `information--square`, `information`) are F5's to bring in with the shared severity part.

### Fixed by hand because the codemod could not see them

- `LibraryView.tsx`: icon names passed as plain function arguments (`tune` → `settings--adjust`; `rule` → `checkmark--outline`).
- Names held as data were all reached by the codemod: `PLACES`, `SETTINGS_SECTIONS`, `REMEDY`, `LINK_ICON`, `ITEM_MARK`, `PERSONA_KINDS`, `PROVIDERS`, `STEP_ICON`, `LINE_ICON`, the update offers.
- A probe walked all 55 states in both grounds and found **no icon without a drawing** (`data-icon-missing`) and no element set in a Material font.

## Roles

- **`primary` used as ink (33 places).** 26 `text-primary`: 25 were links and now use `text-primary-text`; 1 marked the next work item and uses `text-foreground`. 2 `bg-primary`: the brand mark stays (it is the identity); the local progress bar's fill is `bg-secondary-live` (it shows an agent's run). 5 `border-primary`: 4 were quiet left rules (`border-foreground/40`), 1 a selected row (`border-primary-fill` with `bg-primary-soft`). A sixth, `border-l-primary` in Projects, got the same selection roles.
- **The editor** (`Editor.tsx`) read `var(--primary)` for links and wikilinks. They read `var(--primary-text)` now. Its arrival line and its text selection use `primary-soft`.
- **`app-extension.css`:**
  - `--brand-*` → `primary-soft`, `primary-text`.
  - `--danger-*` → `critical-soft`, `critical-text`.
  - `--persona-*` → swatches: blue `08`, green `05`, amber `02`, violet `10`, rose `01`. Each is the swatch nearest the hue the mark had. See question 3.
  - Warning, caution, info, positive and neutral stay on `--g-hue-*` (plan 17 Q19). All five hue angles they read resolve in tokens 1.0 (orange 55, yellow 95, blue 245, green 150, gray 260).
  - Ground-dependent knobs sit on the core's two ground selectors, copied from Unicron's example, so a nested themed box follows.
  - The stone status ink went from lightness 0.4 to 0.34. On the tinted selection wash, 0.4 measured Lc 70 to 72.
  - No colour, spacing or radius literal was added. Two size literals and one radius fallback became token expressions.

## The accessibility check and the inks

**Read this before building.**

- **The conflict.** `npm run a11y` gates text on APCA Bronze: Lc 75 under 16px. Unicron 1.0 follows the 2026-11 direction: the label ink and the coloured inks are Lc 60 at any size, and they are drawn at 11 to 14px. Untouched, 1.0 failed on all 106 screen states: 2,459 pieces of text, 93% of them label ink.
- **The gate was not changed.**
- **The fix, in one block of `app-extension.css`** ("Small-text inks"):

  | Ink | Stone | Graphite |
  |---|---|---|
  | `--text-label` (so `muted-foreground`, overlines, meta) | the secondary ink | the secondary ink |
  | `--primary-text` | 50% body ink | 55% body ink |
  | `--critical-text` (so `destructive`, `danger-text`) | 50% body ink | 55% body ink |
  | live **text** only | 55% body ink | 55% body ink |

- **Live fills are untouched.** The app's `@theme inline` block sets `--text-color-secondary-live` and `--text-color-running-foreground`. Tailwind then uses the stronger ink for `text-secondary-live` only. `bg-secondary-live`, borders and marks keep Figma's colour.
- **Measured in the built app** (the colour each class really draws, read back from the page): every ink holds Lc 75 or more on the ground, a raised surface, `accent`, `primary-soft` and `critical-soft`, on both grounds. The thinnest margins: secondary ink on stone's selection wash, Lc 75.5; inks on graphite's `accent`, Lc 75.7.
- **The cost.** Labels are no quieter than secondary text. Coloured text is paler on graphite and darker on stone than Figma draws it. Placeholders take the stronger ink too. A built screen will not match its Figma PNG in these inks.
- **To undo it:** delete that block and the two `--text-color-*` lines. That is the whole change.

**For later slices:**

- Use Unicron's roles and parts as they come. Label, identity, critical and live text will pass on the five surfaces above.
- **Not solved here, because no screen uses them yet:** `success-foreground` on `success-surface` (Badge `tone="success"`), `attention-foreground`, `warning-foreground`, `info-foreground`, `faint-foreground`, and `primary-display` under 32px. If the gate fails on one of these, it is the same conflict. Report it; do not add a colour in a lane.
- Hover and pressed washes were not measured by the gate (it checks screens at rest).

## The allowlist tool

`/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/tools/sy-allowlist.py`

```sh
python3 -I /tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/tools/sy-allowlist.py <checkout>
```

- It repeats `methods_the_window_calls` from `lib.rs` character for character: every `api("name")` or `api<T>("name")` in `.ts` and `.tsx` under `app/src`, skipping folders named `mock` and `generated`.
- Exit 1 names each method missing from `ALLOWED`. It also exits 1 when the array's declared count differs from the names it holds (the Rust build would break), or when the scan finds neither `overview` nor `harnesses`.
- Exit 2 means a file could not be read.
- Tested on planted cases: a property call, a longer name, nested type arguments, single quotes, a `mock` folder, a `.js` file, a wrong count.

## Unicron gaps

1. **A tooltip on a `FilterChip` breaks the group's arrow keys.** Decisions §5 asks for tooltips on the theme chips in all four apps. Wrapping a chip in `TooltipTrigger render={…}` renames its `data-slot` to `tooltip-trigger`, and `FilterChipGroup` finds its chips by `[data-slot="filter-chip"]`. Arrow keys then do nothing. The workaround here is `data-slot="filter-chip"` on the chip. **Ask:** a `tooltip` prop on `FilterChip` (as `IconButton` has), or look chips up by role. Screen: Settings › Appearance. The other three apps will hit this.
2. **`IconButton` has no neutral mark.** `indicator` only says "attention" or "unread". Contract C1 gives `FloatButton` a square "while a filter is on", but a desktop toolbar's filter button has no such mark. Screen: Graph's filter button (Y-15). Here it shows its count as text.
3. **Small-text inks against a stricter gate** (above). Unicron's own contrast gate holds labels and coloured text to Lc 60. An app whose gate is APCA Bronze by size cannot use them under 16px. This is a question for Sean first, not a Unicron fault.

## Questions for Sean

1. **Which rule holds for small text?** Your 2026-10-17 rule gates Synapse at APCA Lc 75 under 16px. The 2026-11 direction sets labels and coloured text to Lc 60. Picked: keep the gate, strengthen four inks in the app. The other answer: hold labels and coloured text to Lc 60 in the check, then delete one block and Figma's inks return. Plan 17 section 6 asks this; it should join section 4 as Q22 (I own section 6 only).
2. **Theme words** (cross-app question 8): System, Stone, Graphite, with light and dark in tooltips. Built as proposed.
3. **Persona colours as swatches.** Mapped by nearest hue: blue is swatch 08 (azure), rose is swatch 01 (red). By name they would be 09 (blue) and 12 (rose). Rose 12 sits 3° from the app's magenta. Red 01 is the hue it had, but it is close to critical red.
4. **The theme's name is an identifier that carries the app's name.** `index.html` must say which Unicron theme to use, and that word is the product's name. D37 says identifiers never carry it. It is typed once and the name ledger tracks it. A rename would need a new theme name in Unicron too.
5. **A filter's "on" state without a filled icon.** The count beside the funnel is my pick for the Graph's filter button.

## Left for later slices, on purpose

- **Several primary buttons on one screen.** `Button`'s default is now the identity fill. Home's next steps show two "Review" buttons in magenta; other lists repeat it. Each lane's rebuild sets one primary per layer.
- **Shapes.** The rail's two count badges are still circles (Sean's note of 2026-11-07, plan 17 Q15). 11 other `rounded-full` marks and 5 shadows remain in app-drawn parts (graph legend, persona dots, timeline, hovercard). Status chips and the local progress bar took the 2 px corner.
- **The local `Diff`** still tints added lines green. F7's `DiffBlock` brings the neutral wash.
- **The graph's canvas** computes its greys in JavaScript. They are neutral, not tinted. Lane B's Y-15 moves it to swatches and theme variables.
- **The editor's theme** keeps its own sizes in JavaScript. Lane B's Y-13.
- **Look-alikes** are the same three as before (`CountBadge`, `Field` in Create, `ItemLine`). 1.0's new names collided with nothing else.

## Tooling notes for F2

- **`npm run a11y` leaves its preview server running.** It kills the `npx` wrapper, not the `vite preview` child. I stopped one after each run. `ps -eo pid,cmd | grep '[v]ite preview' | grep synapse` lists them. `shots.mjs` does not leak.
- **`headless.mjs` waits up to 4 s on a screen that shows a spinner.** A running tool run now shows a real `Spinner`, so such a screen takes that wait. Nothing fails.
- A comment in `headless.mjs` still says "Icons are a font". Not mine to change.

## Not verified

- **WebKit.** The Mac app renders in WKWebView. `scripts/webkit-shot.swift` needs a Mac. Geist, the inline SVG icons and `color-mix()` inks were seen in Chrome only. **Run it on the Mac first of all.**
- **The Tauri app itself.** Only the browser build on sample data ran. `syncWindowTheme` is unchanged and was not exercised.
- **Motion and reduced motion.** Not looked at.
- **The phone pictures** are still the desktop layout at 390 px, as before. They were checked only for new breakage; there is none.
- **Hover, focus and pressed states** were not pictured.
- **Rules section 12** (the visual self-check) was not run: no screen was built.
- **Cargo.** Not run. No Rust file changed; `ALLOWED` and its count are untouched.
- **CI's ratchet** uses the same `dsa` this container ran, so 2 / 0 / 0 / 3 should hold there.

## Servers

Every server I started is stopped. I killed none that I did not start.
