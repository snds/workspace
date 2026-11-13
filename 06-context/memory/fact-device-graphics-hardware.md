---
type: fact
description: "Graphics hardware per device: the Windows PC `Enterprise` has an NVIDIA RTX 5090; the MacBook Pros are Apple Silicon; cloud sessions have no GPU. Decides where a GPU-gated tool or a real-time measurement can run."
created: 2026-11-10
confidence: medium
relations:
  relates-to: ["[[fact-machine-layer-installs]]", "[[decision-capability-trials]]"]
---

## For future agent
- **TL;DR:** GPU work that needs NVIDIA (CUDA, OptiX, Vulkan ray tracing, RenderDoc, PIX) runs on the
  Windows PC `Enterprise` (RTX 5090). Metal work runs on the MacBook Pros. A cloud session has no GPU.
- **As of:** 2026-11 · **Status:** current

## The fleet, by graphics hardware

| Device (`devices.json` id) | GPU | Source |
|---|---|---|
| `enterprise-pc` (Windows) | NVIDIA RTX 5090 | Sean, 2026-11-10 (stated in a session). `model-gateway.json` already records a model tested on "the RTX 5090" on 2026-11-07. |
| `personal-mbp`, `work-mbp` (macOS) | Apple Silicon, Metal | Assumed from the device rows; the chip generation and macOS version are not recorded here. |
| `cloud` | none | Measured in a cloud session on 2026-11-10: no `nvidia-smi`, no Vulkan driver until Mesa is installed. |

## What it decides

- **Where a tool can run.** NVIDIA-only tools (vork on Windows, Cycles OptiX, CUDA metrics, RenderDoc,
  PIX, local TRELLIS-class generators) go to `enterprise-pc`. Apple-only tools (the macOS 27 Metal
  capture tools) go to a MacBook Pro.
- **Where a real-time measurement counts.** A frame time or a hardware capture taken in a cloud session
  is not evidence: the renderer there is software. Stamp every measurement with the device.
- **What a cloud session can still do.** CPU renders (Cycles, vork with `VORK_GPU=cpu`), image
  measures, file conversion, and every probe that needs no GPU.

Still unknown: the macOS versions. vork needs macOS 26, and Apple's `gpucapture` needs macOS 27.
