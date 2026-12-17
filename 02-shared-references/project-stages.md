---
title: Project stages and checklists
spec_version: "1.0"
status: canonical
aliases: [project-stages, stage-checklists]
---

# Project stages and checklists

Every project uses the same seven stage names. The older words stay in place. This page says which older word usually means which stage. When two words differ, the project page shows both.

A stage can be skipped only when the project page names the stage and writes the reason. A small ask can stay in one stage.

These names live on the workspace page. A Linear status is a different field. Copy the status name from the board. Do not translate a stage name into a Linear status.

## The seven stages

| Stage | Finish line |
|---|---|
| Frame | A short brief exists, with the audience, the outcome, and what is out of scope |
| Learn | Findings are written, with sources |
| Structure | A map and a flow a person can walk |
| Design | A person can review the screens. Motion, a design system, or sound only when the brief needs them |
| Build | The change can be opened and tried |
| Measure | A short note says what the data showed and what to do |
| Keep | What shipped, and what to watch |

Start a new project at Frame, unless the page names a later stage and the reason.

Paused and archived are not stages. The page keeps the last stage and says the work is paused or archived.

## How the older words map

The older word stays. The stage name is the shared name a person reads.

| Older word | Stage it usually means | What stays different |
|---|---|---|
| `lifecycle: discover` | Frame. Use Learn when the open work is still gathering findings | Lifecycle stays `discover` |
| `lifecycle: define` | Structure, or Design when the screens are the current work | Lifecycle stays `define`. Doc-pack G1 and G2 can both sit here |
| `lifecycle: build` | Build | Lifecycle stays `build` |
| `lifecycle: operate` | Keep. Use Measure when the open work is the data note | Lifecycle stays `operate` |
| README `status: planning` | Frame, Learn, or Structure | `planning` does not say which of those three is current |
| README `status: building` | Build | Status stays `building` |
| README `status: active` | Keep, when the project is in use | `active` is a status, not a stage name |
| README `status: paused` or `archived` | Not a stage | Keep the last stage and say paused or archived |
| Doc-pack G0 Intent | Frame | G0 only checks that intent exists |
| Doc-pack G1 Define | Structure, when the flow is the work | G1 also needs the technical requirements when the kind requires them |
| Doc-pack G2 Plan | Still Structure or Design. Build has not started | G2 means the plan is ready to build from |
| Doc-pack G3 Build | Build | G3 checks the current phase |
| Doc-pack G4 Release | Keep. Use Measure when the release note is about what the data showed | G4 is the ship list |
| Design gate C0 and PI | Frame | These are project gates, not screen gates |
| Design gate P0 | Learn | Research base |
| Design gate P1 | Design | System foundations. A project with no design system writes that on the page |
| Design gate P2 and screen gate G1 | Structure | Sitemap, flow, and reachability |
| Design screen gates G0 and G2 through G7 | Design | Screen letters G0 to G7 are not doc-pack gates G0 to G4 |
| Design gate G8 | Keep | G8 is the weekly look. It is not the Learn stage |

Doc-pack gates and design-harness gates both use the letters G0 to G4. Say which list you mean.

Intent lifecycle values are listed in [[intent-spec]]. Doc-pack gates are listed in [[doc-pack-standard]]. Design gates are listed in [design-harness/README.md](design-harness/README.md).

## Checklists

Use the list for the stage that is current. Open the linked skill when the work needs the full method. A line is done when a person can see the finished thing.

A project does not have to use every list. Skip a list only with a written reason on the project page. Product and data lists stay in use when the brief asks for an outcome or a measurement, even if the project is mostly design or code.

### Frame — product

Skill: `lead-product-manager`. Done-gates on that hub are the longer list.

- The audience is named. Buyer and user are separate when they differ.
- The outcome is a change in behavior, with the metric that would show it.
- The largest unknown is named: value, usability, feasibility, or viability.
- What is out of scope is written.
- Done looks like a brief a person can read without opening the baton.

### Learn — research

Desk research: `lead-research`, then `research-check.py` on the finding. Participant research: `ux-research-synthesis`. Product interviews: `pm-discovery-research`. Information-architecture methods: `ia-research-methods`.

- The question and the decision it serves are written.
- The method matches the question. Desk research and participant research are named as different doors.
- Findings name their sources and their confidence tier.
- A participant study has a plan, who takes part, and a synthesis. The design harness does not replace that plan.
- Done looks like a finding a person can check against its source.

### Structure — information architecture

The five information-architecture stages stay in [[02-ui-ux-operational-framework]]. The hub is `lead-information-architect`. Screen work also uses design-harness gates P2 and G1.

- Who navigates, for which tasks, is written down.
- The words people use are written before the menu is drawn.
- Categories have one definition and a named owner.
- Every named task has a path, and the labels use the person's words.
- The structure is checked with people who did not design it, or the page says why that check waits.
- Done looks like a map and a flow a person can walk.

### Design — screens, system, and motion

Screen work: `design-harness`, then `lead-ux-designer` and `lead-ui-designer`. A design system: `/ds`. Motion: `lead-motion-designer` for the direction, `/motion` to build it, and `visual-qa-motion` to judge playback. Review: `/qa`.

- The brief, the research base, and the structure are in place before layout, or the page says which of those waits.
- A person can review the screens. The maker does not sign their own work.
- A design system is used when the project has one. A new system is in scope only when the brief says so.
- Motion is in scope only when the brief needs it. Each motion has a job, and a reduced-motion version is specified with it.
- Accessibility is checked with `/qa`. The ship-list line "Make it accessible" is the release check, not the whole design check.
- Done looks like screens a person can open and review.

### Build — development

Command hub: `/eng`. Operating model: [[14-engineering-operating-model]]. Plan and gates: [[doc-pack-standard]]. The code and the plan stay in the project repo. The vault page links to them.

- The contract is named before the code.
- Work stays inside the current plan phase.
- The change can be opened and tried.
- Tests for that phase were run, and the result is linked.
- A release has a way back if it fails.
- Done looks like a build a person can open. A pull-request count is not the finish line.

### Measure — data

Operating model: [[15-analysis-operating-model]]. Hub: `lead-data-scientist`. Charts: `lead-information-designer`. Chart review: `visual-qa-dataviz` and `/qa --lens dataviz`.

- The decision, the owner, and what would change the decision are written before the data is opened.
- The data contract is written: where the data comes from, what one row is, and what is missing.
- The method matches the claim. A cause is not claimed from a correlation.
- The note says what the data showed, how sure that is, and what to do.
- A chart can be read without the notebook beside it.
- Done looks like that short note.

### Keep

- What shipped is named, with a link a person can open.
- What to watch is named, and who watches it.
- The project page shows the stage, the next step, the parts, and the links.
- If the board status and the stage differ, both are on the page.

## Start path

`/new-project` creates the folder, the baton, the README intent, and the project page. When the work will be built, it also starts the doc pack. When people will see screens, it wires the design harness on the folder that holds that work. It does not create a Linear project.

An older project keeps its current files. It uses these stage names when its project page is written. This start path does not rewrite an in-flight plan.
