---
type: decision
description: Test items on any tracker or surface are marked ([test] + test-item label), logged in one ledger, and swept with no agent; due ones are retired reversibly, hard deletes stay Sean's call.
created: 2026-12-21
confidence: high
relations:
  builds-on: ["[[decision-no-unattended-runner]]", "[[decision-graceful-growth]]"]
  relates-to: ["[[decision-externalize-everything-to-workspace]]"]
---

## For future agent
- **TL;DR:** Mark every test item in its tool (`[test]` title, `test-item` label), log it with
  `09-tools/test_items.py add`, and let the sweep do the rest. Rules:
  [test-items-practice](../../02-shared-references/test-items-practice.md).
- **As of:** 2026-12 · **Status:** current

## Context — what forced a choice
Sean, 2026-12-21: test items should be tracked and cleared when testing ends or the effort goes
stale; they can be remade. "Cross-platform" means any project tracker like Linear (GitHub, Jira,
and others), not limited to those. It must be mechanical enough to run as checks and automations
irrespective of an agent.

## Decision — what we chose
- Two records: a mark in the tool (findable by one search, even unlogged) and a line in the
  append-only ledger `06-context/test-items.jsonl` (with a `remake` field).
- Due = past `clear_by` (default 30 days), or the project is paused/done/archived, or its baton
  is quiet for 21 days.
- `test_items.py sweep` reads every tracker in `02-shared-references/test-item-trackers.json`:
  logs unlogged marked items, records gone ones, retires due ones reversibly (Linear canceled,
  GitHub close as not planned, Jira label). Adapters: `mcp` (any MCP server; Linear uses it), GitHub,
  Jira REST, and `command` for anything else; no code change to add a tool.
- It runs nightly in `upkeep.py` and daily in `.github/workflows/test-items-sweep.yml`; the card
  shows due items; CI and the harness run `--check` and `--self-test`.

## Rationale — why, and what we rejected
- Ledger-only was rejected: an agent that forgets to log leaves an orphan. The tracker mark lets
  the sweep catch it.
- Auto hard-delete was rejected: GitHub and Jira deletes can't be undone. Reversible retire is
  safe to automate; deletes stay a batch ask to Sean.
- A per-tracker hard-coded list was rejected: Sean said not limited to Linear, GitHub and Jira,
  so the command adapter is the open door.
- This is a script, not an agent, so [[decision-no-unattended-runner]] still holds.

## Consequences — what this commits us to
- No new keys (Sean, 2026-12-21: tired of token setup; most tools have MCPs). Linear and any MCP
  tracker go through MCPorter with a one-time browser sign-in per Mac; GitHub reuses `gh auth
  token` on Macs and Actions' built-in token (this repo only) in the cloud. A missing sign-in skips
  that tracker and the card names the sign-in command.
- Platform independent (Sean, 2026-12-21: Windows too, whichever sign-in is available, whichever
  device is available, mechanical over agent). Each tracker lists sign-ins in `via`; a device uses
  the first it has. `09-tools/job_runs.py` keeps a shared run record (`06-context/job-runs.jsonl`):
  a tracker swept anywhere in 20 h is skipped, and the card flags one no device swept in ~36 h.
  `job_runs.py schedule install` registers with Task Scheduler, launchd or cron. Local CI shares
  the device lookup and the record (no second mechanism). Work-identity devices skip the sweep.
- Self-setup (Sean: "Can this be mechanically scripted if it's not detected as running?"):
  `09-tools/test_item_setup.py` installs MCPorter, opens a tracker's own sign-in page when one
  is missing, and schedules the sweep. Session start triggers it in the background (12 h max;
  never CI/cloud/work device); nightly runs it without a browser. The click stays the person's.
- Gap: MCP trackers don't sweep with every device off; a cloud run would need a stored key or an agent.
- Employer trackers never join the sweep or the ledger; they use the marks only.
- Deleting a ledger-listed test item inside the workspace is the one allowed exception to
  archive-not-delete; the ledger line is the provenance.
