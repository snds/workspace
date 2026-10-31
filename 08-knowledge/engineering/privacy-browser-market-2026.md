---
tags: [product, browser, competitive-analysis, privacy, user-research]
created: 2026-10-31
updated: 2026-10-31
status: working
confidence: medium
sources: [github.com/snds/picard docs/research/2026-10-30/01-feature-inventory.md, github.com/snds/picard docs/research/2026-10-30/02-issue-backlog-mining.md]
related_skills: [lead-browser-engineer, browser-privacy-engineering, pm-competitive-intelligence]
related_projects: [31-browser]
relations:
  relates-to: ["[[browser-platform-constraints-2026]]"]
---

# The privacy-browser market and what users ask for (2026)

## For future agent
- **TL;DR:** every privacy browser carries a cost: bundled extras, instability, or missing sync
  and polish. Across 15 products' issue trackers, users most want reliable encrypted sync, tab
  organisation, containers, memory control and blocking that survives MV3. Data loss is the top
  trust-breaker.
- **As of:** 2026-10-31 · **Status:** dated

## Key claims
- *Dated:* user counts. Chrome is about 3.4–3.8B (estimate). Brave reports 126M monthly users
  (August 2026). Vivaldi reports 4.0M (February 2026). Arc shuts down on 2026-12-22.
- *Dated:* the extras each browser bundles:
  - **Brave:** a crypto token and wallet, sponsored images, an AI assistant and a paid VPN. Its
    paid "Origin" build removes them.
  - **Opera:** a crypto wallet and affiliate shortcuts.
  - **Firefox:** sponsored tiles, and telemetry on unless you opt out.
  - **Helium and ungoogled-chromium:** no sync, and phishing protection is off.
- *Dated:* the top request themes, by how many of 15 products show them:
  - UI customisation: 12 of 15
  - tab organisation: 9 (the strongest vote signal)
  - reliable, encrypted, self-hostable sync: 9
  - Linux and Wayland: 9
  - containers: 8 (the top single request was Vivaldi's, at 691 votes)
  - memory and sleeping tabs: 8
  - blocking after MV2: 8
- *Dated:* no Chromium browser has containers. Only Brave and DuckDuckGo offer sync without an
  account. Self-hostable sync exists only on the Firefox side.
- *Timeless:* data loss destroys trust faster than missing features. Vivaldi's sync outage drew
  470 forum posts, and Zen and Cromite have tab- and history-loss threads. Reliability is a feature
  you can sell.
- *Timeless:* GitHub issue-list pages show comment counts, not thumbs-up votes. Treat that signal
  as a rough proxy.
