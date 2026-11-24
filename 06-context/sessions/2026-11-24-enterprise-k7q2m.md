### 2026-11-24 — Enterprise PC onboarding: clone, orient, register device

SessionID: 2026-11-24-enterprise-k7q2m
HostSession: 66316364-962d-4869-bac7-e79b6d3a0f69
--- SESSION BLOCK ---
Date: 2026-11-24
Machine: Enterprise PC
Surface: Claude Code
Project(s): workspace (machine onboarding)
Summary: Cloned snds/workspace to ~/Projects/workspace on the Windows desktop; ran the session card by hand (hooks were dead); registered the PC in devices.json.
Decisions:
  - Enterprise is back in the fleet as `enterprise-pc` ("Enterprise PC", windows, home /c/Users/SNDS, identity snds, rule IR4) — landed as eae4eb1b.
Pending resolved:
  - python3 on Windows: Python install manager's python3 now resolves ahead of the WindowsApps placeholder, and PYTHONUTF8=1 is set (Sean applied; the agent was refused the user-env change). Hooks fire.
  - "Enterprise retired" notes: reversed in fact-machine-layer-installs (2026-10-14) and CLAUDE.md.
Next:
  - setup.py's Windows shim writes python3.bat, which bash hooks cannot call by name; prefer the Python install manager's python3.exe (or a bash shim) in the Windows install route.--- END BLOCK ---
