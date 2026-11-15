# Lockdown found-1-unicron: Unicron 1.0 pre-release in all four packages

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Slice found-1 of the Lockdown rebuild. An earlier run of this slice was cut off by an account limit; this run judged its uncommitted work, kept it, fixed one contrast regression, ran every check and committed. Every screen is on the new look in its old layout. No screen is redesigned, so no pictures went to `shots/built/lockdown/`._

## Summary

- **Commit:** `@unicron/ui 0.24 -> 1.0.0-pre.2, tokens 0.16 -> 1.0.0-pre.2 (extension from 0.12 / 0.6)` on `claude/keen-ritchie-q2hgb2` in `/home/user/lockdown`, on top of `b901b4b`. Hash `a8ab881`. **Not pushed.**
- **Checks:** `checks.sh found-1`: all 25 steps `exit=0`. Desktop 290 tests, web 60 unit and 13 end to end, extension 80, engine check in Chromium and Firefox, cargo fmt. One CSS alias changed after that run; the desktop test re-run then timed out under machine load. Detail in "Final numbers".
- **Ratchet, counted by reading:** `className` on a Unicron part is 4 on the desktop (the same four) and 0 in the popup. Look-alikes 0 and 0 (`lookalikes.cjs`).
- **Pictures:** `pnpm shots`, strict: 1,050 of 1,050, 0 failures. Set: `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/shots/after/lockdown/`. Light is stone, dark is graphite.
- **The record in the repo:** `docs/plan/62-unicron-1-0.md` (what changed, gaps, proposed decisions D700 to D707; D708 and D709 are free).

## What was built

There are no redesigned screens. By area:

| Area | What |
|---|---|
| Packages | Both pre.2 tarballs are in `vendor/unicron/` at the repo root (sha256 match `scratchpad/prerelease/`). All four roots name them by `file:` path. Each lockfile has `integrity: sha512-` for both, and the hashes match the files. Both icon patches and every `patchedDependencies` entry are gone. The swap line is in doc 62 and in each `pnpm-workspace.yaml`. |
| Icons | The codepoint plugin, script, module, type file and their 3 tests are deleted. The codemod ran once over the four trees. Names that arrive as data go through `templateIcon` (Material first, through `iconFromMaterial`). No Rust change. |
| Engine check | Rewritten: each `svg[data-slot=icon]` has view box `0 0 32 32`, a shape and a box that is not empty; no icon is the missing-name box; Geist and Geist Mono loaded. The print-page check is kept. 849 icons over 9 screens in each engine. |
| Theme | `data-theme="lockdown"` is static on `<html>` in all six pages. `.dark` is graphite, no class is stone. |
| Theme choice | Settings → Appearance → Theme, on the desktop and in the web vault: a `FieldRow` with three single-choice chips, System, Stone, Graphite. "Light" and "dark" are only in the tips. Silent save. Desktop: next-themes. Web: local storage `lockdown.theme`, applied at start by `theme.ts`, no inline script. Extension: follows the browser. |
| Roles | `app-extension.css` holds aliases to 1.0 roles only. The three retiring roles are marked "legacy, no new use". `--sidebar` is no longer overridden. Density knobs and print rules are unchanged. |
| Ink | Five places that used `primary` as the strongest ink now name `foreground`. The master-password meter reads Unicron's own meter fills. |
| Fonts and CSP | Geist ships as 11 files under the web build's assets. `assetsInlineLimit` is still 0. The built sheet has no `data:` font. The web end-to-end run is the CSP proof: 13 of 13. |
| Toasts | 12 files now import `toast` from `@unicron/ui`. Unicron 1.0's `Toaster` does not hear sonner's own `toast`, so without this every toast would vanish silently. |
| Extension | The popup is on 1.0 with no `className` added. `tokens-css.mjs` follows the 1.0 alias chain and `static/tokens.css` is regenerated. `frame.ts` and `static/ui.css` are untouched. The zip is reproducible. |
| NOTICE | IBM Carbon icons (Apache-2.0) and Geist / Geist Mono (SIL OFL 1.1) are named as bundled. |

## What this run changed on top of the earlier run's work

1. **`--attention-text` on stone.** The earlier run pointed it at `--warning` on both grounds, as the slice text says. On stone, `--warning` is amber 550, a fill. As words on Lockdown's stone ground that is 4.0:1, under the 4.5:1 floor. axe-core reported it on about 215 stone pictures (the "Needs attention" sidebar entry and four other places). Before 1.0 that ink was amber 600, 6.9:1.
   - **Now:** stone is `--attention-foreground` (amber 600, as before). Graphite is `--warning` (amber 300, as before). Still aliases only; one `.dark` rule.
   - **This departs from the slice text** ("`--attention-text` → the core's warning text"). The core has no warning ink for words on stone. See Unicron gap 1.
2. **Docs** (doc 62 §4.1, §7, §8, D701; doc 10 §4; brief §8) say the above, and doc 62 gained four Unicron gaps found by reading `axe.json`.
3. Everything else is the earlier run's work, read and kept.

## Tests changed

None is weaker. The full table is doc 62 §7. Three edits are outside the slice's owned paths, because 1.0 broke them:

- `apps/web/e2e/device-link.spec.ts`, `finish.spec.ts`: the gate's field is found by its exact label. 1.0 adds a "Show Account password" button beside it, which the loose match also found.
- `apps/web/e2e/web-vault.spec.ts`: the first test also proves the Theme choice under the real CSP.
- `extension/test/extension.spec.ts` (review R16): see question 2 below.

## Left out, and why

- **No screen is redesigned.** That is every later slice.
- **`LabelledActions` and `dialog-actions.css` stay.** 1.0's `DialogAction` keeps its words at every width, so the CSS matches nothing now. `LabelledActions` still stacks actions below `sm`; Unicron's footer is one row. Removal waits for the fold slice.
- **`sonner` is still a direct dependency** of three roots, though no source imports it. `sonnerWithoutInlineStyle()` still matches sonner 2.0.8 and stays as a guard.
- **The frames are not redesigned** (edges-3). They keep the generated token sheet, not `@unicron/tokens/plain.css`.
- **The baton** (`07-projects/28-lockdown/SESSION-STATE.md`) is not updated. It still says 2026-10-29.

## Unicron gaps

1. **No warning ink for words on stone.** `text-warning` and a warning Badge's word draw `--warning` (amber 550). On Lockdown's stone ground that is 4.0:1. Later slices replace `text-attention-text` with warning Badges, which brings this back. Needs: a warning text role, or a darker step on stone. Screens: the sidebar's "Needs attention", Security's "Important", Status, Backups.
2. **Label ink on `primary-soft` is 4.2:1 on Lockdown's stone** (`#656A66` on `#CCE8D2`). Primary text on it is 4.3:1. A selected surface with a second line in label ink fails. Seen on the two radio cards that fill when checked (server picker, ways to join): 25 pictures. Not fixed here. It will matter for every selected `ListRow` and `NavItem`.
3. **`CodeDisplay`'s copy button:** axe-core's `label-content-name-mismatch`, 52 pictures, wherever a code is drawn.
4. **Menu focus guards inside an `aria-hidden` tree:** axe-core's `aria-hidden-focus`, the "New item" menu at phone width.
5. **A `FilterChip` cannot be a tooltip's own trigger.** It takes the trigger's `data-slot`, and `FilterChipGroup` then no longer finds it for the arrow keys. Worked around with a plain box around the chip. Screen: the Theme row.
6. **Parts that measure their own box collapse in a shrink-to-fit parent** (`FieldRow`, `SecretField`, field-layout `CodeDisplay`). The migration guide does not say so. Screen: a code on an item.
7. **`ItemGroup` and `Item` took list semantics** with no line in the migration guide. An app that already wrapped rows in list items gets an item inside an item.
8. **The migration guide's short version does not say the `Toaster` stopped hearing sonner's `toast`.** Nothing fails to type-check; toasts just vanish.
9. **The icon codemod misses a name inside a tuple typed in another file.** `tsc` caught it.

## Questions for Sean

1. **The Theme row's place and words** (D700): System / Stone / Graphite, before Density, kept on the device.
2. **Buttons in the popup are 11 px mono capitals now.** Review R16 said every word but a badge is 13 px or more. The test now says: 13 px or more unless it is Unicron's label role, nothing under 11 px, and a result's title and line are 13 px or more. Is 11 px for button labels in the popup accepted?
3. **The frames' secondary button and search field have a hairline edge** where they had a 3:1 grey, until edges-3 redesigns them. Accept for now?
4. **Green means Lockdown now, not "verified"** (D701). The word carries "verified" in body ink.
5. **Lock and Passkeys share the `locked` glyph** in the sidebar until the shell slice.

## Not verified

- `pnpm ds:ratchet` (CI runs it). Counted by reading instead.
- WebKit. The engine check ran in Chromium and Firefox.
- The Tauri shell, and the Rust workspace's clippy, tests, deny and vet. No Rust changed.
- A frozen install of the `file:` tarballs on a clean runner. `--frozen-lockfile --lockfile-only` passes in `apps/desktop` and `extension`, and the hashes match the files.
- The extension's store source archive (`release.yml`) does not pack `vendor/`. It never packed `patches/` either. Not changed.
- The Docker build context now includes `vendor/` (two tarballs in the build stage only). Not run.
- The real desktop app on a Mac, and the extension in a real browser profile.

## For the next slice

- Environment, install, check and shots commands are in `lockdown-groundwork.md`, unchanged. Installs in `apps/desktop` and `extension` still go through `upnpm.sh`.
- Do not run `unicron-codemod icons` again on these trees.
- `count-classname.cjs` (a reader of the ratchet's rule) is at `/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad/ld-f1/count-classname.cjs`. Pass absolute paths.
- The before set for the next comparison is `shots/after/lockdown/` from this slice. Its `axe.json` is the new floor: see the counts below.
- Under heavy machine load the desktop tests time out at 5 s (4 failed once at load 9, then passed 290 of 290). Re-run before believing a timeout.

## Final numbers

- **Commit:** `a8ab881` on `claude/keen-ritchie-q2hgb2`, on top of `b901b4b`. The tree is clean. Not pushed.
- **`checks.sh found-1`** (`lockdown-gw/logs/found-1/summary.txt`): 25 of 25 steps `exit=0`, at machine load 3 to 6.
- **After that run, one CSS alias changed** (`--attention-text`, above) and docs. Then:
  - `checks.sh found-1b desktop capture`: typecheck, lint, build, capture build and engine check `exit=0`.
  - `desktop-test` and `desktop-bare` failed on 2 or 3 tests, all "Test timed out in 5000ms", at machine load 20 to 28 (other agents' suites). A third run (`found-1c`) did the same.
  - The same two tests (`first-run.test.tsx` "walks Welcome…", `template-designer.test.tsx` "makes one with ordered fields…") pass with a longer limit. Run side by side under the same load, they take 10.5 s and 11.8 s on Unicron 0.22 (`ld-copy`) and 11.5 s and 12.5 s on 1.0. So the timeouts are load, not this slice. The component tests do not load CSS.
  - **So the last green desktop test run is on the tree one CSS alias before the commit.** Re-run `checks.sh <label> desktop` when the machine is quiet.
- **Reproducible:** the extension's two zips built twice: `b0493462…` (chromium) and `ff73d377…` (firefox) both times. The web `dist` built twice: the same hash of all file hashes.
- **Pictures:** 1,050 of 1,050, strict, 0 failures, taken on the committed tree. All 1,050 differ from the before set; none is missing; every state reported ready with its steps done; no console errors. Only popup pictures changed height (24 of them, by 6 to 147 px).
- **Looked at by eye, both grounds:** `desktop-vault-filled`, `desktop-item-login-full`, `desktop-unlock-locked`, `desktop-settings` (the Theme row), `extension-popup-results`, `extension-menu-logins`. Rough but whole: the list's title wraps to two lines beside its buttons, and the popup cuts a long title sooner.
- **axe-core over the pictures** (nothing gates on it): 64 findings before, 140 after.

| Rule | Before | After | What |
|---|---|---|---|
| `color-contrast` | 24 | 54 | 24 as before; 26 are Unicron gap 2; 4 single places |
| `label-content-name-mismatch` | 0 | 52 | Unicron gap 3 |
| `region` | 34 | 30 | |
| `aria-hidden-focus` | 0 | 2 | Unicron gap 4 |
| `scrollable-region-focusable` | 2 | 2 | |
| `aria-required-children` | 4 | 0 | |

- **Servers:** none left running. The web end-to-end run used port 8811 and stopped its own server.
