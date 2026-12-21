---
name: content-disclosure
description: >
  Decides where each piece of content lives: on the surface, one step away (tooltip, expandable,
  details panel), elsewhere (help centre, docs, release notes, onboarding), or team only, never shown
  to the reader (design notes, ADRs, changelogs). Owns the disclosure ladder from framework #20, the
  reader's-why versus maker's-why test, and the fix for interfaces that over-explain design or
  engineering decisions. Use when copy explains how a feature works or why it was built that way,
  when a screen feels wordy, when deciding tooltip versus inline text versus help link, or when
  release notes and UI say the same thing.
aliases:
  - content-disclosure
  - progressive-disclosure-content
metadata:
  synapse.triggers: "over-explaining the ui, explains too much, tooltip or inline, what goes in the ui, helper text, progressive disclosure copy, maker's why, design rationale in ui, help center or ui"
  synapse.tier: "spoke"
  synapse.domain: "content"
  synapse.hub: "lead-content-designer"
  synapse.prerequisites: "lead-content-designer"
  synapse.related: "ux-writing, content-help-docs, ux-interaction-design"
  synapse.spec_version: "3.0"
---

# Content — Disclosure

Spoke of [[lead-content-designer]], under [[20-content-operating-model]]. Owns **where** content lives. Not the words themselves (the
context spokes) or the interaction pattern that reveals them ([[ux-interaction-design]]).

## The ladder

| Rung | Home | Test |
|---|---|---|
| **1 · Here** | Always visible on the surface | The reader would fail or choose wrong without it |
| **2 · On demand** | Tooltip, helper text, "Details", expandable row, info icon, side panel | Some readers need it to decide; most don't |
| **3 · Elsewhere** | Help article, docs, onboarding tour, release notes, email | It builds understanding, not the current task |
| **4 · Team only** | Design notes, decision record (ADR), pull request (PR) description, changelog, code comment | It explains a decision the reader doesn't act on |

Work top-down. Draft everything, then **demote** each sentence until it hits the rung its test
allows. Promoting is rare and needs evidence (support tickets, failed usability tasks).

## Reader's why versus maker's why

Both start with "because". Only one belongs in the UI.

| Reader's why (rung 1–2) | Maker's why (rung 3–4) |
|---|---|
| A rule they must satisfy: "Use 12+ characters." | Why the rule exists: "NIST recommends length over complexity." |
| A consequence they'll feel: "Everyone in the project loses access." | How it happens: "Permissions are inherited from the parent project." |
| A cost or limit: "Free plan: 3 projects." | Why the limit: "Storage costs scale with projects." |
| What changed for them: "Your files now open faster." | How: "We moved to a new rendering engine." |

**Test:** delete the sentence. Can the reader still act correctly and avoid surprise? If yes, it's
the maker's why. Move it down.

## Where over-explaining comes from

Knowing the source helps you spot it.

1. **The writer just built it.** The decision is fresh and feels important. It is important, to the
   team. Put it in the design record.
2. **Anticipated objections.** Text that defends a choice ("We know this is an extra step, but…").
   If the step needs a defence, fix the step or link to help.
3. **Reassurance.** "Don't worry, your data is safe." Unasked reassurance raises the worry. Show the
   state instead: "Saved".
4. **Teaching inside the task.** A paragraph on how a concept works, shown every visit. Teach once
   (onboarding, empty state, help), not every time.
5. **Covering for a confusing design.** Text patching a control nobody understands. Flag the design
   problem; words can't fix every interaction.
6. **AI-generated UI.** Generators narrate ("This dashboard shows your key metrics so you can make
   data-driven decisions"). Delete the narration; let the headings and data speak.

## Choosing the rung-2 container

| Container | Use for | Avoid for |
|---|---|---|
| Helper text (persistent, under a field) | Format rules needed while typing | Anything the reader needs after typing; long text |
| Tooltip | A short definition of an icon-only control or a term | Essential info; anything on touch-only devices without a fallback; links |
| Info icon → popover | 1–3 sentences plus a link | Content needed to complete the task |
| "Details" / expandable | Breakdowns: what's included, fee lines, full error log | Errors and warnings |
| Side panel | Rich context beside a working view | Simple definitions |

Placeholder text is never a container. It vanishes on typing and fails contrast.

## Rung 3: make the escape route

When content moves to help or docs, leave one short link at the point of need, named by the
question it answers: "How passkeys work", not "Learn more". If the help content doesn't exist yet,
log it as a gap for [[content-help-docs]]. Don't keep it in the UI "for now".

## Repeat visits

Content that helps on the first visit can be noise on the tenth. Prefer:
- Onboarding hints that dismiss and stay dismissed.
- Empty-state teaching that disappears once there's content.
- Changes announced once (a "What's new" note), not in permanent UI text.

## Bad / good / why

**Export dialog, bad:**
> Export your data as CSV. Exports are processed asynchronously by our job queue to avoid
> slowing down the app, so large exports may take a few minutes. You'll receive an email when
> the export is ready. Note: CSV was chosen for maximum compatibility with spreadsheet tools.

**Good:**
> **Export as CSV**
> We'll email you a link when it's ready. Large exports can take a few minutes.
> [Export]

**Why:** the reader needs to know the format, that it isn't instant, and where it will arrive.
"Job queue" and "why CSV" are maker's why. Rung 4.

## Checks

`content-check.py --profile ui` flags common maker's-why phrases ("because we", "under the hood",
"behind the scenes", "we chose", "this ensures", "in order to"). It's a heuristic. The judgment is
the delete test above.

## Related
- hub → [[lead-content-designer]]
- peer ↔ [[ux-writing]]
