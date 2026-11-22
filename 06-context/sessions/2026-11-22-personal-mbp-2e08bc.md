### 2026-11-22 — Stage L device checks, decisions and fixes with Sean

SessionID: 2026-11-22-personal-mbp-2e08bc
HostSession: 44b23da0-30d4-4ab4-a923-6cdc2f7b5a47
--- SESSION BLOCK ---
Date: 2026-11-16 to 2026-11-22
Machine: Personal MacBook Pro
Surface: Claude Code (desktop app)
Agent: Claude Opus 5.5
Project(s): 26-synapse
Summary: Worked through Stage L's list for Sean (#ask-stage-l-yours) step by step, fixing what the checks found.
Done:
  - Item 1: Codex and Cursor hooks pass on all apps. Fixes: hook fallback to the workspace for chats outside a repo (#216); the workspace doctor keeps sy blocks and sy hook entries (workspace 76d2b69c, aad98a8b, b3d40d25).
  - Item 2: the ui role is registered; signed updates carry registrations forward (#230).
  - X15d passed on Unraid: relay port moved to 18787 (#218); Local Network permission fixed (#222, #223, #226); home-server linking is automatic (look_for_home every 5 minutes).
  - X16: Sean timed the old wizard at 6:31; fixes merged (#231); "New workspace" opens the interview (#237). The interview still needs timing.
  - X15f deferred until the iPhone Duo and the desktop reformat.
  - Shell spacing fixed (unicron#103, synapse#224); title-bar double-click follows the macOS setting.
  - Decisions recorded and built: D273 (bundled matching model, opt-in local writing model), D275 (licenses), D276 (six questions).
  - linear-sy path fixed in Claude Code, Cursor and Codex settings.
  - CI: #247 and #240 name-ledger fixes; #249 (symlink test Unix-only, nightly Windows) merged; #247 moved Remedies onto Unicron Progress for the dsa ratchet, then merged on green per Sean.
Next:
  - Sean: time the interview (X16); try the agent sign-in dialog (#247 merged); X15a after the relay has its https address; X15e server run; L7.5 trial.
  - #240 conflicts with #234 (warpcore-server.pub deleted on one side, changed on the other); left for its owning session.
Evidence:
  - #247, #249 merged with checks green @ github.com/snds/synapse — verified
--- END BLOCK ---
