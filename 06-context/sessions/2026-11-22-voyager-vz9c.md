### 2026-11-22 — V-Zero session closed out; its 2026-11-12 block is missing from the committed log

SessionID: 2026-11-22-voyager-vz9c
HostSession: f0d60e00-e2bc-4470-8696-ee440c30a645
--- SESSION BLOCK ---
Date: 2026-11-22
Machine: Personal MacBook Pro
Surface: Claude Code
Agent: Claude Fable 5.2
Project(s): 26-synapse (visual QA trial); workspace log hygiene
Summary:
  - Late close-out of the 2026-11-12 V-Zero session, asked for by the clean-up session. No new work since its session-end commit `9478d687`; §15 of `07-projects/26-synapse/visual-qa-trial.md` and its artifact-registry entry are on `main`.
  - Found while checking: commit `7e0613c0` (auto-commit, 2026-11-22 23:04 UTC) folded two fragments into `session-log.md` and dropped the two oldest blocks from it, but did not commit `session-log-archive.md`. So on `origin/main` two blocks are in neither file: "2026-11-12 — V-Zero assessed; a grounding pilot for judged visual findings" and "2026-11-12 — Unicron design direction: Industrial Spec, app identities, floating mobile chrome". Both are in the main checkout's uncommitted `06-context/session-log-archive.md` on this machine; `9478d687:06-context/session-log.md` also holds them.
  - This fragment was committed straight onto `origin/main` without a checkout: the sandbox refused to write `.claude/launch.json` when this worktree tried to fast-forward. The worktree stays at `9478d687`.
Next:
  - Commit the main checkout's `06-context/session-log-archive.md` (left alone here: it is another session's uncommitted file). Then check why a scoped auto-commit can stage `session-log.md` without the archive it moved blocks into.
  - Still open from 2026-11-12: `visual-qa.review` does not check that a finding's region contains what the finding describes (PL1 `F14`); Sean's call.
--- END BLOCK ---
