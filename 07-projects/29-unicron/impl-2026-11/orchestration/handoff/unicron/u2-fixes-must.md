# Hand-off: U2 review fixes, the must-fix findings (Unicron 1.0, round 2)

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Checkout `/home/user/unicron`, branch
`claude/keen-ritchie-q2hgb2`, 6 commits on top of `2e1b8cb` (`11f0eae`, `aae2fb2`, `07e97ae`,
`2e58163`, `555ebe4`, `f8a9512`). **Nothing pushed.** Working tree clean._

## 1. State

All from the final tree, in this order.

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test && pnpm -r pack --dry-run` | exit 0. Lint: the same 2 old warnings. Contrast: **2868 gated measures pass in 8 modes**, 330 named exceptions (unchanged), 440 report-only. Vitest **101 files / 1329 tests** (was 1306). Codemod 34 / 34 |
| Browser tests (`cd apps/playground && PW_PORT=4912 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium npx playwright test`) | **252 / 252** (was 205; 47 new) |
| `npx changeset status` | major for `@unicron/tokens` and `@unicron/ui` |
| `pnpm ds:ratchet` | not runnable here |

Ports: 4911 and 4912 were free. I started a static server of the **baseline** build (a copy of
`dist` taken before any edit, to reproduce each finding) on 4911 and `vite preview` on 4912 (working
directory `/home/user/unicron/apps/playground`; the page it served had the md5 of this checkout's
`dist/index.html` before each test and shots run). I stopped both; both ports are free. I killed
nothing I did not start.

## 2. Each finding, in one line

All 24 were real (three pairs are one defect seen through two lenses; the numbers are the findings in the order given). "Reproduced" means I measured
it on the baseline build.

| # | Finding | What I did |
|---|---|---|
| 1 | **Scrim on stone** half as strong as Figma | Reproduced (0.32 / 0.38 / 0.20). The knobs follow the ground: 0.5 / 0.6 / 0.32 on graphite, 1 on stone, so the role's 64% is the whole dim. Built quick-create scrim over vale / stone now samples `#626567`, Figma's own value. `check.mjs`, the foundations browser test, docs/02-tokens.md, DESIGN.md and the comments follow. Contrast recipes read the knob per mode |
| 2, 15 | **Chip** remove and action show no focus ring | Reproduced (`outline: none 2px`). `outline-none` and `outline-2` removed; the stylesheet's rule draws the ring, moved inside the chip. Browser check in both modes, ChipField too |
| 3, 16 | **Toaster**: sonner's focus shadow and dark description grey | Reproduced. Two rules in the stylesheet hand `box-shadow`, `outline` and the description's `color` back to the system (`revert-layer`); `outline-none` removed. A focused toast keeps its 1px rule and shows the 2px ink ring; description is `text-secondary` on graphite. Browser check and a contrast recipe (`toast-focus`) |
| 19 | **Toaster under strict CSP** falls into the page flow | Reproduced. The stylesheet imports `sonner/dist/styles.css`, so the rules arrive as a file. Browser test loads the view with `style-src 'self'` and finds the toast fixed in the frame's slot. docs/05-consuming.md says so |
| 4 | **Menu rows** in the ui role and body ink | Reproduced (15/20, `#EDF1F3`). `DropdownMenuItem`, Checkbox, Radio, SubTrigger and `AdaptiveMenu` rows are the label role in secondary ink, body ink when highlighted, checked or current. `DropdownMenuItem current`; `AdaptiveMenuItem count` and `current` (Vale 05's folder sheet is now in the `adaptive` view) |
| 5 | **TabBar** active icon in body ink | Reproduced; I sampled Figma myself (`#A1AEFF`, `#67CA85`, `#007839`, `#86BDD7`). Now `text-primary-text`; test, recipe note and comments follow |
| 6 | **Bottom row `fill`** does not fill | Reproduced (composer 16 to 268). The slot stretches its child: 16 to 374, as Vale Mobile / 02 |
| 7 | **Minimize and restore** jump | Reproduced. The strip's slot is always in the row and trades room with the tab bar on the same role and easing; `end` sits in a slot held at the trailing edge. A frame-by-frame browser check in three demos: the create button's x never changes, and no frame moves the bar by more than a third |
| 8 | **Warpcore at medium width** has no way back | Reproduced. `AppFrameTopBar` draws the frame's back in a leading slot (`back` prop). Browser check at 768 for Warpcore, Vale and Lockdown. (Synapse has no list + detail on its first screen, so it is not in that check.) |
| 9 | **AppFrameSidePanel** opens as a sheet by itself | Reproduced at 1024. `open` means the column. With no room the sheet starts closed; an inherited `open` is handed back with `onOpenChange(false)`, and the column is asked for again when the room returns. Sheet content sits in `SheetBody` (16 inset). Browser checks at 1024, 1040, 1070 and a round trip 1440 → 1040 → 1440 |
| 10 | **TopTabs** 32 apart | Reproduced (276, 378, 481). `gap-1`: 276, 374, 473 |
| 11 | **Sidebar drawer** focus | Reproduced. Focus returns in an effect after the drawer has closed; the app's handler is read from a ref, so a re-render no longer pulls focus back. Browser check for Esc and Close; unit test for the re-render |
| 12 | **ApprovalSheet** label spills on a phone | Reproduced. Deny hugs, Approve fills, 16 apart (Figma: 126 and 216 of 358). New `Button wrap`: at 320 the label takes a second line and Deny grows with it. Browser check at 390, 360, 320 |
| 13, 23 | **Rows 1px off the grid** (FieldRow, ToggleRow, Steps, SecretField) | Reproduced (53, 73, 65, 21, 53, 60). Badge and Kbd keep the baseline but no longer size the line; the folio's line box is cut to its glyphs; the security `TextAction` takes its baseline from its word; a loading SecretField keeps a text baseline. Now 52, 72, 64, 20, 52, 52. Browser checks |
| 14 | **Composer**: Stop sends the draft | Real, but jsdom cannot reproduce it (I tried a native click too). Stop and the waiting clock cancel the click's default action. Browser check by mouse and by keyboard, with the view's host ending the state in the handler; two unit tests keep the contract |
| 17 | **AgentPrompt tier badge** unreadable on the yellow | Reproduced. `RiskTierBadge surface="needs-you"`: the word, glyph and edge take `needs-you-on-fill`; Unverified keeps its critical tile. Three recipes in `security.mjs`; browser check on two themes |
| 18 | **NavItem** has no 44px touch | Reproduced. `hit-area` on the row. Browser check on `settings-vale` |
| 20 | **Security set draws its own copies** of three shared parts | **Partly fixed; the full swap is open** (section 4). The measured defects are fixed at their cause: the frame switches at 600 with every adaptive layer, reads the shared Dialog's size knobs and `--c-dialog-margin` (24 a side), and draws `full` below a size's width; rows read the shared Field Row's label column. The review width knobs and `--c-security-row-label-width` are deleted. The size rule moved to `ui/dialog-size.ts` (internal; `"./dialog-size": null`). Browser checks at 599, 600, 639, 700 and the viewer at 1100, 1000, 900, 700 |
| 21 | **Release shape** | `.changeset/unicron-1-0.md` (major, both packages), with the removed `AppFrameHeader`, `AppFramePivot`, `AppFramePivotEnd` and the codemod. `docs/03-components.md` has rows for the 48 modules that had none. Versions are **not** edited by hand: `changeset version` sets 1.0.0 |
| 22 | **Demos and AppFramePageHead** grouping | Reproduced. `AppFramePageHead` takes `gap` (none, sm, md) and a `below` slot; `PageHead lg` sets its overline and meta line directly on the title's line box. The four demos re-measured against Desktop / 01 (section 3) |
| 24 | **Separators add height** | Reproduced. Menu, Select, Command, AdaptiveMenu, vertical Toolbar and Prose `hr` take their 1px from the space under them; the generic `Separator` draws over the last row of what precedes it. Browser check |

## 3. The demos against Figma (ink rows, same method on both pictures)

| Screen | Before | Now |
|---|---|---|
| Warpcore Desktop / 01, list | chips +20, rows +20 | **exact**: chips 196 to 219, rows from 248 |
| Warpcore Desktop / 01, detail | title −28, steps −16 | **exact to 1px**: 149, 217, 303, 356 |
| Vale Desktop / 01, detail | title +8, summary +48 | title and summary **exact** (165 to 193, 223 to 316); the body differs (section 4, item 6) |
| Lockdown Desktop / 01, detail | request +48 | **exact**: 216 to 375, first rule 400 |
| Synapse Desktop / 01 | request −16, list +20 | **exact** from the request down: 452, 651, 672, 699 |
| Warpcore Mobile / 06 | rows +12 | **exact** |
| Synapse Mobile / 01 | header +44, rows +76 | +12 (item 7) |

## 4. Open

1. **The contract and rules.md are not edited.** They live in the workspace repo, and the contract
   says to write a conflict in the hand-off. The lines to correct: contract **1.5** (knobs per
   ground: 0.5 / 0.6 / 0.32 on graphite, 1 on stone), **9.9** and the **5.1 Tab Bar row** (active
   icon `primary-text`; body ink is Vale Mail's override), **5.1 overlays row** (menu rows are Nav
   Items); rules.md **2.6**, line **439** and the two table rows at **599 to 600** (stone is 64% for
   every layer) and line **633**. `docs/04-patterns.md` in the repo records all three as dated
   decisions. If Sean prefers the lighter stone scrim or body ink on the tab, that is his call.
2. **The security set still has its own frame and row** (`security/parts.tsx`). It now reads the
   shared knobs and rules, so it cannot drift on size, margin or width class. The swap onto
   `AdaptiveDialog` and `FieldRow` needs, in the shared parts: a fixed slot between header and body
   (the countdown rule), a ref to the close control, a full-screen phone form without the grabber,
   a container-query `auto` size on FieldRow, and a status word before several word actions.
3. **The drawn menu is 4px taller** than the built one (12 under the last row, not 8), in Vale,
   Lockdown and Warpcore alike. I measured it and left it: the Figma read-out gives a padding of 8.
4. **Versions** stay 0.24.0 and 0.16.0 until `changeset version` runs.
5. **Vale's desktop list title is 4px lower than Figma** (`PageHead md`). Figma draws `md` tight on
   a desktop and 4 apart on a phone; I changed `lg` only, since `md` serves both.
6. **Vale's mail body**: Figma draws it at 17/28 with paragraphs 24 apart; `Prose` body is 16/24
   with 16. Everything under the summary sits higher than drawn (the file chip by 44).
7. **Synapse on a phone**: the header is still 12 low; the lead and body lines under the hero sit
   3 and 9 lower than drawn.
8. Seen, not in the findings: Lockdown's desktop list search field sits 32 higher than Figma.
9. `docs/03-components.md`: rows that already existed were not rewritten, apart from the props
   this pass added.

## 5. What a reviewer should distrust

- **`AppFrameSidePanel` now calls `onOpenChange` without a press**: `false` when it cannot stand,
  `true` when its room returns. An app that logs or persists that state will see it.
- **The generic `Separator` changed for everyone**: a horizontal one takes no height. Vertical ones
  are untouched (their 1px of width stays).
- **`AppFrameBottomRow` wraps `end`** in a slot at the trailing edge. A detail row with no `fill`
  now has its end at the right, as Warpcore Mobile / 07 draws it; it sat beside `start` before.
- **ApprovalSheet's gap between Deny and Approve is 16 on a desktop too** (was 12); Figma Desktop /
  09 draws 16.
- **CSS that is new to this stylesheet**: `revert-layer`, a `:has()` on the strip's slot, a negative
  `clip-path` inset. All checked in Chromium only; WebKit and Firefox were not run.
- sonner's sheet is now in the stylesheet (about 15 kB minified) and is there twice where the
  injected tag is allowed.
- My commits end with the `Claude Fable 5.2` line this session's attribution rule gives, not the
  `Claude Opus 5.5` line the task text named.

## 6. Screenshots

`/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2-fixed/`
— 207 pictures from the final build: 45 changed views in `warpcore-graphite` and `vale-stone` at
1440 × 900 and 390 × 844 (180), the four demos in their own theme on both grounds at both sizes
(16; 4 share a name with the first set), and 15 `states__*` (focused chip and toast in both modes, ApprovalSheet at 390 / 360 / 320,
the tier badge on the yellow, the stone dialog scrim, Warpcore at 768 with Back, the phone detail
rows, Synapse at 1024, the minimized row). I looked at the states, the demos' measured rows, the
menus and the adaptive view at full size; the rest were not opened one by one.

Scripts and measures (scratch): `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/mf/`.

## Orchestrator note (2026-11-14, 07:20 UTC): what CI found on this pass

- **`motion` failed 1 of 252 on CI** for `f8a9512`: "Warpcore: top tabs 28 apart…" expected the
  tabs at x 276, 374, 473 and the runner drew 276, 377, 477. The runner's text is a few px wider
  than this container's, with the fonts loaded (a `document.fonts.ready` wait, `64d376e`, did not
  change it). Full Chromium and the headless shell both give 70.27 here, so the cause is the
  runner's own text rendering and is **not pinned down**.
- Fixed in `f043bc7`: the test pins both gaps at 28 and the first tab's x at 276, and holds a plain
  tab's width to 70 within 4 px. **Rule for new browser checks:** pin gaps, paddings, heights and
  the first x exactly; never pin an x or a width that adds glyph widths to the layout. Give text
  widths a tolerance of a few px.
- `shell-frame.spec.ts`'s `open()` now waits for `document.fonts.ready`, as `parts` and
  `foundations` do.
