---
title: Skill lifecycle
status: canonical
description: How skills, hubs, expert agents and harnesses get an activity score, get shelved and unshelved, get a refresher on pickup, raise scored proposals (pausing mid-work when the approach may be wrong), get pinned, and come up for keep, merge or archive review.
created: 2026-12-21
---

# Skill lifecycle

**A skill is never dead. When it stops being used and stops being meaningfully improved, it is shelved: it still triggers, but it isn't preloaded, and picking it up again starts a refresher.** The engine is `python3 09-tools/skill-lifecycle.py`. Its settings are in [skill-lifecycle.json](skill-lifecycle.json). Sean set the shape on 2026-12-21: mechanical first, agents only for judgment, nothing deleted on its own, and no new keys or tokens.

## Where things live

| What | Where | Who writes it |
|---|---|---|
| Settings: thresholds, pins, rubric | `02-shared-references/skill-lifecycle.json` | Sean (or an agent on his word) |
| States per item | `06-context/skill-lifecycle-index.json` | the engine (`index`), never by hand |
| Use days per item | `06-context/skill-usage/<device>.json` | the engine (`usage`), one file per device |
| Labels, proposals, decisions, snoozes, flags | `06-context/skill-lifecycle-log.jsonl` | agents and Sean, append-only |

Nothing goes into skill files. Computed state stays in the index, so skill frontmatter keeps only what a person wrote.

## The activity score

Each item has a score that rises with use and with meaningful edits, then halves every `half_life_days` (60). Below `shelve_below` (0.5) the item is shelved.

- **A use** adds `use_weight` (1.0), once per day. A use is a turn where the router pointed at the skill, read from the route log (`prompt_route.py`). One use always unshelves, because the use weight is above the line.
- **An edit** adds `edit_weight` (2.0) times its significance, from 0 to 1. Significance counts the words of instructions that changed. It ignores frontmatter, the generated `## Related` block, formatting, and one-word typo fixes. Under `min_meaningful_words` (12) it counts 0. A commit that touches more than `bulk_commit_items` (25) items is a sweep and counts 0.
- **Plain meaning:** a skill used once stays active about two months. A full rewrite keeps it active about four.

The measure is mechanical. An agent can replace it for one edit with a label (`label`), which is how "meaningful" gets judged when words alone mislead. A rename that changes 300 words isn't an improvement, and one changed rule can be.

**Use data starts when the route log starts.** The index refuses to write on a checkout with no use data (the cloud, a fresh clone), because states from edits alone would shelve skills that are in use. The review list also waits until use data covers its window before it calls anything "little used".

## Shelved and active

| | Active | Shelved |
|---|---|---|
| Triggers on a matching request | yes | yes, the same |
| Preloaded (pins, Synapse exports) | when pinned | never |
| Refresher on pickup | no | yes |
| Leaves on its own | no | no, never deleted |

## The refresher on pickup

When the router sends a request to a shelved skill, the injection adds one line: run `skill-lifecycle.py pickup <skill>` before trusting it. The pickup lists what changed since the skill was last used: its own text, its linked skills (hub, prerequisites, related, lenses, defers-to), the capabilities it requires, and the workspace files its body names. The agent reads those, checks the outside guidance the skill depends on, and carries on with the task. It costs nothing unless a shelved skill fires.

## Proposals: scored before they reach Sean

When the refresher, or any task, turns up better guidance, the agent writes a proposal and runs `skill-lifecycle.py propose <file>`. The kinds are: edit the skill, add an adjacent skill, create an expert agent, or merge related skills into a hub with spokes.

```json
{
  "item": "uid-color-for-ui",
  "pickup_id": "uid-color-for-ui@2026-12-21",
  "kind": "edit-skill",
  "phase": "mid-work",
  "title": "One line",
  "summary": "What to change and why, in a few sentences.",
  "targets": ["uid-color-for-ui"],
  "triggers": [],
  "evidence": [{"source": "https://…", "kind": "primary", "published": "2026-11-02", "note": "what it shows"}],
  "scores": {
    "evidence": {"score": 3, "reason": "…"},
    "gain": {"score": 2, "reason": "…"},
    "effort": {"score": 1, "reason": "…"},
    "overlap": {"score": 0, "reason": "…"}
  },
  "scope_of_change": {"score": 3, "reason": "the practice this task follows is outdated"}
}
```

**The rubric.** Each dimension is 0 to 3 with a one-line reason. The total weighs evidence 35%, gain 35%, low effort 15%, and low overlap 15%. The engine checks the agent's own scores:

- **Evidence** is capped by the sources: none gives 0, one gives 1, two give 2, and 3 needs a primary source. A path must exist; a link must be https.
- **Gain** can't exceed evidence plus one.
- **Overlap** for a new skill or agent is measured against existing triggers, and the higher of the two scores counts.
- **Scope of change** can't exceed evidence.

**What happens next** (`surface_at` 0.6, one card per skill per pickup, snooze with `snooze`):

| Result | When | What the agent does |
|---|---|---|
| **pause-and-ask** (exit 3) | a mid-work proposal above the bar with scope of change 2 or more and at least one source published in the last 180 days | Stop the task before more effort goes in. Ask Sean whether to switch approach, with the recent links the engine prints. |
| **queue** | above the bar otherwise | Keep working. The card shows when the task wraps up (`inbox`). |
| **hold** | below the bar, snoozed, or a stronger card already exists for this pickup | Nothing reaches Sean. It stays in the log. |

Sean's reason for the pause (2026-12-21): a skill can rest on a practice that has moved on. If the work could be redone far better, it's worth stopping before more effort goes in. The pause needs recent sources so the case rests on new guidance, not the agent's say-so. Without a recent dated source, a big proposal waits for wrap-up.

## When things trigger mid-session

| Moment | What fires | Agent or engine |
|---|---|---|
| A shelved skill is routed | the pickup line in the injection, then `pickup` | engine line, agent runs it |
| The refresher or task finds better guidance | `propose`; exit 3 pauses the task | agent writes, engine scores |
| Sean corrects the agent in a skill's domain | `flag <skill> --why correction` | agent |
| A check fails after a skill was used | `flag <skill> --why check-failed` | agent |
| The agent edits a skill | `label --next` at session end (session-end Step 5.7) | agent |
| Nightly | `usage`, `index`, notices on the session-start card | engine (upkeep) |

A flagged skill joins the review list for 90 days, even if it was kept.

## Pins

A pin keeps an item active and preloaded. Pins draw from one budget, `pins.budget_tokens` (12,000), and every pin shows its cost (`pins`, `pin <item>`). A hub pin costs only the hub's own file, because its spokes load when needed. A single skill costs its whole load chain. So hubs are the default pin, and single skills are allowed. Over budget, `pin` refuses unless `--force`.

## The review list

`review` lists items to look at, like a disk-cleaner list. An item is listed when it has been shelved for over a year, or has had no meaningful change in 6 months and two or fewer use days in that time, or was flagged recently. Each gets one of three answers: `keep` (hidden for a year), `merge` (an agent drafts a hub-and-spoke proposal), or `archive` (an agent archives it per the mutation policy, with `_archive/` and an ARCHIVE-LOG entry). Pinned items never appear. Nothing is deleted.

## Long skills

`python3 09-tools/skill-size.py check` flags every SKILL.md over 500 lines (the Agent Skills spec's guidance), and long ones that are mostly code blocks and tables. On 2026-12-21 that was 23 over 500 lines, led by `figma-ds-generation-pipeline` at 1,187. It also checks pointers: a `references/` file the SKILL.md never names is listed, because no agent is told to read it, and a pointer to a missing file fails the check. The 7 pointers already broken that day are listed in `size.known_broken` and only reported; fixing one means dropping it from the list.

Shrinking a skill must not cost it any function, so the work splits three ways:

1. **Mechanical flags.** Size, code share, and pointers, as above. `skill-size.py show <skill>` lists each section with its size, code share, and count of rule-like lines.
2. **An agent picks what moves.** It writes a `move-to-reference` proposal naming each section (`heading`), its file (`to`: `references/<name>.md`), and when to read it (`when`). Rules, steps, and gates stay in SKILL.md, because a rule moved out of the always-read file stops steering the agent. Sean accepts or declines it with `decide`.
3. **The move is mechanical.** `skill-size.py move --proposal ID` runs only on an accepted proposal. It moves each section whole, leaves `When <condition>, read [file](file).` in its place, and refuses if any word would be lost, or if a section holds rule-like lines (must, never, always, gate, a numbered step) that the proposal didn't list under `keep_rules_ok`. Afterwards an agent reruns the same real tasks with the skill before and after the move and compares the results.

## Thresholds: global here, a cascade in Synapse

In this workspace every threshold is global (`allow_overrides: false`), as Sean asked. The engine already resolves a cascade, so Synapse can turn it on and add rows. The order is kind, then domain, then hub, then item, and the later one wins. For example, an AI-tooling domain can use a 30-day half-life while design skills keep 60.

## Beyond skills

The same score and states apply to **expert agents** (`.cursor/agents/*.md`, as `agent:<name>`) and **harnesses** (named by their files in the settings, as `harness:<name>`). For now these get edit signal only. The route log doesn't record their use yet, so they lean toward shelved until it does. **Project context** and **batons** are the next candidates. Batons already have their own staleness check in upkeep, and project context would need a use signal first.

## Commands

```
python3 09-tools/skill-lifecycle.py status [--state shelved]
python3 09-tools/skill-lifecycle.py show <item>
python3 09-tools/skill-lifecycle.py pickup <item>
python3 09-tools/skill-lifecycle.py label --next
python3 09-tools/skill-lifecycle.py propose <file>
python3 09-tools/skill-lifecycle.py inbox | decide --id ID --accept|--decline | snooze <item>
python3 09-tools/skill-lifecycle.py flag <item> --why correction|check-failed
python3 09-tools/skill-lifecycle.py pins | pin <item> | unpin <item>
python3 09-tools/skill-lifecycle.py review [--decide <item> keep|merge|archive]
```
