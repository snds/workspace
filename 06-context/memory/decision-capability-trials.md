---
type: decision
description: "3D tools enter on trial: documented claims run as probes, gain measured against a northstar row, a 30-day window in the change ledger, and an ask to Sean at the end. Sean's rule, 2026-11-10."
created: 2026-11-10
confidence: high
relations:
  builds-on: ["[[decision-vgpu-default-web-3d]]", "[[decision-visual-qa-interrupt]]"]
  relates-to: ["[[fact-device-graphics-hardware]]"]
---

## For future agent
- **TL;DR:** A 3D tool is a guess until measured. `09-tools/capability-trial.py` records whether it does
  what its documentation says and whether it moved a render measurably closer to a northstar row. When
  its window ends the change ledger runs the gate, and Sean decides on anything that failed or stayed
  unproven. Nothing is removed automatically.
- **As of:** 2026-11 · **Status:** current

## Context — what forced a choice
A survey on 2026-11-10 reviewed 229 agent-drivable 3D tools and proposed 19 to adopt and 55 to pilot
([[agentic-3d-tool-landscape]]). Sean asked for them to be wired in, with one condition, in his words:
"All usage of skills, APIs, agent tools, etc must result in a measurable improvement of realistic 3d
rendering both in real-time and pre-rendered video when measured against meeting northstar reference
criteria regardless of the project context." He asked for tooling that records how pilot items function
and whether they do what their documentation says, so a pilot that does not raise the visual bar can be
removed. He pointed at the earlier visual QA work as the model: scripts and mechanical gates, not opinion.

The registry had no status field, nothing recorded which tool a render used, and no measure compared a
render made with a tool against one made without it.

## Decision — what we chose
1. **Status in the registry.** `capability-registry.md` entries carry `status: pilot | adopted`.
2. **A trial per pick.** `02-shared-references/capability-trials.json` holds the guess, the role
   (producer, instrument, reference, fabrication), the delivery modes served, and the documented claims
   as probes a script can run.
3. **Evidence only from the tool.** `06-context/capability-trials.jsonl` is written by
   `capability-trial.py` and by nothing else. A typed row fails validation.
4. **The change ledger owns the deadline.** One change row per trial, test `check` on
   `capability-trial.py gate <id>`. The window is 30 days for a pilot and 60 for an adopted pick. The
   row is first checked at half the window: still unproven is `probation` (the gate ran and could not
   decide), and the second check, on the deadline, is the ask to Sean. `change-ledger.py` gained an
   `inconclusive` list on `check` tests for this, so "unproven" is never recorded as "regressed".
5. **Role decides the evidence.** A producer needs a measured gain on each mode it serves, from
   captures of that mode. An instrument needs a calibration against planted defects, with its metric
   command registered in its trial first. A reference needs a plate measured against a capture for a
   named northstar row, for each mode it serves. Fabrication tools (CAD, printing, electronics, building data)
   sit outside the rendering bar, and only Sean can keep them.

## Rationale — why, and what we rejected
- It reuses what exists: `vqa compare` for distance to a reference, the change ledger for guess, test,
  window and verdict, and the rule that a failed change becomes an ask.
- A gain must beat the spread of two or more baseline captures and a minimum effect, because nothing in
  the vault measured repeat-capture noise and a delta inside the noise is not a gain.
- Rejected: automatic removal. The vault's rule is that the author never grades alone and a regressed
  change is a proposal.
- Rejected: `render-qa-toolkit` `reference_match` as the judge. VERIFIED by running it on 2026-11-11
  (`qa-suite.py --only reference_match`, default config, the prove engine's calibration scene): it
  reported "Match OK" on all eight planted defects and on the noise-only variant. Its thresholds
  (SSIM 0.90 or more, RGB difference 18 or less) pass every one; the lowest SSIM among the defects
  was 0.946. Fixed the same day in [workspace PR #105](https://github.com/snds/workspace/pull/105):
  the check now reports distances and prints no verdict.
- Rejected: a vision model's opinion as evidence. It is testimony ([[measured-visual-verdicts]]).
- Rejected: a new hub skill. The how-to lives in the registry file and in the six skills that call
  these tools.

- A second agent reviewed the tool before any evidence was recorded (2026-11-11, five lenses, each
  finding challenged by another agent). It found ways to reach "holds" without evidence: the same
  capture as both baseline arms, one capture labelled as both delivery modes, a one-frame folder as
  a clip, a verdict typed over its numbers, a failing claim made manual, any command "calibrating"
  an instrument, an anti-reference row cited as a northstar. Each is now refused and has a planted
  case in the self-test.

- A second round on the fixed code (three of six lenses finished) found more: a recorded loss turned
  into a gain by capturing a worse baseline twice, a failure cleared by a no-op edit to its probe, a
  northstar row "naming" any file whose name was a word in the row, a paid key reaching checks that
  were not held, and a session-card test that would have failed in CI on 2026-11-26, the day the
  first trial rows come due. All are fixed, with planted cases. The gate-logic and document lenses
  of that round did not finish.

## Consequences — what this commits us to
- Using a pilot carries a duty: run its probes and, when it changes a render, measure the change.
- A producer can only be proven on a same-pose pair, so a project needs same-pose references for the
  northstar rows it wants tools judged against. Rows judged in the spirit of a reference cannot prove a
  tool, and the tool refuses them. The row must name the reference file and `NORTHSTAR.md` must be
  committed before the measurement, so a reference cannot be picked to fit a result.
- An instrument is unproven until someone registers its metric command in its trial, or, for a
  profiler or debugger with no number of its own, until a picture gain made with it is measured. No
  instrument has a metric command yet. Choosing one is a reviewed diff, not a command-line flag.
- **The bar measures pictures, not frame time.** A tool whose guess is about the frame budget
  (Chrome DevTools MCP, the GPU capture tools) cannot be proven on milliseconds here. It holds only
  through a picture gain made with the time it freed. Framework 12's third gate (frame budget) has
  no trial evidence path yet.
- All cloud sessions record as one device, `cloud`, so the latest cloud run decides for the cloud.
  Keeping them apart would let a pass from a container that no longer exists stand for ever.
- A baseline that got worse never becomes the new footing for a measurement. If a scene really did
  get worse, tools cannot be proven on that northstar row until it is fixed or another row is used.
- The evidence ledger is a text file. `validate` re-derives each row's verdict from the row's own
  numbers and the gate ignores rows that fail, which stops a typed verdict. It cannot stop a fully
  fabricated row. The diff review of the ledger is the last defence.
- The thresholds (primary metric `flip_mean`, noise factor 2, minimum effect 5 percent) were declared,
  not derived from a reference. They live in the `bar` block of the trial register; changing them is a
  reviewed diff.
- **The bar is blind to small local changes.** VERIFIED on 2026-11-10 with the prove engine's own
  calibration scene (`vqa calibrate --keep-images`, flip-lite backend): whole-image `flip_mean` scored
  the noise-only variant at 0.0138 and three of the eight planted defects below it (rounded-corner loss
  0.0036, one wrong corner 0.0008, banding 0.0126). `delta_e` mean missed the same three and SSIM
  missed four. A whole-image mean dilutes a defect that covers a small area. The gate stays honest in
  one direction: it measures the real spread of the baseline captures, so it never credits a gain inside
  the noise. It can still miss a real local gain. Until evidence can be scored per region (the prove
  engine's cues), compare a crop of the region the northstar row names, the same crop for every arm.
- An instrument is calibrated on the defects it claims to see (banding for a banding detector, flicker
  for a video metric), with two or more benign variants. A defect it missed stays open until a later
  calibration catches that same file.
- **`idiff` is not a judge either.** VERIFIED on 2026-11-11 by a dry run of `calibrate` with OpenImageIO
  3.2.2 on the same scene (`idiff -v -a`, RMS error; benign: the clean image and the noise-only
  variant): the noise scored 0.0102 and three of eight planted defects did not clear it (fill shift
  0.0160, one wrong corner 0.0163, banding 0.0121, against a line of 0.0204). Nothing was recorded,
  because no metric command is registered for that trial. Use OpenImageIO to read and convert images.
  Do not use its difference number as a verdict.
- **First real runs.** 2026-11-11, cloud session, no GPU: 87 of the register's 203 runnable checks ran
  and passed, across 34 trials. 112 were skipped because the tool is not installed there, and 4 were
  held because they use a key for a paid service. No trial holds yet: none has a measured gain, a
  calibration or a reference plate.
- A recorded result belongs to the probe that produced it. Editing a probe or its expectation resets
  that claim to unproven.
- A check that has never passed cannot convict a tool. The probes were written from documentation by
  agents who could not run most of the tools. On the first real runs (2026-11-10 and 11, cloud session)
  two failures out of about 100 runnable checks were both wrongly written probes, not faulty tools
  (an integer where Mitsuba wants a float; a skill-pack folder that was not declared as a need). So a
  probe that has only ever failed leaves the trial unproven with a "diagnose" ask, and only a probe
  that passed before and now passes on no device fails it.
- Removing a tool is Sean's decision. The trial moves to `retired` in the register and its evidence
  rows stay as history.
- There is still no measure of a clip against a reference clip beyond frame-by-frame comparison.
  ColorVideoVDP is the pick for that and is itself uncalibrated until someone runs its calibration.
- No skill exists for CAD, 3D printing, electronics, building models, or 3D asset generation. Those
  capabilities are registered with no skill requiring them.
