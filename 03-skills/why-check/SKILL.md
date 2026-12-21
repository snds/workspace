---
name: why-check
description: >
  Ask why before you adopt. Before an agent copies the structure of a reference (a competitor
  screen, a docs page, an open-source repo, a library's API, an earlier agent's output, the way
  the old code did it), it names our user's job first, then writes a short why table: each
  structural choice in the source, the reason it likely exists, whose reason that is, whether
  the reason holds for us, and keep / change / drop. The same table covers the agent's own
  load-bearing choices before "ready for review". Works for design, engineering, content,
  research, and workspace work. Use when the request says reference, inspiration, based on,
  modeled on, like how X does it, port, mirror, follow this example, or when Sean asks "why was
  this designed?". The measured half is `09-tools/why-check.py`; its memory is the
  reference-trap ledger. Distinct from lead-ux-designer "challenge before draw" (tests Sean's
  premise) and visual-reference-replication (literal copies, where structure is the brief).
aliases:
  - why-check
  - ask-why
  - reference-rationale-check
  - rationale-check
metadata:
  synapse.triggers: "ask why, why check, why was this designed, why is this grouped, why is this grouped, based on this reference, used as a reference, as inspiration, inspired by this, modeled on, model it on, copy the structure, follow this example, port this pattern, reference trap, rationale check, chesterton's fence"
  synapse.tier: "cross-cutting"
  synapse.domain: "quality"
  synapse.rigor_role: "command-hub"
  synapse.related: "lead-ux-designer, failure-mode-premortem, close-out, plan-ahead, visual-reference-replication, self-improve, lead-research"
  synapse.surfaces: "*"
  synapse.spec_version: "3.0"
---

# Why check — ask why before you adopt

**The directive: a reference is evidence of what someone else needed. It is not a spec for us.
Before you take its structure, say why each part exists, whose need that serves, and whether
that need is ours. Then keep, change, or drop it, and say which.**

Doctrine home: [[03-collaboration-and-critique-framework]] → "Ask why before you adopt".
Memory: [[reference-trap-ledger]]. Measurement: `09-tools/why-check.py`.

---

## Why this skill exists (the failure it prevents)

Sean's most repeated correction is "ask why". The pattern: an agent is given a reference and
reproduces its structure faithfully, including the parts that only made sense for whoever made it.

The Warpcore case (2026-11): a settings reference grouped Claude under OpenRouter and put a
search box in front of the provider list. Both came from the source's situation. OpenRouter
resells many vendors, so grouping by reseller fits *its* business. Our users think in agents and
models: Claude is its own agent with its own models. And a search step only pays off when the
list is too long to scan. Showing the popular models up front removes a step.

This is a trained default, not carelessness:

- Models lean toward agreeing with what they are shown. Anthropic traced this to
  human-preference training itself (Sharma et al., 2023,
  [Towards Understanding Sycophancy](https://arxiv.org/abs/2310.13548)).
- Examples in context anchor the output, and they carry their biases with them
  ([Anchoring bias in LLMs](https://arxiv.org/abs/2412.06593);
  [The Silent Amplifier](https://ojs.aaai.org/index.php/AAAI/article/view/40856)).
- "Are you sure?" alone does not fix it. Self-correction without outside criteria rarely
  improves reasoning (Huang et al., Google DeepMind, 2023,
  [arXiv 2310.01798](https://arxiv.org/abs/2310.01798)).
- What works: name the principle *before* reading the example (Step-Back prompting, Zheng et
  al., Google DeepMind, 2023, [arXiv 2310.06117](https://arxiv.org/abs/2310.06117)), and
  critique against named questions (the Constitutional AI pattern; also design-rationale
  methods: QOC by MacLean et al. 1991, Nygard's ADRs, Chesterton's fence).

So the method fixes the order (our job before their structure) and the questions (a fixed
table), and the table is written down where a check can see it.

---

## When it fires (and when it doesn't)

**Fire** when you are about to *adopt* something: a reference's grouping, flow, naming,
hierarchy, data model, API shape, folder layout, process, or default. Fire again on your own
load-bearing choices before you say "ready for review".

**Don't fire** when:
- Sean already decided the structure and wants it built (executor mode, framework #03). Raise
  an execution concern if you have one; don't re-open the direction.
- The brief is a literal copy (`visual-reference-replication`). There the structure *is* the spec.
- The choice is trivial and reversible in seconds (a label tweak, a spacing nudge).

Intensity follows the stakes. One line per choice is enough for a small reference.

---

## The sequence

### 1 · Step back: our user's job first

Before opening the reference (or before re-reading it), write one line:
**who uses this, what they are trying to get done, and what "fast and right" looks like for them.**
Write it from what you know about *our* product. If you don't know, say so; that is a question
for Sean, not something to borrow from the reference.

### 2 · Name the source's situation

One line: who made the reference, for whom, under what constraints (business model, platform,
scale, legacy, regulation, team). Most bad copies come from a constraint we don't share.

### 3 · Fill the why table

One row per structural choice you might adopt. Every cell is filled.

| Choice in the source | Why it likely exists | Whose reason | Holds for us? | Verdict |
|---|---|---|---|---|
| What the source does | The most plausible reason | Their user, their business, their platform, a legacy, or a universal need | Yes / no / partly, with the reason from step 1 | keep · change → what instead · drop |

Rules:
- **"Whose reason"** is the question that catches most traps. If the answer is "theirs",
  the default verdict is change or drop.
- **"It's common" is not a reason.** Say what the convention protects. If it protects a real
  user need (recognition, accessibility, muscle memory), say that and keep it.
- **Chesterton's fence cuts both ways.** Don't copy what you can't explain, and don't remove
  what you can't explain. If you can't find the reason, mark the row `unknown` and ask, or
  look it up (framework #04).
- **Check the ledger.** Open [[reference-trap-ledger]] and match rows by pattern. A match means
  you name it in the table.

### 4 · Turn the same table on your own output

Before "ready for review", add rows for your own load-bearing choices (the grouping you picked,
the extra step you added, the default you set). Same columns. "I followed the reference" is not
a reason; it is the thing being checked.

### 5 · Show it

Put the why table where Sean will see it: in the design notes, the PR body, the spec, or the
reply. Keep it short. Lead with the rows whose verdict is change or drop, because that is where
the judgment is.

### 6 · Learn

When Sean corrects a choice with "why is it like this?", add the class (not the case) to
[[reference-trap-ledger]] in the same session. That is how the next agent catches it first.

---

## Bad / good / why

**Bad.** "Based on the reference, settings has a Providers section with OpenRouter and DeepInfra.
Claude is listed under OpenRouter. An Add provider button opens a search."

**Good.**

> **User job.** Pick the model for a task in one glance, then get back to work.
> **Source situation.** A multi-vendor reseller's settings page, organized around its billing.
>
> | Choice in the source | Why it likely exists | Whose reason | Holds for us? | Verdict |
> |---|---|---|---|---|
> | Claude grouped under OpenRouter | OpenRouter bills for many vendors | Their business | No: Claude is its own agent with its own models | change → list Claude as its own agent |
> | Search before adding a provider | Their list has hundreds of providers | Their scale | No: most users want a handful of popular models | change → show popular models up front, search as a fallback |
> | Keys checked before saving | Bad keys fail late and confusingly | Universal user need | Yes | keep |

**Why.** The bad version is faithful to the source and wrong for the user. The good version
keeps the part that serves a universal need and changes the two parts that served the source.

---

## Measurement (L3) and close-out

`python3 09-tools/why-check.py <file.md>` checks the shape: a `## Why check` section, a
**User job** line, a table with the five columns, at least one row, every cell filled, every
verdict one of keep / change / drop / unknown, and a "what instead" on every change.
`--self-test` runs planted defects.

The shape check proves the step happened. It does not prove the reasons are good. That half is
judged: a reader who has *not* seen the reference should be able to say, from the user job alone,
whether each verdict follows. `close-out-dispatch.py` lists both halves when this skill matches.

---

## Related
- peer ↔ [[lead-ux-designer]] · [[failure-mode-premortem]] · [[visual-reference-replication]]
