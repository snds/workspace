# SESSION-STATE — Synapse

_Last updated: 2026-10-28 — Open decisions moved to [asks.md](asks.md) (14 asks) and [checklist.md](checklist.md) (4 items); the field is now Synapse's open-asks view (plan 14, A1)_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: Synapse (codename; was Switchyard) is a planned desktop workspace app with a tray service, for Mac and Windows. It makes an AI workspace visible and manageable over plain files, runs checks without an agent, creates and imports workspaces with scorecards, and walls personas. The credential router is its Personas & access module (`plan/access/`). Stage 1 (the engine) is built and scored; the desktop app already reads the real index.
- **Current focus**: **Stage 3 (import, create, measure)**, on Sean's go ("Continue with stage 3", 2026-10-18): `docs/stage-3/STAGE-3.md`, 16 items, exit tests C1–C12, threats U1–U9, decisions D101–D105 proceeding on their recommendations. Built: items 1–14 and 16. Two parts are left: item 9's library of finished skills to pull and adapt (needs Sean's input) and item 10's interview (waits for Stage 5's agent bridge). Item 15 waits for the Windows PC. The [Stage 3 scorecard](https://github.com/snds/synapse/blob/main/docs/stage-3/SCORECARD.md) on T1c: 6 of 12 pass; C3 fails on the source's own 52 over-long skill descriptions, which a copy keeps; C12 on the two open `wsx` promises; C8–C11 wait for agent runs on Sean's go or the live test signal. Stage 2's remaining steps run alongside: [stage-2-checklist.md](stage-2-checklist.md). **Stage W** (plan 13, the session handler) also runs alongside: W0–W2 are merged; W3 waits on Stage 4, W4 on Stage 5.
- **Working set**: Repo `~/Projects/synapse`: `crates/` (sy-model, sy-index, sy-route, sy-check, sy-write, sy CLI, sy-service, sy-os, sy-surface, sy-plan, sy-session), `app/` and `app/src-tauri/` (sy-app), `docs/plan/13-session-handler.md` (Stage W), `docs/stage-2/STAGE-2.md` and `docs/stage-3/STAGE-3.md` (progress notes per item), each stage's `security-review.md`, `scripts/` (e1-parity, scorecard, t3-check, t2-check, t3-on-t2, template-check, surface-parity, name-ledger), `templates/create/` (Create's generic templates and pattern skills), `corpus/t2/` (ten `wsx`-made workspaces). Stage 3's pages: `docs/stage-3/SCORECARD.md`, `wsx-parity.md`, `scan-protocol-v2.md`. Snapshots (read-only, local only): `~/Projects/synapse-sandbox/t1c-workspace@2ff55d4/` (Stage 3's), `t1b-workspace@0f46578/` and `t1-workspace@4e2b6cf/`. Scorecards: `~/Projects/synapse-sandbox/scorecards/`. Readable plan copy (v2.12): https://claude.ai/artifact/VoPXvWfgPkc8ArsmtmESHt.
- **Last action**: 2026-10-28, on Sean's go ("reviewed. merge them"): merged plan 13 ([#20](https://github.com/snds/synapse/pull/20)) and Stage W's W0–W2: `sy sessions check` finds collisions across branches and worktrees ([#21](https://github.com/snds/synapse/pull/21)); a session registry with claims, the score and `check-paths` for hooks ([#22](https://github.com/snds/synapse/pull/22)); the work list from GitHub issues or a per-project checklist ([#23](https://github.com/snds/synapse/pull/23)); the score from a session's item ([#24](https://github.com/snds/synapse/pull/24)). [#28](https://github.com/snds/synapse/pull/28) fixed the allowlist count the merge left wrong. All tests pass on main. By Claude Opus 5.5 · Claude Code · Work MBP.
- **Next action**: **Sean:** rebuild the app and `sy`; try `sy sessions check` and the Projects screen's work section; optionally install the hooks `sy sessions hooks` prints (D142). Re-trust vqa; decide c5 (the owner's sign-off: "no finding is dropped or downgraded without the owner's sign-off") on round 2 in the app; re-evaluate the Harnesses screen and write new notes for it before round 3. Review [snds/synapse#18](https://github.com/snds/synapse/pull/18) (Settings, D149–D153 proposed). From the Settings session ([its handoff](history/2026-10.md#2026-10-26-settings-personas-access-and-workspace-setup-d146-d147-proposed)): preview and apply one `backed-up` installer; decide which installers may run on their own. **Claude:** plan 13's gaps: hooks don't set a session's item; a GitHub item's rank goes stale. W3 (Linear via OAE) waits on Stage 4; W4 (signals, autonomous sessions) on Stage 5. Round 3 in fresh sessions (R1–R5), compared with Sean's held-out notes; `visual-qa.literal` v2 (proposals 001–004). Stage H's rest needs other tracks: H4 needs Stage 5's agent bridge, H5 rides with Stage 3. Still open: snds/unicron#57 and its Version Packages PR; D130–D132 and D134; the Touch ID route; Stage 4 (`#ask-stage-4-go`); agent runs (`#ask-deep-scan`); daily use (S1); short quoted asks as triggers; [[intent-in-agentic-systems]]; `sy harness research`; the first real research ask. **Later:** `vqa.ocr-match`; `vqa perceive` misses ripples and blocks; Cursor and Codex stop gates.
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

- **2026-10-28** — Plan 13 and W0–W2 merged: session check, registry, claims and score, the work list, and the score from the work list ([snds/synapse#20](https://github.com/snds/synapse/pull/20)–[#24](https://github.com/snds/synapse/pull/24), fix [#28](https://github.com/snds/synapse/pull/28)). By Claude Opus 5.5 · Claude Code · Work MBP.

- **2026-10-28** — `visual-qa.review` v3 and the Harnesses screen rework: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-28-visual-qareview-v3-and-the-harnesses-screen-rework).

- **2026-10-27** — Settings redesigned around the person: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-27-settings-redesigned-around-the-person).

_Older entries are in [history/README.md](history/README.md), the long-term tier, by month; the app's Projects timeline joins them with this file._

- **2026-10-26** — Settings: Personas & access and Workspace setup (D146, D147 proposed): the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-26-settings-personas-access-and-workspace-setup-d146-d147-proposed).

- **2026-10-26** — Visual QA review 1 and the I3 scan: the entry as it stood is in [history/2026-10.md](history/2026-10.md#2026-10-26-visual-qa-review-1-and-the-i3-scan).

