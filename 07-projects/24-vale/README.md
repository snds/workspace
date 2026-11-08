---
title: Vale (formerly Mailbird)
type: project
status: active
triggers: [vale, mailbird, pim super app, email calendar contacts notes app, mail client]
frameworks: [ui-ux-operational, component-pattern, integration, workspace-contribution]
related_projects: []
---

# Vale, formerly Mailbird (24-vale)

One calm, ad-free, open-source app for mail, calendar, contacts, and notes. It is mobile-first and
runs on the web, Windows, macOS, Linux, iOS, iPadOS, and Android.

- **Status:** Active. Phases through 49 and follow-ups through PR #66 are merged; live state is in [SESSION-STATE](SESSION-STATE.md).
- **Code repo:** `github.com/snds/Vale`, renamed from `snds/Mailbird` (public, `personal-solo` +
  `visibility: public`). Code lives in `Projects/Vale`, not in this vault.
- **This folder:** the continuity baton only. Design docs live in the code repo under `docs/`
  (research, OSS stack, architecture, ADRs).
- **Name:** "Mailbird" was a working name that collided with Mailbird, Inc. Sean chose **Vale**
  on 2026-10-30 (repo ADR-0006, the rename in ADR-0071). A trademark search for Vale is still open.

## Stack

- **UI:** React 19, Vite 8, Tailwind v4, and shadcn/ui (Base UI base, Nova style).
- **Icons:** Material Symbols Rounded variable font, drawn inside an `<svg>` so shadcn's `svg`
  selectors keep working.
- **Shells:** Tauri 2 for desktop. Mobile is a spike, with Capacitor + UniFFI as the fallback.
- **Core:** Rust `pim-core`, which holds the provider adapters and a capability matrix.

## Docs

- [[07-projects/24-vale/SESSION-STATE|SESSION-STATE]]: the operational baton.
