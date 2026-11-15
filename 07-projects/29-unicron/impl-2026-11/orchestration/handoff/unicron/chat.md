# Hand-off: chat (Unicron 1.0, round 2)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-13. Worktree `/home/user/wt/unicron-chat`, branch
`wt/chat`, 7 commits on top of `5a7b148` (the tip of `claude/keen-ritchie-q2hgb2` after the round-1
fixes). Nothing pushed. Working tree clean._

```
0551990 Playground views for the chat area
3b094d7 AgentPrompt in the needs-you look: the safe answer solid and focused, keys by meaning, countdown as decisions 13 (contract 5.1b #44)
4ef6075 Restyle StatusOrb, IndicatorMark and RunTrace: live in secondary-live, needs-you outlined in its ink, square marks, counts as decisions 13
24fb576 Add Composer, ChatMessage, ArtifactCard and SummaryBlock (Figma 32:91, 32:103, 44:85; contract 5.1, 5.1a, 5.1b #46-#48)
452f5e7 Add CodeBlock, CopyButton and Prose (contract 5.1b #41, #42)
8fa083b Chat knobs and contrast recipes: the bubble's 300px cap, the composer's ten lines, StatusOrb and Indicator on the 1.0 roles
15e1db7 Icons: add stop--filled--alt, the square stop for the composer's Stop
```

## 1. State in one screen

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test` | **Passes** (exit 0, 46 s). Vitest 42 files / 553 tests (was 36 / 490). Contrast gate passes; my file adds 57 recipes and **no exception** (section 7). Lint: **2 warnings, down from 3** (`run-trace.tsx:97`, `agent-prompt.tsx:326`, both old; I removed the "refs during render" one) |
| Playground browser checks (`PW_PORT=4396 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium pnpm test:motion`) | **86 / 86**, including "every view mounts" for my 11 views and "no glass" |
| Geometry, measured in Chromium against Figma | Composer 48 tall, send 40 × 40 at 4 / 4 from the edge, field 16 in, `ui` 15/20, icon 20. Artifact Card 420 × 56, tile 40 at 8 / 8, text 12 after it, arrow 8 from the right, title 15 / 600, meta mono 12. Bubble 300 wide at most, padding 12 / 16, meta 4 above, body 16/24; agent body 17/28, meta in the live colour. Summary 108 tall, edge 2 × 108, text at 18, lines at 20 and 48: **all equal to the Figma nodes** (`32:91`, `44:85`, `32:96/100`, `53:2448`) |
| `pnpm ds:ratchet` | Not run (cannot run here). By hand: no `className` on a system component and no raw control in my views |

**Screenshots** (38, from the final build, `<view>__<theme>-<ground>__<w>x<h>.png`):
`/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2/chat/`
— views `composer`, `chat-message`, `artifact-card`, `summary-block`, `prose`, `code-block`,
`agent-prompt`, `run-trace`, `status-orb`, `indicator`, `chat` (all of them together, as Warpcore's
conversation column) in `warpcore / graphite` and `vale / stone` at 1440 × 900; the first eight and
`chat` also at 390 × 844.

## 2. What I built

All in `packages/ui/src/components/ui/` unless named. A test file sits beside each.

### Composer (`composer.tsx`, new, Figma 32:91, 5.1b #46)

| Prop | Values | Notes |
|---|---|---|
| `value` / `defaultValue` / `onValueChange` | string | Controlled or not. Uncontrolled clears itself after a send; controlled leaves that to the host |
| `onSend` | `(text) => void` | Button or send key. Not called while it cannot send |
| `placeholder`, `label` | string | `label` is the field's name, default "Message" |
| `sending` | boolean | Send keeps its name, `aria-busy`, spinner; nothing sends twice |
| `streaming`, `onStop`, `stopping` | | The button is **Stop** (`stop--filled--alt`); focus moves back to the field when Send turns into Stop under it; `stopping` keeps the name, busy |
| `waiting`, `onCancelWaiting` | | Offline: the button is a clock named "Waiting to send. Cancel" |
| `disabled`, `sendDisabled`, `disabledReason` | | Whole box off, or only sending off. With a reason: one visible line above the box, tied to the field and Send by `aria-describedby`, and both stay focusable (`aria-disabled`, read-only) per 5.1b #37 |
| `size` | `default`, `line` | `line` stays one line tall |
| `sendKey` | `enter` (default), `mod-enter`, `auto`, `none` | Shift+Enter makes a line. Never sends while an IME composes (`isComposing`, keyCode 229). `auto` = Enter with a fine pointer, button only on touch |
| `status`, `chips`, `attach`, `leadingAction` | ReactNode | Above the box: status strip, then chips (16 and 20 apart, Figma cw-04). Inside, before the field: attach, then a second leading action (Vale's expand) |
| `fieldRef`, `fieldProps` | | The textarea's ref and any other prop |

Look: raised, 1px hairline (inset), radius 2, `min-h-control`, padding 16 / 4 (4 / 4 with a leading
button), gap 8, `data-state` empty / typing / sending / streaming / waiting. The field grows with its
text to `--c-composer-max-lines` (10) lines and then scrolls (JS height via the CSSOM; no
`field-sizing`, which WebKit lacks). Focus draws Figma's 2px `primary-fill` inside border on the box,
as a Text Field. Exports: `Composer`, `composerCopy`, `ComposerProps`, `ComposerState`,
`ComposerSendKey`, `ComposerSize`.

### ChatMessage (`chat-message.tsx`, new, Figma 32:103, 5.1b #47)

| Prop | Values | Notes |
|---|---|---|
| `role` | `user`, `agent` | Figma's `Role` (the contract's name; it replaces the ARIA `role` prop, the element is an `article`) |
| `meta` | ReactNode | Overline. Label ink for the person, `secondary-live` for an agent. A part can be `ChatMessageMetaButton` (meta as a button; forwards its ref, works as a `PopoverTrigger` render) |
| `state` | `done`, `streaming`, `error` | |
| `phase`, `orb` | ReactNode, StatusOrb state | While streaming: an orb (default `working`) before the meta and ` // writing` after it |
| `endMarks` | ReactNode[] | After the body: `// cut off // stopped` |
| `error`, `retry` | ReactNode | A `critical-text` caption line and the retry slot, right aligned under a user's message |
| `actions` | ReactNode | A row under the message; with a fine pointer it shows on hover and focus, always on touch |

User: right aligned, bubble on raised with a hairline, 12 / 16 padding, `body`, `w-fit` up to
`--c-chat-bubble-max` (300). Agent: no bubble, full width, `response`. Streaming: the body is
`aria-busy`, an 8px live square follows the text, and one polite line says "Reply finished" when it
ends (never the text). Exports: `ChatMessage`, `ChatMessageMetaButton`, `chatMessageCopy`, types.

### ArtifactCard (`artifact-card.tsx`, new, Figma 44:85)

`icon` (default `code`), `title`, `meta`, `selected`, `href`, `render`, plus button props. A button
by default, a link with `href`, the host's link with `render` (Base UI `useRender`). Raised, hairline,
p 8, gap 12, tile 40 on `primary-soft` with the icon in `primary-text`, title `ui-emphasis` (one line,
ellipsis), meta `meta`, arrow in label ink. Hover and pressed are `state-hover` / `state-pressed` on a
layer under the content. `selected` = `primary-soft` + 2px `edge-l`, tile on raised, `aria-current`.

### SummaryBlock (`summary-block.tsx`, new, contract 5.1a + 5.1b #48)

`overline` (names the region), `lines`, `children`, `footer` (mono line), `caption`, `actions`,
`state` (`ready`, `loading`, `error`), `error`, `loadingLines` (3). A 2px `secondary-live` edge 16px
clear of a stack: overline in `secondary-live`, lines in `body` 4 apart (a list without markers).
Loading: a thinking StatusOrb before the overline, live-wash bars (`running-surface`), `aria-busy`.
Error: one `critical-text` line (`role="alert"`) and the actions; the edge stays live.

### Prose (`prose.tsx`, new, 5.1b #41) and CodeBlock + CopyButton (`code-block.tsx`, new, #42)

- `Prose variant="body" | "response"`: styles plain elements from roles only. h1 `lead`, h2–h3
  `subtitle`, h4–h6 and bold at the variant's size in the strong weight (5.1c C20, no 24th role);
  blocks 16 apart, a heading 32 after and 8 before its content; square list marks; links
  `primary-text` underlined; inline code `code-inline` in a raised hairline box; quotes behind a
  hairline; tables with overline heads over rule rows, scrolling sideways; `hr` a hairline.
- `CodeBlock`: `code` (always text), `label` (or `language`), `copy` (default on), `copyLabel`,
  `wrap`, `codeLabel`. A figure named by its label; header with the overline and a copy button; the
  code focusable (`role="group"`) and scrolling sideways.
- `CopyButton`: `text` (string or function), `label`, `copiedLabel`, `onCopied`, `onCopyError`. Ghost
  32px icon button; "Copied" and a check for `COPIED_FOR_MS` (2000, decisions §1), said once, no toast;
  "Couldn't copy" when the clipboard refuses.

### Restyled: StatusOrb, IndicatorMark, RunTrace, AgentPrompt

- **StatusOrb** (knobs re-declared in `chat.json`): live states `secondary-live`; still states label
  ink; failed `critical-text`; needs-you the yellow, and its square gets a 1px outline in the yellow's
  ink (`--c-status-orb-needs-you-edge`) so it reads on stone. Dots and halos are squares (the
  stylesheet's CSS, unchanged). Glyph states keep their Carbon glyphs.
- **IndicatorMark**: unread = 6px **ink** square (Figma's Unread mark), attention = the yellow square
  with an ink ring; badges are mono, unread inverted ink, attention yellow with an inset ink edge.
  Counts follow decisions §13: `07`, `14`, `99+` (was `9+`).
- **RunTrace**: mono meta lines; the running step and the live line's label in `secondary-live`;
  failures in `critical-text`; `//` between facts; the system focus ring (no `outline-none`); the 32px
  detail button no longer makes its row taller. Every behaviour and test kept.
- **AgentPrompt** (`security/agent-prompt.tsx`, 5.1b #44): the needs-you field (24 padding, 16 gap,
  overline, body in its ink, `on-needs-you` ring). The **safe** option is the one solid button
  (`needs-you`), the others text (`needs-you-text`), and it takes focus on arrival when nothing else
  holds focus (`autoFocus`, default true). An open question keeps its send button solid
  (`sendLabel`, default "Send"; Warpcore passes "Reply") with the text ways out in the same row.
  New props: `overline`, `more` (`// +1`), `autoFocus`, `sendLabel`; options gain `safe` and `key`.
  Keys go **by meaning**: an option's `key`; otherwise N = the safe option, Y = the first other one;
  1–9 by place. Defaults are now Deny (safe, N) then Allow once (Y), and Stop (safe, N) then
  Continue (Y). Countdown `MM:SS`, then `NN S` (decisions §13). Body six lines, then it scrolls.
  Long options are numbered row buttons that wrap. Answered: quiet (raised + hairline), the answer
  marked. Every old behaviour and test kept; pinned classes and formats updated (section 5).

### Knobs, recipes, views

- `packages/tokens/tokens/component/chat.json`: `--c-chat-bubble-max` 18.75rem, `--c-composer-max-lines`
  10; re-declares `status-orb.*` colours (+ new `needs-you-edge`) and `indicator.*` (dot 6px, colours,
  + new `attention-edge`). The build prints "re-declares" notes for these, as designed.
- `packages/tokens/scripts/recipes/chat.mjs`: 57 recipes, all pass (section 7).
- `packages/ui/src/icons/names.json`: added `stop--filled--alt` to `ui` (sorted); regenerated
  `data.gen.ts` and the codemod map's derived `_curated` list (`icons:build` writes it; `icons:check`
  requires it).
- Views in `apps/playground/src/views/`: `composer`, `chat-message`, `artifact-card`,
  `summary-block`, `prose`, `code-block`, `agent-prompt`, `run-trace`, `status-orb`, `indicator`,
  `chat`, and the shim `_chat-ui.ts` (section 3).

## 3. Exports to add to `packages/ui/src/index.ts` (integrator)

```ts
export * from "./components/ui/artifact-card"
export * from "./components/ui/chat-message"
export * from "./components/ui/code-block"
export * from "./components/ui/composer"
export * from "./components/ui/prose"
export * from "./components/ui/summary-block"
```

StatusOrb, Indicator, RunTrace and AgentPrompt are already exported. **Then:** in
`apps/playground/src/views/` change `from "./_chat-ui"` to `from "@unicron/ui"` in `composer`,
`chat-message`, `artifact-card`, `summary-block`, `prose`, `code-block`, `chat`, and delete
`_chat-ui.ts`. It exists only because the playground's typecheck maps `@unicron/ui` to `index.ts`,
which I may not edit; it re-exports the new files from source. Leaving it would count as look-alikes
for dsa.

## 4. Rows for `docs/03-components.md`

| Module | Exports | Family | Base |
|---|---|---|---|
| `composer` | `Composer` (`value`/`defaultValue`/`onValueChange`, `onSend`, `placeholder`, `label`, `sending`, `streaming` + `onStop` + `stopping`, `waiting` + `onCancelWaiting`, `disabled`, `sendDisabled`, `disabledReason`, `size`: default, line; `sendKey`: enter, mod-enter, auto, none; `status`, `chips`, `attach`, `leadingAction`, `fieldRef`, `fieldProps`), `composerCopy`, `ComposerProps`, `ComposerState`, `ComposerSendKey`, `ComposerSize` | Chat | form + textarea + Button |
| `chat-message` | `ChatMessage` (`role`: user, agent; `meta`, `state`: done, streaming, error; `phase`, `orb`, `endMarks`, `error`, `retry`, `actions`), `ChatMessageMetaButton`, `chatMessageCopy`, `ChatMessageRole`, `ChatMessageState`, `ChatMessageProps` | Chat | article |
| `artifact-card` | `ArtifactCard` (`icon`, `title`, `meta`, `selected`, `href`, `render`), `ArtifactCardProps` | Chat | button / a (useRender) |
| `summary-block` | `SummaryBlock` (`overline`, `lines`, `children`, `footer`, `caption`, `actions`, `state`: ready, loading, error; `error`, `loadingLines`), `summaryBlockCopy`, `SummaryBlockState`, `SummaryBlockProps` | Chat (model output) | section |
| `prose` | `Prose` (`variant`: body, response), `proseVariants`, `ProseVariant`, `ProseProps` | Content | div |
| `code-block` | `CodeBlock` (`code`, `label`, `language`, `copy`, `copyLabel`, `wrap`, `codeLabel`), `CopyButton` (`text`, `label`, `copiedLabel`, `onCopied`, `onCopyError`), `codeBlockCopy`, `copyButtonCopy`, `COPIED_FOR_MS` | Content, Action | figure + pre; IconButton |
| `status-orb` | as before; live = `secondary-live`, needs-you = the yellow with an ink outline, square marks | Agent | span |
| `indicator` | as before; square marks, unread in ink, counts `07` / `99+` | Agent | span |
| `run-trace` | as before; mono lines, live step in `secondary-live`, `//` separators | Agent | Collapsible |
| `security/agent-prompt` | as before + `overline`, `more`, `autoFocus`, `sendLabel`; options `safe`, `key`; the needs-you look | Agent | section |

For the conventions list: "A copy control shows Copied for 2 s and raises no toast: `CopyButton`."
"Model output is marked by `SummaryBlock` (or a ChatMessage from an agent), never by a sparkle."

## 5. What breaks for the apps (for the changeset)

- **AgentPrompt.** Looks like Needs You while it waits (yellow); answered it turns raised. The header
  icon is gone. Default options are now **Deny, Allow once** and **Stop, Continue** (safe first, solid);
  Y and N keep their meaning, but **digit 1 now answers the first option on screen, which is Deny**.
  `formatPromptCountdown` returns `01:05` / `45 S` (was `1:05` / `0:45`). On mount it moves focus to
  the safe answer when nothing has focus; pass `autoFocus={false}` to keep the old behaviour. The
  `--c-agent-prompt-edge*` knobs are no longer read.
- **IndicatorMark** counts read `07`, `14`, `99+` (was `7`, `9+`); unread is ink, not info blue;
  attention is the yellow with an ink outline; the dot is 6px (was 8).
- **StatusOrb** colours: running → the app's live colour, attention → the yellow, failed →
  `critical-text`, muted → label ink.
- **RunTrace**: `·` became `//`; the running label is in the live colour.

## 6. Decisions I made that no source states

1. **Empty composer: Send is off (50%).** Figma's only drawn state shows it at full strength; the
   contract says "disabled when empty". I followed the contract.
2. **Stop is a filled square** (`stop--filled--alt`, added to the curated set): Carbon's
   `stop--filled` is a round record-like mark.
3. **The composer's focus** is the Text Field's 2px `primary-fill` inside border on the whole box (the
   field itself opts out of the outer ring).
4. **Ten lines** before the field scrolls (knob). **Status strip 16 above the chips, chips 20 above the
   box** (Figma cw-04 / cw-01); the disabled reason sits 8 above the box, in the status position
   (Warpcore U-08 puts "No models connected." in the status slot).
5. **Streaming mark**: a still 8px live square after the text; the StatusOrb in the meta carries the
   motion (the one agent motion). With no text yet it sits alone on the body line.
6. **Message actions reserve their 32px row** even while hidden, so nothing jumps on hover. This adds
   36px under a message that has actions (visible in `chat__*`).
7. **End marks** are a separate overline line after the body (`// cut off`), not appended to the meta.
8. **Artifact Card open state**: soft fill + edge (contract §6.5) and the tile switches to the raised
   surface so it still reads as a tile; `aria-current="true"`.
9. **SummaryBlock**: lines are a list (`03 points` are items); bottom padding 8 to keep Figma's 108;
   loading uses the thinking orb and still live-wash bars, not Skeleton's generic pulse (Vale M5:
   "with the agent motion"); the edge stays live in the error state.
10. **Prose** uses Warpcore's heading map for both variants; tables scroll as `display: block`.
11. **CopyButton is a public export** (in `code-block.tsx`), reusable by DiffBlock and messages.
12. **AgentPrompt keys**: an option's `key` wins; else N = safe, Y = first other; digits by place.
    This is C15's per-option `key` (5.1c, c-parts lane), built here because #44's "keep its keyboard
    answers by meaning" needs it once the safe answer moves first. `layout="inline"` is **not** built.
13. **AgentPrompt buttons are M (40)**, as Needs You; long-option rows are the component's own
    buttons (the old `Item` rows were drawn for a card, not the yellow).
14. **The yellow's ink outline is drawn on both grounds** (it only shows on stone; on graphite it is
    ink on ink).
15. **Contrast recipes do not re-measure core pairs** (section 7).

## 7. Contrast

My 57 recipes all pass. The Figma pairs these parts paint that miss their floor are already measured
by the core table and reported there as named exceptions, so I did not measure them twice: a second
copy needs a row in `SUMMARY` inside `contrast.mjs` (tokens-owned) and in `docs/02-tokens.md`, which I
may not edit. The header of `recipes/chat.mjs` lists each such pair with the core recipe that holds
it: `label-raised` (placeholder, card meta, code label, answered overline), `field-focus-raised`
(composer focus), `live-raised`, `critical-text-raised`, `primary-text-soft` (the card's tile),
`body-soft` / `label-soft` / `primary-text-raised` / `primary-edge-soft` (open card, answered row),
the hover/pressed rows (`label-raised-hover`, `body-raised-pressed`, …) and `needs-you-fill-*`. The
yellow marks are measured per ground: the yellow square on graphite, the ink outline on stone; both
pass by a wide margin. I removed the Artifact Card's own hover knobs for this reason: it now paints
the state roles themselves, so it is exactly the core's pair.

## 8. Requests to other owners

| Owner | Request |
|---|---|
| **integrator** | Section 3 (index.ts lines, the views' imports, delete `_chat-ui.ts`). Delete from `component.json` the knobs `chat.json` re-declares (`status-orb.*` colours, `indicator.*`), and `agent-prompt.edge`, `edge-color`, `edge-answered` (no longer read). Union `names.json` (`stop--filled--alt` in `ui`) and run `pnpm --filter @unicron/ui icons:build`. Update `docs/specs/security/agent-prompt.md` (anatomy, states, keys by meaning, tokens) and add section 4's rows. Changeset notes: section 5 |
| **tokens** | `contrast.mjs` requires a `SUMMARY` row for every exception, so an area file cannot list its own Figma-value exception without editing a tokens file. Consider letting a recipe file export its summary rows |
| **styles** | `shots.mjs` full-page capture of a phone size loses the touch emulation for `pointer:` media: in my 390 shots the message actions are hidden and AgentPrompt's key hints show, as on a desktop. A clipped capture of the same page shows them right (checked). The StatusOrb/Indicator CSS in the stylesheet still works as is; the needs-you ink outline lives in the components |
| **primitives** | AgentPrompt's reply field is the legacy `Textarea`; switch it to `TextField multiline` when that lands (or tell the integrator and I will). The legacy Textarea keeps `outline-none` + its own ring |
| **c-parts lane (5.1c)** | C14 `ArtifactCard state="writing"`: `meta` is already a ReactNode, so the prop only needs to put a `StatusOrb` before it and colour it live. C15: per-option `key` is done; `layout="inline"` remains (today a phone still opens the sheet). C20 is done in Prose |
| **data-a** | `DiffBlock` copy: reuse `CopyButton`. Vale's suggested replies want a `ListRow` button row inside `SummaryBlock` children |
| **shell-chrome, data-a** | The Composer's `status` slot takes `Accessory`, and `chips` takes `FilterChip` (C13 trigger kind for the model chip); my views use plain stand-ins |

## 9. Not done, or not verified

- Not built: AgentPrompt `layout="inline"` (C15, c-parts), ArtifactCard `state="writing"` (C14,
  c-parts), timed countdown announcements (Warpcore: at 5 and 1 minutes; Synapse: 60, 30, 10 s).
- Not checked: WebKit / Safari, Firefox, real phones, a real IME (simulated events only), screen
  readers, forced colours. `pnpm ds:ratchet` not run.
- Motion judged from stills only: the square "working" ring that turns, the needs-you pulse.
- Phone screenshots: see the styles request above (pointer media in full-page captures).
- Everything beyond the drawn empty Composer, the two Chat Message roles, the default Artifact Card
  and Vale's summary is a proposal from the contract's states, not a Figma frame.

## 10. Questions for Sean

1. Empty composer: Send off (built, contract) or at full strength (Figma's frame)?
2. StatusOrb glyph states (queued, paused, done, stopped, failed) are round Carbon glyphs beside
   square marks. Switch them to square glyphs (`checkbox--checked--filled`, `stop--filled--alt`, …)?
3. Hidden message actions keep their row (no jump) at the cost of 36px under each message. Keep, or
   overlay them on hover?
4. AgentPrompt's default words: "Deny" and "Allow once" (was "Allow" and "Deny"), safe first.
5. The countdown shows the time only (`QUESTION // 28:14`); Warpcore's brief writes "denies in 28:14".
   Should the words be part of the overline?
