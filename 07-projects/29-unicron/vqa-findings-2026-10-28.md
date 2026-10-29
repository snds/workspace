# Unicron — open visual QA findings, 2026-10-28

_Checked against `main` at `008c368` (Version Packages #59) on 2026-10-28. It deduplicates the Button runs U1 (2026-10-24), R3 and R5 (2026-10-27) and R3 round 3 (2026-10-28), whose reports live outside the repos at `~/Projects/vqa-trial/`. None of the findings is fixed on `main`. Sean's own round-2 note: Unicron is shadcn-based and already a trusted output, so what matters is the detailed misses a human eye might skip. Logged by Claude Opus 5.5 · Claude Code · Work MBP._

## To fix <a name="fix"></a>

1. **The Options menu blanks the page.** <a name="u-menu-crash"></a> `DropdownMenuLabel` is used outside a group (`showcase.tsx:256`, `dropdown-menu.tsx:61-73`). Wrap it in `DropdownMenuGroup`; optionally make the label safe on its own.
2. **The destructive focus ring is too faint.** <a name="u-destructive-ring"></a> It is 1.43:1 in light and 2.86:1 in dark, against a 3:1 floor (`button.tsx:18`). Drop the destructive ring overrides so it uses the shared `ring-ring/50`. In the same change, add the destructive and `aria-invalid` rings to the contrast gate (`contrast.mjs:147-151`), which is why this passed CI.
3. **The inline link has no underline at rest.** <a name="u-inline-underline"></a> It is 2.98:1 against its sentence in light and 1.29:1 in dark (`button.tsx:19`, `:36`). Underline `size="inline"`.
4. **The playground's LIGHT column renders dark in dark theme.** <a name="u-light-scope"></a> The tokens build emits light tokens only on `:root` (`build.mjs:120-139`). Emit a `.light` scope that mirrors `.dark`, and use it at `App.tsx:27`.
5. **Command scrolls the whole window on mount.** <a name="u-command-scroll"></a> cmdk's `scrollIntoView` on the auto-selected item moves the page, so the playground loads scrolled past Button. Any app with an inline Command inherits it (`command.tsx:7`, `:157`). Scroll only the list, and not on mount.
6. **The DialogActions demo spills out of its card** by about 16 px (`showcase.tsx:137` against `dialog.tsx:152`). <a name="u-dialog-demo"></a>
7. **The playground's sticky header** <a name="u-playground-header"></a> is see-through (`App.tsx:11`) and five lines tall at 375 px (`App.tsx:13`). Make it opaque and hide the subtitle on phones.
8. **The playground doesn't show every Button.** <a name="u-button-matrix"></a> No lg, icon-xs, icon-lg or plain xs; one disabled Button; no `aria-invalid`. Add a variant × size matrix with disabled and `aria-invalid` rows.
9. **Write the disabled-contrast exemption into `docs/02-tokens.md`.** <a name="u-disabled-doc"></a> The disabled label reads Lc 35 in dark; WCAG exempts disabled controls, but the docs don't say so.
10. **Ghost-destructive hover is nearly invisible on muted fills** (`button.tsx:23`). <a name="u-ghost-hover"></a>
11. **Motion uses off-system timing.** <a name="u-motion-tokens"></a> Button uses `transition-all` on Tailwind's default curve (`button.tsx:10`); the dialog enters in 100 ms, under the 120 ms floor (`dialog.tsx:37`, `:102`); the toast enters in 400 ms on plain `ease` (sonner). Map Tailwind's default transition to the motion tokens and use them in all three.
12. **The Spinner ignores reduced motion** (`spinner.tsx:12`). <a name="u-spinner-motion"></a> Needs Sean's call; the fix would be `motion-reduce:animate-none`.

## Not code <a name="not-code"></a>

- **Button has no design reference image,** so it can only be checked against itself. A Figma frame of every variant × state in light and dark would let a review compare against intent.
- **Engine notes** (the visual QA tool, not Unicron): `--freeze` rewinds entering overlays to frame 0; `--full-page` captures fail their verifier; single-background colour cues; very fast entrances can't be caught part-way.
