# Hand-off: U2 review fixes, the should-fix findings (Unicron 1.0, round 2)

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Checkout `/home/user/unicron`, branch
`claude/keen-ritchie-q2hgb2`, tip `a9b39f4`. **I pushed nothing.** Working tree clean._

The branch is 9 commits ahead of `origin`: `5c24498`, `cf42211`, `c2c0faa`, `bd69a28`, `6d8ec36`,
`2070db3`, `984054e`, `c7cbd8c`, `a9b39f4`. Under them sit three commits another agent of this
session made and pushed while I worked: `f12f57e` (a checkpoint of my working tree at that moment,
about half of this pass) and `64d376e`, `f043bc7` (two CI fixes to `shell-frame.spec.ts`). So this
pass is `f8a9512..a9b39f4`: 131 files, +4785 / −431. Only the tip was run through the gate; the
commits between are grouped by area and were not gated one by one.

## 1. State

All from the committed tip.

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test && pnpm -r pack --dry-run` | exit 0. Lint: the same 2 old warnings (`run-trace.tsx:97`, `agent-prompt.tsx:379`). Token lint passes with its new class rule. Contrast: **2916 gated measures pass in 8 modes** (was 2868; 6 new recipes), 330 named exceptions (unchanged), 440 reported only. Unit tests: **104 files, 1475 tests**, plus 39 node tests (codemod and `unicron-sources`). |
| Browser tests (`cd apps/playground && PW_PORT=4922 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium npx playwright test`) | **543 / 543** (was 252). 237 of the new ones are `tests/rules.spec.ts`. Chromium only. |
| `npx changeset status` | major for `@unicron/tokens` and `@unicron/ui` |
| `pnpm ds:ratchet` | not runnable here (needs `dsa`) |
| Screenshots | 464 fresh in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2-fixed/`: every view in warpcore / graphite and vale / stone at 1440x900 and 390x844, and the four shell demos in their own themes on both grounds. The 15 `states__*` files there are from the must-fix pass; I did not retake them. |

Ports: I started a static server of the **baseline** build (a copy of `dist` from before any edit,
to reproduce each finding) on 4921, and `vite preview` on 4922 (working directory
`/home/user/unicron/apps/playground`; the page it served had the md5 of this checkout's
`dist/index.html` before each test and shots run). I stopped both and both ports are free. I killed
nothing I did not start.

Commit trailer: the task text asked for "Claude Opus 5.5". The session's own attribution line says
`Claude Fable 5.2`, which is the model that did the work and what the must-fix pass used. I used that.

## 2. Each finding, in one line

All 43 were real. "Reproduced" means I measured it on the baseline build.

### Controls and overlays

| # | Finding | What I did |
|---|---|---|
| 1 | **Dialog and Sheet description** in the body role | Reproduced (16/24). Both are the caption role by default (13/20, secondary ink); `size="body"` for a question whose sentence is its content, which `AdaptiveDialog` and `ConfirmDialog` pass. |
| 2 | **Popover head**: 18/28 title and a close button | Reproduced. Title is `type-ui-emphasis` (15/20), head 36 tall, close off by default. `AdaptivePopover` keeps the close on its phone sheet. Not done: the popover is 320 wide, Figma's is 420. |
| 3 | **Toaster on a phone** stacks three | Reproduced. In a phone frame it shows one; the rest wait and come in the order raised. Three on a desktop. |
| 4 | **sonner adds a style tag** at run time | Reproduced. The package ships its own copy of sonner without the tag (`vendor/sonner.js`, made by `scripts/build-sonner.mjs`, checked in `pnpm test`). Browser check: no such tag on any view. **Apps must import `toast` from `@unicron/ui`**; sonner's own `toast` no longer reaches the Toaster, and a console warning says so if a second copy loads. |
| 5 | **Touch targets**: Select rows, NativeSelect sm, Item sm | Reproduced (all three under 44 on a touch phone). All reach 44 on a coarse pointer. |
| 6 | **CommandInput** differs from the Text Field box | Reproduced. It uses the shared field box: 48 tall, 16 padding, 8 gap, the ui role, secondary glyph, 16px text on touch. |
| 7 | **AvatarBadge** is a solid primary square | Reproduced. `tone="neutral"` (body ink, the default) or `"live"`; 4 contrast recipes. |

### Shell

| # | Finding | What I did |
|---|---|---|
| 8 | **Sidebar and ContextPanel** drop focus; the drawer lets Tab out | Reproduced (focus on `body`). Focus moves to the control that undoes the press. The drawer closes when Tab leaves it and does not pull focus back. |
| 9 | **Squat rule** fires on tall screens | Reproduced (430x667, 528 to 599 wide at 844). The rule also needs a height under 600. Still open: 375x553 and 360x560 take the rail, because by size they are a folded Duo. **For Sean.** |
| 10 | **Trailing column with four tabs** clips the create button | Reproduced at 667x320. The tab bar shrinks first (tabs 25 to 31 tall there, 40 from 390 up); the create button stays on screen at 48. The squeezed tabs are under 44. |
| 11 | **Shell demos vs Figma** | Partly. The must-fix pass (`555ebe4`) had already re-spaced the desktop heads, and tests pin them. This pass: Vale's message body is the response role (17/28), the chat workspace heads match cw-01, Synapse's request stays at y 452. **Not re-measured**: see section 4. |
| 12 | **AppFrameList at medium** stops 12 short | Reproduced (732 of 744). The 12 is kept only beside a shown column; rows reach 744. |
| 13 | **Scroll edge** sits in the wrong place | Reproduced. It is anchored to the bottom row: solid for 40 above it, fading over the 80 above that, the same with a strip showing. New knob `--c-app-frame-scroll-edge-solid`. |
| 14 | **PageHead** has no 24/32 size; the panel head is 8 low | Reproduced. New `size="xs"` (the lead role); the panel's head and rail lose 8 of top padding. Browser check against cw-01. |
| 15 | **shell-lockdown** small title says Personal | Reproduced. It says Items. |
| 16 | **Counts**: two digits, Figma three | Real conflict, not changed in the components: decisions section 13 says two digits. The demos now use one form on a screen. **For Sean.** |
| 17 | **Focus ring** cut at a column's start | Reproduced. A shown desktop column keeps 4px of room at its start; widths unchanged. |

### Data, chat and security

| # | Finding | What I did |
|---|---|---|
| 18 | **Metric hero** 7 low, unit too close | Reproduced. No gap under the label, 24 beside the unit: within 1px of both frames. I kept the unit on the baseline (decision record) and not on Figma's bottom edge, so it is 8 higher than drawn. **For Sean.** |
| 19 | **Number roles** use tabular figures | Reproduced ("145" 77 wide, Figma 71). Tabular figures stay on the mono roles only. This goes against contract section 2. **For Sean.** |
| 20 | **CodeDisplay tile and row** miss a gap | Reproduced. 10 on a tile, 4 in a row. The tile is 172 tall (the grid), Figma's is 170. **For Sean.** |
| 21 | **CodeDisplay field** not as Desktop / 01 | Reproduced. Code centred, no hairline (`rule="top"` adds it), bar 10 under the code. Still off: the label and seconds sit on the baseline, the code ink is 2 higher, the bar is 648 wide where Figma's is 628. |
| 22 | **FileChip** name in the ui role | Reproduced (286.86 wide). Label role: 275.55 here, Figma 276. |
| 23 | **Composer** dims an empty Send | Reproduced. Full strength while only empty; it is `aria-disabled`, focusable, and sends nothing. |
| 24 | **Letter header** 4 high | Reproduced. Text on the lower edge of its 48. |
| 25 | **SwipeRow**: a swipe from the back edge runs the leading action | Reproduced in a unit test. A swipe that starts in the edge can close the row but cannot pass zero. |
| 26 | **Status-line crumbs** have no hit area | Reproduced. The hit area is on the link, the cut on an inner span. |
| 27 | **TruncatedText** cannot be opened by touch | Reproduced. A tap opens it; a tap elsewhere or a scroll closes it. |
| 28 | **Close button** needs two Escapes | Reproduced. The close buttons of Dialog, Sheet, Popover and the review frame have no tooltip (`FloatButton tooltip={false}`). |
| 29 | **Composer** loses focus when a reply ends | Reproduced. Focus moves to the field. |
| 30 | **AgentPrompt** keys answer by accident | Reproduced. Keys wait 500ms, ignore a held key and any text role; an option marked `standing` needs focus inside the prompt. Only `standing` options need focus; the others still answer from anywhere on the page. |
| 31 | **PageHead meta** button hides its text from the name | Reproduced. The name is the visible text; the longer label is the description. |
| 32 | **DiffBlock** scroller cannot take focus in WebKit | Real by reading; I have Chromium only. When it scrolls it gets `tabIndex`, a role and a name. |
| 33 | **ItemGroup** has no list items | Reproduced. A plain row is the list item; a link or button row is wrapped in one. |

### Code and rules

| # | Finding | What I did |
|---|---|---|
| 34 | **CSS size** for every app | Reproduced: 249,236 bytes, 38,347 gzip. New `styles/lean.css` and the `unicron-sources` tool: 17,641 gzip with Button only, about 32,900 with some 50 modules. **Warpcore's 25 kB budget cannot hold** for a whole app. Per-theme files not done. |
| 35 | **useViewport tests** never ran | Reproduced. Vitest now includes `.test.ts`, so `use-viewport.test.ts` runs in `pnpm test` and passes, with new cases for the squat rule. |
| 36 | **Token lint** misses px, palette and type classes | Reproduced. New rule over the classes in `packages/ui/src`. It found real cases, and each was fixed in its component. What it allows is written in the script (an exact list of round parts, inset strokes, a line height read from a knob). |
| 37 | **Link button pressed** unmeasured | Reproduced (Lc 43 to 45). Pressed is body ink with an underline; 2 recipes, no exception. |
| 38 | **Public surface** leaks helpers | Reproduced. Named exports for five modules; four frame subpaths closed; a test holds it. Helpers are still reachable through their own subpaths (`@unicron/ui/rail`, `/sonner`). |
| 39 | **readLength** written eight times | Reproduced. One `lib/length.ts` and `lib/ids.ts`, with tests. |
| 40 | **Four boxes off the grid** | Reproduced. RunTrace, ButtonGroup, the code tile and the large type view are on it. |
| 41 | **RunTrace gradient** | Reproduced. Removed. |
| 42 | **Text outside the roles** | Reproduced. LogRow, Steps and LargeTypeView fixed; every field is 16px on touch (Composer, SecretField and the command field were not). That 16/20 is not one of the 23 roles: it is a named exception in the gate and in `docs/02-tokens.md`. |
| 43 | **No browser gate for the rules** | Real. `tests/rules.spec.ts`: grid, roles, spacing, blur and gradient on every view at two sizes; primary share and needs-you count on the shell demos. Its exception lists are exact: 2 boxes, 3 fonts, 1 slot, 5 gaps. |

## 3. What a reviewer should distrust

- **CI has not run on this.** The runner draws text a few px wider than this container (see
  `f043bc7`). I rewrote one of my checks (the file chip) so it does not pin glyph widths, and read
  the rest for the same fault. I found none, but I could not run the runner.
- **Chromium only.** The WebKit finding (32) is fixed by reading, not by test.
- **The checkpoint commit `f12f57e`** is not mine and its message says "in progress". Its content
  is my work and is covered by the tip's gate.
- **The hero `$`**: in the Spend hero the dollar sign touches the label above it. Figma leaves 1px.
- **The contract and rules.md are not edited** (they live in the workspace repo). The conflicts are
  in `docs/04-patterns.md`, 15 rows dated 2026-11-14.

## 4. What remains open

For Sean to decide (each has a row in `docs/04-patterns.md`):

1. Hero unit: on the baseline (now) or on Figma's bottom edge.
2. Sans number roles: proportional as Figma (now) or tabular as contract section 2.
3. Code tile: 172 on the grid (now) or Figma's 170.
4. Code on an item: centred as drawn (now) or left in the value column.
5. Small phones in a browser (375x553, 360x560): side rail (now) or the phone layout.
6. Counts: `12` as decisions section 13 (now) or `012` as Figma.
7. Warpcore's 25 kB CSS budget: set it again, or cut the stylesheet further.

Not done:

- Demo differences I did not re-measure: Lockdown phone first rule (232 vs 240), Synapse phone
  section header and first rule, Synapse desktop content edge, activity rule, switcher overline and
  New skill button, Vale's composer position, and Warpcore's phone demo showing Tasks where Figma's
  first phone screen is Chat.
- The Spend frames draw the segmented bar 8 tall; `Progress` has only the 4px one. Not in the
  findings; seen in the fresh shots.
- Per-theme CSS files. `unicron-sources` needs a hand-written module list.
- The grouping ratio (space inside a group against space between two) is not gated.
- Lockdown and Synapse import `toast` from `sonner` today and must switch when they move to 1.0.
