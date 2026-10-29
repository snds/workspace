# LCARS — visual QA feedback, 2026-10-28

_Sean's notes from visual QA round 2 on the SYS47 builds, written before he read any agent report. They were sealed as the answer key for round 3 and unsealed by Sean on 2026-10-28 so they can be acted on. Logged by Claude Opus 5.5 · Claude Code · Work MBP._

**Stage:** early architecture and refinement. Some of this was in the first scope, guidance and reference, but the build only barely edges toward the intended result.

## Sean's notes <a name="notes"></a>

- **Curves set structure and emphasis.** <a name="l-curves-structure"></a> LCARS curved surfaces divide content, separate it, and mark high-emphasis content from low. The references show many examples.
- **Curves can animate.** <a name="l-curves-animate"></a> Build them so they can be animated like splines, or masked the way you would in After Effects.
- **Numbers imply controls; label them.** <a name="l-numerics"></a> Where a surface shows many numbers and controls, infer a structure from the page's context. Numbers may be a set of controls under a set of system controls, with identifiers. Add a label to each control alongside its number.
- **Illustrations become interface surfaces.** <a name="l-deconstruct"></a> Much of the design comes from vector illustrations. Break them down to be used as interface surfaces and segments, not pasted plates.
- **Ship diagrams are accurate.** <a name="l-diagrams"></a> Vector diagrams of ships and their interiors must match the examples, not just suggest them. A master systems display must show each system and the whole cutaway of the ship.
- **Zoom into a system.** <a name="l-zoom-system"></a> Some references show zooming to a local system, such as the phaser arrays, with a control and status surface for it. Show local error states, and a clickable heading that zooms in to a breakdown of damage in that area. Keep the app's intended flexibility in how it draws, animates and surfaces information.
- **Text beside curves sits on the grid optically.** <a name="l-optical-grid"></a> Headings next to rounded corners or dividers must align to the grid by eye, for the font in use. Many look inset even though their boxes likely sit on the grid.

## What the agent reviews found <a name="agent-runs"></a>

Reports live outside the repos, on the Mac that ran them: `~/Projects/vqa-trial/R5-round3/` and `R5-round3b/` (newest). In round 2 the agent missed all of these but one: f15 noticed v4's footer is pixel-identical to the reference (a pasted plate), without saying what to build instead. It had no live app and stayed at the pixel level.
