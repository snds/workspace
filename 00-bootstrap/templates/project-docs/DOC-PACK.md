---
doc_pack: "1.0"
kind: app
flags: []
roles:
  trd: TRD.md
  app_flow: APP_FLOW.md
  plan: IMPLEMENTATION_PLAN.md
  testing: TESTING.md
  readiness: PRODUCTION_READINESS.md
  decisions: DECISIONS.md
  asks: ASKS.md
  threats: THREATS.md
---

# Doc pack

Standard: `02-shared-references/doc-pack-standard.md` in the workspace. Check it with
`python3 <workspace>/09-tools/project-docs-check.py gate .`

**kind** is one of app, service, library, tool, plugin, game, content, research.
**flags** are any of ui, accounts, ai, public-web, email, data-store, payments, deployed, desktop, mobile.
A role may point at an existing file (for example `trd: docs/architecture.md`), a comma list of
files, or be `n/a (reason)`. `decisions`, `asks` and `threats` are optional roles.
Optional keys: `phase_pattern: "<regex>"` when phase headings aren't "## Phase N — Name";
`adopted: YYYY-MM-DD`, written by `adopt` for in-flight work.

## Notes

[HUMAN: anything an agent should know about how this pack maps onto existing docs.]
