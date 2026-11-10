# SESSION-STATE — Warpcore

_Last updated: 2026-11-08 — W4–W7 lanes landed; remote context live; one-click updates under way_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: Warpcore is Synapse's web surface (chat, live docs, artifacts, agent tasks) across Mac, Windows, iPhone, and iPad, routed through a LiteLLM gateway on Unraid and built on Unicron. Planned 2026-11-03; the W0 skeleton was built and deployed on Unraid behind Cloudflare Access the same day, at https://warpcore.snds-server.com.
- **Current focus**: autonomous lanes, coordinated by one session and tracked in the tracker's database. Now: one-click updates (D12, Warpcore side), Unicron 0.23 gaps upstream, and Synapse fixes (Windows sy-access tests, remote context saying why it's off, settings writers that can wipe the file).
- **Working set**: [README.md](README.md), [checklist.md](checklist.md), tracker (https://claude.ai/artifact/8VqJkK2kqY6xQkntkwF4tJ; live status in its database, items keyed by ID), engineering and design plan (https://claude.ai/artifact/EUazbYMSiEq6GbQdEanowR), the project plan (https://claude.ai/artifact/VGE9EkpEN8a6i3mAzBnqWg), Linear project [Warpcore](https://linear.app/snds/project/warpcore-f3aa2a96b03a).
- **Last action**: 2026-11-08. Deployed `b50a971` (Unicron 0.23 agent components, remote context). Remote context (w6-01) went live: the API asks Synapse on voyager (100.64.64.91:7414, Tailscale) with `SY_REMOTE_URL`/`SY_REMOTE_TOKEN` from the server's `deploy/.env`. Answered the update proposal as D12. Merged by Sean: Unicron #76–#81 and #84, Synapse #87 and #102, workspace #96. By Claude Opus 5.5 · Claude Code · Enterprise PC.
- **Next action**: deploy each green batch from the three lanes. Sean, to go live: merge snds/synapse#103; the game watcher and HA details plus a fallback alias (inf-09, inf-10); M4 keys and connections (mon-3, mon-4); the GitHub write token (w4-06); the artifacts hostname (w5-01); real-device checks; the v1 bar (w4-07); gameplay measurement (inf-11, inf-12). **Never run browser tests on this PC**: CI only, and wait for it before deploying.
- **Open decisions**: None blocking. Whether to add `moe-120b` is now only about answer quality.
- **Blocked on**: Yjs 14 stable, for w2-05, w3-01, w3-02, w3-04, w5-03 and the doc half of w7-02.
- **Known gaps**: Sean confirmed all devices reach the site through the tunnel (2026-11-03). Gates in the engineering plan but not in w0-06 aren't built yet: ESLint, the APCA contrast gate, and end-to-end flows. The DSA ratchet fails when correct-use violations grow, not on a new snowflake or falling adoption as the plan words it. ResizablePanes has only emulated touch behind it; a drag on Sean's real iPad and a real screen reader are still unchecked. `/api/sessions` hasn't had an authenticated request on the server, since nothing in the app calls it yet. `routing` is free text until the gateway's states are known. There are no database backups until w7-01, so settle that before real conversations matter.
- **In-flight / do-not-touch**: lanes at work: Hardening (one-click updates, Warpcore), Warpcore tasks UX (Unicron gap PRs), Engine hardening (Synapse PRs). The coordinator deploys; lanes don't.
- **Agent thread**: Claude Opus 5.5 / Claude Code cloud (2026-11-03): hardware advice, infrastructure plan, Warpcore plan, Linear issues, scaffold. Claude Opus 5.5 / Claude Code on Enterprise PC (2026-11-03): Unraid deploy.

### Environment
- **Context profile**: `personal-solo`
- **Machine**: Enterprise PC (Windows)
- **Project root**: `07-projects/32-warpcore/` (vault baton); code lives in the `snds/warpcore` repo (checkout under the platform's Projects folder)
- **Server**: `root@10.42.1.162`; code at `/mnt/user/appdata/warpcore/src`, secrets in its `deploy/.env` (mode 600, never committed), read-only deploy key in `/mnt/user/appdata/warpcore/ssh/`. Update with `git pull` there, then `docker compose -f deploy/compose.yaml up -d --build`.
- **Sandboxes**: `warpcore-sandbox-1` holds the per-task VMs, with `/dev/kvm` and nothing published, on the `warpcore_sandboxes` network with only the API. Self-test: `docker compose -f deploy/compose.yaml run --rm --no-deps -T sandbox node dist/selftest.js`. The gateway joins that network from its own stack, so bring Warpcore's stack up first. A real task by hand: `apps/api/src/engines/engine-check.ts`, whether tasks ask when they should: `question-check.ts`, and 15 real tasks in Unicron with checks of their own: `task-check.ts` (`CHECK_PROVE=1` proves the checks without a model); wait for the gateway first, since LiteLLM takes about a minute to start.
- **Remote context**: Synapse on voyager serves `POST /v1/context` on its Tailscale address, only to the server (100.66.221.101), with the token in its data folder's `remote-context.token` and the server's `SY_REMOTE_TOKEN`. Off when the Mac is off; tasks then run without context. Synapse's `docs/remote-context.md` has the setup.
- **Download sources**: a VM whose task has sources gets a gate at 10.0.2.102:3128, outside the VM, with a certificate made for that VM. Only listed hosts and paths, reads only (and git fetch), with keys added there. Keys are sealed in Postgres with `SOURCES_KEY` (server `deploy/.env`, never printed); changing it loses them. Without sources, there's no gate.
- **Local model path**: gateway → `ollama-repair` (`apps/ollama-repair`, delete once ollama/ollama#16686 is fixed) → `desktop-proxy` → Ollama on the desktop's Tailscale address. On the desktop, the firewall has an Allow for `ollama.exe` on the Tailscale adapter, and the two Block rules are disabled.
- **Network**: the app isn't published on the LAN. The tunnel route is `http://172.17.0.1:8090`, which relies on `cloudflared` staying on Docker's default bridge network. The gateway publishes no port; `warpcore_default` connects it to the API as `gateway:4000`.
- **SSH from Enterprise PC**: `~/.ssh/warpcore_unraid`, authorized in the Unraid GUI; remove it there to revoke.

### VCS state
- **Repo**: `snds/warpcore` (private) · `main` is past `78e7814` only by task-check · the server runs `78e7814`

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

### 2026-11-04 — Sessions and messages

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: Drizzle schema and first migration, applied when the API starts; a session store and `/api/sessions` routes. w1-01 done.
**Decisions beyond the plan's field list**: `owner_sub` on sessions, so every query goes through the Access-verified viewer, and another viewer's session reads as not found. `seq` per session, the cursor for w1-02. The browser can only write a person's turn; model, routing, tokens and cost are the server's.
**Learned**: PGlite has one connection, so concurrency needs the real Postgres service in CI (`TEST_DATABASE_URL`; skipped locally because this PC has no Docker). The API's image installs without a lockfile, so its dependencies are pinned exactly. A database error's message can quote its parameters, so the API logs only the error's name and code.
**Next resumption needs**: inf-01 onward; w1-02 once the gateway streams.

### 2026-11-04 — Gateway

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: LiteLLM and its Postgres running on Unraid; six aliases generated from the workspace registry, with a validator for fallbacks and caps. inf-04 and inf-05 done. Open WebUI skipped: it isn't installed, and Warpcore replaces it.
**Learned**: Enterprise is the desktop: RTX 5090 (32 GB), Threadripper 7960X, 128 GB, 2.2 TB free on D:. `qwen3.6:35b` accepts images, so it also serves `vision-qa`. LiteLLM had a second malicious release in 2026, 1.107.0 on 21 October, and changed its signing key from 1.106.3 on; verify with the key from the release notes' pinned commit. The master key and database password were generated on the server and are only in its `deploy/gateway/.env`. The workspace `.gitignore` is an allowlist, so a new tool needs its own line.
**Next resumption needs**: Tailscale up; then Ollama and the fallback test.

### 2026-11-05 — Local models

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: Ollama on the desktop's Tailscale address only, with `qwen3.6:35b` and `qwen3-coder:30b`. Gateway connected; `code-fast` and `draft` answered through their own keys with no fallback. inf-03 done: the runner exited and the model unloaded after 10 idle minutes. Six keys, each limited to its alias and daily cap, in team `warpcore` with the $10 overall cap; keys are only in the server's `deploy/.env`.
**Learned**: Ollama's tray app never brings the server up with `OLLAMA_HOST` on a non-loopback address, and it updates itself, so `deploy/desktop/start-ollama.ps1` replaces it. Until `install-startup.ps1` runs, a reboot leaves no server, and every request goes to the fallback. Per-model budgets on a key need LiteLLM's enterprise licence, hence one key per alias. A team budget blocks only when spend is strictly over it, so a team budget of 0 doesn't block; a key budget of 0 does. Budgets reset at midnight UTC. A limited key can still use its alias's fallback. `qwen3.6:35b` spends about 100 tokens reasoning on even a one-word reply, so callers need generous `max_tokens`. Cold load takes about 50 s. With both models loaded alongside a game, the 32 GB card is nearly full (31.4 GB seen with Factorio running). NVIDIA Overlay's 20 GB and dwm's counter readings look wrong; use `nvidia-smi` and `/api/ps`.
**Next resumption needs**: login entry and Anthropic key. Linear SEA-43 has no comment for this stretch: the connector was unavailable.

### 2026-11-05 — Fallback

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: inf-02 and inf-07 done. Failover time down from about 270 s to 3.8 s. Spend from fallback requests counted on both the alias's key and the team.
**Learned**: A closed port on the desktop drops connections instead of refusing them, so each connect attempt hung for 134 s. LiteLLM's health checks send real completions, which would keep loading the model and break idle unload, so the 3-second connect limit lives in an nginx proxy. After a failure the alias stays on its fallback for 60 s (cooldown), so the desktop coming back takes up to a minute to be used. If the fallback fails too, both are cooled and requests get 429 for that minute. Nano writes `<file>.save` when its session ends before saving: Sean's first key ended up in `deploy/gateway/.env.save`, was rejected as invalid by Anthropic, and that file is still on the server. The session order test tied on PGlite's clock about one run in four; fixed in `ab4bce0`. `7e2c70c` (a README note) went in on a failing `pnpm check` because the commit didn't depend on the result; CI passed it.
**Next resumption needs**: nothing.

### 2026-11-05 — Streaming

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `POST /api/sessions/:id/replies`, `GET .../replies/active`, `GET .../replies/:id/events` (SSE), `POST .../replies/:id/cancel`, `GET /api/spend`; `messages.status` migration; `apps/web/src/chat/follow-reply.ts`, not used by any screen until w1-03. inf-01 done: Sean added the iPad, turned off key expiry and checked cellular.
**Learned**: dec-02's per-task cap is about agent jobs, so it belongs with W4, not chat (corrects the earlier note that it would come with w1-02). Chat has the 80% warning (`cost` event and `/api/spend`), the gateway's stop at 100%, and 16,000 tokens per reply. LiteLLM's stream gives what's needed without extra config: `x-litellm-model-name`, `x-litellm-attempted-fallbacks`, usage and Claude's cost in the last chunk. Hono's `streamSSE` overwrites `Cache-Control`, so `no-transform` is set on the response afterwards. Team spend can lag the newest reply by up to a minute. Events are in memory, so restarting the API loses a reply in progress, though not finished messages: the person's turn stays and they can retry. To test against the real gateway and database without Access, run a loopback copy inside the API container (`unset CF_ACCESS_TEAM CF_ACCESS_AUD; HOST=127.0.0.1 PORT=8799 WARPCORE_DEV_NO_AUTH=1 node dist/server.js`), and delete its sessions afterwards (owner `dev`).
**Next resumption needs**: a signed-in browser for the Cloudflare test. Linear SEA-43 has no comments for this stretch: the connector is disconnected.

### 2026-11-05 — Streaming through Cloudflare

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: w1-02 closed after the browser test. Test sessions removed.
**Learned**: Not exercised: a real phone losing its network, Cloudflare during a wait longer than 13 s (the longest idle seen, shorter than the 15 s heartbeat), and the browser's own automatic retry, which is covered only in tests.
**Next resumption needs**: nothing.

### 2026-11-05 — Conversation

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: w1-03 done. `GET /api/aliases`, served from generated `deploy/gateway/aliases.json`. A reply that was cut off or stopped can be retried without resending. `apps/web/e2e/conversation.e2e.ts`: axe at four layouts in both themes with the picker and details open, plus hover, tap, keyboard and phone overflow.
**Learned**: Added `react-markdown` 10.1.0, `remark-gfm` 4.0.1 and `zod` to the web app. A model's images render as links, because loading one would fetch an address the model chose. Unicron's `Badge` has no warning variant, so the near-cap label is a span using the warning tokens: worth adding upstream. Unicron's `CodeDisplay` is for one-time codes, not code blocks. The state lives in `ConversationProvider` above the slots, because a phone switching tabs unmounts the slot. Layout on a Unicron component goes on a parent (`*:w-full`) to keep the DSA ratchet flat. `qwen3.6:35b` used 2,392 output tokens, mostly reasoning, on a 60-word answer, so local replies take a while to start. Git's `usr/bin` lost bash and ssh for some minutes on 2026-11-05 at about 10:47, then recovered, cause unknown. Browser pane screenshots lag: check the DOM.
**Next resumption needs**: nothing. Not done: sessions and docs lack URLs until w1-07, so a reload returns to the newest conversation; unsent drafts don't survive a reload; no image attachments for `vision-qa`; a conversation past the local models' 32K context loses its oldest text with no warning.

### 2026-11-05 — Installable

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `apps/web/public/manifest.webmanifest`, icons drawn by `scripts/build-icons.py`, iOS tags in `index.html`, `apps/web/e2e/install.e2e.ts`. Theme-color now comes from `--surface-chrome`, and body shows the same colour in the safe areas.
**Learned**: Everything is behind Access, including the manifest and icons: a cookieless request gets a redirect. So the manifest link needs `crossorigin="use-credentials"`. If iOS fetches the touch icon without cookies, the home-screen icon will be a screenshot, and the fix would be an Access bypass for the icon paths, which is Sean's to allow. nginx serves `.webmanifest` as `application/octet-stream` unless told otherwise. The DSA ratchet counts a local `*Button` wrapper as a look-alike. Access only answers whole-page navigations with its form, so an expired sign-in needs a reload, and an installed app has no reload control: hence the buttons. A send that fails because the sign-in expired still shows only the connection message.
**Next resumption needs**: Sean's result from the devices.

### 2026-11-05 — Fit every screen, in Unicron

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Decision**: Sean: responsive fixes, breakpoints and component modes go in Unicron so other apps inherit them. Warpcore keeps only which slots show (`apps/web/src/layout/layout.ts`).
**Accomplishments**: Unicron PR adds `AppFrame`, `AppFrameNav` (bar, or a rail on a short screen), `FoldPanes`, `useViewport`, and the `short:`, `fold-book:`, `fold-tabletop:`, `frame-tight:`, `frame-minimal:` variants. `apps/web/e2e/form-factors.e2e.ts` covers 15 sizes, rotation, keyboard stand-in and both fold poses.
**Learned**: Two causes, measured on `e5aa2cc`: the page was 412px tall in 375px and 368px screens, so it could scroll and iOS kept the offset; and at 768px wide and up fields were 14px, which makes iOS zoom. An iPhone on its side passes the tablet breakpoint at a third of the height, hence `short`. iPhone Duo's Safari sizes (WebKit, Safari 27.1): folded 382×580 and 594×368, open 669×867 and 951×585, two windows 385×571. Its crease makes no segments lying flat, and Viewport Segments is behind a flag there. A scroller under a finger beside a resize handle cancels the drag, so the handle's box now covers its press area on touch. `pnpm install --force` while a preview runs leaves native bindings half-replaced.
**Not verified**: a real iOS device; which of the two causes Sean's phone hit; home-screen viewport sizes on the Duo, which WebKit doesn't publish; Mailbird, Synapse and Lockdown, which get the field and component fixes on their next bump but adopt `AppFrame` by choice.

### 2026-11-05 — Floating nav

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Learned**: WebKit bug 316008: `100vh` and `100lvh` are wrong in a home-screen app not installed with a `black-translucent` status bar, and adding the tag later needs a reinstall. Warpcore keeps `default`, since `black-translucent` means white status text on the light theme. Apple's Design for iPhone Duo: controls go to the side in every pose but the inner display in portrait, and a tab bar stays bottom aligned. Developers report the side follows the camera in landscape and the outer edge in split view; nothing covers home-screen web apps, so the rail is always on the right. Item labels are hidden, as in Sean's YouTube reference; Apple's guidelines suggest labels.

### 2026-11-05 — Reload-safe

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `apps/web/src/chat/route.ts`, `drafts.ts`, `apps/web/src/shell/new-version.tsx`, `apps/web/e2e/reload-safe.e2e.ts`. The last-used slot is remembered too.
**Learned**: A new build is detected by comparing the hashed asset names in `/` with the page's own, so no version file or build step is needed. With an expired sign-in, Access answers `/api/me` with a 302 to its own site, which a fetch can't follow; `redirect: "manual"` tells that from a dropped connection. Checked with a signed-out request to the live site, not with a real expired session.
**For later**: Sean's idea of viewing a Duo at an Apple Store through a temporary open tunnel exposes real conversations and the gateway unless it's a separate build on a fake API. The standing rule says not to weaken access. Offer a demo build. Google SSO in standalone mode may open Safari and not return; the emailed code stays in the app. Linear: this session sees only an unsigned plugin connector and no Linear connector, so SEA-43 has no comments since w1-02.

### 2026-11-05 — Model providers

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Design**: `apps/provider-admin/server.mjs` holds the master key, because LiteLLM's `/model/new` takes any `api_base` and resolves `os.environ/` references: a caller with that key could send the Anthropic key anywhere. It can only connect or remove providers in `deploy/gateway/providers.json`, which Warpcore owns since inf-14 (the generator no longer writes it). Chain: alias, `{alias}-hosted`, `{alias}-fallback`.
**Learned, against the pinned v1.106.6 in a throwaway stack**: an empty fallback group is skipped. A model added at runtime serves the next request, and a removed one is gone within 5 seconds. `/model/info` doesn't return the key. A model LiteLLM has no price for needs `input_cost_per_token`, or a cap sees $0. Per-alias keys refuse request-level `fallbacks`, so work conversations send `disable_fallbacks`.
**Server**: `LITELLM_SALT_KEY` added to `deploy/gateway/.env`. Never change it: connected keys couldn't be read. `PROVIDER_ADMIN_TOKEN` is in both `.env` files.
**Open**: dec-08 says work sessions always go to Claude. They can't reach a hosted provider now, but they can still use the desktop, and no screen creates one yet. Hosted prices in the registry are a copy from 2026-11-05, and OpenRouter's vary by underlying host. Only two providers are listed, against dec-08's "any cloud account"; another is a registry entry.
**Found**: Ollama wasn't running on the desktop, so replies were going to Claude without anyone being told. Restarted. Cause unknown: last boot was 2026-10-28, so the login shortcut hasn't been tested by a reboot, and nothing restarts it if it stops. Needs an owner.

### 2026-11-05 — First real provider key

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Learned**: OpenRouter's `/api/v1/key` accepts a valid key on an account with no credits, so the setting says Connected and every reply falls through to Claude, with only the model label to show it. Worth checking credit on connect, or saying so in the setting. A failing hosted deployment cools down for 60 seconds, so repeat tests need that gap. Checked: the key is encrypted in the database, in no container's logs, and `disable_fallbacks` gave a 504 with no fallback.

### 2026-11-05 — OpenRouter answers

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Learned**: Setting up auto top-up didn't fund a new OpenRouter account; it needed a first purchase, and the credit reached different models within seconds of each other. Cost check: 17 in and 142 out at $0.10/$0.90 per million is the $0.0001295 recorded. Qwen3.6 spends most of a short reply reasoning: 142 tokens to say ok.

### 2026-11-05 — Ollama stays up

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Learned**: Ollama vanishing was very likely the agent's own doing: all its copies ran inside the tool session's job object. A persistent scheduled task was refused for the agent by the permission system, so Sean ran the installer. Task Scheduler also uses job objects, so `IsProcessInJob` true doesn't by itself mean trouble. Server killed: back in 15 seconds. Supervisor and server killed: back at the next check, 266 seconds. Not tried: a reboot or fresh login, and a real session ending. A status bar colour in oklch may not be read by iOS, so it's hex now. Which of the three status bar causes was the real one isn't known.

### 2026-11-05 — Coming back

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Learned**: The two-client server test passed while the app failed the real try: it proved the API could hand a reply over, not that a suspended app would ask. `unfollow` was never cleared when a reply finished, which silently stopped every later refresh. Moving on is decided by the server's `updatedAt`, not a device's clock.

### 2026-11-05 — Settings, updates, skip arrow

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Note**: This changes w1-07's "instead of reloading mid-task": Sean asked for automatic reloads, so they happen on coming back to the app, and never while typing or with a dialog open. Automatic is the default. Reading position isn't kept across a reload.

### 2026-11-05 — W1 complete

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: w1-01 to w1-08 done. Chat runs on the desktop's models with OpenRouter then Claude behind them, on phones, tablets and foldables, reload-safe, updating itself.
**Learned**: Real devices found what tests couldn't, every time: the rotation bug, the crop from 100vh, the white status bar, the missing refresh on return. Server tests prove the server. Keep the device step in every exit check.

### 2026-11-05 — Task and effort

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Decision**: Sean: decouple effort from aliases: a task (Chat or Code), then effort, like Claude's model and effort menu. Aliases stay underneath, keeping their caps.
**Learned, tested on the real gateway**: Effort can't simply pass through. `think: false` is the only control that changes Qwen3.6. `reasoning_effort` does nothing useful on it. Qwen3-coder doesn't reason. Sending `reasoning_effort` to `code-fast` made the local request fail and silently went to paid OpenRouter, so never pass it to a local alias.

### 2026-11-06 — Aliases consolidated

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Learned**: LiteLLM's `PATCH /model/{id}/update` renames a stored model and keeps its encrypted key. A changed `litellm.yaml` needs `restart`, since `up -d` doesn't see a bind-mounted file change. `issue-keys.sh` reset each key's daily spend; the team's total carries on. General falls back to Haiku and Coding to Sonnet, after OpenRouter. Auto's rules have only been tested on written examples, not on real messages.

### 2026-11-06 — Shell slice 2, list data

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: list controls in D4's order, all in `987fc4b`, migration `0002_list_data` applied on the server. `pnpm check` passed with 236 browser tests. Checked live: columns and index exist, search uses the index, every new route answers 401 without sign-in. Not tried through a real signed-in session or on a real device.
**Decisions beyond the review**: A filter for Work needs Work conversations, and nothing could create one, so the new-conversation composer has a Work toggle. `disable_fallbacks` never stopped an alias whose first choice is a cloud account (Strongest), so the server refuses those for work (dec-08) and the picker hides them. Writing in an archived conversation unarchives it. Unread is per device, as D4 said.
**Learned**: Postgres's parser keeps `apps/web/shell.tsx` as one token, so the search index replaces punctuation with spaces first; `left(content, 100000)` keeps a long message from exceeding the tsvector limit. `truncate` inside Unicron's ItemTitle doesn't work, because `w-fit` takes the no-wrap text's full width; `line-clamp-1 wrap-anywhere` does. ItemContent has no `min-w-0`, worth fixing upstream with that. `settings.e2e` had two races with reloads, now closed.
**Sean's correction**: D2's reasoning, that each kind of thing needs its own list, was wrong: canvases, artifacts, HTML files and notes belong to a conversation, and a pivot is for unrelated contexts. D7 in the review proposes the new structure.
**Next resumption needs**: D7 answers.

### 2026-11-06 — D7: what belongs to a conversation

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Decision (Sean, recommendations accepted)**: Everything has one conversation as its home, and a pivot only moves between unrelated places. Tasks belong to a conversation, with a Tasks place across them. A Library arrives with W2 and owns nothing. Models read a note only if it's attached. Nothing exists without a conversation. New checklist items: w2-07, w2-08, w2-09, w4-08.
**Accomplishments**: Unicron #74 and release 0.21.0 add `AppFrameDetail` and `viewport.detailPlacement`. Warpcore `b4cfa1d` removes the slots and adds the panel. `pnpm check` passed with 246 browser tests. On the server, the built bundle has the panel and no slot code. Not tried on a real device or real fold hardware.
**Differences from the D7 page**: The phone panel closes with an X rather than Back, and the ultrawide has one panel rather than a separate details column. Desktop status isn't built.
**Learned**: Sheet's `fullscreen` only covers the width with `side="bottom"`. A remembered `open` must not reopen a sheet, so sheet and beside keep separate state. `skip-to-latest` had the known icon-font axe flake, now fixed by waiting for fonts.
**Next resumption needs**: Sean's real-device look.

### 2026-11-06 — W2: live canvases

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `99bedb4`. `pnpm check` passed with 257 browser tests, including two browser contexts editing one canvas through a real Hocuspocus server, and API tests over real sockets for Access, ownership, persistence and restart. On the server: migration `0003_docs` applied, and the sync route answers 401 with no token and with a forged one. Tracker: w2-02 and w2-07 done.
**Not tested**: a signed-in WebSocket through Cloudflare Access and the tunnel, and real devices. So w2-01 stays open.
**Decisions beyond the plan**: Hocuspocus runs inside the API rather than in its own container: shared Access check and database, nothing new to run, and W3's agents get a direct connection. The cost is that deploying the API drops editors for a moment; they reconnect and resend. Easy to split later, as it's one module (`apps/api/src/docs/sync.ts`).
**Pinned**: Hocuspocus 4.7.1, BlockNote 0.56.0, yjs 13.6.33, y-prosemirror 1.3.7, ws 8.20.0: newest at least two weeks old.
**Learned**: BlockNote's shadcn flavour moved to Base UI, so Unicron's components slot in through `shadCNComponents` with no adapter; only Card stays BlockNote's, as Unicron has none. Collaboration moved to `withCollaboration` from `@blocknote/core/yjs`, with `y-prosemirror` an optional peer that must be installed; `@blocknote/core/y` is for Yjs 14. Hocuspocus's `handleConnection` doesn't wire up messages from a `ws` socket: forward message, pong and close yourself, and ping, or its 30-second idle limit closes the connection. Upgraded sockets keep an HTTP server open, so shutting down has to terminate them. The API checks `Origin` on upgrade, because a browser applies no same-origin rule to a WebSocket. A connection outlives the Access token it was checked with, until it next reconnects. The editor chunk is about 1 MB (305 KB gzipped), so it loads lazily. Host port 8787 is readarr, as noted earlier: the 401 there isn't Warpcore.
**Next resumption needs**: Sean's signed-in check.

### 2026-11-06 — My browser tests locked Sean's Windows account

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**What happened**: Sean came back to the desktop and Windows refused sign-in, including after a restart, until a forced shutdown. Security log: `msedge.exe` 4625 failures (logon type 2, `0xc000006d/0xc000006a`, bad password), exactly 10 per burst, with 4740 lockouts at 07:34:28, 07:55:45, 08:17:27, 08:49:48 and 09:14:02, all during my `pnpm check` runs. Policy is 10 bad sign-ins in 10 minutes, locked for 10 minutes. The last lockout expired at 09:24:02 and Sean signed in at 09:24:46, so time cleared it and the restart didn't.
**Cause**: Playwright starts Edge with fresh profiles under Sean's own account. Most likely Chromium's `CheckBlankPassword`, which calls `LogonUser` with an empty password and remembers the result in a profile. The source shows the call exists; no experiment confirmed it's what fires here. Why each burst stops at 10 isn't explained. Earlier days weren't checked, as the search began at 07:00 today.
**Fix**: `4deff6f`. `playwright.config.ts` refuses on Windows unless `WARPCORE_E2E_ON_WINDOWS=1`, `pnpm a11y` skips with a note, and AGENTS.md says so. Browser tests now run only in CI on Linux, so a browser failure shows up after pushing to main, and deploys wait for CI. There's no WSL or Docker on this PC. Unicron's own browser tests, if it has any, weren't checked.
**Also shipped**: `86e1f34`, w2-03 and w2-08: diagrams as a synced block, notes as a doc kind that a model sees only when added to a message. The preload-link bug in the update check was caught by tests before it reached anyone.
**Learned**: Don't call a locked PC's symptoms unrelated without reading the Security log, which needs admin rights. My first reading of the logs placed the activity overnight, when this session was in fact running until 09:18.

### 2026-11-06 — W2: Library

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `ffa0724`, w2-09. A `/library` place across conversations, with search over titles and written text, and a filter by kind. Opening an item goes to its conversation with the panel open on it. The phone's capsule, the short screen's rail and a fold's header toggle are back, now there's a second place. `pnpm check` passed here without browsers (130 API tests), CI passed 277 browser tests, and I looked at CI's screenshots at three sizes.
**Decisions**: `docs.text` holds plain text beside the Yjs state, written on every save and backfilled at API start, with one unreadable doc skipped rather than stopping the start. New activity elsewhere doesn't pull anyone out of the Library. Starting a doc from the Library isn't built, so w2-07's "creates its conversation" case doesn't arise yet.
**Next resumption needs**: Sean's real-device look; then w2-04.
**Correction**: I closed w2-01 and w2-06 on "It syncs, carry on", and wrote that Sean had confirmed it on two devices. After this deploy the server showed 0 docs, with `n_tup_ins` 0 for the table, while the database has been up for 2 days. So no canvas has ever been saved live, whatever was seen. Both are reopened. No data was lost: sessions (3) and messages (10) are unchanged. Check the server's rows, not only a report, before closing anything that writes.
**Update**: At 19:17 UTC a signed-in canvas reached the server: one row, with state and text saved, so sync through Cloudflare and Access works and w2-01 is closed. The earlier zero was real: nothing had reached this server before that. A second device isn't shown by the row, and `/api/docs` had no signed-in request yet, so w2-06 and live Library search are still unverified.
**Update**: w2-06 is closed, on server evidence. On 2026-11-06 Sean searched the Library on an iPhone (`GET /api/docs?q=` 200, signed in), opened the result, and its canvas grew from 418 to 1026 bytes at 20:25:03 UTC as the iPhone's sync socket closed, with a Windows socket for it still open, and no API errors. What the row can't show is the text appearing live on the other screen: that part is Sean's report, and CI's two-browser test. Remaining in W2: w2-04, w2-05.

### 2026-11-06 — W2: comments

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `e5d5c5a`, `6d17927`, w2-04. Select text in a canvas, choose Add comment, write it. Replies, resolve, reopen and delete, on every device. `pnpm check` passed here without browsers; CI's first run failed 4 of 281 browser tests, the second passed all.
**Decisions**: Threads are in the canvas's own Yjs doc (`threads` map, BlockNote's `YjsThreadStore`), so they sync, save and are deleted with it, with no new table. Docked under the canvas, not floating, as a card over text fits neither a narrow panel, a phone's sheet nor a fold. `CommentThread` is in `apps/web/src/canvas/comment-thread.tsx` and knows nothing of the editor. It's a candidate, and moves to Unicron at w3-04, so this needed no Unicron PR: an earlier note here saying it did was wrong. Canvases only: notes have no comments. Not built: editing a comment, reactions, formatting in a comment, and comments in Library search. Models don't read comments yet (W3).
**Next resumption needs**: w2-04 stays open until a comment made on a real device shows in the server's row (`docs.state` grows). Then w2-05.

### 2026-11-06 — Paused: everything that depends on Yjs

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Decision (Sean)**: "let's pause all work dependent on yjs until 14 is stable and available." It came after I recommended building our own suggestion mark on Yjs 13, which is not being done.
**Why it came up**: BlockNote 0.56's `SuggestionsExtension` is only in `@blocknote/core/y` (`@y/y` 14, `@y/prosemirror` 2). Warpcore is on `@blocknote/core/yjs` (`yjs` 13.6.33, `y-prosemirror` 1.3.7). On 2026-11-06 npm had `@y/y` at `14.0.0-rc.7` (`beta` tag `rc.29`) and `@y/prosemirror` at `2.0.0-0` (`beta` tag `2.0.0-15`). Hocuspocus 4.8.0, the latest, has a peer dependency on `yjs` ^13.6.8.
**Paused**: w2-05, w3-01, w3-02, w3-04, w5-03, and the "syncs doc changes" half of w7-02. These are my reading of what depends on it, for Sean to correct.
**Not paused**: W4, w5-01, w5-02, w3-03, W6, the rest of W7, the monitor. Nothing is removed: canvases, notes, comments and Library stay live on Yjs 13. w2-04 only needs a comment tried on a real device, which is a check and not new work.
**To resume**, all of: `npm view @y/y dist-tags` shows a non-prerelease 14; the same for `@y/prosemirror` 2; Hocuspocus supports it (or there's a plan for the server); BlockNote's `/y` entry point works against them. Moving will also mean converting saved docs (`docs.state`, Yjs 13 updates), and that's a change to live data, so ask first. Check this at the start of a session touching docs. Nothing watches for it automatically.

### 2026-11-06 — W4: engine contract

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `27227d2`, w4-01: `packages/contracts/src/engine.ts`, with 42 new tests. `pnpm check` and CI pass. Nothing uses it yet.
**Decisions**: `resume` also takes a sandbox, which the plan's sketch left out. `Checkpoint` is strict, so a transcript or an engine's session id can't come along. Reported paths must be inside the repo. A task's end state comes from `taskStateAfter`, not from anything the engine claims, and a diff always waits for a person. `engineStreamProblems` is what each adapter's tests must come back empty from. A question ends the stream, and its answer goes in the checkpoint's task file. Not in the contract yet: reporting spend per task (inf-06's per-task cap), which comes with the adapter.

### 2026-11-06 — Direction: one package, on a desktop or a homelab

**Sean's direction, long term and not v1**: Warpcore may go commercial. It should be one package, in Docker for homelabs and launching locally on Mac, Windows and Linux desktops. Root SSH for builds is fine until v1 stable, then revisit.
**Proposed, not yet decided**: per-task microVMs instead of containers, with the same Linux guest image everywhere and only the virtualizer differing (KVM, Apple's Hypervisor framework, Windows Hypervisor Platform). A Warpcore launcher supervises its own parts, so Docker and desktop are two wrappers around one app. Nothing tested yet. w4-04 waits on Sean's go-ahead for a throwaway test on Unraid.

### 2026-11-06 — microVM test on Unraid

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Setup**: QEMU 10.0.0, Alpine guest with kernel 6.12, 2 GB, 4 cpus, in one Docker container: uid 99, all capabilities dropped, no-new-privileges, only `--device /dev/kvm`, gid 100 for access to it. No ports published. Test image, base image and files removed afterwards.
**Results**: Boots to the guest's init in about 0.95 s with `-M q35` and 1.75 s with `-M microvm`, so q35 unless microvm is tuned. One-thread CPU work 7.4 s against 7.3 s in the plain container. 512 MB written and synced 4.6 s against 4.7 s (one container run took 8 s). 20,000 small files 0.7 s against 2.7 s, on ext4 in the guest and btrfs for the container, so that isn't a general speedup. QEMU's `-netdev user,restrict=on` with a `guestfwd` to a proxy needs no capability: public internet, public DNS, Unraid over the LAN, the Docker bridge, QEMU's host and DNS were all refused, with the proxy as a control that opened. tinyproxy allowed the two listed hosts and refused example.com and a LAN address. A fresh clone took 5.6 s for a tiny repo, which is slow and unexplained. `npm install -g @anthropic-ai/claude-code` took 4.3 s through the proxy; `claude --version` gives 2.1.319 in 8 ms. 164 MB in use after that.
**Not tested**: a model call through the gateway, a real build or a long-running task, several VMs at once, Mac, Windows, and running without Docker.
**Found**: allowing `github.com` by name lets a hijacked agent push to any repo there, or send data out. npm is the same. The proxy has to limit git to the task's own repo, or git goes through a service outside the sandbox.

### 2026-11-06 — Second microVM test: real work, hostile guests, a model call

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Mistake**: my script killed the `timeout` wrapper instead of QEMU, so a fork-bomb VM ran for about 2.9 hours at 4 CPUs on Unraid, unbounded, until Sean's status request made me look. Contained by the container's limits; nothing else affected. The manager must therefore own QEMU's real process and enforce the deadline itself.
**The slow clone**: git looking up the hostname for a default identity, waiting about 5 s on DNS the guest doesn't have. 6.1 s without an identity, about 1 s with one or with the hostname in `/etc/hosts`. The guest image sets both.
**Lockdown**: `-sandbox elevateprivileges=deny` and `=children` both break `guestfwd=cmd:`, every connection reset. `-sandbox on,obsolete=deny,resourcecontrol=deny` works. QEMU has to be able to start the helper, so the container's non-root user, no capabilities and no-new-privileges are what stop privilege raising.
**Results**: boot 1.06 to 1.19 s locked down on an overlay disk. Overlay created in 75 ms, 196 KB. In the guest against the plain container through a proxy: TypeScript clone 12.4 s / 12.1 s; npm install in express 16.9 s / 13.2 s; npm test 2.6 s / 2.9 s; cached install 2.7 s / 3.0 s. Disk after that task 225 MB, 361 MB memory in use. Four VMs at once: 7.65 s each on the CPU job, against 7.4 s alone, about 230 MB of memory each at 4 s. Memory bomb: killed in the guest, guest stayed up. Disk fill stopped at the disk's size, 3.9 GB, overlay 3.5 GB. Fork bomb in a 4-cpu guest: neighbour boots 1.2 to 1.5 s beside it, `kill -9` gone in 70 ms. Claude Code 2.1.319 in the guest through the gateway: empty-budget key refused with a 422 in 1.6 s, answer in 2.4 s, a real file edit in 2 s, spend $0.003. It warns that it doesn't know the alias's name and assumes a 200k window, which w4-02 has to handle.
**Refused from the guest**: an off-list host through the proxy (logged), direct by address, direct by name, Unraid itself.
**Not tested**: Mac, Windows, running without Docker, a task lasting hours.
**Cleaned up**: temporary gateway keys deleted, test image, base image and files removed, 7 Warpcore and 29 total containers.

**Design for w4-04**: a manager in `apps/sandbox`, TypeScript, in one non-root container with `/dev/kvm`, on its own Docker network. No general proxy, because allowing a git host by name lets a hijacked agent push anywhere. Instead: the manager clones outside the VM and passes the repo in as a disk with no credentials; npm is a GET-only mirror; model calls go through a route that adds the gateway key outside the VM, so the guest never holds one; changes leave as a diff, for a service outside to apply after approval. Commands run through a guest agent over virtio-serial, so nothing depends on the guest's network.

### 2026-11-06 — W4: sandbox per task

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `d082138`, w4-04: `apps/sandbox`, 41 unit tests, and a self-test that boots real VMs, run in CI's `images` job and on Unraid. All 18 checks pass in both. A new always-on container, `warpcore-sandbox-1`, and `SANDBOX_TOKEN` in the server's `deploy/.env`. The API restarted once to join the new network. 8 Warpcore and 30 total containers.
**Decisions**: VMs instead of the plan's rootless containers. No forward proxy, because it can't see inside TLS: the manager fetches the repo and hands it over as a disk, npm is a GET-only mirror, and the gateway route allows model calls only and adds the key outside the VM, so `SandboxHandle.gateway.apiKey` is a placeholder. Commands run through a guest agent over virtio-serial, as a non-root user, and everything the guest sends is validated. Stopping kills QEMU's own process, which the manager starts directly. Limits: memory, cpus, disk size, a time limit, and at most 4 VMs.
**Checked on Unraid**: boots in about 1.8 s with the fetch included. From the guest: the host's files, off-list addresses, Unraid, the raw disks and the agent's channel are all out of reach, and a push fails. From the manager's container: the database, web and the gateway don't answer.
**Known gaps**: the manager's container can reach the API's port, which still requires Access. It can't reach the gateway until w4-02 connects it, so a real model call hasn't gone through this manager yet (it did in the spike, and a stand-in gateway proves the route). Only npm has a mirror, so a Python or Rust project can't install packages yet. `SANDBOX_GIT_TOKEN` is untested, so private repos are unproven, and that's Warpcore's own repo too. QEMU must be able to start its `socat` helper, so if QEMU is compromised the container's limits are the remaining wall. Mac, Windows and running without Docker are still untested. Tasks lasting hours are untested. x86 only.

### 2026-11-07 — W4: Claude Code adapter

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `d2678eb` and `93d80d0`, w4-02: `apps/api/src/engines/`: the adapter, a client for the sandbox manager, `runTask`, and per-task keys through `provider-admin`, which also got its first new routes since it was written. Claude Code 2.1.319 is pinned in the guest image. The gateway joined `warpcore_sandboxes`. Also fixed in w4-04's code: a command that had gone quiet couldn't be stopped until it next printed, because a generator can't be returned while it waits.
**Real run on Unraid, on Haiku, $0.007**: a task to a proposal in 6.8 s with both changes in the diff, a question ending the stream with a checkpoint, a pause at a step's end, a resume in a new sandbox whose final diff has all the work, a spent key ending the task with "reached its spend cap", a cancel, and a task key issued and revoked. The real key was never in the guest. All 18 checks passed.
**Decisions**: changed files come from git and not from the engine. A checkpoint's task file carries the work so far as a diff, so a resume can use a new sandbox or another engine. A question is a last line of `NEEDS_INPUT: ...`, because print mode can't ask. A task's key sits in the `warpcore` team, so the overall daily cap applies, and expires 30 minutes after its sandbox's limit if it's never revoked. Every model Claude Code might ask for maps to the task's one alias, with `CLAUDE_CODE_MAX_CONTEXT_TOKENS=200000`. It runs with permission prompts off, because the VM is the boundary.
**Not done or not known**: nothing in the app can start a task yet: no tables, routes or pane, which is w4-05 and w4-08. Nothing applies an approved diff yet, which has to be done outside the VM and treat it as untrusted: w4-06. No task has run on a real alias: the check used `general-fallback` to stay off the GPU, so tool use on the local coding model, its real context window, and fallback under a one-alias key are all unknown, and `general-fallback` itself is not an alias a task can be given. Rerunning `issue-keys.sh` deletes every key in the team, so it would stop running tasks. A text file that isn't UTF-8 comes through the diff mangled. Spend isn't saved anywhere until there's a tasks table. Private repos still unproven.

### 2026-11-07 — A task on the `coding` alias, and the desktop unreachable

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `e6648be` and `1595108`. All 18 checks pass on `coding` with keys from `provider-admin`, for $0.03. A task to a proposal took 25 s, where Haiku took 7 s. The hosted `qwen/qwen3-coder` did the work, tool use included, so fallback under a one-alias key works. **The local model and the GPU were never reached, so they're still untested.**
**Desktop**: every call to Ollama through `desktop-proxy` is a 504 on connect. Ollama itself is fine: it listens on the Tailscale address and answers there, on this PC. Most likely cause, not yet proven: the Tailscale adapter is on Windows' Private profile, where `ollama.exe` has inbound Block rules, and its Allow rules cover Public only. Changing firewall settings is Sean's to do. Last success through the proxy was 2026-11-06 06:10 UTC; this PC last booted that day, after that, so a reboot may be what changed it.
**Caps**: they hold, in a way worth knowing. A key over its cap on an alias whose first model is free isn't refused: the gateway only stops falling back to paid models. 17 calls on a $0.000001 key: one answered, $0.0000027, then only 429s and 504s from the local route. So the overshoot is what's in flight when spend catches up, and if the local model is up a task over its cap can carry on for free. The engine sees those errors as temporary, so `runTask` reports the spend cap from the key's spend. Spend is written late, so a revoke right after a call can under-report it.
**Fixed**: a hosted model ignored the question format in the system prompt and a task that needed an answer looked finished, so it's in the task's text too, and bold or code around it is accepted.
**Mistake**: I piped `pnpm check` through grep, so its failure didn't stop `e6648be` going to `main` with a type error in a test. CI caught it and it was never deployed. Gate commits on the check's own exit code.

### 2026-11-07 — Tasks on the GPU

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Firewall**: Sean disabled `ollama.exe`'s Block rules and added an Allow on the Tailscale adapter, and Unraid reached Ollama straight away, which confirms the cause.
**Result**: the local model works for tasks but isn't ready. In the last round, on an RTX 5090, all 31 calls were local, $0, about 1.5 s each, biggest prompt 13,368 tokens, none truncated. Read-then-edit and a small program with tests both changed the repo. All of that was by experiment, calling Claude Code directly with `MAX_THINKING_TOKENS=0`; the deployed adapter still doesn't set it.
**Three problems, in the order they appeared**:
1. Claude Code asks for thinking, and Ollama answers `"qwen3-coder:30b" does not support thinking`. So through the deployed adapter every local call fails and `coding` falls back to hosted. Those failures also count against the local deployment (`allowed_fails: 1`, 60 s cooldown), which can push chats to hosted for a minute during a task. `MAX_THINKING_TOKENS=0` fixes it, but `strongest` should keep thinking.
2. On one prompt the model writes a sentence, then a tool call without its opening `<tool_call>`, every time (4 of 4 runs across rounds). Ollama's parser misses it, Claude Code sees no tool call and stops, and the adapter would report `finished` with nothing done. Not fixed in the adapter yet. It should at least fail plainly when the final text ends in tool markup. Whether a retry or a nudge clears it is unknown. Through Ollama directly and through the gateway with a small prompt, tool calls come back properly.
3. Context. Ollama loads at 32,768 by default, the adapter tells Claude Code 200,000. Telling it 32,768 makes it fail with "Autocompact is thrashing" on about 12,000 tokens of base prompt. Telling it 200,000 works until a long task passes 32,768, when Ollama would truncate. **No long task has been tried.** VRAM, of 32.6 GB with 3.8 GB in use: 32,768 takes 20.3 GB, 65,536 takes 23.4 GB, all on the GPU; 131,072 takes 29.6 GB and spills 0.4 GB to CPU; 200,000 takes 36.2 GB and spills 7 GB. So 65,536 is the most that's clean. `num_ctx` belongs in the generated gateway config (`09-tools/build-gateway-config.py`), and restarting the gateway drops calls for about a minute.
**Wrong turns**: I suspected truncation for the text tool call. The log showed 11,069 tokens and none truncated. My own `pkill` ended one test's SSH session, harmlessly.

### 2026-11-07 — Tasks run on the GPU

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `ce61b67`, `a3417a8`, `15db433`, deployed, workspace `fa8f460`. 9 Warpcore and 31 total containers.
**The fixes**: thinking is dropped on `qwen3-coder`'s own deployment, with `additional_drop_params`, so fallbacks keep it. Its `num_ctx` is 65,536, 23.4 GB and all on the GPU. The adapter tells Claude Code that window and limits its replies to 8192 tokens, because it reserves room for its longest reply: without that it compacted at about 33,600. `apps/ollama-repair` turns a printed tool call into a real one, only when it's complete, ends the reply and names an offered tool.
**What didn't work on printed tool calls**: temperature from 0 to 1 (0 of 5 at every setting on the failing prompt), `tool_choice`, telling it not to write a sentence first, and nudging it, which fixed none: it prints the call again. Fewer tools helped but didn't solve it (4 of 5 with 8). The cause is Ollama's parser needing `<tool_call>` (ollama/ollama#16686, open when checked; the latest release, 0.40.15, doesn't mention it).
**Results, all local and $0**: three rounds of ten varied tasks with objective checks: 27 of 30. All 3 misses are one task, where the model wrote a shell command summing the wrong column and reported 0 TODOs instead of 3, believing it. A long task reading 40 files of about 3,000 tokens each: all 40 code words kept with the reply limit, in 252 s, biggest prompt 49,299, none truncated. A second run was cut off at 5 minutes by my test script's HTTP timeout, at 26 of 40, so it says nothing. Before the limit it stopped at 22 and at 8, saying "now I'll continue" without a tool call. The real adapter through `engine-check`: a task to a proposal in 7.7 s, pause, resume in a new sandbox, cancel, 17 calls, $0.
**Verdict against the bar Sean agreed**: 9 of 10 correct is met. "The rest fail visibly" isn't: the misses are confident wrong answers. Changes still go through a person's review of the diff, so a wrong change is visible there; a wrong answer with no diff isn't. I left `coding` on the local model, since no task can be started from the app yet and that's easy to change.
**Known gaps**: the model sometimes asks its question in prose without `NEEDS_INPUT`, so the task ends `finished` with the question only in its summary (it did on the one try through the real adapter). It can still end its turn saying it'll carry on, without a call. Occasional stalls of 70 to 170 s on small tasks, unexplained; they may be a reply running on to the token limit, not proven, and they passed. `general` wasn't given a larger context or tested for tasks: `coding` is the alias for tasks. VRAM with `coding` loaded is 3 GB higher, chats included. One long run isn't a long-task record: nothing lasting hours or on a real codebase has been tried.
**Fixed in the check**: a $0 key on `coding` now runs for free on the local model, which is right, so set `CHECK_ALIAS_IS_FREE=1` there.

### 2026-11-07 — Questions without the marker

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `248fc32`, CI passed, deployed. 9 Warpcore and 31 total containers, unchanged.
**The fix**: a reply without `NEEDS_INPUT` gets one short second look: the same alias, `--tools ""`, `--max-turns 1`, outside the repo, 90 seconds at most, seeing only the task and the reply. It answers DONE or `NEEDS_INPUT: question`. If it can't tell, the task ends as it would have. A pause skips it. Also strips the stray `<tool_call>` the model can leave at the end of a reply. A text pattern couldn't do this: the misses have no question in them ("I'm waiting for your input"), or a made-up value and "anything else?", and finished replies end in questions too.
**Results on `coding`, real model, `question-check.ts`, 6 tasks that need an answer and 6 that don't**: before: 11 of 18 asked, and 17 of 18 finished. After: 28 of 30 asked, and 27 of 30 finished, all 3 misses being the stall below. With one more sentence for the second look: 28 of 30 and 30 of 30, so that sentence made no measurable difference. Deployed: 6 of 6 and 6 of 6, and `engine-check` all passed. No false alarm in any run with the fix. The 2 misses per 30 are one reply, "I'm waiting for your input about b.txt" after doing part of the work: it ends as a proposal, and says so in its summary.
**Known gaps**: the model's question is sometimes a poor one ("What would you like me to help you with?"), and it can invent context first. Nothing answers a question yet: that's w4-05 onwards. A question it never mentions isn't caught: if it silently makes a value up and says nothing, only the diff shows it.
**New finding, not fixed**: the "file of questions" task, which explores the repo, failed 4 of 14 times on a tiny repo: 3 at the 5-minute limit, and 1 with Claude Code's "Autocompact is thrashing" after 35 s. Those fail visibly, and aren't from the second look (one was before it existed). This is probably the same thing as the earlier 70 to 170 s stalls. Cause unknown.

### 2026-11-07 — Why tasks stalled and looped

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `1fd75ee`, CI passed, deployed. 9 Warpcore and 31 total containers, unchanged.
**How it was found**: `task-check.ts` runs 15 tasks like Sean's own work, in `snds/unicron` pinned at `1eac041`: token counts and aliases, adding and fixing tokens, a colour audit, a Button variant, a rename across code and docs, scripts from scratch, a seeded bug, and writing docs from reading the repo. Each has a check that runs in the VM and works its facts out for itself, never trusting the model's word, and each check is proven to fail on the untouched repo and pass on a known-good solution, one that commits its own work too. The raw Claude Code stream is recorded with times, so a stall shows what was running.
**The cause**: Claude Code offers its own harness tools, and the local model misused them. 327 `ReportFindings` calls in 45 tasks, up to 168 in one; `Skill` (code review) and `Agent`; and `ScheduleWakeup` with 20 to 30 minutes, which kept `claude -p` open after its final result until the sandbox deadline. That was both recorded long silences. Ollama and the proxy were idle throughout. The earlier 2-minute gaps fit this too, but weren't recorded.
**The fix**: `--tools "Bash,Read,Edit,Write,Glob,Grep"` and `--disable-slash-commands` (the init event confirms the six tools); `CLAUDE_CODE_DISABLE_AUTO_MEMORY`, `_BACKGROUND_TASKS` and `_CRON`, since it wrote MEMORY.md into the repo; a run still going 10 s after its result is stopped and the result stands; and a run that makes the same call 8 times, or keeps running commands that only print a message, is stopped, with its work sent to review saying so, or failing if there's none. Healthy runs repeated a call at most 3 times. No `ollama-repair` repairs happened in these runs, and nothing forces a tool call.
**Results, 45 tasks each, on `coding`**: before: 22 valid, 47 minutes, 4 deadlines. Tools limited: 32, 25 minutes. With the loop guard: 34. Final: 36 valid, 20 minutes, no deadlines or stalls; the guard stepped in 3 times, all on correct work. Deployed: 12 of 15, and `engine-check` and the question check all passed.
**What's left is the model**: of the final 9 misses, a rename that misses one spot in button.tsx every time (3), extra files such as a README or scratch tests (3), wrong token counts said with confidence (2), and a script printing zeros (1). All but the counts show in the diff.
**Found, not fixed**: `pnpm install` fails in the VM with a TLS error (pnpm going past the npm mirror), so a task can't run a pnpm repo's tests; the `real-tests` case is left out of the scored set until that's fixed. `npm install` in Unicron takes about 95 s.

### 2026-11-07 — pnpm in task VMs

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `b1cbc1c`, `191690b`, `bc2abb2`, `d821e41`, CI passed, deployed. 9 Warpcore and 31 total containers.
**Causes**: package metadata names tarballs by the registry's own address; npm swaps it for its configured registry, pnpm doesn't, so every pnpm download (and pnpm switching to a repo's version) went to registry.npmjs.org, which the VM can't reach. Then pnpm put its store at the root of the repo's disk, which is the repo, so the diff was "too large to review".
**Fixes**: the npm route rewrites tarball links in JSON answers to point back at itself (same GET-only route, nothing new leaves); pnpm 10.28.0 is in the guest; its store is set in its own config in the task's home (an npm env setting made npm warn on every command). The self-test checks pnpm installs in the repo, leaves nothing but the manifest, lockfile and ignore file, and npm prints no warnings.
**Results**: every task check proven, now including `real-tests`: pnpm install then Unicron's real UI tests in the VM. On the model, 2 of 3; the miss used npm, couldn't install, and said the test "will pass if run in a properly configured environment".
**Not fixed, on purpose**: a dependency from GitHub (Unicron's `@snds/dsa`) can't be fetched; `real-tests` drops it in setup. Sean's direction (2026-11-07): users configure their own download sources, any host, secure by default, risks shown; no per-host special cases.
**Also**: `list-data.e2e.ts` failed on `bc2abb2` because the test used the real clock and the run crossed midnight UTC; its clock is pinned to midday now. `AGENTS.md` has Sean's always-on UX rules (fewest words, visuals over text, detail in logs, how-to in help docs).

### 2026-11-08 — Download sources, and four reviews

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `f2203a3`, `0d8e0f5`, `83dc1ce`, `78e7814` deployed; task-check commit after. Design approved by Sean: https://claude.ai/artifact/5VQ4P6tQAxquMLS8TyQFmy (the gate reads every request; sources per project plus defaults; no uploads).
**Built**: `apps/sandbox/src/gate.ts` and `certs.ts` (node-forge 1.3.1; the bundle needs a real require for it); the guest gets its certificate and proxy settings through a new `setup` message to the agent; `/api/sources` with keys sealed by AES-256-GCM, bound to owner and row, never sent back; Settings > Download sources with risk bars. git's push handshake is refused too.
**Proven**: the self-test in CI and on the server (listed archive and git fetch through the gate; other paths, hosts, bypass and push refused; no key in the VM). `task-check` case `github-dependency`: all of Unicron, @snds/dsa from GitHub included, then its UI tests: proven, and 3 of 3 on the model.
**Not yet**: nothing starts a task from the app, so sources reach a task only through `runTask`'s `sources` option until w4-05. Project tags are free text (the omnigraph review proposes project IDs).
**Reviews, for Sean** (artifacts): Mercury UI/UX https://claude.ai/artifact/BJuz5BGxWfKr35b8tYqkBp (a flows pass is under way); second-brain structure from omnigraph https://claude.ai/artifact/3zWFR45t6kimvv44arFG6w (Sean's comments applied: multi-agent support is a goal; Cedar for the wall rules, wall_guard stays the part that senses and acts); opensourceprojects.dev https://claude.ai/artifact/8uSesGkUP2umzYkKsWafcQ (adopt: OSV malware check); overmind https://claude.ai/artifact/RcUER9xczaKfdN2SmhcTuV (don't install; five ideas).
**Also**: `AGENTS.md` has Sean's always-on UX rules. `list-data.e2e.ts` failed once because it used the real clock across midnight UTC; its clock is pinned to midday now.
