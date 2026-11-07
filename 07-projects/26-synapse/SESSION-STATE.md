# SESSION-STATE — Synapse

_Last updated: 2026-11-06 — plan 16 (the change evaluator) built through step 6a: snds/synapse#70–#74 merged_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: Synapse (codename; was Switchyard) is a planned desktop workspace app with a tray service, for Mac and Windows. It makes an AI workspace visible and manageable over plain files, runs checks without an agent, creates and imports workspaces with scorecards, and walls personas. The credential router is its Personas & access module (`plan/access/`). Stage 1 (the engine) is built and scored; the desktop app already reads the real index.
- **Current focus**: **Stage 3 (import, create, measure)**, on Sean's go ("Continue with stage 3", 2026-10-18): `docs/stage-3/STAGE-3.md`, 16 items, exit tests C1–C12, threats U1–U9, decisions D101–D105 proceeding on their recommendations. Built: items 1–14 and 16. Two parts are left: item 9's library of finished skills to pull and adapt (needs Sean's input) and item 10's interview (waits for Stage 5's agent bridge). Item 15 waits for the Windows PC. The [Stage 3 scorecard](https://github.com/snds/synapse/blob/main/docs/stage-3/SCORECARD.md) on T1c: 6 of 12 pass; C3 fails on the source's own 52 over-long skill descriptions, which a copy keeps; C12 on the two open `wsx` promises; C8–C11 wait for agent runs on Sean's go or the live test signal. Stage 2's remaining steps run alongside: [stage-2-checklist.md](stage-2-checklist.md). **Stage W** (plan 13, the session handler) also runs alongside: W0–W2 are merged; W3 waits on Stage 4, W4 on Stage 5.
- **Working set**: Repo `~/Projects/synapse`: `crates/` (sy-model, sy-index, sy-route, sy-check, sy-write, sy CLI, sy-service, sy-os, sy-surface, sy-plan, sy-session), `app/` and `app/src-tauri/` (sy-app), `docs/plan/13-session-handler.md` (Stage W), `docs/stage-2/STAGE-2.md` and `docs/stage-3/STAGE-3.md` (progress notes per item), each stage's `security-review.md`, `scripts/` (e1-parity, scorecard, t3-check, t2-check, t3-on-t2, template-check, surface-parity, name-ledger), `templates/create/` (Create's generic templates and pattern skills), `corpus/t2/` (ten `wsx`-made workspaces). Stage 3's pages: `docs/stage-3/SCORECARD.md`, `wsx-parity.md`, `scan-protocol-v2.md`. Snapshots (read-only, local only): `~/Projects/synapse-sandbox/t1c-workspace@2ff55d4/` (Stage 3's), `t1b-workspace@0f46578/` and `t1-workspace@4e2b6cf/`. Scorecards: `~/Projects/synapse-sandbox/scorecards/`. Readable plan copy (v2.12): https://claude.ai/artifact/VoPXvWfgPkc8ArsmtmESHt.
- **Last action**: 2026-11-05 to 06, on Sean's go: plan 16, the change evaluator, approved ([D182–D190](https://github.com/snds/synapse/blob/main/docs/plan/decisions.md#d182)) and built through step 6a. In the repo: the `change-effect` schema and `changes.ledger` check ([snds/synapse#70](https://github.com/snds/synapse/pull/70)); `sy changes` and the service's daily tick ([#71](https://github.com/snds/synapse/pull/71)); `sy import changes` ([#72](https://github.com/snds/synapse/pull/72)); T3 planted changes, `exact` route tests and metrics 22–23 ([#73](https://github.com/snds/synapse/pull/73)); task replay before the bridge, `sy changes replay` ([#74](https://github.com/snds/synapse/pull/74)). In the workspace: `09-tools/change-ledger.py` with route, check, repeat, cost and dead tests, the prompt router's per-device route log, and `exact` ([snds/workspace#83](https://github.com/snds/workspace/pull/83), [#86](https://github.com/snds/workspace/pull/86), [#88](https://github.com/snds/workspace/pull/88)). By Claude Opus 5.5 · Claude Code · cloud (remote session).
- **Next action**: **Sean:** run `sy harness intent <workspace> --record` (vqa should read "holds; trusted now, by its merge"); approve or change plan 15's C1–C5 and Stage H's I1–I4. Try `sy sessions check` and the Projects screen's work and asks sections. The app and `sy` rebuild and reopen on their own after each agent merge (`09-tools/review-refresh.py`; main built at `b05d7d0`); a merge on the GitHub site needs an agent to run it with `--path`. **Claude:** plan 14's A3 once tracker copies are turned on (A4 after Stage 4, A5 after Stage 5); route harness decisions that wait on Sean into plan 14's per-project asks (check that session's claims first); intent cases for the eight other workspace checkers; `visual-qa.literal` v2 (proposals 001–004); plan 13's gaps (hooks don't set a session's item; a GitHub item's rank goes stale). Stage H's rest needs other tracks: H4 needs Stage 5's agent bridge, H5 rides with Stage 3. Still open: snds/unicron#57; D130–D132 and D134; the Touch ID route; Stage 4 (`#ask-stage-4-go`); agent runs (`#ask-deep-scan`); daily use (S1); `sy harness research`. **Later:** `vqa.ocr-match`; `vqa perceive` misses ripples and blocks; Cursor and Codex stop gates; the engine notes round 3 raised (`--freeze` hides entrance animations; sub-100 ms entrances can't be caught part-way). **Plan 16 (change evaluator):** 6b, where the app starts replay sessions and a second isolated session grades them, waits on Stage 5's agent bridge. A first `sy import changes` on Sean's workspace is 332 rows whose windows end together; each verdict proposal now carries at most 25, the owner's decisions first ([snds/synapse#75](https://github.com/snds/synapse/pull/75)). Workspace-side follow-ups live in [project-context.md](../../06-context/project-context.md): the first real verdicts (^pc-56) and pooling route logs (^pc-57).
- **Naming rule (standing)**: Use "Synapse" for the app. Its one home is `brand/brand.json` in the repo (fact `n-v1jhd2e8.name`). Every other appearance is listed in `brand/name-ledger.json`. After adding the name anywhere (repo or vault), run `python3 scripts/name-ledger.py --vault ~/Projects/workspace` from the repo, then `--write` once reviewed. Identifiers never carry the name (D37): use the `sy` prefix.
- **Open decisions**: open questions live in [asks.md](asks.md) and work items in [checklist.md](checklist.md) (plan 14); Synapse writes the ones that need you here:
<!-- sy:view open-asks -->
- [Confirm or change D101–D105 (work proceeds on them)](asks.md#a-d101-d105) — answer · for sean · 10 days
- [Archive project 18 once every wsx promise is met (C12)?](asks.md#a-archive-project-18) — answer · for sean · 10 days
- [Delete the second roadmap page published by mistake (https://claude.ai/artifact/WtUJxDS3VVRYff15S53K5c)?](asks.md#a-delete-roadmap-page) — answer · for sean · 10 days
- [Where are updates published? The repo is private, so its releases can't serve the updater](asks.md#a-updates-published) — decide · for sean · 10 days
- [Research supply on T1c: use the compiled fill (plan 10)?](asks.md#a-t1c-research-fill) — decide · for sean · 6 days
- [Try resuming to the cloud (claude --cloud) once; it's built but untried, because a test starts a real cloud session](asks.md#a-try-cloud-resume) — do · for sean · 4 days
- [Approve plan 13's proposals P1–P12, to be written into decisions.md as D156 and up](asks.md#a-plan13-proposals) — answer · for sean · 1 day
- …and 5 more in [asks.md](asks.md)
- 2 waiting on someone outside, in [asks.md](asks.md)
<!-- /sy:view -->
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

- **2026-11-06** — Plan 16 built through step 6a: steps 3b ([#71](https://github.com/snds/synapse/pull/71), `sy changes` and the daily tick), 4 ([#72](https://github.com/snds/synapse/pull/72), `sy import changes`), 5 ([#73](https://github.com/snds/synapse/pull/73), T3 planted changes, `exact`, metrics 22–23) and 6a ([#74](https://github.com/snds/synapse/pull/74), task replay before the bridge) merged; the workspace's ledger gained `exact` ([snds/workspace#88](https://github.com/snds/workspace/pull/88)). Next: 6b with Stage 5's agent bridge. By Claude Opus 5.5 · Claude Code · cloud (remote session).

- **2026-11-05** — Plan 16 steps 2 and 3a built. Step 2, in the workspace ([snds/workspace#86](https://github.com/snds/workspace/pull/86)): the prompt router keeps a per-device route log (never the prompt), and `change-ledger.py` gains the cost and dead tests and D185's session window. Step 3a, in the repo ([snds/synapse#70](https://github.com/snds/synapse/pull/70)): the `change-effect` schema, the `changes.ledger` check in `sy check`, the layout rule, and Create's empty ledger, `self-improve` pattern skill and session-end step. Next: step 3b, `sy changes` to run due tests in the engine, plus the service's daily tick. By Claude Opus 5.5 · Claude Code · cloud (remote session).

- **2026-11-05** — Plan 16, the change evaluator, approved as [D182–D190](https://github.com/snds/synapse/blob/main/docs/plan/decisions.md#d182) and merged ([snds/synapse#68](https://github.com/snds/synapse/pull/68)). Every change to a workspace records a guess, a test and a window; a verdict (holds, probation, regressed, dead) follows. The workspace's first slice is live: `09-tools/change-ledger.py` ([snds/workspace#83](https://github.com/snds/workspace/pull/83)). Next for Synapse: plan 16 §9 steps 2–6 (cost and dead tests, the `change-effect` model node and Create wiring, Import, T3 planted changes, task replay). By Claude Opus 5.5 · Claude Code · cloud (remote session).

- **2026-10-28** — Plan 13 and W0–W2 merged: session check, registry, claims and score, the work list, and the score from the work list ([snds/synapse#20](https://github.com/snds/synapse/pull/20)–[#24](https://github.com/snds/synapse/pull/24), fix [#28](https://github.com/snds/synapse/pull/28)). By Claude Opus 5.5 · Claude Code · Work MBP.

- **2026-10-28** — `visual-qa.review` v3 and the Harnesses screen rework: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-28-visual-qareview-v3-and-the-harnesses-screen-rework).

- **2026-10-27** — Settings redesigned around the person: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-27-settings-redesigned-around-the-person).

_Older entries are in [history/README.md](history/README.md), the long-term tier, by month; the app's Projects timeline joins them with this file._

- **2026-10-26** — Settings: Personas & access and Workspace setup (D146, D147 proposed): the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-26-settings-personas-access-and-workspace-setup-d146-d147-proposed).

- **2026-10-26** — Visual QA review 1 and the I3 scan: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-26-visual-qa-review-1-and-the-i3-scan).

