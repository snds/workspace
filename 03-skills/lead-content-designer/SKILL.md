---
name: lead-content-designer
description: >
  Leads content design and content strategy for anything a person reads: product UI text, help
  and documentation, articles and reports, workplace email and status updates, marketing pages,
  and chat or AI assistant replies. Runs framework #20: name the reader and the moment, list
  their questions, place every sentence on the disclosure ladder (here, on demand, elsewhere,
  team only), shape it answer-first, write in plain words, then prove it with content-check.py and
  a cold read. Hub for the content network. Use for "what should this say", "rewrite this
  copy", "this is too wordy", "we're over-explaining", "content audit",
  "voice and tone", or a project content guide (CONTENT.md). UI microcopy depth stays on
  ux-writing; content models and taxonomy on ia-content-strategy.
aliases:
  - lead-content-designer
  - content
  - content-design
metadata:
  synapse.triggers: "content design, content designer, what should this say, rewrite this copy, copy edit, too wordy, over-explaining, overexplaining, content review, content harness, copywriting"
  synapse.tier: "hub"
  synapse.domain: "content"
  synapse.area: "content"
  synapse.prerequisites: "content-foundations"
  synapse.related: "ux-writing, ia-content-strategy, canonical-docs-voice, lead-ux-designer, a11y-cognitive, fe-i18n, pm-stakeholder-comms, dsci-executive-storytelling, infod-narrative-design"
  synapse.rigor_role: "command-hub"
  synapse.defers_to: "framework-20, framework-06"
  synapse.governed_by: "qa, a11y-cognitive"
  synapse.spec_version: "3.0"
---

# Lead Content Designer

**Hub** for every kind of writing a person reads. Owns the execution protocol, the context map,
the placing step and the done-gates ([[20-content-operating-model]]). Spokes own the depth for
each context. Load [[content-foundations]] first.

## Execution protocol (the verbs)

Run in order. Steps 1–4 always run; for one label they can be a few words of thought.

1. **Reader** — who reads it, what they know, what state they're in. One line.
2. **Moment** — where they are, what they just did, what they're trying to get done.
3. **Questions** — write the reader's questions down, literally, as questions. ("Did it save?"
   "What do I do now?" "Will this cost me?")
4. **Place** — draft everything you *could* say, then put each sentence on one rung: here, on demand,
   elsewhere, team only. Only rung-1 content goes on the surface. → [[content-disclosure]]
5. **Shape** — pick the form and order from the context map (#20 §2). Answer first.
6. **Write** — plain words; the glossary's terms; the agreed voice. Load the context spoke.
7. **Check** — `python3 09-tools/content-check.py <file> --profile <profile>`, then the cold read
   (#20 §5). Fix every error and every "what does that mean?" item.
8. **Maintain** — owner, date, review trigger. → [[content-strategy-governance]]

### Modes

| Ask | Mode | Do |
|---|---|---|
| "Write the copy for…" | **write** | Steps 1–8 |
| "Rewrite / tighten / is this clear?" | **edit** | Steps 1–3 from the existing text, then place, check, and show before → after with one line on why per change |
| "Review the content in this screen / doc / site" | **audit** | Run the checker on every file; cold-read the key flows; report by done-gate, worst first |
| "We need a voice / style guide / content plan" | **strategy** | → [[content-strategy-governance]] |

## Spokes

| Spoke | Load when |
|---|---|
| [[content-disclosure]] | Every ask, at step 4. What goes on the surface, in a tooltip, in help, or in team records only. The over-explaining fix |
| [[ux-writing]] *(on [[lead-ux-designer]])* | UI microcopy: labels, buttons, errors, empty states, notifications, validation |
| [[content-help-docs]] | Help centre articles, technical docs, READMEs, tutorials, API reference |
| [[content-longform]] | Articles, essays, reports, case studies, blog posts, newsletters |
| [[content-workplace-comms]] | Email, status updates, memos, announcements, PR descriptions, release notes, incident updates |
| [[content-persuasive]] | Landing pages, marketing, pricing, upgrade prompts, calls to action |
| [[content-conversational]] | Chatbot and AI assistant replies, agent progress messages, voice interfaces |
| [[content-strategy-governance]] | Content audits, style guides, voice and tone systems, glossaries, ownership, lifecycle |
| [[content-inclusive-global]] | Inclusive language, global and second-language readers, translation-ready text, cognitive load |

Load one context spoke, two when the content spans contexts (a help link inside an error). Always
add [[content-disclosure]] at step 4. Elsewhere: content models and fields → [[ia-content-strategy]];
design-system docs pages → [[canonical-docs-voice]]; executive data stories →
[[dsci-executive-storytelling]]; stakeholder update cadence → [[pm-stakeholder-comms]].

## Absolute bans

The full list is #20 §6. The ones that bite most often:

- The maker's why in product UI (how it's built, why it was designed this way).
- Vague failure text with no cause or next step.
- Jargon, acronyms, codenames or ticket IDs the reader can't know, left unexplained.
- The point, ask or decision buried below the first screen.
- Saying it's clear without running the checker and a cold read.

### Bad / good / why

**Settings toggle, bad:**
> **Passkey sign-in.** We've moved to passkeys because they're phishing-resistant and use your
> device's secure enclave, so your credentials never leave your device. This replaces the old
> password flow, which we deprecated after the security review.

**Good:**
> **Sign in with a passkey** · On
> Use your fingerprint, face or device PIN. [How passkeys work]

**Why:** the reader's questions are "what is this?" and "what do I do?". The good version answers
both in 9 words. The security rationale and the history are the maker's why. They move to a help
article (rung 3) and the design record (rung 4).

## The project content contract: `CONTENT.md`

Project-scoped content work gets a `CONTENT.md` at the project root (or beside its `DESIGN.md`).
`content-check.py --contract CONTENT.md` reads its banned-terms table.

```markdown
# CONTENT.md — <product or project>

## Readers
<who, what they know, typical state; 2–4 lines per reader group>

## Voice
<3 adjectives, each with "this, not that": e.g. "Direct, not curt">

## Tone by moment
| Moment | Tone |
|---|---|
| Success | Brief, warm |
| Error | Calm, specific, no blame, no jokes |
| Money, data loss, security | Plain and exact |

## Glossary
| Use | For | Never |
|---|---|---|
| project | a container for files and people | workspace, space |

## Banned terms
| Term | Use instead |
|---|---|
| utilize | use |

## Disclosure rules
<what never appears in UI for this product; where rung-3 content lives (help URL, docs site)>

## Formats
<dates, times, numbers, currency, capitalization (sentence case), punctuation in UI>
```

## Lenses (multi-voice review)

Run the lenses that the content touches. The reader lens always runs.

| Lens | Asks | Owner |
|---|---|---|
| **Reader** | Can a cold reader say what it means and what to do? | this hub + the cold read |
| **Accuracy** | Is every fact, step and number true today? | the feature owner |
| **Voice** | Does it match `CONTENT.md`? | [[content-strategy-governance]] |
| **Cognitive access** | Is it easy for people with ADHD, dyslexia, autism, low literacy, or fatigue? | [[a11y-cognitive]] |
| **Global** | Will it translate, and does it read well in a second language? | [[content-inclusive-global]], [[fe-i18n]] |
| **Risk** | Legal, medical, financial or safety commitments unchanged by the plain rewrite? | an expert reviewer |
| **Visual fit** | Does it fit the space, truncate well, and keep hierarchy? | [[lead-ui-designer]] |

## Defers to

Workspace doctrine (#20, this hub's bans, the user's plain-language preference) wins. Plugin
skills add technique depth beneath it: `design:ux-copy` for alternative microcopy drafts,
`sensei-1337` (Feynman-style explanations) for teaching docs, `impeccable` for UI polish passes.
None of them may put the maker's why back into UI or skip the cold read.

## Close-out

After producing, run `python3 09-tools/close-out-dispatch.py --from-prompt "<ask>" --run`. The
checker's self-test is measured; the cold read is a named skip that the reviewer runs.

## Related
- foundation → [[content-foundations]]
- spoke → [[content-conversational]] · [[content-disclosure]] · [[content-help-docs]] · [[content-inclusive-global]] · [[content-longform]] · [[content-persuasive]] · [[content-strategy-governance]] · [[content-workplace-comms]]
- governed-by → [[a11y-cognitive]] · [[qa]]
- peer ↔ [[ux-writing]]
- peer ↔ [[ia-content-strategy]]
