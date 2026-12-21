---
name: content-inclusive-global
description: >
  Writing that works for every reader: inclusive and respectful language, people-first or
  identity-first choices, gender-neutral wording, writing for second-language readers and
  translation (global English), avoiding idioms and culture-bound references, reading level and
  cognitive load for neurodivergent readers and people with low literacy or fatigue, and alt text
  and link text. Use for "inclusive language", "will this translate", "global English", "reading
  level", "write alt text", or "is this accessible to read". Code-level i18n stays on fe-i18n.
aliases:
  - content-inclusive-global
  - inclusive-language
  - global-english
metadata:
  synapse.triggers: "inclusive language, global english, will this translate, translation-ready copy, reading level, write alt text, link text, gender-neutral wording, cognitive load in copy"
  synapse.tier: "spoke"
  synapse.domain: "content"
  synapse.hub: "lead-content-designer"
  synapse.prerequisites: "lead-content-designer"
  synapse.related: "a11y-cognitive, a11y-neurodiversity, fe-i18n, a11y-visual"
  synapse.spec_version: "3.0"
---

# Content — Inclusive and Global

Spoke of [[lead-content-designer]], under [[20-content-operating-model]]. Owns making words work for the widest set of readers. The
accessibility rules behind it stay on [[a11y-cognitive]] and [[a11y-neurodiversity]]; string
handling in code on [[fe-i18n]].

## Plain is inclusive

The same habits help a native expert who's tired, a second-language reader, a screen-reader user,
and someone with ADHD or dyslexia:
- Common words. Short sentences. One idea each.
- Literal language. No idioms, puns, sarcasm or metaphor that has to be decoded.
- Consistent terms. A synonym looks like a different thing.
- Clear structure: headings, lists, one step per line.

WCAG 2.2 success criterion 3.1.5 (Reading Level, AAA) suggests content readable at a lower
secondary education level, or a simpler version alongside it. For general audiences aim around
US grade 8 or lower; `content-check.py` reports the grade.

## Global English (writing for translation)

| Avoid | Why | Instead |
|---|---|---|
| Idioms: "hit the ground running", "ballpark" | Translate literally into nonsense | Say it literally: "start quickly", "estimate" |
| Phrasal verbs with many meanings: "set up", "run into" | Hard for learners and machine translation | "configure", "find" (when clearer) |
| Dropped words: "File saved" vs "The file was saved" | Ambiguous in translation | Keep articles in sentences; fragments only in labels |
| Strings built from pieces: "You have " + n + " items" | Word order and plurals differ by language | Whole sentences with placeholders; plural rules in code |
| Culture-bound examples: sports, holidays, US-only formats | Excludes and confuses | Neutral examples; locale formats for dates, money |
| Text in images | Can't be translated or read aloud | Real text |

Leave room: translated text can be 30–40% longer than English, more for short labels.

## Inclusive language

- **Describe people as they describe themselves.** When unsure, people-first ("person with a
  disability") is the common default in many contexts, but some communities prefer identity-first
  ("autistic person", "Deaf"). Follow the community's preference where known.
- **Gender-neutral** by default: "they", "you", roles not gendered titles ("chair", "staff").
- **No ableist metaphor:** "blind to", "crippled", "crazy", "lame", "sanity check" → say what you
  mean ("unaware of", "slowed", "unexpected", "quick check").
- **No unnecessary identity details.** Mention age, gender, ethnicity or disability only when
  relevant.
- **Technical terms with harmful history:** prefer "allowlist/blocklist", "primary/replica",
  "main" branch.
- **Examples and names** that reflect a range of people and places.

## Alt text and link text

- **Alt text** says what the image is *for* in this context, not every pixel. A chart's alt text
  states its finding: "Sign-ups doubled after the March launch." Decorative images get empty alt.
- **Link text** makes sense out of context, because screen-reader users list links: "Download the
  2026 pricing PDF", never "click here" or a bare "Learn more".

## Cognitive load

- One task per screen or section where possible.
- Say how long or how many steps: "3 steps, about 2 minutes."
- Don't rely on memory across screens; repeat the key detail.
- Avoid time pressure in text; if there's a time limit, say it and how to get more time.
- Error messages that say exactly what to fix and keep the person's input.

## Related
- hub → [[lead-content-designer]]
