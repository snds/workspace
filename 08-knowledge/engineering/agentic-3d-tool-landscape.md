---
tags: [knowledge-vault, engineering, 3d, rendering, mcp, tooling, survey, legion]
created: 2026-11-10
updated: 2026-11-10
status: working
confidence: medium
sources:
  - https://claude.ai/artifact/GNMXHo1rYGiSRJ9xBzWawy
  - https://github.com/snds/legion/pull/186
  - https://pypi.org/project/bpy/
  - https://openimageio.org/
  - https://github.com/gfxdisp/ColorVideoVDP
  - https://github.com/f3d-app/f3d
  - https://epic.gsfc.nasa.gov/about/api
  - https://svs.gsfc.nasa.gov/help/
  - https://polyhaven.com/our-api
  - https://github.com/gumyr/build123d
  - https://docs.ifcopenshell.org/
  - https://modal.com/docs/examples/blender_video
  - https://github.com/ChromeDevTools/chrome-devtools-mcp
  - https://voyager.so/vork
related_skills: [vgpu-webgpu, web-3d-extensions, adapter-webgpu-three, 3d-asset-pipeline, 3d-lighting-rendering, 3d-materials-shading, vfx-volumetrics, bake-orchestration, render-qa-toolkit, visual-prove-engine, interactive-capture-eval, realtime-render-performance, lead-3d-designer, visual-qa-architecture, visual-qa-interior-design, legion-project]
related_projects: [13-legion]
relations:
  builds-on: ["[[web-3d-runtime-stack]]", "[[skill-ecosystem-and-mcp-servers]]"]
---

# Agentic 3D tool landscape (November 2026)

A survey of 3D tools an agent can drive without a person clicking through a window: an MCP
server, a command-line tool, a scriptable headless mode, an SDK, or a published skill. It covers
real-time and offline rendering, game assets, CAD and 3D printing, architecture, and the tools
that let an agent judge a render. Companion to [[web-3d-runtime-stack]], which records what was
adopted in 2026-09. The row-by-row table is [[agentic-3d-tool-catalogue-2026-11]].

## For future agent

- **TL;DR:** 229 tools reviewed on 2026-11-10: 19 to adopt, 55 to pilot, 129 to watch, 26 to skip.
  **The adopt and pilot picks are wired in as trials** (Sean's call, 2026-11-10; one pilot was a
  duplicate, so 73 trials). 47 are entries in the capability registry with `status: adopted` or
  `status: pilot`; the other 26 (web APIs, libraries, skill packs) live only in the trial register.
  Every one is a guess with a deadline: [[decision-capability-trials]]. Read a trial with
  `python3 09-tools/capability-trial.py cap <id>`, never by opening the registry file.
- **As of:** 2026-11-10 · **Status:** working. Versions and prices move weekly; re-check before relying on one.
- **Legion renders with WebGL and GLSL on three.js r171.** VERIFIED by reading the code on 2026-11-10
  (`snds/legion` at `5ecc193`: `new WebGLRenderer` in `src/render/renderer.ts`, 57 source files with
  GLSL, none with TSL). `RENDER.md` names WebGPU and TSL as the target. Brief from the code, not from
  the target doc.
- **Four tools run on a GPU-less cloud session.** VERIFIED by running each one there on 2026-11-10:
  Blender headless (Cycles on CPU), OpenImageIO, F3D (EGL backend), and vork 0.4.0 (`--gpu cpu` with
  `mesa-vulkan-drivers`).
- **Most new agent material for three.js assumes WebGPU and r182 to r187.** INFERRED from package
  metadata and READMEs. The move off r171 and WebGL gates WebGPU Inspector, the TSL skill packs,
  `@pmndrs/sky`, and the browser path tracers.

## Start-here list (wired as trials on 2026-11-10)

Ordered by how much each unlocks for the effort. "Capability" is the id in
[capability-registry](../../02-shared-references/capability-registry.md) and in the trial register
(`02-shared-references/capability-trials.json`). "Evidence" is what the survey knew before any trial
ran; the measured record is the trial ledger.

| Tool | Job | Capability | Would power | Evidence |
|---|---|---|---|---|
| [Blender headless (Cycles from a script)](https://pypi.org/project/bpy/) | Offline rendering, baking, and asset export from a script. Covers volumes, which vork cannot. | `blender-headless` (cli) | [[3d-lighting-rendering]], [[vfx-volumetrics]], [[bake-orchestration]], [[3d-asset-pipeline]] | VERIFIED by running it in a cloud session on 2026-11-10: `pip install bpy==5.2.4` took 16 s; Cycles rendered a planet in a scattering shell at 480×270 in 1.8 s on 4 CPU cores and exported glTF. |
| [OpenImageIO (oiiotool, idiff, maketx)](https://openimageio.org/) | Read, write, convert, resize, and compare images, including EXR and HDR. | `openimageio` (cli) | [[render-qa-toolkit]], [[visual-prove-engine]] | VERIFIED by running it in a cloud session on 2026-11-10: `pip install OpenImageIO` gave `oiiotool` and `idiff` 3.2.2.0; PNG to EXR and `idiff -fail 0.004` passed. |
| [ColorVideoVDP](https://github.com/gfxdisp/ColorVideoVDP) | Score how different two clips look, including flicker. The adopted metrics score stills only. | `colorvideovdp` (cli) | [[render-qa-toolkit]], [[interactive-capture-eval]] | INFERRED from primary sources read by two agents (PyPI 0.5.7, README). Not run. |
| [F3D (model file to picture)](https://github.com/f3d-app/f3d) | Turn a model file (glTF, STEP, STL, 3MF) into a picture with one command. | `f3d` (cli) | [[3d-asset-pipeline]], [[visual-prove-engine]] | VERIFIED by running it in a cloud session on 2026-11-10: the pip package rendered a glTF to PNG with no GPU after `apt-get install libegl1` and `Engine.create_egl()`. The default offscreen mode failed. |
| [NASA EPIC API (daily full-disc Earth photographs)](https://epic.gsfc.nasa.gov/about/api) | Real full-disc Earth photographs with camera and Sun positions: same-pose day plates for Legion. | none (HTTP) | [[legion-project]], [[visual-reference-replication]] | VERIFIED by one live call on 2026-11-10: `https://epic.gsfc.nasa.gov/api/natural` returned 13 records with `dscovr_j2000_position`, `sun_j2000_position`, and `attitude_quaternions`. |
| [NASA Scientific Visualization Studio API](https://svs.gsfc.nasa.gov/help/) | Public-domain star and Milky Way maps up to 64K in EXR: the source for a sharp galactic backdrop. | none (HTTP) | [[legion-project]], [[sci-astro-structures]] | INFERRED from primary sources read by two agents; file sizes confirmed by HEAD requests. Not downloaded. |
| [Poly Haven API](https://polyhaven.com/our-api) | CC0 lighting environments, materials, and models with a keyless API. ambientCG is a second such library. | none (HTTP) | [[3d-materials-shading]], [[3d-lighting-rendering]] | INFERRED from primary sources and live calls by the research agents. Terms of service read by the reviewer. |
| [build123d](https://github.com/gumyr/build123d) | Parametric CAD as Python, to STEP, STL, and 3MF. Add trimesh for watertight checks and kicad-cli for boards. | `build123d`, `trimesh`, `kicad-cli` (cli) | [[lead-3d-designer]] (no CAD skill exists yet) | INFERRED from primary sources read by two agents. Not run. |
| [IfcOpenShell](https://docs.ifcopenshell.org/) | Open toolkit for building models (IFC). With Blender and Bonsai it is a free path from a building model to a render. | `ifcopenshell` (cli) | [[visual-qa-architecture]], [[visual-qa-interior-design]] | INFERRED from primary sources read by two agents. Not run. |
| [Modal (rent a GPU by the second)](https://modal.com/docs/examples/blender_video) | Rent a GPU by the second from a command line; official Blender render-farm example. | `modal` (cli, costs money) | [[bake-orchestration]] | INFERRED from primary sources read by two agents. Not run; needs a card on file. |
| [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp) | Chrome performance traces and memory snapshots for frame-budget misses. Sees the main thread, not the GPU. | `chrome-devtools-mcp` (mcp, optional) | [[realtime-render-performance]] | INFERRED from primary sources read by four agents. Not run. Start with `--isolated --no-usage-statistics --no-performance-crux`. |

First pilots to run: `@takram/three-atmosphere` (Planet Lab comparison only), Mitsuba 3
(second opinion on atmosphere plates), the official Blender Lab MCP server (run beside the
community one), one paid mesh generator for a month (ask Sean before spending), and `vismatch`
(checks that a capture and its reference share a camera before the image metrics run).

## Legion findings

- **Same-pose plates.** `NORTHSTAR.md` says `se-planet` still needs same-pose Earth plates. NASA
  EPIC gives real day-side photographs with the camera and Sun positions. It cannot give a
  terminator or night side, because the spacecraft sits on the Sun-Earth line. Cycles covers those.
- **Backdrop.** The pixelated galactic backdrop can be rebuilt from NASA Deep Star Maps 2020
  (public domain, EXR, up to 64K), cut into tiles with OpenImageIO.
- **Atmosphere.** `@takram/three-atmosphere` 0.19.1 accepts three.js 0.170 and later on its WebGL
  build (VERIFIED from `npm view` peer dependencies on 2026-11-10), so it fits r171. It needs the
  pmndrs `postprocessing` library and defaults to Earth. Nobody has run it in Legion.
- **Volumes.** vork 0.4 fog has one uniform density, so nebulae, clouds, and coronae go to Cycles.
  The `bpy` wheel bundles OpenVDB (INFERRED from the wheel file listing; not imported here).
- **vork.** [PR #186](https://github.com/snds/legion/pull/186) pins 0.4.0, adds `--cpu`, and records the first plate.

## Changes to tools already adopted

- **vork** went from 0.3.0 to 0.4.0 within a day and has shipped four versions in five days.
  0.4 adds uniform fog and an opt-in CPU mode on Linux.
- **Unity.** A reviewer found that Unity deprecated the MCP server inside its editor AI package and
  that `unity mcp` in the Unity CLI replaces it. INFERRED from Unity docs read by that agent.
  Re-check the `unity-mcp` capability before the next Unity session.
- **Blender MCP.** The official Blender Lab server and the community server both call themselves
  `blender-mcp`. PyPI `blender-mcp` is the community one (renamed `mcp-for-blender`). The official
  one installs from its git repository only. Give them different names in MCP config.
- **Chrome DevTools MCP** overlaps `agent-browser` and Playwright for capture. It earns a place only
  for performance traces and heap snapshots.

## What the process taught

- **A second agent told to disprove each verdict changed 52 of 185 reviewed verdicts.**
  Most changes were downgrades for a version mismatch, a hidden price gate, telemetry on by
  default, or overlap with an adopted tool. A single research pass would have overstated the list.
- **Web search is a shared budget per turn.** The first six researchers used all of it, and four
  later ones ran with none. Cap searches per agent in the brief, and tell agents to spend search on
  discovery and direct page reads on verification.
- **Check the code before briefing.** The researchers were told Legion uses WebGPU because
  `RENDER.md` says so. The code is WebGL. Several verdicts had to be re-checked.
- **Run the top picks.** Three surprises only showed up by running: Blender needs an absolute
  output path, `idiff` fails on rounding at its default threshold, and F3D needs the EGL backend.

## Dated facts (re-check if #stale)

- 2026-11-10: bpy 5.2.4 LTS and 5.3.0 on PyPI; both need Python 3.13. OpenImageIO 3.2.2.0.
  vork 0.4.0. three.js latest is r187; Legion is on r171. F3D 4.0.1. Mesa 25.2.8 lavapipe exposes
  the ray queries vork needs.
- 2026-11-10: Meshy API access needs the $20 a month plan. Modal gives $30 of credit a month on its
  free plan and needs a card on file. INFERRED from pricing pages read by the research agents.
- 2026-11-10: the Windows PC has an NVIDIA RTX 5090 (USER_REPORTED by Sean;
  [[fact-device-graphics-hardware]]). That unblocks the watch-list tools that were waiting on a
  Windows or NVIDIA machine (RenderDoc's `rdc-cli`, PIX on Windows, OpenSpace, NVIDIA `ovrtx`,
  TRELLIS.2); none of them is on trial yet.
- Unknown here: the macOS versions on the Macs. vork needs macOS 26; Apple's agent-facing Metal
  capture tools need macOS 27.

## Where the rest is

- Filterable page with install steps and sources per tool: https://claude.ai/artifact/GNMXHo1rYGiSRJ9xBzWawy (a vendor page, not durable).
- The durable table: [[agentic-3d-tool-catalogue-2026-11]].
