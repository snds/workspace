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
