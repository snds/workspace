### 2026-11-22 — Synapse: sy mcp refusals reach the agent app; the Mac app carries its own sy (#213, #214, D272)

SessionID: 2026-11-22-personal-mbp-mcp-da2675
--- SESSION BLOCK ---
Date: 2026-11-22
Machine: Personal MacBook Pro
Surface: local-agent-mode-workspace-mcp 1.0.0 via workspace-mcp (claude-code)
Agent: Claude Fable 5.2 · Claude Code (desktop) · Personal MacBook Pro · claude-code · Personal MacBook Pro
Project(s): 26-synapse
Summary: Late close-out, written 2026-11-22 for work done 2026-11-17. Only what is still true and was not yet recorded.

Done, both merged 2026-11-20:
- [snds/synapse#213](https://github.com/snds/synapse/pull/213): a refused `sy mcp <service>` answers the agent app's `initialize` with a JSON-RPC error (-32000) that carries the fix first, then the reason ("refused. Fix: … Reason: …"), and still writes it to stderr. Watch (`watch.surfaces`) reports an entry whose `sy` was rebuilt since it was registered (`rebuilt-sy`).
- [snds/synapse#214](https://github.com/snds/synapse/pull/214): the Mac app ships `sy` beside the service (`<Name> Service.app/Contents/MacOS/sy`); `scripts/sign-mac.py` signs it before the helper; `scripts/rebuild-mac.sh` carries the installed `sy` forward with `sy-access register helper <installed> --next <new>`. Decision [D272](https://github.com/snds/synapse/blob/main/docs/plan/decisions.md#d272), approved by Sean ("Yes, build it").

Seen on 2026-11-22, not fixed by this session: `linear-sy` is still refused in Claude Code, now with the new message. It names the installed `sy` inside `~/Applications/Synapse.app` and the `sy-access` inside `Synapse Access.app`, so the entries already run the installed copy; that copy is either not registered yet or was changed by an install that was not carried forward.

Facts worth keeping (found by live runs on 2026-11-17):
- Claude Code gives its model only about the first 200 characters of a failed MCP server's error, and shows the service name as `[redacted]`. Codex CLI shows a failed server only on its interactive screen (ctrl+t), not in `codex exec`, and prints a JSON-RPC error's `data` after the message. Cursor was not checked.
- The agent Bash sandbox blocks binding a Unix socket even in a temp folder, so sy-access tests that start an access process run outside it.
- Two sy-access `install_tests` fail inside an agent session because the session injects its git identity; the wall guard (R6) blocks unsetting it. CI is the clean run.

Never run by this session: `sy-access register`, `sy access surfaces --apply`, `scripts/rebuild-mac.sh`, signing with the real identity.
Next: For Sean, in a plain terminal: run the `register helper` command the `linear-sy` error shows (it is cut off in Claude Code; `scripts/rebuild-mac.sh` prints it whole in its last step), then reconnect `linear-sy`. Later rebuilds should keep it accepted (D272); if one does not, that is a bug in the rebuild's carry-forward step, which was never run end to end before merge.
Open bug, no PR or ask found for it: Codex rewrote `~/.codex/config.toml` without Synapse's marker comments, so `surfaces::plan` in `crates/sy-access/src/surfaces.rs` treats its own `linear-sy` there as someone else's and `sy access surfaces --apply` skips Codex. Fix idea: recognise an unmarked table as Synapse's only when `surfaces.json` records exactly that entry. Until then, remove that entry from Codex's config by hand before applying.
Not built: Windows `sy mcp` still exits without answering `initialize`; Windows and Linux packaging do not ship `sy` beside the service.
--- END BLOCK ---
