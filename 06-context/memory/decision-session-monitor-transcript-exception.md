---
type: decision
description: The session monitor may store and review work session transcripts for projects on its approval record (2026-11-03), using Sean's personal Claude account, after removing customer and critical data — a scoped exception to wall 3.
created: 2026-11-03
confidence: high
relations:
  builds-on: ["[[decision-employer-work-any-device]]", "[[decision-memory-helpers-mirrored]]"]
  relates-to: ["[[CRITICAL_FACTS]]"]
---

## For future agent
- **TL;DR:** One scoped exception to wall 3. The session monitor ([33-session-monitor](../../07-projects/33-session-monitor/README.md)) may store and review work session transcripts, but only for projects on its approval record, only with Sean's personal Claude account, and only after customer and critical data are removed. Nothing else about wall 3 changes.
- **As of:** 2026-11 · **Status:** current

## Context — what forced a choice

Wall 3 already lets employer project context live in the workspace (since 2026-10-24), but never
customer or critical data. The monitor needs whole work transcripts to review conversations, which
goes beyond project context. Centric approved the review, scoped per project and growing with Sean's
assigned work (Sean, 2026-11-03).

## Decision — what we chose

Approved by Sean on 2026-11-03 (tracker item `dec-01`, confirmed in the chat session), text as proposed:

> The session monitor may store and review work session transcripts for projects on its approval
> record, using Sean's personal Claude account, after removing customer and critical data.

1. **Scope** is the approval record in the monitor's README. Repo rules match automatically; topic
   rules need a project tag set at session start. The monitor never decides "related enough" itself.
2. **Storage** is the monitor's own encrypted work store on Unraid. Never this vault, never Linear.
3. **Retention** follows the monitor's rule: turns are kept only while an open finding points to them.
4. **Customer or critical data** is scrubbed before any model reads a transcript, and never stored.

## Consequences

- Monitor phase M4 ([SEA-41](https://linear.app/snds/issue/SEA-41)) is no longer blocked on this.
- Adding a project to the approval record is a one-line edit to the monitor's README, reviewed by Sean.
- If Centric narrows or revokes the approval, the work partition switches to metadata only.
