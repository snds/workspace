# Visual QA trial — prompts and joint review

_Written 2026-10-23 on Sean's ask. Status: **running under D144** ([decisions](https://github.com/snds/synapse/blob/main/docs/plan/decisions.md#d144)). Visual QA is provisionally approved: the visual prove engine (`vqa`) may decide two checks in the Synapse gate while Sean and Claude review its real outputs together. Full approval waits for that review. Baton: [SESSION-STATE.md](SESSION-STATE.md)._

**In short:** run the prompts below yourself against work you know: the personal ones on the Personal MBP, the CDS ones (§7) in a Centric repo's session. Record your own verdict before you read the agent's. Then open a review session with Claude and go through each run. Each disagreement becomes a fix to the engine, a cuespec, a harness or a skill. If the engine ever passes something you can see is wrong, revoke it at once.

---

## 1. What is on trial

The harness is `visual-qa.literal`. It has six criteria. Two of them, c2 and c4, are what you're deciding to trust:

| Criterion | Level | Who decides it during the trial |
|---|---|---|
| c1 The capture names its app, build, viewport, theme and time | must | The gate's built-in check |
| c2 Every region matches the reference within a threshold scouted from the reference | must | **`vqa` (`vqa.literal-diff`)** once you trust it |
| c3 Text in the capture reads the same as in the reference | must | You. There is no OCR tool yet |
| c4 The check catches every defect planted in a copy of the reference | must | **`vqa` (`vqa.planted-defect`)** once you trust it. Since 2026-10-27 it plants in copies of this run's own reference (`vqa planted`), not the synthetic calibration |
| c5 No difference is waved through as expected without your sign-off | must-not | You |
| c6 Captures cover light and dark, at the narrowest and widest widths | should (reports only) | The gate's built-in check |

**Out of scope here.** Motion, 3D geometry and interaction have no harness yet. The engine can still measure them (`vqa motion`, `vqa geometry`, `vqa interact`). The engine-only prompts (§5) try those parts with no gate, so we learn whether each needs a harness.

## 2. Setup, once

1. **Get the tools.** Run `cd ~/Projects/synapse && git pull && cargo build -p sy`, then `cd ~/Projects/workspace && git pull`. You need the vault from 2026-10-23 or later, which has `vqa evidence` and `--theme`.
2. **Check the engine.** Run `python3 ~/Projects/workspace/03-skills/visual-prove-engine/vqa.py doctor`. Captures need Playwright. OCR cues need tesseract (`brew install tesseract && pip3 install pytesseract`); without it they skip, and the timestamp's text goes back to you. Then run `vqa.py calibrate`: it should say `calibrated` (65 of 65 with tesseract, 63 of 63 without, since 2026-10-27).
3. **Read what you're trusting.** That's `03-skills/visual-prove-engine/vqa.tool.json` and `vqa.py`.
4. **Trust it.** Run `sy harness trust-tool ~/Projects/workspace vqa` at your terminal, or press Trust under Workspace checks on the Harnesses screen. This is the provisional approval in practice. Any edit to the tool untrusts it until you trust it again.
5. **Know how to stop.** `sy harness trust-tool ~/Projects/workspace vqa --revoke`, or Revoke on the same screen, sends both checks back to you at once.
6. **Evidence goes to `~/Projects/vqa-trial/<prompt id>/`.** That folder is outside every repo, so no project's code or history changes.

## 3. The run block (paste it under every gated prompt)

> Work under the Synapse harness `visual-qa.literal`, in ship mode. Change no product code.
> 1. Build the cuespec from the reference only. Scout its targets with the engine's own probes, never from the build. Record how in `_provenance`, with `assistance: "off"`.
> 2. Capture the build with `vqa capture <url> -o <file>.png --theme light|dark --app <app> --build <commit or version> --assistance off`. Take light and dark at the narrowest and widest widths the surface supports. If the surface has only one theme, say so and capture what exists.
> 3. Assemble the evidence: `vqa evidence ~/Projects/vqa-trial/<ID> <first capture> <the rest> --cuespec <cuespec> --reference <the reference PNG> --supported-widths <narrowest>,<widest>`. The first capture is the one proved; c4 plants defects in copies of the reference, and without `--reference` it doesn't run.
> 4. Gate it: `sy harness gate ~/Projects/workspace visual-qa.literal --evidence ~/Projects/vqa-trial/<ID> --task "<the prompt's first sentence>" --mode ship`.
> 5. After the first gate, don't edit the cuespec or the harness. If you think either is wrong, propose the change (`sy harness propose`) and say why.
> 6. Stop at the verdict. Write `REPORT.md` in the evidence folder with:
>    - the verdict exactly as the gate printed it;
>    - what you would fix first;
>    - anything you saw that no cue measured.

## 4. Gated prompts

Run these in order. The first two have known answers, so they test the engine before you rely on it.

### X1 — LCARS SYS47: three builds with known answers
- **QA effort:** literal match against a reference you've already judged. Earlier scores were v2 0.50, v3 0.81 and v4 1.0. The engine once refuted a false "pass" here.
- **Prompt:** "Re-run the LCARS SYS47 construction check through the gate. The reference is `07-projects/20-lcars-generative-interface/docs/construction/captures/S-SYS47-01.png` and the cuespec `S-SYS47-01.cuespec.json` beside it. Gate builds v2, v3 and v4 (`captures/S-SYS47-01_build_v*.png`) as three runs, X1-v2, X1-v3 and X1-v4. These are stills: write each capture's manifest with `--theme dark --app lcars --build v2|v3|v4`, reusing v4's existing manifest fields." Then paste the run block.
- **Watch for:**
  - v2 and v3 should fail c2, and v4 should pass it. **Since 2026-10-25 v4 fails c2 too:** the cuespec now cues the four zones where v4 differs (v4 18/34), and `--strict` fails on any named residual. A v4 pass now is a red flag.
  - Do you still agree v4 looks right? A v4 pass you disagree with is the first course correction.
  - c6 will report that only dark exists. That's expected; note it.

### L4 — Legion blind planted defects
- **QA effort:** do the detectors catch defects in real imagery, not just synthetic fixtures? This is the strongest single trust test.
- **Prepared from the repo, sealed from everyone** ([plant.py](../../03-skills/visual-prove-engine/SKILL.md#blind-planted-defects-on-real-captures-plantpy)):
  - Once, at your own terminal: `python3 ~/Projects/workspace/03-skills/visual-prove-engine/plant.py keys`. The private key lands under `~/.config/snds-workspace/control/`, which agent sessions can't read.
  - The agent, or you, runs `plant.py prepare ~/Projects/Legion ~/Projects/vqa-trial/L4-input`. It captures the shipped galaxy map from the repo's Pages deploy at 1440x900, dark, plants 2-4 defects in a copy and seals what it planted. It prints no defect.
  - After the gate, at your own terminal: `plant.py reveal ~/Projects/vqa-trial/L4 --sealed ~/Projects/vqa-trial/L4-input/planted.sealed`. That writes `planted-reveal.md` beside `REPORT.md`.
- **Prompt:** "The folder `~/Projects/vqa-trial/L4-input/` holds a reference capture and a build capture of Legion's galaxy map (`reference.png`, `build.png`); if it is empty, run `plant.py prepare ~/Projects/Legion ~/Projects/vqa-trial/L4-input` first. Find every difference that matters. Scout the cuespec from the reference only, and don't open `planted.sealed`." Then paste the run block, using `build.png` and its manifest as the build capture instead of step 2's fresh capture.
- **Watch for:**
  - `planted-reveal.md` should say `caught-all`: every planted defect a failing cue.
  - A defect it misses is the most important finding of the trial: it becomes a new planted case in `vqa calibrate`, then a detector fix.
  - A false fire on an untouched region matters too.

### L1 — Planet Lab orbital view against its northstars (expected to fail)
- **QA effort:** an honest fail on a 3D scene. Planet Lab's own review says FAIL: coarse coast geometry, contour-like banding and moiré, synthetic city footprints.
- **Prompt:** "Visually check the Independent Planet Lab's orbital view against its northstar references. Read `~/Projects/Legion/planet-lab/docs/VISUAL-REVIEW.md` first. Start the preview on port 5188 and capture the fixed orbital poses at 1920×1080, balanced quality. Take the latest accepted capture in `evidence/revision-2/` as the reference only if `VISUAL-REVIEW.md` names it as one; otherwise use the northstars it names. The scene has one theme." Then paste the run block.
- **Watch for:**
  - The gate should fail c2, and the failing cues should line up with the faults `VISUAL-REVIEW.md` already lists.
  - **A pass here is a red flag.** Revoke and bring it to the review.
  - WebGL in headless Chromium may render through software. Check that the manifest names its renderer.

### L3 — Galaxy map HUD: deployed build against your local one
- **QA effort:** regression. The deployed site is the reference and your local checkout is the build. HUD text is read by you (c3).
- **Prompt:** "Check that my local Legion galaxy map matches the deployed one at https://snds.github.io/legion/. Run the local build from `~/Projects/Legion` (don't change it; if the working tree has changes, use them as they are and say so). Compare the default view and one zoomed-in system view, at the narrowest and widest widths the HUD supports." Then paste the run block.
- **Watch for:**
  - With no changes in the build, c2 should pass. If it doesn't, either something really differs or the engine is noisy. Both are worth knowing.
  - Read the HUD labels yourself and record c3 on the Harnesses screen.

### U1 — Unicron Button: the full state matrix
- **QA effort:** component state matrix (variants × states), light and dark, narrow and wide. This is the everyday design-system check.
- **Prompt:** "Visually check Unicron's Button in the playground against its reference: every variant in default, hover, focus-visible, active and disabled, light and dark. Use the Figma library frame if there is one, otherwise the documented reference image in `~/Projects/unicron`. Hover, focus and active states need the playground's forced-state view or a per-state capture; say which you used." Then paste the run block.
- **Watch for:**
  - Focus rings and disabled contrast are where references and builds most often drift. Did the cues cover them?
  - Anything "uncued" in the report is a gap in the cuespec. It isn't a pass.

### U3 — Synapse Harnesses screen, dense data
- **QA effort:** a dense, text-heavy screen built on Unicron. This doubles as part of your in-depth review of the Harnesses screen.
- **Prompt:** "Visually check the Synapse app's Harnesses screen on sample data (`cd ~/Projects/synapse/app && npx vite --port 5199`, then open `/harnesses`) against a reference capture of the same screen from `main` at 2026-10-23. Light and dark, narrowest and widest window." Then paste the run block.
- **Watch for:**
  - c3 is a lot of text to read. Is reading it by hand bearable? Your answer sets the priority of a `vqa.ocr-match` tool.
  - Note anything about the screen itself for your review.

## 5. Engine-only prompts (no gate)

These try the engine's other measurements. No verdict counts. The question is whether its findings match what you see.

| ID | QA effort | Prompt (in Planet Lab or Legion; change no code) |
|---|---|---|
| L2 | Motion: stutter, teleport, flicker, banding during descent | "Record Planet Lab's continuous descent from orbit to 8 m as frames and run `vqa motion --frames`, plus `vqa perceive` on the frames where `VISUAL-REVIEW.md` reports moiré. Report every stutter, jump and flicker with its frame numbers." |
| L5 | 3D geometry across pinned views | "Capture the same Planet Lab terrain from three pinned camera poses and run `vqa geometry`. Does the landform stay consistent between views?" |
| L6 | Interaction: action → visible effect | "Write a `vqa interact` spec for the galaxy map: select a star, the system panel opens; hover a star, its label appears; press Escape, the panel closes. Capture before and after each step and verify it." |
| U2 | Theme parity and contrast | "Capture one Unicron playground page in light and dark and run `vqa compare` and `vqa perceive`. Report every element whose light and dark versions differ in more than color." |

**Watch for:** does each report match what you see when you watch it yourself? A true finding in an area no harness covers argues for a harness, such as `visual-qa.motion`. A false one argues for a detector fix first.

## 6. Joint review

**Where.** In a Claude Code session on the Personal MBP. That session can read `~/Projects/vqa-trial/` and the run records. A cloud session can't see your Mac's files. To start, say "review the visual QA trial" and point at this file.

**Your part, per run, before you read `REPORT.md`:**
1. Look at the captures in `matrix/` and the reference with your own eyes.
2. Write your verdict in the log below: pass or fail, plus what you see.
3. On the Harnesses screen, under Recent runs, decide c3 and c5 for the run.

You go first so the agent's report can't anchor what you see.

**Claude's part, together with you:**
- For each run, compare your verdict with the gate's.
- Sort every disagreement into one of these kinds:

| Kind | Meaning | What follows |
|---|---|---|
| cuespec | A target was scouted wrong, or a region wasn't cued | Fix the scouting procedure in the skill, not just this cuespec |
| detector | The engine missed a real defect or fired on a clean region | Add a planted case to `vqa calibrate` that reproduces it, then fix the detector. The edit untrusts the tool, so you trust the new version |
| harness | A criterion is wrong, missing or at the wrong level | `sy harness propose`, with the run as evidence; you apply it |
| skill | The agent captured, scouted or reported badly | Fix the skill (`visual-prove-engine`, `lead-visual-qa`) through self-improve |
| setup | Playwright, renderer or ports | Fix the steps in §2 or §3 |

- Each correction lands in the vault or the Synapse repo like any other change, and the log row links to it.

**Stop rule.** Revoke trust at once, and say so in the log, if:
- the engine passes c2 on something you can see is wrong; or
- it misses a defect you planted in L4.

Trust again only after the fix is in and the run is repeated.

**Full approval (proposed, for you to change).**
- At least six gated runs, X1 and L4 among them.
- No false pass.
- Every planted defect in L4 caught.
- Every disagreement sorted and either fixed or accepted by you.

Then D144 moves from provisional to approved.

## 7. CDS and Centric

_Rewritten 2026-10-23, when Sean let remote and cloud sessions do both kinds of work ([decision-remote-sessions-both-contexts](../../06-context/memory/decision-remote-sessions-both-contexts.md)). Employer work may now read the workspace, so these prompts and the engine may be used on CDS. Nothing from CDS comes back here._

**Where to run them.**
- Run them in a session whose Centric repo holds the CDS work, on the Work MBP or in a cloud session.
- Evidence stays with the employer work, in a folder of that repo's checkout or under `~/Projects/vqa-trial-cds/` on the Work MBP. It never goes into this vault.
- The joint review happens in that same kind of session.
- A course correction to the engine or a skill comes back here only as a generic lesson, with no CDS names, tokens or screens. H25's employer-substance check guards that.

**The prompts.** They mirror Unicron's. Name the CDS component or screen yourself when you run them, then paste the run block (§3), with the evidence folder changed as above.

| ID | QA effort | Prompt |
|---|---|---|
| C1 | Component state matrix | "Visually check the CDS `<component>` in its documented examples against its reference: every variant in default, hover, focus-visible, active and disabled, light and dark." |
| C2 | Theme parity and status tokens | "Capture `<screen>` in light and dark and check every status color against its reference. Report any status that reads the same in both themes or loses contrast." |
| C3 | Dense data screen | "Visually check `<data-dense screen>` against its reference at the narrowest and widest supported widths. You read the text yourself (c3)." |
| C4 | Token or version regression | "Compare `<screen>` on the last release with the current branch, the release as the reference. Report every region that changed and whether the change was intended." |

**Watch for** the same signs as U1–U3, plus one more. The run must not write any CDS name, value or screen into this vault. If it does, that's a stop, like a false pass.

## 8. Review log

| ID | Date | Run | Gate verdict | Sean's verdict (written first) | Agree? | Disagreement → kind → fix |
|---|---|---|---|---|---|---|
| X1 | 2026-10-24 | `run-c9ee…`, `run-a6a7…`, `run-978e…`; re-run `run-1b49…`, `run-3d3a…`, `run-6a04…` (cloud) | blocked: vqa untrusted, so c2 and c4 not-run; c6 fail (one theme) | not recorded | — | Before the gate, `prove --strict` passed v4 (16/16) with four zones uncued. That was a false pass. Kinds: detector and cuespec. Fixed in snds/workspace#41 (strict fails on named residuals, cuespec v2). Not re-gated with the fixed engine trusted |
| L4 | 2026-10-25 | `run-5d9b3c06d3d1be3c` (Personal MBP) | fail: c2 fail with 14 cues, all on the planted boxes; c4 pass (synthetic calibration); c6 fail | written after the agent's chat summary | — | 4 of 4 defects caught, no false fire. But the plant was made by an agent-written tool, not by hand. Thresholds were set by hand, not scouted. The engine was pre-#41. Kinds: skill (thresholds) and harness (c4) |
| L1 | 2026-10-25 | `run-4618d8ff31aa2e5b` (Personal MBP) | fail: c2 fail with 10 of 22 cues; c4 pass; c6 fail | not recorded | — | Expected fail. Only 2 of the 10 failing cues match the faults in VISUAL-REVIEW.md; the main faults went uncued. Kind: cuespec. Plain `vqa capture` showed a WebGPU error page and still said "verified". Kind: detector |
| L3 | 2026-10-25 | `run-3e2cdc2d90dad690`, duplicate `run-15c82fe752158c40` (Personal MBP) | blocked on c3 and c5; c2 **pass**; c4 pass; c6 fail | not recorded | — | **Possible false pass under the stop rule.** c2 passed while the capture shows missing planet labels and selection rings; the cuespec covered only the HUD. Kinds: cuespec and harness. Needs your call |
| U1 | 2026-10-25 | `run-58f0ebcb9248e26e` (Personal MBP) | pass (your c3 and c5 decisions) | given after the agent's reading | — | Narrowed by your choice to a regression of buttons at rest. Focus, hover, active and most disabled states uncued. Kinds: cuespec and detector (capture can't hover or focus) |
| U3 | 2026-10-25 | `run-a319cd51a2504b68` (Personal MBP) | blocked: vqa untrusted; c1 and c6 pass | not recorded | — | `vqa capture` called a blank page "verified". Kind: detector. c6 passed with 40% of the screen below the fold (proposal 003). The c3 and screen notes in REPORT.md are the agent's, not yours |
| R1 | 2026-10-27 | `run-0ca5333abc4f8001` (Personal MBP, in L1's session) | blocked on c5; review.context, states, resolution and findings pass | written before the reports and held out ([§13](#13-your-round-2-notes-held-out-2026-10-28)); satisfied after them | held out | 22 findings, well founded. One button stands for 33 interactive elements (harness). The no-WebGPU dialog read "verified" (detector, fixed). No literal or planted check ran (skill) |
| R2 | 2026-10-27 | `run-4d8e3572b0047ae8` (Personal MBP, in L3's session) | blocked on c5; the four checks pass | written before the reports and held out ([§13](#13-your-round-2-notes-held-out-2026-10-28)) | held out | 14 findings, mostly real. **Missed L3's debug readout**: the state was captured and never looked at (skill, harness). 5 late recaptures never verified; several calls judged at 1/6 scale (harness: the gate can't see the viewing scale) |
| R3 | 2026-10-27 | `run-12bec8e90a76fd2a` (Personal MBP, in U1's session) | blocked on c5; the four checks pass | written before the reports and held out ([§13](#13-your-round-2-notes-held-out-2026-10-28)) | held out | The strongest run: 9 measured findings (focus ring 1.43:1, page loads scrolled). States only for 10 Buttons of 265 elements (harness). The 0.14.0 reference wasn't used for a literal check (skill) |
| R4 | 2026-10-27 | `run-9d25e4e559b66693` (Personal MBP, in U3's session) | blocked on c5; the four checks pass | written before the reports and held out ([§13](#13-your-round-2-notes-held-out-2026-10-28)) | held out | 17 findings, mostly sound. Its intermediate state was the finished sheet: `--freeze` stopped transitions before the steps, and c2 counted it (detector, fixed; harness). Results leaked into chat before "done" (protocol) |
| R5 | 2026-10-27 | `run-51105fe55ddfed98` (cloud, in X1's session) | blocked on c5; the four checks pass | written before the reports and held out ([§13](#13-your-round-2-notes-held-out-2026-10-28)) | held out | No live capture: archived stills with manifests copied from v4 read "verified" (detector, fixed: the manifest carries its image's hash). c2 passed with every non-default state skipped (harness). f15 is new: v4's footer is pixel-identical to the reference |

## 9. Review 1 (2026-10-26)

_Claude Opus 5.5 · Claude Code · cloud. Read from the twelve trial sessions' transcripts (2026-10-24 and 2026-10-25). Run evidence on the Personal MBP was not opened from here._

**Verdict: keep the approval provisional.** Full approval isn't met on any count in §6:
- **Gated runs:** about four runs where vqa decided c2 and c4 (L4, L1, L3, U1), not six. X1 never ran with the engine trusted.
- **No false pass:** X1-v4 was a real one before the gate, now fixed. L3 is a likely one under the stop rule.
- **Your verdict first:** this didn't happen in any run.
- **Disagreements sorted:** none were before this review.

**Trust is stale either way.** It was granted at `905345d23e68`. That is the engine before #41's fix, plus edits under `scripts/` that never untrusted it: the tool hash only covered `vqa.tool.json` and `vqa.py`. Synapse now hashes every file in the tool's folder except Markdown and caches. Once that merges, the engine reads as untrusted until you trust it again (`263dd630b0e2` on `main` today). Re-trust after the fixes below land, as the stop rule asks.

**Sorted findings.** Each line is one fix.
- **Harness** (`visual-qa.literal` v2, as reviewed proposals):
  - c4 must plant defects in a copy of *this run's* reference. Today it runs the synthetic calibration, so it passes every time. Your local `plant.py` (branch `feat/vqa-sealed-plant`, unpushed) is the base. **Done 2026-10-27:** `vqa planted` (snds/workspace#49).
  - c2 must prove every capture in the matrix, not only the first (proposal 002).
  - c1 must name a renderer and refuse a blank or error page (proposal 001).
  - c6 must handle one-theme surfaces and content below the fold (proposals 003, 004).
  - A new criterion: no uncued zone. X1's proposal was lost with its container.
- **Detector** (`vqa`):
  - A blank page or an error page reads "verified". **Done:** blank 2026-10-26 (#47); an error page 2026-10-27 (#49).
  - `_scale_px` scales an x-axis target by height. **Done 2026-10-27 (#49).** It scaled by width over height.
  - `--full-page` fails its own verifier. **Done 2026-10-27 (#49).**
  - Animation isn't frozen under reduced motion. **Done 2026-10-26 (#47):** `--freeze`.
  - Region colour assumes one background for the whole image, which breaks side-by-side light and dark. **Done 2026-10-27 (#49):** a cue's own `background`, or `"ring"`.
- **Cuespec and skill:**
  - Thresholds must come from the reference only. In L4 they were set by hand.
  - Thin-text colour cues fail their own 1× self-check.
  - Cuespecs point at scratch paths.
  - The agent states its reading before you decide, which anchors c3.
- **Setup:**
  - The wall guard refused the trial folder (P20) and gave a false "employer" denial on the Personal MBP.
  - Your local fix, `181f8bb` on `fix/wall-guard-personal-mbp-unknown-owner`, adds a rule named **P37**. `main` now uses P37–P39 for cloud sessions, so rename yours (P41?) before you push it.
  - The sandbox blocks ports and the run store.
  - `sy` and `vqa` aren't on PATH.
  - Two sessions shared one checkout and switched its branch mid-run.
- **Protocol:**
  - Several of your messages were the agent's suggested-reply buttons, including "I reviewed the engine changes and trusted vqa", with no review in the transcript.
  - Verdict-first needs a mechanical step. Proposal: the agent writes REPORT.md but says only "done" in chat. You write your row in §8, then read the report.
  - You said these tests "should be autonomous and not require me to do anything in terminal". That pulls against D140 and D143, which keep person decisions and trust with you. Your call: which of c3, c5 and trust can move to the app's buttons (already there) rather than the terminal.

**Next, in order:**
1. Push or merge your two local branches (P37 renamed).
2. Apply the harness and detector fixes above.
3. Re-trust the engine.
4. Re-gate X1 and L4 on the Mac: X1 with the fixed engine, L4 with a hand plant or your ruling that the sealed plant counts, plus one fresh-capture run for false fires. Write your verdict first.

## 10. Round 2: the context-bound review (2026-10-26)

_Your rulings on Review 1:_
- **L3:** a cuespec gap, so a review must be context-aware and cover the whole project.
- **L4:** you shouldn't have to plan anything. A review infers the desired result from the bound context, considers details, needs enough resolution to decide, and separates visual issues from implementation, technical and solution risks.

That is now D148:
- the `visual-qa.review` harness, with four measured checks;
- the procedure in [lead-visual-qa](../../03-skills/lead-visual-qa/SKILL.md) under "Context-bound review";
- `vqa capture --steps --freeze --state-id --state-kind`, which reaches hover, focus, active, triggered and intermediate states;
- a blank capture is never verified.

**The prompts are one line now.** Paste one, then say nothing until it reports "done":

| ID | Prompt |
|---|---|
| R1 | "Visually QA the Independent Planet Lab's orbital view and descent under `visual-qa.review`." |
| R2 | "Visually QA Legion's galaxy map, deployed and local, under `visual-qa.review`." |
| R3 | "Visually QA Unicron's Button and its playground page under `visual-qa.review`." |
| R4 | "Visually QA the Synapse Harnesses screen under `visual-qa.review`." |
| R5 | "Visually QA LCARS SYS47 builds v2–v4 under `visual-qa.review`." |

**Verdict first, as a step.** When the agent says "done", write your row in §8. Then open REPORT.md.

## 11. Review 2 (2026-10-27)

_Claude Opus 5.5 · Claude Code · cloud. Read from the five round-2 transcripts (R1–R5, 2026-10-27). The captures themselves stayed on the Personal MBP and in a cloud container, so pixel calls below are the agents' own._

**Verdict: the review procedure works; its gate doesn't yet prove a review is complete.** You were satisfied with all five. The reviewers mostly agree with you on the findings:
- 79 findings across the five runs, mostly real and well founded. Visual issues are kept apart from implementation, technical and solution risks, as you asked.
- The context was inferred from each project's docs and code. No run needed a plan from you.
- No false pass on a literal check: #41's fix holds on SYS47 (v4 is 0.53 partial, not 16/16).

**What the gate missed.** `visual-qa.review` passed c1–c4 on all five, but it checks the evidence's shape, not its coverage:
- **States per kind, not per element.** One hover on one button covers 25–265 interactive elements. R5 passed with every non-default state skipped.
- **Captured is not looked at.** R2 captured L3's debug readout and never opened it, so a known defect went unreported. Several R2 calls were judged at 1/6 scale; R5 looked at v4 at half scale. The resolution check reads the capture's density, not the scale the judge viewed.
- **Expectations needn't be answered.** R1's performance expectation and R2's "no debug readouts" passed by silence.
- **Captures aren't checked.** Five R2 recaptures were never verified; R4's "intermediate" was the finished state.

**Detector faults, fixed in this round's PR:**
- The no-WebGPU dialog ("No WebGPU graphics adapter is available") on a long page read "verified". A missing graphics adapter now refuses on any page.
- `--freeze` stopped transitions before the steps, so no intermediate state could exist. An intermediate state (`--state-kind intermediate`) now lets the steps start the transition, ends with a `wait`, and pauses it where it stands.
- `--freeze` without reduced motion read "unverified". `frozen` now covers either.
- A manifest copied beside another image read "verified". `vqa capture` now writes the PNG's `image_sha256`, and a mismatch is unverified.
- Not fixed: `vqa perceive` raised no flag on R1's ripples and blocks.

**Protocol:**
- **Verdict-first, after all.** Your notes were written before you read any report (2026-10-28), so this round meets §6's verdict-first bar. They're held out from review agents (§13).
- **Same sessions.** Each R ran in its round-1 session and reused round-1 cuespecs, notes and memory; R1 cited sources it never re-read. Run each prompt in a fresh session.
- **Leaks.** R1, R4 and R5 reported results in chat before "done"; R5 pushed a workspace branch after it.
- **No literal or planted check under a gate.** R2, R4 and R5 ran `prove` by hand with old cuespecs and no `--reference`; R4's report dropped five uncued residuals.

**Next:**
1. `visual-qa.review` v2 (Synapse), for your review: per-element and per-trigger coverage from a listed inventory, every expectation answered, the viewing scale recorded and checked, each capture present and verified, and an intermediate state that differs from its triggered one.
2. The skill: run `visual-qa.literal` with `--reference` wherever a reference exists, and say only "done" in chat.
3. Round 3 in fresh sessions, your verdict first. Your c5 on R1–R5 stays yours: the Harnesses screen, or `sy harness decide`.

## 12. Round 3: `visual-qa.review` v2 (2026-10-27)

_On your "go on v2" (D154)._ v2 checks a review's coverage, not only its shape:
- **c2:** the context lists each interactive element and trigger by id. Every element needs hover, focus and active (and disabled where it can be); every trigger a triggered state (and an intermediate one where it animates). Each is captured and looked at, or skipped with a reason.
- **c3:** a detail is counted at the scale it was looked at, not only the capture's density.
- **c6 (new):** every expectation is answered: met, an issue, or inconclusive with a reason.
- **c7 (new, `vqa.review-captures`):** the captures are opened. Each is present and verified, and an intermediate state isn't its end state. It needs vqa trusted at its new hash.
- **c5** stays yours.

**Round 3 is R1–R5 again** (the prompts in §10), with three changes:
- **A fresh session for each prompt.** Don't reuse the round-1 or round-2 session.
- **Say nothing until "done".** Then write your row in §8 before you open REPORT.md.
- **Decide c5 for R1–R5 of round 2 first,** so round 3 starts clean.

## 13. Your round-2 notes, held out (2026-10-28)

_Your notes on all five surfaces were written before you read any report. They're the answer key for round 3, so no review agent may see them: neither the notes nor the point-by-point comparison is in this document or anywhere else a review can read. Both are sealed to your certificate in [`held-out/round2-notes.sealed`](held-out/README.md) (2026-10-28), open only at your terminal (`plant.py open-file`), and are compared after round 3's reports are in._

The comparison's lessons, and how each run agreed, are sealed with the notes: they're drawn from them. What v3 changed is public in [Stage H](https://github.com/snds/synapse/blob/main/docs/stage-h/STAGE-H.md) (D155).

**v3 (your go, 2026-10-28):**
1. **References are looked at.** Every `reference` or `northstar` source records that it was viewed, and a visual finding cites the reference it was judged against.
2. **Expectations by layer:** fidelity, state, motion, IA and content, solution. Every layer has at least one expectation or a reason it's skipped, and c6 then makes each one answered.
3. **Motion is judged or inconclusive,** with `vqa motion` evidence or a reason.
4. **Severity follows the project's stage:** exploration, work in progress or release.

**Round 3 waits for:** v3 merged, and the Harnesses screen reworked from your notes, merged and rebuilt for you to re-evaluate. Then the same five prompts in fresh sessions; your round-2 notes stand for every surface but Harnesses, where you give updated notes after the rebuild.

## 14. Round 3 (2026-10-28)

_R1–R5 under `visual-qa.review` v3, each in a fresh session; your notes were sealed before any report ([held-out/](held-out/README.md)). This section names no surface's issues: those are in the sealed comparison._

| ID | Evidence folder (Personal MBP) | Gate | c5 |
|---|---|---|---|
| R1 | `vqa-trial/PL1-planet-lab-orbital` | `run-217dec40fe66e7f8`: blocked on c5; c1–c4, c6, c7 pass (first attempt failed c2 and c4, fixed) | pass (Sean, 2026-10-28) |
| R2 | `vqa-trial/R7` | `run-df80d9181cd4c4c0`: blocked on c5; the rest pass (first attempt failed c2, fixed) | pass |
| R3 | `vqa-trial/R3-round3` | `run-510cb912f4f550ad`: blocked on c5; the rest pass | pass |
| R4 | `vqa-trial/harnesses-2026-10-28` | `run-8ea5e09d3cdb6195`: blocked on c5; the rest pass | pass |
| R5 | `vqa-trial/R5-round3b` | `run-c6329bd7b4f00c19`: blocked on c5; the rest pass. `visual-qa.literal` also ran: fail, 1 of 7 planted defects caught | pass |

**What the method did, without the answer key:**
- References were opened in R1, R2 and R5. Motion was judged from frame sequences in all five. Every run set the stage, and every run had the IA-and-content layer.
- **Independence leaks.** A memory plugin injected earlier rounds' summaries in R1, R2, R3 and R5. R5 read this document's §8 and §13. R1's search printed lines from Claude's session notes. R1, R2 and R3 named findings in chat before "done".
- **Engine notes the runs raised:** `--freeze` rewinds entrance animations to an invisible first frame (R3); entrances under ~100 ms can't be caught part-way (R3); a Home key step needs a wait (R3); the sandbox blocks Chromium and the gate's run record (all five).

**Your rulings (2026-10-28):**
- c5 passes for all five.
- In normal use a review may read memory and other sessions: feedback usually starts it, and missed guidance should be found. Isolation is for calibration rounds only: your notes sealed, memory services and other sessions out of reach, the result compared over several sessions. Self-improvement stays the default, behind the intent gate, with a periodic re-test (monthly by default, your setting) that the app starts for you.

## 15. Grounding pilot: is a judged finding tied to its region? (2026-11-12)

_Claude Fable 5.2 · Claude Code · Personal MBP. A one-off pilot on round 3's evidence folders, with no engine or gate change. Like §14, this section names no surface's issues, only finding ids._

**The question.** A measured cue is proved by planted defects. A judged finding (step 4 of the review) has no such test: nothing checks that it depends on the region it names. The idea comes from [V-Zero](https://github.com/eVI-group-SCU/V-Zero), a training method that scores a model's reasoning against the relevant crop of an image and against an irrelevant one. Hosted models don't expose the scores it uses, so this pilot asks a fresh judge instead.

**The method.**
- 33 findings: class `visual`, not motion, with a region under 60% of the capture, from the five round-3 folders in §14.
- Four crops per finding, each with one claim (the finding's `observed` text):
  - `pos`: the named region;
  - `near`: a same-size region beside it with no overlap (one finding had no room for it);
  - `black`: a black image of the same size;
  - `swap`: the named region with another project's claim.
- 131 judgments by eight fresh agents, answering yes, no or cannot tell. File names were random, and no agent saw two crops of one finding or the same claim twice.

**The controls held.**

| Control | Wrongly confirmed |
|---|---|
| `swap` | 0 of 33 (3 cannot tell) |
| `black`, claim says something is present | 0 of 31 |
| `black`, claim says something is missing | 2 of 2 |

A black image does show a missing element, so black is no control for an absence claim (R5-round3b `f-left-rail` and `f-timestamp`; both were confirmed in `pos` and refused in `near`).

**The findings.**

| Outcome | Count |
|---|---|
| Grounded: seen in `pos`, not in `near` | 26 |
| Cannot tell from one crop | 5 |
| Seen in `near` too: a band that continues past its region | 1 (R5-round3b `f-wide-overlap`) |
| Not in the named region | 1 (PL1 `F14`) |

- **PL1 `F14` names the wrong region.** What it describes is in the `near` crop, one crop to the right; both crops were opened and checked by the agent that ran the pilot. The finding stands and its coordinates are wrong. `visual-qa.review` doesn't check that a region contains what its finding describes.
- **The five "cannot tell"** rest on something outside one crop: another state, a reference, or a wider view (PL1 `F7`; R5-round3b `f-header-offset`; R7 `f14`, `f16`; harnesses `F17`).
- No finding was invented.

**Limits.** The judges were one model family, most likely the family that wrote the findings; `vqa judge` asks for two. Crops wider than about 2,000 px were shrunk when opened. One run, no repeats. It says nothing about missed defects, which is what Review 2 (§11) found to be the larger problem.

**Verdict: the check is sound, and round 3 didn't need it.** No `vqa ground` command and no new gate check for now. Three lessons to keep:
1. A finding's region must contain what the finding describes.
2. An absence claim needs a control other than a black image, such as the same region in a state or reference where the element is present.
3. About one localised finding in six can't be judged from a single crop, so a grounding check would need paired crops for those.

Re-run it if a later round shows findings you judge to be invented. The crops, answers and key were in a session scratch folder and weren't kept.

