# SESSION-STATE — Browser

_Last updated: 2026-10-30 — checkpoint (research + feature plan pushed)_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: A privacy- and security-first consumer browser: Chromium without Google (desktop, Android), WebKit on iOS, Lockdown's security model, Unicron UI, no crypto, ads or AI. Research and a 119-feature phased plan are in the private repo `snds/browser`. Nothing built.
- **Current focus**: Sean reviews `docs/product/00-product-brief.md` and decides D-01–D-13 (§12).
- **Working set**: `~/Projects/browser` — `docs/product/00-product-brief.md`, `docs/product/features.json` (source) → `docs/product/01-feature-list.md` (run `python3 -I tools/build_plan.py`), `docs/research/2026-10-30/01–03`.
- **Last action**: 2026-10-30 — created the private repo `snds/browser`; three research passes (24-browser feature inventory with user counts, issue-backlog mining across 15 products, platform and security constraints incl. Lockdown and Unicron reads); wrote the brief and the phased list (P0 68 / P1 33 / P2 12 / P3 6; P0 is 19 inherit, 29 adapt, 20 build). Pushed `44f86c3`. Readable page: https://claude.ai/artifact/CBMrt7AYGHkLuuu2xGQaAM (private; rebuild with `tools/build_page.py`). By Claude Opus 5.5 · Claude Code · cloud session.
- **Next action**: Sean decides D-02 (Chromium cadence), D-03 (platform order), D-04 (Widevine), D-07 (Lockdown core as password manager), D-08 (native frame + Unicron tokens vs web frame). Then: a plan set like Media Player's (engineering plan, roadmap, backlog).
- **Open decisions**: D-01–D-13 in the brief §12. Cross-project: Unicron needs a token build to C++/Swift/Kotlin and browser-frame components if D-08 goes native — log in [[07-projects/29-unicron/SESSION-STATE|Unicron]] once decided. Sync reuses Lockdown's core (OPAQUE, Secret Key, PQ, KT, anti-rollback, D246 pairing) — coordinate with [[07-projects/28-lockdown/SESSION-STATE|Lockdown]].
- **Known gaps**: "(verify)" items — Widevine terms, Safe Browsing commercial terms, Chrome Web Store terms for other browsers, Brave patch speed. Unreachable: Mozilla Connect votes, Bugzilla, Chromium tracker, Reddit. GitHub list pages give comment counts, not thumbs-up.
- **Blocked on**: Sean's decisions.
- **In-flight / do-not-touch**: none.
- **Agent thread**: Claude/Claude Code cloud (2026-10-30): repo + research + plan.

### Environment
- **Context profile**: `personal-solo`
- **Project root**: `~/Projects/browser` (remote `snds/browser`, private)

### VCS state
- **Branch**: `main`
- **Last commit**: `44f86c3` — plan page
- **Uncommitted changes**: no

---

## History (newest first)

### 2026-10-30 — Project started
Sean asked for a competitive analysis and phased feature list for a privacy-first browser in the Lockdown/Vale suite. Repo created, research and plan pushed.
