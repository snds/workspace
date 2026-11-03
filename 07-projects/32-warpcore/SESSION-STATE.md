# SESSION-STATE — Warpcore

_Last updated: 2026-11-03 13:30 PST — checkpoint (project scaffolded)_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: Warpcore is Synapse's web surface (chat, live docs, artifacts, agent tasks) across Mac, Windows, iPhone, and iPad, routed through a LiteLLM gateway on Unraid and built on Unicron. Planned 2026-11-03; nothing built.
- **Current focus**: plans done; W0 is next.
- **Working set**: [README.md](README.md), [checklist.md](checklist.md), tracker (https://claude.ai/artifact/8VqJkK2kqY6xQkntkwF4tJ; live status in its database, items keyed by ID), engineering and design plan (https://claude.ai/artifact/EUazbYMSiEq6GbQdEanowR), the project plan (https://claude.ai/artifact/VGE9EkpEN8a6i3mAzBnqWg), Linear project [Warpcore](https://linear.app/snds/project/warpcore-f3aa2a96b03a).
- **Last action**: project scaffolded; engineering and design plan written; tracker published and seeded with 61 items. Update the tracker's status with `ArtifactData update` on `items/<id>` as work moves, then refresh checklist.md at session end. By Claude Opus 5.5 · Claude Code · cloud VM.
- **Next action**: claim W0 ([SEA-42](https://linear.app/snds/issue/SEA-42)): create `snds/warpcore`, wire Unicron, the app shell with four layouts, Cloudflare Access, and the Unraid container. W1 also needs the gateway (infrastructure plan phase 2).
- **Open decisions**: eight, listed as `dec-01` to `dec-08` in [checklist.md](checklist.md#dec-01) and the tracker.
- **Blocked on**: nothing for W0.
- **In-flight / do-not-touch**: nothing.
- **Agent thread**: Claude Opus 5.5 / Claude Code cloud (2026-11-03): hardware advice, infrastructure plan, Warpcore plan, Linear issues, scaffold.

### Environment
- **Context profile**: `personal-solo`
- **Machine**: cloud VM
- **Project root**: `07-projects/32-warpcore/` (vault baton); code will be in `~/Projects/warpcore`

### VCS state
- **Repo**: `snds/warpcore` — not created yet

---

## Session history (append-only)

### 2026-11-03 — checkpoint (seeded)

**Focus this session**: hardware, routing, and front-end planning, ending in the Warpcore plan.
**Machine**: cloud VM
**Accomplishments**: infrastructure plan and Warpcore project plan published; Linear project and SEA-42 to SEA-49 filed; this folder scaffolded.
**Decisions made**: D1–D4 in the README.
**Next resumption needs**: start W0.
