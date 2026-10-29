# SESSION-STATE — Media Player

_Last updated: 2026-10-28 — research, plans and 811-ticket backlog pushed; five decisions wait on Sean_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: A planned media player family + self-hosted server to beat Plex, Jellyfin and Emby. Research, per-app design and engineering plans and a prioritized backlog are in the private repo `snds/media-player`. Nothing built.
- **Current focus**: Sean reviews the program plan and makes the Phase 0 decisions.
- **Working set**: `~/Projects/media-player` — `plans/00-program-plan.md` (decisions A1–A13, phases 0–7, team ~19–23, ~18–22 months to 1.0), `plans/01`–`08` (server, shared core, web + TV web, desktop, Apple, Android, design system, cloud), `backlog/00-index.md` (811 tickets, 118 epics, Phase 0 critical path), `backlog/tickets.csv` (import file; regenerate with `python3 -I tools/backlog_to_csv.py`), `docs/01`–`03` (roles, journeys, experience deltas), `research/` (teardowns, competitive), `docs/tech-stack-evaluation.md`, and the design-system evaluation (the repo's DS folder, `evaluation.md`).
- **Recommended shape**: native engine owns video, UI overlays it. Rust server + shared Rust core (UniFFI). SwiftUI for all Apple, Compose + Compose for TV for Android and Fire OS, one SolidJS app for web, webOS, Tizen, Fire TV Vega OS and the Windows/Linux desktop (Tauri over a native mpv window; Qt 6 fallback). Own consumer design system (~276 person-weeks): DTCG tokens via Style Dictionary, Ark UI / native controls for behaviour, Norigin for TV-web focus.
- **Last action**: Ran six research passes (two teardowns, major players, niche players + pain points, tech stack, design systems), wrote roles/journeys/deltas and the program plan, four parallel plan + backlog passes, validated the backlog, pushed `96f57e4` to `main`. By Claude Opus 5.5 · Claude Code desktop · Personal MBP, 2026-10-28.
- **Next action**: Sean decides, in order: PGM-001 business model → PGM-005 funding → PGM-003 music in v1 → PGM-002 name → DS-005 visual direction. Then Phase 0: 29 spikes with pass/fail gates (desktop overlay DSK-001/003/004 is the highest risk), device lab PGM-020, reference media PGM-021.
- **Open decisions**: the five above; Dolby MAT route (APL-011/PGM-012); TMDB/TVDB commercial licences (SRV-059); whether the token pipeline shares tooling with [[07-projects/29-unicron/SESSION-STATE|Unicron]] (Unicron is web/shadcn-based and productivity-flavoured; this product needs a consumer, TV-capable system across three stacks, so a shared pipeline at most, not a shared component library). Lockdown uses the same Rust core + Tauri + SwiftUI + Compose shape, so its lessons apply.
- **Known gaps**: no hands-on device testing yet (platform grades are synthesized from sources); Reddit was unreachable (community evidence via forums and mirrors); "(verify)" items across research docs; licensing points need counsel. Overlaps to merge on import: DS-154/TVW-090, AND-132/APL-129.
- **Blocked on**: Sean's decisions above.
- **In-flight / do-not-touch**: none.
