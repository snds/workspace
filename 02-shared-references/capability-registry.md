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

The fenced `json` block below is canonical and machine-read by `09-tools/validate-capabilities.py`.
The prose under each heading is the human mirror — keep them in sync (the validator checks that
every id in the JSON is documented and that `powers` + `route` targets are real skills).

```json
{
  "spec_version": "1.0",
  "mcp_ignore": [],
  "capabilities": {
    "figma-mcp": {
      "kind": "mcp",
      "config_names": ["*figma*"],
      "expect": {"personal-mbp": ["claude-code", "codex"]},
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
      "powers": ["figma-canvas-designer", "figma-design-to-code", "figma-code-connect", "figma-design-specs", "figma-diagramming", "figma-mcp-tool-usage", "figma-source-audit"]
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
      "config_names": ["linear*"],
      "expect": {"personal-mbp": ["claude-code", "cursor", "codex"]},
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
      "expect": {"personal-mbp": ["cursor", "codex"]},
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
      "expect": {"personal-mbp": ["cursor", "codex"]},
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
      "expect": {"personal-mbp": ["claude-chat-desktop", "codex"]},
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

- **`config_names`** (every `mcp` capability) — the names this server may be registered under in a
  tool's config file, as patterns (`*` matches anything; case is ignored). `linear*` covers
  `linear-personal` and `linear-c8`.
- **`expect`** (every `mcp` capability) — which devices should have it, and in which tools:
  `{"personal-mbp": ["claude-code", "cursor"]}`. Device ids come from `devices.json`. Tool ids are
  the `surfaces.json` rows that carry `mcp_config`. Empty means nothing is expected anywhere, so
  the report can never call it missing. Sean declares these; an agent does not guess them.
  The `personal-mbp` entries were seeded on 2026-11-12 from what that Mac had that day, on Sean's
  word. They are a baseline for noticing a loss, not a statement of what it ought to have.
- **`mcp_ignore`** (top level of the block) — name patterns for servers that are fine to leave
  undeclared. The report stops listing them.

A name in a config file proves a server is registered. It does not prove it connects or which
account is behind it. `mcp-tool-present` at the moment of use is still the only live check.

## Adding a capability

1. Add an entry to the JSON block above (id, kind, provides, detect, install, fallback, powers).
2. Add `requires: [<id>]` to each skill that needs it (its name must appear in `powers`).
3. Document it under "Per-capability notes".
4. Run `python3 09-tools/build-registry.py && python3 09-tools/validate-capabilities.py`.
