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
