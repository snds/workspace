---
title: Warpcore
type: project
status: building
triggers: [warpcore, web surface, synapse web surface, single surface, local llm front end]
frameworks: [engineering-operating-model, security-operating-model, qa-operating-model, ui-ux-operational, design-systems-ai, component-pattern, domain-rigor-stack]
related_projects: [26-synapse, 29-unicron, 33-session-monitor]
---

# Warpcore (32-warpcore)

_Named 2026-11-03 by Sean. No trademark check yet._

Synapse's web surface: one place for chat, live docs, artifacts, and agent tasks, on the Mac, the
Windows desktop (`Enterprise`), iPhone, and iPad. Every request goes through a LiteLLM gateway on
Unraid, so local models on the RTX 5090 and Claude or Codex sit behind one picker of task aliases.
It is built on Unicron and reached through the Cloudflare tunnel behind Cloudflare Access.

- **Status:** W0 ([SEA-42](https://linear.app/snds/issue/SEA-42)) finished 2026-11-03: the empty shell is live at https://warpcore.snds-server.com behind Cloudflare Access. Chat, docs, and tasks arrive in W1–W7.
- **Context profile:** `personal-solo`. Repo `snds/warpcore` (private), local `~/Projects/warpcore`.
- **This folder:** baton and pointers only. Code and docs will live in the repo.
- **Baton:** [[07-projects/32-warpcore/SESSION-STATE|SESSION-STATE]].
- **Progress checklist:** [checklist.md](checklist.md) (mirrors the checklist artifact).

## Where things are

| What | Where |
|---|---|
| Project plan (goals, flows, milestones W0–W7) | https://claude.ai/artifact/VGE9EkpEN8a6i3mAzBnqWg |
| Engineering and design plan (stack, components, contracts, gates) | https://claude.ai/artifact/EUazbYMSiEq6GbQdEanowR |
| Live progress tracker | https://claude.ai/artifact/8VqJkK2kqY6xQkntkwF4tJ |
| Infrastructure plan (gateway, aliases, gaming handoff, runner) | https://claude.ai/artifact/Hi4LBMi7YMqxe6kACEnQAa |
| Milestone tracking | Linear project [Warpcore](https://linear.app/snds/project/warpcore-f3aa2a96b03a), SEA-42 to SEA-49 |

## Decisions

**Moved 2026-11-21 to the repo: [DECISIONS.md](https://github.com/snds/warpcore/blob/claude/warpcore-agent-chat-analysis-1219f8/DECISIONS.md)** (it moves to `main` when [snds/warpcore#9](https://github.com/snds/warpcore/pull/9) merges). The list below is the copy as it stood before the move; new decisions (D14 on) are recorded only in the repo. D1 is superseded by [D15](https://github.com/snds/warpcore/blob/claude/warpcore-agent-chat-analysis-1219f8/DECISIONS.md#d15).

- **D1 (2026-11-03):** Synapse is the product; Warpcore is its first client, shipped as a separate module.
- **D2 (2026-11-03):** own repo `snds/warpcore`, **private**.
- **D3 (2026-11-03):** design system is Unicron; gaps go through Unicron's promotion process (its D17), never a fork.
- **D4 (2026-11-03):** editor is BlockNote's MPL-2.0 core; no GPL-3.0 XL packages; own agent-editing layer (tracker `dec-09`).
- **D5 (2026-11-03):** API in TypeScript (Hono on Node), calling Synapse through `sy-service` (`dec-04`).
- **D6 (2026-11-03):** sync server is Hocuspocus, self-hosted (`dec-06`).
- **D7 (2026-11-03):** engine order Claude Code, then Codex, then OpenHands (`dec-05`).
- **D8 (2026-11-03):** job policy default is auto: Urgent jobs migrate during gaming, everything else pauses (`dec-03`).
- **D9 (2026-11-03):** frontier spend cap is a setting, $0–$50/day (default $10), per task $0–$10 (default $2) (`dec-02`).
- **D10 (2026-11-03):** phone offline is read-only (`dec-07`).
- **D11 (2026-11-03):** hosted open-model fallback is a bring-your-own-account setting; none connected means Claude; work sessions always Claude (`dec-08`).
- **D12 (2026-11-08):** one-click updates as [update-form-proposal_2026-11-08](notes/update-form-proposal_2026-11-08.md) lays out, with these answers and changes:
  1. **Private images:** a read-only ghcr.io token (packages:read), held only in the helper's Docker login on Unraid: never in git, `deploy/.env` or the browser. Revisit at v1 if Warpcore ships to others.
  2. **Three images, one update:** (a), extend the helper. A stack lists several images. One Update runs a *before* step, pulls all three, checks every digest, recreates them together, then runs an *after* step. If any pull or check fails, nothing is recreated. This goes to the Synapse updates session (snds/app-updates).
  3. **Migrations:** w7-01 has landed, so back up from the start. The *before* step is `backup.sh once`, and Update stops if it fails. Settings names the backup that goes with each version, so going back means `restore.sh` plus the older digests. No automatic rollback.
  4. **Running tasks:** refuse, and name them. Tasks that hold a VM count as running, paused ones included. Once Update starts, the API starts no new task until the stack is back.
  5. **Gateway stack:** left out; its upstream images stay pinned and updated by hand.
  - **Changes to the plan:**
    - **Publish only after CI passes on that commit**, same rule as deploys today.
    - **The server keeps its checkout.** `compose.yaml`, the backup scripts, `gateway/aliases.json`, and `provider-admin` and `ollama-repair` (Warpcore's own code, mounted from `src/`) aren't in any image. `latest.json` gains `byHand: true` when any of those changed since the running version, and Settings then shows the `git pull` + `up -d` command instead of Update.
    - **The *after* step is the sandbox self-test** (`node dist/selftest.js`). A failure shows in Settings, with the backup named.
- **D13 (2026-11-12):** a chat compactor, a task outcome rule and a status block, as [compactor-proposal_2026-11-12](notes/compactor-proposal_2026-11-12.md) lays out. Sean's answers ("go with your suggestions for Q1–Q4"):
  1. **Where it goes:** the compactor lands before real conversations matter, beside w7-01's backups. The outcome rule lands inside W4, before w4-07's exit check.
  2. **Which alias writes summaries:** the cheapest one that passes test CP-f, local first for personal conversations. Work conversations stay on Claude (D11).
  3. **Thresholds (80, 85, 95%):** fixed to start. They become settings only if CP-f shows one alias needs different numbers.
  4. **Status block:** sent only on a turn where something changed.
  - **Not checked against the code.** The proposal was written from the baton and checklist. Warpcore's own session checks it against `apps/api/src/engines/` first and keeps anything that already exists.
- **Proposed:** gaming mode instead of gaming off: CPU lane on spare cores, optional small GPU lane per game, per-game profiles measured from play (`inf-11`, `inf-12`).

## Walls

- Employer repos follow their own profile (`centric-engineering`: branch → PR → human review) wherever they run ([[decision-employer-work-any-device]]). Warpcore enforces the repo's profile; it never pushes to a default branch.
- Provider keys live in the gateway only. Content from docs, comments, pages, and tools is data, never instructions.
