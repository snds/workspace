---
title: Warpcore checklist
type: checklist
project: 32-warpcore
---

> **This checklist is now a view (T0.4, 2026-11-21).** The source of truth is the repo's
> [IMPLEMENTATION_PLAN.md](https://github.com/snds/warpcore/blob/main/IMPLEMENTATION_PLAN.md); its
> W, INF and MON items keep these ids and anchors. New work (stage T0–T7) is only there. If the two
> disagree, the plan wins.

# Warpcore checklist

_Live status lives in the [tracker](https://claude.ai/artifact/8VqJkK2kqY6xQkntkwF4tJ) (its shared database). This file is the durable list of items and their IDs, with a status snapshot an agent refreshes at session end. Link an item as `https://claude.ai/artifact/8VqJkK2kqY6xQkntkwF4tJ#<id>`._

_Snapshot: 2026-11-05 22:10 PST — 29 of 66 done; W0 and W1 complete; inf-01 to inf-05, inf-07, w1-01 to w1-08 done._

## Decisions

- [x] <a id="dec-01"></a>`dec-01` **Approve the monitor's standing-rule exception** — Scoped to storing work transcripts for approved projects, after removing customer data. Needed before M4. (SEA-41)
- [x] <a id="dec-02"></a>`dec-02` **Daily frontier spend cap: a setting with a default** — Decided: an adjustable setting, $0 to $50 a day, default $10 a day. Per task: $0 to $10, default $2. Warn at 80%, pause migrated jobs at 100%. $0 means migrated jobs never use frontier models.
- [x] <a id="dec-03"></a>`dec-03` **Default job policy: auto by urgency** — Decided: auto is the default. Urgent-priority jobs migrate to their fallback during gaming; everything below Urgent pauses and resumes locally. Spend caps from dec-02 still apply.
- [x] <a id="dec-04"></a>`dec-04` **API in TypeScript, Synapse over its service** — Decided: TypeScript (Hono on Node) for the API, calling Synapse through sy-service. Matches the sibling apps' TypeScript UIs; Synapse keeps its Rust core and own release schedule.
- [x] <a id="dec-05"></a>`dec-05` **Engine order: Claude Code, then Codex** — Decided: Claude Code first, Codex second, OpenHands after. (SEA-46)
- [x] <a id="dec-06"></a>`dec-06` **Sync server: Hocuspocus** — Decided: Hocuspocus (MIT), self-hosted, with Postgres persistence. It's the Yjs server BlockNote's sync is built for. (SEA-44)
- [x] <a id="dec-07"></a>`dec-07` **Phone offline scope: read-only** — Decided: recent sessions and docs open offline, read-only. The server stays the source of truth. (SEA-49)
- [x] <a id="dec-08"></a>`dec-08` **Hosted fallback: a provider setting** — Decided: a settings control to connect any cloud account for open models (bring your own key). Optional. With none connected, heavy work while gaming goes to Claude; the CPU lane (inf-11) handles the rest. Work sessions always go to Claude.
- [x] <a id="dec-09"></a>`dec-09` **Editor: BlockNote core** — Decided: BlockNote's open-source core (MPL-2.0). No XL, GPL or paid packages. (SEA-44)

## Infrastructure

- [x] <a id="inf-01"></a>`inf-01` **Tailscale on Unraid, desktop, Mac, iPhone, iPad** — Done: all online, key expiry off, and Sean checked the phone on cellular reaches Unraid by name.
- [x] <a id="inf-02"></a>`inf-02` **Local model server on the desktop** — Done: Ollama on the Tailscale address only, `qwen3.6:35b` (also vision) and `qwen3-coder:30b`, started at login by `deploy/desktop/start-ollama.ps1`. A reboot hasn't been tried.
- [x] <a id="inf-03"></a>`inf-03` **Idle unload verified** — Done: 10 minutes after the last request the runner had exited and `/api/ps` was empty. Checked with Factorio running, so by process, not total memory.
- [x] <a id="inf-04"></a>`inf-04` **LiteLLM and Postgres on Unraid** — Done in `785dce3`: v1.106.6, signature verified, pinned by digest, no published port.
- [x] <a id="inf-05"></a>`inf-05` **Model tiers and task aliases from workspace JSON** — Done: `model-gateway.json` and `09-tools/build-gateway-config.py`, which refuses an alias with no fallback or cap.
- [ ] <a id="inf-06"></a>`inf-06` **Spend caps per key and per alias** — Daily cap setting $0–$50 (default $10); per-task $0–$10 (default $2); warn at 80%, pause at 100%. See dec-02. Live: per-alias and overall daily caps (`82cab5f`), chat warning at 80% (`d120c44`). Open: the cap setting, and the per-task cap, which is for agent jobs (W4).
- [x] <a id="inf-07"></a>`inf-07` **Fallback test** — Done: with the desktop server stopped, `code-deep` answered from Claude Sonnet in 3.8 s, one fallback, no retries. Desktop powered off hasn't been tried.
- [ ] <a id="inf-08"></a>`inf-08` **Claude Code and Codex gateway and direct profiles** — Switching takes one command.
- [ ] <a id="inf-09"></a>`inf-09` **Game watcher and Home Assistant sensor** — Detects games from any launcher: launcher libraries (Steam, Epic, GOG, EA, Ubisoft, Battle.net, Xbox), plus any new full-screen process with heavy GPU use, plus your manual list. A game switches to gaming mode within 45 seconds; manual toggle on the phone.
- [ ] <a id="inf-10"></a>`inf-10` **Synapse runner: checkpoints and policies** — Pause, migrate, auto; resume on game exit.
- [ ] <a id="inf-11"></a>`inf-11` **Gaming mode: keep working while you play** — CPU lane: a small MoE coder on Threadripper cores the game doesn't use, nothing on the GPU. Optional small GPU lane per game, with a memory cap and small batches. Measure frame times with and without each lane.
- [ ] <a id="inf-12"></a>`inf-12` **Per-game profiles with recommended lanes** — Games come from every launcher the watcher reads. First guess from listed requirements where a store publishes them (Steam does; most launchers don't). Then measure each game's real graphics memory and GPU load while you play (NVIDIA's NVML), which works the same for every launcher. After a few sessions, recommend the small GPU lane only where there's room. You can override any game.

## W0 · Foundations

- [x] <a id="w0-01"></a>`w0-01` **Create snds/warpcore with the pnpm workspace layout** — Done in snds/warpcore `733570f`: apps/web, apps/api, packages/contracts. Other packages join with their milestone. (SEA-42)
- [x] <a id="w0-02"></a>`w0-02` **Consume Unicron from release tarballs** — Done: @unicron/ui 0.16.0 and @unicron/tokens 0.10.0 from release tarballs, with the tokens override. (SEA-42)
- [x] <a id="w0-03"></a>`w0-03` **App shell with four breakpoint layouts** — Done: four layouts plus light/dark. CSS grid for now; ResizablePanes swaps in once it is in Unicron. (SEA-42)
- [x] <a id="w0-04"></a>`w0-04` **Cloudflare Access on every hostname** — Done: Access live on warpcore.snds-server.com; API returns 401 with no token or a forged one; not reachable on the LAN (`1fc2689`); Sean's phone sign-in shows his email. (SEA-42)
- [x] <a id="w0-05"></a>`w0-05` **Deploy the stack on Unraid** — Done: web, api, and postgres running at `1fc2689` with `restart: always`; only web published, on loopback and Docker's bridge. Came back on its own after a real reboot. (SEA-42)
- [x] <a id="w0-06"></a>`w0-06` **CI gates** — Done in `b18dcf9`: typecheck, token lint, Vitest, build, DSA ratchet, axe at four viewports in light and dark, and both images. Each new gate was checked against planted violations. (SEA-42)

## W1 · Conversation

- [x] <a id="w1-01"></a>`w1-01` **Sessions and messages in Postgres** — Done in `9f7a42e`: Drizzle migrations; alias, model, routing state, cost per message, scoped to the Access-verified owner. (SEA-43)
- [x] <a id="w1-02"></a>`w1-02` **Resumable streaming** — Done in `d120c44`: SSE events with IDs through the gateway, tested through Cloudflare from a browser, including a dropped connection. A real phone comes with w1-06. (SEA-43)
- [x] <a id="w1-03"></a>`w1-03` **Chat components** — Done in `7ec0dbb`: MessageBubble, StreamingText, AliasPicker with model provenance, in the conversation slot. (SEA-43)
- [x] <a id="w1-04"></a>`w1-04` **Promote Popover, Select, and ResizablePanes to Unicron** — Done: snds/unicron#65 and #66, released in `@unicron/ui` 0.17.0. Warpcore's slots use ResizablePanes (`df7a8f8`). (SEA-43)
- [x] <a id="w1-05"></a>`w1-05` **Installable web app on iPhone and iPad** — Done in `9b66ea0`, on Unicron 0.19.0: Sean checked it on an iPhone from the home screen and in Vivaldi, in portrait and landscape. iPad not tried yet; it comes with w1-06. (SEA-43)
- [x] <a id="w1-06"></a>`w1-06` **Exit check** — Done on `f723207`: a conversation started on the desktop appeared on Sean's iPhone on coming back to the app, with no force close. Open WebUI was never installed (inf-04), so nothing to retire. The iPad hasn't been tried. (SEA-43)
- [x] <a id="w1-07"></a>`w1-07` **Reload-safe state** — Done in `0c7a864`: conversations have addresses (`/c/<id>`, `/new`), drafts are saved per conversation on the device, and a new deploy shows a banner. An expired sign-in now offers Sign in. Docs and tasks get addresses when they arrive (W2, W4). Not yet tried on a real device. (SEA-43)
- [x] <a id="w1-08"></a>`w1-08` **Model providers setting** — Done in `2cd7a06`: connect or remove OpenRouter or DeepInfra in settings; keys are checked, then kept only in the gateway; shows which aliases each backs. With a real OpenRouter key and the desktop off, replies came from OpenRouter at the registered prices. DeepInfra has only refused a made-up key. (SEA-43)

## W2 · Canvas and live docs

- [x] <a id="w2-01"></a>`w2-01` **Sync server with Postgres persistence** — Auth hook checks the Access identity. (SEA-44)
- [x] <a id="w2-02"></a>`w2-02` **BlockNote shadcn flavor on Unicron** — Spike: menus and toolbars render with Unicron components. (SEA-44)
- [x] <a id="w2-03"></a>`w2-03` **Tables, checklists, and Mermaid diagrams** (SEA-44)
- [ ] <a id="w2-04"></a>`w2-04` **CommentThread** — Built as a Unicron candidate. (SEA-44)
- [ ] <a id="w2-05"></a>`w2-05` **Suggestion-layer prototype on real docs** — **Paused until Yjs 14 is stable.** — De-risks W3. (SEA-44)
- [x] <a id="w2-07"></a>`w2-07` **A canvas belongs to a conversation** — D7: required on its table, opens in the conversation panel, and deleting a conversation says how many items go with it. (SEA-44)
- [x] <a id="w2-08"></a>`w2-08` **Notes on a conversation** — D7: models read one only if it's attached. (SEA-44)
- [x] <a id="w2-09"></a>`w2-09` **Library place** — D7: a searchable view across conversations that owns nothing. (SEA-44)
- [x] <a id="w2-06"></a>`w2-06` **Exit check** — Two devices edit one doc live without conflicts. (SEA-44)

## W3 · Agents in docs

- [ ] <a id="w3-01"></a>`w3-01` **Agent comment loop** — **Paused until Yjs 14 is stable.** — Mention an agent; it replies in the thread. (SEA-45)
- [ ] <a id="w3-02"></a>`w3-02` **SuggestionMark with proposed, accepted, rejected, stale** — **Paused until Yjs 14 is stable.** (SEA-45)
- [ ] <a id="w3-03"></a>`w3-03` **Quoted-data envelope and injection fixtures** — Instructions found in content are shown, not followed. (SEA-45)
- [ ] <a id="w3-04"></a>`w3-04` **Promote CommentThread and SuggestionMark to Unicron** — **Paused until Yjs 14 is stable.** (SEA-45)

## W4 · Tasks and coding agents

- [x] <a id="w4-01"></a>`w4-01` **EngineAdapter contract** — start, pause, resume, cancel; shared event shape. (SEA-46)
- [ ] <a id="w4-02"></a>`w4-02` **Claude Code adapter** — First engine (dec-05). (SEA-46)
- [ ] <a id="w4-03"></a>`w4-03` **Codex adapter, then OpenHands** — Codex second (dec-05); OpenHands after. (SEA-46)
- [ ] <a id="w4-04"></a>`w4-04` **Rootless sandbox per task** — One repo mounted; egress allowlist. (SEA-46)
- [ ] <a id="w4-05"></a>`w4-05` **Task pane: DiffView, TerminalView, TaskCard** — ApprovalSheet before any diff lands. (SEA-46)
- [ ] <a id="w4-06"></a>`w4-06` **Repo profile resolution** — centric-engineering repos get a branch and a PR, never a push to main. (SEA-46)
- [ ] <a id="w4-08"></a>`w4-08` **Tasks place** — D7: each task belongs to a conversation, and this shows what's running across everything. (SEA-46)
- [ ] <a id="w4-07"></a>`w4-07` **Exit check: the v1 bar** — Warpcore is where you start the day. (SEA-46)

## W5 · Artifacts and diagrams

- [ ] <a id="w5-01"></a>`w5-01` **Artifact host on its own hostname** — Isolation test: can't read app cookies or call the API. (SEA-47)
- [ ] <a id="w5-02"></a>`w5-02` **ArtifactFrame passes Unicron tokens** (SEA-47)
- [ ] <a id="w5-03"></a>`w5-03` **DiagramBlock with stable label IDs** — **Paused until Yjs 14 is stable.** — Labels editable in place; comments survive a redraw. (SEA-47)

## W6 · Synapse and monitor

- [ ] <a id="w6-01"></a>`w6-01` **Workspace context through sy-service** — Every task carries harness context without pasting. (SEA-48)
- [ ] <a id="w6-02"></a>`w6-02` **Runner states in the task pane** — Pause, migrate, resume visible. (SEA-48)
- [ ] <a id="w6-03"></a>`w6-03` **Monitor banner and submitted triage sessions** — Needs monitor M3. (SEA-48)

## W7 · Hardening

- [ ] <a id="w7-01"></a>`w7-01` **Backups and a restore drill** — Sessions, docs, and tasks come back. (SEA-49)
- [ ] <a id="w7-02"></a>`w7-02` **Offline reads on the phone** — Service worker caches the app; recent sessions and docs in IndexedDB; reconnect resumes the stream and syncs doc changes with no reload. The doc half is paused until Yjs 14 is stable. (SEA-49)
- [ ] <a id="w7-03"></a>`w7-03` **Performance budgets on the phone** (SEA-49)
- [ ] <a id="w7-04"></a>`w7-04` **Keyboard and screen reader audit** — All core flows. (SEA-49)

## Session monitor

- [ ] <a id="mon-1"></a>`mon-1` **M1 · Rules-only classifier and daily digest** — Needs the gateway. (SEA-38)
- [ ] <a id="mon-2"></a>`mon-2` **M2 · Clustering, issue ledger, review per session** (SEA-39)
- [ ] <a id="mon-3"></a>`mon-3` **M3 · Pause injection, notifications, triage sessions** — Blocks W6. (SEA-40)
- [ ] <a id="mon-4"></a>`mon-4` **M4 · Conversation review on both partitions** — Needs dec-01. (SEA-41)
