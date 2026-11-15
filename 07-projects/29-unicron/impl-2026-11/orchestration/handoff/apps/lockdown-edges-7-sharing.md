# Lockdown edges-7: Sharing home, People and a vault's members (briefs S1 to S3)

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `edges`, worktree `/home/user/wt/lockdown-edges`, branch `wt/lockdown-edges`. Not pushed._

## Summary

- **Commit:** `b62420f` on `wt/lockdown-edges`. Record: `docs/plan/90-redesign-sharing.md` (D980 to D989).
- **What's built:**
  - Sharing is one Page with four line tabs, PEOPLE · VAULTS · LINKS · EMERGENCY, each with its count. The tabs fill found-3's tab places.
  - PEOPLE and VAULTS are a list and a detail. At 1440 they sit side by side. At narrower widths the detail is pushed and Back comes from the shell.
  - The People tab has:
    - your fingerprint in `DigitGroups`, with SHOW CODE opening a `QrCode` dialog
    - your code to paste, with COPY
    - Look up
    - KEY CHECKS FOR YOU
    - the people list, each marked COMPARED or NOT COMPARED
  - A person's detail has COMPARE FINGERPRINTS as its one primary, plus CHECK WITH A PHRASE and FORGET (which asks first).
  - The compare Form uses an extended float button "They match" on a phone, and the mismatch shows under the field.
  - The phrase check shows nine digits in `DigitGroups`.
  - The Vaults tab has the vaults (a household is marked HOUSEHOLD), NEW HOUSEHOLD, and items shared one by one.
  - A vault's members are a detail pane in found-3's members place, with:
    - CHANGE: four RadioRows using D187's words
    - REMOVE: a Question with REMOVE AND CHANGE KEY
    - ADD SOMEONE through the gate
    - HISTORY as LogRows
    - `held` hides the controls
  - Key resets are needs-you row 6, on Sharing only.
  - Offline shows a compact info Banner, and each control that needs the server says why it is off.
  - The paused state shows a critical Banner with SEE STATUS.
  - Local-only shows an Empty State with SET UP SERVER.
  - The web's People tab uses the same parts.
- **Exports:** `SharingView` and `SharingLocalOnly` keep their exports and props.
- **Counts (by reading):**
  - className on a unicron part: desktop 0 (baseline 4), popup 0.
  - Look-alikes: 1. It is the vault lane's `QrCode` in `wifi-card.tsx`, the same one as before. This slice adds none.

## Built, screen by screen

All in `$S/shots/built/lockdown/undrawn/`: phone and desktop, graphite and stone, at scale 2. That is 48 files. The pictures have no Figma frame to compare against.

| Picture | State | What |
|---|---|---|
| `sharing--people` | `desktop-sharing` | The head reads `SHARING // 03 PEOPLE // 01 SHARED VAULT`, then the tabs, then the People list. At 1440, Priya's detail is open beside it. |
| `sharing--your-code` | `desktop-sharing-code` (new) | The SHOW CODE dialog: the QR, dark on the stone ground in both themes, and the fingerprint. |
| `sharing--compare` | `desktop-sharing-compare` | The compare Form. On a phone it is a sheet with an extended THEY MATCH. |
| `sharing--phrase` | `desktop-sharing-phrase` | KEY CHECK, the nine digits, and the waiting line. |
| `sharing--forget` | `desktop-sharing-forget` | A ConfirmDialog with CANCEL focused and FORGET in critical red. |
| `sharing--reset` | `desktop-sharing-reset` (new) | The needs-you under the head, or the yellow strip on a phone: WAITING ON YOU, D634's question, LET THEM BACK IN and NOT NOW. |
| `sharing--vaults` | `desktop-sharing-vaults` (new) | The VAULTS and ITEMS SHARED ONE BY ONE lists. |
| `sharing--members` | `desktop-sharing-vault` | Family's members pane. On a phone, CHANGE and REMOVE sit behind each row's ⋯. |
| `sharing--offline` | `desktop-sharing-offline` | The info Banner, the lists kept, and Look up off with its reason. |
| `sharing--paused` | `desktop-sharing-paused` | The critical Banner with the core's sentence and SEE STATUS. |
| `sharing--local-only` | `desktop-sharing-local-only` (new) | One Empty State with SET UP SERVER. |
| `web-sharing--people` | `web-people` | The same People tab in the web vault, under its two tabs, with no COPY. |

- The held states (`-vault-held`, `-vault-held-after`) now show the members pane with an info Banner and no controls. They have no `built` tag because their pictures are noisy between runs.
- I also looked at every state at 768 × 1024: the detail is pushed, with Back in the status line. I did not look at 844 × 390.

## For the integrator

1. **`app/` and App.tsx are untouched.** The detail is pushed through the frame's own `setDetailOpen`/`setBack`, from inside `features/sharing/sharing-panes.tsx` (unicron gap 1).
2. **Tab names stay "People", "Vaults" and so on.** The count is `aria-hidden`, so the frozen `app/shell.test.tsx` and the capture `go()` steps still find the tabs by name.
3. **`steps/sharing.ts` `yourCode` now reads "Your code to paste".** The FieldRow label "Your code" also matched, so the label had to differ. `finish.spec.ts` is unchanged and passes.
4. **Possible double Banner.** The shell's split-view Banner and this page's `paused` Banner never both show: `SharingPaused` checks `useBannerShows("sharing")`.

## Left out, and why

- **The "No account" state:** the screen cannot tell it apart from offline.
- **The gate on CREATE HOUSEHOLD:** `createHousehold` takes no gate input, and changing that is a core change.
- **LINKS and EMERGENCY as list + detail:** these are edges-8's. They show today's sections inside their tabs.
- **No COPY on the web:** the web's sharing client has no clipboard path for it.

## Unicron gaps (doc 90 §5)

1. **No list + detail inside a Page column.** Screens: people, members.
2. **`TabsTrigger` has no count slot.** Screen: the Sharing tabs.
3. **`PageHead` is always the page's h1.** There is no lower-level detail head. Screens: people, members.
4. **`DigitGroups` puts no character between groups.** Screens: people, phrase.
5. **A `TextField` error is not an alert.** Screen: compare.
6. **A disabled `DropdownMenuItem` has no reason line.** Screen: members on a phone while offline.

## Questions for Sean

D980 to D989 are flagged in doc 90. These five need your answer most:

1. Should "Your code to paste" stay on the screen (as built), or sit only behind SHOW CODE? Keeping it visible serves the web's paste path.
2. The compare Form no longer shows the expected digits, so the person types what was read out instead of comparing by eye (D985). Agree?
3. While offline, a reset is not shown at all, because its yes would fail (D982). Agree?
4. Households are now listed with the vaults, and the separate Household section is gone (D987). Agree?
5. Should the tab counts be read aloud? They are hidden from screen readers for now.

## Checks

- **`checks-lane.sh edges-7 desktop web capture`, port 8841: 20 of 20 steps `exit=0` in one run.**
  - Desktop: tests, the bare build and classname all pass.
  - Web e2e: 16 of 16 pass, including `finish.spec`'s contacts check and `shared-quiet`.
  - Capture and engines pass.
- **Strict `pnpm shots` at 1440, 390 and 768 for `--only desktop-sharing --only web-people`:** 114 of 114, exit 0.
- **`desktop-sharing-code`:** 6 of 6, exit 0.
- **`shots:built`:** 48 files, exit 0.
- **rules.md §12, checked by eye:**
  - One needs-you per screen.
  - One primary per tab detail. People has COMPARE FINGERPRINTS; members has none, and ADD is secondary.
  - Removals are text buttons; red appears only in the Question.
  - No glass and no gradients.

## Not verified

- `pnpm ds:ratchet` (snds/dsa answers 403). I counted by reading with the two tools instead.
- These could not run here: cargo, wasm and native builds (lane mode); the Tauri shell's clippy and tests; WebKit; cargo deny and vet. Rust is unchanged.
- A real camera scan of a contact QR.
- The phone's bottom-row "Compare" extended button seen without a dialog over it. No state shows it.
- The 844 × 390 views.
- A screen reader.

## Servers

The e2e server on 8841 and the capture servers on random ports stopped with their runs. None of mine is left running.
