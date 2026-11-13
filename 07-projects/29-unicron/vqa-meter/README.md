---
title: Unicron visual-validation meter
type: tool
date: 2026-11-12
related_projects: [29-unicron]
---

# Unicron visual-validation meter

These are the pixel checks behind the [test plan](https://claude.ai/artifact/1LNjMfx6tPYb2RPMEmDLUk) runs 01 to 03. They run on 1x renders of the Figma app pages.

- `manifest.py`: where every screen sits on each app page, in both themes.
- `density_apca.py`: density hot spots. Visual weight is the APCA Lc against the local background, divided by 106. Windows are 64 px on phone and 96 px on desktop. A hot spot is a mean above 0.30 across at least one full window. Headings and hero numbers (`headings.json`) are excluded. So are needs-you blocks that meet the three guardrails (`needsyou.json`), and a screen's single primary action (`primary.json`). This is the current method.
- `pixels.py`: the run 01 meter, which used RGB distance from the ground color. It overstates density on light themes. Kept for comparison.
- `sheets.py`: review sheets with hot spots outlined.

Run: put `p-<app>.png` page renders in the folder above this one, then `python3 vqa-meter/density_apca.py <that folder>`. Structure checks (grid, spacing, type roles) run inside Figma through the Plugin API. Their rules are in the test plan.
