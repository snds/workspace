# Warpcore C4: Settings frame, Tasks and download sources, Appearance, About

_By Claude Opus 5.5 · Claude Code (cloud) · 2026-11-15. Lane C, worktree `/home/user/wt/warpcore-docs`, branch `wt/warpcore-docs`, port 5491 (artifact host 5492). Replaces the 2026-11-14 "BLOCKED" note of the same name._

- **Commits** on `wt/warpcore-docs` (on C3's `2aef461`): `9e1742e` (the slice) and `0045a4a` (phone source rows). **Not pushed.**
- **Checks:** every step of `pnpm check` green; the browser tests 537 of 538 in one run, the one being `perf.e2e.ts` mid-range phone `readyMs` under machine load (as A1, A3, B1 to B3 and C1 saw), which then passed alone, twice. See Verification.
- **Pictures for Sean:** 28 PNGs at 2x in `shots/built/warpcore/` (`drawn/settings--page__phone__*`, `undrawn/settings--{tasks,add-source,appearance,about,about-update,about-blocked}__{phone,desktop}__*`, `undrawn/settings--phone-section__phone__*`). Agents' 1x pictures (phone, desktop, medium) in `shots/after/warpcore/c4/`.

## Built, screen by screen

| Screen (Sean name) | What it is |
|---|---|
| `settings--page` (drawn, Mobile 15 `37:2154`; phone only now) | The phone's Settings: shell TopBar back + "Settings" (a visually hidden h1 for screen readers). **Spend** first as a `ListRow` (`$3.40 of $10.00`, pushes `/spend`; still a button named "Spend", which lane A's `spend.e2e.ts` uses). Then the drawn groups with real data: **Models** `01` (one `FieldRow` per connected provider, "Connected", **Manage** opens `/settings/models/<id>`; as drawn, a Field Row rather than the brief's List Row), **Budget** (Daily cap `$10.00` with **Change** opening lane A's `CapsLayer`; fixed "At the cap: Paid models wait until 00:00 UTC."), **Review** (fixed "Before anything lands: You review every task's changes."). Then `Signed in // <email>`, a "Sections 04" header (the brief's "All settings" collided with the tests' non-exact "Settings" heading in lane A's `spend.e2e.ts` and `form-factors.e2e.ts`) and the frame's section list. Notifications, Stop at the cap and Risk 3 are left out (no data). |
| `settings--phone-section` (phone only) | The same page scrolled to the full section list: Models (count `01`), Tasks, Appearance, About (the update square while a version is on offer). Each pushes `/settings/<section>` with a TopBar back ("Back to Settings"). |
| Desktop frame and head (D12, owned by C5) | `SettingsFrame`: page head `Settings // <email>` (GET /api/me via the shell's viewer) and "Settings"; the 204 px nav "Settings sections" of NavItems; content up to 720 with each section's head (title + one line). `/settings` opens Models. Opening a section moves focus to its heading (Models: ProviderSettings' own heading, until C5). The top bar's Settings button stays `current` (F3), never primary. The desktop `settings--page` (Models) waits for C5. |
| `settings--tasks` (U-23) | Review as a fixed FieldRow; "Download sources" SectionHeader with count (npm included) and **Add source**; the caption; one `ListRow` per source: name as written, meta `Read only // Your key // Whole host // Built in // All projects` (or the project names), a detail line with the url in code type (it wraps; the middle cut is gap 6), the risk as a `Badge` word from `riskWord()` (neutral / warning / critical), and a trailing **Remove** (not on npm; on a phone it sits in the row's overflow menu, since the badge and Remove side by side squeezed the meta to a few words). Remove: off the list at once, F7's Undo toast for 6 s, the store above the page so Undo works after leaving; the delete runs when the toast leaves (unchanged logic). Loading: skeleton rows; failed: `EmptyState tone="critical"` or a critical Banner over a last good list, both with **Try again**. |
| `settings--add-source` (U-23) | `AdaptiveDialog` form size: Name (80), Address (checked as typed past 8 characters, the server's rule in words), Projects, **Add a key** reveals Key header (`Authorization`) and a `SecretField` edit "Key". A live preview (`aria-live`) of the meta line and the risk Badge. **Add** primary, off with a visible reason ("Needs a name and an http or https address." / "A key needs an https address." / "Needs a key header and a key."). Closing with typed text (Escape, scrim, close) asks `ConfirmDialog` "Discard changes?" (Discard / Keep editing, focus on Keep editing); Cancel discards. A key is never kept: the draft is cleared on every close. |
| `settings--appearance` (U-24) | One FieldRow "Theme" whose value is a single-choice `FilterChipGroup` (radio group): System, Stone (tooltip "Light"), Graphite (tooltip "Dark"). Stored values stay light / dark / system in `warpcore.theme` through theme.ts's store (the same one the command menu uses). Applies at once, silently. Stacked on a phone. |
| `settings--about` (U-25) | "This app": FieldRow **Version** (the server's version for owners, else this build's name, "Development build" on a dev server; "New version ready" while a newer build is on offer) with **Reload app**; ToggleRow **Update automatically** (departure 6.4.4). "Server" (owners only; a 404 draws nothing): FieldRow **Version** with the status line (`role="status"`: Not checked yet, Checking, Up to date, `<v> available`, `Updating // <step>`, Restarting, or the error in critical ink, or the server's `off` reason) and **Check for updates**; ToggleRow **Check for updates automatically** "When the server starts, and every 6 hours."; "Recent" with up to three `LogRow`s (`Nov 9 03:15`, version, how it ended, backup). |
| `settings--about-update` | The same with an offer through the helper: **Update to <version>** (primary, `loading` while updating) and **Reload server** (secondary, whenever `canReload`, as today). The About nav item and the Settings button carry the square mark. While updating or restarting it looks every 3 s and reloads on the new build (unchanged code). |
| `settings--about-blocked` | Both buttons off, focusable, described by one visible line "Waits for Migrate vault login, Add drift check". |

Help: `docs/help/download-sources.md` and `docs/help/about.md` (new).

## Left out, and why

- **Phone "All settings" facts** (`03 connected`, `02 sources`, `System`, `Up to date` / `1.6.3 ready`) and the **desktop NavItem index**: `SettingsFrame` draws its own NavItems and takes no per-section fact or index (gap 1). Models shows its count as the NavItem mark; About shows the update square.
- **`Signed in // <email>`** sits above "All settings", not at the very end: the frame has no slot after its list (gap 1).
- **Add source on a phone is a full-height sheet, not a pushed screen.** A pushed screen needs its own address (route.ts is frozen, F3) or a screen in place of the section, whose head the frame always draws. The sheet keeps the same form, Discard rule and keys. Question 3.
- **The command for an update without the helper stays behind "Show the command"** (the one-click updates lane's 50fcbd0 rule: no raw command up front, with the help link). The brief draws the CodeBlock open; this is a restyle only.
- **`UpdateStatusRow` / `AutoCheckSwitch` not used** (gap 2): the row always draws Check for updates and a second action (Restart to update / Reload app), which would put dead or wrong controls in both groups. Built from `FieldRow` + `ToggleRow`, the parts the update kit itself is made of.
- **Notifications, Stop at the cap toggle, Risk 3 and up, Ask before merge toggle**: no data (spec), shown as facts or left out.
- **Phone section TopBar** shows back only, no small title: the frame's section head shows the name right under it (the doubled name looked wrong). The brief says "back, the section's name". Question 4.

## Unicron gaps

1. **`SettingsFrame` section rows**: no `index` on desktop, no one-line fact per section on the phone list (NavItem has `description`; the frame does not pass it), no slot after the list (the signed-in line). Screens: `settings--page`, `settings--phone-section`, D12.
2. **`UpdateStatusRow`**: `onCheck` and the second action can't be left out, and the version line always adds a channel name. Warpcore's "This app" has no check, and the server's actions are Update to <v> (primary) and Reload server only when `canReload`. Screens: `settings--about*`.
3. **`SettingsFrame` head focus**: the app moves focus to the section's `h2` (the brief's rule), which then shows the focus ring after a deep link; the app hides it in `app-extension.css` (one rule, `[data-slot="settings-frame-head"] h2:focus`). The frame could own "focus the heading on open" and draw no ring for it.
4. **`SettingsFrame` head in the 204 px column**: the page head's overline `Settings // <email>` is cut at the list's width on a desktop. Screen: D12.
5. **`ListRow` on a phone**: the badge and trailing action hold a right-hand column down the whole row, so the meta line is cut early (`READ ONLY // YOUR KEY // WH…`). Screen: `settings--tasks` phone.
6. **`TruncatedText cut="middle"` inside a `ListRow` detail** cut both ends of a short address on a phone (`https://regi…ry.npmjs.or…`). The app shows the address wrapping instead. Screen: `settings--tasks` phone.
7. Base UI's tooltip popup has no `tooltip` role (tests use `[data-slot=tooltip-content]`, as tasks.e2e does).

## Tests

- `src/settings/server-updates.test.tsx`: new words (Update to <v>, Reload server, Check for updates automatically, `Updating // <step>`, `<v> available`), focusable-disabled buttons with the "Waits for" reason, `statusLine()` for each state. 14 tests.
- `src/settings/source-settings.test.tsx`: risk as a word, the meta line, no Remove on npm, Add source preview and body, no key when the server can't keep one, Undo and the delayed delete. 9 tests.
- `e2e/settings.e2e.ts`: deep links and focus on the heading; `/settings` opens Models; the email in the head; the theme chips store light, dark and system (and arrows, tooltip "Dark"); a saved setting raises no toast or banner; the update mark on Settings and on About, blocked buttons described by "Waits for"; the phone's drawn rows, Change opens Caps, sections push and Back returns; fits and axe at iPhone, sideways, folded Duo, iPad 820 × 1180 and laptop over three sections. The deploy and auto-update tests keep their assertions; Reload app is now one section deeper (About), so two steps back where there was one.
- `e2e/sources.e2e.ts`: the risk word, npm without Remove, live check of the address, preview, key masked and never shown; a key is never kept (Discard asks with focus on Keep editing, the form reopens empty, nothing in storage); Undo after leaving the section (kept); axe and fit on a phone with the sheet open.
- Lane C's `e2e/providers.e2e.ts`: its `settings()` helper now opens the Models section from the nav (on a phone Models is pushed).

### Foundation tests changed by one locator each (forced by this slice; the integrator resolves)

- `e2e/routes.e2e.ts`: the section headings are Tasks and About (were Download sources and Updates; 3 locators, one rename each), Appearance `exact`; and `sections()` is `exact: true`, since the new "Settings sections" nav matched "Sections".
- `e2e/install.e2e.ts`: the theme is picked as the Stone radio in Appearance (was the Light toggle).

## Questions for Sean

1. Theme chip words System, Stone, Graphite with Light / Dark tooltips (cross-app question 8, Warpcore question 6) — built as picked.
2. A source's risk as a word, not three bars (question 24) — built as picked.
3. Add source on a phone: a full-height sheet (built) or a pushed screen with its own address (needs a route).
4. A phone section's TopBar: back only (built) or back plus the section's name above the same name as the head.
5. The phone's provider rows as drawn Field Rows with Manage (built) rather than the brief's List Rows.
6. The docs address question stands (one-doc read vs the `?chat=` link).

## Not verified

- CI (nothing pushed). Windows (browser tests never run there).
- The real `CapsLayer` from lane A (this branch has F4's seam; same props).
- The update flow against a real server and helper (unit and fake-API tests only).
- The DSA ratchet's look-alike count by its own tool: estimated with `lookalikes.cjs` = 0 (baseline 0); `className` on Unicron parts counted by reading: none added.

## Verification

All from `/home/user/wt/warpcore-docs` with `WARPCORE_E2E_PORT=5491` (port free when checked; every server was Playwright's own and stopped with it). Logs in `$SP/wc/`.

| Command | Result |
|---|---|
| `pnpm --filter @warpcore/web exec vitest run src/settings` | 30 of 30 |
| build + `playwright test e2e/settings.e2e.ts e2e/sources.e2e.ts` (final code) | 30 of 30 |
| `pnpm check > c4-check.log` | exit=1 twice, both machine load (load 20 to 27 from the other lanes): run 1 had 15 browser failures, all fixed (routes, providers, spend phone, form-factors locators, perf); run 2 died earlier on API hook timeouts (`Hook timed out in 10000ms` in 6 API files this slice never touches) and 2 timing tests in lane B's `conversation.test.tsx` (32 of 32 alone) |
| Steps one by one (`c4-steps.sh`, `c4-steps.log`) | typecheck 0, lint:tokens 0, web tests 0, API tests `--no-file-parallelism` 0, other packages 0, manifest 0, build 0, perf:bundle 0 (initial JS 366.5/369.5, CSS 38.3/38.5, lazy 438.1/451.5, total 2268.8/2319.5; no budget raised), ds:ratchet 0 (lookAlikes 0/0) |
| `pnpm a11y` (`c4-a11y.log`) | 537 of 538; the one: `perf.e2e.ts` mid-range phone `readyMs` 4868/4650 at load ~20. Alone: **pass** (twice) |
| After the last commit (`0045a4a`) | lint, ratchet, perf:bundle, settings unit tests and `settings` + `sources` browser tests re-run green; not one more full a11y pass |
| `pnpm shots --out shots/after/warpcore/c4 -g settings` | 48 of 48 (phone, desktop, medium; both grounds) |
| `SHOTS_SEAN_OUT=… pnpm shots --sean …` (page phone only, the rest phone and desktop) | 28 pictures, looked at: page beside `mobile-15-settings.png` (same order and row pattern; Agents became Models with the one connected provider, Budget's toggle became a fixed fact, Review's toggle and Risk row became the one fact; the section list follows), tasks, add source, appearance, about, about with an update, blocked, phone section. Settings scenes take `world: { tasks: [] }` so no needs-you strip lies over the page. |

## rules.md §12 self-check

- One primary per screen: About-update has Update to <v> only; Add source has Add only; the others have none. The top bar's Settings is `current` (inverted), never primary; New chat stays the bar's one primary.
- No live colour or yellow on these screens (the strip is the shell's; scenes take it away). Risk Badges carry words; the critical tone backs "Higher risk" only.
- Spacing from the scale (gap-2/4/5/8, pt-2/4/6); type from roles (`type-caption`, `type-meta`, `type-code-inline`); no colour, radius or spacing literals; no `className` on a Unicron part; no glass, no gradient.
- Content first: each section's rows read first; the long head on a desktop is the page's own heading (exempt).
- Not measured with the density meter (no APCA meter run here).
