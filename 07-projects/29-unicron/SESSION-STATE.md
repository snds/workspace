# SESSION-STATE — Unicron (+ DSA)

_Last updated: 2026-10-15 — 0.1.0 released; PRs #2 and #3 ready for Sean (checkpoint)_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: Unicron is the shared design system for Mailbird, Synapse, and Lockdown. DSA (`snds/dsa`) is its analytics sibling: pattern-candidate detection, adoption metrics, ratchet. Both repos were created by Sean on 2026-10-15 and are being scaffolded.
- **Current focus**: both repos live. DSA `cc4cb05`: `@snds/dsa` 0.1.0, 44 tests, CLI `scan`/`patterns`/`ratchet`, JSON schemas, pattern catalog and family map as data. Unicron `5d16479`+: tokens (40 global, 30 semantic, 9 component), 28 primitives + Icon, playground, docs 01–05, DESIGN.md; `@snds/dsa` installed as a git dependency, first ratchet baseline committed, CI on a frozen lockfile with a hard ratchet.
- **Working set**: `~/Projects/dsa`, `~/Projects/unicron`. Contract used for the build: DSA config shape, suggestion record, tier heuristic (also in DSA's README and `schema/`).
- **Last action**: Shipped 0.5.0/0.3.0 (#17–#24, Version Packages #21). By Claude Fable 5.1 · Claude Code (cloud) · vm, 2026-10-17 18:25 UTC.
- **2026-10-30 · held-out round 2** (six new systems never used for tuning: Chakra UI, Mantine, Ionic, PrimeVue, Nuxt UI, USWDS; scored once, untuned). Results in `dsa-corpus/findings/held-out-2026-10-30.md`: components 495/601 (82%), uses 113/166 (68%), kinds 56/68 (82%), but variants 49/981 (5%), parts 160/523 (31%), tokens 1192/4622 (26%). Identity generalises; facets don't. Each miss is a place extractors don't look yet: central theme files (Chakra recipes, Nuxt UI tailwind-variants themes), `.d.ts`/pass-through types (PrimeVue), Stencil `@Component({tag})` (Ionic), JS/TS token objects, tokens in another package, file-named Vue SFCs + auto-import prefix (Nuxt UI `U`), no Twig reader (USWDS). Next: fix these generally, then a fresh held-out round with systems in neither set.
- **2026-10-30 · DSA now (latest):** `snds/dsa` main at `07be867`, through [snds/dsa#20](https://github.com/snds/dsa/pull/20): held-out fixes (#16, #18), source discovery with dashboard confirmation (#17), precision (#19), dashboard redesign (#20, Overview / Actions by certainty and role / System inventory). Detail per PR in [history/2026-10.md](history/2026-10.md). Next: parts on unseen systems, token tiering, hash-only view switching in an open page; a further held-out round needs new systems.
- **Federation (D17, Sean 2026-10-15):** contribution open, ownership not. Process written: `docs/06-contributing.md` (unicron `1b1234c`). Tooling in progress: publishable packages with a consumer smoke test, changesets, a release workflow (GitHub Release tarballs always; npm only when `NPM_TOKEN` exists), CODEOWNERS, PR and promotion templates, token lint in CI. Synapse logged D89 (replaces D87) and will move onto Unicron once it is ready. After the tooling lands: send Mailbird the "move off the submodule + promotion PRs" prompt and Synapse the "adopt unicron + dsa" prompt.
- **Identity crate started** (Lockdown D10–D16 green-lit): built by this session on `snds/Mailbird` branch `identity-crate` as `crates/identity` (`ecosystem-identity`), spec §10 steps 1–2, PR to follow; the Mailbird session was told not to duplicate it. Tracked on the Lockdown baton.
- **Next action**: Review Mailbird's 28 candidates and promote the clear ones into unicron (DialogHeader title+description and the icon-button recipe first); consider shipping built output or a publish step so consumers can use a plain dependency instead of a submodule; vendor `shadcn-material` now that it has `--alias-mode package`. Then: DSA Figma adapter (instance nesting → the same suggestion-record schema); Style Dictionary replacing `scripts/build.mjs`; the six security components from Lockdown's brief §5.7; a `shadcn-material` alias-mode flag so the generator can be vendored.
- **Open decisions**: npm publishing (scope `@snds`, `@unicron`); name trademark checks; whether Synapse's D87 ("each project grows its own") is formally reversed in the Synapse repo (Sean acted on D14 by creating unicron, so treat D14 as confirmed by action, but the Synapse log still says D87).
- **Blocked on**: nothing.
- **0.8.0 / tokens 0.6.0 released (#32 + Version Packages #33, 21:19 UTC):** SecretField `multiline` + `name`/`required`/`onBlur`, `secretStrengthFromScore`, `CommandItemAction` (⌘↵), `Command match="keywords"`, `Skeleton variant="row"` (`--c-skeleton-row-height`), Dialog size mapping documented. Known, documented not fixed: cmdk folds an `Icon`'s glyph name into an item's search text when no explicit `value` is given.
- **Contrast misses closed — tokens 0.7.0 / ui 0.8.1 (#34 + Version Packages #35, 21:59 UTC):** the two misses Lockdown measured. `--destructive` → new `red.700` (light) / `red.200` (dark): text on a selected row now Lc 76+ (was 74.1 / 74.5), label on its own tint 75 / 72. Light `--warning` → new `amber.450`: the fill reads Lc 31+ against page, sidebar and a selected row (was 27 on the sidebar), its label 62. `red.600`/`red.300` stay, unchanged. `contrast.mjs`: 119 gated recipes, all pass (adds destructive on selected rows, status fills as solids, red in the accent text table). Synapse is on it (`1c78164`, no app change). Mailbird and Lockdown: plain bump, no code change; destructive text and the light warning fill shift slightly in screenshots. Done by the Synapse session (Claude Opus 5.5 · Claude Code · Work MBP).
- **0.9.0 released (#36 + Version Packages #37, 22:15 UTC):** CodeDisplay gains SecretField's copy reference (`onCopy` → `{ hash }`, `clipboardHolds`, `onClipboardClear(ref)` → boolean); "Cleared" only after a real clear. Lockdown is on it.
- **0.10.0 → 0.12.0 (2026-10-18 00:42–01:28 UTC, from Synapse's UI review):** #38 shadcn's orientation variants (`data-horizontal`/`data-vertical` matched nothing: the line tab's marker, separators and scroll bars drew at zero size) and a hover preview on line tabs; #39 `SheetContent backdrop={false}` for a detail sheet beside a list (0.10.0). #41 `SheetContent size` (the dialog's sizes), the header clear of the close button, wrapping titles, a row footer from `sm` (0.11.0). #43 the rest of shadcn's state variants: cmdk's `data-selected="false"` had drawn every command item highlighted (0.11.1). #45 `CommandItemAction` is a span that takes no focus (axe `nested-interactive`, serious, on every item with an action) and `CommandDialog size` (0.12.0). Tokens unchanged at 0.7.0. Each with tests; CI green; Version Packages #40, #42, #44, #46.
- **Inbound 2026-10-28 · Synapse app feedback (Sean):** four asks, in full in Synapse's [app-feedback-2026-10-28.md](../26-synapse/app-feedback-2026-10-28.md#f-unicron). (1) Select and dropdown lists sized apart from their trigger, within a min and max width. (2) Dialogs too narrow: min and max widths, plus rules for when a very narrow one is allowed. (3) Dialogs, panels, panes and sheets close on a background click, by a prop that defaults to on. (4) Footer controls get a prop that keeps them sticky to their container. Tracked on Synapse's checklist as `i-fb-unicron`. Also open: 12 visual QA findings from the Button runs, none fixed on `main` at `008c368`, in [vqa-findings-2026-10-28.md](vqa-findings-2026-10-28.md) (worst: the Options menu blanks the playground; the destructive focus ring under 3:1).
- **Inbound 2026-10-18 · host-contract gaps from Lockdown's import/export slice (Lockdown #4):** six things Lockdown had to stand in for. (1) No file input (native `<input type="file">` used). (2) No radio cards or choice list (a NativeSelect picks the export file kind). (3) No new-password control with repeat, match and length check. (4) No wizard or stepper pattern (the import wizard is hand-built). (5) A `FieldLabel` pointed at a `Button` renames the button for screen readers (`FieldTitle` used instead). (6) No byte-size or date formatting helpers for lists like backups. Candidates for promotion; none block Lockdown.
- **Inbound 2026-10-18 · gaps from Lockdown's sharing slice (Lockdown #8, doc 18 §11):** (1) No QR code component, so Lockdown shows fingerprints as digits only. (2) No fingerprint display, which would group digits for reading aloud and comparing. (3) No timeline or event list for signed history (membership changes, emergency-access steps). (4) The `SecretField` host contract is per value, so a list of opened values needs one host each. Candidates for promotion; none block Lockdown.
- **Inbound 2026-10-18 · gaps from Lockdown's web vault (Lockdown #10, doc 17 §11):** (1) `DropdownMenuLabel` is Base UI's `Menu.GroupLabel`, which throws outside a group. This crashed Lockdown's desktop menus. Export a label that works on its own, or document that it needs a group. (2) `Toaster` relies on sonner injecting its stylesheet at run time, which a strict `style-src` CSP refuses. unicron could import sonner's stylesheet itself so hosts with no inline style work.
- **Inbound 2026-10-18 · gaps from Lockdown's vault-depth slice (Lockdown #12, doc 21 §7):** no QR code (second request, after sharing), no meter (for generator strength), no slider (generator length), no popover, and no print-only region (the Wi-Fi printable card). Candidates for promotion; none block Lockdown.
- **In-flight / do-not-touch**: nothing. The four contrast waivers and the hairline question were closed by #27 (control borders now 3:1).
- **Agent thread**: Claude Fable 5.1/Claude Code cloud (2026-10-15): project created, both repos scaffolded; next = verify and wire.

### Environment
- **Context profile**: `personal-solo`
- **Machine**: cloud VM
- **Project root**: `07-projects/29-unicron/` (vault baton); code in `~/Projects/unicron` and `~/Projects/dsa`

### VCS state
- **Repos**: `snds/unicron` and `snds/dsa`, both `main`, both public

---

## Session history (append-only)

_Older entries are in [history/README.md](history/README.md), the long-term tier, by month; the app's Projects timeline joins them with this file._

### 2026-10-15 — checkpoint (seeded)

**Focus this session**: scaffold the shared design system and its analytics sibling.
**Machine**: cloud VM
**Accomplishments**: project registered; both repos scaffolded (see repo commits).
**Decisions made**: D14 (shared system, Mailbird as base) confirmed by Sean's action; DSA is the home for all DS detection/analysis/analytics; employer systems may consume DSA later.
**Next resumption needs**: build verification results in each repo's README and CI.
