# SESSION-STATE — Warpcore

_Last updated: 2026-11-03 14:55 PST — W0 skeleton pushed_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: Warpcore is Synapse's web surface (chat, live docs, artifacts, agent tasks) across Mac, Windows, iPhone, and iPad, routed through a LiteLLM gateway on Unraid and built on Unicron. Planned 2026-11-03; W0 skeleton built and pushed the same day.
- **Current focus**: finishing W0 ([SEA-42](https://linear.app/snds/issue/SEA-42), Agent Working).
- **Working set**: [README.md](README.md), [checklist.md](checklist.md), tracker (https://claude.ai/artifact/8VqJkK2kqY6xQkntkwF4tJ; live status in its database, items keyed by ID), engineering and design plan (https://claude.ai/artifact/EUazbYMSiEq6GbQdEanowR), the project plan (https://claude.ai/artifact/VGE9EkpEN8a6i3mAzBnqWg), Linear project [Warpcore](https://linear.app/snds/project/warpcore-f3aa2a96b03a).
- **Last action**: pushed the W0 skeleton to `snds/warpcore` main (`733570f`); CI green including both images. Tracker items w0-01–03 done, w0-04/05 blocked on Sean, w0-06 doing. By Claude Opus 5.5 · Claude Code · cloud VM.
- **Next action**: when Sean has created the Access app and run the compose file on Unraid, verify sign-in end to end and close SEA-42. Meanwhile add token lint, axe, and the DSA ratchet to CI ([w0-06](checklist.md#w0-06)), and open Unicron PRs for Popover, Select, ResizablePanes.
- **Open decisions**: none; dec-01 to dec-09 are decided (README D1–D11).
- **Blocked on**: Sean — Cloudflare Access application (team name + AUD tag) for [w0-04](checklist.md#w0-04); `.env` + Unraid run for [w0-05](checklist.md#w0-05).
- **In-flight / do-not-touch**: nothing.
- **Agent thread**: Claude Opus 5.5 / Claude Code cloud (2026-11-03): hardware advice, infrastructure plan, Warpcore plan, Linear issues, scaffold.

### Environment
- **Context profile**: `personal-solo`
- **Machine**: cloud VM
- **Project root**: `07-projects/32-warpcore/` (vault baton); code lives in the `snds/warpcore` repo (checkout under the platform's Projects folder)

### VCS state
- **Repo**: `snds/warpcore` (private) · `main` @ `733570f` · CI green

---

## Session history (append-only)

### 2026-11-03 — checkpoint (seeded)

**Focus this session**: hardware, routing, and front-end planning, ending in the Warpcore plan.
**Machine**: cloud VM
**Accomplishments**: infrastructure plan and Warpcore project plan published; Linear project and SEA-42 to SEA-49 filed; this folder scaffolded.
**Decisions made**: D1–D4 in the README.
**Next resumption needs**: start W0.

### 2026-11-03 — W0 skeleton

**Agent**: Claude Opus 5.5 / Claude Code / cloud VM
**Accomplishments**: pnpm monorepo, Unicron shell with four layouts, Access-checked Hono API, Dockerfile + nginx + Unraid compose, CI (32 tests). Pushed `733570f`.
**Learned**: Vitest must load Unicron through Vite (`server.deps.inline`) because the tarball store path contains `%2F`; tsup's `noExternal` only works from a config file.
**Next resumption needs**: Sean's Access app + Unraid run.
