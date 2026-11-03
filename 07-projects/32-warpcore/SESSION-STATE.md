# SESSION-STATE — Warpcore

_Last updated: 2026-11-03 15:20 PST — deployed on Unraid behind Access_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: Warpcore is Synapse's web surface (chat, live docs, artifacts, agent tasks) across Mac, Windows, iPhone, and iPad, routed through a LiteLLM gateway on Unraid and built on Unicron. Planned 2026-11-03; the W0 skeleton was built and deployed on Unraid behind Cloudflare Access the same day, at https://warpcore.snds-server.com.
- **Current focus**: finishing W0 ([SEA-42](https://linear.app/snds/issue/SEA-42), Agent Working until [w0-06](checklist.md#w0-06) closes).
- **Working set**: [README.md](README.md), [checklist.md](checklist.md), tracker (https://claude.ai/artifact/8VqJkK2kqY6xQkntkwF4tJ; live status in its database, items keyed by ID), engineering and design plan (https://claude.ai/artifact/EUazbYMSiEq6GbQdEanowR), the project plan (https://claude.ai/artifact/VGE9EkpEN8a6i3mAzBnqWg), Linear project [Warpcore](https://linear.app/snds/project/warpcore-f3aa2a96b03a).
- **Last action**: deployed the stack on Unraid at `cde7c08` and verified it; Sean confirmed his email shows after signing in on his phone. Tracker w0-04 and w0-05 done; evidence on SEA-42. By Claude Opus 5.5 · Claude Code · Enterprise PC.
- **Next action**: add token lint, axe, and the DSA ratchet to CI ([w0-06](checklist.md#w0-06)), then move SEA-42 to Agent Done. Open Unicron PRs for Popover, Select, ResizablePanes.
- **Open decisions**: none; dec-01 to dec-09 are decided (README D1–D11).
- **Blocked on**: nothing.
- **Known gaps**: a real reboot is untested (run it after the parity check finishes; it was paused at 91.9%). The app page on `:8090` loads on the LAN without Access, though the API still returns 401 there.
- **In-flight / do-not-touch**: nothing.
- **Agent thread**: Claude Opus 5.5 / Claude Code cloud (2026-11-03): hardware advice, infrastructure plan, Warpcore plan, Linear issues, scaffold. Claude Opus 5.5 / Claude Code on Enterprise PC (2026-11-03): Unraid deploy.

### Environment
- **Context profile**: `personal-solo`
- **Machine**: Enterprise PC (Windows)
- **Project root**: `07-projects/32-warpcore/` (vault baton); code lives in the `snds/warpcore` repo (checkout under the platform's Projects folder)
- **Server**: `root@10.42.1.162`; code at `/mnt/user/appdata/warpcore/src`, secrets in its `deploy/.env` (mode 600, never committed), read-only deploy key in `/mnt/user/appdata/warpcore/ssh/`. Update with `git pull` there, then `docker compose -f deploy/compose.yaml up -d --build`.
- **SSH from Enterprise PC**: `~/.ssh/warpcore_unraid`, authorized in the Unraid GUI; remove it there to revoke.

### VCS state
- **Repo**: `snds/warpcore` (private) · `main` @ `cde7c08` · CI green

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

### 2026-11-03 — Unraid deploy

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: stack running on Unraid behind Cloudflare Access, verified from the server, from outside, and by Sean's phone sign-in. w0-04 and w0-05 done.
**Learned**: `CF_ACCESS_TEAM` takes only `snds`, because `access.ts` appends `.cloudflareaccess.com`. Unraid runs `docker stop` on every container at shutdown, so `unless-stopped` doesn't survive a reboot; compose now uses `always` (`cde7c08`). GitHub port 22 is blocked outbound from the server, so its clone uses `ssh.github.com:443`. Compose comes from the Compose Manager Plus plugin. Port 8787 on the host belongs to `binhex-readarr`, not Warpcore.
**Next resumption needs**: w0-06; reboot test after the parity check.
