---
title: LCARS reference library — review and families
status: for-review
date: 2026-11-09
project: "[[20-lcars-generative-interface]]"
---

# LCARS reference library: review and families

The images stay in Sean's reference folder (`$LCARS_REF`: Google Drive, `04-Creative/06-Reference/Star Trek/LCARS`). This folder holds what was learned from them. Nothing here changes the Literal northstar or its cue matrix.

- `review-2026-11-09.json` — notes on all 102 stills, each viewed whole and in native-size crops.
- `lcars-picard-normal.census-profile.json` — the measured envelope of the largest family. **Proposed**; Sean confirms membership.
- `lcars-picard-normal.census-litmus.json` — the test that keeps that profile honest.

## What the folder holds

| Group | Files | Use |
|---|---|---|
| Picard-era normal-state screens | 26 independent designs | Family profile |
| The same, with a card margin or bezel | 4 | Crop to the screen first |
| Same art at another size | 9 | Left out, so one design counts once |
| Picard-era alert states | 3 | Their own mode; too few for a profile |
| Picard-era device formats (phone, tablet, watch) | 6 composed | Not a tight family yet |
| Classic TNG and Voyager | 5 | Not a tight family; six hue families between them |
| Mixed-era strips, a teal fan variant | 3 | Kept apart |
| Not composed screens (set photos, palettes, mockups, logo, collages, components) | 46 | Context only |

## What the Picard-era family measures

- **Colour.** One slate-blue lead hue holds a median 83% of the coloured area. A warm red-orange accent appears in all 26, on 0.8% to 7% of the screen (median 2.5%). Two hue families in 18 of 26.
- **Tone.** Seven to nine light-to-dark levels; 19 to 34 distinct colours.
- **Detail.** The commonest thin stroke is 1 or 2 source pixels in 24 of 26, whatever the output size. Edge crispness sits in a narrow band (0.48 to 0.68).
- **Leave-one-out.** The profile rejects 3 of its own 26 members. It rejects all classic, device, Legion and video-frame images, and 37 of 46 non-screens.

## What the reviewers saw that numbers do not show

- The strongest screens give each colour one job. Several others mix two or three reds with no clear rule.
- An alert state recolours existing parts and moves nothing.
- Rows share a height and a gap within a group (36 px rows with 8 px gaps on one screen; 42 px rows on a 54 px pitch on another).
- Label text sits at about 0.43 to 0.46 of its cell's height, and the ratio holds when a design is resized.
- Long edges on the device frames drift 2 to 5 px. Two large wallpapers pair a sharp vector frame with soft enlarged artwork.

## Cautions

- A reference shows the look. It does not say what a colour means. Alert colours are meaningful; much classic TNG colour is arbitrary and would need homogenising in real software. That is a design decision for Sean, recorded apart from any profile.
- S-SYS47-01, the Literal northstar, sits outside this family: its accent is yellow.
- Pixel figures in the review were read by eye from native crops. Treat them as accurate to a few pixels.
- Five entries (078 to 082) were re-reviewed after the image viewer failed on the first pass.
