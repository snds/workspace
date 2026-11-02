---
tags: [engineering, browser, chromium, privacy, network, de-googling]
created: 2026-10-31
updated: 2026-10-31
status: working
confidence: medium
sources: [github.com/snds/picard docs/engineering/00-engineering-plan.md, github.com/ungoogled-software/ungoogled-chromium, github.com/imputnet/helium]
related_skills: [browser-fork-maintenance, browser-privacy-engineering, lead-browser-engineer]
related_projects: [31-browser]
relations:
  builds-on: ["[[silent-degradation-in-fenced-layers]]"]
  relates-to: ["[[browser-platform-constraints-2026]]"]
---

# Chromium's hidden calls to Google, and why "removed" needs a network log

## For future agent
- **TL;DR:** removing Google from Chromium is never one switch. Many fetches are background
  components that nobody thinks of. The only proof is a recorded network log, checked with
  `09-tools/browser-check.py netlog-audit`.
- **As of:** 2026-10-31 · **Status:** timeless principle, dated list

## Key claims
- *Timeless:* "we turned it off" is an intention. A recorded session (cold start, browsing, idle
  time, an update check) is the evidence.
- *Timeless:* if you swap a vendor service for your own, keep the protection. Turning off phishing
  checks to avoid Google trades a privacy problem for a safety problem.
- *Dated (2026-10):* the calls that are easy to miss:
  - the component updater, which fetches several of the items below
  - the CRLSet (certificate revocation list)
  - the Certificate Transparency log list and the root-store updates
  - the Widevine DRM module download
  - GCM/FCM push channels (Android push goes through Google's Firebase)
  - spell-check dictionaries
  - translate
  - Safe Browsing
  - the Web Store's update checks
- *Dated:* ungoogled-chromium (BSD-3) removes most of these. It compiles Safe Browsing out
  entirely (`safe_browsing_mode=0`), so a fork that wants phishing protection must put it back with
  its own source. Helium's own patches are GPL-3.0. Shipping them makes the fork GPL-3.0, so use
  them as a reference only unless that licence is chosen.
- *Timeless:* some of these fetches are security-critical (revocation lists, CT logs). Replace
  them with your own signed mirror. Do not just delete them.
