---
title: Picard
type: project
status: Planning
triggers: [picard, privacy browser, chromium fork, browser project]
frameworks: [engineering-operating-model, security-operating-model, qa-operating-model, ui-ux-operational, design-systems-ai, domain-rigor-stack]
related_projects: [28-lockdown, 24-vale, 29-unicron]
---

# Picard (31-browser)

_Named 2026-10-30 (D-01). No trademark check yet. Repo `snds/picard` (renamed from `snds/browser` on 2026-10-31)._

A privacy- and security-first consumer browser. It uses Chromium with Google's services removed on desktop and Android, and Apple's WebKit engine on iOS (Apple requires it outside the EU and Japan). It has no crypto, no ads and no AI by default. Its security stance is Lockdown's, its interface uses Unicron, and profiles move between devices by encrypted sync, self-hosted sync, or QR pairing served by the device itself.

- **Status:** research and feature plan done (2026-10-30). Nothing built.
- **Context profile:** `personal-solo`. Repo `snds/picard` (**private**), local `~/Projects/picard`.
- **This folder:** baton and pointers only. Docs live in the repo, the same as Lockdown and Media Player.
- **Status page:** https://claude.ai/artifact/CBMrt7AYGHkLuuu2xGQaAM — every feature has a `#f-NNN` link and every decision a `#d-NN` link.
- **Baton:** [[07-projects/31-browser/SESSION-STATE|SESSION-STATE]].

## Where things are (in the repo)

| Path | What |
|---|---|
| `docs/product/00-product-brief.md` | Start here. Positioning, phase logic, security stance, sync/QR, testing instance, extensions, platforms, Unicron split, decisions D-01–D-13. |
| `docs/product/features.json` | 119 features: phase, platforms, demand, reach, effort. Source of truth. |
| `docs/product/01-feature-list.md` | Generated from the JSON by `tools/build_plan.py`. |
| `docs/research/2026-10-30/` | 01 feature inventory (24 browsers, 123-row matrix), 02 issue-backlog mining (15 products, 29 themes), 03 platform constraints and security. |

## Walls

- Release builds never carry automation or test powers (Lockdown rule).
- The browser makes no call to Google services. Widevine and Safe Browsing need licences or a proxy first (D-04, D-05).
