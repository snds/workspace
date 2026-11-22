### 2026-11-22 — Synapse: build fix for Strip.tsx / strip.ts name clash (late close-out)

SessionID: 2026-11-22-personal-mbp-mcp-cf3896
--- SESSION BLOCK ---
Date: 2026-11-22
Machine: Personal MacBook Pro
Surface: local-agent-mode-workspace-mcp 1.0.0 via workspace-mcp (claude-code)
Agent: Claude Opus 5.5 · Claude Code desktop · Personal MacBook Pro · claude-code · Personal MacBook Pro
Project(s): 26-synapse
Summary: 2026-11-15: the app rebuild failed in tsc (TS1261/TS1149/TS2305). The cause was that app/src/shell/phone had both Strip.tsx and strip.ts. macOS doesn't tell capital and lowercase letters apart in file names, so "./Strip" could resolve to the wrong file. The fix renamed strip.ts (and its test) to stripWords.ts, which is a pure rename plus two import lines. Build and tests passed (310 tests, 0 failing). Shipped as [snds/synapse#113](https://github.com/snds/synapse/pull/113). Its commit a155abb is now on origin/main (merged). Lesson: never keep two files in one folder whose names differ only in capital letters.
Next: Nothing left from this session. The branch fix/strip-file-case can be deleted whenever Sean likes; it was not deleted here.
--- END BLOCK ---
