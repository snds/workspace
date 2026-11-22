---
title: Synapse — competitive and adversarial review (context, harnesses, coordination, onboarding)
date: 2026-11-15
status: review for Sean, before the new application plan. No decisions yet.
related:
  - "[[07-projects/26-synapse/SESSION-STATE|Synapse baton]]"
  - "[[spacebot-spacedrive-review_2026-11-12]]"
  - "[[07-projects/32-warpcore/SESSION-STATE|Warpcore baton]]"
---

# Synapse: competitive and adversarial review (2026-11-15)

_Asked by Sean on 2026-11-15, before planning the reworked Synapse. Written by Claude Opus 5.5 ·
Claude Code · Personal MacBook Pro. Four research agents covered four slices of GitHub in parallel,
and I reviewed what they found. About 55 tools were looked at. The stars, last-push dates and
licences of the main threats were re-checked with `gh api` on 2026-11-15. Every feature below comes
from a README or the tool's docs. Nothing was installed or run. These are dated claims, so re-check
them before acting on them._

## The answer first

- **Your read of the market is right.** Nearly every tool helps an agent *recall* things, *install*
  files, or *run* more sessions. None of them helps a person *structure and grow* a workspace after
  day one. None of them shows what a harness controls or blocks.
- **Three gaps are open and nobody owns them:**
  1. **Overlap.** When several sources ship near-identical skills, nothing ranks them or recommends
     a merge. Every tool simply installs both.
  2. **Harness visibility.** No tool draws rules, skills, hooks and checks as one live diagram.
     Every existing visualizer draws code-defined flows or traces instead.
  3. **Coordinating the context layer.** Existing claims cover source files or tasks. Nobody claims
     a skill, a rule or a handoff file, or detects a collision before the merge.
- **The real threats are each strong in one layer, and none covers all four.**
  - **CC Switch** is a Tauri desktop app with a tray, the same form as Synapse. It has about 155k
    stars and is strong on Sources.
  - **OpenViking** (ByteDance) is a context tree that agents navigate. It is strong on Workspace.
  - **claude-mem** has about 117k stars. It detects agents on the machine and wires them in, so it
    is strong on distribution and onboarding.
  - **Agor** plus **MCP Agent Mail** together cover most of Coordination.
  - **spec-kit** (GitHub) has catalogs and bundles. It could reach into Sources and Onboarding.
- **Before planning, I recommend nine changes to the direction.** They are in [§5](#5-what-to-change-before-planning).
  The biggest: don't build another package manager; sit one layer above the existing ones.

## 1. The four slices at a glance

| Slice | What the market does | Leaders (stars, 2026-11-15) | What's missing |
|---|---|---|---|
| Memory and second brain | Stores and recalls facts for agents | claude-mem 117k · mem0 69k · MemPalace 61k · OpenViking 42k · Basic Memory 4.6k | Organising; rules and skills as managed things; files the user owns (most keep memory in a database) |
| Skills, rules and harness management | Installs and syncs files across agent tools | superpowers 318k · anthropics/skills 195k · CC Switch 155k · vercel skills 40k · APM 4.4k · Ruler 3k · rulesync 1.6k | Ranking duplicates; per-skill switches; seeing what a hook or gate does |
| Multi-agent coordination | Runs agents in parallel worktrees | Ruflo 82k · Beads 29k · Vibe Kanban 29k (shutting down) · Claude Squad 8.8k · Agor 1.5k · Agent Mail (Rust) 256 | Detecting collisions before merge; claims on context items; seeing sessions without their cooperation |
| Setup methods and visualization | Templates and spec methods; flow builders | n8n 211k · Langflow 157k · spec-kit 150k · OpenSpec 75k · BMAD 55k · claude-obsidian 16.5k · claudesidian 2.6k | Interview plus import for non-developers; growth after day one; diagrams of the harness |

**A caution on the numbers.** Star counts in this space are inflated by hype and are not a measure
of use. Ruflo (82k), for example, claims 98 agents and 406 tools on thin evidence of real use. Read
the stars as a measure of attention, not adoption.

## 2. Adversarial review: the tools that matter most

Each entry covers what the tool does well, where it breaks, and what we take from it. The full
per-tool notes are in the four agents' reports. This page keeps only what changes our plan.

### Sources layer

- **CC Switch** (MIT, released daily)
  - **Does well:**
    - Tray rows for each agent tool.
    - MCP servers switched on or off per tool.
    - Prompt-to-rule-file writing that saves the old text first.
    - A skills.sh search with "update all".
    - Saved "projects" of a whole setup.
    - WebDAV or S3 sync.
    - `ccswitch://` deep-link imports.
  - **Breaks on:**
    - Skills are a flat list, with no duplicates handling, no precedence and no harness view.
    - At its core it is a provider and relay switcher, with paid relay sponsors in its README. That
      conflict of interest is what gives Synapse room.
  - **Take:** write-back before overwrite, deep-link import, a choice of symlink or copy.
- **APM, Microsoft's Agent Package Manager** (Apache-2.0)
  - **Does well:**
    - An `apm.yml` manifest and a lockfile with content hashes.
    - `apm audit` rebuilds everything in a scratch folder and diffs the result against your tree,
      which catches hand edits.
    - A hidden-Unicode scan.
    - Asks consent before installing an MCP server that came in as a dependency.
    - A tighten-only policy chain (org → repo).
  - **Breaks on:** it is built for developers and CI (automated build checks). It has no GUI and no
    preference order.
  - **Take:** most of its safety model.
  - **Watch:** if APM becomes the default, Synapse should read and write `apm.yml` rather than invent
    its own manifest.
- **vercel skills / skills.sh** (MIT)
  - **Does well:** it is becoming the default skill index (CC Switch already searches it). Its lock
    file pins each skill to a commit plus a published hash.
  - **Breaks on:** telemetry is on by default.
  - **Take:** use it as a feed and verify its hashes ourselves. Don't compete with it.
- **Ruler and rulesync**
  - **Does well:**
    - Each writes rules from one source out to about 30 tools.
    - Ruler stamps `<!-- Source: path -->` on every merged block and has `ruler revert`.
    - rulesync imports existing `CLAUDE.md` and `.cursorrules` files.
  - **Breaks on:** precedence is just file order, so rules get duplicated and token cost grows.
  - **Take:** source stamps, full revert, and import from existing files.
- **The Claude Code plugin system**
  - **Does well:** namespaced `plugin:skill` names, switches per plugin, and plugins can carry hooks.
  - **Breaks on:** two plugins can ship overlapping skills and nothing ranks them. Their hooks stay
    invisible until they fire. obra/superpowers is a whole harness shipped this way, and if you
    install it next to your own rules they conflict silently.
  - **Take:** this is the platform Synapse sits on. Read its state rather than duplicating it.

### Workspace layer

- **OpenViking** (AGPL)
  - **Does well:**
    - One `viking://` tree holds memory, knowledge and skills.
    - Three tiers per item: a one-line summary (L0), an overview (L1) and the full source (L2).
      Agents read the cheap tier before opening the expensive one.
    - Searches can be limited to one folder.
  - **Breaks on:** it uses its own database rather than your git repo. Its AI summaries can drift
    from the source. The licence is AGPL, a strong copyleft licence.
  - **Take:** L0 and L1 summaries as committed files. The live parser then answers "where do I go"
    in a few lines, and a check fails when a summary no longer matches its file.
- **Basic Memory** (AGPL)
  - **Does well:** the same "plain markdown you own" idea as Synapse. Every tool is tagged
    read-only, destructive or idempotent.
  - **Breaks on:** it links notes but has no idea of how a workspace should be organised. It also
    pushes a cloud upsell.
  - **Take:** the behaviour tags on tools, so Synapse's own agent tools declare whether they are
    destructive.
- **claude-obsidian** (MIT)
  - **Does well:** it is the only tool built for daily *growth*: capture → connect → lint, a
    preview before every write, and a choice of filing method (PARA, Zettelkasten, LYT).
  - **Breaks on:** it has no harness, no rules and no coordination.
  - **Take:** preview before structural writes, recurring lint, and a filing-method choice during
    onboarding.
- **OpenSpec** (MIT)
  - **Does well:** explore → propose → apply → archive. Every change gets a folder with its reason,
    and archived changes fold back into the living spec.
  - **Take:** the same lifecycle for changes to the workspace, recorded by plan 16's change
    evaluator.
- **Graphiti** and **MemOS**
  - **Take from Graphiti:** valid-from and valid-to dates, so a newer rule retires an older one with
    a record of why (it fits the archive-not-delete rule). Also a "contradicts" link.
  - **Take from MemOS:** it promotes a repeated pattern into a draft skill. Synapse could suggest
    "this keeps happening, make it a skill" next to "combine these".

### Harness diagram

- **LangGraph Studio:** a gate is a visible pause point. A paused run shows what is waiting and
  offers resume or override. The diagram redraws when the code is saved.
- **n8n:** the design view and the last-run view are separate. Nodes that ran get ticks and
  green lines, and a past run can be pinned and replayed. The agent node has slots for model,
  memory and tools, which reads like a harness in miniature.
  - **Breaks on:** its users report the editor and the run view disagreeing about which paths ran.
    Our run view must come from real events, not guesses.
- **Langflow and Flowise:** typed ports, edges coloured by type, and a side panel when you click a
  node. Both are builders, so users wire every edge by hand and big flows turn into "spaghetti".
  Synapse should *derive* the graph from the workspace, not ask users to draw it.
- **disler's Claude Code hook observability:** hook events go to a server and from there stream live
  to a timeline. This is the data feed our animation needs. The repo has no licence, so we take the
  idea only.
- **xyflow (React Flow and Svelte Flow, MIT):** the library under most of these. It fits Tauri's web
  view and supports groups, a minimap, animated edges and automatic layout with ELK or dagre.

### Coordination layer

- **MCP Agent Mail, the Rust version**
  - **Does well:**
    - A lease on a file pattern, exclusive or shared, with a TTL (time limit), so a lease from a
      dead session expires on its own.
    - A pre-commit guard that blocks commits touching a file someone else has leased.
    - Live state in SQLite, with git keeping the history.
  - **Breaks on:**
    - Agents must remember to call it.
    - It exposes 45 tools, which eats context.
    - The Python version failed under load, which is why the Rust rewrite exists.
    - It is effectively one developer's project.
  - **Take:** the lease shape, the commit guard, and SQLite for the live state with git as the
    ledger.
- **Beads** (MIT)
  - **Does well:**
    - `bd ready` lists the work that is free to claim.
    - Hash IDs never collide across machines.
    - `bd setup claude|codex|…` installs hooks and an AGENTS.md section for each surface.
  - **Breaks on:** it adds Dolt (a version-controlled database) and tells agents to avoid markdown
    TODOs.
  - **Take:** a `setup` connector per surface. This is the "works without Warpcore" path.
- **Agor** (BSL licence, which is not open source)
  - **Does well:**
    - A self-hosted hub that runs six agent tools.
    - A family tree of sessions: which one forked or spawned which.
    - "Zones" on a board that fire a prompt when you drop work into them.
    - Agents can start sessions themselves through Agor's own MCP server.
  - **Breaks on:** it avoids collisions by isolation only, it is heavy, and it is built for teams.
  - **Take:** the session family tree and the prompt-firing zones, as a way to show handoffs.
- **Lessons from the launchers**
  - Vibe Kanban is shutting down and Crystal is frozen.
  - "Parallel worktrees plus a board" is crowded and gives no lasting advantage.
  - Synapse should not compete as a launcher.

### Onboarding layer

- **claudesidian:** the nearest match to our interview. It analyses your existing vault, moves it
  to `OLD_VAULT/`, asks about your workflow, can research your public work with your permission,
  and writes a personal rules file.
  - **Breaks on:** its import moves the old setup aside instead of merging it, and nothing helps
    after day one.
- **Agent OS:** discovers your conventions from evidence in your code, not from a questionnaire.
  This is the strongest import idea in the scan.
- **spec-kit:** separates extensions (add behaviour), presets (change wording) and bundles (a
  curated setup for a role).
- **claude-mem:** detects the agents installed on the machine and wires each one in a single step.
  For agents with no hooks, it watches their log files instead.
- **MemPalace:** setup is delivered as a skill that the agent runs and then checks. It asks whether
  you want a private setup, a shared hub, or to join an existing one. Update checks are opt-in and
  ask before upgrading.

## 3. Where Synapse's direction is already ahead

| Synapse direction | Nearest competitor | Why Synapse is ahead |
|---|---|---|
| Sources with switches, order and mute-plus-listener | CC Switch, APM | Neither ranks overlapping items or recommends combining them |
| Harness as a visible, managed object | none | Superpowers and plugins ship harnesses nobody can see |
| A change evaluator (guess, test, window, verdict) | OpenSpec archive | Nobody measures whether a change to the workspace helped |
| Checks against the workspace's own organising rules | claude-obsidian lint | Lint checks links; nobody checks structure |
| Claims and collision scoring across vendors | Agent Mail, Agor | They isolate or lease files; nobody scores live overlap or claims context items |
| Interview for anyone who uses agents, or a blank workspace | claudesidian | Single method, single host, no growth afterwards |
| Git-native, file-first, no database as the truth | Basic Memory | Same philosophy, but no rules, harness or coordination |

## 4. Gaps in our direction: what others do that we haven't planned

1. **Detecting agents and wiring them in one step.** claude-mem and Beads both do this. Synapse
   already probes which agent apps are installed (`sy-surface`), but it doesn't wire them. → Make
   wiring part of onboarding and of Coordination's connectors.
2. **A lockfile, integrity hashes and a drift audit for sources.** APM and vercel skills do this. We
   plan adopting but not pinning. → Pin every adopted item to its commit and hash. A drift audit
   feeds the change evaluator.
3. **A safety gate on adopt.** APM, claude-code-templates and SkillSpector do this. → Before adopting:
   preview every file the item will write, scan for hidden Unicode and run a skill scan, and require
   consent for any hooks or MCP servers that come in as dependencies. Synapse's own harness should
   use a tighten-only policy: a source can add restrictions but never loosen the workspace's rules.
4. **Tiered summaries for routing.** OpenViking does this. → The live parser's answer should be L0
   first, then L1, then the file. This keeps it cheap, which matters under your token-frugality
   rule.
5. **Leases with an expiry, plus enforcement at commit.** Agent Mail does this. Plan 13 has claims and
   pausing but no expiry or commit guard. → Add both.
6. **Seeing sessions without their cooperation.** Nobody does this well. Hooks plus log watching
   (claude-mem's fallback) would let the registry see Cursor or Ollama sessions that never call
   Synapse.
7. **A growth loop.** claude-obsidian, OpenSpec and MemOS each do part of this. → Recurring lint;
   propose → apply → archive for every change; "make this a skill" suggestions; valid-from and
   valid-to dates on rules.
8. **Two views of a harness.** n8n and LangGraph Studio do this. → A design view built from the
   files, plus a last-run view built from real hook events, with gates shown as pause points.
9. **Working with formats that already exist.** → Read skills.sh, Claude plugin marketplaces,
   `apm.yml`, AGENTS.md and the MCP registry. Don't invent formats where one exists.
10. **Import by evidence, with a holding area.** claudesidian and Agent OS do this. → A seasoned
    user's setup lands as a quarantined source. Synapse works out which rules are live and which are
    dead from evidence: route logs, the change ledger and git history. Then it promotes pieces with
    consent.

## 5. What to change before planning

These are my recommendations. Each one needs your yes or no before it goes into the plan.

1. **Be the layer above package managers, not another one.** Sources reads skills.sh, plugin
   marketplaces, `apm.yml` and plain git repos. Synapse's own manifest stays thin: a `sources.lock`
   with order, switches, mute state, commit and hash. This avoids a direct fight with CC Switch, APM
   and skills.sh. Synapse wins on ranking, merging and adopting, which they don't do.
2. **Make overlap the main feature of Sources.** Detect near-duplicates across sources (by name,
   triggers, embeddings and diff), rank them by your preference order, and recommend combining them
   through chat. This is the gap nobody owns, so it should be what Sources is known for.
3. **Coordination: advisory by default, enforced at the choke points.** Every tool that lasted
   chose this. Hard locks across vendor tools aren't possible, because nothing can stop Cursor's
   own writes.
   - Enforce at git hooks, at Claude Code's PreToolUse hook (which can block a tool call), and in
     Synapse's own connectors.
   - Fall back to a warning on surfaces with no hooks.
   - The plan marks each surface as "enforced" or "advised".
4. **Where the hub runs:** one per machine, authoritative for that machine, with optional sync to
   Unraid next to Warpcore so devices can see each other. If the server can't be reached, fall back
   to git for claims and handoffs. Live presence needs a server; claims and batons survive on git
   alone.
5. **Claim context items, not just files.** Skills, rules, batons and plan items can all be claimed.
   This is the differentiator in Coordination, and it fits Synapse's scope of the workspace only.
6. **Onboarding ends in a bundle.** The flow is:
   1. Detect the installed agents.
   2. Run the short interview.
   3. Recommend a bundle for the user's role, plus a filing method and a shortlist of skill
      marketplaces.
   4. Wire each surface.
   5. Show a preview.
   6. Write the workspace.

   Importing an existing workspace goes through the holding area (gap 10). The blank workspace is
   still one click away.
7. **Sit beside the editor; never replace it.** Reor died fighting Obsidian, and opcode stalled as a
   dashboard. Synapse works over the user's files and tools, so Obsidian, VS Code and the agents
   keep working without it.
8. **Take ideas, not code, from AGPL, BSL and unlicensed projects.** That covers OpenViking, Basic
   Memory, opcode, Claude Squad, Agor and disler's observability repo. MIT and Apache projects
   (Agent Mail Rust once its licence is confirmed, Beads, APM, xyflow) can be studied more closely.

9. **Synapse's rules travel with the workspace, and its fixes are announced.** Added on Sean's
   note of 2026-11-15. No competitor does this, though Beads' `prime` and MemPalace's setup-as-skill
   come closest.
   - When any surface loads the workspace, it also loads what Synapse requires of an agent, through
     the same session-start path that already prints the card.
   - Synapse can make course corrections. Each correction becomes a notice that the next agent on
     that project sees at session start: what changed, why, and what to do differently.
   - If agents need more guidance after a fix, a short rule is added to session start. That rule
     goes through the change evaluator with three limits:
     - a token budget, because session start is a cost paid every session;
     - a scope (one project, one surface, or the whole workspace), so a fix for one place doesn't
       load everywhere;
     - an end date, after which a rule that is no longer needed retires.

     These limits keep the reach of a single fix under control.
   - Open point for Sean: are course corrections limited to how project context is *organised*
     (where it lives, its format, its links)? Or may they touch the substance? The earlier line was
     that Synapse doesn't do project work.

## 6. What already exists in Synapse that these changes reuse

- **Sources:** Stage 3's import and create, and the harness compiler's "fill cheapest first" (plan
  10, D126).
- **Workspace:**
  - The index and router (`sy-index`, `sy-route`) and the checks (`sy-check`).
  - The change evaluator (plan 16, D182–D190), as the record for every adopt, combine and growth
    change.
  - The harness model (plans 09 and 10). Stage H's Harnesses screen becomes the place where the
    diagram lives.
- **Coordination:** plan 13's session registry, claims and collision scoring (W0–W2 merged), and
  framework 17's intent spec. Spacebot's ideas, from [[spacebot-spacedrive-review_2026-11-12]],
  still stand.
- **Onboarding:** Stage 3's Create templates, and project 18's `wsx` generator as the script's
  ancestor.
- **The 2026-11 redesign:** plan 17's sections (Overview, Skills, Knowledge, Harnesses, Checks,
  Personas, Agents) map well onto the four layers. Plan 17 has no Sources section yet, and it needs
  one.

## 7. Limits of this review

- Feature claims come from READMEs. Nothing was installed or benchmarked.
- Closed tools were not reviewed: Conductor, Kiro's IDE, Cursor's and Claude Code's own built-in
  multi-agent features.
- Star counts are attention, not use. I re-checked the stars, push dates and licences of the ten
  main threats. The other tools' numbers come from the agents' own `gh api` calls on the same day.
- Licences flagged as "not stated" need checking before any closer use.
