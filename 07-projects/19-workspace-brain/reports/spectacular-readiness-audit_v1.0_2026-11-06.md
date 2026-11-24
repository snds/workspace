---
title: Spectacular readiness audit
date: 2026-11-06
status: baseline
tags: [workspace-brain, design-systems, spectacular, audit]
---

# Spectacular readiness audit (v1.0)

**Answer:** none of our systems has a spec yet, so none can be called conformant today. The Centric
library is close on tokens and needs two structural decisions. Unicron has no Figma library for the plugin
to read. No files or components were changed during this audit.

Levels are defined in [[spectacular-specs]]. Tool versions: CLI 0.36.0, schema 0.39.0.
Agent: Claude Opus 5.5 · Claude Code · Enterprise PC.

## Where each system stands

| System | Figma library | Level 0 ready | Level 1 valid | Levels 2–3 |
|---|---|---|---|---|
| Centric SaaS PLM (`o6o1ZuGHxDow2vHLuYXT6X`) | Yes | Audited: Components page only | Not run: needs token and key | Not run |
| Centric VMS (`centric-ui`) | Not found from this machine | Not run | Not run | Not run |
| Unicron (`@unicron/ui`, about 35 components) | None found | Cannot run | Possible only with hand-written specs | Not run |
| Warpcore | Consumes Unicron, so no system of its own | n/a | n/a | n/a |
| Meridian | Legacy docs indexed in the registry, no library found | Not run | Not run | Not run |

No other Figma file key is recorded in the vault or in the local repos. Other libraries may exist.

## Centric SaaS PLM, Components page

127 components on the page. 6 `Deprecated ·` skipped. **121 audited, 313 variants.**

| Finding | Count | Severity | Effect on the spec |
|---|---|---|---|
| Axes held only in component-scoped modes | at least 20 | **Blocks completeness** | The prop does not exist. `Button` has no `variant` or `size` |
| Same-named siblings | 33 | **Data loss, confirmed** | They collapse into one element |
| Text layers named after their copy | 32 | Must | Long, unstable keys that change when copy changes |
| Generic layer names (`Frame`, `Vector`) | 14 | Must | Meaningless element keys |
| `State` mixes in `Disabled`, `Error`, `Selected` and others | 23 | Should | Fixable in config. Still cannot express hover + error |
| Layers present in only some variants | 28 | Info | Mostly fine (`[ring]`). Needs a human look for real renames |
| Unbound fills | 1 (`_Popover/Caret`) | Should | A literal instead of a token |
| Marked Ready for Dev | 0 of 121 | Note | `scan` falls back to ticking everything |
| With a description | 46 of 121 | Note | Not a spec requirement |

**What is already strong:** token binding is close to complete, with one unbound fill across 313 variants.
52 real slot props exist. Variant counts are small. `_Part` subcomponent naming works with a convention.

**"At least 20":** the count sees modes stamped on variant roots. `Button` shows `Button / Variant` but not
`Button / Size`, which is probably set per instance, so the true count may be higher.

### Icons page

4,167 component sets named by bare ligature (`123`, `abc`, `account_box`), each holding one text layer.
The system's `Icon` component takes a `Ligature` text prop. This does not fit Spectacular's glyph model:

- A `glyphs.match` pattern needs a shared prefix. Bare names have none, so it would match everything.
- `glyphs.structure` could target the shared child, but the docs show it for vector children. Text is untested.

Run `specs-cli.icons.setup` to prove which form resolves. Until then icons read as an instance plus a string.

### Not audited

Patterns, Features and Layout pages. Foundations against the token schema. Anything needing a live
generate run, including Pro output.

## Confidence

| Claim | Basis |
|---|---|
| Sibling collapse, content-named keys, Windows bug | Observed by running the CLI, on a modified Spectacular test fixture |
| Modes do not reach the spec | Read from generator code and schema types. **Not yet seen through the plugin on a real library** |
| The counts above | Read-only scan of the live file. The heuristics for content names and state mixing may slightly over- or under-count |

## What a person must do

1. Confirm the plugin license is active in the **Account** pane, and enable **CLI Bridge**.
2. Add `SPECS_LICENSE_KEY` (the CLI key, separate from the plugin key) and `FIGMA_TOKEN` to a gitignored `.env`.
3. Decide how mode-driven axes appear in the contract ([[spectacular-specs-ecosystem]], options A–C).
4. Share Figma links for any other library that should be in scope.

## Recommended order

1. Pilot on `Button`: run the plugin once, and confirm the mode finding on real output. This costs little and settles the biggest question.
2. Decide on modes based on that result.
3. Rename siblings and content-named text layers. This is mechanical, low risk, and goes through normal review of the library.
4. Stand up the spec workspace in the Centric repo, on the Work MBP, under `centric-engineering`.
5. For Unicron, choose: author specs by hand and render a new Figma library, or stay code-only.

## Possible upstream report

The Windows path bug at `packages/cli/src/writers/CombinedFileWriter.ts:22` is worth reporting to the
project. Nothing has been filed.
