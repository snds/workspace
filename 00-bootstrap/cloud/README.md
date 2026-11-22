# Cloud sessions — getting the full workspace harness

_For any agent, model or surface that runs in a vendor's container. The table is
[needs.json](needs.json). The tool is [cloud_ready.py](cloud_ready.py). The approval record is
[[decision-cloud-session-readiness]]._

## For future agent
- **TL;DR:** in a cloud container, run `python3 00-bootstrap/cloud/cloud_ready.py`. It names what
  the container lacks for the harness. With `--apply` it fixes what Sean pre-approved. It says what
  needs his OK and what only he can do.
- **As of:** 2026-11 · **Status:** current

## Why this exists

A vendor's container starts without things the harness assumes. The clone is shallow, OpenSSH is
missing, and git is old. The checks then fail in ways that read as defects in the tree.

On 2026-11-10 a missing `ssh-keygen` made the H25 check tell an agent to remove content that Sean
had signed an override for. The container was the problem. The tree was fine.

## The trigger path

This is how a cloud session finds this folder, whatever model is driving.

1. **The project's beacon.** Each enrolled repo carries the workspace beacon. It says to read
   `AGENTS.md` at the workspace root, from GitHub when there is no local disk.
2. **The session-start card.** `AGENTS.md` makes every agent emit
   `python3 09-tools/session-status.py` on its first reply. In a cloud container with an unmet
   need, the first line of that card names the command to run.
3. **This folder.** The command the card names lives here, with its table and this guide.
4. **The vendor's setup step.** Optional. The same command can run when the container is built, so
   the session starts ready. See [The vendor's setup step](#the-vendors-setup-step).

No always-loaded file carries any of this. The card line appears only where it applies: a declared
device never sees it, and neither does a cloud session that is ready.

## What to do in a cloud session

1. **Get the checkout.** If the session started in another repo, attach or clone `snds/workspace`
   the way the vendor allows. In Claude Code on the web the agent can add the repo to the session.
   With no file access at all, use the paste pack in [web-session.md](../adapters/web-session.md).
2. **Look.** Run `python3 00-bootstrap/cloud/cloud_ready.py`. It changes nothing.
3. **Fix what is approved.** Run it again with `--apply`. It does the standing fixes and nothing else.
4. **Ask for the rest.** For an `ask` need, ask Sean. Say what it unlocks and what it changes. Act
   only on his yes, and only in that session.
5. **Leave Sean's part to Sean.** For a `human-only` need, tell him. Do not work around it.
6. **Run the harness.** If a gate still cannot run, name it and say it is unverified here. Do not
   report it as a defect in the tree.

## Who may fix what

| Tier | What it means | What the tool does |
|---|---|---|
| `standing` | Sean approved it once, for every cloud session. | `--apply` does it. |
| `ask` | Ask Sean first, in each session. | It names the need and what to ask. |
| `human-only` | Only Sean does it, outside the session. | It names the need and says so. |

The needs and their tiers are rows in [needs.json](needs.json). Run the tool to see them with
their current state. A need that is not in the table is an `ask`.

These lines hold for every agent, in every tier:

- **Never set a cloud marker yourself.** The marker decides which rules apply.
- **Never create, copy or use a signing key.** A cloud session verifies overrides. It never signs
  one, and it never writes the override ledger or the signers file.
- **Never install the hooks, the pinned library or anything else the doctor installs.** Those
  installers are for a person at a terminal.
- **Never change a vendor's stored environment without Sean's approval.** That covers its setup
  step, its network list and its secrets. In Claude Code on the web, the approval card is that
  approval.

## The vendor's setup step

One command, the same for every vendor, run from the workspace checkout when the container is built:

```bash
WS_CLOUD_SESSION=1 python3 00-bootstrap/cloud/cloud_ready.py --apply || true
```

- `WS_CLOUD_SESSION=1` marks the container for that one command. Sean puts it in the setup step,
  so the marker is his.
- `|| true` is there because a failing setup step can stop a session from starting. An unmet need
  is then caught by the card instead.
- The setup step may run before the session has git credentials. The history fetch can fail
  there. The card catches that too, and `--apply` inside the session finishes it.

| Vendor | State |
|---|---|
| Claude Code on the web | The command ran in a session on 2026-11-10 and fixed both standing needs. Sean's Default environment has a setup script that installs OpenSSH, which he approved that day. It is unproven until a fresh session starts there. It can call this tool once this folder is on `main`. |
| Cursor cloud agents | Not run yet. Its environment settings need the setup command and `WS_CLOUD_SESSION=1`. |
| Codex cloud | Not run yet. Its environment settings need the setup command and `WS_CLOUD_SESSION=1`. |

## What stays different in a cloud container

- **No pinned library and no git floor.** The doctor installs nothing there. Before a push to an
  employer remote, the agent runs the personal-content scan itself. The command and the reason are
  in [[decision-remote-sessions-both-contexts]].
- **Three gates need git 2.54.** Sean approved it on 2026-11-22. `git_lanes.py`,
  `profile_resolve.py` and one case in `test-validators.py` need it. The Claude cloud environment
  "SNDS Apps" builds git 2.56 from GitHub in its setup script. On a container without it, the
  harness names those gates as not verified.

## Adding a need

Edit [needs.json](needs.json). Use the probe and fix kinds the tool already has. The tool checks
the table's shape and refuses anything else, so a row can never carry a free command.

- A new kind, or a new package manager, is a change to `cloud_ready.py` with a self-test case. Add
  it only after its commands ran in a real container.
- A new standing approval needs Sean's name and the date in `approved`, and a line in
  [[decision-cloud-session-readiness]].
