# Hand-off: security (Unicron 1.0, round 2)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-13. Worktree `/home/user/wt/unicron-security`, branch `wt/security`, 4 commits on top of `5a7b148` (the tip of `claude/keen-ritchie-q2hgb2` after the round-1 fixes). Nothing pushed. Working tree clean._

```
6f016d4 CrownJewelGate and LargeTypeView: the reason and the notice are the dialog's description
db36d75 Security specs for 1.0; DigitGroups and QrCode specs; clip a narrow row's value
98fae39 Security set: contrast recipes, tests for the 1.0 look, knob colours that hold
080a767 Security set in the 2026-11 look: Field Row, Text Field box, review frame
```

## 1. State in one screen

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test` | **exit 0.** Lint: the same 3 warnings as before (run-trace, agent-prompt ×2). Contrast: 1321 gated measures pass in 8 modes; **my recipes add 13 and need no exception**; still 261 named exceptions (none mine). Vitest 39 files / **546 tests** (was 490; security + update-status went from 167 to 223). |
| Every existing test | Passes. One assertion changed on purpose: the switch's name in `update-status.test.tsx` is "Check for updates automatically" (cross-app decisions §3). No test deleted. |
| Browser suite (`PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium pnpm --filter playground test:motion`) | **87 / 87** on one run. Two other runs under load (load average ~20) failed one motion timing check each (`pop › reversed mid-way`), not mine; every one of my 12 views mounts with no page error in all three runs. |
| The crown-jewel test failure the tokens/styles hand-offs named | Already fixed by the round-1 integrator (`--protected: var(--text-body)`); passes. |
| `pnpm ds:ratchet` | Not run (cannot run here). My views put `className` only on plain elements, no raw `<button>`/`<input>`; no spread on a system component. |

Screenshots (`<view>__<theme>-<ground>__<w>x<h>.png`, 48 files, `warpcore-graphite` and `vale-stone`, 1440×900 and 390×844): `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/unicron-built/u2/security/`

## 2. Components and props

All in `packages/ui/src/components/security/` unless named. Every safety behaviour and host contract is unchanged: masking, hold to reveal, the gated-reveal-is-a-toggle rule, copy by reference and the conditional clear, the countdown and "Cleared" only after a real clear, number matching and two tries, the arming delay (on every action and on closing), the timeout that denies, "This wasn't me", the origin rule, crown-jewel gating, the one-revealed rule, hide on blur/lock/viewport. Every accessible name the hosts test is unchanged (I checked Lockdown's `item-field.test.tsx`, `crown-jewel.test.tsx`, `extension.spec.ts`).

### SecretField (`secret-field.tsx`; 5.1a, 5.1b row 49)
- **Read mode = Field Row look** (Figma 15:512): rule on top, overline label in a 140 column, value `type-code-inline` (12 spaced dots), actions as **words** in the overline role, the clipboard countdown as visible words in `secondary-live` ("Clears in 28 s", then "Cleared"). A shown value sits on a raised chip with a hairline.
- New props: `size` `auto` (default; container query: stacked under 32rem) · `default` · `stacked`; `remote`; `fillOnly` (+ `fillOnlyText`).
- **Remote buttons**: `useSecretFieldRemote()`, `<SecretFieldRemoteButton remote action="reveal"|"copy" kind? size? />` (FloatButton L; reveal neutral, copy primary) run the field's own handlers (gate, hold/tap, lifetime, timer); the value shows in the row (scrolled into view first). Draw nothing until bound, nothing for fill-only.
- **Edit mode = Text Field box** (32:48): overline label, raised box with hairline, 2px primary on focus / critical on error, Show as a word, helper in caption, strength rule (3 cells + word). New: `placeholder`, `stateText` (no input: "Made when you save", "Removed when you save.", passkey), `actions` (`SecretFieldTextAction[]` on the label line), `autoComplete`, `inputRef`.
- New exports: `secretFieldWords`, `secretFieldFillOnlyText`, `useSecretFieldRemote`, `SecretFieldRemoteButton`, types `SecretFieldSize`, `SecretFieldFillOnlyProps`, `SecretFieldRemote`, `SecretFieldRemoteState`, `SecretFieldRemoteButtonProps`, `SecretFieldTextAction`.

### CodeDisplay (`code-display.tsx`; 5.1a, 5.1b row 50)
- `layout`: `field` (default; Field Row Display, `type-code-display`, seconds in the action slot, 30 cells under; stacks under 32rem) · `row` (phone Codes list, `type-number-count`, 100 tall) · `tile` (desktop grid, `type-number-metric`, raised + hairline, 170 tall) · `compact` (one line). Type roles as Lockdown's frames bind them (app-lockdown.md "Variables and type roles bound").
- `density` deprecated (detail→field, list→row, compact→compact). New `label` (field layout). 30-cell segmented `Progress` in `secondary-live`, critical from 5 s; seconds in words. Row/tile is one click target (not while concealed; then a `Show` word). Counter kind: "Counter 14" + "Next code". `CodeDisplayList layout="grid"`.
- New exports: `codeDisplaySegments`, `CodeDisplayLayout`, `CodeDisplayListProps`.

### ApprovalSheet (`approval-sheet.tsx`; 5.1a, 5.1b row 51)
- The **review frame**: a bottom sheet on a phone (raised, grabber, Sheet Header, close FloatButton L), a 560 dialog from `sm` up. Overline with the time left ("Sign-in request // 01:40 left"), title `type-lead`, a 30-cell countdown rule (critical in the last 20 s), the facts as Field Rows, the tier as a row, one sentence, footer: report text left, no (secondary) + yes (primary).
- `matching` is now a union: `enter`/`choose` (as before) · `compare` (`code`, `prompt?`; DigitGroups; "They match" / "They don't match", the no denies with the new reason `mismatch`) · `none`.
- New props: `title`, `overline`, `note`, `approveLabel`, `approveIcon`, `denyLabel`, `dismiss` (`deny` default = old behaviour; `keep` = closing decides nothing).
- New exports: `approvalSheetOverline`, `approvalSheetWords`, `approvalSheetComparePrompt`, `ApprovalNumberMatching`, `ApprovalCompareMatching`, `ApprovalNoMatching`; `ApprovalDenyReason` + `mismatch`.

### CrownJewel (`crown-jewel.tsx`)
Square inverted panel; banner in overline; the surface now also re-maps the washes, `--line-grid-dot`, and the coloured inks (`--secondary-live`, `--critical-text`, `--destructive`, `--c-progress-live`, `--c-progress-track`) so nested parts stay readable; an undecryptable item is a solid critical line (closes u1 open issue 2). **Gate** in the question frame (480) with **SecretField's edit box** for "Account password" (closes the README's open item). Mark at 16/20. Explain in the question frame.

### RiskTierBadge (`risk-tier-badge.tsx`)
Badge tones: Built in / Checking neutral, Verified neutral in body ink, Use with care warning, Unverified critical; square mono caps; explain = 16px help glyph with a tooltip.

### LargeTypeView (`large-type-view.tsx`)
A viewer (full screen on a phone, 960 wide): overline "Large type", inks kept per class, square legend marks, Buttons for the controls, "Hides in 02:00" in `secondary-live`, a **Done** primary.

### UpdateStatusRow, AutoCheckSwitch (`ui/update-status.tsx`)
Field Row look: label column (`words.label`, default "Version"; "Server" for a server row), version in code-inline, status line, the actions as overline words in the value column. AutoCheckSwitch in the Toggle Row look (rule on top, label is the switch's label). Default word now "Check for updates automatically" (decisions §3).

### DigitGroups (new, `digit-groups.tsx`; 5.1b row 52)
`value` (keeps its own breaks: spaces, dashes, dots), `groupSize?` (default 3 up to 12 chars, then 5 or 4), `size` `sm` (code-inline) · `md` (number-count, default) · `lg` (code-display), `label?`. Spoken one character at a time with a pause per group. Exports `DigitGroups`, `digitGroupSize`, `splitDigitGroups`, `spellDigitGroups`, types.

### QrCode (new, `qr-code.tsx`; 5.1b row 53)
`value?` (UTF-8, byte mode) or `modules?` (a host's own grid, rows of "0"/"1" or booleans: Lockdown's core already makes these in Rust with the `qrcode` crate, so Lockdown never runs a JS encoder), `label` (required), `errorCorrection` (M), `size?` (default knob 240), `quietZone` (4). One `<svg>` with one rect and one path, `light` class (dark on light in both grounds), no `data:`, no `<img>`, no style attribute, nothing injected. Too long → "This is too long for a QR code." Exports `QrCode`, `encodeQrModules`, `qrPath`, `qrCodeTooLongText`, types.

**Encoder choice:** `qrcode-generator` **2.0.4**, pinned exactly in `packages/ui/package.json` dependencies (lockfile updated through the wrapper: +8 lines). Why: Lockdown's JS packages have no QR encoder (its encoder is the Rust `qrcode` 0.14 crate, which `modules` serves); this is the long-standing, most-used JS encoder (Kazuhiko Arase, since 2009), **MIT, zero dependencies, no install script**, ESM + types. I hand it UTF-8 bytes as a binary string so its global `stringToBytes` is never patched. Alternative considered: paulmillr's `qr` 0.7.2 (MIT/Apache, zero deps). For Lockdown's supply-chain checks: it appears in an app's lockfile as a transitive dependency of `@unicron/ui` (no install script, so `onlyBuiltDependencies` is unaffected; the extension's reproducible-build workflow will show the lockfile change).

### Internal: `security/parts.tsx` (not exported from the root)
`TextAction` (Field Row's bare word), `rowClasses` (Field Row sizes incl. the container-query `auto`), `ReviewFrame` (the adaptive sheet/dialog with Sheet Header), `ReviewCountdownRule`, `formatCountdown` (decisions §13). Note: `packages/ui/package.json` maps `./security/*`, so it is reachable as `@unicron/ui/security/parts`; the integrator may want to exclude it.

## 3. Exports to add to `packages/ui/src/index.ts`

```ts
export * from "./components/security/digit-groups"
export * from "./components/security/qr-code"
```
Until then they reach the root through re-exports I put in files that use them (the views needed them to typecheck): `approval-sheet.tsx` re-exports the DigitGroups names, `large-type-view.tsx` the QrCode names. **Delete those two `export { … } from` lines when you add the two lines above.** Everything else new reaches the root through the existing `export *` lines.

## 4. Rows for `docs/03-components.md`

| Module | Exports | Family | Base |
|---|---|---|---|
| `security/secret-field` | `SecretField` (read: `size` auto/default/stacked, `remote`, `fillOnly`; edit: `placeholder`, `stateText`, `actions`, `autoComplete`, `inputRef`), `SecretFieldRemoteButton`, `useSecretFieldRemote`, `secretFieldWords`, `secretFieldFillOnlyText`, … | Security | Field Row look; Text Field box; Base UI Button; FloatButton |
| `security/code-display` | `CodeDisplay` (`layout` field/row/tile/compact, `label`; `density` deprecated), `CodeDisplayList` (`layout` list/grid), `codeDisplaySegments`, … | Security | segmented Progress, Badge |
| `security/approval-sheet` | `ApprovalSheet` (`matching` enter/choose/compare/none, `title`, `overline`, `note`, `approveLabel`, `approveIcon`, `denyLabel`, `dismiss`), `approvalSheetWords`, `approvalSheetOverline`, … | Security | review frame (Base UI Dialog), DigitGroups, Button, Progress |
| `security/crown-jewel` | `CrownJewelSurface`, `CrownJewelGate` (SecretField edit), `CrownJewelMark`, `useCrownJewel` | Security | review frame |
| `security/risk-tier-badge` | `RiskTierBadge` (Badge tones) | Security | Badge, Tooltip |
| `security/large-type-view` | `LargeTypeView` (viewer) | Security | review frame |
| `security/digit-groups` | `DigitGroups`, `digitGroupSize`, `splitDigitGroups`, `spellDigitGroups` | Security | span |
| `security/qr-code` | `QrCode`, `encodeQrModules`, `qrPath`, `qrCodeTooLongText` | Security | svg; `qrcode-generator` 2.0.4 |
| `update-status` | `UpdateStatusRow` (`words.label`), `AutoCheckSwitch` | Settings | Field Row / Toggle Row looks |

Conventions: security rows are Field Rows (rule on top); actions are words in the overline role, their visible word inside their accessible name; a running clipboard countdown is words in `secondary-live`; a decision opens in one frame (sheet on a phone, dialog by name wider).

## 5. What breaks for the apps (for the changeset)

- **SecretField**: icon buttons → words ("Show"/"Hold to show"/"Hide", "Copy"); the copy tooltip is gone (its words are the copy control's description); the countdown ring → words. Default `size="auto"` lays a row out as a Field Row (label column) or stacked: a host that framed the old InputGroup field looks different. The `children` ("more") slot now sits among word actions: an IconButton there looks out of place (pass a word action). Edit mode no longer uses `InputGroup`/`Field`.
- **CodeDisplay**: no longer an `Item` (Item's sizes and styling props gone); the copy control is the code itself (still "Copy code"); `density` deprecated; `media` shows only in row/tile.
- **ApprovalSheet**: a centred 560 dialog on desktop (was a right-hand panel); the kind's icon is not drawn; the tier is a row; `ApprovalMatching` is a union (a host that reads `.digits` breaks); the timer reads `01:40 left` above a minute (was `100 s left`); `ApprovalDenyReason` has `mismatch`.
- **CrownJewelGate**: the password is SecretField's edit box (label unchanged); popup structure changed.
- **LargeTypeView**: Sheet → viewer frame; adds a Done button; Smaller/Larger are Buttons.
- **UpdateStatusRow / AutoCheckSwitch**: Buttons → word actions in a Field Row; a "Version" label column; the switch's default name is now **"Check for updates automatically"** (Lockdown's tests use the old words only if they query it; pass `words.autoCheck` to keep the old).
- **New dependency** `qrcode-generator@2.0.4`.

## 6. Decisions no source states

1. **"Show"/"Hold to show"/"Hide" instead of Figma's "REVEAL"**: the hosts' tested names are "Show Password", "Hold to show Password", "Hide Password", and a visible word must be in the name (WCAG 2.5.3).
2. **The countdown and "Cleared" are visible words** in `secondary-live` (a clipboard countdown is live), beside the actions (SecretField) or on the copy control (CodeDisplay, where the test pins "the countdown runs on the copy control").
3. **Field Row `auto` size by container query** (stacked under 32rem): the security rows stack in a phone column with no prop. Figma's Field Row has explicit sizes; `size` is there for that.
4. **A shown value sits on a raised chip with a hairline** (`--c-secret-field-revealed-bg` = `{surface-raised}`): an ink wash fell under Lc 90 on stone; the old warning tint is gone.
5. **Strength cells in `critical-text` / `warning` / `primary-text`**: the fills fall under Lc 30 on graphite; the word is always beside them.
6. **ApprovalSheet `dismiss` defaults to `deny`** (the pre-1.0 behaviour); Lockdown's brief A1 wants closing to decide nothing, so it is `dismiss="keep"`, opt-in.
7. **The countdown rule turns critical at 20 s** (brief A1, knob `--c-approval-urgent-at`); the "10 seconds left" announcement and the overline's critical words stay at 10 s.
8. **Compare's no denies with a new reason, `mismatch`**, so a host can log a possible attack.
9. **The tier stays in the review as a row** (Figma draws none; the spec has always shown it).
10. **The crown-jewel surface re-maps coloured inks to its own ink** (a live countdown loses its colour inside, keeps its words); washes 3%/4%; label ink 76%.
11. **QrCode is dark on light in both grounds** via the `light` class (Vale's brief asks for the light square).
12. **Toggle Row look with 0 horizontal padding** in AutoCheckSwitch, so it lines up with the Field Rows above it in About; Figma's Toggle Row pads 16.
13. **Update rows put their actions as words in the value column** (two or three actions do not fit Field Row's single action slot on a phone).
14. Code rows draw their hairline **under** each row, as the Codes frame (40:954) does; field rows draw it on top.

## 7. Requests to other owners

| Owner | Request |
|---|---|
| **integrator** | §3 (two lines, delete two re-exports). Add §4 rows. Keep `qrcode-generator` 2.0.4 in `packages/ui/package.json` and the lockfile. Consider excluding `security/parts` from the `./security/*` export. **Delete from `component.json`** the knobs no longer read: `secret-field.copy-track`, `.copy-progress`; `code.size-detail`, `.size-list`, `.size-compact`, `.letter-spacing`, `.ring-track`, `.ring-progress`, `.ring-expiring`, `.next-ink`; `approval.timer-track`, `.timer-progress`, `.timer-urgent`; `risk-tier.standard-ink`, `.standard-bg`, `.official-ink`, `.official-bg`, `.tolerated-ink`, `.tolerated-bg`, `.unverified-ink`; and the ones my file re-declares (the build prints the notes): `secret-field.revealed-bg`, `.meter-weak`, `.meter-fair`, `.meter-strong`, `code.group-gap`, `crown-jewel.muted-ink`. Changeset notes: §5. |
| **overlays** | Swap `ReviewFrame` (`security/parts.tsx`) for `AdaptiveDialog` + `SheetHeader` when they land: it needs sizes question 480 / review 560 / viewer 960 (my knobs `--c-review-question-width`, `--c-review-width`, `--c-review-viewer-width`, `--c-review-sheet-top-gap`), a phone full-screen option (large type), no close glyph option (the gate), `closeOnOutsideClick` off by default, `initialFocus`/`finalFocus`, a slot under the header (the countdown rule), a footer. Every call site is in my four files. |
| **data-b** | Swap `rowClasses`/`TextAction` for `FieldRow`/`ToggleRow`. FieldRow must take: a container-query `auto` size (or I pass `size`); a control in the value slot (SecretField's value is a `role="textbox"` span); several word actions plus a status word before them; the Display size's live-coloured action (CodeDisplay's seconds); a value that clips. ToggleRow: the label must be the switch's label. |
| **primitives** | `Progress tone="warning"` (row 29) would let the strength rule use Progress. SecretField's edit box could become `TextField` if it takes a trailing word action (Show), actions on the label's line, and a no-input `stateText`. |
| **chat** | `security/agent-prompt.tsx` is yours and still in the old look; it sits in my folder. |
| **tokens/foundation** | None. All icons I use are in the set. |

## 8. Not done, or not verified

- **Shared parts not swapped in**: FieldRow, ToggleRow, Sheet/SheetHeader, AdaptiveDialog were built in parallel; my components draw their anatomy themselves (`parts.tsx`). §7 says where to swap.
- **Not checked**: WebKit/Safari (container queries, `field-sizing-content` on the multiline edit box, which falls back to `rows`), Firefox, a real phone, forced colours (hooks are in place and pinned by class), a camera reading the QR codes, the four apps against this build.
- **Not run**: `pnpm ds:ratchet`, CI, `--frozen-lockfile` install (the lockfile was changed only by the wrapper).
- In the phone screenshot of `secret-field`, the "shown, then copied" password is masked again: the field masked itself (headless touch emulation; it masks on blur and on leaving the viewport, as it must). The desktop shot shows it shown.
- The motion browser check `pop › reversed mid-way` failed once under heavy machine load and passed on the next run; it is not in my files.

## 9. What still differs from Figma, and why

- "REVEAL" → "Show"/"Hold to show" (§6.1).
- The code on an item is left in its value column (Field Row Display); Lockdown Desktop / 01 draws it centred in a hand-drawn row.
- ApprovalSheet shows a trust row, a countdown rule and "This wasn't me", which the frames do not draw (the behaviours need them); its desktop rows are Field Row's 52, the frame draws 68.
- The desktop Codes grid fills as many 18rem columns as fit (four in the playground's full width; three beside a sidebar, as drawn).
- AutoCheckSwitch pads 0, Figma's Toggle Row 16 (§6.12).
- CrownJewel, RiskTierBadge, LargeTypeView, DigitGroups, QrCode and the update rows have no Figma frame; they follow the components they are made of.

## 10. Questions for Sean

1. "Show"/"Hold to show" instead of "Reveal" (to keep the visible word in the name the apps already test)?
2. Should closing a review decide nothing by default (`dismiss="keep"`, Lockdown's brief), or keep denying (built default)?
3. Keep the trust tier as a row in every review, or only where it is not "Built in"?
4. A live countdown inside a crown jewel takes the surface's ink (its colour does not survive the inversion): acceptable?
5. The code on an item: left-aligned as Field Row Display, or centred as Desktop / 01?
6. `qrcode-generator` 2.0.4 as the one new dependency, or vendor an encoder into `@unicron/ui`?
