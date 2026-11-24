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


## 2026-11-24 — Warpcore project-first redesign closed out · Claude Opus 5.5 / Claude Code / Personal MBP

- Canvas https://claude.ai/artifact/1WceFzYJgeibDy5mUxVvzd is final at version 55. Sean approved all five redesigns.
- [PR 30](https://github.com/snds/warpcore/pull/30) was merged by Sean with its `check` and `backup` CI checks failing (likely the `sy-service` test timeouts). The new Warpcore coding thread should look at both.
- Details: [07-projects/32-warpcore/SESSION-STATE.md](../07-projects/32-warpcore/SESSION-STATE.md).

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

### 2026-11-06 — Plan 16, the change evaluator: approved and built through step 6a

## Session Block — 2026-11-06 · Claude Opus 5.5 / Claude Code / Enterprise PC
SessionID: windows-harness-honest-2026-11-06

- **Did:** made `workspace-harness.py` safe and truthful on Windows. New `09-tools/win_compat.py` runs the gate chain in a throwaway home with no `gh` login and makes fixture stubs really intercept. A gate that cannot run says why and shows as SKIPPED; off Windows exit 3 stays a failure.
- **Real bugs fixed:** `profile_resolve._is_under` never matched on Windows, which switched off the employer path walls (seen in `backup-projects`). `pin_lib` needed `pwd`; its real-home guard now asks the OS, not an env var. `externals` sent Ctrl+C-class `os.kill(pid, 0)` risk is gone and it reads tracked-symlink placeholders. `nightly`'s pre-commit lane skipped itself on an export path error.
- **Incident:** before the sandbox existed, a self-test ignored its fake HOME and rebuilt the real `~/.claude/local-plugins/snds-local` with paths into a temporary worktree. Rebuilt from the main checkout with `build-local-skill-plugin.py --plugin`; no other real-home change found.
- **State:** verdict on the Enterprise PC is FAIL for one real defect (`07-projects/28-lockdown/roadmap.html` links `#d121`, which has no id; also on main, unrelated to Windows), with 15 gates named as not verified there. `core.longpaths` set in the main checkout's `.git/config` and in `bootstrap.ps1`.
- **Next:** Developer Mode on this PC would unlock the symlink gates; expect new honest failures behind them. Running one tool's `--self-test` alone on Windows is still outside the sandbox; use the harness or `test-validators.py`.


















### 2026-11-24 — Synapse agent integration: one-click asks, all PRs merged

SessionID: 2026-11-24-personal-mbp-snds1c
HostSession: 506f5264-00a4-4528-bb1a-18617d77543b
--- SESSION BLOCK ---
Date: 2026-11-24
Machine: Personal MBP
Surface: Claude Code (desktop app, SNDS Apps project thread)
Project(s): 26-synapse, workspace tools
Summary: Wrote plan 21, one-click asks (choices plus a recommended choice, Reply in <app>, answer routes for any agent app: warpcore, mcp, hook, file; undo with a 10-second hold and 24 hours after). Sean approved it with every §8 recommendation (D285–D287). Changed vault-health so age alone never flags a note (workspace #125). After Sean raised the Actions budget, fixed the failing checks (name ledger, health skill wrappers, merge conflicts) and merged every open PR on his "merge when green". Coding order per Sean: Warpcore first, then Synapse.
Decisions: D285–D287 approved (one-click asks); knowledge stays fresh unless new evidence (vault-health).
Pending: Sean creates the Linear "Warpcore" OAuth app; Sean's L5d device checks; L8.13 waits on its SY-01 design.
Evidence:
  - Merged with green CI @ snds/synapse #256–#261, #262 (merged by Sean), #263; snds/workspace #125 — verified (gh pr view: MERGED; gh pr checks: pass)
--- END BLOCK ---

### 2026-11-06 — Spectacular specs readiness, Windows harness PR, Lockdown anchor fix

SessionID: 2026-11-24-enterprise-spx7k2
HostSession: 0d1d2d2a-10c5-4969-8989-66451c99089c
--- SESSION BLOCK ---
Date: 2026-11-24 (work 2026-11-06 to 11-07; closed out 11-24)
Machine: Windows Desktop
Surface: Claude Code
Project(s): 19-workspace-brain, 28-lockdown
Summary: Learned the Spectacular (Specs 2 / Anova) CLI and schema; built a readiness probe, a conformance validator and a Windows shim; audited the Centric SaaS PLM library read-only. Merged PR 91 (Windows harness) and fixed the Lockdown roadmap's broken D121 anchor.
Decisions:
  - Four conformance levels for specs: 0 Ready, 1 Valid, 2 Complete, 3 Round trip; report each separately.
  - Centric spec workspaces live in a Centric repo under centric-engineering, never in this vault.
  - No `specs render --overwrite` or `generate --remove` on a live library without Sean's word.
Evidence:
  - PR 91 squash-merged as 676fe7fe; all 4 CI checks green on it @ snds/workspace main — verified
  - Lockdown D121 link fix 67ef5acf; validate-status-anchors 0 errors @ workspace main — verified
  - Centric SaaS PLM Figma file: no writes (read-only audit) — verified
  - Close-out harness on Windows: FAIL, 4 tool self-tests (capability-trial, cloud_ready, review-harness, test-validators); this close-out changed only context markdown and rebuild outputs — unverified as pre-existing
Pending added:
  - ^pc-59 Land the Spectacular specs work: rebased and open as snds/workspace#128 (https://github.com/snds/workspace/pull/128)
Next:
  - Review and merge snds/workspace#128 (https://github.com/snds/workspace/pull/128) (^pc-59)
  - Sean: plugin license + CLI Bridge, keys in a gitignored .env, mode-axis decision, Centric license question
  - Republish the Lockdown roadmap artifact so it carries the D121 fix
--- END BLOCK ---

### 2026-11-24 — Warpcore coordinator: D12 Update button and free model providers

SessionID: 2026-11-24-enterprise-b31061
HostSession: 8ad29723-1d03-4117-98f8-9fccc6f9a0cf
--- SESSION BLOCK ---
Date: 2026-11-24
Machine: Windows Desktop
Surface: Claude Code
Project(s): Warpcore, Synapse, Unicron
Summary: Coordinator for the autonomous lanes (work ran 2026-11-08 to 11-10; closed out 11-24).
Decisions:
  - D12 one-click updates recorded in the Warpcore README; publish only after CI passes.
  - Free-tier providers: trusted first-party only (Groq, Cloudflare, OpenRouter, Gemini; DeepInfra paid); no resellers, no key pooling; tasks never use providers that may train. FreeLLMAPI used as reference data only.
  - The gateway generator no longer writes providers.json; Warpcore owns its provider catalog.
Evidence:
  - 3baf446 (Update button) deployed, self-test passed @ Unraid — verified
  - 6758234 + 1f79d9a (free and BYO providers) deployed, gateway restarted, live task-key call ok @ Unraid — verified
  - latest.json published @ snds/releases warpcore-main — verified
  - Generator fix 15e7f8c @ workspace main — verified
Pending resolved:
  - RELEASES_TOKEN 403 (warpcore secret held a different value; re-set by Sean)
  - Merged Unicron #76-#90, Synapse #87 #102 #103 #105-#107; remote context live on voyager
Next:
  - Update button stays off until the helper is set up: read:packages token, helper install, key in deploy/.env (tracker w7-05)
  - Connect free providers in Settings; check Groq/Gemini limits; OpenRouter training opt-out (inf-14)
--- END BLOCK ---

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

### 2026-11-22 — Vale: demo app for Mac, Mac icons, rail, settings page

SessionID: 2026-11-22-cloud-v4le2a
HostSession: session_0144yFcMoSfdF3X1gnyuaC76
--- SESSION BLOCK ---
Date: 2026-11-22
Machine: Cloud container
Surface: Claude Code (web)
Project(s): 24-vale
Summary: Built the Vale Demo app for Mac and shipped four UI rounds from Sean's feedback; every PR merged on his word.
Done:
  - snds/Vale #69 demo app for Mac (ADR-0072) + #70 its release-notes step (macOS bash 3.2 heredoc); demo-mac release live.
  - #71 rail opens to labels / closes to icons, floating context-sensitive "new" (ADR-0073).
  - #72 unicron 0.9 → 0.16: the Mac icon fix is unicron's own left-edge anchor; Vale's code-point stand-in removed; ADR-0073's cause corrected (ADR-0074).
  - #73 settings as a page with sections by name, area kept mounted, `?` keyboard shortcuts list, rail Commands removed (ADR-0075).
  - Fixed phase2b date test; re-rendered status-page reference docs; status page v29 → v35.
Decisions:
  - Sean: no code-point map in unicron (its 0.13.1 fix already covers WebKit); Vale tracks unicron releases instead.
  - Sean: settings sections listed by name only; context goes in the description under each section's header.
Next:
  - Nothing in flight from this session. Still Sean's: trademark search, Google OAuth client, Microsoft Entra app, menu-bar check, device spike (see the Vale status page "Waiting on you").
Evidence:
  - #69–#73 merged with green CI on their heads @ github.com/snds/Vale pulls — verified (read back 2026-11-22: all closed+merged; no open PRs from this session; no branch phase-2b-calendar exists — its PR #6 merged long ago).
--- END BLOCK ---

### 2026-11-22 — Synapse floorplan (code map) built and pointed to for every agent

SessionID: 2026-11-22-personal-mbp-mcp-7beb36
--- SESSION BLOCK ---
Date: 2026-11-22
Machine: Personal MacBook Pro
Surface: local-agent-mode-workspace-mcp 1.0.0 via workspace-mcp (claude-code)
Agent: Claude Opus 5.5 / Claude Code (desktop) / Personal MBP · claude-code · Personal MacBook Pro
Project(s): 26-synapse
Summary: Built a Floorplan code map of the Synapse repo (floorplan/, local to this Mac and kept out of git): 472 code files, 32 modules, 3 flows, a tour. Every file has a plain-language name and description. The health check found nothing serious. Things to know: crates/sy/src/main.rs is one 7,400-line file, and app/src/components/ProjectsView.tsx is 1,519 lines. Agents query it with `node floorplan/query.mjs find|show|path|overview`. Pointers: Synapse AGENTS.md (6d5ae05), the 26-synapse README row (a318d2a8), and a personal CLAUDE.local.md note. Nothing else is pending from this session.
Next: None. After big code changes, ask to "update the floorplan".
--- END BLOCK ---

### 2026-11-22 — Unicron motion layer: slices 6 to 11 merged (PR #100)

SessionID: 2026-11-22-personal-mbp-mcp-1b4238
--- SESSION BLOCK ---
Date: 2026-11-22
Machine: Personal MacBook Pro
Surface: local-agent-mode-workspace-mcp 1.0.0 via workspace-mcp (claude-code)
Agent: Claude Opus 5.5 (build) and Claude Fable 5.2 (close-out) · Claude Code · Personal MBP · claude-code · Personal MacBook Pro
Project(s): 29-unicron
Summary: Close-out of an old session (work done 2026-11-16; written 2026-11-22). Not yet on the Unicron baton, which stops at 2026-11-14.

- The Unicron motion layer is complete. Slices 1 to 5 merged earlier as snds/unicron #91, #93, #94, #95, #98. Slices 6 to 11 merged as one PR, [snds/unicron#100](https://github.com/snds/unicron/pull/100), on 2026-11-16 (merge commit `42517d4`, CI green: verify, motion, design-detect). The branch had Unicron 1.1 merged in first (`c585e9a`).
- What #100 added: a 1px press on Button, IconButton and a lone Toggle (`motion-push`); a fading Checkbox mark; one sliding indicator on line Tabs; Progress that scales instead of changing width; StatusOrb's needs-you ping as a scaled ring; phone sheet drag physics (release speed, overpull, spring settle) with helpers in `@unicron/ui/motion` (`releaseVelocity`, `shouldDismiss`, `releaseShare`, `rubberBand`); toasts leaving on `--motion-fast`; a new `RollingNumber`; an opt-in `motion-expressive.css` behind `data-motion="expressive"`; the motion page.
- The motion page is `docs/09-motion.md` (1.1 took 08 for its migration guide).
- Decisions Claude made alone, each listed in the PR body and easy to reverse: press is a 1px push, not a scale; the checkbox mark fades instead of drawing; the sheet stays on Base UI's Dialog, not Drawer (Drawer would be breaking); `tw-animate-css` is kept but deprecated until the next major; no ripple; the expressive press does not bounce; segmented Tabs get no sliding indicator.
- Licence rule still stands: the purchased motion pack is private; no pack text or demo code in the public repo.
- Not verified: the motion at real speed by eye, and the sheet drag on a real touch screen (tests used a mouse at phone size).
- Left in place, not deleted: worktree `~/Projects/unicron/.claude/worktrees/unicron-motion-plan-58d7e1` and branch `claude/motion-slices-6-11` (merged; safe for Sean to remove).
Next: Sean: look at the motion at real speed and try the sheet drag on a phone. Remove `tw-animate-css` in the next major. Revisit Drawer when a second part needs snap points. The Unicron baton (29-unicron/SESSION-STATE.md) still needs a one-line motion entry.
--- END BLOCK ---

### 2026-11-16 — Content harness: framework #20 and the content skill network

SessionID: 2026-11-22-personal-mbp-c7f20a
--- SESSION BLOCK ---
Date: 2026-11-16 (closed 2026-11-22)
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Agent: Claude Opus 5.5 / Claude Code (desktop) / Personal MBP
Project(s): workspace (no 07-projects baton)
Summary: Added framework #20 (Content Operating Model) for anything a person reads. Its disclosure ladder (here, on demand, elsewhere, team only) keeps the maker's why out of product UI. Also added content-foundations, the lead-content-designer hub (CONTENT.md contract), 8 content-* spokes, and 09-tools/content-check.py, which has a per-context profile and runs in CI and close-out. Fixed build-related.py so it skips a "## Related" heading inside a code block. Two cold reads of #20 by a fresh agent drove the clarity fixes. Merged as snds/workspace#116 (pushed and conflict-fixed by the cleanup session).
Next: None pending. Open: in the last full harness run, test-validators had one error that was not traced (possibly flaky).
--- END BLOCK ---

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

### 2026-11-09 — Visual design acuity: vqa checks, LCARS emulation attempts 05–08, Legion look review

SessionID: 2026-11-22-personal-mbp-18ec4f
HostSession: 7d480751-602a-42a8-bf26-7971dc5ffb2a
--- SESSION BLOCK ---
Date: 2026-11-09 to 2026-11-10 (closed 2026-11-22 at the request of the session-cleanup session)
Machine: Personal MacBook Pro
Surface: Claude Code (Mac desktop app)
Agent: Claude Fable 5 / Claude Code (desktop) / Personal MBP
Project(s): 20-lcars-generative-interface, 13-legion, 29-unicron (survey only), workspace (visual-prove-engine)
Summary: Started as a survey of eight external sources for Unicron DS patterns and gates, and became a study of how to judge visual design mechanically. Built four general checks in `vqa` (accents, balance, rhythm, field) on top of census and pathcheck; `vqa check` runs them all. Wrote one knowledge entry, `08-knowledge/design/visual-balance-and-reference-use.md`: read a surface as a field first (density, position, spatial relationships), parts second. Ran eight LCARS emulation attempts in a Figma test file; Sean called attempt 08 the closest yet to a true LCARS screen. Reviewed Legion's look against its 53 references and redrafted its northstar round a scale ladder and layers; Sean ruled on five points and the redraft merged.
Decisions (Sean): balance is advisory and meaning outranks it; a reference is a set of features, not a template; widen references when a fault survives two rounds; curves are redrawn for their place, never a scaled or flipped instance; good design has a margin and the owner's eye outranks a measure. Legion: the planet bar stays Literal in orbit and to the surface; every scale has its own bar; exploration first; references are tagged by every context they serve; reference copies may live with the repo.
Evidence:
  - Workspace work merged @ snds/workspace#117 (merge commit a5418144 seen on origin/main 2026-11-22) — verified
  - Legion northstar @ snds/legion#185, squash-merged as 5ecc193, Pages deploy succeeded 2026-11-10 — verified then; live site not opened
  - vqa intent lock at 136 cases @ 03-skills/visual-prove-engine/intent.lock.json — verified 2026-11-09, not re-run at close
Next: Detail is on the two batons (LCARS: `docs/reference-library/emulation/README.md`; Legion: `docs/2026-11-10-look-and-feel-critique.md`). Nothing is in flight.
Open (as last known 2026-11-10; not re-checked at close):
  - LCARS app token fix R-6 was staged, not committed, on branch `fix/token-collisions` at `~/Projects/lcars-r6-token-collisions`, waiting on `profile_resolve.py scan` in a plain terminal.
  - Legion: local `main` on the Personal MBP held one unpushed commit and needed a pull with rebase after #185. (Update 2026-11-22: that commit and the uncommitted work after it are now on snds/legion#188, awaiting Sean.) Branch `docs/northstar-layers` and its worktree `.claude/worktrees/northstar-layers` were left in place; both are safe to remove.
  - Legion northstar points still open: S-1 (what fidelity means per rung above orbit), S-2 (Sean's reference ratings), S-3 (cutting the motion steps), S-4 (contexts assigned by family, not per image).
  - Checks not built: grouping, count of distinct sizes, reading order, scaled stroke or radius, layered measurement, a probe for scaled or flipped Figma instances, memory across rounds.
  - The knowledge entry is `status: provisional`; it has been tried on one style only.
  - Unicron survey next steps N-1 to N-12 (`07-projects/29-unicron/2026-11-09-external-patterns-and-gates-survey.md`): none started.
--- END BLOCK ---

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

### 2026-11-22 — gen-verse review: six harness changes built (close-out of a 2026-11-12 session)

SessionID: 2026-11-22-personal-mbp-genv-7k2q
HostSession: bde353ed-73d2-4f58-97ff-85d8393c6ffc
--- SESSION BLOCK ---
Date: 2026-11-22 (work done 2026-11-12 to 2026-11-15; closed out late, at the archive sweep's request)
Machine: Personal MacBook Pro
Surface: Claude Code
Agent: Claude Fable 5.2
Project(s): 19-workspace-brain (workspace harness)
Summary: Reviewed all 27 repos at github.com/gen-verse for ideas the harness could use (13 read in depth, 14 by README; the 14 are model-training code and carry nothing over). Twelve proposals came out; Sean had six built. All six are on `main`.
Built:
  - Change ledger: `change-ledger.py find <words>` (look up past fixes before a mint) and `mints` (recent skills, tools and knowledge entries with no ledger row); the count shows on the session card and in the harness note. `4893016e`
  - self-improve skill: "Name the cause first" table and the `find` lookup before minting. `106a243d`
  - Harness `skill-commands` check: every `python3 09-tools/<x>.py --flag` in a SKILL.md or the contract must name a real script and flag. `4893016e`
  - Token budgets gate on bytes/4 on every machine; the exact tiktoken count is shown, never gated. This is what had the web pack budget red on this Mac. `ebb64fb1`
  - Harness stamp records verdict, lanes, skipped gates, an input hash and a dirty count; new `--stale` flag. `18fae144`
  - `check-secrets.py --class machine-path` with a shrink-only baseline (`02-shared-references/machine-path-baseline.json`, 17 hits in 13 files at the time), in the quality lane and CI. `18fae144`
Not built (proposals 7–12, recorded here because they lived only in the chat):
  - 7: drop one trigger or route at a time in memory and re-run the routing cases; each unnoticed break is a coverage hole. A report, not a gate. (ScienceInfra)
  - 8: run the routing cases with curated routes emptied and flag cases that still pass; flag cases whose sentence holds the expected skill's name; tag cases near/far and report the ratio. (ScienceInfra, PAST-Bench)
  - 9: optional `expires:` on `06-context/memory/` entries, flagged by `vault-health.py` when past due. (PAST-Bench)
  - 10: when minting a route, record a paraphrase of the missed sentence as the ledger test, not the sentence itself. (ScienceBuddy)
  - 11: list skills the route log never reached in N months as archive candidates; the log is per device. (Recuris)
  - 12: `/new-project` scaffolds a project contract of about eight "never" lines. (DFM-Bench)
Considered and left out: a model-judged audit of citation claims (ties a check to one vendor's CLI), mining session logs for corrections (employer content risk), whole-repo hash manifests and decision-event schemas (already covered).
Notes for the next agent:
  - `compact-sessions.py` has no `--help`: any invocation runs it for real. This session ran it by mistake mid-merge and had to remove three duplicated archive blocks.
  - The full harness cannot finish inside the Claude Code sandbox on this Mac: the employer project folders are read-blocked, so `check-secrets.py` (default scan), `vault-health.py` and the connections lane stop with a permission error. That is the sandbox, not a red gate.
  - The web pack budget sat at 98% of its ceiling in bytes/4 on 2026-11-12; a few more routes will trip it for real.
  - Open on 2026-11-22: `check-secrets.py --class machine-path --baseline-check` fails on `.claude/launch.json` line 7 (1 hit, baseline 0). Not from this session, and not fixed here: this was a close-out only.
Baton: 19-workspace-brain Live handoff left as it is; this session did not own it and the builds above need no handoff.
--- END BLOCK ---

### 2026-11-22 — Workspace MCP drift report: built, declared, pinned on the Personal MBP (#109, #115)

SessionID: 2026-11-22-personal-mbp-mcpdrift-a06ea3
HostSession: a06ea387-e217-4b45-8105-2574e35e0c49
--- SESSION BLOCK ---
Date: 2026-11-22 (late close-out for work done 2026-11-12 to 2026-11-20)
Machine: Personal MacBook Pro
Surface: Claude Code (desktop)
Agent: Claude Fable 5.2, then Claude Opus 5.5 · Claude Code · Personal MacBook Pro
Project(s): 19-workspace-brain
Summary: Only what is still true and not already recorded. The Synapse side (#213, #214, D272, the `linear-sy` refusal) is in fragment 2026-11-22-personal-mbp-mcp-da2675.

Done, merged and pushed:
- [snds/workspace#109](https://github.com/snds/workspace/pull/109): `00-bootstrap/doctor/mcp-drift.py`, a report-only check of which MCP servers each tool on a device has against the capability registry. Names only, no network, installs nothing. `mcp_config` on four `surfaces.json` rows; `config_names`/`expect`/`mcp_ignore` in the registry; one line on the session card and in `workspace-doctor.sh --check`; the script joined the pinned set (30 paths) on Sean's word. Idea from comparing the harness with getgaal/gaal; none of its code.
- [snds/workspace#115](https://github.com/snds/workspace/pull/115): one expected set for every device (`expect` device `*`: figma, linear, designparser, vgpu, workspace-mcp in Claude Code, Cursor and Codex; workspace-mcp also in Claude Desktop); `synapse-gateway` owns the `*-sy` names; `linear-mcp` lists its two lane servers exactly; the 15 trial entries got name patterns; a "cannot start" verdict; the installer writes `/usr/bin/python3` (Homebrew removed `/opt/homebrew/bin/python3`, which broke the Workspace MCP in Claude Desktop and Codex); `computer-use` and `node_repl` ignored.
- Personal MBP: two agent re-pins on Sean's word, pin now `781ca2d`, 0 behind on 2026-11-20. Main pushed (`781ca2d4`). On 2026-11-20 every expected server was present in all four tools, so the card and doctor carry no MCP line here.
- Outside the repo, by Sean's hand or on his word: Codex and Claude Desktop Workspace MCP entries moved to `/usr/bin/python3`; Claude Code got designparser, vgpu, linear-personal and workspace-mcp; Cursor got figma-desktop and workspace-mcp (backup `~/.cursor/mcp.json.bak-2026-11-20`).

Facts worth keeping:
- `claude mcp add -e KEY=VALUE <name>` treats the name as a second env value (variadic flag). Use `claude mcp add-json --scope user <name> '<json>'` for an entry with env.
- The report sees that a server is registered and that its program exists, not whether it is let in once started (Synapse's helper refusal looks healthy to it).

Next: Work MacBook Pro and Enterprise PC each need two agent re-pins (`pin_lib.py agent-pin`, from the pinned lib, on Sean's word) and a first `python3 00-bootstrap/doctor/mcp-drift.py` run to list their gaps. The `19-workspace-brain` baton is over 12 KB (15.7 KB), not moved here.
--- END BLOCK ---

### 2026-11-22 — Synapse: sy mcp refusals reach the agent app; the Mac app carries its own sy (#213, #214, D272)

SessionID: 2026-11-22-personal-mbp-mcp-da2675
--- SESSION BLOCK ---
Date: 2026-11-22
Machine: Personal MacBook Pro
Surface: local-agent-mode-workspace-mcp 1.0.0 via workspace-mcp (claude-code)
Agent: Claude Fable 5.2 · Claude Code (desktop) · Personal MacBook Pro · claude-code · Personal MacBook Pro
Project(s): 26-synapse
Summary: Late close-out, written 2026-11-22 for work done 2026-11-17. Only what is still true and was not yet recorded.

Done, both merged 2026-11-20:
- [snds/synapse#213](https://github.com/snds/synapse/pull/213): a refused `sy mcp <service>` answers the agent app's `initialize` with a JSON-RPC error (-32000) that carries the fix first, then the reason ("refused. Fix: … Reason: …"), and still writes it to stderr. Watch (`watch.surfaces`) reports an entry whose `sy` was rebuilt since it was registered (`rebuilt-sy`).
- [snds/synapse#214](https://github.com/snds/synapse/pull/214): the Mac app ships `sy` beside the service (`<Name> Service.app/Contents/MacOS/sy`); `scripts/sign-mac.py` signs it before the helper; `scripts/rebuild-mac.sh` carries the installed `sy` forward with `sy-access register helper <installed> --next <new>`. Decision [D272](https://github.com/snds/synapse/blob/main/docs/plan/decisions.md#d272), approved by Sean ("Yes, build it").

Seen on 2026-11-22, not fixed by this session: `linear-sy` is still refused in Claude Code, now with the new message. It names the installed `sy` inside `~/Applications/Synapse.app` and the `sy-access` inside `Synapse Access.app`, so the entries already run the installed copy; that copy is either not registered yet or was changed by an install that was not carried forward.

Facts worth keeping (found by live runs on 2026-11-17):
- Claude Code gives its model only about the first 200 characters of a failed MCP server's error, and shows the service name as `[redacted]`. Codex CLI shows a failed server only on its interactive screen (ctrl+t), not in `codex exec`, and prints a JSON-RPC error's `data` after the message. Cursor was not checked.
- The agent Bash sandbox blocks binding a Unix socket even in a temp folder, so sy-access tests that start an access process run outside it.
- Two sy-access `install_tests` fail inside an agent session because the session injects its git identity; the wall guard (R6) blocks unsetting it. CI is the clean run.

Never run by this session: `sy-access register`, `sy access surfaces --apply`, `scripts/rebuild-mac.sh`, signing with the real identity.
Next: For Sean, in a plain terminal: run the `register helper` command the `linear-sy` error shows (it is cut off in Claude Code; `scripts/rebuild-mac.sh` prints it whole in its last step), then reconnect `linear-sy`. Later rebuilds should keep it accepted (D272); if one does not, that is a bug in the rebuild's carry-forward step, which was never run end to end before merge.
Open bug, no PR or ask found for it: Codex rewrote `~/.codex/config.toml` without Synapse's marker comments, so `surfaces::plan` in `crates/sy-access/src/surfaces.rs` treats its own `linear-sy` there as someone else's and `sy access surfaces --apply` skips Codex. Fix idea: recognise an unmarked table as Synapse's only when `surfaces.json` records exactly that entry. Until then, remove that entry from Codex's config by hand before applying.
Not built: Windows `sy mcp` still exits without answering `initialize`; Windows and Linux packaging do not ship `sy` beside the service.
--- END BLOCK ---

### 2026-11-20 — Synapse X15e prep: Warpcore server key, signed channel, registry sign-in

SessionID: 2026-11-22-voyager-e03fa277
--- SESSION BLOCK ---
Date: 2026-11-20 (closed 2026-11-22)
Agent: Claude Opus 5.5 · Claude Code (Mac desktop app) · Personal MacBook Pro
Project(s): 26-synapse, 32-warpcore
Summary: Got Synapse's home-server update helper ready for exit test X15e.
- Synapse, all merged: [#228](https://github.com/snds/synapse/pull/228) (the relay reads Warpcore's server key from `relay/keys/warpcore-server.pub`; templates on relay 0.3), [#233](https://github.com/snds/synapse/pull/233) (read-only registry sign-in for private images, `SY_RELAY_REGISTRY_USER`/`_TOKEN`, sent only to `SY_RELAY_REGISTRY`, default ghcr.io), [#234](https://github.com/snds/synapse/pull/234) (the real public key, minisign ID E8D58B0DB532CF3D).
- Warpcore, merged by Sean: [snds/warpcore#7](https://github.com/snds/warpcore/pull/7). `deploy/release/server-channel.sh` builds and signs the `warpcore-server` channel; CI publishes it after `warpcore-main` when the `WARPCORE_SERVER_KEY` secret is set; compose labels web, api and sandbox, with `org.snds.update.version` from `WARPCORE_VERSION`.
- Sean's rule (2026-11-20): every self-hosted product ships one service app that runs its helper tooling and its updates; updates download ahead, then install automatically or on accept in that app's Settings; each product updates only itself. X15e is re-scoped to fit. The full Windows-side prompt (design for Sean's OK, then the build, then the Unraid check) was handed to Sean in chat; a copy is in this session's side-session notes, not in the workspace.
- Both Warpcore's D12 restart helper and Synapse's relay helper can swap the same containers; each installs only on a click. Neither looked active on the server (unverified: this Mac's SSH key is refused).
Open: publish relay image 0.3 now that #234 is in (`gh workflow run relay-image.yml --ref main -f publish=true -f tag=0.3`, Sean's); the Windows session's design, build and X15e run. Lesson: a fresh clone under Projects is blocked by ws-claude-wall until `profile_resolve.py scan` runs.
--- END BLOCK ---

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
