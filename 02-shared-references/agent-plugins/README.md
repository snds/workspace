---
title: Agent Plugins schemas (kept copies)
description: Offline copies of the Agent Plugins manifest and MCP schemas the plugin engine checks against
---

# Agent Plugins schemas (kept copies)

These are word-for-word copies of the official JSON Schemas from the Agent Plugins spec repo
(`agentplugins/agent-plugins-spec`, folder `schemas/<version>/`), taken on 2026-12-21. The schemas
are Apache-2.0; the spec text is CC-BY-4.0.

- `1.0.0/` is the version the workspace package targets. VS Code, Copilot CLI and the Copilot app
  read it.
- `1.1.0/` is the newest release. It adds `displayName`, `privacyPolicyUrl`, `termsOfServiceUrl`,
  `hooks.json`, a plugin icon, and per-server `extensions` in `mcp.json`.

Nothing loads these at run time; the spec forbids fetching a schema while loading a plugin.
[agent_plugin.py](../../09-tools/agent_plugin.py) holds the same rules in code, and its
`--self-test` fails if those rules and these files disagree. To move to a new version, add its
folder here, add its field list to `MANIFEST_FIELDS`, and run the self-test.
