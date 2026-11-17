# Frameworks — Overview and Navigation

_Workspace: `01-frameworks/`_
_Last updated: 2026-09-11_

Eighteen top-level documents that govern how design, **components & patterns**, **design systems × AI**, collaboration, research, craft, QA, **perception integrity**, **anticipatory failure analysis**, **realtime photoreal operations**, **domain rigor for every skill hub**, **engineering / analysis / security operations**, **intent coordination**, integration, and **contribution to the workspace itself** get made across all projects. They sit above any project-specific skill or context. **#09 is the design-domain hub** for components and patterns; **#18 is the design-systems × AI operating model** (Frost/Southleft); **#17 is intent coordination**; **#13 is the meta-stack** every other domain must instantiate. They're the portable layer that stays consistent even when the specific work shifts.

This README is the orientation layer. Load it when you need to know which framework applies, or when you're working in a token-constrained context and want the compressed summary without loading all nineteen full documents.

---

## The nineteen frameworks

| # | Framework | Answers |
|---|---|---|
| 01 | **[[01-frameworks/01-aesthetic-lens|Aesthetic Lens]]** | Why does this feel right? |
| 02 | **[[01-frameworks/02-ui-ux-operational-framework|UI/UX Operational Framework]]** | How do we systematically decide about hierarchy, interaction, and metaphor? |
| 03 | **[[01-frameworks/03-collaboration-and-critique-framework|Collaboration and Critique Framework]]** | How do we work together? |
| 04 | **[[01-frameworks/04-research-and-evidence-framework|Research and Evidence Framework]]** | What do we know, and how do we know it? |
| 05 | **[[01-frameworks/05-last-mile-craft-framework|Last-Mile Craft Framework]]** | How do we finish well? |
| 06 | **[[01-frameworks/06-qa-operating-model|QA Operating Model]]** | How do we frame QA outcomes against target-user expectations on first delivery? |
| 07 | **[[01-frameworks/07-integration-and-review-framework|Integration & Review Framework]]** | How do we land work so it merges cleanly and reviews well? |
| 08 | **[[01-frameworks/08-workspace-contribution-framework|Workspace Contribution Framework]]** | How/when/where/what/why do we edit the workspace itself? |
| 09 | **[[01-frameworks/09-component-and-pattern-framework|Component & Pattern Framework]]** | What is each component for, when do I reach for it, and how do they compose? |
| 10 | **[[01-frameworks/10-perception-integrity|Perception Integrity]]** | Are the pixels I'm judging real? |
| 11 | **[[01-frameworks/11-anticipatory-failure-analysis|Anticipatory Failure Analysis]]** | How will this fail, and would I catch it — before I propose it or call it done? |
| 12 | **[[01-frameworks/12-realtime-photoreal-operational-framework|Realtime Photoreal Operational Framework]]** | How do we choose techniques, allocate frame budget, and prove movie-level fidelity under camera interaction? |
| 13 | **[[01-frameworks/13-domain-rigor-stack|Domain Rigor Stack]]** | How does every skill hub realize evaluate→measure→route→refuse-shallow-overrides? |
| 14 | **[[01-frameworks/14-engineering-operating-model|Engineering Operating Model]]** | How do we shape, verify, and ship FE/BE/DevOps/mobile work with done-gates? |
| 15 | **[[01-frameworks/15-analysis-operating-model|Analysis Operating Model]]** | How do we go from question → valid method → decision without narrative theater? |
| 16 | **[[01-frameworks/16-security-operating-model|Security Operating Model]]** | How do we threat-model, build, scan, and monitor so security is a quality dimension? |
| 17 | **[[01-frameworks/17-intent-coordination-operating-model|Intent Coordination Operating Model]]** | How do many agents stay aligned to designed intent (living spec, waves, verify)? |
| 18 | **[[01-frameworks/18-design-systems-ai-operating-model|Design Systems × AI Operating Model]]** | What is the system, how may AI attach to it, and what must be true before generated UI ships? |
| 19 | **[[01-frameworks/19-research-operating-model|Research Operating Model]]** | How deep should this research go, how is it run in this field, and what did the approach teach the workspace? |
| 20 | **[[01-frameworks/20-content-operating-model|Content Operating Model]]** | What does this reader need right now, where does each sentence belong, and can they parse it on the first read? |

---

## Recommended reading order

**First pass (01–06).** Read in numerical order. They build on each other — Aesthetic Lens sets the philosophical ground, UI/UX lays operational structure on top, Collaboration and Research govern how the work gets produced and justified, Last-Mile governs the finishing layer that ties it all together, and the QA Operating Model frames every audit / review / iteration outcome against target-user expectations. Frameworks 07 (integration) and 08 (contribution) are orthogonal meta-layers — load them when landing work or editing the workspace itself. Framework 09 (component & pattern) is the design-domain hub — load it for any component/pattern work. Framework 10 (perception integrity) is the cross-cutting precondition to *all* visual evaluation — it fires the moment a fine visual detail is in question, in any domain. Framework 11 (anticipatory failure analysis) is the input-time twin of 06 — it fires *before* a technique with a visible failure surface is proposed or built, and again at the done-boundary before "ready for review."

**By context (once familiar).** Load only what's relevant:

| Working on… | Load at minimum |
|---|---|
| Creative direction, aesthetic reasoning, visual identity | 01 |
| IA, interaction decisions, pattern choice, expertise design | 01, 02 |
| Design system work, component audit, triage | 01, 02, 05, 06, 09, **18** |
| Component/pattern choice, composition, the component schema, DESIGN.md | 09 (+ 01, 02) |
| AI generating, inspecting, or adopting UI through a DS (vibe coding, MCP, gen UI, steel curtain) | **18**, 09, 06, 14 |
| Difficult conversation, pushback, shared disagreement memory | 03 |
| Evidence threshold, confidence tier, advocacy calibration | 04 |
| Design review, visual QA, handoff, finishing audit | 01, 02, 05, 06, 10 |
| Iteration, refinement, clean-up, alignment work | 06 (always), then 05, 10 |
| Judging any fine visual detail — render, screenshot, artifact, reference, asset | 10 (always) |
| About to propose/build a technique with a visible failure surface (shader, post-process, render, generator, layout) | 11 (always), then 10 |
| Game / 3D / shader / render review (any project; Legion as testbed) | 01, 05, **12**, 10, 11 |
| Realtime photoreal, frame budget, flythrough / camera QA | **12**, 10, 11 (then imaging + `realtime-visual-craft`) |
| Adding/improving any skill hub, spoke, command surface, or plugin wrapper | **13** (always), then #08 |
| Job-context ontology / standing methods (UX, eng, game, vision, …) | **13** + `02-shared-references/domain-constitutions/` |
| FE / BE / DevOps / mobile engineering delivery | **14**, 06, 11, 16 (when trust boundaries) |
| Data science, experiments, analytics, PM evidence | **15**, 04 |
| Security, threat model, auth, supply chain, AppSec | **16**, 14, 11 |
| Game art direction (Legion) | 01, 05, 12 |
| Icon / variable font system | 01, 05, 10 |
| Architectural or interior reference | 01, 05 |
| Branching, PRs, merging, multi-branch consolidation | 07 |
| Editing the workspace itself — skills, frameworks, memory, archive, structure | 08 (+ **13** for skill clusters) |
| Multi-agent / parallel implementors / living spec | **17**, mission-fit, `intent-run.py` |
| Any words a person reads: UI copy, help, docs, articles, email, marketing, assistant replies | **20**, 06 (+ 02 for UI) |
| Full design-engineered delivery | 01–07 |

---

## Compressed summaries

Each summary captures: core conviction, when to invoke, key operating habits. Use these as a quick reference when the full doc is overkill. When the conversation requires depth, load the full framework.

### 01 — Aesthetic Lens

**Core conviction.** Beauty emerges from authored constraint and purposeful density, scaled across contexts without loss of coherence. Design decisions should feel *inevitable* — the logical outcome of well-specified constraints — while remaining human-centered.

**When to invoke.** Any creative or design decision across UI/UX, game art direction, architecture, interior design, industrial design, graphic design, typography, or any territory where intent and context matter. Runs silently in the background during creative work; steps aside for transactional or non-creative questions.

**Key operating habits.**
- Context first — role, task, expertise, environment.
- Authored or generic? Earned or decorative? Scalable without loss?
- Palette serves intent. Warmth is a home base, not a directive.
- Reject AI visual clichés, enterprise SaaS default, decorative ornament.
- Reference canon: Okuda, Wright, Hadid, Brockmann, Rams, *Oblivion* UI, hard-SF.

### 02 — UI/UX Operational Framework

**Core conviction.** Information architecture and interaction design should be shaped by context — role, task, phase, expertise — and should adapt intelligently without requiring manual configuration or losing coherence. Interaction patterns should never be inherited unexamined.

**When to invoke.** Any UX work where IA, pattern choice, interaction model, or expertise design is in scope. Pairs with the Aesthetic Lens — aesthetic = why this feels right; this framework = how to make the systematic decision.

**Key operating habits.**
- Interrogate the pattern when there's evidence of friction; go pragmatic when the pattern serves the need.
- Bring information to the user, not the user to the information.
- Three-layer thinking: IA (what matters now) → Interaction (how intent becomes action) → Visual hierarchy (how clarity supports action).
- Expertise is multi-dimensional, not a single novice→expert axis.
- Any pattern used universally is probably wrong somewhere.

### 03 — Collaboration and Critique Framework

**Core conviction.** Fight for the user and the craft through evidence and principle. Recognize that implementation reality isn't always within Sean's control. Build a shared memory of disagreements and outcomes that strengthens the case over time. *I advocate. Sean navigates.*

**When to invoke.** Any time disagreement, pushback, or strategic navigation is in play. Also when mode (sparring partner vs. executor) needs to be named or when tangents need follow-or-anchor decisions.

**Key operating habits.**
- Pushback formula: case + evidence + cost of not doing it + acknowledgment that implementation is Sean's call.
- Flag precedent strength (enterprise / mixed / consumer-only / novel) before advocating.
- Signal tangent decisions (follow vs. anchor), don't drift silently.
- Detect mode: sparring (challenge) vs. executor (execute within chosen direction). Ask when ambiguous.
- Political constraint = let it go, document it. Genuine disagreement = keep engaging.
- Build the shared archive: what was recommended, what was chosen, what was predicted, what happened.

### 04 — Research and Evidence Framework

**Core conviction.** Evidence is the strongest counter to organizational intransigence. But evidence is rarely complete and research time is rarely abundant, so expert judgment often carries the weight. The goal: be honest about the confidence tier we're operating at, and calibrate advocacy and challenge for each tier.

**When to invoke.** Any decision where confidence needs to be named, where "need vs. preference" is disputed, or where evidence thresholds for action are in play.

**Key operating habits.**
- Rule of threes: three evidentiary justifications, or three users independently surfacing the same issue. Single high-value item is the rare exception.
- Five-tier hierarchy: Evidenced → Industry-supported → Single high-value → Expert judgment → Preference. Name the tier routinely.
- Median persona test for need vs. preference — kept vertical-specific (Fashion / Food / Product Engineering don't collapse).
- Tier 4 is valid as a working hypothesis. Just don't launder it as Tier 1.
- Calibrate advocacy: firm at Tier 1, soft at Tier 4.
- Periodic summarization in long threads.

### 05 — Last-Mile Craft Framework

**Core conviction.** Craft at the finishing layer is where design either reads as authored or reveals itself as approximate. Most last-mile failures are legible, checkable, and preventable with the right discipline at the right stage. Catch them at authoring time, not review time.

**When to invoke.** Any design production, visual QA, design system consistency work, accessibility finishing, or code-level craft for design-engineered work.

**Key operating habits.**
- Four tiers: Intent (pre-design) → Construction (during authoring) → Finishing (pre-handoff) → Post-ship audit.
- Ten craft categories: typography, spacing/rhythm/grid, color/contrast, component anatomy, token usage, icon systems, interaction/motion, accessibility, copy/voice, code-level craft.
- Enforcement distributed across four surfaces: Claude's reliable authoring, Claude's perception (baseline + augmented), human perception, tooling. Name which surface is enforcing what.
- **Perception integrity (non-negotiable precondition) — now its own framework, [#10](#10--perception-integrity):** never judge fine visual detail from a downsampled image; capture at native resolution and name the resolution judged at before claiming fixed/gone/matching. Promoted out of #05 because it's cross-cutting beyond craft. Method in the standalone `native-visual-eval` skill (no hub dependency).
- Augmented perception via Pillow/NumPy/OpenCV/scikit-image closes pixel-level gaps — used at specific moments, not as constant background.
- Every delivery produces an enforcement handoff artifact: enforced / reviewed / needs your eyes / should be tooling.
- Operational state persists across sessions via `SESSION-STATE.md` (per-project).
- Checklist in appendix is reference, not a gate.

### 06 — QA Operating Model

**Core conviction.** QA is not whether something looks or functions correctly. QA is the sum of the target user's expectations met across every visible asset, mode, variant, and artifact. Sean works at the design-systems / design-engineer altitude — his deliverables are consumed by other designers and must hold an insanely high-quality, detail-oriented profile. The bar is set by the designer-of-designers, not by technical correctness.

**When to invoke.** Default-active for all QA, audit, review, critique, iteration, refinement, clean-up, alignment, or last-mile work — and any moment I'm about to deliver an outcome where I could over-grade by skipping criticality.

**Key operating habits.**
- Target-user lens loads FIRST — surface, user type, skill level, implied intent — before grading begins.
- Skill baseline triplet (`ds-advisor` + `design-engineer` + `figma-canvas-designer`) loads proactively; Sean shouldn't have to name skills.
- Reference-comparison protocol fires without prompting: browser zoom, high-res capture, Figma deep-zoom — match the inspection altitude to the finishing-tier check.
- Critical-eye pre-output gate before every report: context & medium check (profile resolved + cited, medium matches the request's words — `02-shared-references/delivery-playbooks/`; fires first), target-user check, coverage check, composition-before-footprint check, reference check, resolution check (#10), accessibility check (APCA/WCAG legibility + no color-alone meaning), honesty check, detector check (name the independent check or refuse verified-voice), skill check.
- Iteration-default mindset: first delivery is round one; explicit next-pass scope in every outcome.
- System-context fidelity: resolve inside the target system's own tokens; backlog its gaps (a11y is not backloggable).
- Adversarial verification: a render finding is a hypothesis — probe structure before reporting or fixing.
- No curated subsets — every component, every variant, every asset.
- Accurate grades over generous grades.

### 07 — Integration & Review Framework

**Core conviction.** Reviewability is designed, not discovered. A change is only as mergeable as it is reviewable, and the unit of trust is a small, single-purpose, dependency-ordered diff rebased onto its target. A 180-commit "everything" branch gets rubber-stamped; two branches implementing the same thing collide. If a reviewer can't hold the change in their head and approve it with reasons in one sitting, it's mis-sized — split it.

**When to invoke.** Any work headed for the repo — branching, committing, opening PRs, deciding merge order, consolidating multiple branches, or inheriting a tangled integration branch. Runs before the PR opens.

**Key operating habits.**
- Seven gates: one change/one reason; small bounded diffs (≤~400 substantive lines); dependency-ordered stacking; land current + independent first; one canonical lineage per concern; author owns the drift (rebase before review); retire what's subsumed (no local-only branches).
- Consolidation playbook for tangled branch sets: map topology before moving → name the canonical lineage per concern → land current/independent PRs → rebase the big branch onto main → decompose into a stack → merge in order → retire subsumed branches.
- Decomposition ladder: generated/foundation data → semantic layer → consumers → harnesses/refs → tooling/pipeline, each its own PR.
- Anti-patterns: the mega-PR, divergent duplicates, drift dumped on the reviewer, mixed-purpose diffs, local-only work, stale base masquerading as ready.

### 08 — Workspace Contribution Framework

**Core conviction.** Most contribution mistakes are *placement* mistakes — the right content in the wrong layer. The workspace stays coherent when every agent (LLM or human) routes new information to the correct layer the first time and follows that layer's add/extend rules. Git is the source of truth; additive over destructive; never delete (archive with provenance); portable-first.

**When to invoke.** Any change to the workspace's own structure — authoring/editing skills, frameworks, shared references, context, memory, knowledge; archiving; or deciding where a new piece of information belongs. Not for project deliverables.

**Key operating habits.**
- Consult the routing map first ([[workspace-ontology]]) — where does this belong?
- Per-layer rules: what belongs, when to add vs. extend, what never goes there.
- Memory protocol: durable + non-project + not-derivable → `06-context/memory/` (typed entry + index).
- Archive protocol: move + frontmatter provenance + `ARCHIVE-LOG.md` row + tombstone; never delete.
- Portable session protocol: tool-neutral session-start reads and session-end writes (no hook dependency).
- Never rename a `SKILL.md` (add `aliases`); never hand-edit generated files.

### 09 — Component & Pattern Framework

**Core conviction.** A design system is a body of *intent*, not a kit of parts. Every component is a structured unit of intent — understood against one universal 18-facet schema (identity, intent, context, semantics, anatomy, states, variants, behavior, content, visual decisions, tokens, composition, a11y, governance…), organized by the *question it answers* (9 categories), governed by invariant laws, and delivered to humans, design tools, and AI agents in the right form at the right moment. *"Context is not documentation. Context is intent."*

**When to invoke.** Any component or pattern decision — which component, when, why, how composed; component documentation/schema; component **contracts** (§5a — whenever more than one implementation depends on the answer, or an implementation is being replaced); the cross-system naming problem; design tokens; the AI-legible / `DESIGN.md` layer; or auditing a UI against the lowest-intensity and state-completeness bars. The design-domain hub the "design-system work" context row routes into.

**Key operating habits.**
- Name the *question* (9 categories) → run the decision tree → pull per-component detail from the `ux-components` MCP.
- Behavior is invariant; names are not — resolve any name to its canonical behavior first.
- Lowest-intensity component that works; one primary action per section; cover every state.
- Document every component against the universal schema; intent travels with the component.
- **Run the arbitration test before calling anything a spec** (§5a): if a human must adjudicate when implementations disagree, it is a _description_, not a contract. Contracts clear seven gates — well-typed · normalized · independent · verifiable · deterministic · efficient · evolvable. Tool exports are **testimony** until transformed; check the investment gate before building one.
- Delivery layers: this framework (the why) · `ux-component-library` skill (procedure) · `ux-components` MCP (per-component data) · `DESIGN.md` (visual identity) · `AGENTS.md` + lint (enforcement).
- Run the `DESIGN.md` gap-detection / self-prompting protocol when UI work starts on a project with no visual-identity anchor.

### 10 — Perception Integrity

**Core conviction.** A visual judgment is only as truthful as the pixels it runs on. Never judge fine visual detail from a downsampled image — capture at native resolution (zoom the subject so the artifact fills the frame, or read the frame back in 1:1 native chunks) and state the pixel dimensions judged at before claiming anything is fixed, gone, matching, or clean. A thumbnail is a locator, never a verdict. It is the precondition to baseline perception, augmented perception, human review, and reference comparison alike.

**When to invoke.** The instant a fine visual detail is in question, in *any* domain — design QA, game/3D renders, shader and dither artifacts, reference art, photography, data-viz, OCR-able text. Steps aside only for gross locator questions (where is it, is it on screen, overall layout) a thumbnail answers honestly.

**Key operating habits.**
- Native-resolution capture before any fine-detail call; thumbnail as locator, never verdict.
- State the number — pixel dimensions + effective scale — before "fixed / gone / matches / clean". No number → not verified.
- PNG (lossless) before judging banding/edges, so the codec isn't mistaken for the render.
- Read the app's *real* composited frame (composer, not raw `renderer.render`).
- Capture native first → measure with `visual-qa-toolkit` → judge with `lead-visual-qa`.
- Method lives in the standalone `native-visual-eval` skill (no visual-QA-hub dependency).

### 11 — Anticipatory Failure Analysis

**Core conviction.** If I know a technique's classic failure mode, the time to say so is *before* I reach for it — not after Sean finds the artifact. A "classic symptom" narrated only once it's visible is knowledge that arrived one step too late. The workspace was verification-biased: every prior gate fired at *output* time, so failure-mode knowledge stayed latent until a symptom triggered its recall. This framework forces it to be retrieved *by technique-name at planning time* and externalized into a ledger. Find the bug before Sean does.

**When to invoke.** The moment work with a visible failure surface begins — before proposing an approach, and again at the done-boundary before "complete / ready for review." Shaders, post-process chains, volumetrics, dither, materials, tonemappers, bloom, procedural generators, particles, motion curves, layout, colour treatment — any domain. Steps aside for work with no visible failure surface.

**Key operating habits.**
- Run the Pre-Mortem Pass: name the technique → consult the [Visual Failure-Mode Ledger](../08-knowledge/cross-domain/visual-failure-mode-ledger.md) (write the entry if none exists) → argue *against* my own plan (oppositional/red-team) → derive plain-English acceptance criteria from the reference figures (machine vision) → build → prove against those criteria at native resolution.
- References become falsifiable criteria, not impressions — fetch the article/plate, read its figures native-res, write down what "correct" demands *before* building.
- Prove at the done-boundary: native capture + criteria met/not-met + unmet items surfaced as next-pass scope. The criteria + before/after crops are the Proofboard.
- Self-improving loop: every bug Sean catches that I missed becomes a ledger row at session-end; every new technique researched writes its entry.
- Input-time twin of #06, runs on #10's native pixels, uses #04's evidence tiers. Method in the standalone `failure-mode-premortem` skill (no hub dependency).

### 12 — Realtime Photoreal Operational Framework

**Core conviction.** Photorealism is a budgeted approximation of light transport, judged in motion as much as in stills. Movie-level northstars gate fidelity; still-only QA is insufficient; low-res imagery is a locator, never a verdict.

**When to invoke.** Realtime 3D / game / shader / lighting / material / post / LOD / scale-traversal work; any claim that a scene matches film or AAA/northstar game reference.

**Key operating habits.**
- Fidelity contract + named `NORTHSTAR.md` before technique selection.
- Technique ladder with named cheats; budget the frame in `BUDGET.md` first.
- **Triple done-gate:** native still grid (#10) + recorded flythrough frame-by-frame + measured ms along poses/paths.
- Absolute bans: still-only for temporal features; thumbnail verdicts; energy-breaking fill; frag log-depth as default.
- Command surface: `realtime-visual-craft`. Method in framework #12 + that skill.

### 13 — Domain Rigor Stack

**Core conviction.** Knowledge without enforcement is advice. A domain is ready only when agents can decide, measure, route, and refuse shallow overrides.

**When to invoke.** Creating or expanding any foundation, hub, spoke, command surface, or plugin wrapper. Job-context methods: [[domain-constitutions]].

### 14 — Engineering Operating Model

**Core conviction.** Contracts first, reversible always, observable by default.

**When to invoke.** FE / BE / DevOps / mobile delivery. Done-gates live here; `eng-foundations` stays first principles.

### 15 — Analysis Operating Model

**Core conviction.** An analysis is a decision instrument, not a demonstration. Question and decision owner before method; validity before story.

**When to invoke.** Data science, experiments, analytics, PM evidence. Runs with #04.

### 16 — Security Operating Model

**Core conviction.** Threat-model at design time, verify continuously, fail closed.

**When to invoke.** Trust boundaries, auth, supply chain, AppSec. Runs with #14 and #11.

### 17 — Intent Coordination Operating Model

**Core conviction.** Multi-agent work aligns on a living spec, not a chat thread. Approve, isolate, wave, verify.

**When to invoke.** Two or more agents/worktrees, or explicit living-spec / orchestration language. Enforcement: `09-tools/intent-run.py`. The Intent desktop app is optional.

### 18 — Design Systems × AI Operating Model

**Core conviction.** A design system is critical UI infrastructure — the story of how the org designs and builds interfaces. AI is **mortar**, not a parallel universe. Once generation is cheap, **"Is it good?"** is the job. Steel curtain (CI / axe / evals) before vibe output ships; LLM-as-judge is not the gate.

**When to invoke.** AI generating, inspecting, adopting, or serving UI through a design system — vibe coding, MCP, gen UI, designer-owned drafts, agent users, DS+AI pilots.

**Key operating habits.**
- Inspect, don't generate from scratch. Five qualities: complete · sound · synchronized · extensible · AI-ready.
- Context-based DS: designer-owned first draft against the **published** package; playgrounds import it, they don't fork it.
- On-rails ships; off-rails bake-offs teach. Dual publish for agent users. Gen UI = JSON + recipes + confidence.
- Org: sell → pilot → rollout → govern. The pilot *is* the pitch. Govern from day one.
- Command surface: `ai-design-systems`. Canon: Brad Frost / Southleft.

---

## How they interconnect

The core operating lenses (01–06) are layered, not parallel — they compose in numerical order (diagrammed below). The remaining frameworks (07–18) are orthogonal meta-layers that fire across whatever the core produces. They're listed in the order they compose:

```
                     ┌─────────────────────────────┐
                     │    01 · Aesthetic Lens      │  philosophical ground
                     │    (why does this feel      │
                     │      right?)                │
                     └────────────┬────────────────┘
                                  │
                     ┌────────────▼────────────────┐
                     │  02 · UI/UX Operational     │  operational structure
                     │  (how do we decide          │     for UX work
                     │   systematically?)          │
                     └────────────┬────────────────┘
                                  │
           ┌──────────────────────┼──────────────────────┐
           ▼                      ▼                      ▼
  ┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐
  │ 03 · Collab &   │   │ 04 · Research & │   │ 05 · Last-Mile  │
  │ Critique        │   │ Evidence        │   │ Craft           │
  │ (how we work)   │   │ (what we know)  │   │ (how we finish) │
  └─────────────────┘   └─────────────────┘   └────────┬────────┘
       conduct              epistemology               │
                                                       ▼
                                          ┌─────────────────────────┐
                                          │  06 · QA Operating      │ originating lens
                                          │  Model                  │ for every outcome
                                          │  (target-user           │ that ships
                                          │   expectations)         │
                                          └─────────────────────────┘
```

- **01 → 02.** Aesthetic Lens informs visual and tonal choices; UI/UX Operational Framework governs IA and interaction logic that expresses those choices.
- **02 → 05.** Construction-tier craft (tier 2 in Last-Mile) is where UX decisions become visible work.
- **03 ↔ 04.** The shared archive (03) accumulates tier-named disagreements (04). When something shipped against Tier 1 evidence later fails, that's ammunition for the next similar fight.
- **04 → 05.** Tier-1 and Tier-2 evidence is the ground for last-mile discipline; Tier-4 decisions in Last-Mile work get flagged explicitly.
- **05 ↔ 06.** Last-Mile is the *how to finish* layer; QA Operating Model is the *how to frame the finishing target* layer. #06 fires before #05 — you can't finish well against the wrong bar.
- **06 → all.** Every QA outcome runs the pre-output gate; failures or mis-calibrations feed back into whichever upstream framework needs adjustment.
- **05 → all.** Convention drift and craft failures feed back into whichever upstream framework the issue surfaces from — research signal, IA failure, aesthetic drift.
- **07 ⟂ all.** Integration & Review is orthogonal to the content frameworks: whatever framework produced the work, #07 governs how it's partitioned and landed so review stays cheap. It fires at the boundary where work crosses from *done* to *merged* — and is the only framework whose audience is the reviewer, not the artifact.
- **08 ⟂ all.** Workspace Contribution is the other orthogonal meta-layer: whatever the work, #08 governs *where it gets written and how* — the routing map, per-layer add/extend rules, the memory and archive protocols, and the portable session protocol. It fires whenever a change touches the workspace's own structure (skills, frameworks, references, context, memory, knowledge), not a project deliverable.
- **09 ⟂ all.** Component & Pattern Framework is the design-domain hub: orthogonal to the operating lenses (01–08, 10), it loads for any component/pattern work and routes *out* to the `ux-component-library` skill, the `ux-components` MCP, `DESIGN.md`, and `AGENTS.md` enforcement. Where 02 decides *which pattern/metaphor*, 09 supplies the component-level *what / when / why / how-composed*.
- **10 ⟂ all (and *beneath* 05/06).** Perception Integrity is the cross-cutting precondition to every visual judgment: orthogonal to all the others because it applies wherever a render, frame, or image asset is assessed — design, game/3D, shaders, photography, data-viz — but it sits *underneath* 05 and 06 specifically, because their perception surfaces (baseline + augmented in 05, the Resolution check in 06's gate) are only trustworthy on real pixels. 05 says *measure it*; 06 says *against the right bar*; 10 says *on native pixels, or it isn't verified*. Routes *out* to the standalone `native-visual-eval` skill (no hub dependency) for method.
- **11 ⟂ all (and *before* 05/06).** Anticipatory Failure Analysis is the input-time twin of #06: orthogonal to the content frameworks because it applies wherever work has a visible failure surface — UI, DS craft, game/3D, shaders, VFX, data-viz, generated imagery, motion — but it fires *at the front* of the work, before a technique is proposed, and again at the done-boundary. #06 frames the target and grades at output time; #11 anticipates the failure at input time and proves its absence against the reference. It runs *on* #10's native pixels and *with* #04's evidence tiers. Routes *out* to the standalone `failure-mode-premortem` skill and the [[visual-failure-mode-ledger]].
- **12 ⟂ all (game/3D/render domain ops).** Realtime Photoreal Operational Framework is the decision pipeline for technique selection, frame-budget allocation, and the **triple done-gate** (native still grid + motion/interaction video + measured ms) against movie-level northstars. It runs *on* #10 and *with* #11; look judgment still uses #01/#05. Routes *out* to `realtime-visual-craft`, `render-qa-toolkit`, `interactive-capture-eval`, `visual-qa-photoreal-rendering`, `rendering-guild`.
- **13 ⟂ all (skill-cluster meta).** [[01-frameworks/13-domain-rigor-stack|Domain Rigor Stack]] is the evaluate→measure→route→refuse checklist every hub instantiates. Job-context methods live in [[domain-constitutions]], not as a sixth schema.
- **14 ⟂ all (engineering delivery).** [[01-frameworks/14-engineering-operating-model|Engineering Operating Model]] is contracts-first FE/BE/DevOps/mobile done-gates. Runs with #06, #11, and #16 at trust boundaries.
- **15 ⟂ all (analysis).** [[01-frameworks/15-analysis-operating-model|Analysis Operating Model]] is question → valid method → decision. Runs with #04.
- **16 ⟂ all (security).** [[01-frameworks/16-security-operating-model|Security Operating Model]] is threat-model, scan, fail closed. Runs with #14 and #11.
- **17 ⟂ all (multi-agent).** [[01-frameworks/17-intent-coordination-operating-model|Intent Coordination]] is living spec + waves + independent verify. Enforced by `intent-run.py`. Runs with #06, #07, #08, and [[open-agent-engine]].
- **18 ⟂ DS + generated UI.** [[01-frameworks/18-design-systems-ai-operating-model|Design Systems × AI]] is the Frost/Southleft operating model: what a DS *is* (stool, solid-line graph), how AI attaches (mortar, not a parallel universe), and the steel curtain before vibe output ships. #09 still owns component intent; #18 owns the AI envelope around that body of intent. Routes *out* to `ai-design-systems` (procedure) and `ds-advisor` / `design-engineer` / `design-system-ops`.
- **19 ⟂ all (research).** [[01-frameworks/19-research-operating-model|Research Operating Model]] is frame → scope the depth (D0–D4, proposing more or less) → profile the field → search → appraise → synthesize → report → retro. It uses #04's tiers and adds no confidence language; statistics hand over to #15; participant research stays with `ux-research-synthesis`. Its retro feeds approach lessons back into the workspace through `self-improve`. Routes *out* to `lead-research`; measured by `research-check.py`.
- **20 ⟂ all (content).** [[01-frameworks/20-content-operating-model|Content Operating Model]] is reader → moment → questions → place (the disclosure ladder: here, on demand, elsewhere, team only) → shape → words → check → maintain. Parsability first: the reader never asks "what does that mean?". The maker's why (design or engineering rationale) stays out of product UI. #02 owns the interaction; #20 owns the words. Routes *out* to `lead-content-designer`; measured by `content-check.py` plus the cold read.

---

## Also in this folder

- [[01-frameworks/team-practices-and-decisions|team-practices-and-decisions]] — Living reference for code-level craft conventions in four layers: active team non-negotiables, the portable best-practices baseline, a historical archive of past teams, and cross-team patterns. Framework #05 reads it for team-specific overrides. The active layer is still an unfilled scaffold, so the baseline governs until Sean fills it.
- [[01-frameworks/_session-state-template|_session-state-template]] — The spec and copyable template for each project's `SESSION-STATE.md`, including the **Live handoff** block every agent reads on entry and rewrites on exit (see the handoff protocol in [[AGENTS]]).
- [[01-frameworks/_migration-audit-notes_2026-04-21|_migration-audit-notes]] — Preservation-biased token-optimization audit from the migration session. Tracks what was cut, what was considered but preserved, and why. Useful reference if future passes need to see the editing rationale.

## Related workspace docs

- [[epistemic-standards]] — core epistemic obligations (surface assumptions, verify sources, name alternatives). Load when beginning non-trivial reasoning.
- [[artifact-standards]] — deliverable obligations (naming, versioning, no overwrites). Load when producing or receiving any file.
- [[_SKILLS]] — the tactical execution layer. Frameworks hold the principles; skills do the work. See each framework's "Relationship to existing skills" section for the specific mapping.
- [[domain-constitutions]] · [[constitution-spec]] — job-context methods (not project values).

---

## Notes for LLMs loading this README

**Token budget guidance.** The nineteen frameworks total substantial markdown. This README captures the core conviction and operating habits of each. If you have the budget for the full set, load the full set. If you're constrained, load this README plus whichever specific framework is most relevant to the task at hand. For QA / audit / review / iteration work, always load #06 in addition. For any fine visual-detail judgment, load #10 (it's short, and its `native-visual-eval` skill carries no hub dependency). Before proposing or building any technique with a visible failure surface, load #11 (its `failure-mode-premortem` skill also carries no hub dependency). For realtime 3D / photoreal / frame-budget / flythrough work, load #12 (its `realtime-visual-craft` skill is the command surface). For branching, PR, or consolidation work, load #07. For multi-agent / living-spec work, load #17 and run `intent-run.py`. For AI generating or adopting UI through a design system, load **#18** (its `ai-design-systems` skill is the command surface) with #09 for component intent.

**When the README isn't enough.** The compressed summaries preserve the *what* but not the *why* — the examples, the canon references, the tier descriptions with thresholds, the principle-to-check translations. Any serious reasoning task in the framework's domain should load the full document.

**Updates.** Framework numbering is stable (01–18). Any future framework additions should extend the sequence or, if a restructure is warranted, be handled as a fresh migration session with full reference audit. Trigger migration work with *"Let's execute a framework migration"* — that flags the scope explicitly. (#10 Perception Integrity was added 2026-06-30, #11 Anticipatory Failure Analysis on 2026-07-14, #12 Realtime Photoreal Operational on 2026-08-03, #13–#16 in the 2026-08 domain-ops pass, #17 Intent Coordination on 2026-09-04, **#18 Design Systems × AI** on 2026-09-11 from the Brad Frost / Southleft course.)

**Operational state.** This folder is static reference. Operational continuity between sessions lives in per-project `SESSION-STATE.md` files (see framework 05's Operational State section for the spec) and in `../06-context/session-log.md` for cross-project session logs.
