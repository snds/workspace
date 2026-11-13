### 2026-11-11 — Visual QA `visual_diff` is calibrated on planted defects and says what a quiet result means

SessionID: 2026-11-11-cloud-visual-diff-calibrated
--- SESSION BLOCK ---
Date: 2026-11-11
Machine: Cloud or remote container
Surface: Claude Code (cloud session)
Agent: Claude
Project(s): workspace tooling (19-workspace-brain)
Summary:
- **Asked:** make `visual_diff` in `03-skills/visual-qa-toolkit/` honest. Either calibrate it
  against planted defects, or relabel it so "no findings" cannot be read as "matches". Sibling of
  the `reference_match` fix ([snds/workspace#105](https://github.com/snds/workspace/pull/105)).
- **Reproduced first:** the brief's table matched exactly on the prove engine's calibration
  scene. The old rule raised 22 findings on the harmless noise frame and none on two planted
  defects (the header fill shift and the banding).
- **Chose: calibrate.** New script `scripts/calibrate_visual_diff.py` renders the engine's scene
  and fails when a planted defect yields no diff region or a noise frame yields one. It runs every
  shipped config, takes `--config` for a project config, and runs in CI
  (`validator-fixtures.yml`, new job `visual-diff-calibration`).
- **The rule now has two tests that share one threshold.** Local average: a blurred average of a
  color channel moves by more than the threshold. Single pixel: a pixel moves by more than the
  threshold and by more than half the local contrast. Anti-aliasing passes neither.
- **Why two tests (the lesson):** a first rule with only the single-pixel test passed the scene
  with no misses and no false fires. On a real browser page it then missed a page-wide text
  color change (`#333` to `#555`) that the old rule had caught. The scene has no text. The
  local-average test closes that. Each test now has a planted case that only it catches, so
  neither can be removed unnoticed. Recorded as claim 7 in
  `08-knowledge/cross-domain/measured-visual-verdicts.md`.
- **Measured after the change:** all eight planted defects listed and four noise frames quiet,
  under all three shipped configs. On the real page (24 planted design changes): 19 listed, where
  the old rule listed 13. The five not listed are all under the stated floor: a 5-level card
  tint, a 3-level page background change, a card radius going 8 px to 4 px, a faint shadow, and
  small text changing by 8 levels.
- **Config keys:** `ssim_threshold` retired (global SSIM stays as a number; a config that still
  sets it gets a low-severity note). `pixel_diff_threshold` now means levels on the worst color
  channel, and its shipped values dropped (default 25 to 8, centric 20 to 6, legion 30 to 10).
  New keys `edge_tolerance` and `local_average_px`.
- **Behavior change to know:** every listed region is now high severity, so a suite run with a
  reference exits 1 when any region is listed. Before, severity came from local SSIM, which reads
  a flat color shift as about 1.0. Exit 0 means no region above the floor, not "matches". The
  report summary says so on every run and points to `vqa prove`.
- **Docs:** `SKILL.md` (description, check table, new calibration section, exit codes, honest
  limits, file layout) and `README.md` (check table, calibration section with one evidence image,
  exit codes, limits).
- **Open for Sean:** `min_region_area` (200 by default) was a noise filter for the old rule. The
  noise frames now produce zero pixels at any area, so it could drop. At 100 the 8 px to 4 px
  radius change is listed. I left it alone: one page is not a basis for a shipped value.
- **Found beside it, not changed:** `state_comparison` also rests on pairwise SSIM and has no
  calibration. Four other skills describe `visual_diff` as "SSIM + pixel diff" in one-line tables
  (`lead-visual-qa`, `visual-qa-ui-design`, `visual-qa-usability`, `visual-qa-type`). The Omni
  context file points at `02-skills/visual-qa-toolkit/`, a path that no longer exists.
--- END BLOCK ---
