---
tags: [claude-code, codex, hooks, infrastructure]
created: 2026-07-08
updated: 2026-11-18
status: stable
confidence: high
sources: [session-log 2026-07-08, dispatcher rebuild + Claude Code docs verification, session-log 2026-07-09 (fix session), Codex 0.170.0 app-server hook/completed 2026-11-18]
related_skills: [workspace-bootstrap]
related_projects: [Claude Workspace Infrastructure]
---

# Claude Code hooks — payload contract gotchas

Hard-won rules from the 2026-07-08 dispatcher rebuild (each verified against the live
harness and the hooks docs). The workspace's entire context-injection layer was dark for
an unknown period because of #1 — no error is ever surfaced.

1. **`hookSpecificOutput.hookEventName` MUST equal the event name** (`"SessionStart"`,
   `"UserPromptSubmit"`, `"PreToolUse"`). A `null`/missing value fails harness-side
   validation and the ENTIRE payload — including `additionalContext` — is **silently
   dropped**. No stderr, no transcript notice. If injected context stops arriving,
   check this first.
2. **SessionStart / UserPromptSubmit**: plain stdout on exit 0 is also injected as
   context (the no-JSON fallback). JSON with a correct `hookEventName` is the explicit,
   preferred form.
3. **PreToolUse**: deny via
   `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": "…"}}`.
   The reason is fed back to the MODEL, which makes deny a deterministic injection
   point: deny-once-with-instructions, let the retry pass (the workspace's `use_figma`
   design-judgment gate uses exactly this). Plain stdout injects nothing for PreToolUse.
   Exit code 2 = block + stderr fed to the model. stdin payload: `tool_name`,
   `tool_input`, `session_id`, `cwd`.
4. **SessionStart carries a `source`** — `startup` / `resume` / `clear` / `compact`
   (also usable as a hook matcher). `compact`/`resume` is the moment to re-inject
   context that compaction just destroyed; the dispatcher emits a compact
   re-orientation block there instead of the full boot payload.
5. **Matchers are regex** and match MCP tool names (e.g. `mcp__.*use_figma.*`).
6. **Transcript gotcha: tool results ride USER-role messages.** In the session `.jsonl`,
   every tool result is an entry with `message.role == "user"` whose content list contains
   `{"type": "tool_result"}` blocks. Anything that counts "user prompts" from a transcript
   (audit scripts, one-shot detection) MUST exclude those blocks, or any tool-using
   headless run looks multi-prompt. Found 2026-07-09: the machine layer's SessionEnd audit
   logged false MISSes for `claude -p` runs until `workspace-audit.sh` learned this filter.
7. **Codex is stricter than #2: stdout that starts with `[` or `{` is parsed as JSON.** If it is
   not valid JSON, Codex marks the hook `Failed` ("hook returned invalid session start JSON
   output") and drops the text. Nothing reaches the model, and the CLI prints only
   `hook: SessionStart Failed`. The workspace's `[ws-bootstrap:…]` and `[workspace: LOADED …]`
   lines both start with `[`, so Codex chats opened `UNREACHABLE` until 2026-11-18. Always
   send Codex the JSON form `{"hookSpecificOutput": {"hookEventName": "SessionStart",
   "additionalContext": "…"}}` (the `codex` dialect in `surfaces.json`). To see why a Codex hook
   failed, run `codex debug app-server send-message-v2 "ok"` and read the `hook/completed`
   entries; the rollout `.jsonl` and `logs_2.sqlite` do not record hook failures.

Consumer: `.claude/hooks/dispatcher.py` (uses all five). Related: [[workspace-infrastructure]],
[[knowledge-vault-design]] (trigger-routing tiers), audit-log 2026-07-08.
