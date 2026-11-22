# Session Log — Sean Sands
_Authoritative source: this file (06-context/session-log.md)_
_Written by any agent at session end — the git checkout is the source of truth._
_Entries: newest first._

---

## How This Works

**Any agent reads this at boot** to surface pending items and last session context.
**Any agent writes to this** at session end — no manual paste needed; git is the source of truth.
**Reconciliation** ("reconcile sessions") merges blocks from concurrent sessions
into a single update, then writes the result here automatically.

Keep entries concise. This is a handoff log, not a journal.

---

## Session Entries

> _Older entries archived to [session-log-archive.md](session-log-archive.md) to keep this file cheap to read. Ask to see it only if you need history._






















































SessionID: 2026-10-28-mbp-696ee2-plan13

## 2026-10-28 — Plan 13 and W0–W2 merged · Claude Opus 5.5 / Claude Code / Work MBP

- **Asked:** plan a session handler for Synapse, then build W0, W1, W2 and the score from the work list, each on its own branch; then "reviewed. merge them"; then update the Synapse handoff.
- **Done:**
  - Plan 13 ([snds/synapse#20](https://github.com/snds/synapse/pull/20)) with both rounds of Sean's answers in §16.
  - W0–W2 and the score change merged in order ([#21](https://github.com/snds/synapse/pull/21)–[#24](https://github.com/snds/synapse/pull/24)).
  - A clean auto-merge left the app's allowlist count at 70 for 73 methods; [#28](https://github.com/snds/synapse/pull/28) fixed it on Sean's OK.
  - The Synapse baton records the work; outgoing entries moved to `history/2026-10.md` word for word.
- **Lesson:** after merging a stack, build main itself; a clean merge can still leave a fixed-size array count wrong.
- **Next:** Sean tries `sy sessions check` and the Projects work section; W3 after Stage 4, W4 after Stage 5.

SessionID: 2026-10-28-cloud-w6fan1-x

## 2026-10-28 — Round-2 notes held out; go on v3 and the Harnesses screen · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:**
  - The app's Harnesses screen wouldn't load.
  - Sean's notes on the five surfaces, written before the reports.
  - Go on v3 and on the Harnesses screen.
  - Round 3 only after the changes. Review tooling must never see his notes.
  - And: "what is c5?", since it was used without a link or explanation.
- **Done:**
  - snds/synapse#25: the screen's methods are allowed in the window, with a test. Merged; CI on main green.
  - The git lanes are installed on the Personal MBP, so `snds` repos get the GitHub route. `gh`'s active account had been the Centric one.
  - Trial §13 keeps only the method-level lessons; the notes and the point-by-point comparison are held out. The first draft of #54 had put them in the trial, which review agents read; it was rebuilt without them.
  - `plant.py seal-file` and `open-file` seal held-out notes to Sean's certificate.
  - lead-visual-qa: never read held-out material.
  - Explained c5 with its source. The rule it broke (Linked references; expand jargon) already exists, so this was a miss, not a gap.
- **Next:** Sean sends the public certificate; v3; the Harnesses screen; round 3.

SessionID: 2026-10-27-cloud-w6fan1-w

## 2026-10-27 — `visual-qa.review` v2 (D154) · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "merge and go on v2."
- **Done:**
  - Merged snds/workspace#52.
  - Built `visual-qa.review` v2 in Synapse (D154):
    - each interactive element and trigger is listed by id, and every state is held to them (c2);
    - a detail is counted at the scale it was viewed (c3);
    - every expectation is answered (c6, `review.expectations`).
  - The built-ins have 18 planted defects.
  - In the vault: `vqa review-captures` decides c7. Each capture is present and verified, and an intermediate isn't its end state. Calibration 63 of 63.
  - Ran the whole gate in a scratch store: a sound review passes, and round 2's faults fail c2, c6 and c7.
  - lead-visual-qa and trial §12 describe round 3.
- **Next:** Sean reviews and merges both PRs, rebuilds `sy`, re-trusts vqa, decides c5 on round 2, and runs round 3 in fresh sessions.

SessionID: 2026-10-27-cloud-w6fan1-v

## 2026-10-27 — Visual QA round 2 reviewed; four detector fixes · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** Sean ran R1–R5 and was satisfied (he gave his verdict after the reports, with no §8 rows); review round 2.
- **Done:**
  - Read the five round-2 transcripts and wrote [Review 2](../../07-projects/26-synapse/visual-qa-trial.md#11-review-2-2026-10-27), plus §8 rows R1–R5. The review procedure works: 79 findings, mostly sound and well classed. But `visual-qa.review` passes on the evidence's shape, not its coverage: states are counted per kind, captures are never looked at, and expectations go unanswered. R2 missed L3's debug readout. The protocol was neither verdict-first nor in fresh sessions.
  - Engine fixes:
    - a no-GPU dialog is an error page at any length;
    - `--state-kind intermediate` holds a transition part-way;
    - `--freeze` counts as frozen;
    - `image_sha256` binds a manifest to its PNG.
  - Calibration 60 of 60. lead-visual-qa: open every capture, literal checks under the gate, fresh sessions, no leaks.
- **Next:** Sean merges, re-trusts vqa, decides c5 on R1–R5, and says go or no-go on `visual-qa.review` v2.

SessionID: 2026-10-27-cloud-w6fan1-u

## 2026-10-27 — c4 on each run's own reference; the last detector bugs · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** "Go ahead with other build steps that don't require the things waiting on me."
- **Done:**
  - `vqa planted` decides the harness's c4: the reference must pass its own cuespec, then three fresh copies each get 2-4 planted defects, and a failing cue must cover each one. A miss names the box no cue looked at. `vqa.tool.json` runs it, and `vqa evidence --reference` puts the reference in the evidence folder.
  - Detector fixes:
    - an error page or an HTTP error never verifies;
    - `--full-page` passes its own verifier;
    - `_scale_px` no longer scales a horizontal target by width over height;
    - a cue may name its own `background` (a hex, or `"ring"`).
  - Calibration has 9 new cases: 59 of 59, 61 with tesseract.
  - The plant's region finder accepts 1x labels, judged by aspect.
  - Merged snds/synapse#17 on Sean's "merge both".
- **Next:** Sean merges snds/workspace#49, then re-trusts vqa after pulling (the hash changed). Claude: the `visual-qa.literal` v2 proposals.

SessionID: 2026-10-26-cloud-w6fan1-t

## 2026-10-26 — Context-bound visual review (D148); P41 · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked (Sean's rulings on Review 1):**
  - Visual QA must be context-aware and review the whole project: every state, trigger and intermediate state.
  - It infers the desired result from any bound context (code, references, northstars, plans), with no planning by him.
  - It considers details, needs enough resolution to decide, and tells visual issues from implementation, technical and solution risks.
  - Renaming his P37 is fine; give him device commands; re-trust after the fixes.
- **Done:**
  - Synapse D148 and `visual-qa.review`, with measured checks review.context, review.states, review.resolution and review.findings (12 planted defects). HE6 holds.
  - `vqa capture --steps --freeze --state-id --state-kind`, checked on a test page: hover, focus, active and triggered all distinct; freeze deterministic; a blank page never verified.
  - The procedure in lead-visual-qa; trial §10 with one-line prompts R1–R5.
  - P41: the Personal MBP is personal first for undeclared owners; the wall_guard case updated.
  - `personal_markers.terms` drops the app's name (name ledger).
- **Next:** Sean merges #47 and #17, pastes the device commands, re-trusts and runs R1–R5 verdict-first. Claude reviews round 2, opens the sealed-plant PR and wires c4.

SessionID: 2026-10-26-cloud-w6fan1-s

## 2026-10-26 — Visual QA review 1; I3 personal-content scan · Claude Opus 5.5 / Claude Code / cloud (remote session)

- **Asked:** review the local QA sessions with an eye on trusting visual QA; build the personal-content scan for Centric commits.
- **Review:** three reviewers read the twelve trial transcripts. The verdict is to stay provisional; the trial's §8 and §9 hold the log and the sorted findings.
  - About four runs had the engine deciding c2 and c4.
  - X1-v4 was a false pass before the gate, fixed in #41.
  - L3 is a likely false pass under the stop rule.
  - Sean's verdict was never written first.
  - Trust at `905345d23e68` is stale.
- **Built:**
  - `check-secrets.py --class personal-content` (I3), run by the floor at pre-push on employer remotes.
  - `personal_markers.terms` in devices.json.
  - Synapse's tool hash now covers the tool's whole folder.
- **Found:** Sean's local `181f8bb` adds a rule named P37, which collides with main's cloud P37.
- **Next:** the Review 1 fixes; Sean rules on L3 and the sealed plant, renames the local P37, re-pins, re-trusts after the fixes, and re-gates X1 and L4 verdict-first.





## Session Block — 2026-11-06 · Claude Opus 5.5 / Claude Code / Enterprise PC
SessionID: windows-harness-honest-2026-11-06

- **Did:** made `workspace-harness.py` safe and truthful on Windows. New `09-tools/win_compat.py` runs the gate chain in a throwaway home with no `gh` login and makes fixture stubs really intercept. A gate that cannot run says why and shows as SKIPPED; off Windows exit 3 stays a failure.
- **Real bugs fixed:** `profile_resolve._is_under` never matched on Windows, which switched off the employer path walls (seen in `backup-projects`). `pin_lib` needed `pwd`; its real-home guard now asks the OS, not an env var. `externals` sent Ctrl+C-class `os.kill(pid, 0)` risk is gone and it reads tracked-symlink placeholders. `nightly`'s pre-commit lane skipped itself on an export path error.
- **Incident:** before the sandbox existed, a self-test ignored its fake HOME and rebuilt the real `~/.claude/local-plugins/snds-local` with paths into a temporary worktree. Rebuilt from the main checkout with `build-local-skill-plugin.py --plugin`; no other real-home change found.
- **State:** verdict on the Enterprise PC is FAIL for one real defect (`07-projects/28-lockdown/roadmap.html` links `#d121`, which has no id; also on main, unrelated to Windows), with 15 gates named as not verified there. `core.longpaths` set in the main checkout's `.git/config` and in `bootstrap.ps1`.
- **Next:** Developer Mode on this PC would unlock the symlink gates; expect new honest failures behind them. Running one tool's `--self-test` alone on Windows is still outside the sandbox; use the harness or `test-validators.py`.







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
