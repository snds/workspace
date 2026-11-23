---
tags: [references, rationale, ask-why, sycophancy, anchoring, design-rationale, cross-domain]
created: 2026-11-23
updated: 2026-11-23
status: provisional
confidence: medium
sources: [Sean Sands, Warpcore settings review, 2026-11-23; Sharma et al. 2023, Towards Understanding Sycophancy in Language Models, arXiv 2310.13548; Huang et al. 2023, Large Language Models Cannot Self-Correct Reasoning Yet, arXiv 2310.01798; Zheng et al. 2023, Step-Back Prompting, arXiv 2310.06117; MacLean et al. 1991, Questions, Options, and Criteria; Nygard 2011, Documenting Architecture Decisions]
related_skills: [why-check, lead-ux-designer, failure-mode-premortem, self-improve]
related_projects: [32-warpcore, 19-workspace-brain]
---

# Reference-trap ledger

## For future agent

This is the memory behind the [[why-check]] skill. Each row is a *class* of reference trap: a
part of a source that made sense for whoever made it and gets copied into our work where it
doesn't. Match rows by pattern before you adopt a reference, and name any match in your why
table. When Sean corrects a choice with "why is it like this?", add the class here in the same
session. Keep rows short. The case goes in the "First seen" column, not in a story.

## How to read a row

- **Trap**: the pattern, named so it can be matched.
- **Tell**: what it looks like in a reference.
- **Whose reason**: why it exists in the source.
- **Ask**: the question that catches it.
- **Usual fix**: what we usually do instead. It is a default, not a rule.

## The ledger

| ID | Trap | Tell | Whose reason | Ask | Usual fix | First seen |
|---|---|---|---|---|---|---|
| RT-01 | **Vendor-shaped grouping** | Items grouped by the company that sells or bills for them | The source's business model or org chart | Does our user think in these groups, or does the vendor? | Group by the user's mental model (agent, task, outcome) | Warpcore settings, 2026-11-23: Claude grouped under OpenRouter, though it is its own agent with its own models |
| RT-02 | **Scale-shaped step** | A search, filter, or wizard in front of a short list | The source has hundreds of items; we have a handful | How many items will our user actually see? Can they scan it? | Show the popular items up front; keep search as a fallback | Warpcore settings, 2026-11-23: a search to add providers instead of listing popular models |
| RT-03 | **Platform constraint carried over** | A layout, limit, or flow that exists because of the source's platform (mobile nav on desktop, a browser limit, an OS convention) | The source's platform | Does our platform have this limit? | Use what our platform does well | Seeded from known pattern |
| RT-04 | **Legacy kept as design** | An odd step, field, or name that matches an old system or migration | The source's history | Would anyone design it this way starting today? | Design for today; keep only what users rely on | Seeded from known pattern |
| RT-05 | **Consumer pattern in enterprise (or the reverse)** | A one-action funnel, playful empty state, or social pattern in a dense workflow tool | The source's audience | Is our user a power user doing this all day? (framework #03 precedent buckets) | Match the audience's precedent bucket | Seeded from framework #03 |
| RT-06 | **Agent echo** | A choice that only exists because an earlier agent, doc, or draft made it | The earlier agent's guess | Who decided this, and on what evidence? | Treat it as a proposal; re-derive from the user job | Seeded from Sean's recurring "ask why" correction |
| RT-07 | **Convention without its reason** | "Everyone does it this way" with no stated purpose | Often a real user need, sometimes just habit | What does this convention protect? | Keep it if it protects recognition, accessibility, or muscle memory; otherwise question it | Seeded from Chesterton's fence |

## Why agents fall into these

Models lean toward agreeing with what they are shown, and examples in context anchor the
output. Asking "are you sure?" afterwards rarely helps without outside criteria. Naming the
user's job *before* reading the reference, and checking against fixed questions, does. Sources
in the frontmatter; the method is in [[why-check]].
