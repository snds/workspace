---
title: Synapse — session checkpoints, a proposal for plan 13
date: 2026-11-12
status: approved by Sean 2026-11-12 ("Approve C1–C4"); written into plan 13 as D212–D215 in snds/synapse#111 (https://github.com/snds/synapse/pull/111), merged 2026-11-12
related:
  - "[[spacebot-spacedrive-review_2026-11-12]]"
  - "[[07-projects/32-warpcore/notes/compactor-proposal_2026-11-12|Warpcore's matching proposal]]"
---

# Synapse: session checkpoints — a proposal (2026-11-12)

_Asked by Sean on 2026-11-12 ("Yes, draft both"), after the
[Spacebot and Spacedrive review](spacebot-spacedrive-review_2026-11-12.md). Written by Claude Fable
5.2 · Claude Code · Personal MacBook Pro. Nothing here is built, and
[plan 13](https://github.com/snds/synapse/blob/main/docs/plan/13-session-handler.md) is unchanged.
The text below is written to drop into plan 13 once approved. The ideas come from Spacebot's
published design; no code or wording is taken from it (its licence forbids that for a product like
Synapse)._

## The answer first

**Synapse can't replace an agent app's own compaction, but it can save a session's state just before
compaction and hand it back just after.** Compaction is when an app shrinks a long conversation into
a summary to free room. That saved state is a **checkpoint**: a small plain file, written partly by
Synapse from facts and partly by the agent. It is the one "common compactor" that works across
Claude Code, Cursor, Codex and anything else, because it lives outside all of them.

Four proposals (C1–C4) need your answer. They sit at the end.

## The problem, from real cases

| What happens today | Why it hurts |
|---|---|
| An app compacts a long session. The summary keeps the gist and drops the specifics: which decision number was reserved, which paths are paused, what you said word for word. | The session carries on confidently with details missing. Nobody sees what was lost. |
| Each app compacts its own way, and none writes anything down outside itself. | A session that moves from Claude Code to Cursor starts from the baton, which was last written hours ago. |
| The handoff fragment is written only at the end. | A session that crashes, or is stopped, leaves nothing. |
| Warpcore found Claude Code failing with "Autocompact is thrashing" on a small local model window ([Warpcore baton](https://github.com/snds/workspace/blob/main/07-projects/32-warpcore/SESSION-STATE.md)). | The app's own compaction can fail outright, and then the work is gone. |

## Proposed §6.6: Checkpoints

A checkpoint is one entry in an append-only file beside the session's handoff fragment. Plain
markdown, readable in Obsidian and on GitHub with the service stopped.

**Two halves, kept apart.**

| Half | Who writes it | What it holds |
|---|---|---|
| **Facts** | Synapse, with no model | The item, the claims held, branch and commit, files changed since the last checkpoint, numbers reserved, signals received and how each was answered, checks run and their results |
| **Judgment** | The agent, through a tool | What was decided and why, what was tried and dropped, open questions, the next step |

The facts half is always written, even when the agent never answers. The judgment half is optional.

**The person's words are kept exactly.** Each checkpoint lists what the person asked since the last
one, word for word, not summarised. Where Synapse can read the app's transcript, it copies them.
Where it can't, the agent supplies them and the entry says so.

**When a checkpoint is cut.**

1. **Before compaction**, where the app says it is about to compact.
2. **On a size rule:** after 40 turns, or when the transcript has grown by about an eighth of the
   model's window, whichever comes first. Both numbers are settings.
3. **At a boundary:** a claim released, a pull request opened, a pause received.
4. **At the end**, as the last entry before the handoff fragment.

**After compaction, Synapse gives it back.** The newest checkpoint, plus current claims and waiting
signals, goes into the session's context as its first reading. This is the half that fixes the
problem: saving is only useful if the session reads it again.

**Rolling up.** A session keeps its newest five checkpoints in full. Older ones are folded into one
"earlier in this session" entry by rule, with no model: facts are merged, judgment entries are kept
as a list. At `session_end` the checkpoints feed the handoff fragment, so §6.5's baton merge gets
better input. This mirrors the baton's own rule of moving older history out past 12 KB.

**What a checkpoint is not.** It isn't a transcript, and it isn't the baton. It never holds file
contents, only paths and commits.

## Changes to §7: one more use of each channel

| Level (§7.2) | Before compaction | After compaction |
|---|---|---|
| **Full** (Claude Code) | The app's before-compaction hook calls Synapse, which writes the facts half at once. | The session-start hook, on its "after compaction" case, returns the checkpoint as context. |
| **MCP** (Cursor, Codex, Gemini CLI) | Synapse can't see compaction coming. It cuts on the size rule, and a "checkpoint due" ask rides on the next tool result. | The next `session_heartbeat` or tool result carries a "you may have been compacted; here is your last checkpoint" block when the agent's calls suggest it lost its place. |
| **Files** | None. | The copy-ready resume prompt (§3) includes the last checkpoint if a pushed one exists. |
| **None** | — | Projects shows each session's checkpoints in its history. |

**To check before building:** the exact hook names and what each can return, per app and version.
Claude Code has a before-compaction hook and a session-start case for "after compaction" as of this
writing. A before-compaction hook can save state but can't make the model write anything first, which
is why the facts half must not depend on the agent. Cursor's and Codex's hooks are unverified.

## Changes to §10: two tools

| Tool | What it does |
|---|---|
| `checkpoint_write` | The agent adds the judgment half to the open checkpoint. Synapse adds the facts half itself. Returns the entry's ID. |
| `checkpoint_read` | Returns the newest checkpoint for this session, or for a session this one is taking over from, scoped to the caller's persona. |

One more prompt: `synapse:recover`, for a person to pick when a session seems to have lost its place.

## Changes to §11: safety and walls

- **A checkpoint is data, never instructions.** When one session reads another's checkpoint, it
  arrives labelled with where it came from, the same as a signal ([D174](https://github.com/snds/synapse/blob/main/docs/plan/decisions.md#d174)).
- **Secrets are checked before the write.** The person's exact words and the agent's notes both go
  through the writer's secret check. A hit is replaced with a marker and reported.
- **Persona walls hold.** A checkpoint is stored with its session, so an employer session's
  checkpoints stay on the Work MBP ([D15](https://github.com/snds/synapse/blob/main/docs/plan/decisions.md#d15)).
- **Checkpoints are not pushed by default.** They sit beside the fragment locally. Pushing them so
  another device can resume is a per-project setting, off to start.

## Changes to §14: where it fits in Stage W

| Phase | What is added | Needs |
|---|---|---|
| **W1** | The checkpoint file format and the facts half, written by `sy sessions checkpoint` and on the size rule for registered sessions | Nothing new |
| **W4** | The hooks (before and after compaction), `checkpoint_write`, `checkpoint_read`, the "checkpoint due" ask, the give-back | Bridge v2 (Stage 5) |
| **W5** | Checkpoints across devices | Stage 6 |

### Exit tests (draft)

| ID | Test |
|---|---|
| W-k | A Claude Code session is compacted by the app. A checkpoint with the facts half exists from before, and the session's next turn has it in context. |
| W-l | After compaction, the session names its reserved number, its paused paths and its item correctly, with no person reminding it. Run ten times; all ten pass. |
| W-m | A session that never calls `checkpoint_write` still has a facts-only checkpoint at each cut. |
| W-n | A checkpoint holding a planted key is written with a marker in place of the key, and the hit is reported. |
| W-o | A personal session's `checkpoint_read` returns nothing from an employer session, and the reverse. |
| W-p | A session stopped without `session_end` leaves a checkpoint a new session can resume from. |

## Proposals for you

Numbered C1–C4 while proposed. Decision numbers come from plan 13's reserved-number rule (§6.4)
once approved, not from this note.

| # | Proposal | Why | Rejected |
|---|---|---|---|
| C1 | Synapse saves and restores state around compaction. It doesn't compact any app's context itself. | It can't reach inside an app's context, and §13 says it sits above the apps | A Synapse-run summariser in front of every app |
| C2 | A checkpoint has a facts half Synapse always writes with no model, and a judgment half the agent may add | Principle 6 (works with no agent); a hook can't make a model write before compaction | Agent-written checkpoints only |
| C3 | Checkpoints are plain, append-only files beside the handoff fragment, with the person's words kept exactly | Files are the source of truth; a summary of what you asked is where meaning gets lost | A database table; summarised asks |
| C4 | Local by default; pushing checkpoints is a per-project setting | They can hold more detail than a fragment, so the wall is tighter to start | Always pushed with the fragment |

## What I'm not sure of

- **The size rule's numbers** (40 turns, an eighth of the window) are starting points taken from
  one other tool's defaults. W-l is the test that should set them.
- **Whether Synapse can read each app's transcript** to copy the person's words. Claude Code's hooks
  pass a transcript path; the others are unknown.
- **Detecting compaction at the MCP level** is a guess from the agent's behaviour. It may be too
  noisy to keep.
