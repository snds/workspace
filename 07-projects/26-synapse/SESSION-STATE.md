# SESSION-STATE — Synapse

_Last updated: 2026-10-27 — Settings redesigned around the person (D149–D153 proposed, [snds/synapse#18](https://github.com/snds/synapse/pull/18)); earlier: c4 plants in each run's own reference; snds/synapse#17 merged_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: Synapse (codename; was Switchyard) is a planned desktop workspace app with a tray service, for Mac and Windows. It makes an AI workspace visible and manageable over plain files, runs checks without an agent, creates and imports workspaces with scorecards, and walls personas. The credential router is its Personas & access module (`plan/access/`). Stage 1 (the engine) is built and scored; the desktop app already reads the real index.
- **Current focus**: **Stage 3 (import, create, measure)**, on Sean's go ("Continue with stage 3", 2026-10-18): `docs/stage-3/STAGE-3.md`, 16 items, exit tests C1–C12, threats U1–U9, decisions D101–D105 proceeding on their recommendations. Built: items 1–14 and 16. Two parts are left: item 9's library of finished skills to pull and adapt (needs Sean's input) and item 10's interview (waits for Stage 5's agent bridge). Item 15 waits for the Windows PC. The [Stage 3 scorecard](https://github.com/snds/synapse/blob/main/docs/stage-3/SCORECARD.md) on T1c: 6 of 12 pass; C3 fails on the source's own 52 over-long skill descriptions, which a copy keeps; C12 on the two open `wsx` promises; C8–C11 wait for agent runs on Sean's go or the live test signal. Stage 2's remaining steps run alongside: [stage-2-checklist.md](stage-2-checklist.md).
- **Working set**: Repo `~/Projects/synapse`: `crates/` (sy-model, sy-index, sy-route, sy-check, sy-write, sy CLI, sy-service, sy-os, sy-surface, sy-plan), `app/` and `app/src-tauri/` (sy-app), `docs/stage-2/STAGE-2.md` and `docs/stage-3/STAGE-3.md` (progress notes per item), each stage's `security-review.md`, `scripts/` (e1-parity, scorecard, t3-check, t2-check, t3-on-t2, template-check, surface-parity, name-ledger), `templates/create/` (Create's generic templates and pattern skills), `corpus/t2/` (ten `wsx`-made workspaces). Stage 3's pages: `docs/stage-3/SCORECARD.md`, `wsx-parity.md`, `scan-protocol-v2.md`. Snapshots (read-only, local only): `~/Projects/synapse-sandbox/t1c-workspace@2ff55d4/` (Stage 3's), `t1b-workspace@0f46578/` and `t1-workspace@4e2b6cf/`. Scorecards: `~/Projects/synapse-sandbox/scorecards/`. Readable plan copy (v2.12): https://claude.ai/artifact/VoPXvWfgPkc8ArsmtmESHt.
- **Last action**: 2026-10-27, on Sean's "go ahead with other build steps": `vqa planted` decides c4 on copies of the run's own reference, a miss naming the box no cue covered; `vqa evidence --reference`; an error page or HTTP error never verifies; `--full-page` verifies; `_scale_px` fixed; a cue may name its own `background`. Calibration 59 of 59 here (61 with tesseract). Rides [snds/workspace#49](https://github.com/snds/workspace/pull/49) with the sealed plant. Merged snds/synapse#17 on Sean's "merge both". By Claude Opus 5.5 · Claude Code · cloud (remote session).
- **Next action**: **Sean:** review [snds/synapse#18](https://github.com/snds/synapse/pull/18), Settings redesigned around the person ([plan 13](https://github.com/snds/synapse/blob/claude/synapse-settings-redesign-cbbee6/docs/plan/13-settings.md); D149–D153 proposed; D149's open part: where the settings list syncs from, recommended the workspace). Then: merge snds/workspace#49; then on each Mac pull both repos, rebuild `sy` and re-trust vqa (the engine's hash changed again, so trust after #49, not before); run R1–R5 (trial §10), verdict first. From the parallel Settings session ([its handoff](history/2026-10.md#2026-10-26-settings-personas-access-and-workspace-setup-d146-d147-proposed)): preview and apply one `backed-up` installer, and decide which installers may run on their own. **Claude:** harness proposals 001–004 and the no-uncued-zone criterion, with c4's evidence label `fixtures` → `reference` (Synapse `visual-qa.literal` v2); review round 2 once R1–R5 run. Stage H's rest needs other tracks: H4 needs Stage 5's agent bridge, H5 rides with Stage 3. Still open: snds/unicron#57 and its Version Packages PR; D130–D132 and D134; the Touch ID route; Stage 4 (`#ask-stage-4-go`); agent runs (`#ask-deep-scan`); daily use (S1); short quoted asks as triggers; [[intent-in-agentic-systems]]; `sy harness research`; the first real research ask. **Later:** `vqa.ocr-match`; Cursor and Codex stop gates.
- **Naming rule (standing)**: Use "Synapse" for the app. Its one home is `brand/brand.json` in the repo (fact `n-v1jhd2e8.name`). Every other appearance is listed in `brand/name-ledger.json`. After adding the name anywhere (repo or vault), run `python3 scripts/name-ledger.py --vault ~/Projects/workspace` from the repo, then `--write` once reviewed. Identifiers never carry the name (D37): use the `sy` prefix.
- **Open decisions**: **Harnesses ([Stage H](https://github.com/snds/synapse/blob/main/docs/stage-h/STAGE-H.md), for Sean's go past H0):** Sean 2026-10-22 approved harnesses for all work (D115), reviewed agent proposals with §4.1 evidence (D116) and judges growing into counting, option D (D117). Proposed: role selectors (D118), one verdict vocabulary (D119), the CLI as the gate (D120), explore and ship modes (D121), a lettered Stage H (D122), where harnesses live (D123). H1 built 2026-10-23 (snds/synapse#8); proposed D138: the brief's load set adds the harness hub's chain. D138 confirmed by Sean 2026-10-23; H2 built (snds/synapse#9) with D139–D140 proposed. D139–D140 approved by Sean 2026-10-23; H3 built (snds/synapse#10) with D141–D142 proposed. D141–D142 approved by Sean 2026-10-23; workspace tools as checks (snds/synapse#11) with D143 proposed. D143 approved by Sean 2026-10-23; harness review context (snds/synapse#12). D118–D123 approved by Sean 2026-10-23. Research supply on T1c now has a compiled fill (plan 10, for Sean's call). **Compiler (plan 10):** D124–D129 **approved by Sean 2026-10-22**. Research: [[domain-harness-architecture]]. **Stage 3:** fix-backs found for `wsx` (its conventions template's example links read as dangling; its registry's clock time); confirm or change D101–D105 (work proceeds on them); **D108, externals in the app** (proposed 2026-10-19, at Sean's ask through the REA session; **approved by Sean 2026-10-19**, and the workspace side, snds/workspace#24, is merged; built in Stage 4): the app drives the workspace's `externals.py --json` (vault PR snds/workspace#24) on the Integrations screen (Stage 4), each change reviewed first; six contract requests sent to that session (bind the apply to the reviewed pin, structured plan entries with the tracked change, a spec version, a write lock, self-test as JSON, a tool manifest); **project 18's archive** once every `wsx` promise is met (C12; Sean's word); a source that isn't a git repository has its git-ignored files snapshotted and scanned too (U5's open item); a **second roadmap page** was published by mistake (https://claude.ai/artifact/WtUJxDS3VVRYff15S53K5c): delete it on Sean's OK; **foundations across chains**: decided and built as D133 (2026-10-23). **Where updates are published** (new, 2026-10-18): the repo is private, so its releases can't serve the updater; a public releases repo, or a Cloudflare bucket or Pages site. **Batons:** D98 and D100 are built. Five batons still need their own sessions to trim a Live handoff that a rule can't judge: 18-bootstrap-generator 40 KB, 28-lockdown 21 KB, 25-fontface 18 KB, 19-workspace-brain 15 KB, 24-mailbird 12.4 KB (the session card names them). Two employer batons on this machine have no Live handoff (`validate-batons.py` warns). The SessionStart hook's own fallback card (`.claude/hooks/dispatcher.py`) still parses only `## Session history`; hooks are write-protected from agents, so that one is Sean's. **Resume to the cloud** (`claude --cloud`) is built but untried, because a test starts a real cloud session: Sean to try it once. **Jira tickets** are listed as links only; reading them waits for Stage 4's credentials. Apple Developer Program (blocked; Sean emailed Apple support); the public name (trademark check not done); generator engine; plugin runtime; `python-cross-platform-gui` (spoke or project skill).
- **Blocked on**: nothing. Sensitive-data cleanup is deferred to after Stage 3 (D63, D65). Recommended now regardless: rotate the API key a memory note names, and review Drive link sharing.
- **In-flight / do-not-touch**: Scan output folder `~/Projects/synapse-sandbox/scan-t1@4e2b6cf-v1/` (local only; it holds employer terms). Probe results `~/Projects/synapse-sandbox/surface-probe-*.json` (local only; installed apps and versions). The T1, T1b and T1c snapshots, their routing oracles, T1c's baseline and pre-pass, the scorecards folder and any scan folder stay local; the snapshots are read-only.
- **Agent thread**: Claude/Claude Code (2026-10-14): feasibility, then one-page proposal, then credential plan v1, then reframe to the workspace app (plan v2.0), then codename Synapse (plan v2.1).

### Environment
- **Context profile**: `personal-solo`
- **Machine**: Work MacBook Pro (planning only; the code will be personal, in `~/Projects/synapse`)
- **Workspace root**: the checkout containing `AGENTS.md`
- **Project root**: `07-projects/26-synapse/` (vault baton); code and plan in the repo `~/Projects/synapse`

### VCS state
- **Branch**: workspace `main` (vault docs only)
- **Repo**: `snds/synapse` (private, `personal-solo`), branch `main`

---

## History (append-only)

- **2026-10-27** — Settings redesigned around the person, on Sean's brief that the person should control the workspace by hand, not through agents: You / Workspace / Connections / This device; one scoped list of preferences (everywhere, persona, device, surface) kept by the service (D149); one way into Settings, workspace switcher at the top of the rail, persona focus in the profile row (D150); Upkeep replaces Workspace setup's installer screen (D151); Region & language as language, formats, place and other regions (D152); Git accounts as instanced integrations per provider, one persona each (D153); rule files editable in place. Writes for personas, accounts and workspaces wait for Stage 4. [snds/synapse#18](https://github.com/snds/synapse/pull/18). By Claude Opus 5.5 · Claude Code · Personal MBP.

_Older entries are in [history/README.md](history/README.md), the long-term tier, by month; the app's Projects timeline joins them with this file._

- **2026-10-26** — Settings: Personas & access and Workspace setup (D146, D147 proposed): the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-26-settings-personas-access-and-workspace-setup-d146-d147-proposed).

- **2026-10-26** — Visual QA review 1 and the I3 scan: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-26-visual-qa-review-1-and-the-i3-scan).

- **2026-10-26** — D145 set up; the visual QA trial begins: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-26-d145-set-up-the-visual-qa-trial-begins).

- **2026-10-24** — Remote sessions serve both kinds of work, asks to Sean: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-24-remote-sessions-serve-both-kinds-of-work-asks-to-sean).

- **2026-10-23** — Visual QA trial under D144: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-23-visual-qa-trial-under-d144).

- **2026-10-23** — Every Stage H decision approved; what visual QA asks: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-23-every-stage-h-decision-approved-what-visual-qa-asks).

- **2026-10-23** — Review context for harness changes: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-23-review-context-for-harness-changes).

- **2026-10-23** — Workspace tools as harness checks: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-23-workspace-tools-as-harness-checks).

- **2026-10-23** — Stage H's H3 built: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-23-stage-hs-h3-built).

- **2026-10-23** — Stage H's H2 built: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-23-stage-hs-h2-built).

- **2026-10-23** — Stage H's H1 built: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-23-stage-hs-h1-built).

- **2026-10-23** — Accepted routing exceptions (D137): the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-23-accepted-routing-exceptions-d137).

- **2026-10-23** — Review context on every proposal (D136): the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-23-review-context-on-every-proposal).

- **2026-10-23** — Review context built into hub depth; D135 approved: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-23-review-context-in-hub-depth).

- **2026-10-23** — Hub depth made mechanical (`sy routing hubs`): the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-23-hub-depth-mechanical).

- **2026-10-23** — D133 built: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-23-d133-built).
