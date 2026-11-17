---
title: Content Operating Model
tags: [framework, content, content-design, content-strategy, writing, ux-writing, plain-language, disclosure]
governs: [content]
created: 2026-11-16
updated: 2026-11-16
links:
  - "[[13-domain-rigor-stack]]"
  - "[[02-ui-ux-operational-framework]]"
  - "[[06-qa-operating-model]]"
  - "[[lead-content-designer]]"
  - "[[content-foundations]]"
---

# Content Operating Model

*The operating model for every piece of writing a person reads: interface text, help, documentation, articles,
reports, emails, status updates, marketing pages and assistant replies. It decides what to say,
where to say it, in what shape, and how to prove a reader understood it. The skill that runs it is
[[lead-content-designer]]. The ideas it rests on are in [[content-foundations]].*

**Words used here.**
- **Parsable:** a reader can say what it means and what to do next on the first read.
- **Maker's why:** the reason behind a design or technical decision. Useful to the team; rarely
  needed by the reader (§3).
- **Rung:** one of four places a sentence can live, from "on screen" to "team records only" (§3).
- **Skill:** a file of instructions an AI agent loads for a kind of work. A *hub* skill runs the
  process; a *spoke* skill holds depth for one context (email, help articles, and so on).
- **`CONTENT.md`:** a project's own content rules (readers, voice, glossary, banned terms). It
  sits at the project root. The template is in [[lead-content-designer]].
- **`content-check.py`:** a script in `09-tools/` that flags vague errors, jargon, long
  sentences, design rationale in UI text, and other measurable problems. Anyone can run it.
- **Cold read:** a fresh reader tries the text and says where they got stuck (§5).
- **#NN:** another framework in this folder, by number. Each is named where it is used.

---

## The core conviction

**Give the reader what they need at this moment, and nothing they don't, in words they understand
on the first read.**

Parsability comes first. A reader should never stop and think "what does that mean?" If they do,
the content failed, however accurate it is.

Three failures dominate:

1. **Over-telling.** The writer explains what they know instead of what the reader needs. In a product
   interface (UI) this looks like design rationale, implementation detail and reassurance nobody asked for.
2. **Under-telling.** A label, error or summary that assumes knowledge the reader doesn't have.
   "Invalid input." "Sync conflict." "Per the RFC."
3. **Wrong place.** The right sentence in the wrong spot. A setup tutorial inside a settings
   screen. A decision buried in paragraph six of an email.

All three come from skipping the same step: asking what *this* reader needs *right now* before
writing anything.

---

## When this framework invokes

- Writing, editing or reviewing any words a person will read, in any medium.
- Deciding what goes in the interface versus help, docs, release notes, or team records only.
- Planning content at scale: a content audit, a style guide, a voice and tone system, governance.
- Any review that finds text "too long", "confusing", "wordy" or "jargony".

Not this framework:
- How content is **modeled and classified** (content types, fields, taxonomy) →
  [[ia-content-strategy]] and [[ia-taxonomy-classification]].
- **Visual** hierarchy and typography of the words → [[02-ui-ux-operational-framework]] and
  [[lead-ui-designer]].
- **Research claims** inside the writing → the research framework (#19) owns sourcing; this framework owns how the finding
  reads.

---

## 1. The pipeline (ordered stages)

| # | Stage | What it produces | Skill that guides it |
|---|---|---|---|
| 1 | **Reader** | Who reads this, what they already know, and their state (rushed, stressed, curious, expert) | [[content-foundations]] |
| 2 | **Moment** | Where they are, what they just did, and what they're trying to get done | [[lead-content-designer]] |
| 3 | **Questions** | The questions the reader has right now, written down as questions | [[lead-content-designer]] |
| 4 | **Place** | Each candidate sentence placed in one of four homes: here, on demand, elsewhere, team only (§3). Most get moved or deleted | [[content-disclosure]] |
| 5 | **Shape** | The form (label, sentence, list, table, steps, article) and the order (answer first) | the spoke for that context (§2) |
| 6 | **Words** | Plain words, the project's glossary terms, the agreed voice | the spoke for that context (§2) + `CONTENT.md` |
| 7 | **Check** | Measured: `content-check.py`. Judged: the cold read (§5) | [[lead-content-designer]] |
| 8 | **Maintain** | An owner, a date, and what should trigger a review | [[content-strategy-governance]] |

Stages 1–4 always run, even for a one-word button label. There, each takes a few seconds of thought. Stage 4 is where
most of the value is. It is also the stage most often skipped.

---

## 2. Context map

Each context has a reader state, an attention budget and a default shape. The budget is a ceiling,
not a target. Use less when less will do.

| Context | Reader state | Budget | Default shape | Spoke |
|---|---|---|---|---|
| Labels, buttons, menu items, headings in UI | Scanning, mid-task | 1–4 words | Verb + object; noun for places | [[ux-writing]] |
| Errors, warnings, confirmations | Interrupted, often stressed | 1–2 short sentences | What happened, what to do | [[ux-writing]] |
| Empty states, onboarding hints | Arriving, unsure where to start | 1 sentence + 1 action | What goes here, how to add it | [[ux-writing]] |
| Tooltips, helper text | Paused on one control | 1 sentence | What this does or accepts | [[content-disclosure]] |
| Help centre articles | Stuck, searched for an answer | One task per article | Steps, then the why if asked | [[content-help-docs]] |
| Technical docs, READMEs | Building, evaluating, debugging | As long as the job needs | Tutorial, how-to, reference or explanation, never mixed | [[content-help-docs]] |
| Articles, essays, reports | Chose to read; time to give | Long is fine if every part earns it | Point first, then support | [[content-longform]] |
| Email, status updates, memos, pull request (PR) descriptions, release notes | Busy, triaging an inbox | First 2 lines carry it | Answer, ask, then detail | [[content-workplace-comms]] |
| Landing pages, marketing, pricing, upgrade prompts | Deciding whether to care | One idea per section | Outcome, proof, action | [[content-persuasive]] |
| Chat and AI assistant replies, voice | In a conversation, expecting a turn | Match the question's size | Answer, then offer more | [[content-conversational]] |
| Style guides, audits, voice systems, governance | Content owners and teams | Reference-shaped | Rules with examples | [[content-strategy-governance]] |
| Any context, for global or varied readers | Second-language, assistive tech, low literacy, cognitive load | Same budget, simpler words | Literal, consistent, translatable | [[content-inclusive-global]] |

---

## 3. The disclosure ladder

Every sentence a writer is tempted to include goes on exactly one rung. This is stage 4, Place.

| Rung | Home | Put it here when | Examples |
|---|---|---|---|
| **1 · Here** | On the surface, always visible | The reader needs it to act or decide right now | The label. The price. The error and its fix. |
| **2 · On demand** | One step away: tooltip, expandable, "Details", a linked panel | Some readers need it to decide; most don't | Format rules for a field. What a plan includes. |
| **3 · Elsewhere** | Help centre, docs, release notes, onboarding guide | It helps understanding but not the task at hand | How sync works. Why a limit exists. Setup guides. |
| **4 · Team only** | Design notes, architecture decision records (ADRs), changelogs, code comments | It explains a decision, not a thing the reader does | Why we chose this layout. Which library handles sign-in. |

The test for rung 1: **would the reader fail, or choose wrong, without it?** If not, it moves down.

Two kinds of "why" sound alike and are not:
- **The reader's why** is a constraint they must satisfy or a consequence they will feel. "Passwords
  need 12 characters." "Deleting this removes it for everyone." This is rung 1.
- **The maker's why** is the reason behind a design or technical decision. "We use passkeys because
  they're more secure than passwords." This is rung 3 or 4. It never sits in the interface by
  default. The standing preference: product UI shows what is true and what the person can do, not
  the reasons behind it ([user-preferences](../04-preferences/user-preferences.md)).

---

## 4. Done-gates

Content is ready for review only when every gate holds. The measured path is
`python3 09-tools/content-check.py <file> --profile <ui|prose|comms|docs|chat>`. The profile sets
the sentence-length budget, the reading-grade target, and which rules count as errors (for
example, design rationale fails only the `ui` profile). The judged
gates stay with the reviewer.

1. **Reader named:** who reads it and what they already know is stated, even in one line.
2. **Questions answered:** each question from stage 3 is answered, or deliberately sent to a lower
   rung with a link.
3. **Placed:** nothing on rung 1 fails the rung-1 test. No maker's why in product UI.
4. **Answer first:** the first line (or the label alone) carries the main point.
5. **Plain:** `content-check.py` passes for the profile. Every term outside the reader's vocabulary
   is either replaced or explained where it first appears.
6. **Consistent:** the same thing has the same name everywhere. Terms match the project's
   `CONTENT.md` glossary when one exists.
7. **Cold read passes (judged):** a reader with no context can say what it means and what to do
   next, and flags no "what does that mean?" phrases (§5).
8. **True and current:** every fact, number, step and screenshot matches what ships today.

---

## 5. The cold read

The measured checks catch long sentences, vague errors and undefined acronyms. They cannot tell
whether a reader *understands*. The cold read does.

Give the text, with only the context a real reader would have, to someone who hasn't seen the work.
That can be a person, or a fresh subagent with no conversation history. Ask three things:

1. In one sentence, what does this tell you?
2. What would you do next?
3. List every word or phrase where you thought "what does that mean?", or had to read twice.

It passes when answers 1 and 2 match the intent and list 3 is empty. Each item on list 3 is a fix:
replace the word, define it where it first appears, or cut it.

For UI, the cold reader sees the screen (or a description of what's on it), not the design notes.
For docs, the cold reader gets the stated audience level ("you know Python; you've never used
this library").

---

## 6. Absolute bans

These never count as finished content.

- **The maker's why in product UI.** Design rationale, architecture, or "we chose this because" in
  an interface. It belongs on rung 3 or 4.
- **Vague failure text.** "Something went wrong", "An error occurred", "Invalid input" with no
  cause or next step.
- **Undefined jargon.** An acronym, internal codename, ticket ID or technical term the reader
  can't be expected to know, used without a plain explanation.
- **Burying the point.** The decision, ask, risk or answer after the first screen of an email,
  report or reply.
- **Padding.** Filler preambles, restating the question, reassurance that adds nothing ("Don't
  worry!"), and "simply" or "just" in front of hard steps.
- **Mixed jobs.** A tutorial that turns into reference, or marketing claims inside an error
  message.
- **Unproven claims in persuasion.** "The best", "loved by teams" with nothing behind it.
- **Spelled-out large counts.** Write 1.5k, 427k, 5.8m for counts (not units like minutes) ([user-preferences](../04-preferences/user-preferences.md)).
- **"This isn't X, it's Y"** framing. It argues with a claim the reader never made; state Y
  directly ([user-preferences](../04-preferences/user-preferences.md)).
- **Claiming it reads well** without running the checker and the cold read.

### When to stop or scale back

- **No reader known:** ask, or write for a capable newcomer and say that assumption.
- **The facts aren't settled:** don't polish words over an open product decision. Flag the open
  decision instead.
- **Legal, medical, financial or safety text:** draft for plainness, then mark it for expert
  review. Don't let plainness change what it commits to.

---

## 7. Content improves the workspace

When a review finds a pattern twice (the same jargon, the same over-explaining, the same buried
ask), record it:
- A banned phrase or a new rule → `content-check.py`'s rules and the test cases it runs on itself.
- A context the map (§2) doesn't cover → a row here and, if it has depth, a spoke.
- A project-specific term or voice choice → that project's `CONTENT.md`.
- The same gap three times → [[self-improve]] (the skill that fixes gaps in this workspace).

---

## Relationship to other frameworks

- **#02 UI/UX** — owns the interaction and the visual hierarchy; this framework owns the words inside them.
- **#04 Research and evidence / #19 Research** — how sure a claim is and where it came from; this framework owns how it reads.
- **#05 Last-mile craft** — finishing well; content polish is part of finishing.
- **#06 QA** — quality assurance (QA) framing; the done-gates here are the content half of a QA pass.
- **#09 Components and patterns** — what each component is for; a component's text slots follow the context map.
- **#13 Domain rigor stack** — the rules every skill group follows; it lists this group as content's.

## Skills that do the work

[[content-foundations]] → [[lead-content-designer]] → [[content-disclosure]],
[[content-longform]], [[content-help-docs]], [[content-workplace-comms]], [[content-persuasive]],
[[content-conversational]], [[content-strategy-governance]], [[content-inclusive-global]].
Related skills that live under other hubs: [[ux-writing]] (UI microcopy), [[ia-content-strategy]] (content
models), [[canonical-docs-voice]] (design-system docs). Measured by `09-tools/content-check.py`.

## Sources

All from training knowledge, as of 2026-11-16; not re-checked by search in this session.

- Richards, S. (2017). *Content Design*. Content Design London.
  The "user need first" method and the GOV.UK approach this framework's stages 1–4 follow.
- GOV.UK. Content design: planning, writing and managing content. gov.uk/guidance/content-design.
- ISO 24495-1:2023. Plain language — Part 1: Governing principles and guidelines. iso.org.
  Defines plain language by whether readers can find, understand and use the content.
- Procida, D. Diátaxis documentation framework. diataxis.fr. The four documentation types.
- Nielsen, J. (1997). How users read on the web. nngroup.com. People scan; front-load meaning.
- Halvorson, K. and Rach, M. (2012). *Content Strategy for the Web*, 2nd ed. New Riders.
  Content strategy as planning for creation, delivery and governance.

## Related

- [[13-domain-rigor-stack]]
- [[02-ui-ux-operational-framework]]
- [[06-qa-operating-model]]
- [[19-research-operating-model]]
- [[lead-content-designer]]
- [[content-foundations]]
- [[plain-language]]
