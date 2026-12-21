---
name: workspace-bootstrap
description: >
  The session handshake — the operational how-to for loading workspace context.
  Since bootstrap v2 (2026-07-06) the AUTOMATIC trigger is the harness: the
  ws-bootstrap SessionStart hooks + the ~/.claude/CLAUDE.md beacon inject the
  load protocol deterministically on every new/resumed/compacted session. Run
  this skill as the MANUAL re-trigger: when Sean says "/workspace-bootstrap",
  "reload the workspace", "run the handshake", when the ritual line
  ([workspace: LOADED …]) is missing from the session, or on a surface with no
  hook layer. Also run for "reconcile sessions", "end of day sync", "merge
  sessions", and as the load step after a "legion" / project trigger.
aliases:
  - workspace-bootstrap
metadata:
  synapse.triggers: "workspace-bootstrap, reload the workspace, run the handshake, ritual missing, load context, reconcile sessions, legion"
  synapse.tier: "cross-cutting"
  synapse.domain: "workspace"
  synapse.related: "open-agent-engine, harness-map, mission-fit, side-chat-handback, intent-coordination, plan-ahead, artifact-ingest"
  synapse.surfaces: "*"
  synapse.spec_version: "3.0"
---

# Workspace Bootstrap

The session handshake. Loads workspace context at session start so any agent — Claude Code, Cursor,
Perplexity, a generic MCP client, or a human — orients identically. This skill is the **operational
how-to**; the **contract** it executes is [[AGENTS]] (universal) + framework 08's *portable session
protocol* ([[08-workspace-contribution-framework]]). It assumes only a git checkout and a filesystem —
**no Google Drive, no vendor-specific mechanism.**

## Boot sequence (runs silently; one status line at the end)

1. **Resolve the workspace root** — the nearest ancestor directory containing `AGENTS.md`. That is the
   source of truth. (A tool adapter — a Claude `SessionStart` hook, a Cursor rule — may automate this,
   but the steps below work with zero tool support: just read files.)
2. **Read the contract:** [[AGENTS]]. Do **not** ingest `03-skills/skills.registry.json`.
   For the user's utterance, run `python3 09-tools/skill-loadset.py "<utterance>"` and
   read only those `SKILL.md` paths. After producing, run
   `python3 09-tools/close-out-dispatch.py --from-prompt "<utterance>" --run`.
3. **Read context** via the filesystem (in order):
   - `06-context/role-and-context.md` — who Sean is
   - `06-context/project-context.md` — active projects + pending (authoritative)
   - `06-context/session-log.md` — recent entries, newest first
   - `06-context/memory/MEMORY.md` — durable non-project memory index
   - `04-preferences/user-preferences.md` — communication style
4. **Regenerate the registry if skills changed** since last run: `python3 09-tools/build-registry.py`
   (idempotent; no-op if nothing changed).
5. **Confirm** — emit `python3 09-tools/session-status.py --surface "<this tool>"`
   (notices + all projects + pending). Then proceed into the user's request.

If a file is missing, proceed without it — note only genuinely unexpected gaps.

## Skill Loading Protocol (token-optimized)

**Load the minimum skill set for the current question.** Routing (matching the message to a skill) is
zero-cost — `description`/`triggers` are already available via the registry. Loading a `SKILL.md` costs
tokens, so never load speculatively.

1. **Route** — `python3 09-tools/skill-loadset.py "<utterance>"` (same algorithm as AGENTS.md).
   Do not ingest the registry. Fallback if the CLI is missing: match `triggers`, then look up
   `load_chains[name]`.
2. **Load in order** — read the printed `SKILL.md` paths foundation-first.
3. **Suggest, don't load** — surface `related` as options; never auto-load them.
   After produce, run `python3 09-tools/close-out-dispatch.py --from-prompt "<utterance>" --run`
   (`governed_by` lenses / SKIP classes are not verified on exit 0).

**Do not** load all spokes of a hub, project-context skills unless the project is referenced, or
framework spokes for a framework not in use. A typical question needs 1–3 skills.

When the opening message is ambiguous ("let's get started"), finish boot, then ask what to work on.

## Project Context Triggers

When these keywords appear, load the project skill set (additive — layered on workspace context).

### Legion (game project)
**Triggers:** "legion", "Legion", "my game", "game project", "the game", "Bobiverse", "Bob clone",
"factory sim", "star system".

Load in order: `legion-project` (foundation context — always first), then the relevant hub by topic —
design → `lead-game-designer`; visual → `lead-art-director`; technical → `lead-game-developer`
(ambiguous → `lead-game-designer`). Specialty skills load by topic: materials/PBR → `threejs-materials-master`;
new web GPU / WGSL → `vgpu-webgpu`; existing GLSL/Three shaders → `glsl-shader-architect`;
post-processing/VFX → `threejs-vfx-atmosphere`; Three WebGPU/TSL → `webgpu-advanced-rendering`.

## Session End

Triggered by "end of session", "wrap up", "done for today", or any closing signal. Follow framework 08's
*portable session protocol* — write via the filesystem, commit reviewable diffs:

1. Write a **Session Block** as a fragment, `06-context/sessions/<id>.md` (never a direct append to
   `session-log.md`; compaction folds it in).
2. Apply project status / pending changes to `06-context/project-context.md`.
3. Update the active project's `SESSION-STATE.md` Live handoff, and keep it under 12 KB:
   `python3 09-tools/validate-batons.py` (D98; the move is in `session-end` Step 2.5).
4. If frontmatter changed, regenerate `03-skills/skills.registry.json`.
5. Record durable non-project facts in `06-context/memory/`; learned domain insight in `08-knowledge/`.
6. Commit + push.

**Session Block format** (portable unit of state; N blocks can be merged in a reconciliation session).
The `Agent`/`Surface`/`Machine` stamp is what keeps a multi-agent project one unified thread — see
[[AGENTS]] → "Multi-agent continuity & handoff".
```
--- SESSION BLOCK ---
Date: YYYY-MM-DD
Agent: <model/tool, e.g. Claude Opus / GPT / Perplexity / local>
Surface: <Claude Code | Cursor | Perplexity | web | ...>
Machine: <hostname-derived label>
Project(s): <names>
Artifacts: - <filename> — <one-line>
Decisions: - <decision, rationale>
Pending added: - <item>
Pending resolved: - <item>
Project status changes: - <project>: <old> → <new>
Next: - <specific next action>
--- END BLOCK ---
```
Omit empty sections. **Reconciliation** ("reconcile sessions", "end of day sync") merges multiple
Session Blocks into clean updates for `session-log.md` + `project-context.md`, flagging conflicts.

## Embedded snapshot (fallback when context files can't be read)

State once: `⚠ Running from embedded snapshot — context may be stale.` Then proceed.

**Preferences:** US English, Oxford comma · lead with the answer, no preamble · flag tradeoffs, explain
rationale · make uncertainty explicit · code comments only on non-obvious behavior · audience is a
UX/product designer · DS terms (tokens, variants, states, anatomy, slot, tier, alias, primitive) ·
3-tier token model (global → semantic → component) · avoid "This isn't X, it's Y".

**Role:** Principal Lead Product Designer — Design Systems, Centric Software (enterprise PLM: fashion,
food, general product). Specializes in component architecture, token systems, Figma plugin dev,
cross-framework strategy (Vue/React/React Native/Angular), audits, deprecation, design/dev handoff.
Users: high-density data-table and form-heavy interfaces. Account: hello@snds.design.

**Projects:** Data Table Documentation · Component Set Manager (Figma plugin) · this portable workspace
refactor · AI-Powered Design Assessment · **Legion** (hard-SF game; Three.js + WebGPU; trigger "legion").

**Artifacts:** `context_descriptor_vN.N_YYYY-MM-DD.ext` — never overwrite; increment version.

## Token diet (session-start)

Token frugality is a #1 priority ([[AGENTS]]). Session-start loads **heads** and the ritual —
not specialist manuals, full skill catalogs, or evaluation protocols. Prefer trigger →
`load_chains` over preload. If the setup feels heavier than a fresh chat, run
[[harness-map]] (on demand) rather than growing always-on prose. Preloading large plugin /
skill catalogs is a known cost trap — see [[nate-jones-harness-enrichments]] §6.

## Related
- peer ↔ [[skill-placement]]
- peer ↔ [[open-agent-engine]]
- peer ↔ [[harness-map]]
- peer ↔ [[mission-fit]]
- peer ↔ [[side-chat-handback]]
- peer ↔ [[intent-coordination]]
- peer ↔ [[plan-ahead]]
- peer ↔ [[artifact-ingest]]
