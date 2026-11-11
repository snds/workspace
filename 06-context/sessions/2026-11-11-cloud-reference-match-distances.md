### 2026-11-11 — Render QA `reference_match` stops printing "Match OK": it reports distances only

SessionID: 2026-11-11-cloud-reference-match-distances
--- SESSION BLOCK ---
Date: 2026-11-11
Machine: Cloud or remote container
Surface: Claude Code (cloud session)
Agent: Claude
Project(s): workspace tooling (19-workspace-brain), 13-legion (read only)
Summary:
- **Asked:** make `reference_match` in `03-skills/render-qa-toolkit/` honest. Either calibrate it
  against planted defects, or stop it printing a pass or fail verdict.
- **Reproduced first:** on the prove engine's calibration scene, the unchanged check printed
  "Match OK" for the clean frame, the noise-only frame and all eight planted defects. The numbers
  matched the brief (for example blowout SSIM 0.964, RGB MAD 7.75). `vqa.py calibrate` passed
  63 of 63 cases in the same container, so `vqa prove` catches all eight.
- **Chose: relabel, not calibrate.** The check keeps its numbers and its three diff images. It no
  longer prints a verdict. One info line says "Distances only, no verdict" and points to
  `vqa prove`. The two verdict thresholds (`ssim_threshold`, `rgb_mad_threshold`) are gone from the
  script and from both shipped configs. A config that still sets one gets a low-severity note.
- **Behaviour change to know:** a frame far from its reference no longer makes the suite exit 1.
  Before, SSIM under 0.8 raised a high finding. Now exit 0 from this check means "measured", not
  "matches". A size mismatch is still critical (exit 2), because nothing could be measured.
- **Why not calibrate (my reasoning, for Sean to overrule):** a probe showed a region rule does
  separate the fixture (worst-channel difference, opened by 3 px, largest blob: 0 px for noise, 83
  to 28,000 px for the eight defects). That fixture is flat UI with one-pixel edge noise. A render
  against a northstar is never pixel-aligned, so the same rule would fail every real Legion
  comparison, and its false-fire rate on GPU noise is unmeasured. That would be a second verdict
  engine beside `vqa prove`, trusted on evidence that does not transfer.
- **Docs:** `SKILL.md` (description, gate A row, check table, config note, exit codes, honest
  limits) and `README.md` now say the same thing.
- **Checks:** `nightly.py --phases rebuild` passed (registry hash only). `workspace-harness.py`:
  54 of 57 quality gates passed, all connection checks passed, token budgets inside their
  ceilings. The 3 red gates are the known git 2.43 < 2.54 container limit (`git_lanes.py`,
  `profile_resolve.py`, `test_stub_ancestor_chain`), the same as on `main`.
- **Found beside it, not changed:** `visual_diff` in `03-skills/visual-qa-toolkit/` has the same
  kind of blind spot on the same scene. It raised 22 findings on the harmless noise frame and none
  on two planted defects (the header colour shift and the banding).
- **Next (Sean's call):** Legion's `NORTHSTAR.md` and `docs/render-acceptance-harness.md` still
  describe `reference_match` as the step that signs a match. They should name `vqa prove` for the
  verdict.
--- END BLOCK ---
