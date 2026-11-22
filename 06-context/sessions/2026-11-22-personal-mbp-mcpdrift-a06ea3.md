### 2026-11-22 — Workspace MCP drift report: built, declared, pinned on the Personal MBP (#109, #115)

SessionID: 2026-11-22-personal-mbp-mcpdrift-a06ea3
HostSession: a06ea387-e217-4b45-8105-2574e35e0c49
--- SESSION BLOCK ---
Date: 2026-11-22 (late close-out for work done 2026-11-12 to 2026-11-20)
Machine: Personal MacBook Pro
Surface: Claude Code (desktop)
Agent: Claude Fable 5.2, then Claude Opus 5.5 · Claude Code · Personal MacBook Pro
Project(s): 19-workspace-brain
Summary: Only what is still true and not already recorded. The Synapse side (#213, #214, D272, the `linear-sy` refusal) is in fragment 2026-11-22-personal-mbp-mcp-da2675.

Done, merged and pushed:
- [snds/workspace#109](https://github.com/snds/workspace/pull/109): `00-bootstrap/doctor/mcp-drift.py`, a report-only check of which MCP servers each tool on a device has against the capability registry. Names only, no network, installs nothing. `mcp_config` on four `surfaces.json` rows; `config_names`/`expect`/`mcp_ignore` in the registry; one line on the session card and in `workspace-doctor.sh --check`; the script joined the pinned set (30 paths) on Sean's word. Idea from comparing the harness with getgaal/gaal; none of its code.
- [snds/workspace#115](https://github.com/snds/workspace/pull/115): one expected set for every device (`expect` device `*`: figma, linear, designparser, vgpu, workspace-mcp in Claude Code, Cursor and Codex; workspace-mcp also in Claude Desktop); `synapse-gateway` owns the `*-sy` names; `linear-mcp` lists its two lane servers exactly; the 15 trial entries got name patterns; a "cannot start" verdict; the installer writes `/usr/bin/python3` (Homebrew removed `/opt/homebrew/bin/python3`, which broke the Workspace MCP in Claude Desktop and Codex); `computer-use` and `node_repl` ignored.
- Personal MBP: two agent re-pins on Sean's word, pin now `781ca2d`, 0 behind on 2026-11-20. Main pushed (`781ca2d4`). On 2026-11-20 every expected server was present in all four tools, so the card and doctor carry no MCP line here.
- Outside the repo, by Sean's hand or on his word: Codex and Claude Desktop Workspace MCP entries moved to `/usr/bin/python3`; Claude Code got designparser, vgpu, linear-personal and workspace-mcp; Cursor got figma-desktop and workspace-mcp (backup `~/.cursor/mcp.json.bak-2026-11-20`).

Facts worth keeping:
- `claude mcp add -e KEY=VALUE <name>` treats the name as a second env value (variadic flag). Use `claude mcp add-json --scope user <name> '<json>'` for an entry with env.
- The report sees that a server is registered and that its program exists, not whether it is let in once started (Synapse's helper refusal looks healthy to it).

Next: Work MacBook Pro and Enterprise PC each need two agent re-pins (`pin_lib.py agent-pin`, from the pinned lib, on Sean's word) and a first `python3 00-bootstrap/doctor/mcp-drift.py` run to list their gaps. The `19-workspace-brain` baton is over 12 KB (15.7 KB), not moved here.
--- END BLOCK ---
