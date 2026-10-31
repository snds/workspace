### 2026-10-31 — Browser engineering skills cluster (for Picard)

SessionID: 2026-10-31-cloud-browser-skills
--- SESSION BLOCK ---
Date: 2026-10-31
Machine: cloud container (vm)
Surface: Claude Code (cloud session)
Agent: Claude Opus 5.5
Project(s): 31-browser; workspace skills
Summary: Merged PR #76 (31-browser project). Added a new browser-engineering domain per framework #13:
- hub `lead-browser-engineer`, with an execution protocol, done-gates, bans and evidence
- four spokes: `browser-fork-maintenance`, `browser-privacy-engineering`, `browser-extension-platform`, `browser-ui-shells`
- L3 tool `09-tools/browser-check.py` (`netlog-audit`, `patch-lag`, `--self-test`), registered in HUB_DETECTORS and the harness quality chain
- a #13 instantiation-map row
- three knowledge entries (`browser-platform-constraints-2026`, `chromium-hidden-vendor-calls`, `privacy-browser-market-2026`) with index lines and hints
- reciprocal peer links in 15 existing skills
- 8 routing cases (5 positive, 3 forbid)

Routing: 151/151 cases pass. Integrity, links, Related, registry, close-out --check and vault-health are all clean. The harness shows the same 5 failures as main (test-validators, rule-of-three, 3 skipped self-tests).
Next: Picard Phase 0 needs a build machine large enough for Chromium. Sean picks where builds run.
--- END BLOCK ---
