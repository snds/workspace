# Session Log — Archive

_Older session blocks, moved out of session-log.md to keep the live log token-cheap. Newest archived first._

## Session Entries

### 2026-11-18…20 — Synapse signed rebuild: pin unblocked, Admin carry, launch-agent restart

SessionID: 2026-11-22-voyager-rr230s
HostSession: fbcc3405-699e-4f26-98ea-b4f5da7883cd
--- SESSION BLOCK ---
Date: 2026-11-18 to 2026-11-20 (closed 2026-11-22)
Machine: Personal MacBook Pro
Surface: Claude Code (side session of Synapse agent integration and harness management)
Agent: Claude Opus 5.5
Project(s): 26-synapse; workspace review-refresh
Summary:
- Why the post-merge rebuild never signed or staged Synapse: the hook's pinned review-refresh was stuck on the Nov 6 recipe. The pin refused to move because `review-refresh.py --self-test` failed on every Mac (a /tmp vs /private/tmp path comparison). Fixed in `93e506d2`.
- Recipe: the restart step now carries the installed Synapse Access.app's Admin registration forward with `--next` before replacing it (`d56654ba`).
- snds/synapse#230 merged (`af0225b`): `sy-access autostart on` waits for the bootout, retries the bootstrap up to 5 times, and logs which try loaded it (fixes "Bootstrap failed: 5").
- Pin moved on Sean's OK to `37be0a36`. Rebuild at af0225b verified on the Mac (2026-11-20 19:03): signed, Ui and Admin carried, launchd reloaded on the first try, app staged.
Open:
- Sean presses Restart to update in Synapse (⌘K) to take the staged build; then check it runs from ~/Applications. Not confirmed in this session.
- The access bundle's provisioning profile expires 2026-11-24; renew it in Xcode or the signed access bundle stops building.
- The post-merge rebuild skips the Synapse checkout whenever it isn't on main ("left alone").
Date: 2026-10-15
Machine: cloud VM (Claude Code on the web)
Surface: Claude Code (cloud session)
Agent: Claude Opus 5.5, then Claude Fable 5.1 after a mid-session model switch
Project(s): 28-lockdown (new)
Summary: Sean asked for a feature-for-feature replication plan for 1Password, Bitwarden, Proton Pass, and Vaultwarden, plus Apple Passwords and other ecosystems, with the extra idea of signing in through vendors' own systems (Steam QR, Adobe, Battle.net). Ran four parallel research agents, then a verify-and-synthesise workflow: three gap sweeps (missed competitors, novel features, more login bridges), eight skeptical fact-checkers over 45 claims, a 201-feature matrix across 9 products, an 11,600-word brief, and a critic pass that reconciled both against the fact-check. Built a report page with a filterable matrix and published it (https://claude.ai/artifact/PT8FzNxTVLzrUr3AdVWHry). Pushed the research as the first commit on snds/lockdown main (e6d9248; the repo was empty, so no PR). Scaffolded 07-projects/28-lockdown (28 because 27 is the machine-local unraidTheme) and registered it in project-context, project-registry, _PROJECTS, and .gitignore.
Key findings: being an OS passkey provider gives cross-device QR sign-in for free on iOS (Apple staff confirmed) and on Android 14+; Steam QR approval is feasible via a tolerated reverse-engineered protocol and only authenticator removal costs the 15-day hold; Battle.net and Adobe should use passkeys; TV device-code activation (RFC 8628) is the legitimate generalisation; the security bar is the ETH Zurich hostile-server model.
Corrections from the fact-check: Proton Pass SSH agent has shipped; Apple's AI password change slipped past iOS 27.0; 1Password Mac AutoFill is GA since 2026-08-11; Windows passkey plug-ins were announced for 1Password and Bitwarden the same day.
Open: Sean's three decisions (positioning, Steam bridge, team size). close-out-dispatch found no command hub for this prompt (SKIP, not verified).
--- END BLOCK ---

### 2026-10-14 — Doctor fixes, /optimize audit applied, trigger review

SessionID: 2026-10-14-work-optrev
HostSession: 3931acbb-a691-4c1f-b44a-eab73c9a54ee
--- SESSION BLOCK ---
Date: 2026-10-14
Machine: Work MacBook Pro
Surface: Claude Code
Agent: Claude Opus 5.5
Project(s): 19-workspace-brain (workspace infrastructure); pending lines for 13-legion, 24-vale, 25-fontface
Summary: Verified Sean's pin / git-hooks / overlay v6 install, fixed two doctor gaps, ran /optimize (53 findings), applied every fix through five parallel passes, then narrowed 22 bare-word triggers. Enterprise is active again.
Artifacts:
  - d3c4788 — doctor: the session-start hook heals from workspace sessions; `--check` splits no-login / API-unreachable / refused-token
  - a799ef7 + 0e02416 — routing: filler-phrase lint in every source; 25 bare-word triggers narrowed; 119/119 routing cases
  - 2e655db — /optimize audit-log entry (P0 4 · P1 22 · P2 27)
  - d47c37f, 28d0e7b, 2f149d9, af219b4, 1108a00 — all audit fixes (routing + skill merges, contract shrink, maps, tools, context)
  - 06-context/memory/fact-claude-code-sandbox-limits.md — sandbox blocks api.github.com, ps, xcrun cache
  - 07-projects/19-workspace-brain/notes/zero-vector-rollout-checklist.md — exported from the claude.ai artifact
Decisions:
  - Enterprise (Sean's personal Windows desktop) is back in use; every Windows / Enterprise mention stays (Sean).
  - Merging the two mechanization branches stays Sean's call (^pc-51).
  - MEMORY.md stays on-demand; adding it to the start read breaks the 17,000 session-floor budget.
  - The employer-substance baseline pools session-log.md + session-log-archive.md, so compaction cannot trip H25.
Evidence:
  - Install round + re-pin `1108a00` + doctor heal @ ~/.config/snds-workspace and ~/.claude (`workspace-doctor.sh --check`) — verified
  - Full harness @ `workspace-harness.py` outside the sandbox — verified (PASS, 0 failing)
  - Workspace pushes @ github.com/snds/workspace (main...origin/main; pre-push gate green) — verified
Pending added:
  - ^pc-51 merge the mechanization branches; ^pc-52 save PlanetCompiler phase 6; ^pc-53 Enterprise machine layer; ^pc-54 DSDS 0.20 → 0.22
Pending resolved:
  - ^pc-16 superseded; ^pc-04 pruned (SEA-11 closed); ^pc-12(d) Meridian collapse
Project status changes:
  - Enterprise PC: retired → active (machine layer not installed)
  - 04-unraidTheme → 27-unraidTheme (machine-local)
Next:
  - Sean: rebase + merge `worktree-b-fixes-b1-b10` and merge `claude/kind-diffie-41820e`, then re-pin (^pc-51)
  - Sean: one Centric push from Claude closes ^pc-50 + ^pc-09; DSDS decision (^pc-54); Enterprise install route (^pc-53)
  - Open Agent Engine filing skipped: the personal Linear lane MCP did not connect this session; ^pc-51–^pc-54 have no issues yet
--- END BLOCK ---


### 2026-11-21 — Synapse L6.13: agent sign-in paths built (merged #247)

SessionID: 2026-11-22-voyager-l613s
HostSession: 5a0b10b5-efa5-4389-a4ba-0400500a871b
--- SESSION BLOCK ---
Date: 2026-11-21 (closed 2026-11-22)
Machine: Personal MacBook Pro
Surface: Claude Code (desktop app; side session of the L6.11 designs session)
Agent: Claude Opus 5.5
Project(s): 26-synapse
Summary: Built the agent sign-in paths (D274, L6.13; designs SY-96 to SY-99, SY-105 to SY-107) in snds/synapse#247. New bridge kinds: Cursor CLI (program `agent`, old name `cursor-agent`), Gemini CLI, Copilot CLI, each with fixture and LS9 canary tests. `bridge::signin` runs the four steps. The account is saved only after a real headless test run writes a suggestion. Not installed shows the install command; a failure saves nothing. Writer-order hook: `signin::writers` / `signin::choose` and `bridge_writers`. App: four-step Connect dialog, Settings › Connections › Agent sign-ins, and Sign in on the first-run agents step.
Decisions: none new. Differences from the designs, from vendor docs:
  - Cursor's program is now `agent`, and it has no documented sign-in folder.
  - Gemini CLI has no scriptable sign-in (the person runs `gemini` in a terminal), and its Google sign-in moved to Antigravity CLI for free and Pro users in June 2026.
  - Copilot CLI has no status command.
Next actions:
  - Capture one real run of Cursor CLI, Gemini CLI and Copilot CLI, and pin each fixture to it. The current fixtures follow the docs; Copilot's output isn't documented at all.
  - Check on a real install whether two Copilot accounts share one keychain entry.
  - Look at the dialog in the app; it wasn't viewed during the build.
Evidence:
  - PR merged @ snds/synapse#247 — verified (gh pr view: MERGED)
--- END BLOCK ---

### 2026-11-22 — Synapse L6.11 designs, L6.13 sign-in paths, Unicron F19/F20, L6.12 plan and merges

SessionID: 2026-11-22-voyager-l611x
HostSession: 41f7b622-89de-46fa-a9db-dd77709d2ce6
--- SESSION BLOCK ---
Date: 2026-11-20 to 2026-11-22
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5.5
Project(s): 26-synapse, 29-unicron
Summary:
  - L6.11 (D273) designs drawn and signed off by Sean (2026-11-20): SY-89 writing-model offer, SY-92 downloading/ready, SY-93 Your apps on a small Mac (folded into SY-81), SY-94 Set up your agents, SY-95 removal notice; Stage L Figma `jXXqmUoZj53qcoYZEqMdrz` page 08, graphite + stone, notes. Docs: snds/synapse#232 (merged).
  - Sean's answers recorded as D274 (snds/synapse#235, merged): writers = local model → any connected agent app via its own sign-in → matching only; blank/personas stay in /start (SY-94 built); L6.12 plan approved; new item L6.13.
  - L6.13 sign-in paths drawn and signed off (2026-11-20): page `08b Agent sign-in paths`, SY-96 Claude Code, SY-97 Codex, SY-98 Cursor, SY-99 Gemini CLI, SY-105 Copilot CLI (4 steps each), SY-106 not installed, SY-107 sign-in failed; 22 local dialog bodies on page 01.
  - Unicron library `nmLJwY8cugquuZqs8xyZr9`: F19 List Row Show status/badge/action (message rows: action beside body), F20 Icon/information as Banner Info's icon, new `size/icon` (20) bound on all 77 Carbon icons. Sean published; SY-93/94/95 now use them. Code already matched; snds/unicron#105 (test pinning trailing order) merged.
  - Workspace: `09-tools/figma-bind-probe.py` accepts a system's `size/*` height tokens (337bfa2a).
  - L6.12 build via side sessions, all merged: snds/synapse#238 (sy-models: download, pin, lifecycle), #243 (bundled matching model), #247 (agent sign-in paths; merged by the parent session).
  - Mistake: #238 was merged before its Linux check finished (`gh pr merge --auto` merges at once when the repo has auto-merge off); its check passed afterwards, main fine. Rule kept: watch the run, then merge.
Pending:
  - L6.12 remaining: local writing model (llama.cpp, needs the `models-v1` release asset and real SHA-256), interview screens SY-89/92/93/94/95 in the app, overlap moved onto the model, CI tests with model present/absent on macOS/Windows/Linux.
  - Cursor/Gemini/Copilot sign-in steps were drawn from vendor docs; confirm against the real CLIs.
Evidence:
  - #232, #235, #238, #243, #247 merged @ github.com/snds/synapse — verified (gh pr view); #238 CI green after merge (run 44925796461) — verified
  - Unicron F19/F20 published and used on SY-93/94/95 @ Figma jXXqmUoZj53qcoYZEqMdrz — verified (screenshots)
--- END BLOCK ---

### 2026-11-20 — Synapse L6.12 PR1: sy-models, the local model files (merged #238)

SessionID: 2026-11-20-voyager-l612a
HostSession: 66b872fd-5f00-4991-acdb-1d809d5c4e86
--- SESSION BLOCK ---
Date: 2026-11-20 (closed 2026-11-22)
Machine: Personal MacBook Pro
Surface: Claude Code (desktop app; side session of the L6.11 designs session)
Agent: Claude Opus 5.5
Project(s): 26-synapse
Summary: Built PR 1 of Stage L item L6.12 in snds/synapse: new crate `crates/sy-models` owns the opt-in writing model's file (D273 §2/§4, D274 §4). It has a resource check (offered at 8 GB memory and the model's size plus 2 GB free disk), `models/` in the app data folder with `state.json`, a pinned download (https only, resumed with Range, SHA-256 checked, renamed into place; a wrong hash deletes the file), and the removal rules (interview done and an agent app ran a session, or 30 days unused) with the SY-95 notice text. 24 tests against a local server, no network; added to CI's checks job. A follow-up commit renamed a test that had the product name in it and refreshed the name ledger.
Decisions: none new (built to D273 and D274 as approved).
Next actions:
  - Publish the `models-v1` release asset and set `WRITER_SHA256` and `WRITER_SIZE` in `crates/sy-models/src/spec.rs`; until then the download refuses the writer.
Evidence:
  - PR merged @ snds/synapse#238 (merged 2026-11-21) — verified
--- END BLOCK ---


### 2026-11-20 — Synapse L6.12 PR2: the bundled matching model (merged #243)

SessionID: 2026-11-20-voyager-l612e
HostSession: b33ef873-5ed3-48a7-b4dc-9136412f11b0
--- SESSION BLOCK ---
Date: 2026-11-20 (closed 2026-11-22)
Machine: Personal MacBook Pro
Surface: Claude Code (desktop app; side session of the L6.11 designs session)
Agent: Claude Opus 5.5
Project(s): 26-synapse
Summary: Built PR 2 of Stage L item L6.12 in snds/synapse: the bundled matching model (D273 §1, D274 §4). New crate `crates/sy-embed` runs all-MiniLM-L6-v2 through candle (mean pooling, length one, f16 weights about 45 MB). The files are not in git: `sy-embed-fetch` downloads them from one pinned address (for now Hugging Face at commit 1110a243, not yet a snds/synapse release asset), checks each SHA-256 and writes them to the user cache; the app's build copies them into its resources. The interview's step now carries `suggested` (SY-92 "Suggested so far"): Synapse's own defaults only (D252), ranked by the model, else by the script's keywords; `interview_next` takes the answer being typed as `draft`. Tested with the model present and absent; clippy clean. Later the same PR got current main merged in and the name ledger refreshed (it failed CI on new prose mentions of the app's name).
Decisions: none new (built to D273 and D274 as approved).
Next actions:
  - Move the model's download address to a release asset in snds/synapse (only `SOURCE_BASE` and `SOURCE` in `crates/sy-embed/src/pin.rs` change).
  - Add the model's Apache-2.0 notice to the app's third-party notices.
  - Later L6.12 PRs: overlap's embedding signal moves to `sy_embed::shared()`; the SY-92 screen shows the list.
  - Not tested: Windows, Linux, a full `tauri build` bundle; CI skips the model tests until it fetches the model.
Evidence:
  - PR merged with green checks @ snds/synapse#243 (merge 91b04f30, merged 2026-11-21; Checks (Linux) and image SUCCESS) — verified
--- END BLOCK ---


### 2026-11-22 — Synapse: D276 built; routing suite in Health's one scan; preferences dialog reworked

SessionID: 2026-11-22-voyager-d276b
HostSession: e0042225-cb10-4b26-ad02-66f1f6e8f038
--- SESSION BLOCK ---
Date: 2026-11-20 to 2026-11-22
Machine: Personal MacBook Pro
Surface: Claude Code (desktop app, side session)
Agent: Claude Opus 5.5
Project(s): 26-synapse
Summary:
  - D276 (1) built: batons are a narrow LS7 exception. The clean-up scan's baton fix may write a project's SESSION-STATE.md, history/YYYY-MM.md and history/README.md only, and only when the text moves word for word (sy_write::baton_fix::moves_only). Checked at save and at apply (snds/synapse#241).
  - D276 (6) built: Health runs the full routing suite on demand and nightly, with metric 21; a workspace's CI runs `sy routing test --no-directions` (plan 11 §10) (snds/synapse#242). D276 status set to built (snds/synapse#244).
  - Sean (2026-11-21): the routing suite belongs in Health's single scan, with decisions surfaced CleanMyMac-style. "Check again" now runs it; routing failures are `decide` issues, never agent edits (snds/synapse#245).
  - Sean (2026-11-21): the preferences dialog read as if accepting would switch the app to German, couldn't be closed, and couldn't be set per setting. Reworked: per-setting switches start off, the button names what it does, Esc/close keeps the app's settings, and `prefs_choose` takes {choice:"pick", take} (snds/synapse#246). The a11y walk was updated to the new button.
Decisions:
  - Handoff writes stay unfenced: a person's reviewed click via baton::set_fields, not Synapse's own write (own-harness.md).
Next:
  - Health has no visible progress while the routing suite runs (~16 s debug on Sean's workspace); consider a "Checking routing…" state.
Evidence:
  - #241, #242, #244, #245, #246 merged with Checks (Linux) pass @ snds/synapse — verified
--- END BLOCK ---


### 2026-11-21 — Warpcore: agent surfaces teardown and direction

SessionID: 2026-11-21-personal-mbp-mcp-f6cadd
--- SESSION BLOCK ---
Date: 2026-11-21
Machine: Personal MacBook Pro
Surface: local-agent-mode-workspace-mcp 1.0.0 via workspace-mcp (claude-code)
Agent: Claude Opus 5.5 · Claude Code desktop · Personal MBP · claude-code · Personal MacBook Pro
Project(s): 32-warpcore, 26-synapse
Summary: Tore down 39 agent chat surfaces with REA (static analysis of shipped apps), plus source and docs. Built a 264-feature map, 36 persona journeys (P1–P3 × 12), the design core, the Synapse boundary spec, architecture option F, a plugin and extensibility model, and Linear-mirror project tracking. Published as a private artifact (https://claude.ai/artifact/BMizX9h9tcCQcbPJmkDhHF) with visual summaries per tab. Files are in warpcore docs/research/2026-11-21-agent-surfaces/ (PR pending). Sean set four directions: Warpcore coordinates and Synapse is the headless brain; the project is the hub, and projects can be linked; conversations live outside projects, and the system suggests moving project-like ones into a project, hands the context to the project chat, and archives the original; modularity, with plugins as their own layer. Added the standing preference "Concepts people can latch onto". Fixed a latent leak: Obsidian Copilot chats and memory are now git-ignored in the public workspace repo.
Next: Sean decides K1–K4 (coordinator/brain split, Warpcore D1 flip, context claims, Synapse.app screens). Then: fix the sy-access registration for linear-sy; split sy-hub (M1); first five build items (projects as the root, states and recaps, conversations with sources, Workers view and import, Linear mirror v1). Update Synapse plan 18 §2 and the competitive review once K1 is confirmed.
--- END BLOCK ---

### 2026-11-20 — Codex start hook reaches the model (Codex chats open LOADED)

SessionID: 2026-11-20-voyager-cx7h2q
HostSession: 92755378-f94f-48b3-8e17-a081eee6b112
--- SESSION BLOCK ---
Date: 2026-11-20
Machine: Personal MacBook Pro
Surface: Claude Code
Project(s): 19-workspace-brain (doctor / shims), side session of the 2026-11-18 Synapse device check
Summary: Codex chats opened [workspace: UNREACHABLE] because Codex 0.170.0 parses hook stdout that starts with [ or { as JSON and drops it on failure; the orphan ~/.codex/hooks/workspace-sessionstart.sh printed "[ws-bootstrap:…]". Fixed through the doctor and verified live.
Artifacts:
  - 02-shared-references/surfaces.json — codex dialect is hookSpecificOutput JSON (format codex-hooks); ws-boot-codex start hook replaces the sweep-only entry; codex-user output retires the orphan start/reassert entries and the old sweep; snds-plugin no longer lists codex
  - 00-bootstrap/doctor/merge_settings.py + installers.py — merge-hook-entries honours an output's retires list (Synapse and hand-added entries stay; uninstall byte-exact); new installer test
  - 00-bootstrap/doctor/render_shims.py — --list forwards retires (caught by an install --plan dry run)
  - 09-tools/ws_hook.py + codex golden — render takes the event name from the dialect's format; a card starting with [ must be valid JSON
  - 08-knowledge/engineering/claude-code-hooks-contract.md — rule #7: the Codex [/{ rule and how to debug (codex debug app-server send-message-v2, hook/completed)
Decisions:
  - Codex gets JSON additionalContext, never bare text: the card's first line can be [workspace: …] on a quiet day
  - Claude's dist/workspace-sessionstart.sh left unchanged; the plugin/Codex overlap is resolved in the table (snds-plugin not loaded by Codex: absent from its plugin cache and hook runs)
Evidence:
  - cause @ Codex app-server hook/completed (session-start:2:~/.codex/hooks.json Failed, "hook returned invalid session start JSON output") — verified
  - fix @ commits 88fddd09, 250e6b61 on origin/main — verified
  - live @ new Codex desktop chat in a scratch folder after Sean's --install-pin and --install-shims=codex — verified (Sean, 2026-11-20)
  - workspace-harness.py @ 2 failing gates (externals.py npm cases; one wall-guard HOME-cache case run outside the sandbox) — unverified as environmental, not caused by this change
Next:
  - ~/.codex/hooks/workspace-audit.sh (Codex SessionEnd) is still an orphan the doctor does not manage; decide whether to bring it under surfaces.json or retire it
  - Look into externals.py's 6 failing npm self-test cases
--- END BLOCK ---

### 2026-11-12 — Spacebot and Spacedrive review; checkpoints and compactor approved

SessionID: 2026-11-12-voyager-sb7k2q
HostSession: e6343bf5-7b94-499f-be5c-6473e0e5cb4c
--- SESSION BLOCK ---
Date: 2026-11-12 (closed 2026-11-17)
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Agent: Claude Fable 5.2
Project(s): 26-synapse, 32-warpcore
Summary: Sean asked how to fit Spacebot and Spacedrive (both spacedriveapp, read on the web, not run) into Synapse and Warpcore. Answer: take Spacebot's ideas, not its code (its FSL licence bars use in a product like Synapse; it doesn't drive Claude Code or Codex); park Spacedrive (pre-beta, no iPhone app, sync faults, and it cuts across "git is the sync layer"). Review: 07-projects/26-synapse/notes/spacebot-spacedrive-review_2026-11-12.md.
Decisions: Synapse D212–D215, session checkpoints around compaction, approved ("Approve C1–C4") and merged into plan 13 by snds/synapse#111. Warpcore D13, a chat compactor, a task outcome rule and a status block, approved ("go with your suggestions for Q1–Q4"), recorded in 07-projects/32-warpcore/README.md.
Evidence:
  - Plan 13 checkpoints merged @ snds/synapse#111 (state merged, 1 check passing; commit a1e42da on origin/main) — verified
  - Workspace commits c2d3932d, 04986354, abd460a9 @ origin/main of snds/workspace — verified
Not built: both are plans only. D13 was written from Warpcore's baton, not its code (no checkout on this Mac); Warpcore's own session checks it against apps/api/src/engines/ first. Its tracker page and Linear were not updated (linear-sy failed to connect).
Open: asks a-spacedrive-recheck (wait) and a-spacebot-pilot (decide) in 07-projects/26-synapse/asks.md.
Learned: a new git worktree of a personal repo is blocked by ws-lanes / ws-claude-wall until Sean runs profile_resolve.py scan in macOS Terminal. scripts/name-ledger.py --vault --write pulls every workspace mention into the repo's ledger; use the repo-only form for a repo-only change. workspace-harness.py and check-secrets.py can't run in a sandboxed session that is denied the employer project folders.
Next: Synapse session builds the checkpoint file format and facts half in Stage W1. Warpcore session checks D13 against the engine code, then adds tracker items.
--- END BLOCK ---

### 2026-11-14 — Unicron 1.0 built from the 2026-11 direction; four app rebuilds started, then stopped on the spend limit

SessionID: 2026-11-13-cloud-keen-ritchie-q2hgb2
--- SESSION BLOCK ---
Date: 2026-11-13 to 2026-11-14 (UTC)
Agent: Claude Fable 5.2 (part of the run on Claude Opus 5.5) · Claude Code (cloud) · cloud VM
Machine: cloud VM
Surface: Claude Code (cloud), started from the iPhone app
Project(s): 29-unicron, 24-vale, 26-synapse, 28-lockdown, 32-warpcore
Summary: Sean asked for every change from the 2026-11 design exercise to be made in Unicron, and for
Vale, Warpcore, Synapse and Lockdown to be rebuilt on it (drawn and undrawn areas, phone and desktop,
graphite and stone), autonomously. Done: discovery of Figma and the five codebases; two build
contracts and a cross-app decisions file; undrawn-area briefs for all four apps, critiqued and
revised; Unicron 1.0 in two rounds plus 20 late parts, six independent reviewers (24 must-fix and 43
should-fix, all fixed), docs, migration guide, changeset, a clean-copy consumer test; pre-release 2.
snds/unicron#96 is green and ready for review. App groundwork and plans for all four; Vale and
Synapse moved onto Unicron 1.0 (old layouts). Not done: every redesigned app screen. The account's
monthly spend limit stopped all four app runs at about 11:50 UTC on 2026-11-14 (session cost about
$1,582); Warpcore and Lockdown were cut off mid-step and their partial work is saved as patches.
Decisions: the orchestrator settled 27 cross-app conflicts (cross-app-decisions.md) and did not
switch models after the spend limit, because that is Sean's money.
Open for Sean: how to pay for the rest; Lockdown's SQLite advisory (RUSTSEC-2026-0459, lockdown#62);
115 Unicron questions (unicron-questions-for-sean.md); the questions in each app brief.
Pointers: 07-projects/29-unicron/impl-2026-11/STATUS.md (state and how to resume), orchestration/
(scripts, plans, hand-offs, patches). PRs: unicron#96, warpcore#2, Vale#79, lockdown#62, synapse#112.
--- END BLOCK ---

### 2026-11-12 — Motion pack digested for Unicron and CDS

SessionID: 2026-11-12-voyager-m7k2qd
HostSession: d0f44114-cbc5-4c6c-9fe9-485b880c92a1
--- SESSION BLOCK ---
Date: 2026-11-12
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Agent: Claude Fable 5.2
Project(s): 29-unicron, CDS (plan prompt only), workspace knowledge
Summary: Read Sean's purchased UI motion pack (75 sets, 450 animations, 3 screen recipes) and reduced it to a design-system vocabulary: tokens, thirteen primitives, component motion contracts, flow patterns. Wrote plan prompts for the Unicron and CDS sessions.
Artifacts:
  - 08-knowledge/design/ui-motion-pack-for-design-systems.md — synthesis: measured easing, duration, spring, stagger values; Core / Expressive / Showcase split; component map; gaps; fit; licence rules
  - 07-projects/29-unicron/motion-plan-prompts-2026-11-12.md — plan prompts for Unicron and CDS
Decisions:
  - Pack text and demo code never enter a repo (licence; snds/unicron is public); only derived values and our own wording
  - Pack's common spring (about 20% overshoot) is expressive only; system defaults use the settle or firm families
  - CDS prompt is self-contained and names no pack files (employer boundary)
Pending added:
  - Sean: confirm on the Gumroad receipt whether the licence covers employer use before sending the CDS prompt
  - Harness reds seen on Personal MBP, not from this session's files: web_pack 4,939 over 4,700 budget; externals.py self-test (6 npm cases, sandbox likely); test-validators.py (2 failures, 1 error, not traced)
Next:
  - Merge branch claude/motion-design-library-review-d3a546, then send the Unicron prompt (it reads the synthesis by path)
  - Send the CDS prompt after the licence check
  - Demos were read as code, not watched; watch the Core picks before fixing token values
--- END BLOCK ---


### 2026-11-12 — V-Zero assessed; a grounding pilot for judged visual findings

SessionID: 2026-11-12-voyager-vz7k
HostSession: f0d60e00-e2bc-4470-8696-ee440c30a645
--- SESSION BLOCK ---
Date: 2026-11-12
Machine: Personal MacBook Pro
Surface: Claude Code
Agent: Claude Fable 5.2
Project(s): 26-synapse (visual QA trial); workspace git reconcile
Summary:
  - Sean asked whether [V-Zero](https://github.com/eVI-group-SCU/V-Zero) can be used in the harness. It cannot: it is a GPU training recipe for vision models, not a tool. Its one transferable idea is the contrastive check: a claim should hold on the relevant crop and fail on an irrelevant one.
  - That idea fits one gap: findings a model judges by eye (step 4 of the context-bound review), which nothing tests for being tied to the region they name.
  - Ran a pilot on round 3's five evidence folders: 33 localised visual findings, four blind crops each, 131 judgments by eight fresh agents. Controls held (0 of 33 swapped claims confirmed). 26 grounded, 5 not judgeable from one crop, 1 band that continues past its region, 1 wrong region (PL1 `F14`), none invented.
  - Reconciled local `main` with `origin/main` after they diverged (four conflicts resolved in this worktree; another session finished the pull in the main checkout with an identical result).
Artifacts:
  - 07-projects/26-synapse/visual-qa-trial.md — §15, the grounding pilot: method, controls, results, limits, verdict
Decisions:
  - No `vqa ground` command and no new `visual-qa.review` check for now: the check is sound, and round 3 did not need it (the test was set before the run).
  - A black image is no control for an absence claim; use the same region where the element is present.
Pending added:
  - `visual-qa.review` does not check that a finding's region contains what the finding describes (PL1 `F14`); a candidate for a later gate version, Sean's call.
Next:
  - Re-run the grounding pilot only if a later calibration round shows findings Sean judges to be invented; use two model families and paired crops for the one-in-six a single crop cannot carry.
  - The Synapse baton was left as it is (11.9 KB, at the 12 KB limit, and its Live handoff belongs to plan 16); §15 of the trial document is the record.
  - Open Engine: nothing filed; the personal lane is not registered on this machine and the Linear server did not connect.
--- END BLOCK ---

### 2026-11-12 — Unicron design direction: Industrial Spec, app identities, floating mobile chrome

SessionID: 2026-11-12-cloud-unicron-design-direction
--- SESSION BLOCK ---
Date: 2026-11-12
Machine: Cloud or remote container
Surface: Claude Code (cloud session)
Agent: Claude Opus 5.5
Project(s): 29-unicron (with 24-vale, 26-synapse, 28-lockdown, 32-warpcore)
Summary:
- **Asked:** a new visual direction for Unicron, then app identities, Figma variables, components, mobile chrome, gestures, and a full screen refactor of all four apps.
- **Decided (Sean):** Industrial Spec look; real data in UI; one color system tinted by each app's primary; Carbon icons at 20/16; Apple's floating tab bar UX without Liquid Glass; icon-only mobile tabs with search left and create right; every floating control 48 tall; letter placeholder for app marks; a Warpcore chat workspace with a collapsible context panel.
- **Built:** Figma variables (theme with 8 modes, space, size), 23 type roles, 27 components, 51 icons, 138 graphite screens on per-app pages. Record: `07-projects/29-unicron/design-direction-2026-11.md`.
- **Also built:** stone (light) copies of all 138 screens; a `surface/scrim` role for full-screen scrims.
- **Tested:** run 01 of the visual validation plan on all 276 screens. Results and 14 ranked fixes are in the plan's "Run 01" tab. Opaque scrims fixed during the run.
- **Run 02:** List Row now on the 4 px grid, and selected rows are soft. Baselines are still off because of type-role metrics, so Sean decides between options A, B and C.
- **Run 03:** all fixes made, with option A taken. Signal and aesthetic pass; structure at 88% against a 98% bar.
- **Next:** the off-grid text tail (Nav Item, desktop Field Row, Chat Message), 3 focal-tie screens, and Sean's call on the proposed plan changes.


### 2026-11-11 — Visual QA `visual_diff` is calibrated on planted defects and says what a quiet result means

SessionID: 2026-11-11-cloud-visual-diff-calibrated
--- SESSION BLOCK ---
Date: 2026-11-11
Machine: Cloud or remote container
Surface: Claude Code (cloud session)
Agent: Claude
Project(s): workspace tooling (19-workspace-brain)
Summary:
- **Asked:** make `visual_diff` in `03-skills/visual-qa-toolkit/` honest. Either calibrate it
  against planted defects, or relabel it so "no findings" cannot be read as "matches". Sibling of
  the `reference_match` fix ([snds/workspace#105](https://github.com/snds/workspace/pull/105)).
- **Reproduced first:** the brief's table matched exactly on the prove engine's calibration
  scene. The old rule raised 22 findings on the harmless noise frame and none on two planted
  defects (the header fill shift and the banding).
- **Chose: calibrate.** New script `scripts/calibrate_visual_diff.py` renders the engine's scene
  and fails when a planted defect yields no diff region or a noise frame yields one. It runs every
  shipped config, takes `--config` for a project config, and runs in CI
  (`validator-fixtures.yml`, new job `visual-diff-calibration`).
- **The rule now has two tests that share one threshold.** Local average: a blurred average of a
  color channel moves by more than the threshold. Single pixel: a pixel moves by more than the
  threshold and by more than half the local contrast. Anti-aliasing passes neither.
- **Why two tests (the lesson):** a first rule with only the single-pixel test passed the scene
  with no misses and no false fires. On a real browser page it then missed a page-wide text
  color change (`#333` to `#555`) that the old rule had caught. The scene has no text. The
  local-average test closes that. Each test now has a planted case that only it catches, so
  neither can be removed unnoticed. Recorded as claim 7 in
  `08-knowledge/cross-domain/measured-visual-verdicts.md`.
- **Measured after the change:** all eight planted defects listed and four noise frames quiet,
  under all three shipped configs. On the real page (24 planted design changes): 19 listed, where
  the old rule listed 13. The five not listed are all under the stated floor: a 5-level card
  tint, a 3-level page background change, a card radius going 8 px to 4 px, a faint shadow, and
  small text changing by 8 levels.
- **Config keys:** `ssim_threshold` retired (global SSIM stays as a number; a config that still
  sets it gets a low-severity note). `pixel_diff_threshold` now means levels on the worst color
  channel, and its shipped values dropped (default 25 to 8, centric 20 to 6, legion 30 to 10).
  New keys `edge_tolerance` and `local_average_px`.
- **Behavior change to know:** every listed region is now high severity, so a suite run with a
  reference exits 1 when any region is listed. Before, severity came from local SSIM, which reads
  a flat color shift as about 1.0. Exit 0 means no region above the floor, not "matches". The
  report summary says so on every run and points to `vqa prove`.
- **Docs:** `SKILL.md` (description, check table, new calibration section, exit codes, honest
  limits, file layout) and `README.md` (check table, calibration section with one evidence image,
  exit codes, limits).
- **Open for Sean:** `min_region_area` (200 by default) was a noise filter for the old rule. The
  noise frames now produce zero pixels at any area, so it could drop. At 100 the 8 px to 4 px
  radius change is listed. I left it alone: one page is not a basis for a shipped value.
- **Found beside it, not changed:** `state_comparison` also rests on pairwise SSIM and has no
  calibration. Four other skills describe `visual_diff` as "SSIM + pixel diff" in one-line tables
  (`lead-visual-qa`, `visual-qa-ui-design`, `visual-qa-usability`, `visual-qa-type`). The Omni
  context file points at `02-skills/visual-qa-toolkit/`, a path that no longer exists.
--- END BLOCK ---

### 2026-11-11 — Render QA `reference_match` stops printing "Match OK": it reports distances only

SessionID: 2026-11-11-cloud-reference-match-distances
--- SESSION BLOCK ---
Date: 2026-11-11
Machine: Cloud or remote container
Surface: Claude Code (cloud session)
Agent: Claude
Project(s): workspace tooling (19-workspace-brain), 13-legion (read only)
Summary:
- **Asked:** make `reference_match` in `03-skills/render-qa-toolkit/` honest. Either calibrate it
  against planted defects, or stop it printing a pass or fail verdict.
- **Reproduced first:** on the prove engine's calibration scene, the unchanged check printed
  "Match OK" for the clean frame, the noise-only frame and all eight planted defects. The numbers
  matched the brief (for example blowout SSIM 0.964, RGB MAD 7.75). `vqa.py calibrate` passed
  63 of 63 cases in the same container, so `vqa prove` catches all eight.
- **Chose: relabel, not calibrate.** The check keeps its numbers and its three diff images. It no
  longer prints a verdict. One info line says "Distances only, no verdict" and points to
  `vqa prove`. The two verdict thresholds (`ssim_threshold`, `rgb_mad_threshold`) are gone from the
  script and from both shipped configs. A config that still sets one gets a low-severity note.
- **Behaviour change to know:** a frame far from its reference no longer makes the suite exit 1.
  Before, SSIM under 0.8 raised a high finding. Now exit 0 from this check means "measured", not
  "matches". A size mismatch is still critical (exit 2), because nothing could be measured.
- **Why not calibrate (my reasoning, for Sean to overrule):** a probe showed a region rule does
  separate the fixture (worst-channel difference, opened by 3 px, largest blob: 0 px for noise, 83
  to 28,000 px for the eight defects). That fixture is flat UI with one-pixel edge noise. A render
  against a northstar is never pixel-aligned, so the same rule would fail every real Legion
  comparison, and its false-fire rate on GPU noise is unmeasured. That would be a second verdict
  engine beside `vqa prove`, trusted on evidence that does not transfer.
- **Docs:** `SKILL.md` (description, gate A row, check table, config note, exit codes, honest
  limits) and `README.md` now say the same thing.
- **Checks:** `nightly.py --phases rebuild` passed (registry hash only). `workspace-harness.py`:
  54 of 57 quality gates passed, all connection checks passed, token budgets inside their
  ceilings. The 3 red gates are the known git 2.43 < 2.54 container limit (`git_lanes.py`,
  `profile_resolve.py`, `test_stub_ancestor_chain`), the same as on `main`.
- **Found beside it, not changed:** `visual_diff` in `03-skills/visual-qa-toolkit/` has the same
  kind of blind spot on the same scene. It raised 22 findings on the harmless noise frame and none
  on two planted defects (the header colour shift and the banding).
- **Next (Sean's call):** Legion's `NORTHSTAR.md` and `docs/render-acceptance-harness.md` still
  describe `reference_match` as the step that signs a match. They should name `vqa prove` for the
  verdict.
--- END BLOCK ---


### 2026-11-11 — Legion docs name `vqa prove` as the match verdict; the `reference_match` relabel is confirmed and merged

SessionID: 2026-11-11-cloud-legion-prove-verdict-docs
HostSession: session_01LyeGNhiqVEWdTFZZBnNwR9
--- SESSION BLOCK ---
Date: 2026-11-11
Machine: Cloud or remote container
Surface: Claude Code (cloud session)
Agent: Claude
Project(s): 13-legion, workspace tooling (19-workspace-brain)
Summary:
- **Asked:** update Legion's docs so they stop describing `render-qa-toolkit` `reference_match`
  as the step that decides or signs a northstar match. The brief gated the work on
  [snds/workspace#105](https://github.com/snds/workspace/pull/105) merging first.
- **Held at the gate first.** #105 was still open when the session started, so nothing in Legion
  changed. The read-only checks were done while waiting.
- **Sean's instruction (2026-11-11):** "confirm the relabel choice then merge". I read that as his
  confirmation of relabel over calibrate, including the removal of the two verdict thresholds. It
  is recorded in a comment on #105 and in its merge commit. I did not re-run the measurements. All
  six CI checks were green on the head commit I had read.
- **#105 merged** as a squash (`9fba38d`).
- **Legion docs changed** in [snds/legion#187](https://github.com/snds/legion/pull/187), merged on
  Sean's word as a squash (`152aa63`). Four files, 21 lines added, 5 removed, no render code.
  - `NORTHSTAR.md`: "How to use" step 2, the `se-planet` row, and "do not mark signed" item 4 name
    `vqa prove` with a cuespec scouted from the reference as the match verdict. `reference_match`
    is supporting evidence: distances and diff images.
  - `docs/render-acceptance-harness.md`: the same wording under the smoke example and on the
    optional SE plates line. The 2026-08-03 fixture-smoke row is kept, with a dated row under it
    that says "green" there meant "the check ran".
  - `docs/superpowers/specs/2026-08-06-continuum-fidelity-qa-notes.md` and
    `docs/canvases/continuum-fidelity-qa.canvas.tsx`: text kept, one dated note each.
- **Confirmed, no change needed:** `scripts/legion-accept.mjs` runs `qa-suite.py` with
  `configs/legion.yaml` for `native_grid` and `histogram_hdr` only. It does not read the report
  text, and it only warns on a non-zero exit.
- **Baton:** `07-projects/13-legion/SESSION-STATE.md` has a new last action, a new agent-thread
  entry and a current "last recorded commit". The 2026-10-18 tail of "Last action" moved word for
  word to `history/2026-10.md` to keep the baton under 12 KB.
- **Gaps:** the session-start card did not run, because the session's permission check blocked
  `session-status.py` at the start. No Legion check covers the changed docs (`npm test` and
  `npm run build` read `src/` only). The canvas file was not parse-checked, because TypeScript is
  not installed in the container.
- **Record written 2026-11-13**, two days after the work, at Sean's request.
Decisions:
  - `reference_match`: relabel, not calibrate. Confirmed by Sean on 2026-11-11 (snds/workspace#105).
Evidence:
  - snds/workspace#105 merged @ GitHub, squash `9fba38d` on `main` — verified
  - snds/legion#187 merged @ GitHub, squash `152aa63` on `main` — verified
  - Legion Pages deploy run 188 @ GitHub Actions, build and deploy jobs green — verified
Next:
  - `se-planet` sign-off: same-pose SE Earth plates, then a cuespec scouted from them, then `vqa prove`.
--- END BLOCK ---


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


### 2026-11-10 — H25 false alarm in a cloud session: a signed override the machine could not verify

SessionID: 2026-11-10-cloud-h25-unverified-override
--- SESSION BLOCK ---
Date: 2026-11-10
Machine: Cloud or remote container
Surface: Claude Code (cloud session)
Agent: Claude
Project(s): workspace tooling (19-workspace-brain), 29-unicron (read only)
Summary:
- **Asked:** the employer-substance baseline check (H25) failed on `main` at `6f1a9e0` in a cloud
  session. The task was to rewrite four flagged spots in the 29-unicron DSA comparison report.
- **Found:** `main` was not broken, and the report was not edited. Sean's signed override of
  2026-10-29 (`ovr-20261029-d6e759`) names exactly those four hits. The container had no
  `ssh-keygen`, so no ledger line could be verified, so the override allowed nothing. The check then
  said "Remove the employer content", which was the wrong instruction.
- **Proof:** after `apt-get update && apt-get install -y openssh-client`, unchanged `main` passed
  `gate_override.py check`, the baseline check, `validate-integrity.py` and `validate-links.py`.
- **Decided (Sean, 2026-11-10):** keep the report and fix the message. The gate still fails closed.
- **Did:** `gate_override.unverifiable()` lists the counts a line names when `ssh-keygen` is missing.
  `check-secrets.py --baseline-check` marks those counts, says the signature could not be checked
  here, and says to install OpenSSH before removing anything. Exit code stays 1. New content, a
  count above what a line names, and a line with no signature keep the old message. The live-tree
  test in `test-validators.py` names the same cause when it fails.
- **Still true on a cloud container:** the harness cannot go green there. Without `ssh-keygen`,
  H25 and `gate_override.py --self-test` fail by design. With git older than 2.54, `git_lanes.py`,
  `profile_resolve.py` and `test_stub_ancestor_chain` do not run to the end. Same result on `main`.
- **Next (Sean's call):** add OpenSSH to the cloud environment's setup script, so cloud sessions
  can verify overrides. Both changed tools are pinned, so each device picks them up at its next pin.
--- END BLOCK ---

### 2026-11-06 — Plan 16, the change evaluator: approved and built through step 6a

SessionID: 2026-11-06-cloud-f64320
HostSession: 8595f747-1fb2-5139-b032-867892d31812
--- SESSION BLOCK ---
Date: 2026-11-06
Machine: Cloud container (remote session)
Surface: Claude Code
Project(s): 07-projects/26-synapse (snds/synapse), workspace (snds/workspace)
Summary: Started from Sean's question on recursive self-improvement in agentic workflows. Sketched an evaluator for workspace changes (guess, test, window, verdict), landed it as Synapse plan 16, and built it through step 6a on Sean's go at each step. The workspace's change ledger, the prompt router's per-device route log and the exact route test are live. Synapse has the change-effect schema, sy check's ledger check, Create's ledger and self-improve skill, sy changes with the service's daily tick, sy import changes, T3 planted changes with metrics 22-23, and task replay before the agent bridge. Trimmed the session floor under budget by moving the reasons behind each preference to user-preferences-why.md.
Artifacts:
  - snds/synapse docs/plan/16-change-evaluator.md — plan 16, approved as D182-D190
  - 09-tools/change-ledger.py — the workspace's change ledger (guess, test, verdict)
  - 04-preferences/user-preferences-why.md — the reasons behind each preference rule, moved word for word
  - 08-knowledge/research/change-evaluation-for-self-improving-workspaces.md — what building the evaluator taught
Decisions:
  - Plan 16 proposals V1-V9 approved by Sean as D182-D190 ("merge 68, v1-9 all approved")
  - Step 6 built as 6a (task replay prepared by the engine, run by the owner) before Stage 5's bridge, on Sean's go
Evidence:
  - snds/synapse#68, #70, #71, #72, #73, #74 merged, each after green Checks (Linux) on its head @ GitHub — verified
  - snds/workspace#83, #84, #86, #88 merged, each after green CI on its head @ GitHub — verified
  - review refresh and hook pin after the merges @ Sean's Mac (launchd timer) — unverified (not reachable from a cloud session)
Pending added:
  - Plan 16 6b: the app starts replay sessions and an isolated session grades them; waits on Stage 5's agent bridge
  - Optional: batch a first import's verdict review by area (Sean's workspace is 332 rows whose windows end together)
  - Decide whether to pool route logs across devices (they carry session ids)
Pending resolved:
  - Session floor over budget (17,327 against 17,000), now 16,824 (snds/workspace#84)
Next:
  - Watch the first real ledger verdicts once self-improve records changes
  - Session floor headroom is 176 tokens; a new preference past that needs a trim or a budget change
--- END BLOCK ---

### 2026-11-04 — Media player: core bindings and server media spikes

SessionID: 2026-11-04-mbp-0d58f3
--- SESSION BLOCK ---
Date: 2026-11-04
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 07-projects/30-media-player (snds/media-player)
Summary: Ran the Phase 0 spikes this Mac allows. CORE-002 passed on simulators and emulators. SRV-001 to SRV-003 closed no gate: the query, remux and P7 conversion path work, and the gates need an N100, real TV devices and legal P7 samples. Sean allowed dovi_tool and mkvmerge as test-only tools (DR-51). Real hardware (DR-48) is now the shared blocker. Results: spikes/core-bindings/RESULT.md and spikes/server-media/RESULT.md in the media-player repo, pushed to main at 738a8fd.
--- END BLOCK ---


### 2026-10-31 — Browser engineering skills cluster (for Picard)

SessionID: 2026-10-31-cloud-browser-skills
--- SESSION BLOCK ---
Date: 2026-10-31
Machine: cloud container (vm)
Surface: Claude Code (cloud session)
Agent: Claude Opus 5.5
Project(s): 31-browser; workspace skills
Summary: Merged PR #76 (31-browser project). Added a new browser-engineering domain per framework #13:
- hub `lead-browser-engineer`, with an execution protocol, done-gates, bans and evidence
- four spokes: `browser-fork-maintenance`, `browser-privacy-engineering`, `browser-extension-platform`, `browser-ui-shells`
- L3 tool `09-tools/browser-check.py` (`netlog-audit`, `patch-lag`, `--self-test`), registered in HUB_DETECTORS and the harness quality chain
- a #13 instantiation-map row
- three knowledge entries (`browser-platform-constraints-2026`, `chromium-hidden-vendor-calls`, `privacy-browser-market-2026`) with index lines and hints
- reciprocal peer links in 15 existing skills
- 8 routing cases (5 positive, 3 forbid)

Routing: 151/151 cases pass. Integrity, links, Related, registry, close-out --check and vault-health are all clean. The harness shows the same 5 failures as main (test-validators, rule-of-three, 3 skipped self-tests).
Next: Picard Phase 0 needs a build machine large enough for Chromium. Sean picks where builds run.
--- END BLOCK ---

### 2026-10-30 — Browser: competitive analysis and phased feature plan

SessionID: 2026-10-30-cloud-browser
--- SESSION BLOCK ---
Date: 2026-10-30
Machine: cloud container (vm)
Surface: Claude Code (cloud session)
Agent: Claude Opus 5.5
Project(s): 31-browser (new)
Summary: New project. Created the private repo snds/browser. Ran three research passes: a 24-browser feature inventory with user counts, issue-backlog mining across 15 products (29 themes), and platform and security constraints (iOS WebKit rule, MV2 removal, Widevine and Safe Browsing, Chromium patch cadence, Lockdown security and pairing, Unicron scope). Wrote the product brief (decisions D-01 to D-13) and a 119-feature phased list generated from features.json (P0 68, P1 33, P2 12, P3 6). Scaffolded 07-projects/31-browser and registered it.
Later the same session (to 2026-10-31): Sean named it Picard and answered all 13 decisions in two rounds; the repo was renamed to snds/picard; the roadmap, engineering plan and 362-ticket backlog were written and their 13 conflicts reconciled (aa7d864).
Next: Sean confirms the team size and an early Arc move, then the CP-0.1 asks to Google, castLabs and trademark.
Notes: The workspace harness has 5 failing checks, the same 5 on the base branch, so this session did not cause them.
--- END BLOCK ---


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

SessionID: 2026-10-28-cloud-w6fan1-y


## 2026-10-28 — The intent gate; round 3 compared; v4, personas and the Harnesses screen · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:**
  - Always give the rebuild command (or do the rebuild).
  - The rebuild command didn't open the app.
  - Harnesses-screen notes for round 3, held out; personas.
  - "Anything merged should be trusted", plus an intent gate on every change to a gate or checker.
  - Round 3 done: compare with the notes. c5 agreed. Memory is fine in normal use; isolation only for calibration rounds, monthly by default. Go on personas, v4 and the screen.
- **Done:**
  - Preferences: a merge that changes an app ends with its rebuild (snds/workspace#56). `scripts/rebuild-mac.sh` names the step that stops and checks the app runs (snds/synapse#27).
  - The intent gate: harness changes sorted by what they do to the gate, loosenings need an amendment; checkers carry `intent.lock.json`, replayed twice; a merged version whose lock holds is trusted by its merge (snds/synapse#33, snds/workspace#60). `main` went green again (name ledger).
  - Round 3: five transcripts read by readers that never saw the notes; compared with the notes here; comparison sealed. c5 passes for all five.
  - The trial doc's round-2 agreement and lessons sealed out of reach; §14 records round 3 without the answer key. lead-visual-qa: normal use reads memory and earlier sessions; calibration rounds don't.
  - snds/synapse#34: personas, plan 15 (C1–C5), `visual-qa.review` v4 (audience; the harness's first amendment), the Harnesses screen in four tabs.
- **Learned:** a review that judges a screen against its own change's goals calls everything met; give it an audience and a journey. A memory plugin carries earlier rounds into a fresh session.
- **Next:** Sean reviews #34 and the workspace PR, rebuilds, runs `sy harness intent --record`; harness asks into plan 14's per-project asks; intent cases for the other eight checkers.


### 2026-10-25 — Visual QA trial X1: engine false pass found and fixed

SessionID: 2026-10-25-cloud-x1vqa
HostSession: session_01DJqj1guUu9bLpax7KrKUbA
--- SESSION BLOCK ---
Date: 2026-10-25
Machine: Cloud or remote container
Surface: Claude Code (remote session) · Claude Opus 5.5
Project(s): 26-synapse (visual QA trial), 20-lcars-generative-interface, workspace
Artifacts:
  - 03-skills/visual-prove-engine — strict fails on uncued residuals; crash exits 2; OCR preprocessing; SSIM-floor scouting rule; calibration 52/52
  - 07-projects/20-lcars-generative-interface/docs/construction/S-SYS47-01.cuespec.json — v2: cues 20–37 for the four former residuals; cue 12 floor 0.8
  - .github/workflows — tesseract in vqa-calibration with a no-skip guard; checkout@v5, setup-python@v6, ruff via pip (Node 24)
  - 04-preferences/user-preferences.md — commands take the home folder from devices.json
  - 02-shared-references/devices.json — Personal MBP workspace folder is Projects/workspace
Decisions:
  - Sean: commands for him take home folders from devices.json (Personal /Users/snds, Work /Users/sean.sands; no /Users/sean)
  - Sean: the Personal MBP's workspace folder is lowercase `Projects/workspace`
  - The agent did not trust vqa in the cloud container: trust is Sean's provisional approval (D144)
Evidence:
  - snds/workspace#41, #42, #44 merged on Sean's word with all CI checks green @ GitHub — verified
  - CI runs both OCR calibration cases (`ocr {'cases': 2, 'ok': 2}`) @ vqa-calibration job log — verified
Pending resolved:
  - LCARS: measure the four uncued residuals on S-SYS47-01 (now cues 20–37)
Next:
  - Sean: joint review of X1 (first run: engine false pass on v4 → cuespec + engine fixes); log it in visual-qa-trial.md §8
  - Sean: re-file harness proposal c7 (no uncued zone) from the Mac if wanted; it lives only in the cloud container's sy store
  - LCARS: build v4 toward cuespec v2, left rail first (cues 20–24)
--- END BLOCK ---

SessionID: 2026-10-23-cloud-w6fan1-r

## 2026-10-23 — Remote sessions serve both kinds of work · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "merge and continue"; then: remote and cloud sessions in Claude, Cursor and Codex should allow both employer and personal work.
- **Answers (four questions):** the repos attached decide; a mixed session is allowed; employer work may read the vault; either account when the work is marked.
- **Done:** merged snds/synapse#14 and snds/workspace#38.
  - A `cloud` device, recognised from platform markers. A declared hostname always wins.
  - P37–P39 give Centric repos the Work MBP's conduct in the cloud. IR5–IR6 set the identity.
  - The wall guard counts the cloud as the work device.
  - The wall's wording changed in the beacon, the rendered rules and CRITICAL_FACTS.
  - New decision note: decision-remote-sessions-both-contexts.
  - Synapse: D145 and Stage 4 exit test A13.
  - The visual QA trial's §7 now has CDS prompts C1–C4, run in a Centric repo's session.
- **Checks:** test-validators: 234 tests OK; the profile_resolve self-test and the 128-case wall_guard self-test pass.
- **Next:** Sean re-pastes BEACON.md, re-pins each Mac, sets `WS_CLOUD_SESSION=1` in Cursor and Codex cloud environments, and gives cloud environments a GitHub connection to Centric's org.


### 2026-10-22 — Synapse: the harness compiler (Stage H items 18–20)

SessionID: 2026-10-22-cloud-w6fan1
--- SESSION BLOCK ---
Date: 2026-10-22
Machine: cloud (remote session)
Surface: Claude Code (web)
Agent: Claude Opus 5.5
Project(s): 26-synapse
Summary: At Sean's ask, defined, planned and built the harness compiler: a role (job, role or domain mix) picks its harnesses, every supply gap becomes a requirement, and each is filled cheapest first (wire an existing file, else a draft in the workspace's own learned conventions at the role's level, with a research brief). It predicts supply after and writes nothing. Plan 10 + Stage H items 18–23 + D124–D129; items 18–20 built with tests HC0–HC6; PR snds/synapse#2. On the live vault the design-system lead role takes research.finding from 1/6 to 6/6 via a lead-research hub that links the existing research skills.
Pending: Sean's go on items 21–23 and D124–D129; accept or change the research fill; decide on a component-spec harness.
--- END BLOCK ---

### 2026-10-22 — Research network for any field (framework #19, lead-research)

SessionID: 2026-10-22-cloud-w6fan1-c
--- SESSION BLOCK ---
Date: 2026-10-22
Machine: cloud (remote session)
Surface: Claude Code (web)
Agent: Claude Opus 5.5
Project(s): 26-synapse, workspace
Summary: On Sean's go, filled the research gap the harness compiler found, widened to every field: framework #19 (Research Operating Model, depth tiers D0–D4 with propose-more-or-less, field profiles, done-gates, retro into the workspace), research-foundations → lead-research → 11 spokes, two research notes, a quotes reference, and research-check.py as L3. dc-research superseded by decision-research-network. research.finding on the live vault went from 1/6 to 6/6. Healed rule_of_three.py's command-hub exemption. Sean approved D124–D129.
Pending: Sean's review of the vault PR; first real research ask; compiler items 22–23 in snds/synapse.
--- END BLOCK ---

### 2026-10-22 — Synapse: compiler merged; accepting plans (item 21)

SessionID: 2026-10-22-cloud-w6fan1-b
--- SESSION BLOCK ---
Date: 2026-10-22
Machine: cloud (remote session)
Surface: Claude Code (web)
Agent: Claude Opus 5.5
Project(s): 26-synapse
Summary: On Sean's "merge then continue", merged snds/synapse#2 and snds/workspace#26, then built Stage H item 21: `sy harness accept` saves a supply plan as proposals, one per requirement, applied with `sy apply` and undone with `sy undo`. HC7 passes; on a copy of the live vault the 7 proposals bring all three harnesses to full supply and undo to a clean tree. PR snds/synapse#3. The vault itself was not written.
Pending: Sean's go to accept the research fill in the vault; the reference track's agent posture and spend (item 22); a component-spec harness (item 23); D124–D129.
--- END BLOCK ---

SessionID: 2026-10-23-cloud-w6fan1-q

## 2026-10-23 — Visual QA trial (D144) · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** trust in visual QA must come from real usage: test prompts for Legion and for CDS/Centric work, run by Sean, with a provisional approval that requires reviewing the outputs together; the Harnesses screen is a good start, reviewed in depth later; merge open work and continue.
- **Done:** merged snds/synapse#13 and snds/workspace#37. Wrote `07-projects/26-synapse/visual-qa-trial.md`: gated prompts on LCARS SYS47, Legion, Unicron and the Harnesses screen, engine-only prompts, a joint-review protocol and log. D144 records the provisional approval. Made the trial runnable: `vqa capture --theme --app --build` and `vqa evidence` (the gate's evidence folder), a bad cuespec exits 2, a failed prove names its failing cues, and `sy harness trust-tool --revoke` plus the app's Revoke.
- **Walls:** no CDS or Centric prompts. Vault content never goes into employer surfaces, and employer outputs can't come back here. Unicron stands in for the same kinds of QA effort (trial §7).
- **Baton:** 26-synapse Live handoff rewritten; the old Last and Next action moved word for word to `history/2026-10.md`.
- **Next:** Sean trusts the engine on the Personal MBP, runs the trial and logs his verdicts first; then a joint-review session on that Mac.

SessionID: 2026-10-23-cloud-w6fan1-p


## 2026-10-23 — Stage H decisions approved · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "12 approved. 118-123 look good. Is there something I need to review re visual qa?"
- **Done:** merged snds/synapse#12 and snds/workspace#36; D118–D123 recorded as approved (snds/synapse#13). Explained the visual QA trust decision: nothing to review until Sean chooses to trust the vqa tool.
- **Baton:** 26-synapse Live handoff rewritten; the old Last and Next action moved word for word to `history/2026-10.md`.
- **Next:** Sean trusts the vqa tool when ready; says whether cuespecs need his review.

SessionID: 2026-10-23-cloud-w6fan1-o

## 2026-10-23 — Review context for harness changes · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "D143 approved, merge and continue".
- **Done:** merged snds/synapse#11 and snds/workspace#35; D143 recorded as approved. Built plan 12 §3 items 3–4 in snds/synapse#12: harness proposals show what changes, where they relax the gate, and which recent runs they'd change (replayed without saving); `sy harness accept` shows its proposals' context.
- **Baton:** 26-synapse Live handoff rewritten; the old Last and Next action moved word for word to `history/2026-10.md`.
- **Next:** Sean reviews #12; trusts the vqa tool when ready.

SessionID: 2026-10-23-cloud-w6fan1-n

## 2026-10-23 — Workspace tools as harness checks · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "D141/D142 approved, merge and continue".
- **Done:** merged snds/synapse#10 and snds/workspace#34; D141 and D142 recorded as approved. Built item 8's workspace half in snds/synapse#11: a check with no built-in binds to a workspace tool that implements it, once a person trusts it at its hash (`sy harness trust-tool`, or Trust in the Harnesses screen). Added `03-skills/visual-prove-engine/vqa.tool.json` binding the visual prove engine to `vqa.literal-diff` and `vqa.planted-defect`.
- **Decided / proposed:** D143 (workspace tools decide checks once trusted at their hash).
- **Baton:** 26-synapse Live handoff rewritten; the old Last and Next action moved word for word to `history/2026-10.md`.
- **Next:** Sean reviews #11, confirms or changes D143, and trusts the vqa tool when ready.

SessionID: 2026-10-23-cloud-w6fan1-m

## 2026-10-23 — Stage H, H3: surfaces and the Harnesses screen · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "merge and continue. D139/D140 are approved."
- **Done:** merged snds/synapse#9 and snds/workspace#33; D139 and D140 recorded as approved. Built H3, items 13–14, in snds/synapse#10: Claude Code's stop hook, the harness MCP server, the rules-block line, `sy harness ci` and its recipe, `sy harness surfaces` (which apps can block, `--setup`), the service's `harnesses` and `harness_decide`, and the app's Harnesses place. HE10 passes; app typecheck, tests, DS ratchet and a11y pass.
- **Decided / proposed:** D141 (the stop hook blocks only a failed ship run), D142 (hook and MCP entries shown, not written, until Stage 5; signing waits on the device key).
- **Baton:** 26-synapse Live handoff rewritten; the old Last and Next action moved word for word to `history/2026-10.md`.
- **Next:** Sean reviews #10 and confirms or changes D141–D142. H4 needs Stage 5; H5 rides with Stage 3's track.

SessionID: 2026-10-23-cloud-w6fan1-l

## 2026-10-23 — Stage H, H2: the gate · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "#8 and #32 are ok. Confirmed. Go for H2".
- **Done:** merged snds/synapse#8 and snds/workspace#32; D138 recorded as confirmed. Built H2, items 8–12, in snds/synapse#9: 12 built-in checks with planted defects, `sy harness gate` (retry cap, escape hatch, modes, run records), the tamper wall, `sy harness propose` (§4.1 fields, reach, self-interest, flags, the daily cap), `decide`, `runs`, `checks`, and the stage's security review. HE6–HE9 pass.
- **Decided / proposed:** D139 (workspace harnesses at `harnesses/<id>.json`, reviewed when an applied proposal wrote them), D140 (person decisions only at a terminal or in the app).
- **Baton:** 26-synapse Live handoff rewritten; the old Last and Next action moved word for word to `history/2026-10.md`.
- **Next:** Sean reviews #9, confirms or changes D139–D140, and says go for H3.

SessionID: 2026-10-23-cloud-w6fan1-k

## 2026-10-23 — Stage H, H1: resolve, the brief, coverage, the lint · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "Go on Stage H, start H1".
- **Done:** merged snds/synapse#7 and snds/workspace#31 once green (Sean's "merge when green"). Built H1, items 5–7, in snds/synapse#8: `sy harness resolve` (plan keyed by harness hash, index content hash and task), `sy harness brief` (Levels 1–3), `sy harness coverage`, `sy harness lint`. HE2–HE5 pass; the live vault resolves 93% of the three starters' supply.
- **Decided / proposed:** D138 (proposed): the brief's load set is the task's plus the harness hub's chain.
- **Baton:** 26-synapse Live handoff rewritten; the old Last and Next action and the baton's older History lines moved word for word to `history/2026-10.md`.
- **Next:** Sean reviews #8, confirms or changes D138 and D118–D123, and says go for H2.

SessionID: 2026-10-23-cloud-w6fan1-j

## 2026-10-23 — Accepted routing exceptions · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "D136 - confirmed. Yes, allow for exceptions that can be noted and accepted by the routing scripts."
- **Done:** Synapse D137 (snds/synapse#7): `routing-exceptions.jsonl` read by `sy routing test` and `sy routing hubs`. Vault: `02-shared-references/routing-exceptions.jsonl` with 10 exceptions (2 by Sean, 8 from Claude's hub review, reported to Sean).

SessionID: 2026-10-23-cloud-w6fan1-i

## 2026-10-23 — Review context on every proposal · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "Merge when green and continue."
- **Done:** merged snds/synapse#6 and snds/workspace#30. Synapse snds/synapse#7: `sy_route::review::context` (D136) on every proposal; Health's fix view shows "What to weigh" or the one-line reason; `sy propose` and fact changes print it.

SessionID: 2026-10-23-cloud-w6fan1-h

## 2026-10-23 — Review context; D135 approved · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "D135 is good." Changes for review should bring the lateral context they need, and the system should judge when they need none (not a hard requirement).
- **Done:** preference "Changes for review: bring the context they need" in `04-preferences/user-preferences.md`; Synapse plan 12 (D136 proposed); `sy routing hubs` gives each movable section a judged context (evidence, loads, referrers, governing notes, or "no context needed" and why).

SessionID: 2026-10-23-cloud-w6fan1-g

## 2026-10-23 — Hub depth review, mechanical (`sy routing hubs`) · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** review hubs for spoke depth, and make it mechanical and reusable for Synapse.
- **Done (Synapse):** `sy routing hubs` (plan 11 §7, D135 proposed): each hub section sorted into routing / contract / standard / duplicate / territory / homeless by shingles and TF-IDF against its spokes and foundations; notes in `sy routing test`; calibrated on the pre-2026-10-22 vault (finds `ds-advisor`'s visual principles); a planted-kinds test.
- **Done (vault):** `material-symbols-project`'s Figma icon-positioning technique moved word for word to `references/figma-icon-positioning.md` (hub 1,159 → 671 words); other flags reviewed and kept; report decision 2 updated.
- **Learned:** the 20 big hubs are big with hub material (spoke tables, principles, #13's protocol); word count alone is a weak signal. Method and philosophy sections are the tool's false positives.

SessionID: 2026-10-23-cloud-w6fan1-f

## 2026-10-23 — D133: foundations first across chains · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "Merge any PRs. D133 ok"; plus two questions answered in chat (hubs over 1,500 words; descriptions as shortcuts).
- **Done:** merged snds/workspace#29 and snds/synapse#5. `09-tools/skill-loadset.py` now puts every foundation ahead of any hub or spoke after merging chains (stable partition; suggestions and lenses keep the merge order), with a self-test; Synapse's router does the same (snds/synapse D133).
- **Measured:** Python and Rust agree on 627/627 checked requests; late-foundation answers 515 → 0; routing cases 143/143.

SessionID: 2026-10-23-cloud-w6fan1-e

## 2026-10-23 — The routing suite; routing rules applied to every domain · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "create a comprehensive testing suite for the router that would work for any potential routing … apply against all domains."
- **Done (Synapse, snds/synapse#5):** `sy routing test <workspace>` (plan 11): cases written from the workspace (own triggers bare and in carriers, quoted description asks, chains, reach), an everyday-sentence corpus, metamorphic variants, trigger lint, architecture lints, the owner's cases, token and time budgets; both dialects. 14 planted defects, 25 generated workspaces, T2 clean. D130–D134 proposed; metric 21.
- **Done (vault, stacked on snds/workspace#29):** `area` on 16 more hubs (31 of 31); own triggers for 129 hub-prose-only spokes from their descriptions' asks (about 780); everyday-word triggers fixed in `mobile-platform-craft`, `sec-threat-modeling`, `img-cinematography`; frontmatter spec: spokes carry triggers.
- **Measured:** hub-prose-only 129 → 0; description recall 33% → 49%; noise 0 of 82; cases 143/143; p95 tokens 13,181 → 13,387.
- **Decisions:** [[decision-routing-every-domain]]. Open for Sean: D133 (foundations across chains), thin hubs, quoted asks as triggers.

SessionID: 2026-10-22-cloud-w6fan1-d

## 2026-10-22 — Design skills rearchitected; data science is `dsci-` · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "merge both and rearchitect, ds as hub, use dsci- for data science … Yes move ux-design-systems under the main design-systems hub."
- **Done:** merged snds/workspace#28 and snds/synapse#4. Renamed the ten data-science spokes `ds-*` → `dsci-*` and repointed every reference. `ds` is the one design-system hub (`area: design-system`); `ds-advisor`, `design-system-ops`, `token-architecture`, `ai-design-systems`, `canonical-docs-voice`, `ds-source-watch`, `ds-generation-pipeline` (with `gen-manifest` merged in) and the employer UI spokes moved under it; `ux-design-systems` → `ds-component-spec`; `design-engineer` a lens. Folded `ux-information-architecture`, `ux-data-visualization` and `ux-accessibility` into `ia-*`, `infod-*` and `a11y-*` (archived with provenance). Stated doctrine vs implementation for type and motion. Hubs declare `area:`; new generator `build-area-index.py` → `skill-areas.md`, wired into the rebuild and the harness. 19 routing cases added (`dsa-*`).
- **Measured:** routing battery 2/19 → 19/19; token ask 2,983 words loaded (was ~7,250); `sy harness compile` for `design-system-lead`: component-spec supply 75% before the plan, no new spokes.
- **Decisions:** [[decision-skill-prefixes]], [[decision-design-skill-architecture]].
- **Next:** Sean reviews the PR; Claude gives the trigger-less spokes in `skill-areas.md` their own triggers.

### 2026-10-19 — Externals: REA wired into the workspace; install/update/remove method; Synapse D108

SessionID: 2026-10-19-vm-rea7x
HostSession: session_01CGohZdEWWv7C43mgUDsJQv
--- SESSION BLOCK ---
Date: 2026-10-19
Machine: vm (cloud container)
Surface: Claude Code
Project(s): workspace infrastructure; 26-synapse (coordination only, no baton edits)
Artifacts:
  - 09-tools/externals.py — install, update in place, rollback, remove, exec, status, check, verify for externals
  - 02-shared-references/externals.json — the manifest; REA (rea-agents 6.7.0) pinned by version + sha512
  - 02-shared-references/externals-spec.md — rules, lifecycle, parity proof, app contract (Synapse)
  - 09-tools/externals.tool.json — runs for a tool runner (status, check, verify-rea, self-test)
  - .mcp.json, .cursor/mcp.json, .claude/skills + .agents/skills/reverse-engineer-anything — REA wiring
  - 06-context/memory/decision-externals.md — the decision
Decisions:
  - Sean chose option B: REA lives in the workspace (tracked wiring), not per-machine config
  - Externals code lives in <projects_root>/_externals/<id>, never in the vault; wiring is tracked
  - Synapse drives externals.py --json rather than reimplementing it (Synapse D108); every write is a reviewed plan (--expect-plan)
Evidence:
  - PR merged @ snds/workspace#24 (merge 7dbc757), CI 6/6 green on head 88b1ba8 — verified
  - externals.py verify rea 11/11 (1,775 files, 161 CLI probes, 207-tool MCP catalog identical inside vs outside) @ this container — verified
  - Synapse side (installer skips manifest names; Health ignores external wiring) @ snds/synapse 102218b — unverified (reported by the Synapse session)
Pending added:
  - On each Mac: `python3 09-tools/externals.py install --all --yes`, then approve the `rea` project MCP server once in Claude Code
Next:
  - Sean: run the install on each Mac (until then the server starts through npx at the same pin)
  - Harness reds in cloud containers (shallow clone: rule-of-three, TestRuleOfThree; TestOverlay; sandbox SKIPs) reproduce on the base commit — not from this change
--- END BLOCK ---

### 2026-10-15 — Lockdown research dossier and project scaffold

SessionID: 2026-10-15-vm-lockdn1
--- SESSION BLOCK ---
Date: 2026-10-15
Machine: cloud VM (Claude Code on the web)
Surface: Claude Code (cloud session)
Agent: Claude Opus 5.5, then Claude Fable 5.1 after a mid-session model switch
Project(s): 28-lockdown (new)
Summary: Sean asked for a feature-for-feature replication plan for 1Password, Bitwarden, Proton Pass, and Vaultwarden, plus Apple Passwords and other ecosystems, with the extra idea of signing in through vendors' own systems (Steam QR, Adobe, Battle.net). Ran four parallel research agents, then a verify-and-synthesise workflow: three gap sweeps (missed competitors, novel features, more login bridges), eight skeptical fact-checkers over 45 claims, a 201-feature matrix across 9 products, an 11,600-word brief, and a critic pass that reconciled both against the fact-check. Built a report page with a filterable matrix and published it (https://claude.ai/artifact/PT8FzNxTVLzrUr3AdVWHry). Pushed the research as the first commit on snds/lockdown main (e6d9248; the repo was empty, so no PR). Scaffolded 07-projects/28-lockdown (28 because 27 is the machine-local unraidTheme) and registered it in project-context, project-registry, _PROJECTS, and .gitignore.
Key findings: being an OS passkey provider gives cross-device QR sign-in for free on iOS (Apple staff confirmed) and on Android 14+; Steam QR approval is feasible via a tolerated reverse-engineered protocol and only authenticator removal costs the 15-day hold; Battle.net and Adobe should use passkeys; TV device-code activation (RFC 8628) is the legitimate generalisation; the security bar is the ETH Zurich hostile-server model.
Corrections from the fact-check: Proton Pass SSH agent has shipped; Apple's AI password change slipped past iOS 27.0; 1Password Mac AutoFill is GA since 2026-08-11; Windows passkey plug-ins were announced for 1Password and Bitwarden the same day.
Open: Sean's three decisions (positioning, Steam bridge, team size). close-out-dispatch found no command hub for this prompt (SKIP, not verified).
--- END BLOCK ---

### 2026-10-14 — Doctor fixes, /optimize audit applied, trigger review

SessionID: 2026-10-14-work-optrev
HostSession: 3931acbb-a691-4c1f-b44a-eab73c9a54ee
--- SESSION BLOCK ---
Date: 2026-10-14
Machine: Work MacBook Pro
Surface: Claude Code
Agent: Claude Opus 5.5
Project(s): 19-workspace-brain (workspace infrastructure); pending lines for 13-legion, 24-vale, 25-fontface
Summary: Verified Sean's pin / git-hooks / overlay v6 install, fixed two doctor gaps, ran /optimize (53 findings), applied every fix through five parallel passes, then narrowed 22 bare-word triggers. Enterprise is active again.
Artifacts:
  - d3c4788 — doctor: the session-start hook heals from workspace sessions; `--check` splits no-login / API-unreachable / refused-token
  - a799ef7 + 0e02416 — routing: filler-phrase lint in every source; 25 bare-word triggers narrowed; 119/119 routing cases
  - 2e655db — /optimize audit-log entry (P0 4 · P1 22 · P2 27)
  - d47c37f, 28d0e7b, 2f149d9, af219b4, 1108a00 — all audit fixes (routing + skill merges, contract shrink, maps, tools, context)
  - 06-context/memory/fact-claude-code-sandbox-limits.md — sandbox blocks api.github.com, ps, xcrun cache
  - 07-projects/19-workspace-brain/notes/zero-vector-rollout-checklist.md — exported from the claude.ai artifact
Decisions:
  - Enterprise (Sean's personal Windows desktop) is back in use; every Windows / Enterprise mention stays (Sean).
  - Merging the two mechanization branches stays Sean's call (^pc-51).
  - MEMORY.md stays on-demand; adding it to the start read breaks the 17,000 session-floor budget.
  - The employer-substance baseline pools session-log.md + session-log-archive.md, so compaction cannot trip H25.
Evidence:
  - Install round + re-pin `1108a00` + doctor heal @ ~/.config/snds-workspace and ~/.claude (`workspace-doctor.sh --check`) — verified
  - Full harness @ `workspace-harness.py` outside the sandbox — verified (PASS, 0 failing)
  - Workspace pushes @ github.com/snds/workspace (main...origin/main; pre-push gate green) — verified
Pending added:
  - ^pc-51 merge the mechanization branches; ^pc-52 save PlanetCompiler phase 6; ^pc-53 Enterprise machine layer; ^pc-54 DSDS 0.20 → 0.22
Pending resolved:
  - ^pc-16 superseded; ^pc-04 pruned (SEA-11 closed); ^pc-12(d) Meridian collapse
Project status changes:
  - Enterprise PC: retired → active (machine layer not installed)
  - 04-unraidTheme → 27-unraidTheme (machine-local)
Next:
  - Sean: rebase + merge `worktree-b-fixes-b1-b10` and merge `claude/kind-diffie-41820e`, then re-pin (^pc-51)
  - Sean: one Centric push from Claude closes ^pc-50 + ^pc-09; DSDS decision (^pc-54); Enterprise install route (^pc-53)
  - Open Agent Engine filing skipped: the personal Linear lane MCP did not connect this session; ^pc-51–^pc-54 have no issues yet
--- END BLOCK ---


### 2026-10-14 — Fontface renumbered 24 → 25; its baton now syncs through git

SessionID: 2026-10-14-work-mbp-renum25
--- SESSION BLOCK ---
Date: 2026-10-14
Machine: Work MacBook Pro
Surface: Claude Code (desktop) · side session of the GitHub-route landing session
Agent: Claude Opus 5.5
Project(s): 25-fontface, 24-vale (index only)
Summary: Two projects held number 24. Mailbird (2026-10-13) was already on GitHub; Fontface
(2026-10-12) was older but had never been committed, because `.gitignore` had no allow-entry for
its folder. Sean chose: Mailbird keeps 24, Fontface moves to 25 (same rule as 22: whoever reaches
GitHub first keeps the number), and Fontface's baton is now tracked like 21–24. The folder was
untracked, so it moved with a plain `mv`, not `git mv`; Mailbird did not change at all.
Decisions: project numbers go to whoever reaches origin first (now applied twice: 22, 25).
Changed: 07-projects/25-fontface/{README,SESSION-STATE}.md (renamed from 24-fontface, now tracked),
.gitignore (allow-entry), _PROJECTS.md, 06-context/project-registry.md, 06-context/project-context.md.
Verification: no `24-fontface` references remain except the history note. validate-integrity went
from 3 errors (the untracked Fontface links) to 0. nightly rebuild wrote 0 files.
Incident: a sibling session's accidental `git reset --hard` at 07:37 PDT wiped the three index
edits. The Fontface files and .gitignore were restored by that session; the three index edits were
rebuilt from this session's transcript (the staged Fontface lines plus the 25 renumber). Nothing lost.
Pending: none for the renumber.
--- END BLOCK ---

### 2026-10-13 — Walls: one GitHub route for every surface; file edits are their own class

SessionID: 2026-10-14-work-mbp-ghroute
--- SESSION BLOCK ---
Date: 2026-10-13 (landed 2026-10-14)
Machine: Work MacBook Pro
Surface: Claude Code (desktop) · session cb042892-48fa-4e0e-864c-1fec1fe4e8fd
Agent: Claude Opus 5.5
Project(s): 19-workspace-brain (walls)
Summary: Sean was blocked switching GitHub accounts, fighting the gates, and unable to comment,
open issues or merge. Diagnosis: six stacked gate layers. Claude's gh knew only `snds`; gh cannot
verify TLS or read the keychain inside Claude Code's sandbox; P31 denied plain file edits on an
employer default branch; the auto-mode profile named ~/fontface as the only trusted repo; and
GitHub never lets Sean approve his own PRs, which Claude opens as him. Built (Sean chose "Build all
four", merge after a GitHub rule change): 09-tools/gh_route.py (pinned) routes every GitHub login by
repo owner for git (bin/git-credential-ws) and gh (bin/gh, linked as ~/.local/bin/gh); overlay v6;
the lanes include carries the route and sends routed owners' SSH forms over HTTPS; file writes are
class `edit` (never branch-checked); commit and push on default stay denied. Merged origin/main and
pushed main (7 stuck local commits went up).
Decisions: decision-claude-employer-surface amendment 2026-10-13. The employer insteadOf lives only in
the lanes include, not the tracked overlay (H25 employer-substance). No admin-override merges.
Changed: 09-tools/{gh_route,git_lanes,wall_guard,profile_resolve,pr-desk,test-validators}.py,
00-bootstrap/doctor/{pin_lib,installers,render_shims}.py, 00-bootstrap/dist/{gh,git-credential-ws,
claude-overlay.env,git/lanes/ws-lanes.inc}, devices.json, surfaces.json, action-policy.json (+fixture),
fixtures (wall_guard, git_lanes, identity), .gitignore, the decision note.
Verification: pin checks 7/7 (profile_resolve 406/406 outside the sandbox), installers 72/72,
git_lanes 67/67, render_shims 67/67, affected test-validators classes green, ruff clean,
employer-substance clean. Harness red only on pre-existing items (evidence-grades census from the
mechanization review) and sandbox-environment timeouts (nightly 74/74 outside the sandbox).
Pending: Sean runs --install-pin, --install-git-hooks, --install-claude-overlay (in that order) and
starts a fresh session; updates the auto-mode profile and /sandbox (gh, git) himself; changes GitHub
rules on the two merge-list repos. Then ^pc-09 and ^pc-50 can close after one real Centric push.
Incident: a stray `git reset` during landing unstaged other sessions' work on main; restored exactly
from the landing stash's index tree (no content lost). Two projects share number 24 (mailbird, fontface).
--- END BLOCK ---

### 2026-10-13 — Mailbird (working name): research + Phase 0 foundation

SessionID: 2026-10-13-cloud-mb24
--- SESSION BLOCK ---
Date: 2026-10-13
Machine: Claude cloud session (no local device)
Surface: Claude Code (web) · session_0144yFcMoSfdF3X1gnyuaC76
Agent: Claude Opus 5.5
Project(s): 24-vale (github.com/snds/Mailbird, personal-solo, public)
Summary: Started a cross-platform PIM super app with mail, calendar, contacts, and notes.
Research covered competitors and protocols. The OSS license audit verified every dependency. Then
the scaffold went up: a React + shadcn (Base UI, Nova) mobile-first shell, 3-tier tokens, Material
Symbols through a local shadcn transform, a Tauri 2 shell, and a Rust capability matrix. It is in
PR #1.
Decisions: the Material Symbols variable font is drawn inside an <svg>, which keeps shadcn's svg
selectors and the live axes. Icon axes are @property tokens. Tauri 2 everywhere, with Capacitor as
the mobile fallback. Mail stays on the device to limit Google CASA scope. Notes are Markdown + Yjs,
with import instead of sync for Keep and Apple Notes.
Changed: 07-projects/24-vale/{README,SESSION-STATE}.md, _PROJECTS.md.
Verification: in the code repo, lint, build, cargo test (4), and cargo check of the shell pass.
Phone, tablet, and desktop screenshots checked.
Pending: product rename (name collides with Mailbird, Inc.); Tauri mobile spike.
--- END BLOCK ---

### 2026-10-08 — Emphasis Engine: native examples for 12 design systems + knowledge survey

SessionID: 2026-10-08-cloud-ee7n4t
--- SESSION BLOCK ---
Date: 2026-10-08
Machine: Claude cloud session (no local device)
Surface: Claude (claude.ai, cloud workspace) · session_013599uzq7Yw95BjZS2GJFrB
Agent: Claude Opus 5.5
Project(s): emphasis-engine (github.com/snds/emphasis-engine, personal-solo)
Summary: Built native example pages for 12 design systems in Emphasis Engine. Each one uses the
system's own components and guidelines and lives on its own iframe page. The app sends the solved
theme by postMessage, and a service worker precaches every page. Earlier the same day: a
Photos-style phone editor, with a tick scrubber, color strips, a bottom dock and sheets. Recorded
what theming each system taught us as knowledge entries, plus ranked ideas for the Centric design
system.
Decisions: info must never alias brand. Component tokens must be var() references. The kit's
restore never overwrites provider-written variables.
Changed: 08-knowledge/design/ds-native-theming-survey.md (hub), ds-native-<13 systems>.md,
centric-ds-ideas-from-ds-survey.md, 08-knowledge/_INDEX.md, 02-shared-references/knowledge-hints.json.
Verification: vault-health clean; validate-integrity, validate-links, build-related, check-secrets
(incl. employer-substance baseline), validate-workspace, and the dispatcher self-test all pass.
Later the same session: fixed the profile bugs at the root, in the probe and generator. Generated
profiles are now probed from the native pages. Each trace is confirmed by a second sentinel pass.
Scoped stock values are read from the declaring rule, and status names beat chroma (selectors
count). Ant Design and Coinbase CDS take the solved values in their theme objects. The lessons are
in the survey entry's "Probing a design system from outside" section.
Pending: none for this thread.
--- END BLOCK ---

### 2026-10-06 — Claude becomes an employer-approved surface

SessionID: 2026-10-06-work-mbp-cl7e01
--- SESSION BLOCK ---
Date: 2026-10-06
Machine: Work MacBook Pro
Surface: Claude Desktop / Cowork (linked to this computer; tests run in a cloud copy with git 2.54)
Agent: Claude Opus 5.5
Project(s): 19-workspace-brain
Summary: Centric moved its agent tooling to Claude. Retired the "every Claude surface is personal-only"
rule. Claude now follows the same device and identity model as Cursor and Codex, and Centric repos
run under centric-engineering (branch → PR → human review). Kept the walls: personal content never
lands in an employer repo (I1 at the floor and in the guard, now for Claude too); conduct binds Claude
through P30–P32 and a new floor rule that refuses employer default-branch, unreadable-default and
non-branch pushes (I2); credentials stay scoped per repo (snds over HTTPS with Claude's gh; Centric over
the github-work SSH alias and the device-default gh).
Decisions: [[decision-claude-employer-surface]] (new; supersedes the Claude exception in
[[feedback-credential-scoping]], whose old text is quoted in its History). Sean said the Claude login
account is not an identity key: a personal account may do Centric work when the content stays in
Centric repos and project folders. Work devices = Work MBP only (default). No employer content in
personal claude.ai memory, Projects or artifacts (default).
Changed: action-policy (P11–P14 retired, P30–P33 cover claude, P21 scoped to third-party/unknown),
devices (IR1 personal repos only, I2 all-agent branch rule), profile_resolve (identity, floor, cached
HEAD reads), wall_guard (R3 for Claude; off-device R1 denies; R7 notice), render_shims (no transport
block; employer identity include; work-device permissions), installers, session-status, closure,
intent-run, beacons and every dist beacon, docs, and the wall_guard, identity, closure, git-lane and
action-policy fixtures. New wall_guard cases prove a personal identity into an employer repo is still
denied (R3) for Claude.
Verification: nightly --phases rebuild OK; workspace-harness all lanes PASS (44 quality gates,
connections, tokens) with git 2.54, where the hook-level floor fixtures run instead of skipping.
Committed separately first: the in-flight plain-language change (ec31408).
Next: ^pc-50 — reinstall the Claude overlay on each Mac, re-paste BEACON.md into the claude.ai profile,
--install-pin; Centric HTTPS fallback for Claude; prove Claude Code prompt routes in an employer cwd.
--- END BLOCK ---

### 2026-09-30 — Catalogue leftover primitives

SessionID: 2026-09-30-work-n8p4
HostSession: 96ff1652-9409-4c69-925c-b886a0451f97
--- SESSION BLOCK ---
Date: 2026-09-30
Machine: Work MacBook Pro
Surface: Cursor
Project(s): employer repo (see H25)
Summary: Closed leftover catalogue docs work. Substance stays on the employer tracker.
Evidence:
  - employer pull request merge and CI success read back from the tracker — verified
Pending resolved:
  - Remaining shipped primitives get docs pages and Storybook entries.
Next:
  - Continue remaining waves when asked. Do not bump the host pin.
Employer repos (H25 limits):
  - emp-58e872c4 — branch-pr
--- END BLOCK ---

### 2026-09-30 — close employer session

SessionID: 2026-09-30-work-mbp-k4m9
HostSession: e99647e9-a32b-43b0-a19e-9300741158c6
--- SESSION BLOCK ---
Date: 2026-09-30
Machine: Work MacBook Pro
Surface: Cursor
Project(s): employer repo (see H25)
Summary: Closed the session. Substance stays on the employer tracker.
Evidence:
  - merge and issue-close receipts read back from the employer tracker — verified
Next:
  - Human review of the open employer pull request
Employer repos (H25 limits):
  - emp-fa196873 — branch-pr
--- END BLOCK ---

### 2026-09-29 — Intent declarations for human review

SessionID: 2026-09-29-work-k4m2
HostSession: 66dadf59-2524-4185-96e1-822e497b1286
--- SESSION BLOCK ---
Date: 2026-09-29
Machine: Work MacBook Pro
Surface: Cursor
Project(s): workspace-brain
Summary: Two employer intent declarations were opened for human review. One has since merged; the other was closed without merging. Approval text still waits on a human commit, because an agent trailer blocks that line. A one-time inventory of workspace-derived files was printed in chat only.
Evidence:
  - Intent declaration merge state read back from the hosting forge — verified
Decisions:
  - Approval text is recorded only after a human merge, and not by an agent commit.
Pending added:
  - Record approval on the merged intent file with a human commit. Decide whether the closed declaration should be reopened.
Next:
  - Human commit for the approval line. Human decision on the closed declaration.
Employer repos (H25 limits):
  - emp-f0d5b1d5 — branch-pr
  - emp-95addf9e — branch-pr
--- END BLOCK ---


### 2026-09-30 — close employer session

SessionID: 2026-09-30-work-mbp-k4m9
HostSession: e99647e9-a32b-43b0-a19e-9300741158c6
--- SESSION BLOCK ---
Date: 2026-09-30
Machine: Work MacBook Pro
Surface: Cursor
Project(s): employer repo (see H25)
Summary: Closed the session. Substance stays on the employer tracker.
Evidence:
  - merge and issue-close receipts read back from the employer tracker — verified
Next:
  - Human review of the open employer pull request
Employer repos (H25 limits):
  - emp-fa196873 — branch-pr
--- END BLOCK ---

### 2026-09-29 — Intent declarations for human review

SessionID: 2026-09-29-work-k4m2
HostSession: 66dadf59-2524-4185-96e1-822e497b1286
--- SESSION BLOCK ---
Date: 2026-09-29
Machine: Work MacBook Pro
Surface: Cursor
Project(s): workspace-brain
Summary: Two employer intent declarations were opened for human review. One has since merged; the other was closed without merging. Approval text still waits on a human commit, because an agent trailer blocks that line. A one-time inventory of workspace-derived files was printed in chat only.
Evidence:
  - Intent declaration merge state read back from the hosting forge — verified
Decisions:
  - Approval text is recorded only after a human merge, and not by an agent commit.
Pending added:
  - Record approval on the merged intent file with a human commit. Decide whether the closed declaration should be reopened.
Next:
  - Human commit for the approval line. Human decision on the closed declaration.
Employer repos (H25 limits):
  - emp-f0d5b1d5 — branch-pr
  - emp-95addf9e — branch-pr
--- END BLOCK ---

### 2026-09-27 — PlanetCompiler living roadmap
SessionID: 01a08bae-ad4a-7dc1-bfb2-f6d79fdd25fe-roadmap

--- SESSION BLOCK ---
Date: 2026-09-27
Agent: Codex
Surface: Codex desktop
Machine: Personal MacBook Pro
Project(s): PlanetCompiler

Created a stable offline HTML roadmap and editable Markdown source in PlanetCompiler at Sean's request. Preserved the full eleven-step plan, six milestones, acceptance gates and 109 checklist entries. Added maintenance instructions to the local AGENTS, README and canonical handoff so future implementation/review checkpoints update the same artifact. Milestone A remains in progress; no production acceptance was inferred. No background automation was created.

Continuation: Sean directed execution through the roadmap. Added exact resident component reuse and stage/age timing telemetry. Retained all 384 actual components on repeat pose. Five-route cadence 119.76/s; camera gaps improved markedly. Preserved a 45 ms outlier, two non-reproducing repeats, and a lifecycle harness setup failure corrected in a separate passing 53-check run. Core Debug/Release 12/12 pass; seven route records verify and ten scheduling corruptions fail. Updated the living roadmap with two scoped tested tasks; milestone A is still open. Full evidence is PlanetCompiler/evidence/phase-6/reuse/.

Paths: PlanetCompiler/roadmap.html; PlanetCompiler/docs/ROADMAP.md; PlanetCompiler/scripts/build-roadmap.py. Canonical handoff: 07-projects/13-legion/docs/planet-lab-independent/SESSION-STATE.md.
--- END BLOCK ---


### 2026-09-26 — PlanetCompiler true-scale landmark fixture
SessionID: 01a08bae-ad4a-7dc1-bfb2-f6d79fdd25fe-phase6

--- SESSION BLOCK ---
Date: 2026-09-26
Agent: Codex
Surface: Codex desktop
Machine: Personal MacBook Pro
Project(s): PlanetCompiler; independent Planet Lab scoped handoff

Summary: Sean authorized planetary scale with surface reference details. Implemented a complete Earth-radius synthetic cube-sphere with adaptive patch-local geometry, continent/ridge/rolling references, north crater island and distance bands. Native controls reach orbit, approach, low pass, face edge and opposite side. Legion unchanged.

Evidence: Debug and Release pass 12/12 portable suites. Native seven-pose run passes 53/53 checks, including running archive fingerprint and observed pending-stop restoration. Reviewed seven original images; crater is recognizable but markings alias and some local views have weak contrast. No independent adversarial or human phase-six acceptance. Complete final source/binary/artifact hashes are in `evidence/phase-6/manifest.json`.

Correction: Unreal initially skipped relinking a modified external library. Preserved the stale capture run, added archive-dependent compile identity and runtime hash, rebuilt and reverified.

Continuous flights: Added five bounded 20-second routes and actual viewport render-thread callback timestamps. Weighted cadence 119.30/s at 2027 × 1090; worst interval 32.56 ms. This is not GPU presentation FPS. Five real route records verify; twelve planted corruptions fail. A separate six-image descent is excluded from timing. Native build passed. New evidence/source/binary manifest lives in `evidence/phase-6/flight/`; baseline manifest remains historical.

Runtime: Unreal remains open at the crater low view, localhost MCP 8765. New report: http://127.0.0.1:8771/flight/proofboard.html. Prior evidence remains unchanged.

Limits/next: Instrument preparation/upload/publication delay and assess visible detail transitions. Low flights replaced terrain 22 times/20 seconds; camera-to-committed-preparation distance reached 7.26 km at the corner, not a certified geometry error. Collision, streaming/cache, GPU presentation, continuous visual and photographic/geological acceptance remain open.

Commit blocker: The user refreshed ownership cache, but no-remote PlanetCompiler remains unknown. ws-lanes still refuses commit. Requested human-terminal `python3 ~/Projects/workspace/09-tools/profile_resolve.py owners set PlanetCompiler personal`; resolver requires human TTY. No bypass. Stage flight changes together with the already-staged baseline before retrying local commit. Last project commit cdb16a4; no remote.

Handoff: `07-projects/13-legion/docs/planet-lab-independent/SESSION-STATE.md`.
--- END BLOCK ---


### 2026-09-24 — Subatomic token-audit: adversarial review, fixes, PR #20

SessionID: 2026-09-24-work-sub9r2
--- SESSION BLOCK ---
Date: 2026-09-24
Machine: Work MacBook Pro
Surface: Claude Code (desktop app) · Claude Opus 5.5
Project(s): 23-subatomic-design-tokens-course
Artifacts:
  - 09-tools/token-audit.py — 31 reviewed defects + 7 fix-introduced regressions fixed; new TA024; a self-test case per defect
  - 08-knowledge/cross-domain/process-rigor-gaps.md — protocol #6: lint 09-tools scripts locally with ruff (CI-only); review new L3 detectors adversarially
Decisions:
  - Sean asked to commit, open a PR, and merge. The work had already been auto-committed to main as 3daed0f with no review, so the PR carried an adversarial review instead.
  - TA018 is judged per component stylesheet, overriding the review's per-rule walker. Real-data calibration showed per-rule checking flags correct demo CSS.
  - Campaign themes get the sub-brand cosmetic allowlist in code. The docs already said so; the code didn't.
Evidence:
  - PR merged with all 4 CI checks passing @ github.com/snds/workspace/pull/20 → e763ed5 — verified
  - Two Agent Todo issues filed @ Linear personal lane (SEA-35, SEA-36) — verified
Pending added:
  - personal:SEA-35 — token-audit value-level Figma↔code parity
  - personal:SEA-36 — Figma variable scope / publish-set probe
Next:
  - Sean to pick a real (personal) token source for token-audit's first non-demo run. Employer repos only by copying the tool in, per the independence contract.
  - Self-improve backlog, carried from 2026-09-23: prompt-hook lexical misroutes on design-token prose (mvp, light, aliasing, distribution, integration, dependency)
--- END BLOCK ---

### 2026-09-24 — Codex environment probe recorded

SessionID: 2026-09-24-personal-mbp-cdx8f2
--- SESSION BLOCK ---
Date: 2026-09-24
Machine: Personal MacBook Pro
Surface: Codex desktop
Agent: GPT-6 / Codex
Project(s): no project home — session-log only
Summary: Ran the requested environment probe with recording enabled; command exited 0 and the saved record was read back.
Artifacts:
  - 02-shared-references/probes/codex@personal-mbp.json — recorded Codex environment probe; detection remains unverified with a host-family conflict.
Evidence:
  - Probe record creation and JSON read-back @ 02-shared-references/probes/codex@personal-mbp.json — verified; this does not verify host identity.
Notes:
  - Shared session compaction ran during closeout; existing other-session records and unrelated working files remain outside this session's commit.
  - Close-out dispatcher passed harness self-test, connections/token checks, surface trajectories, and vault health.
--- END BLOCK ---

### 2026-09-24 — Env probe record (cursor)

SessionID: 2026-09-24-voyager-q4n8c
--- NANO BLOCK ---
Date: 2026-09-24
Machine: Personal MacBook Pro
Surface: Cursor
Ran `ws hook probe-env --host cursor --via terminal --record` → wrote 02-shared-references/probes/cursor@personal-mbp.json (acting_host cursor via env, verified:true, no conflict). Hook probe status not-installed. No decisions.
--- END BLOCK ---

### 2026-09-24 — Env probe record (claude-code)

SessionID: 2026-09-24-voyager-p7e2k
--- NANO BLOCK ---
Date: 2026-09-24
Machine: Personal MacBook Pro
Surface: Claude Desktop / Cowork (Code tab)
Ran `ws hook probe-env --host claude-code --via terminal --record` → wrote 02-shared-references/probes/claude-code@personal-mbp.json (acting_host claude-code via ancestry, verified:false, no conflict). No decisions.
--- END BLOCK ---


### 2026-09-24 — Zero-Vector wave 0: G4e, promotion batch, re-pins

SessionID: 2026-09-24-work-zv4e
--- SESSION BLOCK ---
Date: 2026-09-24
Machine: Work MacBook Pro
Surface: Claude Code
Agent: Claude Opus 5.5
Project(s): 19-workspace-brain (Zero-Vector wave 0)
Summary: G4e confirmed and closed; G5c dry-run clean; surfaces.json promotion batch; two bug fixes found on the way (ws_hook probe merge, pin_lib nested arming); re-pinned twice, now at 918a329.
Artifacts:
  - 02-shared-references/surfaces.json — claude-code H2/H19 and cursor H19 to enforced-partial; H17/H22 refs verified; codex H19 held back; H17-R7 text
  - 02-shared-references/probes/claude-code@work-mbp.json — re-taken from the agent shell after G4e (overlay v5 present)
  - 09-tools/ws_hook.py — env-only probe record keeps payload-derived detection (+2 self-test cases)
  - 09-tools/prune-our-branches.py — one scan per git common dir (+4 self-test cases)
  - 00-bootstrap/doctor/pin_lib.py — armed guard counts nesting depth (+1 self-test case)
Decisions:
  - Sean: G4e done; run the promotion batch ahead of the G5c apply
  - claude-code H19 promoted to enforced-partial, not enforced (hook core registered only for probes in wave 0)
  - G5c apply not manufactured: no merged-PR branch of ours exists on this device
Evidence:
  - v5 overlay + floor live (`git hook list pre-push` = ws-claude-wall; TestClaudeFloor OK) @ Work MBP Claude session — verified
  - G5c dry-run: vetted, exit 0, zero deletions, credential classes gh:default-account and https:github.com+gh:default-account @ control/receipts.jsonl — verified
  - pin at 918a329 with install-log entry and backup; prune vetted-status = vetted @ ~/.config/snds-workspace — verified
  - harness 36/36 outside the Bash sandbox @ 09-tools/workspace-harness.py — verified
Pending resolved:
  - G4e (Sean); surfaces.json promotion batch; H17-R7 text; prune dedupe; re-pin
Next:
  - G5c apply once a merged-PR branch of ours exists (e.g. cds #50's head after it merges)
  - Personal MBP G3d and G4d
  - Sean: doctor drift (~/.cursor/hooks.json, 4 retired cursor-* scripts, launchd timer, 1 un-acked audit MISS)
  - Follow-up: keep one env_probe per `via` in tracked probe records (finding #2)
### 2026-09-23 — PlanetCompiler camera-following phase 5
SessionID: 01a08bae-ad4a-7dc1-bfb2-f6d79fdd25fe-phase5

--- SESSION BLOCK ---
Date: 2026-09-23
Agent: Codex
Surface: Codex desktop
Machine: Personal Mac, Apple M3 Max
Project(s): PlanetCompiler; independent Planet Lab scoped handoff

Summary: Completed the bounded phase-five camera-driven terrain selection and measured committed-readiness increment in the separate personal-solo PlanetCompiler repository. Final project commit is `cdb16a4` on `codex/planet-compiler-environment`; no remote is configured and no Legion file changed.

Evidence: Debug and Release pass 11/11 portable suites; the independent view oracle passes 91/91 with 17 detected corruptions and four prior regressions; native passes 28/28. Final live evidence records 230 actual submissions, 41 publications, 3,328 collision hits, five Slate lifecycle/control checks and 26 original reviewed captures. The complete checker, its 33 tests, ten evidence-audit tests, project doctor and whitespace checks pass. Its `human_acceptance: pending` field is the immutable pre-review machine-evidence snapshot. Sean subsequently reviewed the Proofboard and accepted the bounded visual approach; whole-planet scale and the original photographic, geological and production gates remain open.

Commit: PlanetCompiler `cdb16a4` (`Complete bounded camera-following terrain evidence`).

Runtime: Unreal stopped cleanly and released 127.0.0.1:8765. The self-contained Proofboard remains served at `http://127.0.0.1:8770/proofboard.html` for Sean's review.

Next: scope a separate whole-planet validation only after a new instruction. It must address traversal/seams, source and tile availability, rebasing, cache/memory bounds, collision continuity, camera cadence and measured production performance. Preserve Legion, the browser prototype, original high-resolution references and adversarial gates.

Review: On 2026-09-23 Sean stated that the intended camera-following visuals hold well for the approach, while the proof remains how it behaves at scale across an entire planetary surface.

Handoff: Canonical live state is `07-projects/13-legion/docs/planet-lab-independent/SESSION-STATE.md`; project evidence index is `evidence/phase-5/phase-report.json` inside PlanetCompiler.

Hook review: the earlier side-tab accent was already removed in PlanetCompiler commit `a0d35bf` and rechecked in the current template and board. No suppression was added and no design-hook issue remains standing.
--- END BLOCK ---

### 2026-09-23 — Zero-Vector wave 0: fix round, publish, decisions, D5

SessionID: 2026-09-23-work-4602a8
--- SESSION BLOCK ---
Date: 2026-09-22 to 2026-09-23 (one conversation; resumed as 4602a8c3 after 42c33259 compacted)
Machine: Work MacBook Pro
Surface: Claude Code (Mac desktop app) · Claude Opus 5.5
Project(s): 19-workspace-brain (Zero-Vector harness plan v1.1, wave 0)
Summary:
- Wave 0 (H16, H19, H24, H2, H22, H17, H25, H1, H3) built in intent worktrees T1–T8, verified by three
  lenses (T10), fixed in T11 (23 fixes, including the walls F-01/F-02 floor blockers). Sean published
  it: `main` fast-forwarded to `7fefad5`.
- Harness triage: three red gates were all Claude Code sandbox effects (xcrun cache unwritable, `ps`
  denied). With the real git the harness passed 35/36; profile_resolve passed 340/340 outside the
  sandbox. The harness now prints an environment note naming those fingerprints and the fix.
- Durable preference (a56782a): give Sean commands only when they are ready to run now.
- Sean's decisions: walls F-11 pinned in wave 1 (declared residual until then); tests F-07 keep
  blocking; D5 employer email domain `centricsoftware.com` (landed `6d30676`, exact match, three
  reviewers clean); D7 three H25 parts to wave 1. Recorded in `1e217b1`. F-14 recommendation given;
  waiting on Sean.
- Ten merged intent worktrees removed (branches kept). T10/T11 findings register saved to held.
- Queue: ^pc-47 gains the work-email finding (5 lines in 3 tracked files; scan does not count the
  domain yet). New ^pc-48: router fires on task notifications (X2); ritual nag false alarm on resume.
Next: Sean's F-14 call. If yes, move the H17 mechanics to a held register, rewrite `coverage.H17` at
class level, and record the visibility rule in 00-context-profiles.md, before the first `--install-pin`.
--- END BLOCK ---

### 2026-09-23 — Subatomic design-tokens course: capture, synthesis, token harness

SessionID: 2026-09-23-work-sub8f6
--- SESSION BLOCK ---
Date: 2026-09-23
Machine: Work MacBook Pro
Surface: Claude Code (desktop app) · Claude Opus 5.5
Project(s): 23-subatomic-design-tokens-course (new)
Summary: Sean logged into Brad & Ian Frost's *Subatomic: The Complete Guide To Design Tokens* in the in-app browser. The course explicitly offers downloads, and Sean approved them for this course only; project 22's no-video rule stands. Mapped all 372 items through the Thinkific player API at human pace. A paced, resumable downloader pulled 360 1080p Wistia videos, 358 course transcripts plus Wistia captions, slides, lesson notes and 7 demo repos (5.4 GB, 0 errors) into `<Projects>/subatomic-design-tokens-course/`, outside the vault. Wrote original notes for every chapter; delegated agents drafted Ch5–8 under a no-transcript contract. Graduated the doctrine:
- knowledge `design-token-architecture`, which includes a Curtis-vs-Frost disagreement table
- skill `token-architecture`, an L2 command hub under `ds-advisor`
- L3 detector `09-tools/token-audit.py`: 23 rules, self-tested, and calibrated on the course's own demo repo, where it found 3 genuine contrast failures, 1 dark-theme drift and 15 CSS literals, and fixed 5 false-positive classes
- a counter-stance note in framework #09
- cross-links in `fe-design-tokens` / `design-system-ops` / `tokens-and-naming.md`
- close-out detectors, knowledge hints, a trigger route, and routing corpus cases (52/52)
Also captured the process lesson in `08-knowledge/cross-domain/in-app-browser-bulk-capture.md`. All write-quality validators pass.
Pending:
- `token-audit.py`: value-level Figma↔code parity (TA014 checks names only)
- MCP probe for Figma variable scopes and the publish set
- Self-improve: lexical misroutes seen in prompt hooks this session. `mvp`→sci-linear-algebra, `light`→imaging-foundations, `aliasing`→native-visual-eval, `distribution`→sci-probability-stochastic, `integration`→science-foundations and `dependency`→sec-supply-chain all fired on design-token prose. Tighten those triggers and add forbid cases.
--- END BLOCK ---

### 2026-09-22 — Zero-Vector research and additive harness plan

SessionID: 2026-09-22-work-zv7h
--- SESSION BLOCK ---
Date: 2026-09-22
Machine: Work MacBook Pro
Surface: Claude Code (desktop app) · Claude Opus 5.5
Project(s): 19-workspace-brain
Summary: Researched Zero-Vector Design (site, Investiture tooling, Open Vector curriculum, Labrador) at a human reading pace. No AI or bot blocking was found. The upstream repos have no LICENSE file, so everything was synthesized clean-room. Planned an additive harness: 15 components in 4 waves, report-only first. The plan went through two multi-agent workflows (8 mappers; 3 designers, 3 judges, a synthesizer, 3 refuters, a reviser and a defect verifier). Healed the registry drift at HEAD.
Decisions:
  - Adopt ZV's patterns, not its tools or ideology. The employer walls and DS practice stand.
  - Project intent goes in a README block or PROJECT.md, not in the living coordination spec.
  - Nothing new is always-loaded, and nothing blocks before wave-2 telemetry and Sean's opt-in.
Evidence:
  - Registry drift healed @ 6cac460: build-registry --check 0, evaluate-skill-routing 49/49 — measured by 09-tools/build-registry.py
  - Validator chain green (16 checks) plus workspace-harness --connections --tokens PASS; floors unchanged at 10,384 / 15,440 — measured by 09-tools/workspace-harness.py
  - close-out-dispatch --run rc=0 (self-improve detectors). The plan's content is judgment-checked by the adversarial panel, not detector-verified.
Next:
  - Sean decides wave 0–1 (see ^pc-45 and the plan's "Decisions needed")
  - Once wave 0 is approved: H1 heal sequencer, H3 intent-run hardening, H2 resolver plus playbook sign-off
--- END BLOCK ---

### 2026-09-22 — Overlay rhythm and Lexical consume

SessionID: 2026-09-22-work-q4n8
--- SESSION BLOCK ---
Date: 2026-09-22
Machine: Work MacBook Pro
Surface: Cursor
Project(s): Centric design system, SaaS PLM prototype
Summary: Visual QA on menus, fields, page chrome, and comments. CDS #57 and proto #91 merged. Proto #92 consumes the rich text editor now that ./rich-text-editor is on cds main.
Decisions:
  - Menu rows share one nested radius on all four corners
  - Pages must not import a CDS named export that is not on main
  - Lexical consume waited until CDS #57 merged
Evidence:
  - CDS #57 merged @ github.com/cpes-software/cds/pull/57 — verified
  - Proto #91 merged @ github.com/cpes-software/saas-plm-prototype/pull/91 — verified
  - Proto #92 opened @ github.com/cpes-software/saas-plm-prototype/pull/92 — verified
Next:
  - Watch proto #92 Pages build and merge when it is green
--- END BLOCK ---

### 2026-09-21 — cui #413 drop widget deps

--- SESSION BLOCK ---
Date: 2026-09-21
Project(s): 19-workspace-brain (centric-ui #413)
Summary: Alex was right — the host must not declare CDS widget libraries. Removed `input-otp` and `react-day-picker` on cui #413 (`022c468`) and replied on both threads. Encoded the boundary in eng-foundations, #14, #18, ds-advisor, fe-component-architecture, and [[abstraction-hides-its-dependencies]].
Shipped:
  - centric-ui `022c468` on `feat/consume-cds-shadcn-federalization` — replies https://github.com/cpes-software/centric-ui/pull/413#discussion_r4068404303 and #discussion_r4068404401
  - Knowledge [[abstraction-hides-its-dependencies]]
Left open:
  - npm still installs both as required `@centric/ui` peers (`peer: true`). Hiding that install is a CDS change (real dependency, or optional peer off the barrel). Not started. Do not bump `cds.pin`.
  - Sean reviews cds #50. Do not agent-merge.
--- END SESSION BLOCK ---

### 2026-09-21 — proto #87 Pages build, CDS split

--- SESSION BLOCK ---
Date: 2026-09-21
Agent: Grok 4.7 / Cursor
Surface: Cursor
Machine: Work MacBook Pro
Project(s): saas-plm-prototype (proto #87); cds (prompt only, repo not edited)
Summary: Proto #87 Pages build failed because `DisclosureChevron` is not exported from CDS `DetailSection`. Host chevron restored and pushed (`6bcd04e`). Sheet flush/border and the centered section chevron are CDS defaults. Paste-ready prompt left in chat for a CDS-rooted session.
Evidence:
  - Pages job https://github.com/cpes-software/saas-plm-prototype/actions/runs/35671930108/job/106570081611 — verified (missing export)
  - Local `npm run build` after `6bcd04e` — verified (`build-ok`)
  - Chevron centering on Classic blue Where Used — not verified (no browser pass)
Decisions:
  - Unblock Pages with the host `expand_more` icon. Do not invent `DisclosureChevron` on the proto.
  - CDS owns sheet `gap-0` + `border-border`, and one centered section chevron on the existing `./DetailSection` subpath.
Next:
  - Open Cursor on `/Users/sean.sands/Projects/cpes-software/cds` and paste the prompt from this chat. Branch and PR. Do not merge. Do not edit the prototype in that chat.
  - After that PR is on cds `main`, drop the proto sheet `gap-0 border-border` override and consume the centered chevron.
--- END BLOCK ---

### 2026-09-21 — cui #413 peer replies

SessionID: 2026-09-21-work-c4p13
--- SESSION BLOCK ---
Date: 2026-09-21
Machine: Work MacBook Pro
Surface: Cursor
Project(s): 19-workspace-brain (centric-ui #413)
Summary: Replied on centric-ui #413. `input-otp` and `react-day-picker` are required `@centric/ui` peers re-exported from the barrel; the app does not use them yet.
Evidence:
  - Review replies @ https://github.com/cpes-software/centric-ui/pull/413#discussion_r4068308656 and #discussion_r4068308733 — verified (gh api read-back)
Next:
  - Sean reviews cds #50. Alex has the peer explanation on cui #413. Do not agent-merge. Do not bump a host cds.pin.
--- END BLOCK ---

### 2026-09-21 — cds #50 CodeQL green

SessionID: 2026-09-21-work-k7m2
--- SESSION BLOCK ---
Date: 2026-09-21
Machine: Work MacBook Pro
Surface: Cursor
Project(s): 19-workspace-brain (cds #50)
Summary: Cleared the remaining CodeQL failure on cds #50. Polynomial CSS scans are now linear. Checks green at a346322.
Decisions:
  - Keep declaration and var() match behavior; change only the scan method.
Evidence:
  - CodeQL and CI on cds #50 @ a346322 — verified (gh pr checks)
Next:
  - Sean reviews cds #50. Do not agent-merge. Do not commit cds canvases/.
--- END BLOCK ---

### 2026-09-18 — Figma Icons family (all ligature text selected)

SessionID: 2026-09-18-work-figma-icon-family
--- SESSION BLOCK ---
Date: 2026-09-18
Agent: Cursor Grok 4.6
Surface: Cursor
Machine: Work MacBook Pro
Project(s): 02-centricPLM
Summary: Resumed the Aug 19 Icons catalog thread on Centric SaaS PLM DS Figma (`o6o1ZuGHxDow2vHLuYXT6X`, Icons page `4:2`). Plugin session still cannot load bare `Material Symbols` or `Material Symbols Outlined` (only Rounded + Sharp). Selected every ligature TEXT in every variant (8,362 nodes / 4,181 sets) so Sean can set the family in the Type panel. Fill: 1 on new Style=Filled variants is still pending after the family change.
Decisions:
  - Default family is `Material Symbols` (no Outlined/Rounded/Sharp suffix). Outlined is the default axis state; filled is FILL=1, not a second family.
  - Do not assign Rounded/Sharp as a stand-in. Plugin cannot `loadFontAsync` the target family — Type panel only.
Evidence:
  - `listAvailableFontsAsync` (1,938 families): no exact `Material Symbols`; no `Material Symbols Outlined`
  - Canvas families at select time: Outlined 4,244 · Rounded 4,100 · `Material Symbols` 18
  - Selection applied: 8,362 TEXT nodes
Pending added:
  - After family apply: select only Style=Filled TEXT on newly added icons → set Fill: 1
  - Then publish the Figma library (`^pc-18`)
Next:
  - Confirm Type panel family is `Material Symbols` on the current selection (re-select all icon TEXT if the selection dropped).
  - Ask an agent to select new-icon Style=Filled TEXT only, then set Fill: 1.
  - Spot-check Icons + publish.
--- END BLOCK ---

### 2026-09-18 — CDS ShadCN federalization instance 0 (local)

SessionID: 2026-09-18-work-cds-fed
--- SESSION BLOCK ---
Date: 2026-09-18
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): employer cds (PR #48); centric-ui chat root only
Summary: Instance 0 wrap pass is local on cds `feat/shadcn-federalization` @ `5b21ec9` (10 ahead of origin / PR #48 @ `8da550c`). True stock L0 + extras wrap + ShadCN vs CDS Storybook exists only for Button, Input, Badge. Remaining L0 files are previous CDS implementations moved under `vendor/shadcn`, not restored stock. Chat was rooted in centric-ui so every cds write prompted Allow; `move_agent_to_root` aborted. Sean takes a new chat with folder `/Users/sean.sands/Projects/cpes-software/cds`. Not pushed. Storybook on :6006 was stopped.
Decisions:
  - Keep local until Sean reviews. No push, no PR merge, no cui `cds.pin` bump.
  - Public API stays additive. Extras on the wrap, not in L0, once stock is restored.
  - Do not run `npm run shadcn:sync` until it merge-adds sibling checksums (today it rewrites the map to `tailwind.css` only).
  - Progress stays native `<progress>`; AspectRatio stays CSS `aspect-ratio`. StatusPill/TypeTag stay laterals, not Badge.
  - Resume in a CDS-rooted Cursor folder. Do not keep editing cds from a centric-ui chat.
Evidence:
  - cds `feat/shadcn-federalization` @ `5b21ec9` — 10 local commits ahead of origin — verified
  - `l0:check` 52 files; stock stories only `{button,input,badge}.shadcn.stories.tsx` — verified
  - cds PR #48 still the origin tip @ `8da550c` — not updated this session
Pending resolved:
  - Isolated wrap worktrees merged locally (button/input/badge/rest)
  - Unused modules thin-wrapped into L0 (still CDS-as-L0, not stock)
Next:
  - Open Cursor on `/Users/sean.sands/Projects/cpes-software/cds`. Restore stock L0 + extras wrap + `*.shadcn.stories.tsx` for every remaining checksum module. Then fix `shadcn:sync`. Still no push until Sean reviews.
--- END BLOCK ---

### 2026-09-17 — Phosphor consume (cds #46 / proto #84)

SessionID: 2026-09-17-work-ph84
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 19-workspace-brain; employer cds (#46); saas-plm-prototype (#84)
Summary: Dual-set Icon landed on cds `main`. Proto consume PR is merge-ready: header Phosphor toggle, Vite 8 CSR resolve, lint-ds semantic tokens. Not merged. Harvested later-breakers into [[cds-host-consume-order]].
Decisions:
  - Catalog names stay Material ligatures; `set` is renderer only.
  - `cds-exports-check` does not catch named exports on an existing subpath, nor Rolldown CSR maps.
  - New proto files must author semantic color tokens; copying a baseline leak still fails the ratchet.
Evidence:
  - cds #46 MERGED @ https://github.com/cpes-software/cds/pull/46 — verified
  - proto #84 MERGEABLE CLEAN @ https://github.com/cpes-software/saas-plm-prototype/pull/84 — verified
  - proto #84 not merged — verified
Pending resolved:
  - Dual-set Icon on cds `main`
  - Proto consume PR opened and CI green
Next:
  - Human merge of proto #84 if wanted. Do not agent-merge.
--- END BLOCK ---


### 2026-09-17 — late close: cui PR 312 quality gate

SessionID: 2026-09-17-work-pr312
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 02-centricPLM (centric-ui advisory)
Summary: Closed an Aug 18 Cursor thread on cui [#312](https://github.com/cpes-software/centric-ui/pull/312) Quality gate. Knip `unused` failed: `@xyflow/react` is imported by FlowCanvas but marked optional in `packages/ui/package.json`. Typecheck, lint, format, duplicates, and tests passed. Verdict then was do-not-merge. PR later merged 2026-08-18 with the check still red. No employer code written this close.
Decisions:
  - Optional peer + unconditional import is a real knip fail, not a flake.
  - Employer merge stays human-owned; this thread does not reopen #312.
Evidence:
  - Quality gate `unused` @ https://github.com/cpes-software/centric-ui/actions/runs/31852905498 — verified
  - PR 312 MERGED 2026-08-18T14:31:38Z with Quality gate still FAILURE — verified
Next:
  - Resume only if Sean asks. Live baton stays lint:ds / cui #398.
--- END BLOCK ---

### 2026-09-17 — leftover cds consume closed (#77 / #78)

SessionID: 2026-09-17-work-cds78
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 19-workspace-brain; employer saas-plm-prototype (#77, #78); cds (#35)
Summary: Closed the leftover consume thread. cds #35 landed Toaster / `./sonner` / SplitDragHandle / ChipMultiSelect. Proto #77 merged host chrome without later commits; #78 cherry-picked the leftovers onto `main` (`adac92b`). Gate `cds-exports-check` is on proto `main`. Merge-before-late-push drops follow-ups the same way squash does. Workspace plan-ahead skill already on vault `main`.
Decisions:
  - Overlay ≠ Pages `main`; print numbered order + first later-breaker before dual-repo consume.
  - centric-ui consume of host-chrome APIs is a later pass — do not start until Sean names it.
Evidence:
  - proto #78 MERGED @ https://github.com/cpes-software/saas-plm-prototype/pull/78 (`adac92b`, 2026-09-11) — verified
  - proto #77 leftovers on `origin/main` @ `adac92b` ancestor — verified
Pending resolved:
  - cds #35 then proto re-export Toaster / SplitDragHandle / ChipMultiSelect
  - Pages gate so overlay-ahead cannot hide missing `main` exports
Next:
  - centric-ui host-chrome consume only if Sean names it (employer proto HANDOVER).
--- END BLOCK ---


### 2026-09-17 — collaborative canvas rec (employer ui)

SessionID: 2026-09-17-work-cvrec
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 02-centricPLM (centric-ui advisory)
Summary: Closed an Aug 19 Cursor thread on a license-free collaborative canvas for PLM (review, whiteboard, vision board, print markup, optional 3D). Recommendation only — no employer code, PR, or spike. No employer architecture written into this vault.
Decisions:
  - Embed the MIT editor; do not buy a vendor workspace product as the PLM canvas.
  - Own a session/room plus pluggable surfaces; do not search for one library that also does 3D.
  - Keep domain markup and 3D as separate surfaces. License-key SDKs are out while “no license” holds.
Next:
  - Resume only if Sean asks. No c8 issue filed (movement-only; no employer home for an unsolicited rec).
--- END BLOCK ---


### 2026-09-17 — Supplier Portal polish session close (proto)

SessionID: 2026-09-17-work-supplier-portal-close
--- SESSION BLOCK ---
Date: 2026-09-17
Agent: Cursor Composer
Surface: Cursor
Machine: Work MacBook Pro (CS-K746DRWXY1)
Project(s): saas-plm-prototype (cpes-software)
Summary: Closed a resumed Supplier Portal polish thread. Work already on proto `main` via merged PRs #14–#16 (Aug 2026): single-company portal, My Home insights/welcome, LandingDataTable landings, seeded POs, host Header → Supplier Portal Demo, portal avatar email links, demo hash **push** for Back/Forward. No new uncommitted portal work from this baton; checkout was on `feat/page-composer-model` (untracked `canvases/` left alone).
Decisions:
  - Portal demo is Performance Fabrics only (no company switcher).
  - Waiting On: Needs you / Awaiting buyer. Complete cards: Completed on + success hover.
  - Demo navigations push `location.hash` (not `replaceState`) for Back/Forward.
Artifacts:
  - https://github.com/cpes-software/saas-plm-prototype/pull/14 (merged)
  - https://github.com/cpes-software/saas-plm-prototype/pull/15 (merged)
  - https://github.com/cpes-software/saas-plm-prototype/pull/16 (merged)
Pending added:
  - Optional: Sean Miro board catalog for further portal gaps (offered; board not sent).
Next:
  - If continuing portal: send Miro share/export, or pick next surface from proto HANDOVER.
  - Unrelated: `feat/page-composer-model` + untracked `canvases/` — separate thread.
--- END BLOCK ---

### 2026-09-17 — centric-ui workflowAuthor PR #282 closeout

SessionID: 2026-09-17-work-wf282
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.5
Project(s): 02-centricPLM (centric-ui workflowAuthor), saas-plm-prototype (pickup context only)
Summary: Picked up Aug workflow-authoring thread; rebased `feat/workflow-author-typed-step-editors` onto main (clean); fixed Technical-mode test gating; marked PR #282 ready; Prettier quality-gate fix pushed. PR is MERGED (2026-08-14) with green checks. Logged durable auth fact: cloud Unauthorized API ≠ GH PAT.
Decisions:
  - Technical mode off by default; JSON rails / raw step JSON / Export opt-in; Common vs Advanced palette.
  - Cloud API identity lives in `.env.local` as `VITE_API_KEY` + `VITE_SERVICE_NAME` — not a GitHub PAT.
Evidence:
  - PR #282 merged @ https://github.com/cpes-software/centric-ui/pull/282 (sha 06672954) — verified
Pending resolved:
  - Finish / land workflowAuthor typed editors + Technical mode (PR #282)
Next:
  - Optional wedges still open if product wants them: richer Call beyond HTTP; typed `for` / `fork` / `listen`.
  - Earlier same-day baton (Figma Icons spot-check / library publish) still pending Sean review — see 02-centricPLM Live handoff.
--- END BLOCK ---

### 2026-09-17 — centric-ui draft PRs (#87 / #179)

SessionID: 2026-09-17-work-cui-drafts
--- SESSION BLOCK ---
Date: 2026-09-17
Agent: Cursor Grok 4.5
Surface: Cursor
Machine: Work MacBook Pro
Project(s): centric-ui (cpes-software; employer)
Summary: Triaged open drafts; promoted #87 (caution Badge/Button) after rebase onto main dropping redundant app.css (tokens already from #225); reviewed #225 gate as inherited main red; resolved #179 merge conflicts keeping main density + VITE_DEV_BACKEND_URL and retaining cloud-Keycloak→:3000 auto-bind.
Artifacts:
  - https://github.com/cpes-software/centric-ui/pull/87 — ready; +3 Badge/Button only
  - https://github.com/cpes-software/centric-ui/pull/179 — MERGEABLE after conflict resolve
Decisions:
  - #87 app.css hunk dropped — caution tokens already on main via #225; Alert caution via #119.
  - #179 keeps main density + serviceProxy; unique value is port-3000 auto-bind + env docs.
  - #225 quality-gate red was shared main outage, not the token PR.
Pending added: (none — pc-06 progressed in place)
Pending resolved: (none fully closed)
Next:
  - Human review/merge #87 and #179; assign Alex on #179.
  - #88 harness still draft — rebase after #87 if still wanted.
--- END BLOCK ---


### 2026-09-17 — wsx Path B picker + Windows handoff zip

SessionID: 2026-09-17-work-wsxpc
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 18-bootstrap-generator
Summary: Path B launcher now auto-detects folder-capable apps, ranks a platform default (Cursor on Windows/Linux, Claude Code on Mac), emits all adapters, and can open the generator folder with a paste-ready prompt. Built per-OS zips; Windows copy placed on Desktop for PC colleague testing.
Artifacts:
  - wsx-generator-windows.zip — 267 KB handoff on Desktop (also dist/; gitignored)
Decisions:
  - Interview still starts from the generator folder, not the new workspace dest.
  - Windows ranking prefers Cursor.exe under %LOCALAPPDATA% even when `cursor` is not on PATH.
  - VS Code is offered only if it can actually launch (config-only ~/.vscode is skipped).
Evidence:
  - Desktop zip @ /Users/sean.sands/Desktop/wsx-generator-windows.zip — verified (267 KB, 17 Sep 10:39)
  - Linear Agent Todo for colleague test @ linear-personal — blocked (MCP needsAuth)
Next:
  - Colleague tests start.bat on PC; expect Cursor default + paste prompt.
  - Colleague/Olga full wsx path when asked — 07-projects/18-bootstrap-generator/SESSION-STATE.md.
--- END BLOCK ---

### 2026-09-17 — Guided Setup Other-chat wrap-up (employer proto)

SessionID: 2026-09-17-work-gs-other-chat
--- SESSION BLOCK ---
Date: 2026-09-17
Agent: Cursor Grok 4.6
Surface: Cursor
Machine: Work MacBook Pro
Project(s): employer saas-plm-prototype (centric-engineering)
Summary: Closed an Aug 20 Other-chat pass on `feat/guided-setup-live`. Wrap-ups now render as markdown, stay conversational, close with Continue instead of “shall we?”, and name the next card or rail step. Shipped as `5ac6a09` and opened PR #56 in the employer prototype repo. No employer detail written into this vault.
Decisions:
  - Other-chat wrap-up copy is next-screen aware (sub-step title in-group; rail label when crossing groups).
  - Employer delivery stays branch → PR → human review; this session did not merge.
Next:
  - Human review of the employer prototype repo's PR #56
--- END BLOCK ---

### 2026-09-17 — session-end (Figma catalog thread + wsx Path B launcher)

SessionID: 2026-09-17-work-k7m2
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 02-centricPLM, 18-bootstrap-generator, 19-workspace-brain
Summary: Closed the 2026-09-16 Figma catalog thread (overlap reflow, modes-for-variants, Text Styles iff no Size/Density — already on `main`). Folded leftover `wsx` Path B work: `launch.py` detects folder-capable apps, offers to open the generator folder, emits all adapters; `scan.py` gains folder-capable/open helpers; README Path B + Linux.
Decisions:
  - CDS `apps/docs/AGENTS.md` / `CLAUDE.md` left untracked (employer repo, `centric-engineering` — no auto-commit).
  - Interview still starts from the generator folder, not the new workspace dest.
Next:
  - Colleague/Olga `wsx` path when asked.
--- END BLOCK ---

### 2026-09-17 — Figma Icons page pack + section A–Z

SessionID: 2026-09-17-work-figma-icons
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.5
Project(s): 02-centricPLM
Summary: On Centric SaaS PLM DS Figma (`o6o1ZuGHxDow2vHLuYXT6X` Icons page `4:2`), packed icons into the existing 12-col grid (80×72, origin 32,64) after erroneous icon deletions left gaps, then ordered all 27 category sections A–Z left-to-right. Earlier in this thread (Aug): field-overlay/control-radius parity plan + Proto #18 / cui #225 / #179 PRs — treat as prior history; this baton is Icons hygiene done.
Decisions:
  - Icons within a section sort A–Z then pack row-major; section width hugs used columns (`40 + cols*80`).
  - Section gutter stays 96px; do not invent a new Icons layout system.
Evidence:
  - Figma Icons page verified: 0 grid gaps, 27 sections alphabetical (action…travel)
Next:
  - Sean visual spot-check of Icons page in Figma; publish library if needed.
  - Code parity backlog remains in `08-knowledge/design/figma-to-code-parity-plan-2026-08-06.md` (P1+ still open where not already landed).
--- END BLOCK ---

### 2026-09-17 — CDS shadcn consume waves on cds main

SessionID: 2026-09-17-work-shadcn-consume
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 02-centricPLM
Summary: Consumed leftover shadcn UI into `@centric/ui` on cds (Calendar/DatePicker wave, then Combobox/menus wave). #44 stacked onto a feature base after #43 merged, so Combobox never hit `main` until cherry-pick #45.
Decisions:
  - DatePicker is Popover + Calendar; no shadcn DatePicker root. Density cells; Material Symbols `Icon`; no local focus rings; no Lucide.
  - Do not replace Progress/Toaster or CDS `Field`/`EmptyState`/Sheet. Drawer is the swipe bottom sheet only.
  - Stacked PRs that merge after the base is on `main` must be re-landed onto `main` (cherry-pick), not treated as done.
Evidence:
  - cds #43 + #45 merged @ the employer DS repo — verified (`origin/main` `4dfb957`, CI green)
  - #44 merged to `feat/consume-shadcn-calendar-datepicker`, not `main` — verified via `gh pr view 44`
Project status changes:
  - 02-centricPLM: shadcn UI consume complete on cds `main` except skip-list (Field collision, EmptyState, chart, carousel, chat kit).
Next:
  - Hosts import new `@centric/ui` subpaths from cds `main` (calendar, date-picker, combobox, input-group, drawer, input-otp, menubar, navigation-menu, item, direction, plus wave-1 primitives).
  - Skip-list stays unless Sean asks. Restore cds stash `wip icon font host load` if still wanted.
--- END BLOCK ---

### 2026-09-17 — Brand-soft tokens landed on cds main

SessionID: 2026-09-17-work-pr42
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): cds (the employer DS repo); 02-centricPLM
Summary: After Sean published the Figma library, the brand-soft map was committed off origin/main as `feat/primary-soft-tokens` (`2a12726`) and opened as cds #42. That PR is merged (2026-09-16). The original cds checkout's other WIP was left alone. cds HEAD in this window is now `feat/land-shadcn-combobox-on-main`.
Decisions:
  - Token commit was isolated from charting/docs WIP via a worktree so PR 30's merged branch was not reused.
Evidence:
  - cds #42 merged @ GitHub — verified
  - Figma library publish — verified (Sean)
Pending resolved:
  - Commit/PR cds primary-soft mapping
  - Publish the SaaS PLM Figma library (this wave)
Next:
  - Wave 1 leftover still out: ChipMultiSelect, TypeTag, OutlinedValueChips
  - Do not mix combobox-land WIP with token follow-ups
--- END BLOCK ---

### 2026-09-16 — CDS Figma catalog reflow + construction rules

SessionID: 2026-09-16-work-figma-catalog
--- SESSION BLOCK ---
Date: 2026-09-16
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 02-centricPLM, 19-workspace-brain
Summary: Un-collided new catalog sections in Centric SaaS PLM Figma (`o6o1ZuGHxDow2vHLuYXT6X`); rebuilt Filter Chip / Spinner / Step Glyph / Chart Frame / Flow Canvas with subcomponents and style axes as modes. Text-style sweep applied then fully reverted. Construction rule: Text Styles iff the component has no Size/Density type axis — those modes own `fontSize`.
Decisions:
  - Catalog SECTION ownership + AABB reflow is rule 20 ([[figma-ds-surface-authoring]]); generate cannot skip [[figma-modes-for-variants]].
  - Text Styles do not apply when Size or Density drives type (rule 21). Verified: a style dual-binds then replaces `Button / Size`.`fontSize`.
  - Table / Data Table stays out of this Figma file.
Pending added:
Pending resolved:
Project status changes:
  - 02-centricPLM: Figma catalog overlap + modes land in the file; vault rules on `main` (`d414136`…`f6090f9`). Publish still manual (^pc-18).
Next:
  - Publish the centric-ui Figma library (Sean, Assets panel).
  - Continue Base UI / docs / Storybook parity on CDS as needed; Table later.
--- END BLOCK ---

### 2026-09-15 — portable session-status card closed; doctor MISSes acked

SessionID: 2026-09-15-work-ssack
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 19-workspace-brain
Summary: Closed the leftover 2026-09-11 Cursor thread that shipped `session-status.py` (`46d207a`) so every LLM emits Claude's notices + all projects + pending card. Acknowledged 3 bootstrap MISSes on this Work MBP (`workspace-doctor.sh --ack`); `session-status.py --check` now reports 0 notices. Layer 0 no longer treats "make sure" as produce. Did not rewrite Live handoff — later 2026-09-15 sessions already own lint:ds / brand-soft.
Decisions:
  - Session-start card is `09-tools/session-status.py` on every surface; continuations skip it. [[decision-session-status-card]]
  - Doctor ACK is machine-local (`~/.claude/ws-state/ack-mark`), not a git write.
Pending added:
Pending resolved:
Next:
  - Next new Cursor session on this machine should show 0 MISS notices on the boot card.
--- END BLOCK ---

### 2026-09-15 — Brand-soft tokens: Figma and code share one map

SessionID: 2026-09-15-work-cdsmap
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): cds (the employer DS repo); Figma SaaS PLM DS; 02-centricPLM
Summary: Closed the Wave 1 semantic/component token map. Figma `action/primary/soft*` and `Object Chip / Color` publish WEB `var(--sem-primary-soft*)`; cds consumes Tailwind `bg-primary-soft` / `text-primary-soft-foreground` / `border-primary-soft-border`. Data Summary hover stays `interaction/primary/hover`. Nested Chip Cluster instance overrides needed a second rebind. cds uncommitted; Figma library unpublished.
Decisions:
  - Brand-soft = Blue/3 fill, Blue/11 text, Blue/6 border — same recipe as status-soft, brand hue. Not info-soft cyan.
  - Component Color collections alias semantics. Code does not mint `--object-chip-*` CSS vars.
  - Labelled-value hover wash is the interaction overlay, not the chip fill.
  - Rebind nested instance paint overrides; main-set rebind does not clear them.
Evidence:
  - Figma Compact Rest + Editable Hover variable defs @ o6o1ZuGHxDow2vHLuYXT6X — verified
  - cds ObjectChip / DataSummary / LockedField / ChipCluster tests 31/31 — verified
  - Figma library publish — unverified (Sean, manual)
  - cds commit/PR — unverified (not asked; employer repo)
Pending added:
  - Publish the SaaS PLM Figma library after Wave 1 rebind
  - When asked: commit/PR cds primary-soft mapping
Pending resolved:
  - Wave 1 Figma paints no longer bind Color/Blue primitives on Object Chip, Chip Cluster, Data Summary hover
Next:
  - Sean publish Figma library
  - Commit/PR cds token work only if Sean asks
  - Wave 1 leftover stays out: ChipMultiSelect, TypeTag, OutlinedValueChips
--- END BLOCK ---

### 2026-09-15 — CDS Material Symbols Icon; proto consume; cui next

SessionID: 2026-09-15-work-mbp-cds-icons
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): the employer DS repo and prototype repo
Context profile: centric-engineering

Summary: Implemented CDS `Icon` as Material Symbols ligatures (`name`, `size`, `filled`; axes from `iconAxes`). Dropped Lucide in CDS. Proto replaced Lucide with `@centric/ui/icon`. Hosts that still pass `Icon={Component}` keep compiling.

Decisions:
- Ligature `name` is the CDS path. `IconGlyph` still accepts a `className` slot so Lucide hosts type-check without bringing `lucide-react` back.
- Glyph text sits in an inner `aria-hidden` span so it is not the control name.
- Preferred / close / mill / style metaphors: `keep`, `close`/`delete`, `apartment`, `checkroom`.
- centric-ui waits until CDS + proto are on main; that is now true. Remaining work is cui tickets.

Artifacts:
- cds #39 merged — Icon + drop Lucide
- cds #40 merged — host slots + accname
- saas-plm-prototype #80 merged — proto consume

Pending added:
- centric-ui consume `@centric/ui/icon` (Sean’s cui tickets — review + merge)
- Optional: palette accordion nested `<button>`; light-mode / toast / BOM icon pass

Next:
- Review and merge the cui tickets. Nothing else blocks this icon program.
--- END BLOCK ---


### 2026-09-17 — wsx Path B picker + Windows handoff zip

SessionID: 2026-09-17-work-wsxpc
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 18-bootstrap-generator
Summary: Path B launcher now auto-detects folder-capable apps, ranks a platform default (Cursor on Windows/Linux, Claude Code on Mac), emits all adapters, and can open the generator folder with a paste-ready prompt. Built per-OS zips; Windows copy placed on Desktop for PC colleague testing.
Artifacts:
  - wsx-generator-windows.zip — 267 KB handoff on Desktop (also dist/; gitignored)
Decisions:
  - Interview still starts from the generator folder, not the new workspace dest.
  - Windows ranking prefers Cursor.exe under %LOCALAPPDATA% even when `cursor` is not on PATH.
  - VS Code is offered only if it can actually launch (config-only ~/.vscode is skipped).
Evidence:
  - Desktop zip @ /Users/sean.sands/Desktop/wsx-generator-windows.zip — verified (267 KB, 17 Sep 10:39)
  - Linear Agent Todo for colleague test @ linear-personal — blocked (MCP needsAuth)
Next:
  - Colleague tests start.bat on PC; expect Cursor default + paste prompt.
  - Colleague/Olga full wsx path when asked — 07-projects/18-bootstrap-generator/SESSION-STATE.md.
--- END BLOCK ---

### 2026-09-17 — Guided Setup Other-chat wrap-up (employer proto)

SessionID: 2026-09-17-work-gs-other-chat
--- SESSION BLOCK ---
Date: 2026-09-17
Agent: Cursor Grok 4.6
Surface: Cursor
Machine: Work MacBook Pro
Project(s): employer saas-plm-prototype (centric-engineering)
Summary: Closed an Aug 20 Other-chat pass on `feat/guided-setup-live`. Wrap-ups now render as markdown, stay conversational, close with Continue instead of “shall we?”, and name the next card or rail step. Shipped as `5ac6a09` and opened PR #56 in the employer repo. No employer detail written into this vault.
Decisions:
  - Other-chat wrap-up copy is next-screen aware (sub-step title in-group; rail label when crossing groups).
  - Employer delivery stays branch → PR → human review; this session did not merge.
Next:
  - Human review of PR #56 in the employer repo
--- END BLOCK ---

### 2026-09-17 — session-end (Figma catalog thread + wsx Path B launcher)

SessionID: 2026-09-17-work-k7m2
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 02-centricPLM, 18-bootstrap-generator, 19-workspace-brain
Summary: Closed the 2026-09-16 Figma catalog thread (overlap reflow, modes-for-variants, Text Styles iff no Size/Density — already on `main`). Folded leftover `wsx` Path B work: `launch.py` detects folder-capable apps, offers to open the generator folder, emits all adapters; `scan.py` gains folder-capable/open helpers; README Path B + Linux.
Decisions:
  - CDS `apps/docs/AGENTS.md` / `CLAUDE.md` left untracked (employer repo, `centric-engineering` — no auto-commit).
  - Interview still starts from the generator folder, not the new workspace dest.
Next:
  - Colleague/Olga `wsx` path when asked.
--- END BLOCK ---

### 2026-09-17 — Figma Icons page pack + section A–Z

SessionID: 2026-09-17-work-figma-icons
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.5
Project(s): 02-centricPLM
Summary: On Centric SaaS PLM DS Figma (`o6o1ZuGHxDow2vHLuYXT6X` Icons page `4:2`), packed icons into the existing 12-col grid (80×72, origin 32,64) after erroneous icon deletions left gaps, then ordered all 27 category sections A–Z left-to-right. Earlier in this thread (Aug): field-overlay/control-radius parity plan + Proto #18 / cui #225 / #179 PRs — treat as prior history; this baton is Icons hygiene done.
Decisions:
  - Icons within a section sort A–Z then pack row-major; section width hugs used columns (`40 + cols*80`).
  - Section gutter stays 96px; do not invent a new Icons layout system.
Evidence:
  - Figma Icons page verified: 0 grid gaps, 27 sections alphabetical (action…travel)
Next:
  - Sean visual spot-check of Icons page in Figma; publish library if needed.
  - Code parity backlog remains in `08-knowledge/design/figma-to-code-parity-plan-2026-08-06.md` (P1+ still open where not already landed).
--- END BLOCK ---

### 2026-09-17 — CDS shadcn consume waves on cds main

SessionID: 2026-09-17-work-shadcn-consume
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 02-centricPLM
Summary: Consumed leftover shadcn UI into `@centric/ui` on cds (Calendar/DatePicker wave, then Combobox/menus wave). #44 stacked onto a feature base after #43 merged, so Combobox never hit `main` until cherry-pick #45.
Decisions:
  - DatePicker is Popover + Calendar; no shadcn DatePicker root. Density cells; Material Symbols `Icon`; no local focus rings; no Lucide.
  - Do not replace Progress/Toaster or CDS `Field`/`EmptyState`/Sheet. Drawer is the swipe bottom sheet only.
  - Stacked PRs that merge after the base is on `main` must be re-landed onto `main` (cherry-pick), not treated as done.
Evidence:
  - cds #43 + #45 merged in the employer repo — verified (`origin/main` `4dfb957`, CI green)
  - #44 merged to `feat/consume-shadcn-calendar-datepicker`, not `main` — verified via `gh pr view 44`
Project status changes:
  - 02-centricPLM: shadcn UI consume complete on cds `main` except skip-list (Field collision, EmptyState, chart, carousel, chat kit).
Next:
  - Hosts import new `@centric/ui` subpaths from cds `main` (calendar, date-picker, combobox, input-group, drawer, input-otp, menubar, navigation-menu, item, direction, plus wave-1 primitives).
  - Skip-list stays unless Sean asks. Restore cds stash `wip icon font host load` if still wanted.
--- END BLOCK ---

### 2026-09-17 — Brand-soft tokens landed on cds main

SessionID: 2026-09-17-work-pr42
--- SESSION BLOCK ---
Date: 2026-09-17
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): cds (employer repo); 02-centricPLM
Summary: After Sean published the Figma library, the brand-soft map was committed off origin/main as `feat/primary-soft-tokens` (`2a12726`) and opened as cds #42 in the employer repo. That PR is merged (2026-09-16). The original cds checkout's other WIP was left alone. cds HEAD in this window is now `feat/land-shadcn-combobox-on-main`.
Decisions:
  - Token commit was isolated from charting/docs WIP via a worktree so PR 30's merged branch was not reused.
Evidence:
  - cds #42 merged in the employer repo — verified
  - Figma library publish — verified (Sean)
Pending resolved:
  - Commit/PR cds primary-soft mapping
  - Publish the SaaS PLM Figma library (this wave)
Next:
  - Wave 1 leftover still out: ChipMultiSelect, TypeTag, OutlinedValueChips
  - Do not mix combobox-land WIP with token follow-ups
--- END BLOCK ---


### 2026-09-16 — CDS Figma catalog reflow + construction rules

SessionID: 2026-09-16-work-figma-catalog
--- SESSION BLOCK ---
Date: 2026-09-16
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 02-centricPLM, 19-workspace-brain
Summary: Un-collided new catalog sections in Centric SaaS PLM Figma (`o6o1ZuGHxDow2vHLuYXT6X`); rebuilt Filter Chip / Spinner / Step Glyph / Chart Frame / Flow Canvas with subcomponents and style axes as modes. Text-style sweep applied then fully reverted. Construction rule: Text Styles iff the component has no Size/Density type axis — those modes own `fontSize`.
Decisions:
  - Catalog SECTION ownership + AABB reflow is rule 20 ([[figma-ds-surface-authoring]]); generate cannot skip [[figma-modes-for-variants]].
  - Text Styles do not apply when Size or Density drives type (rule 21). Verified: a style dual-binds then replaces `Button / Size`.`fontSize`.
  - Table / Data Table stays out of this Figma file.
Pending added:
Pending resolved:
Project status changes:
  - 02-centricPLM: Figma catalog overlap + modes land in the file; vault rules on `main` (`d414136`…`f6090f9`). Publish still manual (^pc-18).
Next:
  - Publish the centric-ui Figma library (Sean, Assets panel).
  - Continue Base UI / docs / Storybook parity on CDS as needed; Table later.
--- END BLOCK ---

### 2026-09-15 — portable session-status card closed; doctor MISSes acked

SessionID: 2026-09-15-work-ssack
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 19-workspace-brain
Summary: Closed the leftover 2026-09-11 Cursor thread that shipped `session-status.py` (`46d207a`) so every LLM emits Claude's notices + all projects + pending card. Acknowledged 3 bootstrap MISSes on this Work MBP (`workspace-doctor.sh --ack`); `session-status.py --check` now reports 0 notices. Layer 0 no longer treats "make sure" as produce. Did not rewrite Live handoff — later 2026-09-15 sessions already own lint:ds / brand-soft.
Decisions:
  - Session-start card is `09-tools/session-status.py` on every surface; continuations skip it. [[decision-session-status-card]]
  - Doctor ACK is machine-local (`~/.claude/ws-state/ack-mark`), not a git write.
Pending added:
Pending resolved:
Next:
  - Next new Cursor session on this machine should show 0 MISS notices on the boot card.
--- END BLOCK ---

### 2026-09-15 — Brand-soft tokens: Figma and code share one map

SessionID: 2026-09-15-work-cdsmap
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): cds (employer repo); Figma SaaS PLM DS; 02-centricPLM
Summary: Closed the Wave 1 semantic/component token map. Figma `action/primary/soft*` and `Object Chip / Color` publish WEB `var(--sem-primary-soft*)`; cds consumes Tailwind `bg-primary-soft` / `text-primary-soft-foreground` / `border-primary-soft-border`. Data Summary hover stays `interaction/primary/hover`. Nested Chip Cluster instance overrides needed a second rebind. cds uncommitted; Figma library unpublished.
Decisions:
  - Brand-soft = Blue/3 fill, Blue/11 text, Blue/6 border — same recipe as status-soft, brand hue. Not info-soft cyan.
  - Component Color collections alias semantics. Code does not mint `--object-chip-*` CSS vars.
  - Labelled-value hover wash is the interaction overlay, not the chip fill.
  - Rebind nested instance paint overrides; main-set rebind does not clear them.
Evidence:
  - Figma Compact Rest + Editable Hover variable defs @ o6o1ZuGHxDow2vHLuYXT6X — verified
  - cds ObjectChip / DataSummary / LockedField / ChipCluster tests 31/31 — verified
  - Figma library publish — unverified (Sean, manual)
  - cds commit/PR — unverified (not asked; employer repo)
Pending added:
  - Publish the SaaS PLM Figma library after Wave 1 rebind
  - When asked: commit/PR cds primary-soft mapping
Pending resolved:
  - Wave 1 Figma paints no longer bind Color/Blue primitives on Object Chip, Chip Cluster, Data Summary hover
Next:
  - Sean publish Figma library
  - Commit/PR cds token work only if Sean asks
  - Wave 1 leftover stays out: ChipMultiSelect, TypeTag, OutlinedValueChips
--- END BLOCK ---

### 2026-09-15 — CDS Material Symbols Icon; proto consume; cui next

SessionID: 2026-09-15-work-mbp-cds-icons
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): cds, saas-plm-prototype (employer repos)
Context profile: centric-engineering

Summary: Implemented CDS `Icon` as Material Symbols ligatures (`name`, `size`, `filled`; axes from `iconAxes`). Dropped Lucide in CDS. Proto replaced Lucide with `@centric/ui/icon`. Hosts that still pass `Icon={Component}` keep compiling.

Decisions:
- Ligature `name` is the CDS path. `IconGlyph` still accepts a `className` slot so Lucide hosts type-check without bringing `lucide-react` back.
- Glyph text sits in an inner `aria-hidden` span so it is not the control name.
- Preferred / close / mill / style metaphors: `keep`, `close`/`delete`, `apartment`, `checkroom`.
- centric-ui waits until CDS + proto are on main; that is now true. Remaining work is cui tickets.

Artifacts:
- cds #39 merged — Icon + drop Lucide
- cds #40 merged — host slots + accname
- saas-plm-prototype #80 merged — proto consume

Pending added:
- centric-ui consume `@centric/ui/icon` (Sean’s cui tickets — review + merge)
- Optional: palette accordion nested `<button>`; light-mode / toast / BOM icon pass

Next:
- Review and merge the cui tickets. Nothing else blocks this icon program.
--- END BLOCK ---


### 2026-09-15 — Unattended runner: decided not to build it; guard stays

SessionID: 2026-09-15-work-mbp-runner-decision
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5
Project(s): 19-workspace-brain

Summary: Sean asked whether to delete the unattended runner and its tasks as an orphaned
artifact that reports stale. Checked before answering: nothing reports it stale (0 notices,
vault-health clean across 170 notes), there is no timer, no cron entry, no launchd agent, and
no queue item. The only artifact is `09-tools/check-unattended-runner-gate.py`.

Recommendation given and taken: keep the gate, close the question. The gate is a lock, not a
feature — it refuses unsafe unattended runs and is silent otherwise. The risk it blocks does
not depend on a runner existing, because `/schedule`, the `CronCreate` tool and any headless
`claude -p` run can reach an unattended path by accident. Deleting a lock because the door is
unused is backwards. It also costs nothing at rest: `09-tools/` is not auto-loaded, so zero
tokens per session.

The actual irritant was one baton line reading "authorized-but-unbuilt", which looks like a
pending task for something nobody intends to do. Replaced with a decided line pointing at
[[decision-no-unattended-runner]], which also records what a safe first version would look
like if the answer ever changes: one lane, tools removed rather than granted, and only
tickets Sean wrote himself.
--- END BLOCK ---

### 2026-09-15 — Plain language is now a standing requirement

SessionID: 2026-09-15-work-mbp-plain-language
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5
Project(s): 19-workspace-brain

Summary: Sean said an explanation went over his head and asked for plain language as a
durable rule, giving ADHD and autism as the reason.

Recorded in two places. `04-preferences/user-preferences.md` → Response Style holds the full
rule: it outranks every other style note in that file, plain does not mean shallow (keep the
depth, change the packaging), and it lists concrete do/avoid items plus the worked example
that caused it. `06-context/CRITICAL_FACTS.md` carries a three-line version, because that
file loads on every session and this applies to every reply.

The failure it came from, kept as the example: an explanation of the unattended runner used
`--allowed-tools`, `--strict-mcp-config`, "prompt-injection path" and "lane-scoped" with no
definitions, stacked four abstract numbered points, and never said the simple thing first —
that it reads job tickets and does the work on its own, and is switched off because a ticket
could tell it to do something harmful.

Session floor went 14,778 → 15,480, still inside the 17,000 budget. Worth the tokens: it is
an accessibility requirement, not a style tweak.
--- END BLOCK ---


### 2026-09-15 — Record the shared-git-index hazard (and a coverage gap it exposed)

SessionID: 2026-09-15-work-mbp-index-hazard
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5
Project(s): 19-workspace-brain

Summary: Tree settled (Cursor's @shadcn/lint work landed, 22 harness gates green, no
divergence), so the hazard deferred earlier is now recorded. Extended
[[multi-session-workspace-resilience]] rather than minting a new entry — it already owns
git/concurrency and had a Key diagnostic lessons section.

The hazard: two agents in one working tree share `.git/index`, so `git add <mine>` followed
by `git commit` commits whatever the other agent staged in between — the commit takes the
whole index, not your paths. Hit for real this session: a commit swept in two files
belonging to the concurrent Cursor session under a message asserting it held only my work.
Recovery is `git reset --soft HEAD~1` → `git restore --staged <theirs>` → re-commit. The fix
is a pathspec-limited commit, `git commit -- <paths>`, which ignores index state.

Worth separating: the fragment model prevents merge conflicts between disjoint FILES; it does
nothing about a shared INDEX. Different layers, and only the first had been solved.

Measured a coverage gap in the documented mitigation while writing it up. Point 3 of that
entry says a PostToolUse hook records edited paths so session-end stages only those. True,
but it records only `Edit|Write|MultiEdit|NotebookEdit` — anything written through Bash
(heredoc, sed, `python3 -`) is invisible. This session's touch file held 8 paths against 67
the commits actually changed, because auto-mode routes most writes through Bash. And it runs
at session-end only, so a manual mid-session commit bypasses it entirely. Both limits are now
stated in the entry instead of being implied protection.

Also added: Layer 1 cannot see what you just wrote. `vault-retrieve.py`'s FTS index rebuilds
at SessionStart and in `nightly.py`, so a mid-session entry is invisible to the lexical
fallback until `--rebuild`. Found by checking my own work — the natural phrasing "why did git
commit take files I did not add" produced a visible Layer-0 miss with two wrong lexical hits;
after rebuild the new entry is the #1 hit. Verified all three phrasings now reach it: two via
Layer 0 triggers, one via Layer 1.

Committed with `git commit -- <paths>`, which is the practice the entry now prescribes.

22 harness gates green, vault-health 0/0 across 170 notes, ruff clean.
--- END BLOCK ---


### 2026-09-15 — Close the scoped-commit gap, verify the Open Engine, retire Windows

SessionID: 2026-09-15-work-mbp-fixes-and-engine-verify
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5
Project(s): 19-workspace-brain

Summary: Cleared the outstanding items.

**Scoped-commit gap closed (the fix, not just the note).** `handle_stop` now snapshots
`git status --porcelain` once per turn and appends newly-dirty paths to the session touch
file, so Bash-written files are attributed too — previously only Edit/Write tool paths were
recorded (8 of 67 this session), which is what dropped session-end into the blanket
`git add -A` that swept a concurrent session's work. And `_stage_session_scope` now subtracts
`_other_session_claims()` — the union of every other live session's touch file — so a path
another session has declared is never staged here even if it went dirty on our watch. Three
tests added; 52/52 pass. Snapshot files are gitignored. The residual race is stated in the
entry rather than hidden, and the manual-commit caveat still stands.

**Open Engine verified — the test that had never run.** Label-filtered `list_issues` on the
personal lane: 30 issues, and all 23 anchor→issue mappings in `open-engine/personal.md`
resolve. **Zero orphaned pointers.** The other 7 are engine infra (SEA-5/6/7/8) plus three
created after the migration.

**The migration was already done; the baton was stale.** It happened 2026-07-30, substance
graduated to `project-context-detail.md` 2026-08-07, and `project-context.md` is now 93 lines
/ 12.4 KB costing 560 tokens at session start (head-30) — not the ~61 KB the stale entry
implied. The five unmigrated items are deliberate refusals (three `c8` with no valid pointer,
two lane-ambiguous), not backlog. Corrected in SESSION-STATE.

**Rec 13 closed.** Its Work-MBP half was already installed — verified `~/.cursor/hooks.json`
carries `beforeSubmitPrompt` → `cursor-prompt-route.sh`. Its Windows half is dropped: Sean is
selling the desktop. Windows retired across `fact-machine-layer-installs`, the CLAUDE.md
machine-label map (auto-loaded, so one line lighter), and the two queue items it scoped —
`^pc-03` (machine-layer installs: no Windows install route needed, and none should be built)
and `^pc-39` (author email: Personal MBP only).

**Bootstrap MISSes acknowledged.** All three dated 2026-07-29, two in an employer repo, one in
a bare `~/Projects` — seven weeks of a notice firing every session start, which is the
detector-everyone-ignores failure mode. `workspace-doctor --ack`; notices down to one.

**Reported, not actioned — deliberately.** `^pc-04`/SEA-11 is fully done in the vault but sits
in `Agent Review` on the board. Review→Done is the supervisor's transition, and this session
has spent its length insisting a machine should not claim done on judgment. `^pc-13`/SEA-15
correctly stays open: its Perplexity-Space half is genuinely unfinished.

22 harness gates green, 52/52 negative fixtures, ruff clean.
--- END BLOCK ---

### 2026-09-15 — vault CI green after Layer-0 brain-root fix

SessionID: 2026-09-15-work-n3p8r
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6 / Cursor / Work MBP
Project(s): 19-workspace-brain
Summary: Follow-up after lint:ds session-end — committed leftover canonical-docs housekeeping, then fixed GitHub Actions workspace-integrity (Cursor trajectory self-test empty because `resolve_brain_root` ignored cwd/CLAUDE_PROJECT_DIR). HEAD `9178aaf` integrity + fixtures green.
Artifacts: none new (CI + docs already on main)
Decisions:
  - `resolve_brain_root` must consider CLAUDE_PROJECT_DIR, cwd, and parents so a clean GHA checkout of snds/workspace routes without ~/.claude/workspace-brain-path
  - Layer-0 handback routes must not name gitignored `06-context/side-chat-inbox.md` (clone-invisible; harness now treats gitignored paths as missing)
Pending resolved:
  - canonical-docs-voice leftover (title-description + YAML block-list triggers) committed as `c69baef`
  - workspace-integrity Cursor trajectory self-test on Actions — fixed `9178aaf`, confirmed green
Evidence:
  - workspace-integrity success @ https://github.com/snds/workspace/actions/runs/34994953678 — verified
  - validator-fixtures success @ https://github.com/snds/workspace/actions/runs/34994953629 — verified
Next:
  - Human review of cui #398; after merge remove centric-ui-lint-ds
  - Later: wave 2 shadcn rules; CDS theme reset; proto pre-commit lint:ds; ratchet paydown
--- END BLOCK ---


### 2026-09-15 — lint:ds overlay land + session-end

SessionID: 2026-09-15-work-k7m2q
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6 / Cursor / Work MBP
Project(s): 19-workspace-brain; cds; centric-ui; saas-plm-prototype
Summary: Stand up `09-tools/shadcn-lint/` as an independent product-repo lint service; install `lint:ds` on cds (baseline 0), proto (ratchet 5410, merged), cui (ratchet 988, in review). Outstanding-item lists are numbered and unblocked-first.
Artifacts:
  - 09-tools/shadcn-lint/ — overlay + probe + host configs + ratchet (whitelisted in .gitignore)
  - 08-knowledge/engineering/shadcn-lint-token-tiers.md
  - 06-context/memory/decision-shadcn-lint-independent-service.md
Decisions:
  - Overlay-first; do not fold @shadcn/lint into vault CI or eslint-off-system
  - Wave 1 errors = no-raw-colors + ds-lint/no-tier-leakage only
  - CDS packages baseline 0; cui/proto ratchet existing debt
  - Theme reset is a later product-CSS PR
Evidence:
  - cds #41 merged @ https://github.com/cpes-software/cds/pull/41 — verified
  - proto #81 merged; Pages on main succeeded @ https://github.com/cpes-software/saas-plm-prototype/pull/81 — verified
  - vault overlay `51e7859` + merge `f446cbb` pushed to snds/workspace main — verified
  - cui #398 CI green, REVIEW_REQUIRED @ https://github.com/cpes-software/centric-ui/pull/398 — verified
Deferred commits:
  - 03-skills/canonical-docs-voice/SKILL.md — pending, not this overlay (stash: canonical-docs leftover)
  - 08-knowledge/design/canonical-documentation.md — pending, not this overlay
Next:
  - Human review of cui #398; after merge remove centric-ui-lint-ds
  - Later: wave 2 shadcn rules; CDS theme reset; proto pre-commit lint:ds; ratchet paydown
--- END BLOCK ---

# Shapr3D MCP setup

SessionID: 2026-09-14-shapr3d-mcp-setup
Date: 2026-09-14
Agent · Surface · Machine: GPT-6 · Codex desktop · Work MacBook Pro
Context profile: personal-solo, explicitly declared by Sean.
Project home: temporary name `Projects/shapr3d-personal`; final project concept/name pending reference. No numbered vault project allocated yet.

## Live handoff

- Installed Alfredoalv13/shapr3d-mcp revision `88fcefe` in the sibling Projects checkout with frozen uv dependencies.
- Registered `shapr3d` globally using the Codex CLI; read-back confirms enabled. Project config alone was not loaded by this parent task. Native tool refresh requires restart; real MCP client connection tested successfully.
- All 30 upstream tests pass. Generated test plate STEP + STL; independent mesh topology, 60 × 40 × 8 mm bounds, and analytic volume checks pass (0.00205% volume error).
- Sean installed and launched Shapr3D during the session. The server app bridge opened the STL; Computer Use observed the imported plate with four holes and captured the app window.
- Evidence and portable setup notes: `Projects/shapr3d-personal/README.md`, `validation.json`, `models/shapr3d_stl_import.png`, and reproducible smoke script.
- Upstream executes unrestricted Python. Screenshot tool falls back to entire display; prefer app-targeted Computer Use. STEP is editable-solid interchange, without feature history; STL is a mesh.
- Next: receive visual reference and dimensions; establish final project identity, create versioned models, and inspect in Shapr3D. STEP app import and app-side measurements remain unverified.
- No employer repository modified. No conceptual design work started.

# Custom desk reference intake

SessionID: 2026-09-14-custom-desk-references
Date: 2026-09-14
Agent · Surface · Machine: GPT-6 · Codex desktop · Work MacBook Pro
Context profile: personal-solo.

## Live handoff

- Sean is designing a custom desk, desktop first. Primary Pinterest form plus upper platform atop main desktop like Aero; exclude Hex Desk side extensions.
- Source references and decisions are in `Projects/shapr3d-personal/DESIGN-BRIEF.md`.
- Native Shapr3D MCP tools now callable. Imported `HEXADesk-Main.SLDPRT` successfully in Shapr3D. Exported STEP copied from Documents to project models as `hexadesk_main_reference.step`; MCP reads one solid, 2046.458 × 895.562 mm plan, 25.4 mm thickness (source Y-up).
- Original SolidWorks files preserved in project reference directory. Shelf part and complete assembly remain untested.
- Pinterest sign-in required in the in-app browser; asked Sean to sign in. Primary pin image and board not yet visually assessed. Asked for dimensions and platform equipment.
- Next: complete reference review, inspect shelf, agree dimensions, then desktop/platform study. No custom design generated yet.

# Custom desk dimensions and mounting concept

SessionID: 2026-09-14-custom-desk-materials
Date: 2026-09-14
Agent · Surface · Machine: GPT-6 · Codex desktop · Work MacBook Pro
Context profile: personal-solo.

## Live handoff

- Sean confirmed 71.93 × 29.92 inches overall desktop envelope, hardwood likely American walnut, thickness open. Magnetic ferrous underside for 3D-printed dock/KVM/accessory cradles; organization shelf with probable laptop arm; black straight and custom curved T-slot rail idea for LG ultrawide and Audioengine speakers.
- Pinterest access now works. Visually inspected both specific pins and board overview. Sustema main form has an angled wraparound outline and central seating recess. Do not claim whole-board review or generated fidelity.
- Updated `Projects/shapr3d-personal/DESIGN-BRIEF.md` with source links, proposed construction logic, verified/provisional hardware envelopes, and explicit unknowns. `desktop-parameters.json` records exact footprint and null values for undecided dimensions.
- Full rectangular 1 mm steel sheet estimated 24 lb; smaller panels proposed, not approved. Wood-movement allowances needed. Magnet capacity requires physical stack testing. Structural rail must not rely on thin sheet for arm loads.
- Live Humanscale M21BJTBC configurator shows black 8-inch/8-inch links, standard tilt, 100 mm VESA and clamp; successor M2 Pro wording. Notebook holder not selected. Native SolidWorks import and STEP conversion verified in prior entry.
- Asked whether standing or fixed base, and slim versus substantial edge. Answers pending. No custom geometry generated or final thickness selected.
- Next: use answers to develop desktop/platform layout, then fit equipment with actual revision/adapter/cable clearances. Curved rail fabrication and load ratings remain unverified. No purchase or supplier communication performed.

# Custom desk base and rail research

SessionID: 2026-09-15-custom-desk-base-rail
Agent · Surface · Machine: GPT / Codex desktop / Sean's Mac
Context: personal-solo

Sean confirms existing Humanscale laptop holder and clearance work; do not reopen that question. Prefer complete Aero standing-base reuse, but documented replacements are acceptable. Custom longitudinally bent black T-slot rail is selected in principle; investigate specifications and pricing rather than segmented alternatives. Smaller thin steel panels are accepted, with broad flexible coverage for frequently changing magnetic modules.

Working files remain outside the portable workspace in Projects/shapr3d-personal. Updated DESIGN-BRIEF.md and desktop-parameters.json; added BASE-AND-RAIL-PLAN.md. Downloaded and visually reviewed relevant Aero assembly drawings in reference/aero-es71-assembly.pdf: bolted complete base appears reusable, but mounting dimensions and revision-specific payload remain unverified. DeskHaus Apex Pro provides a documented fallback ($925 observed configuration, advertised 600 lb lifting capacity); actual interface fit remains pending. Alubend advertises one-off extrusion bending; prepared quotation requirements, no supplier contacted or custom price obtained.

Next: desktop/platform concept with provisional thickness and shelf dimensions, steel coverage zones and frame clearance. Thickness, recess, shelf dimensions and rail radius remain open. No new custom desk CAD produced in this research pass. MCP installation/test and native SolidWorks-to-STEP reference conversion were completed in prior sessions.






### 2026-09-15 — A8 third node: R2's premise demonstrated, `wght` settled as a true positive

SessionID: 2026-09-15-work-mbp-probe-wght
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5
Project(s): 19-workspace-brain

Summary: Third live node, probed to settle whether the raw variable-font weight axis (`wght`)
was a true positive or an artifact of Figma echoing a resolved axis. Settled: true positive,
and the same data proves R2's underlying premise.

The decisive evidence is a natural experiment, not an argument. A 15px focus-ring radius
appears in node 1 as the BARE property `radiusRing: 15`, with no focus-ring token anywhere in
that node's map; it appears in node 3 as the TOKEN `focus-ring-radius/md: 15`, with no bare
key. One concept, one value, two nodes — bare where unbound, token where bound. If bare keys
were echoes of bound properties, node 3 would show both; it shows one. So a bare key can be
trusted to mean unbound, which is the assumption R2 rests on and had not previously been
tested.

Applied to `wght`: node 1 reports 400 while its only weight token is `font-weight/medium: 500`;
node 2 reports 461 against tokens 500 and 600. Neither value exists as a token in its own map,
so neither can be an echo. Node 3 reports 400 alongside `font-weight/normal: 400`, which is
coincidence — 400 is Regular. Likely cause worth naming: the `ligature/*` entries show this
file uses variable ICON fonts, which carry their own `wght` axis; `var(--icon-size)` is bound
and the icon weight axis is not, which also explains node 2's otherwise odd 461.

Also confirmed on node 3: the rebuilt property-name discriminator holds — `foreground` passes,
and the Figma-only construction tokens (`Day/top-left` and siblings, sanctioned by doctrine
rule 0) pass as tokens. No metadata was supplied for this node and the probe correctly
reported `verified: R1, R2` only, declining to claim R3 rather than implying a clean tree.

Three nodes now: node 1 eight R2 hits, node 2 one, node 3 five. R1 clean on all three — the
hard gate has not over-fired once on real production work.

CONCURRENCY: the Cursor `@shadcn/lint` work is still in-flight and uncommitted in this tree,
with its routing fixture red and `trigger-routes.md` drifted. This commit again contains only
the probe files.
--- END BLOCK ---


### 2026-09-15 — A8 over-fire test: a second node rebuilt the R2 discriminator

SessionID: 2026-09-15-work-mbp-probe-overfire
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5
Project(s): 19-workspace-brain

Summary: Sean asked for a second node specifically to check whether R2 over-fires. It did,
immediately, and the fix is the more valuable half of A8.

The separator-based discriminator flagged `foreground` — a real single-word semantic token,
sitting among `surface/popover` and `chrome/border/subtle` with a `var(--sem-muted-foreground)`
CSS twin. Flagging it would have told a designer to bind something already bound.

Three attempts, each failing on live data the previous one had not seen: "a token has a
slash" flagged doctrine's own `space-0` / `radius-none` / `border-width-0`; "a token has a
separator" flagged `foreground`; the rule that holds is **"the key names a Figma/CSS
property"**. Token names are unbounded and system-specific; property names are a closed,
stable set. Keying on the open set was the error, and the tell was in the first node all
along — it was full of bound fills and produced no colour-valued bare key, because unbound
values only ever surface under a property name.

After the rebuild: node 2 reports 1 hit (was 2), node 1 still reports 8 (unchanged).
Precision up, detection unweakened.

R3 also gained live vocabulary: real trees use `symbol` / `instance` / `slot` / `frame` /
`text`, and a `slot` nested inside an instance must not reset instance context or every icon
vector in a composed overlay would be flagged. Pinned by self-test.

Open, stated: both nodes report a raw variable-font weight axis (`wght`) at different values
while named weight tokens exist in the file. Consistent and probably genuine — if Figma
merely echoed a resolved axis, node 2's would match its bound weight token, and it does not.
Not rounded up to certain.

Generalised into [[decision-capture-and-assess-split]]: when writing a discriminator,
enumerate the closed set, never the open one.

CONCURRENCY NOTE: a Cursor session (Grok 4.6) landed `@shadcn/lint` work in this same tree
mid-session — new routes, knowledge-hints, `_INDEX`, `09-tools/shadcn-lint/`, and a baton
rewrite. Its `shadcn-lint-service` routing fixture is currently RED and `trigger-routes.md`
has drift; both belong to that in-flight work, not to this. This commit deliberately contains
only the probe files, so their work is left untouched in the tree for them to finish. I
corrected one stale line in their baton rewrite (it still said the probe had only seen
synthetic fixtures).
--- END BLOCK ---


### 2026-09-15 — A8 live validation: real MCP output corrected the probe twice

SessionID: 2026-09-15-work-mbp-figma-probe-live
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5
Project(s): 19-workspace-brain

Summary: Closed the gap left by the A8 fragment earlier today — Sean supplied a node URL and
`figma-bind-probe.py` was fed real MCP output for the first time. It ran end to end and
corrected the capture contract in two places that fixtures could never have caught.

(1) `get_metadata` returns `<frame …><symbol …/></frame>`: types are element TAGS and there
is NO paint attribute at all. The original R3-from-metadata path required a node to be
"painted", so it could never fire on real output — and a self-test asserted it worked, using
an invented `type="RECTANGLE" fill="#fff"` shape Figma does not emit. R3 now judges a raw
shape by tree position: top-level chrome fails, the same shape inside an instance is that
component's own internals (icon vectors) and is left alone.

(2) `get_variable_defs` returns a MIXED map — token paths, `var(--x)` references, and bare
property names whose values are the resolved literals of UNBOUND properties. That third kind
is precisely what R2 exists to refuse and it is visible nowhere else; the probe was not
reading the map for R2 at all. Before the fix it would have reported "R1 and R3 verified, 0
violations" on a component carrying eight unbound properties — a false pass, the worst
outcome for a prove-gate. A follow-on fragility surfaced while fixing it: "a token has a
slash" would have flagged doctrine's own hyphenated spellings (`space-0`, `radius-none`,
`border-width-0`), so the discriminator is now "a token has a separator", pinned in both
directions by self-test.

Findings on the live node: R1 clean — no `Color/*` primitives anywhere, which is the evidence
that the hard gate does not over-fire on real production work. R3 clean — every child is a
variant symbol. R2 found eight unbound properties spanning height, padding, gap, radius,
focus-ring radius, font size, line height and weight: exactly the families the Density
standing rule names, on a control, while tokens for those families exist in the same file.
Reported to Sean in session; the capture stayed in the scratchpad.

Also corrected a rule I had written wrong earlier in the day: I justified scratchpad-only
captures as wall 3 ("employer content must not be committed here"). Wall 3 is
one-directional — nothing personal into employer repos — and employer design data is tracked
in this vault by design (CDS file key, token names and hex values already live across
02-centricPLM, 09-figma-repo-sync-plugin, project-context-detail and the log archive). Fixed
in the probe docstring, its --emit-template help, figma hub step 7, the close-out SKIP text,
the decision memo and the report. A wrong rule written into a skill surface gets followed
later, so it was worth the pass.

Generalisable lesson, recorded in [[decision-capture-and-assess-split]]: a detector built
only against fixtures of your own design tests your imagination, not the tool.

22 harness gates green, 43/43 negative fixtures, ruff clean.

Report: `07-projects/19-workspace-brain/reports/figma-bind-probe_v1.0_2026-09-15.md`
--- END BLOCK ---


### 2026-09-12 — PlanetCompiler regional catchment and shared terrain completion

SessionID: 01a08bae-ad4a-7dc1-bfb2-f6d79fdd25fe-phase3-2026-09-12
ParentSessionID: 01a08bae-ad4a-7dc1-bfb2-f6d79fdd25fe
--- SESSION BLOCK ---
Date: 2026-09-12
Agent: Codex
Surface: Codex desktop
Machine: Personal Mac, Apple M3 Max
Project(s): PlanetCompiler; independent Planet Lab
Continuity: The September 10 phases-one/two note was already folded into session-log.md by another machine. This additive continuation retains the same parent task and uses a distinct compaction key so new completion evidence is not discarded.
Phase-three follow-up: Sean authorized Continue and resumed on September 12. Completed the conditioned catchment core, separate routing/physical ground, finite lake water and conservative solid accounts, authoritative shared-triangle queries, bounded native display and editor playback. Debug/Release each 7 core suites,112 regional checks/24 planted corruptions,78 global and65 strip checks pass. Final native17/17, live regional1771/1771 with five byte-equal histories/90queries, actualSlate controls8/8 and eleven independent original-pixel captures pass. Corrected below-scene placement and animated-focus failure; preserved all eleven failed images and later cropped top view. Final wider top passes. Scientific and rendering limits/human acceptance remain explicit. Independent first84/86 report was overwritten; reconstruction is labeled and original104/106 preserved. All implementation remains PlanetCompiler; Legion untouched.
Phase-three source checkpoints: f0bf700,234d8e8,18a762c,a468110,a112e1c,a0fe2ae (final evidence checkpoint); source/evidence checker, all seven intent criteria and canonical validators pass; complete artifact manifest at evidence/phase-3/phase-report.json. Native editor left clean/stopped on final5000-year elevation at localhost8765; agents complete.
Phase-four follow-up: Sean instructed Continue after phase three. Completed immutable regional quadtree hierarchy, explicit mixed-detail stitches, all-mask triangle-overlay errors, separate source/committed queries and atomic async-cooked native collision/display publication. Review corrected nonmonotone balancing, worker marker path, valid-root placement and subtle/absolute child-transform bypass. Preserve the first oracle runs, initial 18/24 native failure, zero-probe live attempt and complete pre-guard run. Debug/Release each pass 9/9 core suites, 105/105 independent terrain checks with 22 planted corruptions and 21,900 geometric probes, plus 1,120 actual source and 1,120 emitted queries. Prior regional/global/strip audits pass 112/78/65 each. Final native 24/24, live 1,837/1,837 with 13,200 real collision probes (12,992 distinct), eight actual controls and all twelve independently inspected original captures pass. Maximum actual world mismatch is 1.758e-6 m against the 0.02 m collision/display gate.
Phase-four checkpoint: e9593d3, source/evidence checker and all seven intent criteria pass; evidence/phase-4/phase-report.json records source and all retained artifact hashes. Native source 8a9faa9 independently reviewed. Editor PID 66415 left clean on N64 finest Elevation at 2,000 years, actual terrain selected/focused and only localhost8765 listening. No pending replacement, PIE or open assets; observer removed, all agents complete. Source spacing remains 500 m at 32 km/N64. No added geology, continuous streaming/geomorphing, production traversal, frame-rate or photographic acceptance. Human acceptance remains pending. Native repo has no remote; Legion remains untouched. Canonical generation, routing, integrity, links, workspace, first-wave detector and negative-fixture validation passes.
Phase-five active: Sean continued. Frozen camera/quantization/readiness contract and independent design review at native9edd216; intent gate/ready passed. G5/U5/V5 implementing in isolated view-core/view-unreal/view-oracle worktrees. V5 freezes before new implementation access. Root owns all editor calls and ≥100submissions/10publications/2000collision-probes, actual controls, motion/pixel review and source/evidence closeout. No phase-five acceptance is closed yet.
Next: complete phase five within its bounded contract. Preserve original references, adversarial visual gates and Legion.
Handoff: 07-projects/13-legion/docs/planet-lab-independent/SESSION-STATE.md
--- END BLOCK ---

### 2026-09-15 — Proto PR 79 merge conflicts resolved

SessionID: 2026-09-15-work-p79cf
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro
Surface: Cursor
Project(s): saas-plm-prototype (cpes-software)
Summary: Merged origin/main into feat/page-composer-model so proto PR 79 is mergeable after #80 Material Symbols. Kept page-composer wiring; Pages tab uses `web`, Configure page uses `open_in_new`; renamed ComposerTree.tsx → ComposerTreeList.tsx to avoid a case-insensitive clash with composerTree.ts.
Decisions:
  - centric-engineering: push the conflict resolution; do not self-merge the PR.
Evidence:
  - PR 79 mergeable + CI (build, ds-check, CodeQL) @ https://github.com/cpes-software/saas-plm-prototype/pull/79 — verified
Next:
  - Human review and merge of proto PR 79 (no Linear file — GitHub PR is the tracker).
--- END BLOCK ---


### 2026-09-12 — PlanetCompiler regional catchment and shared terrain completion

SessionID: 01a08bae-ad4a-7dc1-bfb2-f6d79fdd25fe-phase3-2026-09-12
ParentSessionID: 01a08bae-ad4a-7dc1-bfb2-f6d79fdd25fe
--- SESSION BLOCK ---
Date: 2026-09-12
Agent: Codex
Surface: Codex desktop
Machine: Personal Mac, Apple M3 Max
Project(s): PlanetCompiler; independent Planet Lab
Continuity: The September 10 phases-one/two note was already folded into session-log.md by another machine. This additive continuation retains the same parent task and uses a distinct compaction key so new completion evidence is not discarded.
Phase-three follow-up: Sean authorized Continue and resumed on September 12. Completed the conditioned catchment core, separate routing/physical ground, finite lake water and conservative solid accounts, authoritative shared-triangle queries, bounded native display and editor playback. Debug/Release each 7 core suites,112 regional checks/24 planted corruptions,78 global and65 strip checks pass. Final native17/17, live regional1771/1771 with five byte-equal histories/90queries, actualSlate controls8/8 and eleven independent original-pixel captures pass. Corrected below-scene placement and animated-focus failure; preserved all eleven failed images and later cropped top view. Final wider top passes. Scientific and rendering limits/human acceptance remain explicit. Independent first84/86 report was overwritten; reconstruction is labeled and original104/106 preserved. All implementation remains PlanetCompiler; Legion untouched.
Phase-three source checkpoints: f0bf700,234d8e8,18a762c,a468110,a112e1c,a0fe2ae (final evidence checkpoint); source/evidence checker, all seven intent criteria and canonical validators pass; complete artifact manifest at evidence/phase-3/phase-report.json. Native editor left clean/stopped on final5000-year elevation at localhost8765; agents complete.
Phase-four follow-up: Sean instructed Continue after phase three. Completed immutable regional quadtree hierarchy, explicit mixed-detail stitches, all-mask triangle-overlay errors, separate source/committed queries and atomic async-cooked native collision/display publication. Review corrected nonmonotone balancing, worker marker path, valid-root placement and subtle/absolute child-transform bypass. Preserve the first oracle runs, initial 18/24 native failure, zero-probe live attempt and complete pre-guard run. Debug/Release each pass 9/9 core suites, 105/105 independent terrain checks with 22 planted corruptions and 21,900 geometric probes, plus 1,120 actual source and 1,120 emitted queries. Prior regional/global/strip audits pass 112/78/65 each. Final native 24/24, live 1,837/1,837 with 13,200 real collision probes (12,992 distinct), eight actual controls and all twelve independently inspected original captures pass. Maximum actual world mismatch is 1.758e-6 m against the 0.02 m collision/display gate.
Phase-four checkpoint: e9593d3, source/evidence checker and all seven intent criteria pass; evidence/phase-4/phase-report.json records source and all retained artifact hashes. Native source 8a9faa9 independently reviewed. Editor PID 66415 left clean on N64 finest Elevation at 2,000 years, actual terrain selected/focused and only localhost8765 listening. No pending replacement, PIE or open assets; observer removed, all agents complete. Source spacing remains 500 m at 32 km/N64. No added geology, continuous streaming/geomorphing, production traversal, frame-rate or photographic acceptance. Human acceptance remains pending. Native repo has no remote; Legion remains untouched. Canonical generation, routing, integrity, links, workspace, first-wave detector and negative-fixture validation passes.
Phase-five active: Sean continued. Frozen camera/quantization/readiness contract and independent design review at native9edd216; intent gate/ready passed. G5/U5/V5 implementing in isolated view-core/view-unreal/view-oracle worktrees. V5 freezes before new implementation access. Root owns all editor calls and ≥100submissions/10publications/2000collision-probes, actual controls, motion/pixel review and source/evidence closeout. No phase-five acceptance is closed yet.
Next: complete phase five within its bounded contract. Preserve original references, adversarial visual gates and Legion.
Handoff: 07-projects/13-legion/docs/planet-lab-independent/SESSION-STATE.md
--- END BLOCK ---

### 2026-09-15 — Proto PR 79 merge conflicts resolved

SessionID: 2026-09-15-work-p79cf
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro
Surface: Cursor
Project(s): saas-plm-prototype (cpes-software)
Summary: Merged origin/main into feat/page-composer-model so proto PR 79 is mergeable after #80 Material Symbols. Kept page-composer wiring; Pages tab uses `web`, Configure page uses `open_in_new`; renamed ComposerTree.tsx → ComposerTreeList.tsx to avoid a case-insensitive clash with composerTree.ts.
Decisions:
  - centric-engineering: push the conflict resolution; do not self-merge the PR.
Evidence:
  - PR 79 mergeable + CI (build, ds-check, CodeQL) @ https://github.com/cpes-software/saas-plm-prototype/pull/79 — verified
Next:
  - Human review and merge of proto PR 79 (no Linear file — GitHub PR is the tracker).
--- END BLOCK ---


### 2026-09-15 — A8: the Figma construction gate becomes a detector

SessionID: 2026-09-15-work-mbp-figma-probe
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5
Project(s): 19-workspace-brain

Summary: A8, the last open row from the 2026-09-11 automation review. It was classified a
capability mint rather than a check because capture needs MCP, which only the agent has.
Resolved by splitting the gate at the tool boundary: the agent captures via
get_variable_defs/get_metadata into its scratchpad, and `09-tools/figma-bind-probe.py`
judges the capture deterministically. `--emit-template` prints the exact MCP calls so the
agent half is mechanical.

Rules taken verbatim from the figma hub hard gate and figma-ds-surface-authoring: R1 a bound
`Color/*` primitive (FAIL), R2 raw unbound value with zeros explicitly not exempt (FAIL), R3
painted rect where an instance belongs (FAIL), R4 density-unaware ladder on a control (WARN,
because general surface radius may correctly use the Radii ladder), R0 an allow entry with no
written reason (FAIL — doctrine says exceptions are noted, not silently left). An empty
capture exits 2, never 0: "no findings" and "no evidence" are different claims.

Preflight defect found on the way: capability-registry detected Figma with `mcp__*figma*__*`,
but Claude Code mounts the server under a UUID (`mcp__<uuid>__use_figma`), so the capability
read as ABSENT while live and authenticated — every `requires: [figma-mcp]` skill would have
silently degraded. Pattern fixed to `mcp__*figma*` with the reason recorded inline. Found only
because A8 forced a real preflight instead of a documented one.

Employer wall: `whoami` is the work account (Centric org). Running the probe is
fine (read-only, Sean's own work account) but captures are employer content — both fixtures
are synthetic and say so, and the skill, CLI help and close-out SKIP text all say scratchpad.

Wired: close-out figma row goes from two bare SKIPs to SKIP-for-capture plus a real CLI for
assess; harness quality lane (22 gates); CI runs the self-test and both fixtures, asserting
the violation fixture FAILS; figma hub step 7; five Layer-0 routes. The old
`test_figma_is_honest_skip` encoded the pre-A8 world and is now
`test_figma_splits_capture_from_assess`, asserting both halves.

OPEN AND STATED: the probe has never been fed real MCP output. The capture contract comes
from documented tool shapes, not observed ones. One Figma node URL and one run closes it.
Recorded as a gap rather than rounded up to done.

22 harness gates green, 43/43 negative fixtures, 48/48 matcher cases, 14/14 trajectories,
ruff clean.

Report: `07-projects/19-workspace-brain/reports/figma-bind-probe_v1.0_2026-09-15.md`
Decision: `[[decision-capture-and-assess-split]]`
--- END BLOCK ---


### 2026-09-15 — A8: the Figma construction gate becomes a detector

SessionID: 2026-09-15-work-mbp-figma-probe
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5
Project(s): 19-workspace-brain

Summary: A8, the last open row from the 2026-09-11 automation review. It was classified a
capability mint rather than a check because capture needs MCP, which only the agent has.
Resolved by splitting the gate at the tool boundary: the agent captures via
get_variable_defs/get_metadata into its scratchpad, and `09-tools/figma-bind-probe.py`
judges the capture deterministically. `--emit-template` prints the exact MCP calls so the
agent half is mechanical.

Rules taken verbatim from the figma hub hard gate and figma-ds-surface-authoring: R1 a bound
`Color/*` primitive (FAIL), R2 raw unbound value with zeros explicitly not exempt (FAIL), R3
painted rect where an instance belongs (FAIL), R4 density-unaware ladder on a control (WARN,
because general surface radius may correctly use the Radii ladder), R0 an allow entry with no
written reason (FAIL — doctrine says exceptions are noted, not silently left). An empty
capture exits 2, never 0: "no findings" and "no evidence" are different claims.

Preflight defect found on the way: capability-registry detected Figma with `mcp__*figma*__*`,
but Claude Code mounts the server under a UUID (`mcp__<uuid>__use_figma`), so the capability
read as ABSENT while live and authenticated — every `requires: [figma-mcp]` skill would have
silently degraded. Pattern fixed to `mcp__*figma*` with the reason recorded inline. Found only
because A8 forced a real preflight instead of a documented one.

Employer wall: `whoami` is the work account (Centric org). Running the probe is
fine (read-only, Sean's own work account) but captures are employer content — both fixtures
are synthetic and say so, and the skill, CLI help and close-out SKIP text all say scratchpad.

Wired: close-out figma row goes from two bare SKIPs to SKIP-for-capture plus a real CLI for
assess; harness quality lane (22 gates); CI runs the self-test and both fixtures, asserting
the violation fixture FAILS; figma hub step 7; five Layer-0 routes. The old
`test_figma_is_honest_skip` encoded the pre-A8 world and is now
`test_figma_splits_capture_from_assess`, asserting both halves.

OPEN AND STATED: the probe has never been fed real MCP output. The capture contract comes
from documented tool shapes, not observed ones. One Figma node URL and one run closes it.
Recorded as a gap rather than rounded up to done.

22 harness gates green, 43/43 negative fixtures, 48/48 matcher cases, 14/14 trajectories,
ruff clean.

Report: `07-projects/19-workspace-brain/reports/figma-bind-probe_v1.0_2026-09-15.md`
Decision: `[[decision-capture-and-assess-split]]`
--- END BLOCK ---


### 2026-09-15 — Automation second wave: A4, A5, A9 applied; A8 stays blocked

SessionID: 2026-09-15-work-mbp-automation-wave2
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5
Project(s): 19-workspace-brain

Summary: Phase 6 — closed the remaining automation candidates from the 2026-09-11 review.

A5 (ruff): measured the blast radius before wiring anything. Defaults return 143 findings,
`E,F` returns 402 (395 of them line-length). Selected `E9`/`F`/`I` only — 7 errors, all
auto-fixed — and excluded BLE001/S110/S112/PLW1510 because fail-open and manual returncode
checks are the contract here, not sloppiness. Declared in `ruff.toml` so local and CI agree.
It caught its own author within the hour (two F541s in the new A9 lint).

A9 (`validate-evidence-grades.py`): any report using the evidence-grade vocabulary 3+ times
must declare the legend and name a re-runnable detector. One real violation
(`agent-load-miss-review.md`) fixed. `--strict` adds pre-registration fields but only on
two distinct experiment signals — the first cut fired on `process-rigor-gaps` because
"experiment" appears there as a trigger word in a routing table.

A4 (`nightly.py`): the recipe's executable form — fold → rebuild → verify → watch → commit
(opt-in, allowlisted paths, refuses on a red tree). Python not `.sh`, because portable-first
is a core rule and the fleet includes Windows. Nothing is scheduled.

A8 stays blocked and is stated as such: it needs a Figma produce that cannot refuse `Color/*`,
and manufacturing one would be theater.

Two new candidates from measurements the first review did not have. C1 (applied):
1,443 trigger terms, 92 claimed by >1 skill — 67 benign (same chain), 25 cross-chain, now a
harness check with a ceiling of 25 rather than fail-at-zero. C2 (queued, not built):
`06-context/artifact-registry.md` is 6,942 tokens, the largest recurring cost after AGENTS.md
itself, and it is a structural INDEX — the same shape already fixed for the skill registry and
_INDEX. A retrieval CLI plus a read-order change is real work; queued with the number attached
(~28% of the 21.7k session floor) rather than half-built at session end.

19 harness gates, all green. 48/48 matcher cases, 14/14 trajectories, vault-health 0/0, ruff clean.

Report: `07-projects/19-workspace-brain/reports/automation-second-wave_v1.0_2026-09-15.md`
Decision: `[[decision-lint-narrow-or-not-at-all]]`
--- END BLOCK ---


### 2026-09-15 — C2: the artifact registry moves behind a CLI; session floor down 32%

SessionID: 2026-09-15-work-mbp-artifact-retrieval
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5
Project(s): 19-workspace-brain

Summary: `06-context/artifact-registry.md` cost 6,942 tokens and CLAUDE.md read-order item 4
told every agent to read it — the largest recurring item in the session floor after AGENTS.md
itself. It is a structural index, and the same fix was already applied twice in this workspace
(skills.registry.json → skill-loadset.py; _INDEX.md → knowledge-hints + server-side parsing)
and simply left standing in a third place.

Built `09-tools/artifact-find.py`: terms search name/path/group/purpose with name hits
outranking prose, plus `--path`, `--list`, `--json`, `--limit`. Measured: reading the file is
6,942 tokens; `--list` (the whole map) is 575; a real query is 100. A no-match points at
vault-retrieve rather than returning empty, because a bare "no results" invites the agent to
conclude nothing exists.

`--check` is half the tool — a retrieval layer whose source drifts starts missing SILENTLY,
which is worse than the whole-file read it replaced. It verifies every entry is parseable,
has a Purpose to match on, a YYYY-MM-DD to age against, and a unique name. Live: 36/36
complete. It runs in CI and in /session-end step 4, right after the step that writes the file.

Contract changed in four places (CLAUDE.md item 4, AGENTS.md item 9, _CONTEXT.md, /optimize
step 7 — where a whole-file read stays correct and is annotated as the one legitimate caller).
Harness model updated only AFTER the contract, so the number followed the cost rather than
leading it.

Result: session floor 21,697 → 14,778 (−31.9%), worst-case legal request 62,110 → 55,191.
Locked three ways: session_floor budget lowered 25,000 → 17,000 so a revert (21,720) fails CI;
a self-test asserting the ceiling sits in that gap, verified non-vacuous by raising it to
99,000 and watching the test fail; and an `avoided_by_retrieval` line so the 6,942 stays
visible instead of vanishing from the accounting.

21 harness gates green, connections 8/8, every budget met, 48/48 matcher cases, 14/14
trajectories, vault-health 0/0, ruff clean.

Not done, and stated: this does not shrink AGENTS.md (7,691) or user-preferences.md (2,331) —
both are always-on content rather than indexes, so the same trick does not apply. And the
budget catches a reverted contract, not a model that ingests the file anyway.

Report: `07-projects/19-workspace-brain/reports/artifact-retrieval_v1.0_2026-09-15.md`
Decision: `[[decision-indexes-are-queried-not-read]]`
--- END BLOCK ---

### 2026-09-15 — Surface trajectories: three Layer-0 matchers collapsed to one

SessionID: 2026-09-15-work-mbp-trajectories
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5
Project(s): 19-workspace-brain

Summary: Phase 5 of the review prompt. Found three independent Layer-0 implementations —
`prompt_route.py` (Cursor), a fork inside `dispatcher.py` (Claude Code), and a copy inside
`evaluate-skill-routing.py` (the 48 fixtures). The fixtures tested the copy, so neither live
surface was under test by anything. Ran the same 48 utterances through both real entry
points: 6 divergences (12.5%). Cursor had no Layer-1 lexical fallback (contract-documented,
so non-compliance rather than difference); the Claude fork deduped knowledge hints by trigger
instead of by target and silently dropped them. Both wrong, opposite directions. That is the
"Cursor didn't find the skill" complaint, reproduced.

Collapsed to one matcher instead of patching two into agreement: ported Layer 1 into
prompt_route, made handle_user_prompt delegate, made evaluate-skill-routing import
term_matches. Re-measured: 0 divergences.

Built `09-tools/evaluate-surface-trajectories.py` — executes each surface's real entry point
(claude-code hook, cursor hook, shell-agent via skill-loadset, hookless adapters asserted
statically), asserts expect/forbid paths, headers, silence, and hook-surface PARITY, plus a
structural one-matcher guard so re-forking fails CI for every utterance, not only corpus
ones. `--self-test` plants a divergence and asserts parity fails on it. 14 cases.

Unification immediately surfaced its own cost: a bare status-note payload began appearing on
non-work utterances on both surfaces at once. Fixed with a general rule (a payload of nothing
but parenthetical notes is noise) which preserves the visible miss for work verbs; two
fixtures now hold it.

Wired: CI, the workspace-harness quality lane (17 gates), AGENTS.md enforcement chain, the
self-improve close-out row, five Layer-0 routes. All three harness lanes green; 48/48 matcher
cases; 14/14 trajectories; vault-health 0/0.

Not proven, deliberately: that a model *reads* what it receives. Injection is not compliance;
that needs real-session outcome data, not fixtures.

Report: `07-projects/19-workspace-brain/reports/surface-trajectories_v1.0_2026-09-15.md`
Decision: `[[decision-one-matcher-per-workspace]]`
--- END BLOCK ---


### 2026-09-15 — Workspace harness: reachability + traversal cost become detectors

SessionID: 2026-09-15-work-mbp-harness
--- SESSION BLOCK ---
Date: 2026-09-15
Machine: Work MacBook Pro (main, going forward)
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5
Project(s): 19-workspace-brain

Summary: Adversarial second pass over the 2026-09-11 first-wave automation, run against the
live tree rather than the report. Found `main` CI-red in two places, both introduced by the
pass that added the gates: an unindexed knowledge entry (`plain-language.md`) and a
clock-dependent fixture in `test-validators.py` that was green only on its authoring day.
Found four Layer-0 routes naming a file that does not exist, a `status: canonical` doc
(`model-routing.md`) with zero inbound edges and zero routes, ten knowledge entries indexed
but matchable by nothing, one skill (`github-guardrails`) reachable by nothing, a
`vault-health.py` link resolver that could not resolve any note→skill edge (keyed on stem;
every skill is `SKILL.md`), and `vault-health.py` itself wired into no gate. Sixteen defects,
all fixed.

Built `09-tools/workspace-harness.py` — stdlib-only, read-only, clock-free. Three lanes:
quality (runs the enforcement chain, reimplements nothing), connections (seven graph checks
nothing else performs — Layer-0 target resolution, skill reachability, hub-chain ascent,
registry paths, knowledge routability, `_INDEX` link resolution the way `prompt_route.py`
resolves it, named-detector existence), tokens (contract floor 10,305 · session floor 21,656 ·
load set p50/p95/max 7,877/12,261/20,057 · worst-case legal request 62,069 · banned ingest
87,154 = 1.4× the legal worst case). `--self-test` proves each check can fail.

Two modelling corrections the vault forced: reachability is three grades, not two (141
hub-prose spokes are reported, never failed — failing them every run would kill the detector);
the chain invariant is subsequence, not prefix and not the tier enum (sub-spokes are legitimate
topology). Attach points so it is not another unused script: CI (`--self-test` then
`--connections --tokens`, plus `vault-health.py`), the AGENTS.md enforcement chain,
`close-out-dispatch.py` under a new `self-improve` row (`rigor_role: command-hub`), and seven
Layer-0 routes.

All three lanes green; routing corpus still 48/48; vault-health 0/0.

Not covered, deliberately: phase 5 (per-surface routing trajectories — the harness proves the
graph is traversable, not that a given model traverses it) and phase 6 (A4/A5/A8/A9 remain
open). Nothing here touches the visual/Figma lane.

Report: `07-projects/19-workspace-brain/reports/workspace-harness_v1.0_2026-09-15.md`
Decision: `[[decision-reachability-is-a-detector]]`
--- END BLOCK ---

### 2026-09-14 — Canvas live-mirror + employer repo dest

SessionID: 2026-09-14-work-c4nvx
--- SESSION BLOCK ---
Date: 2026-09-14
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6 / Cursor / Work MBP
Project(s): 19-workspace-brain
Summary: Harvest was writing git copies only, so Recents in this checkout still pointed at parent `~/Projects` canvases. `cursor-externalize.py` now mirrors vault canvases into `…-workspace/canvases/` and copies company canvases into that repo's `canvases/` (never this vault). Mixed-parent `flavours-` / `guided-setup-` moved into saas-plm-prototype.
Decisions:
  - Employer canvases dual-home in the owning `cpes-software/*` checkout's `canvases/`, not skip-and-drop.
  - Flavours / Guided Setup belong in saas-plm-prototype (design sandbox), not workspace-brain.
Evidence:
  - Live mirror @ `~/.cursor/projects/Users-sean-sands-Projects-workspace/canvases/` — verified (7 `.canvas.tsx`)
  - Employer copies @ `cpes-software/cds/canvases/` and `cpes-software/saas-plm-prototype/canvases/` — verified on disk, untracked; no employer commit (centric-engineering)
Next:
  - Open employer PRs for untracked `canvases/` in cds + saas-plm-prototype (do not auto-commit)
  - First-wave leftovers: A8 Figma bind probe, A4 nightly.sh without cron, A5 ruff, A9 analysis lint
  - Human merge cds #35 onto `main` (do not merge from an agent)
  - Open Engine residue not filed — Linear MCP absent on this Cursor session
--- END BLOCK ---

### 2026-09-11 — Plan-ahead + cds export gate

SessionID: 2026-09-11-plan-ahead-export-gate
--- SESSION BLOCK ---



### 2026-09-10 — PlanetCompiler controlled histories and connected globe

SessionID: 01a08bae-ad4a-7dc1-bfb2-f6d79fdd25fe
--- SESSION BLOCK ---
Date: 2026-09-10
Agent: Codex
Surface: Codex desktop
Machine: Personal Mac, Apple M3 Max
Project(s): PlanetCompiler; independent Planet Lab scoped handoff
Summary: Resumed the authorized native handoff. Implemented five prescribed spherical material-strip histories with versioned recipes and material/age ledgers, then connected the standalone Release compiler to bounded asynchronous Unreal MCP tools. Completed independent science and native lifecycle reviews and corrected the defects found. Debug/Release each passed 3/3 CTest suites and 65/65 independent checks, including eight planted defects; 9/9 native tests and 59 live MCP checks passed. Built and inspected an interactive evidence page using actual outputs. Human acceptance and all global-planet/visual claims remain pending. No Legion files changed.
Commits: PlanetCompiler a3cc5f0, 86ea71f, 2b470bf; local-only repository with no remote configured.
Next: Review the completed native phase-two diagnostic, then specify the bounded regional surface/hydrology model before phase 3. Preserve original high-resolution references, adversarial visual gates, and all Legion work.
Handoff: 07-projects/13-legion/docs/planet-lab-independent/SESSION-STATE.md
Follow-up: design-hook finding fixed in PlanetCompiler a0d35bf by removing a decorative side border. Browser, scoped detector and evidence-integrity checks passed; no suppressions or unresolved findings.
Phase-two follow-up: Sean approved the connected globe. Integrated spherical finite-volume core, per-birth-plate material transport, explicit supported/unresolved ledgers, native diagnostic globe and real scheduled playback. Debug/Release 5/5 core suites, 78/78 independent global checks with 13 planted corruptions, 65/65 strip regression; clean native 12/12, global MCP534, strip MCP59 and actual Slate controls8/8 passed. Six final captures were independently inspected. Preserved hot-reload, debug-overlay, stopped-playback and first-black-frame observations; corrected confirmed defects, retained unconfirmed first-use anomaly and model/rendering limits. Human acceptance remains pending. No phase 3 or Legion edits.
Phase-two commits: da88d1b, e801aa3, 342ecc7, 39071e7, 797e48f and 29744d6 (final evidence checkpoint); implementation repo remains local-only.
--- END BLOCK ---


### 2026-09-09 — Cursor employer-repo Layer-0 routing

SessionID: 2026-09-09-work-prompt-route
--- SESSION BLOCK ---
Date: 2026-09-09
Machine: Work MacBook Pro
Surface: Cursor
Project(s): 19-workspace-brain (from a cds Figma generate miss)
Summary: Semantic + theme/mode token binding already lived in design-engineer / figma hub / figma-ds-surface-authoring but did not fire in Cursor-on-cds. Gap: no beforeSubmitPrompt injection, curated `figma` route skipped the hub + token gate, vendor figma-use was MANDATORY, snds-local omitted the figma hub, wrapped YAML triggers iterated as letters. Fixed with shared prompt_route.py, user-global beforeSubmitPrompt, FIGMA_GENERATE_ROUTE, expanded triggers/hard gates, parser + plugin 0.3.1.
Evidence:
  - Knowledge: [[cursor-employer-repo-skill-routing]]
  - Decision: [[decision-cursor-prompt-route-hook]]
  - Smoke (cds cwd): `figma` → FIGMA_GENERATE_ROUTE HARD GATE; ack prompts emit `{}`
Next:
  - Restart Cursor once so hooks.json reload is certain
  - `claude plugin install snds@snds-local` (or restart) to pick up `/snds:figma` 0.3.1
  - Resume cds Wave 1 token rebind (primary-soft) after this routing fix
--- END SESSION BLOCK ---

SessionID: 2026-08-31-cds-consolidation
--- SESSION BLOCK ---
Date: 2026-08-31
Machine: Work MacBook Pro
Surface: Cursor
Agent: Claude Opus 5 / Cursor / Work MBP
Project(s): cds (was ds-docs), centric-ui, saas-plm-prototype (employer — `centric-engineering`)
Summary: Started the CDS consolidation — making `cpes-software/cds` the single DS write surface
so the system versions independently of its consumers. Strategy is mirror-gate-flip over a
deliberate dual-source period rather than a move: cds receives the DS by copy while
centric-ui stays authoritative, with a CI parity gate that fails on divergence. Four PRs
opened; centric-ui deliberately untouched.

Four structural findings, each now documented in-repo rather than in agent memory:
  - `cpes-software/ds-docs` was ALREADY renamed to `cpes-software/cds` on GitHub; only the
    local checkout and remote URL were stale.
  - CDS has never contained a `.storybook` on any branch or in any history — the two-tool
    README describes an iframe at localhost:6006 into centric-ui. Moving Storybook is part
    of the migration, not a precondition.
  - The semantic token layer is NOT in `@centric/tokens`. `@theme` + the whole `--sem-*`
    family live in `centric-ui/app/app.css` (852 lines), so the packages are visually
    self-insufficient. Three drifting copies: 852 / 479 / 307 lines across centric-ui, cds,
    proto. Generated palette drifted too (1722 in package vs 1724 in both consumers).
  - The prototype had NO DS pin. Its sync script short-circuits on a sibling checkout, so it
    silently consumed `feat/figma-regen-idempotency@0004f572` — a NON-ANCESTOR of main,
    43 commits short, missing `empty-state`/`statusTone`/`viewTransitions`. Fixed first.

Durable technique learned (worth a knowledge entry if it recurs): `git rev-parse <branch>`
resolves the LOCAL branch, which in a multi-worktree setup is routinely stale — always prefer
`origin/<ref>`. This bit twice in one session: it is the root cause of the prototype pin bug,
and my own parity manifest first recorded a 43-commit-stale sha for exactly the same reason.
Also: `secrets` is unavailable in a step-level GitHub Actions `if`, so a condition testing it
silently never matches — map to a job-level `env` first, or a gate quietly passes unchecked.

Decisions taken (Sean, this session):
  - Phase-one distribution stays vendor symlink + `file:` deps (proven in proto); registry
    publishing + build step deliberately deferred as the riskiest, non-essential change.
  - Repo identity `cds`; plain copy with provenance recorded, not history grafting.
  - Review scope: CDS mirror + Storybook + proto flip; centric-ui untouched this pass.

Evidence:
  - cds#4 plan · cds#5 workspaces+apps/docs · cds#6 packages mirror+parity gate (CI green)
  - saas-plm-prototype#57 pin guard (CI green)
  - cds#3 retargeted from the already-merged `chore/license-ci` to `main` so it is reviewable
  - Plan: `cds/docs/plans/2026-08-31-cds-consolidation-plan.md`; provenance:
    `cds/packages/{MIGRATION.md,ds-source.json}`
Next:
  - OPEN DECISION for Sean: the semantic split (PR C) needs the layer extracted from
    centric-ui's app.css. Write-surface rule says it lands upstream first; the agreed scope
    says centric-ui is untouched. Recommended resolution is additive — author
    `packages/tokens/semantic.css` in cds, add a `cdsOwned` exclusion to `ds-source.json`,
    and gate it with an extraction-faithfulness check so the temporary 4th copy is verified
    rather than trusted. Not started pending Sean's call.
  - Then PR D Storybook move (depends on C), then proto PRs F (flip to cds) and G (consume
    `@centric/tokens`, delete drifted copies, with qa/ A/B evidence).
  - Set repo secret `CENTRIC_UI_READ_TOKEN` on cds to bring the parity gate to full strength;
    without it only the offline mirror-integrity half runs (annotates a warning, does not
    silently pass).
  - cds#4/#5 are ungated until the broadened CI `pull_request` trigger in #6 lands.
--- END SESSION BLOCK ---

## 2026-09-09 — Independent Planet Lab prototype and adversarial evidence

SessionID: 01a08930-3c92-7ca0-ba45-7c9a4088ddb8
Agent · Surface · Machine: Codex / Codex desktop / personal Mac, Apple M3 Max

Sean requested an additive, completely isolated planetary-generator attempt inside Legion. Created `~/Projects/Legion/planet-lab/` with an independent WebGPU/vgpu application, own package and local Git repository. Isolated commit `b057dc1` on `codex/independent-planet-lab`. Existing Legion files and dirty work were left alone.

Implemented reduced plate kinematics and bathymetry, climate and habitation fields, evolving moisture transport, volumetric clouds and internal lightning emission, camera-relative Earth-scale rendering and continuous 19,000 km orbital insertion to 8 m terrain clearance. Nine numerical tests, native shader validation and seven browser integration checks passed. Actual 1920×1080 motion/stills, optional GPU timestamps and practical-quality timing runs were recorded.

Independent native-resolution review against inspected NASA/NOAA originals remains FAIL. Documented coarse coast geometry, terrain bands/moire, insufficient surface and cloud morphology, stylized city patterns and coarse lightning glow. Physical models remain explicit approximations. Highest-quality full-HD rendering misses the p95 target in some views; Balanced at 1632×918 passed five fixed views (8.8–9.2 ms p95), but a descent window reached 17.9 ms. Sustained 60 fps, full-HD and other GPUs remain uncertified.

Durable scoped baton: [[07-projects/13-legion/docs/planet-lab-independent/SESSION-STATE]]. Code-local README, NORTHSTAR, VISUAL-REVIEW, BUDGET and PRODUCTION-PATH hold the source provenance, test evidence and next architecture. Recommended native candidate is Unreal, with independent causal world-generation data; no native port or deployment performed.

## 2026-09-10 — Isolated Unreal development environment verified

Sean requested setup and resumed after OS permissions required a Codex restart. Created the separate personal-solo `~/Projects/PlanetCompiler` repository, branch `codex/planet-compiler-environment`, local commit `b5f2f90`. Installed Epic Launcher/UE5.8.2, Xcode26.1.1 build17B100, Metal17B54, CMake4.3.4 and Ninja1.13.2. Sean completed sign-ins and accepted the Xcode agreement. Global developer-tools selection remains CommandLineTools; native scripts set Xcode per process.

Portable C++20 Debug and Release tests pass2/2 each. Native editor host compiles, loads and opens. Official ModelContextProtocol + AllToolsets expose52 toolsets on127.0.0.1:8765. Initialize, discovery and read-only current-level query pass, including after the final restart. UE5.8.2 returns blank serverInfo metadata; discrepancy is retained in the smoke report. Disabled unused Android deployment plugin and excluded its autogenerated credential from source.

Evidence and startup instructions are in native README and evidence/setup-report.json. Native repo remains local, clean and independent; Legion sources were not modified. The visible terrain is Unreal’s default starter level, not generated by PlanetCompiler. Native causal geology, streaming renderer and portable-core adapter remain next implementation. Open PlanetCompiler as its own trusted Codex project to load its scoped MCP configuration.

Date: 2026-09-11
Machine: Work MacBook Pro
Surface: Cursor
Project(s): 19-workspace-brain; saas-plm-prototype (#77); cds (#35)
Summary: Workspace now prints a numbered order of operations before executing. Proto `cds-exports-check` gates `@centric/ui/<subpath>` against cds `origin/main` so overlay-ahead cannot hide a Pages fail. Breakers that were invisible: Toaster (`./sonner`) and SplitDragHandle after cds #34 squash.
Evidence:
  - Skill: [[plan-ahead]]
  - Knowledge: [[cds-host-consume-order]]
  - Decision: [[decision-plan-ahead-order-of-operations]]
Next:
  - Merge cds #35, then proto re-export Toaster / SplitDragHandle / ChipMultiSelect
--- END SESSION BLOCK ---

### 2026-09-03 — Figma opacity variables: UI yes, MCP layer-only

SessionID: 2026-09-03-figma-opacity-variables
--- SESSION BLOCK ---
Date: 2026-09-03
Machine: Work MacBook Pro
Surface: Cursor
Project(s): Centric SaaS PLM Design System (`o6o1ZuGHxDow2vHLuYXT6X`); workspace knowledge
Summary: Figma 2026-09-03 “Control opacity at scale” lets the UI bind a number var to color-variable + fill opacity without detaching. MCP `use_figma` / `node.set` is the Plugin API — layer opacity binds work (FLOAT 0–100); paint and color-var opacity writes reject. Applied `Opacity/*` + `opacity/{disabled,scrim,hover,focus,pressed}` and bound Components masters.
Evidence:
  - Knowledge: [[figma-opacity-variables]]
  - MCP re-probe: Button `State=Disabled` (`7:5060`) `get_variable_defs` → `"var(--opacity-disabled)": "50"`; `setBoundVariableForPaint(..., 'opacity')` → Expected 'color'; `node.set` same unrecognized `boundVariables.opacity`
Next:
  - Re-bind Overlay Black/White ramps as alias+opacity when paint/color-var writes ship
  - Do not split Radix A-steps / `interaction/*`
--- END SESSION BLOCK ---

### 2026-08-12 — Proto is the design sandbox (don't strip screens)

SessionID: 2026-08-12-proto-sandbox-model
--- SESSION BLOCK ---
Date: 2026-08-12
Machine: Work MacBook Pro
Surface: Cursor
Project(s): saas-plm-prototype, centric-ui (employer)
Summary: Sean corrected the migration reading: never delete prototype screens because centric-ui already has the page. Proto is Olga+Sean design iteration; consume `@centric/*`; lift net-new into centric-ui.
Evidence:
  - Workspace: [[decision-proto-is-design-sandbox]], pc-05 note, [[feedback-expand-acronyms]]
Next:
  - Inventory proto-only components/composites not in `@centric/ui` and lift those (ChipMultiSelect #290 already open)
  - Catalogue lives on [[decision-proto-is-design-sandbox]]; refresh when a lift lands
--- END SESSION BLOCK ---

> _Older entries archived to [session-log-archive.md](session-log-archive.md) to keep this file cheap to read. Ask to see it only if you need history._


---

### 2026-09-04 — vgpu default + conversation-driven 3D extensions

SessionID: 2026-09-04-voyager-vgpu3d
--- SESSION BLOCK ---
Date: 2026-09-04
Machine: Personal MacBook Pro
Surface: Cursor
Project(s): 19-workspace-brain
Summary: Made vgpu the project-agnostic web GPU default; wired optional 3D MCPs (chisel, maige-3d, Godot, Unity, AgentBridge) as conversation- and living-spec-driven extensions, not standing servers. Also landed concurrent Intent #17 / intent-run.py work already in the tree.
Artifacts:
  - 03-skills/vgpu-webgpu/SKILL.md
  - 03-skills/web-3d-extensions/SKILL.md
  - 08-knowledge/engineering/web-3d-runtime-stack.md
  - 06-context/memory/decision-vgpu-default-web-3d.md
  - 00-bootstrap/templates/cursor-mcp-3d-extensions.json.example
Decisions:
  - New web GPU/WGSL defaults to vgpu; existing Three (Legion) stays on the adapter
  - Extensions are driven by ordinary conversation, research, revision, and living-spec steps; MCP is execute-time preflight only
  - Standing Cursor MCP keeps vgpu HTTP; editor/CSG servers stay project/session scoped
Pending resolved:
  - none (pc-NN unchanged)
Next:
  - Intent GUI: add a local repo, then a real coordinator spec — or personal:SEA-33
  - Reload Cursor MCP if vgpu tools are missing
--- END BLOCK ---



### 2026-09-04 — ShadeGraph: research + scaffold a node-based shader design tool

SessionID: 2026-09-04-voyager-sg21a
--- SESSION BLOCK ---
Date: 2026-09-04
Machine: Personal MacBook Pro
Surface: Claude Desktop (Code tab)
Project(s): 21-shadegraph (new) · 13-legion (integration target)
Summary: Researched vgpu.sh + the Codrops "Prism with vgpu" article + industry node-based shader editors (Unreal Material Layers, Unity Shader Graph, Substance, Blender node-preview, Nuke viewer-per-node, litegraph/ComfyUI, React Flow). Traced Legion's real shader architecture (GLSL chunks + uniforms + per-archetype lab-store — already a de-facto node system). Chose the stack, scaffolded a standalone tool repo, and wrote a comprehensive design plan.
Artifacts:
  - ~/Projects/ShadeGraph/ — new standalone repo (commit 50abc6a): model/compiler/nodes/preview contracts, React app shell, Legion adapter plan
  - 07-projects/21-shadegraph/docs/DESIGN-PLAN.md — research synthesis, stack decision, data model, phased roadmap
  - 07-projects/21-shadegraph/{SESSION-STATE.md, README.md}
Decisions:
  - Stack: React + React Flow 12 (editor shell) + one shared Three/WebGPU preview renderer + pluggable compiler. Rationale: preview fidelity ⟂ node-editor framework — fidelity is owned by compiler+renderer (previews run the real target program), scale by keeping GPU work off the DOM. litegraph/canvas is the documented escape hatch.
  - Compiler targets both backends from day one: glsl-es (drives Legion now) + wgsl/tsl (WebGPU/vgpu future).
  - Home: standalone repo ~/Projects/ShadeGraph (snds/*, own git); vault 21-shadegraph holds docs/baton only (portable-first, like Legion).
  - Vault folder allowlisted in .gitignore (docs-only) so the design plan syncs cross-device.
  - **Workspace project-tracking policy clarified (Sean):** project CONTEXT (reference/guidance/intent/curated media/docs) is tracked for BOTH personal and work projects; NEVER tracked = company/app code or checked-out repos (live in their own repos: centric-ui, prototype, ~/Projects/*) and sensitive customer data (never in the workspace at all — kept with the employer repo). The gate is content-type (context vs code/repo/customer-data), not personal-vs-employer. Encoded as exclude patterns in .gitignore under "07-projects tracking policy".
Evidence:
  - ShadeGraph initial commit @ ~/Projects/ShadeGraph (git log 50abc6a, tree clean) — verified
Pending added:
  - ShadeGraph Phase 1 (graph MVP): pnpm install, wire React Flow shell to store, starter node set + inspector + JSON save/load
  - Resolve 4 open design calls (name; state lib; WGSL-via-emitters vs TSL-as-IR; Legion live-bridge vs export-only) — DESIGN-PLAN §11
Project status changes:
  - 21-shadegraph: (new) → Building (Phase 0 scaffold + design plan complete)
Migration done this session (vault content → correct homes):
  - 03-omni: relocated ~/Projects/Workspace/07-projects/03-omni → ~/Projects/omni; fresh git; new PRIVATE repo github.com/snds/omni (pushed, commit 22c3527). Vault folder now a tracked context pointer stub (allowlisted). node_modules/target excluded.
  - 13-legion/Video (455MB Homeworld 2 frame reference) → moved to ~/Desktop/Legion-Reference-Media/Video (staging). Tracked pointer added: 06-context/external-media-registry.md. Legion vault folder 462MB→6.9MB. Awaiting Sean's durable large-format storage destination.
  - 12-MCS: empty on this (personal) machine + target employer repo unreachable from snds account. Content/access live on the WORK laptop. Queued as cross-device action: playbook in 07-projects/12-MCS/SESSION-STATE.md (SESSION-STATE tracked; folder body deliberately NOT `**`-allowlisted so work-laptop customer data can't leak into the workspace repo) + pending item ^pc-44 (machine-gated, work laptop). Sean authorized PR+commit+merge to saas-plm-analysis (doc-only employer repo).
  - ShadeGraph: PUBLIC repo created + pushed → github.com/snds/shadegraph.
Next:
  - Phase 1 per DESIGN-PLAN §10 — begin graph MVP in ~/Projects/ShadeGraph
  - [WORK LAPTOP] execute ^pc-44 — MCS → saas-plm-analysis migration (see 12-MCS SESSION-STATE).
  - Remaining backfill (deferred, per-folder triage): 02-centricPLM + 11-lexical-react-native hold employer code checkouts; relocate/scrub before any tracking. Other personal folders (04,08,09,14,15) can be triaged + allowlisted for context. Update 08-knowledge/cross-domain/workspace-infrastructure.md tracking table when done.
--- END BLOCK ---


---
SessionID: claude-web-2026-09-03-model-routing
Agent: Claude Sonnet 4.6
Surface: claude.ai (web)
Machine: Voyager-2.local
Date: 2026-09-03
Branch: main
Commit: 23788ee
---

## Summary

Local LLM setup and workspace model routing infrastructure session.

## What happened

- Debugged Ollama setup on M3 Max (36GB): EOF on model pulls traced to invalid
  tag names from third-party guides (not a connectivity or disk issue); resolved
  by using `ollama run gemma4` without explicit tag suffix
- Mapped open-source model recommendations to specific work contexts (DS work,
  code, reasoning, comms, Legion creative) across the local Ollama roster
- Created `02-shared-references/model-routing.md` — new canonical shared reference
  covering Ollama, Claude, Cursor, and Codex surfaces; native-first model roster
  per surface; work context → model map; effort tiers 1–4; speed signals
- Added 13 trigger phrases to `trigger-routes.json` for model selection vocabulary
  (which model, pick a model, best model for, model routing, ollama model, local
  model, cursor model, codex model, grok or claude, effort tier, etc.)
- Regenerated `trigger-routes.md` via `build-trigger-routes.py`
- Confirmed dispatcher.py loads trigger-routes.json dynamically — no hook changes needed
- Confirmed Cursor brain.mdc already reads trigger-routes.md at session start — no rule changes needed
- All validators green (validate-links, validate-capabilities, validate-workspace)
- Committed and pushed to github.com/snds/workspace main (23788ee)

## Pending

- No new pending items from this session
- GitHub MCP not surfaced in claude.ai session despite being installed; used git
  via Desktop Commander instead — consider verifying GitHub MCP connector state

## Notes

Filesystem MCP (read/write at /Users/snds/Projects) + Desktop Commander both
available this session — used both successfully. Web surface confirmed write-capable
via Desktop Commander when workspace is on local disk.


### 2026-09-03 — Looney consolidation + dump-folder cleanup

SessionID: 2026-09-03-voyager-b7191a1
--- SESSION BLOCK ---
Date: 2026-09-03
Machine: Personal MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 01-mediaservices
Summary: Closed the Aug 26 Looney Tunes thread. Quality adjudication + consolidation put the show in one Sonarr folder (1,062 files). The Orville, Firefly, and 12 Monkeys dump twins were resolved the same way. 16 empty leftover folders were deleted. One incident: 184 intended Looney upgrades were destroyed after ffmpeg `.part` writes failed and a graveyard sweep ran anyway.
Artifacts:
  - Unraid `/mnt/user/appdata/media-sentinel/loudness/` — adjudication-report, consolidation journal/manifest, lost-upgrades.json, three-report, cleanup-journal, looney/orville profiles
  - MediaSentinel grouping/parse + tests (year-seasons, S00 specials, yearless-into-sole-year merge)
  - `07-projects/01-mediaservices/SESSION-STATE.md`
Decisions:
  - Winners go to the Sonarr-managed folder; dump/orphan folders delete only when empty of video
  - Temp ffmpeg outputs must set `-f`; destructive sweeps gate on zero errors
  - Review pair decisions before deleting losers (broken once on Orville S01, outcome still defensible)
Pending added:
  - Optional Sonarr re-grab of 184 lost Looney upgrades
  - Firefly E03/E11 Italian-only; E10 may be mislabeled (Objects in Space / War Stories)
Pending resolved:
  - User decision on Looney loudness path (dedupe-to-managed executed)
  - Duplicate dump folders for Looney, Orville, Firefly, 12 Monkeys
  - Empty leftover folder sweep
Project status changes:
  - 01-mediaservices: Aug 26 server work complete; next is `personal:SEA-34` (Desktop Pokémon → Unraid)
Next:
  - `personal:SEA-34` — copy Desktop Pokémon pack to Unraid; set TheTVDB (DVD); do not leave Horizons in 1997 Season 20
--- END BLOCK ---


### 2026-09-03 — Library CUT delete + Desktop Pokémon organize

SessionID: 2026-09-03-voyager-mslib1
--- SESSION BLOCK ---
Date: 2026-09-03
Machine: Personal MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 01-mediaservices
Summary: Closed a long MediaSentinel / Unraid library thread. Library-wide English-watchable duplicate ranking produced 2,327 CUT videos; Sean authorized live delete of those losers plus their sidecars only. Plex TV and Emby TV were scanned. Desktop ColdFusion Pokémon pack was reorganized in place to TVDB DVD seasons; it was not copied to Unraid.
Artifacts:
  - 07-projects/01-mediaservices/canvases/duplicate-scan-outcome.canvas.tsx — scan 20260816T214110-ab8d81
  - 07-projects/01-mediaservices/canvases/authoritative-delete-list.canvas.tsx — 2,327 CUT list
  - Unraid `/mnt/user/appdata/media-sentinel/exports/` — delete lists + result JSON
  - Desktop ColdFusion Pokémon pack — 1,299 videos renamed into show/season folders
  - 08-knowledge/engineering/pokemon-tvdb-dvd-vs-aired.md — DVD vs aired + production-number trap
Decisions:
  - Delete CUT extras only; keep KEEP / PRESERVE / singletons; companions of the losing video only
  - Unlink on disk (space back), not same-fs quarantine, after explicit authorization
  - Do not whisper-overwrite MST3K S6+ community `.en.srt`; copy sidecars onto tracked obfuscated files instead
  - ColdFusion `02x28`-style codes are production numbers; map Pokémon via folder context + TVDB DVD
  - Plex/Emby must use TheTVDB (DVD) for Pokémon (1997) {tvdb-76703}; default aired now maps S20 to Horizons
Evidence:
  - 2,327 videos + 5,369 sidecars unlinked; 0 listed videos remaining; 917.7 GiB @ Unraid `/mnt/user/data/media/tv` — verified
  - Plex TV section 1 refresh HTTP 200; Emby TV Recursive ValidationOnly HTTP 204 — verified
  - 1,299 Desktop Pokémon videos moved/renamed; leftover non-video only — verified
Pending added:
  - `personal:SEA-34` land organized Desktop Pokémon pack on Unraid with TVDB DVD order
Pending resolved:
  - Authoritative CUT list for run `20260816T214110-ab8d81`
  - User-authorized delete of that list + TV library scans
  - Desktop Pokémon pack season/folder organize
Project status changes:
  - 01-mediaservices: Aug 16–17 library reclaim done; Aug 26 Looney/Orville/Firefly/12 Monkeys outcome unchanged; Desktop Pokémon ready to copy
Next:
  - `personal:SEA-34` — copy Desktop Pokémon pack to Unraid and set TVDB DVD order
  - Optional leftovers stay in SESSION-STATE (Sonarr Looney upgrades, Firefly E03/E11/E10, Bazarr missing-sub keepers, MST3K S04E01 sidecar)
--- END BLOCK ---


### 2026-09-03 — LCARS pack catalog + live T3 compose

SessionID: 2026-09-03-voyager-t3ds1
--- SESSION BLOCK ---
Date: 2026-09-03
Machine: Personal MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 20-lcars-generative-interface
Summary: Built a pack catalog (primitive → variant → component → content group → layout) and recomposed the live T3 demo from composers. App landed on `main` as `e691dec` (not pushed). S-SYS47-01 Literal stays a separate switch.
Artifacts:
  - github.com/snds/LCARS `e691dec` — `src/catalog/system/` + `docs/COMPONENT-SYSTEM.md` + composed `live-t3`
  - vault `07-projects/20-lcars-generative-interface/docs/content-groups.md` — `support.controls` + variants note
Decisions:
  - Work in vectors / grammar, not per-pixel plate overlay
  - Pills are controls; spine is bars; aesthetic is barcode + hairline
  - 8px inside a family, 24px between content groups
  - T1/T4 stay recipes; T2 stays on the SYS47 literal path
  - Do not construct chrome from `public/northstars/S-SYS47-01/*.png`
Evidence:
  - App commit `e691dec` @ github.com/snds/LCARS main (local, not pushed) — verified
  - Scene emit `generate-display-svg.py --check` 122 live primitives — verified
  - vitest 65/65 @ LCARS — verified
  - Agent Todo `personal:SEA-33` @ linear.app/snds — verified
  - Ledger heartbeat `sean-cursor` @ personal:SEA-6 comment `1d0d5fc1` — blocked (approval pending)
Pending added:
  - `personal:SEA-33` review structured live T3 against the pack catalog
Pending resolved:
  - Live T3 was a flat primitive bag; now composed from the pack catalog
Project status changes:
  - 20-lcars-generative-interface: live generative path has a named catalog; Literal path unchanged
Next:
  - `personal:SEA-33` — review `?surface=live` against the pack catalog
  - Push app `e691dec` only if Sean asks
--- END BLOCK ---

### 2026-09-03 — Onori rails absorb + LCARS off-system lint

SessionID: 2026-09-03-voyager-onori1
--- SESSION BLOCK ---
Date: 2026-09-03
Machine: Personal MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 19-workspace-brain, 20-lcars-generative-interface
Summary: Assessed Sanity/Onori design-system-evals (not previously in vault). Absorbed transferable rails: isolation (`assistance off`), pack recipes, product-repo lint. Generalized LCARS capture into workspace `vqa capture`; retired `prove_sys47.py`. Added reusable `09-tools/eslint-off-system` and wired LCARS `npm run lint`.
Artifacts:
  - 08-knowledge/design/agent-output-rails.md — Onori method without cloning the tester
  - 03-skills/visual-prove-engine/scripts/capture.py + capture.mjs — project-agnostic URL→PNG+manifest
  - 09-tools/eslint-off-system/ — shared no-raw-hex + no-arbitrary-tailwind rules
  - github.com/snds/LCARS `a133bb4` — off-system ESLint + TOKENS-wired schematics + capture wrapper
  - workspace `8024215` — Onori absorb commit (ahead of origin until this session-end push)
Decisions:
  - Do not clone sanity-labs/design-system-agent-tester; workspace path is capture→prove→score
  - Isolation law: docs/catalog proves record `--assistance off`; assistance on is shipping not score
  - ESLint lives in product repos; vault owns reusable rules + doctrine only
  - Pack wrappers may pass URL/out; they must not reimplement the capture manifest
Pending added:
  - centric-ui / Davinci off-token Tailwind lint (employer PR path)
Pending resolved:
  - Sanity design-system-evals source assessment gap
  - LCARS had no ESLint / off-system gate
Project status changes:
  - 19-workspace-brain: agent-output rails + vqa capture + eslint-off-system landed
  - 20-lcars-generative-interface: capture via workspace vqa; `npm run lint` green (65 tests)
Next:
  - `personal:SEA-33` — review `?surface=live` against the pack catalog (from prior fragment)
  - Optional: centric-ui off-token Tailwind lint via employer PR path
  - Push LCARS `a133bb4` only if Sean asks (app already ahead)
--- END BLOCK ---


### 2026-09-03 — ATSMATRIX GitHub org review, skip

SessionID: 2026-09-03-voyager-c0aba2
--- SESSION BLOCK ---
Date: 2026-09-03
Machine: Personal MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 19-workspace-brain
Summary: Reviewed all 11 public repos under github.com/anyel1to (ATSMATRIX). Account is a two-week demo mill of GitHub Pages canvases. Sean agreed skip; nothing adopted.
Decisions:
  - Do not clone, skill, or knowledge-entry the ATSMATRIX set unless Sean later asks for a fake-agent-demo pattern note
  - AGENT RING architecture prose overlaps existing doctrine (state not transcripts, second reader, receipt before ship); our open-agent-engine / mission-fit / error-correction stack already owns it
  - Canvas HUDs with Math.random plus LangGraph/CrewAI name-drops are visuals, not harnesses
Next:
  - No Agent Todo from this review
  - Separate session: LCARS live-primitive visual review (not this thread)
--- END BLOCK ---



### 2026-09-02 — Open Engine enroll, visual-qa prove, branch prune

SessionID: 2026-09-02-voyager-oe9k2
--- SESSION BLOCK ---
Date: 2026-09-02
Machine: Personal MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 19-workspace-brain
Summary: Enrolled Open Engine personal lane on this Cursor (`linear-personal` → `hello@snds.design` / `linear.app/snds`). Loaded imaging+game then visual-qa packs; ran prove path (no Legion feature work). `vqa calibrate` 48/48 after fixing relative `--output` double-join (`7a40df5`). LCARS S-SYS47-01 v4 re-prove 16/16 measured, 4 named uncued residuals. Pruned merged leftover branches on personal `snds/*` clones.
Artifacts:
  - 05-artifacts/active/vqa-calibrate_v1.0_2026-09-02.md — planted-defect calibrate 48/48 (gitignored local)
  - 06-context/open-engine/personal.md — Stage 2 2026-09-02 + status operational
Decisions:
  - Domain pack is job-context constitution load, not a replay of git housekeeping
  - Visual-qa prove this session, not Legion Continuum
  - Relative `--output` on `vqa calibrate` must resolve; interact must not re-prefix existing paths
  - Prune only ancestry-merged (or squash leftover of a merged PR) personal branches; keep unique unmerged work
Evidence:
  - Open Engine personal lane @ Cursor `linear-personal` / linear.app/snds Stage 2 — verified
  - vqa calibrate 48/48 @ vqa/1.1 after relative-output fix — verified
  - LCARS S-SYS47-01 v4 `vqa prove` 16/16 measured, capture verified — verified
  - Patch `7a40df5` @ github.com/snds/workspace main — verified
  - Branch prune @ snds/workspace, davinci, legion, LCARS — verified
  - Ledger heartbeat `sean-cursor` @ personal:SEA-6 comment `1d0d5fc1` — verified
Pending resolved:
  - Open Engine personal lane not-registered on Voyager-2.local Cursor (doctor now `ok`)
Project status changes:
  - 19-workspace-brain: Open Engine personal lane operational on this machine; visual-qa pack exercised
Next:
  - Pick new work. Do not start Legion Continuum in a housekeeping thread.
  - Optional leftovers (not filed): Davinci `feat/three-way-contract` post-merge beacon commit; Davinci `chore/sync-design-system-*`; Legion `feat/scale-unification` (closed PR #149)
  - Engine: no new Agent Todo (existing ^pc-NN queue stands). First Cursor ledger comment is `sean-cursor` on personal:SEA-6.
--- END BLOCK ---


### 2026-09-02 — Legion Continuum commit, PR #17 merge, copilot integrity skip

SessionID: 2026-09-02-voyager-k8m2n
--- SESSION BLOCK ---
Date: 2026-09-02
Machine: Personal MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 13-legion (Legion repo), 19-workspace-brain
Summary: Committed remaining Legion Continuum WIP (unified accept harness, per-archetype lab store, rocky QA). Resolved workspace PR #17 conflicts (mode-first §8e + QA adversarial default as #7); GitHub merged it. Skipped vendored `copilot/` example wikilinks in integrity so vault notes stay gated.
Artifacts:
  - Legion `064e363` — feat(planet): unified accept harness, per-archetype lab store, rocky Continuum QA
  - Legion `4bee94c` — docs/canvases Continuum + fly-to-surface (prior in this thread)
  - Workspace PR #17 merged `9221e54` — §8e + QA #6 system-context + #7 adversarial
  - Workspace `b62058d` — validate-integrity skips `copilot/` only
Decisions:
  - Legion capture dumps (`refs/`, `.tmp-*`) stay local; gitignored
  - Integrity skip is `copilot/` only — not `.claude/skills/` wrappers, not `03-skills/` / `08-knowledge/`
  - PR #17 took current `project-context` / `session-log` from main (June pending list would have overwritten `^pc-NN`)
  - `compact-sessions.py` now strips leftover archive-pointer blockquotes so they do not stack
Evidence:
  - Legion Continuum WIP @ github.com/snds/legion `064e363` on main — verified
  - Workspace PR #17 @ github.com/snds/workspace `9221e54` — verified
  - Integrity skip @ github.com/snds/workspace `b62058d` on main — verified
Pending added: none
Pending resolved: none
Next:
  - Register Open Engine personal lane on Voyager-2.local (`python3 00-bootstrap/doctor/linear-lanes.py`)
  - Refresh Obsidian graph (orphans off)
  - Domain pack on real work, or `python3 09-tools/ds-source-watch.py --fetch`, or `vqa prove`
--- END BLOCK ---



### 2026-09-02 — Domain constitutions, graph crosslinking, Cursor canvas externalize

SessionID: 2026-09-02-voyager-g4x9k2
--- SESSION BLOCK ---
Date: 2026-09-02
Machine: Personal MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 19-workspace-brain, 20-lcars-generative-interface, 01-mediaservices (canvas copies only)
Summary: Generalized DS constitution rigor to other job contexts (`domain-constitution/1.0`, 10 YAML packs). Fixed Obsidian graph islands that were Dataview-without-edges plus colliding stems (not a missing ontology). Copied 8 Cursor canvases from `~/.cursor/projects/` into git-tracked `07-projects/…/canvases/` and wired `cursor-externalize.py` into session-end so this runs every Cursor close.
Artifacts:
  - 02-shared-references/domain-constitutions/ (spec, domains.yaml, 10 dc-*.yaml, index)
  - 08-knowledge/cross-domain/agentic-domain-constitutions.md
  - 09-tools/cursor-externalize.py
  - 07-projects/19-workspace-brain/canvases/ (domain-constitutions, ds-agentic-ontology, perception-critique-stack, skill-hub-rigor-audit)
  - 07-projects/20-lcars-generative-interface/canvases/lcars-replication-gap.canvas.tsx
  - 07-projects/01-mediaservices/canvases/ (looney-tunes-loudness, duplicate-scan-outcome, authoritative-delete-list)
Decisions:
  - Cursor live canvases stay in `~/.cursor/projects/` (IDE compile path); vault copies are the portable source of truth.
  - Legion canvases belong in the Legion repo, not snds/workspace. Copied to Legion/docs/canvases/ on disk; not committed there.
  - Do not star-link Copilot, .superpowers, or vendored command trees into the Obsidian graph.
Pending added: none
Pending resolved: none
Next:
  - Refresh Obsidian graph (orphans off). Remaining islands should be vendor/Copilot/artifact.
  - Optional: commit Legion `docs/canvases/` in the Legion repo.
  - Use a domain pack on real work, or `python3 09-tools/ds-source-watch.py --fetch`, or `vqa prove`.
  - Open Engine personal lane still not-registered on this machine (`python3 00-bootstrap/doctor/linear-lanes.py`).
--- END BLOCK ---


### 2026-09-02 — Ontology and knowledge graphs for agents

SessionID: 2026-09-02-voyager-ontkg
--- SESSION BLOCK ---
Date: 2026-09-02
Machine: Personal MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 19-workspace-brain (teaching; no project files changed)
Summary: Explained ontology (shared types and legal relations) vs knowledge graph (typed facts in that vocabulary), and how agents use classify → traverse → constrain → write-back instead of dumping similar text. Mapped the same split onto this vault: workspace-ontology + skill frontmatter as schema; registry load_chains, routing map, and epistemic `relations:` as the graphs; retrieval finds candidates, types decide what may act.
Decisions:
  - Career-ops trigger on the letter `i` treated as a misfire; did not load job-search skills
Next:
  - Sean picks a follow-up if wanted: walk one vault decision through the graph; contrast ontology+graph vs RAG/skills/memory; or sketch a domain graph (PLM / LCARS / tokens) on top of the workspace ontology
--- END BLOCK ---

### 2026-09-02 — Prove-engine merge close + DSDS persist

SessionID: 2026-09-02-voyager-e4f1a
--- SESSION BLOCK ---
Date: 2026-09-02
Machine: Personal MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.6
Project(s): 19-workspace-brain, 20-lcars-generative-interface
Summary: Closed the prove-engine thread (vqa/1.1 altitudes A–G, play-prove, /optimize, LCARS uncued residuals) already merged to main as 0f4228a. Persisted the 2026-09-01 project-independent DSDS constitution + ds-source-watch landing that was still sitting staged. Folded the 2026-08-26 Looney Tunes fragment into session-log.
Artifacts:
  - 03-skills/visual-prove-engine/ vqa/1.1 + 03-skills/play-prove/ (on main via 54a2efe / 0f4228a)
  - 02-shared-references/dsds/dsds-constitution.md + workspace-ds-constitution.dsds.yaml
  - 02-shared-references/idempotent-design-decisions.md + 03-skills/ds-source-watch/ + 09-tools/ds-source-watch.py
Decisions:
  - Personal-solo merge to main, not a PR; SWF dumps stay untracked
  - DS constitution is project-independent; projects extend it, they do not fork it
Evidence:
  - prove-engine merge @ github.com/snds/workspace main 0f4228a — verified
Pending resolved:
  - Prove-engine course corrections 1–12 + /optimize landed on origin/main
Next:
  - Run `python3 09-tools/ds-source-watch.py --fetch` when the first snapshot should be judged
  - LCARS: add measured cues for the four named uncued residuals, then build to them
--- END BLOCK ---



### 2026-08-26 — Looney Tunes loudness analysis + full subtitle coverage

SessionID: 2026-08-26-voyager-b7191a1
--- SESSION BLOCK ---
Date: 2026-08-26
Machine: Personal MacBook Pro
Surface: Cursor
Agent: Claude Fable 5
Project(s): 01-mediaservices
Summary: Measured EBU R128 loudness for all 2,919 Looney Tunes files plus watched reference titles; derived a -21.9 LUFS reference target and a -6.6 dB best nominal gain for the set Plex actually plays. Found the real problem is spread, not level: Plex prefers the unmanaged dump folder for 1,035 of 1,064 episodes (15.1 dB p10-p90 spread) while the Sonarr-managed twins are already leveled (1.7 dB spread, nominal -7.4 dB). Separately closed the subtitle gap on played copies: 781 sidecars placed (721 copied from managed twins, 46 extracted from embedded tracks, 14 subgen/whisper), final audit 1,064/1,064 covered, 0 uncovered.
Artifacts:
  - Server /mnt/user/appdata/media-sentinel/loudness/ — results.jsonl (2,919 measurements), summary.json, gains.csv (per-file clip-safe gains), plex-preferred.json (episode → played file map), subtitle-sync-journal.txt (781-line delete-list of every sidecar placed)
  - Canvas looney-tunes-loudness.canvas.tsx (Cursor, MediaSentinel project) — full analysis
  - MediaSentinel repo scratch/loudness-scan.py + scratch/loudness-analyze.py (gitignored scratch)
Decisions:
  - Loudness fix recommendation: point Plex at the managed copies (MediaSentinel dedupe path) then apply one nominal gain of -7.4 dB, instead of per-file gain edits on 1,871 dump files
  - Subtitle quality order enforced: human sidecar > extracted embedded > whisper; nothing overwritten, every placement journaled for reversal
  - subgen used only for the 14 episodes with no human-made source anywhere
Pending added:
  - User decision: adopt dedupe-to-managed recommendation vs per-file gains from gains.csv
  - If dedupe chosen: run MediaSentinel duplicate adjudication on the two Looney Tunes folders
Pending resolved:
  - (none from prior baton)
Next:
  - Await user's pick on the loudness remediation path; gains.csv is ready either way
Git: MediaSentinel repo untouched (scratch/ + docs/ only, uncommitted); workspace this commit
--- END BLOCK ---

### 2026-08-11 — Proto ↔ cui DS inventory refresh (bridge-then-consume)

SessionID: 2026-08-11-work-ds-inventory
--- SESSION BLOCK ---
Date: 2026-08-11
Machine: Work MacBook Pro
Surface: Cursor
Project(s): saas-plm-prototype, centric-ui (employer); workspace pointers
Summary: Re-ran proto↔centric-ui DS inventories against proto `42f8ba1` + cui #284 `98e5ca66`. Rewrote directionality to lift → package → consume `@centric/*`. Updated migration SSOT, gap map, sync manifest, DESIGN-SYSTEM bridge contract; workspace pc-01/pc-05 + Layer C status.
Evidence:
  - Employer: `MIGRATION-TO-CENTRIC-UI.md`, `MIGRATION-PER-UNIT-DETAIL.md`, `plm-centric-ui-gap-map.html`, `CENTRIC-UI-SYNC.md`, `DESIGN-SYSTEM.md` (docs only; uncommitted)
  - Workspace: `project-context.md` / `project-context-detail.md` pc-01/pc-05; visual-parity Layer C; density-adoption + interaction-state-semantics status
Next:
  - Merge https://github.com/cpes-software/centric-ui/pull/284
  - Track L lifts (chip-multi-select, proto-only ui/, caution #87, C8/C13/C16)
  - Track P `@centric/ui` extract; Track C proto consume
--- END SESSION BLOCK ---

### 2026-08-11 — cui ViewToolbar bg-card consistency

SessionID: 2026-08-11-work-a7c2e1
--- SESSION BLOCK ---
Date: 2026-08-11
Machine: Work MacBook Pro
Surface: Cursor
Project(s): centric-ui (employer)
Summary: Materials ViewToolbar used bg-background (darker) via single-toolbar flag; switched all collection toolbars to bg-card to match Material Colours / Samples. Pushed follow-up commit to PR #284.
Evidence:
  - PR updated @ https://github.com/cpes-software/centric-ui/pull/284 — verified
Next:
  - Review/merge https://github.com/cpes-software/centric-ui/pull/284
--- END BLOCK ---


### 2026-08-11 — cui data-table landing parity + sticky actions

SessionID: 2026-08-11-work-40891f
--- SESSION BLOCK ---
Date: 2026-08-11
Machine: Work MacBook Pro
Surface: Cursor
Project(s): centric-ui (employer)
Summary: Finished Materials landing table parity work in `@centric/data-table`: decoupled sticky row actions into spacer + float host (fixes stacked hover wash), restored package header border/pad, wired landing density to global Compact/Normal/Spacious, stripped fighting landing CSS. Opened PR.
Evidence:
  - PR opened @ https://github.com/cpes-software/centric-ui/pull/284 — verified
Decisions:
  - Sticky actions: in-flow spacer (wash + width) + zero-width sticky float host (pill only)
  - Landing tables follow global app density; non-landing BO tables keep view-config density
  - Header separator/height owned by package, not Materials recipe; radii deferred post density-merge
Next:
  - Review/merge https://github.com/cpes-software/centric-ui/pull/284
  - After merge: revisit table shell radii if still off vs demo
--- END BLOCK ---



### 2026-08-11 — Local centric-service stack for UI API auth

SessionID: 2026-08-11-work-localstack
--- SESSION BLOCK ---
Date: 2026-08-11
Agent: Cursor Grok 4.5
Surface: Cursor
Machine: Work MacBook Pro (CS-K746DRWXY1)
Project(s): centric-ui (employer), centric-service
Artifacts:
  - ~/Projects/cpes-software/centric-service — cloned
  - ~/Projects/cpes-software/platform-golden-verticals — cloned (sibling for volume-mode flavours)
  - centric-ui `.env.local` / `.env.compose.local` — local compose creds (`DUMMY-123`, provisioner `cpes-record-service`)
  - centric-ui `vite.config.ts` — `server.host: true` (IPv4+IPv6; fixes ERR_CONNECTION_REFUSED -102)
  - Colima Docker runtime (20GB / 6 CPU) — Docker Desktop cask install blocked on sudo
Decisions:
  - Local stack path (Leanne): compose + `npm run dev`, not Cursor-hosted server.
  - Local Keycloak user `test`/`test` (realm VMS, org test-org) is fine for FE work.
  - Flavour provisioner unauthorized was wrong API identity (`cpes-admin-portal`+cloud key); use `cpes-record-service`+`DUMMY-123` locally.
Pending added:
  - Colima memory pressure: Keycloak OOM (exit 137) → nginx 502; may need to stop LocalStack/OpenSearch-dashboards when idle.
  - Golden provisioner poller can hang after JWT expiry (`status=unknown`); volume-mode sibling checkout is the reliable local source.
  - `gh auth` token invalid on this machine; GHCR pull still needs PAT/`gh auth login` if not building `centric-service:local`.
Pending resolved:
  - Unauthorized API / no local backend — stack up; login + provisioner identity fixed for local compose.
Next:
  - Keep UI via terminal: `cd ~/Projects/cpes-software/centric-ui && npm run dev` (agents' nohup sessions die).
  - If Keycloak 502 again: `docker start keycloak` (or compose up keycloak) after OOM.
  - Optional: trim compose services / bump Colima RAM further to stop Keycloak OOMs.
--- END BLOCK ---



### 2026-08-10 — Harness-map cycle closed + CI triage

SessionID: 2026-08-10-work-hmclose
--- SESSION BLOCK ---
Date: 2026-08-10
Machine: Work MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.5
Project(s): 19-workspace-brain
Summary: Closed the harness-map cycle — applied #1–#3+#6, accepted #4/#5/#7/#8 standing; triaged email CI failures (INDEX/MEMORY orphans, fixed by #1); main green and pushed through `6b92c1a`.
Artifacts:
  - 07-projects/19-workspace-brain/reports/harness-map_v1.0_2026-08-07.md — map + stamp + applied/accepted dispositions
  - 07-projects/19-workspace-brain/reports/harness-map.stamp — first real stamp (2026-08-07)
  - 06-context/project-context-detail.md — graduated pending substance
  - 06-context/project-registry.md — Active Projects narratives (load later)
  - 09-tools/check-unattended-runner-gate.py — unattended runner hard gate
Decisions:
  - Apply harness-map #1–#3+#6; leave #4 Keep, #5/#8 Probation, #7 Load later/Keep as standing (Sean ack).
  - Retest #5 on next plugin publish; revisit #8 ~2026-09-07.
Evidence:
  - workspace CI all green after apply @ github.com/snds/workspace actions on e2d28eb — verified
  - prior workspace-integrity failures (runs 31190694022, 31191199865) = INDEX/MEMORY orphans — verified fixed by #1
Pending added: (none)
Pending resolved:
  - Harness-map first-run + stamp (was next action on baton)
Project status changes:
  - 19-workspace-brain: harness-map cycle closed; baton points at optional mission-fit + probation retests
Next:
  - Optional: mission-fit on one unreliable “done”
  - Retest harness-map #5 on next build-local-skill-plugin publish
  - Revisit harness-map #8 (~2026-09-07)
  - Still open from prior baton: ^pc-07 / ^pc-11 homes; lane ambiguity ^pc-30 / ^pc-41
--- END BLOCK ---


### 2026-08-05 — Layer-1 vault retrieve + dispatcher fallback

SessionID: 2026-08-05-voyager-5d6242
--- SESSION BLOCK ---
Date: 2026-08-05
Machine: Personal MacBook Pro
Surface: Cursor
Agent: Cursor Grok 4.5
Project(s): 19-workspace-brain
Summary: Shipped Layer-1 lexical vault retrieval (`09-tools/vault-retrieve.py`, stdlib FTS5) and wired it as a capped Claude dispatcher fallback when Layer 0 under-fires; Cursor gets CLI-on-demand only.
Artifacts:
  - 09-tools/vault-retrieve.py — FTS index/rebuild/query + graph expand; machine-local `.claude/state/vault-retrieve/`
  - .claude/hooks/dispatcher.py — SessionStart index refresh; UserPromptSubmit lexical tier (min 2 Layer-0 targets, cap 2, `--cached`)
Decisions:
  - Triggers stay primary; lexical is gap-fill only (not a peer flood on every prompt)
  - Index personal vault layers only — no `07-projects/` / employer surfaces
  - Cursor has no prompt-hook equivalent → document CLI; do not fake a dispatcher tier there
Pending added:
  - Optional: golden-set eval of trigger misses vs lexical baseline
  - Optional: dense/embedding path as capability-registry entry with degrade→lexical
Pending resolved:
  - (none from prior baton; this session was additive tooling)
Next:
  - Prove lexical fallback in a live Claude Code session (SessionStart rebuild + under-fire inject)
  - Optionally design dense Layer 2 only after golden-set shows lexical gaps worth the capability
  - Prior baton still open: review personal:SEA-11; decide personal:SEA-32
Git: 55b9f2a (feature) + this session commit
--- END BLOCK ---


### 2026-08-03 — Domain rigor stack hardening

SessionID: 2026-08-03-voyager-r7k2
--- SESSION BLOCK ---
Date: 2026-08-03
Machine: Personal MacBook Pro
Surface: Cursor
Project(s): Workspace (skill hubs / domain rigor)
Summary: Encoded five-layer domain rigor stack (#13) and shipped L1–L5 hardening across hubs/spokes outside the parallel photoreal session; measurement toolkits + reciprocity/capability follow-ups landed.
Artifacts:
  - 01-frameworks/13-domain-rigor-stack.md — reusable L1–L5 contribution mechanism
  - 01-frameworks/14-engineering-operating-model.md — eng L1 gates
  - 01-frameworks/15-analysis-operating-model.md — analysis L1 gates
  - 01-frameworks/16-security-operating-model.md — security L1 gates
  - 03-skills/a11y-audit-toolkit + fe-perf-harness — break measurement monoculture
  - Command hubs: eng, arch-guild, process-plugins, design-system-ops; career hub = job-search-strategist
Decisions:
  - Domain rigor is a five-layer stack (ops model → command hub → measurement → load chain → multi-voice + doctrine precedence), not UI/UX-only.
  - Plugin skills defer to AGENTS.md / frameworks; frontmatter `defers_to` + `rigor_role` are first-class.
  - Contested photoreal/3D/game surface (Framework #12, img-photoreal*, legion-*, 08-knowledge/research|game-dev) owned by parallel session — do not collide.
  - Career: hub = job-search-strategist; spokes wrap ~/.agents/skills mirrors.
Pending resolved:
  - Specialist/rigor gap evaluation across Workspace hubs (execute comprehensively, including former leave-alones).
  - Measurement monoculture: a11y toolkit, FE perf harness, /qa lenses motion|dataviz|type|security.
Next:
  - Spot-check career routing docs vs hub = job-search-strategist if a session touches job search.
  - Use Framework #13 as the gate when adding or hardening any new domain skill cluster.
--- END BLOCK ---


### 2026-08-03 — Realtime photoreal rigor stack (#12)

SessionID: 2026-08-03-voyager-b505c2
--- SESSION BLOCK ---
Date: 2026-08-03
Machine: Personal MacBook Pro
Surface: Cursor
Project(s): Workspace (skills/frameworks); Legion (consumer contracts only)
Artifacts:
  - 01-frameworks/12-realtime-photoreal-operational-framework.md — triple done-gate + movie-level northstar ops
  - 03-skills/realtime-visual-craft/ — Impeccable-shaped command hub + RENDER/BUDGET/NORTHSTAR templates
  - 03-skills/render-qa-toolkit/ — frame/motion/still measurement suite (Legion ?perfcapture config)
  - 03-skills/interactive-capture-eval/, visual-qa-photoreal-rendering/, rendering-guild/ — motion capture + photoreal QA + guild
  - 03-skills/{dynamic-gi,shadow-quality,virtual-texturing,bake-orchestration,gpu-capture,adapter-*}/ — AAA spokes + engine adapters
  - Legion RENDER.md / BUDGET.md / NORTHSTAR.md + docs/render-acceptance-harness.md — project consumer contracts
Decisions:
  - Multi-engine principles with thin Unreal/Unity adapters (1B); full rigor stack in one program (2B)
  - Legion is test platform only — skills stay in Workspace
  - Evaluation requires still grid + flythrough frame-by-frame + measured ms; low-res/still-only verdicts banned
  - Movie-level fidelity gated by named NORTHSTAR stills/videos/game examples
Pending resolved:
  - Workspace photoreal connective tissue (framework #12 + command hub + measurement + guild + adapters)
  - Legion contracts landed on main (dcd9abb)
Next:
  - Run a live Legion acceptance pass on official poses + flythroughs in native Chrome (not IDE-browser alone)
  - Sign concrete northstar file paths into Legion NORTHSTAR.md as captures are approved
  - Optional: register Open Agent Engine personal lane when MCP is available (skipped this session — not-registered)
--- END BLOCK ---
---

### 2026-08-04 — Token Spec page (Figma ↔ code)

SessionID: 2026-08-04-token-spec-page
--- SESSION BLOCK ---
Date: 2026-08-04
Agent: Composer
Surface: Cursor
Machine: Work MacBook Pro
Project(s): Centric SaaS PLM — Figma DS (`o6o1ZuGHxDow2vHLuYXT6X`); centric-ui tokens read-only
Summary: Built a **Token Spec** page in the DS file from live Figma variables, paired each
  semantic token with its centric-ui `--sem-*` (when mapped), flagged raw/alias deviations,
  and tagged representable-but-missing tokens on both sides.
Artifacts:
  - Figma page `Token Spec` (id `405:1679`, index 2 after Cover separator)
  - `08-knowledge/design/token-spec-page.md`
  - `08-knowledge/design/token-spec-figma-vs-code.json`
Decisions / findings:
  - 74 semantic colors: 40 MATCH · 6 DEVIATE · 28 FIGMA-ONLY
  - Deviations concentrated on selected/sidebar chrome: Figma uses `interaction/*` opacity
    overlays + `action/primary` foregrounds; code still uses solid `blue-5` / `blue-11` and
    zinc sidebar accent.
  - Density + `interaction/*` + `status/caution*` are Figma-ahead (no code counterparts).
  - Missing in Figma (representable): `--header-h`, `--shadow-cds-drop-{1,2,3}`.
  - (Superseded 2026-08-05) Radii now density-modeled with `xxs`.
Next:
  - Optionally sync code selected/sidebar to Figma interaction model, or document intentional lag.
  - Add effect variables for CDS drop shadows if Figma should own them.
--- END SESSION BLOCK ---

### 2026-08-05 — Added prototype library comparison
Summary: Rebuilt Token Spec as three-way (Figma ↔ centric-ui ↔ saas-plm-prototype).
  Density + radii call out Normal-axis offset (Figma Normal = Proto Compact).
  Proto-only density tokens tagged MISSING IN FIGMA.

### 2026-08-05 — Align Figma density/radii to prototype
Summary: Figma Density + Radii updated to prototype values; missing density
  tokens added; proto gained padding-x/sm twin, radius-none,
  radius-full. Token Spec rebuilt (18 density MATCH). Later: Radii
  density-modeled + `radius/xxs`; centric-ui density port.


### 2026-07-31 — Figma DS library: semantic density modes + collection cleanup

SessionID: 2026-07-31-work-figma-density
--- SESSION BLOCK ---
Date: 2026-07-31
Agent: Opus 4.8
Surface: Cursor
Machine: Work MacBook Pro (main, CS-K746DRWXY1)
Project(s): Centric SaaS PLM — Figma Design System library (file `o6o1ZuGHxDow2vHLuYXT6X`)
Summary: Refactored the near-publish Figma variable library in four moves. (1) Built a
  `Foundations / Semantics / Density` collection — modes Normal(default)/Compact/Spacious,
  23 tokens (control-height, padding-x/y, gap, control-radius, container/*) each aliasing the
  existing Spacing/Radii scale so **Normal == the current design pixel-for-pixel**. (2) Applied
  density across every page by rebinding structural props to density tokens (heights + radii via
  the Button/Select Size collections and blanket 8/12px radius; vertical padding + gaps + container
  insets 16/24 across Components, Base UI Additions, Features, Layout) — ~1,500 rebinds, all on
  non-instance nodes so instances inherit cleanly. An initial explicit-Normal stamp was later
  **reverted**: Density and Colors now remain Auto on components/subcomponents and inherit from
  app/chrome or audit shells; collection defaults remain Normal/Light. (3) Deleted the redundant
  `Typography Roles` collection — it was a pure 1:1 alias layer; rebound all 21 text styles' 126
  fields straight to `Foundations / Semantics / Typography`, no stray refs. (4) Normalized all 14
  component collection names to spaced `Component / Axis` (` — ` → ` / `, `Sizes` → `Size`).
  Verified: 0 em-dash collections, Roles gone, density resolves at all 3 modes, side-by-side
  screenshot of Button/Badge/Select/Input/Checkbox/Card confirms Compact/Normal/Spacious cascade.
Artifacts:
  - Figma file `o6o1ZuGHxDow2vHLuYXT6X` (Centric SaaS PLM - Design System) — variables/styles mutated in place
  - Knowledge updated: `08-knowledge/design/centric-plm-design-system.md` (density-via-modes + collapse patterns)
Decisions:
  - Density lives in the **semantic layer** as a mode-set collection, not per-component — components
    consume density tokens; the two axes (component Size × Density mode) compose independently.
  - Normal is the pinned default and is value-identical to the pre-refactor library (zero visual drift).
  - Horizontal *control* padding (8/10/12) stays fixed; only *container* insets (16/24) breathe on X.
  - An alias-only intermediate collection (Roles) is waste — bind styles/consumers to semantics directly.
  - Density/Colors are context axes: component roots and nested instances stay Auto; only app/chrome,
    page, feature, or audit shells set explicit modes. Collection defaults are Normal/Light.
Pending resolved:
  - Slash-group semantic scale names (Typography 29 + Spacing 36 + Radii 10 + Border Widths 6)
  - Semantic color category folders (`surface/` `action/` `status/` `chrome/` `sidebar/`) — 54 tokens
  - Cataloged + deleted 42 `cds/*` bridge tokens (zero Figma consumers); map at
    `08-knowledge/design/cds-to-radix-color-map.md` for centric-ui migration
  - `Calendar Day / Position` → `Calendar / Radii` with `Day/{corner}` vars + Title-Case modes;
    rebound `_Calendar/Day` corners (was dead wiring onto density-only radii)
  - Instance-vs-context method documented (`figma-component-token-axes`); density `control-font-size/*`;
    Button/Avatar Size `fontSize` wired through Size×Density; `Sidebar / Surface` pilot binds
    chrome fill/stroke + Menu Button focus ring (primary retained as capacity)
Pending added:
  - (Optional) Make Switch/Avatar/Badge Size collections density-aware for non-type dims (height already on Button).
  - centric-ui: retire CDS color usages using [[cds-to-radix-color-map]] → intent tokens (employer work).
  - Apply instance-vs-context recipe to remaining shells (Card/Popover → surface/* foregrounds).
  - Build Audit / Density Figma pages seeded from saas-plm-prototype (plan Part C).
Pending resolved:
  - Decisions: Figma Density Normal stays **32**; `line-height/relaxed` → **28**; baseline wrappers deferred
  - Full density type ladder (`type-size|leading|paragraph/*`); all 21 styles rebound; Button/Avatar Size×Density type wired
  - Cleared 2,387 direct explicit Density pins (plus inherited nested pins that disappeared with their
    masters) across Icons, Components, Additions, Features, and Layout; verified zero Density/Color
    context overrides remain. Auto inheritance test: Button resolved 28/12 Compact, 32/14 Normal,
    36/16 Spacious and inherited Dark/Light from its parent shell.
Pending resolved:
  - Vertical-rhythm audit + repair. Seed: `Example density` section `313:2782` (three Sidebar shells with
    explicit Compact/Normal/Spacious). Confirmed failure mode: horizontal AL + counter-axis CENTER +
    pad-Y bound to `space/0` + FIXED height with **no** Density-backed height → row frozen across modes.
    Centering alone carries no vertical rhythm. Audit + fixes: `08-knowledge/design/density-vertical-rhythm-audit.md`.
  - Repair recipe (repeatable): **HUG vertical + `padding-y/*` + `minHeight` → `control-height/*`**.
    Plain HUG+padding drifts off the control ladder at Spacious because the type ladder grows
    line-height 16/20/24 while `control-height/*` grows 28/32/36 (Menu Button hit 40 vs Select 36).
  - Fixed 9 masters (Compact/Normal/Spacious verified by temp three-mode test board, then deleted):
    `_Sidebar/Menu Button` 28/32/36 · Layout `Header` 40/48/56 · `_Table/Cell` + `_Table/Head` 32/40/48 ·
    `_Tabs/Trigger` 24/28/36 · `_Pagination/Item` 32/36/40 · `_Calendar/Day` 28/32/36 ·
    `_Dialog/Close` + `_Sheet/Close` 24/28/32. Button/Select already correct (28/32/36) — left as reference.
  - Only Normal-value drift: `_Tabs/Trigger` 26 → 28 (26 was off-ladder; 28 = `control-height/sm`).
Pending resolved:
  - Density `icon-size/*` ladder (xs/sm/md/lg → 12/16/20/24 Normal). Wired 4,244 icon masters'
    fontSize → `icon-size/md`; Button Size.iconSize → ladder; Menu Item → sm. Glyph **and box** now
    measure 16/20/24 (md) and 12/16/20 (sm) across Compact/Normal/Spacious.
  - Root blocker was **not** a Figma component-set limitation (earlier read was wrong): icon masters
    carried `min/maxWidth` + `min/maxHeight` pinned to 20, freezing the frame. Recipe per Sean:
    clear bound width/height, clear all four min/max, glyph TEXT → HUG/HUG, frame → HUG/HUG, and let
    `fontSize` → `icon-size/*` drive. Never re-bind frame width/height. Same unpin applied to 64
    consumer icon instances.
  - Gotcha: `Material Symbols Outlined` is missing in this agent environment (`hasMissingFont`), so
    plugin-side `node.width` reports stale 20×20. Verify icon sizing via server-rendered screenshot.
  - Button Size sm icon Normal 14→16; default binding corrected 16→20 to match prior render.
Icon consumer audit (434 instances across Components / Additions / Features / Layout):
  - Density-aware: 180 `icon-size/md` + 63 Button `iconSize` + 20 sm + 2 xs. **20×20 confirmed default**
    (all 4,244 masters bind `fontSize` → `icon-size/md`).
  - **171 density-blind literals** (14/16/18) from manual instance resizes. Figma stores a manual icon
    resize as a **0.8 scale override**, not a fontSize override — so it now *multiplies* the token:
    Sean's `more_vert` reads 12.8 / 16 / 19.2 (C/N/S) instead of 16 / 20 / 24.
  - **Hard blocker (corrected):** first read blamed the missing font — wrong. Control test: same
    `setBoundVariable('fontSize', …)` was dropped on `_Select/Item`'s **Inter** label (font loads fine,
    0 instances above). So **instance children reject fontSize variable binds, period**; paint writes
    on the same nodes succeed. Reinstalling Material Symbols does not unblock it — the bind must live
    on the main component. 145 of 156 rebinds were dropped this way, silently, no throw.
  - Font status: `Material Symbols Outlined` still not enumerated by Figma after Sean's Font Book
    reinstall (Rounded + Sharp are). Figma caches fonts at launch → needs an app restart. Only affects
    *measurement* trust, not the write path.
  - **Working fix path** (verified on `26:2177`): capture glyph fill + bound colour var →
    `instance.resetOverrides()` (clears the scale override) → re-apply via `setBoundVariableForPaint`.
    Step 2 silently reverts colour (`surface/muted/foreground` → `surface/foreground`); repaired.
    Blocks a blind sweep: reset returns every icon to the master's 20, which is wrong for the
    deliberately-small ones — those need a **Size variant on the icon component**.
  - Slot content is structurally locked: `insertChild` → negative index, `remove()` → "not allowed",
    `resetOverrides()` does not clear the inherited scale. Reach via **raw id** (`17:692`), not `I…;…`.
    Attempted Button swap for `UserIdentity` more_vert; it carried the 0.8 scale (72.8×25.6) — reverted clean.
  - Bare-icon vs icon-button classification recorded in the audit doc (~40 should become icon buttons;
    selects/tree chevrons/status glyphs/menu leading icons correctly stay bare).
Pending added:
  - **Needs Sean:** confirm Layout shell icon restore map (Business Objects→`business`, Team→`group`,
    Schema Registry→`schema`, …) — originals were not recoverable after the wipe.
  - Promote `UserIdentity` → `_Sidebar/User` (5 inline slot copies still).
  - Convert remaining interactive bare icons to Button + `Layout=icon-only` (Toast close, table row
    actions, widget overflow, etc.) — UserIdentity more_vert ×5 already done.
  - P2 sweep: Card / Dialog / Sheet / Empty State / Dropdown / Command / Menubar content slots still bind
    pad-Y to `space/*` instead of `padding-y/*` or `container/*` — inset is non-zero but density-blind.
  - Republish library after this structural round (adds to `^pc-18`).
Resolved this turn (fork):
  - **Regression:** blind `resetOverrides` wiped nested icon swaps → Layout Menu Buttons → `home`.
    Root cause confirmed: nested swaps without INSTANCE_SWAP are override-only.
  - Restored 40 Layout Menu Buttons via new `Icon` INSTANCE_SWAP (map above — Sean confirm).
  - Added INSTANCE_SWAP (+ exposed) on Menu Button, Button leading/trailing, Input, Select, Dialog/Sheet
    Close, Collapsible Trigger, Menu Item, Toast, Alert, Accordion Item, NavMenu Trigger.
  - `Icon / Size` live (default/xs/sm/lg/control); masters on `size`; Button icons → `control`.
  - `Button / Layout` (default / icon-only) + `iconOnlyPaddingX`; Button pad-X rebound to Layout.
  - UserIdentity more_vert → icon-only Button `More actions` (ghost/sm/icon-only/more_vert) ×5.
Icon Button + Menu Button round (Sean's direction):
  - Built **`Icon Button`** (`350:2877`) that *nests a real Button instance* rather than reimplementing it.
    1:1 by construction: inner Button FIXED width bound to `Button / Size`.`height` — the same token as
    height. `Button / Layout = icon-only` for padding; Variant/Size modes **cleared** so consumers drive
    them; `isExposedInstance = true` bubbles up `Leading icon instance` + `State` (icon exposed 2 levels).
    Verified square xs/sm/default/lg × Compact/Normal/Spacious (20 → 40).
  - UserIdentity ×5 swapped onto Icon Button (ghost/sm) — 24/28/32, the 0.8 scale drift finally gone.
  - **Menu Button colour bug (Sean spotted):** nav icon glyphs had drifted to `sidebar/foreground`
    (static) or a bare `foreground`, while labels used state-aware `Sidebar / Menu Button`.`foreground`
    → Selected went blue on text but stayed dark on the icon. Rebound 45 glyphs.
    Rule: a nested icon binds the *same* state variable as its sibling label.
  - **Icon semantics follow the label:** Dashboard → `dashboard` (`home` is only the master placeholder).
    10 swaps corrected. Cleared 4 stale `characters:"Search"` overrides on Documents rows — safe now that
    identity lives in the INSTANCE_SWAP prop rather than an override.
  - **Render caveat:** file data verified correct (masters *and* instances read `description` /
    `more_vert`, right codepoints, right mains) but server screenshots still show the old search / add
    glyphs. Missing `Material Symbols Outlined` means the app can't re-lay-out that text, so the
    rasterisation is stale. Swaps to *untouched* masters do render (dashboard appeared immediately).
    Figma still doesn't enumerate the font after the Font Book reinstall → **needs a Figma restart**.
Render lag resolved (Sean, after restart): Figma's renderer sometimes won't repaint a component
  until a user clicks *inside* it. He verified this — file data was correct all along, as the
  inspection said. One Compact menu item needed an instance reset + redo of overrides; rest updated.
  Standing lesson: when file data and a server screenshot disagree, trust the data and ask for a
  click/restart before re-editing. Do NOT "fix" a phantom.
Button ghost status + inverse (Sean's ask):
  - 6 new `Button / Variant` modes → 17 total: `ghost-{info,success,warning,caution,danger}` +
    `ghost-inverse`. Background + border transparent; only text/icon carry the status colour.
    `ghost-inverse` uses `action/primary/foreground` so a ghost on a filled surface reads light.
  - **Contrast catch:** first pass aliased the solid `status/*` hues (matching the existing
    `destructive` mode). Measured against `surface/background` — *all five* fail AA in Light, and
    `status/caution` (#ffe629) is 1.26:1, i.e. invisible. Rebound foregrounds to
    `status/*/soft/foreground` (4.51–5.21 Light, 8.95–14.14 Dark). Rings keep the solid hue —
    non-text UI component, 3:1 bar, saturated reads better. Verified by screenshot.
  - Existing `destructive` mode still carries the solid fg at 3.91 — flagged, untouched.
  - ~~Gap found: Hover pixel-identical to Default on every variant~~ **WRONG — my error.** The probe
    read only `fills` + a `/overlay|hover/i` name regex; the real node is `[state-layer]`, so it was
    missed. Hover always worked (foreground-tinted layer @0.12/0.24/0.32 node opacity).
    Lesson: a name-regex probe is not an inspection — enumerate children, read every paint.
Interaction semantics generalised (Sean's direction — overlays, not per-variant bg tokens):
  - 18 `interaction/*` tokens in Foundations/Semantics/Colors aliasing Radix **A4=hover / A5=pressed**
    per hue + Black/White overlay for solid/inverse. Hues: primary→Blue, info→Cyan, success→Green,
    warning→Orange, caution→Yellow, danger→Red, neutral→Zinc.
  - `Button / Variant` +`overlay/hover`/`overlay/pressed`, resolved per mode to the right family
    (solid | neutral | hue-keyed | inverse). Existing `[state-layer]` rebound to them at opacity 1,
    so alpha now lives in the token, not the node. Icon Button inherits (nests a real Button).
  - Alpha-in-token vs alpha-as-paint-opacity: authoring rule 17c only kills *paint* opacity on bound
    fills. Radix A-steps carry alpha in the colour value → they render. Proved it: bound fill,
    literal composite, and literal rgba all rasterised identically to `#e8e8ec`.
  - Verified pixel-exact by sampling the server PNG at node bounds (ghost 232,232,236 · default
    8,106,201 · ghost-info 202,241,246 · ghost-inverse 34,132,227) — all within 1/255 of prediction.
  - Unified 3 competing mechanisms → one: state-layer nodes (Button, Tabs), mode-driven `background`
    vars (Select Item, Table Row, Sidebar Menu Button), and direct opaque fills (Calendar Day,
    Pagination Item, Menubar/NavMenu Trigger, Toggle, Menu Item row).
  - Value shifts worth knowing: Table Row hover was Zinc **A2** (α0.02, below perceptual floor) → A4;
    Sidebar Menu Button hover was `sidebar/accent` → neutral alpha; Menu Item destructive highlight
    → `interaction/danger/hover`.
  - Left alone deliberately: Resizable Handle + Slider Thumb (hover changes the control, not a
    surface behind it) and all Selected/Active states (persistent state ≠ interaction feedback).
  - `surface/inverted/foreground` idea DROPPED — I'd oversold it. A fixed-polarity token can't work
    on *any* background; `ghost-inverse` stays an explicit consumer choice. Real options if ever
    needed: per-solid `on-*` pairings, or APCA-resolved contrast at runtime.
  - Docs: new [[interaction-state-semantics]] (architecture + centric-ui reconciliation plan).
Link + ghost/primary (Sean):
  - Link already had the state-layer; it was on *neutral* Zinc. Rebound `overlay/hover|pressed` for
    `link` → `interaction/primary/*` so brand links get a blue wash, not gray.
  - New `ghost/primary`: rest = `surface/foreground`; hover/pressed fg → `action/primary`; overlay →
    `interaction/primary/*`. Channel: `foreground/hover` + `foreground/pressed` on Button/Variant
    (seeded = default for every other mode; only ghost/primary elevates). Hover/Open/Pressed rebound
    label+icon to those tokens.
  - Verified: ghost/primary Default fg (41,45,49) → Hover (21,126,226); wash (213,239,255) matches
    link hover. ghost/secondary stays neutral wash (232,232,236).
  - Naming (Sean): slash-grouped all ghosts — `ghost` → `ghost/secondary`, `ghost-primary` →
    `ghost/primary`, and `ghost-{info,success,warning,caution,danger,inverse}` → `ghost/*`. Mode IDs
    stable; UserIdentity Icon Buttons still resolve on `ghost/secondary` (id `7:3`).
Brand as default hover/active voice (Sean):
  - Most chrome hovers → brand Blue A4 bg + `action/primary` fg. Selected → Blue A5 opacity (not
    solid Blue/5) + full brand fg. New tokens: `interaction/selected`, `interaction/selected/foreground`.
  - Rebound `sidebar/selected`, `chrome/selected` (+ fg) and `sidebar/accent` (+ fg) to those.
  - Sidebar Menu Button Selected resolves Blue A5 @α0.24 / fg `#0976e0` (was opaque `#cbe2ff` / Blue11).
  - Shifted to primary hover: Sidebar, Select Highlighted, Table Row, Tabs state-layers, Calendar Day,
    Pagination, Menubar/NavMenu Trigger, Toggle Off-Hover, Menu Item Default highlight.
  - Stay zinc: Button ghost/secondary·outline·secondary; **table cell** hover.
Table cascade exception (Sean — important):
  - Stack bottom→top: data fill → row primary overlay → column primary overlay → cell zinc overlay.
  - Why zinc on cell: primary-on-primary adds no info; neutral reads as "this cell." Alpha means
    coloured cells tint rather than get covered — the reason selected must stay opacity, not solid.
  - Scaffolded `Table / Cell` collection (Default transparent / Hover → `interaction/hover`); bound
    cell master. Column hover + coloured-cell fixture still open.
Avatar — regression I caused, plus a real gap (Sean: "circle gets very small, text breaches"):
  - ROOT CAUSE was mine, not a token gap. The earlier icon-unpinning sweep matched on
    "small + square + has a TEXT child" — `Avatar` (32x32, fallback initials "AB") fit that shape
    exactly, so 11 instances got flipped to HUG/HUG with their `width`/`height` binds cleared. The
    circle collapsed onto the glyph bbox: 19x20 Normal, 17x16 Compact, 22x24 Spacious — not even
    square, which is why initials touched the edge.
  - LESSON: never shape-match a structural sweep. "Square + small + text child" describes icons AND
    avatars AND badges AND count chips. Gate on master identity (component-set name / key), not
    geometry. Also: `resetOverrides()` and geometry sweeps are the two blast-radius tools here.
  - Fixed all 11 → FIXED/FIXED rebound to `Avatar / Size`.`size`. Verified 32x32 in all three density
    sidebars, initials centred. Masters already had primary+counter axis CENTER; untouched.
  - API notes: `set_minWidth` throws "cannot be overridden in an instance" — skip min/max on
    instances. Cross-page collect-then-write goes stale ("Node not found") on deep nested IDs, but
    the writes had actually landed; re-measure before assuming failure.
  - THE ACTUAL GAP (Sean picked both #1s — dedicated `avatar-size/*` + library-wide):
    Created `avatar-size/{sm,md,lg}` on Density (scopes WIDTH_HEIGHT), aliasing space/*:
    sm 24/20/28, md 32/28/36, lg **40/36/44** (preserves Normal 40; ±4 step; not control-height/lg).
    Rebound `Avatar / Size`.`size` sm→avatar-size/sm, md→…/md, lg→…/lg. Features 40×40 outlier →
    mode `lg` + bound. Live sidebars: Compact **28**, Normal **32**, Spacious **36**; glyph/circle
    ratio stable ~0.43–0.44 (was 0.375→0.50). Hover Card 48px = intentional `scaleFactor: 1.5`, leave.
    Write path this turn: figma-cli CDP (official `plugin-figma-figma` MCP not connected in Cursor).
Nested icon-only Button → Icon Button (Sean):
  - Census: 17 master-nested icon-only Buttons (Label=false) across Schema Action Buttons,
    Graph/Canvas/View toolbars, Header (+ theme-switcher xs×3). App Shell was instance-nested —
    inherits Header. UserIdentity already Icon Button.
  - Swapped all 17 → `Icon Button` (`350:2877`); preserved `ghost/secondary` + Size sm/xs + leading
    icon (all still placeholder `add` in these feature stubs).
  - Fixed Icon Button 1:1: inner Button width now binds to `Button / Size`.`height` (was hug; square
    only at md by luck). Cleared stale shell height/radius binds from swap. Result: sm 28², xs 24²,
    md 32²; density sidebars UserIdentity 28/32/36.
  - Re-census: **0** remaining nested icon-only Buttons on component masters.
Bare action icons → Icon Button (Sean):
  - ~47 master swaps: Input clear, Alert/Toast dismiss, Widget chrome (more/add/pin/close),
    Schema Palette add, Member/Relationship delete (`ghost/danger`), Documents Table
    download/delete + page chevrons, Inline Edit edit/confirm/cancel, Calendar month nav.
  - Gotchas: sibling variants can land as Icon Button with default `add` icon after first swap —
    re-set Leading to `close`. `scaleFactor` 0.8 on feature frames carries through swap — reset to 1
    or sizes read 0.8×. Outer HUG can stick at stale px after scale reset — resize to inner then HUG.
  - Skipped: Dialog/Sheet Close (already 28² wrappers), Pagination text+chevron pairs, disclosures,
    menu leadings, status glyphs, tiny decorative `open_in_new`.
Pagination → real Buttons + shared tokens (Sean):
  - Sean: Dialog close handled via parent subcomponent (leave alone). Pagination Prev/Next should be
    regular Buttons; Item should too, same token needs.
  - New `Pagination / Control` (single Value mode): background/default|active, foreground/*,
    border/default, overlay/hover|pressed → `interaction/primary/*`, radius → control-radius/sm,
    height → control-height/lg.
  - New Button / Variant mode **`pagination`**: outline-like rest (transparent bg + chrome border)
    but overlays alias Pagination / Control (primary hover/press — matches page-item chrome).
  - `_Pagination/Item` rebuilt: each State nests a real Button (square width=height @ lg).
    Default/Hover/Disabled → Variant=pagination; Active → Variant=default (solid primary).
  - Prev/Next frames → Button instances (pagination/lg, chevron leading/trailing, radius override
    to Pagination radius). Labels restored 1/2/3/8; item "1" Active.
INSTANCE_SWAP preferred lists cleared (Sean):
  - All 19 icon INSTANCE_SWAP props across 13 hosts (Button, Input, Select, Menu Button, Alert,
    Toast, Menu Item, etc.) — `preferredValues: []`. Re-census: 0 remaining. Swap UI no longer
    surfaces a Preferred shortlist.
Next:
  - Table column-hover surface + coloured-cell cascade proof
  - Optional: expose nested Button on `_Pagination/Item`; TEXT `Page` prop
  - centric-ui: `::after` state layer + interaction tokens; map former `ghost` → `ghost/secondary`;
    selected = primary A5 not solid. Employer repo → branch → PR → review.
  - Visual audit pages in Figma (prototype as capture seed only)
  - When Style Dictionary lands, map `/` → nested path; strip color category prefix for shadcn CSS
    (`action/primary` → `--primary`) or keep nested — decide at export time.
--- END SESSION BLOCK ---



### 2026-07-30 — SaaS PLM: global density model + pill/chip shapes (PR #13 for Olga)

SessionID: 2026-07-30-work-density01
--- SESSION BLOCK ---
Date: 2026-07-30
Agent: Composer / Auto
Surface: Cursor
Machine: Work MacBook Pro (main, CS-K746DRWXY1)
Project(s): SaaS PLM prototype (employer — `centric-engineering` profile)
Summary: Shipped a user-controllable Compact/Normal/Spacious density axis (header toggle, localStorage, FOUC boot) across chrome, tables, forms, and radius. Softened the ladder one mode (Compact = old Normal / centric h-8). Added shape rules so density doesn't collapse meaning: checkbox `--radius-check` + circle variant (card grids default circle); pill vs chip via half-rate `--radius-chip` (4/6/8); `ds:check` guards for primitive call sites, glyphs, and chips. Committed the full working tree (density + prior DataTable foundation/token-lab) and opened PR #13 for Olga.
Artifacts:
  - Employer PR: https://github.com/cpes-software/saas-plm-prototype/pull/13 (`feat/global-density` @ `240a767`)
  - Employer: `src/styles/density.css`, `src/app/lib/density.ts`, `DensityToggle`, `SheetFooter`, Badge/Checkbox/StatusPill/TypeTag/ChipMultiSelect shape work, `design-system.rules.json` + `ds-core` lint/tests
  - Docs in employer repo only: `DESIGN-SYSTEM.md`, `PROJECT-NOTES.md`, `AGENTS.md` / `CLAUDE.md` / `MIGRATION-TO-CENTRIC-UI.md` / `CENTRIC-UI-SYNC.md` (C14 ROW_DENSITY note)
Decisions:
  - Default density = Normal (one step softer than original prototype); Centric's 32px reference lives in Compact.
  - Checkbox glyphs stay 4px off-ladder; opt-in `shape="circle"`; `CardSelectControl` defaults to circle (all card grids).
  - Pill = `rounded-full`; chip = `--radius-chip` half-rate ladder — ChipMultiSelect `pill`/`linkPill` made real capsules.
  - Never put density scale on a primitive via `className` (call-site rule); add a `cva` size/shape instead.
Pending added:
  - Olga review of PR #13 (density feel across modes; card circles; pills vs chips; sheet CTAs)
Pending resolved:
  - Prior "review + commit/PR employer DataTable branch" — folded into the same PR #13 push (density-led framing)
Next:
  - Olga reviews/merges #13
  - Deepen Materials LandingDataTable domain cells if still needed post-merge
  - Lift density axis + shape tokens into centric-ui when ready; ROW_DENSITY sync (C14)
--- END SESSION BLOCK ---


### 2026-07-30 — SaaS PLM DataTable: Layer A+B visual parity (LandingDataTable + Materials lab)

SessionID: 2026-07-30-work-dt02
--- SESSION BLOCK ---
Date: 2026-07-30
Machine: Work MacBook Pro (main)
Surface: Cursor
Project(s): SaaS PLM prototype (employer — `centric-engineering` profile)
Summary: Brought `@centric/data-table` visual parity through Layer A (lab recipe) and Layer B (shared `LandingDataTable`). Actions column stays in the DOM for a11y; recipe CSS hides its chrome; floating Edit/Remove pill on hover/focus. Lab now switches Seasons | Materials (Materials = subset stress, not full 21-prop port).
Artifacts:
  - Employer: `src/app/features/landingDataTable/` (`LandingDataTable`, column helpers, recipe CSS); `src/table-lab.tsx` rewired; `table-lab.css` removed (recipe lives with the wrapper)
  - `05-artifacts/active/saas-proto_datatable-visual-parity-plan_v1.0_2026-07-30.md` — A+B marked complete
  - Repo `PROJECT-NOTES.md` + `CENTRIC-UI-SYNC.md` (actions-header a11y finding)
Decisions:
  - Floating Edit+Remove is the landing actions pattern; package actions column kept for semantics; `⋮` returns only as overflow past two actions.
  - Materials lab starts as a representative subset; full domain cells are a follow-on, not a TanStack fork.
  - Prefer nested system components (`StatusPill`, `InlineEditText`, `TypeTag`, `TableRowActions`) over table-local chrome.
Learnings:
  - Transparent borders (not `border: 0`) preserve sticky offsets on the actions column.
  - Package `DataTableRowActionsHeaderCell` has contradictory `aria-hidden` + `sr-only` — upstream finding, do not patch the copy.
Next:
  - Review + commit/PR employer branch (never auto-commit)
  - Deepen Materials domain cells on the recipe
  - Layer C = file/send upstream findings; WP-0 memo still unsent
--- END SESSION BLOCK ---


### 2026-07-30 — SaaS PLM DataTable: plan reviewed, premise overturned, table copied in + comparison lab live

SessionID: 2026-07-30-work-dt01
--- SESSION BLOCK ---
Date: 2026-07-30
Machine: Work MacBook Pro (main)
Surface: Claude Code (VS Code extension)
Project(s): SaaS PLM prototype / centric-ui (employer — `centric-engineering` profile)
Summary: Reviewed the DataTable contract plan against live source in three checkouts. Every survey number verified exactly (16 files / 11,784 lines / 2 aria / 0 role / 21 props), but the plan's premise was stale — `@centric/data-table` already ships in centric-ui `main` (TanStack v8 + react-virtual, ~19k lines, tested). Sean initially chose "contract arbitrates, proto consolidates", then **reversed it**: the goal is migratable parity, so the prototype should consume centric-ui's table as closely as possible, dependencies included. Copied the package in byte-identical, added a `~` alias so copies need no edits, and built a side-by-side comparison lab. Caught a runtime crash the build could not see.
Artifacts:
  - `05-artifacts/active/saas-proto_datatable-implementation-plan_v1.0_2026-07-28.md` — review + 9 work packages (SUPERSEDED in part by the reversal below; WP-0 findings still stand)
  - `05-artifacts/active/saas-proto_datatable-wp0-alignment-memo_v1.0_2026-07-28.md` — send-ready memo, **not sent**
  - Employer repo (uncommitted, branch `feat/datatable-centric-ui-foundation`): `CENTRIC-UI-SYNC.md`, 6 copied primitives, 166-file local copy of `src/app/features/dataTable/`, `src/table-lab.tsx` + `table-lab.html`
Decisions:
  - **Reversal (Sean):** prototype DOES take TanStack and centric-ui's deps. "Either we consume what they have or we duplicate it" — zero issue with the table + supporting deps being the prototype's dependencies. Supersedes the 2026-07-28 "proto never adopts TanStack" call and its `no @tanstack/*` tripwire.
  - Prototype stays a separate repo for now — freedom over zero-drift; manual sync accepted until the move into centric-ui.
  - Sync strategy: **byte-identical copies + a `~` → `src/app` alias**, so re-syncing is `cp` with no per-file port. Copied tree excluded from `ds:check` for the same reason `components/ui/` is.
Learnings:
  - `@centric/data-table` is **not standalone** — it reaches into its host app's `~/components/ui/*` and `~/lib/*` 41 times. Consuming the table means adopting the foundation under it.
  - lingui is **runtime-only** here (no macros, inline English in `<Trans message>`), so no Vite plugin, no CLI, no catalogs. Earlier claim that it was a heavy build-time system was wrong.
  - lucide 0.487 → 1.x verified additive: **106 icons checked, 0 missing.** date-fns 3→4 fixed a *pre-existing* peer break with `@base-ui/react`.
  - **The build is not proof in this repo.** Build passed green while the lab rendered blank — nuqs needs a framework adapter. Only a real browser load found it. nuqs 2.9.3 does ship `adapters/react-router/v8`.
  - Upstream finding: centric-ui's own `FilterOptionSearchInput.tsx:36` uses `h-9 rounded-md` — off the centric control scale. Recorded, not patched.
Next:
  - Employer branch is **uncommitted and unpushed** — review, then commit/PR (branch → PR → human review; never auto-commit).
  - Put `MaterialsTable` (21 props) through the lab — the hard case where real differences will show.
  - Revisit the contract's role: with one implementation, it becomes a requirements/acceptance doc, not an arbitration artifact.
--- END SESSION BLOCK ---

---


### 2026-07-30 — Unlock AI review; Open Engine close-out and a withdrawn runner

SessionID: 2026-07-30-work-oe3f
--- SESSION BLOCK ---
Date: 2026-07-30
Machine: Work MacBook Pro
Surface: Cursor
Project(s): 19-workspace-brain
Summary: Read Nate B. Jones' Unlock AI property end to end, adopted Open Engine as a workspace-governed skill with two isolated Linear lanes, then closed out a third parallel pass — building a scheduled runner, discovering a concurrent session had already rejected one, testing that rejection, and finding it correct.
Artifacts:
  - 03-skills/open-agent-engine/SKILL.md — the engine procedure (authored earlier this thread; extended here with verified isolation evidence and the cold-start rule)
  - 00-bootstrap/doctor/linear-lanes.py — deterministic lane preflight, wired into session-start Notices
  - 06-context/open-engine/{README,personal}.md — lane index + canonical machine→lane manifest
  - 08-knowledge/cross-domain/workspace-infrastructure.md — new section "Headless Claude Code"
Decisions:
  - Scheduled runner WITHDRAWN. Built lane-scoped with --strict-mcp-config, then found commit 4dee209 had already scoped and rejected one; tested its central objection and it held.
  - Deny, don't allow. Any future unattended runner is gated on --tools / --disallowed-tools; --allowed-tools is not a restriction mechanism.
  - Session-start token trim SUPERSEDED, not merely deferred — project-context.md is now the substance store and each ^pc-NN anchor is the sole pointer for a Linear issue, so trimming is a per-item graduate → repoint → remove migration.
  - Two lanes over one shared Linear workspace; isolation is structural (per-lane MCP auth context), and the c8 lane is movement-only.
Pending resolved:
  - Open Engine build — complete. Both lanes live, four smoke tests passed, five validators green.
Next:
  - Unchanged from the prior pass: review personal:SEA-11, decide personal:SEA-32, give ^pc-07/^pc-11 machine-local homes, resolve lane ambiguity on ^pc-30/^pc-41.
  - Unrelated and pre-existing: 3 un-acknowledged bootstrap MISSes (two from centric-ui sessions) — run workspace-doctor.sh.
--- END BLOCK ---

## Findings worth keeping (detail behind the Decisions above)

**`--allowed-tools` grants; it does not restrict.** A session launched with
`--allowed-tools "mcp__linear-personal"` still reported `Bash`, `Edit`, `Write`, `Agent`,
`CronCreate`, `RemoteTrigger`. The naming invites the opposite reading, and I read it the wrong way
while building. Since issue bodies are untrusted input by the engine's own rule, an unattended runner
built that way turns "anyone who can write to that board" into "anyone who can run commands on this
laptop." Full detail: [[workspace-infrastructure]] → "Headless Claude Code".

**`--strict-mcp-config` does isolate.** Probed: `SERVERS: linear-personal` / `C8_PRESENT: no`. The
other lane is absent, not merely unused. This is now evidence under a claim the docs previously
asserted.

**`mcp-remote` cold start is a silent-failure path.** A headless session can begin before its server
connects and honestly report "no MCP tools available" — indistinguishable from an empty queue. Same
shape as the `auth-incomplete` bug in the detector: a failure wearing success's clothes. The ritual
now distinguishes absent / not-yet-connected / empty.

**Two detector bugs found by testing against reality rather than assumption:** `validate-integrity`
resolves wikilinks against *git-tracked* files (a new skill is unaddressable until `git add -N`), and
the `provisioned` check matched the bare word `PENDING` in prose — including the lane config's own
status banner, so a fully-provisioned lane reported `not-provisioned`.

**Process note.** Three sessions worked this subsystem concurrently. Two independently designed a
scheduled runner and reached opposite conclusions; one `git add -A` swept another session's staged
work into the wrong commit. The engine's own session-boundary discipline is the fix, and `/reconcile`
existed for exactly this — worth invoking *before* parallel passes, not only after.


### 2026-07-30 — Open Agent Engine: provisioned, smoke-tested, wired to the rituals, backlog migrated

SessionID: 2026-07-30-csk746-openengine

--- SESSION BLOCK ---
Date: 2026-07-30
Agent: Claude Opus 5
Machine: Work MacBook Pro (`CS-K746DRWXY1`)
Surface: Cursor (Claude Code extension)
Project(s): 19-workspace-brain — Open Agent Engine (both lanes); 06-context backlog migration
Artifacts:
  - 08-knowledge/engineering/agent-work-queue-boundaries.md — seven tracker-agnostic boundary
    constraints found by testing, not reasoning
Decisions:
  - Stage-2 identity verification passed on both lanes; the workspace-slug check degrades to a
    first-write gate, because no Linear read exposes an org slug on an empty board
  - Six engine statuses created by hand (Sean) — the MCP has no status-creation or team-creation op
  - Unattended scheduled runs AUTHORIZED via the `personal:SEA-8` human hold, then deliberately
    NOT exercised
  - **No timer — the session boundary is the heartbeat.** Cloud routines cannot reach Linear at all;
    a local runner with full autonomy makes untrusted issue bodies a path to a shell; and a timer
    only buys progress-while-absent, which is not how Sean works
  - Migration is pointer-shaped, so items CANNOT be deleted from project-context.md — the
    architecture enforces Sean's "don't remove until validated" instead of discipline doing it
  - Employer-lane issues carry no path into this repo; resolution goes through a machine-local table
Pending added:
  - `personal:SEA-32` — the six statuses have no "someday" bucket and the claim rule is
    priority-blind; harmless while runs are human-triggered, real the moment anything is unattended
  - 5 items could not be migrated (`^pc-07`, `^pc-11`, `^pc-30`, `^pc-41`, `^pc-42`) — two need a
    machine-local home before they can be filed without writing substance to the employer board;
    two are lane-ambiguous; one has nothing to point at
Pending resolved:
  - `^pc-04` trigger-routes reference — delivered by a concurrent Cursor session; `personal:SEA-11`
    moved to `Agent Review` (not Done) because the work is still uncommitted
  - `^pc-13` beacon paste — Cursor User Rules done, Perplexity Space still open; issue stays open
Project status changes:
  - Open Agent Engine: build → live on both lanes, all four smoke tests passed
Deferred commits:
  - A concurrent Cursor session's work (~20 modified + ~10 untracked: Cursor rules/hooks,
    trigger-routes system, workspace-doctor, AGENTS.md, .gitignore, archive move) is uncommitted and
    was deliberately NOT swept into this session's commits — see the orphaned-changes audit
Next:
  - Commit the concurrent Cursor session's work under its own attribution, then close
    `personal:SEA-11`
  - Decide `personal:SEA-32` (seventh status vs priority-aware claim rule)
  - Give `^pc-07` / `^pc-11` machine-local homes so they can be filed; resolve the lane ambiguity
    on `^pc-30` / `^pc-41`
  - First ordinary session is the real test of the ritual integration — does the engine line appear
    only when it should, and does `/session-end` file residue pointer-shaped?
--- END BLOCK ---

SessionID: 2026-07-30-csk746-cursor-multiagent

--- SESSION BLOCK ---
Date: 2026-07-30
Agent: Composer
Surface: Cursor
Machine: Work MacBook Pro (CS-K746DRWXY1)
Project(s): 19-workspace-brain (Cursor multi-agent / multi-model hardening)
Artifacts:
  - 02-shared-references/trigger-routes.json + generated trigger-routes.md
  - 09-tools/build-trigger-routes.py
  - .cursor/hooks.json + hooks (reassert / sessionend / subagent-stop)
  - .cursor/agents/{workspace-bootstrap,ds-advisor,design-engineer,lead-ui-designer,lead-ux-designer}.md
  - 00-bootstrap/templates/cursor-mcp.json.example
  - _archive/compile-cursor-rules.py (retired landmine)
Decisions:
  - AGENTS.md remains hand-authored; compile-cursor-rules.py archived (would overwrite with Claude-only-writes policy).
  - Curated trigger routes live in trigger-routes.json; dispatcher loads JSON; markdown is generated for non-Claude agents.
  - Cursor project hooks cover preCompact / sessionEnd / subagentStop; user-global hooks still own sessionStart (+ doctor mirrors).
Pending resolved:
  - ^pc-04 trigger-routes reference
  - ^pc-13 Cursor User Rules BEACON (Perplexity still open)
Pending added: none
Project status changes:
  - Machine-layer fact: Work MBP → partial (Cursor hooks + BEACON); full doctor still open (^pc-03)
Next:
  - Run full workspace-doctor.sh on this machine when convenient; configure ~/.cursor/mcp.json from the example if Linear/Figma needed in Cursor
  - Prefer opening 00-bootstrap/workspaces/*.code-workspace (Brain first) for future Cursor sessions
--- END BLOCK ---


### 2026-07-28 — Component contracts & schemas: framework §5a, portable model v0.2, SaaS DataTable plan

SessionID: 2026-07-28-csk746-contracts

--- SESSION BLOCK ---
Date: 2026-07-28
Agent: Claude Opus 5 (1M context)
Machine: Work MacBook Pro
Surface: Cursor (Claude Code extension)
Project(s): Design-system foundations (framework #09 + knowledge/reference layer); SaaS PLM prototype
  DataTable → TanStack replacement (employer — cpes-software/saas-plm-prototype; deliverables land in
  the employer repo, NOT mirrored here per the separation rule)
Artifacts:
  - saas-proto_datatable-contract-plan_v1.0_2026-07-28.md — DataTable contract skeleton, three-phase
    testimony→contract→signatories shape, per-phase gating criteria, TanStack boundary (machine-local,
    05-artifacts is gitignored)
Decisions:
  - Adopted the contract/schema layer from Nathan Curtis (2026-07-28) + 4 peer sources: a description
    informs, a contract ARBITRATES; Figma is a signatory, not the source; version schema and spec
    separately. Seven principles restated as pass/fail GATES.
  - Framework #09 gains §5a (the contract layer) rather than a new framework — it is a specialization
    of the existing 18-facet schema, not a peer to it. Facets 1–17 inform; facet 18 arbitrates.
  - §8d state model corrected: separating interaction/configuration/validation/selection was necessary
    but insufficient — every state must also be classified browser-driven (hover/active/focus →
    pseudo-class, OMITTED from the props interface) vs consumer-controlled (disabled/selected/expanded
    → ARIA, in the interface). One classification drives both styling and API surface.
  - C8 dgrid→TanStack work DEMOTED to supplementary for all SaaS SMB work (Sean's call). A legacy
    feature inventory is testimony too; a contract derived from it can only specify a re-creation.
    Roles retained: pitfall ledger · effort calibrator · parity horizon, consulted AFTER the draft.
    Gate: every feature cites a user job, UX spec, or canon pattern.
  - Growth horizon (Sean's call): SMB is the ENTRY POINT, not the ceiling. Scope down, don't shape
    down — SMB sets the spec, the enterprise horizon sets the schema. Operative rule: MODEL THE AXIS,
    SHIP ONE VALUE ON IT. Capability and entitlement stay orthogonal (tier boundaries move — the Figma
    variable-mode-limits pattern), so packaging never goes in a component contract.
  - Scoped OUT deliberately: no generator, no differ, no ADR log for the table migration — the
    mid-size capacity trap ("both need it, the middle and the top; only one can run it").
Knowledge written:
  - 08-knowledge/design/component-contracts-and-schemas.md — definitions, the seven gates as tests,
    investment gate, L0–L4 ladder, the wider field (Curtis/Specs · Vallaure/DS Contracts · Morales
    Achiardi · Pitre · Onori/DSDS) + reconciliations, techniques worth stealing, §8 replacement rule,
    §9 growth-horizon rule, standing rules. Indexed with 22 triggers.
  - 02-shared-references/component-contract-schema.md — portable model v0.2: constitution (type–schema
    symmetry · no runtime logic · stable API), typed model, state classification, variant-delta
    layering + resolution algorithm, invalidPropConfigurations, $binding/$ref/$extensions conventions,
    neutrality recipes, verification L1–L6 (incl. three-way differ), declared-heuristic rule, ADR
    template, adoption path, format landscape.
Pending added:
  - SaaS PLM prototype DataTable contract → TanStack replacement (full context + first three moves in
    project-context.md). Survey @ 6380a26: 16 files render `<table>` across 11,784 lines; MaterialsTable
    1,320 lines / 20+ props; 2 aria-* and 0 role=/tabIndex across the six core table files; no
    virtualization, no pagination, zero table tests.
Deferred commits:
  - .claude/hooks/dispatcher.py · 02-shared-references/delivery-playbooks/README.md ·
    03-skills/pm-discovery-research/SKILL.md · 03-skills/ux-interaction-design/SKILL.md ·
    03-skills/skills.registry.json — pre-existing dirty files, NOT from this session; left for their
    owning session (see Step 7.5 note below).
Next:
  - Table work, in order: (1) classify all 16 `<table>` surfaces as component/recipe/snowflake/
    not-a-table; (2) pin the 6 load-bearing behaviors with tests against the CURRENT implementation
    (after the port, "equivalent" stops being testable); (3) author datatable.contract.yaml resolving
    every feature's state `owner` and every §6.4 headroom axis. Only then start the port.
  - Feature list derives from saas-plm-analysis/knowledge-discovery (ux/flows, ui/specs) + SMB jobs +
    the pattern canon — cross-read, never copy across the employer boundary.
--- END BLOCK ---

---

### 2026-07-28 — /doctor triage + workspace-doctor MISS ack (Work MBP main)

SessionID: 2026-07-28-csk746-doctor

--- SESSION BLOCK ---
Date: 2026-07-28
Machine: Work MacBook Pro
Surface: Claude Code CLI
Project(s): Workspace machine-layer maintenance
Decisions:
  - /doctor MCP connectors (claude.ai HyperFrames by HeyGen, Microsoft 365) left as-is — unauthenticated but harmless OAuth connectors; not authenticating or disconnecting (Sean's call).
  - Beacon-enroll NOTEs left untouched: Projects/workspace = case-mismatch false positive (repo flags itself); Projects/design-system = employer (bitbucket/centricsoftware) → must stay OUT per standing rule; Projects/open-design = non-personal org (github.com/nexu-io) → needs classification before any enrollment.
Actions:
  - workspace-doctor --check on Work MBP main (CS-K746DRWXY1): all layers healthy, zero drift (hooks, settings.json, launchd timer, managed dist files).
  - Acked 13 historical MISSes (chaos canary + 2026-07-09 FX-session employer/parent-dir/headless runs + pre-0fb7c15 ritual/ABI mismatch). ack-mark=2026-07-28T08:34:56; re-check clean.
Pending added:
  - Optional: record Projects/design-system + Projects/open-design in 00-bootstrap/dist/beacon-repos.ignore.txt to silence recurring doctor NOTEs (or enroll open-design if personal).
Next:
  - Other machines (Work MBP loaner, Windows Enterprise): run workspace-doctor + machine-layer installs per existing pending item.
--- END BLOCK ---

---


### 2026-07-27 (pt.2) — upgrade-safety, thin adapter, and captured voice/tone prefs

SessionID: 2026-07-27-voyager-upgtest
--- SESSION BLOCK ---
Date: 2026-07-27
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 18-bootstrap-generator, (workspace: 04-preferences)
Summary: After v0.2 feature-complete, ran a copy-test of `wsx upgrade` against a full copy of
  ~/Projects/Workspace (801M, discarded) to find what it would do to a rich hand-built vault.
  Cataloged the negative outcomes and fixed them, then built the thin adapter, then captured
  Sean's real communication preferences.
Artifacts:
  - generator A (upgrade safety, commit b9252a5): A1 registry.build never clobbers a foreign
    skills.registry.json (writes .wsx.json alongside); A2 no fabricated placeholder profile;
    A3 build-related no longer auto-edits skills on a foreign vault (gated on the foreign flag
    captured BEFORE copy_cli creates .wsx/); A4 upgrade detects a not-wsx-generated rich vault
    and REFUSES (mirrors examine's don't-downgrade; --force overrides).
  - generator B (thin adapter, commit 6699bf0): new adapter.py + `wsx adapter [path]` maps a
    foreign vault's folders→wsx concepts (.wsx/adapter.json, reference mode) + copies the CLI.
    core.find_workspace_root recognizes an adapted vault. REFERENCE-MODE guards: upgrade refuses,
    adapters.emit refuses, moc.write_mocs builds only registry.wsx.json, wire is additive-only —
    so wsx never overwrites _HOME.md/AGENTS.md/CLAUDE.md/registry. Read-only tools (examine/health) work.
  - generator addendum (commit 1a005c2): voice/tone is now first-class — scaffold preferences
    template gains Voice + "Never do these" + Teaching-altitude sections; CLAUDE.md/AGENTS.md +
    the bridge pointer point every LLM at preferences/user-preferences.md as governing.
  - 04-preferences/user-preferences.md (commit 230a340): captured Sean's real prefs — anti-patterns
    (incl. the "honest assessment" tell), sociable-professional voice w/ practicality + light
    sarcasm (never over-index), thorough-when-it-matters, design-relative teaching + optional-source rule.
Decisions:
  - Do NOT run `wsx upgrade` on Sean's real vault — examine says it exceeds the model; upgrade
    would downgrade/clobber. The right path is the reference-mode adapter, not upgrade.
  - The copy-test found the real defects (registry clobber CRITICAL, junk profile, skill edits,
    HOME collision, scaffold clutter). Fixed all; --force is the only way to scaffold a foreign vault.
Pending resolved:
  - "Correct upgrade's negative outcomes so it's safe on an existing vault" — done (A).
  - "wsx thin adapter as a map for the future" — done (B).
  - "Help me create a profile + interactive voice/tone that adjusts all LLMs" — prefs captured +
    generator mechanism built. (Full `wsx profile init` from-context flow still TODO.)
Next:
  - Optional: `wsx adapter ~/Projects/Workspace` to run wsx read-only tooling on the real vault
    (drops a .wsx/ into the repo — Sean's call). Build `wsx profile init` (reconstruct a full
    profile from existing context). Colleague/Olga re-test of v0.2 + the adapter path.
--- END BLOCK ---

### 2026-07-27 — bootstrap-generator v0.2 COMPLETE (R1, R2, P3–P7 + tester-driven additions)

SessionID: 2026-07-27-voyager-p7done
--- SESSION BLOCK ---
Date: 2026-07-27
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 18-bootstrap-generator
Summary: Shipped the ENTIRE v0.2 roadmap for the bootstrap generator (wsx) — the generator's
  default target is now Sean's comprehensive model, kept effortless to use, with a hard "never
  break an existing workspace" guarantee. 14 commits, all phases built + tested (fresh-init) +
  committed. R1: numbered-taxonomy default (00–09) + memory system + neutral automation port
  (trigger-router hook, registry, build-related, SessionEnd audit) via a single-source layout.py
  resolver (numbered-canonical, flat-fallback). R2: flat→numbered migration with a baseline-diff
  broken-reference GATE (auto-rollback, change ledger) + build-related path-link fix. P3:
  session-end that generalizes (harvest→knowledge, update every PROJECT.md, open-threads) +
  emitted session-end skill. P4: `project adopt` reference-in-place (repo files never copied;
  --move/--import-docs). P5: per-tool memory bridge (extract→quarantine, point→re-anchor) +
  multi-agent SessionIDs (Agent·Surface·Machine·pid). P6: consent-gated ingestion + secretscan
  (block credentials before a PUBLIC repo). P7: `wsx wire` self-wiring off a wiring-intent
  registry, generator-independent. Plus tester-driven: identity anchor + cross-session auto-orient
  (Olga's two confusions), command cheat sheet + self-sufficiency, `wsx diagnose [--fix]`
  error-reporting/correction with full reference-integrity traversal, and a find-workspaces
  cloud-walk fix.
Artifacts:
  - 07-projects/18-bootstrap-generator/generator/wsxlib/ — NEW: layout · registry · related · tools ·
    restructure · diagnose · commands · secretscan · ingest · bridges · gitscope · examine · wire (13
    new modules) + ~16 rewired (adapters/scaffold/moc/core/health/upgrade/lifecycle/projects/…).
  - dist/*.zip rebuilt each phase (gitignored; not committed).
  - Generator commits: 60a4ac4 → 1d2b4f1 (14). Working tree clean.
Decisions:
  - Hard requirement (Sean): running the generator against an existing workspace must NOT break it —
    enforced by a baseline-diff broken-reference gate (restructure + diagnose --fix), auto-rollback,
    change ledger. Proven to fire on a simulated break.
  - Repos are REFERENCED, never copied into the (public) vault — the employer/public-repo wall; ingest
    secret-scans + blocks credentials; nothing auto-committed.
  - Testing discipline: verify CLI changes on a FRESH init (or after `wsx upgrade`), never a reused
    instance — the copied `.wsx` CLI goes stale and masks fixes/regressions (cost hours as a phantom "hang").
Pending resolved:
  - v0.2 roadmap (all 7 phases + the ingestion/adoption/dual-auth/self-wiring asks) — DONE.
Project status changes:
  - 18-bootstrap-generator: v0.2 phases 1–2 (dual-auth + examine) → v0.2 FEATURE-COMPLETE (R1,R2,P3–P7).
Next:
  - Colleague/Olga re-test of the full v0.2 (esp. bridge point for auto-orient, restructure on a real
    flat vault, ingest on a real notes folder). Possible follow-ups: bump __version__ so diagnose's
    stale-copy check has a signal; consider health scanning wired extras. Ship-as decision (SPEC §9)
    still deferred (standalone wsx repo extract).
--- END BLOCK ---


### 2026-07-27 — bootstrap-generator v0.2: dual-auth + examine; roadmap reshaped to "richer default"

SessionID: 2026-07-27-voyager-8a4d9d
--- SESSION BLOCK ---
Date: 2026-07-27
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 18-bootstrap-generator
Summary: Kicked off generator v0.2 (12 colleague/Olga asks → 7 phases, planned in EnterPlanMode with 4 locked decisions). Built + tested + shipped Phase 1 (GitHub work/personal dual-auth) and Phase 2 (examine-before-interview, incl. a foreign-workspace mode). Then Sean redirected the whole direction: the generator's DEFAULT should become his comprehensive workspace model (numbered taxonomy + frameworks + memory system + shared-references + the automation), kept simple to USE (automate everything, modularize complexity) — plus a full restructure migration for existing wsx workspaces. Roadmap reshaped accordingly; paused before R1 to checkpoint.

Artifacts:
  - generator/wsxlib/gitscope.py — NEW: work/personal GitHub separation. remote→scope→identity map in context/remotes.json (JSON sidecar; yamlio can't round-trip a list of maps). Non-overlap guards (one identity per scope; one URL per scope). SSH host-alias scaffold (append-only, idempotent). Repo-local identity ONLY (never global, never `-c user.*` — the documented leak vector). first_push gated to personal-solo (work refuses → branch/PR). collab prints (never runs) the gh command.
  - generator/wsxlib/examine.py — NEW: read-only. wsx examine maps interview movements (M0–M5) → profile fields → answered vs pertinent (ask only gaps), missing scaffold, inventory, broken connections. PLUS foreign-workspace mode (examine <path>) that maps a non-wsx layout onto the wsx concepts. Tested live on Sean's own workspace: 6/6 concept coverage, correctly judged as exceeding the generator.
  - generator/wsxlib/{cli,lifecycle,scaffold,upgrade}.py, schemas/profile.schema.json — profile.context (personal-solo|work) gates side-effects (+ migration retro-adds it); sync signs by scope; CLI wires remote --scope / identity --scope / push / ssh-setup / collab / examine.
  - brain/SKILL.md + interview.md — update-existing-workspace branch now EXAMINES first, asks only pertinent movements, augments additively; close-out drives the dual-auth + first-push flow; interview captures context/scope + dual-scope non-overlap.
  - DEVELOPING.md — module list + command table for the new surface.
  - dist/*.zip — rebuilt each phase (gitignored; not committed).
Decisions:
  - v0.2 locked (with Sean): ingestion = consent+quarantine+scan; project adoption = reference-in-place (move optional); GitHub = mirror the SSH-alias + repo-local model; auto-push = personal-solo ONLY; delivery = phased, sign-off between phases.
  - MAJOR REDIRECT (2026-07-27): generator default → Sean's comprehensive model (#2), but comprehensiveness in the WORKSPACE not the user's effort (automate, prompt-only-when-necessary, modularize complex parts). Existing wsx workspaces get a FULL RESTRUCTURE migration into the numbered layout. Constraint: neutral scaffolding only — never Sean's actual content (wall intact).
  - The automation/scripts/processes ARE in scope for the port, neutrally. Clean because triggers/routes are frontmatter/registry-declared (Sean's own single-source rule) → the machinery is data-driven off the person's OWN workspace, zero hardcoded content. Excluded: curated trigger tables (legion/centric), machine labels, employer profiles, Figma gate, snds plugin naming.
  - remotes.json chosen over profile.yaml for the remote map (structured data; minimal yamlio can't serialize a list of maps).
Pending resolved:
  - Phase 2 tested on Sean's real workspace (his explicit ask) — foreign-examine works, verdict honest.
Next:
  - R1 — richer neutral scaffold + numbered taxonomy as the generator default (rewire moc/adapters/health/wire/examine to new dirs; port the automation neutrally, core vs optional per Sean's modularization). Then R2 — full restructure migration (dry-run + backup + rewire + verify + rollback; highest-risk op). Then fold in P3 session-end / P4 project-adoption / P5 tool-memory-bridge+multi-agent / P6 ingestion / P7 self-wiring.
  - Retune examine_foreign verdict for the new direction (thinner foreign → offer migrate-up; exceeds-target → still "don't downgrade").
  - Full reshaped plan: ~/.claude/plans/valiant-toasting-pumpkin.md (living design doc).
--- END BLOCK ---


### 2026-07-23 — bootstrap-generator colleague-feedback pass + obsidian-second-brain learnings (both trees)

SessionID: 2026-07-23-voyager-558e3d
--- SESSION BLOCK ---
Date: 2026-07-23
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 18-bootstrap-generator; workspace foundation (frameworks/context/knowledge/tools)
Summary: Acted on colleague feedback for the `wsx` generator (detect ChatGPT/all LLM tools; connect the emitted graph; add a project-docs dir; corrective pass for existing workspaces), then folded ALL learnings from a review of github.com/eugeniughelbur/obsidian-second-brain into BOTH the generator and Sean's live workspace, plus workspace auto-discovery. Rebuilt the per-OS distribution zips. Closed the /health-spawned orphan task.

Artifacts:
  - generator/wsxlib/moc.py — NEW: Maps-of-Content link layer (HOME + skills/projects indexes) that reconnects the emitted vault graph (root cause: every skill file is SKILL.md, so hub/framework refs were code-spans/bold, never links)
  - generator/wsxlib/projects.py — NEW: `wsx project new|list` — per-project DOCUMENTATION folders (docs/context only, not code/assets) + Dataview-ready board.md
  - generator/wsxlib/upgrade.py — NEW: `wsx upgrade [--dry-run]` — non-destructive corrective pass over an existing workspace (adds missing scaffold + regenerates MOC layer; never clobbers hand-edits; idempotent)
  - generator/wsxlib/health.py — NEW: `wsx health` — vault graph hygiene (orphans, #stale/aging `as of`, dangling typed edges)
  - generator/wsxlib/scan.py — expanded detection (coding agents + chat/desktop apps incl. ChatGPT via macOS .app + editor-ext globs; more local LLMs) + `--find-workspaces` OS discovery
  - generator/wsxlib/scaffold.py, adapters.py, skills.py, cli.py — CRITICAL_FACTS/conventions/decisions scaffolds, adapter guidance (read CRITICAL_FACTS first + note conventions), hub-linking skeletons, wiring
  - brain/SKILL.md + .claude/skills/bootstrap-gen/SKILL.md — "update an existing workspace" branch (triggers: update/upgrade/fix/course-correct my workspace) → scan --find-workspaces → confirm → wsx upgrade → re-emit → health, WITHOUT re-interviewing
  - dist/wsx-generator-{macos,windows,linux}.zip — rebuilt (~143 KB each); verified from a clean extract (new commands + brain branch present, init→project→emit→health clean)
  - 06-context/CRITICAL_FACTS.md — NEW: tiny always-loaded hot cache; wired as CLAUDE.md load-order item 0
  - 02-shared-references/vault-graph-conventions.md — NEW: typed `relations:` (epistemic graph, knowledge/memory) + `## For future agent` preamble
  - 02-shared-references/nightly-maintenance-recipe.md — NEW: opt-in report-first maintenance routine
  - 09-tools/vault-health.py — NEW: epistemic-graph hygiene (complements validate-links.py which owns the skill graph); whitelisted in .gitignore
  - .claude/skills/health/SKILL.md — NEW: /health command
  - epistemic-standards.md §2, framework #04/#08, memory/_template.md, 08-knowledge/_README.md, _session-state-template.md — freshness rule + typed edges + preamble folded in
Decisions:
  - Two distinct graphs, kept uncrossed: the epistemic `relations:` vocabulary (builds-on/relates-to/contradicts/refutes/exemplifies) governs knowledge/memory notes; the existing skill `## Related` graph (foundation/hub/peer/governed-by, validated by validate-links.py) is untouched. Unifying them is a deliberately deferred, separate reconciliation.
  - `wsx upgrade` is non-destructive and applies by default (--dry-run to preview) — creates only missing scaffold + regenerates the generated MOC layer; never overwrites hand-edited files (Sean's call).
  - The MOC link layer (not per-skill renaming) is the fix for the disconnected graph, since Claude Code requires every skill file be named SKILL.md — path-correct relative links (root-relative from HOME, dir-relative from indexes) draw the Obsidian edges.
  - vault-health orphans/aging are advisory; #stale + dangling typed edges gate the exit code, so a scheduled run can fail on real integrity issues.
Pending resolved:
  - /health-spawned orphan task: linked ds-agents-binding.md from framework #09 (its enforcement layer) and 06-research-and-design-artifacts.md from the delivery-playbooks README (Load order + File map); vault-health now 0 orphans.
Next:
  - Colleague to test the rebuilt zips; feed back.
  - Optional/deferred: unify the two typed-edge vocabularies; wire CRITICAL_FACTS into the SessionStart hook injection; generator template externalization (scaffold TEMPLATES → files).
--- END BLOCK ---


### 2026-07-23 — workspace-doctor pass + /optimize brain audit

SessionID: 2026-07-23-voyager-q9m4
--- SESSION BLOCK ---
Date: 2026-07-23
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 19-workspace-brain (workspace meta — doctor + audit)
Summary: Ran workspace-doctor (all layers healthy) and acknowledged 19 stale SessionStart MISSes (12 from out-of-scope MediaSentinel, rest old/resolved workspace sessions — recent tail all OK). Then ran a full /optimize brain audit: 7 findings (P0:0, P1:2, P2:5), 6 fixed, machinery confirmed clean.
Decisions:
  - The 19 bootstrap MISSes were benign (majority from a non-workspace repo where the ritual doesn't apply; workspace sessions since are all OK) → ack to reset the baseline rather than chase them.
Pending resolved:
  - 2026-07-08 audit carry-forward (f): flattened `08-knowledge/research/research/` → `research/` (6 git mv, `_INDEX.md` updated; wikilinks basename-resolved so unaffected).
  - project-context Active Projects now matches the SESSION-STATE set: added "Portable Bootstrap Generator (wsx)" (18) + "CDS Figma–Code Audit" (16) blocks.
  - Pruned 22 resolved `[x]` pending-items → archived to session-log-archive.md; live Active bucket = 36 clean next-actions.
  - Removed stale `_archive/figma-plugin-patterns 2.md` (diff-confirmed strict subset of engineering/figma-plugin-patterns.md).
  - `_Last updated:` bumped 2026-07-15 → 2026-07-23. Audit logged to audit-log.md (clears the 14-day stale nudge).
Pending added:
  - Doctor-sweep generalization for `* 2.md` conflict-copies (item (e)) — one instance cleaned, generalized sweep still open.
Next:
  - Sean-owned (external): REVOKE the 2026-06-04 Figma PAT; GitHub Support request to purge the two centric-ui SHAs carrying the personal email.
--- END BLOCK ---


### 2026-07-23 — Bootstrap generator hardening + workspace multi-session/token-frugality resilience

SessionID: 2026-07-23-voyager-k7x2
--- SESSION BLOCK ---
Date: 2026-07-23
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 18-bootstrap-generator (major) + workspace system-layer (concurrency, token-frugality, framework contract)
Summary: Resumed and largely completed the portable bootstrap generator, then hardened THIS workspace for multi-session/multi-device/multi-surface use and token frugality, and propagated every change back into the generator so users get parity. ~26 commits, all gates green, three distribution zips rebuilt.
Artifacts:
  - 07-projects/18-bootstrap-generator/generator/wsxlib/{resolver,search,scan,mcp_template}.py — new: Resolver (pull/patch/generate/composite), source discovery, agent/MCP/local-LLM detection, zero-dep stdio MCP server
  - 07-projects/18-bootstrap-generator/{launch.py,package.py,packaging/} — permission-free launcher (python3 launch.py; no exec-bit/Gatekeeper) + per-OS zip packager + Apple notarization pipeline (prep)
  - 07-projects/18-bootstrap-generator/VALIDATION.md — colleague-facing proofboard
  - 07-projects/18-bootstrap-generator/dist/*.zip — macOS/Windows/Linux packages (gitignored; regen via package.py)
  - 09-tools/compact-sessions.py — new: idempotent session-fragment compaction + log archival
  - 06-context/session-log-archive.md — new: bounded-log archive (live log 200KB→27KB)
Decisions:
  - Expertise is PER-DOMAIN (a separate axis from energy): the same person can be a staff-expert in one craft and a hobbyist in another; each generated skill is written at ITS domain's altitude (hobbyist teaches; expert captures judgment). Schema gained use_context + expertise{}.
  - Resolver is a COMPOSITE builder, not just a skill fetcher: two-track sourcing (skill registries + industry-leading references), cite in the person's voice, never copy — grounded in our own skill-ecosystem knowledge that authored-from-reference beats a shallow pull.
  - Permission-independence = invoke a trusted interpreter on a data file (python3 launch.py), never ship an executable; unsigned macOS double-click can't dodge Gatekeeper without the $99 cert (pipeline prepped, not required). Recommend ~/Documents/Projects/Workspace (Documents → iCloud/backup).
  - BYO-tokens is architectural: the generator has no API key and makes no model calls; it runs on the user's own agent/account (wsx scan detects the stack; reads MCP server NAMES only, never secrets). If none detected, gate + recommend a surface before the interview.
  - Multi-session model: conflict-free per-session FRAGMENTS + union-merge logs + idempotent compaction + scoped commit (never sweep a concurrent session's WIP) + safe push-retry (autostash pinned OFF → never rebases a dirty tree). Diagnosis first: the auto-sync was non-destructive (re-hashing is cosmetic); hardened the safe defaults.
  - Token frugality is a #1 priority (workspace + generator): bounded/archived logs (O(1) read cost, not O(sessions)), read log heads not whole files, keep auto-loaded files terse. Stated in AGENTS.md core rules, framework 08 principle #6, CLAUDE.md, and every emitted adapter.
Pending resolved:
  - Bootstrap-generator command surface is stub-free (14 cmds); Resolver, emit mcp, turn-key Path A, expertise calibration, hosting, scan+gate, packaging all done + dogfooded.
  - Reconciled the long-standing brain↔schema drift (schema_version "0.2"; lifecycle continuity boolean; automation minimal/standard/full).
  - session-log.md bounded via archival; framework contract (AGENTS.md, fw08) updated to the fragment/frugal model.
Pending added:
  - Deeper wsx doctor self-heal for generated workspaces (re-emit stale adapters, verify .gitattributes) — optional polish.
  - A registry search/discovery index layer (brain currently supplies exact skill urls).
  - Externalize the generator's embedded scaffold templates (incl. the authoring framework + BYO README).
Next:
  - Optional: the doctor-self-heal polish, or drive the generator through a real colleague test.
--- END BLOCK ---


### 2026-07-22 — Game-dev perf doctrine + 4 hero-body rendering skills (Legion-driven)

--- SESSION BLOCK ---
Date: 2026-07-22
Agent: Claude Opus 4.8
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 13-legion (workspace skill/knowledge augmentation in service of Legion rendering)
Summary: Augmented the game-dev 3D skill network toward SpaceEngine-class hero-body fidelity. Ran a 16-agent research workflow (5 pillars → adversarial verify → synthesis, ~1.08M tokens, 156 web fetches) → master dossier; authored 4 new spoke skills; then generalized the performance requirement into a project-wide doctrine. Registry 248 → 252; all gates green (registry/related/links/integrity).
Decisions:
  - 4 new lead-game-developer spokes from the adversarially-verified dossier: planetary-terrain-lod, atmospheric-scattering-and-clouds, stellar-and-relativistic-hero-bodies, realtime-render-performance. Load-chain: foundations → hub → perf-spine → body skills (verified).
  - Honest verdicts baked in (not hype): real in-browser budget ~8–9 ms not 11.1; planet+star hit high FPS on desktop dGPU (60+DRS on integrated); black hole = scripted slow-camera hero moment, zero interactive-game precedent; WebGPU has no mesh/tessellation/VRS/fp64 → compute+indirect only; TAAU is a co-dev bet that fails on motion-vector-less content.
  - Generalized performance into a project-wide DOCTRINE (not Legion/90fps-specific): 60 FPS floor (not goal), uncapped by default (higher = smoother + lower latency), optional user frame cap in settings to reallocate GPU / cut power, input latency co-equal. Installed in game-foundations (new "Performance + responsiveness" principle) + lead-game-developer (principle #4). Renamed realtime-render-performance-90fps → realtime-render-performance (git mv; 12 files re-pointed).
  - Marketplace harvest verdict: ~90% duplicative; workspace's new skills supersede the marketplace rendering skills (anthropic-skills:threejs-* are exact dupes). Folded the one additive item (blender-web-pipeline bpy + 3D-texture/VDB-bake path) into 3d-asset-pipeline rather than a duplicate spoke.
Artifacts:
  - 08-knowledge/game-dev/legion-hero-body-rendering-research.md — master research dossier (cited, adversarially verified; §5 skill blueprint)
  - 08-knowledge/game-dev/legion-planet-surface-rendering.md — Legion planet-shader hard-won patterns (hex-artifact fix, ±0.08 treeline threshold, snow/ice, flashing-storm bug, GLSL reserved-word `active`)
  - 03-skills/{planetary-terrain-lod,atmospheric-scattering-and-clouds,stellar-and-relativistic-hero-bodies,realtime-render-performance}/SKILL.md — 4 new spokes
Pending resolved:
  - Deduplicated 3d-asset-pipeline/SKILL.md (merge artifact — whole body was duplicated); merged section-by-section, no content lost, fixed a meters-vs-cm contradiction.
Pending added:
  - Implement the 4 new skills against the live Legion repo (src/render/planet/, src/render/) — reconcile planetary-terrain-lod with the existing quadtree renderer.
  - Wire realtime-render-performance's frame-cap setting + input-latency pipeline into Legion's engine loop.
  - Flashing-storm bug: capture a repro seed next time it appears (precision/state-sync suspect).
Deferred commits:
  - 07-projects/18-bootstrap-generator/launch.py — untracked, owned by bootstrap-generator work (not this session).
Next:
  - Begin Legion-side implementation of the terrain LOD + atmosphere spokes against src/render/.
--- END BLOCK ---

---

### 2026-07-22 — Legion: planet rendering — biomes, climate, night-lights, living weather, lab UX

--- SESSION BLOCK ---
Date: 2026-07-22
Agent: Claude Opus 4.8
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 13-legion (Legion repo — separate git checkout at ~/Projects/Legion)
Summary: Long continuous planet-renderer session. ~22 PRs (#163–#184) all merged to main + deployed to GitHub Pages (final commit 24040e5, Pages 200). Work spanned five threads: living weather, biome/climate physics, settlement-realistic night lights, ice/snow, and lab UX — plus research docs and a systemic World-dials control model.
Decisions:
  - Cyclones are ocean-gated on the CPU (macroHeight+warpDir sample) — no hurricanes over land; storm swirls scaled down (continent-sized was wrong); large cloud-free regions added; near-imperceptible animation.
  - Climate moisture is a SIGNED additive FIELD (base + aridBelts/rainShadow/orographic/continental/altitudeDry/patchiness), never a product chain (collapses to zero). Temperature = cubic insolation fit to Earth MAT − lapse×altitude.
  - Biome palette authored DARK (pine, ~half brightness); ocean ramp made bare ground (was itself green, bleeding through). Earth-calibrated albedo desert:forest ≈ 3:1 (not 10:1). Tundra can read green.
  - Night lights = habitability field (coast/lowland/fertile/livable × cold/capNear/arid penalties, floor at trace) → density → threshold on high-freq snoise for light SHAPE; sparse (not zero) near ice caps and in large deserts; tendrils/clusters.
  - Ice: snowCover() albedo overlay (no mass), sea-ice paler/bluer than land glacier, terrain normals show through ice, multi-scale uneven cap margins (lobes/bays/altitude/current asymmetry).
  - Lightning: emissive flicker on cloud shell + surface under-glow, cyclone eyewalls + periodic cell grid gated by density.
  - Systemic World dials (variants.ts): via(lo,mid,hi,t) piecewise-lerp anchored 0.5=Earth; offset/manual-edit-preservation model (masterValues/applyOffsets/LIMITS). Old sliders preserved for revert.
  - Bake parity via single finishHeight() path; simplex fbm3 detail (not value noise); featherEdges to kill margin step-seams. Canyons added to macro.
  - Stars-through-planets fixed: starfield materials transparent:false (was in transparent pass, drawing after opaque geometry). Ledger A-06.
  - Lab controls fully live (killed Rebuild delay); camera.setViewOffset pans subject clear of docked panel; VIEW section adds auto-rotate toggle + arrow-key nudge.
  - launch.json: legion (dev/5173) + legion-preview (preview/4173) detected and saved.
Artifacts (Legion repo):
  - docs/giants-moons-rings-research.md — ice/gas giants, rings as any-archetype feature, moons/satellites per archetype, binary planets, habitable giant-moons, super-earths.
  - docs/labs-blackhole-star-nebula-requirements.md — lab requirements for black-hole / solar / nebula-nursery labs.
  - docs/planet-lab-parameter-reference.md — parameter reference for the planet lab.
Ledger (workspace, committed earlier this session): visual-failure-mode-ledger A-06 (transparent-flag defeats draw-first backdrop), P-05 recurrence note (bake value-noise), P-06 (differential-rotation smear), P-07 (hard edit-margins step-seam).
Pending resolved:
  - Cyclones-over-land, low cloud resolution, over-animated clouds, stars-through-planets, baked blockiness/step-seams, polar desertification, city-light blobs, storms flashing on live-slider ticks (refreshParams was wiping storm state), biome sage-not-pine.
Carry-forward (unresolved / not-yet-built):
  - Ephemeral cloud/LOD hexagon artifact — user confirmed cloud-layer (matching cloud shadow), then said it vanished; could not reproduce. Needs seed + repro conditions. NO fix shipped.
  - Lightning never verified in a still frame (automation rAF throttle) — needs live-motion capture.
  - Biome-height decouple (bh from plateMacro, not baked vHeight) was applied on a WRONG diagnosis (thought hexagon was a biome seam) — decide whether to keep.
  - Sun/star, nebula, black-hole labs specced not built; ice/gas-giant material split; giant rings/moons features.
Next:
  - NEXT SESSION theme (user pre-announced): "a new set of adversarially checked skills to help us improve engine performance at close zoom levels and more." Await the skills, then apply to close-zoom perf.
--- END BLOCK ---

---


### 2026-07-21 — SaaS PLM prototype → centric-ui gap audit re-run; PR #1 refreshed for Olga's review

--- SESSION BLOCK ---
Date: 2026-07-21
Agent: Claude Opus 4.8 (1M context)
Machine: Work MacBook Pro
Surface: Cursor (Claude Code extension)
Project(s): Employer design-system migration (cpes-software/saas-plm-prototype → centric-ui)
  — deliverables live in the employer repo, NOT mirrored here (separation rule); this block
  records only the fact of the work + the PR reference.
Decisions:
  - Re-ran the FULL multi-agent gap audit (not a delta pass): Olga's shadcn/Radix migration
    invalidated the prior audit's "hand-rolled" premise, so every verdict was re-derived from
    current source on both repos rather than carried forward.
  - Report verification as "two independent adversarial passes; identical rung + difficulty on
    all carried units" instead of a confirmed/adjusted count — the count proved a sampling
    artifact (swung 8/19/6 → 17/16/0 across two passes while every unit's resolution + difficulty
    stayed identical). Captured as knowledge [[adversarial-verify-label-volatility]].
  - Updated PR #1 in place (rebased onto current main) to preserve Olga's review thread rather
    than opening a fresh PR. Committed as the Centric account; PR review by Olga, no self-merge.
  - Fixed a render bug pre-delivery: raw `<table>`/`<DataTable>` in the data broke the gap-map
    matrix (innerHTML) and would mis-render on GitHub — escaped injected fields + the markdown.
Pending resolved:
  - Employer DS-migration gap report re-run: done — plan + interactive gap map refreshed, new
    per-unit detail appendix added, PR #1 updated, replied to Olga's CHANGES_REQUESTED review.
Pending added:
  - Await Olga's re-review of saas-plm-prototype PR #1 before resuming the migration build.
  - Prototype repo left checked out on `docs/centric-ui-migration-plan` (not `main`) — switch back when convenient.
Next:
  - On Olga's sign-off: resume the DS migration build, quick-win reuses first (per the refreshed plan).
--- END BLOCK ---

---


### 2026-07-20 — centric-ui local-against-cloud-dev stood up; PRs #116/#117 landed; credential-scoping + chain-order contract fixes

--- SESSION BLOCK ---
Date: 2026-07-20
Agent: Claude Opus 4.8
Machine: Work MacBook Pro
Surface: Cursor
Project(s): Centric VMS Design System (centric-ui), Workspace Brain, saas-plm knowledge base
Artifacts:
  - `06-context/memory/feedback-credential-scoping.md` — Centric-laptop credential rule (05c997d)
  - `06-context/memory/reference-saas-plm-knowledge-discovery.md` + project-context entry (61251f9)
  - `08-knowledge/engineering/centric-ui-local-against-cloud-dev.md` — the three cloud-dev traps (c73418d)
  - Contract fix across 7 files: build-related now precedes build-registry (7239d16, 1752d03)
  - centric-ui PR #179 (OPEN) — dev-proxy cloud routing + env-example/API-key corrections
  - Cloned `saas-plm-analysis/knowledge-discovery` → `<Projects>/saas-plm-analysis/` (503MB, main)
Decisions:
  - Cloud dev over Docker Compose for now: Docker not installed and 5 prereqs missing (2 needing
    other people's tokens); cloud dev works today with one command. Revisit when the JFrog token is
    being requested anyway, or if backend _data_ needs reshaping (cloud dev is shared — don't).
  - centric-ui worktree `centric-ui-main` created on `main`; the figma branch was 826 files / 77
    commits stale, so reviewing UI from it would mislead.
  - #117 build tag set to 11.4.34 (not a copy of #116's 11.4.33) so the two bundles stay
    distinguishable in the UI header — validated once #116 squash-landed 11.4.33 on main.
  - Keycloak redirect-URI three-way disagreement (realm=3000, vite=8082, example=5173) documented
    in PR #179, deliberately NOT decided — belongs to whoever owns the VMS realm.
Pending added:
  - VMS realm owner to decide redirect URI: allow 8082, or change examples to 3000 (PR #179 item 3).
  - `workflow-service` has no cloud dev hostname (DNS 000, not 401) — BE must expose it or name it.
  - centric-ui PR #179 needs reviewers (Alex Myronov natural for the proxy half — extends his #160).
  - Two abandoned centric-ui SHAs (ec04737, 86651f0) carrying `hello@snds.design` remain reachable
    by direct URL until GitHub GC; purging needs a Support request (draft offered, not written).
  - SSH to github.com:22 timing out on this network all session — all pushes went over HTTPS.
    Fix if it persists: route Host github.com / github-work via ssh.github.com:443.
Pending resolved:
  - PRs #116 + #117 — conflicts resolved (buildInfo.ts build-tag only, both times) and both merged.
  - Employer design-system migration: backend access provisioned and now working end-to-end.
Project status changes:
  - Centric VMS Design System: blocked-on-backend-access → unblocked, local FE running against cloud dev.
Corrections worth remembering (agent self-audit):
  - Committed two merge commits to an employer repo as `hello@snds.design` by passing explicit
    `-c user.*` flags that overrode an already-correct repo-local config, then reported it as a
    footnote instead of fixing it immediately. Rewritten + force-pushed; rule recorded in
    [[feedback-credential-scoping]]. Workspace repo on this machine repointed to the `github-work`
    SSH alias + Centric identity.
  - Read a git diff backwards and confidently told Sean the header fix was on `main` when the
    reverse was true. Verify diff direction by reading both files, not by reasoning about `-`/`+`.
  - Twice reported `exit=$?` that was actually `tail`'s status, masking a real failure.
Next:
  - Assign reviewers on centric-ui PR #179; raise the redirect-URI question with the VMS realm owner.
  - Resume the DS migration build now that the backend is reachable — quick-win reuses first.
  - Optional: Docker Compose setup when the JFrog token is being requested for something else.
---


### 2026-07-11 — Legion: procedural-worlds Step 0 — star+planet physical data contract (PR #157 open)

--- SESSION BLOCK ---
Date: 2026-07-11
Agent: Claude Opus 4.8
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 13-legion
Artifacts:
  - Legion PR #157 (OPEN, awaiting owner — not self-merged) — branch feat/worlds-data-prep.
    Extends the GENERATED body records with the physical fields the star + planet renderers read,
    so feat/worlds-star and feat/worlds-planet never edit the same data file. Pure data, no rendering.
    STAR (StellarParams): spectralType, massSolar, radiusSolar, luminositySolar, tempK, ageGyr,
    activity — derived deterministically; real B−V drives tempK. PLANET (GenPlanet): type, massEarth,
    radiusEarth, insolation, isGasGiant, hasRings, per-body seed. tsc clean, 1364 vitest pass.
Decisions:
  - Independent RNG streams for the physical fields (seedKey|starphys, seedKey|planet|i) so the
    existing planet/belt layout is byte-unchanged (belts.test untouched, green).
  - Kept coarse teffK/lumSun (drive HZ/snow-line determinism) alongside render-facing
    tempK/luminositySolar — avoided a churny rename cascade; distinction documented in the interface.
  - Curated home stars (star-catalog.ts) left authoritative/untouched — only generated bodies filled.
Handoff: baton to feat/worlds-star (plan S1) — see SESSION-STATE Live handoff (2026-07-11).
Pending: PR #157 merge (owner). Do NOT branch feat/worlds-star or feat/worlds-planet until it lands
  on main (shared base for both parallel workstreams).
--- END BLOCK ---

---

### 2026-07-10 — Legion: tabbed settings + committed save-as-default persistence (PR #146 open)

--- SESSION BLOCK ---
Date: 2026-07-10
Agent: Claude Fable 5
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 13-legion
Artifacts:
  - Legion PR #146 (OPEN) — tabbed CONFIG panel (DISPLAY/KEYBOARD/CREDITS, typeface hidden) +
    dev write-back endpoint: Save now writes committed src/config/*.json defaults
Decisions:
  - Persistence model: code defaults -> committed JSON overlay (written by Save via dev endpoint)
    -> localStorage fallback. localStorage demoted; committed files are the durable save.
  - Root cause of "LAB save doesn't persist": seed was missing from the galaxy preset, so saved
    looks regenerated structurally different. Fixed (seed in snapshot/apply/revert).
Pending: (resolved 2026-07-10 — both PRs merged to main on Sean's go-ahead; main green 205/205)
--- END BLOCK ---

---

### 2026-07-10 — Legion: Sol texture provenance verified (PR #145 open)

--- SESSION BLOCK ---
Date: 2026-07-10
Agent: Claude Fable 5
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 13-legion
Artifacts:
  - Legion PR #145 (OPEN, awaiting merge) — data-sources.ts split into 3 texture entries + public/textures/sol/NOTICE.txt
Decisions:
  - Provenance method accepted: embedded PDS/XMP metadata + MD5 + pixel correlation vs candidate downloads.
  - 10 files = Solar System Scope CC BY 4.0 (commercial OK); 4 = USGS Voyager-Galileo mosaics (public domain);
    titan/phobos/deimos stay UNVERIFIED (candidates are NC-licensed) with replace-before-release guidance.
Pending:
  - Sean: merge PR #145 (self-merge was permission-gated this session).
  - Replace titan/phobos/deimos (USGS mosaics or procedural) before any public release.
--- END BLOCK ---

---

### 2026-07-09 — Legion: physical galaxy default + credits/positions/drift/system-focus epic (PRs #141–#144)

--- SESSION BLOCK ---
Date: 2026-07-09
Agent: Claude Fable 5
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 13-legion
Artifacts:
  - Legion PR #141 — physical galaxy = default disc (half-float gas blur) + trackpad zoom fix
  - Legion PR #142 — data-sources attribution registry + Settings CREDITS section
  - Legion PR #143 — 3,066 real HYG systems at true x-y-z + galactic drift on the sim clock
  - Legion PR #144 — system focus + lazy loading (Sol playable from the sector, load hidden in zoom)
  - 13-legion/SESSION-STATE.md — Live handoff block rewritten (July 9)
Decisions:
  - Licensing (extends decision-commercial-data-licensing): Gaia DR3 confirmed CC BY-NC 3.0 IGO —
    attribution alone is NOT sufficient for commercial use; recorded NOT SHIPPED in the in-app
    registry. HYG v3.8 (CC BY-SA 4.0) remains the shipped base.
  - Drift clock unified: disc shader + system markers share one galactic-time clock; LAB warp
    slider demoted to a preview offset.
Pending:
  - Sol planet textures have NO recorded provenance (flagged UNVERIFIED in the credits registry) —
    must be resolved before any public release.
  - Gaia-mary map UX (labels, region box, grid, course plotting) now unblocked — next Legion focus.
--- END BLOCK ---

---


### 2026-07-09 — Beacon coverage closed: enroll helper shipped, six repos beaconed, audit false-MISS fix

--- SESSION BLOCK ---
Date: 2026-07-09
Agent: Claude Fable 5
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 19-workspace-brain (final stretch of the fix-session thread) — beacon coverage + machine-layer hardening.
Artifacts:
  - 00-bootstrap/beacon-enroll.sh — new helper: one-command personal-repo beacon enrollment; mechanical personal/employer classification per the context-profile resolution order; --sweep/--apply/--commit; employer repos refused + recorded in beacon-repos.ignore.txt.
Decisions:
  - Beacon-paste split (Sean): claude.ai surfaces done + acked on Personal MBP; Cursor + Perplexity ride the Work MBP doctor-install session (ack state is per-machine, so nothing is lost).
  - Enrollment stays human-gated only for UNKNOWN classifications; personal/employer resolve mechanically by remote — the doctor's nag now names the helper command (the nag IS the memory aid).
  - Legion's beacon committed on its in-flight feature branch, deliberately unpushed (never publish Sean's WIP branch).
Pending resolved:
  - Curate beacon-repos.txt (six repos enrolled: Davinci/Legion/MediaSentinel/Nexus/SNDS/Zuora — all personal by remote; five pushed).
  - claude.ai half of the beacon-paste item (pasted + acked by Sean; doctor verified clean).
Next:
  - Legion beacon reaches GitHub when `fix/gas-volume-halffloat-banding` pushes (or ask Claude to cherry-pick onto main).
  - Work MBP doctor install (pending item) now also delivers beacon-enroll.sh via git.
--- END BLOCK ---

---

### 2026-07-09 — MediaSentinel: Phase 9 "The Librarian" built + deployed (9.0/9.1/9.1c), perf fences, music UI

--- SESSION BLOCK ---
Date: 2026-07-09
Agent: Claude Fable 5
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): MediaSentinel — Phase 9 "The Librarian" (plan → 9.0/9.1/9.1c built+deployed) + perf fences + music UI
Artifacts:
  - MediaSentinel repo (main, ~12 commits): docs/librarian-plan.md (Phase 9 plan + §15a operator briefs); librarian/ package (identity spine, resolve ladder, discography audit); metadata/ clients (MusicBrainz identity, AcoustID, iTunes, Deezer, Discogs, NetCache); perf throttle stack (container caps 8cpu/6g, proc.polite nice/ionice, worker caps, NDJSON streaming); music wall metrics + multi-disc merge + artist view + location-aware wall/list toggle; Apple-library sync (JXA exporter + launchd on this Mac + POST /api/apple-library) + diff-aware artwork backfill.
  - Signal-flow artifact: https://claude.ai/code/artifact/cda6cd6e-722e-4185-86e6-13202f9d4b85
Decisions:
  - Identity doctrine: evidence families A–E, tiers T0–T4, tags verified never trusted, missing data ≠ disagreement, entity only at ≥T3, T4 gated on 9.4 refute pass.
  - Streaming co-mingling: anchored artist matching (≥2 album anchors) + per-album MB arbitration; genres are soft flags.
  - Apple personal library: Mac-side export (no Apple auth); MusicKit user-token flow is the paid upgrade path; web-token bootstrap rejected (ToS/fragility).
  - Unraid host freeze root-caused (unfenced container + 366MB rich print_json); fences now structural.
Pending added:
  - Build unified priority work queue (POST /api/evaluate, preemption via file-unit granularity) then era-aware series identity (WLIIA Carey/Tyler era map + manual override) — briefs in librarian-plan §15a.
  - Wanted-list dedupe/kind filter; deploy-script readiness wait; 9.1b Discogs concordance + goldens; Newznab music searches.
Next:
  - New session: check resolve-tranche-1 + artwork backfill results on the box, then work queue → era map (session-start prompt provided in chat).
--- END BLOCK ---

### 2026-07-09 — Fix-session continuation: FX-15/16 done, spine files removed, acceptance test + harness re-run GREEN

--- SESSION BLOCK ---
Date: 2026-07-09
Agent: Claude Fable 5
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 19-workspace-brain — same-session continuation on Sean's go-aheads.
Artifacts:
  - workspace_validation-report_v2.0_2026-07-09.md — post-fix compare scorecard (both v1.0 FAILs → PASS by execution)
  - workspace_version-register_v1.1_2026-07-09.md — supersedes v1.0
Decisions:
  - 14-variable-icon-font-generator profile = centric-design (Sean: code-based but generates design assets).
  - Home-dir spine files removed on Sean's confirm (byte-identical copies retained in ~/.project-spine/exports/).
  - FX-16 resolved as option A: ABI line is the ritual block's first line (CLAUDE.md + brain.mdc).
  - Harness re-run right-sized: fresh headless Phases 0–1 + carried-forward PASSes, honesty strip says so.
Pending resolved:
  - FX-15 (standards externalized: preferences + davinci-ds-boilerplate + nexus-monorepo-playbook, indexed).
  - FX-16 (ritual ABI). Harness re-run. Live Phase-A acceptance test (GREEN — note: CLI auth is separate from Desktop; `claude login` was the missing step).
Next:
  - Sean: paste beacon into 4 chat surfaces + --ack-chat (steps given in-session); machine installs on Work MBP/Windows when at those machines.
  - Residuals R1–R3 in report v2.0 — none actionable now.
--- END BLOCK ---

---


### 2026-07-09 — Workspace fix session: FX-1..FX-14 applied (machine layer, dispatcher, triggers, standards, knowledge)

--- SESSION BLOCK ---
Date: 2026-07-09
Agent: Claude Fable 5
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): 19-workspace-brain (new standing home, FX-13) — applied validation findings FX-1..FX-14 per Sean's sign-off prompt; launched from the workspace ROOT; project dispatcher fired at boot (the fix prompt's first test, passed).
Artifacts:
  - (none in 05-artifacts — deliverables are the fix(FX-n) commit series 3729472..870d992 + audit-log per-FX outcomes)
Decisions:
  - ~/.claude/CLAUDE.md is now the doctor-managed beacon; the 12.6KB pre-beacon global standards backed up machine-locally, externalization = FX-15 (pending).
  - Workspace-work sessions get a standing project home: 07-projects/19-workspace-brain (git-tracked; framework #08 rule).
  - Single-source rule: dispatcher curated tables own cross-source routes; CLAUDE.md/workflow-patterns tables are illustrative mirrors.
  - Trigger-routes.md extraction deferred (authority just consolidated in dispatcher; don't churn twice in one day).
  - Bare `hooks` trigger deliberately NOT added to hooks-contract (React-hooks collision) — deviation from report FX-11 wording, per FX-3's own principle.
Pending added:
  - Machine-layer installs on Work MBPs + Windows (incl. one verified post-migration Windows session).
  - Validation-harness re-run to compare scorecards (pre-req: Claude Desktop re-login — OAuth 401 blocked the live headless acceptance test).
  - FX-15 externalize pre-beacon global design standards into the workspace.
  - FX-16 reconcile ritual-token ABI ([workspace: LOADED …]) with the CLAUDE.md ✓-ritual (in-workspace sessions otherwise log MISS).
  - FX-8 deferred half: tool-neutral trigger-routes.md extraction.
Pending resolved:
  - Run the workspace fix session (FX-1..FX-14) — all 14 committed or explicitly deferred; per-FX outcomes + shas in audit-log 2026-07-09 entry.
Project status changes:
  - 19-workspace-brain: (new) → Active.
Next:
  - Sean: re-login Claude Desktop (OAuth), confirm 14-variable-icon-font-generator profile (provisional centric-engineering), confirm spine-file relocation (~/CLAUDE.md + ~/AGENTS.md byte-identical to ~/.project-spine/exports/), then harness re-run.
--- END BLOCK ---

---


### 2026-07-09 — Workspace validation session: six-phase harness + adversarial pass

--- SESSION BLOCK ---
Date: 2026-07-09
Agent: Claude Fable 5
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): Workspace validation — structured six-phase test of hooks, context profiles, delivery playbooks, Proofboard standard. Launched from ~/Projects (workspace PARENT) — deliberately consequential: no workspace hook fired all session.
Artifacts:
  - 05-artifacts/active/workspace_validation-report_v1.0_2026-07-09.md — scorecard (boot FAIL · triggers FAIL · resolution PASS · audience PARTIAL · medium PARTIAL · Proofboard PASS · path PARTIAL), findings register P0×4/P1×9/P2×5, fix list FX-1..FX-14 (proposed only), honesty strip.
  - 05-artifacts/active/workspace_fix-session-prompt_v1.0_2026-07-09.md — Sean's sign-off prompt to apply FX-1..FX-14; launch from the workspace ROOT; Phase A = machine-layer doctor install.
  - 05-artifacts/active/workspace_session-lifecycle-flow_v1.0_2026-07-09.svg — manager-ready lifecycle flow (Phase 2 medium test; 4 defects caught by native-render check).
  - 05-artifacts/active/workspace_artifact-name-checker_v1.0 + v1.1_2026-07-09.html — Proofboard test artifact; v1.1 visual-first evidence pattern APPROVED as the standard.
  - 05-artifacts/active/workspace_version-register_v1.0_2026-07-09.md
Decisions:
  - Proofboard standard gains three Sean-approved amendments (codification = FX-9): illustrate-don't-narrate · two-read rule · fit-check step in the build procedure.
  - Live defects confirmed by execution: parent-dir launch = silent context loss (dist v2 built at 066edac but uninstalled on this machine); current dispatcher floods the 15-line hint cap and truncates KNOWLEDGE_HINTS; ritual "Last session" month-stale (SESSION BLOCK format unparsed — this entry carries a ### heading so the current parser can read it); framework #06 has no audit-class trigger carrier; HEAD moved mid-session (reconcile 066edac, 13:58) unnoticed until the adversarial pass.
  - Adversarial method validated: independent subagent beat the author — 4 material unconfessed findings (HEAD drift, current-tree truncation, skipped version register, incomplete path log).
  - Knowledge harvest deliberately deferred to the fix session (FX-11) to honor this session's propose-only contract.
Pending added:
  - Run the workspace fix session (FX-1..FX-14) — prompt at 05-artifacts/active/workspace_fix-session-prompt_v1.0_2026-07-09.md.
Next:
  - Fix session from the workspace root (Phase A first), then re-run the validation harness prompt and compare scorecards.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-07-15
Agent: Claude Opus 4.8 (1M context)
Machine: Work MacBook Pro
Surface: Cursor (Claude Code VS Code extension)
Project(s): Employer design-system migration (cpes-software) — prototype → design system
Decisions:
  - Directionality locked (Sean): the prototype is the spec only; all build work lands in the design system — reuse shipped components → extend → author net-new only if genuinely novel. Nothing is built in the prototype.
  - Migration is reuse-and-extend, not a rebuild (most of the prototype maps onto components engineering already ships; little is net-new).
  - Employer detail stays in the employer repo — this workspace log holds only a continuity pointer (separation rule); nothing employer-confidential is mirrored here.
Next:
  - Resume the migration build once backend access is provisioned; the full plan, deliverables, and current status live in the employer repo.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-07-09 (DORMANT SESSION CLOSED — work performed 2026-06-10 -> 06-11; the 02-centricPLM blocks below already continued this thread through July. Read those for current state; this block is the historical record of the founding audit/plan/Figma work.)
Agent: Claude Fable 5
Surface: Claude Code (Mac desktop app)
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Project(s): 05-C8-PLM / 17-data table — Dojo table audit -> TanStack parity -> migration plan -> Figma D0 state variants (Tables branch `Mvspja56GC0x6myay0b9FM`)
Artifacts: (since migrated to 05-artifacts/active/)
  - c8_dojo-table-feature-audit_v1.0_2026-06-10.md — 76 features / 16 groups + 10 activation mechanisms (XML view defs ~70%); 2,477 `<View xsi:type="Table">` across 47 module XMLs
  - c8_table-surface-traversal_v1.0_2026-06-10.md — per-module distribution (top 7 = 63%), surface-type breakdown, reproducible greps
  - c8_tanstack-parity-analysis_v1.0->v1.2 — v1.2 = 8-agent re-audit vs CDS 2.0.0-develop-80: 17 covered / 31 partial / 28 missing; 12 consolidated asks + verified OSS subcomponent matrix
  - c8_table-migration-plan_v1.0->v1.2 + c8_table-migration-dashboard_v1.0/v1.1 — design/eng split, 1-designer critical path, Gantt w/ design-needed-by milestones, Jira-ready tickets, item->ticket coverage matrix
  - Figma (branch): D0 proposal page (6 create-state cards + decisions + RAT-1 frames) · 6 State values (Error, Inline Edit - Error, Save Failed, Saving, Read-only, Skipped (Bulk)) propagated to 24 cell sets (~138 variants), incl. Sean's pattern adjustments (helper padding, helper-off on Read-only/Skipped, disabled bg)
Decisions:
  - CDS DataTable (TanStack v8) = settled migration target; `manual*` server-mode flags = highest-leverage CDS ask; XML view-def->ColumnDef adapter = the migration lever for 2,477 views
  - Create-vs-ratify split: 11 of D0's 18 "missing" cell states already render in CDS code -> RAT-1 ratify pass paired with pilot; only 6 states were draw-work
  - TableOld = behavioral spec, NOT source to port (dnd-kit 6.3.1 maintenance-only -> pragmatic-drag-and-drop); OSS verified: write-excel-file (exceljs frozen 2023), papaparse, Playwright page.pdf() server-side, Standard Schema validators; NO TanStack clipboard/fill ecosystem package exists — DS-owned build
  - Figma variants built the file's own way (nested library-instance switches: Text field Error/Error+Focus/Type=Read-only, Helper text Type=Error, 005 progress_activity + edit_off, color/background/disabled). Library gaps surfaced -> 003 asks: Error+Focus + Read-only equivalents on date/reference/enum field masters; Filled+isDisabled Text field combo
  - Layout-normalization pass REVERTED at Sean's direction: canvas geometry is authored content (rows not columns; variant spacing deliberately clears abs-positioned overflows; set widths encode decisions). Recovery = restore-from-main via branch-preserved GUIDs. Standing rule: snapshot x/y/w/h before ANY bulk geometry change; ask the organizing principle, never infer it
Pending added (as of this session's close — check newer blocks for supersession):
  - Branch review/merge of D0 proposal + 24-set rollout; Sean re-spaces the added variants himself
  - D0 delta remainder + token-binding verification on cell components; charts keep/kill gate pending SPK-E3 telemetry; Jira import draft from plan v1.2
Next:
  - None new — the cell-indicators and cell-system-marathon blocks below are the live continuation of this thread
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-07-09
Agent: Claude Opus 4.8
Surface: Claude Code (Mac desktop app)
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Project(s): c8-plm — Dojo data table → CDS DataTable migration (rollout strategy + code-grounded triage)
Artifacts (05-artifacts/active/, gitignored — referenced by name; filenames carry 2026-06-23 from the working turns):
  - c8_table-migration-dashboard_v1.2_2026-06-23.html — manager briefing: exec summary, wedge strategy, four-wave rollout, engineering readiness, FAQ (10 Q&A). Re-anchored ALL dates to a program start of the week of 7 Jul 2026 (+22d from v1.1's 06-15 anchor); Gantt rebuilt Jul–Nov + a rollout-waves lane. Extends (does not overwrite) the v1.1 dashboard.
  - c8_table-rollout-strategy_v1.0_2026-06-23.md — prose companion: wedge logic, four-wave rollout with named cohorts, A/B + quality-gate mechanism, interlock with the 12-asks plan, risks/caveats, DDR DS-2026-001, asks of leadership.
  - c8_table-footprint-scan_v1.0_2026-06-23.py — stdlib XML scanner over all 54 WebAccess module XMLs; scores every table view by gap-feature footprint → tier.
  - c8_table-footprint_v1.0_2026-06-23.csv — 2,591 views scored (tier, signals, read_only, pure_read, top7, file:line). Wave-1 worklist = filter tier=1, pure_read=True.
  - c8_table-footprint-summary_v1.0_2026-06-23.md — rollup.
Key findings (code-verified against ~/Projects/c8-plm/c8-full):
  - 1,521 of 2,591 table views (59%) are Tier-1 — read-only, no inline edit, no row CRUD, not switchboard/gallery/matrix → migrate on CDS-covered features alone. 1,388 are pure-read (no row actions); 928 Tier-1 views sit in the top-7 modules = the high-traffic A/B pool.
  - Per-view complexity drivers: row CRUD 907, inline edit 245, switchboard/gallery 117, matrix headers 116. Tier 2 = 828 (32%), Tier 3 = 242 (9%).
  - LOAD-BEARING: a single default toolbar is defined once at csi/table/Widget.js:409 (print, Export{Excel×3,PDF}, columns, gallery-toggle, charts, sort, filter, quickSearch, pageSize, suspend) and applies to EVERY table — 0 non-empty <Toolbar Plugins> and 0 pluginsOmit across all 2,591 views. So filter/export/charts are a converter-level capability + a scoping decision, NOT per-view blockers; the per-view tiers correctly order by data/interaction complexity.
Decisions:
  - DS-2026-001 — sequence the migration by structural footprint; lead with Tier-1 + a curated toolbar; defer full export/charts/filter-bar parity to a central toolbar workstream. Rationale: 59% of views are structurally trivial, the toolbar is uniform/central, the converter is the real lever (harden on low-risk surfaces), and the flag-based A/B + rollback is already proven by the shipped Bulk Edit consumer.
  - Never-overwrite honored: dashboard → v1.2 (v1.1 retained on file); strategy + scanner are new v1.0s.
Pending added:
  - Open offer: fold the real scan numbers into dashboard v1.2 (e.g. swap a metric to "1,521 ready day one (59%)" + add the default-toolbar insight) so the visual and the data agree.
  - Sample-verify the top Cohort-A/B picks in a running instance before locking the A/B — "feature-light" is XML-declared, not runtime-proven (flags/ACL can add behavior).
  - Separate audit for the DataSheet stack (50 views, csi/datasheet) — out of the table scanner's scope.
Next:
  - Await Sean's call on folding scan numbers into the dashboard; then verify the Cohort-A pilot shortlist (pure-read MemoryTables + small-module tables) live before the first A/B.
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-07-09 (session ran 2026-07-07 → 07-09; canvas/doc edits auto-committed at exit as 0cbfc3f/46d1166)
Agent: Claude Fable 5
Surface: Claude Code (Mac desktop app)
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Project(s): 02-centricPLM — C8 cell system marathon: drag-to-fill + fill-range, CDS keyboard docs, mode→physical migration (Align + Validation axes), header v2, Jabili validation treatment, CVD options, dense 24px study
Artifacts:
  - 07-projects/02-centricPLM/context/cell-indicators-pilot.md — 10 new dated blocks; THE session record (node ids, findings, open decisions)
  - 08-knowledge/design/figma-ds-surface-authoring.md — rule 16 (in-flow utility rows · hidden-content wrappers = default-OFF boolean · overlay geometry re-assert) + variables/modes mechanics
  - Interactive artifact (primary deliverable per Sean): https://claude.ai/code/artifact/f05e65c1-727d-4858-aac5-6df153cad62b — migration plan / 29-set matrix / alignment grid / playground
  - Figma Tables file: .cell/drag-to-fill + drag-to-fill-range sets; Align axis on 4 sets (+56 var); Validation axis pattern on single-line (63 var, Jabili treatment); cell/header (v2) 36 var + sticker sheet; Documentation page (DataTable keyboard doc, decision matrix); ~8 demo/evidence boards
Decisions:
  - Sean: modes-as-variants REJECTED for alignment and validation → physical variants; standing rule = recolor→mode · show/hide→boolean · structure/style/alignment→physical · type-fixed→static · 003-blocked→additive-only library ask
  - Sean: explicit default modes on every variant root, never Auto (mirrors to instances; healed a live checkbox left-align regression)
  - Sean: read-only = color-only (fontStyle is a dead channel in instances — 79 bindings purged); wrapper rule = any all-hidden-children frame carries a default-OFF boolean; header labels wrap max 3 lines then ellipsis
  - Jabili (via Sean): entry validation = form treatment as-is (TF Error/Error+Focus); display validation = pale status surface + 2px severity border; warning border = orange accent interim (no warning token — CDS-WIP interface/status/* exists, adopt later)
  - Vision-evaluation doctrine: severity mode alone rendered 0 pixels (boolean-gated) and Warning amber failed 3:1 — machine-vision permutation testing is now the verification bar; test-the-override before filing library asks (two "locked internals" walls broke under direct testing)
Pending added:
  - Validation rollout decisions (Sean): CVD redundancy option A/B/C; entry-error weight parity; Error+Focus severity-over-focus 003 ask; then axis rollout to ~25 sets (+~520 var; refmap 105 — prune?); Cell Value modes verdict outstanding
  - Re-run c8 legacy-indicator asset extraction (agent lost to process exit) → build before/after indicator boards per cell type
  - Dense 24px floors → 003 asks: TF wrapper structural trim, small checkbox box, Small chips + single-row truncation; target 24 vs 26/28 pending team
  - Housekeeping batch still open: KPI parked-frame instance check; Invalid-boolean → Validation-axis instance migration + collection deprecation after rollout
Next:
  - Sean reviews the artifact decision points → treatment sign-offs → scripted Validation-axis rollout; header v1→v2 instance migration plan; P3 Active-axis demotion after
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-07-09
Agent: Claude Fable 5
Surface: Claude Code (Mac desktop app)
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Project(s): 02-centricPLM — C8 data-table cell-indicator system (Figma branch `cell-indicators`; long-running session 2026-06-29 → 07-02, closed 07-09)
Artifacts:
  - 07-projects/02-centricPLM/context/cell-indicators-pilot.md — full pilot state: validation matrix, editability model, read-only system, worst-case demo (gitignored, on-disk)
  - 08-knowledge/engineering/figma-cli-authoring.md — §11 `use_figma` MCP as branch-safe fallback (committed via the 07-08 sweep)
  - 08-knowledge/design/figma-ds-surface-authoring.md — §7b clip-content-OFF standing rule, §7c indicator halo pattern (committed via the 07-08 sweep)
  - Figma (branch): 4-variant CVD corner set w/ halos · sticker board regrouped by grounding tiers + legend · `.cell/indicator-lock` + three-scope read-only demos · real-table + in-context Views demos w/ leading utility gutter · worst-case scattered-locks board (A locks / B tint-only)
Decisions:
  - All 11 indicators code-validated on 3 axes (model/rendered/usage) → tiers GROUNDED / ADD-VIZ / FUTURE; future-forward retained (Recent, AI); Inherited dropped (only expression-override exists = Computed "Overridden" struck-ƒx)
  - Computed OFF booleans, KPI (icon-status conflict), email/phone/link/barcode; ON text enums (AQL usage)
  - Read-only = lock + tint at MATCHED scope (cell / row / column-header), values stay full-contrast — replaces italic+muted (team noise concern); tooltips reason-differentiated via server AttributeEditability.Reason
  - Editability is two-tier (column-uniform + per-node) — per-cell locks within editable columns are real and common; hypothesis refuted
  - Row-lock lives in a leading utility-gutter column (flush-left tables have no outside gutter; precedent = Views toggle column)
  - Legibility = layered system: tooltip as primary teacher + contextual legend + hybrid dot→glyph-on-hover
  - Standing rules: clipsContent OFF by default everywhere; indicators on variable backgrounds get a white halo backing
Pending added:
  - Sean sign-offs: lock-vs-italic propagation to the 26 cell sets · enum-chip Computed keep/drop · worst-case density rule (always-lock / tint-only / density-adaptive)
  - Clean 005 icon board for the dot-vs-icon corner call (fix edit/refresh glyph fill; source a chat/comment glyph) · nested `Status` exposure parked until designers ask
Next:
  - On sign-off: propagate the lock read-only treatment (replace the `Cell Value` Read-only mode), componentize the utility gutter + `cell/header` `Locked` prop, then the icon board
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-07-09
Agent: Claude Fable 5
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): Workspace foundations — Audience & Evidence system (delivery playbooks + context profiles + Proofboard standard)
Artifacts:
  - 02-shared-references/delivery-playbooks/ — NEW 7-file standard: README (pre-delivery gate: context → audience → translation → medium), 00-context-profiles (context is king — declared profiles, resolution order, fail-safe), 01-audience-contract (forward test, jargon rule, three altitudes w/ caveats-at-top), 02–04 medium playbooks (diagrams/flows · data/charts · documents/specs; Media Sentinel HTML-page failure preserved as founding anti-example), 05-validation-harness (Proofboard: contract register, show-me evidence, sandbox, failure gallery, honesty strip).
  - 05-artifacts/active/workspace_validation-session-prompt_v1.0_2026-07-09.md — 6-phase validation test prompt with checkpoint/confirmation loops + adversarial path-walk (token-waste audit, trigger gaps, unexercised-path desk-check). Local only — 05-artifacts is gitignored; copy before use on another machine.
Decisions:
  - Context is king = layer zero of delivery: profiles are DECLARED facts (`personal-solo` / `centric-engineering` / `centric-design`, + `visibility: public` flag), never per-task guesses. Resolution: Sean's word → project declaration → repo remote → stop and ask; fail-safe = most restrictive. Citing rule: name the profile when acting on it.
  - Placement: shared-reference playbooks now; framework #11 later only if earned (3+ consumers rule). Enforcement wired into 8 surfaces: AGENTS.md core rules, CLAUDE.md (section + trigger rows), dispatcher TRIGGER_WORDS (16 entries), #06 pre-output gate (context & medium check fires FIRST, ahead of target-user), frameworks 00-README, workspace-ontology delivery vocabulary, SESSION-STATE template `Context profile` field, user-preferences pointer.
  - Proofboard = definition of done for code-heavy work ("Sean verified it without reading code"). Must render REAL tests (no hand-authored theater), carry a failure gallery + honesty strip; per-profile meaning: personal-solo → board IS the review; centric-engineering → board alongside (never instead of) engineer evidence.
  - Adversarial review as closing gate (Sean's directive): independent agent, 12 findings — 11 fixed, 1 accepted (`diagram` trigger noise). Headline lesson: first pass was "Claude-shaped, not workspace-shaped" — AGENTS.md (entry point for all other agents, whose handoff protocol instructs commit+push) now carries the profile rule and scopes commit/push to personal-solo repos only.
Pending added:
  - "Context is King — workspace foundation refinements" (top of Active) — generalize profile resolution to every session surface: ritual, hooks, all 8 SESSION-STATE files, memory routing, skill loading.
Next:
  - Sean runs the validation session prompt in a fresh session (phases 0–5 → scorecard); re-run after the backlog item lands to compare.
  - Populate `Context profile` in all 8 SESSION-STATE files + create a Media Sentinel project entry (until then, repo remote is the only mechanical resolver — fail-safe carries the rest).
  - Optional: extract the Proofboard build procedure from 05-validation-harness.md into a 03-skills skill.
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-07-08
Agent: Claude Fable 5
Surface: Claude Code (Mac desktop app)
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Project(s): Claude Workspace Infrastructure — post-mortem of the C8 cell-validation failure → trigger/dispatch layer rebuilt, foundational color/UX/a11y routing wired, self-healing added
Artifacts:
  - 06-context/audit-log.md — 2026-07-08 audit entry (14 findings: 4 P0 / 6 P1 / 4 P2; fixes + carry-forwards; resets the 72-day staleness)
  - .claude/hooks/dispatcher.py — hookEventName fix (null → payloads were SILENTLY dropped; whole context layer was dark); runtime trigger matching from skills.registry.json + _INDEX.md Triggers lines (word-boundary); foundational vocabulary (validation/warning/status color/contrast/a11y → foundations-first route); compact/resume re-orientation injection; stale-audit escalation (>2x threshold); once-per-session use_figma PreToolUse design-judgment gate; session-end registry auto-regen
  - .claude/settings.json — PreToolUse hook registered (matcher mcp__.*use_figma.*)
  - 01-frameworks/06-qa-operating-model.md — sixth operating default "System-context fidelity" + Accessibility check in the pre-output gate (judgment-framed, not prescriptive)
  - 03-skills — triggers: declared on ds-advisor / design-engineer / figma-canvas-designer / visual-qa-toolkit / a11y-visual / uid-color-for-ui; narrowed sec-supply-chain `token` + sec-authn-authz `session`; infod-encoding-theory +found-color prereq; registry regenerated (246 skills, --check green)
  - 09-tools/validate-workspace.py — new KNOWLEDGE COVERAGE check; _INDEX.md research section indexed (5 entries); `figma-plugin-patterns 2.md` conflict copy archived w/ ARCHIVE-LOG provenance
  - 08-knowledge/engineering/claude-code-hooks-contract.md — NEW: hook payload contract gotchas (hookEventName, PreToolUse deny-as-injection, SessionStart source)
  - 02-shared-references/ds-agents-binding.md + CLAUDE.md + 3 knowledge docs — system-fidelity rule mirrored; stale claims fixed (skills-manifest, handle_user_prompt_submit, 08-tools, "mirrors TRIGGER_WORDS", "loads the skill registry")
Decisions:
  - Root cause of the cell-validation failure: every carrier of the foundations was advisory, stale, empty, or dropped — dispatcher emitted hookEventName:null (harness silently drops the payload), trigger tables frozen vs registry/_INDEX, zero triggers on applied design skills, no gate at use_figma. Fixed at all four layers; the exact failing prompt now routes to the foundations chain (verified by replay).
  - Foundations are DS-independent (Sean): baseline = design-foundations → found-color → a11y-visual → uid-color-for-ui, loaded BEFORE any system-specific rules; [[radix-derived-color-system]] is a system-specific application layer — scoped with a note, never generalized to non-Radix systems (e.g. C8).
  - System-context fidelity codified (framework #06 default 6 + ds-agents-binding + gate): resolve within the target DS's own tokens/DESIGN.md/libraries; token gaps → backlog while the prompt's problem still gets solved now; a11y compliance is never deferred (per lead-accessibility-architect).
  - Gates prompt judgment, not rules (Sean correction): no prescriptive palette rules — full-color full-bleed surfaces with foreground text/icons are legitimate when the implementation holds up; the non-negotiable is VERIFICATION (APCA/WCAG pairing checks, CVD redundancy). Worked examples are emblematic, not rulesets.
  - APCA guidance is a deliberate TIER, not a contradiction (Sean): a11y-visual = accessibility floor (bare minimum) · design-engineer table = working target ("happy middle") · radix entry = Radix-scale-specific (the 12-step scale is tuned to reach it; Radix-generated palettes inherit it). Cross-linked tier notes in all three files.
Pending added:
  - C8/CDS semantic status-token gap (warning tint/stroke; orange accent border as documented interim) — flesh out status/context semantic tokens, raise as CDS ask
  - 2026-07-08 audit carry-forwards (b)–(f): remaining a11y-skill triggers decision, CVD prevalence alignment, artifact-registry line-number tables, doctor conflict-copy sweep, research/research double-nesting
Pending resolved:
  - Workspace audit staleness (72 days) — audit-log entry 2026-07-08; carry-forward (a) APCA floors resolved per Sean's tiering
Next:
  - Watch the next real design session for gate + trigger behavior in the wild (the resume re-orientation already fired live this session)
  - Decide carry-forward (b): frontmatter triggers for ux-accessibility / fe-accessibility / visual-qa-accessibility / lead-accessibility-architect / gd-color-theory / infod-encoding-theory (deferred to avoid over-firing)
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-07-07
Agent: Claude Fable 5
Surface: Claude Code (Mac desktop app)
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Project(s): Centric VMS Design System — ds-docs security dependency update + parked changelog work shipped as PRs
Artifacts:
  - ds-docs PR #2 (chore/deps-security) — next 16.2.4→16.2.10 (clears all 13 GHSAs incl. 8.6 SSRF + 8.1 middleware bypass), eslint-config-next lockstep, overrides.next.postcss ^8.5.10, transitive audit fixes. npm audit 0 vulns; lint/types/build green.
  - ds-docs PR #3 (feat/changelog-hub) — the parked changelog system (hub rows + native-dialog article view, feed.json/llms.txt API routes, notification opt-in, sidebar indicator) + PageHero/KeyFacts/UseCases blocks + ~40-page content sweep. 6 CI errors + a useSearchParams prerender failure fixed forward; verified in-browser against the prod build (dialog open/close/deep-link, API url field, zero console errors).
Decisions:
  - next 16.2.10 (latest 16.2.x) still hard-pins nested postcss 8.4.31 (GHSA-qx2v-qp2m-jg93) → npm `overrides` is the only clean fix; REMOVE the override when next bumps its pin. Quirk: overrides don't retro-apply to existing lockfile entries — delete the nested package-lock entry + node_modules copy, then reinstall.
  - Fixed the parked changelog WIP forward to green rather than pushing a red PR; fixes follow repo idiom (useSyncExternalStore over setState-in-effect, Suspense-scoped useSearchParams so /docs/changelog statically prerenders).
  - Both PRs stacked on chore/license-ci (#1) because it carries the ESLint-9 pin. ds-docs CI only triggers on PRs targeting main → checks appear once #1 merges and GitHub auto-retargets. Merge order: #1 → #2 → #3.
Pending added:
  - ds-docs PR #3 ships 28 hardcoded localhost:6006 Storybook links (PageHero chips + home page) — swap when NEXT_PUBLIC_STORYBOOK_URL + deployment land (folded into the existing deployment pending item).
Next:
  - Sean assigns reviewers on ds-docs #2 + #3; merge #1 first.
  - After #1 merges: mark `lint, types, build` required status check (existing pending item), then CODEOWNERS + deployment todos.
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-07-06
Agent: Claude Fable 5
Surface: Claude Code (Mac desktop app)
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Project(s): 02-centricPLM (C8-99959 floating toolbar) · workspace bootstrap v2
Artifacts:
  - workspace-bootstrap-durability-plan_v2.0_2026-07-06.md — red-teamed layered bootstrap plan (05-artifacts, local-only)
  - floating-toolbar_ticket-drafts_v1.1_2026-07-06.md — POSTED: C8-99959 comment 3565642 · CDS-1247 comment 3565643 · CDS-1388 filed + linked (Relates → CDS-1247)
  - Figma "Floating Toolbar — Responsive Collapse" board (toolbar file, node 3543-69658) — bug repro, 4-state collapse ladder on real CDS components, GTIN empty states A/B, FILL-overlap fix
Decisions:
  - Bootstrap v2 SHIPPED, all phases: deterministic layers L1–L4 + SessionEnd audit + launchd doctor (4h+login); ritual token frozen ABI; Cursor sessionStart gate PASSED (user-global ~/.cursor/hooks.json confirmed); snds plugin 0.3.0 ships the hook. See [[decision-bootstrap-v2-guarantee]].
  - C8-99959 design decision posted: bar always fits its owning pane; anchor-pinned collapse ladder (Roomy/Medium/Narrow/Floor); pane-measured breakpoints; expanded surfaces on the escape layer; slot contract {full, compact, priority, minWidth} → CDS-1247 asks.
  - Figma FILL-deficit standing rule: FILL absorbs surplus never deficit; explicit minWidth on every FILL region (library-side — minWidth is NOT overridable on instance children); fold content first, frame follows → figma-ds-surface-authoring rule 15.
Pending added:
  - Paste BEACON.md into 4 chat surfaces, then workspace-doctor --ack-chat
  - Curate 00-bootstrap/dist/beacon-repos.txt (candidates: design-system, open-design)
Next:
  - Restart Claude Code to activate snds plugin 0.3.0 hook layer
  - Watch ~/.claude/ws-state/audit.log for MISS lines over the first week
  - Follow up CDS-1247 asks + CDS-1388 with the CDS team
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-06-30
Agent: Claude Opus 4.8
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): Workspace foundations — framework migration (#10) + brain /optimize audit
Artifacts:
  - 01-frameworks/10-perception-integrity.md — NEW top-level framework #10 "Perception Integrity": cross-cutting native-resolution precondition to ALL visual evaluation (design QA, game/3D, shaders, photography, data-viz). Principle here; method stays in the native-visual-eval skill.
Decisions:
  - Promoted perception integrity from Last-Mile Craft §2.5 to standalone framework #10 (it governs all visual work, not just design finishing). Named "Perception Integrity" — principle in framework, method in native-visual-eval skill.
  - Framework set is now ten (01–10): nine cross-domain operating lenses + #09 the design-domain hub. Embedded copies (#05 §2.5, #06 Resolution check + reference protocol, README #05 bullet) slimmed to pointers; #05/#06 kept reading-complete.
  - Workspace-wide framework-count enumerations updated to ten (00-README full pass, _FRAMEWORKS, _HOME, CLAUDE.md, BOOTSTRAP, brain.mdc); CLAUDE.md + brain.mdc also gained the previously-missing #09.
  - /framework-check expanded 5→10 (six core lenses always-run; situational lenses 07–10 gated by domain) — autonomous scope call, flagged for Sean to confirm.
Pending resolved:
  - Build visual-qa-toolkit skill — found already built + registered (2026-06-30 /optimize); docs flipped from "being built" to built.
Other changes:
  - /optimize full audit (first since 2026-04-27): 9 findings (P0 1 · P1 4 · P2 4), 7 fixed, logged to audit-log.md. P0 = validate-workspace was RED (memory file unlisted in MEMORY.md) → fixed, all three validators green.
  - native-visual-eval + lead-visual-qa surfaced in _SKILLS.md Visual QA cluster; _HOME skill count 60+→280+; new-project default frameworks five→ten.
Next:
  - Confirm /framework-check 5→10 gating model matches intent.
  - Refresh the opt-out optimize/SKILL.md stale "5 framework files (01–05)" read-list next time that skill is edited.
Deferred push:
  - 3 local commits (764ac03, 25509d0, + this session) NOT pushed — origin/main diverged with a1c1925 (Work MacBook Pro "externalize local memory to workspace"). Sean to handle the merge. True conflict set (5 files): session-log.md, MEMORY.md, project-context.md (additive — keep both) + CLAUDE.md, 01-frameworks/05-last-mile-craft-framework.md (both edited content — review). Suggested: `git pull --no-rebase`, resolve keeping both sides for the additive files, re-run the 3 validators, push.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-06-30
Agent: Claude Opus 4.8
Surface: Claude Code (Mac desktop app)
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Project(s):
  - Workspace contribution — migrated ALL durable content out of Claude Code's local/private memory into the portable workspace, and installed a standing "externalize everything" rule.
Decisions:
  - Standing directive (set by Sean): keep NOTHING durable in any agent's private memory; everything routes to the workspace (or the platform `Projects` dir for repos/working files). The only internal memory is a pointer back. Rationale: `06-context/memory/decision-externalize-everything-to-workspace.md`.
  - Cross-surface persistence via the universal contract: encoded as an AGENTS.md Core rule + ontology routing row + llms.txt + CLAUDE.md, so Claude Code / Chat / Design + any future agent inherit it.
  - Routing per the workspace-ontology map; consolidation = merge into existing knowledge entries where they fit; the two Centric efforts → `07-projects/02-centricPLM/context/`.
Artifacts (new):
  - `08-knowledge/design/figma-ds-surface-authoring.md` — DS Figma surface authoring conventions (surface/overlay rules + build-from-real-components + transliteration + clip-content).
  - `08-knowledge/engineering/figma-cli-authoring.md` — figma-cli Yolo/CDP connect / branch-target / author.
  - `06-context/memory/decision-externalize-everything-to-workspace.md` + `decision-component-pattern-framework-system.md`.
  - `07-projects/02-centricPLM/context/{cell-indicators-pilot,toolbar-context-architecture}.md` (project-local, gitignored).
Artifacts (extended):
  - knowledge: `radix-derived-color-system` (§6 role→step→use-class), `figma-plugin-patterns` (§15–17 MS-icon/section-coords/headless-MCP); frameworks #05 (§3a full-result high-res review + recursive-before-presenting QA) + #02 (control placement by scope of effect); `04-preferences` (side-chat handback); `AGENTS.md`/`CLAUDE.md`/`llms.txt`/`workspace-ontology.md` (externalize rule); knowledge `_INDEX.md` + memory `MEMORY.md` indices.
Migration:
  - 19 local memories relocated (17 + 2 a concurrent session added mid-task); "Drive is dead" memory retired (already covered by `decision-portable-workspace-refactor` + `fact-workspace-repos`). Local `.claude` memory reduced to one pointer (`externalize-to-workspace.md`). Link validator green (246 skills, 0 warnings).
Next:
  - A concurrent session was active in the same memory dir — if it writes more local memories, re-run the externalize routing for those.
  - `00-bootstrap/setup/README.md` had an orphaned (non-this-session) change left uncommitted for Sean to reconcile; the 2026-06-22 figma-repo-sync-plugin block below was previously uncommitted and is included here to preserve it.
--- END BLOCK ---
--- SESSION BLOCK ---
Date: 2026-06-22
Agent: Claude Opus 4.8
Surface: Claude Code (Mac desktop app)
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Project(s):
  - Centric VMS Design System — centric-ui Figma library ("Centric SaaS PLM — Design System", fileKey o6o1ZuGHxDow2vHLuYXT6X). Multi-area tweaks across Components + Base UI Additions (+ Features/Layout/Cover). All work is in Figma, not workspace files.
Artifacts (Figma):
  - Typography: new Body + UI style categories + paragraph-spacing; `Foundations / Semantics / Typography Roles` collection (96 role tokens); 21 variable-bound text styles (every property incl. numeric fontWeight + paragraphSpacing → role → semantic → primitive); remapped ~1,117 text nodes file-wide (Material Symbols glyphs correctly excluded).
  - Token binding: comprehensive — every real spacing/gap/radius/border value across ALL pages + instances (incl. the new slots + demo content); added border-width-3, line-height (xtight/xloose/2xloose), paragraph-spacing tokens. Colors/stroke-weights already ~100% bound (per-side strokeWeight verified).
  - Canon (8): Card footer slot→hug; Collapsible trigger→fill; Scroll Area viewport→SLOT; Badge mode-first (Size/Shape→modes, states physical); Avatar/Badge status→modes (8→2 variants); Sidebar Menu Button +Focus; Tabs TabsList→slot + Trigger states (10 variants); Form Field label/message boolean visibility toggles + 14 feature/layout instance rewires.
  - Additions: 8 slot refactors (Menubar/NavMenu/ToggleGroup/Radio/Breadcrumb/Accordion/Carousel/Drawer-existing); Drawer-Top padding; Date Picker (popover Left&Right + nested-Calendar stroke hidden + slot padding); Combobox (Left&Right + items FILL); Calendar Day Position mode (range rounding); NavMenu Trigger +Focus / Link +Focused; Slider thumb fill fix + _Slider/Thumb subcomponent (10 variants) NOW CONSUMED by the Slider; _Avatar/Badge icon→INSTANCE_SWAP (per-status glyphs + preferred values).
  - Fixes: Avatar—Sizes duplicate-mode bug (now md/sm/lg, correct values, 0 instances affected); canvas overlap cleanup.
  - [Claude memory, ~/.claude] ds-figma-surface-conventions.md Rule 14 + MEMORY.md index — FLOATING elements absolute @ logical spot + constraints, host sized to its logical element, clipsContent off → never inflate host bbox (even boolean-toggled; surfaced by the slider-thumb value tooltip).
Decisions:
  - Mode-first variant architecture confirmed (color/size/status → modes; presence → booleans; structure → physical variants).
  - Two text categories: UI (non-wrapping control text, Regular+Medium) vs Body (wrapping, Regular+Strong, paragraph-spacing). Default body = 14.
  - Floating elements ALWAYS absolutely positioned with constraints (durable rule saved to memory).
  - Off-scale one-offs left as documented exceptions: radius-10 (Avatar shape), spacing-3 (Features), Cover gaps 89/104, Avatar "AB" 21px, stat "350" 44px, pre-existing _Calendar/Day↔Calendar 8px overlap.
Pending added:
  - PUBLISH the centric-ui library — Sean's manual Figma action (Assets panel → Publish; the Plugin API can't publish). Consuming files then pick up the new text styles, Typography Roles + mode collections, border-width-3/paragraph-spacing tokens, and _Slider/Thumb.
  - Optional polish: relocate _Slider/Thumb into the Slider section; resolve the pre-existing _Calendar/Day↔Calendar 8px overlap (needs a category relayout).
Next:
  - Sean publishes the library.
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-06-22
Agent: Claude Opus 4.8
Surface: Claude Code (Mac desktop app)
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Project(s):
  - 09-figma-repo-sync-plugin — engine pass executed regen-in-the-loop (B2 tokenization + B1 Type→booleans).
Decisions:
  - Regen-in-the-loop (Option A): implement a slice → Sean regens in Figma + confirms → next slice. Used throughout B2 + B1.
  - 7 B1 decisions locked (icon-only fold-into-master, prop names, fixed padding, badge gating, cornerRadius-9999 auto, avatar -8 sanctioned, spec grid omit).
  - S6 (square icon render) DEFERRED — Figma can't bind width per-mode-conditionally (square icon cells force FIXED width → clip text); follow-up = separate icon-button or padding-tune.
Artifacts (PRs on cpes-software/centric-ui, stacked, no self-merge):
  - PR #122 B2 tokenization (transparent token bind + zero→space-0 + recursive geometry-binding pass `bindGeometryRecursively`). Verified. Build 11.4.23.
  - PR #124 B1 Type→booleans — Button + Badge now State-only ComponentSets with boolean icon-presence props; iconNode + 4-clones deleted; State expansion kept. Net −287 lines. Verified (both regens). Build 11.4.29.
  - engine-pass-plan.md (NEW) — code-grounded 3-track plan.
Key findings/fixes:
  - B2 first cut was patchy (only applyFrameStyling bound; 131 literal sites) → fixed with a recursive post-assembly geometry pass (binds equal-valued tokens → render-safe).
  - B1 boolean-prop regression: slim block deleted the "Leading content"/"Trailing content" props the hasIconAxis block creates → fixed (removed the carried-over Type-era deletes).
  - False DIRTY-START on State-only sets (legitimate State=Default base miscounted) → fixed.
  - The 7,952 "get undefined" log lines are Figma-internal LoAF perf instrumentation, not plugin errors.
Pending added:
  - C lint gate (last engine-pass track); S6 square-icon follow-up.
Next:
  - C lint gate (passive scanner → blocking + convention validators). Then S6 follow-up + the deferred items.
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-06-22
Agent: Claude Opus 4.8
Surface: Claude Code (Mac desktop app)
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Project(s):
  - 09-figma-repo-sync-plugin — branch-staleness investigation → PIVOT to `main` as the base.
Decisions:
  - Investigated catching `feat/radix-color-system` up to `main`. Dry-run merge = 22 conflicts (plugin engine auto-merged clean), but discovered the team ALREADY re-landed the radix work onto `main` via merged consolidate PRs (#82 design-tokens, #83 generator-scripts, #84 figma-plugin). `main` is fresh: plugin @ 11.4.18 + radix --sem- tokens + tsconfig/eslint plugin-excludes.
  - Therefore `feat/radix-color-system` is a SUPERSEDED 8-week-stale mega-branch. ABANDONED the catch-up merge (threw away the worktree); work moves to `main`.
Artifacts:
  - Closed PR #120 (tsconfig exclude) — redundant; main already has it (+eslint ignore). Deleted its branch.
  - Rebased the 4 foundational PRs onto `main` + re-targeted bases: #116 transparent (→main), #117 shared-plugin-data (→#116 stacked), #118 Badge size/shape (→main), #119 Alert (→main). All force-pushed. Plugin files were byte-identical main↔branch (clean rebase); Badge layered onto main's cds-token badge (token-agnostic); badge/alert eslint+prettier clean.
  - Removed throwaway worktree + dead `merge/radix-catchup-main` branch.
Key findings:
  - main reintroduced ~150 cds- refs in new code the branch's codemod never saw → cds→semantic usage migration is INCOMPLETE on main (separate follow-up codemod).
  - `caution` is still an OPEN team PR (#87 → main); main lacks --sem-caution + Badge caution until it merges (soft dep for Alert/Badge caution).
Pending resolved:
  - "Catch up with main" — resolved by pivoting (main is already current; no painful merge needed).
Project status changes:
  - 09-figma-repo-sync-plugin base: `feat/radix-color-system` (dead) → `main` (fresh). 4 PRs rebased; #120 closed.
Next:
  - Quick wins on main (ScrollArea placed=0; mode-first header comment). Then Type→booleans lever + tokenization sweep + lint gate as one componentGenerator.ts pass. Watch #87 (caution) for the Alert/Badge caution dependency.
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-06-22
Agent: Claude Opus 4.8
Surface: Claude Code (Mac desktop app)
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Project(s):
  - 09-figma-repo-sync-plugin — foundational fixes EXECUTED + opened as PRs (centric-ui repo).
Decisions (locked w/ Sean):
  - migration=hard-break+re-export · namespace=figmaReposync · Base-UI scope=Alert full + 22 phased · Badge data-chip=4px (rounded-sm, tokenized) · DESIGN.md=fresh + section in AGENTS.md · diagnostics flip=after ScrollArea+idempotency.
Artifacts (4 PRs on cpes-software/centric-ui, base feat/radix-color-system; NO self-merge):
  - PR #116 feat/figma-transparent-token — Figma-supplied `transparent` base primitive (sync-palette inject + genRGBA alpha fix). Build 11.4.19.
  - PR #117 feat/figma-shared-plugin-data (stacked on #116) — foundation identity → shared `figmaReposync` (6 sites, shared-first read); align+commit 2 MCP seed scripts (dsb→figmaReposync, leaf→token-name, RUN_ID→SEED_RUN_ID env); seed:export/seed:build; scripts/README. Build 11.4.20.
  - PR #118 feat/ui-badge-data-chip — Badge size(sm)+shape(rounded) axes (additive).
  - PR #119 feat/ui-alert-component — alert.tsx (Base-UI div+cva, soft-tint incl. caution).
Key correction (verified in code):
  - Mode-first lever is NARROW: Button/Badge intent/size already MODES, State correctly PHYSICAL; ONLY Type (icon presence) is wrongly physical → B1 = Type→booleans (keep State physical). Reconciler's "rip out physical variants" was an over-reach.
  - Forward-compat design: foundational fixes deliberately avoid componentGenerator.ts so the later Type→booleans + tokenization sweep + lint gate land in ONE engine pass.
Verification:
  - Plugin PRs (#116/#117): plugin `npm run check` + 468/468 tests + build. App PRs (#118/#119): eslint + prettier clean, file-level type-clean.
Pending added:
  - App `tsconfig.json` has no `exclude` → `tsc` swallows the plugin's .ts (~977 figma/Variable errors). Spawned a background task to add `exclude: ["figma-repo-sync-plugin"]`.
Next:
  - Quick wins (ScrollArea placed=0 fix; correct the mode-first header comment). Then plan/execute the Type→booleans lever (B1) + tokenization sweep (B2) + lint gate (C) as one engine pass. The big feat/radix-color-system→main PR is Sean's call.
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-06-22
Agent: Claude Opus 4.8
Surface: Claude Code (Mac desktop app)
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Project(s):
  - 09-figma-repo-sync-plugin — finalization planning (code-grounded).
Artifacts:
  - 07-projects/09-figma-repo-sync-plugin/next-steps-plan.md — NEW. Grounded next-steps plan + status table for closing the gap between the hand-built gold Figma library and what the plugin generates. Produced by a 6-reader code audit + reconciler against the ACTUAL code (Build 11.4.18), not the stale docs (11.4.10 era).
  - 07-projects/09-figma-repo-sync-plugin/SESSION-STATE.md — rewritten atomically to the current baseline (was 2026-06-03 / 11.4.x split-brain saga).
Decisions:
  - Plan finalization off code ground-truth, not docs: a workflow fanned 6 Explore readers across foundations.ts / componentGenerator.ts / componentVariables.ts / centric-ui ui/ / Code Connect / SESSION-STATE, then a reconciler sequenced the work.
  - Execution order set with Sean: (1) update project state → (2) lock 6 gating decisions → (3) bottom-up foundational/scaffold fixes (forward-compatible & unobtrusive to the later generation rework) → (4) quick wins → (5) plan the Button/Badge mode-first lever.
Key findings (corrections to the docs):
  - Convergence is HALF-BUILT but DIVERGENT: 2 untracked MCP-seed scripts use a 'dsb' shared-data namespace; foundations.ts uses private keys; target 'figmaReposync' exists in neither.
  - Button + Badge are the LEAST mode-first components (still physical variants via combineAsVariants + expandSetWithStateAxis), despite the generator header claiming mode-first. This is the biggest lever.
  - Total tokenization ~70–80% (raw literals remain; 'transparent' token missing). Lint gate is passive (never blocks); zero runtime convention validators.
  - Codebase: Button+caution done; Badge needs size/shape; alert.tsx absent; all 23 Base-UI additions missing. Code Connect: zero infra. centric-ui/AGENTS.md is generic, not a DS binding; no DESIGN.md.
Pending resolved:
  - SESSION-STATE branch-404 blocker confirmed RESOLVED (now feat/radix-color-system, pushed, 0 ahead).
Pending added:
  - 6 gating decisions to lock (migration policy / namespace / Base-UI scope / Badge radius / DESIGN.md provenance / diagnostics-flip timing).
Project status changes:
  - 09-figma-repo-sync-plugin: stale-doc baseline → code-grounded plan; SESSION-STATE current as of Build 11.4.18.
Next:
  - Lock the 6 decisions, then start the bottom-up foundational fixes (convergence/scaffold), planned to keep the later generation-pathway rework unobtrusive.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-06-18
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app)
Project(s):
  - Component & Pattern Framework system (workspace contribution + Centric C8 PLM example).
Artifacts:
  - 01-frameworks/09-component-and-pattern-framework.md — NEW top-level framework (#09): universal 18-facet component schema, 9-category taxonomy, decision trees, compose-together model, cross-cutting laws (with citable rationale), naming divergence, lineages, AI-legible layer (§11) + A2UI (§11a), DESIGN.md protocol + gap-detection/self-prompting (§12a), playbooks, operating model, resource canon.
  - 03-skills/ux-component-library/ — evolved skill (SKILL.md → spec_version 2.1, framework pointer, delivery-system map, new working modes) + 3 references: component-authoring.md (components/props/states/examples as data), tokens-and-naming.md (taxonomy grammar + purposeful naming), ai-ready-design-systems.md (AI-ready checklist · DESIGN.md authoring · A2UI).
  - 02-shared-references/ds-agents-binding.md — reusable AGENTS.md binding (routing + always-on rules + trust levels).
  - 02-shared-references/a2ui/ — canonical-catalog.json (29-component A2UI catalog projecting the taxonomy; JSON valid, union resolves) + README.md (full 62→A2UI mapping: ~17 basic / ~16 added / ~17 composed / ~12 gaps; DESIGN.md→CSS-var theming seam).
  - 00-README.md + _FRAMEWORKS.md — indexed framework #09; brought the stale MOC current (7→9). skills.registry.json regenerated.
  - [outside workspace, local only] c8-plm/DESIGN.md — real C8 visual-identity from CDS tokens (lints 0 errors); c8-plm/AGENTS.md — tailored C8 binding.
Decisions:
  - Five-layer DS context system (framework hub + skill + ux-components MCP + DESIGN.md + AGENTS.md), organized by Wolosin's intent model. DESIGN.md stays LEAN (visual identity only); component depth on demand via MCP — the configuration Atlassian's field test found beats a monolithic DESIGN.md.
  - Evolve ux-component-library rather than add a new skill; C8 PLM as the worked DESIGN.md example from real tokens; A2UI = complementary runtime layer (payload on A2A/MCP) this system supplies the Catalog + intent + tokens to.
Pending resolved:
  - Advances "Add framework-layer pointers to key skills" (ux-component-library now references framework #09).
Next:
  - Restart Claude Code (or reinstall snds@snds-local) to load ux-component-library v2.1 with the new references live in the plugin cache.
  - Optional: validate the A2UI catalog with A2UI's conformance tooling; build a CDS renderer mapping catalog variants → --sem-* tokens; A/B-evaluate a C8 screen.
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-06-17
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app)
Project(s):
  - Workspace infrastructure — Google Drive decommission cleanup (not a 07-projects project).
Artifacts:
  - Scrubbed stale Google Drive references from active docs (workspace-infrastructure.md migration banner + git-sync rewrite; project-context, 00-obsidian & 18-bootstrap SESSION-STATEs, visual-qa README, skills-vs-slash, .gitignore). Affirmations, historical record, and _archive left intact.
  - Repo rename legacy `claude-workspace-system` → canonical `snds/workspace` in active setup scripts (bootstrap.sh/.ps1, setup.py), 00-obsidian README/SESSION-STATE, project-context, 18-bootstrap SESSION-STATE. (Live remote was already snds/workspace.)
  - Removed Desktop Commander refs → filesystem MCP / native: _session-state-template, contract docs (CLAUDE.md, llms.txt, BOOTSTRAP.md, 09-tools README + build-registry.py, workspace-bootstrap SKILL.md, last-mile-craft), 6 project SESSION-STATE tooling lines.
  - dispatcher.py: legacy gitdir-store default name → workspace. .claude/settings.local.json (machine-local): stripped 29 stale legacy-gitdir/Drive permission grants. Removed stale snds-local 0.1.0 plugin cache (Drive-triggering workspace-bootstrap remnant; 0.2.0 install is clean).
Decisions:
  - Google Drive fully decommissioned as the workspace; the git checkout is the source of truth, git is the sync layer, Obsidian reads the vault. Agent memory updated (workspace-no-longer-on-gdrive). Kept historical / archive / struck-through mentions as the migration paper trail.
Next:
  - If `anthropic-skills:*` skills still surface in a future session, restart Claude Code (regenerate via 08-tools/build-local-skill-plugin.py + reinstall if needed) — phantom from the removed cache.

---

--- SESSION BLOCK ---
Date: 2026-06-16
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app)
Project(s):
  - Obsidian vault setup (workspace tooling — not a 07-projects project).
Artifacts:
  - .obsidian/plugins/* — installed 11 community plugins: Tasks, Calendar (stable 1.5.10), QuickAdd, Linter, Image Converter, Homepage, PDF++, Banners, Charts, Tag Wrangler, Outliner. (machine-local; .obsidian is gitignored)
  - .obsidian/daily-notes.json — core Daily Notes pointed at 05-artifacts/active/daily, format YYYY-MM-DD (so Calendar targets the real daily folder).
  - .obsidian/plugins/homepage/data.json — open _HOME on startup + refresh Dataview.
  - .obsidian/plugins/obsidian-tasks-plugin/data.json — global filter #task (+ removeGlobalFilter), default query sort by due.
  - .obsidian/plugins/quickadd/data.json — added "📥 Quick Capture → Today" capture command (appends "- HH:mm {text}" to today's daily note).
  - .obsidian/plugins/obsidian-linter/data.json — format-on-save, idempotent whitespace rules only; ignores 00-bootstrap/templates, 05-artifacts/archive, .obsidian.
  - _HOME.md — added "## 📋 Open tasks" Tasks widget (already auto-committed by obsidian-git: 8e0a901).
Decisions:
  - Tasks global filter = #task so existing plain `- [ ]` checklists aren't all swept into Tasks queries; only #task items are managed. Reversible in Settings → Tasks.
  - Linter restricted to whitespace rules (no YAML/heading/content rules) to avoid noisy diffs on the git-tracked vault.
  - Installed Calendar stable 1.5.10 (repo "latest" is a calendar-beta BRAT build that won't load under the `calendar` id).
  - Did NOT auto-configure Image Converter (no data.json yet; complex/version-specific schema → corruption risk). Left at defaults; manual toggle documented.
  - .obsidian is gitignored → this plugin set + configs are LOCAL to CS-K746DRWXY1. Other machines won't get them via git; re-install there to match.
Pending added:
  - Optional: Settings → Image Converter → enable auto-convert pasted images to WebP (~85% quality) to keep the git vault lean.
  - Verify QuickAdd "📥 Quick Capture → Today" on first run; assign a hotkey if desired.
Next:
  - In-app sanity check: Homepage opens _HOME, Calendar opens daily notes in 05-artifacts/active/daily, Quick Capture lands in today's note.
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-06-16
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app)
Project(s):
  - Portable workspace — post-consolidation follow-ups (skill library, tooling, capability layer). Continuation of the same-day refactor session below.
Artifacts:
  Plugin refresh:
    - 09-tools/build-local-skill-plugin.py → v0.2.0 + de-Drive docstring; rebuilt the snds-local `/snds:*` plugin from the portable checkout (18 hubs, content decoupled from Drive/DC). Runtime cache refresh is a per-machine CLI step.
  New `vision` domain (computer vision / spatial-ML) — authored natively, NOT copied from the third-party CV skills in ~/.claude:
    - 03-skills/vision-foundations (foundation: image-as-signal, CV task taxonomy, conv/attention, training/eval/deploy, ethics, + a "Seeing the work" section).
    - Spokes: vis-classical-opencv, vis-detection-tracking, vis-segmentation, vis-vlm-multimodal, vis-video-pipelines. Wired to science (math) + data (ML/eval) foundations.
  Capability-detection contract (full, portable):
    - frontmatter `requires: [<cap-id>]` (spec v2.1; carried into the registry by build-registry) + 02-shared-references/capability-registry.md (canonical JSON: kind/detect/install/fallback) + preflight protocol in AGENTS.md + 01-frameworks/08 + 09-tools/validate-capabilities.py + .github/workflows/capability-validator.yml.
  Tool skills brought in behind the contract (dependency-declared, not vendor forks):
    - figma-canvas-designer → requires figma-mcp; web-automation (new) → agent-browser; reference-video-review (new, spoke of visual-qa-toolkit) → ffmpeg+yt-dlp; ai-video-generation (new) → inference-belt.
  Vision↔assessment cross-links:
    - 12 reciprocal peer pairs connecting vision to visual-QA / game / imaging so CV is the agent's "seeing" instrument; visual-qa-toolkit gained a "pairs with the vision domain" note.
  Figma Dev Mode workflows (capability-bound spokes, not vendor forks) — the distinct external skills the canvas-design binding didn't cover:
    - figma-design-to-code, figma-code-connect, figma-design-specs, figma-diagramming — all under the figma hub, each requires figma-mcp, defer mechanical specifics to the installed skill + MCP.
  Capability consistency sweep (workspace-wide audit for skills that DRIVE an MCP/CLI but didn't declare it):
    - +requires figma-mcp on figma-mcp-tool-usage, figma-source-audit (primary path = use_figma).
    - Registered new `blender-mcp` capability (degrade→procedural); +requires on vfx-volumetrics (optional baked-asset path).
    - Codified the rule in skill-frontmatter.md: declare `requires` only where a skill *drives* the tool — not lenses/hubs (design-engineer, figma hub, /qa), Plugin-API skills (figma-component-generation, figma-variable-creation), or methodology that merely mentions a tool (vis-video-pipelines/ffmpeg; 3d-* / imaging citing Blender Cycles).
Decisions:
  - Don't copy third-party tool skills into the workspace (upstream-maintained → license/zombie risk; tool-bound stubs are useless without the tool). Instead: declare the dependency + detect/degrade. CV authored natively (better integrated) rather than imported.
  - Capability detection is surface-agnostic: MCP detected by tool-name pattern in the agent's own surface; CLI by `command -v`. Absent dependency → degrade/block/route, never silent-fail.
  - Vision's primary purpose here = SEE/critique our visual work (VLM screenshot critique, SSIM/diff regression, segment/detect to verify, Legion render + fly-through assessment) — "measure or describe what you see, don't assert it."
  - `requires` = "drives the tool when run," not "mentions it." Optionality is expressed via the capability's `fallback: degrade`, not by omitting the declaration.
Pending resolved:
  - Consolidated the 16-PR refactor stack onto `main` by fast-forward; closed #2–#16 as merged-by-ff (#1 auto-merged) and deleted all 16 refactor/* branches (no zombie PRs/branches).
  - "Do all slash skills trigger only from the new workspace?" — yes; rebuilt the stale `/snds:*` plugin so it serves new-workspace content.
  - "Any internal non-Anthropic skills worth merging?" — no copies; built the detection mechanism + brought in 4 as dependency-declared skills.
  - "External skills inventory" deferred item — CLOSED: redundant for what we rebuilt (install commands already in capability-registry); the one real gap (Figma Dev Mode workflows) was brought in instead.
  - Capability-consistency follow-up — DONE: full-workspace audit, wired the genuine tool-driving skills, codified the drives-not-mentions rule.
Project status changes:
  - Workspace skills: 233 → 246 (vision domain + 3 tool skills + 4 Figma Dev Mode spokes + figma bindings). Capabilities 5 → 6 (added blender-mcp); 12 skill requirements wired. Gate suite 5 → 6 (validate-capabilities). All green.
Next:
  - Per-machine: `claude plugin marketplace update snds-local && claude plugin install snds@snds-local` (then restart) to pick up plugin v0.2.0.
  - Optional (deferred, not selected): promoting vision↔QA peers to hard/governed_by edges if auto-load during QA/render work is wanted.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-06-16
Machine: Work MacBook Pro (main) (CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app)
Project(s):
  - Workspace refactor → portable, surface/device/LLM-agnostic, foundation-driven agent workspace. Canonical copy at github.com/snds/workspace (Drive original `claude-workspace-system` untouched).
Artifacts: (the full 16-PR stack — all now consolidated onto `main` by fast-forward)
  Standards + portable contract:
    - AGENTS.md — universal contract: portable-first rules, bootstrap-on-checkout, skill-loading precedence algorithm, multi-agent continuity/handoff, write-quality gates, adapter model. Thin adapters CLAUDE.md / CURSOR.md / PERPLEXITY.md + llms.txt + 02-shared-references/workspace-ontology.md routing map.
    - Frontmatter v2 (tier/domain/hub/prerequisites/related/governs/surfaces) as single source of truth → generated 03-skills/skills.registry.json (233 skills) + reciprocal `## Related` blocks.
    - 09-tools/{build-registry,build-related,validate-links,validate-workspace,validate-integrity}.py — five stdlib-only gates, CI-enforced.
  Governance + memory + archive:
    - 01-frameworks/08-workspace-contribution-framework.md — how/when/where/what/why to edit every layer + routing map + memory/archive protocols + portable session protocol + write-quality gates.
    - 06-context/memory/ — portable non-project memory layer (MEMORY.md index, _template, decision + fact records).
    - _archive/ARCHIVE-LOG.md — provenance ledger (why/when archived + canonical replacement; no zombies).
  Foundations-first architecture (foundations load before specialty skills) across design, engineering, product, data, game, imaging, science:
    - imaging-foundations/ + img-{optics-light,photography,photoreal-rendering,cinematography,vfx}.
    - science-foundations/ + sci-{linear-algebra,numerical-methods,physics-simulation,probability-stochastic}.
    - Expansion: mobile (react-native/ios-swiftui/android-kotlin/platform-craft); security (lead-security-architect + sec-{threat-modeling,authn-authz,appsec-owasp,supply-chain}); be-relational-db Postgres enhancement; 08-knowledge/cross-domain/skill-ecosystem-and-mcp-servers.md.
    - Galaxy/Legion: sci-astro-objects, sci-astro-structures, vfx-particle-systems, vfx-volumetrics, game-scale-traversal + 08-knowledge/game-dev/legion-galaxy-playbook.md (prescriptive recipe, complementary to the existing threejs-galaxy-visualization gotchas doc).
  - Clean contiguous folder renumber 00–09; multi-agent continuity (one unified contract, boundary + dynamic Cursor handoff); token + Obsidian polish; all 61 unspecified-tier skills resolved → 0.
Decisions:
  - Fresh isolated git repo at github.com/snds/workspace; this copy is the new canonical portable workspace. See memory decision-portable-workspace-refactor.
  - Foundations for ALL major domains; delivered as a sequenced foundation-first PR stack (#1–#16).
  - Open writes (any capable agent may write) but behind HARD gates: file quality, intent integrity, cross-link continuity, no zombies (archive-or-regenerate). Enforced by the five validators.
  - Decoupled from Google Drive / Desktop Commander / Claude-only paths — git checkout is the source of truth; the bootstrap-generator effort kept separate (learnings used, not a dependency).
  - Consolidated the entire 16-PR stack onto `main` by fast-forward (linear history preserved); closed #2–#16 as merged-by-fast-forward (#1 auto-merged) and deleted all 16 refactor/* branches (commits preserved on `main`) — no zombie PRs/branches.
Pending resolved:
  - All 7 original refactor asks (restructure, foundations, surface/LLM-agnostic + de-Google, token reduction, interconnections, Obsidian, GitHub) + follow-ups (governance, portable memory, archive-with-provenance, multi-agent continuity incl. Cursor dynamic switching, open-writes-with-gates, folder renumber, skill-library expansion).
Project status changes:
  - Workspace: Drive/Desktop-Commander/Claude-coupled → portable, git-native, LLM/surface/device-agnostic; consolidated on `main`, all five gates green (233 skills · 540 md files · 0 warnings).
Next:
  - Operate from `main` going forward; future contributions follow 01-frameworks/08 + AGENTS.md write-quality gates.
  - (Optional) per-machine: install/propagate the local skill plugin; clone github.com/snds/workspace on other devices to validate cross-surface continuity.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-06-04
Machine: Personal MacBook Pro (Voyager-2.local) + Work MacBook Pro (main, going forward) (CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app) + Desktop Commander (Personal MBP) · Claude Code (Mac desktop app) (Work MBP)
Project(s):
  - Workspace infrastructure — operation-grammar hub system (continuation of 2026-06-01)  [Personal MBP]
  - figma-repo-sync-plugin (09) — Radix palette → token-generation migration  [Work MBP]
Artifacts:
  Workspace operation-grammar hubs (Personal MBP):
    - 02-skills/{ds,figma,motion,type,redesign}/SKILL.md — the FIVE sibling hubs are now built (observed on disk this session), completing the six-hub set begun with /qa on 2026-06-01. All user-invocable, all carry the operation grammar + disambiguation contract:
        · /ds (141 lines) — design-system decisions/tokens/anatomy/governance; delegates ds-advisor + design-engineer.
        · /figma (124) — Figma authoring & code-connect; delegates figma-* + figma-canvas-designer + figma-plugin-dev; uses Figma MCP.
        · /motion (105) — motion IMPLEMENTATION (library code); wraps the skillstack libraries; principles stay in motion-* skills.
        · /type (99) — typography systems & type design; delegates type-* + lead-type-designer + gd-typography.
        · /redesign (122) — surface-scale generative redesign; wraps stardust pipeline + impeccable live loop.
    - 04-artifacts/active/trigger-cheatsheet_v1.0_2026-06-01.html — present; "planned" hub statuses are now stale (5 of 6 shipped) → flagged for refresh.
  figma-repo-sync-plugin Radix migration (Work MBP, all in ~/projects/cpes-software/centric-ui — NOT Drive; committed there, NOT pushed):
    - figma-repo-sync-plugin commit 2f88837 (Build 11.4.10) — generator-driven Radix 3-tier token model. 11 modified + 4 new files; 460 tests pass.
    - New plugin files: scripts/sync-palette.mjs (build-time generator), src/palette.generated.ts (checked-in generated), src/variableInventory.ts, src/__tests__/palette.generated.spec.ts.
    - app/app.css: new `caution` (yellow) semantic context + soft pair + @theme classes (committed in 7d9dc15).
    - Spawned-task commits: 5ed5274 (caution Badge/Button CVA variants), 7d9dc15 (cds-* → semantic usage codemod).
Decisions:
  Workspace operation-grammar hubs:
    - Six-hub set complete; the /qa POC pattern (2026-06-01) cloned cleanly to all five siblings. Disambiguation boundaries hold across hubs: /qa JUDGES · /ds DECIDES · design-engineer/ /figma AUTHOR · /motion IMPLEMENTS · /redesign CREATES.
    - design-system-ops plugin observed active (38 invocable commands: token-audit, drift-detection, component-audit, deprecation-process, governance-encoder, visual-report, etc.). Heavy SEMANTIC overlap with /ds + ds-advisor + design-engineer — a new precision zone to fold into the description-contract pass (was 8–10 zones; now ~9–11).
  figma-repo-sync-plugin Radix migration:
    - Propagation = full 3-tier mirror via a build-time generator: sync-palette.mjs parses centric-ui's palette.generated.css + app.css → checked-in palette.generated.ts; foundations.ts (Figma seeding) + styleStub TOKEN_PALETTE consume it. Re-run `npm run sync:palette` on palette changes.
    - Taxonomy: Foundations/Primitives (single mode, theme name-encoded) + Foundations/Semantics/<axis>. Migration = recreate + auto-rebind (retire legacy by name, resolve split-brain Colors, sweepUnseeded for foreign/stale vars). shade→step binding so raw shades bind to their Radix step.
    - Tailwind shades + Radix per-hue alpha NOT materialized in Figma (kept in CSS/TOKEN_PALETTE; transparency uses Tailwind /opacity, which composites Radix values). Keep all 24 hue families (decorative + future data-viz/theme-gen — CDS PLM has multiple visual themes) + black/white overlays.
    - Verified at compiled-CSS level that Radix supersedes Tailwind: palette's unlayered :root overrides Tailwind's @layer theme defaults, so bg-blue-500 renders Radix. Figma Variable.consumers reports 0 even for bound vars → trust alias-ref signal, not node-bound.
    - New `caution` context = yellow (vs warning=orange); on-fill text DARK in both modes (yellow-9 is a light solid; .dark override pins yellow-1).
    - Decorative/categorical colors = palette-direct (reference Radix families); no new semantic context.
Pending added:
  - [Workspace] Refresh trigger-cheatsheet to v1.1: flip /ds /figma /motion /type /redesign from "planned" → "live"; keep /redesign's external-bridge tag.
  - [Workspace] Add design-system-ops to the semantic-overlap reconciliation (vs /ds, ds-advisor, design-engineer); decide canonical owner per concern (its 38 commands are granular ops; /ds is the hub — likely /ds routes TO design-system-ops commands).
  - [Workspace] Update artifact-registry + (optionally) workspace CLAUDE.md / dispatcher to document the now-complete six-hub surface.
  - [figma-repo-sync-plugin] Push feat/radix-color-system + open/refresh the PR (plugin 2f88837 + caution 5ed5274 + cds-codemod 7d9dc15). Company repo — team review, no self-merge.
  - [figma-repo-sync-plugin] REVOKE the Figma PAT pasted during this session (Settings → Personal access tokens).
Pending resolved:
  - [Workspace] Build the 5 sibling hubs from the /qa pattern — DONE (all present on disk, invocable).
  - [figma-repo-sync-plugin] Mirror the Radix token architecture in figma-repo-sync-plugin foundations.ts (Primitives/Semantics tiers + Tailwind-compat + overlays). DONE — Build 11.4.10, committed 2f88837; verified clean on a real main-branch regen (0 PIN-FAILURE, foreign/legacy cruft self-healed).
Project status changes:
  - figma-repo-sync-plugin: Radix palette → token-generation migration LANDED + verified clean; plugin committed locally (2f88837), unpushed.
Next:
  - [Workspace] Still-open original thread: test-drive the hub set against the Davinci Storybook QA audit (/qa audit apps/docs --theme light --theme dark → /qa triage) — validates the hubs on real work and closes the founding ask.
  - [figma-repo-sync-plugin] Push + PR review of feat/radix-color-system; after merge, regen the Figma library; revisit a named data-viz/`category` token set if/when a stable taxonomy emerges.
Reconciled from: Personal MacBook Pro session (operation-grammar hubs) + Work MacBook Pro session (Radix migration) — both 2026-06-04. No conflicting decisions (different projects, zero overlap).
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-06-02
Machine: Work MacBook Pro (main, going forward) (CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app)
Project(s): figma-repo-sync-plugin (09) + Centric VMS DS (centric-ui) — Radix color system
Artifacts: (all in ~/projects/cpes-software/centric-ui — NOT Drive)
  - app/stories/review/* — Palette Review Storybook harness (25 real shadcn components, before/after × light/dark, component filter, per-token flagging + MD/JSON export).
  - scripts/generate-color-palette/{radix-source,palette-generator,generate}.mjs — Radix-derived palette generator (ingests @radix-ui/colors; emits step primitives + Tailwind-shade aliases + alpha/overlays).
  - app/app.css + app/palette.generated.css — Radix-mapped semantic tokens + generated primitives.
  - figma-repo-sync-plugin commit 1651be6 (Bundles 11.3.82–85) — pushed.
  - 4 review PRs #64–67 (tokens/components/generator/harness) + local combined branch feat/radix-color-system.
Decisions:
  - Radix Colors = source of truth; Tailwind class names alias to nearest-OKLCh-L Radix steps (dev compat); APCA is GOVERNANCE (selection + audit), not primitive mutation — except the custom centric-blue scale (APCA solid floor).
  - centric-blue REPLACES Radix blue (emitted as --color-blue-*).
  - Brand-aware semantic hue assignment (ported from OMNI's 20°/30° collision rule): info→cyan, warning→orange, success→green, error→red — no semantic context reads as the brand.
  - accent stays neutral (shadcn hover); new --sem-selected = Radix step 5 (brand-tinted) for active/selected states.
  - Radix green-9 (#30a46c) carries white text — fixed the bright-green contrast the right way (reverted the black-text workaround).
  - 4 PRs base off the dev branch feat/figma-repo-sync-plugin (main is 170 commits behind with different component/token versions → off-main not viable). Merge order: tokens→components→harness; generator independent.
  - figma-repo-sync-plugin: EMIT_DIAGNOSTICS held ON through v1; binding scanner now splits PIN-FAILURE (real defect) vs theme-auto (expected); Button/Badge state-axis idempotency verified clean via a full regen.
  - Fixes surfaced by the harness (pre-existing, not palette regressions): added global `* { border-color }` default (Tailwind v4 currentColor); FormControl forwards aria-invalid Slot-style + Input/Textarea honor it.
  - gh CLI installed + authenticated (sean-sands-centric).
Pending added:
  - Review/merge the 4 Radix PRs #64–67 (order: tokens→components→harness; generator independent).
  - Mirror the Radix token architecture in figma-repo-sync-plugin foundations.ts (Primitives/Semantics tiers + Tailwind-compat + overlays).
  - Finalize the figma-repo-sync-plugin PR (mark ready + reviewers).
Pending resolved:
  - Verified Button/Badge state-axis idempotency + binding health (figma-repo-sync-plugin); built + verified the Palette Review harness; completed the Radix color-system re-architecture.
Project status changes:
  - Centric VMS DS (centric-ui): Radix-derived color system landed as 4 review PRs.
Next:
  - figma-repo-sync-plugin refinements against the new Radix tokens/components, working from the combined branch feat/radix-color-system.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-06-02
Machine: Work MacBook Pro (main, going forward) (CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app)
Project(s): Workspace infrastructure — skill discoverability / slash-command exposure
Artifacts:
  - 08-tools/build-local-skill-plugin.py — generator that mirrors curated 02-skills hubs into a local CC plugin (~/.claude/local-plugins/snds-local) so they surface as /snds:<name> commands.
Decisions:
  - Diagnosed: anthropic-skills:* namespace = the Cowork managed bundle (02-skills copied to the VM by cowork-skills-sync). Model-invocable but not local plugins, so absent from the interactive / menu.
  - Scope = curated hubs only (18 entry points), not all ~190 skills — spokes stay model-invoked to keep the menu clean.
  - Plugin lives OUTSIDE Drive (~/.claude/local-plugins) to dodge spaces-in-path + symlink-sync breakage; 02-skills stays the single source of truth, plugin is a rebuildable mirror.
  - Installed snds@snds-local (user scope, enabled); registered in ~/.claude/settings.json.
Pending added:
  - On other machines: run 08-tools/build-local-skill-plugin.py, then `claude plugin marketplace add ~/.claude/local-plugins/snds-local` + `claude plugin install snds@snds-local`, then restart (plugin lives in ~/.claude, not Drive-synced).
Next:
  - Restart Claude Code to surface /snds:* in the menu.
  - Optionally tune the HUBS list in the generator if more/fewer commands are wanted.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-06-01
Machine: Personal MacBook Pro (Voyager-2.local)
Surface: Claude Code (Mac desktop app) + Desktop Commander
Project(s): Workspace infrastructure — skill ecosystem, trigger system, Drive sync resolution
Artifacts:
  - 04-artifacts/active/skill-ecosystem-stocktake_v0.3_2026-06-01.md — Phase 1 inventory of all non-workspace skills; v0.3 corrects the duplication premise (see Decisions).
  - 04-artifacts/active/invokable-operations-spec_v0.2_2026-06-01.md — Phase 2 two-plane trigger model + 12-verb spine + six-hub grammar; POC-built note.
  - 04-artifacts/active/trigger-cheatsheet_v1.0_2026-06-01.html — self-contained HTML trigger reference; 8 real-session worked combos, status-tagged hubs.
  - 02-skills/qa/SKILL.md — NEW /qa POC hub (user-invocable wrapper; verbs audit·critique·triage·inventory·spec). Synced to live mount; registered + invocable this session.
  - 02-skills/workspace-bootstrap/SKILL.md — added Stream-vs-Mirror Drive path resolution + per-machine sync-mode handling.
  - 00-bootstrap/setup/resolve-skills-symlink.sh + INSTALL-skills-resolver.md — NEW machine-local symlink resolver; wired as SessionStart hook in ~/.claude/settings.json.
  - Installed marketplaces: adobe-skills (stardust), impeccable.
Decisions:
  - Skill "dedupe" DISSOLVED: zero exact-name collisions between added marketplaces (impeccable/thedotmack/vibecad/claude-1337/skillstack/nuxt/adobe) and the 210 workspace skills. The 20 same-name overlaps are the DEFAULT Anthropic mount (anthropic-skills:*) — left entirely alone per Sean. Real remaining work = ~8–10 semantic-overlap zones, handled via description contract + hubs, not deletion.
  - Trigger model: keep organic triggering primary; add explicit /hub verb target --modifiers grammar as a precise second plane. Six hubs, one 12-verb orthogonal spine (impeccable verbs mapped as interop footnote, not canonical).
  - Hubs = wrappers (three-way contract applied to skills): thin workspace skill carries trigger vocab + routing; depth stays in base spokes/plugins. Build one at a time; /qa first.
  - Per-machine Drive sync is intentional: work Mac = Stream + offline; personal/Windows = Mirror. ~/.claude is machine-local, so each machine's skills symlink resolves independently via the new hook (first materialized root wins; [ -s ] gate rejects online-only placeholders).
  - impeccable browser-extension + live-bridge references preserved deliberately for future trigger integration / multi-spoke expansion (stocktake Finding 3).
  - arch-guild@claude-1337 fails to load (upstream bug: hooks/hooks.json present, no plugin.json hooks pointer). Left as-is this session; disable-to-silence is the fix when addressed (don't patch the regenerable clone).
Pending added:
  - Test-drive /qa on the Davinci Storybook audit (the real validation; original QA task still open).
  - Build the 5 sibling hubs (/ds /figma /motion /type /redesign) from the /qa pattern once proven.
  - Apply the description contract to the ~8–10 semantic-overlap zones (impeccable/design-engineer/ds-advisor; nuxt vue vs fw-vue).
  - Disable arch-guild@claude-1337 to silence the boot error (or await upstream fix).
  - Install the skills-resolver hook on work Mac (stream+offline) and Windows desktop.
  - Seed 07-projects/15-DavinciRemake/SESSION-STATE.md (still missing; flagged Phase 1).
  - Optionally document /qa + operation grammar in workspace CLAUDE.md / dispatcher.
Pending resolved:
  - Drive Stream→Mirror relocation broke skill file access — RESOLVED: bootstrap now resolves both roots; symlink repointed to ~/My Drive; resolver hook added.
  - Verify DC writes on Personal MacBook (long-standing deferred item) — confirmed working this session.
Next:
  - Run /qa against the Davinci Storybook (apps/docs) in light + dark, then /qa triage the findings into a phased plan — closes the original QA-audit ask and validates the hub pattern.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-05-23
Machine: Work MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): Centric design system — figma-repo-sync-plugin (Bundles 11.3.49 → 11.3.70)
Artifacts:
  - external: 2 commits on cpes-software/centric-ui `feat/figma-repo-sync-plugin` (1cf3b73, feeb56f) — Bundles 11.3.49–70. 445/445 tests green, build ~570kb. NOT pushed (held; 74+ commits ahead).
  - docs: 07-projects/09-figma-repo-sync-plugin/docs/2026-05-22-color-pipeline-refactor-plan.md — 3-agent root-cause audit of shadcn→Tailwind→Figma color pipeline + phased refactor plan.
  - docs: 07-projects/09-figma-repo-sync-plugin/docs/2026-05-23-state-representation-decision-tree.md — authoritative CVA variant×state→Figma spec (locked decisions, grouped naming, ring anatomy, engineer-doc requirement).
  - (?) binding regression CLOSED: Phase 0 killed the opaque-black default in resolveVariableRGBAAtMode (destructive now resolves red); page-level + Badge-glyph Colors mode pinning removed 409 unpinned-mode (?); authoritative scanner (resolvedVariableModes/resolveForConsumer + multi-value diag) proved the residual 3 (?) are cosmetic multi-value CVA tokens, not defects.
  - State-representation pattern on Button + Badge: grouped `<slot>/<state>` variable naming (explicit `default`); physical State axis; foreground-tinted state-layer overlays (hover 12% / focus 24% / pressed 32%); focus ring + error (border+ring) overlays; disabled 50%; per-component state derivation (Badge → hover/focus/error only).
  - Button Type expansion: None/Leading/Trailing/Both + Icon with size-responsive icon-side padding (new iconPaddingLeft/Right vars). Footer de-clip (rings no longer clipped). variantChild idempotency fix. Phase 1: TOKEN_PALETTE derived from COLOR_TOKENS (single source) with palette-generator migration seam.
Decisions:
  - Figma modes = a mutually-exclusive vertical slice per collection; state-as-modes is a valid/standard pattern, NOT "multiplexing" (Sean corrected my framing).
  - Component with BOTH variant + states → make ONE axis PHYSICAL (states physical, fewer; variant stays modes). Full Type×State matrix, no ceiling, consistent across all components.
  - Decision B (normalized state-layer): Figma can't mode-drive opacity, so states render as overlay nodes — fill bound to `foreground` (on-color, mode-driven, theme-aware for free), node opacity uniform per state. State-layer color = foreground (self-adapting contrast).
  - Ring = dedicated stroke overlay node (outward offset, pinned all sides) — one consistent model for focus + error.
  - Variable naming: grouped `<slot>/<state>` with EXPLICIT `default` (folder affordance, chose DX over code-literal). ENGINEER-DOC owed: document why `default` exists (structural, not code-derived) in in-Figma + Storybook docs when built.
  - Palette generator (scripts/generate-color-palette → palette.generated.css, OKLCh + APCA) is the future single source of truth. Use codebase as-is for now; COLOR_TOKENS is the documented migration swap-seam. Sean to align with engineers + build migration path before adopting.
Pending added:
  - figma plugin: Phases 2–3 (unify the two class parsers / one binder) — deferred; lower value post state-work; do as focused pass against a clean regen.
  - figma plugin: palette-generator migration — wire plugin to consume palette.generated.css; pending engineer discussion + non-breaking migration path.
  - figma plugin: Type×State regen-over-existing preserves only base cells (Leading/Trailing/Both + state clones churn ids each regen, as Badge already does); full instance-preserving idempotency not yet hardened.
  - figma plugin: engineer-doc for the `default` naming affordance (in-Figma + Storybook).
Pending resolved:
  - figma plugin: (?) binding regression on generated components — CLOSED (verified cosmetic).
  - figma plugin: Button/Badge state + icon-type representation — landed.
Project status changes:
  - figma-repo-sync-plugin: Bundle 10B/11.1 era → 11.3.70 — state-representation pattern + (?) fixes + Button Type expansion landed; 374 → 445 tests.
Next:
  - Sean: regular regen on 11.3.70 to verify idempotency (no duplicate sets, correct Type×State matrix) + full render against a clean baseline.
  - Then decide Phases 2–3 (parser/binder unification) vs other priorities.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-05-20
Machine: Work MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): Centric design system — figma-repo-sync-plugin (Bundles 10B.21 → 10B.28)
Artifacts:
  - external: 46 commits on `cpes-software/centric-ui feat/figma-repo-sync-plugin` (6d5d696 → 46c36b5) — Bundles 10B.21–10B.28. 406/406 tests green, build ~509kb. **NOT pushed** at Sean's preference; held until validation regen lands.
  - Bundle 10B.21 — composable slots simplified to single position-named boolean (`Leading content` / `Trailing content`); deleted redundant `showLeadingIconContent`/`showTrailingIconContent` props.
  - Bundle 10B.22 (r1–r5) — Button converted to ComponentSet with `Type=Text|Icon` variant. Colour axis renamed "Types" → "Variant". Fixed combineAsVariants children losing AUTO layout positioning; fixed applyAttributesToInstance throwing on variant-child `componentPropertyDefinitions` (now reads defs from parent SET); fixed reuse path throwing on variant-child property ops (detach-to-page → rebuild standalone → recombine; component-id preserved so consumer instances survive). variances.ts: composition.button-type-variant.
  - Bundle 10B.23 + 10B.24 — Fixed #D9D9E0 grey-fallback bug. styleStub now denylists non-color `bg-*`/`border-*` utilities (`bg-blend-*`, `bg-clip-*`, `border-solid|dashed|*`, etc.); skips CSS keywords (`transparent`, `current`); defaults uncoloured `border` to the border token. variances.ts: infrastructure.non-color-bg-utilities. +4 styleStub tests.
  - Bundle 10B.25 (r1–r3.5) — Avatar fully restructured. `.Avatar/Content` private ComponentSet with `Content=Fallback|Image|Count` replaces standalone AvatarImage/AvatarFallback/AvatarGroupCount (componentCategories: `omittedSubSuffixes`). `Avatar — Sizes` mode collection drives diameter (xs/sm/default/lg). `Avatar — Ring` mode collection drives strokeWeight (off=0 / on=2) — strokes on frame replaced child-frame ring after STRETCH/SCALE constraints didn't reflow reliably under variable-mode parent-size changes (Sean's alt). `populated AvatarGroup` fixture. Image-bake overlay UI (single randomuser.me fetch per session) with Regenerate-images toggle + per-file skip pref. Rename: `.Avatar/Content` private, `Avatar/Group` published. Forced Ring boolean default OFF via `editComponentProperty` (existing `ensureBooleanProperty` doesn't reset stale defaults). `clearExplicitVariableModeForCollection` on nested nodes each regen prevents pin accumulation breaking cascade. variances.ts: composition.avatar-content-variant.
  - Bundle 10B.26 + 10B.26.1 — Image-bake overlay (AVATAR_BAKE_PROMPT/REGEN/CONTINUE) added to types.ts/code.ts/ui.html/manifest.json (randomuser.me allowedDomain). 10B.26.1 hotfix: my 10B.26 case was inserted at end of UI switch with unbalanced braces (mistook switch close `}` for case close) → `window.onmessage` failed to parse → ALL UI handlers silently broken including Save PAT. Moved case to safe position before GENERATE_ALL_DONE; reverted brace structure. PAT/binding clientStorage was never lost — only UI was broken.
  - Bundle 10B.27 (r1–r2) — Badge as ComponentSet. `Badge — Shape` mode collection (pill / rounded). `.Badge/SlotContent` private set with `Content=Icon|Link|Spinner` (raw Material Symbols glyph TEXT as scaling lever, not locked-size icon component). Badge ComponentSet with `Type=None|Leading|Trailing|Both` baking slot visibility + per-side padding. Material font preloaded in CVA path. Single-CVA branch now calls `layoutGeneratedComponentsOnPage()` (was skipping placement). variances.ts: composition.badge-shape-and-slots.
  - Bundle 10B.28 — `ensureComposableSlotBoolean` forces default each call via `editComponentProperty` (same stale-default class as Avatar Ring r2.6). Button Icon-variant's leading slot was off by default; now on by default for Icon type.
Decisions:
  - **Strokes on frame > absolutely-positioned child frame** for reactive ring/border sizing under variable-mode size changes. STRETCH/SCALE constraints don't reapply reliably; bound strokeWeight does.
  - **Composable slots: single position-named boolean** (`Leading content` / `Trailing content`) — slot's own visibility prop, content always present underneath. No redundant inner toggle.
  - **Variant axis naming: "Variant" not "Variants" or "Types"** for the colour axis on Button. Sean wants singular noun.
  - **Modes vs physical variants:** Sean is not worried about variable-mode-driven permutation counts (40 etc.) — only physical Figma variants. Use mode collections for orthogonal cascading-attribute axes (size, shape, ring); use ComponentSet variants for behaviorally-distinct shapes (Button Type=Text|Icon, Badge Type=None|Leading|Trailing|Both, Avatar/Content Content=Fallback|Image|Count) that bake structural slot visibility / padding.
  - **Idempotency under variant rebuild:** When existingTextNode/IconNode are variant children inside a prior set, detach to page → rebuild standalone → recombine. Component-id stability preserves downstream instance references.
  - **`ensureBooleanProperty` / `ensureComposableSlotBoolean` stale-default class:** Both return the existing key without resetting `defaultValue` if the prop already exists. Use `editComponentProperty(key, { defaultValue: ... })` each call to force.
  - **`figma.root.setPluginData`** (per-file) for "skip image bake" flag; `figma.clientStorage` (per-user) reserved for PAT/binding. Per-file pref survives plugin reinstall and is correct scope for asset-fetch consent.
  - **Inline-script SyntaxError aborts the whole `<script>` block.** If `window.onmessage` doesn't parse, every UI handler dies silently. New `case` branches go in the safe middle, not appended at end where switch-close braces are easy to miscount.
  - Held push of all 46 commits at Sean's preference. Per-component walkthrough proceeds locally; push when validation lands.
Pending added:
  - Sean to regen and validate 10B.28 — Button Icon variant's leading slot should now default visible.
  - Per-component walkthrough continues. Next component TBD by Sean (Avatar ✓, Badge ✓, Button pending Icon-slot validation).
  - Push `feat/figma-repo-sync-plugin` (46 commits) when Sean signals ready.
  - Capture Patterns 15–27 in `08-knowledge/engineering/figma-plugin-patterns.md` from this session (variant-child propdef restriction, detach-recombine idempotency, stroke-on-frame over child-ring, slot `#id`-suffix matching, ensureBoolean stale-default class, modes-vs-variants criteria, glyph TEXT scaling lever, UI inline-script brace-budget, AUTO layoutPositioning after combineAsVariants, per-file vs per-user plugin data, clearExplicitVariableModeForCollection on nested nodes, styleStub Tailwind-prefix denylist discipline, `Avatar — Ring` strokeWeight binding alternative to child frame). Not authored this session — Edit failed read-first and deferred at /session-end.
Pending resolved:
  - Composable-slot simplification (10B.21).
  - Button Type=Text|Icon ComponentSet stable (10B.22 r1–r5).
  - #D9D9E0 grey fallback bug (10B.23, 10B.24).
  - Avatar full restructure including ring strokeWeight binding, image bake UX, populated AvatarGroup, Sizes mode cascade (10B.25).
  - Plugin UI handlers restored after 10B.26 brace bug (10B.26.1).
  - Badge ComponentSet with `Type=None|Leading|Trailing|Both` + `.Badge/SlotContent` glyph TEXT slot pattern (10B.27).
  - Composable-slot boolean default forced each call (10B.28).
Next:
  - Sean validates 10B.28 Button Icon regen.
  - Push held branch when Sean signals.
  - Continue per-component walkthrough on Sean's pick.
  - Write Patterns 15–27 to figma-plugin-patterns.md (carry into next session).
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-05-13
Machine: Work MacBook Pro
Surface: Claude Code (Mac desktop app)
Project(s): Centric design system — figma-repo-sync-plugin Components-page audit + 10A.2 Phases 1–3b + 10B.1.1
Artifacts:
  - external: 5 commits on `cpes-software/centric-ui feat/figma-repo-sync-plugin` (b93c76c → c74e696) — Bundles 7.2–11 + 10A.2 Phases 1, 2.1, 3b + 10B.1.1 + Phase 3a.1. 374/374 tests, build 420.3kb.
  - `08-knowledge/engineering/figma-plugin-patterns.md` — added Patterns 9–14: fallback chains never short-circuit, single-component slot-default wiring from synthetic fixture children, Tailwind layout inference leaky abstraction (3 fail modes), Figma masters show canonical example not React default, master-assembly vs slot-defaults dedup layers, diagnostic logs unblock multi-mechanism debugging.
Decisions:
  - Audit reframe: 11 ❌ from the 2026-05-12 audit looked like one bug, was actually 4+ distinct mechanisms. Diagnostic logging (`[Bundle 10A.2 diag]` lines at 4 checkpoints per compound parent) was the FIRST commit — let each component's failure mode name itself in the dev console, then split fixes into discrete shippable bundles.
  - Phase 1 (b93c76c): `fetchStoryTree` no longer returns early on story 404 or parse-empty — both paths fall through to shadcn → fixture chain. Original failure reason prefixed onto chosen-source diag. Unblocked Form / Sidebar / Sheet / NativeDialog (4 of 11 ❌ fixed).
  - Phase 2.1 (5113b1c): walker synthesizes a text child from `placeholder` attribute when HTML form-field elements (`<input>`, `<textarea>`) have empty children. Plus single-component dispatch injects fixture placeholder into the source-anatomy's nested `<input>` frame when wrapped in a styled div (the Input.tsx pattern). Unblocked Input / Textarea (2 more — 6 of 11 ✅).
  - Phase 3a (1a7ce90): `dedupeRepeatedRefs` moved to anatomyWalker.ts and exported. Added `LIST_CONTAINER_SUBCOMPONENT_NAMES` exemption (TabsList, TableRow, SelectGroup, AvatarGroup, SidebarMenu, etc. keep all N children at slot-defaults computation) + `dedupeAssemblyRepeats` special-cased for Tabs master assembly (collapses 3+ TabsContent siblings to 1). Count fix only — axis still vertical, content still uniform.
  - Phase 3a.1 (d293b42, amended): `inferLayoutMode` now (a) filters conditional classes (data-[…], group-data-[…], hover:, dark:, etc.) before flex regex matching — fixes TabsList where `inline-flex` was beaten by conditional `group-data-vertical:flex-col`, (b) supports HTML tag-default override (`<tr>` → HORIZONTAL) for TableRow, (c) supports per-componentName override (TabsList, AvatarGroup) for the cnExtractor cva-unwrap gap (`cn(tabsListVariants({variant}),...)` returns empty baseClasses). Resolution order: class → tag → componentName → block-flow default. Unblocked Tabs + Table axis (8 of 11 ✅).
  - Phase 3b (c74e696): single-component dispatch maps synthetic fixture children (`EmptyStateTitle`, `EmptyStateDescription`, `EmptyStateAction`) to slotDefaults keyed by lowercased suffix — wires fixture content into source-anatomy's `{title}`/`{description}`/`{action}` slot expressions. Plus `applyConditionalNode` defaults the frame VISIBLE (and BOOLEAN property TRUE) when inner anatomy contains a slot with a story-driven default — Figma masters show the canonical example, not React's "falsy → hidden" runtime state. Unblocked EmptyState (9 of 11 ✅).
  - Memory rules engaged: framework #06 (QA Operating Model — load by default for audits, target-user lens, sticker-sheet rubric not silhouette, every-component coverage, pre-output critical-eye gate, iteration-default mindset), proactively loaded ds-advisor + design-engineer skills, used `figma-repo-sync-plugin` upsert-in-place semantics.
  - Avatar deferred — `size-full` Tailwind class doesn't translate to Figma fill-parent layout sizing; needs deeper investigation into styleStub.
  - ScrollArea deferred — story wins (rich=13) but its single `<div>` wrapper child gets filtered by PascalCase tag check. Two paths: lower scroll-category richness threshold so fixture wins, or recurse through HTML wrappers (affects all categories).
Pending added:
  - figma-repo-sync-plugin Phase 3c — ScrollArea fix (scroll-specific richness threshold OR HTML-wrapper recursion).
  - figma-repo-sync-plugin Avatar size-full → Figma layout-sizing translation (separate bundle).
  - figma-repo-sync-plugin Phase 4 — per-instance content overrides for Tabs/Table/EmptyState (every TabsTrigger currently says "List view", every TableHead "Name", every EmptyState action button "Button"). Requires writing `componentProperties` per instance.
  - Dialog `.DialogContent` 108×845 narrow column — Bundle 10B.2 partial-slot architecture.
  - Badge `secondary` token cascade investigation.
  - Extend `extractCnBaseClassesFor` to recognize `cn(cvaCall(...), …)` patterns and pull the cva base (would obsolete HORIZONTAL_LAYOUT_COMPONENT_NAMES override list).
Pending resolved:
  - 9 of 11 ❌ from the 2026-05-12 audit promoted to ✅: Form, Sidebar, Sheet, NativeDialog (Phase 1) · Input, Textarea (Phase 2.1) · Tabs, Table (Phases 3a + 3a.1) · EmptyState (Phase 3b).
  - Bundle 7.2–11 work that was uncommitted from prior sessions — committed and pushed.
Next:
  - Phase 3c (ScrollArea) — quickest to wrap remaining ❌ at scroll-category-specific scope.
  - Then Avatar layout-sizing — needs investigation into Tailwind `size-full` → Figma `layoutSizingHorizontal/Vertical=FILL` translation, also style cascade on circular masks.
  - Sean to push back if anything from the 9 fixes looks wrong on his next regen (TabsList horizontal, EmptyState description/action visible defaults are most likely candidates for "actually no, leave it hidden").
--- END BLOCK ---

---

--- NANO BLOCK ---
Date: 2026-05-13
Machine: Work MacBook Pro
Surface: Claude Code (Mac desktop app)
Context load only — no decisions or artifacts.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-05-12 (cont.)
Machine: Work MacBook Pro (main, going forward — CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app) — worktree `laughing-mestorf-e7720b`
Project(s): Cross-project DS knowledge (Mobbin enterprise SaaS audit — full execution + synthesis + operational mechanism)
Artifacts:
  - `04-artifacts/active/enterprise-saas-pattern-audit_section-a_v0.1_2026-05-12.md` — Stream A audit, 20 PLM-critical patterns. Fast pass + deep re-audit pass for 6 flagged conditionals. 20/20 graduate; 5 of 6 deep gaps closed (Vanta density, Neon/Canva typed cells, Salesforce record-merge, 4-vendor CSV validation step, Linear inbox). 6th gap (A18 GitHub-Actions-style task queue) escalated to Section D direct-DS reads — Mobbin's catalog under-indexes infra-job surfaces.
  - `04-artifacts/active/enterprise-saas-pattern-audit_ai-forward_v0.1_2026-05-12.md` — Stream C audit, 8 AI-forward patterns. Fast pass complete; 8/8 graduate. Strongest PLM finding: C8 per-record AI summary with Maze's anchored-to-source provenance pattern — regulated-industry compliance demands hover-traceable claims.
  - `04-artifacts/active/enterprise-saas-pattern-synthesis_v0.1_2026-05-12.md` — synthesis: 5-tier impact-ranked graduation queue (28 patterns), cross-pattern primitive spine consolidated (8 Stream A structural + 7 Stream C AI-provenance primitives), cross-stream tensions resolved (cell anatomy + AI cell state share one token namespace; diff view + AI variant pick share one `LineDiff` primitive; drawer + AI chat share one primitive with new content shapes; etc.).
  - `08-knowledge/design/enterprise-saas-design-patterns.md` — **master operational entry** (~400 lines). Decision tree at top (identify the surface shape → which patterns + which primitives); compact 15-primitive reference (StatusPill, Drawer, TypedFieldEditor, ActivityItem, RelationChip, Stepper, PropertiesRail, KeyboardShortcutMenu + 7 AI-provenance primitives); when-to-build-X routing for 8 surface types; token vocabulary (density tokens / status state set / cell state matrix / drawer sizes / stepper states); AI provenance discipline checklist; 28-pattern compact catalog; 12 anti-patterns. Registered in `_INDEX.md` with 22 explicit trigger words for UserPromptSubmit auto-loading.
  - Cross-links added to `02-skills/ds-advisor/SKILL.md` (new "Related Knowledge" section after Core Principles, instructs the skill to read the master entry first on enterprise-SaaS work) and `02-skills/design-engineer/SKILL.md` (Reference Spokes table, marked auto-load on enterprise SaaS / PLM layout work).
Decisions:
  - Mobbin audit cadence: fast mode + tight keyword queries for breadth; deep mode reserved for targeted re-audit of conditional graduations and canonical-reference gaps. Fast returned in ~5s per query; deep timed out on sentence-style queries but worked on focused keyword phrases. Default to fast; flag specific patterns for deep re-audit when needed.
  - Per-pattern audit cadence: limit=5 screens, 1 search → 1 artifact edit. Cross-refs to adjacent patterns captured inline rather than skipping ahead.
  - Cross-pattern primitives surfaced 3-6× across the audit ARE the load-bearing output — Centric DS should be built primitive-first, not pattern-first. 15 primitives identified (8 structural + 7 AI-provenance).
  - Graduation strategy: don't pre-author 28 individual `08-knowledge/design/{slug}.md` entries; let Centric work demand drive depth. The master entry IS the graduation; individual entries materialize when a project touches them.
  - For PLM AI features specifically: prefer anchored-to-source-span (Maze model) over confidence-percentage alone. Regulated industries care less about "78% confident" and more about "this claim points to this verifiable evidence."
  - Stream C re-audit scheduled for ~2027-Q3 (12-18 months) when emerging patterns C4 NL-workflow / C5 canvases / C7 true-merge mature.
Pending added:
  - **Section D — direct-DS deep reads.** Atlassian, Carbon, Salesforce Lightning, Workday Canvas, Adobe Spectrum, Polaris, Primer, Fluent 2. Pre-step: enumerate available MCPs via `mcp-registry`, identify published Figma libraries reachable via Figma MCP, fall back to WebFetch. Priority targets for closing the A18 task-center gap: GitHub Primer (Actions runs), Vercel (Deployments), Stripe (Export queue).
  - **Section B audit** (18 adjacent enterprise SaaS patterns from taxonomy) — defer until Section A graduations stabilize. Most B-patterns reuse Section A primitives; lower-urgency than D.
  - **Individual pattern entry graduations** — 28 entries at `08-knowledge/design/{slug}.md` are flagged but unauthored. Graduate one-by-one as Centric work creates demand.
Pending resolved:
  - Mobbin enterprise-SaaS pattern audit kickoff (both Stream A and Stream C) — completed end-to-end. Taxonomy → audits → synthesis → operational master entry → skill cross-links.
Next:
  - **Section D direct-DS audit opens next.** Pre-step: enumerate MCPs/plugins/skills per DS before WebFetch fallback.
  - **Trigger:** when a Centric brief mentions any of the 22 trigger words registered in the master entry's frontmatter (`data table`, `record detail`, `bulk edit`, `approval workflow`, `cell anatomy`, `provenance`, etc.), the UserPromptSubmit hook should auto-surface the master entry. First substantive use will validate the mechanism.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-05-12
Machine: Work MacBook Pro (main, going forward — CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app) — worktree `laughing-mestorf-e7720b`
Project(s): Cross-project DS knowledge (enterprise SaaS pattern taxonomy + Mobbin MCP setup)
Artifacts:
  - `04-artifacts/active/enterprise-saas-pattern-taxonomy_v0.1_2026-05-12.md` — v0.2 (decisions locked). Section A (20 PLM-critical), B (18 adjacent enterprise SaaS), C (8 AI-forward), D (reference DSs). Audit work-stream shape + graduation rule. Sean answered the five open questions in-conversation; v0.2 captures them at the top.
Decisions:
  - Audit shape: two concurrent independent Mobbin streams. Stream A (Section A → B continuation) and Stream C (AI-forward) produce separate sibling artifacts; no cross-stream synthesis, only "see also" cross-references.
  - Section D (DS-source deep reads) sequenced after Streams A + C; pre-step enumerates direct-access tooling per DS (Atlassian MCP, mcp-registry queries, Figma MCP libraries, WebFetch fallback) — most direct context, least lossy.
  - Knowledge graduations land flat in `08-knowledge/design/` (no enterprise-patterns/ subdir). Skill split: `ds-advisor` for strategy/triage/governance entries; `design-engineer` for component/code/primitive entries.
  - Graduation rule expanded — a pattern graduates if it changes Centric DS, future-PLM thinking, OR how Claude generates enterprise-SaaS layouts and composes components.
  - Mobbin MCP moved from local scope (was tied to `/Users/sean.sands` cwd via default `claude mcp add`) to user scope so it loads on every Claude Code session regardless of starting directory. Backup of pre-edit `~/.claude.json` left at `~/.claude.json.bak-mobbin-cleanup`.
  - Worktree-sync gotcha: when worktree's HEAD lags behind main (other-session commit landed on main first), root-level files appear "modified" in the worktree's `git status` because the worktree's working directory is nested inside the parent workspace. Safe resolution: `git reset main` (mixed, non-destructive) when the worktree branch has zero commits ahead of main.
Pending added:
  - **After Sean's Claude Code restart + Mobbin OAuth on first call:** kickoff Stream A audit (Section A — 20 patterns) and Stream C audit (Section C — 8 AI-forward patterns) concurrently. Scaffold both output artifacts (`enterprise-saas-pattern-audit_section-a_v0.1_{date}.md` and `enterprise-saas-pattern-audit_ai-forward_v0.1_{date}.md`) before kickoff.
  - Stream A continuation pass (Section B — 18 adjacent enterprise SaaS patterns) follows after Stream A Section A reaches v0.1.
  - Section D audit (reference design systems: Atlassian, Carbon, Lightning, Workday, Spectrum, Polaris, Primer, Fluent) follows Streams A + C v0.1. Pre-step: enumerate available MCPs / plugins / skills per DS before opening WebFetch fallbacks.
Pending resolved:
  - Mobbin MCP successfully installed at user scope; first-call OAuth flow pending Sean's restart.
Next:
  - Sean fully quits Claude Code (Cmd+Q), reopens from anywhere, `/mcp` confirms `mobbin` connected (OAuth flow completes on first tool call). Reprompts in a new session — taxonomy artifact + the audit-shape decisions are already locked in v0.2 of the taxonomy doc, so the next session loads with kickoff ready.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-05-12 (cont.)
Machine: Work MacBook Pro (main, going forward — CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app)
Project(s): Centric design system — figma-repo-sync-plugin Bundles 7.2–11 audit + ships
Artifacts:
  - external: figma-repo-sync-plugin Bundles 7.2 (icon library combineAsVariants fix + orphan cleanup), 7.3 (recursive upsert for icon sets + sections + position-lock skip-on-stable), 7.4 (default Page 1 repurposing across both generators), 7.5 (per-icon event-loop yield killing the perceived hang), 7.6 (stable "icon" inner TEXT layer name + foreground variable binding detection), 7.7 (fetched-at timestamp replaces null manifest version + "v?" cleanup), 7.8 (Component page → Components rename + legacy migration)
  - external: figma-repo-sync-plugin Bundle 8 (variant cascade fix — `transparent` / `none` tokens + missing slots resolve to alpha-0 rather than the prior `background` body-default route)
  - external: figma-repo-sync-plugin Bundle 9 (typography foundation — new textStyles.ts module, 14 canonical Text Styles, async ensureScaffolding loads sans Regular/Medium/Semibold/Bold + mono Regular, applyInferredTextStyle applied to all anatomy-walker text + assembly-layer text)
  - external: figma-repo-sync-plugin Bundle 10A.1 (AlertDialog media-icon non-stretch — added `/Media$/` to NON_STRETCHING_NAME_PATTERNS)
  - external: figma-repo-sync-plugin Bundle 10B.1 (dedup pair-vs-loop heuristic — pairs stay, 3+ runs collapse; restores Dialog Cancel+Continue + AlertDialog Cancel+Action + brings Tabs N triggers back)
  - external: figma-repo-sync-plugin Bundle 11.1 (centric-shadcn-variances.md catalogs every audit-discovered divergence with keep/upstream-fix/plugin-fix recommendations)
  - external: PR opened — `[Draft] figma-repo-sync-plugin: initial implementation (FYI — iterative)` against centric-ui main, two commits (scaffolding + implementation)
Decisions:
  - Audit protocol established for design-system QA work — Framework #06 target-user lens, reference at meaningful zoom, sticker-sheet rubric (composition correctness, not footprint), every-component coverage, pre-output critical-eye gate, iteration-default mindset.
  - First imprecise audit claim ("variants collapse to outline") retracted after Sean pushed back — corrected by reading actual centric-ui source. destructive is intentionally tinted (`bg-destructive/10`); the true bug was `border-transparent` resolving to TOKEN_FALLBACK_FILL light-gray instead of alpha-0. Lesson: ground every audit claim in source code, not visual impression.
  - Centric-ui variances from canonical shadcn ARE divergences from baseline; per Sean's directive, err on the side of 1:1 parity and document. centric-shadcn-variances.md is the living catalog.
  - Dialog/Sheet partial-slot pattern (Header instance + Body SlotNode + Footer instance) is the right architecture but deferred — needs new compound-assembly mode beyond Bundle 5E's full-body slot.
  - Bundle plan structured 8 → 9 → 10A → 10B → 11; 10A/10B/11 each split into a "shippable now" part and a "deferred deeper work" part rather than blocking on the deeper pieces.
  - Plugin committed to `feat/figma-repo-sync-plugin` branch (off `main`) in centric-ui, two commits (scaffolding + implementation), opened as Draft PR for team visibility, branch tag `[Draft]` in title signals "not for review."
  - SSH remote alias mismatch surfaced on this machine: centric-ui's git remote uses `git@github-centric:` but the local `~/.ssh/config` has `github-work`. Sean handled the remote URL rewrite himself.
Pending added:
  - figma-repo-sync-plugin Bundle 10A.2 — Input/Textarea HTML-element walker handling + Form/Sheet/Sidebar/ScrollArea/EmptyState empty-anatomy investigation
  - figma-repo-sync-plugin Bundle 10B.2 — Partial-slot pattern (Header + Body SlotNode + Footer) for Dialog/Sheet/AlertDialog/Card + Dialog absolute-positioned close X
  - figma-repo-sync-plugin Bundle 11.2 — States-as-variants sweep (Switch on/off, Checkbox checked/unchecked/indeterminate, Radio selected, Input focus/error) + master preview density polish
  - figma-repo-sync-plugin follow-up audit when Sean regenerates with all current bundles applied
Pending resolved:
  - figma-repo-sync-plugin committed to centric-ui repo + Draft PR opened
  - Variant cascade leak (destructive border, ghost/link transparency, SelectTrigger bg-transparent)
  - Typography hierarchy missing (Card/Dialog/AlertDialog title vs body indistinguishable)
  - AlertDialog media-zone oversizing
  - Dialog/AlertDialog showing only one action button (Cancel+Continue collapsed)
  - Icon library hang during generation (per-icon work was synchronous between progress events)
  - Icon library "manifest v?" cosmetic gap (replaced with fetched-at timestamp)
  - Generated "Component" page renamed to "Components" with legacy migration
  - Default Page 1 now repurposed instead of left orphaned
Next:
  - On next session, Sean regenerates everything from the plugin's latest build and surfaces the regenerated Figma file URL. Re-audit each component against the same criteria, score against the bundles shipped, identify what still needs Bundle 10A.2 / 10B.2 / 11.2.
  - If Bundle 10B.2 (partial-slot pattern) is up next, scope before coding — it's a new compound-assembly mode; partial slots are different from Bundle 5E's full-body slot.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-05-12
Machine: Work MacBook Pro (main, going forward — CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app)
Project(s): Centric design system — figma-repo-sync-plugin Bundle 7.1 (Variables collection fix)
Artifacts:
  - external: figma-repo-sync-plugin @ ~/projects/cpes-software/centric-ui/figma-repo-sync-plugin — Bundle 7.1 ships fix for the "Foundations / Colors has 3 modes including spurious Value" bug introduced by Bundle 7. 334/334 tests, build 391kb. Not in workspace git.
Decisions:
  - Bundle 7.1 root cause: Bundle 7 unified two CONCEPTUALLY DIFFERENT collections under one name because they shared a textual prefix. variableSync.ts Pass 1 wrote palette primitives (cds-blue-500, single Value mode); foundations.ts seeded semantic colors (background/foreground, Light+Dark modes). Bundle 7 forced both to "Foundations / Colors" — whichever pipeline ran second added its mode to the existing collection, yielding 3 modes (Value + Light + Dark) with the Value column mostly FFFFFF because palette-primitive values lived there while semantic colors lived in Light/Dark.
  - Fix architecture: split back into two collections by SEMANTIC PURPOSE — "Foundations / Palette" (single Value mode, palette primitives from variableSync Pass 1 only) + "Foundations / Colors" (Light+Dark, semantic colors merged from foundations.ts seeds + variableSync Pass 3). Within each, both producers can safely co-author because they agree on the mode structure.
  - Migration: legacy name map updated — Foundations/Color → Palette (NOT Colors); Semantic/Color → Colors; Semantic / Colors (Bundle 7 transitional) → Colors. New Pass 3 in dedup sweep detects the 3-mode artifact: if all variables have Light+Dark values, safely drops the Value mode; if any variable is Value-only, leaves the collection and warns (clear+regenerate needed to land palette primitives in Palette).
  - Knowledge captured: 6th pattern added to 08-knowledge/engineering/figma-plugin-patterns.md — "Name unification must respect semantic purpose, not just textual similarity." Same-noun ≠ same-concept. Quick checklist for verifying before unifying: mode structure agreement, content kind, lifecycle, variable-name overlap.
Pending added:
  - Visual QA pass after clear+regenerate to confirm: single-mode Foundations / Palette appears, two-mode Foundations / Colors appears (no Value column), variable counts match expectations.
Pending resolved:
  - Bundle 7 misconfiguration (Foundations / Colors with 3 modes, white Value column)
Next:
  - Sean clears collections one more time, regenerates from scratch, verifies the corrected two-collection architecture
  - Pick next bundle direction or visual QA on 5E/5F (Popover slot, Select rebuild)
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-05-12
Machine: Personal MacBook Pro (Voyager-2)
Surface: Claude Code (Mac desktop app)
Project(s): Legion (13-legion) — reference-driven galaxy visualization rewrite
Artifacts:
  - external: https://github.com/snds/legion — 2 new commits on standalone repo (af961c9, ea72616)
  - /Users/snds/Desktop/galaxy videos/ — 4 ESA + Hayden reference videos (Stellar Nurseries 3D, Best Milky Way by Gaia, Universe Fly-Through, Hubblecast70b); 66 triage frames extracted via ffmpeg for systematic analysis
Decisions:
  - Reference-video review identified 7 structural gaps in the existing implementation: orbital-only camera (no translation), no velocity-aware effects, stacked-plane disc (cannot read correctly off-axis), nebulae as billboards (no parallax volume), no HDRI backdrop, tier-breakpoint-based LOD (popping), and no persistent feature labels. Wholesale-rewrite-friendly review per Sean's note.
  - Rewrite priority order: (1) velocity-aware micro-streaks, (2) cinematic flight-path camera, (3) volumetric raymarch disc, (4) volumetric nebulae, (5) HDRI cosmic backdrop, (6) distance-driven continuous LOD, (7) persistent labeled features. First three landed this session.
  - Star streaks gated to "minor/subdued/possibly omitted" per Sean's explicit constraint. Speed threshold 6000 WU/s — below normal navigation speeds, ramps to full only during long galactic flight-path traversals. Max stretch 1.4x sprite size, alpha drops 50% at full stretch so streaked stars register as in-motion/dimmer rather than larger/brighter.
  - Cinematic flight-path mode: quadratic Bezier with control point lifted 30% of travel distance along +Y (arcs OVER the galactic plane, not through it). Ease-in-out cubic timing matches the "settled moments" rhythm observed in ESA references. On arrival, snap_orbit_state_to_current_pos() reconstructs theta/phi/focus so orbit math resumes cleanly — no jerk. Wired to shift+dblclick.
  - Volumetric raymarch disc replaces the entire 9-disc + 8-dust stacked-plane assembly: ONE BoxGeometry, 24-step ray march in fragment shader, Beer-Lambert front-to-back compositing. Looks correct from any angle including edge-on (real thin-slab thickness when tilted), dust actually occludes light from behind through line-of-sight integration (not just per-layer dim), and goes from 17 draw calls to 1.
  - Tuned for raymarch validity: DISC_Y_HALF = 400 WU (1.2 kpc — accommodates ±1 kpc warp), uDiscThickness = 150 WU (slightly wider than observed ~0.3 kpc so march steps reliably hit material), uExtinction = 0.012 1/WU (tuned so midplane integration reaches ~0.7 alpha without saturating).
Pending added:
  - Volumetric nebulae primitives (8 named phenomena become raymarched ellipsoids so they have interior structure when camera flies past)
  - HDRI cosmic backdrop at galaxy tier
  - Distance-driven continuous LOD removing the tier-breakpoint authority
  - Persistent labeled features (angular-size-driven label fade)
Pending resolved:
  - "Star streaks during traversal" — implemented gated to subtle
  - "Cinematic flight-path camera" — implemented via shift+dblclick
  - "Replace stacked-plane disc with volumetric raymarch" — done
Next:
  - Volumetric nebulae primitives via thin-box raymarch with per-nebula FBM density
  - Or pause for hands-on testing of what's landed (flight mode + new disc) before continuing the rewrite chain
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-05-11
Machine: Work MacBook Pro (main, going forward — CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app)
Project(s): Centric design system — figma-repo-sync-plugin bundles 5D.2.C / 5E / 5F / 7
Artifacts:
  - external: figma-repo-sync-plugin @ ~/projects/cpes-software/centric-ui/figma-repo-sync-plugin — Bundles 5D.2.C (dependency ordering), Card-footer polish + opacity fix, 5E (slot-driven Popover), 5F (Select trigger+toggleable-content rebuild), 7 (collection upsert + dedup). 334/334 tests passing, build 389.1kb. Not in workspace git.
Decisions:
  - Bundle 5D.2.C: PRIMITIVE_FILE_BY_NAME registry + ensurePrimitivesGenerated helper + skipPrereqs flag on GENERATE_ALL_IN_FILE so compounds auto-generate their primitive dependencies first. GENERATE_ALL_COMPONENTS sorts primitives ahead of compounds.
  - Card-footer stretch root cause: layoutAlign=STRETCH alone fails when instance master has primaryAxisSizingMode=AUTO. Fix: also set layoutSizingHorizontal/Vertical = "FILL" (modern API) — overrides master's intrinsic sizing reliably.
  - Opacity preservation: styleStub now CAPTURES /N from color classes (bg-muted/50 → fillOpacity=0.5) instead of dropping. New applyOpacityToPaints helper multiplies opacity while preserving variable bindings — foundation cascade + dark-mode swap stay intact.
  - Icon slot 100×100 bug: createFrame() seeds 100×100; AUTO sizing doesn't shrink an empty auto-layout. Fix: resizeWithoutConstraints(1, 1) before icon append so the icon's intrinsic dims drive final size.
  - Bundle 5E (Popover slot): new bodyAsSlot + bodySlotName fields on CategoryDefaults. Popover/HoverCard wrap open-state assembly inside a SlotNode named "content"; Dialog/Sheet/Tooltip keep direct children (their Header/Body/Footer is structured, not freeform).
  - Bundle 5F (Select rebuild): Select-specific assembly path (parentName==="Select" + dropdown category). Master becomes thin VERTICAL container (transparent, no surface); SelectTrigger no longer filtered as infrastructure; SelectContent gets Boolean "open" component property wired to visibility via componentPropertyReferences. Default open=true so canonical asset shows the full composition. Basic/Grouped variants deferred (would require ComponentSet promotion that doesn't fit Select's non-CVA structure).
  - Bundle 7 root cause for duplicate collections: TWO parallel pipelines wrote Foundation collections with DIFFERENT naming conventions — foundations.ts used "Foundations / Colors" (spaced, plural) while variableSync.ts used "Foundations/Color" (compact, singular). Plus CVA-axis collections (Button — Sizes ×3) duplicated because existingCollectionsByAxis had no name-based fallback when plugin-data IDs were missing/stale.
  - Bundle 7 fix: (a) 3-tier lookup in existingCollectionsByAxis — owned-IDs plugin data → collection's own plugin data → display-name match via new axisFromPretty() reverse mapping. (b) variableSync.ts unified to foundations.ts naming convention; mode names standardized to "Value" across both pipelines. (c) one-shot dedup sweep in foundations.ts: rename legacy-named collections to canonical (preserves IDs + instance bindings); same-name dupes collapse to the one with most variables, losers deleted only when zero consumers, else warned for manual resolution. Surfaces results via figma.notify.
Pending added:
  - Visual QA pass on 5E/5F (Popover slot, Select trigger+content) — needs eyes-on in Figma after regenerate
  - DropdownMenu/ContextMenu/Menubar/Combobox could inherit the Select rebuild's trigger+toggleable-content pattern (~30 min when revisited)
  - Basic-vs-Grouped Select as actual variants (ComponentSet promotion) — deferred
  - Opacity propagation through inherited text-fill cascade (currently static frames only)
Pending resolved:
  - Card footer width bug (instances 96px instead of 384px inside Card)
  - bg-muted/50 rendering fully opaque (opacity was being stripped at parse)
  - Icon slot frames stuck at 100×100 inside Button instances
  - Duplicate variable collections across foundation + CVA-axis pipelines
Next:
  - Sean clears existing Variables collections, regenerates from scratch to verify Bundle 7 produces a single canonical set
  - Visual QA on Card footer + Popover + Select after regenerate
  - Pick next bundle direction: dropdown-family rollout, ComponentSet variants, or different theme entirely
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-05-11
Machine: Personal MacBook Pro (Voyager-2)
Surface: Claude Code (Mac desktop app)
Project(s): Legion (13-legion) — codebase extraction + heavy visual-fidelity pass
Artifacts:
  - 00-bootstrap/setup/gitconfig.template — added `[includeIf "gitdir:~/Projects/"] path = ~/.gitconfig.personal` so future repos under `~/Projects/` auto-pick personal identity (snds + noreply email)
  - 07-projects/13-legion/SESSION-STATE.md — rewritten to reflect new code home; design references stay in workspace, code lives at /Users/snds/Projects/Legion
  - external: https://github.com/snds/legion — new private repo, 22 commits this session on standalone Legion codebase (Three.js + TS + Vite). Initial import + ~21 visual-fidelity follow-ups.
Decisions:
  - Codebase extraction: fresh init history (no filter-repo from workspace), HTTPS remote via gh CLI auth (SSH wasn't set up on Voyager-2 yet). hello@snds.design rejected by GitHub email-privacy guard; switched to 570874+snds@users.noreply.github.com no-reply for all Legion commits. Long-term: gitconfig template now routes ~/Projects/ to personal identity which uses no-reply by default.
  - Design refs (Reference/, Screenshots/, Video/, Visual-Development/, docs/, SESSION-STATE.md) stay in workspace; code + runtime assets (src/, public/, Audio/, Fonts/, index.html, package*.json, tsconfig.json, vite.config.ts) moved to /Users/snds/Projects/Legion. Workspace 07-projects/13-legion/* was already gitignored so deletion is invisible to workspace git.
  - Galaxy visualization: procedural shader IS the disc (continuous diffuse with logarithmic spirals + bar + dust), particles are foreground "individual stars" on top. Real Milky Way structural fidelity: pitch ~13.4°, bar ~25° from Sun-GC line at ~5kpc length, exponential-disc particle distribution, +/-1kpc warp past 7.5kpc, LMC/SMC at compressed sky-correct positions, Sgr dSph tidal stream wrapping the disc twice.
  - Disc thickness via 9 stacked star layers + 8 interleaved dust layers (NormalBlending so dust actually OCCLUDES stars-behind in render order — not just dims own layer like the original inline dust). Per-layer noise seed + arm-phase rotation breaks the "5 identical stacked spirals" look that the user flagged.
  - Stars: per-particle aSize + Planckian color (pulled toward white for realism — most stars on dark sky read as near-white pinpricks). Circular soft-falloff sprite shape per user spec ("orbs/circles with sharp diffuse light falloff"). Doubled to ~160K particles.
  - 9-tier zoom hierarchy (surface, low-orbit, orbit, inner-system, outer-system, heliopause, sector, arm, galaxy) replaces previous 6-tier. Close-in tiers (surface/low-orbit/orbit) auto-scale camDist by focused-object bounding radius — fixes the "SURFACE tier dives into the sun" bug. Default boot auto-tracks the home habitable planet (Romulus in ε Eridani).
  - Object selection: ROOT-CAUSE was that none of createPlanetMesh/createMoonMesh/createBobMesh/createStarMesh/createSystemMarker/createAlienMarker were setting userData.type, so raycast's parent-walk silently discarded every hit. Fixed by seeding userData in each factory. Dblclick = focus current tier; shift+dblclick = warp to context-appropriate tier (planet→ORBIT, star→INNER SYSTEM, system→HELIOPAUSE, phenomenon→ARM).
  - Removed cool-blue post-processing tint: ColorGradingShader shadow/highlight tints zeroed, planet-surface night-side blue glow removed, ambient color → pure black. "Space is black" per explicit user note.
  - Camera: adaptive FOV by camDist (32° telephoto close → 72° wide galactic), finer zoom step (0.012 plain wheel, 0.003 Shift, 0.04 Ctrl/Alt), hotkeys 1-9 snap to named tiers.
  - Per-layer-uniform pattern offsets (uLayerSeed + uLayerArmShift) are the right answer for stacked-disc volume — NOT extra layer count alone. 9 layers with identical patterns read as 9 concentric spirals; same 9 layers with per-layer noise/rotation read as one continuous slab.
Pending added:
  - Differential rotation of arm pattern at high time compression (deferred — needs uTime-driven vertex shader)
  - Andromeda/M31 (deferred — needs extragalactic tier with separate scale ~1Mpc/WU)
  - Local Bubble cavity around Sol (deferred — physical scale falls in a "gap" between sector and outer-system tiers)
  - Per-arm asymmetric pitch (deferred — Sgr/Perseus only differ by ~1.5°, visually marginal)
Pending resolved:
  - None at the workspace level (this session was all Legion-scoped).
Project status changes:
  - Legion (13-legion): "V1 prototype seed" → "Standalone repo + galaxy visualization pass complete (22 commits, sector→arm→galaxy seamless, Powers-of-10 transitions, real-MW structural fidelity)"
Next:
  - On next Legion session, work likely shifts from galaxy-scale visualization to system-scale gameplay (factory building, RTS combat, Bob mechanics) per the original V1 scope. Or further refinement of the close-in tiers (Local Bubble, planet surface terrain).
  - The workspace's `.git` pointer on Voyager-2 needed local repointing this session (sean.sands path vs snds path mismatch). Worth a future-machine note in 08-knowledge/cross-domain/workspace-infrastructure.md if there's a portable fix.
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-05-07 (cont.)
Machine: Work MacBook Pro (main, going forward — CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app)
Project(s): Workspace Infrastructure (post-migration follow-ups)
Artifacts:
  - .claude/hooks/dispatcher.py — `_ensure_executable_bits()` self-heal at session-start; HOSTNAME_MAP gains CS-K746DRWXY1 (main work laptop going forward) and annotates CS-KQ23N94M0W as the loaner
  - 08-tools/{drive-audit,drive-monitor}.py — relocated from ~/drive-sync-tools (which now holds symlinks)
  - 08-tools/README.md — usage + when-to-use for the audit/monitor scripts
  - 00-bootstrap/setup/setup-identity.sh — idempotent two-account SSH setup; generates keys, writes ~/.ssh/config, prompts for two pubkey pastes, verifies both connections
  - 00-bootstrap/setup/gitconfig{,.personal,.work}.template — global ~/.gitconfig with `[includeIf "gitdir:..."]` directory-routed identity
  - 00-bootstrap/setup/README.md — Step 4 in "Manual steps after install" now points at setup-identity.sh
  - .gitignore — selective whitelist for 08-tools (README + drive scripts only); figma-cli-main and compile-cursor-rules.py stay ignored
Decisions:
  - Self-heal over `core.fileMode = false`. Drive's exec-bit stripping is environmental, but silencing all mode tracking workspace-wide is a bigger hammer than needed. The dispatcher restores +x on tracked-100755 files instead, preserving real mode tracking for intentional changes.
  - Selective git-track in `08-tools/`. Default-ignore stays (vendor + per-machine); just whitelist drive-audit/monitor + README so cross-machine utilities have version history.
  - Symlinks at ~/drive-sync-tools/ keep the convenience path on macOS without forking the canonical version. Workspace copy is source of truth.
  - setup-identity.sh hardcodes the two GitHub identities (snds + sean-sands-centric) rather than prompting. Loaner cycles change hostnames, not identities.
  - gitconfig's includeIf routes ~/personal/** and ~/work/**. The Claude Workspace lives at ~/.git-stores/... — neither pattern catches it, so it stays on repo-local config (intentional; identity is anchored regardless of host).
Pending resolved:
  - Move ~/drive-sync-tools/ into 08-tools/ (with README + gitignore whitelist)
  - Author 00-bootstrap/setup/setup-identity.sh (idempotent two-key pattern)
  - Author ~/.gitconfig template with includeIf blocks (3 templates in 00-bootstrap/setup/)
  - Confirm dispatcher.py exec-bit fix sticks — superseded by self-healing implementation
Project status changes:
  - Claude Workspace Infrastructure: Active → Active (next-machine setup is now a single re-runnable script + self-healing dispatcher)
Next:
  - On next machine setup: run setup-identity.sh after Drive sync settles, then the workspace clone steps in 08-knowledge/cross-domain/workspace-infrastructure.md
  - Watch for whether Drive re-strips dispatcher.py mode (now self-healing logs to stderr if it does — quiet otherwise)
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-05-07
Machine: Work MacBook Pro (main, going forward — CS-K746DRWXY1)
Surface: Claude Code (Mac desktop app)
Project(s): Workspace Infrastructure (laptop migration)
Artifacts:
  - ~/drive-sync-tools/drive-audit.py — single-pass placeholder/sync audit (per-machine, outside Drive)
  - ~/drive-sync-tools/drive-monitor.py — live sync monitor; auto-exits when 0 placeholders + size stable for 2 ticks
  - ~/.ssh/config + id_ed25519_personal + id_ed25519_work — two-identity GitHub SSH alias setup
  - ~/.git-stores/claude-workspace-system/ — workspace gitdir, cloned via --separate-git-dir
Decisions:
  - Drive placeholder detection on macOS uses UF_DATALESS chflag (0x40000000); `find -flags +dataless` or os.scandir + st.st_flags & flag
  - Single-pass Python scan is required during heavy sync — bash 4-pass `find` version did not finish in 10+ min on 125K-file workspace; one Python pass took ~37 min while still syncing
  - Two-identity GitHub pattern: separate SSH key per account; `~/.ssh/config` alias (`github.com` → snds, `github-work` → sean-sands-centric); repo-local git identity, no global
  - Workspace anchors to PERSONAL identity regardless of host laptop (snds / 570874+snds@users.noreply.github.com), enforced via repo-local config in the gitdir
  - Drive strips macOS executable bits in transit (dispatcher.py mode 100755 → 100644 on this fresh laptop); `chmod +x` restores. No other tracked scripts were affected this round.
  - 99.98% of pending placeholders were in 07-projects/; system layer (00–06, 08-skills) synced fast. Bytes finished long before files (Drive prioritizes large files first).
Pending added:
  - Move ~/drive-sync-tools/{drive-audit,drive-monitor}.py into 08-tools/ now that sync is settled
  - Author 00-bootstrap/setup/setup-identity.sh codifying the two-key pattern for next machine setup (generate keys, write ~/.ssh/config, prompt for two pubkey pastes)
  - Author ~/.gitconfig with `[includeIf "gitdir:..."]` blocks for non-workspace repos that don't carry repo-local config
  - Extend 08-knowledge/cross-domain/workspace-infrastructure.md with Drive-sync-monitoring section + multi-identity GitHub section (done this session)
Pending resolved:
  - Drive sync on new main work laptop completed overnight — Obsidian no longer hangs on vault open
  - Workspace gitdir provisioned at ~/.git-stores/claude-workspace-system; remote `origin` reachable via personal SSH alias
Project status changes:
  - Claude Workspace Infrastructure: Active → Active (sync-monitoring tools + multi-identity GH pattern landed)
Deferred commits:
  - .obsidian/plugins/obsidian-excalidraw-plugin/data.json — content drift from another machine (Obsidian Git auto-backup territory); see Step 7.5 disposition
Next:
  - Move drive-sync-tools/ into 08-tools/ and add a SKILL/README pointing future-Sean at them
  - Build setup-identity.sh and ~/.gitconfig template
  - Confirm dispatcher.py exec-bit fix sticks across reboots (Drive may re-strip on next sync)
--- END BLOCK ---

---

--- SESSION BLOCK ---
Date: 2026-05-05
Machine: Work MacBook Pro
Surface: Cursor
Project(s): 05-C8-PLM (c8-plm/table-demo)
Decisions:
  - table-demo pinned to React 18 to match CDS @types/react 18.x; React 19 blocked until CDS updates declared peer types
  - tsconfig paths must map @centricsoftware/design-system → ../CDS/dist/index.d.ts; root package.json types field points at a missing file and npm overrides cannot deduplicate @types inside file: linked packages
  - Row type aliases (type T = DataTableRowType<T> & …) cause circular TS errors; correct pattern is interface T extends DataTableRowType<T>
  - PlmUnifiedTableDemo replaces four piecemeal examples with one unified CDS DataTable wiring all TanStack + CDS features in a single component
  - Row/column reorder handled at app state (drag handle + columnOrder array); CDS DataTable has no built-in columnDnD or rowDnD API
  - Matrix lane approximated with cellsMeta rowSpan/colSpan + enableSpans; group header span via GroupingConfig.spanColumns
Pending added:
  - Review PlmUnifiedTableDemo visually in browser against Figma Tables file for fidelity
Next:
  - Open browser at http://localhost:5174 and exercise all toolbar controls
  - Consider extracting textEdit/selectEdit inline-edit primitives into a shared utility for reuse
--- END BLOCK ---

--- NANO BLOCK ---
Date: 2026-05-04
Machine: Work MacBook Pro
Surface: Cursor
Context load only — no decisions or artifacts.
--- END BLOCK ---

--- SESSION BLOCK ---
Date: 2026-05-04
Machine: Work MacBook Pro
Surface: claude.ai web
Project(s): 00-obsidian, workspace infrastructure
Decisions:
  - Cursor workspace bootstrap architecture established: brain.mdc (always-on ritual), 01-agent-controller.mdc (reads open/writes Claude-only), 02-workspace-filesystem.mdc (protocol + paths)
  - MCP server named claude-workspace (not workspace-fs) to avoid Cursor built-in name collision
  - Symlink /Users/sean.sands/claude-workspace → Drive path to avoid spaces in MCP server args
  - Reads open to any model in Cursor; writes require Claude — softened from reads-also-Claude-only
  - Nano block for trivial sessions instead of skipping entirely — preserves cross-surface last-session accuracy
  - Obsidian plugin runtime files (core-plugins.json, plugins/*/data.json) removed from git tracking — auto-modified by Obsidian, not user content
  - ps-based parent process check added to surface detection — discriminates Cursor from VS Code (both set VSCODE_PID)
  - session-end SKILL.md: surface detection probe, [Machine/Surface] commit tags, Step 7.5 orphaned changes audit with attribution via git log
  - Stale worktrees deleted from 07-projects/00-obsidian/.claude/worktrees/ (5 orphaned full workspace copies)
  - compile-cursor-rules.py generates AGENTS.md from live context files; watch mode available
  - Dispatcher shim created at /projects/.claude/hooks/dispatcher.py — Cursor resolves $CLAUDE_PROJECT_DIR to /projects, shim delegates to real dispatcher
  - .cursorignore created — excludes worktree paths, archives, Obsidian internals from Cursor indexing
Pending resolved:
  - Cursor workspace bootstrap infrastructure (new)
Next:
  - Test claude-workspace MCP in fresh Cursor session — confirm both paths accessible, all 6 projects in ritual
  - Monitor /session-end duplicate in skill picker after worktree cleanup + Cursor restart
--- END BLOCK ---

---

### 2026-06-10 — Figma-repo-sync QA sweep + design-system consolidation to main

**Machine:** CS-K746DRWXY1 (unknown — not in hostname table; add if recurring)

**Projects:** Centric VMS UI (figma-repo-sync-plugin), design-system token consolidation, workspace frameworks.

**What happened:**
- Fixed the Badge `(?)` binding bug in figma-repo-sync (root cause: per-file `ensureScaffolding` churn during generate-all staled foundation aliases). Then a 6-issue QA sweep: Tabs 28M-px width clamp, orphan prune + inventory refresh, Label empty-master fix, "Property 1" axis rename, input Error-state derivation, variant spec-row. Builds 11.4.13–11.4.18 (468 tests).
- Storybook-vs-Figma visual QA pass (palette-review harness as reference + visual-qa-toolkit); per-component anatomy/props sweep across all 24 generated components.
- Consolidated tangled local/feature branches toward `main` using a new Integration & Review framework.

**Artifacts:**
- NEW `00-frameworks/07-integration-and-review-framework.md` (registered in 00-README + _FRAMEWORKS index)
- centric-ui `.qa-out/` reports (anatomy-sweep-per-component, badge-findings) + `.qa-venv`

**Decisions:**
- `main` adopts the Radix 3-tier token system wholesale (#82).
- Canonical figma-plugin lineage = the token-model branch carrying the QA fixes.
- Repo squash-merges → independent single-concern PRs (not stacked branches).
- Defer the cds→semantic sweep (context-dependent color roles; cds-* still works via #82 aliases).

**Merged to main:** #77 (grid-ssot radius — conflict resolved keep-both), #82 (3-tier tokens + Tailwind/CDS compat). Verified both survived intact in app.css.

**Open/queued PRs:** #83 (generator scripts) + #84 (plugin, incl QA fixes + .gitignore) — ready for review. #87 (caution tokens+variant) + #88 (palette-review harness, draft, stacked on #87).

**Pending added:**
- After #87 merges → retarget + rebase #88 (harness) onto `main`.
- cds→semantic full sweep — deliberate, design-reviewed, ~39 files.
- Table + EmptyState components never reached `main`; re-add their specs to the harness when they land.

**Next:** Sean merges PRs incrementally; handle rebases/retargets as they come.

---

### 2026-04-29 — Storybook + ds-docs go to GitHub: two open PRs, new private repo

**Sessions:** 1 (Work MacBook Pro — `CS-KQ23N94M0W`)
**Focus:** Took the design-system documentation work from this conversation thread (Storybook stories + Fumadocs site + content seeding) all the way to GitHub. Shipped two PRs on the centric-ui side, stood up a brand-new private repo for ds-docs, and got CI green on the inaugural ds-docs PR.

**Key decisions:**
- **Two PRs for centric-ui, sequential.** Storybook config + foundation stories first; component stories (22 + 3 feature) held until #1 merges. Cleaner review surface; standard workflow expectation.
- **ds-docs as separate private repo.** Different stack (Next.js vs Vite), different audience, different deploy. Lives at `cpes-software/ds-docs`, mirrors centric-ui visibility.
- **Branch off `origin/main`, not local main.** Local was many commits behind upstream — branching from `origin/main` picked up upstream test fixes (apiClient + keycloakService) for free and ensured PR diffs were against current.
- **Proprietary "All Rights Reserved" LICENSE for ds-docs.** Closed-source DS; no redistribution without written consent.
- **Branch protection on ds-docs `main`:** require PR + 1 approving review + linear history + conversation resolution; force-push and deletion blocked; admin bypass enabled (sole-contributor friendliness).
- **CI: `lint` + `types:check` + `build` on Node 20.** Concurrency-cancelled per ref.
- **Pin ESLint to `^9.39.3` in ds-docs.** Fumadocs scaffold pulled ESLint 10 which breaks `eslint-config-next@16` (bundled `eslint-plugin-react` calls removed APIs `scopeManager.addGlobals`, `contextOrFilename.getFilename`).
- **`ContentTabs` uses `@radix-ui/react-tabs` directly.** Fumadocs's Tabs wrapper deliberately omits `value`/`onValueChange` (groupId-based uncontrolled sync). Controlled binding to global doc mode required the primitive.
- **`DocMode` uses `useSyncExternalStore`.** Idiomatic React 18+ pattern for localStorage subscription; eliminates `setState`-in-`useEffect` (lint rule `react-hooks/set-state-in-effect`).
- **Storybook iframe theme sync via `preview-head.html` URL-globals parser.** Reads `?globals=theme:dark` from the URL and applies `.dark` synchronously before paint, plus a dark-mode `body { background: var(--sem-background) }` override to compensate for centric-ui's `@theme inline { --color-cds-gray-100 }` baking the light value. Theme-blind primitive utilities don't propagate dark overrides; dark mode only works through `--sem-*` token chain.

**Artifacts produced (cpes-software/centric-ui — branch `feat/storybook-foundations`, commit `acc8704`):**
- `.storybook/` — Storybook 10 config (main, manager, preview, preview-head)
- `app/stories/foundations/` — 7 foundation stories + `lucide-metadata.json` (1696-icon registry)
- `package.json` + lock — Storybook 10 deps, `storybook` / `storybook:build` scripts, vitest browser-mode integration, `@storybook/react` explicit (knip)
- `vitest.config.ts` + `vitest.shims.d.ts` — projects split (app tests + storybook browser tests)
- `tsconfig.json` — `.storybook/**/*` in include
- `.gitignore` — allow `.storybook/`, ignore `storybook-static/`
- 22 component stories + 3 feature stories (`alert-dialog`, `dialog`, etc. + `FileIcon`, `UploadDropzone`, `PlaceholderWidget`) — uncommitted, queued for PR #2

**Artifacts produced (cpes-software/ds-docs — new repo):**
- Initial commit `3c52630` — Fumadocs scaffold + 8 foundation MDX + 22 component MDX + 4 patterns MDX + custom blocks (`Callout`, `DoDont`, `Anatomy`, `Spec`, `PropTable`, `ContentTabs`, `StorybookEmbed`) + foundation native layouts (`ColorPalette`, `SemanticTokens`, `TypeScale`, `TypeWeights`, `TypeSpecimens`, `SpacingScale`, `RadiusGrid`, `ShadowGrid`, `ThemeTokenMap`) + `DocModeProvider` + `DocModeToggle`
- README polish `3acf41c` — replaced create-fumadocs-app boilerplate with real description (two-tool setup, content structure, custom blocks, mode toggle, dogfooding, contribution template)
- LICENSE + `.github/workflows/ci.yml` — branch `chore/license-ci`, commits `3af0e0c` and `bf24c38`

**Live PRs:**
- centric-ui #34 — https://github.com/cpes-software/centric-ui/pull/34 — Storybook setup + foundation stories — **awaiting review**
- ds-docs #1 — https://github.com/cpes-software/ds-docs/pull/1 — LICENSE + CI — **CI green, awaiting merge**

**Cross-session memory updates:**
- `~/.claude/CLAUDE.md` — added "Always link external references" operating principle (cross-cutting, all sessions). Trigger: every PR / issue / branch / workflow run / ticket / dashboard reference includes its URL.
- `~/.claude/projects/.../memory/project_ds_docs_admin_todos.md` — created. Tracks open admin items: CODEOWNERS (waiting on Sean for reviewer list), required CI status check (post-first-green), production deployment + `NEXT_PUBLIC_STORYBOOK_URL`.

**Pending added:**
- Add CODEOWNERS to ds-docs once Sean provides the reviewer list per path.
- Mark `lint, types, build` as a required status check in ds-docs branch protection (CI is now green, ready to add).
- Wire up production deployment for ds-docs (Vercel suggested) + set `NEXT_PUBLIC_STORYBOOK_URL` for embeds.
- Open centric-ui PR #2 (component stories) once #34 merges.

**Pending resolved:**
- Storybook installed and configured in centric-ui (was a long-standing TODO).
- Foundation stories live (7 + icon browser).
- ds-docs site stood up end-to-end (Fumadocs + content + mode toggle + dogfooded tokens).
- ds-docs README, LICENSE, CI, and branch protection all in place.

**Project status changes:**
- Centric Design System: "Storybook + ds-docs documented locally" → "Two PRs in flight; ds-docs is a private GitHub repo with CI + branch protection."

**Next:**
- Sean reviews ds-docs #1 and centric-ui #34. After ds-docs#1 merges, Claude marks the CI status check required via `gh api repos/cpes-software/ds-docs/branches/main/protection`. After centric-ui#34 merges, Claude opens centric-ui PR #2 with the 25 component stories.

---

### 2026-04-28 (cont.) — Phase 2 skills + 08-knowledge vault + active surfacing system

**Sessions:** 1 (Work MacBook Pro — `CS-KQ23N94M0W`, continuation across context compaction)
**Focus:** Completed Phase 2 skill hubs (lead-devops-engineer + lead-3d-designer, 14 spokes total), scaffolded 08-knowledge/ as a new vault layer, seeded it with 7 foundational knowledge entries harvested from all session/project context, then wired a three-tier surfacing mechanism so knowledge entries are read proactively, not just written.

**Key decisions:**
- **Phase 2 spoke completion via fill-in agents.** Original Phase 2 agents created directories but left 9 spokes empty. Two targeted fill-in agents wrote the missing content; the original devops agent completed asynchronously and was preferred over the fill-in for devops (fill-in stopped). 3D agent wrote 2 new spokes; 3 others were found to have already landed from the original agent.
- **08-knowledge/ as a distinct vault layer.** Skills = how-to (operational). Context = session/project state. Knowledge = what was learned from real work (durable, cross-session insights). Kept strictly separate — entries capture the *why*, not the *what to do*.
- **Three-tier surfacing system for knowledge.** (1) _INDEX.md injected into SessionStart context so Claude knows what exists at boot. (2) KNOWLEDGE_HINTS dict in dispatcher.py maps 15 trigger keywords to entry paths — fires alongside TRIGGER_WORDS skill hints on UserPromptSubmit. (3) CLAUDE.md rule requiring knowledge entry read before domain work begins.
- **session-end Step 5: harvest knowledge.** New protocol step added to /session-end skill — scans for durable learnings at close-out and creates/updates 08-knowledge/ entries before committing.
- **08-knowledge/ added to .gitignore whitelist.** Was blocked by the catch-all `*` rule; added `!08-knowledge/` + `!08-knowledge/**` so entries are tracked in git.

**Artifacts produced:**
- `02-skills/lead-devops-engineer/SKILL.md` + 6 spokes (devops-ci-cd, devops-container-orchestration, devops-observability, devops-infrastructure-as-code, devops-release-engineering, devops-cost-optimization)
- `02-skills/lead-3d-designer/SKILL.md` + 6 spokes (3d-modeling-fundamentals, 3d-materials-shading, 3d-lighting-rendering, 3d-rigging-animation, 3d-spatial-design-for-games, 3d-asset-pipeline)
- `02-skills/skills-manifest.json` — 180 → 194 skills
- `08-knowledge/_README.md` + `_INDEX.md` — vault structure + documented surfacing mechanism
- `08-knowledge/cross-domain/workspace-infrastructure.md` — Drive+Git topology, hook dispatcher, desync bug fix
- `08-knowledge/cross-domain/workflow-patterns.md` — stale-content review, 3-bucket pending, audit_skip, session habits
- `08-knowledge/design/centric-plm-design-system.md` — DS strategy, scale, Ark UI decision, token architecture
- `08-knowledge/design/centricsymbols-icon-font.md` — 4-axis variable font architecture, pipeline, COLRv1
- `08-knowledge/design/meridian-ds-prototype.md` — token system, ARIA coverage, WCAG results
- `08-knowledge/engineering/centric-plm-codebase.md` — confirmed tech stack, dual frontend, analysis structure
- `08-knowledge/game-dev/legion-architecture.md` — Three.js+WebGPU stack, V1 scope, 3D asset context
- `.claude/hooks/dispatcher.py` — KNOWLEDGE_INDEX + KNOWLEDGE_HINTS constants; _INDEX.md in SessionStart context; knowledge hints in handle_user_prompt()
- `.claude/skills/session-end/SKILL.md` — Step 5 (harvest knowledge), Step 7 git add includes 08-knowledge/, Step 7→8 renumber
- `CLAUDE.md` — Knowledge Vault section added; read-before-work rule added
- `.gitignore` — 08-knowledge/ whitelisted

**Pending resolved:**
- Phase 2 skill hubs (lead-devops-engineer + lead-3d-designer) — complete ✓
- 08-knowledge/ vault scaffolding — complete ✓
- Knowledge vault active surfacing system — complete ✓

**Project status changes:**
- Claude Workspace Infrastructure: Active — auto-commit safety + worktree-cleanup hardened → Active — knowledge vault layer live (08-knowledge/ + 3-tier surfacing system)

**Next:**
- Act on Opus 4.7+ skill audit findings (report at `04-artifacts/active/skill-network-audit_opus-4.7_2026-04-21.md`) — highest-leverage: extract ~200 lines of design theory from ds-advisor + resolve ds-advisor/design-engineer trigger overlap
- Add framework-layer pointers to 6 highest-leverage skills
- Seed `07-projects/04-claude-figma-plugin/SESSION-STATE.md`
- Build `visual-qa-toolkit` skill (dedicated session)
- Data table cell anatomy + state matrix (PLM work)

---

### 2026-04-27 (cont.) — Drive-sync hardening: dispatcher safety guard + worktree auto-cleanup

**Sessions:** 1 (Windows Desktop — `Enterprise`, continuation of earlier session)
**Focus:** After the audit-and-merge work, hardened the SessionEnd auto-commit against two failure modes that hit during the same conversation: Drive's stat-cache lying to git (phantom entries) and stale worktree checkouts diverging from HEAD. Both would have caused `git add -A` to commit fictitious deletions and corrupt main. Designed defense-in-depth around the symptom + fixed the upstream root cause that created the legacy worktree mess.

**Key decisions:**
- **Tier-1 safety guard ships first; Tier-2 (off-Drive worktrees) explored second.** Tier-3 (`core.checkStat=minimal`) included as one-liner belt-and-suspenders but explicitly *not* a failover layer — Tier-1's content-hash fallback is the actual safety net.
- **Auto-cleanup runs at both lifecycle hooks.** SessionStart (in canonical workspace root) catches the *previous* session's worktree; SessionEnd catches *sibling* stale worktrees. Combined, any merged Drive worktree disappears within roughly one session of becoming stale. Idempotent — no-op when nothing eligible.
- **Off-Drive worktrees are considered parked work; never auto-removed.** Cleanup criteria is Drive-resident + fully merged + not the current worktree. Worktrees in `~/.claude-worktrees/` are out of scope.
- **STALE_DELETION_THRESHOLD = 5.** Heuristic for stale-worktree detection. Above this, the hook assumes the working tree is out of sync with HEAD and falls back to safe-paths regardless of Drive state.
- **Tier-2 wrapper (`claude-wt`) deferred.** Manual workflow + Claude Code feature request [#28242](https://github.com/anthropics/claude-code/issues/28242) tracked. Lower priority now that the cleanup keeps Drive worktrees from accumulating.

**Artifacts produced (this session-continuation):**
- `.claude/hooks/dispatcher.py` — major hardening:
  - `_classify_worktree_state()` detects phantom git-status entries (Drive desync) + excessive deletion count (stale worktree)
  - `_content_hash_stage()` uses `git hash-object` + `update-index --cacheinfo` to bypass stat-cache when staging the safe-paths allowlist
  - `_write_desync_notice()` / `_read_desync_notice()` write+surface a notice file at `.claude/state/desync-notice.md` flagged on the next SessionStart
  - `_ensure_drive_safe_git_config()` sets `core.checkStat=minimal` + `core.trustctime=false`
  - `_cleanup_stale_worktrees()` auto-removes Drive-resident worktrees whose branches are fully merged into main
  - `_is_inside_linked_worktree()`, `_list_worktrees()`, `_branch_fully_merged_into_main()` as supporting helpers
  - `ensure_local_gitdir()` now skips `.git` pointers containing `/worktrees/` — fixes the upstream bug that broke linked worktrees by stomping their per-worktree gitdir
  - `handle_session_end()` rewritten to use the safety guard before `git add -A`
  - `handle_session_start()` runs cleanup (only when not inside a linked worktree)
  - `build_session_start_context()` + new `_format_worktree_cleanup_notice()` thread cleanup results into the SessionStart notice block
- `.claude/skills/session-end/SKILL.md` — added "Worktree auto-cleanup (informational)" section documenting the new behavior

**Commits pushed:**
- `1a65d97` — session-end log block from earlier in the conversation
- `f788b69` — Tier-1 auto-commit safety guard
- `f26e64c` — worktree auto-cleanup + `ensure_local_gitdir()` bug fix

**Pending added:**
- `claude-wt` ergonomic wrapper for off-Drive worktree creation (Tier-2 manual workflow ergonomics; deferred)
- Verify auto-cleanup actually fires on the three legacy worktrees at next SessionStart in workspace root

**Pending resolved:**
- (none — this work prevents future occurrences of the desync class of bug)

**Project status changes:**
- Claude Workspace Infrastructure: Active — audit cadence established → Active — auto-commit safety + worktree-cleanup hardened (Drive-sync class of bug closed)

**Next:**
- Open claude in canonical workspace root (`G:/My Drive/Claude Workspace/`) — first SessionStart there will auto-clean the three legacy worktrees and surface a notice
- Decide whether to ship `claude-wt` wrapper now or defer until Drive-worktree pain returns
- Resume active pending items (smoke-test installer on MBP, decide python binary strategy, act on Opus 4.7+ skill audit findings)

---

### 2026-04-27 — Workspace audit + skill-content consolidation + audit-skip mechanism

**Sessions:** 1 (Windows Desktop — `Enterprise`)
**Focus:** First `/optimize` run. Audited the brain end-to-end, then applied fixes with stale-content review pass before any archive: read-and-diff every candidate against its successor, migrate unique content into the live SKILL.md, only then archive the loose copy.

**Key decisions:**
- **Stale-content review is mandatory before archiving** — codified as Step 4a in `.claude/skills/optimize/SKILL.md`. Read both files, diff for unique sections, classify as clean-duplicate / stale-but-useful / stale-contradictory, and write a REVIEW-NEEDED.md note for anything with unique content.
- **`audit_skip: true` frontmatter flag** — workspace-wide opt-out mechanism for files Sean wants the audit to leave alone (cross-context personal references, scratch notes, drafts). New Step 1.5 in the optimize skill grep-builds the skip-list and surfaces opt-outs in the report. First user: `_CHEATSHEET.md`.
- **Style-binding content belongs in `figma-style-binding/SKILL.md` itself** — not a hub skill, not a parent. The skill name already names the topic; splitting variable-binding knowledge across multiple skills hurts discoverability.
- **Pending items restructured into three buckets** — Active (next actions), Deferred (resurface on context match), Recently resolved (prune at next /optimize). Replaces the prior 5-bucket / chronological structure.

**Artifacts produced (this session):**
- `06-context/audit-log.md` — first entry written: 9 findings (P0:1, P1:5, P2:3), 8 fixes applied, 4 carried for review, then a follow-up integration round
- `02-skills/figma-ds-generation-pipeline/SKILL.md` — Step 0 (Stack Selection), Radix Base Color Architecture (914 primitives), and Radix Semantic Scale Binding Map merged in from the loose `figma-ds-generation-pipeline.md`
- `02-skills/figma-style-binding/SKILL.md` — Effect Style binding, Node Property binding, Gradient binding workaround, Debugging section, Font loading errors merged in from the loose `figma-style-binding.md`
- `02-skills/design-engineer/SKILL.md` — line 283 reference `~/.claude/skills/ds-stack-router/` redirected to `figma-ds-generation-pipeline/SKILL.md` § "Step 0: Stack Selection"
- `.claude/skills/optimize/SKILL.md` — added Step 1.5 (audit-skip opt-out) and Step 4a (stale-content review)
- `_CHEATSHEET.md` — added `audit_skip: true` + `audit_skip_reason` frontmatter
- `06-context/project-context.md` — Pending Items section restructured into Active (9) / Deferred (5) / Recently resolved (6); _Last updated_ 2026-04-25 → 2026-04-27; "first commit pending" line corrected
- `02-skills/_archive/duplicates_2026-04-27/` — 7 loose figma .md files archived (5 strict duplicates + 2 post-merge); `REVIEW-NEEDED.md` rewritten as a "Resolved 2026-04-27" record of what migrated where
- `02-skills/_archive/_deprecated_workspace-bootstrap-updated_2026-04-21/` — moved
- `02-skills/_archive/legacy-packages/workspace-bootstrap.skill` — moved
- `_archive/Repo.md` — moved (single-line URL captured elsewhere)
- Worktree-pinned `CLAUDE.md` — added `/optimize` line to slash-command list to match root CLAUDE.md

**Pending resolved:**
- Clean up duplicate skill files at `02-skills/` root (originally pending from 2026-04-21)
- Verify Drive MCP reads GDocs as fallback on Web/iOS — closed as low-value; DC + Drive sync is the working path

**Pending added:**
- Migrate (or delete) the two loose `figma-*.md` files flagged in REVIEW-NEEDED.md → resolved same session
- Seed `07-projects/04-claude-figma-plugin/SESSION-STATE.md` (split out from the broader "seed remaining SESSION-STATEs" item; remaining seeds 03-omni, 12-MCS, 15-DavinciRemake deferred)

**Project status changes:**
- Claude Workspace Infrastructure: Active — topology stabilized → Active — audit cadence established (first `/optimize` run logged; audit-skip mechanism live; stale-content review codified)

**Next:**
- Smoke-test installer on work MBP
- Decide Python binary strategy (recommendation: standardize on `python3` + Windows shim)
- Act on Opus 4.7+ skill audit findings + framework-layer pointers (bundle into one session)
- Build `visual-qa-toolkit` (dedicated session)

**Worktree note:** This worktree's index is desync'd from `main` (Drive sync race). Many phantom `M`/`D` entries appear in `git status` for files this session never touched. Auto-commits `1ca3098` and `312ebed` already captured this session's substantive work to `origin/main`. Do not `git add -A` from this worktree — it would commit phantom deletions.

---


**Sessions:** 1 (Windows Desktop — `Enterprise`)
**Focus:** Discovered system-layer files had been moved into `07-projects/00-obsidian/` (Sean had treated the project folder as the integration itself). Restored deployed-vs-project distinction: integration deploys to workspace root where Claude Code, Obsidian, and git expect their config; project workspace holds design history only. Consolidated installer + Obsidian templates + integration architecture doc into `00-bootstrap/`. Updated path refs everywhere. Configured git identity, renamed `master`→`main`, first commit + push to GitHub.

**Key decisions:**
- **Deployment location ≠ project location.** Integration is a cross-Claude ecosystem tool. Deployed files live at workspace root (Claude Code finds `CLAUDE.md` and `.claude/` by walking parents from CWD; Obsidian identifies a vault by `.obsidian/`; git wants `.gitignore` next to `.git/`). Project folder `07-projects/00-obsidian/` holds design/state docs only — same pattern as any installable tool.
- **`00-bootstrap/` is the home for installer + integration scaffolding.** Coexists with the legacy March-bootstrap files; not renamed, not archived.
- **Track `07-projects/00-obsidian/` in git** — the only `07-projects/` subfolder tracked. Integration's design history is part of the system layer.
- **Dispatcher session-end commit simplified to `git add -A`.** `.gitignore` is now well-scoped enough to be the single source of truth (no more explicit whitelist drift).
- **Repo-local git identity:** `snds` / `570874+snds@users.noreply.github.com`. Keeps workspace identity separate from work-machine git defaults; preserves email privacy in public commit log.
- **Filter Drive virtual files** (`.gdoc`, `.gsheet`, etc.) from git — they can't be read on Windows (no real bytes; served by Drive's filesystem driver).
- **Branch `main` not `master`** for the new repo (matches GitHub default).

**Artifacts produced (this session):**
- `07-projects/00-obsidian/SESSION-STATE.md` — per-template; reflects 2026-04-23 build + 2026-04-25 restructure
- `07-projects/00-obsidian/README.md` — explains deployed-vs-project distinction; links to architecture doc
- `.gitignore` — rewritten for new layout; removed obsolete `setup/` and `templates/` un-ignores (now under `00-bootstrap/`); added `.gdoc`/`settings.local.json` ignores; added `07-projects/00-obsidian/` un-ignore
- `00-bootstrap/OBSIDIAN-SETUP.md` — directory tree + paths updated
- `00-bootstrap/setup/README.md` + `bootstrap.sh` + `bootstrap.ps1` — `YOUR-USER` → `snds`; `setup/` → `00-bootstrap/setup/`
- `.claude/hooks/dispatcher.py` — session-end commit simplified to `git add -A`
- `.obsidian/plugins/templater-obsidian/data.json` — `templates/` → `00-bootstrap/templates/`
- `CLAUDE.md`, `_HOME.md`, `_SKILLS.md` — template path references updated
- `06-context/project-context.md` — pendings marked resolved; Active Project entry updated
- `02-skills/skills-manifest.json` — auto-reconciled (1 added: `figma-mcp-tool-usage`; 4 changed: `design-system-ops`, `figma-api-pipeline`, `research`, `workspace-bootstrap`) — incidental drift, not from this session

**Pending resolved:**
- Confirm GitHub username + create `claude-workspace-system` private repo (`snds`, done)
- `git init` + first commit + push (done — 387 files, `main` branch, tracking `origin/main`)
- Seed `07-projects/00-obsidian/SESSION-STATE.md` + `README.md` (done)

**Pending added:**
- (none — this session resolved or carried existing items, didn't introduce new ones)

**Project status changes:**
- Claude Workspace Infrastructure: Active — integration layer deployed (2026-04-23) → Active — topology stabilized + first commit pushed (`main` on `snds/claude-workspace-system`)

**Next:**
- Smoke-test `00-bootstrap/setup/setup.command` on work MBP (Sean's next session)
- Decide Python binary strategy (`python` vs `python3` + Windows shim) — recommend (b)
- Document community-plugin enablement step in daily flow
- Then: act on 2026-04-21 audit findings; seed remaining SESSION-STATE files

---

### 2026-04-23 — Obsidian + Claude Code integration (vault + hooks + installer)

**Sessions:** 1 (Windows Desktop — `Enterprise`)
**Focus:** Stand up Obsidian-as-vault + Claude Code-as-CLI integration on top of the existing Claude Workspace. Reference pattern from Mibii's dev.to article, adapted to the richer existing structure (60+ skills, 5 frameworks, DC+Drive sync, multi-machine).

**Architecture decisions:**
- **Vault = workspace root.** One source of truth. Obsidian, Claude Code, and Claude Desktop (via DC) all read/write the same filesystem.
- **Two skill systems coexist by design.** `02-skills/` stays for Claude Desktop (hub/spoke, manifest-synced). `.claude/skills/` new for Claude Code slash-commands (workflow automations).
- **Hands-off via Claude Code hooks.** `SessionStart` loads context, `UserPromptSubmit` surfaces trigger words, `Stop` stages session-log changes, `SessionEnd` auto-commits + pushes. Single Python dispatcher handles all events cross-platform.
- **Sync topology: Drive + Git layered, not either/or.** Drive stays as filesystem sync (handles binaries, zero migration). Git tracks system layer only (CLAUDE.md, `.claude/`, `.obsidian/`, `00-bootstrap`, `00-frameworks`, `01-shared-references`, `02-skills`, `03-preferences`, `06-context`, MOCs, `templates/`, `setup/`). Artifacts and projects stay out of Git — scoped via `.gitignore`.
- **Installer is single-file Python (stdlib only).** Wrapped by `.command`/`.bat` double-clickables and `bootstrap.sh`/`bootstrap.ps1` one-liners. Idempotent. Downloads Obsidian plugins directly from GitHub releases.
- **Windows hostname registered:** `Enterprise` → Windows Desktop. Updated in `workspace-bootstrap` and dispatcher.

**Artifacts produced (26 new files):**
- `CLAUDE.md` (root) — Claude Code context, link-heavy, ~120 lines
- `OBSIDIAN-SETUP.md` (root) — architecture doc + troubleshooting
- `_HOME.md`, `_PROJECTS.md`, `_SKILLS.md`, `_FRAMEWORKS.md`, `_CONTEXT.md` — MOCs with Dataview queries
- `.gitignore`, `.gitattributes` — scoped tracking of system layer only
- `.claude/settings.json` — hook config
- `.claude/hooks/dispatcher.py` — cross-platform hook dispatcher (Python stdlib only)
- `.claude/skills/today/SKILL.md` — `/today` daily note
- `.claude/skills/session-end/SKILL.md` — `/session-end` protocol
- `.claude/skills/reconcile/SKILL.md` — `/reconcile` multi-machine merge
- `.claude/skills/new-project/SKILL.md` — `/new-project` scaffolder
- `.claude/skills/framework-check/SKILL.md` — `/framework-check` critique
- `.obsidian/app.json`, `appearance.json`, `core-plugins.json`, `community-plugins.json`, `hotkeys.json`, `graph.json`, `plugins-manifest.json`
- `.obsidian/plugins/obsidian-git/data.json` — 15-min auto-commit/push/pull
- `.obsidian/plugins/templater-obsidian/data.json`
- `setup/setup.py` — installer (~350 lines, stdlib only)
- `setup/setup.command`, `setup/setup.bat` — double-clickable wrappers
- `setup/bootstrap.sh`, `setup/bootstrap.ps1` — one-liner fetchers
- `setup/README.md` — install flow + troubleshooting
- `templates/daily-note.md`, `project-readme.md`, `skill.md` — Templater templates
- `02-skills/workspace-bootstrap/SKILL.md` — edited: Windows hostname set to `Enterprise`, added note about Claude Code integration

**Pending added:**
- Confirm GitHub username (currently `YOUR-USER` placeholder in setup docs) and create private repo `claude-workspace-system`
- Run `git init` + scoped first commit + push to GitHub remote
- Smoke-test `setup/setup.command` on work MBP end-to-end
- Seed `07-projects/00-obsidian/SESSION-STATE.md` capturing this build
- Decide on Python binary strategy: currently hooks call `python` (works on Windows). macOS typically needs `python3` — recommend updating `.claude/settings.json` to use `python3` and having the Windows installer create a `python3` shim via `mklink` or PATH alias
- Community plugin enablement requires user consent on first Obsidian open — document this in the daily flow

**Pending resolved:**
- Verify Desktop Commander writes to Drive folder on Windows — confirmed (this session wrote 26 files to `G:\My Drive\Claude Workspace\`)
- Windows filesystem MCP / Desktop Commander setup — complete

**Project status changes:**
- `Claude Workspace Infrastructure`: Active — framework layer just deployed → Active — Obsidian + Claude Code integration layer deployed
- New project folder `07-projects/00-obsidian/` now has its purpose (was empty); to be formally registered in `project-context.md` next session on Mac

**Next:**
- Open this work on work MBP (`seansands.local`); Drive should have fully synced by then
- Answer GitHub username question; run `git init` + create + push private repo
- Double-click `setup/setup.command` to smoke-test the installer
- Seed `07-projects/00-obsidian/SESSION-STATE.md` and `README.md` registering the project in `_PROJECTS.md` MOC

---

### 2026-04-21 — Framework migration + audit + workspace extension

**Sessions:** 1 (Work MacBook — `seansands.local`)
**Focus:** Framework token audit, migration into `00-frameworks/`, skill network reference audit, Opus 4.7+ skill audit report, new framework-layer docs (README, team-practices, session-state template), `workspace-bootstrap` extension, per-project SESSION-STATE.md seeding, context-log refresh.

**Context:** This log is sparse between 2026-03-07 and today. Substantial work occurred in the interim (framework drafts, skill architecture shift to demand-driven loading, manifest reconciliation, multiple Figma plugin threads, CentricSymbols pipeline work, Legion development). Today's session is the first log entry since the March bootstrap checkpoint; earlier sessions either didn't write to this log or did so in GDoc_4 only. `project-context.md` has been refreshed alongside this entry to reflect current reality.

**Key decisions:**
- Framework numbering stable at 01–05. Future additions extend the sequence (06, 07…) or trigger a fresh migration session.
- Preservation-biased token audit validated: drafts were already well-edited; 0.6% reduction across 1,358 lines was the honest yield.
- `team-practices-and-decisions.md` lives in `00-frameworks/` (not as a framework, but as team-specific overlay referenced by Last-Mile Craft).
- `SESSION-STATE.md` lives per-project in `07-projects/[project]/SESSION-STATE.md`. Template spec in `00-frameworks/_session-state-template.md`.
- `workspace-bootstrap-updated/` directory archived as `_deprecated_workspace-bootstrap-updated_2026-04-21` (not deleted per the "preserve identity, never destroy" principle).

**Artifacts produced:**
- `00-frameworks/00-README.md` — orientation + compressed summaries (176 lines).
- `00-frameworks/01-aesthetic-lens.md` through `05-last-mile-craft-framework.md` — migrated + renamed + lightly audited.
- `00-frameworks/team-practices-and-decisions.md` — four-layer scaffold (193 lines).
- `00-frameworks/_session-state-template.md` — per-project operational state spec (174 lines).
- `00-frameworks/_migration-audit-notes_2026-04-21.md` — full audit log of what was cut, considered, preserved.
- `04-artifacts/active/skill-network-audit_opus-4.7_2026-04-21.md` — Opus 4.7+ audit report (203 lines).
- `02-skills/workspace-bootstrap/SKILL.md` — extended with framework awareness, SESSION-STATE.md loading, Write 5 at session end.
- `07-projects/13-legion/SESSION-STATE.md` (seed).
- `07-projects/14-variable-icon-font-generator/SESSION-STATE.md` (seed).
- `07-projects/02-centricPLM/SESSION-STATE.md` (seed).
- `07-projects/10-centric-UX-research/SESSION-STATE.md` (seed).
- `06-context/project-context.md` — full refresh reflecting current reality.

**Pending added:**
- Seed remaining active projects with SESSION-STATE.md (03-omni, 04-claude-figma-plugin, 12-MCS, 15-DavinciRemake per Sean's call).
- Act on Opus 4.7+ skill audit findings (5 prioritized items; highest-leverage is the ds-advisor extraction).
- Add framework-layer pointers to 6 highest-leverage skills (pattern documented in audit report).
- Clean up duplicate skill files at `02-skills/` root.
- Populate `team-practices-and-decisions.md` active layer as decisions surface.
- Build `visual-qa-toolkit` skill (dedicated session).
- Formally delete `_deprecated_workspace-bootstrap-updated_2026-04-21` if Sean confirms.

**Pending resolved:**
- Install workspace-bootstrap v3.1 skill. (Skill is current; no separate install needed.)

**Next:**
- Visual-QA-toolkit build in a dedicated fresh session — explicitly scoped separately per yesterday's handoff.
- Skill-network audit action pass is a separate follow-up (not urgent, but high-leverage).

---

### 2026-03-07 — Bootstrap check (session 2)

**Sessions:** 1 (Personal MacBook)
**Focus:** Session bootstrap only — no work completed

**Decisions:**
- role-and-context.md is missing from 06-context/ — needs to be created

**Pending added:**
- Create role-and-context.md in 06-context/

---

### 2026-03-07 — Workspace Architecture v3.0

**Sessions:** 1 (Personal MacBook)
**Focus:** Workspace bootstrap architecture redesign

**Key decisions:**
- Desktop Commander is available in Claude Desktop Chat — can read/write `.md` files
  to local Drive folder directly; Drive for Desktop syncs to all machines
- This replaces the Drive MCP read-only limitation entirely for Desktop environments
- Architecture: DC primary (read+write `.md`) → Drive MCP GDocs (fallback) → snapshot
- GDocs retained as read-only fallback mirrors for Web/iOS sessions
- Reconciliation workflow added: Session Blocks → end-of-day merge → DC writes result

**Artifacts produced:**
- `workspace-bootstrap-v3.0.skill`
- `GDoc_1_Preferences.md`, `GDoc_2_Role_and_Context.md`
- `GDoc_3_Project_Context.md` → replaced by `project-context.md`
- `GDoc_4_Session_Log.md` → replaced by `session-log.md`

**Pending added:**
- Install workspace-bootstrap v3.0
- Verify DC write access on all three machines
- Move `.md` context files into `06-context/` in Drive workspace

---

_[Entries added above this line by Claude via Desktop Commander]_


---

## Pruned resolved pending-items — 2026-07-23 (via /optimize)
_Moved out of `project-context.md` Pending Items (three-bucket model: resolved items pruned at audit). Full rationale/commit-shas preserved here._

- [x] ~~**Run the workspace fix session (FX-1..FX-14).**~~ Done 2026-07-09 (Personal MBP, same day). All 14 items committed or explicitly deferred — per-FX outcomes + commit shas in `06-context/audit-log.md` 2026-07-09 entry. Follow-ups spun out below: machine installs (Work MBPs + Windows), validation-harness re-run, FX-15 pre-beacon standards externalization, FX-16 ritual-token ABI, spine-file relocation (needs Sean's confirm), trigger-routes extraction.
- [x] ~~**Re-run the validation harness and compare scorecards.**~~ Done 2026-07-09 (delegated, targeted headless re-run of Phases 0–1 + carried-forward PASSes): both v1.0 FAILs now PASS by execution — compare scorecard in `05-artifacts/active/workspace_validation-report_v2.0_2026-07-09.md` (machine-local). Residuals R1–R3 noted therein, none actionable now. Prompt: `05-artifacts/active/workspace_validation-session-prompt_v1.0_2026-07-09.md`; compare against the 2026-07-09 report (boot FAIL · triggers FAIL · resolution PASS · audience PARTIAL · medium PARTIAL · Proofboard PASS · path PARTIAL). Pre-req: re-login Claude Desktop on Personal MBP (OAuth was stale — 401 blocked the fix session's live headless acceptance test; the offline evidence is in the fix(FX-n) commits). The parent-dir live test doubles as the harness's boot phase. Added 2026-07-09 (fix session).
- [x] ~~**FX-15 — externalize the pre-beacon global design standards.**~~ Done 2026-07-09: §0 working principles → `04-preferences/user-preferences.md`; §1–4 → `08-knowledge/design/davinci-ds-boilerplate.md`; §5 → `08-knowledge/engineering/nexus-monorepo-playbook.md`; both indexed with triggers. Original backup retained machine-locally. The doctor replaced `~/.claude/CLAUDE.md` (12.6KB of hard-won DS/design-engineering standards: Davinci boilerplate, token architecture, docs IA, technical playbook) with the managed beacon. Backup: `~/.claude/_retired/CLAUDE.pre-beacon-2026-07-09.md` (machine-local!). Route the content into the workspace per the ontology (likely `04-preferences/` + `08-knowledge/design|engineering/`) so it auto-loads again via workspace context instead of machine-local memory. Until then those standards load NOWHERE on this machine. Added 2026-07-09 (fix session, guardrail 5).
- [x] ~~**FX-16 — reconcile the ritual-token ABI with the CLAUDE.md ritual.**~~ Done 2026-07-09 (`0fb7c15`): the ABI line `[workspace: LOADED · …]` is now the ritual block's first line in CLAUDE.md + brain.mdc. The machine layer's audit hook keys on the frozen token `[workspace: LOADED · …]` (memory `decision-bootstrap-v2-guarantee`), but the workspace CLAUDE.md ritual renders `**✓ Workspace loaded**` — in-workspace sessions that follow only CLAUDE.md log MISS and the doctor nags. Decide: CLAUDE.md ritual gains the ABI line (likely), or the audit script accepts both tokens. One MISS already observed + acked 2026-07-09. Added 2026-07-09 (fix session, guardrail 5).
- [x] ~~**Curate `00-bootstrap/dist/beacon-repos.txt`**~~ Done 2026-07-09 via the new `00-bootstrap/beacon-enroll.sh` helper (`--sweep --apply`): all six candidates classified PERSONAL by remote (`github.com/snds/*`) and enrolled — beacon blocks written + committed + pushed in Davinci/MediaSentinel/Nexus/SNDS/Zuora; **Legion committed locally on its in-flight feature branch** (`fix/gas-volume-halffloat-banding`, no upstream) — beacon goes live on GitHub when that branch pushes/merges. Employer repos are auto-refused + recorded in `beacon-repos.ignore.txt`; the doctor's nag now names the helper command. Added 2026-07-06.
- [x] ~~**Mirror the Radix token architecture in figma-repo-sync-plugin `foundations.ts`.**~~ Done 2026-06-04 (Build 11.4.10, commit `2f88837` on `feat/radix-color-system`). Generator-driven (`scripts/sync-palette.mjs` → checked-in `src/palette.generated.ts`); `Foundations / Primitives` (single mode) + `Foundations / Semantics/<axis>`; self-healing migration (retire legacy + sweepUnseeded + split-brain resolve); shade→step binding. Dropped Tailwind shades + Radix hue-alpha from Figma (kept in CSS/TOKEN_PALETTE), kept all 24 families + overlays. Verified clean on a real main-branch regen (0 PIN-FAILURE). 460 tests. Detail in memory `project_figma-repo-sync-token-architecture`.
- [x] ~~**Smoke-test `00-bootstrap/setup/setup.command` on work MBP.**~~ Done 2026-04-28 — all binaries present, plugins installed, vault registered, SessionStart hook firing. Two fixes applied (see below).
- [x] ~~**Decide Python binary strategy for hooks.**~~ Done 2026-04-28 — chose option (b): `settings.json` now calls `python3`; `setup.py` creates a `python3.bat` shim on Windows installs.
- [x] ~~**Document community plugin enablement step.**~~ Done 2026-04-28 — confirmed user-consent step was already completed on work MBP on first Obsidian open.
- [x] ~~**Build `visual-qa-toolkit` skill.**~~ Done (observed built 2026-06-30 /optimize) — `03-skills/visual-qa-toolkit/` ships the ten scripts, `configs/` (default/Centric/Legion), `qa-suite.py` runner, `tests/`, README; registered in `skills.registry.json`. Paired with the new `native-visual-eval` skill (native-resolution capture, now framework #10) which runs *before* it.
- [x] ~~**Move `~/drive-sync-tools/{drive-audit,drive-monitor}.py` into `08-tools/`.**~~ Done 2026-05-07 — moved into `08-tools/`, whitelisted in `.gitignore`, README added; symlinks at `~/drive-sync-tools/` preserve the original path.
- [x] ~~**Author `00-bootstrap/setup/setup-identity.sh`.**~~ Done 2026-05-07 — generates both ed25519 keys, writes `~/.ssh/config`, prints pubkeys with paste targets, verifies both `ssh -T`, optionally installs the gitconfig templates. Idempotent.
- [x] ~~**Author `~/.gitconfig` template with `[includeIf "gitdir:..."]` blocks.**~~ Done 2026-05-07 — `00-bootstrap/setup/gitconfig.template` (global, with includeIf blocks) + `gitconfig.personal.template` + `gitconfig.work.template`. Routes identity by `~/personal/**` and `~/work/**`. Workspace stays on repo-local config.
- [x] ~~**Confirm `dispatcher.py` exec-bit fix sticks.**~~ Resolved 2026-05-07 by making the dispatcher self-healing: `_ensure_executable_bits()` runs at session-start and restores +x on any tracked-as-executable file Drive has stripped. Tested by re-stripping and re-running.
- [x] ~~**Kickoff Stream A + Stream C of the Mobbin enterprise-SaaS pattern audit.**~~ Done 2026-05-12 — Stream A (20 PLM-critical) fast pass + deep re-audit of 6 conditionals complete (5/6 gaps closed). Stream C (8 AI-forward) fast pass complete. 28/28 patterns graduate. Synthesis at `05-artifacts/active/enterprise-saas-pattern-synthesis_v0.1_2026-05-12.md`. Master operational entry shipped at `08-knowledge/design/enterprise-saas-design-patterns.md`, registered in `_INDEX.md` with 22 trigger words; cross-linked from `ds-advisor` and `design-engineer` SKILL.md.
- [x] ~~Confirm GitHub username and create `claude-workspace-system` private repo.~~ Done 2026-04-25 — username `snds`, repo created, first commit pushed to `main`.
- [x] ~~Seed `07-projects/00-obsidian/SESSION-STATE.md` + `README.md`.~~ Done 2026-04-25.
- [x] ~~Clean up duplicate skill files at `03-skills/` root.~~ Done 2026-04-27 — 5 strict duplicates archived; 2 (figma-ds-generation-pipeline, figma-style-binding) had unique content merged into their dir SKILL.md before archive. See `06-context/audit-log.md`.
- [x] ~~Verify Desktop Commander can write to Drive folder on all three machines.~~ Work MBP 2026-04-21; Windows `Enterprise` 2026-04-23. Personal MBP carried forward as Deferred.
- [x] ~~Windows filesystem MCP / Desktop Commander setup.~~ Confirmed 2026-04-23.
- [x] ~~Verify Drive MCP reads GDocs as fallback on Web/iOS.~~ Closed 2026-04-27 — DC + Drive sync is the working path; GDoc 1-4 in `00-bootstrap/` are read-only fallbacks. Resurface only if a Web/iOS session actually fails.
- [x] ~~Work MBP smoke test + python3 hooks fix + hostname registration.~~ Done 2026-04-28 — `CS-KQ23N94M0W` registered as Work MacBook Pro in dispatcher/setup/CLAUDE.md; hooks switched to `python3`; Windows shim added to installer.
