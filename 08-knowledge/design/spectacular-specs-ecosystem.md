---
tags: [design-systems, figma, specs, spectacular, schema, contracts, cli, agents]
created: 2026-11-06
updated: 2026-11-06
status: validated
confidence: high
sources:
  - "spectacular.systems docs (read 2026-11-06)"
  - "github.com/DirectedEdges/spectacular at f294927 (2026-11-01)"
  - "@directededges/specs-cli 0.36.0 + specs-schema 0.39.0, installed and run 2026-11-06"
related_skills: [spectacular-specs, figma, ds-advisor, figma-modes-for-variants, figma-source-audit]
related_projects: [centric-ui, unicron]
relations:
  relates-to:
    - "[[component-contracts-and-schemas]]"
    - "[[figma-ds-surface-authoring]]"
---

# Spectacular — how the spec ecosystem works, and what we verified

Triggers: spectacular, specs cli, specs 2, specs plugin, anova, specs-from-figma, specs schema

## For future agent

- **TL;DR:** Spectacular turns a Figma component into a schema-valid YAML spec, with no AI, in about
  a second. The spec is the hub. Figma, React, Web Components and Storybook all read from it or write to it.
- **Names:** Anova → Specs 2 → Spectacular are one plugin. *Specs (Classic)* is a different older
  plugin, and Figma's own "Specs" feature is unrelated.
- **Procedure:** [[spectacular-specs]]. **Latest audit:** [spectacular-readiness-audit](../../07-projects/19-workspace-brain/reports/spectacular-readiness-audit_v1.0_2026-11-06.md).
- **As of:** CLI 0.36.0, schema 0.39.0. These move fast. Recheck the changelog before trusting a detail.

## The pipeline

```
Figma ──fetch──► data/ ──scan──► manifest (tick boxes) ──generate──► specs/ ──┬─► react/
  ▲                                                                           ├─► webcomponents/
  └───────────────── render (through the bridge) ◄────────────────────────────┴─► analysis/
```

| Question | Authority |
|---|---|
| The declared contract: anatomy, prop types, enums | `specs/components/<name>/api.yaml` |
| Per-variant styles and `$binding` | `specs/components/<name>/variants.yaml` |
| What is legal in a spec | `node_modules/@directededges/specs-schema/` |
| What Figma actually returned | `data/<alias>.file/page-*.json` |
| Where to look, never what is true | `specs/analysis/*.yaml`, `data/<alias>.manifest.md` |

Configuration splits in two. `config/conventions/*.yaml` holds facts about the library: glyph names,
subcomponent patterns, states. `config/settings.yaml` holds choices about a run.

## What needs what

| Need | Requirement |
|---|---|
| Any CLI work | Node 20.19+ (22 recommended) |
| `fetch` file and styles | `FIGMA_TOKEN` with scopes `file_metadata:read`, `file_content:read`, `library_assets:read`, `library_content:read`, `file_variables:read` |
| `fetch` variables over REST | **Figma Enterprise plan.** On anything else use `specs fetch --only variables --from-bridge` |
| Token references, bindings, invalid combinations | `SPECS_LICENSE_KEY` (Pro) |
| The bridge (live reads, `render`, variables on non-Enterprise plans) | The plugin open in Figma, CLI Bridge on (Pro), and a person at the machine. Not possible in CI |

- **Two separate keys.** The plugin and the CLI each have their own license key.
- **Metered.** The CLI allows 50 Pro generations a month. Run without a key while iterating, because
  free output has the same structure. Docs say each `generate` call counts as one. We have not tested
  whether a whole-manifest batch counts as one.
- **Free output cannot test token adherence.** It reports raw values, so a token check needs Pro.

## Verified by running it (2026-11-06)

1. **No `specs validate` command exists.** The schema ships but nothing in the CLI applies it to a spec
   file. [`09-tools/specs-conform.mjs`](../../09-tools/specs-conform.mjs) fills that gap. It passes 4/4 of
   Spectacular's own reference specs and rejects a deliberately broken one.
2. **Windows bug in 0.36.0.** `generate` prints a success line, then fails with `ENOENT`.
   `CombinedFileWriter.ts` finds folders with `lastIndexOf('/')`, and Windows paths use backslashes.
   [`09-tools/specs-windows-shim.cjs`](../../09-tools/specs-windows-shim.cjs) works around it. Mac is unaffected.
3. **Same-named siblings collapse.** Three sibling layers named `Item` produced one `item` element and a
   layout listing `item` three times. Differences between them are lost. This is real data loss.
4. **A text layer named after its copy becomes the key.** We got
   `yesItAdheresToTheWaiAriaDesignPatternAndRemainsKeyboardNavigable`.
5. **Bracket and underscore names are safe.** `[ring]` became `ring`. `_Select/Item` became `selectItem`.
6. **Variable modes do not reach the spec.** The generator has zero references to
   `explicitVariableModes` or `resolvedVariableModes`, and `TokenReference` has no mode field.
   The plugin's canvas *Modes* section draws them, and the code emitters write per-collection CSS blocks
   (`assets/cssvars/`, `modes.json`). Neither gives the component a prop.
   This comes from reading the code. It has not yet been seen on a real library through the plugin.
7. **`render --overwrite` deletes the existing component first.** That breaks instance links and conflicts
   with `ds-advisor` principle 9. Render into a scratch page or file, never over a live library.

## The conflict with our own Figma rule

[[figma-ds-surface-authoring]] rule 12 says variants are **mode-first**. That rule is good for Figma:
it turns 42 physical Buttons into 7. But Spectacular records only properties, so a mode-driven axis does
not exist in the contract. The Centric `Button` has `State` and two icon swaps as props. It has no
`variant` and no `size`, although the system has 20 variant modes.

Options, recommendation first. **This is Sean's decision. Nothing has been changed.**

| Option | What it means | Cost |
|---|---|---|
| **A. Keep modes, declare the axes as code-only props** | A hidden `Code only props` layer declares `variant` and `size`. Tokens and CSS modes keep carrying the values | The link from a prop value to a mode is not in the schema. Needs a pilot on `Button` |
| B. Promote small axes to real variants | Spec is complete with no workaround | Variant explosion on anything large. Reverses rule 12 |
| C. Propose a schema change to Nathan Curtis | Modes become first-class in the contract | Not ours to schedule |

## Figma authoring rules that matter most

From the plugin's best-practices page, confirmed where noted:

- **Must:** unique role-based layer names (confirmed above). The same name for a layer across all variants.
  Icon glyphs named by a pattern such as `Icon/check`.
- **Should:** bind variables. Apply text and effect styles. Model `State` separately from `Disabled`,
  `Selected`, `Loading`. Pair optional content props with a visibility boolean. Use real slots.
- A layer present only in some variants is fine. The schema records it with `detectedIn`.
- Collapsed state enums can be mapped in config through the `states` convention, so they do not block a spec.

## Related

[[component-contracts-and-schemas]] · [[figma-ds-surface-authoring]] · [[figma-modes-for-variants]] ·
[[component-contract-schema]] · [[nathan-curtis-ds-ops-substack]]

Schema by Nathan Curtis, Directed Edges, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
CLI under MIT.
