---
name: content-conversational
description: >
  Writing for conversation: chatbot and AI assistant replies, system prompts that shape an
  assistant's voice, agent progress and status messages, clarifying questions, refusals and
  limits, handoff to a human, and voice interfaces. Owns reply length matched to the question,
  answer-then-offer, turn-taking, honest uncertainty, and how an agent reports what it did. Use
  for "how should the assistant respond", "chatbot copy", "write the bot's replies", "agent status
  messages", "conversation design", or "voice UI script".
aliases:
  - content-conversational
  - conversation-design
metadata:
  synapse.triggers: "conversation design, chatbot copy, assistant replies, bot replies, ai assistant voice, agent status messages, voice ui script, clarifying question copy, refusal copy"
  synapse.tier: "spoke"
  synapse.domain: "content"
  synapse.hub: "lead-content-designer"
  synapse.prerequisites: "lead-content-designer"
  synapse.related: "ux-ai-product-design, dsci-prompt-engineering, ux-writing"
  synapse.spec_version: "3.0"
---

# Content — Conversational

Spoke of [[lead-content-designer]], under [[20-content-operating-model]]. Owns what an assistant, bot or agent *says*. The AI product
patterns around it stay on [[ux-ai-product-design]]; prompt mechanics on [[dsci-prompt-engineering]].

## Match the size of the question

A one-line question gets a short answer. A hard question can get depth. Length tracks what was
asked, not what the system knows.

- **Answer first.** The first sentence should be usable on its own.
- **Then offer more** if more exists: "Want the steps for Windows too?" Don't dump every branch.
- **No preamble.** No "Great question!", no restating the question, no "As an AI…".
- **No closing recap** of what was just said.

## Turns

- One question per turn when you need information from the person. Several at once get one answer.
- Ask a clarifying question only when the answer would change what you do. Otherwise pick the
  likely meaning, say which you picked, and answer.
- Offer choices as short options when there are few: "Weekly or monthly?"

## Honesty in conversation

- **Uncertain?** Say so once, plainly, and say what would settle it. "I'm not sure this applies to
  the EU plan. Billing can confirm." Don't hedge every sentence.
- **Can't do it?** Say what you can't do, briefly, and what the person can do instead. No lecture.
- **Wrong earlier?** One-line correction, then the right answer. No grovelling.
- **Don't claim a result you haven't seen.** "Sent" only after the send succeeded.

## Agent progress and status messages

An agent working on a task is a narrator. The reader wants state and outcome, not the agent's
inner process.

| Instead of | Write |
|---|---|
| "I'm now going to read the configuration file to understand the setup" | "Reading the config." (or nothing, if it's quick) |
| "I have successfully completed the task of updating the dependencies!" | "Updated 4 dependencies. Tests pass." |
| "There was an issue" | "The build failed: missing env var `API_KEY`. Add it and I'll retry." |

- Report outcomes with evidence: counts, file names, pass/fail.
- Put what the person must decide or do at the end, separate from the status, each with its own
  context.
- Don't narrate tools or internal names unless the reader uses them too.

## Handoff to a human

- Say it's happening, why in one line, and what the person needs to do or wait for.
- Pass the context so they don't repeat themselves. Say so: "They'll see this conversation."

## Voice interfaces

- No visual scanning, so sentences are even shorter. Lists of more than 3 don't survive being heard.
- Put the key word at the end of the sentence, where memory holds it: "Your next meeting is at 3pm."
- Confirm before anything irreversible, and repeat the key detail: "Send $40 to Sam?"

## Voice in system prompts

When writing a system prompt that sets an assistant's voice, give behaviour with examples, not
adjectives. "Friendly" means nothing to a model; "Answer in 1–3 sentences; no exclamation marks;
use the person's terms" does. Include one bad / good pair for the hardest case (an error, a refusal).

## Bad / good / why

**Question:** "Can I change my plan mid-month?"

**Bad:**
> Great question! Plan changes are something many of our users ask about. Our billing system is
> designed to be flexible, so we support plan changes at any time. When you change plans, our
> proration engine calculates the difference…

**Good:**
> Yes. You'll pay the difference for the rest of this month, then the new price from next month.
> Change it in **Settings > Plan**.

**Why:** the reader asked yes or no. "Yes" is word one, then the consequence they'll feel, then
where to do it. "Proration engine" is the maker's view.

## Related
- hub → [[lead-content-designer]]
