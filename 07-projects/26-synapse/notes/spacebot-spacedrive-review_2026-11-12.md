---
title: Spacebot and Spacedrive — fit review for Synapse and Warpcore
date: 2026-11-12
status: review, acted on 2026-11-12 — Spacebot's ideas taken as Synapse D212–D215 (snds/synapse#111) and Warpcore D13; Spacedrive parked (ask a-spacedrive-recheck); the Spacebot pilot is undecided (ask a-spacebot-pilot)
related:
  - "[[07-projects/26-synapse/SESSION-STATE|Synapse baton]]"
  - "[[07-projects/32-warpcore/SESSION-STATE|Warpcore baton]]"
---

# Spacebot and Spacedrive — fit review (2026-11-12)

_Asked by Sean on 2026-11-12. Written by Claude Fable 5.2 · Claude Code · Personal MacBook Pro.
Both repos were read on the web that day (README, AGENTS.md, docs, licence, Dockerfile, releases,
Spacedrive's `PROJECT_STATUS.md`). No code was run. Dated claims: re-check before acting._

## The answer first

- **Spacebot: take its ideas, not its code, and don't make it the coordinator.**
- **Spacedrive: not ready. Park it, with a re-check list.**

## Spacebot (github.com/spacedriveapp/spacebot)

**What it is.** A Rust program that runs chat assistants for teams (Discord, Slack, Telegram and
more). One binary, version 0.5.0, in beta. Its docs say config and interfaces still change between
minor versions.

**Its design, in five parts.**

| Part | Job |
|---|---|
| Channel | Talks to the person. Never does the work itself. |
| Branch | A copy of the conversation that thinks, reads memory, returns one conclusion, then is deleted. |
| Worker | Does a task with its own tools. Must end by reporting an outcome. |
| Compactor | Not a model. A monitor that watches how full the context is and starts a summary job. |
| Cortex | Watches the whole system and writes a short memory briefing on a timer. |

**Compactor numbers.** At 80% full it summarises in the background. At 85% it summarises harder. At
95% it drops the oldest half with no model call. A second mode ("chronicle") writes append-only
checkpoints every 40 messages or 12% of the window, and rolls old checkpoints up in batches.

**Why not adopt it as the coordinator.**

1. **Licence.** FSL-1.1-ALv2 (Functional Source License). Personal use is fine. Using it inside a
   product that offers similar functions is not. Synapse has a commercial path
   (`docs/plan/08-commercial-path.md`), so its code can't go into Synapse or Warpcore. Each version
   becomes Apache 2.0 two years after its release.
2. **It doesn't drive our engines.** Workers are its own built-in agent or OpenCode. Claude Code,
   Codex and the Agent Client Protocol are not supported. Warpcore's engine order (D7) is Claude Code,
   Codex, OpenHands. Its README says a boundary for other coding agents is "landing next": not shipped.
3. **Memory lives in databases** (SQLite, LanceDB), with no export found. Synapse's rule is plain
   files as the source of truth.
4. **A daemon, not a library.** No documented way to embed it. It connects to MCP (Model Context
   Protocol) servers as a client; it doesn't offer one.
5. **Weaker walls than we have.** No login is documented on its API or web page, and that API can
   read secrets and switch the sandbox off. Its sandbox is bubblewrap; Warpcore already gives each
   task its own VM.
6. **It overlaps work already planned.** Synapse plan 13 (claims, collisions, signals) and Warpcore
   W4 (engines, sandboxes) cover coordination for the tools Sean actually uses.

**What to take (ideas only, written fresh).**

| Idea | Where it lands |
|---|---|
| Compactor as a monitor outside the model, with three thresholds and a no-model emergency cut | Warpcore's own chat (it owns that context) |
| Chronicle checkpoints: append-only, cut on a size rule, rolled up later | Synapse `sy-session`: a tool-neutral checkpoint file per session, fed by each tool's hook (Claude Code's PreCompact and Stop hooks first). This is the "common compactor": Synapse can't replace a tool's own compaction, but it can save the state before it happens. |
| Status block each turn listing running and just-finished workers | Plan 13 §7 signals; Warpcore task list |
| A worker can't finish with text alone; it must report an outcome | Warpcore W4 engine contract |
| Branch: fork the context, return one conclusion, delete the rest | Warpcore chat; Claude Code subagents already do this |
| A model per role with fallbacks on 429/5xx only | LiteLLM aliases in the gateway |

**Optional pilot.** Run the Docker image on Unraid as a test only: behind Cloudflare Access, pointed
at the LiteLLM gateway as a custom OpenAI-style provider, no Docker socket mounted, no messaging
adapters. Value: see the compactor and status block working before writing ours. Not needed.

## Spacedrive (github.com/spacedriveapp/spacedrive)

**What it is.** A file layer that indexes files where they sit, across devices and clouds. Apache 2.0.
The `main` branch is a full rewrite (v2).

**Why it can't be the access layer yet (as of 2026-11-12).**

- **Pre-beta.** Beta 1 is planned for 2026-11-15 and has slipped twice. Nightlies can change schemas
  with no migration.
- **No iPhone app.** The iOS app is a private prototype.
- **Windows is a command-line preview.** No desktop app, no auto-start.
- **No published Docker image and no Unraid template.** The server builds from source.
- **Server login is HTTP Basic,** default `admin:changeme`, no TLS documented, no roles.
- **Sync has open faults.** Its status page records paired devices with "zero eligible sync peers".
  Joining a library and fetching a copy are still in progress.
- **It syncs the index, not the files.** File bytes move only under an explicit policy, and the docs
  don't say that policy engine is finished.
- **No built-in skip for `.git` and `node_modules`.** Listed as remaining work.
- **The index isn't encrypted on disk.** Listed as future.
- **Its Spacebot surfaces were removed on 2026-09-25,** per its status page (read through a summary;
  confirm before relying on it). The pairing described in Spacebot's README has no matching half here today.

**Two rules of ours it would cut across.**

- The workspace contract says git is the sync mechanism and there is no sync layer. A second sync
  under git repos risks half-synced working trees. Spacedrive would fit files that aren't in git:
  media, design files, large assets.
- Employer files stay in their repo and on their devices. Only the personal persona could ever use a
  server on Unraid.

**What fits later.** Its grants (per source or subfolder, read versus change, expiry, revoke) map
well onto personas. Its `sd mcp` command exposes the same operations to agents, so a Warpcore task
could get a read-only view of one folder.

**Re-check when all of these are true:** a tagged beta with a published server image; a public iOS
app; a Windows desktop app; the managed-folder skip list; the sync-peer fault closed.

## What happened next (2026-11-12)

- Steps 1 and 2 were approved by Sean and recorded: [checkpoints-proposal_2026-11-12](checkpoints-proposal_2026-11-12.md) (Synapse D212–D215, merged in snds/synapse#111) and Warpcore's [compactor-proposal_2026-11-12](../../32-warpcore/notes/compactor-proposal_2026-11-12.md) (Warpcore D13). Neither is built.
- Steps 3 and 4 are tracked in [asks.md](../asks.md): `a-spacedrive-recheck` and `a-spacebot-pilot`.

## Suggested next steps (as first written)

1. Add a "checkpoints" section to Synapse plan 13 (the tool-neutral compactor).
2. Add the tiered compactor to Warpcore's chat, and the outcome rule to the W4 engine contract.
3. Park Spacedrive with the re-check list above.
4. Optional: the Spacebot pilot container.
