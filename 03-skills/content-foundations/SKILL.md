---
name: content-foundations
description: >
  Context-free first principles of writing anything a person reads: the reader comes first,
  parsability beats completeness, one idea per sentence, answer first, the same name for the same
  thing, plain words over precise jargon, structure is content, and every sentence must earn its
  place. Load before the content hub or any content spoke. The ideas framework #20's pipeline,
  the disclosure ladder and every context spoke assume.
aliases:
  - content-foundations
metadata:
  synapse.triggers: "content principles, writing principles, plain language principles, parsability, readability principles"
  synapse.tier: "foundation"
  synapse.domain: "content"
  synapse.surfaces: "*"
  synapse.related: "design-foundations, research-foundations, product-foundations"
  synapse.spec_version: "3.0"
---

# Content Foundations

The ideas every kind of writing rests on, in every medium. Each spoke applies them; none restates
them. The operating model is [[20-content-operating-model]]. The hub is [[lead-content-designer]].

## The ideas

**1. The reader decides what the content is.** Not the writer, the feature, or the org chart. Before
writing, name who reads it, what they already know, and what state they're in. A stressed person
fixing a failed payment reads differently from a curious person on a blog. Same facts, different
content.

**2. Parsability is the first quality.** Parsable means the reader can, on the first pass:
(a) say what it means, (b) say what to do next, and (c) find the part they need. Accuracy that
can't be parsed doesn't reach anyone. If a reader asks "what does that mean?", the content failed,
not the reader.

**3. Need, not knowledge.** Writers know far more than readers need. The job is choosing, not
telling. For each sentence ask: does this reader need this, here, now? If not, move it to where it
is needed (the disclosure ladder in #20 §3) or cut it.

**4. Answer first.** Put the point, the decision, or the action at the start: the first word of a
label, the first line of an email, the first sentence of a section. Support comes after. People
scan; most stop early. What they read before stopping must be the part that matters.

**5. One idea per sentence.** Short sentences. A full stop beats a semicolon, a dash or a nested
aside. Two ideas need two sentences. Lists for anything with more than two parts.

**6. Say what it does before what it's called.** "Only lets the app see one account" before
`--strict-mcp-config`. A name with no meaning attached is noise. Expand every acronym and term
the first time, or swap it for an ordinary word ([[plain-language]]).

**7. Same thing, same name.** Pick one word for each thing and use it everywhere: UI, help, emails,
docs. "Workspace", "project" and "space" for one concept means three concepts to the reader. A
glossary (a project's `CONTENT.md`) makes this enforceable.

**8. Structure is content.** Headings, lists, tables and order carry meaning before any sentence is
read. A heading should say what the section tells you ("Refunds take 5 days"), not just name a
topic ("Refunds"). A table beats paragraphs for comparisons.

**9. Specific beats general.** "Saved 2 minutes ago" beats "Saved recently". "Enter a date after
today" beats "Invalid date". Numbers as digits (1.5k, not "fifteen hundred").

**10. Tone follows the moment, voice stays.** Voice is who the product or writer is; it doesn't
change. Tone shifts with the reader's state: lighter on success, plain and calm on errors, never
jokey when money, data or safety is at risk.

**11. Every sentence earns its place.** Cut filler ("in order to", "please note that"), reassurance
nobody asked for, restated questions, and hedges. Short isn't the goal. *Needed* is. Long content
is fine when each part does a job the reader wants done.

**12. Content is never finished.** Facts change, features ship, screenshots drift. Every piece has
an owner and something that should prompt a review. Wrong content is worse than missing content.

## Quick contrast

| Instead of | Write | Why |
|---|---|---|
| "An error occurred while processing your request." | "Your card was declined. Try another card." | What happened and what to do (ideas 4, 9) |
| "Leverage the sync engine to reconcile divergent states." | "Choose which version to keep." | Ordinary words, the action (6) |
| "We use end-to-end encryption, which means that…" (in a settings toggle) | "Encrypted" + a link to how it works | The maker's why goes elsewhere (3) |
| "Project / Space / Workspace" across screens | "Project" everywhere | One name (7) |

## Related
- applies-in ← [[lead-content-designer]]
