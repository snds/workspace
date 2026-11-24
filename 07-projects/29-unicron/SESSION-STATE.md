# SESSION-STATE — Unicron (+ DSA)

_Last updated: 2026-11-14 — Unicron 1.0 built ([#96](https://github.com/snds/unicron/pull/96)); app rebuilds stopped on the spend limit_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: Unicron is the shared design system for Mailbird, Synapse, and Lockdown. DSA (`snds/dsa`) is its analytics sibling: pattern-candidate detection, adoption metrics, ratchet. Both repos were created by Sean on 2026-10-15 and are being scaffolded.
- **Current focus**: both repos live. DSA `cc4cb05`: `@snds/dsa` 0.1.0, 44 tests, CLI `scan`/`patterns`/`ratchet`, JSON schemas, pattern catalog and family map as data. Unicron `5d16479`+: tokens (40 global, 30 semantic, 9 component), 28 primitives + Icon, playground, docs 01–05, DESIGN.md; `@snds/dsa` installed as a git dependency, first ratchet baseline committed, CI on a frozen lockfile with a hard ratchet.
- **Working set**: `~/Projects/dsa`, `~/Projects/unicron`. Contract used for the build: DSA config shape, suggestion record, tier heuristic (also in DSA's README and `schema/`). **DSA tracker** (2026-11-09): https://claude.ai/artifact/QtqcKo9AzfdtYtpcwAFZQt — live status in its database, items keyed by ID (`#PH-4`); page source [dsa-tracker.html](dsa-tracker.html), starting data in `dsa-tracker-data/`. Update an item's status there when its PR moves.
- **2026-11-14 · Unicron 1.0 built; the four app rebuilds stopped on the account's spend limit.** [snds/unicron#96](https://github.com/snds/unicron/pull/96) is green and ready for Sean's review (merging starts the release). Vale and Synapse are on 1.0 with the old layouts; Warpcore and Lockdown were cut off mid-step (patches saved). State, partial work and resume steps: [impl-2026-11/STATUS.md](impl-2026-11/STATUS.md). 115 questions for Sean: [unicron-questions-for-sean.md](impl-2026-11/unicron-questions-for-sean.md). By Claude Fable 5.2 · Claude Code (cloud) · vm.
- **2026-11-12 · Design direction set** ([design-direction-2026-11.md](design-direction-2026-11.md)): look, color, icons, mobile chrome and the Warpcore chat workspace. 138 screens in Figma, in graphite and stone. Three test runs; see the [run 03 tab](https://claude.ai/artifact/1LNjMfx6tPYb2RPMEmDLUk#dc2d1fd8-d46d). All four dimensions now pass, under the plan rules Sean approved. By Claude Opus 5.5 · Claude Code (cloud).
- **2026-11-10 · DSA review: tick boxes fixed** ([snds/dsa#57](https://github.com/snds/dsa/pull/57), `7b6080c`, Sean's OK, CI green): Element Review's tick boxes use the dashboard's Checkbox and follow the dark theme. The review redesign (#51–#56) is in [history/2026-11.md](history/2026-11.md). Review page: port 4382 on the Work MBP only, served from `.claude/worktrees/keys` (same code as main `7b6080c`). By Claude Opus 5.5 · Claude Code · Work MBP.
- **2026-11-16 · DSA dashboard redesign proposal** ([snds/dsa#59](https://github.com/snds/dsa/pull/59), branch `redesign-proposal`, D1–D6 approved by Sean 2026-11-16 (`08225d2`), waiting on his review and merge; decisions in [docs/redesign/README.md](https://github.com/snds/dsa/blob/redesign-proposal/docs/redesign/README.md#decisions-for-sean)): issues as the unit of work, a pinned agent thread per issue, group and component, full chat in `dsa serve`, GitHub routes for published pages, nine-stage build plan. Layouts: https://claude.ai/artifact/SPE63mrJQpViDaD9V2HjwX. Figma build (Sean's personal team): https://www.figma.com/design/8oUdMeweXlHGS48PgsMkOK — Theme Light/Dark, Density Normal/Compact/Comfortable, Motion with reduced motion; 40 component sets (212 variants) incl. hover/pressed; serve, published, narrow (tablet/phone), Apps, Settings, Re-scan-by-issue and answers-as-PR flows, motion prototype; bind probe exit 0. No code until Sean approves. By Claude Opus 5.5 · Claude Code · Work MBP.
- **Last action**: Shipped 0.5.0/0.3.0 (#17–#24, Version Packages #21). By Claude Fable 5.1 · Claude Code (cloud) · vm, 2026-10-17 18:25 UTC.
- **Federation (D17, Sean 2026-10-15):** contribution open, ownership not. Process written: `docs/06-contributing.md` (unicron `1b1234c`). Tooling in progress: publishable packages with a consumer smoke test, changesets, a release workflow (GitHub Release tarballs always; npm only when `NPM_TOKEN` exists), CODEOWNERS, PR and promotion templates, token lint in CI. Synapse logged D89 (replaces D87) and will move onto Unicron once it is ready. After the tooling lands: send Mailbird the "move off the submodule + promotion PRs" prompt and Synapse the "adopt unicron + dsa" prompt.
- **Next action**: Review Mailbird's 28 candidates and promote the clear ones into unicron (DialogHeader title+description and the icon-button recipe first); consider shipping built output or a publish step so consumers can use a plain dependency instead of a submodule; vendor `shadcn-material` now that it has `--alias-mode package`. Then: DSA Figma adapter (instance nesting → the same suggestion-record schema); Style Dictionary replacing `scripts/build.mjs`; the six security components from Lockdown's brief §5.7; a `shadcn-material` alias-mode flag so the generator can be vendored.
- **Open decisions**: npm publishing (scope `@snds`, `@unicron`); name trademark checks; whether Synapse's D87 ("each project grows its own") is formally reversed in the Synapse repo (Sean acted on D14 by creating unicron, so treat D14 as confirmed by action, but the Synapse log still says D87).
- **Blocked on**: Sean's call on how to pay for the rest of the app rebuilds (wait for the 2026-11-20 reset, raise the limit, or another model). See STATUS.md.
- **Inbound 2026-10-28 · Synapse app feedback (Sean):** four asks, in full in Synapse's [app-feedback-2026-10-28.md](../26-synapse/app-feedback-2026-10-28.md#f-unicron). (1) Select and dropdown lists sized apart from their trigger, within a min and max width. (2) Dialogs too narrow: min and max widths, plus rules for when a very narrow one is allowed. (3) Dialogs, panels, panes and sheets close on a background click, by a prop that defaults to on. (4) Footer controls get a prop that keeps them sticky to their container. Tracked on Synapse's checklist as `i-fb-unicron`. Also open: 12 visual QA findings from the Button runs, none fixed on `main` at `008c368`, in [vqa-findings-2026-10-28.md](vqa-findings-2026-10-28.md) (worst: the Options menu blanks the playground; the destructive focus ring under 3:1).
- **Inbound 2026-11-09 · external survey (Sean asked):** eight sources read for patterns, AI chat components, gates and scripts, each checked against what Unicron and the workspace already hold, in [2026-11-09-external-patterns-and-gates-survey.md](2026-11-09-external-patterns-and-gates-survey.md). Headline: most of it we already have; the additions are a chat layer (C-1 to C-14, Warpcore needs it), structural gates (G-1 to G-15) and one shared findings format with a runner and fix codemods in DSA (M-1 to M-12). Eleven clashes listed (X-1 to X-11). X-9 is drift inside Unicron: raw durations and `transition-all` in source against docs/02-tokens.md. §12 adds nine ideas for more reliable aesthetic decisions (A-1 to A-9), with LCARS and Legion as litmus tests for any aesthetic tool. Built the same day: `vqa census` (composition census, family profiles, litmus runner) with LCARS and Legion litmus files; results in §12.1. Then a full-resolution pass over Sean's LCARS and Legion reference folders (§12.2): a native-pixel detail layer in the census, 155 stills reviewed in native crops, a proposed Picard-era family profile. Relations layer built (§12.3, system-agnostic: fit, alignment, module, beside). Not built: colour-role record (A-11), per-region measurement (A-12). Open decisions: N-5 chat runtime, X-10 touch targets, V-3 press scale. Nothing started; nothing changed in either repo. By Claude Fable 5 · Claude Code · Personal MBP.
- **Inbound 2026-11-12 · motion (Sean):** a purchased 450-animation pack was digested into [ui-motion-pack-for-design-systems](../../08-knowledge/design/ui-motion-pack-for-design-systems.md). Plan prompts for Unicron and CDS are ready to send: [motion-plan-prompts-2026-11-12.md](motion-plan-prompts-2026-11-12.md). No Unicron code changed. Licence: never copy pack text or demo code into the public repo. By Claude Fable 5.2 · Claude Code · Personal MBP.
- **History**: the Oct 2026 release notes (0.8.0 → 0.12.0), held-out round 2, the DSA status of 2026-10-30, the identity-crate note and Lockdown's four 2026-10-18 gap lists moved to [history/2026-10.md](history/2026-10.md) on 2026-11-23.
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
