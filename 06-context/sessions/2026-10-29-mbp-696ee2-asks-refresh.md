### 2026-10-28/29 — Plan 14 A0–A2, the review refresh after merges, and the automatic re-pin

SessionID: 2026-10-29-mbp-696ee2-asks-refresh
--- SESSION BLOCK ---
Date: 2026-10-28 to 2026-10-29
Machine: Work MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 26-synapse, workspace harness
Summary:
- **Asked:** propose plan 14 (open decisions as asks, not tickets), then build A0–A2, each on its own branch; make every merge end with the project pulled, built and running for review; make re-pinning the hooks autonomous.
- **Done (Synapse):** plan 14 ([snds/synapse#29](https://github.com/snds/synapse/pull/29)); A0, the asks file and `sy asks` ([#30](https://github.com/snds/synapse/pull/30)); A1, the baton's open-asks view ([#31](https://github.com/snds/synapse/pull/31), [snds/workspace#58](https://github.com/snds/workspace/pull/58)); A2, asks in Projects, answering in the app, a decide answer drafting a decisions.md row ([#32](https://github.com/snds/synapse/pull/32), [snds/workspace#59](https://github.com/snds/workspace/pull/59)).
- **Done (workspace):**
  - `09-tools/review-refresh.py` and `02-shared-references/review-recipes.json`: pull, build what changed, reopen the app or restart the server ([#61](https://github.com/snds/workspace/pull/61)).
  - A workspace merge that touched pinned files moves the hook pin through the pinned `pin_lib.py agent-pin`, the merge as Sean's OK ([#63](https://github.com/snds/workspace/pull/63)).
  - Fixed what #61 broke: the session floor over budget and the pin-count test ([#64](https://github.com/snds/workspace/pull/64)); the hook's real entry never started the refresh ([#65](https://github.com/snds/workspace/pull/65)).
  - Pin moved e8ff0ee → 8f555c9 → 84eadfa → f9cc1e4, each by `agent-pin` with Sean's words. Synapse then refreshed on its own after #39 and #40.
- **Lessons:**
  - Wait for CI to finish before merging; #63 was merged in the same command as its checks and went in red.
  - Test the entry point hosts actually run (`_hook_main`), not only the inner function; the self-tests passed while no merge ever started a refresh.
  - The old pin decides which files the new pin copies, so a file newly added to `PINNED_PATHS` joins one pin later.
  - Re-pin with `agent-pin` and Sean's words, never hand him `--install-pin`; it needs the sandbox off, because three profile checks use `ps`.
  - Every session loads user-preferences.md in full, so a new rule there must fit the session floor budget.
- **Next:** a merge made on the GitHub site or another device still needs an agent to run the refresh. Main's employer-substance scan was failing on 2026-10-29; it didn't come from this session.
--- END BLOCK ---
