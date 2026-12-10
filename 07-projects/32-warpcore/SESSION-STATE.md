# SESSION-STATE — Warpcore

_Last updated: 2026-11-08 — W4–W7 lanes landed; remote context live; one-click updates under way_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: Warpcore is Synapse's web surface (chat, live docs, artifacts, agent tasks) across Mac, Windows, iPhone, and iPad, routed through a LiteLLM gateway on Unraid and built on Unicron. Planned 2026-11-03; the W0 skeleton was built and deployed on Unraid behind Cloudflare Access the same day, at https://warpcore.snds-server.com.
- **Current focus**: autonomous lanes, coordinated by one session and tracked in the tracker's database. Now: one-click updates (D12, Warpcore side), Unicron 0.23 gaps upstream, and Synapse fixes (Windows sy-access tests, remote context saying why it's off, settings writers that can wipe the file).
- **Working set**: [README.md](README.md), [checklist.md](checklist.md), tracker (https://claude.ai/artifact/8VqJkK2kqY6xQkntkwF4tJ; live status in its database, items keyed by ID), engineering and design plan (https://claude.ai/artifact/EUazbYMSiEq6GbQdEanowR), the project plan (https://claude.ai/artifact/VGE9EkpEN8a6i3mAzBnqWg), Linear project [Warpcore](https://linear.app/snds/project/warpcore-f3aa2a96b03a).
- **Last action**: 2026-11-24. The project-first redesign ([PR 30](https://github.com/snds/warpcore/pull/30)) was merged by Sean, with its `check` and `backup` CI checks failing; coding starts with Warpcore, in a new thread. Earlier, 2026-11-22. Merged with Sean's OK: #14–#25 (all of T1; T2.1, T2.2, T2.8; the lite brain T2.3's files; CP-f; summaries and titles ask for no thinking, `reasoning_effort: "none"`, checked on a local LiteLLM 1.110.2, not yet on the live server). Built as a stack, each to merge once green (Sean: "continue until all 3 are done"): [#26](https://github.com/snds/warpcore/pull/26) T2.3 notes on the server with `/api/brain` routes and a `brain` volume in backups; [#27](https://github.com/snds/warpcore/pull/27) T2.7 the notes page `/notes`; the T2.6 PR, replies cite notes with chips (migration 0022). First-load JS budget raised 361.5 → 363.5 KB, reasons in the commits. By Claude Opus 5.5 · Claude Code · Personal MBP.
- **Open decisions**: none from the TRD. T2.5 was decided 2026-11-22 as [D20](https://github.com/snds/warpcore/blob/main/DECISIONS.md#d20): your own brain is a small web service answering the eight brain calls, one setting per server (a person signs in and their workspace is there; a shared computer gives each person their own account and Warpcore). Built in [#29](https://github.com/snds/warpcore/pull/29) (Claude Opus / Claude Code project thread / cloud). Projects as the root and the lite workspace's naming are decided (D17, D18). Otherwise none blocking. Approved by Sean 2026-11-12, not built: the chat compactor, task outcome rule and status block ([D13](README.md#decisions), [proposal](notes/compactor-proposal_2026-11-12.md)); check it against the engine code first. Whether to add `moe-120b` is now only about answer quality.
- **Blocked on**: Yjs 14 stable, for w2-05, w3-01, w3-02, w3-04, w5-03 and the doc half of w7-02.
- **Known gaps**: Sean confirmed all devices reach the site through the tunnel (2026-11-03). Gates in the engineering plan but not in w0-06 aren't built yet: ESLint, the APCA contrast gate, and end-to-end flows. The DSA ratchet fails when correct-use violations grow, not on a new snowflake or falling adoption as the plan words it. ResizablePanes has only emulated touch behind it; a drag on Sean's real iPad and a real screen reader are still unchecked. `/api/sessions` hasn't had an authenticated request on the server, since nothing in the app calls it yet. `routing` is free text until the gateway's states are known. There are no database backups until w7-01, so settle that before real conversations matter.
- **In-flight / do-not-touch**: none from the 2026-11-08 lanes (closed 2026-11-24). D12's Update button (3baf446) and free/BYO providers (inf-14) are deployed; the button stays off until the helper is set up (w7-05).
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

_Older entries are in [history/README.md](history/README.md), the long-term tier, by month; the app's Projects timeline joins them with this file._

### 2026-11-22 — Visual reset, steps 1 to 4 (waiting on Sean's OK)

**Agent**: Claude Opus 5.5 / Claude Code / Voyager-2
**Done**: measured Claude Desktop, Codex (ChatGPT app), Cursor and Obsidian from the theme files in their app bundles (screen access was declined; Linear and Ollama load their look at runtime, Bionic not installed). Wrote the findings into the repo's `docs/research/2026-11-22-visual-review/README.md` and a new `design-system-proposal.md` (four neutral layers, alpha hairlines, Geist only, radii 4/6/8/12/16, five status marks, Unicron 1.2 asks). Redid the design canvas (https://claude.ai/artifact/1WceFzYJgeibDy5mUxVvzd): review summary, foundations, project page dark with panel, light with panel closed, Home, phone sheet. Replied in canvas thread e98134be. Deleted the test screenshot.
**Committed**: all of it, on branch `claude/warpcore-project-page` (PR snds/warpcore#30). Nothing in app code changed.
**Rulings later the same evening (canvas comments)**: threads go in the content area, like Claude Projects (option A): the sidebar lists projects only, a project page lists its threads beside the open one, and a task's helpers nest inside its thread. Notes become the project panel's Knowledge tab. Board project chips: pinned plus most active, the rest in a searchable menu. Linear stays a mirror (Connections page, issue chips), not a Linear UI. Proposed, not yet ruled: one set of permission modes (Plan only, Ask each step, Auto, Hands-off) across agents, strictest of project, setup, agent and model wins; phone uses a floating tab bar with search as the trailing button.
**Step 5 rulings (2026-11-22, late)**: design system first; code waits until every app's redesign is reviewed. The live Unicron library is Figma `nmLJwY8cugquuZqs8xyZr9` (Unicron — Theme Studies v0.2), not the older explorations file. Unicron 2.0 foundations are done there (ledger in the Warpcore repo, docs/research/2026-11-22-visual-review/figma-ledger.json); Sean publishes it. The coordinator was asked for design-only redesign threads for Lockdown, Synapse, Vale and Fontface. Plan items T1.9–T1.17 and TP are in the plan (PR snds/warpcore#30) and the tracker.
**Next**: on Sean's OK, step 5: add T1.9+ to IMPLEMENTATION_PLAN.md and the tracker, Unicron 1.2 first, then Warpcore's theme, then screens, QA'd on this Mac.
**Close-out (2026-11-24)**: the canvas followed every shared Unicron ruling the coordinator relayed and ended at version 55 (control heights 28/44, the "Needs you" merge-decision ask on Notices). The canvas generators and the Figma ledger are in the repo under docs/research/2026-11-22-visual-review/ (commit b793bf7). Sean approved all five redesigns and merged PR 30 himself on 2026-11-24, while its `check` and `backup` CI checks were failing; `check` is likely the 3 `sy-service` test timeouts in apps/api. Coding starts with Warpcore, then Synapse, in a new thread.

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

### 2026-11-08 — Download sources, and four reviews

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `f2203a3`, `0d8e0f5`, `83dc1ce`, `78e7814` deployed; task-check commit after. Design approved by Sean: https://claude.ai/artifact/5VQ4P6tQAxquMLS8TyQFmy (the gate reads every request; sources per project plus defaults; no uploads).
**Built**: `apps/sandbox/src/gate.ts` and `certs.ts` (node-forge 1.3.1; the bundle needs a real require for it); the guest gets its certificate and proxy settings through a new `setup` message to the agent; `/api/sources` with keys sealed by AES-256-GCM, bound to owner and row, never sent back; Settings > Download sources with risk bars. git's push handshake is refused too.
**Proven**: the self-test in CI and on the server (listed archive and git fetch through the gate; other paths, hosts, bypass and push refused; no key in the VM). `task-check` case `github-dependency`: all of Unicron, @snds/dsa from GitHub included, then its UI tests: proven, and 3 of 3 on the model.
**Not yet**: nothing starts a task from the app, so sources reach a task only through `runTask`'s `sources` option until w4-05. Project tags are free text (the omnigraph review proposes project IDs).
**Reviews, for Sean** (artifacts): Mercury UI/UX https://claude.ai/artifact/BJuz5BGxWfKr35b8tYqkBp (a flows pass is under way); second-brain structure from omnigraph https://claude.ai/artifact/3zWFR45t6kimvv44arFG6w (Sean's comments applied: multi-agent support is a goal; Cedar for the wall rules, wall_guard stays the part that senses and acts); opensourceprojects.dev https://claude.ai/artifact/8uSesGkUP2umzYkKsWafcQ (adopt: OSV malware check); overmind https://claude.ai/artifact/RcUER9xczaKfdN2SmhcTuV (don't install; five ideas).
**Also**: `AGENTS.md` has Sean's always-on UX rules. `list-data.e2e.ts` failed once because it used the real clock across midnight UTC; its clock is pinned to midday now.

### 2026-11-20 to 2026-11-24 — Service apps: Warpcore's warpcore-server, and X15e re-scoped

**Agent**: Claude Opus 5.5 · Claude Code · Enterprise PC
**Rule (Sean, 2026-11-20)**: anything self-hosted ships one service app of its own, which runs the product's helper tooling and updates only that product; every updater downloads ahead of time, and the person picks automatic or by hand in the product's own Settings.
**Merged**:
- snds/app-updates#8: the design, `docs/self-hosting-service-apps.md`. Sean approved all five decisions.
- snds/app-updates#9: `server-engine`, the shared engine and `service-app` shell, ported from Synapse's relay with #233's registry sign-in. Added: the download ahead of time, the policy (manual, a window, or nothing lost), a signed by-hand flag, Warpcore's steps (wait for VM tasks, backup before, sandbox self-test after, rolling back on failure), tools, first-install setup, and a token kept in a file. 47 tests.
- snds/warpcore#8:
  - The `warpcore-server` image.
  - `deploy/compose.yaml` is now the service app plus its socket proxy. The proxy (tecnativa v0.5.0 by digest) allows only containers, images and networks; checked on the server, volumes, info, build, secrets and exec start are refused (403).
  - The old stack is `deploy/warpcore.yaml`, with labels and no `backup` container.
  - Unraid templates.
  - Settings → Updates through the service app: downloaded, Restart to update, Roll back, and the install choice.
  - CI publishes and signs five images.
  - The host-helper install is archived.
  - The total JS budget went from 2321.5 to 2323, with the reason in the commit.
- snds/synapse#240: the relay no longer updates Warpcore. `SY_RELAY_SERVICE_APPS` shows service apps read-only. The Home server view links to the product's Settings. The STAGE-L X15e wording is re-scoped.
**Found**: the channel couldn't sign until Sean added `WARPCORE_SERVER_KEY_PASSWORD`; it published `0.1.0-main.20261124134024` after that. My first note on synapse#233 was wrong (it was already merged) and is corrected.
**Open, X15e Part 3 not started** (nothing installed on the server; temporary build files there removed):
1. Sean sets the `ghcr.io/snds/warpcore-server` package to Public (agreed; not checked, because the local gh token has no read:packages).
2. The move-over in Warpcore `deploy/updates.md` "Moving a server over": backup first and note its name; write `server/pgpass` and the token; label via `warpcore.yaml`; `docker network create warpcore-docker`.
3. Sean installs both Unraid templates and types the registry token.
4. X15e steps 3–8: OLD to NEW ahead of time, manual, rollback, automatic, bad releases (a: busybox web, b: throwaway key), digest-only `docker events`.
5. Step 9: `snds-status` network plus the relay's `SY_RELAY_SERVICE_APPS`, and the Home server view on the Mac.
6. Record X15e as passed in snds/synapse.
**Not yet run anywhere real**: `deploy/server/setup.sh` (first install); the service app updating itself (designed, not built).
