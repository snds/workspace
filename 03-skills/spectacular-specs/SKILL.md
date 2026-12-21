---
name: spectacular-specs
description: >-
  Make a design system readable and writable through Spectacular (formerly Specs 2 / Anova), Nathan
  Curtis's component spec schema, CLI and Figma plugin. Use to audit a Figma library for spec
  readiness, generate or validate specs, read a component's contract as an agent, render a spec back
  into Figma, or check a system against the schema. Triggers: spectacular, specs cli, specs 2, specs
  plugin, anova, specs schema, spec readiness. Not for prose handoff docs (figma-design-specs) or
  deciding what a system should be (ds-advisor).
aliases:
  - spectacular-specs
  - spectacular
metadata:
  synapse.triggers: "spectacular, specs cli, specs 2, specs plugin, anova, specs schema, spec readiness, specs-from-figma"
  synapse.tier: "spoke"
  synapse.hub: "figma"
  synapse.domain: "design"
  synapse.prerequisites: "figma"
  synapse.related: "ds-advisor, figma-modes-for-variants, figma-source-audit, figma-design-specs"
  synapse.requires: "figma-mcp, specs-cli"
  synapse.defers_to: "ds-advisor, figma"
  synapse.rigor_role: "measurement"
  synapse.spec_version: "3.0"
---

# Spectacular specs

The spec is the record. Figma and code are surfaces that read from it or write to it. Background and
verified behavior: [[spectacular-specs-ecosystem]]. Read that first.

## Before any repo action

Resolve the context profile ([00-context-profiles](../../02-shared-references/delivery-playbooks/00-context-profiles.md)).

- **Centric systems** run under `centric-engineering`. The spec workspace lives in a Centric repo, on a
  branch, through human review. Never store a Centric spec workspace or fetched file in this vault.
- **Personal systems** (Unicron and others) run under `personal-solo`.

## The four conformance levels

Report each level separately. A pass at one level says nothing about the next.

| Level | Question | How | Needs |
|---|---|---|---|
| **0. Ready** | Will this file produce a good spec? | Paste [`09-tools/figma-specs-readiness.js`](../../09-tools/figma-specs-readiness.js) into `use_figma`, one page per call | Figma MCP only |
| **1. Valid** | Does the spec match the schema? | `node 09-tools/specs-conform.mjs specs/ --tool-dir .` | CLI + `ajv@8 ajv-formats@3 yaml` |
| **2. Complete** | Did anything go missing? | Compare props to what the system really offers, including mode axes. `specs analyze` for the library view | Pro key, for token checks |
| **3. Round trip** | Does it survive Figma and back? | `specs render` to a scratch page, then `specs generate --from-bridge -o roundtrip/`, then `diff` | Plugin open, CLI Bridge on, a person at Figma |

## Setting up a workspace

Put it inside the design system's own repo, never in this vault. Pin the versions.

```bash
npm i -D @directededges/specs-cli ajv@8 ajv-formats@3 yaml
npx specs init
```

1. Add the file key under `data.sources` in `config/settings.yaml`.
2. Keep `FIGMA_TOKEN` and `SPECS_LICENSE_KEY` in a gitignored `.env`. Sean adds these himself.
   Never ask for a key in chat, and never write one into a tracked file.
3. Declare conventions before generating (below).
4. `npx specs fetch`, then `npx specs scan`, then curate the manifest. Untick `Deprecated ·` components.
5. Iterate with **no license key**, because Pro runs are metered at 50 a month. Add the key for the final run.
6. `npx specs generate`, then Level 1.

**On Windows**, CLI 0.36.0 needs the shim. Check whether a newer CLI fixed it first:

```bash
NODE_OPTIONS="--require <abs-path>/09-tools/specs-windows-shim.cjs" npx specs generate
```

**Vendor skills:** `specs skills install` writes eight procedures to `.claude/skills/`. Install them in the
spec workspace, never in this vault. They overwrite on every refresh. Their `specs-cli.workspace.setup`,
`states.setup`, `icons.setup` and `roles.*` are the right mechanics. This skill still owns the gates.

## Conventions our libraries need

Which fact goes in which file is documented in `config/conventions/`. For a library shaped like Centric's:

```yaml
# config/conventions/figma.yaml
subcomponents:
  scope: PAGE
  match: ['_{C}/{S}', '{C}/{S}']
```

```yaml
# config/conventions/specs.yaml. Map each value that exists in the library.
states:
  hover: { prop: state, value: hover }
  focus-visible: { prop: state, value: focus }
  disabled: { prop: state, value: disabled }
```

Confirm concept keys and casing against `settings/states` for the installed version.

## How an agent should work with a system

**Reading.** Read `api.yaml` for the contract and `variants.yaml` for per-variant styles. Cite the file and
the field. Do not read `analysis/` or a manifest as truth. They only say where to look. A prose rendering of
a spec is not the spec.

**Writing in Figma.** Follow [[figma]] and [[figma-ds-surface-authoring]], then re-run Level 0 on the page:

- Give every layer a unique role-based name. Name repeated siblings `Item 1`, `Item 2`, or use a slot.
- Name text layers for their role (`Title`, `Description`), never after their copy.
- Keep a layer's name the same in every variant.
- Bind every value to a token.

**Writing from a spec.** Edit the spec, run Level 1, then render to a **scratch page or file**.

## Refuse

- **`render --overwrite` or `generate --remove` on a live library.** Both delete components. That breaks
  instance links and breaks `ds-advisor` principle 9. Only with Sean's explicit word, per file.
- **Reshaping a component to please the tool.** A spec gap may be the tool's limit. Say which it is.
- **Changing rule 12 (mode-first variants) on your own.** That decision is open ([[spectacular-specs-ecosystem]]).
- **Calling a system "conformant" from Level 1 alone.** A spec can be valid and still be missing every
  mode-driven prop.
- **Using an LLM to enforce or repair specs.** Fix the source or the convention, then regenerate.

## Close-out

Report numbers per level, not "it passed". Exit codes from `specs-conform.mjs`: `0` valid, `1` failed,
`2` could not run (this is not a pass), `3` the validator accepted a broken spec (trust nothing from that run).

## Defers to

[[ds-advisor]] owns what the system should be. [[figma]] owns authoring doctrine. Spectacular owns what a
legal spec is.

## Related
- hub → [[figma]]
