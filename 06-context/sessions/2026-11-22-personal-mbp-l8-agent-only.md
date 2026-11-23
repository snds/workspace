### 2026-11-22 — Synapse L8 agent-only work (moved from the old Synapse session into the SNDS Apps project)

SessionID: 2026-11-22-personal-mbp-l8-agent-only
--- SESSION BLOCK ---
Date: 2026-11-22
Machine: Personal MacBook Pro
Surface: Claude Code (desktop app), SNDS Apps project thread
Agent: Claude Opus 5.5
Project(s): 26-synapse
Summary: Took over the "Synapse agent integration and harness management" session's open work, then built every L8 item that doesn't need Sean.
Done:
  - Handoff written in the project thread; #249, #240, #250, #251 confirmed merged; the Mac rebuild after #251 ran at 14:43.
  - PR #252: L8.12, 05-measurement gains a testing goal, critical journey CJ1–CJ7, release blockers RB1–RB7, and F/P/V/A checks; X25 passes; doc-pack baseline drops the testing debt.
  - PR #253: L8.11, `sy-access signin <id> --linear-app <client id>` (client credentials, exactly read/write/app:assignable/app:mentionable, LS29 tests); rebuild-mac.sh verifies the installed sy's hash after install.
  - PR #254: L8.14, read-only Obsidian CLI allow-list (sy-surface) and the `obsidian.agent-runner` Health check (sy-check); finds Copilot's write-capable agent and saved memory on this workspace.
  - PR #255: Codex tables that lost their markers move back inside the sy-gateway block.
Next:
  - Sean: review and merge #252–#255; register the installed sy once (`sy-access register helper <installed sy>`); create the Linear "Warpcore" OAuth app with client credentials; decide Copilot's agent (rec: turn off write tools).
  - L8.1 waits on the L5d device checks; L8.13 waits on its SY-01 design.
Evidence:
  - PRs #252–#255 @ github.com/snds/synapse, local tests green (two known install_tests failures read the global git email)
--- END BLOCK ---
