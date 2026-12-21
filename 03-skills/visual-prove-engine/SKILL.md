---
name: visual-prove-engine
description: >
  Deterministic visual measurement engine that makes visual verdicts falsifiable.
  Use when a visual claim needs proof instead of narrative: proving a build against
  a reference contract (cuespec), ranking candidate builds by closeness to a
  northstar, detecting stutter/flicker/teleport in frame sequences, verifying an
  interaction actually changed pixels, tracking build-over-build improvement with
  regression rollback, or checking the engine's own detectors against planted
  defects. A cue passes only if an instrumented
  probe measured it; agent or human declarations are recorded as attestations and
  never count toward a Matches verdict. Structure-independent: judges pixels, not
  DOM or code claims. Do NOT use for heuristic/experiential critique
  (lead-visual-qa), single-metric screenshot audits (visual-qa-toolkit), or
  photoreal render judgment (render-qa-toolkit).
aliases:
  - visual-prove-engine
  - vqa-engine
  - prove-engine
metadata:
  synapse.triggers: "prove this build, cuespec, measured verdict, visual prove, rank builds, improvement ledger, visual trajectory, jank check, frame sequence analysis, action-effect, planted defects, visual calibration, self-critical visual, vqa capture, capture this url, write capture manifest, assistance off, does the screenshot really match, rank these builds, visual improvement loop, the code says it renders but does it"
  synapse.tier: "cross-cutting"
  synapse.domain: "quality"
  synapse.hub: "lead-visual-qa"
  synapse.related: "visual-qa-toolkit, render-qa-toolkit, native-visual-eval, interactive-capture-eval, visual-reference-replication, reference-video-review, play-prove, gd-generation-tooling, close-out"
  synapse.requires: "python-imaging, ffmpeg, nvidia-flip, dreamsim, gltf-validator, tesseract, geometric-foundation-model, playwright"
  synapse.spec_version: "3.0"
---

# Visual Prove Engine

One CLI (`vqa.py`) that turns "looks right to me" into a measured, reproducible,
regression-guarded verdict. Built because per-project prove scripts kept declaring
`pass: True` from code inspection while the pixels disagreed (the LCARS silhouette
chip was claimed present in a passing cue matrix; this engine measured 0.0 percent
foreground in that zone and the crop confirmed pure black).

The core split: **the cuespec is data; the runner is tested code.** Cue targets are
authored once from the reference, then every build is measured against them by the
same probes the calibration suite validates.

## Verdict vocabulary (non-negotiable)

- **measured pass/fail**: an instrumented probe sampled build pixels and compared
  against the contract. Only these count toward the verdict.
- **attested**: a human or code-level claim (text identity without OCR, "emitted via
  Scene IR"). Recorded, displayed, never counted as proof.
- **matches / partial / fail**: computed from measured cues + coverage, never declared.
- Capture provenance is part of the verdict: no `*.capture.json` manifest means the
  report says `unverified` even when all cues pass.

## Subcommands

| Command | What it does |
|---|---|
| `vqa doctor` | Dependency + degradation report (numpy/Pillow required; scipy/OpenCV accelerate; ffmpeg only for `--video`; FLIP/DreamSim/OCR/glTF/VGGT degrade honestly; Playwright only for `capture`) |
| `vqa capture URL -o PNG` | Project-agnostic screenshot + sibling `*.capture.json`. Viewport/DPR/reduced-motion/`--assistance`; `--theme light\|dark` emulates the color scheme and records it, `--app`/`--build` record what was captured. `--steps` (JSON or `@file`) reaches a state before the shot — `hover`, `focus` (keyboard modality, so `:focus-visible` matches), `press` (mouse held: active), `click`, `type`+`text`, `key`, `scroll`, `wait`, `wait_for` — and `--state-id`/`--state-kind` record it; `--freeze` pauses every animation at its start and stops transitions and the caret; with `--state-kind intermediate` it instead lets the steps start a transition (end them with a `wait`) and pauses it where it stands. The manifest carries the PNG's `image_sha256`, so a manifest copied beside another image is unverified. A blank (flat) capture is never verified, and neither is an error page (a missing graphics adapter on any page): the manifest's `page` records the HTTP status, uncaught page errors (a warning) and any error text a short page shows instead of the app (such as "WebGPU is not supported"). `--full-page` records `full_page`, so the verifier wants the viewport's width and at least its height. `VQA_CAPTURE_CHROMIUM` points at a Chromium when Playwright's own is missing. Backends: Python Playwright, else cwd `node_modules`. `--self-test` writes a fixture manifest with no browser |
| `vqa evidence DIR PNG...` | Assemble a harness run's evidence folder (Synapse `visual-qa.literal`): the first PNG becomes `capture.png`, its manifest plus app, build, the capture matrix and supported widths becomes `capture.json`, `--cuespec` is copied in as `cuespec.json`, `--reference` as `reference.png` (with its manifest) for c4, every capture goes to `matrix/`. Refuses a capture with no theme or a run with no app or build |
| `vqa verify-capture IMG` | Validate a capture manifest (viewport, DPR, freeze state). Missing `renderer` / `rng_frozen` is a **warning**, not unverified |
| `vqa perceive IMG` | Structure-independent inventory: regions, shapes, palette, background, plus ledger failure-mode detectors (banding, blowout, illegal shapes) |
| `vqa census IMG...` | Composition census: what a screen is made of, as numbers (chromatic share, hue families, distinct colours, tone levels, density, empty space, balance, mass concentration, edge alignment; corner radii are advisory). `--profile-from -o P.json` builds a family profile from exemplar screens; `--against P.json` checks a screen against it (exit 0 within, 1 outside, each finding carries a plain fix); `--litmus M.json` runs a profile on real screens and planted copies (exit 0 holds, 1 fails, 2 unknown, which includes nothing ran); `--self-test` plants defects on a synthetic scene. Three layers: **composition** on a copy scaled to 1280 wide; **detail** on source pixels, never scaled (commonest thin stroke and small gap, how consistent each is, edge crispness, fill cleanliness); **relations** on source pixels (`scripts/relations.py`: how content fits its container, how edges line up with close neighbours and how many nearly do, whether neighbours share a size and a gap, how a run of text sits beside a shape). `--layers` picks which to check. Measures coherence with a family, never beauty, and never asks a model. Prove answers "does this match that reference"; census answers "is this composed like its family" |
| `vqa check [--image PNG]... [--svg-source SVG]... [--profile P.json]` | **The one entry point for a design artefact.** Runs `accents`, `balance`, `field` and `rhythm` on each image, `census --against` when a profile is given, and the `pathcheck` closing guard on each source SVG. Every finding has one shape: check, rule, where, found, expected, fix. It also lists what it did not check. Exit 0 clear, 1 findings, 2 when nothing could be checked. `--self-test` runs all 71 planted and clean cases of census, accents, pathcheck, balance, rhythm and field. Registered in `09-tools/close-out-dispatch.py` for the `figma`, `ds` and `redesign` hubs; its cases are in this skill's intent lock |
| `vqa balance IMG... [--region x0,y0,x1,y1]` | Where the visual weight sits and where nothing sits. Weight is how far a pixel stands off the ground colour, summed. Reports the lean of the whole image, rows that lean or stop short of their block's width, and empty areas closed in by content on three sides or more. It cuts content into blocks along empty gaps and sets a joining frame aside first; that cut is best effort, so use `--region` to judge one block by itself. Thresholds sit just outside the spread of 26 reference screens (17 of them clear). Exit 0 clear, 1 look. A pointer, not a verdict: a display that marks a fault on one side is lopsided on purpose. It weighs ink, so it cannot see rhythm or the scale of detail; the principles and the checks still open are in `08-knowledge/design/visual-balance-and-reference-use.md`. `--self-test` |
| `vqa field IMG... [--region x0,y0,x1,y1] [--profile P.json]` | **Read this one first.** The surface as a field, with no knowledge of how it was built. Two maps over the frame: weight (how far a cell stands off the ground) and grain (how much edge it holds). Reports overall density, local density, grain for weight, evenness of each, equilibrium, and how alike the halves are in weight and in grain. One finding of its own, `field/mirror-grain`: halves alike in weight and unlike in grain. With a profile that carries `field_bands` it also reports `field/outside-family` per measure. `--region` reads one area as its own frame. Exit 0 clear, 1 look. Numbers describe; they are not targets. `--self-test` |
| `vqa rhythm IMG...` | A narrow detector; `vqa field` states the same faults at the level of the surface. Two faults a weight measure cannot see. **Pair breaks:** two stacks of solid blocks side by side each carry breaks, and the breaks do not line up. **Mark sizes:** a small mark on a plain field appears in one colour and shape at two sizes that are close but not equal, which is what scaling a part does to the marks it carries. Blocks and marks are found as flat-colour regions; shapes inside a busy drawing are left alone. On 26 reference screens 18 are clear. Exit 0 clear, 1 look, 2 unknown. A pointer: a size ladder or an uneven pair chosen on purpose is fair. `--self-test` |
| `vqa accents IMG...` | Finds a blank block of accent colour laid over fine structure: far larger than that accent's usual patch, nothing drawn inside it, fine detail on every side. That is what colour added to raise an accent share looks like. An accent is found by measurement (a hue family under 12% of the screen), so no system is named. Exit 0 clear, 1 look, 2 unknown. A pointer, not a verdict: it says where to look and to ask what the colour is attached to. `--self-test` |
| `vqa pathcheck FILE.svg` / `--d PATHDATA` | Guards one construction mistake: closing an open source path so it can be filled, which draws a line that was never in the drawing. `--mode closing` (default) reads source paths and says, for each open one, `safe to close` or `do not close`. `--mode built` flags any long straight run that stands out in a finished path; on real artwork it fires often (4,313 of 35,655 paths in one reference file), so use it to look and never to fail. `--self-test` |
| `vqa prove BUILD CUESPEC` | Run a cuespec, emit `*.prove.json` + `*.prove.md` with measured/attested split, altitude coverage, uncued residuals |
| `vqa compare REF BUILD...` | Register (phase correlation), SSIM + FLIP + delta-E maps, rank candidates by closeness |
| `vqa motion --frames DIR\|--video F` | Duplicate/stutter, flicker, trajectory smoothness, optional labeled tracks (NCC floor) + input-to-photon |
| `vqa interact SPEC` | Action-effect verification. Optional critic cannot override a pixel fail |
| `vqa mesh ASSET` | glTF/GLB audit; fail closed on Error. Prefers gltf-validator; stdlib parser otherwise |
| `vqa geometry IMG IMG...` | Geometric consistency across ≥2 pinned views. A single still is not a 3D pass |
| `vqa judge SPEC` | Cross-model VLM Spirit/Intent protocol (two families, A/B swap, discard inconsistent). Never Literal |
| `vqa score --ledger L --from PROVE` | Append run to improvement ledger; movement = improved/regressed/flat; `--enforce` exits non-zero on regression (rollback gate) |
| `vqa planted REF CUESPEC` | The harness's c4 (`vqa.planted-defect`): the reference must pass its own cuespec (any failing cue is a false fire), then three fresh copies each get 2-4 defects (shift, colour cast, delete, soften) on label-like regions, and each defect must be covered by a failing cue. A miss names the box no cue looked at: that is the coverage gap to cue. Defects are drawn fresh at gate time and listed only after the verdict. Exit 2 when the reference has too few label-like regions to hide them. SSIM reads brightness only, so a cuespec that covers its reference pairs it with a colour probe (`flip_region`) |
| `vqa review-captures STATES` | `visual-qa.review`'s c7 (`vqa.review-captures`, D154): every capture `states.json` lists is present beside it and verifies, matches the state's viewport and density, and no intermediate state is the same image as its triggered or default one. Plain lines only; `--json` adds the report (`vqa planted` too) |
| `vqa calibrate` | Self-test: synthesizes a scene with planted defects + known-good variants, requires every detector to catch every defect with zero false fires |

## Census profiles and litmus files

A **profile** (`census-profile/1`) is a set of bands. Built from exemplars, each band is the
exemplars' range plus a tolerance. Written by hand from a stated direction (`"source": "direction"`),
it carries only what the direction states; a missing key is not checked and is listed as such in
the result's `checked` field.

A **litmus** (`census-litmus/1`) keeps a profile honest. It names clean screens that must sit
within, planted copies (`hue_rotate`, `desaturate`, `light_ground`) that must be caught by a named
rule, detail plants (`soften`, `grain`), a control (`half_size`: composition holds, detail is lost),
and screens from other families that must sit outside. A case may name `layers` to check one layer. Image
paths are relative to the manifest; `$VQA_TRIAL` may point at machine-local captures, and those
cases are marked `optional`.

First two: `07-projects/20-lcars-generative-interface/docs/construction/S-SYS47-01.census-litmus.json`
(known answer) and `litmus/legion-direction.census-litmus.json` beside this file (stated direction; it lives here because the vault tracks only the Legion baton).

A profile holds an aesthetic envelope. It must never turn a reference's arbitrary choice into a
requirement, and it says nothing about what a colour means: that is a design decision recorded
elsewhere. Build profiles from independent designs only: one file per design, cropped to the screen.

**Relations know no design system.** The module sees elements, containers and neighbours, never
bars, pills or headers. A container is read at its local thickness where the content sits, so an
L-shaped or stepped shape is measured at the arm in use. Geometric and optical readings are
reported side by side. Judgement is by consistency: a median says where a family puts things, a
spread says how faithfully, so an offset used everywhere reads as intent and one used once as
error. Relations are sharp against one reference and loose across a family of different layouts,
so a multi-exemplar profile records relation bands but checks composition and detail by default
(`default_layers`). Plant for real images: `band_shift`.

Not measured yet: optical corrections beyond ink weight (overshoot of round shapes, gaps judged
by the space the eye sees), rotated text, and relations inside photographs or soft captures.

Limits, measured 2026-11-09: the census sees composition-level change. It does not see a small
layout shift (that is `prove`). A layered page ground reads as one large region on app screens.
One exemplar gives a band of tolerance only, so a profile needs several composed screens before
its bands mean much.

**Sandbox note.** Inside the Claude Code command sandbox the OCR engine cannot run, so two
calibration cases error (63 of 65) and `intent-gate.py check` reads FAIL for this tool. Outside the
sandbox both pass: 65 of 65 calibration cases, and the lock holds at 104 cases. Run those two
commands outside the sandbox before trusting a red result.

## The reliability contract

Trust in the engine is itself measured, not asserted:

1. `vqa calibrate` plants defects with known ground truth (color drift, layout shift,
   radius loss, single-corner card, banding, missing/extra regions, gutter drift,
   dropped frames, teleport, flicker, dead control, side effect) alongside clean and
   noise-only variants. Every detector must catch every planted defect and must not
   fire on the clean variants. Exit is non-zero otherwise. Run it after any engine change.
2. Cue thresholds are derived from reference measurements (scout the reference with
   the same probes), never from what a build happens to produce. Record the
   derivation in the cuespec `_provenance` field.
3. The ledger reports `newly_failing` cues even when the aggregate score improved,
   so an improvement claim cannot hide a localized regression.

Close-out: a measured Matches on **cued** classes is usable QA — do not page Sean
for those classes. Uncued residuals, failed `vqa calibrate`, or attested-only cues
are unusable rigor → interrupt ([[close-out]]).

## Improvement loop (the reliable path from worse to better)

```
1. scout reference  ->  author S-XXX.cuespec.json (targets from measured reality)
2. vqa capture URL -o build.png --assistance off
3. vqa prove build cuespec        -> measured verdict + failing cues with margins
4. fix the worst-margin cue only  -> smallest change that moves a measurement
5. vqa prove + vqa score --ledger -> movement recorded; --enforce blocks regression
6. repeat until matches; ledger.md is the proof artifact
```

**Isolation.** A docs or catalog prove that only passes with extra rails on (chunks, lint autofix, MCP wizards, extra skills) has not proved the docs. Record `--assistance off` on the capture and `_provenance.assistance: "off"` on the cuespec. The report names a mismatch; it does not invent a pass. See [[agent-output-rails]].

**Not project-gated.** Pack wrappers may pass a URL and output path. They must not reimplement the manifest or the prove runner. Per-project `prove_*.py` scripts with `pass: True` are the failure mode this engine replaced.

Worked example on real project data: `07-projects/20-lcars-generative-interface/docs/construction/S-SYS47-01.cuespec.json`
(19 cues, 16 measured / 3 attested). Build v2 scored 0.50 (8/16), v3 scored 0.81
(13/16, movement improved, 7 newly passing, 2 newly failing flagged). Ranking agreed
with human judgment on v2 vs v3, and prove refuted one false "pass" from the manual
cue matrix (silhouette chip). Ledger: `S-SYS47-01.ledger.md` in the same directory.
Then v4 passed 16/16 while a person could see a missing left rail, mid band, navy sweep
and timestamp: the four named residuals. Cuespec v2 (2026-10-25, 37 cues, 34 measured with OCR)
cues them from the reference, and v4 drops to 0.53 (18/34).

**Scouting an SSIM floor.** The reference against itself always scores 1.0, so a floor
comes from changed copies of it. Score benign changes (DPR-1 resample, 1–2 px offset,
blur r=1) and planted ones (8 px shift, blur r=4, 3% scale). Set the floor under the
worst benign score and above every planted one, and record the numbers in `_provenance`
(SYS47 cue 12: 0.80). Removing an element barely moves region SSIM, so cue missing parts
with targeted probes, not a lower floor.

**OCR.** `ocr_text` inverts light-on-dark crops, enlarges, binarizes and pads before
tesseract (`psm`, default 6). Raw, condensed UI text in a tight crop read as empty.

**Harness runs.** The Synapse gate decides `vqa.literal-diff` and `vqa.planted-defect` through `vqa.tool.json` once Sean trusts the tool at its hash. The hash covers every file in this folder except Markdown and caches (Synapse, 2026-10-26; before that it covered only `vqa.tool.json` and `vqa.py`, so an edit under `scripts/` kept the trust), so any edit to code here untrusts it. Capture each theme and the narrowest and widest widths with `--theme`, then `vqa evidence`. A bad cuespec, unreadable input or an engine crash exits 2 (the gate reads unknown, never fail), and a failed prove ends with one plain line naming the failing cues, which the gate shows. `--strict` also fails a `matches` whose cuespec names `uncued_residuals`: those zones were never checked, so "every region matches" doesn't hold (X1-v4, 2026-10-25). Cue the zone, or have the owner sign off its exclusion (c5). Trial: [visual-qa-trial](../../07-projects/26-synapse/visual-qa-trial.md).

**Cue fields for mixed surfaces (2026-10-27).** A rect cue may name its own `background`: a hex, or `"ring"` for the median colour just outside the rect. Use it where light and dark sit side by side; otherwise one background holds for the whole image. A px target with `at_height` scales by height on both axes (a capture scales uniformly); add `at_width` to scale horizontal lengths by width instead. Before this fix, a horizontal target scaled by width over height.

## Blind planted defects on real captures (`plant.py`)

`vqa calibrate` proves the detectors on synthetic scenes, and `vqa planted` decides c4 on each run's reference. `plant.py` asks the question for a person: no one, the agent included, knows what was planted until Sean opens the seal after the gate. It sits beside `vqa.py` and never decides a check on its own; it's in the engine's folder, so an edit to it untrusts the engine like any other.

| Command | Who runs it | What it does |
|---|---|---|
| `plant.py keys` | Sean, once, at his own terminal | Makes `~/.config/snds-workspace/vqa-plant.cert.pem` (anyone may read) and `~/.config/snds-workspace/control/vqa-plant.key.pem` (agent sandboxes deny reads under `control/`) |
| `plant.py prepare REPO OUT` | Anyone, the agent included | Resolves the surface from the repo (GitHub Pages from `origin` plus a `deploy-pages` workflow, or `--url`), captures `reference.png` from the repo's own `node_modules` Playwright, copies it to `build.png` with 2-4 defects (shift 3-4 px, colour cast, delete, soften) on UI-like regions, and seals the list to the certificate as `planted.sealed`. The seed comes from `secrets` and is never written. Output never names a defect or its count |
| `plant.py reveal EVIDENCE --sealed F` | Sean, after the gate | Opens the seal, checks `capture.png` is the sealed build, re-runs the evidence cuespec, and scores each defect caught (a failing cue's rect overlaps it) or missed, plus false fires. Writes `planted-reveal.json` and `.md`; exit 1 on any miss or false fire |
| `plant.py seal-file PATH --out F` | Anyone | Seals any file to the certificate: an owner's held-out notes (a trial's answer key), so a review agent that reads the workspace can't see them |
| `plant.py open-file F` | Sean, at his own terminal | Prints a sealed file |

What the seal guards is the ground truth. It can't stop someone with both images from diffing them; "scout from the reference only" still carries that. A missed defect becomes a planted case in `vqa calibrate`, then a detector fix.

## Honest degradation

Core probes run on numpy + Pillow alone. SciPy/OpenCV accelerate connected-components
when present (identical results, faster). `--video` needs ffmpeg; without it, supply
`--frames`. FLIP prefers `flip_evaluator` and otherwise uses flip-lite. DreamSim, OCR,
gltf-validator, and VGGT are optional: missing backends skip optional cues or error
required ones — never a silent pass. `vqa doctor` reports the active tier; reports
embed it so a verdict can never silently depend on an absent tool.

## Metric altitudes (measured, 2026-08-28)

A cue names an altitude (`A`–`G`); the prove summary lists which altitudes were in
the contract. Literal UI defaults to **A**. A `matches` at A is not coverage of B–G.
Field map: [[perception-critique-stack]].

| Alt | Question | Surface |
|---|---|---|
| A Pixel | this hex / gutter / count / crop | existing probes + `ocr_text` |
| B HVS | would a human see a difference | `flip_region`, `vqa compare` FLIP |
| C Mid-level | same layout / pose / object | `dreamsim_region` (optional), `saliency_region` |
| D Aesthetic | good without a twin | `vqa judge` (Spirit/Intent only; never Literal) |
| E Geometry/3D | shape / asset valid | `vqa mesh`, `geometric_consistency` (≥2 views) |
| F Process | did the action cause the change | `vqa interact` (+ optional critic; pixel gate wins) |
| G Feel/sim | does it play / feel | `vqa motion` tracks + photon; sibling [[play-prove]] |

Do not: replace this engine with a VLM; use CLIP-IQA as a 3D done-metric; treat a
16/16 cuespec as covering named `uncued_residuals`; fake a 3D pass from one still.

## Related
- hub → [[lead-visual-qa]]
- peer ↔ [[visual-qa-toolkit]] · [[render-qa-toolkit]] · [[native-visual-eval]] · [[interactive-capture-eval]] · [[visual-reference-replication]] · [[reference-video-review]] · [[play-prove]]
- peer ↔ [[gd-generation-tooling]]
