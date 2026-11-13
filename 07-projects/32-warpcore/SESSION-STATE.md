# SESSION-STATE — Warpcore

_Last updated: 2026-11-06 — W4 started: engine contract in; sandbox design next_

---

## Current state (rewritten atomically — no stale fields)

### 🤝 Live handoff (the baton)

- **TL;DR (for future agent)**: Warpcore is Synapse's web surface (chat, live docs, artifacts, agent tasks) across Mac, Windows, iPhone, and iPad, routed through a LiteLLM gateway on Unraid and built on Unicron. Planned 2026-11-03; the W0 skeleton was built and deployed on Unraid behind Cloudflare Access the same day, at https://warpcore.snds-server.com.
- **Current focus**: W2 ([SEA-44](https://linear.app/snds/issue/SEA-44)): canvas and live docs, inside the conversation panel (D7 in the UI review).
- **Working set**: [README.md](README.md), [checklist.md](checklist.md), tracker (https://claude.ai/artifact/8VqJkK2kqY6xQkntkwF4tJ; live status in its database, items keyed by ID), engineering and design plan (https://claude.ai/artifact/EUazbYMSiEq6GbQdEanowR), the project plan (https://claude.ai/artifact/VGE9EkpEN8a6i3mAzBnqWg), Linear project [Warpcore](https://linear.app/snds/project/warpcore-f3aa2a96b03a).
- **Last action**: user-configured download sources, built and deployed at `78e7814`: a gate per VM, sources and keys in the API, and Settings > Download sources. By Claude Opus 5.5 · Claude Code · Enterprise PC.
- **Next action**: w4-05 and w4-08. Then, from today's reviews: the OSV malware check on the npm route, and omnigraph Phase 0 (one status list per type). **Never run browser tests on this PC**: CI only, and wait for it before deploying.
- **Open decisions**: None blocking. A proposal waits for this session and Sean: a chat compactor, a task outcome rule and a status block, with Q1–Q4 ([compactor-proposal_2026-11-12](notes/compactor-proposal_2026-11-12.md), written 2026-11-12 by Claude Fable 5.2 / Claude Code / Personal MBP, from the baton, not the code). Whether to add `moe-120b` is now only about answer quality.- **Blocked on**: Yjs 14 stable, for w2-05, w3-01, w3-02, w3-04, w5-03 and the doc half of w7-02.
- **Known gaps**: Sean confirmed all devices reach the site through the tunnel (2026-11-03). Gates in the engineering plan but not in w0-06 aren't built yet: ESLint, the APCA contrast gate, and end-to-end flows. The DSA ratchet fails when correct-use violations grow, not on a new snowflake or falling adoption as the plan words it. ResizablePanes has only emulated touch behind it; a drag on Sean's real iPad and a real screen reader are still unchecked. `/api/sessions` hasn't had an authenticated request on the server, since nothing in the app calls it yet. `routing` is free text until the gateway's states are known. There are no database backups until w7-01, so settle that before real conversations matter.
- **In-flight / do-not-touch**: nothing.
- **Agent thread**: Claude Opus 5.5 / Claude Code cloud (2026-11-03): hardware advice, infrastructure plan, Warpcore plan, Linear issues, scaffold. Claude Opus 5.5 / Claude Code on Enterprise PC (2026-11-03): Unraid deploy.

### Environment
- **Context profile**: `personal-solo`
- **Machine**: Enterprise PC (Windows)
- **Project root**: `07-projects/32-warpcore/` (vault baton); code lives in the `snds/warpcore` repo (checkout under the platform's Projects folder)
- **Server**: `root@10.42.1.162`; code at `/mnt/user/appdata/warpcore/src`, secrets in its `deploy/.env` (mode 600, never committed), read-only deploy key in `/mnt/user/appdata/warpcore/ssh/`. Update with `git pull` there, then `docker compose -f deploy/compose.yaml up -d --build`.
- **Sandboxes**: `warpcore-sandbox-1` holds the per-task VMs, with `/dev/kvm` and nothing published, on the `warpcore_sandboxes` network with only the API. Self-test: `docker compose -f deploy/compose.yaml run --rm --no-deps -T sandbox node dist/selftest.js`. The gateway joins that network from its own stack, so bring Warpcore's stack up first. A real task by hand: `apps/api/src/engines/engine-check.ts`, whether tasks ask when they should: `question-check.ts`, and 15 real tasks in Unicron with checks of their own: `task-check.ts` (`CHECK_PROVE=1` proves the checks without a model); wait for the gateway first, since LiteLLM takes about a minute to start.
- **Download sources**: a VM whose task has sources gets a gate at 10.0.2.102:3128, outside the VM, with a certificate made for that VM. Only listed hosts and paths, reads only (and git fetch), with keys added there. Keys are sealed in Postgres with `SOURCES_KEY` (server `deploy/.env`, never printed); changing it loses them. Without sources, there's no gate.
- **Local model path**: gateway → `ollama-repair` (`apps/ollama-repair`, delete once ollama/ollama#16686 is fixed) → `desktop-proxy` → Ollama on the desktop's Tailscale address. On the desktop, the firewall has an Allow for `ollama.exe` on the Tailscale adapter, and the two Block rules are disabled.
- **Network**: the app isn't published on the LAN. The tunnel route is `http://172.17.0.1:8090`, which relies on `cloudflared` staying on Docker's default bridge network. The gateway publishes no port; `warpcore_default` connects it to the API as `gateway:4000`.
- **SSH from Enterprise PC**: `~/.ssh/warpcore_unraid`, authorized in the Unraid GUI; remove it there to revoke.

### VCS state
- **Repo**: `snds/warpcore` (private) · `main` is past `78e7814` only by task-check · the server runs `78e7814`

---

## Session history (append-only)

_Older entries are in [history/README.md](history/README.md), the long-term tier, by month; the app's Projects timeline joins them with this file._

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

### 2026-11-08 — Download sources, and four reviews

**Agent**: Claude Opus 5.5 / Claude Code / Enterprise PC
**Accomplishments**: `f2203a3`, `0d8e0f5`, `83dc1ce`, `78e7814` deployed; task-check commit after. Design approved by Sean: https://claude.ai/artifact/5VQ4P6tQAxquMLS8TyQFmy (the gate reads every request; sources per project plus defaults; no uploads).
**Built**: `apps/sandbox/src/gate.ts` and `certs.ts` (node-forge 1.3.1; the bundle needs a real require for it); the guest gets its certificate and proxy settings through a new `setup` message to the agent; `/api/sources` with keys sealed by AES-256-GCM, bound to owner and row, never sent back; Settings > Download sources with risk bars. git's push handshake is refused too.
**Proven**: the self-test in CI and on the server (listed archive and git fetch through the gate; other paths, hosts, bypass and push refused; no key in the VM). `task-check` case `github-dependency`: all of Unicron, @snds/dsa from GitHub included, then its UI tests: proven, and 3 of 3 on the model.
**Not yet**: nothing starts a task from the app, so sources reach a task only through `runTask`'s `sources` option until w4-05. Project tags are free text (the omnigraph review proposes project IDs).
**Reviews, for Sean** (artifacts): Mercury UI/UX https://claude.ai/artifact/BJuz5BGxWfKr35b8tYqkBp (a flows pass is under way); second-brain structure from omnigraph https://claude.ai/artifact/3zWFR45t6kimvv44arFG6w (Sean's comments applied: multi-agent support is a goal; Cedar for the wall rules, wall_guard stays the part that senses and acts); opensourceprojects.dev https://claude.ai/artifact/8uSesGkUP2umzYkKsWafcQ (adopt: OSV malware check); overmind https://claude.ai/artifact/RcUER9xczaKfdN2SmhcTuV (don't install; five ideas).
**Also**: `AGENTS.md` has Sean's always-on UX rules. `list-data.e2e.ts` failed once because it used the real clock across midnight UTC; its clock is pinned to midday now.
