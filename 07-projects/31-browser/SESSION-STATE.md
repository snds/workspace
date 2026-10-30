# SESSION-STATE — Browser

_Last updated: 2026-10-30 — checkpoint (decisions recorded, Picard named)_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: **Picard** (named 2026-10-30, D-01): a privacy- and security-first consumer browser. Chromium without Google on desktop and Android, WebKit on iOS. Lockdown's security model, Unicron UI, no crypto, ads or AI. Research, a 120-feature phased plan and the decision notes are in the private repo `snds/browser`. Nothing built.
- **Current focus**: the open decisions: D-04 Widevine (ask Google early; castLabs signing is free), D-05 phishing source (revised: open feeds on the device plus an opt-in Google proxy), D-06 MV2, D-09 money, D-12 private routes (Tor via Arti, Phase 2).
- **Working set**: `~/Projects/browser` — `docs/product/00-product-brief.md`, `docs/product/features.json` (source) → `docs/product/01-feature-list.md` (run `python3 -I tools/build_plan.py`), `docs/research/2026-10-30/01–03`.
- **Last action**: 2026-10-30 — Sean answered D-01–D-13. Decided: Picard, Extended Stable, desktop first, Lockdown core plus a hand-off to the user's preferred password manager (new F-120), native frame, opt-in crash reports, own-devices-only sync with self-hosting on the Lockdown server, licence revisit near 1.0. Wrote brief §14 decision notes; F-042 reshaped to Phase 2 private routes; F-066 to P3. Pushed `5c81a95`; page republished (https://claude.ai/artifact/CBMrt7AYGHkLuuu2xGQaAM). Earlier the same day: repo, research and the plan. By Claude Opus 5.5 · Claude Code · cloud session.
- **Next action**: Sean closes D-05, D-06, D-09 and D-12, and confirms whether to rename the repo `snds/browser` → `snds/picard`. Then write the plan set (engineering plan, roadmap, backlog), as Media Player did.
- **Open decisions**: D-04 (cost, pending a Google answer), D-05, D-06, D-09, D-12, plus the repo rename and the trademark check for Picard. Cross-project: Lockdown needs a "browser profile" record type and a larger storage quota so self-hosted Picard profiles can live on the Lockdown server (D-11); log it in [[07-projects/28-lockdown/SESSION-STATE|Lockdown]]. Unicron needs a token build for C++/Swift/Kotlin and browser-frame components (D-08); log it in [[07-projects/29-unicron/SESSION-STATE|Unicron]].
- **Known gaps**: "(verify)" items — Widevine terms, Safe Browsing commercial terms, Chrome Web Store terms for other browsers, Brave patch speed. Unreachable: Mozilla Connect votes, Bugzilla, Chromium tracker, Reddit. GitHub list pages give comment counts, not thumbs-up.
- **Blocked on**: Sean's decisions.
- **In-flight / do-not-touch**: none.
- **Agent thread**: Claude/Claude Code cloud (2026-10-30): repo + research + plan.

### Environment
- **Context profile**: `personal-solo`
- **Project root**: `~/Projects/browser` (remote `snds/browser`, private)

### VCS state
- **Branch**: `main`
- **Last commit**: `5c81a95` — decisions D-01–D-13
- **Uncommitted changes**: no

---

## History (newest first)

### 2026-10-30 — Decisions D-01–D-13
Sean named the product Picard and answered all thirteen decisions; five stay open with research notes in the brief §14.

### 2026-10-30 — Project started
Sean asked for a competitive analysis and phased feature list for a privacy-first browser in the Lockdown/Vale suite. Repo created, research and plan pushed.
