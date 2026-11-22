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
