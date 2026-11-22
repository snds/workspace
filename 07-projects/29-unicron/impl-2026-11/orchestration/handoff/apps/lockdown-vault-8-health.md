# Lockdown vault-8: Health, a finding of every kind, accounts, Something happened?, duplicates

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane `vault`, worktree `/home/user/wt/lockdown-vault`, branch `wt/lockdown-vault`. Not pushed._

## Summary

- **Commit:** `6e27b17` on `wt/lockdown-vault`. Record: `docs/plan/75-redesign-health.md`, **D836 to D839** plus lettered H-a to H-c. vault-7 already took doc 75 and D830–D835, so this doc shares the number 75 (the path the slice named) and uses the block's last four numbers; the integrator numbers H-a to H-c at the fold.
- **Checks:** `LANE=1 … checks.sh vault-8c desktop web capture`: all 20 steps `exit=0` (desktop 553 tests, desktop-bare, web unit + e2e incl. `pq-status` through `steps/health.ts`, capture, engines Chromium + Firefox). An earlier run (`vault-8`) failed one assertion in my own test after a late word change ("to fix" → "TO FIX"); fixed, not loosened. Logs `$S/lockdown-gw/logs/vault-8c/`.
- **Counts:** className on a unicron part: desktop 0 (baseline 4), popup 0 (`count-classname.mjs`). `lookalikes.cjs` over `apps/desktop/src`: 1, the old `QrCode` in `features/depth/qr-code.tsx` (edges', older than this slice). Over `apps/web/src`: 0. A `FixButton` wrapper this slice first wrote was flagged and replaced by plain render helpers.
- **Shots:** `pnpm shots --sizes 1440x900,390x844,768x1024 --skip-axe` for desktop-security*, desktop-item-playbook, desktop-item-setup-guide, desktop-view-expiring, desktop-view-attention*, desktop-vault-duplicates, web-security*, and edges' desktop-devices-from-pq (it clicks the quantum-safe row's device link): 132 pictures, strict 0 failures (`$S/shots/after/lockdown-vault/`). `pnpm shots:built`: 40 pictures, 10 screens × phone/desktop × graphite/stone.

## Built, screen by screen

Pictures in `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/built/lockdown/<drawn|undrawn>/`, phone and desktop, graphite and stone.

| Picture | State | What it shows |
|---|---|---|
| `drawn/health--overview` | `desktop-security-filled` | Mobile / 09, Desktop / 07: overline (phone `HEALTH // CHECKED 09:08`, desktop the vaults), hero = count to fix in primary-display with `TO FIX`, CHECK NOW on the overline's line, four Metrics with top rules (Weak, Reused, Exposed, No second step), Fix now / Fix soon / Worth doing with D125's sentences left, PROTECTIONS right, MORE HELP, credits |
| `drawn/health--weak-password` | `desktop-security-playbook` | Mobile / 10, Desktop / 08 for Meadowlark Streaming: list + detail (pushed on a phone), `HEALTH // WEAK PASSWORD` (`FIX 6 OF 9` on the status line / phone overline), Banner, Password as SecretField with HOLD TO SHOW and COPY, LAST CHANGED from history, ALSO USED ON None, WHAT TO DO steps, OPEN {SITE} solid + SKIP FOR NOW + OPEN ITEM; phone: launch float button, ⋯ in the top bar |
| `undrawn/health--all-clear` | `desktop-security-empty` | hero 00 still green, `HEALTH // 00` All clear., Protections |
| `undrawn/health--checking` | `desktop-security-checking` | `HEALTH // CHECKING`, CHECKING on the status line, CHECK NOW busy |
| `undrawn/health--error` | `desktop-security-error` | a failed check: critical Banner "The check didn't finish." + core's words + TRY AGAIN over the kept report |
| `undrawn/health--lists` | `desktop-security-lists` | NEEDS ATTENTION and EXPIRING with their words |
| `undrawn/health--dismissed` | `desktop-security-dismissed` | DISMISSED opened, Snoozed until …, BRING BACK |
| `undrawn/health--duplicates` | `desktop-vault-duplicates` | TOOLS // HEALTH // DUPLICATES, groups list, Keep which? RadioGroup of rows, newest chosen, caption, MERGE (phone: bottom row) |
| `undrawn/health--accounts` | `desktop-security-federation` (new) | DID YOU SIGN IN?, ACCOUNTS, Northwind opened: login with OPEN, SITES |
| `undrawn/health--something-happened` | `desktop-security-incident` | flow list + flow: 2 OF 6 DONE, segmented Progress, Which email address, Steps with checkboxes, NEXT badge, items with OPEN, GO TO … actions |

Also built, not sent: `desktop-security-dismiss-menu` (SKIP FOR NOW menu / sheet), `desktop-item-setup-guide` (set-up guide in place in Harbor Health's finding), `desktop-item-playbook` (the item notice's WHAT TO DO dialog, restyled on AdaptiveDialog), `desktop-security-unread` (new: report unreadable → critical EmptyState), `web-security`, `web-security-duplicates` (new). Looked at 768×1024 too (back in the status line's leading slot on a pushed finding).

Compared with the Figma PNGs: hero position, Metrics with top rules, two columns, the list + detail split and the button row match. Differences from missing data or the briefs only: no `92 /100` (count to fix, Q8), no Old metric (No second step), Protections as Field Rows (brief H1) where Desktop 07 draws "Good news" list rows, a weak password's Banner is warning (brief H2: critical only for urgent) where the frame draws critical, the frame's "Lockdown fills a new 24-character one" replaced by the core's playbook steps, four Metrics on a phone in two rows (frame: three in one).

## What changed

- `features/security/security-view.tsx` rewritten (props only gain/relax: `rows`, `onOpenItem`, `onChanged`, `onNotice` now optional; new `surface`). New `finding-detail.tsx`. `finding-row.tsx` (ListRow), `finding-actions.tsx` (`useFix`, `SkipMenu`, `changeLinkWords`; `FindingFix` gone), `playbook-dialog.tsx` (`PlaybookSteps`; `PlaybookDialog` kept for `item-security`, now AdaptiveDialog, LabelledActions no longer used here), `pq-status-line.tsx` (a FieldRow in a `role=status` wrapper, same name/data-state/links), `security-model.ts` (KIND_WORDS, KIND_NAMES, kindCounts, placeOf, nextAfter, hostOf, attentionWord; `toFixCount` signature unchanged).
- `features/organization/duplicates-review.tsx`: `useDuplicates`, `DuplicatesList`, `DuplicateDetail` (the `DuplicatesReview` dialog is gone). `expiry.ts`: `expiryStatus`, `soonestFirst`.
- `features/bridges/federation.tsx` (`useFederation`, `AccountsList`, `AccountDetail`), `incidents.tsx` (`useIncidents`, `IncidentsList`, `IncidentDetail`; fixed: the flow re-read itself on every host render), `setup-guide.tsx` (`SetupGuideBlock` in place; `GuideButton`/`SetupGuideDialog` gone).
- `features/vault/vault-view.tsx`: the web list's Find duplicates button and dialog removed (the web's Health reaches Duplicates; vault-2's request).
- `apps/web/src/features/web-security-view.tsx`: `<SecurityView surface="web">`.
- Tests: security-view (9), duplicates (3), federation (2), incidents (2), setup-guide (3) rewritten; pq-status-line unchanged and green. Harness `states/vault.tsx`, `steps/vault.ts` (`healthRow`, `skipForNow`, `healthPlace`), `apps/web/e2e/steps/health.ts` (comment only; locators hold).

## Left out, and why

- **Recovery kit Protections row:** needs a reading of `Status.recovery` + drill reminder words; Settings → Recovery says it.
- **A place for Duplicates** (`health-duplicates`): `places.ts` is frozen; FIND DUPLICATES after an import (screens-8) lands on Health, one press away.
- **Phone collapsed title on Health:** no page head (the frames draw the hero under the overline).

## Asks for the integrator

0. **Found-3's entry rows are gone; WHOLE LISTS replaces them.** The frozen `steps/shell.ts` `go("expiring" | "attention")` clicks a list item on Health named "Expiring…" / "Needs attention…"; Health's WHOLE LISTS rows ("Expiring, in full", "Needs attention, in full", always shown) answer it and keep today's sorted views reachable from Health.

1. **`App.tsx` mounts `SecurityView` inside `PageColumn`** (one frame column). List + detail is therefore laid out by Health itself (plain two columns with `--c-app-frame-list` and `rule-l` at the expanded width) and the pushed screen sets the frame's `detailOpen`/`setBack` (`usePushedInPage`). Mounting Health outside `PageColumn` (like Search) would let it move onto `AppFrameList`/`AppFrameDetail`; not required for it to work.
2. `components/labelled-actions.tsx`: no longer used by any Health file (fold may delete if nothing else uses it).
3. Docs numbering: doc 75 is shared with vault-7; D836–D839 plus H-a..H-c.

## Unicron gaps

1. A pushed screen inside an `AppFrameColumn` page. Screen: a finding / Duplicates / Accounts / flow on a phone and at medium width.
2. `AppFramePageHead` with a hero Metric as the head (phone collapsed title). Screen: Health.
3. `FieldRow` has no icon slot for a state glyph. Screen: the quantum-safe row.
4. The warning Banner in graphite reads close to the critical one at a glance. Screen: a non-urgent finding.

## Questions for Sean

1. D836 / Q8–Q9: the count to fix as the hero, in green at every value, `TO FIX` beside it.
2. Protections as Field Rows (brief) vs the frame's "Good news" list rows.
3. A weak password's Banner: warning (brief's severity rule) or critical (as drawn)?
4. Four Metrics on a phone in a 2×2 grid, or three in a row without No second step?
5. D838 / Q16: the solid OPEN {SITE} beside the sidebar's NEW ITEM.

## Not verified

- Not runnable here: `pnpm ds:ratchet` (counted by reading/the counter), the Tauri shell's clippy and tests, WebKit, cargo deny and vet. Rust untouched.
- A real breach check, a real extension sighting, a screen reader through the pushed screens, axe (shots ran `--skip-axe`).
- No server of mine is left running.
