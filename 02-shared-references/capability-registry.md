---
title: Capability Registry
spec_version: "1.0"
status: canonical
aliases: [capability-registry, capabilities]
---

# Capability Registry

The **single source of truth** for external tool dependencies (MCP servers and CLIs) that
skills can require. A skill declares `requires: [<capability-id>]` in its frontmatter; the
details of how to **detect**, **install**, and **fall back** live here — never duplicated into
the skill. See [[skill-frontmatter]] → "Capability requirements" for the field; the runtime protocol is
"Capability preflight" below ([[AGENTS]] keeps a three-line pointer to it).

## Capability preflight

Some skills declare `requires: [<capability-id>]` — an external **MCP server** or **CLI** they need
(e.g. `figma-mcp`, `agent-browser`, `ffmpeg`). Surfaces differ in what's installed, so before you use
that tool you **preflight** the capability. The id resolves in
`02-shared-references/capability-registry.md`, which holds the detection probe, per-surface install
command, and fallback — never hard-coded into the skill.

```
preflight(skill):
  for cap_id in skill.requires:                       # also in registry: skills[name].requires
    cap = capability_registry[cap_id]
    present = (cap.kind == "mcp")  ? a tool matching cap.detect.match exists in YOUR tool surface
                                   : shell(cap.detect.probe) exits 0     # cli/env
    if present: continue
    else: apply cap.fallback —
       degrade → proceed with the reduced path in cap.fallback_note (tell the user what's degraded)
       block   → stop the tool step; surface cap.install[<this surface>]; ask the user to install
       route   → hand off to cap.fallback_skill
```

The rule: **never call a required tool without confirming it's there, and never fail silently.** An
absent dependency produces a clear "missing X — here's how to install it, or here's the degraded path,"
identically on Claude Code, Cursor, or any MCP client. Detection is surface-agnostic: for MCP, inspect
*your own available tools* (including tool-search/deferred ones) for the name pattern; for CLIs, a
`command -v` probe.

**Look up one entry, not the file.** `python3 09-tools/capability-trial.py cap <id>` prints one
capability and its trial. This file is long; do not ingest it to resolve one id.

**Status.** An entry may carry `"status": "pilot"` or `"adopted"`; absent means adopted. A pilot is
on trial, and using it comes with one duty: record what it did. See
[Capability trials](#capability-trials) below.

The fenced `json` block below is canonical and machine-read by `09-tools/validate-capabilities.py`.
The prose under each heading is the human mirror — keep them in sync (the validator checks that
every id in the JSON is documented and that `powers` + `route` targets are real skills).

```json
{
  "spec_version": "1.0",
  "mcp_ignore": ["computer-use", "node_repl"],
  "capabilities": {
    "figma-mcp": {
      "kind": "mcp",
      "config_names": ["*figma*"],
      "expect": {"*": ["claude-code", "cursor", "codex"]},
      "provides": "Figma Dev Mode access — read the current selection, variables/tokens, screenshots, and code-connect mappings.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*figma*" },
      "_detect_note": "Match anywhere in the tool name, not just the server segment: Claude Code mounts this server under a UUID (mcp__<uuid>__use_figma), so the old mcp__*figma*__* pattern reported the capability ABSENT while it was live (2026-09-15).",
      "install": {
        "claude-code": "Enable Figma Desktop → Preferences → Enable Dev Mode MCP Server, then `claude mcp add` the local server; or `claude mcp add --transport http figma <url> --scope user`.",
        "cursor": "Cursor → Settings → MCP → add the Figma Dev Mode MCP server.",
        "codex": "Add an `[mcp_servers.figma]` entry to `~/.codex/config.toml` (or `codex mcp add`). Codex desktop bundles its CLI: when `codex` is not on PATH, use the binary inside the ChatGPT app bundle (`Contents/Resources/codex`).",
        "claude-chat": "claude.ai → Settings → Connectors → add the Figma connector (remote MCP), signed in with the personal account.",
        "gemini": "Add the server under `mcpServers` in `~/.gemini/settings.json` (or `gemini mcp add`).",
        "copilot": "VS Code: MCP: Add Server (user or `.vscode/mcp.json`). Copilot CLI: `/mcp add`.",
        "generic": "Run the Figma Dev Mode MCP server and connect your MCP client to it."
      },
      "fallback": "degrade",
      "fallback_note": "Proceed without live Figma data: ask the user to paste the frame/spec or export assets, and work from those instead of the canvas.",
      "powers": ["figma-canvas-designer", "figma-design-to-code", "figma-code-connect", "figma-design-specs", "figma-diagramming", "figma-mcp-tool-usage", "figma-source-audit", "spectacular-specs"]
    },
    "specs-cli": {
      "kind": "cli",
      "provides": "Spectacular CLI — deterministic Figma to schema-valid component specs, spec to React and Web Components, render to Figma through a local bridge.",
      "detect": { "method": "shell", "probe": "npx --no-install specs --version" },
      "install": { "any": "npm i -D @directededges/specs-cli ajv@8 ajv-formats@3 yaml  # inside the design system's own repo" },
      "fallback": "degrade",
      "fallback_note": "Level 0 readiness still runs through figma-mcp with 09-tools/figma-specs-readiness.js. Generation and validation have no fallback, so say which levels did not run.",
      "powers": ["spectacular-specs"]
    },
    "blender-mcp": {
      "kind": "mcp",
      "config_names": ["*blender*"],
      "expect": {},
      "provides": "Drive Blender headlessly — author/sim geometry, bake density to VDB/3D-texture, render viewport/thumbnails — for hero 3D/VFX assets that procedural generation can't art-direct.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*Blender*__*" },
      "install": {
        "claude-code": "Run Blender with the MCP add-on (ahujasid/blender-mcp) enabled + connected, then `claude mcp add` it (see 08-knowledge/cross-domain/skill-ecosystem-and-mcp-servers).",
        "generic": "Install the Blender MCP add-on (ahujasid/blender-mcp), enable it in Blender, and connect your MCP client."
      },
      "fallback": "degrade",
      "fallback_note": "No Blender → use procedural generation (fBm/curl noise) for the volume/asset, or ask the user to supply a baked VDB/3D-texture. Procedural is the default path anyway, so this degrades cleanly.",
      "powers": ["vfx-volumetrics"]
    },
    "linear-mcp": {
      "kind": "mcp",
      "config_names": ["linear-personal", "linear-c8"],
      "expect": {"*": ["claude-code", "cursor", "codex"]},
      "provides": "Read and write a Linear workspace — list/create issues, move statuses, apply labels, and comment. The transport for the Open Agent Engine queue, ledger, and receipts.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*linear*__*" },
      "install": {
        "claude-code": "One server per lane, user-scoped so the runner works from any directory: `claude mcp add --transport sse linear-<lane> https://mcp.linear.app/sse --scope user`, then `/mcp` to complete OAuth. Multiple Linear workspaces need SEPARATE auth contexts — Linear scopes one MCP connection to one workspace, so run each through `mcp-remote` with its own config dir: `MCP_REMOTE_CONFIG_DIR=~/.mcp-auth/linear-<lane> npx mcp-remote https://mcp.linear.app/mcp`.",
        "cursor": "User-scope `~/.cursor/mcp.json` (the doctor reads this file, not the marketplace Linear plugin). Name the server `linear-personal` and run it through mcp-remote so tokens land in the lane auth dir. Native SSE (`https://mcp.linear.app/sse`) OAuths into Cursor's store and still reports `not-authed`. Work MBP also adds `linear-c8` with its own dir; Voyager-2.local must not. Template: `00-bootstrap/templates/cursor-mcp.json.example`. Reload MCP, then complete OAuth as `hello@snds.design` (never the Centric Google account).",
        "generic": "Point any MCP client at https://mcp.linear.app/mcp (or /mcp/readonly for read-only reach) and complete the OAuth flow with the account that should read and update agent issues. One connection binds to one workspace.",
        "codex": "One `[mcp_servers.linear-<lane>]` entry per lane in `~/.codex/config.toml`, running `npx mcp-remote https://mcp.linear.app/mcp` with that lane's `MCP_REMOTE_CONFIG_DIR`. Codex desktop bundles its CLI: when `codex` is not on PATH, use the binary inside the ChatGPT app bundle (`Contents/Resources/codex`).",
        "claude-chat": "claude.ai → Settings → Connectors → Linear, authorized as the personal account only. Claude surfaces never carry the employer lane.",
        "gemini": "One `mcpServers.linear-<lane>` entry per lane in `~/.gemini/settings.json`, running mcp-remote with that lane's config dir.",
        "copilot": "VS Code `mcp.json` (user scope) or Copilot CLI `/mcp add`: one server per lane, running mcp-remote with that lane's config dir.",
        "no-mcp": "No MCP on this surface: use the HTTP transport instead — POST https://api.linear.app/graphql with header `Authorization: <LINEAR_API_KEY from the environment>`. Equivalent capability, one extra credential to manage. See [[open-agent-engine]] → Transport."
      },
      "fallback": "degrade",
      "fallback_note": "MCP is the preferred transport, not a requirement. The engine needs only four operations (query / create / update issue, read+update comment by id), so degrade to the HTTP transport: POST https://api.linear.app/graphql with an API key READ FROM THE ENVIRONMENT (LINEAR_API_KEY). Never accept a key pasted into the conversation and never write one into a workspace file. If no key is present in the environment, say so and stop — do not ask for one. Final floor: the loop is runnable by hand in the tracker's web UI, so a surface with neither transport still has a path. Tell the user which transport is in use; a receipt written over HTTP is identical to one written over MCP.",
      "powers": ["open-agent-engine"]
    },
    "agent-browser": {
      "kind": "cli",
      "provides": "Chromium browser automation over CDP — accessibility-tree snapshots, clicks/typing, scraping JS-heavy pages.",
      "detect": { "method": "shell", "probe": "command -v agent-browser" },
      "install": { "any": "npm i -g agent-browser && agent-browser install" },
      "fallback": "degrade",
      "fallback_note": "For static pages, fall back to WebFetch/WebSearch. Interactive or JS-rendered sites (login flows, infinite scroll, SPA dashboards) genuinely need the CLI — tell the user and stop if those are required.",
      "powers": ["web-automation"]
    },
    "ffmpeg": {
      "kind": "cli",
      "provides": "Audio/video decode, frame extraction, transcode, and trimming.",
      "detect": { "method": "shell", "probe": "command -v ffmpeg" },
      "install": {
        "macos": "brew install ffmpeg",
        "linux": "sudo apt-get install -y ffmpeg",
        "windows": "winget install Gyan.FFmpeg"
      },
      "fallback": "block",
      "fallback_note": "Frame extraction / transcode has no portable fallback — surface the install command and stop. For visual-prove-engine specifically, only the `vqa motion --video` input path needs it; a pre-extracted `--frames` directory works without ffmpeg.",
      "powers": ["reference-video-review", "render-qa-toolkit", "visual-prove-engine"]
    },
    "python-imaging": {
      "kind": "cli",
      "provides": "NumPy + Pillow in the active python3 — array math and PNG decode/encode, the substrate for deterministic pixel measurement.",
      "detect": { "method": "shell", "probe": "python3 -c 'import numpy, PIL'" },
      "install": {
        "any": "python3 -m pip install numpy Pillow",
        "macos": "python3 -m pip install numpy Pillow",
        "linux": "python3 -m pip install numpy Pillow",
        "windows": "python3 -m pip install numpy Pillow"
      },
      "fallback": "block",
      "fallback_note": "Pixel measurement cannot be reproduced by narrative inspection — that substitution is the exact failure the engine exists to prevent. Surface the install command and stop; never emit an unmeasured verdict as if measured.",
      "powers": ["visual-prove-engine"]
    },
    "nvidia-flip": {
      "kind": "cli",
      "provides": "NVIDIA FLIP (flip_evaluator) — viewing-distance-aware HVS error maps for render-vs-reference.",
      "detect": { "method": "shell", "probe": "python3 -c 'import flip_evaluator'" },
      "install": { "any": "python3 -m pip install flip-evaluator" },
      "fallback": "degrade",
      "fallback_note": "vqa compare / flip_region fall back to flip-lite (CSF + HyAB + edges) and record backend: flip-lite. Never silent. SSIM+Δe remain. Do not treat flip-lite as nvidia-flip.",
      "powers": ["visual-prove-engine"]
    },
    "dreamsim": {
      "kind": "cli",
      "provides": "DreamSim mid-level perceptual distance (torch) for Spirit / novel-view / same-object questions.",
      "detect": { "method": "shell", "probe": "python3 -c 'import dreamsim, torch'" },
      "install": { "any": "python3 -m pip install dreamsim torch" },
      "fallback": "degrade",
      "fallback_note": "dreamsim_region skips if the cue is optional, else errors. Never a Literal gutter substitute. Foreground-biased: matching heroes can hide chrome diffs.",
      "powers": ["visual-prove-engine"]
    },
    "gltf-validator": {
      "kind": "cli",
      "provides": "Khronos glTF-Validator CLI for Error-level mesh/asset audit.",
      "detect": { "method": "shell", "probe": "command -v gltf-validator" },
      "install": {
        "any": "npm i -g gltf-validator",
        "macos": "npm i -g gltf-validator",
        "linux": "npm i -g gltf-validator"
      },
      "fallback": "degrade",
      "fallback_note": "vqa mesh uses the engine's stdlib glTF parser (NaN accessors, buffer overruns, illegal types) and still fail-closes on Error. Official validator is preferred when present.",
      "powers": ["visual-prove-engine"]
    },
    "tesseract": {
      "kind": "cli",
      "provides": "Tesseract OCR (CLI or pytesseract) for measuring currently attested strings.",
      "detect": { "method": "shell", "probe": "command -v tesseract" },
      "install": {
        "macos": "brew install tesseract",
        "linux": "sudo apt-get install -y tesseract-ocr",
        "windows": "winget install UB-Mannheim.TesseractOCR"
      },
      "fallback": "degrade",
      "fallback_note": "ocr_text skips if optional, else errors. Never silently pass a title/string cue. Keep attest for identity until OCR is actually run.",
      "powers": ["visual-prove-engine"]
    },
    "playwright": {
      "kind": "cli",
      "provides": "Playwright Chromium for provenanced still captures (viewport, DPR, reduced-motion).",
      "detect": { "method": "shell", "probe": "python3 -c 'import playwright'" },
      "install": {
        "any": "python3 -m pip install playwright && python3 -m playwright install chromium   # or: npm i -D playwright && npx playwright install chromium in the product repo"
      },
      "fallback": "degrade",
      "fallback_note": "Only `vqa capture` needs a browser. Python Playwright is the preferred detect. The engine also tries cwd `node_modules/playwright` at capture time. Prove/compare/calibrate accept an existing PNG. If no browser is present, capture the still another way, write a *.capture.json (viewport, dpr, format, frozen), and continue. Never invent a verified manifest.",
      "powers": ["visual-prove-engine"]
    },
    "geometric-foundation-model": {
      "kind": "cli",
      "provides": "VGGT or DUSt3R for multi-view geometric consistency (pose/pointmap) on pinned orbits.",
      "detect": { "method": "shell", "probe": "python3 -c 'import vggt'" },
      "install": { "any": "python3 -m pip install vggt  # or the DUSt3R environment documented upstream" },
      "fallback": "degrade",
      "fallback_note": "vqa geometry still requires >=2 views and measures pairwise phase-correlation. A single still is never a 3D pass. Missing VGGT is recorded; do not invent a reconstructed mesh.",
      "powers": ["visual-prove-engine"]
    },
    "yt-dlp": {
      "kind": "cli",
      "provides": "Download video/audio from URLs for local reference review.",
      "detect": { "method": "shell", "probe": "command -v yt-dlp" },
      "install": {
        "macos": "brew install yt-dlp",
        "linux": "pipx install yt-dlp  # or: sudo apt-get install -y yt-dlp",
        "windows": "winget install yt-dlp.yt-dlp"
      },
      "fallback": "degrade",
      "fallback_note": "Only needed to fetch a remote video. If the user supplies a local file, ffmpeg alone suffices — skip yt-dlp.",
      "powers": ["reference-video-review"]
    },
    "inference-belt": {
      "kind": "cli",
      "provides": "inference.sh `belt` CLI — run 40+ hosted text/image-to-video generation models (Veo, Seedance, Wan, etc.).",
      "detect": { "method": "shell", "probe": "command -v belt" },
      "install": { "any": "Install the inference.sh CLI (https://inference.sh), then authenticate: `belt login`." },
      "fallback": "block",
      "fallback_note": "Hosted generation needs the belt CLI + an authenticated account — no local fallback. Surface the install + login steps and stop.",
      "powers": ["ai-video-generation"]
    },
    "axe-cli": {
      "kind": "cli",
      "provides": "Deque axe-core accessibility engine over a headless browser — structural WCAG violations (roles, labels, names, landmarks, order) with rule ids, impact, WCAG tags, and CSS selectors.",
      "detect": { "method": "shell", "probe": "command -v axe || npx --no-install @axe-core/cli --version" },
      "install": {
        "any": "npm i -g @axe-core/cli   # or run per-invocation: npx @axe-core/cli <url>",
        "macos": "npm i -g @axe-core/cli",
        "linux": "npm i -g @axe-core/cli",
        "windows": "npm i -g @axe-core/cli"
      },
      "fallback": "degrade",
      "fallback_note": "No axe → try pa11y, then Lighthouse's accessibility category. With no runner at all, a11y-audit-toolkit emits its MANUAL_CHECKLIST (exit 2, degraded) plus stdlib static HTML checks; findings are then human-confirmed, never reported as automated evidence.",
      "powers": ["a11y-audit-toolkit"]
    },
    "pa11y": {
      "kind": "cli",
      "provides": "pa11y accessibility runner (HTML_CodeSniffer or axe engine) — WCAG 2.x issue codes per success criterion, with selector and context, plus JSON/CI reporters.",
      "detect": { "method": "shell", "probe": "command -v pa11y || npx --no-install pa11y --version" },
      "install": {
        "any": "npm i -g pa11y   # or per-invocation: npx pa11y <url>"
      },
      "fallback": "degrade",
      "fallback_note": "Second-choice runner behind axe — its WCAG-code output is useful for conformance reporting. Absent, a11y-audit-toolkit falls through to Lighthouse, then the MANUAL_CHECKLIST degraded path.",
      "powers": ["a11y-audit-toolkit"]
    },
    "lighthouse": {
      "kind": "cli",
      "provides": "Google Lighthouse — lab audit of a URL producing a JSON report: performance metrics (LCP, TBT, CLS, SI, FCP), category scores, resource-size details, and an accessibility category backed by axe-core.",
      "detect": { "method": "shell", "probe": "command -v lighthouse || npx --no-install lighthouse --version" },
      "install": {
        "any": "npm i -g lighthouse   # CI: npm i -D @lhci/cli && npx lhci autorun"
      },
      "fallback": "degrade",
      "fallback_note": "No Lighthouse → fe-perf-harness can still assert budgets against any Lighthouse-shaped JSON produced elsewhere (LHCI runner, PageSpeed Insights API export, a hosted CI step); with no report at all it reports INCONCLUSIVE (exit 2) rather than passing. For a11y-audit-toolkit it is the third-choice runner behind axe and pa11y.",
      "powers": ["a11y-audit-toolkit", "fe-perf-harness"]
    },
    "gitleaks": {
      "kind": "cli",
      "provides": "Secret scanning over a working tree, staged changes, or full git history — provider-format and entropy rules producing findings with file, line, commit, rule id, and the matched secret's fingerprint.",
      "detect": { "method": "shell", "probe": "command -v gitleaks" },
      "install": {
        "macos": "brew install gitleaks",
        "linux": "brew install gitleaks   # or download the release binary from github.com/gitleaks/gitleaks/releases",
        "windows": "winget install gitleaks.gitleaks"
      },
      "fallback": "degrade",
      "fallback_note": "Without gitleaks, scan the diff for the high-confidence provider formats you can name (AWS key ids, private-key headers, `Bearer` literals, connection strings with inline passwords) and say the check was pattern-based. A history-wide entropy scan is not reproducible by hand, so the claim 'no secrets in history' must not be made — report the secret-scan gate as DEGRADED and name the install command.",
      "powers": ["sec-supply-chain"]
    },
    "syft": {
      "kind": "cli",
      "provides": "SBOM generation (CycloneDX or SPDX) from a built artifact — container image, directory, or archive — enumerating components with versions, licenses, and purls.",
      "detect": { "method": "shell", "probe": "command -v syft" },
      "install": {
        "macos": "brew install syft",
        "linux": "brew install syft   # or: curl -sSfL https://get.anchore.io/syft | sh -s -- -b /usr/local/bin",
        "windows": "winget install Anchore.Syft"
      },
      "fallback": "block",
      "fallback_note": "An SBOM re-read from the manifest can differ from what actually shipped, which defeats its purpose, so there is no acceptable substitute. Surface the install command and stop rather than producing a manifest-derived list and calling it an SBOM.",
      "powers": ["sec-supply-chain"]
    },
    "semgrep": {
      "kind": "cli",
      "provides": "Static analysis over source with pattern rules — injection, unsafe deserialization, missing authorization, hardcoded credentials, and framework-specific security rules, reported per finding with rule id, severity, and file/line.",
      "detect": { "method": "shell", "probe": "command -v semgrep" },
      "install": {
        "macos": "brew install semgrep",
        "linux": "pipx install semgrep   # or: python3 -m pip install semgrep",
        "windows": "pipx install semgrep"
      },
      "fallback": "degrade",
      "fallback_note": "Without semgrep there is no automated SAST path, so the `audit` verb cannot claim one. Fall back to the per-class review checklist in sec-appsec-owasp, read the enforcement point in the diff by hand, and label the result `critique` (judgment) rather than `audit` (measurement) per framework 13.",
      "powers": ["sec-appsec-owasp"]
    },
    "aio-cli": {
      "kind": "cli",
      "provides": "Adobe I/O CLI (`aio`) — Developer Console project/workspace/API management, App Builder init, action deploy/invoke, and Runtime logs.",
      "detect": { "method": "shell", "probe": "command -v aio" },
      "install": {
        "any": "npm install -g @adobe/aio-cli   # then: aio login",
        "macos": "npm install -g @adobe/aio-cli",
        "linux": "npm install -g @adobe/aio-cli",
        "windows": "npm install -g @adobe/aio-cli"
      },
      "fallback": "block",
      "fallback_note": "Every Console, init, deploy, and log path on App Builder runs through the CLI — there is no portable substitute. Surface the install + `aio login` steps and stop rather than hand-editing generated config or clicking through the Developer Console UI.",
      "powers": ["adobe-app-builder"]
    },
    "designparser-mcp": {
      "kind": "mcp",
      "config_names": ["*designparser*", "*design-parser*"],
      "expect": {"*": ["claude-code", "cursor", "codex"]},
      "provides": "DesignParser — 77 evidence-backed design rules as read-only MCP tools (suggest_rules_for_context, evaluate_design, get_rule, search, list).",
      "detect": { "method": "mcp-tool-present", "match": "*suggest_rules_for_context*" },
      "install": {
        "claude-code": "claude mcp add --scope user --transport stdio designparser -- npx -y designparser-mcp",
        "cursor": "Add to ~/.cursor/mcp.json: command `npx`, args `[\"-y\", \"designparser-mcp\"]`. Reload MCP. Template: `00-bootstrap/templates/cursor-mcp.json.example`.",
        "generic": "Run `npx -y designparser-mcp` as an MCP stdio server and connect the client."
      },
      "fallback": "degrade",
      "fallback_note": "Continue with design-foundations + the hub/spoke. Say the DesignParser lookup was skipped. Do not invent rule IDs. Do not vendor the upstream rules/ tree into this checkout.",
      "powers": ["designparser"]
    },
    "vgpu-mcp": {
      "kind": "mcp",
      "config_names": ["*vgpu*"],
      "expect": {"*": ["claude-code", "cursor", "codex"]},
      "provides": "vgpu.sh hosted MCP — search/read WebGPU library docs and verified examples (tools docs + examples). Read-only; no auth.",
      "detect": { "method": "mcp-tool-present", "match": "*vgpu*" },
      "install": {
        "claude-code": "claude mcp add --transport http vgpu https://vgpu.sh/api/mcp --scope user",
        "cursor": "Add to ~/.cursor/mcp.json: `\"vgpu\": { \"url\": \"https://vgpu.sh/api/mcp\" }`. Reload MCP. Template: `00-bootstrap/templates/cursor-mcp.json.example`.",
        "generic": "Connect Streamable HTTP to https://vgpu.sh/api/mcp (modern MCP; not legacy session HTTP). Or stdio: `npx -y vgpu mcp`."
      },
      "fallback": "degrade",
      "fallback_note": "Use vgpu-cli (`npx vgpu docs` / `npx vgpu examples`) or fetch https://vgpu.sh/agents.md. Do not invent vgpu APIs from training data.",
      "powers": ["vgpu-webgpu"]
    },
    "vgpu-cli": {
      "kind": "cli",
      "provides": "vgpu CLI — WGSL check/reflect, bundled docs, example search/pull, doctor, Dawn/software-renderer install, local MCP stdio.",
      "detect": { "method": "shell", "probe": "command -v vgpu || npx --no-install vgpu --version" },
      "install": {
        "any": "Use without a global bin: `npx -y vgpu`. In a product repo: `pnpm add vgpu`. Headless: `npx vgpu doctor` then `npx vgpu install-dawn` or `npx vgpu install-software-renderer`."
      },
      "fallback": "degrade",
      "fallback_note": "npx -y vgpu still works with network. If npm is unavailable, fetch https://vgpu.sh/docs/ and skip check/doctor; say so. Never invent shader reflection.",
      "powers": ["vgpu-webgpu"]
    },
    "gltf-transform": {
      "kind": "cli",
      "provides": "Khronos-adjacent glTF Transform CLI — inspect, optimize, Draco/meshopt, KTX2/Basis, quantize GLB/glTF for web delivery.",
      "detect": { "method": "shell", "probe": "command -v gltf-transform" },
      "install": {
        "any": "npm i -g @gltf-transform/cli"
      },
      "fallback": "degrade",
      "fallback_note": "Ship the authored GLB and say it was not optimized. Prefer installing the CLI before calling a web asset 'final'. Official validator (gltf-validator) is a separate capability.",
      "powers": ["3d-asset-pipeline"]
    },
    "threejs-devtools-mcp": {
      "kind": "mcp",
      "config_names": ["*threejs-devtools*"],
      "expect": {},
      "provides": "Live Three.js / R3F scene inspect and edit via a browser WebSocket bridge (scene tree, materials, shaders, perf).",
      "detect": { "method": "mcp-tool-present", "match": "*threejs-devtools*" },
      "install": {
        "claude-code": "claude mcp add --scope user --transport stdio threejs-devtools -- npx -y threejs-devtools-mcp",
        "cursor": "Add to ~/.cursor/mcp.json: command `npx`, args `[\"-y\", \"threejs-devtools-mcp\"]`. Keep the injected browser tab open while tools run.",
        "generic": "Run `npx -y threejs-devtools-mcp` as stdio MCP; start the app's dev server so the bridge can attach."
      },
      "fallback": "degrade",
      "fallback_note": "Debug from source + `?perfcapture` / [[gpu-capture-tooling]] instead. Do not invent a live scene graph. This MCP is for existing Three trees, not greenfield vgpu work.",
      "powers": ["adapter-webgpu-three"]
    },
    "chisel-mcp": {
      "kind": "mcp",
      "config_names": ["*chisel*"],
      "expect": {},
      "provides": "Headless CSG modeling MCP — primitives, booleans, software multi-view PNG, export glTF/OBJ. No GPU.",
      "detect": { "method": "mcp-tool-present", "match": "*chisel*" },
      "install": {
        "claude-code": "claude mcp add --scope local --transport stdio chisel -- npx -y github:EYamanS/chisel  # set CSG_OUTPUT_DIR to an absolute product-repo path",
        "cursor": "Optional project MCP only. Copy chisel block from `00-bootstrap/templates/cursor-mcp-3d-extensions.json.example`. Set CSG_OUTPUT_DIR to an existing absolute export dir.",
        "generic": "npx -y github:EYamanS/chisel with env CSG_OUTPUT_DIR=/absolute/export/dir"
      },
      "fallback": "degrade",
      "fallback_note": "Model in Blender / [[3d-modeling-fundamentals]] or ask Sean for a GLB. Do not invent CSG meshes as files you did not write.",
      "powers": ["web-3d-extensions"]
    },
    "maige-3d-mcp": {
      "kind": "mcp",
      "config_names": ["*maige*"],
      "expect": {},
      "provides": "Live multi-engine canvas MCP (Three / A-Frame / Babylon / R3F + WebXR chat). npm `maige-3d-mcp`; repo m-ai-geXR/mcp-webgpu. Demo/compare surface, not a ship renderer.",
      "detect": { "method": "mcp-tool-present", "match": "*maige*" },
      "install": {
        "claude-code": "claude mcp add --scope local --transport stdio maige-3d -- npx -y maige-3d-mcp",
        "cursor": "Optional. Template: `00-bootstrap/templates/cursor-mcp-3d-extensions.json.example` (`npx -y maige-3d-mcp`). Clients via `pnpm dev` in a scratch clone if you need the four viewports.",
        "generic": "npx maige-3d-mcp (stdio). Relay chat needs no API key; do not put provider keys in git."
      },
      "fallback": "degrade",
      "fallback_note": "Implement in the named engine from source instead (vgpu / Three / R3F). Do not treat this as Legion or vgpu.",
      "powers": ["web-3d-extensions"]
    },
    "godot-mcp": {
      "kind": "mcp",
      "config_names": ["*godot*"],
      "expect": {},
      "provides": "Godot 4.5+ editor bridge (satelliteoflove/godot-mcp) — scenes, nodes, playtest over a local WebSocket addon.",
      "detect": { "method": "mcp-tool-present", "match": "*godot*" },
      "install": {
        "claude-code": "claude mcp add --scope local --transport stdio godot-mcp -- npx -y @satelliteoflove/godot-mcp  # then: npx @satelliteoflove/godot-mcp --install-addon /path/to/godot/project",
        "cursor": "Optional project MCP. Template block `godot-mcp`. Enable the Godot MCP plugin; keep the editor open.",
        "generic": "npx -y @satelliteoflove/godot-mcp plus the editor addon. Godot 4.5+, Node 20+."
      },
      "fallback": "degrade",
      "fallback_note": "Read project.godot and scripts on disk. Do not claim scene-tree edits ran.",
      "powers": ["web-3d-extensions"]
    },
    "unity-mcp": {
      "kind": "mcp",
      "config_names": ["*unity*"],
      "expect": {},
      "provides": "Unity Editor bridge. Prefer Coplay MCP for Unity (MIT, often http://localhost:8080/mcp). Official Unity 6 AI MCP needs Cloud + subscription + ~/.unity/relay.",
      "detect": { "method": "mcp-tool-present", "match": "*unity*mcp*" },
      "install": {
        "claude-code": "With Unity open: Coplay Window → MCP for Unity → Configure, or add HTTP `http://localhost:8080/mcp`. Official path: Unity Integrations → Claude Code.",
        "cursor": "Coplay: while Editor is running, `\"unityMCP\": { \"url\": \"http://localhost:8080/mcp\" }` in a project mcp.json. Official: Integrations → Cursor, or ~/.unity/relay … --mcp.",
        "generic": "Package Manager git URL https://github.com/CoplayDev/unity-mcp.git?path=/MCPForUnity#main (Unity 2021.3+ / 6.x, Python 3.10+, uv). Official Unity MCP: com.unity.ai.assistant + Cloud seat."
      },
      "fallback": "degrade",
      "fallback_note": "Work from C# / scenes on disk. Northstar stills do not need this MCP. Do not invent Editor mutations.",
      "powers": ["adapter-unity-hdrp"]
    },
    "unreal-agentbridge": {
      "kind": "mcp",
      "config_names": ["*agentbridge*"],
      "expect": {},
      "provides": "Unreal Engine 5.6 AgentBridge — editor/runtime via gRPC + MCP (Tempo plugin). Only when an UE project is the working set.",
      "detect": { "method": "mcp-tool-present", "match": "*agentbridge*" },
      "install": {
        "claude-code": "Follow Incurian/AgentBridge: UE 5.6 project with Tempo + AgentBridge plugin, then the repo's Python MCP wrapper as a local stdio server.",
        "cursor": "Same as generic; project-scoped MCP only. Do not add to the standing user mcp.json.",
        "generic": "https://github.com/Incurian/AgentBridge — Unreal 5.6, Tempo gRPC, Python 3.11+ MCP. Not needed for watching UE northstar footage."
      },
      "fallback": "degrade",
      "fallback_note": "Use Unreal as a northstar reference ([[adapter-unreal]]) without the editor bridge. Do not claim actors were spawned.",
      "powers": ["adapter-unreal"]
    },
    "workspace-mcp": {
      "kind": "mcp",
      "config_names": ["workspace-mcp"],
      "expect": {"*": ["claude-code", "claude-chat-desktop", "cursor", "codex"]},
      "provides": "The workspace's own MCP server (H21, 09-tools/workspace_mcp.py): the session card, routing, load sets and the resolver's answers, vault-only reads, and guarded, attributed vault writes and session fragments for MCP-only hosts. Replaces the generic filesystem server (workspace-fs).",
      "detect": { "method": "mcp-tool-present", "match": "mcp__workspace-mcp__*" },
      "install": {
        "claude-chat": "Claude Desktop only (web and mobile reach remote MCP servers only): a human runs `workspace-doctor.sh --install-mcp=claude-chat-desktop`, which replaces workspace-fs in claude_desktop_config.json (backed up). Claude Code desktop sessions inherit it.",
        "claude-code": "A human runs `workspace-doctor.sh --install-mcp=claude-code` (user MCP config).",
        "codex": "A human runs `workspace-doctor.sh --install-mcp=codex`, which replaces [mcp_servers.workspace-fs] in ~/.codex/config.toml (backed up).",
        "generic": "Register a stdio server: command `python3`, args `[<vault>/09-tools/workspace_mcp.py]` (the snippets are in 00-bootstrap/dist/mcp/)."
      },
      "fallback": "degrade",
      "fallback_note": "Without it, MCP-only hosts read the pasted context (RULES-ONLY ritual) and write nothing to the vault; a local shell surface runs the same CLIs directly.",
      "powers": []
    },
    "rea-mcp": {
      "kind": "mcp",
      "config_names": ["rea"],
      "expect": {},
      "provides": "REA (rea-agents, an external): reverse-engineering MCP server and CLI — shipped binaries, Electron/JavaScript apps, Android, firmware, WASM and browser evidence, with optional Ghidra/IDA/Hopper providers.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__rea__*" },
      "install": {
        "claude-code": "Already wired by the tracked .mcp.json (approve the `rea` project server once per machine). Fetch the pinned copy: `python3 09-tools/externals.py install rea --yes`; without it, the server starts through npx at the same pin.",
        "cursor": "Already wired by the tracked .cursor/mcp.json; same install command.",
        "generic": "Register a stdio server: command `python3`, args `[<vault>/09-tools/externals.py, exec, rea, --, mcp]`, started in the workspace root."
      },
      "fallback": "degrade",
      "fallback_note": "Without the server, run the same commands as a CLI: `python3 09-tools/externals.py exec rea -- <command>` (output is identical; see `externals.py verify rea`). Without Node.js, REA is unavailable: say so.",
      "powers": []
    },
    "synapse-gateway": {
      "kind": "mcp",
      "config_names": ["*-sy"],
      "provides": "Synapse's gateway entries in each agent app: one server per service its policy routes (`linear-sy`, `jira-sy`, `github-sy`), each running `sy mcp <service>`. Synapse writes and watches them itself.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*-sy__*" },
      "install": {
        "any": "In the Synapse repo, a person runs `sy access surfaces` to see the plan and `sy access surfaces --apply` to write it. `--uninstall` puts every file back. An agent never applies it."
      },
      "fallback": "degrade",
      "fallback_note": "Without the gateway entry, use the service's own server where one is declared (for Linear, the Open Engine lane server). Say that the call did not go through Synapse.",
      "powers": []
    },
    "blender-headless": {
      "kind": "cli",
      "status": "adopted",
      "provides": "Blender without its window: the `bpy` Python module or `blender -b`. Cycles path tracing (volumes included), baking, and glTF/USD export from a script.",
      "detect": { "method": "shell", "probe": "python3 -c \"import bpy\" || command -v blender" },
      "install": {
        "any": "In its own Python 3.13 environment: `pip install bpy==5.2.4` (the LTS). Or install Blender and call `blender -b <file> --python <script>`.",
        "linux": "Same pip wheel (x86_64, glibc 2.28+). No GPU needed: set the Cycles device to CPU."
      },
      "fallback": "degrade",
      "fallback_note": "No offline render. Say the plate was not rendered; use `vork` for surfaces without volumes. Output paths must be absolute or the save fails.",
      "powers": ["bake-orchestration", "vfx-volumetrics"]
    },
    "openimageio": {
      "kind": "cli",
      "status": "adopted",
      "provides": "OpenImageIO command-line tools (`oiiotool`, `idiff`, `maketx`): read, write, convert, resize and compare images, including EXR and HDR.",
      "detect": { "method": "shell", "probe": "command -v oiiotool || python3 -c \"import OpenImageIO\"" },
      "install": {
        "any": "`pip install OpenImageIO` (the wheel ships oiiotool, idiff and maketx).",
        "macos": "`brew install openimageio` for the full tool set."
      },
      "fallback": "degrade",
      "fallback_note": "Pillow reads PNG and JPEG only. EXR and HDR stay unread: say so. `idiff` needs an explicit threshold such as `-fail 0.004`; its default fails on rounding.",
      "powers": ["render-qa-toolkit"]
    },
    "colorvideovdp": {
      "kind": "cli",
      "status": "adopted",
      "provides": "ColorVideoVDP (`cvvdp`): a full-reference measure of visible difference between two clips or images, including flicker, in JOD units.",
      "detect": { "method": "shell", "probe": "command -v cvvdp" },
      "install": {
        "any": "`pip install cvvdp`, with PyTorch installed first and ffmpeg on the PATH. Slow without a GPU: run it on a Mac (MPS) or the RTX 5090 PC."
      },
      "fallback": "degrade",
      "fallback_note": "No perceptual score for motion. Fall back to frame-by-frame `vqa compare` and say the clip was not scored as video.",
      "powers": ["render-qa-toolkit"]
    },
    "f3d": {
      "kind": "cli",
      "status": "adopted",
      "provides": "F3D: turn a model file (glTF, GLB, STEP, STL, 3MF, OBJ, USD) into a PNG with one command, so an agent can look at an asset without a game or a CAD app.",
      "detect": { "method": "shell", "probe": "command -v f3d || python3 -c \"import f3d\"" },
      "install": {
        "macos": "`brew install f3d`",
        "windows": "`winget install --id=f3d-app.f3d -e` (call `f3d-console.exe` from a script).",
        "linux": "`pip install f3d` and `apt-get install -y libegl1`; with no GPU use the EGL backend (`--rendering-backend=egl`, or `Engine.create_egl()` in Python)."
      },
      "fallback": "degrade",
      "fallback_note": "No picture of the model. Validate structure with `gltf-validator` and say the asset was not looked at.",
      "powers": ["3d-asset-pipeline"]
    },
    "trimesh": {
      "kind": "cli",
      "status": "adopted",
      "provides": "trimesh (Python): load a mesh and measure it: watertight or not, volume, bounds, face count; fix winding, normals and small holes.",
      "detect": { "method": "shell", "probe": "python3 -c \"import trimesh\"" },
      "install": {
        "any": "`pip install \"trimesh[easy]\"`; add `manifold3d` for booleans."
      },
      "fallback": "degrade",
      "fallback_note": "No mesh measurement. Say watertightness and volume were not checked.",
      "powers": ["3d-asset-pipeline"]
    },
    "build123d": {
      "kind": "cli",
      "status": "adopted",
      "provides": "build123d (Python): parametric solid modelling on the OpenCascade kernel. A script becomes STEP, STL, 3MF or glTF, with no window.",
      "detect": { "method": "shell", "probe": "python3 -c \"import build123d\"" },
      "install": {
        "any": "`pip install build123d` (Python 3.11 to 3.14)."
      },
      "fallback": "degrade",
      "fallback_note": "No exact solids. `chisel-mcp` covers boxes and booleans only; say the part was not modelled parametrically.",
      "powers": []
    },
    "kicad-cli": {
      "kind": "cli",
      "status": "adopted",
      "provides": "KiCad's command line: run ERC and DRC, export fabrication files, and export a circuit board as STEP or GLB for an enclosure.",
      "detect": { "method": "shell", "probe": "command -v kicad-cli" },
      "install": {
        "macos": "Install KiCad 10; the binary is `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli`.",
        "linux": "The official `kicad/kicad` Docker image, or the AppImage.",
        "windows": "Install KiCad 10."
      },
      "fallback": "degrade",
      "fallback_note": "No board checks or exports. Ask for a STEP export of the board made by hand.",
      "powers": []
    },
    "modal": {
      "kind": "cli",
      "status": "adopted",
      "provides": "Modal: rent a cloud GPU by the second from a command line. Its official example renders Blender frames across many machines.",
      "detect": { "method": "shell", "probe": "command -v modal" },
      "install": {
        "any": "`pip install modal`, then `modal setup` (needs an account with a card on file). Headless: set MODAL_TOKEN_ID and MODAL_TOKEN_SECRET."
      },
      "fallback": "degrade",
      "fallback_note": "It spends money: ask before every run. Without it, render on the CPU at low samples, or on the Windows PC's RTX 5090.",
      "powers": ["bake-orchestration"]
    },
    "ifcopenshell": {
      "kind": "cli",
      "status": "adopted",
      "provides": "IfcOpenShell (Python, plus IfcConvert): read, create and edit IFC building models, and convert them to GLB or OBJ for rendering.",
      "detect": { "method": "shell", "probe": "python3 -c \"import ifcopenshell\"" },
      "install": {
        "any": "`pip install ifcopenshell`. IfcConvert is a separate prebuilt download per OS."
      },
      "fallback": "degrade",
      "fallback_note": "No building-model access. Ask for a GLB or OBJ export made by hand.",
      "powers": []
    },
    "hf-mcp": {
      "kind": "mcp",
      "config_names": ["hf-mcp*", "huggingface*"],
      "status": "adopted",
      "provides": "Hugging Face's official MCP server: search the Hub and call MCP-enabled Spaces, including hosted image and 3D generators on shared GPUs.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*hub_repo_search*" },
      "install": {
        "claude-code": "`claude mcp add hf-mcp-server --scope local -t http https://huggingface.co/mcp?login` (cloud sessions: pass a token header instead of the browser login).",
        "cursor": "In mcp.json: `\"huggingface\": { \"url\": \"https://huggingface.co/mcp?login\" }`."
      },
      "fallback": "degrade",
      "fallback_note": "No hosted generators. Free GPU quota is small (about one 3D asset a day): do not plan a pipeline on it.",
      "powers": []
    },
    "vork": {
      "kind": "cli",
      "status": "adopted",
      "provides": "vork (Voyager): a headless ray-traced renderer driven by scene JSON. Offline reference plates for surfaces, rings, bent light and lens staging.",
      "detect": { "method": "shell", "probe": "command -v vork || npx --no-install @voyager-so/vork --version" },
      "install": {
        "any": "`npx -y @voyager-so/vork@0.4.0` (a 430 MB binary). Needs Apple Silicon on macOS 26, or NVIDIA ray tracing.",
        "linux": "With no GPU: `apt-get install -y mesa-vulkan-drivers`, then `VORK_GPU=cpu`."
      },
      "fallback": "degrade",
      "fallback_note": "No reference plate. Say the capture was not compared with an offline render. Its fog is uniform only: volumes go to `blender-headless`.",
      "powers": []
    },
    "chrome-devtools-mcp": {
      "kind": "mcp",
      "config_names": ["chrome-devtools*"],
      "status": "adopted",
      "provides": "Chrome DevTools MCP: main-thread performance traces, heap snapshots, console and network for a page in a real Chrome. It does not see GPU passes.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*performance_start_trace*" },
      "install": {
        "claude-code": "`claude mcp add chrome-devtools --scope local -- npx -y chrome-devtools-mcp@latest --isolated --no-usage-statistics --no-performance-crux`",
        "cursor": "In mcp.json: `\"chrome-devtools\": { \"command\": \"npx\", \"args\": [\"-y\", \"chrome-devtools-mcp@latest\", \"--isolated\", \"--no-usage-statistics\", \"--no-performance-crux\"] }`."
      },
      "fallback": "degrade",
      "fallback_note": "Capture with `agent-browser` or `playwright`; no trace and no heap snapshot. It adds 63 tools: keep it off until a frame budget fails.",
      "powers": ["gpu-capture-tooling"]
    },
    "blender-lab-mcp": {
      "kind": "mcp",
      "config_names": ["blender-lab*"],
      "status": "pilot",
      "provides": "The official Blender Lab MCP server: run Python in a live Blender, inspect .blend files in the background, search the bundled API docs.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*search_api_docs*" },
      "_detect_note": "Match glob written from documentation, not from an installed server. Correct it on first install.",
      "install": {
        "generic": "Add-on zip from blender.org/lab/mcp-server into Blender 5.1+; `git clone https://projects.blender.org/lab/blender_mcp.git`; register `uv --directory <clone>/mcp run blender-mcp` under the name `blender-lab`. PyPI `blender-mcp` is the community server, not this one."
      },
      "fallback": "degrade",
      "fallback_note": "Use `blender-mcp` (community) for a live session, or `blender-headless` for renders. It runs whatever Python the model writes.",
      "powers": ["vfx-volumetrics"]
    },
    "fxhoudinimcp": {
      "kind": "mcp",
      "config_names": ["*houdini*"],
      "status": "pilot",
      "provides": "A community MCP server for SideFX Houdini: build node networks, set up pyro and particle simulations, inspect USD stages, render.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*houdini*" },
      "_detect_note": "Match glob written from documentation, not from an installed server. Correct it on first install.",
      "install": {
        "any": "`pip install fxhoudinimcp`, then `python -m fxhoudinimcp install` (needs Houdini 20.5 or later; Apprentice is free and watermarked)."
      },
      "fallback": "degrade",
      "fallback_note": "Volumes come from `blender-headless` or the procedural path instead.",
      "powers": ["vfx-volumetrics"]
    },
    "janction-render": {
      "kind": "mcp",
      "config_names": ["janction-render*"],
      "status": "pilot",
      "provides": "JANCTION Render: a hosted service that renders Blender scenes on cloud GPUs and returns frames or an MP4.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*render_estimate*" },
      "_detect_note": "Match glob written from documentation, not from an installed server. Correct it on first install.",
      "install": {
        "claude-code": "`claude mcp add --transport http --scope local janction-render https://render.janction.jp/mcp`",
        "any": "`uvx janction-render try`"
      },
      "fallback": "degrade",
      "fallback_note": "It spends money and uploads the scene: ask first. Without it, render locally with `blender-headless`.",
      "powers": ["bake-orchestration"]
    },
    "mitsuba-3": {
      "kind": "cli",
      "status": "pilot",
      "provides": "Mitsuba 3 (Python): a research renderer that can compute light by wavelength and render scattering volumes; scenes are Python dicts.",
      "detect": { "method": "shell", "probe": "python3 -c \"import mitsuba\"" },
      "install": {
        "any": "`pip install mitsuba`. Scalar variants run on any CPU; Metal variants on Apple Silicon; CUDA variants on the RTX 5090 PC."
      },
      "fallback": "degrade",
      "fallback_note": "No spectral reference. Use `blender-headless` (Cycles) and say the plate is RGB, not spectral.",
      "powers": []
    },
    "webgpu-inspector": {
      "kind": "mcp",
      "config_names": ["*webgpu-inspector*"],
      "status": "pilot",
      "provides": "WebGPU Inspector's Claude Code plugin: capture a WebGPU frame, rank passes by GPU time, read generated shaders. WebGPU pages only.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*webgpu*inspector*" },
      "_detect_note": "Match glob written from documentation, not from an installed server. Correct it on first install.",
      "install": {
        "claude-code": "`claude plugin marketplace add brendan-duncan/webgpu_inspector` then `claude plugin install webgpu-inspector@webgpu-inspector-plugins`"
      },
      "fallback": "degrade",
      "fallback_note": "No GPU pass timing for WebGPU. It has nothing to inspect on a WebGL page.",
      "powers": ["gpu-capture-tooling"]
    },
    "apple-gpu-tools": {
      "kind": "cli",
      "status": "pilot",
      "provides": "Apple's `gpucapture` and `gpudebug`: record a Metal GPU trace and walk it from a terminal (call tree, pipeline state, textures).",
      "detect": { "method": "shell", "probe": "command -v gpucapture" },
      "install": {
        "macos": "Ships with macOS 27 and Xcode 27; nothing to install. The target process must start with MTL_CAPTURE_ENABLED=1."
      },
      "fallback": "degrade",
      "fallback_note": "No Metal frame debugging from a script. Not available before macOS 27, or on Windows or Linux.",
      "powers": ["gpu-capture-tooling"]
    },
    "pyvista": {
      "kind": "cli",
      "status": "pilot",
      "provides": "PyVista: `pyvista validate` reports degenerate or inverted geometry, and `pyvista plot --off-screen` writes a picture. Geometry only: no PBR materials.",
      "detect": { "method": "shell", "probe": "python3 -c \"import pyvista\"" },
      "install": {
        "any": "`pip install pyvista`",
        "linux": "Also `apt-get install -y libegl1 libgl1 libopengl0 libxrender1` for headless use."
      },
      "fallback": "degrade",
      "fallback_note": "Use `f3d` for a picture and `trimesh` for mesh checks.",
      "powers": ["3d-asset-pipeline"]
    },
    "vismatch": {
      "kind": "cli",
      "status": "pilot",
      "provides": "vismatch: match keypoints between two images and return the homography, to check that a capture and its reference share a camera.",
      "detect": { "method": "shell", "probe": "command -v vismatch-match" },
      "install": {
        "any": "`pip install vismatch` (needs PyTorch; light models run on a CPU)."
      },
      "fallback": "degrade",
      "fallback_note": "No camera check. `vqa compare` registers small shifts only: say the pose match was not verified.",
      "powers": ["render-qa-toolkit"]
    },
    "vmaf-cambi": {
      "kind": "cli",
      "status": "pilot",
      "provides": "libvmaf's `vmaf` tool. Only CAMBI matters here: a no-reference detector of banding in gradients.",
      "detect": { "method": "shell", "probe": "command -v vmaf" },
      "install": {
        "macos": "`brew install libvmaf`",
        "linux": "`brew install libvmaf`, or build from source.",
        "windows": "Build from source."
      },
      "fallback": "degrade",
      "fallback_note": "No banding score. Use `vqa perceive` ledger flags and say banding was not measured by CAMBI.",
      "powers": ["render-qa-toolkit"]
    },
    "splat-transform": {
      "kind": "cli",
      "status": "pilot",
      "provides": "PlayCanvas SplatTransform: convert, filter and compress Gaussian splat files (PLY, SOG, SPZ, KSPLAT).",
      "detect": { "method": "shell", "probe": "command -v splat-transform || npx --no-install @playcanvas/splat-transform --version" },
      "install": {
        "any": "`npm install -g @playcanvas/splat-transform` (Node 22 or later)."
      },
      "fallback": "degrade",
      "fallback_note": "Ship the splat as authored and say it was not optimized.",
      "powers": ["3d-asset-pipeline"]
    },
    "brush-splats": {
      "kind": "cli",
      "status": "pilot",
      "provides": "Brush: train Gaussian splats from photos on any GPU vendor, from a command line.",
      "detect": { "method": "shell", "probe": "command -v brush" },
      "install": {
        "any": "Prebuilt binary from the Brush releases page (macOS Apple Silicon, Windows, Linux). Needs a GPU."
      },
      "fallback": "degrade",
      "fallback_note": "No splat training here. It cannot run in a session with no GPU.",
      "powers": []
    },
    "gaia-sky": {
      "kind": "cli",
      "status": "pilot",
      "provides": "Gaia Sky: an open 3D map of the galaxy with a Python and REST API, for reference views of the star field from any vantage point.",
      "detect": { "method": "shell", "probe": "command -v gaiasky" },
      "install": {
        "macos": "`brew tap gaiasky/homebrew https://codeberg.org/gaiasky/homebrew` then `brew install gaiasky`",
        "linux": "`flatpak install flathub space.gaiasky.GaiaSky`",
        "windows": "The 64-bit installer."
      },
      "fallback": "degrade",
      "fallback_note": "No star-field reference views. Reference only: its Gaia data is non-commercial, so nothing from it ships.",
      "powers": []
    },
    "yt": {
      "kind": "cli",
      "status": "pilot",
      "provides": "yt (Python): analyse and volume-render astrophysical simulation data on a CPU, and export 3D grids for a volume texture.",
      "detect": { "method": "shell", "probe": "python3 -c \"import yt\"" },
      "install": {
        "any": "`pip install yt`"
      },
      "fallback": "degrade",
      "fallback_note": "No simulation-data volumes. Use procedural noise and say the volume is not from data.",
      "powers": ["vfx-volumetrics"]
    },
    "fal": {
      "kind": "mcp",
      "config_names": ["fal", "fal-*"],
      "status": "pilot",
      "provides": "fal: a hosted catalogue of image, video and 3D generators, paid per run, behind one MCP server and one API.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*fal*__*" },
      "_detect_note": "Match glob written from documentation, not from an installed server. Correct it on first install.",
      "install": {
        "claude-code": "`claude mcp add --transport http --scope local fal https://mcp.fal.ai/mcp-relay` (browser sign-in). Headless: the `genmedia` CLI with FAL_KEY."
      },
      "fallback": "degrade",
      "fallback_note": "It spends money per run: ask first. Without it there is no hosted 3D generation.",
      "powers": []
    },
    "gradio-client": {
      "kind": "cli",
      "status": "pilot",
      "provides": "gradio_client (Python): call a Hugging Face Space as a function, for example the official TRELLIS.2 image-to-3D Space.",
      "detect": { "method": "shell", "probe": "python3 -c \"import gradio_client\"" },
      "install": {
        "any": "`pip install --upgrade gradio_client`; pass an HF token so the call uses your own GPU quota."
      },
      "fallback": "degrade",
      "fallback_note": "No scripted calls to Spaces. Use the Space's web page by hand.",
      "powers": []
    },
    "hf-cli": {
      "kind": "cli",
      "status": "pilot",
      "provides": "The `hf` command line: Hub access, GPU quota checks (`hf spaces zero-gpu quota`), and paid jobs.",
      "detect": { "method": "shell", "probe": "command -v hf" },
      "install": {
        "macos": "`brew install hf`",
        "any": "`pip install -U \"huggingface_hub\"`"
      },
      "fallback": "degrade",
      "fallback_note": "No quota check or job launcher. It adds nothing for 3D by itself.",
      "powers": []
    },
    "meshy": {
      "kind": "mcp",
      "config_names": ["meshy*"],
      "status": "pilot",
      "provides": "Meshy: hosted text-to-3D and image-to-3D with remesh, UV, rig and animate, through an MCP server and a CLI.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*meshy*" },
      "_detect_note": "Match glob written from documentation, not from an installed server. Correct it on first install.",
      "install": {
        "claude-code": "`claude mcp add -s local meshy --env MESHY_API_KEY=<your key> -- npx -y @meshy-ai/meshy-mcp-server`",
        "any": "`npm i -g meshy-cli` then `meshy auth login`."
      },
      "fallback": "degrade",
      "fallback_note": "Needs the $20 a month plan and sends prompts and images to the vendor: ask first. Treat output as blockouts; hard-surface quality is unproven.",
      "powers": []
    },
    "tripo-cli": {
      "kind": "cli",
      "status": "pilot",
      "provides": "Tripo's command line: hosted text-to-3D and image-to-3D with texture, rig and convert steps, paid from prepaid credits.",
      "detect": { "method": "shell", "probe": "command -v tripo" },
      "install": {
        "any": "`npm install -g tripo-cli` then `tripo login`. Set TRIPO_ANALYTICS_ENABLED=0 to turn telemetry off."
      },
      "fallback": "degrade",
      "fallback_note": "It spends credits per model: ask first. Without it there is no Tripo generation.",
      "powers": []
    },
    "agentcad": {
      "kind": "cli",
      "status": "pilot",
      "provides": "agentcad: a CAD command line for agents (run, inspect, measure, render, diff, export) with an MCP server and a skill.",
      "detect": { "method": "shell", "probe": "command -v agentcad" },
      "install": {
        "any": "`pip install agentcad` (Python 3.10 to 3.12 only)."
      },
      "fallback": "degrade",
      "fallback_note": "Write build123d directly and look at the result with `f3d`.",
      "powers": []
    },
    "build123d-mcp": {
      "kind": "mcp",
      "config_names": ["*build123d*"],
      "status": "pilot",
      "provides": "An MCP server that runs build123d code in a persistent session and returns previews, measurements and exports.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*build123d*" },
      "_detect_note": "Match glob written from documentation, not from an installed server. Correct it on first install.",
      "install": {
        "generic": "Register `uv tool run --python 3.12 build123d-mcp@latest` as a stdio server."
      },
      "fallback": "degrade",
      "fallback_note": "Run `build123d` scripts directly.",
      "powers": []
    },
    "estampo": {
      "kind": "cli",
      "status": "pilot",
      "provides": "estampo: plate, slice and validate a 3D print from a config file, with the slicer running in Docker.",
      "detect": { "method": "shell", "probe": "command -v estampo" },
      "install": {
        "any": "`pip install estampo` (needs Docker)."
      },
      "fallback": "degrade",
      "fallback_note": "Slice by hand, or call a slicer command line (`slicer-clis`).",
      "powers": []
    },
    "freecad-mcp": {
      "kind": "mcp",
      "config_names": ["*freecad*"],
      "status": "pilot",
      "provides": "A community MCP server for a running FreeCAD: create and edit objects, run Python, take screenshots.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*freecad*" },
      "_detect_note": "Match glob written from documentation, not from an installed server. Correct it on first install.",
      "install": {
        "generic": "Clone github.com/neka-nat/freecad-mcp, copy `addon/FreeCADMCP` into FreeCAD's addon folder, start its RPC server, then register `uvx freecad-mcp`."
      },
      "fallback": "degrade",
      "fallback_note": "Needs the FreeCAD window open. Without it, model with `build123d`.",
      "powers": []
    },
    "kicad-mcp-pro": {
      "kind": "mcp",
      "config_names": ["kicad-mcp-pro*"],
      "status": "pilot",
      "provides": "An MCP server for KiCad review: ERC and DRC, manufacturing checks, BOM analysis, exports. Starts read-only.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*kicad*" },
      "_detect_note": "Match glob written from documentation, not from an installed server. Correct it on first install.",
      "install": {
        "any": "`uv tool install kicad-mcp-pro`, then `kicad-mcp-pro setup --agent claude-code` and `kicad-mcp-pro doctor`."
      },
      "fallback": "degrade",
      "fallback_note": "Run `kicad-cli` directly. The match glob also fits `mcp-server-kicad`.",
      "powers": []
    },
    "manifold": {
      "kind": "cli",
      "status": "pilot",
      "provides": "Manifold (`manifold3d`): boolean operations on triangle meshes that always return a watertight solid.",
      "detect": { "method": "shell", "probe": "python3 -c \"import manifold3d\"" },
      "install": {
        "any": "`pip install manifold3d` (Python) or `npm i manifold-3d` (WASM)."
      },
      "fallback": "degrade",
      "fallback_note": "`chisel-mcp` handles box booleans. Say exact mesh booleans were not available.",
      "powers": ["web-3d-extensions"]
    },
    "mcp-3d-printer-server": {
      "kind": "mcp",
      "config_names": ["3dprint*", "*3d-printer*"],
      "status": "pilot",
      "provides": "An MCP server that talks to a 3D printer on the local network (Bambu, OctoPrint, Klipper, PrusaLink and others).",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*3d*print*" },
      "_detect_note": "Match glob written from documentation, not from an installed server. Correct it on first install.",
      "install": {
        "claude-code": "`claude mcp add 3dprint --scope local -e PRINTER_TYPE=<type> -e PRINTER_HOST=<address> -- npx -y mcp-3d-printer-server`"
      },
      "fallback": "degrade",
      "fallback_note": "It can start a real print: ask before any job. It only works from a machine on the printer's network.",
      "powers": []
    },
    "mcp-server-kicad": {
      "kind": "mcp",
      "config_names": ["kicad", "mcp-server-kicad*"],
      "status": "pilot",
      "provides": "An MCP server with tools across KiCad schematic capture, board layout, checks and exports. Most tools parse files without KiCad running.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*kicad*" },
      "_detect_note": "Match glob written from documentation, not from an installed server. Correct it on first install.",
      "install": {
        "claude-code": "`claude plugin marketplace add ProductOfAmerica/mcp-server-kicad` then `claude plugin install kicad`",
        "any": "`pip install mcp-server-kicad`"
      },
      "fallback": "degrade",
      "fallback_note": "Run `kicad-cli` directly. The match glob also fits `kicad-mcp-pro`.",
      "powers": []
    },
    "slicer-clis": {
      "kind": "cli",
      "status": "pilot",
      "provides": "A slicer run from the command line (PrusaSlicer, OrcaSlicer or Bambu Studio): the final check that a model actually prints.",
      "detect": { "method": "shell", "probe": "command -v prusa-slicer || command -v orca-slicer || command -v bambu-studio" },
      "install": {
        "macos": "`brew install --cask orcaslicer`",
        "windows": "`winget install --id=SoftFever.OrcaSlicer -e`",
        "linux": "The AppImage or Flatpak. Download only from the official site."
      },
      "fallback": "degrade",
      "fallback_note": "Say the model was checked for watertightness (`trimesh`) and was not sliced.",
      "powers": []
    },
    "solidcraft": {
      "kind": "cli",
      "status": "pilot",
      "provides": "SolidCraft: a parametric CAD app with a headless command line and an MCP server (sketches, constraints, features, measure, export).",
      "detect": { "method": "shell", "probe": "command -v solidcraft-cli" },
      "install": {
        "macos": "The DMG from the SolidCraft releases page.",
        "windows": "The MSI.",
        "linux": "The .deb or AppImage.",
        "claude-code": "`claude mcp add solidcraft --scope local -- solidcraft-cli mcp`"
      },
      "fallback": "degrade",
      "fallback_note": "Model with `build123d`.",
      "powers": []
    },
    "text-to-cad": {
      "kind": "cli",
      "status": "pilot",
      "provides": "text-to-cad: a plugin and a `cad` command where the agent writes parts as build123d scripts and views them in a local viewer.",
      "detect": { "method": "shell", "probe": "command -v cad" },
      "install": {
        "claude-code": "`claude plugin marketplace add earthtojake/text-to-cad#latest` then `claude plugin install text-to-cad@earthtojake`",
        "generic": "`npx skills add earthtojake/text-to-cad#latest`"
      },
      "fallback": "degrade",
      "fallback_note": "Write `build123d` directly. Its telemetry is on by default: pass `--no-telemetry`.",
      "powers": []
    },
    "tscircuit": {
      "kind": "cli",
      "status": "pilot",
      "provides": "tscircuit (`tsci`): circuit boards written as TypeScript and React elements, with checks and a 3D preview.",
      "detect": { "method": "shell", "probe": "command -v tsci" },
      "install": {
        "any": "`npm install -g tscircuit`"
      },
      "fallback": "degrade",
      "fallback_note": "Design the board in KiCad and check it with `kicad-cli`.",
      "powers": []
    },
    "ifc-lite": {
      "kind": "cli",
      "status": "pilot",
      "provides": "ifc-lite: parse, query, validate, edit and create IFC building models from a command line or an MCP server, with no browser.",
      "detect": { "method": "shell", "probe": "command -v ifc-lite" },
      "install": {
        "any": "`npm install -g @ifc-lite/cli`; the MCP server is `npx -y @ifc-lite/mcp <model.ifc> --read-only`."
      },
      "fallback": "degrade",
      "fallback_note": "Use `ifcopenshell`.",
      "powers": []
    },
    "rhinoai": {
      "kind": "mcp",
      "config_names": ["*rhino*"],
      "status": "pilot",
      "provides": "McNeel's own MCP plugin for Rhino and Grasshopper: see the document, create geometry, run commands.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*rhino*" },
      "_detect_note": "Match glob written from documentation, not from an installed server. Correct it on first install.",
      "install": {
        "generic": "In Rhino: `yak install Rhino-MCP-Platform`, then run `MCPConnect` and pick the agent. Needs a licensed Rhino 8 or later (Apple Silicon or Windows)."
      },
      "fallback": "degrade",
      "fallback_note": "Needs Rhino open and licensed. Without it, exchange files by hand.",
      "powers": []
    },
    "sweet-home-3d-mcp": {
      "kind": "mcp",
      "config_names": ["*sweet-home*", "sh3d*"],
      "status": "pilot",
      "provides": "A plugin that puts an MCP server inside Sweet Home 3D, a free interior design app: walls, rooms, furniture, and a ray-traced photo.",
      "detect": { "method": "mcp-tool-present", "match": "mcp__*sweet*home*" },
      "_detect_note": "Match glob written from documentation, not from an installed server. Correct it on first install.",
      "install": {
        "generic": "Install the `sh3d-mcp-plugin` .sh3p file from its releases page into Sweet Home 3D 7 (standalone build), restart, then connect to `http://127.0.0.1:9877/mcp`."
      },
      "fallback": "degrade",
      "fallback_note": "Needs the app open. Without it there is no scripted interior layout.",
      "powers": []
    },
    "gda": {
      "kind": "cli",
      "status": "pilot",
      "provides": "gda (godot-agent): Godot automation as one-shot commands with JSON output, no editor plugin or daemon.",
      "detect": { "method": "shell", "probe": "command -v gda" },
      "install": {
        "any": "`uv tool install gda` (Python 3.13 or later, Godot 4.6 or later)."
      },
      "fallback": "degrade",
      "fallback_note": "Use `godot-mcp` with the editor open.",
      "powers": ["web-3d-extensions"]
    },
    "godot-movie-maker-mode": {
      "kind": "cli",
      "status": "pilot",
      "provides": "Godot's `--write-movie` flag: record frame-exact video from a project, however long each frame takes to render.",
      "detect": { "method": "shell", "probe": "command -v godot" },
      "install": {
        "any": "Part of Godot 4; nothing extra to install. It needs a GPU and a display."
      },
      "fallback": "degrade",
      "fallback_note": "No frame-exact capture from Godot. Screen-record and say frame pacing is not exact.",
      "powers": []
    }
  }
}
```

## Install keys

`install` is keyed by surface (`claude-code`, `cursor`, `codex`, `claude-chat`, `gemini`, `copilot`,
`generic`, `no-mcp`) or by OS (`any`, `macos`, `linux`, `windows`). Surface ids follow
`02-shared-references/surfaces.json`. The `codex` key is bundle-aware: Codex desktop ships its CLI
inside the app bundle, so a missing `codex` on PATH is not a missing install.

## Detection methods

- **`mcp-tool-present`** — surface-agnostic: inspect *your own available tool list* (including
  tools reachable via tool-search/deferred loading) for a tool name matching the `match` glob.
  If one exists, the MCP is installed **and enabled** on this surface. This is how an agent on
  Claude Code, Cursor, or any MCP client checks for an MCP server without shelling out.
- **`shell`** — run the `probe` (a `command -v <bin>` test); exit 0 = present. For CLIs.
- **`env`** — (reserved) check an environment variable / credential is set.

## Fallback semantics

- **`degrade`** — proceed with reduced capability, following `fallback_note`. Tell the user what's
  degraded; don't pretend the tool ran.
- **`block`** — stop the tool-dependent step, surface the install command for the current surface,
  and ask the user to install (or proceed with an explicit manual alternative they provide).
- **`route`** — hand off to the named `fallback_skill` (a workspace skill that achieves the goal
  another way). Requires a `fallback_skill` id that resolves in the skill registry.

## Per-capability notes

- **figma-mcp** — powers the Figma Dev Mode workflow spokes: [[figma-canvas-designer]] (author on canvas),
  [[figma-design-to-code]] (design→code), [[figma-code-connect]] (component→snippet mapping),
  [[figma-design-specs]] (design→spec/PRD), [[figma-diagramming]] (Mermaid→FigJam),
  [[figma-mcp-tool-usage]] (tool selection/params), [[figma-source-audit]] (audit a library via `use_figma`).
  Already present on most Claude surfaces; degrade cleanly to paste-the-spec/export-assets when absent. The
  Figma *plugin* API spokes ([[figma-plugin-dev]], `figma-component-generation`, `figma-variable-creation`,
  etc.) run **inside Figma** and do **not** depend on this MCP — so they carry no `requires`.
- **blender-mcp** — powers [[vfx-volumetrics]] (bake hero nebula/volume assets). Optional by design: the
  procedural path is the default, so absence degrades to fBm/curl-noise generation. The many *generic*
  Blender mentions across `3d-*` / `imaging-*` skills are theory/reference (Blender as an industry DCC),
  not MCP-driving, and correctly carry no `requires`.
- **synapse-gateway** — not a workspace dependency: no skill requires it. It is here so the MCP
  report knows the `*-sy` servers (`linear-sy` and the like) that the Synapse app writes into every
  agent app it finds. Synapse plans, applies, undoes and watches those entries itself
  (`sy access surfaces`), so the workspace sets no `expect` for it and never installs it.
- **linear-mcp** — powers [[open-agent-engine]] (the queue, ledger, and receipts). **One connection = one
  Linear workspace:** per Linear's docs, "reconnecting alone does not switch the workspace within an existing
  auth session, [so] each workspace needs its own separate authentication context." That constraint is the
  feature — it makes Open Agent Engine's lane isolation structural rather than a discipline, so a runner
  authed to one lane physically cannot read another. Register user-scoped (not project-scoped) so the runner
  fires from any directory, including repos outside this workspace. A read-only endpoint
  (`/mcp/readonly`) and a `read`-only OAuth scope exist when a lane should observe without write reach.
  **`degrade`, not `block`, because MCP is a preferred transport rather than a hard dependency** — the
  engine needs four operations, and the GraphQL endpoint provides the same four to any agent with a shell
  or HTTP. The tradeoff is a credential: MCP's OAuth keeps the key out of the agent entirely, whereas the
  HTTP path needs `LINEAR_API_KEY` in the environment. Prefer MCP wherever it exists; never manufacture a
  key to avoid an install. The portability floor below both is a human running the loop in the web UI.
- **agent-browser** — powers [[web-automation]]. The CLI ships its own usage docs (`agent-browser
  skills get core`); the workspace skill is the *when/why*, the CLI is the *how*.
- **specs-cli** — powers [[spectacular-specs]]. Installed per spec workspace, not globally, so each
  system pins its own version. Pro features need `SPECS_LICENSE_KEY`, kept in a gitignored `.env`. The
  bridge needs the plugin open in Figma, so `render` cannot run headless.
- **ffmpeg / yt-dlp** — power [[reference-video-review]] and [[render-qa-toolkit]] (`qa_video_extract`),
  plus [[visual-prove-engine]]'s `vqa motion --video` decode path. ffmpeg is the hard dependency
  (frames); yt-dlp is only needed to fetch remote video (reference-video-review). render-qa-toolkit
  expects a local file for extract; visual-prove-engine accepts a pre-extracted `--frames` directory
  as the no-ffmpeg path.
- **python-imaging** — powers [[visual-prove-engine]] (all probes, perception, comparison, motion,
  calibration). Blocks rather than degrades: a "measured" verdict produced without measurement is the
  self-attestation failure mode the engine replaces, so absence stops the step and surfaces
  `python3 -m pip install numpy Pillow`. SciPy/OpenCV are optional accelerators detected at runtime
  by `vqa doctor`, never required.
- **nvidia-flip** — powers [[visual-prove-engine]] `flip_region` / `vqa compare`. Degrades to flip-lite
  (numpy CSF + HyAB + edges) with an explicit `backend` field. Absence is never silent.
- **dreamsim** — powers [[visual-prove-engine]] `dreamsim_region` (Spirit / NVS). Degrades: optional cues
  skip, required cues error. Not a Literal gutter metric; foreground-biased.
- **gltf-validator** — powers [[visual-prove-engine]] `vqa mesh`. Degrades to the stdlib parser, which
  still fail-closes on NaN accessors and illegal glTF. Official validator is preferred.
- **tesseract** — powers [[visual-prove-engine]] `ocr_text`. Degrades: optional skip / required error.
  Attested strings stay attested until OCR actually runs.
- **geometric-foundation-model** — powers [[visual-prove-engine]] `vqa geometry`. Degrades to
  phase-correlation across ≥2 pinned views. A single still is not a 3D pass.
- **playwright** — powers [[visual-prove-engine]] `vqa capture` only. Python package or the
  product repo's `node_modules/playwright`. Degrades: capture is optional when a PNG already
  exists; prove never pretends a missing browser produced a verified manifest. See [[agent-output-rails]].
- **inference-belt** — powers [[ai-video-generation]]. Account + cost involved; always confirm with
  the user before spending a generation call.
- **axe-cli / pa11y / lighthouse** — the accessibility + performance measurement runners. `axe-cli`,
  `pa11y`, and `lighthouse` power [[a11y-audit-toolkit]], which tries them **in that preference order**
  and normalizes whichever one is present into a single finding schema; `lighthouse` additionally powers
  [[fe-perf-harness]] (Core Web Vitals / budget assertion). All three are Node CLIs, so the probe accepts
  either a global binary or a cached `npx --no-install` package — the toolkit shells out to `npx` only when
  the package is already available locally, never triggering a silent install. All degrade rather than
  block: a11y work falls through axe → pa11y → Lighthouse → MANUAL_CHECKLIST (exit 2), and budget work
  falls back to asserting against a Lighthouse-shaped JSON report produced elsewhere.
- **gitleaks / syft / semgrep** — the security measurement path behind the `audit` verb in
  [[lead-security-architect]] and the stage-3 scan gate in [[16-security-operating-model]]. `gitleaks`
  (secret scan) and `syft` (SBOM) power [[sec-supply-chain]]; `semgrep` (SAST) powers
  [[sec-appsec-owasp]]. Their fallbacks differ deliberately, because what an absent tool costs differs:
  `gitleaks` degrades to a named-pattern scan of the diff and the gate reports DEGRADED, since a
  history-wide entropy scan cannot honestly be reproduced by hand; `semgrep` degrades to the per-class
  review checklist and the result must be labelled `critique` rather than `audit`; `syft` **blocks**,
  because an SBOM re-derived from the manifest can differ from what shipped and a wrong SBOM is worse
  than a missing one. All three are surface-independent binaries, so the same probe works on any
  machine, and none of them may be reported as having run when it did not.
- **aio-cli** — powers [[adobe-app-builder]]. Node CLI, installed globally; `aio login` is a
  separate step and its session expires, so an authentication failure is not a missing install.
  Blocks rather than degrades: without it there is no way to reach the Developer Console,
  initialize a project, deploy actions, or read Runtime logs. The `appbuilder-*` plugin skills
  assume the latest CLI, which is what exposes the non-interactive Console commands.
- **designparser-mcp** — powers [[designparser]]. `npx -y designparser-mcp` (stdio, no
  secrets). Called from [[design-foundations]] on every design chain via
  `suggest_rules_for_context`. Degrades: design work continues; the lookup is skipped
  and named. Rule content is © designparser — use in work, do not republish as a
  vault dataset. Workspace contrast / QA / token doctrine still wins on conflict.
- **vgpu-mcp** — powers [[vgpu-webgpu]]. Hosted `https://vgpu.sh/api/mcp`, no token.
  Tools are documentation and verified examples, not a GPU. Degrades to `vgpu-cli` or
  agents.md. Detect glob `*vgpu*` (hosted tool names are otherwise too generic: `docs` /
  `examples`).
- **vgpu-cli** — powers [[vgpu-webgpu]]. `npx vgpu` (`check`, `docs`, `examples`,
  `doctor`, local `mcp`). Probe accepts a global `vgpu` bin or a cached npx install.
- **gltf-transform** — powers [[3d-asset-pipeline]]. Web delivery optimize/inspect.
  Degrades: unoptimized GLB, named. Not a substitute for `gltf-validator`.
- **threejs-devtools-mcp** — powers [[adapter-webgpu-three]]. Live Three/R3F bridge.
  Degrades to source + perfcapture. Do not use on greenfield vgpu scenes.
- **chisel-mcp** — powers [[web-3d-extensions]]. Headless CSG → glTF. Optional; never
  a standing Cursor server. `CSG_OUTPUT_DIR` is machine-local, product-repo only.
- **maige-3d-mcp** — powers [[web-3d-extensions]]. Live Four-engine demo canvas
  (`npx maige-3d-mcp`). Not a ship renderer. Relay chat; no keys in git.
- **godot-mcp** — powers [[web-3d-extensions]]. Godot 4.5+ addon + npx bridge.
- **unity-mcp** — powers [[adapter-unity-hdrp]]. Coplay HTTP or official Unity relay.
  Editor must be running. Degrades to disk. Personal vs employer Unity accounts: do not
  mix.
- **unreal-agentbridge** — powers [[adapter-unreal]]. UE 5.6 + Tempo. Northstar matching
  does not require it.
- **workspace-mcp** — the workspace's own server for MCP-only hosts (H21). No skill requires it: it is
  the contract's entry for hosts without a shell (session card, routing, guarded vault writes). Its
  installer replaces workspace-fs and uninstalls byte-exact; see `09-tools/README.md` → workspace_mcp.py.
- **rea-mcp** — the first *external* ([[externals-spec]]): someone else's package, pinned in
  `02-shared-references/externals.json` and wired by `09-tools/externals.py`. No workspace skill requires
  it; its own upstream skill (`reverse-engineer-anything`) is linked into `.claude/skills/` and
  `.agents/skills/` and carries the method. Its tools load on demand (deferred), so the per-session cost
  is the server's tool names, not its 207 schemas.

## MCP drift fields

Read by `00-bootstrap/doctor/mcp-drift.py`, a report-only check of which MCP servers each device
has. It reads server names from each tool's config file and nothing else. It installs nothing.

- **`config_names`** (an `mcp` capability; optional) — the names this server may be registered under in a
  tool's config file, as patterns (`*` matches anything; case is ignored). Use exact names
  where a wide pattern would swallow a neighbour: `linear-mcp` lists its two lane servers, so
  Synapse's `linear-sy` belongs to `synapse-gateway` and not to it.
- **`expect`** (an `mcp` capability; optional, needs `config_names`) — which devices should have it, and in which tools:
  `{"personal-mbp": ["claude-code", "cursor"]}`. Device ids come from `devices.json`. Tool ids are
  the `surfaces.json` rows that carry `mcp_config`. Empty means nothing is expected anywhere, so
  the report can never call it missing. Sean declares these; an agent does not guess them.
  A device key of `*` means every declared device; a host that is not in `devices.json` (a cloud
  session) expects nothing. Since 2026-11-17 the five servers in daily use (`figma-mcp`,
  `linear-mcp`, `designparser-mcp`, `vgpu-mcp`, `workspace-mcp`) are expected in Claude Code, Cursor
  and Codex on every device, on Sean's word: "all MCPs consistent and available across surfaces,
  devices, platforms (where possible)". `workspace-mcp` is also expected in Claude Desktop. Claude
  Desktop gets its other servers as claude.ai connectors, which no file shows, and phones and web
  chats have no MCP file at all, so neither can be checked. This replaces the 2026-11-12 seed.
- **`mcp_ignore`** (top level of the block) — name patterns for servers that are fine to leave
  undeclared. The report stops listing them. Since 2026-11-17, on Sean's word: `computer-use` and `node_repl`, which
  OpenAI's ChatGPT and Codex apps write into Codex's config themselves (the first is Codex's
  computer-use feature, off by default; the second runs a program inside the ChatGPT app). The
  workspace never relies on either.

A name in a config file proves a server is registered. It does not prove it connects or which
account is behind it. `mcp-tool-present` at the moment of use is still the only live check.

An entry with neither field is valid. Nothing can match it, so a server registered under its name
shows as "not declared" until `config_names` is added. The 15 trial entries got theirs on
2026-11-17 and have no `expect`: a trial is never expected anywhere. Where an entry's install step
names the server (`claude mcp add <name>`, or a key in `mcp.json`), the pattern is that name. For
`fxhoudinimcp`, `build123d-mcp`, `freecad-mcp`, `rhinoai` and `sweet-home-3d-mcp` the install step
leaves the name to the person, so the pattern is the product's name and may need widening.
`webgpu-inspector` and `mcp-server-kicad` arrive as Claude Code plugins, which the report does
not read. `blender-lab` also matches the older `blender-mcp` entry, whose pattern is `*blender*`.

## Capability trials

Added 2026-11-10 with the 3D tool survey ([[agentic-3d-tool-landscape]]). The rule, from Sean: a
skill, API or agent tool earns its place in 3D work only by a **measurable** improvement in
realistic rendering, in real-time frames and in pre-rendered video, **against a project's northstar
reference**. It follows [[measured-visual-verdicts]] and the change evaluator
([[change-evaluation-for-self-improving-workspaces]]): a result counts only when a script measured
it, and a change that did not help becomes an ask to Sean, never an automatic removal.

Three files carry it:

- This registry holds `status`.
- `02-shared-references/capability-trials.json` holds each trial: the guess it was adopted on, its
  role, the delivery modes it serves, and its documented claims written as probes a script can run.
  It also covers picks that are not capabilities (web APIs, code libraries, skill packs).
- `06-context/capability-trials.jsonl` is the evidence ledger. Only `capability-trial.py` writes it.

Each trial also has a row in the change ledger whose test is `capability-trial.py gate <id>`. The
trial's window lives in the `bar` block of the register: 30 days for a pilot, 60 for an adopted pick.
The change row is first checked at half that window. A gate that is still unproven then is recorded
as `probation` (the gate ran and could not decide), and the second check, on the deadline, becomes
an ask to Sean. A gate that failed is an ask at once.

| When | Run |
|---|---|
| Before using a tool | `python3 09-tools/capability-trial.py cap <id>` |
| After installing or first using it | `python3 09-tools/capability-trial.py probe <id> --write` runs its documented claims as checks |
| After it changed a render | `python3 09-tools/capability-trial.py impact --id <id> --project <dir> --northstar <row> --mode realtime\|prerendered --reference <same-pose image or frames> --baseline <two or more captures without it> --candidate <captures with it> --write` |
| For a measuring tool | Add a `calibration` block to its trial (the metric command and the pattern that reads its number), then `python3 09-tools/capability-trial.py calibrate --id <id> --reference <clean> --benign <two or more> --planted <defects> --write`. `vqa calibrate --output <dir> --keep-images` writes a ready set. |
| For a source of reference plates | `python3 09-tools/capability-trial.py reference --id <id> --project <dir> --northstar <row> --mode … --plate <file> --capture <file> --write` |
| To see what needs a decision | `python3 09-tools/capability-trial.py report` |

What the gate needs before it exits 0, by role:

- **producer** (changes pixels): a measured gain on every mode it claims to serve, larger than twice
  the spread of two or more baseline captures and larger than 5 percent of the distance left to a
  perfect match. Each mode needs its own captures: one capture cannot prove both. A gain that made
  another metric worse does not count. A trial marked `motion` needs a clip of two or more frames.
- **instrument** (measures or shows): a calibration, with the metric command registered in its trial,
  in which every planted defect scored clear of every benign variant by the benign variants' own
  spread. Two or more benign variants set the noise floor. A missed defect stays missed until a later
  calibration catches that same file; leaving it out of the next run, or editing the metric command,
  clears nothing. A profiler or debugger with no number of its own can hold instead by a measured
  gain made with it, recorded with `impact` like a producer's.
- **reference** (supplies what a northstar row is judged against): a plate measured against a real
  capture for a named northstar row, for each mode it serves.
- **fabrication** (CAD, 3D printing, electronics): outside the rendering bar. The gate never exits 0
  for these; Sean decides whether they stay. (The building-model tools are producers: their guess is
  an architecture render.)

A measurement must stand on a real northstar row. The row must be in the project's `NORTHSTAR.md`,
the file must be committed, the row's contract must be Literal (a Spirit row has no same-pose image),
and an anti-reference row is refused. The row's second cell must name the reference: the file's
name, or a folder written with a trailing slash (`plates/`) that holds it. Add the plate to the row
and commit before you measure.

The baseline is "without the tool" every time, so it is compared with the last record for the same
measurement. A baseline that moved only resets the footing, and a baseline that got worse never
becomes the footing: capturing a worse baseline cannot turn a recorded loss into a gain. If the scene
itself got worse, fix that first or measure against another row.

Every role also needs its documented claims to hold: each probed claim passes on some device. A probe
whose tool is not installed is `skipped`, which proves nothing and is not recorded.

A failed check is a question first. Most of these probes were written from documentation and have
never run on a machine with the tool, so a check that fails the first time may be the thing that is
wrong. A check that has only ever failed leaves the trial unproven and `report` asks for a diagnosis:
re-run the command by hand, read the error, then fix the check in the register or leave the failure
standing. A check that passed before and now passes on no device fails the trial. A recorded failure
is cleared by a pass, never by an edit: deleting the claim, making it manual, or changing its probe
leaves the failure standing until the claim passes again.

All cloud sessions record as one device (`cloud`), so the latest cloud run decides for the cloud. A
check that needs a key for a paid service is held unless `--allow-paid` is given, and the trial's
other checks do not inherit that key. Ask Sean before you pass the flag.

A result counts only for the probe that produced it: edit a probe or what it expects, and that claim
is unproven again until the new probe runs.

Probes run on your machines, so the register is linted as a safety boundary: no shell, no wrapper
command, no installer, `npx` only with `--no-install` first, `curl` only with read-only flags and
output inside the probe's temp folder, no secret in a header. The lint cannot see inside inline
code beyond obvious install commands; a new or edited probe is a reviewed diff.

**When a trial ends.** The gate proposes; Sean decides. On his decision to remove a tool: move its
id from `trials` to `retired` in `capability-trials.json` (`{date, decision, why}`; decisions are
`removed`, `kept-by-sean` and `merged`), delete its entry here, drop it from each skill's `requires`,
run `python3 09-tools/nightly.py --phases rebuild`, and close its change row with
`change-ledger.py verdict`. Its ledger rows stay as history. On his decision to keep a pilot that
passed: set `status` to `adopted` here and in the trial, and open a new change row for it.

Thresholds are declared before the measurement and live in the `bar` block of
`capability-trials.json` (primary metric `flip_mean` from `vqa compare`, noise factor 2, minimum
effect 5 percent). They were set by declaration on 2026-11-10, not derived from a reference;
changing them is a reviewed diff, and `validate` refuses a bar loose enough to pass anything.

**Known limit: images only.** The bar measures pictures. It does not measure frame time, so a tool
whose guess is about the frame budget can hold only through a picture gain made with the time it
freed; until then it is unproven and Sean decides at its deadline.

**Known limit: local changes.** `flip_mean` is a whole-image mean, so a change that covers a small area is diluted.
On the prove engine's calibration scene it scored three of eight planted defects below the noise-only
variant (measured 2026-11-10; numbers in [[decision-capability-trials]]). The gate never credits a gain
inside the baseline noise, but it can miss a real local gain. Compare a crop of the region the
northstar row names, the same crop for every arm.

**What a script cannot settle.** A row in the evidence ledger is checked against its own numbers, so
a verdict typed over them is refused, but the ledger is a text file: the last defence is the diff
review of `06-context/capability-trials.jsonl`.

Capabilities added with the survey:

| Id | Status | Kind | What it is |
|---|---|---|---|
| `blender-headless` | adopted | cli | Blender without its window |
| `openimageio` | adopted | cli | OpenImageIO command-line tools (`oiiotool`, `idiff`, `maketx`) |
| `colorvideovdp` | adopted | cli | ColorVideoVDP (`cvvdp`) |
| `f3d` | adopted | cli | F3D |
| `trimesh` | adopted | cli | trimesh (Python) |
| `build123d` | adopted | cli | build123d (Python) |
| `kicad-cli` | adopted | cli | KiCad's command line |
| `modal` | adopted | cli | Modal |
| `ifcopenshell` | adopted | cli | IfcOpenShell (Python, plus IfcConvert) |
| `hf-mcp` | adopted | mcp | Hugging Face's official MCP server |
| `vork` | adopted | cli | vork (Voyager) |
| `chrome-devtools-mcp` | adopted | mcp | Chrome DevTools MCP |
| `blender-lab-mcp` | pilot | mcp | The official Blender Lab MCP server |
| `fxhoudinimcp` | pilot | mcp | A community MCP server for SideFX Houdini |
| `janction-render` | pilot | mcp | JANCTION Render |
| `mitsuba-3` | pilot | cli | Mitsuba 3 (Python) |
| `webgpu-inspector` | pilot | mcp | WebGPU Inspector's Claude Code plugin |
| `apple-gpu-tools` | pilot | cli | Apple's `gpucapture` and `gpudebug` |
| `pyvista` | pilot | cli | PyVista |
| `vismatch` | pilot | cli | vismatch |
| `vmaf-cambi` | pilot | cli | libvmaf's `vmaf` tool |
| `splat-transform` | pilot | cli | PlayCanvas SplatTransform |
| `brush-splats` | pilot | cli | Brush |
| `gaia-sky` | pilot | cli | Gaia Sky |
| `yt` | pilot | cli | yt (Python) |
| `fal` | pilot | mcp | fal |
| `gradio-client` | pilot | cli | gradio_client (Python) |
| `hf-cli` | pilot | cli | The `hf` command line |
| `meshy` | pilot | mcp | Meshy |
| `tripo-cli` | pilot | cli | Tripo's command line |
| `agentcad` | pilot | cli | agentcad |
| `build123d-mcp` | pilot | mcp | An MCP server that runs build123d code in a persistent session and returns previews, measurements and exports. |
| `estampo` | pilot | cli | estampo |
| `freecad-mcp` | pilot | mcp | A community MCP server for a running FreeCAD |
| `kicad-mcp-pro` | pilot | mcp | An MCP server for KiCad review |
| `manifold` | pilot | cli | Manifold (`manifold3d`) |
| `mcp-3d-printer-server` | pilot | mcp | An MCP server that talks to a 3D printer on the local network (Bambu, OctoPrint, Klipper, PrusaLink and others). |
| `mcp-server-kicad` | pilot | mcp | An MCP server with tools across KiCad schematic capture, board layout, checks and exports |
| `slicer-clis` | pilot | cli | A slicer run from the command line (PrusaSlicer, OrcaSlicer or Bambu Studio) |
| `solidcraft` | pilot | cli | SolidCraft |
| `text-to-cad` | pilot | cli | text-to-cad |
| `tscircuit` | pilot | cli | tscircuit (`tsci`) |
| `ifc-lite` | pilot | cli | ifc-lite |
| `rhinoai` | pilot | mcp | McNeel's own MCP plugin for Rhino and Grasshopper |
| `sweet-home-3d-mcp` | pilot | mcp | A plugin that puts an MCP server inside Sweet Home 3D, a free interior design app |
| `gda` | pilot | cli | gda (godot-agent) |
| `godot-movie-maker-mode` | pilot | cli | Godot's `--write-movie` flag |

MCP match globs for these pilots were written from documentation, not from an installed server
(each carries a `_detect_note`). Correct the glob the first time the server is installed.

Picks that are **not** capabilities and live only in the trial register: the keyless web APIs
(`poly-haven-api`, `ambientcg-api`, `physically-based-api`, `nasa-svs-api`,
`nasa-image-library-api`, `nasa-epic-api`, `helioviewer-api`), the `at-hyg` star catalogue, the
key-only `marble` API, the 3MF add-on for Blender (`3mf-import-export-for-blender`, used through
`blender-headless`), code libraries that belong in a product repository
(`takram-three-atmosphere`, `tsl-textures`, `spark-splats`, `mediabunny`), skill packs and model
docs, and the three.js upgrade. `agent-browser-webgpu` is a preset of `agent-browser`, and
`unity-cli` is the successor of the server behind `unity-mcp`.

## Adding a capability

1. Add an entry to the JSON block above (id, kind, provides, detect, install, fallback, powers).
2. Add `requires: [<id>]` to each skill that needs it (its name must appear in `powers`).
3. Document it under "Per-capability notes".
4. Run `python3 09-tools/build-registry.py && python3 09-tools/validate-capabilities.py`.
5. A capability that is new to 3D work starts as `"status": "pilot"`. Add its trial to
   `capability-trials.json` (guess, role, serves, claims) and a change-ledger row
   (`python3 09-tools/change-ledger.py add --id trial-<id> --ref 02-shared-references/capability-trials.json --class other --guess "<the trial's guess>" --test '{"type":"check","tool":"09-tools/capability-trial.py","args":["gate","<id>"],"inconclusive":[2]}' --window-days 15`;
   15 days for a pilot and 30 for an adopted pick, which is half the trial's window).
   `python3 09-tools/capability-trial.py validate` fails without both.

What the **harness itself** needs in a cloud container (OpenSSH, full history, a newer git) is not a
capability: no skill requires it. Those needs, and who may fix each, are rows in
[00-bootstrap/cloud/needs.json](../00-bootstrap/cloud/needs.json).
