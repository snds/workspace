---
title: Orchestration backup — build scripts, plans and hand-offs
type: implementation-record
status: Active
date: 2026-11-14
related_projects: [29-unicron, 24-vale, 26-synapse, 28-lockdown, 32-warpcore]
---

# Orchestration backup

_By Claude · Claude Code (cloud), 2026-11-14. A copy of the working files the orchestrating session
keeps in its temporary scratchpad, saved here because the cloud container restarted twice. If the
session is lost, a new agent can rebuild from these. [STATUS.md](../STATUS.md) says where the work is._

| Folder | What |
|---|---|
| `tools/` | The workflow scripts (`u2-post.js` finishes Unicron; `app-rebuild.js` rebuilds one app), the install wrapper for Unicron (`upnpm.sh`, `lock_dsa.py`), the pre-release packer, and `app-runs.json` (the exact arguments for each app's run) |
| `plans/` | The checked rebuild plan for each app: foundation steps, lanes, slices, hot files |
| `handoff/unicron/` | One hand-off per Unicron build area, the two integration notes and the fix notes |
| `handoff/apps/` | Each app's groundwork hand-off (exact install, check and screenshot commands) and the hand-offs of finished slices |

Paths inside these files point at the session's scratchpad
(`/tmp/claude-0/-home-user/da7340b1-c120-5868-b00d-b7a26c289ebf/scratchpad`). To reuse them
elsewhere, copy `tools/` and `handoff/` back to a scratch folder and replace that prefix.
