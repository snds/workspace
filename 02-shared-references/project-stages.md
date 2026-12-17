---
title: Project stages
spec_version: "1.0"
status: canonical
---

# Project stages

A project page shows one of these seven names. Linear keeps its own status names. When the page stage and the board status differ, the page shows both.

The older names in the README, the intent file, the doc pack, and the design harness stay as they are. This page is the map from those names to the plain stage.

A stage can be skipped only with a written reason. A small ask can stay in one stage.

The current stage is the first stage whose finish line is not yet true, unless a written skip says otherwise.

## The seven stages

| Stage | Finish line |
|---|---|
| Frame | A short brief exists, with the audience, the outcome, and what is out of scope |
| Learn | Findings are written, with sources |
| Structure | A map and a flow a person can walk |
| Design | A person can review the screens. Motion, design system, or sound only when the brief needs them |
| Build | The change can be opened and tried |
| Measure | A short note says what the data showed and what to do |
| Keep | What shipped, and what to watch |

## How to pick the stage

1. Read the finish lines.
2. If a README status, a lifecycle word, or a gate name is the only thing you have, use the tables below.
3. If those names and the finish lines disagree, the finish lines win. Write the older name beside the plain stage.

README `status` is folder activity. It does not replace the finish lines.

## README status

These words stay in the project README and in `09-tools/validate-vocab.py`.

| README status | Plain stage |
|---|---|
| `planning` | Frame |
| `building` | Build |
| `active` | Use the finish lines. Often Build or Keep. |
| `paused` | The stage the work was in when it stopped. Write paused beside it. |
| `archived` | Keep, unless a written note says the work stopped earlier. |

The README template also uses `Planning`, `Active`, `Paused`, and `Archived`. Read those as the same words in lowercase.

## Intent lifecycle

These words stay in `02-shared-references/intent-spec.md` and in `lifecycle:`.

| Lifecycle | Plain stage |
|---|---|
| `discover` | Frame |
| `define` | Structure, then Design |
| `build` | Build |
| `operate` | Measure, then Keep |

## Doc-pack gates

These names stay in `02-shared-references/doc-pack-standard.md`. The letters G0 to G4 here are project planning gates. They are not the design-harness screen gates with the same letters.

| Gate | Lifecycle | Plain stage |
|---|---|---|
| G0 Intent | discover | Frame |
| G1 Define | define | Structure |
| G2 Plan | define to build | Design |
| G3 Build | build | Build |
| G4 Release | operate | Measure while the data note is open. Keep when shipping is done. |

## Design-harness gates

These names stay in `02-shared-references/design-harness/design-harness.json`. A gate named Structure or Learn is the harness name. The plain stage uses the seven names above.

| Gate | Harness name | Plain stage |
|---|---|---|
| C0 | Project context | Frame |
| PI | Intent | Frame |
| P0 | Research base | Learn |
| P1 | System foundations | Design |
| P2 | IA base | Structure |
| G0 | Context ready | Frame |
| G1 | Flow and IA | Structure |
| G2 | Constraints | Design |
| G3 | Structure | Structure |
| G4 | Layout and visual | Design |
| G5 | Access and task completion | Design |
| G6 | Critique | Design |
| G7 | Human sign-off | Design |
| G8 | Learn | Measure |

## Where this is used

The project page template is `00-bootstrap/templates/project-page.md`. A filled page is `07-projects/<id>/project-page.md`. The discipline lists are [stage checklists](stage-checklists.md).
