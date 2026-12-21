---
tags: [github, github-actions, ci, local-ci, engineering, cross-platform]
created: 2026-12-21
updated: 2026-12-21
status: stable
confidence: medium
sources: [Sean's ask in the Workspace project 2026-12-21 ("SOMETHING that can run checks on whichever device I am on"), his choice of a workspace tool over self-hosted runners, his note that it must be platform independent and mechanical, the workflow files of his repos read 2026-12-21, GitHub's 2026 Actions pricing page read 2026-12-21]
related_skills: [devops-ci-cd, devops-cost-optimization]
related_projects: [26-synapse, 30-media-player]
---

# Local CI: run the checks on the machine you push from

**The rule.** A personal repo that carries `.ws/checks.json` runs its checks on whichever machine
pushes it: a Mac, the Windows PC or Linux. The result goes to GitHub as a commit status named
`local-ci/<os>`. CI asks the `local-ci-gate` action before a macOS or Windows job, and skips that
job when the commit is already covered. No agent runs any of it.

## Why

- **Minutes ran out.** Private repos get 2,000 Actions minutes a month. A macOS minute counts as 10
  and a Windows minute as 2 ([[github-actions-private-repo-minutes]]).
- **Most repos are public now (2026-12-21).** 23 public repos run standard runners for free. These
  are still private: media-player, omni, picard, MediaSentinel, DumbTV, tool-outputs,
  lcars-curve-figma, and the UDM backup. **media-player** is the likely minute burner: four of its
  workflows have macOS jobs.
- **Why not self-hosted runners (Sean's choice).**
  - A runner only works while its machine is awake.
  - On a public repo, a stranger's pull request can run code on that machine unless it's locked down.
  - GitHub planned a fee for self-hosted minutes, then postponed it with no new date.
- **Why not `act`.** It needs Docker and runs Linux containers only, so it can't stand in for
  macOS or Windows jobs.

## How it works

1. **The repo declares its checks** in `.ws/checks.json`. That file is the only part that lives in
   the repo (the one-harness rule, [[review-harness]]).
   ```json
   {"version": 1, "checks": [
     {"id": "rust-test", "run": ["cargo", "test"], "os": ["macos", "windows", "linux"],
      "requires": ["cargo"], "timeout_s": 1800}
   ]}
   ```
   - `run` is a list of arguments (safe on every system), or a string run by the system's shell.
   - `os` says which systems the check runs on.
   - `requires` names programs the check needs. A machine without one skips the check.
   - Draft the file with `python3 09-tools/local-ci.py init --repo <dir> --write`.
2. **The trigger is the personal git lane at pre-push (LC1 in `git_lanes.py`).** For each pushed
   commit it starts `local-ci.py run --post --after-push` in the background. The push never waits
   and is never blocked.
3. **The run.**
   - If the working tree is clean and at the pushed commit, it runs in place, so installed
     dependencies are reused. Otherwise it runs in a throwaway `git worktree` at that commit.
   - It waits up to 10 minutes for the commit to reach GitHub, then posts the status.
   - It writes a receipt to `~/.config/snds-workspace/telemetry/local-ci/<owner>__<repo>/`.
4. **Sign-in.** It uses whatever `gh` sign-in the machine already has. The workspace's gh shim
   picks the owner's account. With no `gh`, it still runs and writes the receipt, but posts nothing.
5. **Which device.** The device id comes from `profile_resolve.current_device()` and `devices.json`,
   the same source as the lanes and the test-items `job_runs.py`. Each run also adds one row to
   the shared run record (`job_runs.py`, job `local-ci`, every_hours 0, so it is never overdue).
   The row names no repo, because the workspace is public and some repos are not.
6. **The CI side.** A cheap Linux job asks the gate, and the costly job depends on its answer:
   ```yaml
   jobs:
     gate:
       runs-on: ubuntu-latest
       outputs: { macos: "${{ steps.m.outputs.covered }}" }
       steps:
         - id: m
           uses: snds/workspace/.github/actions/local-ci-gate@<pinned sha>
           with: { os: macos }
     test-macos:
       needs: gate
       if: needs.gate.outputs.macos != 'true'
       runs-on: macos-latest
   ```

## What counts as covered

- Only a green `local-ci/<os>` status counts.
- A failed check posts `failure`.
- A skipped check (a program missing on this machine) posts `error`. A commit with a skipped check
  is never covered, so CI still runs that system's job.
- A status is self-reported by Sean's own machine. That's fine for `personal-solo` repos. Anyone
  with write access can set one.

## Limits

- **Timing.** A push's CI often starts before the local run finishes, so the gate pays off most on
  nightly and manual runs. Pair it with the nightly-when-changed pattern in
  [[github-actions-private-repo-minutes]].
- **Employer repos never get a status.** `run` still works there as a plain local runner.
  Changing an employer repo's CI takes a PR for its engineers.
- **Windows.** Use list-form `run` commands, or put `pwsh` in `requires`.

## Commands

```
python3 09-tools/local-ci.py run [--repo DIR] [--sha SHA] [--post]   # run now, here
python3 09-tools/local-ci.py status [--repo DIR]                     # receipts + GitHub statuses
python3 09-tools/local-ci.py covered --repo snds/x --sha S --os macos   # what the gate asks
python3 09-tools/local-ci.py --self-test
```

Off switches: `WS_LOCAL_CI=off` for one command, `git config ws.localCi false` for one repo.

## Related

- [[github-actions-private-repo-minutes]]: why the minutes go, and the nightly pattern.
- [[fact-github-actions-billing]]: the account's budget.
- [[devops-cost-optimization]]: runner costs.
