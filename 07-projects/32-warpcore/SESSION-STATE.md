# SESSION-STATE — Warpcore

_Last updated: 2026-11-04 10:15 PST — w1-04 done; slots resize in production_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: Warpcore is Synapse's web surface (chat, live docs, artifacts, agent tasks) across Mac, Windows, iPhone, and iPad, routed through a LiteLLM gateway on Unraid and built on Unicron. Planned 2026-11-03; the W0 skeleton was built and deployed on Unraid behind Cloudflare Access the same day, at https://warpcore.snds-server.com.
- **Current focus**: W1 ([SEA-43](https://linear.app/snds/issue/SEA-43)): the infrastructure it needs, and the chat database.
- **Working set**: [README.md](README.md), [checklist.md](checklist.md), tracker (https://claude.ai/artifact/8VqJkK2kqY6xQkntkwF4tJ; live status in its database, items keyed by ID), engineering and design plan (https://claude.ai/artifact/EUazbYMSiEq6GbQdEanowR), the project plan (https://claude.ai/artifact/VGE9EkpEN8a6i3mAzBnqWg), Linear project [Warpcore](https://linear.app/snds/project/warpcore-f3aa2a96b03a).
- **Last action**: merged snds/unicron#65 and #66, released `@unicron/ui` 0.17.0 and `@unicron/tokens` 0.11.0, moved Warpcore onto them, and swapped the CSS grid for ResizablePanes (`df7a8f8`, deployed). By Claude Opus 5.5 · Claude Code · Enterprise PC.
- **Next action**: Tailscale, the model server, and LiteLLM (inf-01 to inf-07), with w1-01 alongside. Sean also has snds/unicron#67 to merge, a docs fix.
- **Open decisions**: none; dec-01 to dec-09 are decided (README D1–D11).
- **Blocked on**: nothing.
- **Known gaps**: Sean confirmed all devices reach the site through the tunnel (2026-11-03). Gates in the engineering plan but not in w0-06 aren't built yet: ESLint, the APCA contrast gate, and end-to-end flows. The DSA ratchet fails when correct-use violations grow, not on a new snowflake or falling adoption as the plan words it. ResizablePanes has only emulated touch behind it; a drag on Sean's real iPad and a real screen reader are still unchecked.
- **In-flight / do-not-touch**: nothing.
- **Agent thread**: Claude Opus 5.5 / Claude Code cloud (2026-11-03): hardware advice, infrastructure plan, Warpcore plan, Linear issues, scaffold. Claude Opus 5.5 / Claude Code on Enterprise PC (2026-11-03): Unraid deploy.

### Environment
- **Context profile**: `personal-solo`
- **Machine**: Enterprise PC (Windows)
- **Project root**: `07-projects/32-warpcore/` (vault baton); code lives in the `snds/warpcore` repo (checkout under the platform's Projects folder)
- **Server**: `root@10.42.1.162`; code at `/mnt/user/appdata/warpcore/src`, secrets in its `deploy/.env` (mode 600, never committed), read-only deploy key in `/mnt/user/appdata/warpcore/ssh/`. Update with `git pull` there, then `docker compose -f deploy/compose.yaml up -d --build`.
- **Network**: the app isn't published on the LAN. The tunnel route is `http://172.17.0.1:8090`, which relies on `cloudflared` staying on Docker's default bridge network.
- **SSH from Enterprise PC**: `~/.ssh/warpcore_unraid`, authorized in the Unraid GUI; remove it there to revoke.

### VCS state
- **Repo**: `snds/warpcore` (private) · `main` @ `df7a8f8` · the server runs `df7a8f8`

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

### 2026-11-03 — CI gates

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: token lint, axe in Playwright, and the DSA ratchet in CI and `pnpm check` (`b18dcf9`); each failed on planted violations. Deploy docs corrected. w0-06 done, SEA-42 Agent Done.
**Learned**: axe must wait for `document.fonts.ready`; before the icon font loads, an icon is its ligature's text and axe intermittently reports a label mismatch on the button. Playwright uses the machine's browser: Edge on Windows, Chrome elsewhere.
**Next resumption needs**: reboot test after the parity check.

### 2026-11-03 — LAN route closed

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `web` no longer published on the LAN (`1fc2689`); tunnel moved to the bridge gateway, with `web` publishing on both addresses during the switch (it restarted twice for a few seconds). `10.42.1.162:8090` now refuses connections, and Sean's phone sign-in works over the new route. SEA-42 reopened for this, then back to Agent Done.
**Learned**: a container on Docker's default bridge reaches a port published on the gateway address, so nothing on another network needs joining.
**Next resumption needs**: reboot test after the parity check.

### 2026-11-03 — Reboot test

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: Sean rebooted the server. All three containers came back with no manual step, about 3 minutes after boot, and every server check passed; `cloudflared` registered 4 tunnel connections with no origin errors. W0's goal is fully met.
**Learned**: Unraid's autostart list holds five names with no container behind them (Krusader, lidarr, prowlarr, radarr, sonarr); they're harmless.
**Next resumption needs**: Unicron PRs for Popover, Select, ResizablePanes, then W1.

### 2026-11-04 — Unicron PRs

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: built Popover, Select, and ResizablePanes in Unicron with tests, docs, and playground sections; opened #65 and #66. Both are hand-raised with no DSA record, because nothing in an app uses them yet, and the PRs say that skips step 1 of Unicron's loop.
**Learned**: the Unicron checkout is `~/Projects/unicron` on this PC. Tailwind only scans `packages/ui/src/components`, so a shared class list can't live in `lib/`. `pnpm regen` keeps the `IconPlaceholder` import when shadcn is cloned with CRLF line endings. In jsdom a Base UI Select won't stay open on a simulated click, so tests open it by keyboard. `react-resizable-panels` ships often, so #66 pins 4.14.8, the newest release at least two weeks old.
**Next resumption needs**: review of #65 and #66, then a Unicron release and the Warpcore bump.

### 2026-11-04 — Unicron release, slots resize

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: merged the Unicron PRs and released 0.17.0; Warpcore uses it, with draggable slots wherever more than one shows, and sizes remembered per set of slots. Added real-pointer and emulated-touch tests to `pnpm check`. Deployed; only `web` restarted. w1-04 done.
**Learned**: deleting a PR's base branch on merge closed the stacked PR rather than retargeting it; restoring the branch, reopening, and retargeting recovered it, and the next stack should retarget before merging. `dsa` counts a spread onto a system component, so pass hook results by name. Screenshots in the desktop browser pane can lag the page: check state through the DOM.
**Next resumption needs**: inf-01 onward; a drag on the real iPad.
