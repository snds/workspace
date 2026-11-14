# Hand-off: U2 docs and release prep (Unicron 1.0)

_By Claude Fable 5.2 · Claude Code (cloud) · 2026-11-14. Checkout `/home/user/unicron`, branch
`claude/keen-ritchie-q2hgb2`, 3 commits on top of `a9b39f4`: `c700243` (playground), `b6d8d1e`
(docs), `b7e6c64` (changeset, notices, licences). **Nothing pushed.** Working tree clean._

## 1. State

All from the committed tip `b7e6c64`.

| Check | Result |
|---|---|
| `pnpm tokens:build && pnpm typecheck && pnpm lint && pnpm lint:tokens && pnpm build && pnpm test && pnpm -r pack --dry-run` | **exit 0.** Lint: the same 2 old warnings (`run-trace.tsx:97`, `agent-prompt.tsx:379`). Contrast: 2916 gated measures pass in 8 modes, 330 named exceptions, 440 reported only (all unchanged). Unit tests: 104 files, 1475 tests, plus 39 node tests. Icon data, icon map and the sonner copy are current. |
| Browser suite (`cd apps/playground && PW_PORT=4941 PW_EXECUTABLE_PATH=/opt/pw-browsers/chromium npx playwright test`) | **554 / 554** (was 543: +12 for four new views, −1 for the removed showcase view). Chromium only. Run on the tree before the last docs-only edits; no code changed after it. |
| `npx changeset status` | major for `@unicron/tokens` and `@unicron/ui` |
| `pnpm ds:ratchet` | not runnable here. The stand-in reader (`scratchpad/u2/scripts/dsa-read.mjs`) counts 0 className, 0 style, 0 spread, 0 raw controls and 0 look-alikes in `apps/**` now (12 and 5 before, all in the showcase). |
| Links | every relative link and anchor in README, DESIGN.md, CONTRIBUTING.md, `docs/**` and the package READMEs resolves (script: `scratchpad/u2docs/links.mjs`). Every table has even columns. |

Ports: 4937 and 4941 were free (a connect was refused). I started `vite preview` on each myself
(working directory `/home/user/unicron/apps/playground`; the page it served had the md5 of this
checkout's `dist/index.html`). I stopped both; both ports are free and no vite process is left. I
killed nothing I did not start.

## 2. What I changed, by task item

1. **`packages/ui/src/index.ts`: no change needed.** I compared every module's exports with the
   root's by the type checker (`scratchpad/u2docs/exports.mjs`). Every component is exported. What
   stays out is the helper list `index.test.ts` already holds, plus the internals of
   `app-frame-context`, `dialog-size`, `security/parts`, `menu-width` and `use-viewport`.
2. **docs**
   - `docs/03-components.md`: rewritten. A module table by area (shell, actions, forms, rows and
     data, feedback, overlays, chat and content, layout, security) with a row for every module;
     about 25 stale rows fixed (input, label, field, tabs, toggle, select, dialog, sheet, empty,
     progress, spinner, indicator, chip, update-status, the security rows, the duplicate
     `app-frame` rows). Then the conventions every component shares, and notes by component. The
     motion section is kept word for word. The security section is now a summary that points at
     the specs.
   - `docs/02-tokens.md`: checked against the built CSS by script
     (`scratchpad/u2docs/tokens-doc-check.mjs`): 23 type roles, 12 swatches, all 30 hex values,
     the scrim knobs, the sizes and every variable it names match. Three lines corrected: what
     `--motion-tick` and `--motion-spin` time (the Spinner is on the tick role), and "no role sets
     a colour" (three utilities add a default ink).
   - `docs/04-patterns.md`: the catalogue uses the 1.0 parts. The promotion log has a note and 12
     rows dated 2026-11-13: the look, the icons, the components Figma draws, the shells, the parts
     from the briefs (all "seeded; no app PR, no DSA record"), `CalendarEvent` (for Sean), and
     the reversed or retired decisions (pill chips, phone icon actions, dialog size names, the
     fullscreen sheet, the parked Fab, the capsule and pivot). The frosted-menu reversal row was
     already there and stays.
   - `docs/01-principles.md` and `README.md`: four consumers (Vale, Warpcore, Lockdown,
     Synapse). Rule 1 is back to its original words. A note under the rules says the app-theme
     files and `CalendarEvent` bend it, as an open question, with the other way for each. It also
     says rule 3 was set aside once (the seeded components). The "planned" security table is now
     "built".
   - `docs/06-contributing.md`: four consumers; the token lint's class rule; the six browser
     specs and three rules for them (a free port, no glyph widths, wait for the fonts); what
     `pnpm test` holds in ui; "what a new or changed component needs"; "docs that move with a
     change"; the seeded form of a provenance header; a major ships a migration guide.
   - `docs/specs/security/agent-prompt.md`: a 1.0 section (the chat and c-parts hand-offs asked
     for it), and the stale lines below it fixed. `docs/specs/security/README.md`: the
     AgentPrompt row and the crown-jewel gate's closed item.
   - `CONTRIBUTING.md`: the app names.
3. **`docs/05-consuming.md` and the new `docs/07-migrating-to-1.0.md`.** The guide follows the
   order asked for: data-theme; the icon codemod; primary and secondary; the role table; type
   utilities old to new (with the old sizes, read from `main`); radius; removed and changed props
   and knobs (the 48 removed knobs and 8 moved values are a diff of `main`'s built tokens against
   this build); renamed frame parts; the new shells, with one worked tree; fonts; a checklist.
   05 now points at it, uses 1.0 versions, and has the 600 / 1024 width classes.
4. **`DESIGN.md`**: rewritten for Industrial Spec. Front matter extended (grid-dot, on-fill,
   display, the full critical set, the scrim) and checked against the built defaults; the role
   list at the end matches `semantic.json` (swatches and motion roles added).
5. **Playground.** `showcase.tsx`, `views/showcase.tsx`, `security.tsx` and
   `security-approvals.tsx` are deleted. What only they showed moved into views: `live-layers`,
   `icon-button`, `fold-panes`, `approval-sheet-states` (new), and additions to `icons`,
   `empty-state`, `large-type-view`, `crown-jewel-gate`. `parts.spec.ts`'s "one Escape closes a
   layer" check opens `live-layers`, and now fails if a trigger is missing (it skipped it
   before). `rules.spec.ts` no longer lists the showcase.
6. **Changeset.** `.changeset/unicron-1-0.md` already existed (the fix passes wrote it). It is
   still the one major for both packages. I rewrote it shorter: the three things to do first,
   the link to the guide (an absolute GitHub URL, since the text lands in each package's
   CHANGELOG), what breaks by area in a line each, what is new. Three lines were wrong against
   the code and are fixed (section 4). The three pending changesets are untouched.
7. **NOTICE and READMEs.** Root `NOTICE` and `packages/ui/NOTICE` name Geist and Geist Mono
   (SIL OFL 1.1, installed as packages, not redistributed), the copy of sonner (MIT) and the
   dependencies by licence, beside Carbon. Both package READMEs updated, each with a licence
   section.
8. **`/home/user/workspace/07-projects/29-unicron/impl-2026-11/unicron-questions-for-sean.md`**:
   115 numbered items in five groups, each with what was built and the other way, and a "start
   with these nine" list. The contrast group carries the measured numbers from the current run.
   I also added one row for it to that folder's `README.md`. Neither is committed (the workspace
   repo is the orchestrator's).

## 3. Decisions I made

1. **Licence files.** I added `packages/ui/LICENSE` and `packages/tokens/LICENSE` (copies of the
   root file). Both manifests list `LICENSE` in `files` and neither tarball had one (U1 open
   issue 7). The dry-run pack shows them.
2. **The deprecated frame shims stay.** `AppFrameNav`, `AppFrameNavItem`, `AppFrameNavEnd` and
   `app-frame-deprecated.tsx` are kept: the changeset and the guide call them deprecated, and
   the four apps are mid-move. Removing them is a later, breaking step.
3. **`separator.tsx`** gained a provenance line. It was the one component without one.
4. **Commit trailer.** The task text named "Claude Opus 5.5". This step ran on Claude Fable 5.2,
   which is what the session's attribution rule gives, and what the two fix passes used. My
   three commits say Fable 5.2.
5. **I did not edit the contract or rules.md.** The four places where the build followed Figma
   over them are item 109 in the questions file.
6. **`CONTRIBUTING.md` names Fontface** as a consumer. I kept it and asked (item 110).

## 4. What a reviewer should distrust

- **`docs/03-components.md` and `DESIGN.md` are my words**, written from the code, the contract
  and the hand-offs. I checked props and numbers against the source where I could, by grep and by
  the type checker. I did not open every component. A wrong prop name in a table row is the
  likeliest kind of error.
- **Three corrections to the earlier changeset**, each checked in the code: `PopoverHeader` has
  no close button by default (`showCloseButton` adds one); `SheetHeader` keeps 16px at the sides
  (it lost only its vertical padding); there was never a core `--c-nav-*` knob (the removed frame
  knobs are `header-height`, `nav-item-width`, `pivot-width`).
- **The migration guide's "was" column** for roles is prose ("a grey fill"), read from `main`'s
  built CSS. The type sizes and the knob lists are exact.
- **The new views** were looked at in the browser at 1440 and 390, in vale / stone and
  warpcore / graphite, and every live layer was opened by script (pictures in
  `scratchpad/u2docs/shots/`). They follow no Figma frame: they are demos of states.
- **The ratchet count** is the stand-in reader's, not dsa's.
- Chromium only, as every step before this one.

## 5. Open

1. After the merge, lower the ratchet baseline where dsa can run: `pnpm ds:ratchet --update`.
2. `docs/specs/security/risk-tier-badge.md` still says Material Symbols in its Android row (it
   describes a native build; left for Sean, item 101).
3. The tokens package has no `NOTICE` of its own (item 111).
4. Not done from earlier requests, and still open: a motion contract entry for the tab bar's
   minimize and for pull to refresh; the stylesheet's dead AppFrame grid rules; `overrides.json`
   for `toggle.tsx`; the `key` and `link--off` icons; the security set's swap onto the shared
   Field Row and dialog.
5. Versions stay 0.24.0 and 0.16.0 until `changeset version` runs.
6. The workspace file and its README row are written, not committed.
