# Warpcore C5: Models (providers, U-22, D12's Models section)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane C, worktree `/home/user/wt/warpcore-docs`, branch `wt/warpcore-docs`, port 5491 (artifact host 5492). Replaces the 2026-11-14 "BLOCKED" note of the same name._

- **Commit** on `wt/warpcore-docs` (on C4's `0045a4a`): `a732e2d`. **Not pushed.**
- **Checks:** every step of `pnpm check` green, run step by step after two full runs failed only on timing tests in files this slice never touches (machine load 15 to 24 from the other lanes). See Verification.
- **Pictures for Sean:** in `shots/built/warpcore/` (drawn `settings--page__desktop__*`; undrawn `settings--{models,models-read-only,openrouter-failed,provider-connect,provider-connected,provider-openrouter,provider-disconnect,add-endpoint}__{phone,desktop}__*`), plus the lane's re-take of `docs--` and `settings--`. Agents' 1x pictures (phone, desktop, medium) in `shots/after/warpcore/c5/`.

## Built, screen by screen

Code: `apps/web/src/settings/models/` (the old `settings/provider-settings.tsx`, 489 lines, moved here and split): `provider-settings.tsx` (the section, and the phone's pushed screen), `provider-detail.tsx` (the detail), `add-endpoint.tsx`, `providers-store.ts` (the list the server last sent, shared by the section, the phone screen and the phone's Settings rows; never a key), `words.ts`.

| Screen (Sean name) | What it is |
|---|---|
| `settings--page` (drawn, Desktop 12 `38:4041`, desktop) | C4's frame with Models open beside the list: section head "Models" + its line (frame), then the section below. The drawn Agents group became this section (as U-21 says). |
| `settings--models` (U-22) | Caption "Your messages go to the provider that answers." `SectionHeader` **Providers** with count. One `ListRow` per provider: the label as written; meta `Free // general, coding // gpt-oss-120b`, one alias group and model per model, then `// Rate-limited`; `detail` "May train on prompts. Tasks never use it." only when it trains; a status `Badge` (Connected = success tone, Not connected = neutral). The row is a button named "Manage Groq" / "Connect Groq" and pushes `/settings/models/<id>`. **Removed** with count, only when something was removed, one row each with **Add back** (named "Add Groq back"). Under the lists: secondary **Add endpoint** and ghost **Restore defaults** (working state `loading`); a failed one shows one critical line in the server's words. Loading: three skeleton rows. Failed with nothing: `EmptyState tone="critical"` "Couldn't load the providers." with the server's words and **Try again**; failed over a last good list: critical `Banner` + Try again. |
| `settings--models-read-only` | `canEdit` false: the caption "Only owners can change providers.", rows named by the label alone, no Removed, no Add endpoint or Restore defaults. A row opens the detail read only (Status, Plan, the "May train" line, its models; the same caption; no footer, the close button only). |
| `settings--provider-connect` | Not connected, with a key. Desktop and medium: `AdaptiveDialog` form size, overline `Models // Free`, title the name. **Account ID** (only when needed; helper "32 characters, 0 to 9 and a to f.", an error at 32 characters that aren't hex), `SecretField` "<name> API key" with "Get a key from <name>" (new tab, noopener). Its models read only (`SectionHeader` Models + one `FieldRow` per alias). **Connect** primary, `loading` while the key is checked (keeps its label), off with a visible reason ("Needs a Groq API key." / "Needs an account ID: 32 characters, 0 to 9 and a to f."). A refused key stays in the box with the server's words under it. Footer: critical-text **Remove** at the left, **Cancel**, **Connect**. Phone: a pushed screen at the same address (shell `DetailChrome`: Back "Back to Models"), `AppFramePageHead` overline + name, Connect a full-width Button in the body, Remove at the end. |
| `settings--provider-openrouter` | OpenRouter not connected: the line "You approve on OpenRouter's site and come straight back.", primary **Sign in with OpenRouter** (full width in the body on a phone), ghost **Paste a key**, which reveals the key field and makes Connect the primary. |
| `settings--provider-connected` | `FieldRow`s **Status** Connected with **Disconnect**; **Key** "Saved. Never shown again." with **Replace key** (reveals the key fields; the key is sent on Save) or **Sign in again** for OpenRouter; **Plan** as single-choice `FilterChipGroup` Free / Paid only when both exist, applied at once and silently (a failure puts the old plan back with one critical line). Then `TextField`s **Name** (60) and one per alias, placeholder "Off" (emptied = off). **Save** primary: with nothing changed it just closes; it sends only what changed. Phone: Save is the primary `FloatButton` `checkmark` at the top right. |
| `settings--provider-disconnect` | `ConfirmDialog` "Disconnect OpenRouter?" "Its key is dropped and can't be shown again. Connect it again with a key." Cancel (focused) / **Disconnect** (destructive). After it the detail closes and the row says Not connected; no toast. Remove asks the same way: "Remove Groq?" "Its key goes too. You can add it back later." (a custom endpoint: "Its key goes too."). |
| `settings--add-endpoint` | `AdaptiveDialog` form size, title "Add endpoint" (a full-height sheet on a phone: see Left out). **Name**, **Base URL** (starts `https://`), **API key (optional)** `SecretField`, one field per alias ("Model ID, or empty"), `ToggleRow`s **May train on prompts** (on; "Tasks won't use it while this is on.") and **Allow local network** (off; "For a server on your LAN or Tailscale."). **Add** off with "Needs a name, an http or https address, and one model.", `loading` while it works. |
| `settings--openrouter-failed` | Back from OpenRouter with `?signin=failed` (or the old `?settings=providers&signin=failed`): a critical `Banner` "OpenRouter sign-in didn't finish." with **Try again** (starts the sign-in again; a failure adds the server's words). `?signin=connected` raises the toast "Connected OpenRouter" once (F7's `useToast`). |

Every detail and form: closing with a typed key or changed fields (Escape, the scrim, the close button, the phone's Back) asks `ConfirmDialog` "Discard changes?" (Discard / Keep editing, focus on Keep editing); Cancel discards. The key is cleared on every close; nothing goes to storage. Closing returns focus to the row it was opened from (or to Add endpoint). An address for a provider that isn't listed goes back to `/settings/models` in place.

Also: C4's phone Models rows already pushed `/settings/models/<id>`; they now land on the pushed screen. The Models nav count and those rows read the shared store (one GET where there were two). `settings-page.tsx` no longer keeps the models exception: the frame's heading takes focus on `/settings/models` too, except when a provider's detail is open. Help: `docs/help/providers.md` rewritten to the new words (Models, rows, the detail, Discard).

## Left out, and why

- **Add endpoint on a phone is a full-height sheet, not a pushed screen**: it has no address (route.ts is frozen, F3), same call as C4's Add source. The form, Discard rule and keys are the same.
- **"Change name and models"** (a ghost text button in the not-connected detail) is not in the brief. Today any provider can be renamed or re-mapped before it's connected; without it that would become unreachable. It switches the detail to the Name and alias fields with Save. Question 2.
- **OpenRouter connected: Replace key** is not offered beside Sign in again (brief: "or"). Disconnect then Paste a key reaches it. Today both showed.
- **Alias fields are not in mono**: `TextField` has no mono option (gap 1).
- The first draft's help link (wish 15): left out as the brief says.

## Unicron gaps

1. **`TextField` has no mono value style.** Alias model IDs, Account ID and Base URL should be in mono (U-22). Screens: `settings--provider-connected`, `settings--provider-connect`, `settings--add-endpoint`.
2. **`AdaptiveDialog` footer has no start slot.** The brief puts Remove at the footer's left; the app wraps it in a plain `<span class="mr-auto">`. Screens: `settings--provider-connect`, `settings--provider-connected`.
3. **`ListRow`'s main control takes its name from the title only.** The app passes `mainRender={<span aria-label="Manage Groq" />}` so the row says what it does; a `label` prop would be cleaner. Screen: `settings--models`.
4. **Text buttons (ghost) sit 12 px in from the column's edge** ("Paste a key", "Change name and models", "Remove" on the phone screen), so they don't line up with the fields above. A flush text-button size would fix it. Screens: the phone `settings--provider-*`.
5. **`AppFrameInset` (and the shell's main) don't stretch a pushed screen that isn't a frame part**: the phone screen sits in an `AppFrameColumn` to get the full width and the head's top inset. Not a bug, worth a line in the docs.
6. **Nested `ConfirmDialog` inside an `AdaptiveDialog` stays in the parent's DOM while it closes**, so a locator for the parent's "Remove" matched the closing confirm's too (tests wait for it to go). Low priority.

## Questions for Sean

1. The Connected badge in the success tone (green). Alternative: neutral for both, the word only.
2. "Change name and models" in the not-connected detail (kept so nothing becomes unreachable), or drop renaming until a provider is connected.
3. Add endpoint on a phone: a full-height sheet (built) or a pushed screen with its own address (needs a route).
4. Standing: the docs address question (one-doc read vs the `?chat=` link).

## Tests

- `src/settings/models/provider-settings.test.tsx` (moved with the code): 15 tests — rows, meta, badge, names, Removed; read only; account ID and the Connect reasons; refused key stays; OpenRouter sign-in first and Paste a key; plan in one tap; only what changed on Save; Save with nothing changed closes; Disconnect asks with focus on Cancel; Remove asks; Discard asks and the key is never stored; Add endpoint (may-train, public-only); Restore defaults and Add back; failed load and Try again; an unknown address goes back to the list.
- `e2e/providers.e2e.ts` (lane C): rewritten for the list + detail: masked key, never shown again, focus back on the row; the key is never kept (storage, URL, page) and Discard asks with focus on Keep editing; refused key; Remove and Disconnect ask with focus on Cancel, no toast after Disconnect; Save; OpenRouter comes back to `/settings/models` with the toast and a clean address; Paste a key; the failed sign-in banner; read only; failed load; a deep link opens the detail and Escape returns with focus on the row; Add endpoint defaults and its key gone after Discard; phone pushed screen (full-width Connect, axe, Back, Save); fit and axe at iPhone, sideways, folded Duo, laptop.
- `e2e/settings.e2e.ts` (lane C): Models' frame heading instead of "Model providers".

### Other owners' tests changed (forced by this slice; the integrator resolves)

- `e2e/routes.e2e.ts` (foundation): the Models heading is "Models" (`exact`) in 4 places, was "Model providers"; `/settings/models/openrouter` now opens a dialog named OpenRouter (`layer: "OpenRouter"`, so Escape closes it before the frame is checked); the old sign-in address shows the toast "Connected OpenRouter" (was a status line "OpenRouter connected.").
- `e2e/conversation.e2e.ts` (lane B): one locator, the heading "Models" (`exact`).
- `e2e/auto-alias.e2e.ts` (lane B): the settings helper's heading is "Models"; connecting OpenRouter happens in its dialog (3 lines). If lane B changed these files, keep B's and apply the same locator changes.

## Not verified

- CI (nothing pushed). Windows.
- The real OpenRouter sign-in and a real gateway (fake API only).
- The DSA ratchet's own tool: `lookalikes.cjs` printed no look-alikes (baseline 0); `className` on Unicron parts counted by reading: none added (the Remove wrapper is a plain `span`).

## Verification

All from `/home/user/wt/warpcore-docs` with `WARPCORE_E2E_PORT=5491` (5491 and 5492 free when checked; every server was Playwright's own and stopped with it; free again at the end). Logs in `$SP/wc/`.

| Command | Result |
|---|---|
| `vitest run src/settings` | 37 of 37 (15 in the Models file) |
| build + `playwright test e2e/providers.e2e.ts e2e/settings.e2e.ts e2e/auto-alias.e2e.ts e2e/routes.e2e.ts e2e/conversation.e2e.ts` | all green after the two fixes (a strict locator in the Remove test, the phone screen's width) |
| `pnpm check > c5-check.log` / `c5-check2.log` | exit=1 both times, only timing failures under load in untouched files: lane B's `conversation.test.tsx` (one "reading back" test; 32 of 32 alone) and API hook timeouts (`Hook timed out in 10000ms` in monitor/pause, monitor/work, tasks, and a docs search test; 636 of 637 with 1 skipped when run with `--no-file-parallelism`) |
| Steps one by one (`c5-steps.log`) | typecheck 0, lint:tokens 0, web tests 0, API tests `--no-file-parallelism` 0, other packages 0, manifest 0, build 0, perf:bundle 0 (initial JS 366.5/369.5, CSS 38.3/38.5, lazy 438.1/451.5, total 2270.1/2319.5; no budget raised), ds:ratchet 0 (classNameOverrides 1 of 2, lookAlikes 0/0) |
| `pnpm a11y` (`c5-a11y.log`) | 543 of 544; the one is `perf.e2e.ts` mid-range phone `readyMs` 4783/4650 at load ~20 (failed once more alone at that load, then **passed** alone at 4388) |
| `pnpm shots --out shots/after/warpcore/c5 -g settings` | 78 of 78 (phone, desktop, medium; both grounds), looked at |
| `SHOTS_SEAN_OUT=$SP/shots/built/warpcore pnpm shots --sean -g 'docs\|canvas\|doc-new\|settings' --grep-invert settings-spend` | 128 of 128: the lane's re-take (every docs and settings Sean picture), looked at: the desktop `settings--page` beside `desktop-12-settings.png` (same head, the Agents group is now the Models section beside the section list as U-21 says; Budget, Review and Notifications left the page as U-21 says), the detail states, the confirm, Add endpoint, read only, the failed sign-in, and the phone page (two connected providers now, from the richer world). |

## rules.md §12 self-check

- One primary per layer: the detail has Connect, Sign in with OpenRouter, or Save (one at a time; Paste a key swaps Sign in for Connect); Add endpoint has Add; the confirms have their verb; the section has none (Add endpoint is secondary). On the phone screen: Connect / Sign in in the body or the Save checkmark, never two.
- No live colour, no yellow. The success badge is not live colour.
- Spacing from the scale (gap-2/4/5/8, pt-4/6, pb-2/8); type roles (`type-caption`, `type-body`); colour from roles (`text-text-secondary`, `text-critical-text`); no literals; no `className` on a Unicron part; layout wrappers are plain elements.
- Words: sentence case in code; names kept exactly (Connect, Disconnect, Replace key, Paste a key, Sign in with OpenRouter, Sign in again, Restore defaults, Try again).
- Disabled controls keep focus and show their reason (Button `disabledReason`); working buttons keep their label (`loading`).
