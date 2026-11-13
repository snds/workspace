---
tags: [knowledge-vault, engineering, 3d, rendering, mcp, tooling, survey, reference-table]
created: 2026-11-10
updated: 2026-11-10
status: working
confidence: medium
sources: [https://claude.ai/artifact/GNMXHo1rYGiSRJ9xBzWawy]
related_skills: [web-3d-extensions, lead-3d-designer, render-qa-toolkit]
related_projects: [13-legion]
relations:
  builds-on: ["[[agentic-3d-tool-landscape]]"]
---

# Agentic 3D tool catalogue (November 2026)

Generated table behind [[agentic-3d-tool-landscape]]. Read that entry first. Query this one;
do not ingest it whole.

## For future agent

- **TL;DR:** 229 tools with a verdict, a one-line job, and a link, grouped by use.
- **As of:** 2026-11-10 · **Status:** working. Every row is dated; versions and prices move weekly.
- **Verdicts:** adopt = confirmed and fills a gap; pilot = one thing unproven; watch = immature or
  blocked; skip = overlaps, abandoned, or weak. A second agent tried to disprove adopt and pilot rows.
- **Evidence:** INFERRED from primary sources read by research agents, unless the landscape entry
  says a tool was run.

## Seeing and judging renders

| Tool | Verdict | What it does |
|---|---|---|
| [Chrome DevTools MCP](https://github.com/ChromeDevTools/chrome-devtools-mcp) | adopt | MCP server plus a chrome-devtools CLI that drives Chrome through the DevTools protocol. |
| [ColorVideoVDP](https://github.com/gfxdisp/ColorVideoVDP) | adopt | Full-reference metric that predicts visible difference between a test and reference image or video, modelling colour and… |
| [F3D (model file to picture)](https://github.com/f3d-app/f3d) | adopt | A fast, minimal 3D viewer that also renders a file straight to PNG from the command line. |
| [OpenImageIO (oiiotool, idiff, maketx)](https://openimageio.org/) | adopt | VFX-standard library for reading, writing and processing images, with Python bindings and command-line tools (oiiotool, iinfo… |
| [Apple gpucapture and gpudebug (macOS 27) with Game Porting Toolkit 4 agent skills](https://github.com/apple/game-porting-toolkit) | pilot | Two command-line tools that ship with macOS 27. |
| [Blender MCP Server (Blender Lab, add-on v1.0.3)](https://www.blender.org/lab/mcp-server/) | pilot | Blender's own page describes it as 'A lightweight MCP (Model Context Protocol) server for Blender' that 'offers a natural… |
| [dzhng/skills: screenshot-critique and compare-screenshots](https://github.com/dzhng/skills) | pilot | A public skill library whose Visual group includes screenshot-critique and compare-screenshots. |
| [img2threejs](https://github.com/img2threejs/img2threejs) | pilot | An agent skill that rebuilds the object in a reference image as a code-only TypeScript THREE.Group factory (primitives… |
| [PyVista 0.49.2 CLI (on VTK 9.7.2)](https://docs.pyvista.org/api/cli) | pilot | Python 3D visualization and mesh-analysis library that also installs a pyvista command with plot, compare, convert, validate… |
| [vismatch](https://github.com/gmberton/vismatch) | pilot | One Python API and command-line tool over more than 50 image-matching models, including LoFTR, LightGlue variants, RoMa, RoMa… |
| [VMAF and CAMBI banding detector (libvmaf)](https://github.com/Netflix/vmaf) | pilot | VMAF is Netflix's full-reference video quality metric, shipped as the libvmaf library, a vmaf CLI and an ffmpeg filter. |
| [WebGPU Inspector (Claude Code plugin)](https://github.com/brendan-duncan/webgpu_inspector) | pilot | WebGPU debugger that inspects live GPU objects, captures every command of a frame, and records frames for replay. |
| [Argos (visual testing with official MCP server)](https://argos-ci.com/docs/mcp) | watch | Hosted visual testing platform that stores screenshot baselines per build, shows diffs, tracks flaky tests and lets a person… |
| [ArtifactsBench](https://github.com/Tencent-Hunyuan/ArtifactsBenchmark) | watch | A benchmark of 1,825 tasks for interactive visual artifacts written by language models (web components, SVG visualisations… |
| [canvas-record](https://github.com/dmnsgn/canvas-record) | watch | A browser library that records a canvas (2D, WebGL or WebGPU) to MP4, WebM, MKV, MOV, GIF or a PNG/JPG sequence using WebCodecs… |
| [CGVQM (Computer Graphics Video Quality Metric)](https://github.com/IntelLabs/CGVQM) | watch | Full-reference video metric that the authors describe as the first calibrated for distortions from advanced rendering… |
| [gltf-mcp 0.2.0](https://registry.npmjs.org/gltf-mcp) | watch | MCP server with two tools: get_gltf_info (file size, triangle and vertex counts, bounding box, materials, animations… |
| [Khronos glTF Render Fidelity (comparison site and Generator)](https://github.com/KhronosGroup/glTF-Render-Fidelity) | watch | A Khronos project that renders the glTF sample assets in several real-time web renderers (three.js through model-viewer… |
| [metal-gpu-trace](https://github.com/partprogramming09/metal-gpu-trace) | watch | Wraps Instruments' Metal System Trace to measure a program's GPU time per frame, frame pacing, FPS, 1% and 0.1% lows, stutter… |
| [Midscene.js](https://github.com/web-infra-dev/midscene) | watch | Open-source framework that locates elements, acts and verifies purely from screenshots using a vision-language model, so it… |
| [OpenColorIO](https://opencolorio.org/) | watch | Colour-management library used across film and VFX tools, with built-in ACES configs and Python bindings. |
| [Overcrank](https://github.com/upspawn/overcrank) | watch | A Node library that renders a web page to video faster than real time. |
| [paprika3d](https://github.com/paprika3d/paprika3d) | watch | Three.js MCP server and Claude Code plugin that opens a page in headless Chrome on a paused, seeded clock so the same inputs… |
| [Perfetto AI skill (trace_processor)](https://perfetto.dev/docs/getting-started/using-ai) | watch | Official skill that lets a coding agent load a trace file into Perfetto's trace_processor, write PerfettoSQL queries and report… |
| [PIX on Windows (pixtool)](https://devblogs.microsoft.com/pix/pixtool/) | watch | Microsoft's GPU debugger and profiler for Direct3D on Windows. |
| [rdc-cli (RenderDoc CLI for agents)](https://github.com/BANANASJIM/rdc-cli) | watch | Scriptable CLI that exposes RenderDoc .rdc captures as text: draws, events, pipeline state, shaders, resources, pixel and… |
| [Tracy Profiler](https://github.com/wolfpld/tracy) | watch | Real-time frame and sampling profiler for games with nanosecond resolution and GPU zones for OpenGL, Vulkan, Direct3D 11/12… |
| [Vizzly CLI](https://github.com/vizzly-testing/cli) | watch | Visual testing CLI with a local TDD loop that keeps screenshots, diffs and review decisions in a .vizzly/ folder, with an… |
| [WorldBench (Three.js world judge)](https://github.com/KrishBakshi/worldbench) | watch | An open benchmark and judge for single-file Three.js worlds written by language models. |

Skipped: IQA-PyTorch (pyiqa); node-webgpu (Dawn `webgpu` npm package); nunu.ai; odiff; Playwright CLI (@playwright/cli); renderdoc-mcp (JiaboLi-GitHub); TorchMetrics image metrics (LPIPS, DISTS, MS-SSIM, VIF).

## Offline and cinematic rendering

| Tool | Verdict | What it does |
|---|---|---|
| [Blender headless (Cycles from a script)](https://pypi.org/project/bpy/) | adopt | Blender runs fully scripted without a UI in two ways: the blender executable in background mode, and bpy installed as an… |
| [Modal (rent a GPU by the second)](https://modal.com/docs/examples/blender_video) | adopt | Runs Python functions in cloud containers billed per second, with NVIDIA GPUs (T4 to B300) or CPU only, started from a local… |
| [vork 0.4.0](https://voyager.so/vork) | adopt | Headless 3D and VFX renderer written in Rust and Slang. |
| [Blender Lab MCP Server (official)](https://www.blender.org/lab/mcp-server/) | pilot | Official Blender Lab MCP server: a Blender add-on plus a separate stdio MCP process (entry point blender-mcp) talking over a… |
| [fxhoudinimcp (Houdini MCP) with Houdini 22 Apprentice/Indie](https://github.com/healkeiser/fxhoudinimcp) | pilot | MCP server that lets an agent build Houdini node networks, set up simulations (pyro, particles), inspect USD stages in Solaris… |
| [JANCTION Render](https://render.janction.jp) | pilot | Cloud GPU rendering of Blender scenes for agents. |
| [Mitsuba 3](https://www.mitsuba-renderer.org/) | pilot | Python-first physically based renderer: scenes are built from Python dicts or XML and rendered with mi.render. |
| [AWS Deadline Cloud (deadline CLI + MCP)](https://aws.amazon.com/deadline-cloud/) | watch | Managed render farm service. |
| [BlendSwap Render Farm (hosted MCP + REST)](https://blendswap.com/render-farm) | watch | Hosted Blender render service on NVIDIA L40S GPUs that can be driven end to end by an agent: upload a .blend or .zip, request a… |
| [DCC-MCP ecosystem (dcc-mcp-core and per-app adapters)](https://github.com/dcc-mcp) | watch | An organization publishing MCP servers and agent skills on one shared core for many creative apps: Blender, Maya, Houdini, 3ds… |
| [Eradiate](https://www.eradiate.eu) | watch | A radiative transfer simulation package in Python and C++17 for the Earth observation community, running on a radiometric… |
| [Hugging Face Jobs (`hf jobs` CLI)](https://huggingface.co/docs/hub/jobs) | watch | Runs a command, Docker image or single-file Python script on Hugging Face CPUs or GPUs with one CLI call, streaming logs back. |
| [kerrz](https://pypi.org/project/kerrz/) | watch | A general-relativistic ray-tracing library and black hole toolkit with a C library, Python bindings and a higher-level Python… |
| [NVIDIA Omniverse kit-usd-agents (USD Code, Kit, OmniUI, Isaac Sim MCP servers)](https://github.com/NVIDIA-Omniverse/kit-usd-agents) | watch | Four official MCP servers that give coding agents searchable API knowledge and code examples: USD Code (7 tools), Kit (12)… |
| [NVIDIA ovrtx and ovphysx (Omniverse libraries in NVIDIA Agent Toolkit)](https://github.com/NVIDIA-Omniverse/ovrtx) | watch | Announced at SIGGRAPH on 20 July 2026: NVIDIA Agent Toolkit now includes Omniverse libraries as agent tools and skills. |
| [OpenUSD MCP servers (dcc-mcp-openusd, openusd-mcp)](https://github.com/dcc-mcp/dcc-mcp-openusd) | watch | Two small community MCP servers on top of usd-core. |
| [RenderMan 27 (Non-Commercial)](https://renderman.pixar.com/tech-specs) | watch | Pixar's production renderer. |
| [RunPod (official MCP server, runpodctl CLI, Runpod SDK, skills plugin)](https://docs.runpod.io/get-started/mcp-servers) | watch | Rents GPU containers ('Pods') and scale-to-zero Serverless workers billed by the second, including consumer RTX 4090/5090 cards… |
| [Sceneplane](https://sceneplane.online/) | watch | Public-beta service that runs Blender in isolated cloud workers behind one remote MCP endpoint. |
| [SkyPilot (multi-cloud job launcher with agent skill)](https://docs.skypilot.ai/en/latest/getting-started/skill.html) | watch | An open-source CLI that launches clusters and batch jobs from one YAML file on whichever configured cloud has the GPU, with… |
| [three-gpu-pathtracer](https://github.com/gkjohnson/three-gpu-pathtracer) | watch | Path tracing renderer and utilities for three.js built on three-mesh-bvh. |
| [tinyvdb](https://github.com/syoyo/tinyvdb) | watch | Lightweight library that reads and writes OpenVDB and NanoVDB files, converts meshes to SDFs and does sparse-grid operations… |
| [usd-core (OpenUSD Python bindings)](https://pypi.org/project/usd-core/) | watch | Pip-installable core OpenUSD libraries (the pxr Python module) for reading, composing and writing USD stages. |
| [Vast.ai (vastai CLI and agent skill)](https://docs.vast.ai/guides/get-started/agents) | watch | A marketplace of GPU machines from many hosts, rented per second at host-set prices and driven by a CLI: search offers, create… |
| [Voyager Cloud GPUs (vork cloud)](https://voyager.so/vork/cloud) | watch | Lets an agent lease a ray-tracing cloud GPU, push a scene folder, run commands such as vork or Blender on it, pull the results… |

Skipped: Cinema 4D 2026.4 built-in MCP server; LuxCoreRender (pyluxcore); pbrt-v4.

## Web real-time 3D

| Tool | Verdict | What it does |
|---|---|---|
| [@takram/three-atmosphere](https://github.com/takram-design-engineering/three-geospatial/blob/main/packages/atmosphere/WEBGPU.md) | pilot | Precomputed atmospheric scattering for three.js: limb glow, aerial perspective, and sky from physics. |
| [agent-browser (--webgpu preset)](https://agent-browser.dev/webgpu) | pilot | A native Rust CLI that gives an agent a browser it drives one command at a time, returning accessibility-tree snapshots… |
| [Mediabunny (CanvasSource)](https://mediabunny.dev/llms.txt) | pilot | Mediabunny is a zero-dependency TypeScript library for reading, writing and converting media in the browser. |
| [three.js official docs for language models (llms.txt)](https://threejs.org/docs/llms.txt) | pilot | Official plain-text documentation written for code-generating models. |
| [three.js upgrade from r171 (a prerequisite, not a tool)](https://github.com/mrdoob/three.js) | pilot | Releases after r171 add building blocks the game's planets and volumetrics can use directly: a RaymarchingBox TSL helper… |
| [Three.js WebGPU Skill Pack (linegel/threejs-complete-set-of-skill)](https://threejs-skills.com/) | pilot | A pack of 27 agent skills targeting three.js r185.1 native WebGPU/TSL. |
| [tsl-textures](https://github.com/boytchev/tsl-textures) | pilot | A collection of procedural textures written in TSL that are generated on the GPU at run time and assigned to node-material… |
| [webgpu-threejs-tsl skill (dgreenheck/webgpu-claude-skill)](https://github.com/dgreenheck/webgpu-claude-skill) | pilot | An Agent Skill that teaches coding agents current WebGPU and TSL patterns in three.js. |
| [@babylonjs/mcp-servers](https://doc.babylonjs.com/toolsAndResources/mcpServers) | watch | An official suite of local stdio MCP servers, one per Babylon.js authoring tool: Node Material, Node Geometry, Node Render… |
| [@pmndrs/sky](https://github.com/pmndrs/sky) | watch | A WebGPU-only sky, lighting and atmosphere system for three.js based on Hillaire's EGSR 2020 technique, validated against his… |
| [@rendergl/headless-three-webgpu (rgl CLI)](https://github.com/juniorxsound/headless-three-webgpu) | watch | Renders three.js WebGPU scenes in Node on Dawn to PNG images, videos and GIFs with no browser. |
| [@takram/three-clouds](https://github.com/takram-design-engineering/three-geospatial/tree/main/packages/clouds) | watch | Geospatial volumetric clouds with cloud shadows (beer shadow maps), light shafts, haze and temporal upscaling. |
| [CCapture.js 2.0](https://github.com/spite/ccapture.js) | watch | A ground-up rewrite of the classic CCapture.js. |
| [dgreenheck/webgpu-black-hole (reference implementation)](https://github.com/dgreenheck/webgpu-black-hole) | watch | A standalone Three.js WebGPU/TSL demo of a non-rotating Schwarzschild black hole. |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | watch | HyperFrames turns plain HTML compositions into deterministic MP4, MOV, WebM, GIF, PNG-sequence or HLS output: the renderer… |
| [naga-cli](https://github.com/gfx-rs/wgpu/blob/trunk/naga/README.md) | watch | Command-line front end for naga, the shader translator and validator used by wgpu and Firefox. |
| [PlayCanvas Editor MCP Server](https://github.com/playcanvas/editor-mcp-server) | watch | Lets an agent automate the PlayCanvas Editor and check that scenes run. |
| [puppeteer-capture](https://github.com/alexey-pelykh/puppeteer-capture) | watch | A Puppeteer plugin that records a whole page to video by requesting each frame on demand through Chrome's… |
| [Rayzee](https://github.com/atul-mourya/rayzee-renderer) | watch | A real-time WebGPU path tracing engine built on three.js with full PBR materials (clear coat, sheen, iridescence, glass… |
| [Remotion + @remotion/three (<ThreeWebGPUCanvas>) + Remotion Agent Skills](https://www.remotion.dev/docs/three-webgpu-canvas) | watch | Remotion renders React compositions to video by opening each frame in headless Chrome and encoding the result. |
| [Spline V2: official Spline MCP Server (hosted and desktop) plus Spline Agent Skill](https://docs.spline.design/generate/spline-mcp-server.md) | watch | Spline V2 launched on 20 August 2026 (changelog dated 21 August): the editor was rebuilt on WebGPU with a TSL-based backend… |
| [Three.js Resources MCP](https://threejsresources.com/mcp) | watch | A free, read-only remote MCP server with 16 tools: version-stamped three.js guides and code snippets, a tools and showcase… |
| [ThreeDog.js](https://github.com/penstic123-code/ThreeDog.js-Game-Engine) | watch | An MIT 3D web game engine built on three.js and designed to be driven by coding agents. |
| [webgpu-skyscape (reference port of takram clouds to WGSL on Three.js WebGPURenderer)](https://github.com/nagoya0/webgpu-skyscape) | watch | A WebGPU-only browser flight demo that pairs the takram WebGPU atmosphere with its own port of takram's volumetric clouds… |

Skipped: webgpu-sky-atmosphere.

## Materials, environments, and space data

| Tool | Verdict | What it does |
|---|---|---|
| [ambientCG API v3](https://docs.ambientcg.com/api/v3/) | adopt | Read-only JSON API over ambientCG's CC0 library. |
| [NASA EPIC API (daily full-disc Earth photographs)](https://epic.gsfc.nasa.gov/about/api) | adopt | Real photographs of the whole Earth, each with the exact camera and Sun positions. |
| [NASA Image and Video Library API](https://images.nasa.gov/docs/images.nasa.gov_api_docs.pdf) | adopt | Keyless search API over NASA's public image and video library. |
| [NASA Scientific Visualization Studio API](https://svs.gsfc.nasa.gov/help/) | adopt | Keyless JSON API over the SVS archive: a search endpoint, a per-page endpoint listing every media file with dimensions, and a… |
| [Physically Based API v2](https://physicallybased.info) | adopt | An open database of physically based reference values, each entry linked to a published source. |
| [Poly Haven API](https://polyhaven.com/our-api) | adopt | Free public REST API over the Poly Haven library of CC0 HDRIs, PBR texture sets and 3D models. |
| [AT-HYG star catalogue v4.0](https://codeberg.org/astronexus/athyg) | pilot | A merged catalogue of over 2.5 million stars as a gzip CSV, with nearly 99% carrying Gaia DR3 distances and 92% full 3D… |
| [Brush (cross-platform Gaussian splat trainer)](https://github.com/ArthurBrussee/brush) | pilot | Trains 3D Gaussian splats from COLMAP or Nerfstudio-format datasets using WebGPU-compatible tech, so it runs on AMD, Nvidia… |
| [Gaia Sky](https://gaia.ari.uni-heidelberg.de/gaiasky/docs/master/) | pilot | Open-source 3D universe software built on Gaia data with support for more than a billion objects. |
| [Helioviewer API](https://api.helioviewer.org/docs/v2/) | pilot | Public API over solar observatory imagery (SDO, SOHO, STEREO, Solar Orbiter, PUNCH and others). |
| [Spark 2.4 (@sparkjsdev/spark)](https://github.com/sparkjsdev/spark) | pilot | Three.js library that renders Gaussian splats alongside meshes with correct sorting, per-splat animation and editing, and a GPU… |
| [SplatTransform (@playcanvas/splat-transform)](https://github.com/playcanvas/splat-transform) | pilot | The gltf-transform equivalent for Gaussian splats: reads PLY, compressed PLY, SOG, SPZ, SPLAT, KSPLAT and LCC and writes PLY… |
| [World Labs Marble World API](https://docs.worldlabs.ai/api) | pilot | REST API that generates a persistent 3D world from text, an image, a panorama, several posed images or a video in about five… |
| [yt (astrophysical volume analysis and rendering)](https://yt-project.org/doc/visualizing/volume_rendering.html) | pilot | Python toolkit for analysing and volume-rendering astrophysical simulation data such as galaxies and gas clouds. |
| [3D Texel MCP server](https://github.com/Gatyh/3dtexel-mcp) | watch | MCP server with 15 tools to search and download about 7,000 assets (over 1,600 free CC0 handmade materials) and to generate PBR… |
| [black-hole (Kerr black hole CLI renderer, IakOBiaN)](https://github.com/IakOBiaN/black-hole) | watch | Python and Numba renderer that traces light backwards through Kerr spacetime to produce black hole stills and animations with a… |
| [Blockade Labs Skybox AI API](https://docs.blockadelabs.com/api/) | watch | REST API that generates 360 equirectangular skyboxes from a prompt and a style, returning the image (8192x4096 on Model 3… |
| [CGAxis MCP (remote catalogue server and CGAxis Hub server)](https://cgaxis.com/mcp/) | watch | Two MCP servers from the CGAxis asset library. |
| [Comfy Cloud MCP server (official)](https://docs.comfy.org/development/cloud/mcp-server) | watch | Hosted MCP server that lets an agent search templates, models and nodes, build and submit ComfyUI workflows, and fetch outputs… |
| [Gaea 2 (Gaea.Build.exe command line builds)](https://docs.quadspinner.com/Guide/Build/Swarm.html) | watch | Node-based terrain and erosion tool whose build engine can run a .tor project from the command line with overridable variables… |
| [Material Maker 1.8 (CLI export) with community Material Maker MCP](https://github.com/RodZill4/material-maker/releases) | watch | Free Godot-based procedural material tool in the Substance Designer mould; .ptex node graphs export PBR map sets for Blender… |
| [OpenSpace](https://github.com/OpenSpace/OpenSpace/releases) | watch | Open-source interactive visualisation of the known universe with a Lua scripting console, property animation and session… |
| [Sketchfab Data API and Download API](https://sketchfab.com/developers/download-api) | watch | REST API to search Sketchfab's library and download models that creators marked downloadable; the docs cite over one million… |
| [SpAItial Echo developer API](https://spaitial.ai/developers) | watch | REST API that generates Gaussian splat worlds from a prompt, image or panorama and delivers SPZ or SOG files asynchronously… |
| [Terragen 4 (command line render and RPC)](https://planetside.co.uk/terragen-price-list/) | watch | Offline renderer specialised in whole-planet terrain, physically based atmospheres and volumetric clouds, widely used for film… |
| [Three.js native GaussianSplat (r186+) and Spark Radix 0.0.1](https://threejs.org/docs/pages/GaussianSplat.html) | watch | Three.js r186 added an official GaussianSplat addon written in TSL, described as 'A minimal renderer for 3D Gaussian splat… |
| [threenative-asset-mcp](https://github.com/ThreeNativeHQ/threenative-asset-mcp) | watch | A stdio MCP server that lets an agent search, inspect and download 3D models, textures, HDRIs, animations and audio from many… |

Skipped: gsplat (Nerfstudio); InstaMAT (Pipeline CLI and SDK); Ubisoft CHORD (PBR material estimation).

## Generated 3D assets

| Tool | Verdict | What it does |
|---|---|---|
| [Hugging Face MCP Server (official, remote)](https://huggingface.co/docs/hub/hf-mcp-server) | adopt | Official remote MCP server that connects a coding agent to the Hugging Face Hub and lets it call MCP-enabled Gradio Spaces as… |
| [fal MCP server and model API (multi-vendor 3D generators, pay per run)](https://fal.ai/docs/model-apis/mcp) | pilot | A hosted MCP server that lets an agent search fal's catalogue, read a model's schema, check its price, and submit and poll jobs. |
| [gradio_client / @gradio/client (direct calls to untagged official Spaces: microsoft/TRELLIS.2, tencent/Hunyuan3D-2.1)](https://www.gradio.app/docs/python-client/client) | pilot | Official Python and JavaScript clients that call any public Gradio Space's API from a script and download the output files to… |
| [hf CLI and the hf-cli agent skill (huggingface_hub, huggingface/skills)](https://huggingface.co/docs/hub/agents-cli) | pilot | The official Hugging Face command-line tool and a generated skill file that teaches coding agents to use it. |
| [Meshy (MCP server, CLI, and skills)](https://docs.meshy.ai/api/ai) | pilot | Hosted generator that turns a prompt, one image or several views into a textured mesh, then remeshes, UV-unwraps, converts… |
| [Tripo CLI (tripo-cli) with built-in MCP server and bundled agent skill](https://developers.tripo3d.ai/en/docs/cli) | pilot | Official command line for the Tripo v3 API: one command detects prompt, image, multi-view or model input, shows a cost plan… |
| [AutoRemesher 1.2](https://github.com/huxingyi/autoremesher) | watch | Open-source remesher that converts dense triangle meshes, including AI-generated ones, into quad meshes at a target quad count. |
| [Hyper3D Rodin Gen-2.5 API with official rodin3d-skills](https://docs.hyper3d.ai/) | watch | HTTP API that creates textured 3D assets from one to five images or a text prompt, in tiers from Extreme-Low to Extreme-High. |
| [MCP-enabled helper Spaces for the asset pipeline (image, background removal, extra views, PBR maps, depth/normals, upscaling, alternative image-to-mesh)](https://huggingface.co/spaces?filter=mcp-server) | watch | A shortlist of running, MCP-tagged ZeroGPU Spaces that cover the steps around 3D generation: making the input image, cutting… |
| [Pixal3D (open weights)](https://github.com/TencentARC/Pixal3D) | watch | A 2026 image-to-3D model built on the TRELLIS.2 backbone that produces pixel-aligned textured GLB meshes from one image, with a… |
| [QuadWild-BiMDF](https://github.com/cgg-bern/quadwild-bimdf) | watch | Research-grade quad remesher that traces feature lines and builds a quad layout from patches, extended with a faster flow… |
| [Scenario for Blender](https://github.com/scenario-labs/blender-plugin) | watch | Blender extension that generates AI images, video, 3D models and PBR materials in the viewport and exposes a local MCP server… |
| [Scenario MCP server and scenario-labs/skills](https://help.scenario.com/en/articles/getting-started-with-the-scenario-mcp-server) | watch | Hosted MCP server giving an agent access to hundreds of image, video, audio and 3D models with dry-run cost estimates. |
| [Sloyd 3D Generation API](https://www.sloyd.ai/api) | watch | Plain REST API for text-to-3D, image-to-3D and multi-image-to-3D with a target face count up to 500,000, quad or triangle… |
| [TRELLIS.2 (open weights) with Apple Silicon ports trellis-mac and trellis-silicon](https://github.com/microsoft/TRELLIS.2) | watch | A 4B-parameter image-to-3D model that outputs a GLB with base colour, roughness, metallic and opacity, at 512 to 1536 voxel… |
| [TRELLIS.2 Text-to-3D Space via MCP (prithivMLmods/TRELLIS.2-Text-to-3D), with trellis-community/TRELLIS as fallback](https://huggingface.co/spaces/prithivMLmods/TRELLIS.2-Text-to-3D) | watch | A community Space that chains Z-Image-Turbo (text to image) with Microsoft's TRELLIS.2-4B (image to 3D) and returns a textured… |
| [UniRig and SkinTokens (open auto-rigging models)](https://github.com/VAST-AI-Research/UniRig) | watch | Models that predict a skeleton and skinning weights for an arbitrary mesh and write a rigged GLB or FBX. |

Skipped: gltfpack and meshoptimizer 1.3; Hunyuan3D 2.1 (open weights) and community Mac port; Kimodo (text-to-motion); Stability AI Stable Fast 3D and SPAR3D (API and open weights); xatlas via xatlas-python.

## CAD, 3D printing, and electronics

| Tool | Verdict | What it does |
|---|---|---|
| [3MF Import/Export for Blender (Clonephaze)](https://extensions.blender.org/add-ons/threemf-io/) | adopt | Adds 3MF import and export to Blender with slicer-specific data: multi-material paint (MMU) segmentation, filament slot… |
| [build123d](https://github.com/gumyr/build123d) | adopt | A Python parametric B-rep modelling framework on the Open Cascade kernel for 2D and 3D CAD. |
| [kicad-cli (KiCad 10)](https://docs.kicad.org/10.0/en/cli/cli.html) | adopt | The official KiCad command line. |
| [trimesh](https://github.com/mikedh/trimesh) | adopt | A pure-Python library for loading and analysing triangle meshes with a focus on watertight surfaces. |
| [agentcad](https://agentcad.dev/) | pilot | The agent writes build123d Python scripts (CadQuery is an optional compatibility mode) and agentcad runs them, exports STEP and… |
| [build123d-mcp](https://github.com/pzfreo/build123d-mcp) | pilot | An MCP server that runs build123d code in a persistent, sandboxed session. |
| [estampo (formerly fabprint)](https://github.com/estampo/estampo) | pilot | A build system for 3D prints: parts, orientation, filament slots, slicer engine version and profiles live in one TOML file, and… |
| [FreeCAD MCP](https://github.com/neka-nat/freecad-mcp) | pilot | Controls a running FreeCAD from an MCP client through an addon and a small RPC server. |
| [kicad-happy](https://github.com/aklofas/kicad-happy) | pilot | Eleven agent skills backed by standalone Python scripts that parse KiCad schematics, boards and Gerbers and report on them… |
| [kicad-mcp-pro](https://github.com/oaslananka/kicad-mcp-pro) | pilot | An MCP server for KiCad schematic, PCB, ERC/DRC, DFM and manufacturing review. |
| [Manifold (manifold3d, manifold-3d)](https://github.com/elalish/manifold) | pilot | A geometry library for creating and combining solid triangle meshes that guarantees manifold output. |
| [mcp-3D-printer-server](https://github.com/DMontgomery40/mcp-3D-printer-server) | pilot | An MCP server that connects an agent to printers through Bambu Lab LAN, OctoPrint, Klipper/Moonraker, PrusaLink, Duet, Repetier… |
| [mcp-server-kicad](https://github.com/ProductOfAmerica/mcp-server-kicad) | pilot | MCP server with 109 tools for KiCad: schematic capture, PCB layout, ERC and DRC, autorouting, and Gerber, BOM and 3D exports. |
| [Slicer command lines (PrusaSlicer, OrcaSlicer, Bambu Studio)](https://github.com/bambulab/BambuStudio/wiki/Command-Line-Usage) | pilot | The desktop slicers can be run without the GUI to orient, arrange and slice a model into a printable file. |
| [SolidCraft](https://github.com/tangency-labs/solidcraft) | pilot | A parametric CAD application written in Rust (sketches, constraints, solid features, a feature timeline) that runs as a desktop… |
| [text-to-cad](https://github.com/earthtojake/text-to-cad) | pilot | An agent plugin in which the agent writes parts and assemblies as Python scripts on build123d/OpenCASCADE, builds them and… |
| [tscircuit with the tscircuit agent skill](https://github.com/tscircuit/tscircuit) | pilot | Circuit boards written as TypeScript and React elements such as <chip> and <trace>, with schematic, PCB and 3D preview. |
| [atopile](https://github.com/atopile/atopile) | watch | A declarative .ato language and ato toolchain that compiles circuit modules into a KiCad board file plus BOM, fabrication… |
| [Autodesk Fusion Compute MCP Server (cloud, public beta)](https://help.autodesk.com/view/ADSKMCP/ENU/?guid=ADSKMCP_FusionComputeMcp_autodesk_fusion_compute_mcp_html) | watch | A remote MCP server that runs Fusion headless on Autodesk's cloud through the Fusion Automation API, so an agent can author and… |
| [Autodesk Fusion MCP Server (local, built into Fusion desktop)](https://help.autodesk.com/view/ADSKMCP/ENU/?guid=ADSKMCP_FusionDesktopMcp_autodesk_fusion_mcp_server_html) | watch | Turns a running Fusion desktop session into a local MCP endpoint so an agent can do real-time modeling and run Fusion commands… |
| [BenchCAD](https://benchcad.com) | watch | A benchmark of 17,900 execution-verified CadQuery programs across 106 industrial part families, with four tasks: visual… |
| [CadQuery with cadquery-mcp](https://github.com/CadQuery/cadquery-contrib/tree/master/mcp-server) | watch | CadQuery is the older Python B-rep scripting library on the same kernel as build123d. |
| [Copperhead](https://github.com/copperheadhq/copperhead) | watch | A Node CLI that works on an existing KiCad repository the way a coding agent works on code: copperhead do "<change>" edits… |
| [KiCAD-MCP-Server](https://github.com/mixelpixx/KiCAD-MCP-Server) | watch | An MCP server for KiCad PCB design automation: project setup, schematic editing, component placement, routing, DRC/ERC and… |
| [kicad-tools](https://github.com/rjwalters/kicad-tools) | watch | Standalone Python tools that parse and edit KiCad schematic and PCB files without a running KiCad, with JSON output for agents. |
| [mcp-printable](https://github.com/AaronGoldsmith/mcp-printable) | watch | An MCP server aimed at printable geometry rather than general modelling. |
| [MeshLib](https://github.com/MeshInspector/MeshLib) | watch | A 3D geometry SDK for booleans, mesh repair, decimation, offsets, point-cloud triangulation and registration. |
| [Onshape FeatureScript MCP Server (Onshape Labs)](https://www.onshape.com/en/blog/featurescript-mcp-server-enables-text-code-cad) | watch | An official remote MCP server that lets an AI client generate, insert, run, check and revise FeatureScript, the language… |
| [Onshape MCP servers (hedless, altendky)](https://github.com/hedless/onshape-mcp) | watch | Community MCP servers that drive Onshape through its REST API. |
| [OpenSCAD CLI with openscad-mcp](https://github.com/robertcoop/openscad-mcp) | watch | OpenSCAD compiles a small declarative script to STL, 3MF or PNG from the command line. |
| [OpenVCAD (pyvcad slicer project compilers)](https://matterassembly.org/OpenVCAD-Docs/v3/guides/compilers/slicer-project.html) | watch | A Python library for volumetric, functionally graded multi-material design. |
| [OrcaSlicer MCP](https://github.com/maxellis/orcaslicer-mcp) | watch | Connects an MCP client to a running OrcaSlicer 2.5 so an agent can read and change settings, switch presets, compare slice time… |
| [OwlCAD MCP server](https://owlcad.com/mcp-server) | watch | A browser-based parametric CAD tool for printable parts, released in beta around the end of September 2026. |
| [Parametric CAD Bench v3 and freecad-validator](https://cadbench.ai/) | watch | A 100-task benchmark of complete model-plus-agent systems authoring native parametric models in a pinned FreeCAD environment… |
| [PartCAD](https://github.com/partcad/partcad) | watch | A package manager and text spec for hardware: a Git repo with a partcad.yaml declares parts and assemblies from build123d… |
| [pcb-enclosure-generator](https://github.com/sc000byd00/pcb-enclosure-generator) | watch | Generates a 3D-printable enclosure from a short YAML description or directly from a .kicad_pcb file, reading the outline… |
| [PrintMCP (Thingiverse search and download via the official API)](https://pypi.org/project/printmcp/) | watch | An MCP server with three independent levels: search and download models from Thingiverse through its REST API, slice with… |
| [SubCraft with subcraft-mcp (pending pull request)](https://github.com/Aalzard/subcraft) | watch | An open-source Rust texture-painting application in the spirit of Substance Painter: layered PBR painting, fill layers, masks… |
| [Wokwi CLI](https://github.com/wokwi/wokwi-cli) | watch | Runs Wokwi microcontroller simulations from a project folder, mainly for CI, with logic-analyser export and GDB debugging. |
| [Zoo MCP and Zoo CLI (KCL)](https://github.com/KittyCAD/zoo-mcp) | watch | Zoo's official MCP server executes KCL (Zoo's CAD language) on the hosted geometry engine, with modelling sessions, CAD file… |

## Architecture and interiors

| Tool | Verdict | What it does |
|---|---|---|
| [IfcOpenShell](https://docs.ifcopenshell.org/) | adopt | The reference open-source library for reading, creating and editing IFC building models from Python. |
| [ifc-lite (@ifc-lite/cli, @ifc-lite/mcp, @ifc-lite/sdk)](https://github.com/louistrue/ifc-lite) | pilot | A browser-and-Node IFC toolkit: parse, query, validate, edit, create and export building models, with a Rust core compiled to… |
| [RhinoAI (official McNeel MCP for Rhino and Grasshopper)](https://mcneel.github.io/RhinoAI/) | pilot | McNeel's own plugin that connects Rhino and Grasshopper to external AI agents over MCP. |
| [Sweet Home 3D MCP plugin (sweethome3d-mcp-server)](https://github.com/grimashevich/sweethome3d-mcp-server) | pilot | A plugin that embeds an HTTP MCP server inside Sweet Home 3D, a free Java interior design app. |
| [Archicad Public MCP Server (official, Beta)](https://www.graphisoft.com/en-us/plans-and-products/ai-solutions/) | watch | Lets desktop AI tools connect to a running Archicad project through an MCP server, in the same way Archicad's own AI Assistant… |
| [Autodesk Revit MCP Server (official, Tech Preview)](https://help.autodesk.com/view/ADSKMCP/ENU/) | watch | Autodesk's own local MCP server for 'querying, analyzing, and modifying Autodesk Revit 2027.2 models'. |
| [Chaos MCP Servers (V-Ray, Cosmos, Anima)](https://www.chaos.com/chaos-mcp-servers) | watch | Released with V-Ray 7 Update 5 (blog dated 5 November 2026). |
| [D5 Lite 'Connect External AI Agents' (D5LiteWorkflowCli)](https://docs.d5render.com/lite/ai-agent-connection) | watch | A beta feature of D5 Lite, the in-host version of D5 Render for SketchUp, Rhino and Revit. |
| [Infinigen / Infinigen Indoors](https://github.com/princeton-vl/infinigen) | watch | A research system that procedurally generates photorealistic 3D scenes with Blender. |
| [Luw.ai MCP](https://github.com/Luvi-io/luw-mcp) | watch | Hosted AI image tools for interiors, exteriors and landscapes: redesign from photos, sketch-to-render… |
| [Pascal Editor (@pascal-app/cli, @pascal-app/mcp)](https://github.com/pascalorg/editor) | watch | A local-first building editor built on React Three Fiber and WebGPU, with native nodes for sites, levels, walls, slabs, roofs… |
| [Planner 5D Public API](https://planner5d.com/reference/public-api) | watch | An HTTP API over the Planner 5D interior design platform. |
| [Speckle (specklepy SDK and hosted data hub)](https://speckle.systems/pricing/) | watch | A cloud hub that moves geometry and BIM data between Revit, Rhino, Archicad, Blender and other tools through connectors, with… |
| [tapir-archicad-mcp](https://github.com/SzamosiMate/tapir-archicad-MCP) | watch | Wraps the community Tapir API and the official Archicad JSON API as 191+ commands behind a small discovery interface: list… |
| [That Open Engine (@thatopen/components, @thatopen/fragments, web-ifc)](https://docs.thatopen.com/intro) | watch | A set of open-source JavaScript libraries for building BIM applications on top of Three.js: IFC import and export, a compact… |
| [Trimble SketchUp Connector (official hosted MCP)](https://news.trimble.com/2026-04-28-Trimble-Links-SketchUp-with-Anthropics-Claude,-Bringing-New-Conversational-AI-powered-Capabilities-to-3D-Modeling) | watch | Announced 28 April 2026. |

Skipped: Twinmotion MCP by ScanBIM Labs.

## Game engines

| Tool | Verdict | What it does |
|---|---|---|
| [gda (godot-agent)](https://github.com/aigengame/godot-agent) | pilot | Godot automation built for agents, shell scripts and CI. |
| [Godot Movie Maker mode (--write-movie)](https://docs.godotengine.org/en/stable/tutorials/animation/creating_movies.html) | pilot | A built-in Godot mode that records non-real-time video from any project with perfect frame pacing: faster hardware only… |
| [Unity CLI and free Unity MCP server (Unity 7 roadmap)](https://unity.com/blog/unite-seoul-keynote-2026-recap) | pilot | At the Unite Seoul 2026 keynote Unity announced Unity 7 and stated that 'Unity CLI and Unity MCP server will be made broadly… |
| [Aura Autopilot](https://github.com/ramenvr/autopilot) | watch | An open-source playtesting system that installs as an editor plugin, launches a play session, reads the project source, has a… |
| [bevy_brp_mcp](https://github.com/natepiano/bevy_brp) | watch | An MCP server for the Bevy Remote Protocol. |
| [godogen](https://github.com/htdt/godogen) | watch | A generator that publishes a thin game repository containing agent instructions and skills; Claude Code or Codex then builds… |
| [Godot AI (hi-godot/godot-ai)](https://github.com/hi-godot/godot-ai) | watch | An MCP server and editor add-on that connects agents to a live Godot editor to build scenes, edit nodes and scripts, wire… |
| [Needle Inspector and Needle MCP server](https://engine.needle.tools/docs/ai/needle-mcp-server) | watch | A Chrome extension that inspects three.js, React Three Fiber and Needle Engine scenes on WebGL or WebGPU renderers: hierarchy… |
| [Summer Engine](https://www.summerengine.com/) | watch | A 2D and 3D game engine marketed as built for agents. |
| [ue-mcp](https://github.com/db-lyon/ue-mcp) | watch | A free MCP server and bridge plugin for an open Unreal Editor project. |
| [Unreal MCP (Epic official plugin, UE 5.8+)](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor) | watch | An MCP server that runs inside the Unreal Editor process so agents such as Claude Code, Codex and Cursor can control the editor… |
| [Unreal Movie Render Queue: command-line rendering and Python executors](https://dev.epicgames.com/documentation/en-us/unreal-engine/using-command-line-rendering-with-move-render-queue-in-unreal-engine) | watch | Renders a Level Sequence or a whole Movie Render Queue asset from the command line without a person operating the editor. |

Skipped: NodeTool (built-in game editor); Roblox Studio built-in MCP server; threejs-game-skills.

## Skill packs and plugins

| Tool | Verdict | What it does |
|---|---|---|
| [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) | pilot | 77 portable SKILL.md skills plus a router that loads the right one per engine and task. |
| [cc-blender-skill](https://github.com/RobLe3/cc-blender-skill) | pilot | About 29 chain-loadable skills with Blender Python recipes for modelling, materials, lighting, cameras, rendering, animation… |
| [Threejs-Awesome-Graphics-Agent-Skills](https://github.com/scottstts/Threejs-Awesome-Graphics-Agent-Skills) | pilot | 24 skills that give an agent concrete implementations for high-end Three.js visuals rather than API basics. |
| [CloudAI-X threejs-skills](https://github.com/CloudAI-X/threejs-skills) | watch | 13 skills covering fundamentals, geometry, materials, lighting, textures, animation, loaders, shaders, post-processing… |
| [Houdini MCP (JTCHE)](https://github.com/JTCHE/houdini-mcp) | watch | Connects agents to SideFX Houdini with tools to inspect and edit node networks, cook, render, run PDG, capture the viewport or… |
| [three-live](https://github.com/google/three-live) | watch | Compiles and runs Three.js code natively on Android, iOS/visionOS and the web, and ships a headless CLI and MCP server that can… |
| [Unity agent plugin and Unity skills](https://github.com/Unity-Technologies/unity-agent-plugin) | watch | Unity's official plugin for third-party agents. |
| [Unreal Engine Skills for Claude Code](https://github.com/EpicGames/unreal-engine-skills-for-claude-code-plugin) | watch | A Claude Code plugin that drives the Unreal Editor through Unreal's own built-in MCP server running inside the editor. |

## New launches

| Tool | Verdict | What it does |
|---|---|---|
| [Gemini Omni Flash (gemini-omni-1.2-flash)](https://aistudio.google.com/docs/video) | watch | Google's current video model in the Gemini API. |
| [Genie 4](https://deepmind.google/models/genie/) | watch | World model that generates interactive environments a user can move through for a few minutes. |
| [Intangible MCP](https://intangible.ai/mcp) | watch | A browser 3D studio with three stages: Build (assemble a set from an asset library, CAD and references), Compose (place cameras… |
| [Runway API with Runway Dev MCP and skills](https://docs.dev.runwayml.com/) | watch | One API for several video models: Runway gen4.5 (image-to-video), Aleph 2.0 (video-to-video), Kling 4.0, Seedance 2.5 and Veo… |
| [Voyager MCP (media generation connector)](https://docs.voyager.so/connect/claude.md) | watch | Remote MCP server that adds 27 tools to Claude, ChatGPT or Codex, including generate_image, generate_video and generate_3d… |

Skipped: PlayCanvas Director; rig-worker; vgpu 0.6.0 (update to an adopted tool).
