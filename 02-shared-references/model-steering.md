---
title: Model steering
spec_version: "1.0"
status: canonical
---

# Model steering

Each model family has habits that pull its writing away from the [output contract](output-contract.md). This page names each habit and the rule that counters it. Find your family, apply its rules, then run `output-check.py`.

The goal is the same outcome from every agent. Grok can keep its own voice. It cannot skip the shape, the caps, or the proof.

Evidence grades: **seen** means it happened in this workspace and is written down. **reported** means public reviews describe it and this workspace has not confirmed it yet. Move a habit to seen, or delete it, when a real session settles it.

## How a surface finds its family

| Surface | Model family | Where the rules load |
|---|---|---|
| Grok Build | Grok | `.grok/rules/output.md` and `AGENTS.md` |
| Claude Code, Claude chat | Claude | `CLAUDE.md`, which imports `AGENTS.md` |
| Codex, ChatGPT | GPT | `AGENTS.md`, `~/.codex/AGENTS.md` |
| Gemini CLI, Antigravity | Gemini | `GEMINI.md`, `.gemini/settings.json` |
| Cursor, Copilot, Windsurf | the model picked in the tool | `.cursor/rules/`, `.github/copilot-instructions.md`, `.windsurf/rules/` |
| Aider, OpenCode, local models | the model behind it | `AGENTS.md` through the tool's read list |

When a tool can run several models, use the section for the model that is running, not the tool.

## Grok (Grok Build, Grok 4.x)

- **Seen (2026-12-17): long markdown files.** Grok writes several large files where one short one would do. Counter: write one file per job. Stay under the word cap. Do not add a summary file about the other files.
- **Seen (2026-12-17): plans that are hard to scan.** Steps run long and mix the step with its reasons. Counter: one line per step, verb first, at most 7 steps. Put reasons under the plan, never inside a step.
- **Seen (2026-12-17): open work copied, finished work left out.** The Linear setup filed only open items, so built projects read 0% done. Counter: follow Progress honesty in the contract. Count done work first. <!-- lesson: tracker-progress-honesty -->
- **Seen (2026-12-17): the same rule repeated in every section.** Counter: state a rule once and link to it.
- In plan mode, `PLAN.md` uses the plan shape. Delete it after the plan is approved and the steps are on the baton.

## GPT (Codex, ChatGPT)

- **Reported: answers turn into bullet fragments.** Counter: write full sentences. Use a list only for steps or parallel items.
- **Reported: scope grows past the ask.** Counter: do only what was asked. Name anything extra once, at the end, as a suggestion.
- **Reported: confident claims without a source.** Counter: link the file, line, or page behind each claim about state.

## Gemini (Gemini CLI, Antigravity)

- **Reported: long preambles and restated context.** Counter: the first line is the answer. Never restate the ask.
- **Reported: tables used for everything.** Counter: a table only for comparing 3 or more items on the same columns, at most 4 columns.
- **Reported: drift from instructions in long sessions.** Counter: re-read this page and the contract's core block before each written output.

## Claude (Claude Code, Claude chat)

- **Seen (2026-12-19): batons grow into walls of ids and links.** The Lockdown baton's Live handoff is about 870 words. Counter: the handoff shape caps it at 500. Move the rest to history.
- **Seen: checklists and questions at the end of every reply.** Counter: one follow-up at most, named once.
- **Seen: em-dashes and arrow chains in prose.** Counter: plain sentences. Arrows only in a Fix line of a report.

## Open-weight and local models (Kimi, Qwen, Gemma, Llama)

- **Reported: weak at following long rule files.** Counter: load only `AGENTS.md`'s core rules and this page's block for the family. Give the model the skeleton of the shape in the prompt.
- **Reported: invented file paths.** Counter: check every path exists before linking it.

## Adding a family or a habit

1. Write the habit as one sentence, with a grade and a date.
2. Write the counter as one rule a reviewer can check.
3. If `output-check.py` can catch it, add the flag there with a self-test case.

Related: [output-contract.md](output-contract.md), [surfaces](../00-bootstrap/SURFACES.md), [model routing](model-routing.md).
