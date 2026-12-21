---
name: content-workplace-comms
description: >
  Writing the messages work runs on: email, status updates, project announcements, decision
  memos, proposals, meeting follow-ups, asks and escalations, PR descriptions, release notes,
  changelogs, and incident or outage updates. Owns the answer-first message (bottom line up front),
  subject lines, asks with their context, writing for someone reading on a phone hours later, and
  tone under pressure. Use for "draft an email", "write a status update", "write release notes",
  "write the PR description", "announce this", "write an incident update", or "this message is
  too long".
aliases:
  - content-workplace-comms
  - business-writing
metadata:
  synapse.triggers: "draft an email, write an email, write a status update, write release notes, release notes, changelog entry, pr description, decision memo, incident update, outage update, announcement email, write the announcement, bottom line up front"
  synapse.tier: "spoke"
  synapse.domain: "content"
  synapse.hub: "lead-content-designer"
  synapse.prerequisites: "lead-content-designer"
  synapse.related: "pm-stakeholder-comms, content-longform, content-help-docs"
  synapse.spec_version: "3.0"
---

# Content — Workplace Comms

Spoke of [[lead-content-designer]], under [[20-content-operating-model]]. Owns messages between people at work. Cadence and audience
mapping for stakeholder programmes stays on [[pm-stakeholder-comms]].

## The first two lines do the work

Most readers see the subject and a preview, often on a phone, and decide from that. So:

1. **Subject line** says the topic *and* what's needed: "Decision needed by Fri: pricing page
   launch date". Not "Quick question" or "Update".
2. **First line** is the answer, the decision, or the ask. Bottom line up front.
3. **Then** the context needed to act on it.
4. **Then** detail, for those who want it, or a link to it.

## Asks carry their own context

Every ask stands on its own, even in a reminder. Three parts:
1. **What it is**, in plain words. No ticket number alone.
2. **Why it matters**: what changes depending on the answer.
3. **What you need**: the exact form of answer (yes/no, a choice, a file), by when, and your
   recommendation.

Put asks in their own section at the end, under a heading like **Needs from you**, so they can't
be missed in the status.

## Shapes

| Message | Shape |
|---|---|
| Status update | One-line state (on track / at risk / blocked) → what changed since last time → risks → asks |
| Decision memo | The decision needed → recommendation → options with trade-offs → what happens if we wait |
| Announcement | What's changing → when → what it means for the reader → what they need to do (if anything) → where to ask |
| Proposal | Problem → proposed change → cost and benefit → what you need approved |
| Meeting follow-up | Decisions → actions (owner, date) → open questions. Not a transcript |
| Escalation | What's blocked → impact and deadline → what you've tried → the specific help needed |
| PR description | What changes (user-visible first) → why → how to verify → risks → screenshots |
| Release notes | What readers can now do or what changed for them, grouped by impact. Fixes in plain words |
| Changelog (developers) | Version, date, Added / Changed / Fixed / Removed, breaking changes first |
| Incident update | Status now → who's affected → what we're doing → next update time. Cause later, once known |

## Release notes versus changelog

Release notes are for users. Lead with what they can now do: "You can now export to PDF." Not
"Implemented PDF export via headless renderer." Internal detail goes to the changelog or PR (rung 4
of [[content-disclosure]]).

## Incident updates

- Post fast; say what you know and don't know. "We're investigating" plus a time for the next
  update beats silence.
- Same structure every update so readers can scan for change.
- Say who's affected and what they should do (wait, retry, use a workaround).
- No speculation on cause until it's confirmed. No blame. An apology is one line, once, sincere.

## Status reports stay short

Report what changed and what it means. Move background and detail to a linked page. A long dump of
work followed by bare labels ("still waiting on: X, Y") fails the reader.

## Tone under pressure

- Calm and specific beats warm and vague.
- Bad news early, plainly, with what you're doing about it.
- Disagreement: state the shared goal, your concern, and what would change your mind.
- No sarcasm in writing to groups. It reads as contempt.

## Bad / good / why

**Bad:**
<!-- content-check: off -->
> Subject: Update
> Hi all, hope everyone had a great weekend! Wanted to give a quick update on where things are with
> the migration. As you know we've been working through the data mapping and there have been some
> challenges with legacy fields… [4 paragraphs] …so we'll probably need to push the date unless we
> can get a decision on the archive question from someone.
<!-- content-check: on -->

**Good:**
> Subject: Migration slips to 3 Dec unless we decide on archives by Wed
>
> **The migration is at risk.** We can still hit 24 Nov if we drop pre-2019 archives from scope.
>
> **Needs from you, Priya:** keep or drop pre-2019 archives? Keeping them moves the date to 3 Dec.
> I recommend dropping them; they're read-only and 0.3% of traffic. Answer by Wed.
>
> Details: [migration tracker]

**Why:** the bad version buries the decision, doesn't name who decides, and gives no deadline or
recommendation.

## Checks

`content-check.py --profile comms`: first paragraph length, filler openers, jargon. Judged: could
the reader act after reading only the subject and first two lines?

## Related
- hub → [[lead-content-designer]]
