---
tags: [composition, visual-balance, visual-weight, negative-space, rhythm, references, visual-qa, design-systems]
created: 2026-11-09
updated: 2026-11-09
status: provisional
confidence: medium
sources: [Sean Sands, review of seven emulation attempts, 2026-11-09; Arnheim, Art and Visual Perception (visual weight, balance); Gestalt grouping principles; Lidwell, Holden and Butler, Universal Principles of Design; type-design practice on optical sizes; written from standard texts, no web search run]
related_skills: [found-composition, found-perception, found-hierarchy, visual-prove-engine, figma-component-generation, design-engineer]
related_projects: [20-lcars-generative-interface, 29-unicron]
---

# Visual balance, decorative detail, and how to use a reference

## For future agent

These are principles for any composed surface: a dashboard, a page, a diagram, a slide. They
were learned on one styled project, but nothing here depends on that style. Read this before
composing a full screen from parts, before reusing a component at a size it was not drawn for,
and whenever a revision keeps failing the same way. The checks named below point; they do not
decide.

## 1. Balance is the distribution of visual weight

**Visual weight** is how strongly a part pulls the eye. It rises with size, contrast against
the ground, colour strength, density of detail, and isolation. It also rises with distance from
the centre, the way a small weight far out on a see-saw balances a large one near the pivot.

There are four ways to balance, and a screen should be built on one of them on purpose:

| Kind | What it is | Typical use |
|---|---|---|
| Symmetric | Like weight mirrored across an axis | Formal, stable, reference displays |
| Asymmetric | Unlike parts that counter each other: a heavy part against space, or against a smaller dense part | Most product layouts |
| Radial | Weight arranged round a centre | Dials, hubs, a central subject with parts around it |
| All-over (mosaic) | Even texture with no focal point | Tables, grids, dense status walls |

**The structure carries weight too.** A frame, a sidebar or a header is part of the
composition. If the structure is lopsided, no arrangement of the content inside it will cure
the lean. Check the structure first.

**Balance serves meaning.** A display that marks a fault on one side is unbalanced on purpose.
Imbalance is a fault only when nothing explains it.

## 2. Negative space is either active or trapped

Empty space that separates groups, gives a subject room, or sets pace is **active**. Empty
space closed in by content on three or four sides, with no job, is **trapped**: it reads as a
hole where something was forgotten.

When a hole appears, the order of repair is:

1. Re-place what is already on the surface so the space is shared out.
2. Measure what is still empty.
3. Only then add something, and only something that belongs to the subject.

Filling a hole with new content before step 1 hides a layout fault under decoration.

## 3. Detail goes where structure changes

Decorative detail is weight. Spread evenly along a long element, it breaks that element into
pieces and the eye stops reading it as one thing. Gestalt **continuity** is what makes a band,
a rule or a column read as whole, and each break spends some of it.

Spend detail at **joints and ends**: where two elements meet, where one turns, where one stops.
A long element between its joints stays plain, or breaks once or twice. This is the same rule
as articulating the joint in architecture and joinery.

## 4. Paired elements keep a shared rhythm

Elements that read as a pair or a set (two columns, two side panels, a row of cards) are
grouped by **similarity**. If both carry breaks, the breaks fall at the same positions. If only
one carries breaks, that is a choice and should be visible as one. Breaks that nearly line up
are the worst case: they read as a mistake, like any near-miss alignment.

**Rhythm** has kinds: regular (equal intervals), alternating (a repeating pattern of two), and
progressive (intervals that grow or shrink in order). Pick one for a set. Two unrelated rhythms
side by side read as noise.

## 5. A shape is redrawn for its size, not scaled

Scaling a shape scales everything in it: stroke weight, corner radius, the thickness of its
arms, and any small marks it carries. The result is a different shape, not a smaller one. Type
design calls the fix **optical sizing**: a small size is drawn again, with its own weights.

For a component that must appear at several sizes or thicknesses:

- Set each dimension on its own: width, thickness, outer radius, inner radius.
- Take each from a token, so the family stays related.
- Keep marks and small detail at **one size** wherever they appear.
- Mirror by drawing the mirrored form, not by flipping one that carries marks or text.

"Use real components" does not mean "use the one instance that exists". It means the system
needs the variants. If a part does not fit, the gap is in the kit; scaling an instance to fit
hides the gap and produces an off-system shape.

## 6. A reference is a set of features, not a template

- **Take features singly.** A frame shape, a title position, a way of grouping labels can each
  come from a different reference. The result may differ from every source and still be true
  to the family.
- **A source is material, not a layout.** Vectors or assets taken from a source bring that
  source's composition with them: where it put things, and what it relied on elsewhere on its
  page to fill space. Keep what is true of the subject. Re-decide everything else.
- **Know why each part of a source is there before removing it.** A shape that looks stray may
  be load-bearing for balance.
- **When the same fault survives two rounds, widen the references.** The cause may be the
  reference, not the execution. Search for other treatments of the same subject, at the highest
  resolution to be found, before adjusting again.
- **Never tune toward a metric.** A measure describes good work; it is not a target. Adding
  marks to raise a score is how a meaningless accent got onto an earlier attempt.

## 7. What is measured, and what is not

Checks in [[visual-prove-engine]] (`vqa`), none of which names a design system:

| Principle | Check | State |
|---|---|---|
| Lean of visual weight (§1) | `vqa balance`: centre of weight against centre of content | Built |
| Rows that stop short of their block (§1) | `vqa balance`: band width used | Built; block cutting is best effort, use `--region` |
| Trapped space (§2) | `vqa balance`: empty areas closed on three sides or more | Built |
| Accent with nothing attached to it (§6) | `vqa accents` | Built |
| A source path closed to make it fillable (§6) | `vqa pathcheck --mode closing` | Built |
| Breaks in paired elements that do not line up (§4) | `vqa rhythm`: stacks side by side whose breaks differ | Built; sees only breaks that are not hidden behind something |
| One mark drawn at two sizes (§5) | `vqa rhythm`: one colour and shape on a plain field at two near sizes | Built; marks only, not strokes or radii |
| A scaled part's stroke or radius (§5) | not built | Open |
| Detail spread along a band, not at its joints (§3) | not built | Open; may not be measurable |
| Which kind of balance was intended (§1) | none | A judgement |
| Whether an imbalance carries meaning (§1) | none | A judgement |

A passing check means "nothing of this kind was found", not "this is balanced". The balance
check weighs ink. It passed a frame whose two halves had different rhythms, because rhythm is
not weight; `vqa rhythm` was built for that and caught both faults on the same frame.

## Where this came from

The worked record, with images and measures for each round, is
`07-projects/20-lcars-generative-interface/docs/reference-library/emulation/README.md`.
