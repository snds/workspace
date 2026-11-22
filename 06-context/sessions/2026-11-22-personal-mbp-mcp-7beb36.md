### 2026-11-22 — Synapse floorplan (code map) built and pointed to for every agent

SessionID: 2026-11-22-personal-mbp-mcp-7beb36
--- SESSION BLOCK ---
Date: 2026-11-22
Machine: Personal MacBook Pro
Surface: local-agent-mode-workspace-mcp 1.0.0 via workspace-mcp (claude-code)
Agent: Claude Opus 5.5 / Claude Code (desktop) / Personal MBP · claude-code · Personal MacBook Pro
Project(s): 26-synapse
Summary: Built a Floorplan code map of the Synapse repo (floorplan/, local to this Mac and kept out of git): 472 code files, 32 modules, 3 flows, a tour. Every file has a plain-language name and description. The health check found nothing serious. Things to know: crates/sy/src/main.rs is one 7,400-line file, and app/src/components/ProjectsView.tsx is 1,519 lines. Agents query it with `node floorplan/query.mjs find|show|path|overview`. Pointers: Synapse AGENTS.md (6d5ae05), the 26-synapse README row (a318d2a8), and a personal CLAUDE.local.md note. Nothing else is pending from this session.
Next: None. After big code changes, ask to "update the floorplan".
--- END BLOCK ---
