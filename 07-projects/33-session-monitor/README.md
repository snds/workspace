---
title: Session Monitor
type: project
status: planning
triggers: [session monitor, monitoring suite, transcript review, triage session, superadmin monitor]
frameworks: [engineering-operating-model, security-operating-model, qa-operating-model, anticipatory-failure-analysis, intent-coordination]
related_projects: [26-synapse, 32-warpcore]
---

# Session Monitor (33-session-monitor)

_Working name._

A private reviewer for Sean and Claude. It follows active sessions until they pause or end, reads
full transcripts, and finds bugs, harness pathing failures, process problems, cost spikes, velocity
changes, and boundary crossings. It sends Claude short digests to review and can pause work for an
urgent finding, opening a triage session. It can read and pause. It cannot edit, merge, or override gates.

- **Status:** planned 2026-11-03. Nothing built. Build phases M1–M4 are [SEA-37](https://linear.app/snds/issue/SEA-37) and its sub-issues, in `Some Day`.
- **Placement:** alongside Synapse, independent of it. Not a plugin until plugin work happens for its own reasons.
- **Context profile:** `personal-solo` for the build.
- **Plan:** "Session monitor" section of https://claude.ai/artifact/Hi4LBMi7YMqxe6kACEnQAa.
- **Baton:** [[07-projects/33-session-monitor/SESSION-STATE|SESSION-STATE]].

## Approval record (Centric, as stated by Sean 2026-11-03)

- **Reviewing account:** Sean's personal Claude account, for all transcripts.
- **Scope is project-bound and grows with assigned work.** Today: all `CPES-SOFTWARE` org repos; SaaS PLM including past names such as MCS (Multi-community SaaS); an SMB version of C8; old C8 and its design systems (`c8`, `c8-cds-handoff`, `c8-plm`, `design-system`); repos on the Work MBP.
- **Repo rules match automatically; topic rules need a project tag** set at session start. The monitor never decides a session is "related enough" on its own.

## Retention

A transcript is kept only while an open finding points to its turns. Turns are released when the
related fix is confirmed done (its check passes, or Sean confirms and an agent records the receipt).
No-finding transcripts are deleted after review. Going offline stops collection at once; transcripts
for open fixes stay until those close, unless Sean asks for a full purge.

## Walls

- Wall-3 exception, approved by Sean 2026-11-03: [[decision-session-monitor-transcript-exception]].
- Customer or critical data never enters the workspace or Linear ([[CRITICAL_FACTS]] wall 3). Scrubbing removes secrets **and** customer data before any model reads a transcript.
- Work and personal transcripts live in separate encrypted stores.
- No transcript text goes into Linear; issues carry IDs and summaries only.
