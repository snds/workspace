# Vale merge: the three lanes on one branch

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Integrator for the Vale rebuild on Unicron 1.0 (pre.2 vendored). $SP = `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad`._

## Summary

- **Repo:** `/home/user/Vale`, branch `claude/keen-ritchie-q2hgb2`, clean. **Not pushed.** Four new commits on `d7e107a`:
  - `fe67c4f` merge `wt/vale-mail-search` (a1 to a8)
  - `e79d339` merge `wt/vale-calendar-contacts` (b1 to b6)
  - `75d6b42` merge `wt/vale-notes-settings` (c1 to c9)
  - `5ddf15b` the integrator's fixes (below)
- **Checks:** `check.sh` exit 0 (typecheck, lint, build:demo, build, notes-relay, ratchet, lockfile). `pnpm --filter web test` 19 of 19. The build stamp in `index.html` matches `build.json` (CI's grep).
- **Ratchet, counted by reading:** className **117 → 5**, style **1 → 0**, spread 0, raw elements **14 → 4**. `.dsa/baseline.json` lowered to match. Look-alike estimator: **0** (it was 2 after the merge; fixed).
- **Browser tests (the scenes and their asserts):** the full `pnpm shots` run, 1414 pictures (desktop, phone, medium where a scene lists it, landscape): 1402 passed on the first run; the 12 failures were cross-lane scene breaks, fixed, and those 12 then passed. A medium pass on 10 more scene groups: 44 of 44. Sean's set: 594 of 594.
- **For Sean:** `$SP/shots/built/vale/` refreshed: every file the `--sean` run makes was replaced (218 of them had changed by more than 400 pixels). New: `undrawn/mail--inbox__landscape__{graphite,stone}.png` (844 × 390 at 2×). Removed: `undrawn/shell--landscape__*` (the same screen, now named as the brief asks). 86 drawn, 512 undrawn.

## Merge notes

- **ADR numbers clashed.** While the lanes worked, the branch gained ADR-0090 (gateway feed) and ADR-0091 (open pages learn of a new build). Those are pushed to `origin/claude/keen-ritchie-q2hgb2`, so they keep their numbers. The mail lane's **0090 Mail lists → 0113** and **0091 Inbox filters → 0114**. I renamed the files and links, and changed every `ADR-0090/0091` in the lane's code comments and scenes. Each file has a line saying so. ADR-0103 and ADR-0111 pointed at the mail lane's 0090; they now say 0113. **The lanes' hand-offs still say 0090/0091.**
- **docs/architecture.md:** every decision row from both sides, in number order.
- **.dsa/baseline.json:** each lane had lowered the count from 117 on its own (82, 83, 74). The merged tree was counted by reading: 5 / 0 / 0 / 4.
- No code conflicts. The lockfile and manifests are unchanged by the lanes, so no install was needed.

## Integrator fixes (`5ddf15b`)

| What | Why |
|---|---|
| `settings-second-zone` reaches the Day's hours through `calendarView`/`calendarHours` | b1's ask; I applied the patch by hand because it no longer applied cleanly |
| `search-all` expects Notes among the settings sections | c8's ask (its patch's other half, `mail-summary`, was no longer needed) |
| `mail-screener-empty`: switch "Screener", then settle (no toast) | c7 renamed it, and Settings now saves silently |
| `mail-no-account`, `mail-compose-no-account`: scenario `["no-account", "first-run-skipped"]` | With no account, c4's first run now opens instead of Mail |
| `picker-keys`: "Pick date and time…"; on a phone, More › Send later… › the row | a5/a6 asks (`sendLater`, `toolRow` exported from `mail.mjs`) |
| `shell-landscape` exports as `mail--inbox__landscape` | cross-app §14 asks for the main phone screen on its side by that name |
| `ShareThreadDialog` → `ShareThreadLayer`, `OpenTeamLinkDialog` → `OpenTeamLinkLayer` | They now render a `FormLayer`, so a name ending in Dialog reads as a thin-wrapper look-alike (estimator 2 → 0). ADR-0097's line updated |
| `lib/keys.ts`: `calendar.agenda` says "Upcoming" (id kept) | b1's ask |
| `app/verticals.ts`: "Pick a contact to see it here." | b5's ask |
| `grammar.tsx` swipe picture: both snooze tiles say SNOOZE | a1 changed the row tiles; c8 asked the picture to follow |
| `MeetingPanel` compact (a message's invitation): JOIN is outline | a4/b2: ACCEPT is the one solid action there |

## The walk

I looked at contact sheets of the main screen of every section on phone, desktop and medium, in both themes, plus the 218 changed pictures for Sean beside their older copies. Every section is on the new shell. Phone: floating chrome, tab bar, create. Medium: rail, one column, back in the status line. Desktop: sidebar, list and detail. I saw no overlaps and no screen on the old look. The scenes' asserts walk the flows: navigation in every section at 3 sizes, quick create, forms, discard questions, search, ⌘K, settings sections, first run, the gateway's door, booking pages. The older pictures in Sean's folder that changed most came from foundation slices taken before the lanes rebuilt those screens (status strip, member, recipients, picker, folders sheet). The new copies show the merged screens.

## What a reviewer should distrust

- **`pnpm ds:ratchet` never ran** (dsa can't install here). The counts come from reading the source, and look-alikes come from the estimator. A drop from 117 to 5 is large, so CI's real count is the one to trust.
- **I looked at sheets, not every one of 1414 pictures.** About 40 were looked at closely. I did not redo the per-slice Figma comparison; the lanes did that per screen.
- **Medium (768 × 1024)** is pictured only where a scene lists it, plus my 10-group pass. Not every undrawn layer was seen at medium.
- **`shell--demo__*`** in Sean's folder was not refreshed. It is a `--demo`-only scene, and `--sean` without `--demo` skips it. It may show an older look.
- **The landscape picture is filed under `undrawn/`**, because the scene's kind is undrawn, while the phone Inbox is under `drawn/`.
- **No Rust ran.** The lanes changed no Rust; the branch's Rust came from `d7e107a` unchanged.
- **CI's `images`, `mail-integration`, `jmap-integration` and `release-main` jobs were not run** (reasons in the groundwork hand-off).

## Open issues (not fixed here)

1. **Settings on a desktop keeps Mail's folders in the sidebar** (c1's ask, f3's question 7). It is visible in `settings-desktop`.
2. **The phone's TopBar has no title in a pushed Settings section** (c1). Unicron's TopBar doc says to leave the title out while the page head shows it, so I left it.
3. **`openContactEditor` is not guarded** (b6). Quick create while a contact is being edited replaces the form without asking.
4. **`sender-profile.tsx` still uses `Action`** (b5, b6). That is part of the 5 className overrides left.
5. **The booking pages' `<Toaster />` sits outside the `AppFrame`** (b4). Nothing raises a toast there today.
6. **`update-mark.ts`** (c9): the owner's server update does not mark Settings, and `useDemoUpdate` overlaps `desktop-update-ready`.
7. **A screen fact cannot carry an action** (c2: Notes' relay state to `openSyncSetup()`).
8. **FormLayerForm cannot leave out Cancel once the work is done** (c8: the import form's DONE). `FIXED_KEYS` still lacks ⌘, ⌘\ and ⌘Z (c8).
9. **The workspace baton** `07-projects/24-vale/SESSION-STATE.md` is not updated. The orchestrator owns it.
10. Every lane's questions for Sean and its Unicron gaps still stand. See `vale-a*.md`, `vale-b*.md` and `vale-c*.md`.
