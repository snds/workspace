---
name: content-strategy-governance
description: >
  Content strategy and governance at scale: content audits and inventories, voice and tone
  systems, style guides, glossaries and terminology control, content ownership and review cycles,
  content lifecycle (create, publish, review, retire), measuring whether content works, and
  writing the project content contract (CONTENT.md). Use for "content audit", "write a style
  guide", "voice and tone guide", "content governance", "who owns this content", "terminology
  is inconsistent", or "set up CONTENT.md". Content modeling and types stay on ia-content-strategy.
aliases:
  - content-strategy-governance
  - content-governance
  - voice-and-tone
metadata:
  synapse.triggers: "content audit, content inventory, style guide, voice and tone guide, voice and tone, content governance, content lifecycle, terminology control, content ownership, set up content.md"
  synapse.tier: "spoke"
  synapse.domain: "content"
  synapse.hub: "lead-content-designer"
  synapse.prerequisites: "lead-content-designer"
  synapse.related: "ia-content-strategy, ia-taxonomy-classification, gd-brand-identity, design-system-ops"
  synapse.spec_version: "3.0"
---

# Content — Strategy and Governance

Spoke of [[lead-content-designer]], under [[20-content-operating-model]]. Owns planning and keeping content good over time. How content
is modeled into types and fields stays on [[ia-content-strategy]].

## What content strategy decides

1. **Why** each piece of content exists: the reader need and the business goal it serves.
2. **What** content is needed, and what isn't (most sites have too much).
3. **Who** creates, approves and maintains each piece.
4. **How** it sounds (voice and tone) and what words it uses (glossary).
5. **When** it's reviewed, and when it's retired.

## Content audit

An audit answers "what do we have, and is it any good?"

1. **Inventory:** list every piece (URL or screen, title, type, owner, last updated, traffic or use).
   A spreadsheet is fine.
2. **Score** each on a few criteria, 1–3 each:
   - Needed: does a reader need it?
   - Accurate: true today?
   - Parsable: does it pass the checker and a cold read?
   - Findable: can the reader get to it?
   - On voice: matches the guide?
3. **Decide** each: keep, fix, merge, or delete. Expect 20–50% to be merge or delete.
4. **Pattern:** what problems repeat? Those become rules in the style guide and the checker.

Run `content-check.py` across the exported text to get the "parsable" column for free.

## Voice and tone system

- **Voice** = 3–4 traits that stay constant. Each written as "this, not that" with an example:
  "Direct, not curt. 'Your file is too large (max 10 MB)', not 'File rejected.'"
- **Tone** = how voice flexes by the reader's state. A table of moments (success, error, waiting,
  money, data loss, onboarding, celebration) with the tone and a sample for each.
- Test the system: give two writers the same brief. If their drafts sound alike, it works.

## Style guide

A style guide answers the questions writers actually ask. Keep it reference-shaped (#20 §2: a
table, not an essay). Typical sections:
- Capitalisation (sentence case for UI is the safe default)
- Numbers, dates, times, currency
- Punctuation in UI (no full stop on single-sentence labels or buttons; full stops in body text)
- Product and feature names: how to write them, when to capitalise
- Words to use and avoid (the glossary)
- Accessibility rules (link text, alt text, reading level)
- Inclusive language ([[content-inclusive-global]])

The project-level version is `CONTENT.md` (template in [[lead-content-designer]]).

## Glossary and terminology control

- One concept, one term, everywhere: product, help, marketing, support, code if possible.
- Each entry: the term, its plain definition, terms to avoid for the same thing, and examples.
- Terms the reader doesn't know need a plain definition the first time they appear in any
  content, or a swap for an ordinary word.
- Feed the "avoid" column into `CONTENT.md`'s banned-terms table so the checker enforces it.

## Ownership and lifecycle

- **Every piece has a named owner** (a role, not "the team").
- **Review triggers**, not just dates: a feature change, a price change, a law change, a support
  spike on the topic.
- **Retire** content with redirects; never leave outdated pages live. Wrong is worse than missing.
- Tie UI and help content to the release process: a shipped change lists the content it touches.

## Measuring whether content works

Pick measures that match the content's job:

| Content job | Signal |
|---|---|
| Help someone finish a task | Task success in testing; support tickets on that topic; "was this helpful" with a reason |
| Get found | Search queries with no result; search exits |
| Persuade | Conversion at that step, compared to a variant |
| Prevent errors | Error rate on the field or step |
| Be understood | Cold-read results; comprehension questions in testing |

Page views alone say a page was opened, not that it worked.

## Related
- hub → [[lead-content-designer]]
- peer ↔ [[ia-content-strategy]]
