---
name: job-application-optimizer
description: >-
  Workspace wrapper for optimizing job applications/materials. Depth at
  ~/.agents/skills/job-application-optimizer. Use for resume/tailoring/cover letters.
aliases:
  - job-application-optimizer
metadata:
  synapse.triggers: "job application optimizer, resume tailor, cover letter"
  synapse.tier: "spoke"
  synapse.domain: "career"
  synapse.hub: "career-ops-job-search"
  synapse.prerequisites: "career-ops-job-search"
  synapse.related: "career-ops-job-search, job-search-strategist"
  synapse.defers_to: "framework-13"
  synapse.rigor_role: "load-chain"
  synapse.surfaces: "*"
  synapse.spec_version: "3.0"
---

# Job Application Optimizer (Wrapper)

Canonical depth: `~/.agents/skills/job-application-optimizer/SKILL.md`.

## Related
- hub → [[career-ops-job-search]]
- peer ↔ [[career-ops-job-search]]
- peer ↔ [[job-search-strategist]]
