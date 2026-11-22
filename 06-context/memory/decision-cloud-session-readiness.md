---
type: decision
description: A cloud or remote container gets one agent-neutral path to the full harness (2026-11-10) — the session-start card names what the container lacks, `00-bootstrap/cloud/cloud_ready.py --apply` does what Sean pre-approved (OpenSSH, full history), and a declared table says what needs his OK and what only he does.
created: 2026-11-10
confidence: high
relations:
  builds-on: ["[[decision-remote-sessions-both-contexts]]", "[[decision-gate-override-by-sean]]"]
  relates-to: ["[[decision-llm-inclusive-harness]]"]
---

## For future agent
- **TL;DR:** in a cloud container, run `python3 00-bootstrap/cloud/cloud_ready.py`. With `--apply`
  it installs OpenSSH and fetches the full history, because Sean approved both for every cloud
  session. Anything else in its table is either an ask or Sean's own job. The guide is
  [00-bootstrap/cloud/README.md](../../00-bootstrap/cloud/README.md).
- **As of:** 2026-11 · **Status:** current

## Context — what forced a choice

On 2026-11-10 a cloud session ran the H25 check on `main` and it failed. The container had no
`ssh-keygen`, so no signed override could be verified, so [[decision-gate-override-by-sean]]'s
override for one report allowed nothing. The check told the agent to remove the content. A second
session was started to do exactly that. It found the cause before editing, and Sean chose to keep
the report and fix the message.

That fixed the wording. A cloud container still could not verify an override, and a shallow clone
and an old git still broke other checks. Each new session would rediscover this.

## Decision — what Sean chose (2026-11-10)

Sean's words:

> let's go ahead with making sure cloud sessions, regardless of agent, model, or surface can get
> openssh installed as part of using the workspace harness. There should be some kind of trigger
> path that cloud sessions look for regardless of what LLM is working, that provides guidance,
> approvals, and tooling to allow them to take full advantage of the workspace harnesses and
> knowledgebase.

What that became:

1. **The trigger is the session-start card.** Every agent already emits it on its first reply. In
   a cloud container with an unmet need, its first line names the command to run. On an unknown
   device it says only Sean sets the cloud marker.
2. **One tool, one table, one guide,** in `00-bootstrap/cloud/`. The tool is the same for every
   agent, model and surface.
3. **Three approval tiers.** `standing`: approved once for every cloud session, and `--apply` does
   it. `ask`: ask Sean in each session. `human-only`: only Sean, outside the session.
4. **Standing approvals so far:**
   - **OpenSSH (`ssh-keygen`).** Sean named it.
   - **The full git history.** The agent first read this from "take full advantage of the
     workspace harnesses". It fetches more of the same repo into the same clone and changes
     nothing else. Sean confirmed it when he approved the pull request on 2026-11-10.
5. **Not approved:** a newer git. It is an `ask` (see the open item below).

## Rationale — why, and what was rejected

- **A line in `AGENTS.md`.** Rejected. That file sat 48 bytes under its ceiling, and a line there
  costs every session. The card line costs nothing where it does not apply.
- **A file per vendor in the repo.** Rejected for now. None could be tested from the session that
  built this. One command works in any vendor's setup step.
- **Free commands in the table.** Rejected. A table edit could then run anything as root. A row
  names a fixed action, and a package name must match a strict pattern.
- **Letting an agent set the cloud marker.** Rejected. The marker decides which rules apply
  ([[decision-remote-sessions-both-contexts]]), so it stays Sean's.
- **Putting these needs in the capability registry.** Rejected. That registry pairs each
  capability with the skills that need it. These are needs of the harness itself.

## Consequences — what this commits us to

- **Each vendor's environment needs the setup command once.** In Claude Code on the web, Sean
  approved a setup script on his Default environment on 2026-11-10. It installs OpenSSH, and it is
  unproven until a fresh session starts there. Any other Claude environment of his still needs it.
  He sets the command, with `WS_CLOUD_SESSION=1`, in Cursor's and Codex's environment settings.
  Until then the card line still gets an agent there inside the session.
- **A new standing approval is two edits:** the row's `approved` field, and a line here with
  Sean's words and the date.
- **A cloud session verifies overrides. It never signs one.** Keys, the ledger, the signers file,
  the hooks and the pinned library stay with the human installers.
- **Approved: git 2.54 (Sean, 2026-11-22: "Unless there is a reason not to...Approved.").** Three
  gates need it (`git_lanes.py`, `profile_resolve.py`, one case in `test-validators.py`). A cloud
  container on Ubuntu 24.04 has 2.43. Claude's cloud network blocks Launchpad, so the PPA can't be
  used there. Instead git v2.56.0 is built from GitHub into `/usr/local`, in about a minute, by
  the setup script of the Claude cloud environment "SNDS Apps". Checked 2026-11-22: the gates pass
  and fetch and push still work through the agent proxy. `cloud_ready.py` lists it as a standing
  approval with a manual fix, since it is a build, not one package.
