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
