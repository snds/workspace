# Warpcore B3: the composer, the new chat and the model picker

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane B, slice B3, on Unicron 1.0.0-pre.2. Worktree `/home/user/wt/warpcore-chat`, branch `wt/warpcore-chat`, port 5391 (artifact host 5392). Replaces the "BLOCKED" note of 2026-11-14 at this path. For B4 to B6, the integrator, and Sean._

## Summary

- **Built.** Brief U-08 (the composer's chips and the model picker), U-26's new-chat rows (the new chat and the no-model state), and the drawn frames Mobile 02 `37:110`, Desktop 08 `38:3108`, Mobile 03 `37:178` (built as the model picker sheet) and Chat workspace 07 `45:4250` (built as the model picker popover above the chip).
- **Commit:** `5294110` on `wt/warpcore-chat` (on B2's `fa6e675`). **Not pushed.**
- **Checks:** every step green on its own (Verification). The one-command `pnpm check` exited 1 only on the API hook timeouts B1 and B2 also saw (monitor, pause, work, tasks; files this slice does not touch; they pass with `--no-file-parallelism`) and one load-timed web unit test that passes alone.
- **No pictures for Sean** (as the slice says: B4 sends the phone ones once the chat head is final, B6 the desktop ones once the list column is). Builders' pictures: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/warpcore/b3/`.

## Built, screen by screen

### The composer (`chat/conversation.tsx`, `MessageBox`, on Unicron's `Composer`, #46)

| State | What shows |
|---|---|
| Empty | Placeholder "Ask anything", name **Message**, **Send** at full strength but `aria-disabled` (Unicron's resting state) |
| Typing | Grows to Unicron's `--c-composer-max-lines`, then scrolls inside itself |
| A reply | **Stop**; `loading` (busy, keeps its name) while it stops |
| Waiting to send (offline) | The `time` button **Waiting to send. Cancel**; the status slot says "Sends when you're back online." (cloud-offline icon) and that line describes the button |
| No alias | Send off (`sendDisabled`), the reason line above the box: "No models connected." and a text **Connect** to `/settings/models`, tied to the field and Send by `aria-describedby`. In a work chat with models but none local: "No model on this server answers work chats." |
| Short screens | `size="line"`: one line; no chips row |

- Enter sends, Shift+Enter makes a line; on a coarse pointer only the button sends (`sendKey="none"`), as before.
- B2's strip (finished task, new activity) moved into the composer's `status` slot; on a short screen it stays compact beside the box.
- Drafts: unchanged (`drafts.ts`, per chat, kept on the device), so they survive a reload, a rotation and a fold; tested again in `shell-columns.e2e.ts`.

### The new chat (Mobile 02, Desktop 08; U-26)

- Empty State's parts (`EmptyHeader`, `EmptyOverline`, `EmptyTitle` holding an `h2`, `EmptyDescription`), flush with the composer's left edge: overline `Chat // new`, "What's next?", "Ask anything. Tasks and docs you start here stay with this chat.", then the chips. The drawn `02 of 03 online` and "Chats attach to a task" are left out.
- Desktop and medium: the words end just above the middle and the composer starts at the middle (the centred hero); it settles at the bottom with the first message (animated, kept from today's code). Phone: the words at the top, the composer on the bottom row.
- No head of its own beside the list (the words are the head); where the list is hidden, a lone **Show chats** float button stays. On a phone today's bar stays (B4), its title now "New chat".
- Short screens: the body line hides; title, chips and composer stay.
- **No model** (`modelCount === 0`): in place of the words, `Models // 00 connected`, "Connect a model.", for an owner (`GET /api/providers` `canEdit`, read only then) "Your desktop's, or a provider's. Nothing answers until one is connected." and a secondary **Connect**; for anyone else "Ask an owner to connect one." and no button. Send is off with its line in both.

### Chips (`chat/model-picker.tsx`, was `alias-picker.tsx`)

| Where | Chips |
|---|---|
| New chat, every width | Four choices or fewer: a single-choice `FilterChipGroup` "Who answers" (radio semantics), **Auto** (reads `Auto // General`, `Auto // Coding` as the person types), then each alias; it scrolls sideways on a narrow screen, with **Work** after it. Five or more: one model chip that opens the picker, then **Work**. |
| Work | `FilterChip` toggle, `portfolio` icon (Carbon's match for Material `work`), `aria-pressed`, the active look (inverted ink). On: cloud aliases leave the choices (the code's rule) and a choice that left falls back to Auto. Gone once the chat exists; the head's overline says `Work`. |
| A chat, desktop and medium | In the composer's chips slot: the model chip (`chevron--down`, `General` or `Auto // General`), then the repository of the chat's newest task (`snds/lockdown // main`) as a `kind="button"` chip that opens the context panel on **Envs** (beside: `ask("show")` and focus on the tab; medium: the sheet). |
| A chat, phone and short | No chips row (two bars at the bottom). Until B4's Chat sheet carries "Who answers", the model chip sits in today's phone bar so the picker stays reachable. |

The choice is kept in `warpcore.aliasChoice` (unchanged code).

### The picker ("Who answers")

- `AdaptivePopover`: on desktop and medium a popover above the chip, start-aligned, `PopoverHeader` overline `Chat // alias`, title "Who answers"; on a phone the drawn bottom sheet with the Sheet Header and close button.
- Rows: compact `ListRow`s in a `ul` named "Who answers": **Auto** with "Coding for code, files or errors. General otherwise."; each alias with meta `qwen3.6:35b // $0.42 today` (spend only when `GET /api/spend` lists the alias) and detail "Everyday questions and first drafts. Then qwen/qwen3.6-35b-a3b, claude-haiku-5-5." The chosen row is `selected` (soft fill, edge, `aria-current`) with status `Selected`. No Online or Offline.
- Keys: opens with focus on the chosen row; ↑ ↓ (wrapping), Home, End; a letter jumps to the next row starting with it; Enter picks and closes (focus back on the chip); Escape closes. The old "Find an alias" field is gone.
- No menu scrim (see gaps 1 and 2).

## Words changed (brief 5.1), with their tests

"No models are connected yet." / "Connect one" → "No models connected." / **Connect**; "New conversation" (phone bar title) → "New chat"; the alias button "Alias: … Change alias." → the model chip, named by what it shows; "Work conversation" → **Work**; "Fallback: a, then b" → "Then a, b." Names kept: **Message**, **Send**, **Stop**, **Waiting to send. Cancel**, **Connect**. Left for B6: the list's "New conversation" button and "Untitled conversation".

## Left out, and why

1. **Environment chips and the environment picker** as drawn (Machines, Repository, Connections): no data (U-08, question 13). The drawn row holds the model and repository chips instead.
2. **The 420 px popover width.** The popover uses `--c-popover-width`, which `app-extension.css` (F2, then lane C; frozen for lane B) sets app-wide to 24rem (384). **Request to lane C / integrator:** a 26.25rem knob for this picker (or raise the app value).
3. **The 32 % menu scrim** (rules 8.13): Unicron's scrim made no difference to the defect below and the picker reads fine without it; left off until gap 1 is fixed.
4. **A pressed wash on the model chip while the picker is open** (gap 1).
5. **The phone's "Who answers" in the Chat sheet** (B4). Interim: the chip in today's phone bar.

## Unicron gaps

1. **FilterChip `kind="trigger"` fails contrast on stone while open.** It keeps `aria-expanded:bg-state-pressed` under `text-label`: #67696e on #d9dadf, **3.93:1** (11 px; axe serious). Warpcore uses `kind="button"` with its own `chevron--down` inside the label while this stands; Base UI still sets `aria-haspopup="dialog"` and `aria-expanded`. Switch back to `kind="trigger"` when fixed. Screen: the model chip (CW07, D07, Mobile 03).
2. **Every FilterChip's hover wash fails the same way on stone** (label ink on `state-hover`). The axe test opens the picker from the keyboard so the pointer's wash isn't measured; a person hovering a chip still sees 3.9:1-ish text. Screens: every chip row.
3. **`Composer` gives the waiting button no description.** The waiting line belongs in `status`, but nothing ties it to the clock button; Warpcore sets `aria-describedby` on `[data-action=waiting]` from an effect. Ask: tie `status` (or a `waitingReason` prop) to that button. Screen: waiting to send.
4. **No way to size one popover.** `AdaptivePopover` takes no width and its `className` is a DSA override; a `size` or `width` prop (as menus have) would give the picker its 420. Screen: CW07.
5. **`AdaptivePopover` opens on its first control, not the chosen one.** Warpcore moves focus to the selected row two frames after it opens. Ask: `initialFocus` on `AdaptivePopover`. Screen: the picker.
6. **`EmptyState` has no heading and pads itself 16 px.** The new chat needs an `h2` (tests and screen readers find "What's next?") and an edge flush with the composer; Warpcore composes `EmptyHeader` and its parts instead. Ask: a `headingLevel` prop and a `flush` variant.

## For the integrator and other lanes

- **Foundation-owned files, locators forced by this slice:** `e2e/routes.e2e.ts` (two tests: "Connect one" → the composer reason's **Connect**; the alias button and "Find an alias" → `[data-model-picker]` and the list "Who answers"); `e2e/form-factors.e2e.ts:522` (`form` → `[data-chat-composer]`, the composer's foot; the padding moved out of the form). `e2e/phone-chat-frame.e2e.ts` (owner unnamed in the lane map; F-era): its two footings selectors → `[data-chat-composer]`, and the drag spot between the alias button and Send → the composer box's left edge.
- **Lane-B files outside this slice's list:** `e2e/keyboard.e2e.ts` unchanged and passing (the waiting description is kept).
- **`[data-chat-composer]`** marks the composer's wrapper (and its room below) for tests; keep it if the phone chrome moves.
- **Scenes** (`e2e/shots/scenes/chat.ts`): `new-conversation` (screen `new`, now with medium and short), `alias-picker` (screen `model-picker`, opened from the OPAQUE chat: popover on desktop and medium, sheet on a phone), and new: `chat--new-typing` (drawn; Auto // Coding), `chat--new-work`, `chat--new-trigger` (five choices), `chat--model-picker-new`, `chat--composer-waiting`, `chat--no-model`, `chat--no-model-viewer`. World (`world/chat.ts`): `FIVE_CHOICES`, `NO_MODELS`. The waiting scene blocks `/api/health`, because the stand-in answers the app's probe even offline. Run with `-g 'new-conversation|alias-picker|chat--new|chat--model-picker|chat--composer|chat--no-model'` (the verify's pattern misses the two kept names).
- **Who sends Sean what:** B4 the phone pictures of these scenes, B6 the desktop ones (`chat--new*`, `alias-picker`, `chat--model-picker-new`, `chat--composer-waiting`, `chat--no-model*`). The new chat shows the shell's needs-you block above it on desktop (F7): after-merge for that block.

## Questions for Sean

1. **The model chip in a chat on desktop** sits in the drawn environment row (question 13 in the brief). Fine, or move it to the head?
2. **Two Connect buttons for an owner with no model** (the empty state's and the Send line's), as the brief says. Keep both, or only the empty state's?
3. **No menu scrim behind the picker** until Unicron's trigger contrast is fixed. Fine meanwhile?
4. **The picker's overline** `Chat // alias` (the drawn `Chat // agent`, with question 18's word).

## Tests

- **Unit:** `src/chat/model-picker.test.ts` (new): chip words, the detail line with fallbacks, the repository chip. `src/chat/conversation.test.tsx`: waits on the Auto chip; Send's resting `aria-disabled`; chips in a new chat remembered across a remount; no model: the empty state for someone who isn't an owner, Send's description, Connect to `/settings/models`.
- **auto-alias.e2e.ts:** rewritten for the chips; new: four chips or a trigger; Work's `aria-pressed` and active look; the picker's keyboard path; the fallback note in the picker (moved in by F1).
- **conversation.e2e.ts:** axe on the picker (four widths, both grounds; opened by keys) and on the new chat; the picker's model, spend, fallback and chosen row, above its chip; the repository chip opening Envs; the phone sheet and no chips row; no model: the empty state, Send off with its line, axe, Connect to Settings.
- **list-data.e2e.ts:** a work chat created as work, Strongest off the choices, Work gone after.
- **shell-columns.e2e.ts:** the composer centred, then at the bottom with focus kept after the first message; drafts per chat; the sideways phone's heading "New chat".
- **offline.e2e.ts:** unchanged, passes.

## Verification

All from `/home/user/wt/warpcore-chat`, `WARPCORE_E2E_PORT=5391` (5391 and 5392 free before; every server was Playwright's own, stopped with its run). Logs in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/wc/b3-*`.

| Check | Result |
|---|---|
| `vitest run src/chat` | 152 of 152 (`b3-unit.log`) |
| The slice's browser files (auto-alias, offline, conversation, list-data, shell-columns, phone-chat-frame) | 118 of 118; then keyboard, form-factors, routes, offline, phone-chat-frame, shell-columns 186 of 186 after the waiting description and the three foundation locators (`b3-e2e3.log`) |
| `pnpm check > wc/b3-check.log` | exit=1: API hook timeouts (monitor, pause, work, tasks) and one web timing test ("keeps what was read back when the newest page refreshes", 5.2 s at load 17 to 21), as B1 and B2 |
| Steps one by one (`b3-steps.log`, then `b3-steps2.log` on the final code) | typecheck 0, lint:tokens 0, web unit 0, API tests `--no-file-parallelism` 0, other packages 0, manifest 0, build 0, perf:bundle 0, ds:ratchet 0 (no growth), **a11y: 553 of 554**; the one is `perf.e2e.ts` mid-range phone (readyMs 4729/4650, lcpMs 4380/4340 alone at load 17). B2's tree, built and run the same minute, failed it worse (readyMs 4908, lcpMs 4776): machine load, as B1 and B2 reported |
| perf:bundle | initial JS 341.8 of 367.5, CSS 37.2 of 38.5, largest lazy 438.1, total 2272.1 of 2319.5. No budget raised |
| Look-alike script | 0 (baseline 0) |
| className on a Unicron part | none added, by reading; plain wrappers and spans only; ds:ratchet 0 (no growth) |
| Pictures | `pnpm shots --out shots/after/warpcore/b3 -g …`: 64 of 64 (the waiting scene twice more, 6 of 6 each, after it was made to cut the stand-in off) at phone, desktop, medium (and short for the new chat), both grounds |
| Looked at | `new-conversation-phone-*` beside `mobile-02-chat-new.png`: overline, title, body, chips at 16/12 px from the edge, composer above the bottom row; differences: today's phone bar (B4), the shell's yellow strip, Work after the chips, no `02 of 03 online`. `new-conversation-desktop-*` beside `desktop-08-chat-new.png`: the same left edge for words, chips and composer; differences: centred hero (U-08), the shell's needs-you block. `alias-picker-phone-light` beside `stone-mobile-03-chat-agent-sheet.png`: `CHAT // ALIAS`, "Who answers", close, Auto selected with the edge, rows with meta and detail. `alias-picker-desktop-dark` beside `cw-07-environment-picker.png`: popover above the chip, start-aligned, header without a close button, no second anchor chip; 384 wide (gap 4). `chat--no-model*`, `chat--composer-waiting*`, `chat--new-trigger*` in both grounds. |
| rules.md §12 by eye | one primary per screen (Send) beside the shell's top-bar button; with the picker open its layer has none; chips 24 under the body, 20 above the box (Composer); words, chips and box on one edge; live ink only on reply metas; one yellow shape (the shell's); no glass, gradient or blur |

## Not verified

- CI on GitHub (nothing pushed); `perf.e2e.ts` on an idle machine.
- Real devices and screen readers (Chromium's touch emulation only).
- The integrator's run with lane A's and C's real seams.
