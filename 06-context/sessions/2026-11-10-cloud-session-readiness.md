### 2026-11-10 — Cloud sessions get one agent-neutral path to the full harness

SessionID: 2026-11-10-cloud-session-readiness
--- SESSION BLOCK ---
Date: 2026-11-10
Machine: Cloud or remote container
Surface: Claude Code (cloud session)
Agent: Claude
Project(s): workspace tooling (19-workspace-brain)
Summary:
- **Asked (Sean):** make sure cloud sessions, whatever the agent, model or surface, can get OpenSSH
  installed as part of using the harness, through a trigger path that gives guidance, approvals
  and tooling.
- **Built:** `00-bootstrap/cloud/` holds a needs table (`needs.json`), a tool (`cloud_ready.py`)
  and a guide (`README.md`). The tool reports what a container lacks. With `--apply` it does the
  standing fixes only. It never runs a command taken from the table.
- **Trigger:** the session-start card. In a cloud container with an unmet need its first line names
  the command. On an unknown device it says only Sean sets the cloud marker. A declared device
  sees nothing. No always-loaded file grew: `AGENTS.md` was 48 bytes under its ceiling.
- **Approvals:** three tiers, `standing`, `ask` and `human-only`. Standing so far: OpenSSH (Sean
  named it) and the full git history (the agent's reading of his brief; he confirmed it when he
  approved the pull request).
  Record: [[decision-cloud-session-readiness]].
- **Proved here:** with OpenSSH removed and a shallow copy of the clone, `--apply` ran
  `git fetch --unshallow origin`, `apt-get update -q` and `apt-get install -y -q openssh-client`,
  and both needs were met afterwards.
- **Not proved:** Cursor cloud agents and Codex cloud. The newer git was not tested either: this
  session may not run downloaded code, so that row stays an `ask`.
- **Wired in:** the harness quality chain, the `hooks` diff class and `TestCloudReady`.
- **Same as before on this container:** the harness still shows three checks that need git 2.54.
- **Approved after the build:** Sean approved a setup script on his Default Claude cloud environment.
  It installs OpenSSH when a container is built. It is unproven until a fresh session starts there.
- **Next (Sean's calls):** the same script on any other Claude environment he uses; the setup
  command, with `WS_CLOUD_SESSION=1`, in Cursor's and Codex's environment settings; git 2.54.
--- END BLOCK ---
