---
name: content-longform
description: >
  Writing medium and long-form content a reader chooses to spend time on: articles, essays,
  reports, case studies, white papers, blog posts, newsletters and research write-ups. Owns the
  point-first structure, outlines built from the reader's questions, headings that carry the
  argument, paragraph discipline, evidence and examples, scannable long pages, and editing
  passes. Use for "write an article", "draft a blog post", "write up this report", "this essay
  is hard to follow", or "make this long doc scannable".
aliases:
  - content-longform
  - long-form-writing
metadata:
  synapse.triggers: "long-form, longform, write an article, blog post, write a blog post, case study, white paper, essay draft, newsletter, report write-up, make this scannable"
  synapse.tier: "spoke"
  synapse.domain: "content"
  synapse.hub: "lead-content-designer"
  synapse.prerequisites: "lead-content-designer"
  synapse.related: "content-workplace-comms, dsci-executive-storytelling, infod-narrative-design, lead-research"
  synapse.spec_version: "3.0"
---

# Content — Long-form

Spoke of [[lead-content-designer]], under [[20-content-operating-model]]. Owns writing people choose to read at length. Long is fine.
Every part still earns its place.

## Start with one sentence

Before outlining, write the whole piece's point in one sentence a stranger would understand. If
you can't, you aren't ready to write; you're still thinking. That sentence (or a plain version of
it) goes in the first paragraph.

## Outline from the reader's questions

1. List what the reader will ask, in their words, in the order they'll ask it.
2. Each question becomes a section. Its heading is the **answer**, not the topic.
   - Topic heading: "Performance"
   - Answer heading: "Pages load 40% faster on mobile"
3. Read only the headings, top to bottom. They should tell the story on their own. If they don't,
   the structure is wrong, and no sentence-level edit will fix it.

## Shapes that work

| Piece | Shape |
|---|---|
| Argument / essay | Claim → why it matters → evidence → strongest objection → answer → so what |
| Report / findings | Answer and recommendation → key findings → method → detail → appendix |
| Case study | Who and the problem → what they did → result in numbers → what others can take from it |
| How we did X (engineering post) | The result → the problem → what we tried → what worked → what we'd do differently |
| Explainer | The question → the short answer → how it works, step by step → common confusions |
| Newsletter | The one thing to know this issue → the rest, each skimmable in 2 lines |

## Paragraphs

- **First sentence carries the paragraph.** Someone reading only first sentences should follow
  the argument.
- One idea per paragraph. 2–5 sentences. A one-sentence paragraph is fine for emphasis, rarely.
- Concrete before abstract. Example first, then the principle it shows.

## Evidence and examples

- Every claim that could be doubted gets support: a number, a source, an example or a quote.
  Research rules (#19) apply to sourced claims.
- Specific examples beat general statements. "A 3-person team shipped in 2 weeks" beats "teams
  ship faster".
- One strong example beats three weak ones.

## Make it scannable

Long-form readers still scan first and decide whether to read.
- Summary or key points at the top for anything over ~1,500 words.
- Answer headings every few screens.
- Lists and tables for parallel items and comparisons.
- Bold sparingly: the 1–2 phrases per section a scanner must not miss.
- Pull the most important number out where it can be seen.

## Editing passes

Do separate passes; each looks for one thing.
1. **Structure:** read headings only. Does the order answer the reader's questions?
2. **Cut:** remove every paragraph the piece survives without. Then every sentence.
3. **Clarity:** run `content-check.py --profile prose`. Fix long sentences, jargon, passive voice
   where the actor matters.
4. **Read aloud:** anywhere you stumble, the reader will too.
5. **Cold read:** #20 §5.

## Endings

End on what the reader should do, think or remember, not on a summary of what they just read.
For reports, end on the decision or next step and who owns it.

## Bad / good / why

**Bad opening:**
> In today's rapidly evolving digital landscape, organisations face an increasing number of
> challenges when it comes to managing their content at scale. In this article, we will explore
> some of the key considerations…

**Good opening:**
> Most content problems at scale are ownership problems. When nobody owns a page, nobody updates
> it, and outdated pages outnumber current ones within two years. Here's how three teams fixed it.

**Why:** the bad opening says nothing a reader didn't know. The good one states the claim, gives a
reason to believe it, and says what's coming.

## Related
- hub → [[lead-content-designer]]
