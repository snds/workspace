---
title: LCARS emulation attempts (generation litmus)
status: for-review
date: 2026-11-09
project: "[[20-lcars-generative-interface]]"
---

# LCARS emulation attempts

Sean's recommendation, 2026-11-09: take the learnings and the contextual guidance and make a
visual design, not code, that tries to emulate LCARS. Then tighten the interpretation from what
it gets wrong. This is the half of the litmus that tests a tool that *generates*.

Rulings for this round: Picard-era family; an in-universe status display; a new Figma file with a
small kit first. Sean asked for the file to go in his drafts in the Centric organization, as a
test only.

- **Figma file:** <https://www.figma.com/design/TSsoc1EQpCZUUxjJZWOGs1>
  (pages `Status Display` and `Kit`)
- **Export:** `attempt-01.png`, 3840×2160, straight from Figma.

## Attempt 01

**What was built**

- Variables: 19 primitives (hidden), 18 roles with three modes (Default, Yellow alert, Red
  alert), 29 sizes. Roles follow the draft in [ADR-002](../../adr/ADR-002-colour-roles.md),
  including its provisional recommendations: lighter red for attention, stronger red for
  critical only, a neutral title, cool blue for data.
- Kit: five component sets (Cell, Pill, Tab, Bar, Elbow). Every fill, size, gap, radius and font
  size is bound to a variable.
- Screen: 188 instances, 146 text nodes, 93 auto-layout frames, no loose rectangles.
- Type: Antonio, capitals, text boxes trimmed to cap height so labels centre optically.

**What the brief took from the measurements**

| Learning | Used as |
|---|---|
| One slate ramp leads, four tones | Structure roles, four steps |
| Warm accent on about 2.5% of the screen, about one cell in six to eight | Two attention rows in eighteen, plus marks |
| Label capitals at 0.46 of the cell, centred | 60 px cell, 32 px type (27.5 px capitals) |
| Text beside a bar is the bar's height | Header and footer titles with 60 px capitals beside 60 px bars |
| Rows share one height and one gap | 60 px cells, 12 px gaps, 36 px between groups |
| Label ink flips with fill brightness | Two ink roles chosen per tone |
| Attention must not ride on colour alone | The attention tab is twice as wide |

**Score against the Picard-era family profile: within, on all 31 checks** (composition, detail
and relations).

**That pass is the finding. By eye it reads as a dashboard in LCARS colours, not as LCARS.**
The profile is too loose to say why. Where the attempt sits inside the family's range says more:

| Measure | Attempt | Family (min / median / max) | Reading |
|---|---|---|---|
| Area held by the five largest shapes | 0.16 | 0.22 / 0.36 / 0.72 | No big shapes. The family builds on a few large elbows and a large focal drawing |
| Left-right balance | −0.18 | −0.16 / 0.00 / 0.14 | Left-heavy |
| Lead hue's share of colour | 0.69 | 0.51 / 0.83 / 0.96 | Too much cyan against slate |
| Distinct colours | 20 | 19 / 25 / 34 | Flat. No tonal richness inside drawings |
| Warm accent share | 1.4% | median 2.5% | Under-spent |
| Commonest thin stroke | 4 px | 1–2 px in 24 of 26 | No hairline detail |
| Fit spread, offset spread | 0.08, 0.004 | 0.10 / 0.45, 0.03 / 0.06 | Too regular. Every label sits identically |
| Near-miss share | 0.08 | 0.07 / 0.26 / 0.60 | Cleaner than nearly every reference |
| Edge crispness, fill cleanliness | 0.75, 0.007 | above the family's max, below its min | Pure vector; the references carry some softness and texture |

**What is missing, by eye**

- A focal drawing. The references lead with a ship or system schematic; this has a bar chart.
- Elbows as nested concentric bands with a keyline. These are single flat bands.
- Half-round end caps on rows and bars; pills are the only rounded thing here.
- Hairlines: grid lines, leaders, keylines between bands.
- Variety inside the order. The cell lists are a spreadsheet.
- The lower part of the content area is empty.

**What this says about the tools**

- A family profile built from the range of 26 screens passes things that are plainly off. It
  needs either tighter bands (percentiles, not min and max), or a few required traits, such as
  "some shape holds a large share of the area" and "a hairline weight is present".
- Nothing measures being too regular. Real references have spread; a generated screen has none.
- The census cannot tell a schematic from a chart. Both are cyan shapes.

**Gates**

- Workspace bind probe on the Cell component: passes after renaming two height variables to the
  `control-height/*` ladder. The other four sets and the screen were not probed.
- Text contrast (APCA), checked before building: white on dim, mid and strong slate is Lc 101,
  89 and 78. Black on light slate is Lc 56 and white on the attention red is Lc 59. Both are
  under the Lc 60 body floor and over the Lc 45 floor for large text. The palette itself is the
  limit; recorded, not fixed.
- Alert modes exist in the variables and were not rendered or checked.

## Attempts 02 and 03

Sean chose "focal drawing, elbows" as the first gap to tighten, then pointed at the Galaxy-class
vector file (`1701_D_Mk4.ai`, beside the LCARS reference folder) and said to extrapolate from it,
since it is TNG-era.

**Attempt 02** (`attempt-02.png`)

- Elbows rebuilt as two nested bands of different tone with a keyline between them and small
  square notches near the band ends, after looking at reference elbows at native size.
- A new Cap component: the half-round end that closes a row or bar.
- A focal schematic, drawn from scratch: a vessel in plan view, with sector wedges, deck rings,
  coil cells and leaders out to the lists on either side.
- Layout re-cut around the focal drawing: lists left and right on the leaders' 72 px pitch, the
  title on the ground at top right in peach, meters below.

**Attempt 03** (`attempt-03.png`)

- The schematic is replaced by a side view whose hull outline is the real one from the vector
  file: the 167-point hull path and the 43-point nacelle path, scaled and restyled to the role
  variables.
- Inside the hull: a generated deck grid of hairlines clipped to the outline, plus about 90 of
  the file's own interior volumes (nacelle coils, warp core, deflector) as blocks.
- Leaders are orthogonal with rounded turns and end dots, nested so none cross, as in the file.

**What the vector file taught** (dissected through `pdftocairo`; 35,655 paths)

| Finding | Number | Use |
|---|---|---|
| Weight ladder | Hull outline 9 pt; leaders 6 pt; structure about 1 pt; deck and room lines 0.25 to 0.5 pt | Four classes, each several times the next. Detail lines outnumber outline strokes by hundreds to one |
| Where the paths are | 13,542 stroked, 15,303 filled, 308 both | Shapes are either a line or a fill, almost never both |
| Fine lines dominate | 5,223 strokes at 0.2 to 0.35 pt, against 59 at 7 pt or more | Density comes from the thinnest class |
| Line ends | 13,635 butt caps, 215 round; mitre joins | Square, technical ends |
| Colour | About ten fills in two hue families; 2,469 gradients, used on large volumes only | Flat fills for structure, gradients for energy and mass |
| Leaders | Six-point paths: straight runs with one rounded turn | Copied as the leader construction |

**Scores against the Picard-era family**

| Measure | 01 | 02 | 03 | Family (min / median / max) |
|---|---|---|---|---|
| Area in the five largest shapes | 0.16 | 0.38 | 0.35 | 0.22 / 0.36 / 0.72 |
| Lead hue's share of colour | 0.69 | 0.91 | 0.91 | 0.51 / 0.83 / 0.96 |
| Warm accent share | 1.4% | 2.6% | 2.5% | median 2.5% |
| Distinct colours | 20 | 22 | 23 | 19 / 25 / 34 |
| Commonest thin stroke | 4 px | 12 px | 4 px | 1 / 2 / 5 px |
| Edge crispness | 0.75 | 0.77 | 1.00 | 0.48 / 0.59 / 0.68 |
| Spread in how labels fit | 0.08 | 0.08 | 0.08 | 0.10 / 0.45 / 0.77 |

The three measures attempt 01 missed on (big shapes, hue balance, accent) are now at the family
median. Two checks now fail outright: attempt 02's commonest line is its 12 px leader, and
attempt 03's edges are perfectly hard. Both are honest. Being too regular has not moved.

**Still wrong, by eye**

- The ship is small in its panel. The references fill the frame with the drawing.
- The attention section on the hull is a crude solid block. It should tint real rooms.
- A seam shows where the nacelle outline overlaps the hull outline.
- The deck grid is uniform. The file's interior varies by region: rooms, voids, machinery.
- Every cell is still the same size and every label fits the same way.
- Leader ends are placed by estimate, so some dots sit a little off the hull edge.

**Not done**

- Only the Cell component was run through the bind probe. The new elbows, Cap and both
  schematics were not.
- The schematics contain raw positions and several raw sizes inside the drawing. That is
  drawing geometry, not layout, but it has not been judged against the binding rules.
- Alert modes were still not rendered.
- The reference outline is someone's artwork of a Star Trek ship. Fine for a private test;
  not something to ship.

## Attempt 03, corrected after Sean's review

Sean named the two biggest faults in attempt 03: **an arbitrary large red square**, and **an
unnatural cut in the ship's outline**. `attempt-03.png` is now the corrected version.

**The cut: what went wrong**

The file draws the ship's outline as open paths. The nacelle path starts at the stern, runs
round the nacelle, and stops where it meets the hull. I closed it with a straight line back to
its start so it could be filled. That line was never in the drawing: it ran diagonally through
the hull, and the fill beneath it left a false wedge.

**The cut: the fix**

- The outline is now the file's own open paths, stroked as they are. Nothing is auto-closed.
- The file has 19 white outline strokes in the ship area, not two. The other 17 are now drawn at
  the lighter structure weight: the saucer rim lines, the bridge, the deflector housing, and the
  curve under the nacelle that bounds the real gap between nacelle and hull.
- The fill is built separately from the outline: hull plus nacelle region, minus that gap.
- Two edges of the gap are **not in the file as white strokes** and are my inference: the
  underside of the nacelle and the inner edge of the stern pylon. They are drawn dimmer and named
  `Hull / Structure Inferred` so they can be found and corrected.

**The red square: what went wrong**

I added a block of attention colour to raise the accent share toward the family's 2.5%. It
marked nothing. It was colour spent to hit a number, which is the arbitrary use ADR-002 exists
to prevent.

**The red square: the fix**

It is gone. Attention now sits only on things an attention leader points at: three nacelle coils
(port pylon row), and a handful of rooms at the ends of the other two attention leaders.

**What this says about the tools**

Both faults passed every check. Neither can be seen by the census as built.

- **Accent with no referent.** A check is possible: every attention-coloured region should be an
  element of a kind that exists elsewhere on the screen (a cell, a room, a leader), and none
  should be far larger than the usual attention element. The red block was about forty times the
  size of an attention room.
- **A false edge.** This is a construction rule, not an image check: when building from source
  vectors, never close an open path to make it fillable. Build the fill as its own shape. A
  secondary check is possible on the result: one long straight run in an outline that is
  otherwise all curves.
- **Chasing a number.** I added the block because a measure said the accent was under-spent. A
  measure that can be satisfied by adding meaningless colour needs a companion that asks what
  the colour is attached to.

## The two checks, built

Both live in the visual prove engine and name no design system.

**`vqa accents`: a blank block of accent colour over fine structure**

| Run on | Result |
|---|---|
| Attempt 03 as first built | Flags the red block, and only it: 13 times the usual red patch, nothing drawn inside, fine structure on every side |
| Attempt 03 corrected; attempts 01 and 02 | Clear |
| 40 reference screens (26 Picard-era, 3 alert, 5 classic, 6 device) | 0 flagged |
| Self-test | 6 of 6 |

The first rule I wrote was "one patch far larger than the rest, with no peer". It failed both
ways: it missed the red block, which was not large against the screen, only against what
surrounded it; and it flagged 8 of the 26 references, on drawings that are one large detailed
shape. Size was the wrong signal. The second version flagged the rail's flat attention bar. The
rule that holds is three conditions together: far larger than the accent's usual patch,
completely blank inside, and fine structure on every side.

**`vqa pathcheck`: do not close an open source path**

| Run on | Result |
|---|---|
| The nacelle outline, as it is in the file | `do not close`: closing would add a 613 px edge, 35 times the usual segment, 81% of the path's extent |
| The hull outline | `safe to close`: the gap is 6 px |
| All 19 white outline strokes in the ship area | 15 safe to close, 4 do not close |
| Self-test | 11 of 11 |

This is a guard to run on source paths before building, not a lint for finished artwork. Run on
the whole reference file as a lint, it flagged 4,313 of 35,655 paths, because closing a shape
along its own flat side is normal drawing.

**Limits**

- The accent rule's thresholds were set against one real fault and 40 clean references. One
  positive example is thin. Treat the first new false alarm or miss as evidence, and expect the
  numbers to move.
- It will not see a block that is slightly textured, or accent laid over a plain area.
- Wired in on 2026-11-09 (see below). They still need an artefact handed to them: an export or a source file.
- "Chasing a number" has no check. The guard against it is the rule, now written down: an
  accent share is something to observe, never a target to fill.

## Wired in

- **One command.** `vqa check --image <export.png> --svg-source <source.svg> --profile <profile.json>`
  runs the accent check, the census against a profile, and the closing guard, and returns one
  list of findings in one shape. Run on attempt 03 as first built with its source paths, it
  reports both faults Sean named: the blank red block and the path that must not be closed.
- **Close-out.** The `figma`, `ds` and `redesign` hubs in `09-tools/close-out-dispatch.py` now
  run the 39 self-test cases, and carry a named step telling the agent to run `vqa check` on
  what it made. That step is a named skip, not a pass: the dispatcher cannot know which file was
  made.
- **Protected.** The 39 cases are in the engine's intent lock (104 cases in all), so the checks
  cannot be weakened without a written amendment.
- **Order of use.** Source paths are checked before building from them. Exports are checked
  after. A profile is optional; without one, the command says the census was not run.

**Correction to an earlier statement.** I reported several times that two of the engine's
calibration cases fail "on the untouched main checkout too". They fail only inside the command
sandbox, where the text-reading engine cannot run. Outside it the engine calibrates 65 of 65 and
its intent lock holds.


## Attempt 04

Aim: the gaps left after attempt 03. The ship was small in its panel, its deck grid was uniform,
and leader ends were placed by estimate. `attempt-04.png`.

**What changed**

- **The ship fills the width.** Its side view is long and low, so the lists moved from left and
  right to a strip of twelve cell pairs above it and twelve below, as the reference file itself
  lays out its labels. The ship is now 3,080 px wide, up from 2,100.
- **The interior follows the real drawing.** The file was rendered at the target size and read
  in 14 px blocks. Each block inside the hull was classed as void, mass, energy system or rooms.
  Voids are left dark, masses and energy systems are filled, deck lines stop where the drawing
  has a void, and a bulkhead is drawn only where the drawing has a strong vertical edge. 1,939
  elements, against a uniform generated grid before.
- **Leaders end on the hull.** The hull's top and bottom edge were measured at every column from
  the silhouette, and each leader is drawn to that exact point.
- **Attention marks real parts only:** four coil segments and a few rooms at the ends of the
  three attention leaders.

**Checked before and after building**

- The source paths went through the closing guard first: hull safe to close, nacelle not.
- `vqa check` on the export: the accent check is clear. One census finding, edge crispness at
  1.0 against a family range up to 0.78. That is a vector export being sharper than photographed
  and compressed references. I have left it: softening a clean export to match a number would
  repeat the mistake of the red block.
- A fault I caught by measuring, not by eye: the strip columns came out 262.33 px wide while the
  leaders sit on a 274 px pitch, a drift of almost 4 px by the last column. Columns are now bound
  to a 262 px width and their centres match the leaders exactly.

**Measures against the family** (none of these was aimed at)

| Measure | 01 | 03 | 04 | Family (min / median / max) |
|---|---|---|---|---|
| Area in the five largest shapes | 0.16 | 0.35 | 0.57 | 0.22 / 0.36 / 0.72 |
| Lead hue's share of colour | 0.69 | 0.91 | 0.92 | 0.51 / 0.83 / 0.96 |
| Distinct colours | 20 | 23 | 26 | 19 / 25 / 34 |
| Commonest thin stroke | 4 px | 4 px | 2 px | 1 / 2 / 5 px |
| The same, per thousand of height | 1.85 | 1.85 | 0.93 | 0.36 / 0.92 / 2.63 |
| Edge density | 0.021 | 0.020 | 0.023 | 0.013 / 0.024 / 0.036 |
| Warm accent share | 1.4% | 2.5% | 2.2% | median 2.5% |
| Spread in how labels fit | 0.08 | 0.08 | 0.08 | 0.10 / 0.45 / 0.77 |

The commonest line is now a 2 px hairline, as in 24 of the 26 references. It got there because
the interior is built from fine structure, not because a line weight was chosen to match. The
last row has not moved in four attempts: every label still fits its cell identically.

**Still wrong**

- **The labels are not true.** "Main Bridge", "Warp Core" and the rest are placed by column, not
  by where those systems are in the ship. A leader labelled Main Bridge does not end at the
  bridge. This is the same fault as the red block in another form: marks that mean nothing. The
  file's own labels are outlined paths, so they cannot be read back; the mapping would have to
  be made by hand or from a deck plan.
- **The coils are blocky.** They are 14 px blocks, where the drawing has rounded coil shapes.
- **Two hull edges are still inferred**, at the gap under the nacelle.
- **Every cell is still the same size**, and every label fits the same way.
- **The kit is unprobed** beyond the Cell component.

## Attempt 05

Sean, 2026-11-09, on attempt 04: true lines to the canonical places matter more than true
names; keep the labels grouped; the TNG art often drops the block frame round a label and uses
connector lines that run square, which wins back space; and look harder at the shapes: rounded
coils, finer decks, a better deflector.

Saved as `attempt-05.png`. Figma: screen `22:3986`, schematic component `21:3916`, label set
`21:3915`.

**What changed**

| Part | Attempt 04 | Attempt 05 |
|---|---|---|
| Interior | 1,939 blocks read from a picture of the drawing, 14 px each | The drawing's own vectors: 21,482 paths in 5,086 layers, every one bound to a role colour |
| Warp coils | Square blocks | The drawing's rounded coil shapes |
| Deflector, warp core, collector dome | Blocks | The drawing's shapes |
| Leaders | 24, placed by column | 42, each starting where the drawing's own leader starts |
| Labels | Cells in two strips, names made up | Four lists with no block frame: a dot and a name. Names read from the drawing |
| Leader colour | Same blue as the ship | Slate, the same family as the label, so a line reads apart from the drawing |

**How the true lines were found.** The source file already carries 42 leaders in four groups.
Each is one path: it starts at the system, runs straight, turns once and ends at a label list.
The start points were taken as they are. The label names are outlined in the file, so they were
read by eye from four native-size crops and matched to the leaders by order. Data:
`tools/source-leaders.json`.

**What was kept and what was changed in the routing.** Kept: every start point, the single
square turn, the nesting order that stops lines crossing. Changed: the lists sit closer to the
ship, and the rows are 28 px apart where the drawing's scale would give 15, so the names can be
read. The row nearest the ship stays where the drawing has it; the rest step away from it.

**How the shapes were found.** Two things in the file hid the real shapes from the earlier
reads. Most shaded shapes are drawn as a rectangle seen through a clipping shape, so the
rectangle is not the shape: the clip is. And the whole drawing sits inside the file's
definitions block, shifted by a fixed amount. `tools/source-vectors-parse.py` walks the file
with transforms, clips and reuse honoured, and takes the clip as the shape where a rectangle is
painted through one. `tools/source-vectors-svg.py` keeps only what lies inside the hull, maps
each colour to a role, and writes one SVG. That SVG went into Figma through the asset upload,
which imports SVG as editable vectors. Typing the paths in by hand was the limit before.

**Colour.** The drawing's hues were mapped by job, not copied. Orange and yellow (energy:
coils, core, conduits) became the strong data blue. Lavender line work became the mid blue.
Mauve and dark purple became the two dim blues. Black stays ground. Five of 42 leaders carry
the attention colour, all tied to the power fault the screen is about. That is 1 in 8.

**Checks.** `vqa check` on the export: clear. Accents clear; composition and detail inside the
family profile with no finding. Attempt 04's one finding, edges too sharp, is gone because the
interior is now fine line work. No source path was closed: the outline is attempt 04's, built
from the open paths.

**Still wrong**

- **Names were read by eye** from the drawing, 42 of them. Not checked by a second reader.
- **Stacking order is approximate.** Fills are laid first and lines on top. The file's own
  order mixes them. No fault was seen at native size, but it was not compared pixel for pixel.
- **571 paths keep a real clip** in Figma as mask groups. They render right but are heavier
  layers than plain vectors.
- **Shading is flattened.** Each gradient became one flat role colour.
- **The label type is small**: 20 px on a 3840 px screen. It matches the drawing's density, but
  it was not tested for reading distance.
- **The rest of the screen is attempt 04's.** The frame, the pills and the meters did not
  change, and the two hull edges under the nacelle are still inferred.
- **The source drawing is fan-made.** "Canonical" here means true to that drawing.

## Attempt 06, and the balance check

Sean, 2026-11-09, on attempt 05: taking the source's vectors as they are also takes on how its
leaders were drawn, and leaves holes where the source had other illustrations. The lesson is
not to copy everything across. It is to learn what must change, most of all when a source is
used, so the visual weight evens out. He marked two empty areas and the lower block. He added:
balance matters less than meaning. A display that marks faulted systems may be lopsided on
purpose. And the lower block should be new drawings that follow the northstar, not a copy.

Saved as `attempt-06.png`. Figma: screen `25:10109`; panels `25:9981`, `25:10037`, `25:10057`.

**The check, built first.** `vqa balance` (`03-skills/visual-prove-engine/scripts/balance.py`)
names no design system. Weight is how far a pixel stands off the ground colour. It reports
three things: the lean of the whole image, rows that lean or stop short, and empty areas closed
in by content on three sides or more. Thresholds sit just outside the spread of the 26
reference screens; 17 of them come back clear. Run on attempt 05 before anything was moved, it
returned the two areas Sean had marked by hand, and nothing else of that kind:

| Found on attempt 05 | Where (px) | Size |
|---|---|---|
| Empty area, closed on 4 sides | 432,336 to 2304,672 (above the left labels) | 8.6% of content |
| Empty area, closed on 3 sides | 1584,1440 to 3744,1632 (below the right labels) | 5.7% |
| Lower block leans left; its tick row uses 59% of the width | 464,1660 to 3744,2004 | lean −0.098 |

**What changed**

- **Labels and leaders.** All four label groups now share one top line and one bottom line. The
  upper-left group moved up and the lower-right group moved down. Their 21 leaders were redrawn.
  Every start point is unchanged, each line still turns once, and none cross. No label changed
  side: the source labels nothing in the middle of the ship, so a label moved across would have
  to run its line over the whole drawing.
- **The lower block is three new drawings**, built from kit parts and role colours:
  a power conduit trace, a 1.8× detail of the nacelle's forward end cut from the source
  vectors, and a load chart with one column per labelled system. All three carry the same five
  faulted systems the leaders mark, so the red means one thing across the screen.

**Measured, 05 to 06**

| | Attempt 05 | Attempt 06 |
|---|---|---|
| Largest closed-in empty area | 8.6% | 5.2% |
| Closed-in empty areas over 5% | 2 | 1 |
| Empty share of the content | 34% | 29% |
| Top half / bottom half of the weight | 0.44 / 0.54 | 0.48 / 0.49 |
| Lower block lean | −0.098, three findings | +0.039, no finding |
| Whole-image lean (left is negative) | −0.104 | −0.095 |

**Still wrong, or not settled**

- **The image still leans left**, −0.095 against a reference maximum of 0.07. The wide left
  rail is most of it. The schematic alone leans −0.036. Nothing was moved to chase this number.
- **One empty strip remains**, 5.2%, between the top row of controls and the label groups. It
  sits right at the threshold. It may be fair breathing room; that is a judgement.
- **The top centre is still open**, between the upper-left labels and the upper-right leaders.
  The check does not flag it, because leaders cross it. The eye may.
- **The conduit trace is invented.** Which system feeds which is my drawing, not canon. The
  load values are made up, fixed by a formula so they do not change between runs.
- **The detail panel is cut off hard** at its right edge.
- **The block cutter is best effort.** On a framed screen it needed `--region` to judge the
  lower block by itself. Its finding on the middle band includes the rail.
- **Attempt 05's frame in Figma changed too.** It uses the same schematic component, so it now
  shows the rebalanced labels and lost two red leaders. `attempt-05.png` is the record of it.

## After attempt 06: widen the references when a revision stalls

Sean, 2026-11-09. Two lessons, and two new references he brought in chat (not yet in the
reference folder; held only as reduced copies, 1315 px and 2000 px wide).

**Lesson 1: a reference can supply one feature.** A frame shape, a title position or a way of
grouping labels can be taken from one reference and used with a drawing from another. The
result may diverge from every single source and still follow the northstar.

**Lesson 2: when rounds of revision do not fix a fault, look for more references.** If the same
finding survives two rounds, the cause may be the reference, not the execution. Search for
other treatments of the same subject, in the highest resolution to be found, before another
round of adjusting. Attempts 05 and 06 both carried a left lean that no move of the labels
could cure, because it came from the frame. That was the moment to look wider.

**What the two new references show**

| Reference | Feature | Bearing on this screen |
|---|---|---|
| Galaxy class, "Engineering", blue and gold | No curve bars round the drawing. One bar across the top holds the title at the left and the section name at the right. The ship is centred. Control panels fill the bottom edge to edge | The bars-only frame |
| The same | Labels in small groups, each group sharing one leader that ends in a bracket | A third way to group labels: fewer lines, more space |
| Master Systems Display, U.S.S. Patrick Moore | Two frames back to back. A column of stacked blocks runs down the middle and a curve bar sweeps off it to each side. The title sits in the top bar | The tree frame |
| The same | It is the same drawing as the vector file used here | See the correction below |

**A correction to attempt 05.** The build script dropped three tall shapes that crossed behind
the ship and logged them as "page slabs". The second reference shows what they are: the trunk
of the tree frame, which the source runs behind the hull. They were part of the composition,
not stray page furniture. Dropping them was right for a screen with a different frame, but the
reason given was wrong, and the open centre that attempt 06 still has is where they stood.

**Sean's search.** The words "lcars msd enterprise d" in an image search returned these two
and many other ships and eras. Other ships are fair sources for a frame or a panel idea.

## Attempt 07, in two frames

Sean, 2026-11-09: build one of each and see which comes together better. Both take three
things from the references: the main title moves into the top bar at the right, the
"EPS Power Distribution Status" line goes, and the subheading stays.

| | 07A, tree frame | 07B, bars only |
|---|---|---|
| File | `attempt-07a-tree.png` | `attempt-07b-bars.png` |
| Figma | `28:22984` | `27:16503` |
| Frame | A two-band trunk down the centre, behind the ship. A curve bar sweeps off it to each side, top and bottom. The right side is full weight, the left is 0.6 of it | One bar across the top and one across the bottom, equal in weight. No curve bars |
| Taken from | U.S.S. Patrick Moore display; Stargazer ultrawide | Galaxy class "Engineering" display; Titan power display |
| Title | In the right top bar | In the top bar, at the right |
| Subheading | Top right, under the bar | In the bottom bar, at the left, so the two bars answer each other |
| Controls | Pills and numbers top left; numbers top right; a block of eight cells bottom left | Pills and numbers at both ends of one row, mirrored |
| Panels | Nacelle detail left, conduit trace right. **The load chart is left out**: the trunk takes its room | All three, centred under the ship |

The schematic component gained a ground-coloured hull silhouette at its back, so the trunk is
hidden where the ship crosses it. The left curve bars are the kit's elbow, mirrored and scaled.

**Measured**

| | Attempt 06 | 07A tree | 07B bars |
|---|---|---|---|
| Whole-image lean (left is negative) | −0.095 | −0.027 | −0.006 |
| Left half / right half of the weight | 0.61 / 0.38 | 0.54 / 0.46 | 0.53 / 0.47 |
| Top half / bottom half | 0.48 / 0.49 | 0.46 / 0.54 | 0.50 / 0.50 |
| Largest closed-in empty area | 5.2% | 4.1% | 4.8% |
| Empty share of the content | 29% | 29% | 38% |
| Balance findings | 3 | 3, all on the two top rows | 0 |
| Census against the family, accents | within, clear | within, clear | within, clear |

The reference maximum for lean is 0.07, so both are now inside the family. The frame was the
cause of the lean, as Sean said; no move of the labels had cured it.

**Reading the findings on 07A.** The check flags its top bar as short and leaning right, and its
control row as leaning left. The first is the design: the left bar is thinner on purpose. The
second is real: pills and numbers sit left, with only numbers and the subheading to answer them.

**Seen by eye, not measured**

- 07A is denser and has more character. The trunk fills the centre that was open in 05 and 06.
  It also splits the screen, so nothing can span it: the load chart had to go.
- 07A: one numbered trunk cell is partly cut by the hull edge.
- 07B is calmer and the ship has the most room. Its sides are open: 184 px of margin each side
  of the schematic, and the widest empty area sits top centre between the control blocks.
- 07B: the subheading at title size in the bottom bar reads as a second title.
- Both: the number table appears twice with the same figures. That is a placeholder, not content.

## After attempt 07: curves are drawn to need, and the trunk stays whole

Sean, 2026-11-09, with five more references (two Galaxy class "Engineering" displays, U.S.S.
Ibn Majid, Enterprise-E Sovereign class, Sagan class Stargazer; held as reduced chat copies,
2000 px wide). He was teaching, not prescribing.

**What 07A got wrong**

| Fault in 07A | What the references do |
|---|---|
| The right trunk is a copied side rail: eight pieces, four tones, three numbered cells | The trunk is one unbroken band, or broken once or twice. Detail sits at its ends, small |
| The left trunk has six pieces on a different rhythm, so no break lines up across the pair | Where both trunks carry breaks, the breaks sit at the same heights on both |
| The left curve is the right curve scaled to 0.6 and mirrored. Its bar is 36 px against 60, its radii shrank with it, and its notch marks shrank too | Opposing curves are close to equal. One may be thinner, but each is drawn for its place: band width, outer radius and inner radius are set on their own |
| Decoration is spread along the whole trunk | Decoration is spent where bars meet or end, and it is the same size wherever it appears |

**Why it happened.** The build reused what the kit had: one elbow component at one size, and a
rail made for a screen edge. Scaling and mirroring were the only ways to make it fit. The
workspace rule "use real components, never hand-built shapes" was read as "use the instance
that exists". The references say the opposite about curves: each is redrawn for the need.

**What follows for the kit**, as a direction and not yet built: the curve needs to be a family,
not one part. Band width, bar thickness, outer radius and inner radius should be set
separately, each from a token, so a thin curve keeps a full-size bar and a true radius. Marks
such as notches keep one size at every scale. A trunk is its own part: a plain band with
optional end detail, built in matched pairs.

**The three things to judge**, in Sean's words: the balance of decorative detail, visual
alignment, and the right scale of that detail.

**What a check could catch.** Two of these are measurable without naming any design system:
breaks in paired elements that do not line up across an axis, and the same mark drawn at two
sizes. Neither is built. The balance check passed 07A's trunk because it weighs ink and does
not look at rhythm.

**Abstracted.** The principles from attempts 05 to 07, with no reference to this project's style,
are in `08-knowledge/design/visual-balance-and-reference-use.md`. That file is the lesson; this
record is the evidence for it.

**Two of the three checks are now built** (`vqa rhythm`, 2026-11-09). On 07A it returns both
faults Sean named: the two trunks break at different places, and the notch mark appears at 12 px
and 20 px. 07B and attempt 06 come back clear. The third, detail spread along a band, is not built.

## The model, restated at the level of the surface

Sean, 2026-11-09: the two checks above describe how pieces are built. The matter is overall
density, and the position and spatial relationships between elements. After reading Tullis on
screen density and Ngo, Teo and Byrne on layout measures, the model was rewritten round three
questions (density, position, spatial relationships) and a general measure was built,
`vqa field`. It reads the surface as two maps, weight and grain, and knows nothing of parts.

| | Attempt 06 | 07A tree | 07B bars | 26 references: min / median / max |
|---|---|---|---|---|
| Overall density | 0.76 | 0.76 | 0.71 | 0.62 / 0.84 / 1.00 |
| Local density | 0.87 | 0.89 | 0.88 | 0.78 / 0.89 / 0.95 |
| Grain for weight | 1.28 | 1.22 | **1.61** | 0.49 / 0.96 / 1.24 |
| Equilibrium, left to right | **−0.096** | −0.025 | −0.006 | −0.07 / 0.00 / 0.08 |

Two things this shows that the earlier checks did not.

- **07B is outside the family on grain.** With the frame gone, nearly all of its weight is fine
  line work, and there is too little plain mass beside it. The balance check had ranked 07B
  first, because it weighs ink and both halves weigh the same. 07A is inside the family on
  every measure.
- **07A's fault is one fault.** Read as its own frame, the centre band is 0.71 alike in weight
  across its axis and 0.53 alike in grain. That is the trunk: balanced as mass, unbalanced as
  texture. "Breaks that do not line up" and "a mark at two sizes" were two descriptions of it.

All three attempts are grainier than the family median. The ship drawing is finer than
anything the references carry at this size, and the plain mass round it has not grown to match.

## Attempt 08: the tree frame, drawn to need

Built from 07A on 2026-11-09, guided by the field model. Saved as `attempt-08.png`. Figma:
screen `30:29477`, curve set `30:29476`.

**What changed**

- **A curve family in the kit.** Four corners at two band widths (320 and a new `band/narrow`
  of 200). Bar thickness, outer radius, inner radius and the mark are the same size in every
  variant; only the band width differs. Each corner is drawn directly. Nothing is scaled or
  flipped.
- **Matched trunks.** Each is one long plain band with a short piece at each end. The breaks
  sit at the same heights on both sides.
- **Equal bars.** All four bars are the full 60 px. In 07A the left ones were 36.
- **A mirrored control row.** Pills and numbers at the left, numbers and pills at the right.
- **The subheading moved** into the bottom right bar, so it no longer competes with the title.

**Measured**

| | 07A | 08 | References: lowest / middle / highest |
|---|---|---|---|
| Full check, findings | 5 | 0 | |
| Overall density | 0.76 | 0.78 | 0.62 / 0.84 / 1.00 |
| Local density | 0.89 | 0.90 | 0.78 / 0.89 / 0.95 |
| Grain for weight | 1.22 | 1.15 | 0.49 / 0.96 / 1.24 |
| Left-right position | −0.025 | −0.022 | −0.07 / 0.00 / 0.08 |
| Top-bottom position | 0.034 | 0.012 | −0.05 / 0.01 / 0.06 |
| Halves alike in weight | 0.65 | 0.73 | 0.54 / 0.64 / 0.74 |
| Halves alike in grain | 0.63 | 0.66 | 0.44 / 0.66 / 0.73 |

Every measure moved toward the family's middle, and none was aimed at. Grain fell because the
plain trunks added mass without adding edges.

**Not confirmed by number.** The centre band, read as its own frame, still shows halves less
alike in grain than in weight (0.68 against 0.56; 07A was 0.72 against 0.54). The ship's fine
drawing crosses that band unevenly, and the measure cannot tell the frame from the drawing over
it. By eye the trunks now match. The number does not prove it.

**Still wrong**

- The trunk is heavy: two slabs 532 px wide through the middle of a 3840 px screen.
- The number table appears twice with the same figures. It is a placeholder.
- The load chart is still left out; the trunk takes its room.
- The curve's dimensions were read from tokens when it was drawn. A vector path cannot stay
  bound to them, so a token change will not redraw the curves.
- The kit's old Elbow component is still there and still used by attempts 01 to 06.

**Sean's verdict on attempt 08, 2026-11-10.** The closest yet to a true LCARS screen. The
structure, the awareness of context and the intent are good. He noted that much of the ship's
detail comes from the source file's assets. He judged the "still wrong" list above as having
some merit but almost unnecessary, and overruled one item: the trunks are not too heavy. They
sit inside a reasonable margin. That item was my reading by eye, not a finding of the checks;
the full check on attempt 08 is clear. The one script reading that stays off is the centre
band's grain, which the ship's drawing explains.

Re-sorted by size, the remaining items are: none that change how the screen reads; two of
housekeeping (the duplicated number table, the old Elbow component); two limits of tooling (the
curves do not follow a token change, the centre-band reading cannot separate frame from
drawing); and one design choice left open (whether the load chart returns).
