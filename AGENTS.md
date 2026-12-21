# AGENTS.md — Universal Agent Context

_Status: **canonical** universal cross-agent contract for this workspace._
_spec_version: 1.0 · Owner: Sean Sands · Machine entry point: [llms.txt](llms.txt)._

---

## Purpose

This file defines the universal operating contract for any agent or LLM entering this workspace.

Its job is to help any capable system understand:

- what this workspace is
- what to read first
- where context lives
- how skills are discovered
- how project-local instructions interact with workspace-level rules
- how to write safely without breaking existing Claude support

---

## Workspace identity

This workspace is a long-lived personal AI operating environment for Sean Sands.

It is designed to work across:

- multiple models and agent runtimes
- multiple devices and operating systems
- markdown-first knowledge management through Obsidian
- versioned, resilient change management through Git and related repositories

The workspace is both a knowledge base and an execution environment.

---

## Core rules

- **Portable-first.** No mechanism here may depend on a single vendor, device, surface, or cloud
  drive. The git checkout is the source of truth; the plain filesystem is the I/O layer. Any capable
  agent must be able to work here by reading this contract — nothing else required.
- **Plain language is standing.** It applies to every reply, in every project and every folder,
  on every surface. Answer first. One idea per sentence. Ordinary words. Expand jargon the first
  time you use it. Keep the depth. The full rule is
  [04-preferences/user-preferences.md](04-preferences/user-preferences.md). The sentence surfaces
  inject is the `rules` block in [beacons.json](02-shared-references/beacons.json). The project
  you have open does not carry this rule.
- **One output shape for every agent.** Plans, reports, status and handoffs follow
  [output-contract.md](02-shared-references/output-contract.md); each model's habits and their counters are in
  [model-steering.md](02-shared-references/model-steering.md). Check: `python3 09-tools/output-check.py <file> --shape <shape>`.
- **Plain tickets.** Linear, Jira and GitHub items use [plain-ticket-rule.md](02-shared-references/plain-ticket-rule.md). Copy board status names; never invent a Linear project. PRs name their issue (`Closes SEA-123`).
- **Feed the workspace, learn from the others.** On entry run `python3 09-tools/agent-feedback.py brief --family <yours>`;
  before you finish, record one lesson with `agent-feedback.py add`. CI refuses substantive work without one.
- **Link tracked items.** A reply that mentions a step, exit test, decision, ask or open item links
  to that line: the project's status page with `#<item id>`, or a GitHub link with an anchor. It
  must open on Sean's Macs, the Windows PC and his iPhone, so a local path or app link never stands
  alone. Full rule: [user-preferences.md](04-preferences/user-preferences.md) (Linked references).
- **Externalize everything; nothing durable lives only in private memory.** No durable content — learnings,
  insights, workflows, decisions, project context, assets — may live only inside any single agent's
  private/internal memory (Claude Code's `.claude` memory, a Chat profile, a Design session, a
  per-tool store). Route every durable thing to the workspace at its correct layer per the
  [routing map](02-shared-references/workspace-ontology.md). **Actual repos, codebases, and non-Figma
  working files/assets** go to the platform-relative `Projects` directory (resolve to the local
  checkout per device; never hardcode a path, never store them inside this portable workspace). A
  memory helper may keep a copy if it is mirrored here; employer memories may too, never customer data
  ([decision-memory-helpers-mirrored](06-context/memory/decision-memory-helpers-mirrored.md)). Vendor Canvas/Artifact/HTML
  panels are not durable — write the vault file, or on web emit a copy-ready path
  ([decision-vendor-surface-artifacts](06-context/memory/decision-vendor-surface-artifacts.md)).
  Rationale + full routing:
  [decision-externalize-everything-to-workspace](06-context/memory/decision-externalize-everything-to-workspace.md).
- Prefer additive changes over destructive ones; when retiring something, archive it with provenance
  (see [Mutation policy](#mutation-policy)).
- Use canonical files already in the workspace before inventing new sources of truth.
- Keep human-readable markdown and machine-readable manifests aligned. Frontmatter is the source of
  truth for the skill graph; `03-skills/skills.registry.json` is generated from it, never hand-edited.
- Favor idempotent updates, deterministic naming, and reviewable diffs.
- **Token frugality is a #1 priority.** This brain must never cost more tokens than the value it adds.
  Read the **head** of a log, never a whole growing file (archives: see Memory tiers). Load a skill only
  when its trigger fires; prefer the smallest sufficient context. When editing an **auto-loaded** file (this contract, `CLAUDE.md`,
  a `.cursor` rule), keep additions terse — every line there is a recurring per-session cost.
- **Ask why before you adopt** a reference's structure (or keep yours): whose reason, does it
  hold for us? `03-skills/why-check/SKILL.md`.
- **Order of operations before executing.** Multi-step / dual-repo / consume work prints a numbered
  sequence and the first later-breaker before writing. Skill: `03-skills/plan-ahead/SKILL.md`.
- Before writing anything, consult the routing map in [workspace-ontology.md](02-shared-references/workspace-ontology.md).
- **Context is king — resolve the context profile before any repo action or delivery.** Who owns the
  work and who reviews it is a *declared fact*, never a guess:
  [00-context-profiles.md](02-shared-references/delivery-playbooks/00-context-profiles.md). This
  workspace itself is `personal-solo` (direct commits + the session-end commit are expected). Employer
  repos (`centric-engineering`) are the opposite: **no auto-commit, no self-merge, no direct pushes —
  branch → PR → human engineer review.** Resolution: Sean's explicit word → project declaration → repo
  remote (`git remote -v`) → stop and ask. Unresolvable = act under the most restrictive profile. The
  commit/push steps in the handoff protocol below apply to the workspace repo and other
  `personal-solo` repos only — never generalize them to employer repos.

---

## Bootstrap on a checkout

The workspace is a plain git checkout. Resolve the workspace root deterministically:

> **Workspace root = the nearest ancestor directory that contains `AGENTS.md`.**

No cloud-drive path probing, no mount detection, no sync layer. Read and write ordinary files at
that root; git is the source of truth and the sync mechanism. (Tool adapters may add ergonomics — a
Claude hook, a Cursor rule — but the contract above is sufficient with zero tool support.)

## Canonical read order

When entering the workspace without prior context, read in this order:

1. [llms.txt](llms.txt) — machine entry point
2. `AGENTS.md` (this file)
3. Context, in `06-context/`: [CRITICAL_FACTS.md](06-context/CRITICAL_FACTS.md) first, then
   `role-and-context.md`, `project-context.md` stubs (`project-context-detail.md` and
   `project-registry.md` on demand), the **head** of `session-log.md`; then
   [user-preferences.md](04-preferences/user-preferences.md). On demand only: `memory/MEMORY.md`
   (index) and `artifact-registry.md` (query `python3 09-tools/artifact-find.py "<terms>"`; never ingest).
4. The active project's `SESSION-STATE.md` — its **Live handoff** block first
5. The request's skill load set — see [Skill loading precedence](#skill-loading-precedence)
6. [trigger-routes.json](02-shared-references/trigger-routes.json) — curated high-leverage
   trigger → load hints (shared via `09-tools/prompt_route.py`). Do
   not ingest the generated [trigger-routes.md](02-shared-references/trigger-routes.md).
7. Match knowledge via [knowledge-hints.json](02-shared-references/knowledge-hints.json)
   and `_INDEX.md` `Triggers:` lists — read **matched entries only**, never the whole index.
8. [workspace-ontology.md](02-shared-references/workspace-ontology.md) — vocabulary + routing map
9. Delivery playbooks, in their own load order: resolve the context profile FIRST
   ([00-context-profiles.md](02-shared-references/delivery-playbooks/00-context-profiles.md)),
   then the audience contract (01), then the medium playbook the request's own words imply
   (02 diagrams · 03 data/charts · 04 documents/specs · 05 Proofboard) — see
   [delivery-playbooks/README.md](02-shared-references/delivery-playbooks/README.md)
10. Shared references in `02-shared-references/` when relevant; skill files when performing specialized work

If a task is clearly project-scoped, read that project per [Project contract](#project-contract) right after step 4.

## Session-start ritual (every surface)

On the **first reply of a new session**, emit the stdout of:

`python3 09-tools/session-status.py --surface "<this tool>" --via "<hook-or-manual>"`

That card is what Claude Code already shows: notices (bootstrap MISSes, stale audit, unpushed commits), then last session, pending count, **every** `07-projects/*/SESSION-STATE.md`, git state. Do not shrink it to one Active project. Do not skip it because the user asked something simple. Continuations and Task workers skip it. Surfaces without a shell: say `[workspace: RULES-ONLY · via:<surface>]` and still name pending + the active project's Live handoff if those files were pasted.

The ABI line `[workspace: LOADED · …]` is frozen (SessionEnd audit). The card's `via:` is `<user|project|cursor>-hook/<source>`, or `session-status` when the agent ran the CLI itself.

---

## Folder semantics

- `00-bootstrap/` — bootstrap docs, setup, adapters, environment logic
- `01-frameworks/` — reusable frameworks, methods, and operating models (incl. the contribution framework that governs edits to this workspace)
- `02-shared-references/` — durable standards: ontology + routing map, frontmatter spec, reasoning/artifact standards, delivery playbooks (`delivery-playbooks/` — context profiles, audience contract, medium playbooks, the Proofboard validation-harness standard)
- `03-skills/` — reusable capabilities; `skills.registry.json` is the generated skill graph (source of truth = each `SKILL.md` frontmatter)
- `04-preferences/` — stable, deliberately set behavioral defaults
- `05-artifacts/` — generated outputs, active artifacts
- `06-context/` — durable operational context; `06-context/memory/` is the typed, non-project memory layer
- `07-projects/` — project workspaces with local instructions and deliverables
- `08-knowledge/` — long-lived domain insight learned from real work
- `09-tools/` — scripts, generators, validators, automation
- `_archive/` — retired files, each with provenance in `ARCHIVE-LOG.md`

Root helper files (`_HOME.md`, `_SKILLS.md`, …) and per-domain MOCs are Obsidian navigation for humans (Dataview renders them only in Obsidian), not replacements for the canonical registry/manifests.

---

## Context precedence

When multiple context files exist, apply this order of precedence:

1. Explicit user instruction in the current session
2. Active project-local context files
3. Workspace bootstrap and manifest files
4. Shared references and frameworks
5. Historical artifacts and archived materials

Project-local overrides should be interpreted narrowly and should not silently rewrite workspace-global policy.

---

## Doctrine precedence (skills vs plugins)

When workspace doctrine and an installed plugin skill disagree, resolve in this order — **highest wins**:

1. **Workspace frameworks** (`01-frameworks/`, especially #06 QA, #08 contribution, #11 failure analysis, **#13 Domain Rigor Stack**, domain L1s #02 / #12 / #14 / #15 / #16, **#17 intent coordination**, and **#18 DS×AI**)
2. **Workspace skills** (`03-skills/`) — including thin **wrapper** hubs that own triggers, bans, and routing
3. **Installed plugin skills** (Cursor/Claude marketplaces: design-skillstack, impeccable, arch-guild, pstack, superpowers, adobe, etc.)

Plugin depth is welcome. It must not silently override workspace done-gates, absolute bans, or measurement rules. Prefer the three-way contract used by `/qa` and `/motion`: workspace **wrapper** owns vocabulary + refuse cases; plugin **base** owns technique depth; never reimplement the base inside the vault.

Skills may declare `synapse.defers_to` in frontmatter `metadata` (and/or a Defers-to section in the body) when they wrap or overlap a plugin. See [skill-frontmatter.md](02-shared-references/skill-frontmatter.md) and [13-domain-rigor-stack.md](01-frameworks/13-domain-rigor-stack.md).

---

## Domain rigor (five-layer stack)

Any new or materially improved skill hub/spoke/addendum must satisfy the **Domain Rigor Stack** ([13-domain-rigor-stack.md](01-frameworks/13-domain-rigor-stack.md)): L1 operating model, L2 command/contract surface, L3 measurement, L4 foundation→hub→spoke load chain, L5 multi-voice + doctrine routing. Instantiation varies by domain; omitting an intent is a defect. Native "create a skill" flows that skip this checklist are insufficient — follow #13's authoring algorithm.

---

## Skills discovery contract

Skills are discoverable by both humans and machines through one generated graph:

1. `03-skills/skills.registry.json` — the graph (tiers, prerequisites, related, triggers,
   precomputed `load_chains`), generated from frontmatter by `09-tools/build-registry.py`;
   agents reach it through `skill-loadset.py` (below).
2. [trigger-routes.json](02-shared-references/trigger-routes.json) (+ generated
   [trigger-routes.md](02-shared-references/trigger-routes.md)) — curated high-leverage routes
   shared by the Claude dispatcher through `09-tools/prompt_route.py` (which resolves the
   brain checkout even when CWD is an employer repo). Regenerate markdown with `09-tools/build-trigger-routes.py`.
3. [knowledge-hints.json](02-shared-references/knowledge-hints.json) — curated knowledge paths
   for the same Layer-0 matcher.
4. Each `03-skills/<name>/SKILL.md` — the skill itself; its frontmatter is the source of truth.
   Spec: [skill-frontmatter.md](02-shared-references/skill-frontmatter.md).
5. `_SKILLS.md` and per-domain MOCs — human navigation.

Each skill's frontmatter is Agent Skills standard: `name`, `description` (routing prose) at the
top; graph keys (`triggers`, `tier`, `hub`, `prerequisites`, `related`, `governed_by`, `surfaces`)
in `metadata` as `synapse.<key>` strings. When improving skills, extend frontmatter — never
duplicate a skill per agent.

## Skill loading precedence

Foundations load before hubs load before spokes. This is **computed from the graph**, not guessed.
Any agent — with or without tool hooks — runs the same algorithm:

```
load_set(message, registry):
  matched   = skills whose `triggers` match the message
  required  = for each matched skill, the union of its load_chains[name]   # ancestors + self, ordered
  ordered   = merge the chains, preserving order; dedupe; foundations first
  suggestions = union of `related` for required skills, minus required     # surfaced, never auto-loaded
  lenses    = union of `governed_by` for required skills                   # load AFTER output (close-out)
  return ordered, suggestions, lenses
```

Do **not** ingest `skills.registry.json` (~55k tokens). Compute the same `load_set` with:

`python3 09-tools/skill-loadset.py "<utterance>"`

It prints matched skills, ordered `03-skills/<name>/SKILL.md` paths (foundation-first), suggestions,
and the close-out command. After producing, run that command:

`python3 09-tools/close-out-dispatch.py --from-prompt "<utterance>" --run`

Exit 0 means runnable CLIs passed; SKIP classes are **not** verified. Exit 2 is honest skip only.
`close-out-dispatch.py --check` is the command-hub L3 coverage gate (every `rigor_role: command-hub`
must name a detector in that table).

`load_chains[name]` is precomputed in the registry (foundation → hub → spoke), so even a weak or
offline agent needs no graph traversal — it looks up the chain and reads those `SKILL.md` files in
order. Only `prerequisites` and the implicit spoke→`hub` edge are hard (load-before). `related` is
navigational (never auto-loaded). `governed_by` lenses load **after** the skill produces — invoke
`03-skills/close-out/SKILL.md` (mint a missing detector and push here; page Sean only if
self-critique or mint still fails). Vault gaps beyond QA → `03-skills/self-improve/SKILL.md`.
Hubs and foundations must declare `triggers` (registry CI).
Vendor Figma plugin skills are mechanics only; workspace `figma` + `design-engineer` own
token/component doctrine.

Worked example — "dark-mode palette for this dashboard" → `design-foundations` → `found-color` →
`lead-ui-designer` → `uid-color-for-ui` (lenses after produce: `qa`, `a11y-visual`).

---

## Capability preflight (external tool dependencies)

Some skills declare `requires: [<capability-id>]` (an MCP server or CLI). Preflight it before use per
[capability-registry.md](02-shared-references/capability-registry.md) (probe, then degrade / block / route).
**Never call a required tool unconfirmed; never fail silently.**

---

## Project contract

Each project under `07-projects/` should be interpretable by any agent.

Preferred local discovery order:

1. `SESSION-STATE.md` — its **Live handoff** block first
2. `README.md`
3. project-level agent adapter files such as `CLAUDE.md`
4. local config or context files such as `.visual-qa-context.yaml`
5. supporting specs, plans, or notes

---

## Mutation policy

All agents default to safe, reviewable mutation. **Where a piece of information belongs, and how to
add it, is governed by the routing map** ([workspace-ontology.md](02-shared-references/workspace-ontology.md))
and the full per-layer rules in [01-frameworks/08-workspace-contribution-framework.md](01-frameworks/08-workspace-contribution-framework.md).
Read those before writing.

Preferred actions:

- add or extend skills via frontmatter (then regenerate the registry); add cross-links reciprocally
- add adapter files; add validation/generation tools; update canonical docs in reviewable diffs
- record durable non-project facts in `06-context/memory/`; record learned domain insight in `08-knowledge/`

Avoid by default:

- renaming a `SKILL.md` file/dir or a stable root file (breaks loader paths + Obsidian links — add `aliases` instead)
- moving folders with active references without re-pointing them
- **deleting** anything — archive to `_archive/` with an `ARCHIVE-LOG.md` entry + tombstone instead
- introducing hidden state that bypasses git or human review
- hand-editing generated files (`skills.registry.json`)

---

## Git and Obsidian resilience

This workspace should remain durable under long-term use.

Agents should preserve:

- markdown readability in Obsidian
- stable paths and names for links and automation
- small, auditable diffs where possible
- replayable or idempotent setup logic
- explicit manifests over undocumented assumptions

When adding structure, prefer formats that are friendly to both markdown readers and automation.

---

## Adapter model

Tool files (`CLAUDE.md`, `CURSOR.md`, `PERPLEXITY.md`, `GEMINI.md`, `WARP.md`, …; list in
[00-bootstrap/SURFACES.md](00-bootstrap/SURFACES.md)) are thin adapters over this one contract, not
peers or forks. Each says only how its tool executes the contract, never holds logic or state the
contract lacks, and no tool is privileged. No adapter is needed for full fidelity.
Onboard from `00-bootstrap/adapters/_ADAPTER-TEMPLATE.md`.
Never symlink this contract onto an adapter's filename (some tools concatenate every instruction file).
Never add `.cursorrules` / `.windsurfrules` / `.clinerules` (first-match can hide this file).

---

## Multi-agent continuity & handoff

**The guarantee: one workspace = one contract = one continuous, shared state.** A project, conversation,
or session is a **single unified thread** no matter how many agents, models, surfaces, or devices touch
it. Mid-project handoff between *any* agents — Claude → Cursor → Perplexity → a local model → a human and
back — must feel seamless, never like separate contracts or restarted context. This is the hardest part of
multi-agent work, so it is a first-class contract obligation, not an afterthought.

**Living spec (scale).** When two or more agents or worktrees share a job, the plan is a file
([intent-spec](02-shared-references/intent-spec.md)), not the chat. Approve it, then
`python3 09-tools/intent-run.py gate` / `ready` / `worktree add` / `verify`. Doctrine:
[17-intent-coordination-operating-model.md](01-frameworks/17-intent-coordination-operating-model.md).
The Intent desktop app is optional GUI (`intent-run.py install-app`). Open Engine still
carries movement only.

### Single shared state (no private contexts)
Every agent reads from and writes to the **same** state. An agent must never keep a private/parallel
context store; it updates the shared one so the next agent inherits an unbroken thread.

| State | Holds | Cadence |
|---|---|---|
| Active project `SESSION-STATE.md` (its **Live handoff** block) | "pick up exactly here": current focus, working set, last action, next action, open decisions, blocked-on, in-flight/do-not-touch | updated **continuously** + at every handoff |
| `history/YYYY-MM.md` beside a baton (a project's, or a scoped one deeper in it) | the baton's older history, by month, once it passes 12 KB (all but the newest 5 entries, finished log notes) | moved word for word — by the workspace app on its own, or by hand; read on demand |

| `06-context/side-chat-inbox.md` | mid-session side-chat → parent continuity (one pending paragraph + pointers) | written by [[side-chat-handback]] (`/side-chat-handback`); parent marks `consumed`. Gitignored. Not a session-end. |
| `06-context/sessions/<id>.md` fragment | this session's block (a disjoint file per session) | written at session end; compaction folds it into `session-log.md` |
| `06-context/session-log.md` (+ `session-log-archive.md`) | chronological history, newest-first, attributed; **bounded** (old blocks archived) | folded from fragments; read the **head** only |
| `06-context/memory/` | durable, non-project facts + decisions | when a durable fact emerges |

**Memory tiers** ([decision-memory-tiers](06-context/memory/decision-memory-tiers.md)): **current** (Live handoff, session-log head) is read every session; **recent** (a baton's history section, `session-log.md`) when the question is about lately; **long-term** (`history/` via its `README.md` index, `session-log-archive.md`, `project-context-detail.md`, memory, git) is queried with `python3 09-tools/project-recall.py <project> "<words>"` for anything older or any when/why — never assumed empty.

### Handoff protocol (tool-neutral — every agent follows this)
1. **On entry** — read this contract, then the active project's `SESSION-STATE.md` **Live handoff** block
   and the head of `session-log.md`. You now hold the same context the previous agent had. Do **not** infer
   state from scratch or assume a fresh project.
2. **While working** — keep the Live handoff block current as the situation changes (focus, working set,
   decisions). It is the baton, not a journal.
3. **On handoff / pause / end** — rewrite the Live handoff block (atomically, no stale fields) and write your
   session block as a **fragment** (`06-context/sessions/<id>.md` with a `SessionID:` line) — not a direct
   append to `session-log.md`. Compaction folds it in. Leave the next agent a clean "next action."
   A baton over 12 KB moves older history to `history/` word for word, then `build-history-index.py`
   and `validate-batons.py --lossless` (the workspace app does this by itself).
   If this session hit a vault gap (missed route, broken edge, transferable process, missing spoke),
   invoke `03-skills/self-improve/SKILL.md` before leaving so the other machine inherits the mint.
4. **Concurrent edits** — disjoint fragments + the `merge=union` log rarely conflict now, so concurrent
   sessions/machines/surfaces mostly reconcile automatically (compaction at session-start/end). `/reconcile`
   remains for the structured `project-context.md` merge, which is flagged for a human, never auto-guessed.

### Two handoff modes
- **Boundary handoff (tool → tool):** a session ends in one tool and resumes in another — driven by the
  session-start/-end protocol (read the baton on entry, write it on exit).
- **Dynamic handoff (model swap *within* one tool — e.g. Cursor switching models mid-task):** there is **no
  session boundary** and often no explicit event. Continuity is carried two other ways: (a) the tool's
  always-on rule (`.cursor/rules/*.mdc`, `alwaysApply:true`) re-injects this contract into **every** request
  regardless of the active model, and (b) all state lives in **files read on demand**, not in the model — so a
  freshly-swapped-in model still has the contract and the same baton. Its one extra obligation: **re-anchor on
  your turn** — if you may have just become active or are resuming, re-read the project's Live handoff block
  and load the skills the task needs (per the precedence algorithm) *before acting*. The chat history is
  shared, but workspace state must be re-read from files; don't assume the prior model's loaded context is yours.

### Agent self-identification
Every session-log entry and Live handoff update stamps **Agent · Surface · Machine** (e.g.
`Claude Opus / Claude Code / Personal MBP`, `GPT / Cursor / Work MBP`, `Perplexity / web`). Attribution is
what lets one continuous thread show *who did what* without fragmenting into per-agent contexts.

Full per-layer protocol: `01-frameworks/08-workspace-contribution-framework.md` → "Portable session protocol".

---

## Write-quality gates

**Any capable agent may write here — not just Claude — but every write, on every surface, clears four
gates.** Detail: [framework 08](01-frameworks/08-workspace-contribution-framework.md) → Write-quality gates.

1. **Quality** — complete (no stubs, TODOs or template tokens), valid frontmatter, in the file's structure and voice (frameworks 05 + 06).
2. **Intent integrity (no loss)** — understand a file's intent before editing; drop nothing silently.
3. **Cross-link continuity** — update every cross-linked file, regenerate, pass the validators.
4. **No zombies — archive-or-regenerate** — archive with provenance, generate the replacement, repoint links.

**Embedded, not commit-only.** Done on a vault write means the relevant validators ran in this session,
not only that files were saved. Commit/CI is the backstop.

**Enforcement (before claiming a write complete; CI runs it too):** `python3 09-tools/nightly.py --phases rebuild`
(owns the rebuild fixpoint; never hand-sequence the generators), then `python3 09-tools/workspace-harness.py`
(every gate in order, reachability, token budgets). Gate 2 stays with the authoring agent + PR review.
