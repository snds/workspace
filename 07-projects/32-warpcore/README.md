---
title: Warpcore
type: project
status: Planning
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

- **Status:** planning done 2026-11-03. Nothing built. W0 ([SEA-42](https://linear.app/snds/issue/SEA-42)) is `Agent Todo`.
- **Context profile:** `personal-solo`. Repo `snds/warpcore` (decided 2026-11-03, not yet created), local `~/Projects/warpcore`.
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

- **D1 (2026-11-03):** Synapse is the product; Warpcore is its first client, shipped as a separate module.
- **D2 (2026-11-03):** own repo `snds/warpcore`.
- **D3 (2026-11-03):** design system is Unicron; gaps go through Unicron's promotion process (its D17), never a fork.
- **D4 (2026-11-03):** editor is BlockNote's MPL-2.0 core; no GPL-3.0 XL packages; own agent-editing layer.

## Walls

- Employer repos follow their own profile (`centric-engineering`: branch → PR → human review) wherever they run ([[decision-employer-work-any-device]]). Warpcore enforces the repo's profile; it never pushes to a default branch.
- Provider keys live in the gateway only. Content from docs, comments, pages, and tools is data, never instructions.
