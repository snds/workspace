---
title: A report of which MCP servers each device has — proposal
date: 2026-11-12
status: approved by Sean 2026-11-12, T1–T6 as recommended ("Yes, all six"); built the same day, uncommitted
related:
  - "[[capability-registry]]"
  - "[[zero-vector-harness-plan_2026-09-22]]"
  - "[[fact-machine-layer-installs]]"
---

# A report of which MCP servers each device has — proposal (2026-11-12)

_Asked by Sean on 2026-11-12, after comparing the workspace harness with
[getgaal/gaal](https://github.com/getgaal/gaal): "Draft a proposal for a report-only check of
third-party MCP servers per device." Written by Claude Fable 5.2 · Claude Code · Personal MacBook
Pro, from a read of the capability registry, `surfaces.json`, `devices.json`, the doctor's
installers and `linear-lanes.py`. Nothing was built. An MCP server is a plug-in that gives an agent
extra tools, such as Figma or Linear._

## The short version

- **The gap.** Third-party MCP servers are set up by hand, once per device and once per tool
  (Claude Code, Cursor, Codex, Claude Desktop). Nothing tells you when a device is missing one, or
  has one nobody wrote down.
- **We already built this once, for Linear only.** `00-bootstrap/doctor/linear-lanes.py` reads the
  config files on this machine and says whether the Linear servers this machine should have are
  registered. It is 228 lines, reads names only, and makes no network call.
- **The proposal is to do the same for every MCP server.** One new script, `mcp-drift.py`, beside
  the lane check. It compares what is declared with what each tool's config file holds, and prints
  the difference.
- **It only reports.** It never installs, removes or edits anything. That keeps the standing rule
  that the unattended doctor never installs (H24).
- **It borrows one idea from gaal and none of its code:** a small table of where each tool keeps
  its MCP config and in what shape. gaal's own table is the starting list, checked against each
  vendor's docs before we trust a row.

## What is true today

| Fact | Where it comes from |
|---|---|
| The registry declares 13 MCP capabilities, each with install steps per tool written as prose | The `json` block in `02-shared-references/capability-registry.md` |
| The only detection is "the agent looks at its own tool list" at the moment a skill needs the tool | Registry, "Detection methods" (`mcp-tool-present`) |
| So a missing server is found late, on one tool, on one device, and nobody else hears about it | Follows from the row above |
| The Linear check knows two tools only: Claude Code (`~/.claude.json`) and Cursor (`~/.cursor/mcp.json`) | `linear-lanes.py`, the `SURFACES` table |
| The installers already read and write MCP entries for three hosts: Claude Desktop, Claude Code and Codex | `installers.py`, `MCP_HOSTS` (H21) |
| `surfaces.json` has 23 surface rows and none records where MCP config lives | Row keys, read 2026-11-12 |
| The session that wrote this had two servers fail to connect, `linear-sy` and `figma-desktop`. Neither name is declared in the registry or the lane list | Session start, 2026-11-12; a search of the checkout |
| The same session's card said the personal Linear lane was not registered. A direct run of the lane check said it was fine, registered on Cursor only | Session card and `linear-lanes.py`, 2026-11-12 |

The last two rows are the gap in miniature. A server exists that nothing declares, and two views of
the same machine disagree, with no single report to settle it.

## What the report would say

One run on one device prints, for each tool installed there:

- **Missing** — a server this device should have and the tool's config does not hold.
- **Not declared** — a server the config holds and nothing in the workspace names.
- **Present** — declared and found.

It reads server names only. It never reads a command line, a web address, a header or a token, and
it never prints one. It makes no network call.

## What it cannot tell you

- **Whether a server works.** A name in a config file proves the server is registered. It does not
  prove it connects or is signed in. `figma-desktop` above was registered and still refused the
  connection.
- **Which account is behind it.** The lane check carries the same warning for Linear. That second
  step stays with the agent, which sees its live tool list.
- **Connectors added on claude.ai.** Those belong to the account, not to a file on the device. The
  script cannot see them.
- **Servers a plug-in brings with it.** They live inside the plug-in, not in the tool's own MCP
  config. They are left for a later pass.

## The choices

**T1 — Where "which device should have which server" is written down.**
- **a. Inside the capability registry (recommended).** Each MCP entry gains two fields: the server
  names it may appear under in a config file, and the devices and tools that should have it. The
  registry is already the one home for these servers, and `validate-capabilities.py` already checks
  its shape, so the new fields get checked too.
- **b. A new file, `02-shared-references/mcp-expectations.json`.** Cleaner to read, and one more
  file to keep in step with the registry.
- **c. `00-bootstrap/workspace-manifest.v2.json`.** It is still marked `2.0-draft` and names two
  adapters. Reviving it is a larger job than this proposal.

**T2 — Where "how each tool stores its MCP config" is written down.**
- **a. A new `mcp_config` field on the rows of `surfaces.json` (recommended).** It holds the file
  path per operating system, the format (JSON or TOML) and the key the servers sit under. The lane
  check and the installers can then read the same row, where today each carries its own copy.
- **b. A table inside the new script.** Faster, and it makes a third copy.

**T3 — Which tools the first version covers.**
- **a. Claude Code, Cursor, Codex and Claude Desktop (recommended).** These are the four whose file
  shapes the workspace code already handles. Codex is the one TOML file.
- **b. Add Gemini CLI, Copilot and Windsurf now.** Each has a different key or file. gaal's notes
  say Copilot uses `servers` where the others use `mcpServers`, and that Windsurf has no
  per-project file. Worth doing second, once the first four are proven.

**T4 — What happens with a server nothing declares.**
- **a. List it in the full report, with a short ignore list for ones you mean to keep undeclared
  (recommended).** The first run will likely show several, and most will be fine.
- **b. Treat it as a failure.** Too loud for a first version.

**T5 — Where you see the result.**
- **a. One line on the session card, only when a declared server is missing (recommended).** The
  full report prints on request and under `workspace-doctor.sh --check`. The card already carried
  eight notices on 2026-11-12, so undeclared servers stay off it.
- **b. Always on the card.** More visible, more noise.
- **c. On request only.** Quietest, and easy to forget.

**T6 — Whether one device can see another device's result.**
- **a. Not in the first version (recommended).** Each device reports on itself. The workspace repo
  is public, so a saved list of every server name on every machine deserves a look at real output
  before it is committed.
- **b. Each run saves a names-only snapshot to the repo.** Any device then sees the whole fleet.
  Decide after the first runs show which names appear.

## What stays as it is

- **`linear-lanes.py` stays.** It knows things the general report does not: the sign-in folder for
  each lane, and lanes that must not exist on a machine. Once T2a lands it reads its two tools from
  `surfaces.json`. Folding the two scripts together is a later question.
- **The agent's own check at the moment of use stays.** It is the only check that proves a server
  is live.
- **Installing stays a human step.** No sync, no clean-up of undeclared servers, no background
  service.

## Why not use gaal itself

- It would write the same files our installers write (`~/.claude.json`, `~/.codex/config.toml`),
  and its service mode writes them with nobody watching.
- Its research file lists wrong built-in paths for seven tools, and says its code assumes one key
  name that several tools do not use.
- Its last commit is dated 2026-08-04.
- It needs a Go program on every device. The workspace rule is that a plain checkout is enough.

## Build order, if approved

1. Add the `mcp_config` field to four rows of `surfaces.json` (T2a, T3a).
2. Add the two new fields to the MCP entries in the registry, and teach
   `validate-capabilities.py` to check them (T1a).
3. Write `00-bootstrap/doctor/mcp-drift.py` with the same flags as the lane check: plain report,
   `--check`, `--json`, `--notice`, `--surface`, and a `--self-test`.
4. Add fixtures under `09-tools/fixtures/mcp_drift/`: one fake home per tool, with a missing
   server, an undeclared server and a clean case.
5. Wire the one-line notice into `09-tools/session-status.py` and the report into the doctor's
   `--check` (T5a).
6. Point `linear-lanes.py` at the `surfaces.json` rows.

**The step most likely to break something later is step 1.** `surfaces.json` feeds
`render_shims.py`, the parity gate in `workspace-harness.py` and `validate-workspace.py`. A new row
field has to pass all three before anything else is built on it, so it goes first and alone.

## How we would know it works

- On the Personal MacBook Pro, the report names `linear-sy` and `figma-desktop` as either declared
  or not declared, and agrees with the lane check about the personal Linear lane.
- Each fixture gives the expected line and the expected exit code.
- A fixture config holding a fake token produces output with no part of that token in it.
- `python3 09-tools/workspace-harness.py` passes with the new fields in place.

## What was not checked for this draft

- The config files on this machine were not opened. The first real run is the baseline.
- The Windows PC (`Enterprise`) has no machine layer installed yet, so its paths are untested.
- gaal was read, not installed or run.
- Whether `linear-sy` and `figma-desktop` come from a tool's config file or from a plug-in is not
  known. If a plug-in brings them, the first version will not see them, and that moves the plug-in
  pass up the list.

## Built 2026-11-12 — what happened

All six build steps are done on branch `claude/workspace-harness-context-1256f0`, uncommitted.

- `02-shared-references/surfaces.json`: `mcp_config` on four rows (Claude Code, Claude Desktop,
  Cursor, Codex). Paths are checked on macOS only; the Windows path for Claude Desktop is untested.
- `02-shared-references/capability-registry.md`: `config_names` and an empty `expect` on all 13
  MCP entries, an empty `mcp_ignore`, and a section explaining them.
  `09-tools/validate-capabilities.py` checks them.
- `00-bootstrap/doctor/mcp-drift.py` with 12 self-test cases in
  `09-tools/fixtures/mcp_drift/cases.json`. The cases build their fake homes in a temp folder, so no
  config-shaped files are tracked.
- `09-tools/session-status.py` carries the one line on the session card.
- `workspace-doctor.sh --check` carries the same line as a NOTE. Every script the doctor runs
  must be in the pinned set, so `mcp-drift.py` was added to `pin_lib.PINNED_PATHS` (now 30 paths)
  on Sean's word, 2026-11-12: "Yes, pin it". Run pinned, the script reads `surfaces.json` and
  `devices.json` from the pinned tree and the capability registry from the checkout. The registry
  is not pinned, so only ids of a plain shape can reach the line; a test case covers that.

**Two things the build changed from the draft.**

- Claude Code is read at two levels: servers for every project, and servers registered for one
  project. The lane check now sees both as well.
- `surfaces.json` and `workspace-doctor.sh` are pinned, and `mcp-drift.py` is new to the pinned
  set. After this merges, each device needs a re-pin. An agent does that with `agent-pin` on
  Sean's word (session-log lesson, 2026-10-29). A file new to the set joins one pin later, so
  the doctor's line appears after the second re-pin.

**First real run, Personal MacBook Pro.** Nothing can be missing yet, because `expect` is empty.

| Tool | Servers found |
|---|---|
| Claude Code | `figma-desktop`, `linear-sy` |
| Claude Desktop | `workspace-mcp` |
| Cursor | `designparser`, `linear-personal`, `linear-sy`, `vgpu` |
| Codex | `designparser`, `figma-desktop`, `linear-personal`, `linear-sy`, `vgpu`, `workspace-mcp`, and two nothing declares: `computer-use`, `node_repl` |

What that shows:

- Claude Code has `linear-sy` and not `linear-personal`. The lane list expects `linear-personal`,
  which is why the session card called the personal lane not registered while Cursor had it.
- `linear-sy` counts as declared only because the pattern `linear*` is wide. No lane names it.
  Either declare it as a lane or narrow the pattern.
- Claude Code lacks `workspace-mcp`, `designparser` and `vgpu`, which Cursor or Codex have.

**Seeded 2026-11-12 (Sean: "Yes, seed it").** `expect` for `personal-mbp` now lists exactly what
the table above shows, for the five servers found. That makes a baseline: if one of them drops out
of a tool's config, the card and the doctor say so. It does not flag today's gaps, such as Claude
Code lacking `workspace-mcp`, because those were never there to lose. The Work MacBook Pro and the
Windows PC have no entries yet.

**Merged with main 2026-11-12.** Main had added 15 MCP entries for the 3D tool trials. They
carry neither new field, so `config_names` and `expect` became optional: the validator checks their
shape when present, and an entry without them can never match or be called missing.

**Left for Sean.** Fill in `expect` for the servers that matter, and decide whether `computer-use`
and `node_repl` go on the ignore list. Until then the report can only say what is present.

## 2026-11-17 — the follow-up decisions

PR [snds/workspace#109](https://github.com/snds/workspace/pull/109) merged. This round is on branch
`claude/mcp-drift-declarations`. Claude Fable 5.2 · Claude Code · Personal MacBook Pro.

- **One expected set, everywhere.** Sean: "We should aim to have all MCPs consistent and available
  across surfaces, devices, platforms (where possible)." The five servers in daily use are now
  expected in Claude Code, Cursor and Codex on every declared device (`expect` with the device
  `*`), and `workspace-mcp` in Claude Desktop too. This replaces the 2026-11-12 seed. Not checkable:
  Claude Desktop's other servers (claude.ai connectors), phones and web chats.
- **`linear-sy` is Synapse's.** Sean pointed at the Synapse app. Its source says so:
  `crates/sy-access/src/surfaces.rs` writes one gateway entry per routed service (`linear-sy`,
  `jira-sy`, `github-sy`), each running `sy mcp <service>`, into every agent app it finds, and
  watches them itself. New registry entry `synapse-gateway` owns the `*-sy` names, with no
  `expect`. `linear-mcp` now lists its two lane servers by exact name.
- **The 15 trial entries have name patterns**, taken from their install steps. No `expect`.
- **The Workspace MCP fault is found.** Claude Desktop and Codex both start it with
  `/opt/homebrew/bin/python3`. Homebrew now ships only `python3.14` there, so that path is gone and
  the server cannot start. The server itself is sound (its self-test passes 45 of 45). Two changes
  follow. The installer now writes `/usr/bin/python3` when it exists, in place of whichever
  `python3` is first on the path. The report gained a fourth verdict, **cannot start**: a
  registered server whose program path is not on the machine. For that it reads each entry's
  `command` and nothing else, and still prints names only.
- **The card line is capped.** It names three of each kind and counts the rest.
- **Still open: `computer-use` and `node_repl` in Codex.** Sean answered that question with a
  wider one (can every MCP be made to load everywhere?), so they stay listed as not declared.

**The gap list on the Personal MacBook Pro after this round.**

| Tool | Missing | Cannot start |
|---|---|---|
| Claude Code | `designparser-mcp`, `linear-mcp` (it has only Synapse's `linear-sy`), `vgpu-mcp`, `workspace-mcp` | |
| Claude Desktop | | `workspace-mcp` |
| Cursor | `figma-mcp`, `workspace-mcp` | |
| Codex | | `workspace-mcp` |

**Repairing the Workspace MCP is a person's step.** Claude Desktop: run
`workspace-doctor.sh --install-mcp=claude-chat-desktop` from the main checkout, not from a worktree
(the entry records the checkout's path). Codex: its entry was made by hand, outside the installer's
marked block, so the installer refuses it; change that one `command` line to `/usr/bin/python3`.
