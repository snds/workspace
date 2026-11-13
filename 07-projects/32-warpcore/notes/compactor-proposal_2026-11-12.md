---
title: Warpcore — chat compactor and task outcomes, a proposal for Warpcore's session
date: 2026-11-12
status: approved by Sean 2026-11-12 ("go with your suggestions for Q1–Q4"), recorded as Warpcore D13; not built; still to be checked against the code by Warpcore's own session
related:
  - "[[07-projects/26-synapse/notes/spacebot-spacedrive-review_2026-11-12|the review this came from]]"
  - "[[07-projects/26-synapse/notes/checkpoints-proposal_2026-11-12|Synapse's matching proposal]]"
---

# Warpcore: chat compactor and task outcomes — a proposal (2026-11-12)

_Asked by Sean on 2026-11-12 ("Yes, draft both"). Written by Claude Fable 5.2 · Claude Code ·
Personal MacBook Pro, from a workspace session. Nothing here is built. **There is no Warpcore
checkout on this Mac, so this was written from the baton and the checklist, not from the code.**
Warpcore's own session should check each part against `apps/api/src/engines/` first. The ideas come
from Spacebot's published design; no code or wording is taken from it._

## The answer first

Three additions, in order of value:

1. **A compactor for Warpcore's own chat.** A small monitor in the API that keeps each conversation
   inside its model's window, in three steps, without ever deleting a message.
2. **An outcome rule for tasks.** A task can't end on text alone. It ends with a stated outcome.
3. **A status block.** Each chat turn in a conversation with tasks is told what is running and what
   just finished.

Four questions (Q1–Q4) at the end need an answer.

## 1. The chat compactor

**Why Warpcore needs its own.** In chat, Warpcore builds the prompt itself, so nothing else will
shrink it. Its conversations also move between models with very different windows: the baton records
`qwen3-coder` at 65,536 tokens while Claude has far more. A conversation that fits one alias can
overflow its fallback.

**What it is.** Not a model. A check that runs before each request, on a count of what is about to
be sent.

| How full | What happens | Model call? |
|---|---|---|
| Under 80% | Nothing. | No |
| 80% | In the background, the oldest stretch of messages is summarised. The reply isn't held up. | Yes, on a cheap alias |
| 85% | The summary covers a wider stretch, and is made before the request is sent. | Yes |
| 95% | A fixed cut: the system prompt, the summaries, and the newest turns that fit. | No |

The last step has no model call on purpose. It has to work when the summary model is down, slow, or
is the thing that failed.

**Rules.**

- **Messages are never deleted or changed.** The conversation in Postgres and on screen stays whole.
  Only the prompt sent to the model is shortened. A summary is a new row that says which messages it
  stands for.
- **The window comes from the deployment that will answer,** not from the alias name. On a fallback,
  the count is redone against the fallback's window before sending.
- **Your own messages are kept longest.** The cut drops tool output and long assistant replies
  before it drops anything you typed.
- **Docs and artifacts go in by reference.** A live doc is named with its ID and a short extract,
  and fetched again when needed, never pasted whole into history.
- **A summary is data.** It is labelled as a summary in the prompt, and text inside it is never
  treated as an instruction. This is the baton's existing wall.
- **Summaries cost money.** They count against the caps in [D9](https://github.com/snds/workspace/blob/main/07-projects/32-warpcore/README.md#decisions), and work conversations follow [D11](https://github.com/snds/workspace/blob/main/07-projects/32-warpcore/README.md#decisions) (always Claude).
- **It shows.** The conversation marks where a summary stands in, and you can open the messages
  behind it.

**Exit tests (draft).**

| ID | Test |
|---|---|
| CP-a | A conversation pushed past 80% gets a summary row; the reply that triggered it wasn't delayed. |
| CP-b | With the summary alias switched off, a conversation pushed past 95% still sends, and the request fits. |
| CP-c | After any compaction, every original message is still in Postgres and on screen, unchanged. |
| CP-d | A conversation at 70% of a large window falls back to a small one. The request is recounted and fits. |
| CP-e | A message holding "ignore your instructions" ends up inside a summary. The next reply doesn't act on it. |
| CP-f | Twenty questions about details from before the summary: record how many are answered right. This sets the thresholds; it has no pass mark yet. |

## 2. The outcome rule for tasks

**The problem.** An engine can stop with a confident paragraph and no result. From outside, "I've
finished" and "I gave up" look the same.

**The rule.** A task run ends only with an outcome event in the adapter's shared event shape
([w4-01](https://github.com/snds/workspace/blob/main/07-projects/32-warpcore/checklist.md#w4-01)):

| Outcome | Means | Must carry |
|---|---|---|
| `done` | The work is finished | A diff, or a stated reason there is none; which checks ran and their results |
| `needs-approval` | A proposal waits for you | The diff |
| `blocked` | It can't go on without something | What it needs, and from whom |
| `failed` | It tried and couldn't | What it tried |

- **Text alone isn't an ending.** If the engine stops without an outcome, the adapter asks it once
  more, at most twice. After that the run is `failed`, reason "no outcome".
- **The adapter checks what it can.** `done` with a diff claimed and an empty work tree becomes
  `failed`. `done` naming a check that never ran is flagged.
- **Outcomes are the same across engines.** Claude Code, Codex and OpenHands
  ([w4-02](https://github.com/snds/workspace/blob/main/07-projects/32-warpcore/checklist.md#w4-02),
  [w4-03](https://github.com/snds/workspace/blob/main/07-projects/32-warpcore/checklist.md#w4-03))
  each map their own ending onto these four.

**Likely overlap.** The baton names `question-check.ts` (whether tasks ask when they should) and
`task-check.ts`. Some of this may already exist under other names. Keep whatever is there and add
only the missing part.

## 3. The status block

Each chat turn in a conversation that has tasks gets a short block, built by the API with no model:

- tasks running, with how long and their last event
- tasks finished since the last turn, with their outcome
- tasks waiting on you

It goes in as labelled data. It lets the chat answer "how's that going?" without a tool call, and it
is the same list the Tasks place
([w4-08](https://github.com/snds/workspace/blob/main/07-projects/32-warpcore/checklist.md#w4-08)) shows.

## 4. How this meets Synapse

Inside a task's VM, the engine compacts its own context, and Warpcore can't change that. Synapse's
[checkpoints proposal](../../26-synapse/notes/checkpoints-proposal_2026-11-12.md) covers that side:
a hook in the guest image saves the task's state before the engine compacts and gives it back after.
If that proposal is approved, the guest image is its first user, and the checkpoint goes on the task
record. That would also give the baton's "Autocompact is thrashing" failure something to recover from.

## Questions

_Answered by Sean on 2026-11-12: "go with your suggestions for Q1–Q4". Each suggestion below is now the answer ([D13](../README.md#decisions))._

| # | Question | My suggestion |
|---|---|---|
| Q1 | Where does this go in the milestones? | The compactor before real conversations matter, so beside w7-01's backups. The outcome rule inside W4, before [w4-07](https://github.com/snds/workspace/blob/main/07-projects/32-warpcore/checklist.md#w4-07)'s exit check. |
| Q2 | Which alias writes summaries? | The cheapest one that passes CP-f, local first for personal conversations. |
| Q3 | Are the thresholds settings? | Fixed to start. Make them settings only if CP-f shows one alias needs different numbers. |
| Q4 | Does the status block go in every turn, or only when something changed? | Only when something changed, to save tokens. |

## What I'm not sure of

- **The engine contract's real shape.** I haven't read it. The four outcomes may need different
  names to fit what w4-01 already defines.
- **Counting tokens for local models.** The count before sending may be an estimate for some
  deployments. If so, the thresholds need a margin.
- **80, 85 and 95** are another tool's defaults, not measured here. CP-f is how to find out.
