### 2026-11-21 — Warpcore: agent surfaces teardown and direction

SessionID: 2026-11-21-personal-mbp-mcp-f6cadd
--- SESSION BLOCK ---
Date: 2026-11-21
Machine: Personal MacBook Pro
Surface: local-agent-mode-workspace-mcp 1.0.0 via workspace-mcp (claude-code)
Agent: Claude Opus 5.5 · Claude Code desktop · Personal MBP · claude-code · Personal MacBook Pro
Project(s): 32-warpcore, 26-synapse
Summary: Tore down 39 agent chat surfaces with REA (static analysis of shipped apps), plus source and docs. Built a 264-feature map, 36 persona journeys (P1–P3 × 12), the design core, the Synapse boundary spec, architecture option F, a plugin and extensibility model, and Linear-mirror project tracking. Published as a private artifact (https://claude.ai/artifact/BMizX9h9tcCQcbPJmkDhHF) with visual summaries per tab. Files are in warpcore docs/research/2026-11-21-agent-surfaces/ (PR pending). Sean set four directions: Warpcore coordinates and Synapse is the headless brain; the project is the hub, and projects can be linked; conversations live outside projects, and the system suggests moving project-like ones into a project, hands the context to the project chat, and archives the original; modularity, with plugins as their own layer. Added the standing preference "Concepts people can latch onto". Fixed a latent leak: Obsidian Copilot chats and memory are now git-ignored in the public workspace repo.
Next: Sean decides K1–K4 (coordinator/brain split, Warpcore D1 flip, context claims, Synapse.app screens). Then: fix the sy-access registration for linear-sy; split sy-hub (M1); first five build items (projects as the root, states and recaps, conversations with sources, Workers view and import, Linear mirror v1). Update Synapse plan 18 §2 and the competitive review once K1 is confirmed.
--- END BLOCK ---
