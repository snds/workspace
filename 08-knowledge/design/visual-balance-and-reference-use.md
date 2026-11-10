---
tags: [composition, visual-density, visual-balance, visual-weight, spatial-relationships, negative-space, references, visual-qa, design-systems]
created: 2026-11-09
updated: 2026-11-09
status: provisional
confidence: medium
sources: [Sean Sands, review of seven emulation attempts, 2026-11-09; Tullis 1983 on overall density, local density, grouping and layout complexity; Ngo, Teo and Byrne 2003, Modelling interface aesthetics, fourteen measures; Rosenholtz, Li and Nakano 2007, Measuring visual clutter; typographic colour (even texture of a text block); Arnheim, Art and Visual Perception; Gestalt grouping principles]
related_skills: [found-composition, found-perception, found-hierarchy, visual-prove-engine, figma-component-generation, design-engineer]
related_projects: [20-lcars-generative-interface, 29-unicron]
---

# Density, position and spatial relationships: a model for judging a composed surface

## For future agent

Read a surface as a **field** first and as parts second. Three questions, in this order:
how much is there and how fine is it (density), where does it sit (position), and how do the
things on it relate to each other (spatial relationships). Faults in how a part was built are
usually symptoms of one of these three. Name the field-level fault before touching a part.

Nothing here depends on a style or a system. The checks named below point; they do not decide.

## 1. Density: how much, how fine, how evenly

Density has four aspects. They are separate, and a surface can be right on one and wrong on
another.

| Aspect | Question | Notes |
|---|---|---|
| **Overall density** | How much of the frame holds anything? | Tullis's first measure. Too full reads as crowded; too empty reads as unfinished. The right level belongs to the genre |
| **Local density** | How tightly packed is the area round each thing? | Tullis's second measure. It tracks how crowded a surface feels better than overall density does |
| **Grain** | How fine is the detail, for the weight it carries? | A flat block has weight and no grain. Fine line work has grain and little weight. Clutter research measures this as edge density. Typography calls the even version "colour": a text block that reads as one grey |
| **Evenness** | Is weight, and is grain, spread over the frame or gathered? | Ngo's homogeneity. Even is not always right: emphasis needs contrast. But the spread should be a choice |

Three rules follow.

- **Weight and grain must both balance.** Two areas can match in weight and still not match,
  because one is finer, busier or more broken than the other. Mass is balanced and texture is
  not. This is the commonest fault that a weight measure passes.
- **A surface needs plain mass as well as detail.** Fine work with nothing plain beside it has
  nowhere for the eye to rest and no scale to be read against. Large plain areas with no detail
  read as empty. The share of one to the other is a property of the genre.
- **Detail has a scale, and the scale should be consistent.** The same kind of thing is drawn
  at the same fineness wherever it appears. Scaling a part changes its fineness, which is why a
  scaled part reads as foreign. Type design calls the cure optical sizing: redraw for the size.

## 2. Position: where the weight sits

| Aspect | Question | Notes |
|---|---|---|
| **Equilibrium** | Is the centre of weight near the centre of the frame? | Ngo's equilibrium |
| **Balance** | Does each side carry like weight? | Weight rises with size, contrast, colour strength and distance from the centre |
| **Symmetry** | Do the halves mirror each other, across which axis? | Vertical, horizontal or radial. Applies to grain as well as weight |
| **Sequence** | Does the arrangement lead the eye in a sensible order? | Ngo's sequence. Reading order sets the default path |

- **Choose the kind of balance on purpose:** symmetric, asymmetric (unlike parts that counter
  each other), radial, or all-over.
- **The structure is part of the composition.** A frame, sidebar or header carries weight. If
  the structure leans, moving the content will not cure it.
- **Position serves meaning.** A surface that marks a fault on one side leans on purpose. A lean
  is a fault only when nothing explains it.

## 3. Spatial relationships: how things sit with each other

| Aspect | Question | Notes |
|---|---|---|
| **Proximity and grouping** | Do things that belong together sit together, with more space between groups than within them? | Tullis found grouping the best predictor of how fast a display is read. Ngo's unity has the same spacing term |
| **Alignment** | Do edges fall on few shared lines? | Ngo's simplicity counts alignment points; fewer is calmer |
| **Regularity** | Are the gaps between neighbours drawn from few values? | Ngo's regularity. A spacing scale is this, made a rule |
| **Rhythm** | Where things repeat, is the variation ordered? | Regular, alternating or progressive. Things that read as a set share one rhythm |
| **Economy** | Are there few distinct sizes, shapes and colours? | Ngo's economy. Each extra size needs a reason |
| **Proportion and cohesion** | Do the shapes of the parts relate to each other and to the frame? | Ngo's proportion and cohesion |
| **Active and trapped space** | Does each empty area do a job? | Space that separates, frames or paces is active. Space closed in on three or four sides with no job is trapped |

- **Near-misses are worse than clear differences.** Two edges almost aligned, two gaps almost
  equal, two sizes almost the same: each reads as a mistake. Make it equal or make it plainly
  different.
- **Repair trapped space in order:** re-place what is there, measure what is left, and only
  then add something that belongs to the subject.
- **Continuity is spent by every break.** A long element reads as one thing until it is broken
  too often. Put detail where structure changes, at joints and ends.

## 4. Diagnosing: field first, parts second

When something looks wrong, ask in this order.

1. **Density.** Is the surface as full, as packed and as fine as its genre? Is the detail at
   one scale? Is there plain mass to set the detail against?
2. **Position.** Where is the centre of weight? Which kind of balance is this, and does the
   structure support it?
3. **Relationships.** Are groups clear? Do edges, gaps and sizes come from few values?
4. **Only then, the parts.** A part that looks wrong is often right in itself and wrong for its
   place: too fine, too broken or the wrong scale for what is beside it.

Worked example, in these terms. A frame was built with a broken-up band on one side of an axis
and a plainer band on the other, one of them a scaled copy. Described by construction, the
faults were "breaks that do not line up" and "a mark at two sizes". Described as a field, there
was one fault: two halves alike in weight and unlike in grain, with detail at two scales. The
second description is the useful one. It also says what to do: bring both sides to one grain
and one scale. It does not depend on how the bands were made.

## 5. Using a reference

- **A reference is a set of features, not a template.** A frame shape, a title position or a
  way of grouping can each come from a different reference.
- **A source is material, not a layout.** Assets taken from a source bring its composition with
  them, including what it relied on elsewhere to fill space. Keep what is true of the subject.
  Re-decide the rest.
- **Read a reference as a field too.** Its density, grain and evenness are as much a part of
  it as its shapes, and they are what a copy most often misses.
- **Know why a part of a source is there before removing it.**
- **When the same fault survives two rounds, widen the references**, at the best resolution to
  be found, before adjusting again.
- **Never tune toward a measure.** A measure describes good work; it is not a target.
- **"Use real components" means the system needs the variants.** It does not mean scaling the
  one instance that exists.

## 6. What is measured, and what is not

Checks in [[visual-prove-engine]] (`vqa`). None names a design system. A family's ranges are
data in a profile, never a rule of good design.

| Model | Aspect | Check | State |
|---|---|---|---|
| Density | Overall and local density | `vqa field` | Built, reported as numbers |
| Density | Grain for weight | `vqa field`: edge share over weight | Built |
| Density | Evenness of weight and of grain | `vqa field` | Built |
| Density | Like weight, unlike grain, across an axis | `vqa field`: `field/mirror-grain`; use `--region` for one area | Built |
| Density | Any of the above against a family | `vqa field --profile`: `field/outside-family` | Built |
| Density | Consistent scale of detail | none in general. `vqa rhythm` catches one case: a mark at two near sizes | Open |
| Position | Equilibrium, lean | `vqa field`, `vqa balance` | Built |
| Position | Mirror likeness of weight and grain | `vqa field` | Built |
| Position | Which kind of balance was meant; whether a lean carries meaning | none | A judgement |
| Relationships | Trapped space | `vqa balance`: `balance/hole` | Built |
| Relationships | Alignment, near-misses, gap and size consistency | `vqa census`, relations layer | Built |
| Relationships | Shared rhythm of side-by-side stacks | `vqa rhythm`: one narrow case | Built, narrow |
| Relationships | Grouping: number and size of groups | none | Open |
| Relationships | Economy: count of distinct sizes | none | Open |
| Relationships | Sequence | none | Open |

`vqa rhythm` was written first and describes two faults by how the parts were built. It is
kept as a narrow detector. `vqa field` states the same faults at the level of the surface and
is the one to read first.

A clear result means "nothing of this kind was found", not "this is good".

## 7. Reporting: tolerance and proportion

- **Good design has a margin.** A measure a little outside a range, or a pointer on a surface
  that reads well, is inside a designed margin of error. The eye of the person who owns the
  work outranks the number.
- **Separate what is wrong from what is merely noted.** A report that lists every small
  reservation as "still wrong" hides the things that matter and undersells work that has
  landed. Say plainly when something has landed.
- **Give each item its size.** For each reservation, say whether it changes how the surface
  reads, or is housekeeping, or is a limit of the tooling. Only the first kind is a fault.
- **A pointer that the owner overrules is data about the check**, not about the design. Record
  it, so the check's range can be widened if the same call keeps being overruled.

## Where this came from

The worked record, with images and measures for each round:
`07-projects/20-lcars-generative-interface/docs/reference-library/emulation/README.md`.

Sources read on 2026-11-09:
[Ngo, Teo and Byrne, A Mathematical Theory of Interface Aesthetics](https://www.mi.sanu.ac.rs/vismath/ngo/index.html) ·
[Modelling interface aesthetics, record](https://shdl.mmu.edu.my/2562) ·
[Rosenholtz, Li and Nakano, Measuring visual clutter](https://pubmed.ncbi.nlm.nih.gov/18217832) ·
[Feature Congestion and Subband Entropy measures](https://dspace.mit.edu/handle/1721.1/37593) ·
[Perlman, An Axiomatic Model of Information Presentation, on Tullis](https://garyperlman.com/papers/axiomatic.htm) ·
[Type color](https://en.wikipedia.org/wiki/Type_color).
Tullis and Arnheim are cited from summaries and from memory of the texts, not from the originals.
