---
title: Output contract
spec_version: "1.0"
status: canonical
---

# Output contract

Every agent writes plans, reports, status, and handoffs in the same five shapes. The model can sound different. The shape, the length, and the honesty stay the same.

Why: Sean reads on a phone between tasks, and long or loose writing is hard to act on. A fixed shape lets him find the decision, the next step, and the proof in the same place every time, whichever agent wrote it.

Check any file before handing it over:

```bash
python3 09-tools/output-check.py <file> --shape <answer|plan|report|status|handoff>
```

Model-specific habits and their counters: [model-steering.md](model-steering.md).

## Core rules

The block below is copied word for word into each agent's own rule file by `output-check.py render`. Edit it here only.

<!-- output-core:start -->
## Output core (every agent, every model)

1. The first line answers or decides. No preamble. Do not restate the ask.
2. Pick one shape: answer, plan, report, status, or handoff. Use its skeleton from `02-shared-references/output-contract.md`.
3. Plan: at most 7 numbered steps. One line each: verb, object, and how you will know it is done.
4. Report: a summary of at most 5 lines first. Then Keep, Fix, and Drop. Then numbered next steps.
5. Status: Done, then Next, then Waiting on. Count finished work before open work.
6. Length: a reply fits one screen, about 250 words, unless Sean asks for more. A file stays under 1,200 words. Split a longer file.
7. Headings at most two levels deep. Lists one level deep. Tables at most 4 columns.
8. Ordinary words. One idea per sentence. Sentences average under 20 words. No hype words.
9. Never invent status or progress. Copy it from the source and link the source.
10. Before handing a file over, run `python3 09-tools/output-check.py <file> --shape <shape>` and fix what it flags.
11. At the start, run `python3 09-tools/agent-feedback.py brief --family <yours>` and apply what other agents learned. Before you finish, record one lesson with `agent-feedback.py add`. CI asks for it.
12. Every pull request names its Linear issue in the body, such as `Closes SEA-123`. No issue yet? Create one in the repo's project first.
<!-- output-core:end -->

## The five shapes

### Answer

For a question. At most 250 words.

```markdown
<The answer in one sentence.>

<Why, in one to three sentences.>

<The tradeoff, only if there is one.>
```

### Plan

For work that has not started. At most 400 words. Seven steps or fewer. If the work needs more, the plan is too big: split it into phases and plan only the first.

```markdown
<What this plan gets done, in one sentence.>

1. <Verb> <object>. Done when <visible check>.
2. ...

First thing that could break: <step number and why>.
Decision needed from Sean: <one question, or "none">.
```

### Report

For an evaluation, an audit, or a review. At most 1,200 words.

```markdown
<Verdict in one sentence.>

<Summary in at most 5 lines: what was checked, what is worth keeping, what must change.>

## Keep
- <thing>: <why it earns its place>.

## Fix
- <thing>: <what is wrong> → <the fix>.

## Drop
- <thing>: <why it costs more than it gives>.

## Next
1. <Verb> <object>.
```

### Status

For "where is this?". At most 300 words. Done comes first, because finished work is the part a tracker most often loses.

```markdown
<One sentence: how far along, in the source's own numbers.>

Done: <finished work, with counts from the source>.
Next: <the next one to three steps>.
Waiting on: <a person and the thing, or "nothing">.
Source: <link>.
```

### Handoff

For the next agent. At most 500 words. This is the shape of a project baton's Live handoff.

```markdown
Focus: <one sentence>.
Last action: <what was done, by which agent, with a link>.
Next action: <one step the next agent can start without asking>.
Open decisions: <numbered, or "none">.
Do not touch: <in-flight work, or "nothing">.
```

## Progress honesty

A tracker must show finished work as finished. When an agent mirrors a project into Linear, Jira, or a board:

1. Record finished stages as done issues under their milestones, with a link to the proof.
2. Give done and open issues estimates, so the progress bar weighs the work.
3. Set the start date to the day the work started, from the baton's first entry. Never the setup day.
4. Post one status update per project in the status shape.
5. Link every pull request to an issue in its project, so Reviews can show and group it by project.

An agent that copies only the open items makes a project that is 70% built look 0% built. That is a false report, even when every line in it is true.

## What the check catches

`output-check.py` flags these. Each one is a habit some model has in this workspace.

| Flag | What it means |
|---|---|
| `lead` | The first line is preamble, or longer than 40 words |
| `length` | Over the word cap for the shape |
| `depth` | A third heading level, or a nested list |
| `table` | A table wider than 4 columns |
| `steps` | A plan with more than 7 steps, or a step over 30 words |
| `sections` | A shape is missing a required part |
| `sentences` | Sentences average 25 words or more |
| `hype` | Words such as comprehensive, robust, seamless, or leverage |
| `recap` | A closing "In summary" that repeats the top |

The check cannot judge whether the content is right. It only keeps the shape readable, so a person can judge the content quickly.

Related: [model-steering.md](model-steering.md), [plain language](../08-knowledge/design/plain-language.md), [user preferences](../04-preferences/user-preferences.md).
