# SESSION-STATE — Browser

_Last updated: 2026-10-31 — checkpoint (plan set pushed)_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: **Picard**: a privacy- and security-first consumer browser. Chromium without Google on desktop and Android, WebKit on iOS. Lockdown's security model, Unicron UI, no crypto, ads or AI. Private repo `snds/picard` holds the research, a 119-feature phased plan, all 13 decisions, a roadmap, an engineering plan and a 362-ticket backlog. Nothing built.
- **Current focus**: Sean reviews the plan set and answers two items: the team size (about 7–8 people in Phase 0 rising to 16–17 by 1.0, against D-02's 6–10 engineers) and whether to ship an early 'move from Arc' guide before Arc closes on 2026-12-22.
- **Working set**: `~/Projects/picard` — `docs/product/00-product-brief.md` (§12 decisions, §14 notes and reconciliation), `features.json` → `01-feature-list.md` (`tools/build_plan.py`), `02-roadmap.md` (CP-0.1…CP-4.6), `docs/engineering/00-engineering-plan.md` (TQ-01…, risks, §10.1 conflicts), `docs/backlog/tickets.csv` → `00-index.md` (`tools/build_backlog_index.py`, validates IDs, dependencies and coverage), the plan page `docs/product/plan.html` (`tools/build_page.py`), and the research in `docs/research/2026-10-30/`.
- **Last action**: 2026-10-31 — Sean answered round 2: Widevine yes; Google Safe Browsing through our proxy if free, plus open and user lists; MV2 and MV3 both; suite bundle plus hosted sync, with a privacy-search revenue share in reserve; sharing with other people dropped; private routes in Phase 2. The repo was renamed `snds/browser` → `snds/picard` (Sean did it in GitHub settings; the proxy blocks settings writes). Wrote the roadmap; agents wrote the engineering plan and backlog; reconciled their 13 conflicts. Pushed `aa7d864`; page republished. By Claude Opus 5.5 · Claude Code · cloud session.
- **Next action**: Sean: confirm the team size and the Arc idea. Then CP-0.1 asks: the Widevine licence request to Google, Safe Browsing browser-vendor terms, a castLabs EVS account, and a trademark search for 'Picard'. Then Phase 0 per `docs/backlog/00-index.md` (critical path FND-003 → FND-015).
- **Open decisions**: Team size (C-12) and an early Arc move (C-13). Technical questions TQ-01… in the engineering plan, notably whether Android has an Extended Stable channel and serving Widevine from our own server (TQ-03). Cross-project asks are in the backlog: LKD-* (Lockdown: browser-profile vault type, quota, shared crates; log in [[07-projects/28-lockdown/SESSION-STATE|Lockdown]]) and DS-* (Unicron: token code generation for C++/Kotlin/Swift and browser-frame components; log in [[07-projects/29-unicron/SESSION-STATE|Unicron]]).
- **Known gaps**: "(verify)" items — Widevine terms, Safe Browsing commercial terms, Chrome Web Store terms for other browsers, Brave patch speed. Unreachable: Mozilla Connect votes, Bugzilla, Chromium tracker, Reddit. GitHub list pages give comment counts, not thumbs-up.
- **Blocked on**: Sean's decisions.
- **In-flight / do-not-touch**: none.
- **Agent thread**: Claude/Claude Code cloud (2026-10-30): repo + research + plan.

### Environment
- **Context profile**: `personal-solo`
- **Project root**: `~/Projects/picard` (remote `snds/picard`, private)

### VCS state
- **Branch**: `main`
- **Last commit**: `aa7d864` — plan set
- **Uncommitted changes**: no

---

## History (newest first)

### 2026-10-31 — Plan set
Round-2 decisions recorded, repo renamed to snds/picard, and the roadmap, engineering plan and 362-ticket backlog written and reconciled.

### 2026-10-30 — Decisions D-01–D-13
Sean named the product Picard and answered all thirteen decisions; five stay open with research notes in the brief §14.

### 2026-10-30 — Project started
Sean asked for a competitive analysis and phased feature list for a privacy-first browser in the Lockdown/Vale suite. Repo created, research and plan pushed.
